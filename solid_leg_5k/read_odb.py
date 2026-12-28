from odbAccess import openOdb
import sys,csv
o=openOdb(sys.argv[1]+'.odb',readOnly=True)
a={}
for name,h in o.steps['DROP'].historyRegions.items():
 for k,v in h.historyOutputs.items():
  if len(v.data)==20001 and 'Repeated' not in k:a[name.split('.')[-1]+'_'+k]=[p[1] for p in v.data]
print(list(a))
with open(sys.argv[1]+'.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(a.keys());w.writerows(zip(*a.values()))
with open('stress.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['t','max_mises_Pa','element'])
 for frame in o.steps['DROP'].frames:
  v=max(frame.fieldOutputs['S'].values,key=lambda x:x.mises)
  w.writerow([frame.frameValue,v.mises,v.elementLabel])
o.close()
