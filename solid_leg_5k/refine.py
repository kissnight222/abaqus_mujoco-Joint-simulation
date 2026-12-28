from fit import *
from scipy.optimize import minimize
target=coupled('pd')
def cost(x,h=5):
 p=np.exp(x)
 a=solve(p,'pd',h)
 d=(a-target[h-1::h])/[370,15,1,30,15,30,.2,.15]
 return np.mean(d*d)+.15*(a[:,0].max()/target[:,0].max()-1)**2
p0=np.loadtxt('params.txt')
r=minimize(cost,np.log(p0),method='Nelder-Mead',bounds=np.log([(.003,6),(1,600),(.001,.8),(.02,20)]),options={'maxiter':145})
p=np.exp(r.x)
print(p,cost(r.x,1),cost(np.log(p0),1))
if cost(r.x,1)>cost(np.log(p0),1):p=p0
np.savetxt('selected.txt',p);Path('foot_corrected.xml').write_text(xmlfit(p))
for mode in ['pd','soft']:
 y=solve(p,mode,1);np.save('final_'+mode,y);print(mode,y.max(0))
