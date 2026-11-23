"""Rebuild exchange CAD from the self-contained solid masters. Preserve released meshes."""
from pathlib import Path
import json,argparse
from cad_runtime import FreeCAD as A,Part,Mesh,ROOT,load_entry
V=A.Vector
parser=argparse.ArgumentParser();parser.add_argument('--remesh',action='store_true',help='Explicitly regenerate STL geometry; hashes and affected plates require a deliberate release update.');args=parser.parse_args()
def load(rel):
 q=Part.Shape();q.read(str(ROOT/rel));return q
parts=json.loads((ROOT/'source/parts.json').read_text())
for p in parts:
 q=load(p['master']);out=ROOT/p['group']/'cad/parts';out.mkdir(parents=True,exist_ok=True);q.exportStep(str(out/(p['name']+'.step')))
 if args.remesh:
  vv,tt=q.tessellate(.025);mesh=Mesh.Mesh([[vv[k] for k in t] for t in tt]);mesh.write(str(ROOT/p['stl']))
shared=json.loads((ROOT/'source/assemblies/shared.json').read_text());layout=json.loads((ROOT/'source/layout.json').read_text())
for opt in ['front-release','rear-release']:
 row=json.loads((ROOT/f'source/assemblies/{opt}.json').read_text());assembled=[];printed=[];manifest=[]
 for e in shared:
  q=load_entry(e);manifest.append(dict(e,instance=e['name'],z_offset_mm=0))
  if e['visible']:assembled.append(q)
  if e['printed']:printed.append(q)
 for label,dz in zip(['Lower','Upper'],layout['row_z_offsets']):
  for e in row:
   q=load_entry(e);q.translate(V(0,0,dz));manifest.append(dict(e,instance=label+'_'+e['name'],z_offset_mm=dz))
   if e['visible']:assembled.append(q)
   if e['printed']:printed.append(q)
 assert len(printed)==57,(opt,len(printed))
 dest=ROOT/f'options/{opt}/cad';dest.mkdir(exist_ok=True)
 Part.makeCompound(assembled).exportStep(str(dest/'complete-rack.step'))
 Part.makeCompound(printed).exportStep(str(dest/'all-print-instances.step'))
 Part.makeCompound([load_entry(e) for e in row if e['visible']]).exportStep(str(dest/'mac-row.step'))
 (ROOT/f'options/{opt}/assembly.json').write_text(json.dumps(manifest,indent=2)+'\n')
Part.makeCompound([load(p['master']) for p in parts if p['group']=='shared']).exportStep(str(ROOT/'shared/cad/shared-print-parts.step'))
print('Exported both complete assemblies and 29 unique print-part STEP files.')
