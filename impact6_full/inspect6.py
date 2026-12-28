from odbAccess import openOdb
for name in ['online','ref']:
 o=openOdb('results/'+name+'.odb',readOnly=True)
 s=o.steps['DROP']
 print(name,len(s.frames),s.frames[-1].frameValue,list(s.frames[-1].fieldOutputs.keys()))
 o.close()
