import json,csv,numpy as np
from pathlib import Path
d=json.loads(Path('solid_view.json').read_text())
d.append([list(map(float,r[2:])) for r in list(csv.reader(open('main_metrics.csv')))[1:]])
d.append([np.loadtxt('main_series_'+m+'.csv',delimiter=',',skiprows=1)[::10,1:].reshape(2000,4,8).transpose(1,2,0).round(6).tolist() for m in ['pd','soft']])
frames=json.loads(Path('motion.json').read_text())
a=np.genfromtxt('coupled_pd/data.csv',delimiter=',',names=True)
b=np.genfromtxt('coupled_pd/online.csv',delimiter=',',names=True)
assert len(frames)==101
for i,f in enumerate(frames):
 j=round(f[0]/2e-6)
 assert abs(j-200*i)<=1
 f.extend([1000*a['hipZ'][j-1],a['hip'][j-1],a['knee'][j-1]] if j else [1000*(.032+.06*np.sin(np.deg2rad(4))+.015*np.cos(np.deg2rad(4))+.4*np.cos(np.deg2rad(24))),*np.deg2rad([-24,48])])
 f.append(b['800_RF3'][j])
off=json.loads(Path('passive/motion.json').read_text())
r=np.genfromtxt('passive/passive.csv',delimiter=',',names=True)
assert len(off)==101
for f in off:
 j=round(f[0]/2e-6)
 f.extend([416.5670322356+1000*r['910_U3'][j],np.deg2rad(-24)+r['920_UR2'][j],np.deg2rad(48)+r['930_UR2'][j]-r['920_UR2'][j],r['800_RF3'][j]])
Path('report.html').write_text(Path('template.html').read_text(encoding='utf-8-sig').replace('OFFDATA',json.dumps(off,separators=(',',':'))).replace('MOTIONDATA',json.dumps(frames,separators=(',',':'))).replace('DATAHERE',json.dumps(d,separators=(',',':'))),encoding='utf-8')
