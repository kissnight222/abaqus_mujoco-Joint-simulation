from leg import *
from scipy.optimize import differential_evolution
def read(path):
 return np.genfromtxt(path,delimiter=',',names=True)
def coupled(mode):
 a=read(f'coupled_{mode}/data.csv')
 b=read(f'coupled_{mode}/online.csv')
 return np.c_[b['800_RF3'][:-1],(H-a['hipZ'])*1000,a['dz'],a['Tk'],a['Ta'],a['wy'],a['knee'],a['ankle']]
def xmlfit(p):
 xml=Path('coupled_pd/leg.xml').read_text().replace('mass="0.242"','mass="0.35"').replace('pos="0 0 .015" contype="0" conaffinity="0"','pos="0 0 .015" contype="1" conaffinity="1"')
 k,c,imp,ratio=p
 xml=xml.replace('<option ',f'<option cone="elliptic" impratio="{ratio}" ').replace('friction=".35',f'solref="{-k*1e5} {-c}" solimp="{imp} {imp} .001" friction=".35')
 balls=''.join(f'<geom type="sphere" size=".001" mass="0" pos="{i*.015} {y} -.014" contype="1" conaffinity="1"/>' for i in range(-4,5) for y in [-.027,.027])
 return xml.replace('</body></body>',balls+'</body></body>',1).replace('</mujoco>',f'<keyframe><key name="drop" qpos="0 {q0[0]} {q0[1]} {q0[2]}" qvel="-1.5 0 0 0"/></keyframe></mujoco>')
def solve(p,mode,h):
 m=mj.MjModel.from_xml_string(xmlfit(p));m.opt.timestep=dt*h;d=mj.MjData(m);mj.mj_resetDataKeyframe(m,d,0)
 assert abs(m.body_mass[4]-.35)<1e-9 and np.allclose(m.body_inertia[4],I)
 s=1 if mode=='pd' else .35
 kp=s*np.array([160,120,60]);kd=np.sqrt(s)*np.array([5,4,1.6])
 y=np.empty((N//h,8))
 for i in range(len(y)):
  if i*h%100==0:d.qfrc_applied[1:]=np.clip(kp*(q0-d.qpos[1:])-kd*d.qvel[1:],[-40,-40,-20],[40,40,20])
  mj.mj_step(m,d)
  y[i]=[d.qfrc_constraint[0],-1000*d.qpos[0],d.qvel[0],d.qfrc_applied[2],d.qfrc_applied[3],sum(d.qvel[1:]),d.qpos[2],d.qpos[3]]
 return y
if __name__=='__main__':
 target=coupled('pd')
 print('target',target.min(0),target.max(0),flush=True)
 h=25
 def cost(p):
  a=solve(p,'pd',h)
  d=(a-target[h-1::h])/[500,15,1,30,15,30,.2,.15]
  return np.mean(d*d)+.025*(a[:,0].max()/target[:,0].max()-1)**2
 r=differential_evolution(cost,[(.02,6),(1,600),(.003,.8),(.2,10)],popsize=5,maxiter=20,seed=14,polish=False,disp=True)
 print(r.x)
 np.savetxt('params.txt',r.x);Path('corrected.xml').write_text(xmlfit(r.x))
 for mode in ['pd','soft']:
  y=solve(r.x,mode,1);np.save('fit_'+mode,y)
  print(mode,y.max(0),y.min(0))
