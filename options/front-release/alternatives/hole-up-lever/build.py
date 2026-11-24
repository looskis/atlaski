"""Move the finger pad to the nose side and print with the existing pivot bore vertical."""
from pathlib import Path
import sys,json,math,hashlib,zipfile,xml.etree.ElementTree as E
ROOT=Path(__file__).resolve().parents[4];sys.path.insert(0,str(ROOT/'tools'))
from cad_runtime import FreeCAD as A,Part,Mesh,load_entry
V=A.Vector;OUT=Path(__file__).resolve().parent;MOUNT=OUT.parent/'two-piece-pivot'
D=json.loads((ROOT/'source/parameters/front-release.json').read_text());row=json.loads((ROOT/'source/assemblies/front-release.json').read_text())
def placement(e):return A.Placement(V(*e['placement']['translation']),A.Rotation(*e['placement']['quaternion']))
me=next(e for e in row if e['name']=='PivotModule1');le=next(e for e in row if e['name']=='Lever1')
def box(x,y,z,dx,dy,dz):return Part.makeBox(dx,dy,dz,V(x,y,z))
def read(p):s=Part.Shape();s.read(str(p));return s
old=read(ROOT/le['master']);old.Placement=placement(me).inverse().multiply(placement(le)).multiply(old.Placement);old.translate(V(13,135,-12))
# Original pad: X=21.5..33.5. New pad: X=16.5..28.5, toward the contact nose.
pad=box(16.5,152,2.7,12,12,2.6)
vertical=[e for e in pad.Edges if e.BoundBox.ZLength>2.599 and e.BoundBox.XLength<1e-6 and e.BoundBox.YLength<1e-6]
pad=pad.makeFillet(1.5,vertical)
new=old.cut(box(-100,152,-100,300,200,300)).fuse(box(21.5,150,2.7,7,10,2.6)).fuse(pad).removeSplitter()
assert new.isValid() and len(new.Solids)==1
protected=box(-100,-100,-100,300,251.99,300)
assert old.common(protected).cut(new).Volume<1e-7 and new.common(protected).cut(old).Volume<1e-7
assert abs(new.BoundBox.XMax-28.5)<1e-6
# Preserve the exact bearing area used by both versions of the travel stop.
stop_patch=box(23,156,2.7,4,4,2.6)
assert old.common(stop_patch).cut(new).Volume<1e-7
new.exportBrep(str(OUT/'HoleUpLever-assembled.brep'));new.exportStep(str(OUT/'HoleUpLever-assembled.step'))
p=new.copy();p.rotate(V(),V(0,1,0),90);b=p.BoundBox;offset=V(-b.XMin,-b.YMin,-b.ZMin);p.translate(offset)
p.exportBrep(str(OUT/'HoleUpLever-print.brep'));p.exportStep(str(OUT/'HoleUpLever.step'))
vv,tt=p.tessellate(.025);mesh=Mesh.Mesh([[vv[k] for k in t] for t in tt]);assert mesh.isSolid() and mesh.countComponents()==1 and not mesh.hasSelfIntersections();mesh.write(str(OUT/'HoleUpLever.stl'))
# The old X-axis pivot bore is parallel to the build axis after this rotation.
axis=A.Rotation(V(0,1,0),90).multVec(V(1,0,0));assert abs(abs(axis.z)-1)<1e-10
contact=sum(f.Area for f in p.Faces if f.BoundBox.ZLength<1e-7 and abs(f.CenterOfMass.z)<1e-7)
# Match the accepted two-piece mount and the earlier one-piece mount through travel.
supports={n:read(MOUNT/(n+'-assembled.brep')) for n in ['AdapterPlate','PivotCheek','JointScrew','JointNut']}
one=read(ROOT/'source/print-masters/front-PivotModule.brep');one.translate(V(13,135,-12));supports['OriginalPivotModule']=one
for n in ['PivotScrew1','PivotNut1','PivotLockNut1']:
 e=next(e for e in row if e['name']==n);q=load_entry(e);q.Placement=placement(me).inverse().multiply(q.Placement);q.translate(V(13,135,-12));supports[n]=q
sweep=[];added=new.cut(old)
entries=json.loads((ROOT/'options/front-release/assembly.json').read_text());mods=[e for e in entries if e.get('part_id')=='front-PivotModule'];obstacles=[]
for e in entries:
 q=load_entry(e);q.translate(V(0,0,e['z_offset_mm']));obstacles.append((e,q))
def overlap(a,b):
 a=a.BoundBox;b=b.BoundBox
 return a.XMax>b.XMin+1e-7 and b.XMax>a.XMin+1e-7 and a.YMax>b.YMin+1e-7 and b.YMax>a.YMin+1e-7 and a.ZMax>b.ZMin+1e-7 and b.ZMax>a.ZMin+1e-7
broad=0;exact=0
for i in range(41):
 angle=D['angle_degrees']*i/40;q=new.copy();q.rotate(V(25,139,6),V(1,0,0),angle)
 for n,s in supports.items():
  v=q.common(s).Volume;assert v<1e-5,('travel',n,angle,v)
 sweep.append({'angle_deg':angle,'intersection_mm3':0})
 a=added.copy();a.rotate(V(25,139,6),V(1,0,0),angle);a.translate(V(-13,-135,12))
 for e in mods:
  a_world=a.copy();a_world.Placement=placement(e).multiply(a_world.Placement);a_world.translate(V(0,0,e['z_offset_mm']))
  own_lever=e['instance'].replace('PivotModule','Lever')
  for o,s in obstacles:
   if o['instance']==own_lever:continue
   broad+=1
   if not overlap(a_world,s):continue
   exact+=1;v=a_world.common(s).Volume;assert v<1e-5,('pad clearance',e['instance'],o['instance'],angle,v)
