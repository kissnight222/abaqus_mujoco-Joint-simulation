import mujoco as mj
from model import *
import sys,csv
q0=np.deg2rad([-24,48,-28])
H=C[2]+.4*np.cos(q0[0])
headers='t Fx Fy Fz Mx My Mz vx vy vz wx wy wz x y z hipZ hip knee ankle dz wh wk wa Th Tk Ta'.split()
def init(live,mode):
 mask=int(not live)
 xml=f"""<mujoco><option timestep="{dt}" gravity="0 0 -9.81"/>
 <default><geom contype="0" conaffinity="0" friction=".35 .005 .0001"/></default>
 <worldbody><geom type="box" size=".096 .06 .015" pos="0 0 .015" contype="{mask}" conaffinity="{mask}"/>
 <body name="trunk" pos="0 0 {H}"><joint type="slide" axis="0 0 1"/><geom type="box" size=".05 .04 .04" mass="5"/>
 <body name="thigh"><joint axis="0 1 0" armature=".003" damping=".08"/><geom type="capsule" fromto="0 0 0 0 0 -.2" size=".02" mass="1"/>
 <body name="shin" pos="0 0 -.2"><joint axis="0 1 0" armature=".002" damping=".06"/><geom type="capsule" fromto="0 0 0 0 0 -.2" size=".017" mass=".7"/>
 <body name="foot" pos="0 0 -.2"><joint axis="0 1 0" armature=".001" damping=".04"/><geom type="box" mass=".35" size=".06 .03 .015" contype="{mask}" conaffinity="{mask}"/></body></body></body></body></worldbody></mujoco>"""
 m=mj.MjModel.from_xml_string(xml);d=mj.MjData(m)
 d.qpos[1:]=q0;d.qvel[0]=-1.5
 mj.mj_forward(m,d)
 assert np.allclose(d.xpos[4],C) and np.allclose(d.xmat[4].reshape(3,3),R)
 out=Path(__file__).resolve().parent/(('coupled_' if live else 'mj_')+mode)
 out.mkdir(exist_ok=True);(out/'leg.xml').write_text(xml)
 return m,d,out
def advance(m,d,i,mode,wrench=None):
 if i%500==0:
  scale={'off':0,'pd':1,'soft':.35}[mode]
  d.qfrc_applied[1:]=np.clip(scale*(q0-d.qpos[1:])*[160,120,60]-np.sqrt(scale)*d.qvel[1:]*[5,4,1.6],[-40,-40,-20],[40,40,20])
 if wrench is not None:d.xfrc_applied[4]=wrench
 mj.mj_step(m,d)
 if wrench is None:
  wrench=np.zeros(6)
  for j in range(d.ncon):
   r=np.zeros(6);mj.mj_contactForce(m,d,j,r);con=d.contact[j]
   val=(r.reshape(2,3)@con.frame.reshape(3,3))*(1 if m.geom_bodyid[con.geom2]==4 else -1)
   wrench[:3]+=val[0];wrench[3:]+=val[1]+np.cross(con.pos-d.xpos[4],val[0])
 a,b,g=np.cumsum(d.qpos[1:]);u,v,w=np.cumsum(d.qvel[1:])
 ca,cb=np.cos([a,b]);sa,sb=np.sin([a,b])
 vel=[-.2*(ca*u+cb*v),0,d.qvel[0]+.2*(sa*u+sb*v),0,w,0]
 pos=[-.2*(sa+sb),0,H+d.qpos[0]-.2*(ca+cb)]
 return vel,[(i+1)*dt,*wrench,*vel,*pos,H+d.qpos[0],*d.qpos[1:],*d.qvel,*d.qfrc_applied[1:]]
if __name__=='__main__':
 for mode in ['off','pd','soft']:
  m,d,out=init(False,mode)
  with open(out/'data.csv','w',newline='') as fp:
   wr=csv.writer(fp);wr.writerow(headers)
   for i in range(N):wr.writerow(advance(m,d,i,mode)[1])
  print(mode,d.qpos,d.qvel)
