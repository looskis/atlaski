# Directory cleanup map

The remaining previous workspace is preserved under local `archive/2026-11-22-workspace/`. It is excluded from the share ZIP and Git. This includes old versions, studies, downloaded references, the prior archive, and unrelated private documents. Nothing in the active build depends on that archive.

On 26 November 2026, the old loose-fit enclosure source, print files, fit-workaround parts, and historical assemblies/bundles containing that enclosure were permanently removed from the local archive at the user’s request. The current measured-fit jobs 10 and 11 are unchanged.

| Previous location | Current location |
|---|---|
| `current/prints/mac/stl/` common enclosures and X panels | `shared/prints/` |
| `current/prints/mac/stl/` fascia, bezels, rear portal, lever and module | `options/front-release/prints/` |
| `current/prints/network/` | `shared/prints/` and `shared/cad/parts/` |
| `current/` complete assembly | `options/front-release/cad/complete-rack.FCStd` and `.step` |
| `concepts/rear-service-prototype/` new panels and actuators | `options/rear-release/` |
| Version folders and strength studies | Local dated archive |

The old `Fascia` is now `FrontPanel`; the front-release `FrontRetainer1/2/3` meshes are represented by one equivalent `FrontRetainer` STL printed six times. Original three-retainer plate geometry is retained. `Lever` is now `PowerLever`. Rear-release `MonolithicFront`, `RearServicePortal`, `RearGate`, `RearLever` and `RearPivotModule` become `FrontPanel`, `RearPortal`, `RearRetainer`, `PowerLever` and `PivotModule` within that option's folder.

For the current print in progress, the original **09 rear-portal, 12 power-lever and 13 pivot-module jobs** are in `options/front-release/jobs/`. Their file bytes and geometry are unchanged. Do not substitute the rear-release option's similarly named files.

Shared job numbers retain the previous numbering, so gaps are intentional. Rear-release plates have their own 01–05 numbering. Read each option's complete `print-list.json` for quantities; print the single-enclosure shoe and frame plates six times each, and the other Mac plates twice. Network parts are supplied as individual STLs and printed once.

The project is now named **Atlaski**, hosted at [looskis/atlaski](https://github.com/looskis/atlaski). The existing local workspace directory can retain its old name; the tools resolve files relative to the project root. Older ZIPs remain local and are excluded from Git. New packages use the `atlaski/` top-level directory.
