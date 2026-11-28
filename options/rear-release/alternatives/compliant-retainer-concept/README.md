# Rear retainer with a compliant top latch — design draft

**Shelved, 2026-11-27:** the selected rear-access baseline is the [original retainer with two screws](../../README.md). This directory is a historical concept, not a print recommendation.

**For visual review, not printing or installation.** The front facade is preserved. This is a central-bay concept built from the existing rear C-retainer, with new fixed receivers at the original upper and lower screw locations.

The top spring cartridge has a rear paddle and a hook beneath a fixed bridge. Pressing the paddle down clears the hook. The lower rigid tongue rests in an upward-open receiver. The intended removal sequence is to release the existing power lever first, press the latch, move the retainer rearward approximately 10 mm, then lift approximately 5 mm to disengage the lower tongue. Continue along a suitable cable-clearing removal path. **These travel values are layout targets, not a validated complete service sequence.** No spring-driven cassette ejection is included.

The existing retainer is cut locally around its former screw seats. Fixed receivers take over those attachment locations; the screws remain installation fasteners. Their final lengths, anti-rotation details and bearing areas require selection. The spring cartridge's attachment, root transitions and retaining details also remain to be completed. Do not treat the drawn friction-free side capture as a finished cartridge mounting joint.

The initial leaf is 25 mm long, 12 mm wide and 1.2 mm thick. The preview applies an illustrative small-deflection cantilever shape with 2.3 mm displacement at the hook and extra paddle displacement beyond it. This is a motion illustration, not FEA, a spring-force prediction or fatigue validation. The lower stop is positioned below the paddle's illustrated travel.

## Review files

- [Assembled STEP](RearLatchConcept.step)
- [Native FreeCAD document](RearLatchConcept.FCStd)
- Individual `*Draft.step` files contain the four new parts.
- [Geometry checks](checks.json) record four valid single solids and zero pairwise overlap at rest.
- [Context overlap check](static-context-overlaps.json) found no overlaps with the existing canonical rear row after excluding the original center retainer and its two mounting screw/nut pairs. This is a static center-bay check; the full rack, neighboring rows, hand access and moving service path remain unchecked.
- `scene.json` supplies the preview meshes. White cassette blocks are simplified context envelopes, not detailed device models. The original power actuators are shown for context; their independent removal requirement remains.

Rebuild the draft with the FreeCAD Python runtime:

```sh
/Applications/FreeCAD.app/Contents/Resources/bin/python options/rear-release/alternatives/compliant-retainer-concept/build.py
```

No STL, 3MF, production print list or released master was replaced. The design decision for review is whether this upper press-tab / lower locating-tongue arrangement is preferable to a guided release operating two catches.
