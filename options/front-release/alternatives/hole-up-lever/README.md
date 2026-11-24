# Lever with its pivot hole facing upward for printing

The finger pad now extends to the **same side of the shaft as the button-contact nose**. The supplied print orientation puts the 3.3 mm pivot bore vertically through the layers, with both end features rising from the same bed-facing side.

**Physical feedback, 2026-11-23:** the printed PLA lever was reported approximately 1 mm short of reaching the button. The original files below are retained for comparison. See the [raised-nose fit trial](../raised-nose-lever/README.md) and [compliant-pivot prototype](../compliant-pivot/README.md) for the next iteration. The compliant version at 2.25 mm travel subsequently received a successful user report; the rigid raised-nose option remains a comparison trial.

![Print orientation and the lever on the two-piece mount](preview.png)

## Print files

- [One lever](HoleUpLever-one-unsliced.3mf)
- [Three levers](HoleUpLevers-x3-unsliced.3mf)
- [One complete test set: lever + both mount pieces](LeverAndTwoPieceMount-one-set-unsliced.3mf)
- [Three complete sets: compact nine-part plate](LeverAndTwoPieceMount-three-sets-compact-unsliced.3mf)
- [Single STL](HoleUpLever.stl) and [editable STEP](HoleUpLever.step)

All plates are unsliced, in millimetres, at 100% scale. Use the supplied side orientation; do not turn it back onto the broad paddle face. The oriented lever measures approximately **6.6 × 54.28 × 14.69 mm**, with **123.64 mm²** of bed contact. Inspect the narrow starting footprint and nose in the slicer before printing; adhesion and physical print performance are not qualified.

## Three-set print plate

The compact plate contains **three levers, three adapter plates and three pivot cheeks**, centered on a **270 × 270 mm** bed. Its part footprint is **90 × 81.6 mm**, with at least **8 mm between part bounding boxes**, leaving room for up to **3 mm brims**. Print this plate twice for six Macs.

**Print by layer and preserve the supplied positions and orientations** when importing; disable automatic arrangement. The plate is an unsliced geometry file, so select your own printer, material and process settings. Sequential printing by object has not been checked for print-head clearance.

![Compact three-set plate, viewed from above](three-set-layout.png)

The taller levers are grouped together to shorten moves once the mount pieces finish. The layout was selected by comparing tours through part cross-section centers at 15 heights. Its weighted tour length is about 46% shorter than three copies of the one-set layout placed in a row. This is a geometric travel proxy, **not a measured reduction in G-code travel or print time**. Part geometry is unchanged; the export checks verify all nine closed meshes, their placement and their bed contact.

See [layout measurements and checks](three-set-layout.json). Run [optimize_three_sets.py](optimize_three_sets.py) with FreeCAD Python after generating the lever and two-piece mount files to regenerate this plate and preview.

## Fit and compatibility

The 12 × 12 mm finger pad moves laterally by 5 mm. The pivot, bore size, forward dogleg, button-contact nose, lever length and stop-contact area remain unchanged. The nominal button press is still 1 mm. No additional screws or cage modifications are required for this lever.

Use this lever instead of the original job 12 lever. It has been checked with both the original one-piece front-release pivot module and the accepted [two-piece mount](../two-piece-pivot/README.md). It is not a rear-release lever. The combined test plate includes exactly these same two mount STLs plus the new lever; mount geometry and hardware are unchanged.

[Checks](checks.json) cover preserved functional geometry, 41 motion positions, the moved pad against all six populated bays, closed print meshes, STEP/3MF exports and original-print hash preservation. Physical fit and actuation still need a first test print. The original default print files and complete-rack CAD remain available; this is a documented alternative.

Run [build.py](build.py) with FreeCAD Python to regenerate this version. It uses only repository files. Licensing follows the [project license](../../../../LICENSE.md).
