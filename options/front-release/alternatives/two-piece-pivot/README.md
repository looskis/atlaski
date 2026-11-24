# Two-piece pivot mount — front release only

The mount is split into an **AdapterPlate** and a **PivotCheek** carrying the pivot and travel stop. Both print on broad flat faces. The original rear cage/portal, enclosure, PowerLever and pivot hardware remain unchanged.

![Two flat print orientations and the assembled mechanism](preview.png)

## Print

- [One pair — first fit test](TwoPiecePivot-one-set-unsliced.3mf)
- [Three pairs — one Mac row](TwoPiecePivot-three-sets-unsliced.3mf)
- Individual STLs: [AdapterPlate](AdapterPlate.stl), [PivotCheek](PivotCheek.stl)

Use 100% scale with the supplied orientations. The adapter prints at 24 × 13 × 11 mm; the cheek at 16.8 × 25 × 9 mm. Most of each piece is a 3 mm plate, with raised joining/stop features. The adapter's transverse screw passage has a 45° teardrop roof; its nut-loading pocket stays open toward the top of the print. Inspect the slicer preview before printing; this is not a physically qualified print profile.

Print one of each per Mac. Use this pair **instead of job 13**, retaining the existing job 12 lever. Six Macs require six pairs: 12 mount pieces, adding six pieces to the default 57-piece build for a total of 63. Default complete-rack CAD and print lists still show the original one-piece modules.

## Hardware and assembly

Add **one M3 × 12 countersunk screw and one plain M3 nut per Mac**. These use the already-recorded 5.82 mm screw head and 5.45 mm across-flats × 2.27 mm nut dimensions. The new joint clamps solid faces together; it is not a moving pivot. The rectangular tongue and channel locate the cheek against rotation.

1. Remove the existing lever/pivot hardware and one-piece mount if installed.
2. Attach AdapterPlate to the unchanged cage using the original two M3 × 8 screws. Tighten these before fitting the cheek.
3. Load the new M3 nut through the adapter's open rear pocket.
4. Slide PivotCheek forward from the rear through its guide channel. Fit and tighten the added M3 × 12 screw from the cheek side.
5. Reinstall the original lever, M3 × 16 pivot screw and two locking nuts. Keep the lever free to rotate and verify button return.

For later disassembly, remove the lever/pivot first, undo the joining screw and slide the cheek rearward. Remove the cheek to regain screwdriver access to the left cage screw. No cage reprint or drilling is required.

## Checks and source

[checks.json](checks.json) records both solids/meshes, STEP and 3MF checks, six-bay obstacle checks, 41 lever positions, the keyed insertion path and preservation of original print hashes. Physical fit, force, strength and printer tolerances remain unverified. Test one pair before printing all six.

[build.py](build.py) regenerates this alternative with FreeCAD Python using the repository's existing master. `*-assembled.brep` and [the assembly STEP](TwoPiecePivot-assembled.step) are CAD references; use the two STLs or 3MF plates for printing. The existing lever in the preview is context, not an additional new part. Original-work licensing follows the [project license](../../../../LICENSE.md).

## Matching hole-up lever option

The [hole-up lever](../hole-up-lever/README.md) is compatible with these same mount pieces and hardware. Its finger pad extends toward the button-nose side so the pivot hole can face upward on the print bed. A [complete first-test plate](../hole-up-lever/LeverAndTwoPieceMount-one-set-unsliced.3mf) contains the new lever and both unchanged mount pieces.
