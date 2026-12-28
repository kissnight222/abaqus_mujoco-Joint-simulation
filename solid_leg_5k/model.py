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
 l=['*HEADING','Solid foot SI','*NODE,NSET=SOLE']
 def idx(i,j,k):return 1+i+13*(j+7*k)
 for k in range(4):
  for j in range(7):
   for i in range(13):l.append(fmt([idx(i,j,k),*(C+R@np.array([i-6,j-3,k-1.5])*.01)]))
 l+=['*NODE',fmt([900,*C]),'800,0,0,.03','801,-.2,-.2,.03','802,.2,-.2,.03','803,.2,.2,.03','804,-.2,.2,.03','*NSET,NSET=TOP,GENERATE','274,364,1','*NSET,NSET=RP','900','*NSET,NSET=GROUND','800','*ELEMENT,TYPE=C3D8,ELSET=SOLID']
 for k in range(3):
  for j in range(6):
   for i in range(12):l.append(fmt([1+i+12*j+72*k]+[idx(i+x,j+y,k+z) for z in (0,1) for x,y in [(0,0),(1,0),(1,1),(0,1)]]))
 l+=['*MATERIAL,NAME=FOAM','*DENSITY','500.,','*ELASTIC','4.e6,.30','*SOLID SECTION,ELSET=SOLID,MATERIAL=FOAM',',','*ELEMENT,TYPE=R3D4,ELSET=FLOOR','800,801,802,803,804','*RIGID BODY,REF NODE=800,ELSET=FLOOR','*SURFACE,TYPE=ELEMENT,NAME=BASE','FLOOR,SPOS','*SURFACE,TYPE=ELEMENT,NAME=SKIN','SOLID,','*SURFACE INTERACTION,NAME=SOFT','*SURFACE BEHAVIOR,PRESSURE-OVERCLOSURE=LINEAR','1.e9','*FRICTION','.35']
 if live:
  l+=['*RIGID BODY,REF NODE=900,PIN NSET=TOP']+[f'*AMPLITUDE,NAME=A{i},DEFINITION=USER' for i in range(1,7)]
 else:
  from ref import parts
  l+=parts()
 l+=['*INITIAL CONDITIONS,TYPE=VELOCITY','SOLE,3,-1.5','RP,3,-1.5']
 if not live:l+=['LEG,3,-1.5']
 l+=['*BOUNDARY','GROUND,1,6']
 if not live:l+=['HIP,1,2','HIP,4,6','ROT,2,2','ROT,4,4','ROT,6,6']
 l+=['*STEP,NAME=DROP','*DYNAMIC,EXPLICIT,DIRECT USER CONTROL',fmt([dt,dt*N]),'*CONTACT','*CONTACT INCLUSIONS','SKIN,BASE','*CONTACT PROPERTY ASSIGNMENT',', , SOFT','*DLOAD','SOLID,GRAV,9.81,0.,0.,-1.']
 if live:
  for i in range(1,7):l.extend([f'*BOUNDARY,TYPE=VELOCITY,AMPLITUDE=A{i}',f'RP,{i},{i},1.'])
 else:
  from ref import loads
  l+=loads()
 l+=['*OUTPUT,FIELD,NUMBER INTERVAL=100','*NODE OUTPUT','U, V','*ELEMENT OUTPUT,ELSET=SOLID','S','*OUTPUT,HISTORY,FREQUENCY=1','*NODE OUTPUT,NSET=RP','U,V,RF','*NODE OUTPUT,NSET=GROUND','RF','*ENERGY OUTPUT','ALLKE,ALLIE,ALLFD,ALLVD,ALLWK,ETOTAL']
 if live:
  for i,key in enumerate(['RF1','RF2','RF3','RM1','RM2','RM3'],1):l.extend([f'*OUTPUT,HISTORY,SENSOR,NAME=S{i}','*NODE OUTPUT,NSET=RP',key])
 return '\n'.join(l+['*END STEP',''])

