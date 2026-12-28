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
from leg import init,advance,headers
mode=sys.argv[1]
model,d,out=init(True,mode)
(out/'work.txt').write_text(str(work))
Path('online.inp').write_text(deck(True))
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
 writer.writerow(headers)
 for i in range(N):
  packet=reader.read(56)
  if len(packet)!=56:raise ValueError((i,len(packet)))
  t,*rf=struct.unpack('<7d',packet)
  if abs(t-(i+1)*dt)>dt*.01 or not np.isfinite([t,*rf]).all():raise ValueError(t)
  vel,row=advance(model,d,i,mode,-np.array(rf))
  conn.sendall(struct.pack('<6d',*vel))
  rows.append(row)
  writer.writerow(rows[-1])
  if (i+1)%5000==0:print(i+1,vel,flush=True)
print(proc.wait(timeout=60),len(rows),rows[:2],rows[-1])
assert 'THE ANALYSIS HAS COMPLETED SUCCESSFULLY' in Path('online.sta').read_text()
assert len(rows)>=N and np.max(np.abs(np.diff(np.array(rows)[:,0])-dt))<dt*.01
extract('online')
for name in ['stress.csv','online.odb','online.inp','online.csv','online.sta','run.log','exchange.csv']:
 shutil.copy(name,out/('data.csv' if name=='exchange.csv' else name))

