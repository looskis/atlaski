# Option A — front release

**Current printing option.** The shared enclosure and carrier prints, this option's existing plates and its printable STL geometry are preserved from the accepted build.

![Assembly](images/assembly.png)

Use all five part types from this folder; combine them with [shared parts](../../shared/README.md).

| Part | Six-Mac quantity |
|---|---:|
| FrontPanel | 2 |
| FrontRetainer | 6 |
| RearPortal | 2 |
| PowerLever | 6 |
| PivotModule | 6 |

The fixed rear portal has two captive-nut attachment points per actuator. The pivot and travel stop are in the small removable module, so actuator tuning does not require changing the portal interface.

![Power mechanism](images/power-lever.png)

To remove a Mac, release its power lever first, remove its front bezel and slide the enclosed Mac forward. Leave the other Macs installed. The rear cable-entry gaps remain available, but full connected-cable routing and front cable slack have not been checked.

**Use this option's PowerLever and PivotModule.** The rear-release power parts are different.

- [Complete FreeCAD rack](cad/complete-rack.FCStd)
- [Complete STEP rack](cad/complete-rack.step)
- [All printable instances](cad/all-print-instances.step)
- [Full print list and plate repetitions](print-list.json)
- [Assembly instructions](../../docs/ASSEMBLY.md)

The old job 09 is `jobs/09-RearPortal-unsliced.3mf`. Old jobs 12 and 13 remain the lever and module plates here. Hardware dimensions are modeled, but physical fit and strength remain unverified.

## Two-piece pivot alternative

An optional [two-piece PivotModule](alternatives/two-piece-pivot/README.md) splits the mount into a flat-printed adapter and pivot/stop cheek. It uses the same rear portal, lever and original screws, plus one M3 × 12 countersunk screw and plain M3 nut per Mac. Use the pair instead of the original job 13 module.

## Lever with upward-facing pivot hole

The [hole-up lever](alternatives/hole-up-lever/README.md) moves the finger pad to the same side as the button-contact nose. Its supplied orientation prints the pivot bore vertically. Use its one-lever or three-lever plate instead of job 12; a combined lever-and-two-piece-mount test plate is also provided.

## PLA compliant-pivot prototype

A [new two-part prototype](alternatives/compliant-pivot/README.md) replaces the rotating pivot with a printed leaf and raises the contact nose 1 mm. It uses the same rear cage holes but needs its own adapter/cartridge pair. A [rigid +1 mm nose trial](alternatives/raised-nose-lever/README.md) is also available for comparison. The user reported successful function of the 2.25 mm travel PLA compliant version on 2026-11-23; see its [physical test record](alternatives/compliant-pivot/physical-test.json). Force, fatigue life and the installation route remain unverified. The rigid raised-nose option remains a comparison trial, and the original batch plates have not been replaced.
