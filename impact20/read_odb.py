from odbAccess import openOdb
import sys
o=openOdb(sys.argv[-1]+'.odb',readOnly=True)
for h in o.steps['DROP'].historyRegions.values():
 for k in h.historyOutputs.keys():
  if k in ['V3','U3','RF3','A3','ALLKE','ALLIE','ALLVD','ALLWK','ETOTAL','ALLPW']:
   key='TOP' if k=='U3' and 'V3' not in h.historyOutputs.keys() else k
   for t,v in h.historyOutputs[k].data:print('TRACE',key,t,v)
o.close()
