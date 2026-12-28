import numpy as np,mujoco as mj
for name in ['default','matched']:
 m=mj.MjModel.from_xml_path(name+'.xml')
 d=mj.MjData(m);d.qvel[0]=-1
 a=[]
 for i in range(200001):
  mj.mj_forward(m,d)
  a.append([d.qpos[0],d.qvel[0],d.qfrc_constraint[0],d.ncon])
  if i>=20000 and not d.ncon:break
  mj.mj_step(m,d)
 a=np.array(a)
 np.save(name+'.npy',a)
 print(name,len(a),a[20000],a[-1],np.where(a[:,2]>1e-6)[0][[0,-1]],a[:,2].max(),a[:,0].min())
