"""Run corrected MuJoCo model without Abaqus. SI units, 40 ms."""
import mujoco as mj
import numpy as np
from pathlib import Path
import csv,sys
root=Path(__file__).resolve().parent
def run(mode):
 m=mj.MjModel.from_xml_path(str(root/'foot_corrected.xml'))
 d=mj.MjData(m);mj.mj_resetDataKeyframe(m,d,0)
 q0=d.qpos[1:].copy();s={'pd':1.,'soft':.35}[mode]
 kp=s*np.array([160,120,60]);kd=np.sqrt(s)*np.array([5,4,1.6])
 h=m.opt.timestep
 assert np.isclose(h,2e-6) and np.isclose(m.body_mass.sum(),7.05)
 out=root/('rerun_'+mode+'.csv')
 with out.open('w',newline='') as fp:
  writer=csv.writer(fp);writer.writerow('t_force_s Fz_N drop_mm vz_mps knee_Nm ankle_Nm pitch_rate_radps knee_rad ankle_rad'.split())
  for i in range(20000):
   if i%100==0:d.qfrc_applied[1:]=np.clip(kp*(q0-d.qpos[1:])-kd*d.qvel[1:],[-40,-40,-20],[40,40,20])
   mj.mj_step(m,d)
   writer.writerow([i*h,d.qfrc_constraint[0],-1000*d.qpos[0],d.qvel[0],*d.qfrc_applied[2:],sum(d.qvel[1:]),*d.qpos[2:]])
 print(mode,out)
if __name__=='__main__':
 for mode in sys.argv[1:] or ['pd','soft']:run(mode)
