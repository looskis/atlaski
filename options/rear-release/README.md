# Option B — rear release

**Active retainer: r3 reinforced, approved 2026-11-27.** The screw-fastened rear-access arrangement remains selected. Each retainer is one printed part with three bearing fingers, nominal 10 mm deep top/bottom arms, triangular braces and washer-bearing screw pads. Use **two M3 × 16 socket-head screws and two steel M3 flat washers (7 × 3.2 × 0.5 mm)** per Mac, reusing the existing captive nuts. The front facade, enclosure, X panels, rear portal and power actuator are unchanged.

![Approved reinforcement highlighted in orange](images/reinforced-retainer.png)

*Orange highlights added material in the same one-piece print; it is not a separate component or material.*

The user accepted the modeled 30 N displacement of approximately **0.34 mm**. The prior retainer gave approximately 2.19 mm under the comparison load case. These are homogeneous-solid simulations with idealized supports, not physical load ratings. See the [analysis and assumptions](../../validation/rear-retainer-reinforcement-analysis.json).

Use the updated [three-retainer print plate](jobs/03-RearRetainer-x3-unsliced.3mf), twice for six Macs, or the [individual STL](prints/RearRetainer.stl). Only the retainers need reprinting. The supplied print pose places the reinforced rear arm faces on the bed; support beneath the spine, which is raised 4 mm, and inspect the overhangs. See [printing instructions](../../docs/PRINTING.md).

Three bearing faces contact the enclosure with zero nominal axial free travel. A 0.30 mm relief at the rear portal lets the screws clamp the enclosure against its front stops. Tighten alternately until held firmly; do not force the relieved mounting faces flush against the portal. The 0.8 mm total lateral and 0.4 mm upward sliding clearances remain; screw preload and friction are intended to prevent rattle when fastened. Confirm the actual printed fit.

The [original clearance finding](../../validation/rear-retainer-clearance-review.json) records the old 5.44 mm rearward slack. The [current checks](../../validation/rear-retainer-tight-fit.json) cover seated contact and sampled removal in all six bays. The compliant-retainer, integrated-enclosure and retractable-actuator studies in `alternatives/` remain shelved.

**Alternative prototype.** This variant replaces both Mac panels and uses its own matched power lever and pivot module. It reuses the shared enclosure and X panels.

![Front and rear](images/front-rear.png)

*Overall layout illustration predates the reinforced retainer and its washer hardware; use current CAD for those details.*

| Part | Six-Mac quantity |
|---|---:|
| FrontPanel | 2 |
| RearPortal | 2 |
| RearRetainer | 6 |
| PowerLever | 6 |
| PivotModule | 6 |

The front is one continuous 7 mm panel with integrated retaining lips. Each Mac has a separate rear C-retainer held by two M3 × 16 socket-head screws with flat washers. The actuator module mounts on that retainer. The body is carried by the existing cage; the front lip and rear retainer prevent fore/aft escape.

![One Mac removed](images/service.png)

Service: release the small power lever, remove the two retainer screws and washers, move that retainer rearward clear of the frame and sideways off the cables, then withdraw the Mac backward. CAD checks cover all six bays with neighbouring Macs present. Allow rear working room and cable slack; live cables and hand clearance are not validated.

**Do not use the front-release rear portal, lever or module here.** The portal currently being printed is for front release, not this variant.

- [Complete FreeCAD rack](cad/complete-rack.FCStd)
- [Complete STEP rack](cad/complete-rack.step)
- [All printable instances](cad/all-print-instances.step)
- [Full print list and plate repetitions](print-list.json)
- [Assembly instructions](../../docs/ASSEMBLY.md)

The printable C-retainer is named `RearRetainer` here; it was named `RearGate` in the earlier prototype. The tight-fit revision changes its geometry as described above. Physical fit and printed strength still require a prototype test.
