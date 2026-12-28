import numpy as np,csv,zipfile
from pathlib import Path
with open('metrics.csv','w',newline='') as fp:
 out=csv.writer(fp)
 out.writerow('case,status,peak_N,peak_ms,max_indentation_mm,turn_ms,separation_ms,contact_duration_ms,rebound_m_s,e,impulse_Ns,block_KE_loss_J'.split(','))
 for n in ['ref','online','matched','default','plane']:
  if n in ['ref','online']:
   a=np.load(n+'.npz');u=a['U3'];v=a['V3'] if n=='ref' else np.r_[-1,np.loadtxt('exchange.csv',delimiter=',',skiprows=1)[:,2]]
   f=.2*a['A3'] if n=='ref' else -a['RF3']
   print(n,'pad compression',-a['TOP'].min()*1000,'gaps',np.where(np.diff((u+.0002-a['TOP']<-1e-9).astype(int)))[0][:30])
   active=u+.0002-a['TOP']<-1e-9
  else:
   u,v,f,c=np.load(n+'.npy').T;active=c>0
   np.savetxt(n+'_full.csv',np.c_[np.arange(len(v))*.001,u,v,f,c],delimiter=',',header='ms,u_m,v_m_s,F_N,contacts',comments='')
  sep=(np.where(active)[0][-1]+1)/1000
  out.writerow([n,'pass-through' if n=='default' else 'rebound',max(f),np.argmax(f)/1000]+(['']*8 if n=='default' else [-min(u)*1000-.2,np.argmin(u)/1000,sep,sep-.2,v[-1],v[-1],.2*(1+v[-1]),.1*(1-v[-1]**2)]))
with zipfile.ZipFile('../impact20.zip','x',zipfile.ZIP_DEFLATED) as z:
 for p in Path('.').iterdir():
  if p.is_file():z.write(p,'impact20/'+p.name)
 for n in ['check.cmd','abaqus_v6.env']:
  p=Path('../mj_abq_demo/compiler')/n;z.write(p,'mj_abq_demo/compiler/'+n)
print(zipfile.ZipFile('../impact20.zip').testzip())
