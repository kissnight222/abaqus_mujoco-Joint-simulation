import sys,os,shutil,tempfile,socket,struct,subprocess,time,csv
from pathlib import Path
import mujoco as mj
import numpy as np
root=Path(__file__).resolve().parent
base=root.parent/'mj_abq_demo'
sys.path.insert(0,str(base))
from coupled import deck,dt,M,N
work=Path(tempfile.mkdtemp(prefix='online_'))
print(work,flush=True)
os.chdir(work)
for p in [root/'bridge.for',root/'wire.cpp',base/'read_odb.py']:shutil.copy(p,'.')
Path('abaqus_v6.env').write_text((base/'compiler/abaqus_v6.env').read_text()+"\nlink_sl=link_sl+['"+work.as_posix()+"/wire.obj']\n")
inp=deck([],False).replace('NAME=VEL','NAME=VEL,DEFINITION=USER').replace('*END STEP','*OUTPUT,HISTORY,SENSOR,NAME=FORCE\n*NODE OUTPUT,NSET=RP\nRF3\n*END STEP')
Path('online.inp').write_text(inp)
model=mj.MjModel.from_xml_string(f'<mujoco><option gravity="0 0 0" timestep="{dt}"/><worldbody><body><joint type="slide" axis="0 0 1"/><inertial pos="0 0 0" mass="{M}" diaginertia=".001 .001 .001"/></body></worldbody></mujoco>')
d=mj.MjData(model)
d.qvel[0]=-1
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
 writer.writerow(['time_s','force_N','returned_velocity_m_s','mj_z_m'])
 while True:
  packet=reader.read(16)
  if not packet:break
  t,rf=struct.unpack('<dd',packet)
  if abs(t-(len(rows)+1)*dt)>dt*.01 or not np.isfinite([t,rf]).all():
   raise ValueError('Invalid sample order or value')
  if not rows or t>rows[-1][0]+dt/2:
   d.qfrc_applied[0]=-rf
   mj.mj_step(model,d)
  conn.sendall(struct.pack('<d',d.qvel[0]))
  rows.append([t,-rf,d.qvel[0],d.qpos[0]])
  writer.writerow(rows[-1])
  if len(rows)==N:break
  if len(rows)%500==0:print(rows[-1],flush=True)
print(proc.wait(timeout=60),len(rows),rows[:2],rows[-1])
assert 'THE ANALYSIS HAS COMPLETED SUCCESSFULLY' in Path('online.sta').read_text()
assert len(rows)>=N and np.max(np.abs(np.diff(np.array(rows)[:,0])-dt))<dt*.01
raw=subprocess.check_output([os.environ.get("ABAQUS_COMMAND","abaqus"),'python','read_odb.py','online'],text=True,errors='replace')
traces={}
for line in raw.splitlines():
 if line.startswith('TRACE '):
  _,key,x,y=line.split()
  traces.setdefault(key,[]).append((float(x),float(y)))
def get(key):
 x,y=np.array(traces[key]).T
 assert len(x)==N+1
 return y[1:]
v,u,rf=map(get,['V3','U3','RF3'])
ts,f,w,z=np.array(rows).T
ref=np.loadtxt(base/'results/compare.csv',delimiter=',',skiprows=1)[1:]
assert np.allclose(ts,ref[:,0])
print('peak, impulse, max dv ref, max du ref, max dv return',max(f),sum(f)*dt,max(abs(w-ref[:,2])),max(abs(u-ref[:,4])),max(abs(v-w)))
np.savetxt('validation.csv',np.c_[ts,f,w,z,v,u,rf,ref[:,2],ref[:,4]],delimiter=',',header='t_s,feedback_N,mj_v,mj_z,abaqus_v,abaqus_u,abaqus_RF3,reference_v,reference_u',comments='')
assert max(f)>0 and max(abs(v-w))<.002 and max(abs(w-ref[:,2]))<.005
print('PASS',work)
