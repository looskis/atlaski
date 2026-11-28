"""Create the rear-release plates; existing front-release/shared plates are preserved."""
import argparse,json,zipfile,hashlib,xml.etree.ElementTree as E
from cad_runtime import FreeCAD as A,Mesh,ROOT
NS='http://schemas.microsoft.com/3dmanufacturing/core/2015/02';E.register_namespace('',NS)
def node(p,n,a=None):return E.SubElement(p,'{'+NS+'}'+n,a or {})
parser=argparse.ArgumentParser();parser.add_argument('--part',choices=['FrontPanel','RearPortal','RearRetainer','PowerLever','PivotModule']);args=parser.parse_args()
parts=json.loads((ROOT/'source/parts.json').read_text());jobs=json.loads((ROOT/'source/jobs.json').read_text())
for index,(name,copies) in enumerate([('FrontPanel',1),('RearPortal',1),('RearRetainer',3),('PowerLever',3),('PivotModule',3)],1):
 if args.part and name!=args.part:continue
 mesh=Mesh.Mesh(str(ROOT/f'options/rear-release/prints/{name}.stl'));b=mesh.BoundBox;vv,tt=mesh.Topology
 width=copies*b.XLength+(copies-1)*12;assert width<260 and b.YLength<260
 model=E.Element('{'+NS+'}model',{'unit':'millimeter'});node(model,'metadata',{'name':'Title'}).text='Rear-release prototype / '+name
 node(model,'metadata',{'name':'Description'}).text='Unsliced geometry only. Use this plate only with the rear-release option. No process settings or G-code.'
 resources=node(model,'resources');build=node(model,'build');x=(270-width)/2;y=(270-b.YLength)/2
 for i in range(copies):
  obj=node(resources,'object',{'id':str(i+1),'name':name+str(i+1),'type':'model'});mm=node(obj,'mesh');verts=node(mm,'vertices');tri=node(mm,'triangles')
  for v in vv:node(verts,'vertex',{'x':f'{v.x+x:.8f}','y':f'{v.y+y:.8f}','z':f'{v.z:.8f}'})
  for t in tt:node(tri,'triangle',dict(zip(['v1','v2','v3'],map(str,t))))
  node(build,'item',{'objectid':str(i+1)});x+=b.XLength+12
 rel=f'options/rear-release/jobs/{index:02d}-{name}'+(f'-x{copies}' if copies>1 else '')+'-unsliced.3mf';dest=ROOT/rel
 with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
  z.writestr('[Content_Types].xml','<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
  z.writestr('_rels/.rels','<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
  z.writestr('3D/3dmodel.model',E.tostring(model,encoding='utf-8',xml_declaration=True))
 replacement=dict(file=rel,group='options/rear-release',print_times=2,objects=[name]*copies,sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),sliced=False,preserved_original_geometry=False)
 for position, existing in enumerate(jobs):
  if existing['file']==rel:jobs[position]=replacement;break
 else:jobs.append(replacement)
(ROOT/'source/jobs.json').write_text(json.dumps(jobs,indent=2)+'\n')
for opt in ['front-release','rear-release']:
 selected=[p for p in parts if p['group'] in ['shared','options/'+opt]];plate=[j for j in jobs if j['group'] in ['shared','options/'+opt]]
 assert sum(p['quantity_six_macs'] for p in selected)==57
 (ROOT/f'options/{opt}/print-list.json').write_text(json.dumps(dict(option=opt,units='mm',total_pieces=57,quantities_are_full_six_mac_build=True,parts=selected,jobs=plate),indent=2)+'\n')
print('Both option print lists contain 57 pieces; rear-release plates generated.')
