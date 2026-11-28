from pathlib import Path
import json,hashlib,subprocess,zipfile,html
import numpy as np
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent;WORK=ROOT/'.build/stress-test'
CASES=[('Beam_4','distributed'),('BottomX_4','distributed'),('BottomX_2.8','distributed'),('BottomX_4','outer_only'),('TopX_4','distributed'),('TopX_2.8','distributed'),('TopX_4','outer_only'),('RearGate2_3','distributed'),('RearGate2_2','distributed'),('RearGate2_2','distributed_10N'),('RearGate2_3','distributed_contact_1_09'),('RearGate2_2','distributed_contact_1_00')]
records={f'{folder}/{case}':json.loads((WORK/folder/(case+'.json')).read_text()) for folder,case in CASES}
def val(key,field='max_displacement_mm'):return records[key][field]
comparisons={name:100*abs(val(b)-val(a))/val(b) for name,a,b in [
 ('bottom_panel','BottomX_4/distributed','BottomX_2.8/distributed'),
 ('top_panel','TopX_4/distributed','TopX_2.8/distributed'),
 ('retainer_free','RearGate2_3/distributed','RearGate2_2/distributed'),
 ('retainer_contact','RearGate2_3/distributed_contact_1_09','RearGate2_2/distributed_contact_1_00')]}
geometry=json.loads((WORK/'geometry.json').read_text())
for data in geometry.values():assert hashlib.sha256((ROOT/data['source']).read_bytes()).hexdigest()==data['source_sha256']
for r in records.values():
 error=np.linalg.norm(np.array(r['reaction_N'])+r['load_N']);assert error<.001
 assert r['min_scaled_jacobian']>0
# Check frictionless rigid-stop complementarity independently of the solver driver.
contact_checks=[]
for folder,case in CASES:
 if '_contact_' not in case:continue
 m=np.load(WORK/folder/'mesh.npz');r=np.load(WORK/folder/(case+'.results.npz'));xyz=m['xyz'][r['tags']]
 candidate=abs(xyz[:,1]-141.3)<1e-5;gap=.3+r['u'][candidate,1]
 lines=(WORK/folder/(case+'.inp')).read_text().splitlines();i=lines.index('*BOUNDARY');active=[int(l.split(',')[0]) for l in lines[i+2:lines.index('*STEP')]]
 index={int(n):i for i,n in enumerate(r['tags'])};normal=[float(r['rf'][index[n],1]) for n in active]
 assert gap.min()>-3e-6 and min(normal)>-1e-6
 contact_checks.append(dict(case=folder+'/'+case,min_remaining_gap_mm=float(gap.min()),active_nodes=active,contact_reactions_N=normal))
mesh=np.load(WORK/'RearGate2_2/mesh.npz');r=np.load(WORK/'RearGate2_2/distributed_10N.results.npz');xyz=mesh['xyz'][r['tags']]
min_uy=float(r['u'][abs(xyz[:,1]-141.3)<1e-5,1].min());assert min_uy>-.3
peak=np.load(WORK/'RearGate2_2/distributed_contact_1_00.results.npz');imax=int(peak['vm'].argmax())
archive=OUT/'solver-evidence.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for folder,case in CASES:
  extensions=['.inp','.json','.log']
  if (folder,case) in [('Beam_4','distributed'),('BottomX_2.8','distributed'),('TopX_2.8','distributed'),('RearGate2_2','distributed_10N'),('RearGate2_2','distributed_contact_1_00')]:extensions.append('.frd')
  for ext in extensions:
   p=WORK/folder/(case+ext);z.write(p,str(p.relative_to(WORK)))
 for p in [WORK/'geometry.json',WORK/'contact-progress.log',WORK/'contact-fine-progress.log']:
  z.write(p,p.name)
