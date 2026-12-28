from pathlib import Path
import numpy as np
import sys, os
os.environ['MPLCONFIGDIR']=str(Path.cwd()/'plot_cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=Path(sys.argv[1])
o=Path(sys.argv[2]);o.mkdir(exist_ok=True)
load=lambda f:np.loadtxt(f,delimiter=',',skiprows=1)
ref=load(p/'baseline.csv')
prev=np.full(len(ref),-1.)
history=[]
for i,f in enumerate(sorted(p.glob('iter*.csv'),key=lambda x:int(x.stem[4:])),1):
 t,u,v,rf,w=load(f).T
 err=max(abs(w-prev))
 history.append([i,err,w[-1],u[-1],max(-rf)])
 prev=w
vc=w.copy()


imp=.2*(vc+1)
base=.2*(ref[:,2]+1)
print('iterations',history)
print('max dv',max(abs(vc-ref[:,2])),'max dx',max(abs(u-ref[:,1])),'impulse',imp[-1],base[-1],'end v',vc[-1],ref[-1,2])
np.savetxt(o/'history.csv',history,delimiter=',',header='iteration,max_speed_residual_m_s,end_speed_m_s,end_u_m,max_sample_force_N',comments='')
np.savetxt(o/'compare.csv',np.c_[t,vc,ref[:,2],u,ref[:,1],-rf,imp,base],delimiter=',',header='time_s,mj_v_m_s,ref_v_m_s,interface_u_m,ref_u_m,feedback_N,impulse_Ns,ref_impulse_Ns',comments='')
fig,axes=plt.subplots(2,2,figsize=(12,6.6),layout='constrained')
fig.suptitle('MuJoCo + Abaqus/Explicit    /    0.2 kg impact    /    2 ms',fontsize=17)
for ax,y,z,label in [(axes[0,0],vc,ref[:,2],'Vertical velocity (m/s)'),(axes[0,1],imp,base,'Impulse (N s)')]:
 ax.plot(t*1000,z,lw=4,c='#88c9d0',label='Abaqus only')
 ax.plot(t*1000,y,'--',c='#153663',label='Coupled')
 ax.legend(frameon=False);ax.set_title(label)
axes[1,0].plot(t*1000,-rf,c='#007779',lw=.7)
axes[1,0].set_title('Interface force (N) | raw samples')
axes[1,1].plot(t*1000,(vc-ref[:,2])*1000,c='#d65c32')
axes[1,1].set_title('Velocity difference (mm/s)')
for ax in axes.flat:
 ax.set_xlabel('Time (ms)');ax.grid(alpha=.2);ax.spines[['top','right']].set_visible(False)
fig.savefig(o/'comparison.png',dpi=150)

