import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,'tools')
from cad_runtime import Part,load_entry
E={e['name']:e for e in json.load(open('source/assemblies/rear-release.json'))}
root=Path('.build/stress-test');metadata={}
def loops(face,axes):
 result=[]
 for wire in [face.OuterWire]+[w for w in face.Wires if not w.isSame(face.OuterWire)]:
  pts=wire.discretize(Deflection=.015)
  result.append([[getattr(p,axes[0]),getattr(p,axes[1])] for p in pts])
 return result
for name in ['BottomX','TopX','RearGate2']:
 q=load_entry(E[name]);q.exportBrep(str(root/(name+'.brep')))
 entry={'volume':q.Volume,'source':E[name]['master'],'source_sha256':hashlib.sha256(Path(E[name]['master']).read_bytes()).hexdigest(),'load_patches':[],'fixed_faces':[]}
 if name=='RearGate2':
  for i,face in enumerate(q.Faces):
   b=face.BoundBox
   if isinstance(face.Surface,Part.Cone) and abs(b.XMin-125.94)<.001:
    entry['fixed_faces'].append({'area':face.Area,'bbox':[b.XMin,b.YMin,b.ZMin,b.XMax,b.YMax,b.ZMax]})
   if b.YLength<1e-5 and abs(b.YMin-131)<1e-5:
    for n in ['Module2_BaseShoe','Module2_RetainingFrame']:
     for f in load_entry(E[n]).Faces:
      fb=f.BoundBox
      if fb.YLength<1e-5 and abs(fb.YMin-131)<1e-5:
       for patch in face.common(f).Faces:
        if patch.Area>1:entry['load_patches'].append({'loops':loops(patch,('x','z')),'area':patch.Area,'tag':'upper' if patch.CenterOfMass.z>120 else 'lower'})
 else:
  for i,face in enumerate(q.Faces):
   b=face.BoundBox
   # Capture divider through-bores and side through-bores, not relief fillets.
   if isinstance(face.Surface,Part.Cylinder) and abs(face.Surface.Radius-1.7)<1e-5:
    p=face.CenterOfMass
    if ((any(abs(p.x-x)<2 for x in [94,164]) and any(abs(p.y-y)<2 for y in [32,103])) or
        ((p.x<34 or p.x>224) and any(abs(p.y-y)<2 for y in [40,100]))):
     entry['fixed_faces'].append({'area':face.Area,'bbox':[b.XMin,b.YMin,b.ZMin,b.XMax,b.YMax,b.ZMax]})
  for bay in [1,2,3]:
   for n in ['BaseShoe','RetainingFrame']:
    case=load_entry(E[f'Module{bay}_{n}'])
    for f in case.Faces:
     b=f.BoundBox
     level=55.2875 if name=='BottomX' else 190.2875
     if b.ZLength<1e-5 and abs(b.ZMin-level)<1e-5:
      entry['load_patches'].append({'loops':loops(f,('x','y')),'area':f.Area,'bay':bay})
 metadata[name]=entry
 print(name,'fixed faces',len(entry['fixed_faces']),'load patches',len(entry['load_patches']),'area',sum(x['area'] for x in entry['load_patches']))
(root/'geometry.json').write_text(json.dumps(metadata,indent=2))
