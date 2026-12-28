from odbAccess import openOdb
import json
o=openOdb('online.odb',readOnly=True)
frames=o.steps['DROP'].frames
f=max(frames,key=lambda f:max(v.mises for v in f.fieldOutputs['S'].values))
u={v.nodeLabel:list(map(float,v.data)) for v in f.fieldOutputs['U'].values if v.nodeLabel<=364}
s={}
for v in f.fieldOutputs['S'].values:s[v.elementLabel]=max(s.get(v.elementLabel,0.),float(v.mises))
json.dump([f.frameValue,u,s],open('solid_view.json','w'))
o.close()

