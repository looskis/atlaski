"""Linear elastic screening, N-mm-MPa. Run with FreeCAD-bundled Python."""
import os,sys,json,subprocess,argparse
from pathlib import Path
import numpy as np
from matplotlib.path import Path as Polygon
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'.build/fem-deps'))
import gmsh
WORK=ROOT/'.build/stress-test'
CCX='/Applications/FreeCAD.app/Contents/Resources/bin/ccx'

def mesh_part(name,h):
 out=WORK/f'{name}_{h:g}';out.mkdir(exist_ok=True)
 cache=out/'mesh.npz'
 if cache.exists():
  d=np.load(cache);return out,{k:d[k] for k in d.files}
 gmsh.initialize();gmsh.option.setNumber('General.Terminal',0)
 gmsh.model.add(name)
 if name=='Beam':gmsh.model.occ.addBox(0,0,0,100,10,10)
 else:gmsh.model.occ.importShapes(str(WORK/f'{name}.brep'))
 gmsh.model.occ.synchronize()
 gmsh.option.setNumber('Mesh.MeshSizeMax',h);gmsh.option.setNumber('Mesh.MeshSizeMin',h*.2)
 gmsh.option.setNumber('Mesh.MeshSizeFromCurvature',16)
 gmsh.option.setNumber('Mesh.Algorithm3D',1)
 gmsh.model.mesh.generate(3);gmsh.model.mesh.optimize('Netgen');gmsh.model.mesh.setOrder(2)
 gmsh.model.mesh.optimize('HighOrder')
 tags,coords,_=gmsh.model.mesh.getNodes();xyz=np.zeros((int(max(tags))+1,3));xyz[tags]=coords.reshape(-1,3)
 types,etags,elems=gmsh.model.mesh.getElements(3)
 assert list(types)==[11],types
 tet=elems[0].reshape(-1,10).astype(int)
 # Gmsh's last two edge nodes are exchanged relative to CalculiX C3D10.
 tet=tet[:,[0,1,2,3,4,5,6,7,9,8]]
 types,stags,selems=gmsh.model.mesh.getElements(2);assert list(types)==[9],types
 tri=selems[0].reshape(-1,6).astype(int)
 fixed=set();outer=set();found=[]
 if name!='Beam':
  md=json.loads((WORK/'geometry.json').read_text())[name]
  for _,s in gmsh.model.getEntities(2):
   bb=np.array(gmsh.model.getBoundingBox(2,s))
   for i,face in enumerate(md['fixed_faces']):
    if np.max(abs(bb-face['bbox']))<.02:
     ns=gmsh.model.mesh.getNodes(2,s,True)[0];fixed.update(map(int,ns));found.append(i)
     if bb[0]<40 or bb[3]>220:outer.update(map(int,ns))
  assert set(found)==set(range(len(md['fixed_faces']))),(name,found)
 else:fixed=set(map(int,tags[np.abs(xyz[tags,0])<1e-6]));outer=fixed
 qualities=gmsh.model.mesh.getElementQualities(etags[0],'minSJ')
 assert min(qualities)>0,(name,min(qualities))
 data=dict(xyz=xyz,tags=tags.astype(int),tet=tet,tri=tri,fixed=np.array(sorted(fixed)),outer=np.array(sorted(outer)),quality=qualities)
 np.savez_compressed(cache,**data);gmsh.write(str(out/'mesh.msh'));gmsh.finalize()
 print('MESH',name,h,len(tags),'nodes',len(tet),'tets','minSJ',min(qualities),flush=True)
 return out,data

def polygon_mask(points,patch):
 loops=patch['loops'];hit=Polygon(loops[0]).contains_points(points,radius=1e-7)
 for hole in loops[1:]:hit &= ~Polygon(hole).contains_points(points,radius=-1e-7)
 return hit

def loads(name,m,case):
 xyz=m['xyz'];tri=m['tri'];p=xyz[tri];cent=p[:,:3].mean(axis=1)
 area=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)/2
 f=np.zeros_like(xyz);details=[]
 if name=='Beam':groups=[(np.max(abs(p[:,:,0]-100),axis=1)<1e-6,2,-1)]
 else:
  md=json.loads((WORK/'geometry.json').read_text())[name];groups=[]
  if name=='RearGate2':
   planar=np.max(abs(p[:,:,1]-131),axis=1)<1e-6
   for i,patch in enumerate(md['load_patches']):
    mask=planar & polygon_mask(cent[:,[0,2]],patch)
    force=(30 if patch['tag']=='upper' else 0) if case=='upper_pull' else 10
    groups.append((mask,1,force));details.append({'patch':i,'area':float(area[mask].sum()),'force_N':force})
  else:
   z=55.2875 if name=='BottomX' else 190.6875
   planar=np.max(abs(p[:,:,2]-z),axis=1)<1e-6
   for bay in [1,2,3]:
    mask=np.zeros(len(tri),bool)
    for patch in md['load_patches']:
     if patch['bay']==bay:mask |= polygon_mask(cent[:,:2],patch)
    mask &= planar
    force=(30 if bay==2 else 0) if case=='center_load' else 10
    force*=(-1 if name=='BottomX' else 1)
    groups.append((mask,2,force));details.append({'bay':bay,'area':float(area[mask].sum()),'force_N':force})
 for mask,dof,force in groups:
  assert mask.any(),(name,case,'empty load patch')
  # Consistent uniform traction on a flat quadratic triangle: zero corner
  # forces, A/3 on each midside node. Total is normalized to the specified force.
  nodal=area[mask]*force/area[mask].sum()/3
  for j in [3,4,5]:np.add.at(f[:,dof],tri[mask,j],nodal)
 return f,details

