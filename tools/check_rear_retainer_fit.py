"""Regression: a seated enclosure must meet the screw-clamped rear retainer."""
import hashlib
import json
from cad_runtime import FreeCAD as A, Part, ROOT, load_entry
entries = {e['name']: e for e in json.loads((ROOT/'source/assemblies/rear-release.json').read_text())}
results = []
for bay in (1, 2, 3):
    case = Part.makeCompound([load_entry(entries[f'Module{bay}_{n}']) for n in ('BaseShoe', 'RetainingFrame')])
    gate = load_entry(entries[f'RearGate{bay}'])
    intrusion = case.common(gate).Volume
    shifted = case.copy(); shifted.translate(A.Vector(0, .05, 0))
    rear_contact = shifted.common(gate).Volume
    assert intrusion < 1e-6, (bay, 'seated interference', intrusion)
    assert rear_contact > 1, (bay, 'unrestrained rearward travel at 0.05 mm', rear_contact)
    results.append(dict(bay=bay, seated_intersection_mm3=intrusion, rearward_005mm_intersection_mm3=rear_contact))
print(json.dumps(results, indent=2))
# Frame must not short-circuit the screw load before the case is clamped.
portal = load_entry(entries['RearServicePortal'])
for dy in (-.25, -.31):
    gate = load_entry(entries['RearGate2']); gate.translate(A.Vector(0, dy, 0))
    volume = gate.common(portal).Volume
    assert (volume < 1e-6) if dy == -.25 else (volume > 1), ('portal relief', dy, volume)

# Sample the service sequence with all other visible rack solids in place.
manifest = json.loads((ROOT/'options/rear-release/assembly.json').read_text())
shapes = {}
for entry in manifest:
    if entry['visible']:
        shape = load_entry(entry); shape.translate(A.Vector(0, 0, entry['z_offset_mm']))
        shapes[entry['instance']] = shape

def overlaps(a, b):
    p, q = a, b
    return all(min(getattr(p, k+'Max'), getattr(q, k+'Max')) - max(getattr(p, k+'Min'), getattr(q, k+'Min')) > 1e-6 for k in ('X', 'Y', 'Z'))

def path_clear(moving, fixed, positions):
    count = 0
    fixed_bounds = {name: shape.BoundBox for name, shape in fixed.items()}
    for xyz in positions:
        shifted = moving.copy(); shifted.translate(A.Vector(*xyz))
        shifted_bounds = shifted.BoundBox
        for name, obstacle in fixed.items():
            if overlaps(shifted_bounds, fixed_bounds[name]):
                volume = shifted.common(obstacle).Volume
                assert volume < 1e-5, ('service collision', name, xyz, volume)
        count += 1
    return count

service = []
for row in ('Lower', 'Upper'):
    for bay in (1, 2, 3):
        prefix = row+'_'
        carried = {prefix+n for n in (f'RearGate{bay}', f'RearPivotModule{bay}', f'ModuleScrew1{bay}', f'ModuleScrew2{bay}', f'ModuleNut1{bay}', f'ModuleNut2{bay}')}
        removed = {prefix+n for n in (f'RearLever{bay}', f'PivotScrew{bay}', f'PivotNut{bay}', f'PivotLockNut{bay}', f'RearGateScrew{bay}_1', f'RearGateScrew{bay}_2', f'RearGateWasher{bay}_1', f'RearGateWasher{bay}_2')}
        fixed = {n:s for n,s in shapes.items() if n not in carried|removed}
        retainer = Part.makeCompound([shapes[n] for n in carried])
        rear_positions = [(0, y, 0) for y in (0, .25, .5, 1, 2, 5, *range(10,81,5))]
        side_positions = [(x, 80, 0) for x in range(5,81,5)]
        checks = path_clear(retainer, fixed, rear_positions + side_positions)
        case_names = {n for n in shapes if n.startswith(prefix+f'Module{bay}_')}
        case = Part.makeCompound([shapes[n] for n in case_names])
        # Device reference travels with its enclosure; it is not a fixed obstacle.
        fixed = {n:s for n,s in fixed.items() if n not in case_names|{prefix+f'MacBody{bay}'}}
        checks += path_clear(case, fixed, [(0, y, 0) for y in (0, .25, 1, 5, *range(10,301,10))])
        service.append(dict(row=row, bay=bay, sampled_positions=checks, status='clear'))
        print('Service clear:', row, bay, flush=True)
report = dict(status='passed', units='mm', fit=results, portal_relief_mm=.30,
    retainer_stl_sha256=hashlib.sha256((ROOT/'options/rear-release/prints/RearRetainer.stl').read_bytes()).hexdigest(),
    service=service, service_method='Sampled B-rep intersections; not a continuous sweep.',
    sequence='Remove lever/pivot, two retainer screws and washers; retainer plus pivot module back 80, sideways 80; enclosure back 300.',
    limitations=['No physical preload, friction or strength measurement.', 'No live cables or hand-access model.',
    'Lateral 0.8 total and upward 0.4 sliding clearances remain; screw preload is intended to prevent movement when fastened.'])
(ROOT/'validation/rear-retainer-tight-fit.json').write_text(json.dumps(report, indent=2)+'\n')
