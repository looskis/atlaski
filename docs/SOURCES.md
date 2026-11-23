# Source and license records

Original project CAD/documentation is CC BY 4.0, and scripts are MIT; see [license scope](../LICENSE.md). Third-party author and license records remain incomplete. These records remain open work in the public repository. No blanket license is asserted over third-party reference geometry; the original-work licenses do not replace its applicable terms.

## Supplied reference models

These filenames identify reference material supplied during design; they are provenance records, not dependencies on the recipient's computer.

| Reference | Use |
|---|---|
| `m4-mac-mini-step.step`, `Macmini.glb` | Mac enclosure envelope and power-button reference |
| `mount-template.step` | Rack/mount design reference |
| `JetKVM 1U Rackmount.step` | JetKVM holder reference |
| `jetkvm-device-3d-model.stp` | JetKVM fit reference |
| `Netgear GS308EP 10 Inch Rackmount centered.stl` | Switch-mount reference; actual target corrected to GS308E, 158 × 101 × 29 mm |
| `glinet-beryl-ax-10i-rm_with_secure_screw.stl` | Beryl vented cradle reference |
| `obj_1_Beryl Wall Mount.stl` | Beryl rear retention reference; curve made a separate print |

Raw source downloads are not included, but the assembly CAD includes reference geometry derived from some of these files. Mount designs also incorporate adaptations from supplied references. This packaging step does not resolve their license status.

## Recorded supplier references

- Extrusion: [Motedis 20 × 20 B-type slot 6](https://www.motedis.com/en/Aluminium-Profile-20x20-B-Type-slot-6); [recorded CAD download](https://www.motedis.com/shop/products_files/motedis-profile-20x20-b-type-slot-6.zip). The CAD uses the supplier cross-section (recorded area 162.0393 mm²).
- Internal corner connector: [recorded product reference](https://www.amazon.com/dp/B0BP244N84) and [supplemental drawing reference](https://www.hta3d.com/en/internal-3-way-corner-connector-for-20-series-profiles,-m4-thread). The connector is reconstructed from pictures/dimensions, not exact supplier CAD.

These are recorded design references; current availability and specifications have not been rechecked as part of directory cleanup. Product names identify fit targets, not endorsement.

## Recovered download origins

The following exact model IDs were recovered from the supplied files' macOS download metadata on 2026-11-22. They establish the source page, but do not by themselves establish author or license. Direct retrieval of the Printables pages returned HTTP 403 during cleanup.

| Supplied file | Confirmed origin | Remaining record |
|---|---|---|
| JetKVM 1U Rackmount.step | [Printables model 1105303](https://www.printables.com/model/1105303-jetkvm-1u-rackmount) | Verify author and license for this exact download |
| Netgear GS308EP 10 Inch Rackmount centered.stl | [Printables model 771228](https://www.printables.com/model/771228) | Author and license |
| glinet-beryl-ax-10i-rm_with_secure_screw.stl | [Printables model 1177033](https://www.printables.com/model/1177033) | Author and license |
| jetkvm-device-3d-model.stp | [JetKVM model download](https://jetkvm.com/jetkvm-device-3d-model.stp), [manufacturer documentation](https://jetkvm.com/docs/advanced-usage/3d-model) | Explicit model-redistribution terms |

The [JaredC01 JetKVM repository](https://github.com/JaredC01/JetKVM) now redirects to LabStack-Rack and lists GPL-3.0. It is a useful attribution lead, but has not been proved to be the identical supplied STEP revision; its license is not assumed to cover that file automatically.

The Mac model, mount-template and Beryl wall-mount origins still need the original download pages. Supplier extrusion redistribution terms also remain to be recorded. Resolve each affected part's terms, retain required notices and source, and update this record; exclude or replace incompatible reference-derived geometry if needed.

Additional recovered leads (not yet matched to the exact supplied geometry):

- The locally downloaded `apple-mac-mini-m4-pro.zip` originated from Sketchfab model `c0f11a5cfc05448bbefa8c721e5fb0fd`; [model page](https://sketchfab.com/3d-models/c0f11a5cfc05448bbefa8c721e5fb0fd). Exact correspondence to the assembly Mac reference and model license still need confirmation.
- `Beryl+AX+Wall+Mount.3mf` embeds designer **pcalvillo**, model ID `US1b6c1ef36d8aca`, and license label **BY-NC-SA**. Its mesh has 5,500 triangles versus 5,436 in the supplied `obj_1_Beryl Wall Mount.stl`, so this is an attribution lead rather than a verified identity. Do not label reference-derived Beryl geometry CC BY solely on the strength of the original-work license.
- The downloaded Mac mini “Rack Pro” template archive records MakerWorld model ID `US2c153ac033050c`. Author, license and correspondence to `mount-template.step` remain to be confirmed.

Signed download tokens and account identifiers are deliberately omitted from this record.
