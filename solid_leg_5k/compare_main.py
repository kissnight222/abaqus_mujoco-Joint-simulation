from fit import *
def refdata(mode):
 b=read('passive/passive.csv')
 assert len(b)==20001
 return np.c_[b['800_RF3'][:-1],-1000*b['910_U3'][1:],b['910_V3'][1:],np.zeros((N,2)),b['900_VR2'][1:],q0[1]+b['930_UR2'][1:]-b['920_UR2'][1:],q0[2]+b['900_UR2'][1:]-b['930_UR2'][1:]]
def raw(mode):
 a=read(f'mj_{mode}/data.csv')
 return np.c_[a['Fz'],(H-a['hipZ'])*1000,a['dz'],a['Tk'],a['Ta'],a['wy'],a['knee'],a['ankle']]
keys=['AbaqusPassive','Online','MuJoCo','Corrected']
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
  np.savetxt('main_series_'+mode+'.csv',np.c_[np.arange(N)*dt*1000,*ys],delimiter=',',header='force_time_ms,'+','.join(k+'_'+c for k in keys for c in channels),comments='',fmt='%.10g')
 with open('main_metrics.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(['controlled_group','solver','peak_N','peak_ms','impulse_Ns','drop_mm','knee_Nm','ankle_Nm','end_vz']+['rmse_'+k for k in channels[:6]]);w.writerows(rows)
