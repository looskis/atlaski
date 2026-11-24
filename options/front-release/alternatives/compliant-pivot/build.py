"""PLA flexure-pivot prototype on the unchanged rear-portal interface.

Rigid arm poses use a small-angle constant-curvature flexure model, not FEA.
The supplied Mac reference conflicts with the reported physical button height.
"""
from pathlib import Path
import sys, json, math, hashlib, zipfile, xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[4]; sys.path.insert(0,str(ROOT/'tools'))
from cad_runtime import FreeCAD as A, Part, Mesh, load_entry
V=A.Vector; OUT=Path(__file__).resolve().parent; ALT=OUT.parent

def read(p): s=Part.Shape(); s.read(str(p)); return s

def box(x,y,z,dx,dy,dz): return Part.makeBox(dx,dy,dz,V(x,y,z))

def cyl(r,h,x,y,z,axis=(1,0,0)): return Part.makeCylinder(r,h,V(x,y,z),V(*axis))

def face_yz(x,pts):
    points=[V(x,y,z) for y,z in pts]
    return Part.Face(Part.makePolygon(points+[points[0]]))

def placement(e):
    p=e['placement']; return A.Placement(V(*p['translation']),A.Rotation(*p['quaternion']))

def overlap(a,b):
    a,b=a.BoundBox,b.BoundBox
    return all(getattr(a,k+'Max')>getattr(b,k+'Min')+1e-7 and getattr(b,k+'Max')>getattr(a,k+'Min')+1e-7 for k in 'XYZ')

# New small adapter: preserve the original cage-contact slab and both screw seats.
original=read(ROOT/'source/print-masters/front-PivotModule.brep'); original.translate(V(13,135,-12))
contact=original.common(box(13,141,-12,24,3,13))
plate=contact.fuse(box(18.5,144,-7,7,8,8))
plate=plate.cut(box(23.85,144,-5.65,1.75,8.02,5.3))
JY,JZ=148.,-3.
hole=cyl(1.6,15,15,JY,JZ)
plate=plate.cut(hole)
t=1.6/math.sqrt(2)
plate=plate.cut(face_yz(15,[(JY+t,JZ-t),(JY+1.6*math.sqrt(2),JZ),(JY+t,JZ+t)]).extrude(V(15,0,0)))
af=5.75; px=18.5; depth=2.67
pts=[(JY+af/math.sqrt(3)*math.cos(i*math.pi/3),JZ+af/math.sqrt(3)*math.sin(i*math.pi/3)) for i in range(6)]
plate=plate.cut(face_yz(px,pts).extrude(V(depth,0,0)).fuse(box(px,JY,JZ-af/2,depth,4.1,af)))
# Restore screwdriver access to both original cage screws.
for x in [18,32]: plate=plate.cut(cyl(3.1,30,x,144.001,-7.8,(0,1,0)))
plate=plate.removeSplitter()
assert contact.cut(plate).Volume<1e-6
# Fixed cartridge side, keyed tongue, and screw seat. The side X=28.5 is its print bed.
fixed=box(25.5,144,-7,3,8,9.2).fuse(box(24,145.5,-5.5,1.5,5,5))
fixed=fixed.fuse(box(25.5,151,-1,3,25,2)).fuse(box(21.5,146,1.2,7,4,1))
fixed=fixed.cut(hole).cut(Part.makeCone(3.06,1.6,1.46,V(28.5,JY,JZ),V(-1,0,0)))
# Preserve the forward dogleg and the new +1 mm contact; remove the former pivot and paddle.
raised=read(ALT/'raised-nose-lever/RaisedNoseLever-assembled.brep')
arm=raised.common(box(-100,-100,-100,300,233,300))
transition=face_yz(21.5,[(132,2.7),(134,2.7),(141,8.3),(169,8.3),(169,10.9),(140.25,10.9),(133.25,5.3),(132,5.3)]).extrude(V(7,0,0))
pad=box(16.5,164,8.3,12,12,2.6)
vertical=[e for e in pad.Edges if e.BoundBox.ZLength>2.599 and e.BoundBox.XLength<1e-6 and e.BoundBox.YLength<1e-6]
pad=pad.makeFillet(1.5,vertical)
arm=arm.fuse(transition).fuse(pad).removeSplitter()
# Short vertical leaf: compressive button/finger loads follow its length; motion is bending about X.
# Root transitions add material outside a uniform 0.8 mm web.
leaf=box(21.5,147.6,2.2,7,.8,6.1)
for z,top in [(2.2,False),(8.3,True)]:
    # Quarter-circle material fillets at both web faces (R0.6).
    for y,side in [(147.6,-1),(148.4,1)]:
        ya=y-.6 if side<0 else y
        za=z-.6 if top else z
        region=box(21.5,ya,za,7,.6,.6)
        center_y=y+side*.6; center_z=z-.6 if top else z+.6
        leaf=leaf.fuse(region.cut(cyl(.6,7.2,21.4,center_y,center_z)))
