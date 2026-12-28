import os
"""SI. Run with the configured Python environment, in a fresh ASCII work directory."""
import csv, subprocess, sys, shutil
from pathlib import Path
import numpy as np
import mujoco as mj

ABQ=os.environ.get("ABAQUS_COMMAND","abaqus")
M=.2
N=2000
dt=1e-6
t=np.arange(N+1)*dt
def deck(speed,ref=False):
    # Four layers, uniform compression; constrained lateral sides, nu=0.
    lines=['*HEADING','SI 1D impact','*NODE']
    for j,z in enumerate([0,.0025,.005,.0075,.01,.0102]):
        for i,(x,y) in enumerate([(-1,-1),(1,-1),(1,1),(-1,1)]):
            size=.01 if j<5 else .015
            lines.append(f'{4*j+i+1},{size*x},{size*y},{z}')
    lines+=['100,0,0,.0102','*NSET,NSET=RP','100','*NSET,NSET=PAD,GENERATE','1,20,1','*NSET,NSET=BASE','1,2,3,4','*ELEMENT,TYPE=C3D8R,ELSET=BLOCK']
    for i in range(4):
        lines.append(','.join(map(str,[i+1,*range(4*i+1,4*i+9)])))
    lines+=['*MATERIAL,NAME=MAT','*DENSITY','1000.,','*ELASTIC','1.e6,0.',
            '*SOLID SECTION,ELSET=BLOCK,MATERIAL=MAT',',',
            '*ELEMENT,TYPE=R3D4,ELSET=PLATE','10,21,24,23,22',
            '*RIGID BODY,REF NODE=100,ELSET=PLATE']
    if ref:
        lines+=['*ELEMENT,TYPE=MASS,ELSET=LUMP','11,100','*MASS,ELSET=LUMP',str(M)]
    else:
        lines+=['*AMPLITUDE,NAME=VEL']+[f'{x:.10f},{y:.14g}' for x,y in zip(t,speed)]
    lines+=['*SURFACE INTERACTION, NAME=SOFT','*SURFACE BEHAVIOR,PRESSURE-OVERCLOSURE=LINEAR','1.e10,','*INITIAL CONDITIONS,TYPE=VELOCITY','RP,3,-1.',
            '*BOUNDARY','PAD,1,2','BASE,3,3','RP,1,2','RP,4,6',
            '*STEP,NAME=DROP','*DYNAMIC,EXPLICIT, DIRECT USER CONTROL','1.e-6,0.002',
            '*CONTACT','*CONTACT INCLUSIONS,ALL EXTERIOR','*CONTACT PROPERTY ASSIGNMENT',', , SOFT']
    if not ref:
        lines+=['*BOUNDARY,TYPE=VELOCITY,AMPLITUDE=VEL','RP,3,3,1.']
    lines+=['*OUTPUT,HISTORY,FREQUENCY=1','*NODE OUTPUT,NSET=RP','U3,V3,RF3','*END STEP']
    return '\n'.join(lines)+'\n'

def solve(job,speed,ref=False):
    path=Path(job+'.inp')
    if not path.exists():
        path.write_text(deck(speed,ref),encoding='ascii')
    elif path.read_text()!=deck(speed,ref):
        raise ValueError('Use a new working directory for changed inputs')
    if not Path(job+'.sta').exists():
        subprocess.run([ABQ,'job='+job,'double=both','interactive'],check=True)
    if 'THE ANALYSIS HAS COMPLETED SUCCESSFULLY' not in Path(job+'.sta').read_text(errors='ignore'):
        raise RuntimeError(job+' failed: inspect .dat .msg .sta')
    log=subprocess.check_output([ABQ,'python','read_odb.py',job],text=True,errors='replace')
    traces={}
    for line in log.splitlines():
        if line.startswith('TRACE '):
            _,k,x,y=line.split()
            traces.setdefault(k,[]).append((float(x),float(y)))
    result=[]
    for key in ('U3','V3','RF3'):
        x,y=np.array(traces[key]).T
        assert abs(x[-1]-t[-1])<1e-8 and np.isfinite(y).all()
        result.append(np.interp(t,x,y))
    return result

def advance(f):
    model=mj.MjModel.from_xml_string(f'<mujoco><option gravity="0 0 0" timestep="{dt}"/><worldbody><body><joint type="slide" axis="0 0 1"/><inertial pos="0 0 0" mass="{M}" diaginertia=".001 .001 .001"/></body></worldbody></mujoco>')
    d=mj.MjData(model)
    d.qvel[0]=-1
    v=[-1.]
    for load in (f[:-1]+f[1:])/2:
        d.qfrc_applied[0]=load
        mj.mj_step(model,d)
        v.append(d.qvel[0])
    return np.array(v)

if __name__=='__main__':
    if not Path('read_odb.py').exists():
        shutil.copyfile(Path(__file__).with_name('read_odb.py'),'read_odb.py')
    ref=sys.argv[-1]=='ref'
    speed=np.full(N+1,-1.)
    for i in range(1,10):
        job='baseline' if ref else f'iter{i}'
        u,v,rf=solve(job,speed,ref)
        f=-rf
        new=v if ref else advance(f)
        err=0 if ref else max(abs(new-speed))
        print('RESULT',job,'force range',min(f),max(f),'final v',v[-1],new[-1],'residual',err,flush=True)
        np.savetxt(job+'.csv',np.column_stack([t,u,v,rf,new]),delimiter=',',header='time_s,u_m,v_m_s,RF_N,mj_v_m_s',comments='')
        if ref or err<1e-4:break
        speed=new
    else: raise RuntimeError('Did not converge')


