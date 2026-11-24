"""Pack three complete sets; compare layer-centroid travel proxies, not machine G-code."""
from pathlib import Path
import sys,json,struct,math,random,itertools,hashlib,zipfile,xml.etree.ElementTree as E
import numpy as np
ROOT=Path(__file__).resolve().parents[4];sys.path.insert(0,str(ROOT/'tools'))
from cad_runtime import Mesh
OUT=Path(__file__).resolve().parent;MOUNT=OUT.parent/'two-piece-pivot'
GAP=8.;BED=270.;rng=random.Random(270309)
files={'L':OUT/'HoleUpLever.stl','A':MOUNT/'AdapterPlate.stl','C':MOUNT/'PivotCheek.stl'}
meshes={k:Mesh.Mesh(str(p)) for k,p in files.items()};dims={k:(m.BoundBox.XLength,m.BoundBox.YLength,m.BoundBox.ZLength) for k,m in meshes.items()}
# Plane intersections provide representative centers as individual parts change shape with height.
centers={};Z=[.1,1,2,3,4,5,6,7,8,9,10,11,12,13,14];boundaries=[0.]+[(a+b)/2 for a,b in zip(Z,Z[1:])]+[max(v[2] for v in dims.values())];weights=[b-a for a,b in zip(boundaries,boundaries[1:])]
for k,m in meshes.items():
 vv,tt=m.Topology;v=np.array([[p.x,p.y,p.z] for p in vv]);tri=v[np.array(tt)];centers[k]=[]
 for z in Z:
  points=[]
  for a,b in [(0,1),(1,2),(2,0)]:
   p=tri[:,a];q=tri[:,b];mask=((p[:,2]<z)&(q[:,2]>=z))|((q[:,2]<z)&(p[:,2]>=z));p=p[mask];q=q[mask]
   if len(p):points.append(p[:,:2]+(q[:,:2]-p[:,:2])*((z-p[:,2])/(q[:,2]-p[:,2]))[:,None])
  if not points:centers[k].append(None)
  else:
   pts=np.concatenate(points);centers[k].append(tuple((pts.min(0)+pts.max(0))/2))
def wh(k,r):
 w,h,_=dims[k];return (w,h) if r%180==0 else (h,w)
def xy(k,r,x,y):
 w,h,_=dims[k]
 return (x,y) if r==0 else (h-y,x) if r==90 else (w-x,h-y) if r==180 else (y,w-x)
def pts_at(layout,i):
 out=[]
 for k,n,x,y,r in layout:
  c=centers[k][i]
  if c is not None:
   xx,yy=xy(k,r,*c);out.append((x+xx,y+yy,k+str(n)))
 return out
def tour(points,exact=False):
 n=len(points)
 if n<2:return 0.,list(range(n))
 dist=[[math.hypot(a[0]-b[0],a[1]-b[1]) for b in points] for a in points]
 if exact:
  # Held-Karp optimal closed tour through representative centers, anchored at 0.
  dp={(1,0):(0.,None)}
  for mask in range(1,1<<n,2):
   for j in range(n):
    if (mask,j) not in dp:continue
    cost,_=dp[mask,j]
    for k in range(1,n):
     if mask>>k&1:continue
     key=(mask|1<<k,k);value=cost+dist[j][k]
     if key not in dp or value<dp[key][0]:dp[key]=(value,j)
  mask=(1<<n)-1;end=min(range(1,n),key=lambda j:dp[mask,j][0]+dist[j][0]);cost=dp[mask,end][0]+dist[end][0];path=[]
  while end is not None:
   path.append(end);old=end;end=dp[mask,end][1];mask^=1<<old
  return cost,path[::-1]
 best=(float('inf'),[])
 for start in range(n):
  left=set(range(n));left.remove(start);path=[start]
  while left:
   q=min(left,key=lambda k:dist[path[-1]][k]);left.remove(q);path.append(q)
  cost=sum(dist[path[j]][path[(j+1)%n]] for j in range(n))
  if cost<best[0]:best=(cost,path)
 return best
def extent(layout):
 return max(x+wh(k,r)[0] for k,n,x,y,r in layout),max(y+wh(k,r)[1] for k,n,x,y,r in layout)
def score(layout,exact=False):
 costs=[tour(pts_at(layout,i),exact)[0] for i in range(len(Z))]
 return sum(c*w for c,w in zip(costs,weights))/sum(weights),costs
def separated(layout):
 for a,b in itertools.combinations(layout,2):
  k,n,x,y,r=a;w,h=wh(k,r);kk,nn,xx,yy,rr=b;ww,hh=wh(kk,rr)
  if not (x+w+GAP<=xx+1e-6 or xx+ww+GAP<=x+1e-6 or y+h+GAP<=yy+1e-6 or yy+hh+GAP<=y+1e-6):return False
 return True