report=dict(date='2026-11-27',status='completed structural screening; not a print or load qualification',
 source_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),source_geometry=geometry,
 material=dict(model='homogeneous isotropic linear elastic SOLID',E_MPa=2000,poisson_ratio=.35,
   selection='Analyst-selected stiffness benchmark; actual filament, infill, wall count and layer bonding are unknown. Not a calibrated FDM model.'),
 methods=dict(solver='CalculiX 2.23',mesher='Gmsh 4.15.0',element='C3D10 quadratic tetrahedron',
   panel_supports='All translations fixed on the eight screw-bore surfaces; outer_only removes both divider support constraints. Supporting plates and full rack flexibility are not modeled.',
   panel_load='10 N per bay, distributed over meshed planar enclosure-contact footprints. Bottom downward gravity proxy; Top upward handling load after its 0.4 mm clearance closes.',
   retainer_supports='All translations fixed on the two countersunk screw-seat faces. Bolt elasticity, preload, bearing slip and thread/nut failure are excluded.',
   retainer_load='Equal rearward force per each of three planar bearing patches. This prescribed distribution is not a solved rigid-cassette/contact load-sharing model.',
   portal_contact='Frictionless rigid unilateral stop at 0.30 mm gap on relieved portal-facing nodes; linear-elastic active-set solves; complementarity checked. Small-displacement kinematics.',
   load_integration='Flat quadratic surface triangles, area-weighted midside-node forces; boundary footprint selected by triangle centroid and total force normalized.',
   stress='Extrapolated/averaged nodal stresses. Peaks at fixed screw-seat edges are mesh-sensitive; not failure allowables.'),
 diagnostic_only=['RearGate2_3/distributed','RearGate2_2/distributed'],
 diagnostic_note='The free 30 N retainer solutions exceed the 0.30 mm portal clearance; they are reference linear solves, not predictions of the contacting assembly. Use the contact-enabled 30 N case.',
 scenarios=records,mesh_displacement_change_percent=comparisons,contact_verification=contact_checks,
 retainer_10N_min_remaining_portal_gap_mm=.3+min_uy,
 retainer_peak_stress_coordinate_mm=mesh['xyz'][peak['tags'][imax]].tolist(),
 sensitivity=dict(E_1000_MPa='For the non-contact linear cases, displacement doubles and stress is unchanged under the same force; this is a stiffness sensitivity, not an infill conversion.',
   retainer_10N_at_E1000_mm=2*val('RearGate2_2/distributed_10N'),
   panel_90N_displacement_mm={n:3*val(k) for n,k in [('BottomX','BottomX_2.8/distributed'),('TopX','TopX_2.8/distributed')]},
   note='90 N panel values are linear scaling, not additional solver runs. Do not linearly scale a contact case across changing contact states.'),
 conclusions=['Top and bottom panel bodies are stiff under the assumed eight rigid support connections; this does not verify the complete cage or its joints.',
   'Removing divider support constraints increases panel movement to approximately 1.5 mm at the same 30 N total load.',
   'The retainer is much more flexible: approximately 0.75 mm at 10 N and 2.19 mm at 30 N with portal contact included, under the stated equal-pad-force load case.',
   'The earlier geometry revision removed unloaded clearance but did not establish loaded rigidity. Reinforce and retest the retainer before treating it as a tight production design.'],
 limits=['No physical test was performed.','No actual sliced shell/infill, anisotropy, defects, temperature, creep, fatigue or fracture law.',
   'No complete-rack deformation, steel bolt strength, nut pull-through, screw preload, friction or real cable routing.',
   'A finite-element screen cannot establish safe working load or guarantee printed fit.','CAD and print files were not modified by this analysis.'],
 references=[{'title':'Gmsh manual','url':'https://gmsh.info/doc/texinfo/'},{'title':'CalculiX official documentation and examples','url':'https://www.dhondt.de/'},
 {'title':'Bambu PLA Basic technical data (context only; not the specified material)','url':'https://store.bblcdn.com/s7/default/3df0c03989c349d082e758e5d62c813b/Bambu_PLA_Basic_Technical_Data_Sheet_bf3411ce-be39-4db7-9669-1b4671d2196b.pdf'},
 {'title':'Apple Mac mini 2024 specifications: 0.67/0.73 kg before enclosure','url':'https://support.apple.com/en-us/121555'}],
 evidence_archive=dict(file=archive.name,sha256=hashlib.sha256(archive.read_bytes()).hexdigest()))
