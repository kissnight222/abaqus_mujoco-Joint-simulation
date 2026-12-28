from fit import *
def refdata(mode):
 b=read(f'ref_{mode}/ref.csv')
 q=np.array([b[str(i)+'_UR2'] for i in [920,930,900]]).T
 v=np.array([b[str(i)+'_VR2'] for i in [920,930,900]]).T
 q[:,1:]=np.diff(q,axis=1);v[:,1:]=np.diff(v,axis=1)
 s=1 if mode=='pd' else .35
 tau=np.clip(-s*q[:-1:100]*[160,120,60]-np.sqrt(s)*v[:-1:100]*[5,4,1.6],[-40,-40,-20],[40,40,20]).repeat(100,axis=0)
 return np.c_[b['800_RF3'][:-1],-1000*b['910_U3'][1:],b['910_V3'][1:],tau[:,1:],b['900_VR2'][1:],q[1:,1:]+q0[1:]]
def raw(mode):
 a=read(f'mj_{mode}/data.csv')
 return np.c_[a['Fz'],(H-a['hipZ'])*1000,a['dz'],a['Tk'],a['Ta'],a['wy'],a['knee'],a['ankle']]
keys=['Abaqus','Online','MuJoCo','Corrected']
channels=['Fz_N','drop_mm','vz_mps','knee_Nm','ankle_Nm','pitch_rate_radps','knee_rad','ankle_rad']
if __name__=='__main__':
 rows=[]
 for mode in ['pd','soft']:
  ys=[refdata(mode),coupled(mode),raw(mode),np.load('final_'+mode+'.npy')]
  for j,y in enumerate(ys):
   assert y.shape==(N,8) and np.isfinite(y).all()
   d=np.mean((y-ys[1])**2,axis=0)**.5
   f=y[:,0]
   r=[max(f),np.argmax(f)*dt*1000,sum(f)*dt,max(y[:,1]),max(abs(y[:,3])),max(abs(y[:,4])),y[-1,2],*d[:6]]
   print(mode,keys[j],np.round(r,4))
   rows.append([mode,keys[j],*r])
  for folder in ['coupled_','ref_']:
   a=read(folder+mode+'/stress.csv')
   print(folder,'stress MPa',a['max_mises_Pa'].max()/1e6)
  np.savetxt('series_'+mode+'.csv',np.c_[np.arange(N)*dt*1000,*ys],delimiter=',',header='force_time_ms,'+','.join(k+'_'+c for k in keys for c in channels),comments='',fmt='%.10g')
 with open('metrics.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(['control','solver','peak_N','peak_ms','impulse_Ns','drop_mm','knee_Nm','ankle_Nm','end_vz']+['rmse_'+k for k in channels[:6]]);w.writerows(rows)