baseline=[]
for i in range(3):
 baseline.extend([('L',i+1,i*60.,0.,0),('A',i+1,i*60.+25,0.,0),('C',i+1,i*60.+25,25.,0)])
assert separated(baseline)
candidates=[baseline]
# Structured bands retain nearby tall levers after the short parts finish.
for order in itertools.permutations('LAC'):
 for rots in itertools.product([0,90],repeat=3):
  rotd=dict(zip('LAC',rots));layout=[];x=0
  for k in order:
   w,h=wh(k,rotd[k]);layout.extend((k,i+1,x,i*(h+GAP),rotd[k]) for i in range(3));x+=w+GAP
  candidates.append(layout)
# Small deterministic bottom-left search, with no out-of-plane rotations.
items=[(k,i+1) for k in 'LAC' for i in range(3)]
for width in [60,70,80,90,100,110,120]:
 for trial in range(35):
  order=items.copy();rng.shuffle(order);layout=[]
  for k,n in order:
   positions=[]
   for r in [0,90]:
    w,h=wh(k,r)
    for x in {0.,*[q[2]+wh(q[0],q[4])[0]+GAP for q in layout]}:
     if x+w>width:continue
     for y in {0.,*[q[3]+wh(q[0],q[4])[1]+GAP for q in layout]}:
      q=(k,n,x,y,r)
      if separated(layout+[q]):positions.append(q)
   if not positions:break
   q=min(positions,key=lambda q:(max([q[3]+wh(q[0],q[4])[1]]+[a[3]+wh(a[0],a[4])[1] for a in layout]),q[3],q[2]))
   layout.append(q)
  if len(layout)==9:candidates.append(layout)
ranked=sorted(candidates,key=lambda l:score(l)[0]);shortlist=ranked[:10]
# Test in-plane reversals of individual levers: top-layer nose locations matter.
for layout in ranked[:4]:
 indices=[i for i,a in enumerate(layout) if a[0]=='L']
 for flips in itertools.product([False,True],repeat=3):
  alt=list(layout)
  for idx,flip in zip(indices,flips):
   if flip:
    k,n,x,y,r=alt[idx];alt[idx]=(k,n,x,y,(r+180)%360)
  shortlist.append(alt)
ranked_exact=sorted([(score(l,True)[0],l) for l in shortlist],key=lambda a:a[0]);best=ranked_exact[0][1]
base_score,base_layers=score(baseline,True);best_score,best_layers=score(best,True)
assert best_score<base_score and separated(best)
w,h=extent(best);shift=((BED-w)/2,(BED-h)/2);best=[(k,n,x+shift[0],y+shift[1],r) for k,n,x,y,r in best]
# A suggested object order follows the low-layer optimal tour; the slicer may choose its own order.
points=pts_at(best,2);_,path=tour(points,True);byid={k+str(n):(k,n,x,y,r) for k,n,x,y,r in best};best=[byid[points[i][2]] for i in path]
NS='http://schemas.microsoft.com/3dmanufacturing/core/2015/02';E.register_namespace('',NS)
def node(p,n,a=None):return E.SubElement(p,'{'+NS+'}'+n,a or {})
model=E.Element('{'+NS+'}model',{'unit':'millimeter'});node(model,'metadata',{'name':'Title'}).text='Atlaski / three complete lever + two-piece mount sets / compact 270 mm plate'
node(model,'metadata',{'name':'Description'}).text='9 separate parts. Preserve positions. Print by layer, not sequentially by object. 8 mm bounding-box spacing permits 3 mm brims. Unsliced; actual toolpaths require a printer/material profile.'
resources=node(model,'resources');build=node(model,'build');labels={'L':'HoleUpLever','A':'AdapterPlate','C':'PivotCheek'}
for idx,(k,n,x,y,r) in enumerate(best,1):
 vv,tt=meshes[k].Topology;obj=node(resources,'object',{'id':str(idx),'name':labels[k]+str(n),'type':'model'});mm=node(obj,'mesh');vs=node(mm,'vertices');ts=node(mm,'triangles')
 for v in vv:
  xx,yy=xy(k,r,v.x,v.y);node(vs,'vertex',dict(x=f'{xx+x:.8f}',y=f'{yy+y:.8f}',z=f'{v.z:.8f}'))
 for t in tt:node(ts,'triangle',dict(zip(['v1','v2','v3'],map(str,t))))
 node(build,'item',{'objectid':str(idx)})
