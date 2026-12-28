from model import *
import os,sys
os.environ['MPLCONFIGDIR']=os.environ['TEMP']+'/mj20_plot'
import matplotlib.pyplot as plt
p=Path(sys.argv[1]);q=Path(sys.argv[2])
def read(f):return np.genfromtxt(f,delimiter=',',names=True)
a=read(p/'ref.csv');b=read(q/'online.csv');ex=np.loadtxt(q/'exchange.csv',delimiter=',',skiprows=1)
def vec(a,k):return np.stack([a[k+str(i)] for i in [1,2,3]],axis=1)
t=np.arange(N+1)*dt*1000
w=np.vstack([V,ex[:,7:13]])
Q=Rotation.from_quat(np.roll(ex[:,16:20],-1,axis=1)).as_matrix()
wb=np.einsum('nji,nj->ni',Q,w[1:,3:])
E=.5*(M*(w[1:,:3]**2).sum(1)+(I*wb**2).sum(1))
f=-vec(b,'RF');tor=-vec(b,'RM')
print('errors',np.max(abs(ex[:,1:7]-np.c_[f,tor][:-1]),axis=0),np.max(abs(w-np.c_[vec(b,'V'),vec(b,'VR')]),axis=0))
print('peaks',abs(f).max(0),abs(tor).max(0),t[np.where(abs(f[:,2])>.001)[0][[0,-1]]])
print('delta',np.max(abs(w-np.c_[vec(a,'V'),vec(a,'VR')]),axis=0))
e0=a['ALLKE'][0]
err=E-e0+b['ALLWK'][1:]+b['ETOTAL'][1:]-b['ETOTAL'][0]
print('energy',e0,err[-1],max(abs(err))/e0)
for data in [a,b]:print('results',vec(data,'V')[-1],vec(data,'VR')[-1],max(vec(data,'A')[:,2])*M,max(data['ALLAE']),data['ALLFD'][-1],data['ALLVD'][-1],data['ETOTAL'][-1])
plt.rcParams.update({'font.sans-serif':['Microsoft YaHei'],'axes.unicode_minus':False})
fig,axes=plt.subplots(3,2,figsize=(13,10),layout='constrained')
for ax,actual,ref,label in zip(axes.flat,[f,tor,w[:,:3],w[:,3:],vec(b,'U')*1000,vec(b,'UR')*180/np.pi],[M*vec(a,'A'),None,vec(a,'V'),vec(a,'VR'),vec(a,'U')*1000,vec(a,'UR')*180/np.pi],['质心等效力 (N)','质心处力矩 (N·m)，仅在线','线速度 (m/s)','世界角速度 (rad/s)','质心位移 (mm)','相对初始姿态的旋转向量 (°)']):
 for i,c in enumerate(['#155594','#00876c','#cf5626']):
  if ref is not None:ax.plot(t,ref[:,i],c=c,lw=3,alpha=.35)
  ax.plot(t,actual[:,i],c=c,ls='--',label='XYZ'[i])
 ax.set_title(label);ax.grid(alpha=.2);ax.set_xlabel('时间 (ms)');ax.set_xlim(0,20)
fig.legend(*axes[0,0].get_legend_handles_labels(),loc='outside upper center',ncol=3,title='浅色实线为纯 Abaqus，虚线为在线耦合')
fig.savefig(q/'curves.png',dpi=140)
np.savetxt(q/'compare.csv',np.c_[t[1:],f[1:],tor[1:],w[1:],vec(a,'V')[1:],vec(a,'VR')[1:],err],delimiter=',',header='ms,Fx,Fy,Fz,Mx,My,Mz,vx,vy,vz,wx,wy,wz,ref_vx,ref_vy,ref_vz,ref_wx,ref_wy,ref_wz,balance_J',comments='')
