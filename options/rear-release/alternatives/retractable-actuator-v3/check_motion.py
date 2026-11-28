"""Discrete CAD checks of V3 service motion; not physical/continuous qualification."""
from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'tools'))
from cad_runtime import Part,FreeCAD as A,load_entry
V=A.Vector
def read(n):s=Part.Shape();s.read(str(OUT/(n+'-draft.step')));return s
parts={n:read(n) for n in ['RearRetainer','RetentionLeaf','ServiceCarriage','PowerCartridge']}
def moved(s,x=0,y=0,z=0):q=s.copy();q.translate(V(x,y,z));return q
local=[];interlock=[]
for dz in range(9):
 c=moved(parts['ServiceCarriage'],z=-dz);p=moved(parts['PowerCartridge'],z=-dz)
 for n,a,b in [('carriage/gate',c,parts['RearRetainer']),('power/gate',p,parts['RearRetainer']),('carriage/power',c,p),('rest-latch/carriage',parts['RetentionLeaf'],c)]:
  v=a.common(b).Volume
  if v>1e-5:local.append({'drop_mm':dz,'pair':n,'overlap_mm3':v})
 interlock.append({'drop_mm':dz,'overlap_at_2mm_latch_release':round(c.common(moved(parts['RetentionLeaf'],x=2)).Volume,6)})
print('Local checks',local,'interlock',interlock,flush=True)
entries=json.loads((ROOT/'options/rear-release/assembly.json').read_text())
obstacles=[]
for e in entries:
 s=read('RevisedRearPortal') if e['name']=='RearServicePortal' else load_entry(e)
 s.translate(V(0,0,e['z_offset_mm']));obstacles.append((e,s))
phases=[('slide',0,0,float(d),0) for d in range(9)]
phases += [('rearward',0,float(y),8,2) for y in [0,1,2,4,6,8,12,16,20,25,35,45,65,85,110]]
phases += [('sideways',float(x),110,8,2) for x in [10,20,30,40,50,60]]
issues=[];checks=0;seen=set()
for row,zoff in [('Lower',-17.8),('Upper',137.775)]:
 omit={row+'_'+n for n in ['RearGate2','RearLever2','RearPivotModule2','ModuleScrew12','ModuleScrew22','ModuleNut12','ModuleNut22','PivotScrew2','PivotNut2','PivotLockNut2','RearGateScrew2_1','RearGateScrew2_2','RearGateNut2_1','RearGateNut2_2','MacBody2']}
 # Own device reference is known not to match reported physical raised-nose fit.
 omit.add(row+'_Module2_MacReference')
 for phase,dx,dy,drop,latchx in phases:
  for name,s in parts.items():
   pose_key=(row,name,dx+(latchx if name=='RetentionLeaf' else 0),dy,zoff-(drop if name in ['ServiceCarriage','PowerCartridge'] else 0))
   if pose_key in seen:continue
   seen.add(pose_key)
   q=moved(s,x=dx+(latchx if name=='RetentionLeaf' else 0),y=dy,z=zoff-(drop if name in ['ServiceCarriage','PowerCartridge'] else 0))
   for e,o in obstacles:
    if e['instance'] in omit or not q.BoundBox.intersect(o.BoundBox):continue
    checks+=1;v=q.common(o).Volume
    if v>1e-4:issues.append({'row':row,'phase':phase,'x':dx,'y':dy,'drop':drop,'part':name,'obstacle':e['instance'],'overlap_mm3':round(v,6)})
  print(row,phase,dx,dy,drop,'issues',len(issues),flush=True)
report={'status':'passed_sampled_motion' if not local and not issues else 'needs_revision','local_issues':local,'interlock_samples':interlock,'rack_exact_checks':checks,'rack_issues':issues,'rows':['Lower center bay','Upper center bay'],'samples_per_row':len(phases),'service_stroke_mm':8,'retainer_route_mm':{'rearward':110,'sideways':60},'limits':['Discrete rigid-body checks; no continuous sweep or FEA','Only center bay in each row; adjacent bays modeled as obstacles','Latch release modeled by rigid 2mm offset, not actual leaf deformation','Own supplied Mac reference omitted due known physical fit discrepancy','Cable plugs/slack, fingers, force, creep and fatigue unqualified','Slide position lock and guide assembly remain design details']}
(OUT/'motion-checks.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2),flush=True)
