from odbAccess import openOdb
import json
o=openOdb('online.odb',readOnly=True)
arr=[]
for f in o.steps['DROP'].frames:
 u={v.nodeLabel:[round(float(x)*1000,5) for x in v.data] for v in f.fieldOutputs['U'].values if v.nodeLabel<=364}
 s=[0]*216
 for v in f.fieldOutputs['S'].values:
  i=v.elementLabel-1
  s[i]=max(s[i],round(float(v.mises)/1e6,7))
 arr.append([float(f.frameValue),[u[i] for i in range(1,365)],s])
json.dump(arr,open('motion.json','w'))
o.close()
