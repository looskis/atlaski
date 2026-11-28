# Separate rear retainer with retractable actuator — V3

**Shelved, 2026-11-27:** the selected rear-access baseline is the [original retainer with two screws](../../README.md). This directory is a historical concept, not a print recommendation.

**Design-review CAD, not a print-ready assembly.** This revision preserves both existing enclosure halves and the front facade. It replaces the separate rear retainer and adds a local keeper to the rear portal. The power mechanism mounts on a sliding carriage carried by the retainer, rather than on the enclosure.

## Proposed operation

1. **Normal:** the carriage is at its upper operating stop. The upper power paddle operates the short compliant leaf. A linked blocking finger prevents full movement of the lower retention release.
2. **Service:** lower the carriage **8 mm**. The entire power cartridge moves down in the rear view, taking its contact nose around the enclosure lip without increasing the working flexure's bend. This is a separate rigid-body motion, not an extra-long power-button press.
3. **Retainer removal:** the carriage's blocking finger has now moved clear of the retention paddle. Squeeze the lower paddle inward, withdraw the C-retainer rearward and move it sideways off the cable opening. The power mechanism leaves with the retainer; the enclosure stays in the rack.
4. **Tray removal:** withdraw the original enclosed Mac after the retainer has been set aside.

The sampled retainer path uses 110 mm rearward movement followed by 60 mm sideways movement. These are conservative route targets, not established minimum hand or cable clearances. The removed retainer must be set aside before withdrawing the tray; it is not meant to remain parked beside the tray's moving path.

## Why the slide moves down

Screening the existing power cartridge showed that a straight translation away from the button (world -X) intersects the BaseShoe. A straight rearward translation also intersects its lip. A downward service translation (world -Z) avoids that collision. A 4 mm drop still clips the enclosure during withdrawal; sampled 6, 8, 10 and 12 mm drops clear the enclosure and original portal. This draft uses 8 mm to provide nominal margin beyond the first passing sampled distance. That is a CAD choice, not a printed tolerance guarantee.

The original nose and short power flexure are preserved from the prior working prototype, with V2's 10 mm shorter rear paddle. The supplied Mac reference does not agree with the reported raised-nose physical fit, so device contact is not certified from that reference. The service motion still needs a careful physical test with the real Mac in place.

## What changes

- **Rear retainer:** a slim side retention leaf, a vertical carriage guide and a linked release interlock. There is no upper bridge or lower lift-out socket.
- **Power support:** the working cartridge capture is reused on a new movable carrier. Its screw/nut joint travels with it.
- **Rear portal:** a small keeper is added behind its side rail. A catch around the original front edge overlapped a divider, so that arrangement was rejected. The prototype portal has this keeper at the center bay only.
- **Enclosure and front facade:** unchanged. No enclosure half is fused to the retainer.

The guide has clearance and travel stops. **A positive operating/service position lock and a practical guide end-cap/assembly method still need detailing.** Without that lock, this CAD draft should not be printed and put into service. Root radii, print orientation, detent/clamp force and structural dimensions also require development after reviewing the layout.

## Review files

- [Assembly STEP](RetractableRearActuatorV3-draft.step)
- [FreeCAD document](RetractableRearActuatorV3.FCStd)
- Five `*-draft.step` files contain the revised portal, retainer, retention leaf, carriage and power cartridge. Separate retention-leaf geometry is used to show motion; its root is intended to join the retainer.
- [Solid checks](checks.json)
- [Service and removal checks](motion-checks.json)
- [Power actuation checks](actuation-checks.json)

The motion check samples both center bays, including the surrounding full-rack geometry and neighboring devices as obstacles. Replaced center-bay hardware is omitted; the existing enclosure remains a stationary obstacle. The retention leaf's released position is represented by a rigid offset, not solved elastic deformation. Interference with its intended blocking finger before the service position demonstrates the proposed interlock geometry, not proof that the printed finger is strong enough to enforce it.

The power check samples 21 rigid-arm positions against the retainer, carriage and fixed cartridge support. None of these checks qualifies contact force, fatigue, creep, cable connectors, fingers, all six bays or a continuous motion path. Simplified Mac blocks in the preview are visual context, not device-clearance evidence.

No existing STL, 3MF, source master or print list is replaced. Rebuild the concept using FreeCAD's Python runtime:

```sh
/Applications/FreeCAD.app/Contents/Resources/bin/python options/rear-release/alternatives/retractable-actuator-v3/build.py
/Applications/FreeCAD.app/Contents/Resources/bin/python options/rear-release/alternatives/retractable-actuator-v3/check_motion.py
```
