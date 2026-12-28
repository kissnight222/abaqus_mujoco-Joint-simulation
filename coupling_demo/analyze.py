from pathlib import Path
import numpy as np,csv
root=Path(__file__).resolve().parent
for mode in ['mpc','kinematic','distributing']:
 a=np.genfromtxt(root/mode/'history.csv',delimiter=',',names=True)
 print(mode,len(a),a.dtype.names[:12])
 for k in ['ALLKE','ALLSE','ALLIE','ALLCW','ALLPW','ALLMW','ALLAE','ALLFD','ALLVD','ETOTAL']:
  x=a[next(n for n in a.dtype.names if n.endswith('_'+k))]
  print(k,'initial',x[0],'final',x[-1],'maxabs',max(abs(x)),'range',np.ptp(x))
 f=a['800_RF3'];v=a['900_V3'];u=a['900_U3']
 print('peak',max(f),'ms',a['t'][f.argmax()]*1000,'impulse',np.trapezoid(f,a['t']),'vfinal',v[-1],'umin',min(u))
 print('maxdt',np.diff(a['t']).max())
