# Option B — rear release

**Design decision, 2026-11-27:** return to this screw-fastened rear-access arrangement. The separate C-retainer secured by two M3 × 8 screws per Mac is the selected rear-access baseline. The compliant-retainer, integrated-enclosure and retractable-actuator studies in `alternatives/` are shelved. The retainer was subsequently revised for a tight screw-clamped fit; prototype qualification remains unchanged.

**Tight-fit revision, 2026-11-27:** the current [RearRetainer](prints/RearRetainer.stl) has three bearing fingers contacting solid rear faces of the enclosure. The retainer has 0.30 mm relief from the rear portal in the clamped position, so the two M3 × 8 screws draw the enclosure against its front stops instead of bottoming out on the portal. Nominal axial free travel is zero. The enclosure still has 0.8 mm total lateral and 0.4 mm upward sliding clearance; screw preload and contact friction are intended to prevent rattle while fastened. This needs a physical fit/creep check. The front facade, enclosure, portal, actuator and screw locations are unchanged.

Use the updated [three-retainer print plate](jobs/03-RearRetainer-x3-unsliced.3mf), twice for six Macs. Only the retainers need reprinting. Tighten the two screws alternately until the enclosure is held firmly; do not force the relieved retainer mounting faces flush against the portal. Check for movement in all directions before duplicating the part. The three fingers are not spring-release latches.

The [original measurement](../../validation/rear-retainer-clearance-review.json) found 5.44 mm rearward slack caused by rounded enclosure corners missing the old lips. The [new check](../../validation/rear-retainer-tight-fit.json) records contact and sampled service-path checks. Illustrations below predate the new bearing fingers; use the linked current CAD for their geometry.

![Revised retainer in its seated position](images/tight-fit-assembled.png)

*Seated contact geometry. The portal, actuator and fasteners are hidden for clarity.*

![Revised retainer, shown 24 mm behind the seated position to expose the three bearing fingers](images/tight-fit-exploded.png)

*Exploded CAD view: the teal retainer is deliberately pulled back 24 mm to show the fingers. This illustrated gap is not the installed fit. Portal, actuator and fasteners are omitted for clarity.*

**Alternative prototype.** This variant replaces both Mac panels and uses its own matched power lever and pivot module. It reuses the shared enclosure and X panels.

![Front and rear](images/front-rear.png)

| Part | Six-Mac quantity |
|---|---:|
| FrontPanel | 2 |
| RearPortal | 2 |
| RearRetainer | 6 |
| PowerLever | 6 |
| PivotModule | 6 |

The front is one continuous 7 mm panel with integrated retaining lips. Each Mac has a separate rear C-retainer held by two M3 × 8 screws. The actuator module mounts on that retainer. The body is carried by the existing cage; the front lip and rear retainer prevent fore/aft escape.

![One Mac removed](images/service.png)

Service: release the small power lever, remove the two retainer screws, move that retainer rearward clear of the frame and sideways off the cables, then withdraw the Mac backward. CAD checks cover all six bays with neighbouring Macs present. Allow rear working room and cable slack; live cables and hand clearance are not validated.

**Do not use the front-release rear portal, lever or module here.** The portal currently being printed is for front release, not this variant.

- [Complete FreeCAD rack](cad/complete-rack.FCStd)
- [Complete STEP rack](cad/complete-rack.step)
- [All printable instances](cad/all-print-instances.step)
- [Full print list and plate repetitions](print-list.json)
- [Assembly instructions](../../docs/ASSEMBLY.md)

The printable C-retainer is named `RearRetainer` here; it was named `RearGate` in the earlier prototype. The tight-fit revision changes its geometry as described above. Physical fit and printed strength still require a prototype test.
