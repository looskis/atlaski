"""Validate portable CAD, preserved prints, plates and release documentation."""
import json,hashlib,zipfile,re,collections,math,xml.etree.ElementTree as E
from pathlib import Path
from release_files import release_files
from cad_runtime import FreeCAD as A,Part,Mesh,ROOT,load_entry
report={'status':'running','units':'mm','parts':[],'jobs':[],'assemblies':[]}
def read(p):return json.loads((ROOT/p).read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dims(b):return [b.XLength,b.YLength,b.ZLength]
def near(a,b,tol):return max(abs(x-y) for x,y in zip(a,b))<tol
def shape(p):q=Part.Shape();q.read(str(ROOT/p));return q
def relative(a,b):return abs(a-b)/max(abs(b),1)
def surface_bounds(q):
 v,t=q.tessellate(.025);return Mesh.Mesh([[v[k] for k in f] for f in t]).BoundBox
def mesh_volume(m):
 vv,tt=m.Topology;c=m.BoundBox.Center;vv=[v-c for v in vv]
 return abs(math.fsum(vv[a].dot(vv[b].cross(vv[c]))/6 for a,b,c in tt))
parts=read('source/parts.json');lookup={(p['group'],p['name']):p for p in parts};baseline=read('validation/baseline/print-file-preservation.json')
revision=read('source/revisions/rear-retainer-tight-fit.json')
assert revision['part_id']=='rear-RearRetainer'
assert revision['original_sha256']==baseline[revision['stl']]['sha256']
fit=read('validation/rear-retainer-tight-fit.json')
assert fit['status']=='passed' and fit['retainer_stl_sha256']==revision['revised_sha256']
assert {(r['row'],r['bay']) for r in fit['service'] if r['status']=='clear'}=={(row,bay) for row in ['Lower','Upper'] for bay in [1,2,3]}
assert len(parts)==29
reinforced=read('validation/rear-retainer-reinforced.json')
approval=read('source/revisions/rear-retainer-r3-approval.json')
assert reinforced['status']=='passed' and reinforced['retainer_stl_sha256']==revision['revised_sha256']
assert reinforced['approved_geometry_difference_mm3']<1e-5
assert reinforced['washer_count_full_rack']==12 and len(reinforced['hardware_per_row'])==6
assert sha(ROOT/approval['approved_assembly'])==approval['sha256']
report['reinforced_retainer']=reinforced
for p in parts:
 m=Mesh.Mesh(str(ROOT/p['stl']));q=shape(p['master']);b=m.BoundBox
 expected=revision['revised_sha256'] if p['id']==revision['part_id'] else baseline[p['stl']]['sha256']
 assert sha(ROOT/p['stl'])==p['sha256']==expected,p['id']+' changed without a recorded revision'
 assert q.isValid() and len(q.Solids)==1,p['id']+' solid'
 assert m.isSolid() and m.countComponents()==1,p['id']+' mesh closure'
 assert not m.hasSelfIntersections(),p['id']+' mesh intersection'
 assert min(b.XMin,b.YMin,b.ZMin)>-.001 and abs(b.ZMin)<.001,p['id']+' print pose'
 assert max(b.XLength,b.YLength)<=270,p['id']+' bed fit'
 assert near(dims(b),dims(surface_bounds(q)),.06),p['id']+' master dimensions'
 assert relative(abs(m.Volume),q.Volume)<.002,p['id']+' master volume'
 s=shape(p['group']+'/cad/parts/'+p['name']+'.step')
 assert s.isValid() and len(s.Solids)==1 and relative(s.Volume,q.Volume)<5e-5 and near(dims(surface_bounds(s)),dims(surface_bounds(q)),.001),p['id']+' STEP'
 report['parts'].append(dict(id=p['id'],dimensions_mm=dims(b),sha256=p['sha256'],mesh_volume_relative_error=relative(abs(m.Volume),q.Volume),step_volume_relative_error=relative(s.Volume,q.Volume)))
print('29 printable masters, meshes and STEP parts passed.',flush=True)
ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
alias={'Fascia':'FrontPanel','Lever':'PowerLever','FrontRetainer1':'FrontRetainer','FrontRetainer2':'FrontRetainer','FrontRetainer3':'FrontRetainer'}
job_counts=collections.defaultdict(collections.Counter)
for j in read('source/jobs.json'):
 assert sha(ROOT/j['file'])==j['sha256'],j['file']+' hash'
 with zipfile.ZipFile(ROOT/j['file']) as z:r=E.fromstring(z.read('3D/3dmodel.model'))
 assert r.get('unit')=='millimeter'
 objects={o.get('id'):o for o in r.findall('m:resources/m:object',ns)};items=r.findall('m:build/m:item',ns)
 assert len(items)==len(j['objects'])
 for item,name in zip(items,j['objects']):
  assert item.get('transform') in [None,'1 0 0 0 1 0 0 0 1 0 0 0'],'unsupported transformed plate'
  obj=objects[item.get('objectid')];vv=[A.Vector(*[float(v.get(k)) for k in ['x','y','z']]) for v in obj.findall('m:mesh/m:vertices/m:vertex',ns)]
  tt=[[int(t.get(k)) for k in ['v1','v2','v3']] for t in obj.findall('m:mesh/m:triangles/m:triangle',ns)]
  m=Mesh.Mesh([[vv[k] for k in t] for t in tt]);name=alias.get(name,name);p=lookup[j['group'],name];ref=Mesh.Mesh(str(ROOT/p['stl']));b=m.BoundBox
  assert m.isSolid() and m.countComponents()==1
  assert near(dims(b),dims(ref.BoundBox),.001) and relative(mesh_volume(m),mesh_volume(ref))<1e-6,j['file']+' STL mismatch'
  assert b.XMin>=-.001 and b.YMin>=-.001 and abs(b.ZMin)<.001 and b.XMax<=270.001 and b.YMax<=270.001,j['file']+' bed bounds'
  job_counts[j['group']][p['id']]+=j['print_times']
 report['jobs'].append({'file':j['file'],'objects':len(items),'sha256':j['sha256']})
print('18 unsliced plates match released meshes and bed bounds.',flush=True)
for opt in ['front-release','rear-release']:
 selected=[p for p in parts if p['group'] in ['shared','options/'+opt]];lst=read('options/'+opt+'/print-list.json');entries=read('options/'+opt+'/assembly.json')
 assert lst['total_pieces']==57 and lst['parts']==selected
 counts=collections.Counter(e['part_id'] for e in entries if e['printed']);assert counts==collections.Counter({p['id']:p['quantity_six_macs'] for p in selected})
 platecounts=job_counts['shared']+job_counts['options/'+opt]
 for p in selected:
  if p['quantity_six_macs']!=1:assert platecounts[p['id']]==p['quantity_six_macs'],p['id']+' plate quantity'
 shapes=[];printed=[]
 doc=A.openDocument(str(ROOT/f'options/{opt}/cad/complete-rack.FCStd'))
 for e in entries:
  q=load_entry(e);q.translate(A.Vector(0,0,e['z_offset_mm']));o=doc.getObject(e['instance']);assert o is not None,e['instance']
  assert relative(o.Shape.Volume,q.Volume)<1e-9 and near(dims(o.Shape.BoundBox),dims(q.BoundBox),1e-6)
  assert (o.Shape.BoundBox.Center-q.BoundBox.Center).Length<1e-6,e['instance']+' native placement'
  if e['visible']:shapes.append(q)
  if e['printed']:printed.append(q)
 A.closeDocument(doc.Name)
 errors={}
 for filename,refs,tol in [('complete-rack.step',shapes,1e-4),('all-print-instances.step',printed,5e-5)]:
  s=shape(f'options/{opt}/cad/{filename}');v=sum(q.Volume for q in refs);err=relative(s.Volume,v)
  assert len(s.Solids)==sum(len(q.Solids) for q in refs),(filename,'solid count')
  assert err<tol,(opt,filename,err)
  errors[filename]=err
 report['assemblies'].append(dict(option=opt,objects=len(entries),printed_instances=sum(counts.values()),step_volume_relative_errors=errors))
 print(opt+' native and STEP assemblies passed.',flush=True)
# Documentation and known private-path checks. Scan native XML and STEP headers too.
private=re.compile(r'/Users/|/home/[^ /]+/|[A-Z]:\\Users\\|[A-Z0-9._%+-]+@(?:gmail|icloud|outlook)\.com',re.I)
for folder in ['source','shared','options','docs','validation','tools']:
 for p in (ROOT/folder).rglob('*'):
  if not p.is_file() or '__pycache__' in p.parts:continue
  content=''
  if p.suffix in ['.md','.json','.py','.FCMacro','.step']:content=p.read_text(errors='replace')
  if p.suffix in ['.FCStd','.3mf']:
   with zipfile.ZipFile(p) as z:content='\n'.join(z.read(n).decode(errors='replace') for n in z.namelist() if n.endswith(('.xml','.model')))
  # The checker necessarily contains the patterns it checks for.
  if p.name!='validate.py':assert not private.search(content),str(p.relative_to(ROOT))+' private metadata'
for p in (p for p in release_files() if p.suffix=='.md'):
 for dest in re.findall(r'\]\(([^)]+)\)',p.read_text()):
  if '://' in dest or dest.startswith('#'):continue
  assert (p.parent/dest.split('#')[0]).exists(),str(p)+' missing '+dest
report['status']='passed';report['checks']=['28 preserved STL hashes and one recorded rear-retainer revision','29 single closed meshes without self-intersections','29 printable STEP solids','18 plate hashes, geometry and quantities','both complete native and STEP assemblies','57 printed instances per option','local documentation links','known private path and metadata patterns']
report['verified_files']={str(p.relative_to(ROOT)):sha(p) for p in release_files() if p.name!='release-checks.json'}
(ROOT/'validation/release-checks.json').write_text(json.dumps(report,indent=2)+'\n')
print('Release validation passed.',flush=True)
