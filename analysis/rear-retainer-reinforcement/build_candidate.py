"""Review-only reinforcement. Preserve original screws/contact faces and production masters."""
from pathlib import Path
import sys,json,hashlib
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
from cad_runtime import FreeCAD as A,Part,Mesh,load_entry
V=A.Vector
E={e['name']:e for e in json.loads((ROOT/'source/assemblies/rear-release.json').read_text())}
original=load_entry(E['RearGate2']);q=original.copy()
# Deep rear ribs turn the thin arms into beams. Keep the original screw seats
# at Y=144 by providing cylindrical access wells through the added material.
for z in [47.2875,187.2875]:
 q=q.fuse(Part.makeBox(58.5,7,11,V(101,144,z)))
for x,z in [(99,55.2875),(153.5,55.2875),(153.5,162.2875)]:
 q=q.fuse(Part.makeBox(5.5,7,27.7125 if z<100 else 28,V(x,144,z)))
# Triangular corner webs on the rear side tie fingers to the reinforced arms.
for points in [[(145.5,58.2875),(153.5,58.2875),(153.5,66.2875)],
               [(145.5,187.2875),(153.5,179.2875),(153.5,187.2875)],
               [(104.5,58.2875),(112.5,58.2875),(104.5,66.2875)]]:
 poly=[V(x,144,z) for x,z in points];q=q.fuse(Part.Face(Part.makePolygon(poly+[poly[0]])).extrude(V(0,7,0)))
for z in [51.2875,194.2875]:q=q.cut(Part.makeCylinder(3.7,7.1,V(129,144,z),V(0,1,0)))
q=q.removeSplitter();assert q.isValid() and len(q.Solids)==1
out=ROOT/'analysis/rear-retainer-reinforcement';work=ROOT/'.build/reinforcement-test';work.mkdir(exist_ok=True)
q.exportBrep(str(work/'RearGate2.brep'));q.exportStep(str(out/'ReinforcedRetainer-assembled.step'))
report={'status':'review candidate only; production geometry unchanged','added_rear_depth_mm':7,'rear_arm_total_depth_mm':10,'extra_over_original_spine_mm':4,'access_well_diameter_mm':7.4,'gusset_leg_mm':8,'original_volume_mm3':original.Volume,'candidate_volume_mm3':q.Volume,'collisions':{}}
for name in ['Module2_BaseShoe','Module2_RetainingFrame','RearServicePortal','RearLever2','RearPivotModule2','BottomX','TopX','Divider1X','Divider2X','RearGateScrew2_1','RearGateScrew2_2']:
 s=load_entry(E[name]);report['collisions'][name]=q.common(s).Volume
assert max(report['collisions'].values())<1e-5,report['collisions']
# Preserve matching load patches and identify the retained countersink surfaces.
md=json.loads((ROOT/'.build/stress-test/geometry.json').read_text())
entry=md['RearGate2'];entry['volume']=q.Volume;entry['source']='analysis/rear-retainer-reinforcement/ReinforcedRetainer-assembled.step';entry['source_sha256']=hashlib.sha256((out/'ReinforcedRetainer-assembled.step').read_bytes()).hexdigest();entry['fixed_faces']=[]
for f in q.Faces:
 b=f.BoundBox
 if isinstance(f.Surface,Part.Cone) and abs(b.XMin-125.94)<.001:entry['fixed_faces'].append({'area':f.Area,'bbox':[b.XMin,b.YMin,b.ZMin,b.XMax,b.YMax,b.ZMax]})
assert len(entry['fixed_faces'])==2
(work/'geometry.json').write_text(json.dumps(md,indent=2));(out/'geometry-checks.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