# Define nominal travel from the physical button estimate; no button force is assumed.
params=json.loads((ROOT/'source/parameters/front-release.json').read_text())
tip=V(*params['tip_mm']); tip.z+=1
pivot=V(25,148,5.25)
TIP_TRAVEL_MM=2.25
PREVIOUS_TIP_TRAVEL_MM=1.25

def angle_for_lift(travel):
    lo,hi=-.1,0.
    for _ in range(60):
        mid=(lo+hi)/2
        lift=(tip.y-pivot.y)*math.sin(mid)+(tip.z-pivot.z)*(math.cos(mid)-1)
        if lift>travel: lo=mid
        else: hi=mid
    return (lo+hi)/2

angle=angle_for_lift(TIP_TRAVEL_MM)
previous_angle=angle_for_lift(PREVIOUS_TIP_TRAVEL_MM)
# Lower only the stop to provide another millimetre at the button-contact tip.
stop_y=175.
def stop_height(a):
    return pivot.z+(stop_y-pivot.y)*math.tan(a)+(8.3-pivot.z)/math.cos(a)
stop_top=stop_height(angle)
previous_stop_top=stop_height(previous_angle)
fixed=fixed.fuse(box(23,173,1,5.5,2,stop_top-1)).removeSplitter()
cartridge=fixed.fuse(leaf).fuse(arm).removeSplitter()
previous_cartridge=cartridge.fuse(box(23,173,1,5.5,2,previous_stop_top-1)).removeSplitter()
removed=previous_cartridge.cut(cartridge)
assert cartridge.cut(previous_cartridge).Volume<1e-6
assert abs(removed.Volume-11*(previous_stop_top-stop_top))<1e-5
assert abs((tip.y-pivot.y)*math.sin(angle)+(tip.z-pivot.z)*(math.cos(angle)-1)-TIP_TRAVEL_MM)<1e-9
for name,s in [('Adapter',plate),('Cartridge',cartridge),('Arm',arm),('Fixed',fixed)]:
    assert s.isValid() and len(s.Solids)==1,(name,'invalid/disconnected',len(s.Solids))
assert cartridge.common(plate).Volume<1e-6
head_depth=(5.82-3)/2
screw=Part.makeCone(2.91,1.5,head_depth,V(28.35,JY,JZ),V(-1,0,0)).fuse(cyl(1.5,12-head_depth,28.35-head_depth,JY,JZ,(-1,0,0)))
af=5.45
pts=[(JY+af/math.sqrt(3)*math.cos(i*math.pi/3),JZ+af/math.sqrt(3)*math.sin(i*math.pi/3)) for i in range(6)]
nut=face_yz(18.7,pts).extrude(V(2.27,0,0)).cut(cyl(1.5,2.5,18.6,JY,JZ))
for s in [plate,cartridge]:
    for h in [screw,nut]: assert s.common(h).Volume<1e-6
