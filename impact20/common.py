import os,sys,tempfile,shutil,subprocess
from pathlib import Path
import numpy as np
def deck(job):
 s=Path(__file__).with_name(job+'.inp').read_text().replace('1.e-6,0.002','1.e-6,0.020')
 return s.replace('*STEP,NAME=DROP','*NSET,NSET=TOP\n17\n*STEP,NAME=DROP').replace('U3,V3,RF3,A3','U3,V3,RF3,A3').replace('*END STEP','*OUTPUT,HISTORY,FREQUENCY=1\n*NODE OUTPUT,NSET=TOP\nU3\n*ENERGY OUTPUT\nALLKE,ALLIE,ALLVD,ALLWK,ETOTAL,ALLPW\n*END STEP')
def extract(job):
 raw=subprocess.check_output([os.environ.get("ABAQUS_COMMAND","abaqus"),'python','read_odb.py',job],text=True,errors='replace')
 out={}
 for s in raw.splitlines():
  if s.startswith('TRACE '):
   _,key,t,v=s.split()
   out.setdefault(key,[]).append(float(v))
 print({k:len(v) for k,v in out.items()},flush=True)
 np.savez(job+'.npz',**out)
if __name__=='__main__':
 w=tempfile.mkdtemp(prefix='ref20_')
 print(w,flush=True)
 shutil.copy(Path(__file__).with_name('read_odb.py'),w)
 os.chdir(w)
 Path('ref.inp').write_text(deck('ref'))
 subprocess.run([os.environ.get("ABAQUS_COMMAND","abaqus"),'job=ref','double=both','interactive'],stdout=open('solve.log','w'),check=True)
 extract('ref')
