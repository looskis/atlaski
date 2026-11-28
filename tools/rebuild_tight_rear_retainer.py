"""Rebuild the approved reinforced rear retainer and matching rear assembly.

The approved assembly-space BREP is pinned to the simulated/accepted geometry.
This project uses direct-edit solids; source parameters do not regenerate them.
After this command, regenerate the retainer plate and native CAD, then validate.
"""
import hashlib,json,math
from cad_runtime import FreeCAD as A,Part,Mesh,ROOT,load_entry
V=A.Vector

def read(path):return json.loads((ROOT/path).read_text())
def write(path,value):(ROOT/path).write_text(json.dumps(value,indent=2)+'\n')
def placement(data):return A.Placement(V(*data['translation']),A.Rotation(*data['quaternion']))

approval=read('source/revisions/rear-retainer-r3-approval.json')
assert hashlib.sha256((ROOT/approval['approved_assembly']).read_bytes()).hexdigest()==approval['sha256']
approved=Part.Shape();approved.read(str(ROOT/approval['approved_assembly']))
assert approved.isValid() and len(approved.Solids)==1
previous=read('source/revisions/rear-retainer-r2-tight-fit.json')
old_pose=placement(previous['center_bay_placement'])
gate=approved.copy();gate.Placement=old_pose.inverse().multiply(gate.Placement)
b=gate.BoundBox;shift=V(-b.XMin,-b.YMin,-b.ZMin);gate.translate(shift)
new_pose=old_pose.multiply(A.Placement(-shift,A.Rotation()))
round_trip=gate.copy();round_trip.Placement=new_pose.multiply(round_trip.Placement)
assert abs(round_trip.Volume-approved.Volume)<1e-6
assert (round_trip.BoundBox.Center-approved.BoundBox.Center).Length<1e-6
assert round_trip.cut(approved).Volume+approved.cut(round_trip).Volume<1e-5

parts=read('source/parts.json');part=next(p for p in parts if p['id']=='rear-RearRetainer')
gate.exportBrep(str(ROOT/part['master']))
vv,tt=gate.tessellate(.025);mesh=Mesh.Mesh([[vv[k] for k in t] for t in tt]);mesh.write(str(ROOT/part['stl']))
gate.exportStep(str(ROOT/part['group']/'cad/parts/RearRetainer.step'))
part['sha256']=hashlib.sha256((ROOT/part['stl']).read_bytes()).hexdigest()
part['source_record']='Rear-service reinforced retainer r3 / accepted 2026-11-27'
part['orientation']='reinforced rear arms face down; support raised spine and overhangs'
write('source/parts.json',parts)

row=read('source/assemblies/rear-release.json')
row=[e for e in row if not e['name'].startswith('RearGateWasher')]
for e in row:
 if e.get('part_id')==part['id']:
  bay=int(e['name'][-1]);p=A.Placement(new_pose);p.Base=p.Base+V((bay-2)*70,0,0)
  e['placement']={'translation':list(p.Base),'quaternion':list(p.Rotation.Q)}
# Hardware envelope: fully threaded M3x16 cap screw, 5.5 mm head diameter,
# 3 mm head height, 2.5 mm hex socket; M3 7 x 3.2 x 0.5 mm steel washer.
for bay,x in enumerate([59,129,199],1):
 for index,z in enumerate([51.2875,194.2875],1):
  shank=Part.makeCylinder(1.5,16,V(x,135.5,z),V(0,1,0))
  head=Part.makeCylinder(2.75,3,V(x,151.5,z),V(0,1,0))
  radius=1.25/math.cos(math.pi/6)
  vertices=[V(x+radius*math.cos(i*math.pi/3),154.5,z+radius*math.sin(i*math.pi/3)) for i in range(6)]
  socket=Part.Face(Part.makePolygon(vertices+[vertices[0]])).extrude(V(0,-1.3,0))
  screw=shank.fuse(head).cut(socket).removeSplitter()
  washer=Part.makeCylinder(3.5,.5,V(x,151,z),V(0,1,0)).cut(Part.makeCylinder(1.6,.5,V(x,151,z),V(0,1,0)))
  assert screw.isValid() and len(screw.Solids)==1 and washer.isValid()
  name=f'RearGateScrew{bay}_{index}';entry=next(e for e in row if e['name']==name)
  screw.exportBrep(str(ROOT/entry['geometry']))
  washer_name=f'RearGateWasher{bay}_{index}';path=f'source/geometry/rear-{washer_name}.brep';washer.exportBrep(str(ROOT/path))
  row.insert(row.index(entry)+1,dict(name=washer_name,group='RearGateHardware',color=[.65,.67,.7],printed=False,visible=True,geometry=path))
write('source/assemblies/rear-release.json',row)

baseline=read('validation/baseline/print-file-preservation.json')
revision=dict(date='2026-11-27',revision='r3-reinforced-washer-seats',part_id=part['id'],stl=part['stl'],original_sha256=baseline[part['stl']]['sha256'],revised_sha256=part['sha256'],original_master=previous['original_master'],previous_revision='source/revisions/rear-retainer-r2-tight-fit.json',approved_assembly=approval['approved_assembly'],approved_assembly_sha256=approval['sha256'],reason=approval['approval'],bearing_fingers=3,nominal_axial_clearance_mm=0,portal_axial_relief_mm=.30,nominal_arm_depth_mm=10,gusset_leg_mm=8,screw_boss_diameter_mm=11,hardware_per_retainer='2 M3x16 socket cap screws; 2 M3 steel washers 7 x 3.2 x 0.5 mm; reuse 2 M3 nuts',print_dimensions_mm=[gate.BoundBox.XLength,gate.BoundBox.YLength,gate.BoundBox.ZLength],analysis_record=approval['analysis'],limitations='0.34 mm is a modeled 30 N load-case displacement for a homogeneous E=2000 MPa solid with rigid washer supports; not a printed load rating.')
write('source/revisions/rear-retainer-tight-fit.json',revision)
params=read('source/parameters/rear-release.json');params.update(retainer_revision=revision['revision'],rear_gate_screws=revision['hardware_per_retainer'],retainer_arm_depth_mm=10,retainer_boss_diameter_mm=11,retainer_gusset_leg_mm=8,retainer_open_side='right in world X; sampled removal path must pass after rebuild',active_print_files_changed=True)
write('source/parameters/rear-release.json',params)

layout=read('source/layout.json');shared=read('source/assemblies/shared.json')
manifest=[dict(e,instance=e['name'],z_offset_mm=0) for e in shared]
for label,dz in zip(['Lower','Upper'],layout['row_z_offsets']):
 manifest.extend(dict(e,instance=label+'_'+e['name'],z_offset_mm=dz) for e in row)
write('options/rear-release/assembly.json',manifest)
assembled=[];printed=[]
for e in manifest:
 q=load_entry(e);q.translate(V(0,0,e['z_offset_mm']))
 if e['visible']:assembled.append(q)
 if e['printed']:printed.append(q)
assert len(printed)==57
for filename,shapes in [('complete-rack',assembled),('all-print-instances',printed),('mac-row',[load_entry(e) for e in row if e['visible']])]:
 Part.makeCompound(shapes).exportStep(str(ROOT/f'options/rear-release/cad/{filename}.step'))
print('Rebuilt r3 master, STL, STEP, rear hardware and assembly exports.',flush=True)
print('Print dimensions (mm):',revision['print_dimensions_mm'],flush=True)
