"""Sampled center-bay clearance, excluding unchanged moving enclosure hardware."""
import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'tools'))
from cad_runtime import Part,FreeCAD as A,load_entry
V=A.Vector
def read(n):s=Part.Shape();s.read(str(OUT/(n+'-draft.step')));return s
shapes={n:read(n) for n in ['EnclosureWithRearTail','PowerCartridge','RetentionLeaf']}
es=json.loads((ROOT/'source/assemblies/rear-release.json').read_text())
omit={'Module2_BaseShoe','Module2_RetainingFrame','RearGate2','RearLever2','RearPivotModule2','MacBody2','ModuleScrew12','ModuleScrew22','ModuleNut12','ModuleNut22','PivotScrew2','PivotNut2','PivotLockNut2'}
omit.update(e['name'] for e in es if e.get('group')=='Module2' or e['name'].startswith(('RearGateScrew2','RearGateNut2')))
obstacles=[(e['name'],load_entry(e)) for e in es if e['name'] not in omit]
positions=[0,1,2,3,5,8,12,20,30,45,60,90,130,170,220]
issues=[];count=0
for dy in positions:
 for n,s in shapes.items():
  q=s.copy();q.translate(V(2 if n=='RetentionLeaf' else 0,dy,0))
  for label,o in obstacles:
   if not q.BoundBox.intersect(o.BoundBox):continue
   count+=1;vol=q.common(o).Volume
   if vol>1e-4:issues.append({'travel_mm':dy,'part':n,'obstacle':label,'overlap_mm3':round(vol,5)})
 print('Sample',dy,'mm, issues',len(issues),flush=True)
body=shapes['EnclosureWithRearTail'];power=shapes['PowerCartridge']
static={'body_power_overlap_mm3':round(body.common(power).Volume,6)}
result={'status':'passed_sampled_center_bay' if not issues and static['body_power_overlap_mm3']<1e-5 else 'needs_revision','positions_mm':positions,'exact_checks':count,'issues':issues,'static':static,'conditions':['Power mechanism moves with the enclosure','Original center retainer, power-module hardware and actuator replaced','Latch catch modeled translated 2 mm inward; elastic beam shape not simulated','Own Mac reference omitted because supplied model disagrees with physically proven raised nose','Own unchanged BaseShoe and closure hardware travel with assembly; no new relative motion'],'limits':['Discrete positions only, not a continuous sweep','No full six-bay frame/cable/hand check','No strength, fatigue or printed tolerance qualification']}
(OUT/'motion-checks.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2),flush=True)
