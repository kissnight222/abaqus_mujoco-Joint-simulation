from odbAccess import openOdb
import json
o=openOdb('results/online.odb',readOnly=True)
frames=[]
for f in o.steps['DROP'].frames:
 u={v.nodeLabel:list(v.data) for v in f.fieldOutputs['U'].values if v.nodeLabel<=507}
 frames.append([[round(float(x)*1000,5) for x in u[i]] for i in range(1,508)])
json.dump(frames,open('pad6.json','w'))
o.close()
