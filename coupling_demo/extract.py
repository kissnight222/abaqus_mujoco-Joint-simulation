from odbAccess import openOdb
import csv,sys,json
o=openOdb('model.odb',readOnly=True)
data={}
for name,h in o.steps['DROP'].historyRegions.items():
 for k,v in h.historyOutputs.items():
  if 'Repeated' not in k and len(v.data)>100:
   key=name.split('.')[-1]+'_'+k
   data[key]=[float(x[1]) for x in v.data]
with open('history.csv','w',newline='') as fp:
 w=csv.writer(fp);w.writerow(['t',*data]);w.writerows(zip([x[0] for x in v.data],*data.values()))
u=o.steps['DROP'].frames[-1].fieldOutputs['U']
json.dump({str(v.nodeLabel):list(map(float,v.data)) for v in u.values if v.nodeLabel<=405},open('final_u.json','w'))
o.close()
