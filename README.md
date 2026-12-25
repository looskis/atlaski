<h1>
  <a name="atlaski"></a>
  <picture>
    <source media="(max-width: 640px)" srcset="docs/brand/atlaski-compact.jpg">
    <img src="docs/brand/atlaski.jpg" width="100%" alt="Atlaski — A rack for six Mac minis.">
  </picture>
</h1>

[**Start here**](#start-here) · [Front-release option](options/front-release/README.md) · [Rear-release option](options/rear-release/README.md) · [Project repository](https://github.com/looskis/atlaski)

A compact 2020-extrusion rack for **six Mac minis**, a **GL.iNet Beryl AX**, **JetKVM** and **Netgear GS308E**. Two Mac rows use 3.5U each; the front-facing router/JetKVM and rear-facing switch share the top 1U.

**Design candidate:** original work is licensed; reference-model attribution and license checks remain open. The license grants cover original contributions only. See [source records](docs/SOURCES.md).

**Choose one complete mounting option. Use the shared parts with either.**

| Option | Mac removal | Front panel | Status |
|---|---|---|---|
| [Front release](options/front-release/README.md) | Forward, after releasing its front bezel and power lever | Three removable bezels | Current printing option; CAD checked |
| [Rear release](options/rear-release/README.md) | Backward, after releasing its rear retainer and power lever | One continuous panel | Alternative prototype; CAD checked |

**Do not mix the panels, power levers or pivot modules between options.** Both options use the same measured-fit enclosures and already-printed X panels.

![Current front-release assembly](options/front-release/images/assembly.png)

## Start here

1. Read the [option comparison](docs/OPTIONS.md) and choose an option.
2. Use its `print-list.json` for the complete six-Mac quantities: **57 printed pieces** with either option.
3. Print the [shared parts](shared/README.md) plus that option's parts. All STL/3MF files are in millimetres, unsliced and intended for 100% scale.
4. Follow [assembly](docs/ASSEMBLY.md), [hardware](docs/HARDWARE.md) and [printing](docs/PRINTING.md).

The Mac enclosure uses a **127.17 × 127.17 mm interior** and **43.19 mm metal bearing span**, based on measured 127.07 × 127.07 × 43.09 mm hardware: 0.10 mm total nominal clearance. This is the low-clearance enclosure in both options.

## Files

- `shared/` — one copy of common enclosure, X-panel and network prints.
- `options/front-release/` — current matched panels, lever, module, plates and complete CAD.
- `options/rear-release/` — alternative matched parts, plates and complete CAD.
- `source/` — editable solid masters, assembly placements and dimension records.
- `tools/` — portable-path export, verification and packaging scripts.
- `validation/` — geometry/export checks and preserved design evidence.
- `docs/` — assembly, hardware, source records and compatibility notes.

Each option contains `cad/complete-rack.FCStd` and `.step`. Individual printable STEP solids are in its `cad/parts/` and in `shared/cad/parts/`. These are direct-edit CAD solids, not a fully constrained parametric feature history. See [source editing](source/README.md).

## Scope and status

Frame: **258 × 200 × 410 mm outside**, 218 × 160 × 370 mm inside. The upright cut length is 400 mm; modeled connector caps account for the extra overall height. UPS and keystone panels are not part of this layout.

CAD clearance and export checks have passed. Physical fit, load capacity, full live-cable routing, router retention and antenna clearance are not qualified. Test one enclosure/actuator fit before repeating small parts. [Validation scope](docs/VALIDATION.md).

Original CAD and documentation use **CC BY 4.0**; scripts use **MIT**. See [license scope](LICENSE.md). This is a **design candidate**: third-party model attribution and license verification are still pending in [source records](docs/SOURCES.md). The original-work licenses do not override third-party terms.

For existing users, [old-to-new paths](docs/MIGRATION.md) explain the cleanup. Historical work stays in the local `archive/` and is **not included in the share ZIP**. The release is built from an explicit file allowlist and contains no financing documents, old studies, app logs or machine-specific home paths.
