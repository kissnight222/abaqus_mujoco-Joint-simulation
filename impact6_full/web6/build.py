from direct import *
import json
ref=get('ref')
a=np.stack([ref[k][1:] for k in 'A1 A2 A3 V1 V2 V3 VR1 VR2 VR3'.split()],1)
a[:,:3]*=M
arr=[a,target,np.load('raw.npy'),np.load('fit.npy'),np.load('trial.npy')]
def stats(x):
 f=x[:,2];ix=np.where(abs(f)>.001)[0]
 d=x-target
 return [f.max(),(f.argmax()+1)/1000,(ix[0]+1)/1000,(ix[-1]+1)/1000,*x[:,:3].sum(0)*dt,*x[-1,3:],np.mean(d[:,2]**2)**.5,*[np.mean((d[:,i:i+3]**2).sum(1))**.5 for i in [3,6]],np.mean((d[9000:,6:]**2).sum(1))**.5]
statslist=np.array([stats(x) for x in arr])
print(statslist.round(5))
ex=np.loadtxt('../results/exchange.csv',delimiter=',',skiprows=1)[199::200]
box=np.concatenate([(xyz+C)[None],(xyz@R)@Rotation.from_quat(np.roll(ex[:,16:20],-1,1)).as_matrix().transpose(0,2,1)+ex[:,None,13:16]])*1000
pad=np.array(json.load(open('pad6.json')))
print(pad[:,338:,2].min(),pad[:,:,2].max())
t=np.arange(N+1)*.001
y=np.stack([np.vstack([np.r_[0,0,0,V],x]) for x in arr])
mom=np.stack([np.r_[0,data[k]] for k in ['Mx','My','Mz','balance_J']],1)
np.savetxt('series.csv',np.c_[t,*y,mom],delimiter=',',header='ms,'+','.join(p+'_'+k for p in ['abaqus','online','raw','fit','distributed'] for k in 'Fx Fy Fz vx vy vz wx wy wz'.split())+',online_Mx,online_My,online_Mz,balance_J',comments='',fmt='%.9g')
out=dict(y=y[:,::10].round(6).tolist(),stats=statslist.tolist(),box=box.round(5).tolist(),pad=pad.tolist(),mom=mom[::10].round(9).tolist())
Path('report.html').write_text(Path('template.html').read_text(encoding='utf-8-sig').replace('DATAHERE',json.dumps(out,separators=(',',':'))),encoding='utf-8')

