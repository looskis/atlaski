"""Rear-only latch layout for visual review, NOT a printable/qualified release."""
import sys, json, math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'tools'))
from cad_runtime import FreeCAD as A, Part, load_entry
V=A.Vector
entries={e['name']:e for e in json.loads((ROOT/'source/assemblies/rear-release.json').read_text())}
def box(x,y,z,dx,dy,dz): return Part.makeBox(dx,dy,dz,V(x,y,z))
def yz(x,points,width):
    vs=[V(x,y,z) for y,z in points]
    return Part.Face(Part.makePolygon(vs+[vs[0]])).extrude(V(width,0,0))
def hole_y(x,y,z,r,length): return Part.makeCylinder(r,length,V(x,y,z),V(0,1,0))
cx=129.; top=194.2875; low=51.2875
gate=load_entry(entries['RearGate2'])
# Clear the old screw positions for fixed receivers; preserve the inner lips.
gate=gate.cut(box(cx-10,140.9,189.8,20,7,9))
gate=gate.cut(box(cx-10,140.9,47.0,20,7,8.0))
# Rigid cartridge support and lateral clamp ears, behind the gate's top arm.
root=box(cx-9,143.8,186.8,18,7.2,2.0)
root=root.fuse(box(cx-9,145,188.8,2.8,6,3.6)).fuse(box(cx+6.2,145,188.8,2.8,6,3.6))
# Backed stop under the paddle; separate from the working leaf.
stop=box(cx+8.5,144,182.5,3,43,2).fuse(box(cx+8.5,144,182.5,3,4,6.5))
stop=stop.fuse(box(cx+1,185,182.5,10.5,2,2))
gate=gate.fuse(root).fuse(stop)
# Lower tongue enters an upward-open receiver. It has 11 mm of rearward travel.
tongue=box(cx-6,143.8,55.0,12,10,2.8).fuse(box(cx-6,151,50.8,12,3,7))
gate=gate.fuse(tongue).removeSplitter()
# Upper receiver: fixed to the existing top screw hole, with a rearward bridge.
keeper=box(cx-8,141,190.3,16,4,11.3)
keeper=keeper.fuse(box(cx-8,145,198.6,16,33.3,3))
keeper=keeper.fuse(box(cx-8,175.3,194.5,16,3,7.1))
keeper=keeper.cut(hole_y(cx,140.9,top,1.7,4.2)).removeSplitter()
# Lower receiver: original lower hole, open at the top and extending rearwards.
shoe=box(cx-8.5,141,47.2875,17,4,7.7)
shoe=shoe.fuse(box(cx-8.5,145,48.0,17,23,2.5))
shoe=shoe.fuse(box(cx-8.5,145,50.5,2.2,23,4.3))
shoe=shoe.fuse(box(cx+6.3,145,50.5,2.2,23,4.3))
shoe=shoe.fuse(box(cx-8.5,165,50.5,17,3,4.3))
shoe=shoe.cut(hole_y(cx,140.9,low,1.7,4.2)).removeSplitter()
# Candidate cartridge: its side capture/final fastening remains to be detailed.
leafroot=box(cx-6,145.2,188.85,12,4.8,3.2)
leaf=box(cx-6,150,188.85,12,25,1.2)
hook=yz(cx-6,[(171,190.05),(175,196),(175,188.85),(171,188.85)],12)
pad=box(cx-8,175,188.85,16,12,1.8)
for y in [179,182,185]: pad=pad.fuse(box(cx-6,y,190.65,12,.6,.35))
spring=leafroot.fuse(leaf).fuse(hook).fuse(pad).removeSplitter()
parts={'RetainerDraft':gate,'SpringCartridgeDraft':spring,'TopKeeperDraft':keeper,'LowerReceiverDraft':shoe}
checks={'status':'visual-design-draft-not-for-printing','parts':{},'nominal_leaf_mm':{'length':25,'width':12,'thickness':1.2,'proposed_tip_deflection':2.3},'limitations':['Root attachment and fillets provisional','No full installation/removal sweep','No fatigue or retention load qualification','Existing power lever must be released separately','Lower receiver release requires rearward movement then lift; cassette clearance not verified']}
for name,s in parts.items():
    checks['parts'][name]={'valid':s.isValid(),'solids':len(s.Solids)}
    assert s.isValid() and len(s.Solids)==1, (name,checks['parts'][name])
    s.exportStep(str(OUT/(name+'.step')))
checks['static_pair_overlaps_mm3']={}
for i,(na,sa) in enumerate(parts.items()):
    for nb,sb in list(parts.items())[i+1:]: checks['static_pair_overlaps_mm3'][na+' / '+nb]=round(sa.common(sb).Volume,6)
doc=A.newDocument('RearLatchConcept')
for name,s in parts.items(): o=doc.addObject('PartDesign::Feature',name);o.Shape=s
doc.recompute();doc.saveAs(str(OUT/'RearLatchConcept.FCStd'))
Part.makeCompound(list(parts.values())).exportStep(str(OUT/'RearLatchConcept.step'))
# Mesh scene uses original fixed portal and neighboring assemblies as context.
scene=[]
def mesh(name,shape,role):
    verts,tris=shape.tessellate(.20)
    scene.append({'name':name,'role':role,'vertices':[[round(p.x,3),round(p.y,3),round(p.z,3)] for p in verts],'triangles':tris})
for name,s in parts.items(): mesh(name,s,'spring' if name.startswith('Spring') else 'keeper' if name.startswith(('Top','Lower')) else 'gate')
mesh('FixedRearPortal',load_entry(entries['RearServicePortal']),'portal')
for i in [1,3]: mesh('NeighborRetainer'+str(i),load_entry(entries['RearGate'+str(i)]),'neighbor')
for i in [1,2,3]:
    for prefix in ['RearPivotModule','RearLever']:
        mesh(prefix+str(i),load_entry(entries[prefix+str(i)]),'actuator')
    # Explicit simplified device envelope, not a new device reference.
    mesh('SimplifiedCassette'+str(i),box(32.565+(i-1)*70,4,59.5,43.1,127.07,127.07),'device')
for z in [top,low]:
    screw=hole_y(cx,136,z,1.5,9).fuse(hole_y(cx,145,z,2.7,1.5))
    mesh('FixedMountScrew'+str(z),screw,'hardware')
(OUT/'scene.json').write_text(json.dumps(scene,separators=(',',':')))
(OUT/'checks.json').write_text(json.dumps(checks,indent=2)+'\n')
print(json.dumps(checks,indent=2))
