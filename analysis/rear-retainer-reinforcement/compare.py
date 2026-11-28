"""Reproduce candidate stiffness comparisons using the existing screening setup.

Run both build scripts first, then this file with FreeCAD's Python. Production
masters are never modified. Raw meshes and solver fields remain under .build/.
"""
from pathlib import Path
import sys,numpy as np
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'analysis/rear-access-stress'))
import run_fem
base=run_fem.mesh_part

def washer_mesh(name,h):
 out,m=base(name,h);p=m['xyz'][m['tags']]
 radius=np.minimum(np.linalg.norm(p[:,[0,2]]-[129,51.2875],axis=1),np.linalg.norm(p[:,[0,2]]-[129,194.2875],axis=1))
 m['fixed']=m['tags'][(abs(p[:,1]-151)<1e-5)&(radius<=3.5+1e-5)&(radius>=1.7-1e-5)]
 assert len(m['fixed'])>10
 np.savez_compressed(out/'mesh.npz',**m)
 return out,m
if __name__=='__main__':
 for folder,washer in [('reinforcement-test',False),('reinforcement-washer',True)]:
  run_fem.WORK=ROOT/'.build'/folder
  run_fem.mesh_part=washer_mesh if washer else base
  for h in [3,2]:run_fem.write_solve('RearGate2',h,'distributed')
