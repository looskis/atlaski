"""Concept V2: both compliant controls travel with the removable Mac enclosure."""
from pathlib import Path
import sys,json,math
ROOT=Path(__file__).resolve().parents[4]; OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'tools'))
from cad_runtime import FreeCAD as A,Part,load_entry
V=A.Vector
E={e['name']:e for e in json.loads((ROOT/'source/assemblies/rear-release.json').read_text())}
old=ROOT/'options/front-release/alternatives/compliant-pivot'
def read(path): s=Part.Shape();s.read(str(path));return s
def box(x,y,z,dx,dy,dz):return Part.makeBox(dx,dy,dz,V(x,y,z))
def xy(points,z,h):
    v=[V(x,y,z) for x,y in points];return Part.Face(Part.makePolygon(v+[v[0]])).extrude(V(0,0,h))
def world(s):
    q=s.copy();q.Placement=A.Placement(V(102.4,0,186.2875),A.Rotation(V(0,1,0),90)).multiply(q.Placement);return q
# Keep the working contact nose and short power leaf. Reduce rear overhang by 10 mm.
arm=read(old/'MovingArm-assembled.brep').common(box(-100,-100,-100,300,264,300))
pad=box(16.5,154,8.3,12,12,2.6)
edges=[e for e in pad.Edges if e.BoundBox.ZLength>2.59 and e.BoundBox.XLength<1e-7 and e.BoundBox.YLength<1e-7]
pad=pad.makeFillet(1.5,edges)
arm=arm.fuse(pad).removeSplitter()
fixed=read(old/'FixedFrame-assembled.brep').common(box(-100,-100,-100,300,266,300))
angle=math.radians(json.loads((old/'checks.json').read_text())['nominal_angle_deg'])
stop_y=166.;stop_top=5.25+(stop_y-148)*math.tan(angle)+(8.3-5.25)/math.cos(angle)
fixed=fixed.fuse(box(23,164,1,5.5,2,stop_top-1)).removeSplitter()
leaf=read(old/'Leaf-assembled.brep')
power=fixed.fuse(leaf).fuse(arm).removeSplitter()
# Enclosure closure half gains a rear C-shaped extension. Two corner bridges
# join its rear edge to the existing rear-retainer lips without entering the device envelope.
tail=load_entry(E['RearGate2'])
for z in [51.2875,194.2875]:tail=tail.fuse(Part.makeCylinder(3.1,3,V(129,141,z),V(0,1,0)))
tail=tail.fuse(box(146,128,61,12,5.5,5)).fuse(box(146,131.2,55.2875,12,3,10.7125))
tail=tail.fuse(box(146,128,179,12,5.5,5)).fuse(box(146,131.2,179,12,3,11.2875))
tail=tail.fuse(load_entry(E['Module2_RetainingFrame']))
tail=tail.fuse(world(read(old/'FlexureAdapter-assembled.brep')))
# Recessed vertical latch; its small rear paddle is squeezed inward (+X).
tail=tail.cut(box(94,140.9,89,7.2,8.1,39))
tail=tail.fuse(box(94,141,85,7,6,4))
tail=tail.fuse(box(94,141,128,10.5,12,2))
tail=tail.fuse(box(102,146.5,118,2.5,6.5,12)).removeSplitter()
latchroot=box(95,141.5,85.5,5.5,5,3.5)
latchleaf=box(98.3,143.5,89,1.2,3,35)
hook=xy([(98.3,132.2),(99.5,132.2),(99.5,146.5),(98.3,146.5),(98.3,134.7),(96.4,134.7)],120,4)
latchpad=box(96.4,146.5,116,3.1,6.5,11)
latch=latchroot.fuse(latchleaf).fuse(hook).fuse(latchpad).removeSplitter()
# Root is part of the printed enclosure extension; leaf may later become a replaceable insert.
tail=tail.fuse(latchroot).removeSplitter()
# Remove the obsolete rigid-pivot boss where it conflicts with the carried flexure base.
tail=tail.cut(box(95.15,143.75,157.5,7.1,4.0,5.05)).removeSplitter()
tail=tail.fuse(world(read(old/'FlexureAdapter-assembled.brep'))).removeSplitter()
moving_latch=latch.cut(latchroot).removeSplitter()
parts={'EnclosureWithRearTail':tail,'RetentionLeaf':moving_latch,'PowerCartridge':world(power)}
scene=[]
def mesh(n,s,role):
    vv,tt=s.tessellate(.25);scene.append({'name':n,'role':role,'vertices':[[round(v.x,3),round(v.y,3),round(v.z,3)] for v in vv],'triangles':tt})
checks={'status':'concept-v2-not-print-ready','design':'enclosure-mounted controls travel with the Mac','front_facade_changed':False,'power_rear_extent_mm':166,'previous_power_rear_extent_mm':176,'power_tip_travel_target_mm':2.25,'power_force_measured':False,'latch_deflection_target_mm':2.,'latch_leaf_mm':{'length':35,'thickness':1.2,'width':3},'parts':{}}
for n,s in parts.items():
    checks['parts'][n]={'valid':s.isValid(),'solids':len(s.Solids)}
    assert s.isValid() and len(s.Solids)==1, (n,checks['parts'][n])
    s.exportStep(str(OUT/(n+'-draft.step')))
    mesh(n,s,{'EnclosureWithRearTail':'tail','RetentionLeaf':'latch','PowerCartridge':'power'}[n])
# Include semantic segments for animating the actual power leaf/arm independently.
for n,s in [('PowerArm',arm),('PowerFixed',fixed),('PowerLeaf',leaf)]:
    world(s).exportBrep(str(OUT/(n+'-world.brep')))
    mesh(n,world(s),'power-segment')
for n in ['JointScrew','JointNut']:mesh(n,world(read(old/(n+'-assembled.brep'))),'moving-hardware')
mesh('MovingBaseShoe',load_entry(E['Module2_BaseShoe']),'shoe')
mesh('RearPortal',load_entry(E['RearServicePortal']),'portal')
for i in [1,3]:
    mesh('NeighborGate'+str(i),load_entry(E['RearGate'+str(i)]),'neighbor')
    mesh('NeighborPower'+str(i),load_entry(E['RearLever'+str(i)]),'neighbor')
for i in [1,2,3]:
    # Context envelope has no port/button geometry and is not used for collision checks.
    mesh('MacEnvelope'+str(i),box(32.565+70*(i-1),.05,59.5,43.09,127.07,127.07),'moving-device' if i==2 else 'device')
doc=A.newDocument('IntegratedRearServiceV2')
for n,s in parts.items():o=doc.addObject('PartDesign::Feature',n);o.Shape=s
doc.recompute();doc.saveAs(str(OUT/'IntegratedRearServiceV2.FCStd'))
Part.makeCompound(list(parts.values())).exportStep(str(OUT/'IntegratedRearServiceV2-draft.step'))
(OUT/'scene.json').write_text(json.dumps(scene,separators=(',',':')))
(OUT/'checks.json').write_text(json.dumps(checks,indent=2)+'\n')
print(json.dumps(checks,indent=2),flush=True)
