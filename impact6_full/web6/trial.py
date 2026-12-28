import sys
sys.path.insert(0,'..')
from model import *
import mujoco as mj
from mujoco.rollout import rollout
from scipy.optimize import differential_evolution
def get(p):return np.genfromtxt('../results/'+p+'.csv',delimiter=',',names=True)
data=get('compare')
target=np.stack([data[k] for k in 'Fx Fy Fz vx vy vz wx wy wz'.split()],1)
def sim(params=None,h=1):
 opts='' if params is None else 'solref="%g %g" solimp="%g %g 0.001"'%(-params[0]*1e6,-params[1],params[2],params[2])
 cone="" if params is None else f'cone="elliptic" impratio="{params[3]}"' 
 extra="" if params is None else " ".join(f'<geom type="sphere" size=".001" pos="{i*.0075} {j*.0055} -.007" mass="0"/>' for i in range(-2,3) for j in range(-2,3))
 mask="" if params is None else 'contype="0" conaffinity="0"'
 fr=.35 if params is None else params[4]
 xml=f'<mujoco><option {cone} timestep="{h*dt}" gravity="0 0 0"/><default><geom friction="{fr} .005 .0001" {opts}/></default><worldbody><geom type="box" size=".03 .03 .005" pos="0 0 .005"/><body><freejoint/><geom type="box" mass=".2" size=".015 .011 .008" {mask}/>{extra}</body></worldbody></mujoco>'
 m=mj.MjModel.from_xml_string(xml)
 state=np.r_[0,C,np.roll(Rotation.from_matrix(R).as_quat(),1),V[:3],R.T@V[3:]]
 st=rollout(m,mj.MjData(m),state,nstep=N//h)[0][0]
 v=st[:,8:11]
 w=Rotation.from_quat(np.roll(st[:,4:8],-1,1)).apply(st[:,11:14])
 return np.c_[np.diff(v,axis=0,prepend=V[None,:3])*M/(h*dt),v,w],st,xml
def loss(p,h=20):
 d=sim(p,h)[0][:9000//h]-target[h-1:9000:h]
 return np.mean((d/[35,20,95,.55,.3,1.75,50,50,15])**2)
if __name__=='__main__':
 res=differential_evolution(loss,[(.003,.06),(.1,65),(.001,.1),(.01,2),(.28,1.2)],seed=8,tol=.0001,maxiter=32,popsize=6,polish=False,disp=True)
 p=res.x
 print(p,loss(p,1))
 np.savetxt('trial.txt',p)
 for name,par in [('raw',None),('trial',p)]:
  a,s,x=sim(par)
  np.save(name,a);Path(name+'.xml').write_text(x)
  print(name,a.max(0),a[-1],np.where(a[:,2]>.001)[0][[0,-1]])