# Export rest geometry, including separate semantic solids for inspection of moving and fixed portions.
for name,s in [('FlexureAdapter',plate),('FlexureCartridge',cartridge),('MovingArm',arm),('FixedFrame',fixed),('Leaf',leaf),('JointScrew',screw),('JointNut',nut)]:
    s.exportBrep(str(OUT/(name+'-assembled.brep')))
Part.makeCompound([plate,cartridge,screw,nut]).exportStep(str(OUT/'CompliantPivot-assembled.step'))
printing={}; part_checks={}
for name,s in [('FlexureAdapter',plate),('FlexureCartridge',cartridge)]:
    p=s.copy()
    if name=='FlexureAdapter': p.rotate(V(),V(1,0,0),90)
    else: p.rotate(V(),V(0,1,0),90)
    b=p.BoundBox; p.translate(V(-b.XMin,-b.YMin,-b.ZMin))
    p.exportBrep(str(OUT/(name+'-print.brep'))); p.exportStep(str(OUT/(name+'.step')))
    vv,tt=p.tessellate(.025); m=Mesh.Mesh([[vv[i] for i in t] for t in tt])
    assert m.isSolid() and m.countComponents()==1 and not m.hasSelfIntersections()
    m.write(str(OUT/(name+'.stl'))); printing[name]=m
    q=read(OUT/(name+'.step')); assert q.isValid() and len(q.Solids)==1 and abs(q.Volume-p.Volume)/p.Volume<1e-6
    part_checks[name]={'dimensions_mm':[p.BoundBox.XLength,p.BoundBox.YLength,p.BoundBox.ZLength], 'bed_contact_mm2':sum(f.Area for f in p.Faces if f.BoundBox.ZLength<1e-7 and abs(f.CenterOfMass.z)<1e-7)}
print('Prototype geometry exported.',flush=True)
# Rigid moving-arm travel and fixed-frame clearances. Leaf bending is approximate, not an FEA result.
local=[]
for i in range(41):
    a=angle*i/40; q=arm.copy(); q.rotate(pivot,V(1,0,0),math.degrees(a))
    for name,s in [('fixed',fixed),('adapter',plate),('screw',screw),('nut',nut)]:
        vol=q.common(s).Volume; local.append({'pose':i,'obstacle':name,'volume_mm3':vol})
        assert vol<1e-5,local[-1]
# Cartridge is fitted after the adapter; it slides along the open guide toward the cage.
for dy in [35,20,10,5,2,1,.5,0]:
    q=cartridge.copy(); q.translate(V(0,dy,0)); assert q.common(plate).Volume<1e-5,('insertion',dy)
# Compare against populated rack. Replace the old module, lever, pivot screw and two pivot nuts.
entries=json.loads((ROOT/'options/front-release/assembly.json').read_text()); mods=[e for e in entries if e.get('part_id')=='front-PivotModule']
obstacles=[]
for e in entries:
    q=load_entry(e); q.translate(V(0,0,e['z_offset_mm'])); obstacles.append((e,q))
violations=[]; reference=[]; exact=0
for i in range(41):
    moving=arm.copy(); moving.rotate(pivot,V(1,0,0),math.degrees(angle*i/40))
    group=Part.makeCompound([plate,fixed,leaf,moving,screw,nut]); group.translate(V(-13,-135,12))
    for e in mods:
        prefix=e['instance'].split('_')[0]+'_'; bay=e['name'][-1]
        omit={prefix+n+bay for n in ['PivotModule','Lever','PivotScrew','PivotNut','PivotLockNut']}
        w=group.copy(); w.Placement=placement(e).multiply(w.Placement); w.translate(V(0,0,e['z_offset_mm']))
        for o,s in obstacles:
            if o['instance'] in omit or not overlap(w,s): continue
            exact+=1; volume=w.common(s).Volume
            if volume>1e-5:
                item={'pose':i,'bay':e['instance'],'obstacle':o['instance'],'intersection_mm3':volume}
                (reference if 'MacReference' in o['instance'] else violations).append(item)
