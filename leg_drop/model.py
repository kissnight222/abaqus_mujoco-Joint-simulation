import numpy as np
from pathlib import Path
from scipy.spatial.transform import Rotation
M=.35
dt=2e-6
N=20000
size=np.array([.12,.06,.03])
I=M*(sum(size**2)-size**2)/12
R=Rotation.from_euler('xyz',[0,-4,0],degrees=True).as_matrix()
V=np.array([0.,0.,-1.5,0.,0.,0.])
mu=.35
alpha=40.
K=1e9
xyz=np.array([[x,y,z] for z in [-1,1] for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]])*size/2@R.T
C=np.array([0,0,.032-xyz[:,2].min()])
fmt=lambda x:','.join('%.13g'%v for v in x)
def deck(live):
 l=['*HEADING','Oblique impact SI','*NODE']
 n=16
 def id(i,j,k):return 1+i+(n+1)*(j+(11)*k)
 for k in range(4):
  for j in range(11):
   for i in range(n+1):l.append(fmt([id(i,j,k),.012*(i-8),.012*(j-5),k*.01]))
 l+= [fmt([901+i,*(p+C)]) for i,p in enumerate(xyz)]+[fmt([900,*C]),'*NSET,NSET=RP','900','*NSET,NSET=BASE,GENERATE','1,187,1','*ELEMENT,TYPE=C3D8,ELSET=PAD']
 for k in range(3):
  for j in range(10):
   for i in range(n):
    l.append(fmt([1+i+n*(j+n*k)]+[id(i+x,j+y,k+z) for z in (0,1) for x,y in [(0,0),(1,0),(1,1),(0,1)]]))
 l+=['*MATERIAL,NAME=MAT','*DENSITY','1000.,','*ELASTIC','1.e6,.30',f'*DAMPING,ALPHA={alpha}','*SOLID SECTION,ELSET=PAD,MATERIAL=MAT',',','*ELEMENT,TYPE=R3D4,ELSET=BOX']
 for i,face in enumerate(['1432','5678','1265','2376','3487','4158']):l.append(fmt([901+i]+[900+int(x) for x in face]))
 l+=['*RIGID BODY,REF NODE=900,ELSET=BOX']
 if live:l += [f'*AMPLITUDE,NAME=A{i},DEFINITION=USER' for i in range(1,7)]
 else:
  a=R@np.diag(I)@R.T
  l+=['*ELEMENT,TYPE=MASS,ELSET=M','920,900','*MASS,ELSET=M',str(M),'*ELEMENT,TYPE=ROTARYI,ELSET=J','921,900','*ROTARY INERTIA,ELSET=J',fmt([*np.diag(a),a[0,1],a[0,2],a[1,2]])]
 l+=['*SURFACE INTERACTION,NAME=SOFT','*SURFACE BEHAVIOR,PRESSURE-OVERCLOSURE=LINEAR',str(K),'*FRICTION',str(mu),'*INITIAL CONDITIONS,TYPE=VELOCITY']+[f'RP,{i},{x}' for i,x in enumerate(V,1)]
 l+=['*BOUNDARY','BASE,1,3','*STEP,NAME=DROP','*DYNAMIC,EXPLICIT,DIRECT USER CONTROL',fmt([dt,dt*N]),'*CONTACT','*CONTACT INCLUSIONS,ALL EXTERIOR','*CONTACT PROPERTY ASSIGNMENT',', , SOFT']
 if live:
  for i in range(1,7):l.extend([f'*BOUNDARY,TYPE=VELOCITY,AMPLITUDE=A{i}',f'RP,{i},{i},1.'])
 l+=['*OUTPUT,FIELD,NUMBER INTERVAL=100','*NODE OUTPUT','U, V','*ELEMENT OUTPUT,ELSET=PAD','S','*OUTPUT,HISTORY,FREQUENCY=1','*NODE OUTPUT,NSET=RP','U,V,A,RF','*ENERGY OUTPUT','ALLKE,ALLIE,ALLFD,ALLVD,ALLWK,ETOTAL,ALLAE']
 if live:
  for i,key in enumerate(['RF1','RF2','RF3','RM1','RM2','RM3'],1):l.extend([f'*OUTPUT,HISTORY,SENSOR,NAME=S{i}','*NODE OUTPUT,NSET=RP',key])
 return '\n'.join(l+['*END STEP',''])

