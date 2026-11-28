"""V3 review CAD: separate retainer with a downward service slide and latch interlock."""
from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'tools'))
from cad_runtime import FreeCAD as A,Part,load_entry
V=A.Vector
E={e['name']:e for e in json.loads((ROOT/'source/assemblies/rear-release.json').read_text())}
v2=OUT.parent/'integrated-service-tail-v2';working=ROOT/'options/front-release/alternatives/compliant-pivot'
def read(p):s=Part.Shape();s.read(str(p));return s
def box(x,y,z,dx,dy,dz):return Part.makeBox(dx,dy,dz,V(x,y,z))
def xy(pts,z,h):
    p=[V(x,y,z) for x,y in pts];return Part.Face(Part.makePolygon(p+[p[0]])).extrude(V(0,0,h))
def world(s):
    q=s.copy();q.Placement=A.Placement(V(102.4,0,186.2875),A.Rotation(V(0,1,0),90)).multiply(q.Placement);return q
power=read(v2/'PowerCartridge-draft.step')
adapter=world(read(working/'FlexureAdapter-assembled.brep'))
# Preserve only the tested cartridge capture; replace its fixed mounting plate.
capture=adapter.common(box(-100,144.01,-100,300,100,400))
carrier=box(93.7,149.3,150,1.4,2.7,24)
carrier=carrier.fuse(box(93.7,149.3,165.2,2.3,2.5,2))
carrier=carrier.fuse(capture)
# Service thumb pad and slim interlock spine move with the carriage.
carrier=carrier.fuse(box(95.1,149.3,169,11.4,2.5,3))
carrier=carrier.fuse(box(95.7,151.8,169,7,6.2,3))
carrier=carrier.fuse(box(104.9,149.3,120,1.6,2.5,52))
carrier=carrier.fuse(box(100,149.3,120,6.5,2.5,4)).removeSplitter()
# Separate C-retainer. No bridges or unions to either original enclosure half.
gate=load_entry(E['RearGate2'])
for z in [51.2875,194.2875]:gate=gate.fuse(Part.makeCylinder(3.1,3,V(129,141,z),V(0,1,0)))
# Remove obsolete actuator mounting boss and open the latch slot.
gate=gate.cut(box(95.15,143.75,139,8,12,37))
gate=gate.cut(box(94,140.9,89,7.2,8.1,39))
gate=gate.fuse(box(94,141,85,7,6,4))
gate=gate.fuse(box(94,141,128,9,8,2))
gate=gate.fuse(box(102,146.5,124,2,2.4,6))
# Fixed C-section vertical guide, outboard of the power flexure.
rail=box(91.2,143.8,140,2.2,10.5,36.3)
rail=rail.fuse(box(93.4,147,140,2,2,36.3))
rail=rail.fuse(box(93.4,152.3,140,2,2,36.3))
rail=rail.fuse(box(93.4,149,174.3,2,3.3,2))
rail=rail.fuse(box(93.4,149,140,2,3.3,1.7))
gate=gate.fuse(rail).removeSplitter()
root=box(95,141.5,85.5,5.5,5,3.5)
leaf=box(98.3,143.5,89,1.2,3,35)
hook=xy([(98.3,142.2),(99.5,142.2),(99.5,146.5),(98.3,146.5),(98.3,144.7),(96.4,144.7)],120,4)
pad=box(96.4,148,116,3.1,5,11).fuse(box(98.3,146.5,116,1.2,1.5,8))
latch=leaf.fuse(hook).fuse(pad).removeSplitter()
gate=gate.fuse(root).removeSplitter()
# The original forward hook touched a divider. Catch behind the portal instead.
keeper=box(90.1,140.8,119.7,5.7,6.7,4.6).fuse(box(95.8,145,119.7,2.1,2.5,4.6))
portal=load_entry(E['RearServicePortal']).fuse(keeper).removeSplitter()
gate=gate.cut(box(90.05,140.7,119.4,8.15,7.1,5.2))
gate=gate.fuse(box(90.5,147.8,115,3.4,3,14))
gate=gate.fuse(box(90.5,143.5,115,3.4,7.3,3))
gate=gate.fuse(box(90.5,143.5,126,3.4,7.3,3)).removeSplitter()
parts={'RearRetainer':gate,'RetentionLeaf':latch,'ServiceCarriage':carrier,'PowerCartridge':power,'RevisedRearPortal':portal}
report={'status':'review-CAD-not-print-ready','service_stroke_mm':8,'front_facade_changed':False,'enclosure_changed':False,'parts':{},'pending':['Positive operating/service position lock','Guide end-cap assembly method','Root radii and printing orientation','Physical Mac clearance, cable handling, forces and fatigue']}
scene=[]
def mesh(n,s,role):
    vv,tt=s.tessellate(.25);scene.append({'name':n,'role':role,'vertices':[[round(v.x,3),round(v.y,3),round(v.z,3)] for v in vv],'triangles':tt})
for n,s in parts.items():
    report['parts'][n]={'valid':s.isValid(),'solids':len(s.Solids)}
    s.exportStep(str(OUT/(n+'-draft.step')))
    mesh(n,s,{'RearRetainer':'gate','RetentionLeaf':'latch','ServiceCarriage':'carriage','PowerCartridge':'power','RevisedRearPortal':'portal'}[n])
for n in ['PowerArm','PowerFixed','PowerLeaf']:mesh(n,read(v2/(n+'-world.brep')),'power-segment')
for n in ['JointScrew','JointNut']:mesh(n,world(read(working/(n+'-assembled.brep'))),'slide-hardware')
for n in ['Module2_BaseShoe','Module2_RetainingFrame']:mesh(n,load_entry(E[n]),'enclosure')
for i in [1,3]:
    mesh('NeighborGate'+str(i),load_entry(E['RearGate'+str(i)]),'neighbor')
    mesh('NeighborPower'+str(i),load_entry(E['RearLever'+str(i)]),'neighbor')
for i in [1,2,3]:mesh('MacEnvelope'+str(i),box(32.565+70*(i-1),.05,59.5,43.09,127.07,127.07),'device' if i!=2 else 'center-device')
doc=A.newDocument('RetractableRearActuatorV3')
for n,s in parts.items():o=doc.addObject('PartDesign::Feature',n);o.Shape=s
doc.recompute();doc.saveAs(str(OUT/'RetractableRearActuatorV3.FCStd'))
Part.makeCompound(list(parts.values())).exportStep(str(OUT/'RetractableRearActuatorV3-draft.step'))
(OUT/'scene.json').write_text(json.dumps(scene,separators=(',',':')))
(OUT/'checks.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2),flush=True)
