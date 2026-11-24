"""Two separately flat-printed pieces for the unchanged front-release rear portal."""
from pathlib import Path
import sys,json,math,hashlib,zipfile,xml.etree.ElementTree as E
ROOT=Path(__file__).resolve().parents[4];sys.path.insert(0,str(ROOT/'tools'))
from cad_runtime import FreeCAD as A,Part,Mesh,load_entry
V=A.Vector;OUT=Path(__file__).resolve().parent
D=json.loads((ROOT/'source/parameters/front-release.json').read_text())
def box(x,y,z,dx,dy,dz):return Part.makeBox(dx,dy,dz,V(x,y,z))
def cyl(r,length,x,y,z,axis=(1,0,0)):return Part.makeCylinder(r,length,V(x,y,z),V(*axis))
old=Part.Shape();old.read(str(ROOT/'source/print-masters/front-PivotModule.brep'));old.translate(V(13,135,-12))
# Plate preserves both existing M3x8 attachment holes and countersinks.
notch=box(17.85,140.9,-1.15,3.3,3.2,2.3)
plate_contact=old.common(box(13,141,-12,24,3,13)).cut(notch)
plate=plate_contact.copy()
keyblock=box(21,144,-7,7,8,8)
# Open-ended guide channel: prints from its root, with no enclosed channel roof.
keyblock=keyblock.cut(box(20.9,143.99,-5.65,1.75,8.02,5.3))
plate=plate.fuse(keyblock)
# Side cheek lies flat on X=18. Pivot bore/countersink are inherited unchanged.
ear=old.common(box(18,135,1,3,8,8.8))
stop_top=old.common(box(23,158,1,4,2,3)).BoundBox.ZMax
cheek=ear.fuse(box(18,135,-1,3,25,2)).fuse(box(18,144,-7,3,8,8))
cheek=cheek.fuse(box(18,156,-3,9,4,stop_top+3))
cheek=cheek.fuse(box(21,145.5,-5.5,1.5,5,5))
# One extra M3x12 screw clamps the keyed joint; the nut is loaded from the rear.
JY,JZ=148.,-3.;hole=cyl(1.6,14,17.9,JY,JZ)
seat=Part.makeCone(3.06,1.6,1.46,V(18,JY,JZ),V(1,0,0))
cheek=cheek.cut(hole.fuse(seat));plate=plate.cut(hole)
# Adapter prints along +Y. A 45-degree teardrop roof removes its horizontal-hole bridge.
t=1.6/math.sqrt(2)
pts=[V(17.9,y,z) for y,z in [(JY+t,JZ-t),(JY+1.6*math.sqrt(2),JZ),(JY+t,JZ+t)]]
plate=plate.cut(Part.Face(Part.makePolygon(pts+[pts[0]])).extrude(V(14,0,0)))
af=5.75;px=25.33;depth=2.67
pts=[V(px,JY+af/math.sqrt(3)*math.cos(i*math.pi/3),JZ+af/math.sqrt(3)*math.sin(i*math.pi/3)) for i in range(6)]
pocket=Part.Face(Part.makePolygon(pts+[pts[0]])).extrude(V(depth,0,0))
entry=box(px,JY,JZ-af/2,depth,4.1,af)
plate=plate.cut(pocket.fuse(entry)).removeSplitter();cheek=cheek.removeSplitter()
# Exact measured added hardware, without cosmetic screw threads.
head_depth=(5.82-3)/2;screw=Part.makeCone(2.91,1.5,head_depth,V(18.15,JY,JZ),V(1,0,0)).fuse(cyl(1.5,12-head_depth,18.15+head_depth,JY,JZ))
af=5.45;nx=25.53
pts=[V(nx,JY+af/math.sqrt(3)*math.cos(i*math.pi/3),JZ+af/math.sqrt(3)*math.sin(i*math.pi/3)) for i in range(6)]
nut=Part.Face(Part.makePolygon(pts+[pts[0]])).extrude(V(2.27,0,0)).cut(cyl(1.5,2.5,nx-.1,JY,JZ))
parts={'AdapterPlate':plate,'PivotCheek':cheek};hardware={'JointScrew':screw,'JointNut':nut}
for name,q in parts.items():assert q.isValid() and len(q.Solids)==1,name
assert plate.common(cheek).Volume<1e-7
for q in parts.values():
 for h in hardware.values():assert q.common(h).Volume<1e-6
