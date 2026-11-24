"""One-millimetre taller contact dome for a physical reach-fit trial."""
from pathlib import Path
import sys, json, math, hashlib, zipfile, xml.etree.ElementTree as ET
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tools'))
from cad_runtime import FreeCAD as A, Part, Mesh, load_entry
V = A.Vector
OUT = Path(__file__).resolve().parent
BASE = OUT.parent / 'hole-up-lever'
MOUNT = OUT.parent / 'two-piece-pivot'

def read(path):
    s = Part.Shape(); s.read(str(path)); return s

def box(x, y, z, dx, dy, dz):
    return Part.makeBox(dx, dy, dz, V(x, y, z))

def placement(e):
    p = e['placement']; return A.Placement(V(*p['translation']), A.Rotation(*p['quaternion']))

def overlap(a, b):
    a, b = a.BoundBox, b.BoundBox
    return all(getattr(a, k+'Max') > getattr(b, k+'Min') + 1e-7 and getattr(b, k+'Max') > getattr(a, k+'Min') + 1e-7 for k in 'XYZ')

params = json.loads((ROOT / 'source/parameters/front-release.json').read_text())
x, y, z = params['tip_mm']
base = read(BASE / 'HoleUpLever-assembled.brep')
# A 1.6 mm radius stem carries an R2 spherical dome, 0.8 mm high.
# Its top is exactly 1 mm above the previous contact point.
dome = Part.makeSphere(2, V(x, y, z-1)).common(box(x-3, y-3, z+.2, 6, 6, 2))
stem = Part.makeCylinder(1.6, z+.2-5.1, V(x, y, 5.1))
new = base.fuse(stem).fuse(dome).removeSplitter()
assert new.isValid() and len(new.Solids) == 1
extra = new.cut(base)
assert abs(extra.BoundBox.ZMax-(z+1)) < 1e-6
protected = box(-100, 115, -100, 300, 200, 300)
assert base.common(protected).cut(new).Volume < 1e-7
assert new.common(protected).cut(base).Volume < 1e-7
new.exportBrep(str(OUT / 'RaisedNoseLever-assembled.brep'))
new.exportStep(str(OUT / 'RaisedNoseLever-assembled.step'))
p = new.copy(); p.rotate(V(), V(0,1,0), 90)
b = p.BoundBox; p.translate(V(-b.XMin, -b.YMin, -b.ZMin))
p.exportBrep(str(OUT / 'RaisedNoseLever-print.brep'))
p.exportStep(str(OUT / 'RaisedNoseLever.step'))
vv, tt = p.tessellate(.025)
m = Mesh.Mesh([[vv[i] for i in t] for t in tt])
assert m.isSolid() and m.countComponents() == 1 and not m.hasSelfIntersections()
m.write(str(OUT / 'RaisedNoseLever.stl'))
rt = read(OUT / 'RaisedNoseLever.step')
assert rt.isValid() and len(rt.Solids)==1 and abs(rt.Volume-p.Volume)/p.Volume < 1e-6
# Preserve the existing hole-up orientation and center one trial on a 270 mm bed.
NS='http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
ET.register_namespace('', NS)
def node(parent, name, attrs=None): return ET.SubElement(parent, '{'+NS+'}'+name, attrs or {})
model=ET.Element('{'+NS+'}model', {'unit':'millimeter'})
node(model,'metadata',{'name':'Title'}).text='Atlaski / +1 mm nose / physical fit trial'
resources=node(model,'resources'); build=node(model,'build')
o=node(resources,'object',{'id':'1','name':'RaisedNoseLever','type':'model'})
mesh=node(o,'mesh'); verts=node(mesh,'vertices'); tris=node(mesh,'triangles')
for v in vv: node(verts,'vertex',{'x':str(v.x+(270-p.BoundBox.XLength)/2),'y':str(v.y+(270-p.BoundBox.YLength)/2),'z':str(v.z)})
for t in tt: node(tris,'triangle',dict(zip(['v1','v2','v3'], map(str,t))))
node(build,'item',{'objectid':'1'})
plate=OUT/'RaisedNoseLever-one-fit-trial-unsliced.3mf'
with zipfile.ZipFile(plate,'w',zipfile.ZIP_DEFLATED) as archive:
    archive.writestr('[Content_Types].xml','<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
    archive.writestr('_rels/.rels','<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    archive.writestr('3D/3dmodel.model',ET.tostring(model,encoding='utf-8',xml_declaration=True))
with zipfile.ZipFile(plate) as archive:
    xml=ET.fromstring(archive.read('3D/3dmodel.model')); ns={'m':NS}
    v=[V(*[float(e.get(a)) for a in ['x','y','z']]) for e in xml.findall('.//m:vertex',ns)]
    t=[[int(e.get(a)) for a in ['v1','v2','v3']] for e in xml.findall('.//m:triangle',ns)]
    mesh=Mesh.Mesh([[v[i] for i in tri] for tri in t])
    assert mesh.isSolid() and mesh.countComponents()==1 and abs(mesh.BoundBox.ZMin)<1e-6
# Existing pivot hardware/mount fit: only the nose changes, but check all 41 poses.
supports=[read(MOUNT/(n+'-assembled.brep')) for n in ['AdapterPlate','PivotCheek','JointScrew','JointNut']]
one=read(ROOT/'source/print-masters/front-PivotModule.brep'); one.translate(V(13,135,-12)); supports.append(one)
for i in range(41):
    q=new.copy(); q.rotate(V(*params['pivot_mm']),V(1,0,0),params['angle_degrees']*i/40)
    for s in supports: assert q.common(s).Volume < 1e-5
print('41 mount-clearance poses passed.',flush=True)
# Record device interference separately: the reference does not match the reported physical gap.
entries=json.loads((ROOT/'options/front-release/assembly.json').read_text())
mods=[e for e in entries if e.get('part_id')=='front-PivotModule']
obstacles=[]
for e in entries:
    q=load_entry(e); q.translate(V(0,0,e['z_offset_mm'])); obstacles.append((e,q))
contacts=[]; exact=0
for i in range(41):
    q=extra.copy(); q.rotate(V(*params['pivot_mm']),V(1,0,0),params['angle_degrees']*i/40); q.translate(V(-13,-135,12))
    for e in mods:
        w=q.copy(); w.Placement=placement(e).multiply(w.Placement); w.translate(V(0,0,e['z_offset_mm']))
        for o,s in obstacles:
            if o['instance']==e['instance'].replace('PivotModule','Lever') or not overlap(w,s): continue
            exact+=1; vol=w.common(s).Volume
            if vol>1e-5:
                contacts.append({'bay':e['instance'],'obstacle':o['instance'],'pose':i,'intersection_mm3':vol})
                assert 'MacReference' in o['instance'], contacts[-1]
report={'status':'geometry_checked_fit_trial_only','nose_increase_mm':1.,'dome_radius_mm':2.,'stem_radius_mm':1.6,'print_dimensions_mm':[p.BoundBox.XLength,p.BoundBox.YLength,p.BoundBox.ZLength], 'mount_clearance_poses':41,'six_bay_exact_obstacle_checks':exact,'reference_device_intersections':contacts,'reference_rest_gap_before_mm':.25,'reference_rest_gap_after_mm':-.75,'reported_physical_shortfall_mm':1.,'physical_fit_validated':False,'note':'The supplied device reference predicts button preload. User reports the previous lever short by about 1 mm. This is a physical calibration trial; confirm free release before using. Do not treat device clearance as validated.','unchanged':['pivot bore','finger pad','stop contact','mounts','rear cage','existing print plates'],'input_sha256':hashlib.sha256((BASE/'HoleUpLever-assembled.brep').read_bytes()).hexdigest()}
(OUT/'checks.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='reference_device_intersections'},indent=2),flush=True)