# Unsliced 3MF writer: lever only, three levers, and a complete first-test mount/lever kit.
NS='http://schemas.microsoft.com/3dmanufacturing/core/2015/02';E.register_namespace('',NS)
def node(p,n,attrs=None):return E.SubElement(p,'{'+NS+'}'+n,attrs or {})
def write_plate(name,items):
 model=E.Element('{'+NS+'}model',{'unit':'millimeter'});node(model,'metadata',{'name':'Title'}).text='Atlaski / '+name
 resources=node(model,'resources');build=node(model,'build')
 for idx,(label,m,x,y) in enumerate(items,1):
  vertices,triangles=m.Topology;obj=node(resources,'object',{'id':str(idx),'name':label,'type':'model'});mm=node(obj,'mesh');vs=node(mm,'vertices');ts=node(mm,'triangles')
  for v in vertices:node(vs,'vertex',dict(x=str(v.x+x),y=str(v.y+y),z=str(v.z)))
  for t in triangles:node(ts,'triangle',dict(zip(['v1','v2','v3'],map(str,t))))
  node(build,'item',{'objectid':str(idx)})
 with zipfile.ZipFile(OUT/(name+'.3mf'),'w',zipfile.ZIP_DEFLATED) as z:
  z.writestr('[Content_Types].xml','<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
  z.writestr('_rels/.rels','<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
  z.writestr('3D/3dmodel.model',E.tostring(model,encoding='utf-8',xml_declaration=True))
write_plate('HoleUpLever-one-unsliced',[('HoleUpLever',mesh,125,105)])
write_plate('HoleUpLevers-x3-unsliced',[(f'HoleUpLever{i+1}',mesh,100+25*i,105) for i in range(3)])
write_plate('LeverAndTwoPieceMount-one-set-unsliced',[('HoleUpLever',mesh,100,105),('AdapterPlate',Mesh.Mesh(str(MOUNT/'AdapterPlate.stl')),125,105),('PivotCheek',Mesh.Mesh(str(MOUNT/'PivotCheek.stl')),125,130)])
# Round-trip validation and original-file preservation.
q=read(OUT/'HoleUpLever.step');assert q.isValid() and len(q.Solids)==1 and abs(q.Volume-p.Volume)/p.Volume<1e-6
jobs={}
for fn in ['HoleUpLever-one-unsliced','HoleUpLevers-x3-unsliced','LeverAndTwoPieceMount-one-set-unsliced']:
 with zipfile.ZipFile(OUT/(fn+'.3mf')) as z:r=E.fromstring(z.read('3D/3dmodel.model'))
 ns={'m':NS};objs=r.findall('m:resources/m:object',ns);assert r.get('unit')=='millimeter'
 assert len(objs)==(1 if fn=='HoleUpLever-one-unsliced' else 3)
 for obj in objs:
  vs=[V(*[float(v.get(k)) for k in ['x','y','z']]) for v in obj.findall('m:mesh/m:vertices/m:vertex',ns)];ts=[[int(t.get(k)) for k in ['v1','v2','v3']] for t in obj.findall('m:mesh/m:triangles/m:triangle',ns)]
  m=Mesh.Mesh([[vs[k] for k in t] for t in ts]);b=m.BoundBox
  assert m.isSolid() and m.countComponents()==1 and abs(b.ZMin)<1e-6 and min(b.XMin,b.YMin)>0 and max(b.XMax,b.YMax)<270
 jobs[fn+'.3mf']={'objects':len(objs),'valid_closed_meshes':True,'sha256':hashlib.sha256((OUT/(fn+'.3mf')).read_bytes()).hexdigest()}
unchanged={}
for entry in json.loads((ROOT/'source/parts.json').read_text()):
 h=hashlib.sha256((ROOT/entry['stl']).read_bytes()).hexdigest();assert h==entry['sha256'];unchanged[entry['stl']]=h
report={'status':'passed','scope':'Optional front-release hole-up lever; both original and two-piece front-release mounts checked','change':'12 x 12 mm finger pad moved 5 mm toward negative X, to the same side of the shaft as the button nose. Print from original X=28.5 face.','unchanged':['pivot position and 3.3 mm bore','button contact and forward dogleg','stop-contact patch','rear cage','both front-release mount designs','original released STL files'],'print_axis':list(axis),'print_dimensions_mm':[p.BoundBox.XLength,p.BoundBox.YLength,p.BoundBox.ZLength],'bed_contact_area_mm2':contact,'volume_mm3':new.Volume,'finger_pad_local_x_mm':[16.5,28.5],'original_finger_pad_local_x_mm':[21.5,33.5],'button_tip_lift_mm':D['tip_lift_mm'],'nominal_button_press_mm':D['button_press_mm'],'lever_sweep':sweep,'six_bay_broad_phase_checks':broad,'six_bay_exact_checks':exact,'jobs':jobs,'original_print_hashes':unchanged,'physical_print_tested':False}
(OUT/'checks.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k not in ['lever_sweep','original_print_hashes','jobs']},indent=2))
