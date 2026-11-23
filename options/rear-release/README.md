# Option B — rear release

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

The printable C-retainer is named `RearRetainer` here; it was named `RearGate` in the earlier prototype. No geometry change is implied by the clearer filename. Physical fit and printed strength still require a prototype test.