print('Rack sweep finished.',flush=True)
report={'status':'prototype_geometry_checks_only' if not violations else 'needs_geometry_revision','material_intent':'PLA; not physically qualified','parts':part_checks,'leaf':{'web_mm':.8,'width_mm':7.,'root_to_arm_length_mm':6.1,'root_fillet_radius_mm':.6,'thin_span_mm':4.9,'nominal_constant_curvature_strain_percent':100*.8*abs(angle)/(2*6.1),'short_span_rotation_strain_estimate_percent':100*.8*abs(angle)/(2*4.9),'warning':'Small-angle screening estimates only; no force, fatigue, creep or stress-concentration qualification.'},'virtual_pivot_mm':list(pivot),'nominal_angle_deg':math.degrees(angle),'nominal_tip_lift_mm':TIP_TRAVEL_MM,'previous_tip_lift_mm':PREVIOUS_TIP_TRAVEL_MM,'extra_tip_travel_mm':TIP_TRAVEL_MM-PREVIOUS_TIP_TRAVEL_MM,'stop_lowered_mm':previous_stop_top-stop_top,'only_geometry_change':'Lower cartridge stop; moving arm, raised nose, leaf and adapter unchanged','nose_increase_mm':1.,'stop_top_mm':stop_top,'hardware':'Two existing M3x8 cage screws; one M3x12 static cartridge screw and one measured M3 nut. No pivot screw or pivot nuts.','local_motion_poses':41,'rack_exact_checks':exact,'rack_violations':violations,'reference_device_intersections':reference,'physical_fit_validated':False,'reference_button_clearance_validated':False,'note':'The user reports the previous lever short by 1 mm. The unchanged reference predicts preload with the raised nose; confirm complete release physically. Leaf deformation and insertion through the full rack are not qualified.'}
(OUT/'checks.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='reference_device_intersections'},indent=2),flush=True)
assert not violations, 'Rack interference; inspect checks.json before printing.'
# Two objects on one 270 mm unsliced trial plate.
NS='http://schemas.microsoft.com/3dmanufacturing/core/2015/02'; ET.register_namespace('',NS)
def node(p,n,a=None): return ET.SubElement(p,'{'+NS+'}'+n,a or {})
model=ET.Element('{'+NS+'}model',{'unit':'millimeter'}); node(model,'metadata',{'name':'Title'}).text='Atlaski / PLA compliant pivot / 2.25 mm tip travel / fit trial'
res=node(model,'resources'); build=node(model,'build')
for idx,(name,m) in enumerate(printing.items(),1):
    o=node(res,'object',{'id':str(idx),'type':'model','name':name}); mesh=node(o,'mesh'); vs=node(mesh,'vertices'); ts=node(mesh,'triangles'); vv,tt=m.Topology
    for v in vv: node(vs,'vertex',{'x':str(v.x+(100 if idx==1 else 138)),'y':str(v.y+105),'z':str(v.z)})
    for t in tt: node(ts,'triangle',dict(zip(['v1','v2','v3'],map(str,t))))
    node(build,'item',{'objectid':str(idx)})
with zipfile.ZipFile(OUT/'CompliantPivot-one-fit-trial-unsliced.3mf','w',zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml','<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
    z.writestr('_rels/.rels','<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    z.writestr('3D/3dmodel.model',ET.tostring(model,encoding='utf-8',xml_declaration=True))

# Also supply only the revised cartridge for users who already printed the adapter.
with zipfile.ZipFile(OUT/'CompliantPivot-one-fit-trial-unsliced.3mf') as source:
    package={name:source.read(name) for name in source.namelist()}
res.remove(list(res)[0]); build.remove(list(build)[0])
model.find('{'+NS+'}metadata').text='Atlaski / compliant cartridge only / 2.25 mm tip travel'
package['3D/3dmodel.model']=ET.tostring(model,encoding='utf-8',xml_declaration=True)
with zipfile.ZipFile(OUT/'FlexureCartridge-travel2p25-one-unsliced.3mf','w',zipfile.ZIP_DEFLATED) as target:
    for name,data in package.items(): target.writestr(name,data)
