# Printing

All files are millimetre geometry at 100% scale. The 3MF files are **unsliced plates**, not printer profiles or G-code. Existing plates use a nominal 270 × 270 mm bed layout; check fit on your own printer. The widest single part is the 258 mm Mac front panel.

Select **one option's** `print-list.json`. It contains shared parts and only that option's matching parts, with full six-Mac quantities. These are total-build quantities, not a claim that previously printed pieces need printing again.

The current enclosure pair is [job 10 — BaseShoe](../shared/jobs/10-BaseShoe-unsliced.3mf) and [job 11 — RetainingFrame](../shared/jobs/11-RetainingFrame-unsliced.3mf). Both use the measured-fit revision; print them together without the old spacer rings.

## Common orientations

- BaseShoe: base outer face down. RetainingFrame: outer top face down, locating features upward.
- BottomX: bottom outer face down. TopX: top outer face down.
- LeftX/RightX: outer face down. Dividers: X-max broad face down, nut-loading access upward.
- Network: use the supplied STL orientation. The Beryl rear curve prints on its flat end; fit it as a separate piece.

## Option-specific orientations

- Front-release FrontPanel: rear face down; mounting recesses upward. FrontRetainer: front face down.
- Rear-release FrontPanel: front face down.
- Both RearPortal files: broad rear face down. The front-release portal is 9.6 mm in print height; the rear-release portal is 6 mm.
- Both PowerLever files: flat bottom down. Clear any bridging from their 3.3 mm pivot bores.
- PivotModule: mounting-plate edge down; support the projecting arm/pivot as needed.
- Rear-release RearRetainer r3: reinforced rear arm faces down, as supplied. The spine is raised 4 mm above those faces; support beneath the spine and inspect the other overhangs in the slicer. Keep support clear of the screw bores and bearing faces.

Check bridge and support behaviour around nut pockets, countersinks and raised features in the slicer. No material, wall count, infill or support profile has been qualified for a load rating. The saved meshes passing checks does not establish a successful print process.

The enclosure target is only **0.10 mm total** clearance against the measured device. Print one matched shoe/frame first. For a power mechanism, test one lever and one module before duplicating. A correctly printed front-release portal can remain fixed while its small actuator parts are revised.

## Rear-release reinforced retainer revision

The active [RearRetainer plate](../options/rear-release/jobs/03-RearRetainer-x3-unsliced.3mf) uses the approved r3 reinforcement: deeper top/bottom arms, triangular braces and washer-bearing screw pads. It contains three identical one-piece retainers; print twice for six Macs. The supplied footprint is 69 × 154 mm per part, with 20 mm build height. The reinforcement uses the same filament as the rest of the retainer; the orange illustration is only a highlight.

Only the rear retainers need reprinting. The facade, enclosure, X panels, portal and actuator parts are unchanged. Install each retainer with two M3 × 16 socket-head screws and two 7 × 3.2 × 0.5 mm steel washers, reusing the existing M3 nuts. Do not use the previous M3 × 8 countersunk retainer screws.

The 3MF is unsliced geometry. Set the material, walls, infill and supports in the slicer. Remove support from all three enclosure-contact faces and from the raised spine. The user accepted the approximately 0.34 mm displacement predicted for the 30 N simulation; this is not a measured printed-part result or an infill-qualified load rating.
