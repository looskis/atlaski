"""Check promoted r3 geometry, print pose, screw/washer fit and nut engagement."""
import json,hashlib
from cad_runtime import FreeCAD as A,Part,Mesh,ROOT,load_entry
V=A.Vector

def read(path):return json.loads((ROOT/path).read_text())
entries={e['name']:e for e in read('source/assemblies/rear-release.json')}
revision=read('source/revisions/rear-retainer-tight-fit.json')
assert revision['revision']=='r3-reinforced-washer-seats'
approval=read('source/revisions/rear-retainer-r3-approval.json')
assert hashlib.sha256((ROOT/approval['approved_assembly']).read_bytes()).hexdigest()==approval['sha256']
accepted=Part.Shape();accepted.read(str(ROOT/approval['approved_assembly']))
actual=load_entry(entries['RearGate2'])
error=accepted.cut(actual).Volume+actual.cut(accepted).Volume
assert error<1e-5,('approved solid changed',error)
printed=[load_entry(e) for e in entries.values() if e['printed']]
checks=[]
for bay in [1,2,3]:
 for index in [1,2]:
  screw=load_entry(entries[f'RearGateScrew{bay}_{index}'])
  washer=load_entry(entries[f'RearGateWasher{bay}_{index}'])
  nut=load_entry(entries[f'RearGateNut{bay}_{index}'])
  assert screw.isValid() and len(screw.Solids)==1
  assert washer.isValid() and len(washer.Solids)==1
  assert abs(screw.BoundBox.YMin-135.5)<1e-6 and abs(screw.BoundBox.YMax-154.5)<1e-6
  assert abs(washer.BoundBox.YMin-151)<1e-6 and abs(washer.BoundBox.YMax-151.5)<1e-6
  assert screw.common(washer).Volume<1e-6
  interference=max(screw.common(p).Volume+washer.common(p).Volume for p in printed)
  assert interference<1e-5,(bay,index,interference)
  # The nominal cylindrical threaded length extends through the complete nut.
  assert 135.5<=nut.BoundBox.YMin and nut.BoundBox.YMax<=151.5
  checks.append(dict(bay=bay,index=index,printed_intersection_mm3=interference,nut_axial_coverage_mm=nut.BoundBox.YLength))
manifest=read('options/rear-release/assembly.json')
assert len([e for e in manifest if e['name'].startswith('RearGateWasher')])==12
mesh=Mesh.Mesh(str(ROOT/'options/rear-release/prints/RearRetainer.stl'));bb=mesh.BoundBox
assert min(bb.XMin,bb.YMin,bb.ZMin)>-.001 and abs(bb.ZMin)<.001
report=dict(status='passed',revision=revision['revision'],approved_geometry_difference_mm3=error,retainer_stl_sha256=revision['revised_sha256'],hardware_per_row=checks,washer_count_full_rack=12,print_bounds_mm=[bb.XLength,bb.YLength,bb.ZLength],limitations='Screw and washer envelopes checked; actual thread engagement strength, print process and driver hand access require physical verification.')
(ROOT/'validation/rear-retainer-reinforced.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
