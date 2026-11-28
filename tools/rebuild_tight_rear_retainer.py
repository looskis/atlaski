"""Build the screw-clamped retainer revision from the preserved original solid.

Dimensions are in the center-bay assembly frame. Only the retainer changes.
The three 5.5 mm wide fingers bear on solid enclosure rear faces at Y=131.
A 0.30 mm portal relief transfers screw load into the enclosure/front stops.
"""
import hashlib
import json
import zipfile
from cad_runtime import FreeCAD as A, Part, Mesh, ROOT, load_entry
V = A.Vector
entries = {e['name']: e for e in json.loads((ROOT/'source/assemblies/rear-release.json').read_text())}
original = dict(entries['RearGate2'], master='source/revisions/rear-retainer-r1-original.brep')
gate = load_entry(original)
for x, z, height in [(99, 55.2875, 27.7125), (153.5, 55.2875, 27.7125), (153.5, 162.2875, 28)]:
    gate = gate.fuse(Part.makeBox(5.5, 13, height, V(x, 131, z)))
relief = load_entry(entries['RearServicePortal']); relief.translate(V(0, .30, 0))
gate = gate.cut(relief).removeSplitter()
assert gate.isValid() and len(gate.Solids) == 1
placement = entries['RearGate2']['placement']
inverse = A.Placement(V(*placement['translation']), A.Rotation(*placement['quaternion'])).inverse()
gate.Placement = inverse.multiply(gate.Placement)
parts = json.loads((ROOT/'source/parts.json').read_text())
part = next(p for p in parts if p['id'] == 'rear-RearRetainer')
gate.exportBrep(str(ROOT/part['master']))
vertices, triangles = gate.tessellate(.025)
mesh = Mesh.Mesh([[vertices[k] for k in t] for t in triangles])
mesh.write(str(ROOT/part['stl']))
gate.exportStep(str(ROOT/part['group']/'cad/parts/RearRetainer.step'))
part['sha256'] = hashlib.sha256((ROOT/part['stl']).read_bytes()).hexdigest()
part['source_record'] = 'Rear-service prototype / screw-clamped tight-fit revision 2026-11-27'
(ROOT/'source/parts.json').write_text(json.dumps(parts, indent=2)+'\n')
baseline = json.loads((ROOT/'validation/baseline/print-file-preservation.json').read_text())
revision = dict(date='2026-11-27', part_id=part['id'], stl=part['stl'],
    original_sha256=baseline[part['stl']]['sha256'], revised_sha256=part['sha256'],
    original_master=original['master'], reason='User requested a tight screw-retained enclosure fit.',
    bearing_fingers=3, nominal_axial_clearance_mm=0, portal_axial_relief_mm=.30,
    limitations='CAD fit only. Clamp preload, friction, printed tolerances and strength require physical testing.')
(ROOT/'source/revisions/rear-retainer-tight-fit.json').write_text(json.dumps(revision, indent=2)+'\n')
# Refresh only affected assembly exports and native objects; preserve other options.
manifest = json.loads((ROOT/'options/rear-release/assembly.json').read_text())
assembled, printed = [], []
for entry in manifest:
    shape = load_entry(entry); shape.translate(V(0, 0, entry['z_offset_mm']))
    if entry['visible']: assembled.append(shape)
    if entry['printed']: printed.append(shape)
for filename, shapes in [('complete-rack', assembled), ('all-print-instances', printed),
    ('mac-row', [load_entry(e) for e in entries.values() if e['visible']])]:
    Part.makeCompound(shapes).exportStep(str(ROOT/f'options/rear-release/cad/{filename}.step'))
for path in ['options/rear-release/cad/complete-rack.FCStd', 'shared/cad/printable-solids.FCStd']:
    with zipfile.ZipFile(ROOT/path) as archive:
        view_data = {name: archive.read(name) for name in archive.namelist()
                     if name == 'GuiDocument.xml' or name.startswith(('LineColorArray', 'PointColorArray', 'ShapeAppearance'))}
    doc = A.openDocument(str(ROOT/path))
    if 'complete-rack' in path:
        for entry in manifest:
            if entry.get('part_id') == part['id']:
                shape = load_entry(entry); shape.translate(V(0, 0, entry['z_offset_mm']))
                doc.getObject(entry['instance']).Shape = shape
    else:
        doc.getObject('rear_RearRetainer').Shape = gate
    doc.recompute(); doc.save(); A.closeDocument(doc.Name)
    # Headless FreeCAD omits the GUI payload; retain visibility and appearance.
    with zipfile.ZipFile(ROOT/path, 'a', zipfile.ZIP_DEFLATED) as archive:
        existing = set(archive.namelist())
        for name, data in view_data.items():
            if name not in existing: archive.writestr(name, data)
print('Updated retainer master, STL, STEP and affected assembly/native CAD.')