def write_solve(name,h,case,scale=1.,contact_nodes=None,job_suffix=""):
 contact_nodes=[] if contact_nodes is None else sorted(contact_nodes)
 out,m=mesh_part(name,h);f,details=loads(name,m,case);f*=scale
 for d in details:d["force_N"]*=scale
 fixed=m['outer'] if case=='outer_only' else m['fixed'];assert len(fixed)>10
 job=out/(case+job_suffix);inp=job.with_suffix('.inp')
 lines=['*HEADING',f'{name}: {case}; homogeneous solid screening; N mm MPa','*NODE']
 lines += [f'{n},'+','.join(f'{v:.10g}' for v in m['xyz'][n]) for n in m['tags']]
 lines += ['*ELEMENT, TYPE=C3D10, ELSET=BODY']
 lines += [f'{i},'+','.join(map(str,t)) for i,t in enumerate(m['tet'],1)]
 lines += ['*MATERIAL, NAME=SCREEN','*ELASTIC','2000., 0.35','*SOLID SECTION, ELSET=BODY, MATERIAL=SCREEN','*NSET, NSET=ALL, GENERATE',f'1, {len(m["xyz"])-1}, 1','*NSET, NSET=SUPPORT']
 lines += [','.join(map(str,fixed[i:i+16])) for i in range(0,len(fixed),16)]
 lines += ['*BOUNDARY','SUPPORT, 1, 3']
 lines += [f'{n}, 2, 2, -0.3' for n in contact_nodes]
 lines += ['*STEP','*STATIC','*CLOAD']
 for n,dof in zip(*np.nonzero(abs(f)>1e-14)):lines.append(f'{n}, {dof+1}, {f[n,dof]:.12g}')
 lines += ['*NODE FILE','U, RF','*EL FILE','S','*NODE PRINT, NSET=SUPPORT, TOTALS=YES','RF','*END STEP']
 inp.write_text('\n'.join(lines)+'\n')
 with job.with_suffix('.log').open('w') as log:
  result=subprocess.run([CCX,'-i',job.name],cwd=out,stdout=log,stderr=subprocess.STDOUT,env=dict(os.environ,OMP_NUM_THREADS='4'))
 assert result.returncode==0,(job,result.returncode)
 log=job.with_suffix('.log').read_text();assert 'Job finished' in log and '*ERROR' not in log,log[-2000:]
 # Parse documented ASCII FRD nodal result blocks; IDs occupy columns 4:13.
 fields={};current=None
 for line in job.with_suffix('.frd').read_text().splitlines():
  if line.startswith(' -4'):current=line.split()[1];fields[current]={}
  elif line.startswith(' -1') and current is not None:
   n=int(line[3:13]);fields[current][n]=[float(line[i:i+12]) for i in range(13,len(line),12) if line[i:i+12].strip()]
  elif line.startswith(' -3'):current=None
 u=np.array([fields['DISP'][int(n)][:3] for n in m['tags']]);s=np.array([fields['STRESS'][int(n)][:6] for n in m['tags']])
 # FRD stress order: SXX SYY SZZ SXY SYZ SZX.
 tensor=np.zeros((len(s),3,3));tensor[:,0,0]=s[:,0];tensor[:,1,1]=s[:,1];tensor[:,2,2]=s[:,2];tensor[:,0,1]=tensor[:,1,0]=s[:,3];tensor[:,1,2]=tensor[:,2,1]=s[:,4];tensor[:,0,2]=tensor[:,2,0]=s[:,5]
 principal=np.linalg.eigvalsh(tensor);vm=np.sqrt(.5*((s[:,0]-s[:,1])**2+(s[:,1]-s[:,2])**2+(s[:,2]-s[:,0])**2)+3*(s[:,3:]**2).sum(axis=1))
 umag=np.linalg.norm(u,axis=1);ix=int(umag.argmax())
 # RF is the total external force at constrained nodes; verify equilibrium.
 forcefield=fields.get('FORC',fields.get('RF'))
 assert forcefield is not None,list(fields)
 reaction=np.array([forcefield[int(n)][:3] for n in list(fixed)+contact_nodes]).sum(axis=0)
 imbalance=reaction+f.sum(axis=0)
 assert np.linalg.norm(imbalance)<1e-3*max(np.linalg.norm(f.sum(axis=0)),1),(job,reaction,f.sum(axis=0),imbalance)
 result={'part':name,'mesh_mm':h,'case':case+job_suffix,'scale':scale,'active_contact_nodes':len(contact_nodes),'nodes':len(m['tags']),'elements':len(m['tet']),'min_scaled_jacobian':float(m['quality'].min()),'load_N':f.sum(axis=0).tolist(),'reaction_N':reaction.tolist(),'load_patches':details,'max_displacement_mm':float(umag.max()),'max_displacement_at_mm':m['xyz'][m['tags'][ix]].tolist(),'max_von_mises_MPa':float(vm.max()),'p99_von_mises_MPa':float(np.quantile(vm,.99)),'max_principal_MPa':float(principal[:,-1].max()),'min_principal_MPa':float(principal[:,0].min()),'max_layer_normal_tension_MPa':float(max(s[:,1 if name=='RearGate2' else 2].max(),0)),'material_E_MPa':2000.,'poisson':.35}
 np.savez_compressed(job.with_suffix('.results.npz'),tags=m['tags'],u=u,stress=s,vm=vm,principal=principal,forces=f,rf=np.array([forcefield[int(n)][:3] for n in m['tags']]))
 job.with_suffix('.json').write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
 if name=='Beam':assert abs(umag.max()-.20156)/.20156<.05,('beam verification failed',umag.max())
 return result
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('part');parser.add_argument('--size',type=float,default=4);parser.add_argument('--case',default='distributed');args=parser.parse_args();write_solve(args.part,args.size,args.case)
