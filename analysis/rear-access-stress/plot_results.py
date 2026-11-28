from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
WORK=ROOT/'.build/stress-test'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11})

def draw(ax,folder,case,title,elev,azim):
 mesh=np.load(WORK/folder/'mesh.npz');result=np.load(WORK/folder/(case+'.results.npz'))
 xyz=mesh['xyz'];tri=mesh['tri'][:,:3];mag=np.zeros(len(xyz));mag[result['tags']]=np.linalg.norm(result['u'],axis=1)
 norm=Normalize(0,float(mag.max()));colors=plt.cm.viridis(norm(mag[tri].mean(axis=1)))
 poly=Poly3DCollection(xyz[tri],facecolors=colors,edgecolor='none',linewidths=0)
 ax.add_collection3d(poly);p=xyz[mesh['tags']];lo=p.min(axis=0);hi=p.max(axis=0);span=hi-lo
 ax.set(xlim=(lo[0]-2,hi[0]+2),ylim=(lo[1]-2,hi[1]+2),zlim=(lo[2]-2,hi[2]+2))
 ax.set_box_aspect(span);ax.view_init(elev=elev,azim=azim);ax.set_proj_type('ortho');ax.set_axis_off();ax.set_title(title,pad=10,loc='left',fontweight='bold',fontsize=13)
 return plt.cm.ScalarMappable(norm=norm,cmap='viridis')
fig=plt.figure(figsize=(12,7),facecolor='white')
ax=fig.add_subplot(121,projection='3d');sm=draw(ax,'BottomX_2.8','distributed','Bottom X panel\n30 N downward total; all eight supports fixed',64,-65)
cb=fig.colorbar(sm,ax=ax,orientation='horizontal',shrink=.75,pad=.04);cb.set_label('Displacement (mm)')
ax=fig.add_subplot(122,projection='3d');sm=draw(ax,'RearGate2_2','distributed_contact_1_00','Rear retainer\n30 N rearward total; rigid portal contact',14,67)
cb=fig.colorbar(sm,ax=ax,orientation='horizontal',shrink=.75,pad=.04);cb.set_label('Displacement (mm)')
fig.suptitle('Structural screen: the rear retainer is the flexible component',x=.04,ha='left',fontsize=18,fontweight='bold')
fig.text(.04,.035,'Undeformed geometry; separate colour scales. Solid isotropic material: E = 2,000 MPa, ν = 0.35.\nIdealized supports; no print infill, screw preload, friction, creep or full-rack flexibility model.',fontsize=10,color='#444444')
fig.subplots_adjust(left=.02,right=.98,top=.85,bottom=.18,wspace=.13)
fig.savefig(OUT/'deflection.png',dpi=160);plt.close(fig)