# Attachment contact geometry, original pivot and original stop contact are intact.
assert plate_contact.cut(plate).Volume<1e-7
assert ear.cut(cheek).Volume<1e-7
assert old.common(box(23,158,1,4,2,3)).cut(cheek).Volume<1e-7
# Save actual assembly coordinates and individually oriented print solids.
printing={};part_report={}
for name,q in parts.items():
 q.exportBrep(str(OUT/(name+'-assembled.brep')))
 p=q.copy()
 if name=='AdapterPlate':p.rotate(V(),V(1,0,0),90)
 else:p.rotate(V(),V(0,1,0),-90)
 b=p.BoundBox;p.translate(V(-b.XMin,-b.YMin,-b.ZMin))
 p.exportBrep(str(OUT/(name+'-print.brep')));p.exportStep(str(OUT/(name+'.step')))
 vv,tt=p.tessellate(.025);m=Mesh.Mesh([[vv[k] for k in t] for t in tt]);assert m.isSolid() and m.countComponents()==1 and not m.hasSelfIntersections()
 m.write(str(OUT/(name+'.stl')));printing[name]=(p,vv,tt)
 contact=sum(f.Area for f in p.Faces if f.BoundBox.ZLength<1e-7 and abs(f.CenterOfMass.z)<1e-7)
 part_report[name]={'dimensions_mm':[p.BoundBox.XLength,p.BoundBox.YLength,p.BoundBox.ZLength],'bed_contact_mm2':contact,'volume_mm3':p.Volume}
for name,q in hardware.items():q.exportBrep(str(OUT/(name+'-assembled.brep')))
Part.makeCompound(list(parts.values())+list(hardware.values())).exportStep(str(OUT/'TwoPiecePivot-assembled.step'))
# Test added geometry/hardware against all six populated bays and frame/network objects.
entries=json.loads((ROOT/'options/front-release/assembly.json').read_text());mods=[e for e in entries if e.get('part_id')=='front-PivotModule']
new=plate.fuse(cheek);extra=new.cut(old).fuse(screw).fuse(nut);extra.translate(V(-13,-135,12))
checks=[];broad_count=0
def overlap(a,b):
 a=a.BoundBox;b=b.BoundBox
 return a.XMax>b.XMin+1e-7 and b.XMax>a.XMin+1e-7 and a.YMax>b.YMin+1e-7 and b.YMax>a.YMin+1e-7 and a.ZMax>b.ZMin+1e-7 and b.ZMax>a.ZMin+1e-7
shapes=[]
for e in entries:
 q=load_entry(e);q.translate(V(0,0,e['z_offset_mm']));shapes.append((e,q))
for e in mods:
 p=e['placement'];pl=A.Placement(V(*p['translation']),A.Rotation(*p['quaternion']));q=extra.copy();q.Placement=pl.multiply(q.Placement);q.translate(V(0,0,e['z_offset_mm']))
 for o,s in shapes:
  if o['instance']==e['instance']:continue
  broad_count+=1
  if not overlap(q,s):continue
  volume=q.common(s).Volume;checks.append({'module':e['instance'],'obstacle':o['instance'],'volume_mm3':volume});assert volume<1e-5,checks[-1]
# Original lever, pivot hardware and functional travel stay fixed.
row=json.loads((ROOT/'source/assemblies/front-release.json').read_text())
def pl(e):return A.Placement(V(*e['placement']['translation']),A.Rotation(*e['placement']['quaternion']))
me=next(e for e in row if e['name']=='PivotModule1');le=next(e for e in row if e['name']=='Lever1')
lever=Part.Shape();lever.read(str(ROOT/le['master']));lever.Placement=pl(me).inverse().multiply(pl(le)).multiply(lever.Placement);lever.translate(V(13,135,-12))
sweep=[]
for i in range(41):
 angle=D['angle_degrees']*i/40;q=lever.copy();q.rotate(V(25,139,6),V(1,0,0),angle)
 for name,ob in {**parts,**hardware}.items():
  vol=q.common(ob).Volume;assert vol<1e-5,(name,angle,vol)
 sweep.append({'angle_deg':angle,'intersection_mm3':0})
lever.exportBrep(str(OUT/'ExistingLever-assembled.brep'))
# Plate is installed first; cheek then slides forward from the rear along the open guide channel.
assembly_path=[]
for dy in [35,20,10,5,2,1,.5,.1,0]:
 q=cheek.copy();q.translate(V(0,dy,0));v=q.common(plate).Volume
 assert v<1e-7,('key insertion',dy,v);assembly_path.append({'rearward_y_offset_mm':dy,'collision_mm3':v})
# Existing mounting screws must be tightened before fitting the cheek.
for x in [18,32]:
 tool=cyl(3.1,30,x,144.01,-7.8,(0,1,0));assert tool.common(plate).Volume<1e-6,('plate mounting access',x)