filename='LeverAndTwoPieceMount-three-sets-compact-unsliced.3mf'
with zipfile.ZipFile(OUT/filename,'w',zipfile.ZIP_DEFLATED) as z:
 z.writestr('[Content_Types].xml','<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
 z.writestr('_rels/.rels','<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
 z.writestr('3D/3dmodel.model',E.tostring(model,encoding='utf-8',xml_declaration=True))
# Verify saved object count, topology, transformed geometry and bed/brim clearance.
with zipfile.ZipFile(OUT/filename) as z:root=E.fromstring(z.read('3D/3dmodel.model'))
ns={'m':NS};objs=root.findall('m:resources/m:object',ns);assert len(objs)==9
for obj,(k,n,x,y,r) in zip(objs,best):
 vv=np.array([[float(v.get(a)) for a in ['x','y','z']] for v in obj.findall('m:mesh/m:vertices/m:vertex',ns)])
 tt=[[int(t.get(a)) for a in ['v1','v2','v3']] for t in obj.findall('m:mesh/m:triangles/m:triangle',ns)]
 refv,reft=meshes[k].Topology;expected=np.array([[*xy(k,r,v.x,v.y),v.z] for v in refv]);expected[:,:2]+=[x,y]
 assert np.max(np.abs(expected-vv))<1e-7 and np.array_equal(tt,reft)
 m=Mesh.Mesh([[tuple(vv[i]) for i in t] for t in tt]);assert m.isSolid() and m.countComponents()==1
 assert abs(vv[:,2].min())<1e-6 and vv[:,:2].min()>3 and vv[:,:2].max()<BED-3
report={'status':'passed','plate':filename,'bed_mm':[BED,BED],'sets':3,'objects':9,'footprint_mm':[w,h],'minimum_bbox_gap_mm':GAP,'reserved_brim_width_mm':3,'print_sequence':'by layer','geometry_unchanged':True,'only_xy_translation_and_z_rotation':True,'source_sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files.values()},'candidate_count':len(candidates)+len(shortlist),'method':'Compare exact closed tours through per-part slice bounding-box centers at 15 heights, weighted by height intervals. These are travel proxies, not actual slicer toolpaths or time estimates.','baseline':'Three copies of the existing one-set layout spaced at 60 mm along X.','baseline_footprint_mm':extent(baseline),'baseline_weighted_centroid_tour_mm':base_score,'optimized_weighted_centroid_tour_mm':best_score,'proxy_reduction_percent':100*(1-best_score/base_score),'sample_heights_mm':Z,'baseline_layer_tours_mm':base_layers,'optimized_layer_tours_mm':best_layers,'placements':[dict(part=labels[k],copy=n,x=x,y=y,rotation_z_deg=r) for k,n,x,y,r in best]}
(OUT/'three-set-layout.json').write_text(json.dumps(report,indent=2)+'\n')
# Top-down rendering of the actual transformed triangles, with a small full-bed overview.
from PIL import Image,ImageDraw,ImageFont
canvas=Image.new('RGB',(1320,880),(246,248,250));draw=ImageDraw.Draw(canvas)
font='/System/Library/Fonts/Supplemental/Arial.ttf'
def text(x,y,s,size=23):draw.text((x,y),s,font=ImageFont.truetype(font,size),fill=(30,47,63))
text(30,22,'ATLASKI / THREE COMPLETE SETS',34);text(30,72,'3 levers + 3 adapter plates + 3 pivot supports. Existing print orientations preserved.',22)
scale=min(830/(w+16),630/(h+16));ox=40;oy=150
colors={'L':(222,118,47),'A':(71,123,163),'C':(42,147,134)}
for k,n,x,y,r in best:
 vv,tt=meshes[k].Topology;verts=[(*xy(k,r,v.x,v.y),v.z) for v in vv]
 for t in sorted(tt,key=lambda t:sum(verts[i][2] for i in t)):
  poly=[(ox+(verts[i][0]+x-shift[0]+8)*scale,oy+(h+8-(verts[i][1]+y-shift[1]))*scale) for i in t]
  shade=.8+.2*sum(verts[i][2] for i in t)/3/dims[k][2];draw.polygon(poly,fill=tuple(int(c*shade) for c in colors[k]))
 ww,hh=wh(k,r);text(ox+(x-shift[0]+8)*scale,oy+(h+8-(y-shift[1]+hh))*scale-23,k+str(n),18)
text(940,160,'270 × 270 mm bed',24);bx,by,bs=970,205,270;draw.rectangle((bx,by,bx+bs,by+bs),outline=(110,125,138),width=2)
for k,n,x,y,r in best:
 ww,hh=wh(k,r);draw.rectangle((bx+x,by+BED-y-hh,bx+x+ww,by+BED-y),fill=colors[k])
text(925,535,f'Cluster: {w:.1f} × {h:.1f} mm',23);text(925,575,'8 mm part spacing',23);text(925,615,'Room for 3 mm brims',23);text(925,655,'Print by layer',23)
text(30,824,'Centered compact layout. Final nozzle path and time depend on your slicer and printer profile.',21)
canvas.save(OUT/'three-set-layout.png')
print(json.dumps({k:report[k] for k in ['status','objects','footprint_mm','candidate_count','baseline_weighted_centroid_tour_mm','optimized_weighted_centroid_tour_mm','proxy_reduction_percent','placements']},indent=2),flush=True)
