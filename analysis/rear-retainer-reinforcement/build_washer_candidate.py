"""Review variant: rear ribs and washer-bearing screw bosses; longer M3 screws."""
from pathlib import Path
import sys,json,hashlib
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
from cad_runtime import FreeCAD as A,Part,load_entry
V=A.Vector
E={e['name']:e for e in json.loads((ROOT/'source/assemblies/rear-release.json').read_text())}
q=Part.Shape();q.read(str(ROOT/'.build/reinforcement-test/RearGate2.brep'))
# Fill the deep head wells and original countersinks into substantial bosses;
# replace each with one straight M3 clearance bore. The washer sits at Y=151.
for z in [51.2875,194.2875]:
 q=q.fuse(Part.makeCylinder(5.5,9.7,V(129,141.3,z),V(0,1,0)))
 q=q.cut(Part.makeCylinder(1.7,10,V(129,141.2,z),V(0,1,0)))
q=q.removeSplitter();assert q.isValid() and len(q.Solids)==1
out=ROOT/'analysis/rear-retainer-reinforcement';work=ROOT/'.build/reinforcement-washer';work.mkdir(exist_ok=True)
q.exportBrep(str(work/'RearGate2.brep'));q.exportStep(str(out/'WasherRetainer-assembled.step'))
checks={}
for name in ['Module2_BaseShoe','Module2_RetainingFrame','RearServicePortal','RearLever2','RearPivotModule2','BottomX','TopX','Divider1X','Divider2X']:
 checks[name]=q.common(load_entry(E[name])).Volume
assert max(checks.values())<1e-5,checks
# Geometric hardware envelopes: 7 mm OD x 0.5 mm thick washer at Y=151..151.5;
# M3x16 under-head length gives tip Y=135.5, 0.35 mm beyond the original tip.
for z in [51.2875,194.2875]:
 washer=Part.makeCylinder(3.5,.5,V(129,151,z),V(0,1,0)).cut(Part.makeCylinder(1.6,.5,V(129,151,z),V(0,1,0)))
 shaft=Part.makeCylinder(1.5,16,V(129,135.5,z),V(0,1,0))
 head=Part.makeCylinder(2.75,3,V(129,151.5,z),V(0,1,0))
 assert q.common(washer.fuse(shaft).fuse(head)).Volume<1e-5
md=json.loads((ROOT/'.build/stress-test/geometry.json').read_text());entry=md['RearGate2']
entry['fixed_faces']=[];entry['washer_support']={'plane_y':151,'centres_xz':[[129,51.2875],[129,194.2875]],'outer_radius':3.5,'inner_radius':1.7}
entry['volume']=q.Volume;entry['source']='analysis/rear-retainer-reinforcement/WasherRetainer-assembled.step';entry['source_sha256']=hashlib.sha256((out/'WasherRetainer-assembled.step').read_bytes()).hexdigest()
(work/'geometry.json').write_text(json.dumps(md,indent=2))
report={'status':'review candidate only','collisions':checks,'volume_mm3':q.Volume,'boss_OD_mm':11,'clearance_bore_mm':3.4,'washer_envelope_mm':[7,3.2,.5],'screw_envelope':'M3x16 under-head length; 5.5 mm OD x 3 mm cylindrical head','original_screw_tip_y_mm':135.85,'new_screw_tip_y_mm':135.5,'screw_hardware_requires_supplier_dimension_check':True}
(out/'washer-geometry-checks.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
