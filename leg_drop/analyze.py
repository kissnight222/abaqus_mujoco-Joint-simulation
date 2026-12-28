from leg import *
import json
cases={}
rows=[]
for group in ['coupled','mj']:
 for mode in ['off','soft','pd']:
  name=group+'_'+mode
  if not Path(name+'/data.csv').exists():continue
  a=np.genfromtxt(name+'/data.csv',delimiter=',',names=True).view(np.recarray)
  assert len(a)==N and np.isfinite(a.tolist()).all()
  if group=='coupled':
   b=np.genfromtxt(name+'/online.csv',delimiter=',',names=True).view(np.recarray)
   print(name,'errors Fz My z pitch',max(abs(a.Fz+b.RF3[:-1])),max(abs(a.My+b.RM2[:-1])),max(abs(a.z-C[2]-b.U3[1:])),max(abs(a.hip+a.knee+a.ankle-sum(q0)-b.UR2[1:])))
  mom=7.05*a.dz+.2*(1.55*np.sin(a.hip)*a.wh+.7*np.sin(a.hip+a.knee)*(a.wh+a.wk))
  err=mom+7.05*1.5-np.cumsum(a.Fz-7.05*9.81)*dt
  print(name,'momentum residual',max(abs(err)), 'x range',a.x.min(),a.x.max())
  fields=[a.Fz,a.Fx,a.My,(H-a.hipZ)*1000,a.dz,np.rad2deg(a.knee),np.rad2deg(a.ankle),a.Th,a.Tk,a.Ta,a.hip,a.knee,a.ankle,a.hipZ,a.x,a.z]
  r=[a.t[np.where(a.Fz>1)[0][0]]*1000,a.Fz.max(),a.t[a.Fz.argmax()]*1000,dt*a.Fz.sum(),max(abs(a.My)),max(fields[3]),max(fields[5]),max(abs(a.Tk)),max(abs(a.Ta)),a.dz[-1],a.Fz[-1]]
  print(name,np.round(r,3))
  rows.append([name,*r])
  cases[name]=np.array(fields)[:,9::10].round(7).tolist()
with open('metrics.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('case onset_ms peak_N peak_ms impulse_Ns peak_My_Nm drop_mm knee_deg knee_Nm ankle_Nm end_vz end_Fz'.split());w.writerows(rows)
if len(rows)==6:Path('leg.html').write_text(Path('template.html').read_text(encoding='utf-8-sig').replace('INSERTDATA',json.dumps([rows,cases])),encoding='utf-8')
