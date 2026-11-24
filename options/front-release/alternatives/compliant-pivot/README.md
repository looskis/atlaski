# Compliant pivot — PLA prototype

A printed leaf replaces the rotating screw joint. Pressing the rear paddle bends the leaf and raises the button-contact nose; releasing it lets the leaf return toward its printed shape. The rounded nose is **1 mm taller** than the earlier hole-up lever, following the reported reach shortfall.

**Travel revision:** the button-contact tip now moves **2.25 mm**, up from 1.25 mm. Only the cartridge stop is lowered; the existing +1 mm raised nose, moving arm, leaf and adapter geometry are unchanged. If you already printed this compliant version's adapter, only reprint the cartridge. The larger deflection remains a PLA fit trial, not a fatigue-qualified mechanism.

The stop is approximately **0.74 mm lower**, accounting for the lever's arm lengths. The [revision comparison](travel-revision-checks.json) confirms that only stop material was removed.

**Physical feedback, 2026-11-23:** the user reported that this **2.25 mm travel PLA version worked**. The [test record](physical-test.json) identifies the exact print artifacts. This establishes reported successful function, not measured force, cycle life or the installation route used. CAD check files remain the generation-time records from before this report.

![Actual prototype CAD, print orientation and assembled view](preview.png)

The prototype has two printed parts:

- **FlexureAdapter** attaches to the unchanged rear portal using its existing two M3 × 8 screws and nuts.
- **FlexureCartridge** combines the fixed support, leaf, lever and travel stop into one replaceable print.

One **M3 × 12 countersunk screw and one plain M3 nut** fix the cartridge to the adapter. This is a rigid connection, not a pivot. The earlier M3 × 16 pivot screw and its two nuts are omitted. The cartridge and adapter are a matched new pair; do not mix them with the previous two-piece pivot pieces. The enclosure, side/divider panels and rear cage need no changes.

## One-set trial

- [Revised cartridge only — 2.25 mm travel](FlexureCartridge-travel2p25-one-unsliced.3mf)
- [Unsliced two-part trial plate](CompliantPivot-one-fit-trial-unsliced.3mf)
- [Adapter STL](FlexureAdapter.stl) / [STEP](FlexureAdapter.step)
- [Cartridge STL](FlexureCartridge.stl) / [STEP](FlexureCartridge.step)
- [Assembled STEP](CompliantPivot-assembled.step)

Use PLA, 100% scale and the supplied flat orientations. Print by layer. The leaf bends in the plane of the printed layers. Inspect the sliced leaf to ensure its **0.8 mm web** is continuous and fully filled; nozzle width and thin-wall handling matter. Keep supports and brim material out of the moving gaps. Start with one set rather than the previous three-set batch.

The leaf is 7 mm wide and 6.1 mm long between the fixed and moving sections, with 0.6 mm root transitions. A separate surface on the same cartridge stops the paddle's travel. It is not intended to latch or remain bent. The leaf is an initial PLA geometry, not a qualified spring specification.

## Installation

The installation route verified so far uses the **Mac temporarily removed from its enclosure**, with the printed enclosure, cage and panels retained. A straight insertion with the Mac installed catches the existing enclosure lip. Tilted or sideways insertion with the Mac installed has not been verified or ruled out; removal is a condition of the checked route, not proof that every route requires it. Do not force the leaf to get around the lip.

1. Remove the old lever, pivot module and pivot hardware. Remove the two module attachment screws from the cage.
2. Load the M3 nut into the new adapter, insert the cartridge tongue into its channel, and tighten the M3 × 12 static joining screw.
3. Approach the cage with the assembled module about 5 mm above its final position in the Mac's local base-to-lid direction. Move it forward, then lower it into place behind the portal.
4. Fit the existing two M3 × 8 cage screws. Both screwdriver paths accept a slim driver shaft up to 3 mm diameter with the cartridge assembled; a bulky bit holder will not clear the joint nut.
5. Refit the Mac gently and check that the button is fully released at rest. Verify actuation, spring return and clearance before closing the enclosure.

The [sampled installation check](installation-checks.json) covers all six bays with the Mac and attachment screws removed. Reinstalling the physical Mac and routing cables still need a fit trial. Later cartridge replacement may require the same access; this prototype does not promise an in-place swap around an installed Mac.

## Fit and verification limits

The earlier lever's physical print was reported about 1 mm short of the button. The supplied device reference instead predicts interference after adding 1 mm to the tip. Accordingly, the reference has not been silently moved to make this design pass. **Button reach and free release require a physical fit check.** The [rigid +1 mm lever](../raised-nose-lever/README.md) is available as a comparison to separate reach correction from flexure behavior.

The [checks](checks.json) cover solid and mesh validity, print orientation, static fasteners, adapter insertion and a 41-position approximate rigid-arm sweep. Device-reference intersections are listed separately. The bending calculation uses a small-angle, constant-curvature approximation; it does not simulate the whole compliant mechanism under the unknown button and finger forces. It does not establish fatigue life, creep resistance, actuation force or proof strength. Confirm that the leaf returns fully and the button releases after repeated trial presses. The hard stop limits travel but does not make excessive force harmless.

Thin sections, print orientation and a hard stop follow standard [printed-flexure design principles](https://mechanics.ju.se/Printing/Flexures.html). The geometry here is original project work. Run [build.py](build.py) with FreeCAD Python after generating the rigid raised-nose lever, then run [verify_prototype.py](verify_prototype.py). Project [licensing](../../../../LICENSE.md) applies.
