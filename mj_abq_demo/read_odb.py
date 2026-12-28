from odbAccess import openOdb
import sys
o=openOdb(sys.argv[-1]+'.odb',readOnly=True)
s=o.steps['DROP']
for k,h in s.historyRegions.items():
    if 'V3' in h.historyOutputs:
        for key in ('V3','U3','RF3'):
            for t,v in h.historyOutputs[key].data:
                print('TRACE',key,t,v)
o.close()
