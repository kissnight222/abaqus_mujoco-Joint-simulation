import sys,os,shutil,tempfile,socket,struct,subprocess,time,csv
from pathlib import Path
import mujoco as mj
import numpy as np
root=Path(__file__).resolve().parent
base=root.parent/'mj_abq_demo'
sys.path.insert(0,str(base))
from model import *
def extract(job):
 subprocess.run([os.environ.get("ABAQUS_COMMAND","abaqus"),'python','read_odb.py',job],check=True)
work=Path(tempfile.mkdtemp(prefix='online_'))
print(work,flush=True)
os.chdir(work)
for p in [root/'bridge.for',root/'wire.cpp',root/'read_odb.py']:shutil.copy(p,'.')
Path('abaqus_v6.env').write_text((base/'compiler/abaqus_v6.env').read_text()+"\nlink_sl=link_sl+['"+work.as_posix()+"/wire.obj']\n")
if 'ref' in sys.argv:
 Path('ref.inp').write_text(deck(False))
 subprocess.run([os.environ.get("ABAQUS_COMMAND","abaqus"),'job=ref','double=both','interactive'],stdout=open('ref.log','w'),check=True)
 extract('ref')
 sys.exit()
Path('online.inp').write_text(deck(True))
xml=f'<mujoco><option gravity="0 0 0" timestep="{dt}"/><worldbody><body><freejoint/><geom type="box" size="{fmt(size/2).replace(","," ")}" mass="{M}" contype="0" conaffinity="0"/></body></worldbody></mujoco>'
model=mj.MjModel.from_xml_string(xml)
d=mj.MjData(model)
d.qpos[:3]=C
d.qpos[3:]=np.roll(Rotation.from_matrix(R).as_quat(),1)
d.qvel[:3]=V[:3]
d.qvel[3:]=R.T@V[3:]
assert np.allclose(model.body_inertia[1],I)
server=socket.socket()
server.bind(('127.0.0.1',0))
server.listen(1)
server.settimeout(1)
cmd=(base/'compiler/check.cmd').read_text().split('REM ABAQUS_VERIFY')[0]+f"""cl /nologo /MD /c /DPORTNUM={server.getsockname()[1]} wire.cpp
if errorlevel 1 exit /b 2
call "%ABAQUS_COMMAND%" job=online cpus=1 double=both user=bridge.for interactive
"""
Path('go.cmd').write_text(cmd)
proc=subprocess.Popen(['cmd','/c','go.cmd'],stdout=open('run.log','w'),stderr=subprocess.STDOUT)
start=time.monotonic()
while True:
 try: conn,_=server.accept();break
 except socket.timeout:
  if proc.poll()!=None or time.monotonic()-start>120:raise RuntimeError(Path('run.log').read_text(errors='replace')[-1500:])
server.close()
rows=[]
with conn,open('exchange.csv','w',newline='') as fp:
 conn.settimeout(30)
 reader=conn.makefile('rb')
 writer=csv.writer(fp)
 writer.writerow('time fx fy fz mx my mz vx vy vz wx wy wz x y z qw qx qy qz'.split())
 for i in range(N):
  packet=reader.read(56)
  if len(packet)!=56:raise ValueError((i,len(packet)))
  t,*rf=struct.unpack('<7d',packet)
  if abs(t-(i+1)*dt)>dt*.01 or not np.isfinite([t,*rf]).all():raise ValueError(t)
  d.xfrc_applied[1]=-np.array(rf)
  mj.mj_step(model,d)
  Q=Rotation.from_quat(np.roll(d.qpos[3:],-1)).as_matrix()
  vel=np.r_[d.qvel[:3],Q@d.qvel[3:]]
  conn.sendall(struct.pack('<6d',*vel))
  rows.append([t,*d.xfrc_applied[1],*vel,*d.qpos])
  writer.writerow(rows[-1])
  if (i+1)%5000==0:print(i+1,vel,flush=True)
print(proc.wait(timeout=60),len(rows),rows[:2],rows[-1])
assert 'THE ANALYSIS HAS COMPLETED SUCCESSFULLY' in Path('online.sta').read_text()
assert len(rows)>=N and np.max(np.abs(np.diff(np.array(rows)[:,0])-dt))<dt*.01
extract('online')
