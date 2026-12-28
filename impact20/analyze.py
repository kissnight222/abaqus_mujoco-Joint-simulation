import numpy as np,os
os.environ['MPLCONFIGDIR']=os.environ['TEMP']+'/mj20_plot'
import matplotlib.pyplot as plt
plt.rcParams.update({'font.sans-serif':['Microsoft YaHei'],'axes.unicode_minus':False,'font.size':10})
r,a=[np.load(k+'.npz') for k in ['ref','online']]
ts,fb,w,z=np.loadtxt('exchange.csv',delimiter=',',skiprows=1).T
assert np.allclose(ts,np.arange(1,20001)*1e-6)
w=np.r_[-1,w];t=np.arange(len(w))*.001
print('feedback',max(abs(fb+a['RF3'][:-1])),max(abs(w-a['V3'])))
interface=.1*(w*w-1)+a['ALLWK']
total=interface+a['ETOTAL']-a['ETOTAL'][0]
drift=r['ETOTAL']-r['ETOTAL'][0]
for k,b in zip(['interface','system','ref drift'],[interface,total,drift]):print(k,b[-1],max(abs(b)))
print('force diff',max(abs(-a['RF3']-.2*r['A3'])),'dv',max(abs(w-r['V3'])))
fig,ax=plt.subplots(3,2,figsize=(13,10),layout='constrained')
cols=[t,interface,total,drift];hdr=['ms','interface_J','online_balance_J','ref_balance_J']
for i,(n,c) in enumerate(zip(['Abaqus','在线耦合','MuJoCo 刚度匹配','MuJoCo 默认盒体','MuJoCo 默认平面'],['#86c4dd','#103b60','#0a886e','#c44325','#a273b9'])):
 if i<2:
  b=[r,a][i];u=b['U3'];v=[r['V3'],w][i];f=[.2*r['A3'],-a['RF3']][i];gap=u+.0002-b['TOP']
 else:
  u,v,f,nc=np.load(['matched','default','plane'][i-2]+'.npy').T
  gap=u+.0002
 x=np.arange(len(u))*.001
 j=np.where(abs(f)>.001)[0]
 print(n,'f',max(f),x[f.argmax()],'load',x[j[0]],x[j[-1]],'last nonzero',x[np.where(abs(f)>1e-9)[0][-1]],'compression',-min(u)*1000-.2,'turn',x[u.argmin()],'end',v[-1],'geom',x[np.where(gap<0)[0][-1]],'impulse',.2*(1+v[-1]))
 for g,y in zip(ax.flat,[f,v,(-u-.0002)*1000,.2*(v+1)]):
  g.plot(t,y[:len(t)],color=c,lw=[4,1.6,1.7,1.6,1.6][i],ls='--' if i in [1,4] else '-',label=n)
 for tag,y in zip(['F_N','v_m_s','u_m','J_Ns'],[f,v,u,.2*(v+1)]):
  hdr.append(['abq','online','matched','box','plane'][i]+'_'+tag);cols.append(y[:len(t)])
ax[2,0].plot(t,interface*1000,label='接口净功差',color='#cf522b')
ax[2,0].plot(t,total*1000,label='耦合系统能量残差',color='#133c62',ls='--')
ax[2,0].plot(t,drift*1000,label='纯 Abaqus 能量残差',color='#008070')
ax[2,0].legend(fontsize=8)
ax[2,1].plot(t,-a['RF3']-.2*r['A3'],color='#103b60')
for g,title in zip(ax.flat,['质量块法向力 (N)','竖直速度 (m/s)，向上为正','相对初始垫面的压入量 (mm)，负值表示高于初始面','质量块冲量 (N·s)','能量核查 (mJ)','耦合与纯 Abaqus 的同刻力差 (N)']):
 g.set_title(title);g.grid(alpha=.18);g.set_xlabel('时间 (ms)');g.set_xlim(0,20)
ax[0,0].set_xlim(0,10);ax[2,1].set_xlim(0,8)
fig.legend(*ax[0,0].get_legend_handles_labels(),loc='outside upper center',ncol=5)
fig.savefig('curves.png',dpi=165)
np.savetxt('comparison.csv',np.array(cols).T,delimiter=',',header=','.join(hdr),comments='')
