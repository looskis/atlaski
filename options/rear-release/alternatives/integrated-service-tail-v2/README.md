# Integrated rear service frame — V2 design review

**Shelved, 2026-11-27:** the selected rear-access baseline is the [original retainer with two screws](../../README.md). This directory is a historical concept, not a print recommendation.

Both compliant mechanisms now travel with the Mac enclosure. The user identified two problems with V1: its projecting bridge was bulky, and the fixed power-button flexure obstructed rear removal. V2 removes the separate service gate and replaces one enclosure half with a version carrying the rear frame, the retention leaf and the power cartridge. The front facade is unchanged.

## Operation

- **Power:** press the upper paddle. The contact nose and short leaf derive from the physically reported working compliant power prototype. The paddle is shortened by 10 mm, and its stop is repositioned to retain the nominal 2.25 mm nose-travel target. Finger force and actual switch release need a new physical test.
- **Remove:** squeeze the lower side paddle inward. Its hook retracts from behind the rear portal's side rail; pull the complete enclosed Mac straight rearward. The power cartridge, nose and their mounting move with the enclosure. The nose does not have to pass over the enclosure lip because there is no relative withdrawal motion between them.
- **Reinsert:** slide the assembly forward until the catch engages. The positive retaining face faces rearward; its forward lead-in is tapered. Full engagement, retention strength and cable handling remain physical-test requirements.

The original V1 upper bridge and lower pocket are omitted. V2 has two separate controls, placed apart so the intended release gesture does not require pressing the power paddle. No stored-energy ejection is proposed.

## Parts changed

`EnclosureWithRearTail` is based on the existing `RetainingFrame` and the original C-retainer. Rear corner bridges unite them, and the old service screw holes are closed. It replaces the existing enclosure closure half, not the fixed rack facade. The original `BaseShoe` and enclosure closure hardware remain in the concept. The former fixed power adapter is incorporated into the moving rear frame; its existing cartridge screw/nut joint is retained. A local obsolete pivot boss is removed to clear the flexure base.

`RetentionLeaf` is shown separately for motion inspection, but its root joins the rear frame; the current concept is an integral printed leaf. A replaceable insert is a possible later refinement. The initial leaf is 35 mm long, 1.2 mm thick and 3 mm wide, with a 2 mm inward release target. Final root transitions, print orientation and an inspectable engagement feature need detailing. The hook engages the existing rear portal rail in the center-bay model; a new keeper bridge is not required.

`PowerCartridge` preserves the working nose and short leaf geometry, shortens the rear extent from Y=176 to Y=166 mm and moves the travel stop accordingly. Shortening the input arm changes finger force and finger travel; functional equivalence has not been demonstrated by a print. The original device reference disagrees with the reported working raised nose, so it is not used to certify button clearance.

## Review files and verification limits

- [Assembly STEP](IntegratedRearServiceV2-draft.step) and [FreeCAD document](IntegratedRearServiceV2.FCStd).
- [Solid checks](checks.json): all three semantic parts are valid single solids.
- [Actuation checks](actuation-checks.json): no static body/cartridge or body/BaseShoe intersection; the power arm clears its fixed support and the new rear frame at 21 sampled press positions. Leaf deformation is approximated, not solved with FEA.
- [Withdrawal checks](motion-checks.json): center-bay sampling through 220 mm of rearward travel against the existing canonical rear row, with the new controls attached to the moving enclosure. The release hook is represented by a 2 mm inward translation. These are discrete checks, not a continuous full-rack sweep. Replaced module hardware is excluded; unchanged own enclosure fasteners are assumed to move with the enclosure.
- `scene.json` supplies the interactive review meshes. Mac blocks are simplified visual envelopes. Colors distinguish the moving rear frame, power mechanism and retention mechanism; they do not specify material or filament.

The printed joint strength, cyclic life, release load, cable slack, full six-bay/frame clearance, print orientation and complete physical installation remain unqualified. This is a design-review revision, not a printable production release. No existing STL, 3MF, master or print list is replaced.

Rebuild with the FreeCAD Python runtime:

```sh
/Applications/FreeCAD.app/Contents/Resources/bin/python options/rear-release/alternatives/integrated-service-tail-v2/build.py
/Applications/FreeCAD.app/Contents/Resources/bin/python options/rear-release/alternatives/integrated-service-tail-v2/check_motion.py
```
