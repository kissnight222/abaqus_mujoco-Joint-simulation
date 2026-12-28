import os
from pathlib import Path
import tempfile,subprocess,shutil,re
root=Path(__file__).resolve().parent
out=root/'passive';out.mkdir(exist_ok=True)
w=Path(tempfile.mkdtemp(prefix='passleg_'));print(w,flush=True)
(out/'work.txt').write_text(str(w))
s=(root/'ref_pd/ref.inp').read_text()
s=re.sub(r'\*AMPLITUDE,NAME=A\d,DEFINITION=USER\n','',s)
s=re.sub(r'\*CLOAD,AMPLITUDE=A\d\n.*\n','',s)
s=re.sub(r'\*OUTPUT,HISTORY,SENSOR,NAME=S\d\n.*\n.*\n','',s)
parts=['*ORIENTATION,NAME=XYZ','1.,0.,0.,0.,1.,0.']
for j,(a,b,c) in enumerate([(910,920,.08),(920,930,.06),(930,900,.04)],1):
 parts.extend([f'*ELEMENT,TYPE=CONN3D2,ELSET=D{j}',f'{3000+j},{a},{b}',f'*CONNECTOR SECTION,ELSET=D{j},BEHAVIOR=VIS{j}','CARDAN,','XYZ,XYZ',f'*CONNECTOR BEHAVIOR,NAME=VIS{j}','*CONNECTOR DAMPING,COMPONENT=5',str(c)])
s=s.replace('*INITIAL CONDITIONS','\n'.join(parts)+'\n*INITIAL CONDITIONS')
assert all(k not in s for k in ['AMPLITUDE','SENSOR','VUAMP'])
(w/'passive.inp').write_text(s)
shutil.copy(w/'passive.inp',out)
shutil.copy(root/'read_odb.py',w)
exe=os.environ.get("ABAQUS_COMMAND","abaqus")
subprocess.run([exe,'job=passive','cpus=1','double=both','interactive'],cwd=w,stdout=open(w/'run.log','w'),stderr=subprocess.STDOUT)
if not (w/'passive.sta').exists() or 'THE ANALYSIS HAS COMPLETED SUCCESSFULLY' not in (w/'passive.sta').read_text():
 for n in ['run.log','passive.dat','passive.sta']:
  if (w/n).exists():print((w/n).read_text(errors='replace')[-1400:])
 raise SystemExit(1)
subprocess.run([exe,'python','read_odb.py','passive'],cwd=w,check=True)
for n in ['passive.csv','stress.csv','passive.odb','passive.sta','passive.dat']:shutil.copy(w/n,out)

