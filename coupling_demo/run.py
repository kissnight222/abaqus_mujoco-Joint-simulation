import os
from pathlib import Path
import tempfile,subprocess,shutil,json
root=Path(__file__).resolve().parent
exe=os.environ.get("ABAQUS_COMMAND","abaqus")
def deck(mode):
 n=8;nz=4
 def ix(i,j,k):return 1+i+9*(j+9*k)
 lines=['*HEADING','Coupling comparison SI','*NODE']
 for k in range(nz+1):
  for j in range(n+1):
   for i in range(n+1):lines.append(f'{ix(i,j,k)},{(i-4)*.005},{(j-4)*.005},{.0002+k*.005}')
 lines+=['900,0,0,.0302','800,0,0,0','801,-.08,-.08,0','802,.08,-.08,0','803,.08,.08,0','804,-.08,.08,0','*NSET,NSET=RP','900','*NSET,NSET=ALLMOV,GENERATE','1,405,1','*NSET,NSET=TOP,GENERATE','325,405,1','*NSET,NSET=GROUND','800','*ELEMENT,TYPE=C3D8,ELSET=PAD']
 for k in range(nz):
  for j in range(n):
   for i in range(n):
    nodes=[ix(i+x,j+y,k+z) for z in (0,1) for x,y in [(0,0),(1,0),(1,1),(0,1)]]
    lines.append(','.join(map(str,[1+i+8*j+64*k,*nodes])))
 lines+=['*MATERIAL,NAME=MAT','*DENSITY','1000.,','*ELASTIC','1.e6,.3','*SOLID SECTION,ELSET=PAD,MATERIAL=MAT',',','*ELEMENT,TYPE=MASS,ELSET=M','900,900','*MASS,ELSET=M','.2','*ELEMENT,TYPE=ROTARYI,ELSET=I','901,900','*ROTARY INERTIA,ELSET=I','5.e-5,5.e-5,5.e-5','*ELEMENT,TYPE=R3D4,ELSET=FLOOR','800,801,802,803,804','*RIGID BODY,REF NODE=800,ELSET=FLOOR']
 if mode=='mpc':
  lines+=['*MPC']+[f'BEAM,{i},900' for i in range(325,406)]
 elif mode in ['kinematic','distributing']:
  lines+=['*SURFACE,TYPE=NODE,NAME=UP','TOP,1.','*COUPLING,CONSTRAINT NAME=LINK,REF NODE=900,SURFACE=UP','*KINEMATIC' if mode=='kinematic' else '*DISTRIBUTING,COUPLING=CONTINUUM','1,6']
 elif mode=='dcoup':
  lines+=['*ELEMENT,TYPE=DCOUP3D,ELSET=LINK','950,900','*DISTRIBUTING COUPLING,ELSET=LINK']+[f'{i},1.' for i in range(325,406)]
 lines+=['*SURFACE,TYPE=ELEMENT,NAME=SOFT','PAD,','*SURFACE,TYPE=ELEMENT,NAME=BASE','FLOOR,SPOS','*SURFACE INTERACTION,NAME=C','*SURFACE BEHAVIOR,PRESSURE-OVERCLOSURE=LINEAR','1.e9','*FRICTION','.2','*INITIAL CONDITIONS,TYPE=VELOCITY','ALLMOV,3,-1.','RP,3,-1.','*BOUNDARY','GROUND,1,6','*STEP,NAME=DROP','*DYNAMIC,EXPLICIT,DIRECT USER CONTROL','1.e-6,.02','*CONTACT','*CONTACT INCLUSIONS','SOFT,BASE','*CONTACT PROPERTY ASSIGNMENT',', , C','*OUTPUT,FIELD,NUMBER INTERVAL=100','*NODE OUTPUT','U,V','*ELEMENT OUTPUT,ELSET=PAD','S','*OUTPUT,HISTORY,FREQUENCY=1','*NODE OUTPUT,NSET=RP','U,V,A,RF','*NODE OUTPUT,NSET=GROUND','RF','*ENERGY OUTPUT','ALLKE,ALLIE,ALLSE,ALLAE,ALLVD,ALLFD,ALLWK,ETOTAL,ALLCW,ALLPW,ALLMW','*END STEP']
 return '\n'.join(lines)+'\n'
if __name__=='__main__':
 for mode in ['mpc','kinematic','distributing','dcoup']:
  out=root/mode;out.mkdir(exist_ok=True)
  work=Path(tempfile.mkdtemp(prefix='cp_'+mode+'_'))
  (out/'work.txt').write_text(str(work))
  (work/'model.inp').write_text(deck(mode));shutil.copy(work/'model.inp',out)
  print(mode,work,flush=True)
  p=subprocess.run([exe,'job=model','cpus=1','double=both','interactive'],cwd=work,stdout=open(work/'run.log','w'),stderr=subprocess.STDOUT)
  for f in ['model.dat','model.sta','model.msg','run.log','model.odb']:
   if (work/f).exists():shutil.copy(work/f,out/f)
  success=(out/'model.sta').exists() and 'THE ANALYSIS HAS COMPLETED SUCCESSFULLY' in (out/'model.sta').read_text()
  print(mode,'SUCCESS' if success else 'FAILED',flush=True)
  if not success:
   import re
   print('\n'.join(re.findall(r'\*\*\*ERROR:[\s\S]*?(?=\n\s*\n)',(out/'model.dat').read_text(errors='replace')))[:1600],flush=True)