(OUT/'results.json').write_text(json.dumps(report,indent=2)+'\n')
rows=[('BottomX, eight fixed supports','30 N downward (10 N/bay)','BottomX_2.8/distributed'),('TopX, eight fixed supports','30 N upward (10 N/bay)','TopX_2.8/distributed'),('BottomX, side supports only','30 N downward','BottomX_4/outer_only'),('TopX, side supports only','30 N upward','TopX_4/outer_only'),('Rear retainer, no portal contact yet','10 N rearward total','RearGate2_2/distributed_10N'),('Rear retainer, portal contact included','30 N rearward total','RearGate2_2/distributed_contact_1_00')]
table=''.join(f'<tr><td>{a}</td><td>{b}</td><td>{val(k):.4f}</td><td>{val(k,"max_von_mises_MPa"):.2f}</td></tr>' for a,b,k in rows)
refs=''.join(f'<li><a href="{x["url"]}">{html.escape(x["title"])}</a></li>' for x in report['references'])
html_text='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Rear-access structural screen</title><style>body{font:16px/1.55 system-ui,sans-serif;max-width:1100px;margin:40px auto;padding:0 24px;color:#17232e}h1{font-size:32px;line-height:1.2}h2{margin-top:32px}small{color:#56616b}img{width:100%;height:auto}table{border-collapse:collapse;width:100%}td,th{border:1px solid #d9dfe4;padding:10px;text-align:left}th{background:#eef3f6}aside{border-left:5px solid #d78a25;background:#fff7eb;padding:16px 20px}code,pre{background:#f0f3f5}pre{padding:16px;overflow:auto}a{color:#096e95}.metric{font-weight:700}</style>
<h1>The rear retainer needs more stiffness</h1><small>27 November 2026 · CalculiX 2.23 / Gmsh 4.15.0 · Structural screening, not load qualification</small>
<aside><strong>Assessment:</strong> the X-panel bodies look stiff when their eight screw connections are held rigidly. The current retainer is the concern: approximately <strong>0.75 mm movement at 10 N</strong> and <strong>2.19 mm at 30 N</strong> under the tested equal-pad-force rearward load. The clearance fix did not establish loaded rigidity. Reinforce and retest the retaining arms before treating the design as ready for repeated production.</aside>
<img src="deflection.png" alt="Finite element displacement maps of the bottom X panel and rear retainer, on separate colour scales">
<h2>Load cases</h2><p>These are idealized component responses. Total force is divided equally among the three bays or three retainer bearing patches. The top-panel test represents an upward handling force after its clearance closes, not normal downward device weight.</p>
<table><thead><tr><th>Component / support condition</th><th>Applied load</th><th>Maximum movement (mm)</th><th>Peak nodal von Mises stress (MPa)</th></tr></thead><tbody>'''+table+'''</tbody></table>
<p>The stress peaks are approximate and are not a factor-of-safety calculation. The retainer hotspot is at the upper countersunk screw-seat edge. Fixed supports and sharp edges make these peaks mesh-sensitive. The low X-panel deflection does not include deformation of the dividers, side plates, screws or rack.</p>
<h2>Material and joint assumptions</h2><ul><li>Homogeneous, fully solid, isotropic material: E = 2,000 MPa and Poisson ratio 0.35. Actual filament, walls and infill were not supplied. This is a selected benchmark, not a validated printed-material property.</li><li>Panel screw-bore faces and retainer screw-seat faces are fixed in all translations. Steel bolts, preload, slip, nut pull-through and surrounding support flexibility are not modeled.</li><li>The retainer model includes a frictionless rigid portal stop with a 0.30 mm gap. An active-set contact solve was checked for non-penetration and compressive reactions. The cassette itself is not included in a load-sharing/contact solve.</li><li>No creep, fatigue, layer failure, heat effects, real cable loads or physical test.</li></ul>
<h2>Checks and sensitivity</h2><ul><li>A 100 × 10 × 10 mm cantilever with a 1 N tip load gave 0.2000 mm displacement, matching the 0.2000 mm elementary bending calculation (within about 1% of the shear-corrected estimate).</li><li>Every retained solve passed force balance within 0.001 N and had positive element Jacobians.</li><li>Mesh refinement changed maximum displacement by '''+f'{comparisons["bottom_panel"]:.1f}% for BottomX, {comparisons["top_panel"]:.1f}% for TopX and {comparisons["retainer_contact"]:.2f}% for the contact-enabled retainer.'+''' The result supports the stiffness comparison; it does not establish converged local stress peaks.</li><li>Reducing E to 1,000 MPa doubles movement for the unchanged non-contact boundary conditions. The 10 N retainer case becomes approximately 1.50 mm and still does not reach the portal stop. This is not an infill-percentage conversion.</li><li>Linear scaling of the fully supported panel models to 90 N total gives approximately '''+f'{report["sensitivity"]["panel_90N_displacement_mm"]["BottomX"]:.3f} mm bottom / {report["sensitivity"]["panel_90N_displacement_mm"]["TopX"]:.3f} mm top.'+''' Those are scaled estimates, not separate solver runs.</li></ul>
<h2>Reproduce and inspect</h2><p>The input decks, summary output and convergence logs, plus full result fields for the fine-mesh decision cases, are in <a href="solver-evidence.zip">solver-evidence.zip</a>. Full assumptions, geometry hashes and results are in <a href="results.json">results.json</a>. The CAD and print files were not changed by this analysis.</p><p>Run the included scripts from the repository root, using the FreeCAD Python runtime (with NumPy, Matplotlib and Gmsh 4.15.0 installed in <code>.build/fem-deps</code>). <code>prepare.py</code> exports the exact current solids and contact footprints; <code>run_fem.py</code> meshes and solves each case; <code>contact.py</code> iterates the rigid portal-stop contact. See the case list in <code>build_report.py</code>. Each archived solver case can also be replayed directly with <code>ccx -i CASE_BASENAME</code> in its extracted folder; this preserves the tested mesh and boundary conditions.</p>
<h2>References</h2><ul>'''+refs+'''</ul></html>'''
(OUT/'report.html').write_text(html_text)
print(json.dumps({'mesh_change_percent':comparisons,'archive_MB':archive.stat().st_size/1048576,'report':str(OUT/'report.html')},indent=2))
