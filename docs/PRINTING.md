# Printing

All files are millimetre geometry at 100% scale. The 3MF files are **unsliced plates**, not printer profiles or G-code. Existing plates use a nominal 270 × 270 mm bed layout; check fit on your own printer. The widest single part is the 258 mm Mac front panel.

Select **one option's** `print-list.json`. It contains shared parts and only that option's matching parts, with full six-Mac quantities. These are total-build quantities, not a claim that previously printed pieces need printing again.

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
- Rear-release RearRetainer: rear spine face down; support its thinner arms.

Check bridge and support behaviour around nut pockets, countersinks and raised features in the slicer. No material, wall count, infill or support profile has been qualified for a load rating. The saved meshes passing checks does not establish a successful print process.

The enclosure target is only **0.10 mm total** clearance against the measured device. Print one matched shoe/frame first. For a power mechanism, test one lever and one module before duplicating. A correctly printed front-release portal can remain fixed while its small actuator parts are revised.
