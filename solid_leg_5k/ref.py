import os
from leg import *
def parts():
 m,d,_=init(True,'pd')
 A,B,D=d.xpos[2:5]
 l=['*NODE']+[fmt([i,*p]) for i,p in zip([910,920,930,921,922,931,932],[A,(A+B)/2,(B+D)/2,A,B,B,D])]
 l+=['*NSET,NSET=HIP','910','*NSET,NSET=LEG','910,920,930,921,922,931,932','*NSET,NSET=ROT','920,930,900','*NSET,NSET=TH','921,922','*NSET,NSET=SH','931,932']
 for k,(i,p) in enumerate(zip([910,920,930,900],['','TH','SH','TOP']),1):
  # Only rotation about global Y is active.
  l+=['*NSET,NSET=P%d'%k,str(i),f'*ELEMENT,TYPE=MASS,ELSET=M{k}',f'{i},{i}',f'*MASS,ELSET=M{k}',str(m.body_mass[k]),f'*ELEMENT,TYPE=ROTARYI,ELSET=I{k}',f'{i+100},{i}',f'*ROTARY INERTIA,ELSET=I{k}',fmt(m.body_inertia[k])]
  if p:l+=[f'*RIGID BODY,REF NODE={i},PIN NSET={p}']
 l+=['*ELEMENT,TYPE=CONN3D2,ELSET=PINS','2001,910,921','2002,922,931','2003,932,900','*CONNECTOR SECTION,ELSET=PINS','JOIN,']
 return l+[f'*AMPLITUDE,NAME=A{i},DEFINITION=USER' for i in range(1,4)]
def loads():
 l=['*CLOAD']
 for i,m in zip([910,920,930,900],[5,1,.7,.242]):l+=[f'{i},3,{-9.81*m}']
 for i,n in enumerate([920,930,900],1):l.extend([f'*CLOAD,AMPLITUDE=A{i}',f'{n},5,1.'])
 for i in [1,2,3,4]:
  l+=['*OUTPUT,HISTORY,FREQUENCY=1',f'*NODE OUTPUT,NSET=P{i}','U,V']
  if i>1:
   for j,key in enumerate(['UR2','VR2']):l+=[f'*OUTPUT,HISTORY,SENSOR,NAME=S{i-1+3*j}',f'*NODE OUTPUT,NSET=P{i}',key]
 return l
if __name__=='__main__':
 import tempfile,subprocess,shutil,os
 root=Path(__file__).resolve().parent
 mode=sys.argv[1]
 out=root/('ref_'+mode);out.mkdir(exist_ok=True)
 work=Path(tempfile.mkdtemp(prefix='footref_'));print(work,flush=True)
 (out/'work.txt').write_text(str(work))
 os.chdir(work)
 Path('ref.inp').write_text(deck(False))
 Path('pd.for').write_text((root/'pd.for').read_text().replace('SCALEVAL','1.d0' if mode=='pd' else '.35d0'))
 base=root.parent/'mj_abq_demo/compiler'
 shutil.copy(base/'abaqus_v6.env','.')
 shutil.copy(root/'read_odb.py','.')
 Path('go.cmd').write_text((base/'check.cmd').read_text().split('REM ABAQUS_VERIFY')[0]+r'call "%ABAQUS_COMMAND%" job=ref cpus=1 double=both user=pd.for interactive')
 subprocess.run(['cmd','/c','go.cmd'],stdout=open('run.log','w'),stderr=subprocess.STDOUT)
 if not Path('ref.sta').exists() or 'THE ANALYSIS HAS COMPLETED SUCCESSFULLY' not in Path('ref.sta').read_text():
  print(Path('run.log').read_text(errors='replace')[-800:])
  if Path('ref.dat').exists():print(Path('ref.dat').read_text(errors='replace')[-2000:])
  sys.exit(1)
 subprocess.run([os.environ.get("ABAQUS_COMMAND","abaqus"),'python','read_odb.py','ref'],check=True)
 for n in ['ref.inp','ref.csv','ref.odb','pd.for','stress.csv','ref.sta']:shutil.copy(n,out/n)
