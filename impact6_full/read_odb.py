from odbAccess import openOdb
import sys,csv
o=openOdb(sys.argv[1]+'.odb',readOnly=True)
a={}
for h in o.steps['DROP'].historyRegions.values():
 for k,v in h.historyOutputs.items():
  if len(v.data)==20001 and 'Repeated' not in k:a[k]=[p[1] for p in v.data]
print(list(a))
with open(sys.argv[1]+'.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(a.keys());w.writerows(zip(*a.values()))
o.close()

