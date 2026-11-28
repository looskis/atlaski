import numpy as np
from run_fem import mesh_part,write_solve

def solve_contact(h,case='distributed',scale=1.,initial=None):
 out,m=mesh_part('RearGate2',h);tags=m['tags'];xyz=m['xyz'][tags]
 candidate=abs(xyz[:,1]-141.3)<1e-5
 active=set(initial or []);seen=set()
 for iteration in range(20):
  suffix=f'_contact_{scale:g}_{iteration:02d}'
  result=write_solve('RearGate2',h,case,scale,active,suffix)
  r=np.load(out/(case+suffix+'.results.npz'));uy=r['u'][:,1];ry=r['rf'][:,1]
  # Complementarity: free nodes cannot pass the rigid portal; contact
  # nodes cannot be pulled by it. Small tolerances handle FRD rounding.
  new=set(int(n) for n in tags[candidate & (uy<-.300002)])
  new.update(int(n) for n in active if ry[np.where(tags==n)[0][0]]>=-1e-6)
  penetration=max(0,float((-uy[candidate]-.3).max()))
  min_reaction=min([float(ry[np.where(tags==n)[0][0]]) for n in active],default=0)
  print('CONTACT',h,case,scale,iteration,len(active),len(new),penetration,min_reaction,flush=True)
  if new==active:
   assert penetration<3e-6 and min_reaction>-1e-6
   return result
  key=tuple(sorted(new));assert key not in seen,'contact active-set cycle'
  seen.add(key);active=new
 raise RuntimeError('Contact did not converge')
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--size',type=float,default=3);p.add_argument('--case',default='distributed');p.add_argument('--scale',type=float,default=1)
 a=p.parse_args();solve_contact(a.size,a.case,a.scale)