# Side driver access to extra M3 screw while assembled.
assert cyl(1.4,20,-2,JY,JZ).common(new).Volume<1e-7
# Standard 3MF: one pair for the first fit, three pairs for one Mac row.
NS='http://schemas.microsoft.com/3dmanufacturing/core/2015/02';E.register_namespace('',NS)
def node(p,n,a=None):return E.SubElement(p,'{'+NS+'}'+n,a or {})
for count in [1,3]:
 model=E.Element('{'+NS+'}model',{'unit':'millimeter'});node(model,'metadata',{'name':'Title'}).text='Atlaski / two-piece front-release pivot / '+str(count)+' set(s)'
 resources=node(model,'resources');build=node(model,'build');idx=0
 for copy in range(count):
  for partidx,(name,(p,vv,tt)) in enumerate(printing.items()):
   idx+=1;obj=node(resources,'object',{'id':str(idx),'name':name+str(copy+1),'type':'model'});mesh=node(obj,'mesh');vertices=node(mesh,'vertices');tri=node(mesh,'triangles')
   for v in vv:node(vertices,'vertex',dict(x=str(v.x+70+copy*42),y=str(v.y+95+partidx*40),z=str(v.z)))
   for t in tt:node(tri,'triangle',dict(zip(['v1','v2','v3'],map(str,t))))
   node(build,'item',{'objectid':str(idx)})
 name='TwoPiecePivot-'+('one-set' if count==1 else 'three-sets')+'-unsliced.3mf'
 with zipfile.ZipFile(OUT/name,'w',zipfile.ZIP_DEFLATED) as z:
  z.writestr('[Content_Types].xml','<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
  z.writestr('_rels/.rels','<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
  z.writestr('3D/3dmodel.model',E.tostring(model,encoding='utf-8',xml_declaration=True))
report={'status':'passed','scope':'Front-release only; two pieces replace one PivotModule','parts':part_report,'hardware_added_per_mac':{'M3x12_countersunk':1,'plain_M3_nut':1},'unchanged':['rear portal','carrier panels','enclosure','PowerLever','original pivot hardware','original two M3x8 cage screws'],'joint':{'key_tongue_mm':[1.5,5,5],'channel_depth_mm':1.65,'channel_height_mm':5.3,'clamping_faces_x_mm':21,'joint_screw_length_mm':12,'nut_AF_mm':5.45,'nut_thickness_mm':2.27,'pocket_AF_mm':5.75,'pocket_depth_mm':2.67,'screw_tip_past_nut_mm':2.35},'broad_phase_obstacle_checks':broad_count,'exact_obstacle_checks':checks,'lever_sweep':sweep,'key_insertion_path':assembly_path,'physical_fit_tested':False,'assembly_note':'Install adapter plate on cage first; then insert cheek, load joint nut and tighten added M3x12. Remove cheek for access to the left cage mounting screw.'}
report['original_print_hashes']={}
for p in json.loads((ROOT/'source/parts.json').read_text()):
 h=hashlib.sha256((ROOT/p['stl']).read_bytes()).hexdigest();assert h==p['sha256'];report['original_print_hashes'][p['stl']]=h
# Check STEP/STL dimensions and each flat print plate independently.
for name,(p,vv,tt) in printing.items():
 q=Part.Shape();q.read(str(OUT/(name+'.step')))
 assert q.isValid() and len(q.Solids)==1 and abs(q.Volume-p.Volume)/p.Volume<1e-6
for count in [1,3]:
 fn='TwoPiecePivot-'+('one-set' if count==1 else 'three-sets')+'-unsliced.3mf'
 with zipfile.ZipFile(OUT/fn) as z: model=E.fromstring(z.read('3D/3dmodel.model'))
 ns={'m':NS};assert model.get('unit')=='millimeter'
 objects=model.findall('m:resources/m:object',ns);assert len(objects)==2*count
 for obj in objects:
  vs=[V(*[float(v.get(k)) for k in ['x','y','z']]) for v in obj.findall('m:mesh/m:vertices/m:vertex',ns)]
  ts=[[int(t.get(k)) for k in ['v1','v2','v3']] for t in obj.findall('m:mesh/m:triangles/m:triangle',ns)]
  m=Mesh.Mesh([[vs[k] for k in t] for t in ts]);b=m.BoundBox
  assert m.isSolid() and m.countComponents()==1 and abs(b.ZMin)<1e-6 and min(b.XMin,b.YMin)>0 and max(b.XMax,b.YMax)<270
report['print_export_checks']='Both individual STEP/STL parts and 2-object/6-object 3MF plates passed.'
# Real assembly insertion path: lever and its pivot hardware are removed first.
install_checks=0
for e in mods:
 p=e['placement'];place=A.Placement(V(*p['translation']),A.Rotation(*p['quaternion']))
 rowprefix=e['instance'].split('_')[0]+'_';bay=e['name'][-1]
 omit={rowprefix+n+bay for n in ['PivotModule','Lever','PivotScrew','PivotNut','PivotLockNut']}
 for dy in [35,20,10,5,2,1,0]:
  moving=cheek.copy();moving.translate(V(-13,-135+dy,12));moving.Placement=place.multiply(moving.Placement);moving.translate(V(0,0,e['z_offset_mm']))
  for other,q in shapes:
   if other['instance'] in omit or not overlap(moving,q):continue
   install_checks+=1;vol=moving.common(q).Volume
   assert vol<1e-5,('assembly insertion',e['instance'],dy,other['instance'],vol)
report['installation_path_exact_checks']=install_checks
(OUT/'checks.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'status':'passed','parts':part_report,'obstacle_checks':len(checks),'broad_phase':broad_count},indent=2),flush=True)
