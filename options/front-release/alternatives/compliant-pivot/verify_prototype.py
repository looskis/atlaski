"""Check exports and a sampled Mac-out installation path for the flexure trial."""
from pathlib import Path
import sys,json,zipfile,xml.etree.ElementTree as ET,hashlib
ROOT=Path(__file__).resolve().parents[4];sys.path.insert(0,str(ROOT/'tools'))
from cad_runtime import FreeCAD as A,Part,Mesh,load_entry
V=A.Vector;OUT=Path(__file__).resolve().parent

def read(name):s=Part.Shape();s.read(str(OUT/(name+'-assembled.brep')));return s

def overlap(a,b):
    a,b=a.BoundBox,b.BoundBox
    return all(getattr(a,k+'Max')>getattr(b,k+'Min')+1e-7 and getattr(b,k+'Max')>getattr(a,k+'Min')+1e-7 for k in 'XYZ')

def placement(e):
    p=e['placement'];return A.Placement(V(*p['translation']),A.Rotation(*p['quaternion']))

parts=[read(n) for n in ['FlexureAdapter','FlexureCartridge','JointScrew','JointNut']]
assembly=Part.makeCompound(parts)
for x in [18,32]:
    driver=Part.makeCylinder(1.5,40,V(x,144.001,-7.8),V(0,1,0))
    assert driver.common(assembly).Volume<1e-6,('driver',x)
entries=json.loads((ROOT/'options/front-release/assembly.json').read_text())
mods=[e for e in entries if e.get('part_id')=='front-PivotModule'];obstacles=[]
for e in entries:
    q=load_entry(e);q.translate(V(0,0,e['z_offset_mm']));obstacles.append((e,q))
# The complete small module approaches 5 mm high, then lowers onto the portal.
# Remove the Mac from its enclosure and remove the two attachment screws first.
path=[(dy,5.) for dy in range(35,-1,-1)]+[(0.,dz) for dz in [4,3,2,1,0]]
checks=0;violations=[]
for e in mods:
    prefix=e['instance'].split('_')[0]+'_';bay=e['name'][-1]
    omit={prefix+n+bay for n in ['PivotModule','Lever','PivotScrew','PivotNut','PivotLockNut','ModuleScrew1','ModuleScrew2']}
    omit.add(prefix+'Module'+bay+'_MacReference')
    for dy,dz in path:
        q=assembly.copy();q.translate(V(-13,-135+dy,12+dz));q.Placement=placement(e).multiply(q.Placement);q.translate(V(0,0,e['z_offset_mm']))
        for o,s in obstacles:
            if o['instance'] in omit or not overlap(q,s):continue
            checks+=1;vol=q.common(s).Volume
            if vol>1e-5:violations.append({'bay':e['instance'],'dy':dy,'dz':dz,'obstacle':o['instance'],'intersection_mm3':vol})
    print('Installation checked:',e['instance'],flush=True)
report={'status':'passed' if not violations else 'failed','path_samples_per_bay':len(path),'bays':len(mods),'exact_intersection_checks':checks,'violations':violations,'conditions':['Mac removed from enclosure; enclosure remains in place','old module, lever and pivot hardware removed','two cage attachment screws removed until the new module is seated','new adapter and cartridge preassembled before approach'],'path_local_mm':path,'cage_driver_access_checked':True,'cage_driver_shaft_diameter_mm':3.0,'limitation':'Sampled rigid CAD installation route. Physical cable handling and reinstallation of the Mac are not verified.'}
(OUT/'installation-checks.json').write_text(json.dumps(report,indent=2)+'\n')
assert not violations,violations[:3]
# Round-trip the mesh geometry of the two-object trial plate.
plates={'CompliantPivot-one-fit-trial-unsliced.3mf':2,'FlexureCartridge-travel2p25-one-unsliced.3mf':1}
for filename,count in plates.items():
    fn=OUT/filename
    with zipfile.ZipFile(fn) as z:root=ET.fromstring(z.read('3D/3dmodel.model'))
    ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'};objects=root.findall('m:resources/m:object',ns)
    assert root.get('unit')=='millimeter' and len(objects)==count
    for o in objects:
        vv=[V(*[float(v.get(k)) for k in ['x','y','z']]) for v in o.findall('m:mesh/m:vertices/m:vertex',ns)]
        tt=[[int(t.get(k)) for k in ['v1','v2','v3']] for t in o.findall('m:mesh/m:triangles/m:triangle',ns)]
        m=Mesh.Mesh([[vv[i] for i in t] for t in tt]);ref=Mesh.Mesh(str(OUT/(o.get('name')+'.stl')))
        assert m.isSolid() and m.countComponents()==1 and not m.hasSelfIntersections()
        assert abs(m.BoundBox.ZMin)<1e-6 and min(m.BoundBox.XMin,m.BoundBox.YMin)>3 and max(m.BoundBox.XMax,m.BoundBox.YMax)<267
        assert all(abs(getattr(m.BoundBox,k+'Length')-getattr(ref.BoundBox,k+'Length'))<1e-4 for k in 'XYZ')
unchanged={}
for p in json.loads((ROOT/'source/parts.json').read_text()):
    digest=hashlib.sha256((ROOT/p['stl']).read_bytes()).hexdigest();assert digest==p['sha256'];unchanged[p['stl']]=digest
(OUT/'export-checks.json').write_text(json.dumps({'status':'passed','plate_objects':plates,'closed_meshes':True,'bed_mm':[270,270],'original_print_hashes':unchanged},indent=2)+'\n')
print('Prototype export and installation checks passed.',flush=True)
