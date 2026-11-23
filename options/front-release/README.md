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
