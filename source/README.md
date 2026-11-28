# Editing and rebuilding

`print-masters/` contains the 29 unique printable BREP solids in print orientation. `parts.json` maps each master to its STL, quantity and orientation. These are direct-edit solid masters, not fully constrained sketches or a preserved parametric feature tree. Open the exported STEP parts in your CAD editor, make changes, and replace the corresponding BREP master in the same coordinate system.

`assemblies/` contains the canonical Mac row for each option and the shared frame/network components. Printed instances reference the same masters through rigid placements. Reference devices and hardware use the separate `geometry/` solids. `layout.json` places the two rows. `parameters/` records design dimensions and provenance; changing those JSON records alone does not rebuild a solid.

## Tool workflow

Use the Python runtime bundled with FreeCAD (tested with the macOS FreeCAD application). A compatible Python with the FreeCAD, Part and Mesh modules also works. `FREECAD_LIB` can specify the module directory. All project paths resolve relative to these scripts, not a particular user's home directory.

```sh
# macOS example, run from the project root
FC_PY=/Applications/FreeCAD.app/Contents/Resources/bin/python
"$FC_PY" tools/export_cad.py
"$FC_PY" tools/create_jobs.py
"$FC_PY" tools/validate.py
python3 tools/package.py
python3 tools/verify_release.py
```

To regenerate native documents after the STEP export, launch `tools/save_native.FCMacro` in FreeCAD with `ATLASKI_PROJECT_ROOT` set to the project's absolute directory. For example, on macOS:

```sh
ATLASKI_PROJECT_ROOT="$PWD" /Applications/FreeCAD.app/Contents/MacOS/FreeCAD "$PWD/tools/save_native.FCMacro"
```

The macro closes its FreeCAD process when finished; use a separate instance with no unsaved work.

`export_cad.py` preserves released STL meshes by default. Its explicit `--remesh` option updates STL geometry only. After editing geometry, regenerate affected print plates, update the hashes in `parts.json` and `jobs.json`, regenerate option print lists, rebuild native documents, and rerun validation. The included plate generator rebuilds only rear-release plates; retained front-release/shared plates must be updated separately if their geometry changes. Baseline preservation checks intentionally fail when released geometry is changed; retain the old baseline and record a deliberate new version. Do not overwrite a baseline merely to hide an unexplained failure.

`tools/package.py` refuses packaging unless validation passes. It creates a SHA-256 manifest and a ZIP using an explicit allowlist. `verify_release.py` checks an extracted package without requiring FreeCAD.

Historical generators and studies remain in the local archive. They may require their original folder structure and external reference files; they are not dependencies of this portable build.

## Reinforced rear retainer

The original and thin-arm tight-fit masters are preserved in `revisions/`. The approved r3 assembly-space solid is `revisions/rear-retainer-r3-approved-assembly.brep`; its approval record pins its hash. `tools/rebuild_tight_rear_retainer.py` rebuilds the active reinforced master, printable STL/STEP, updated screw/washer references and rear assembly exports from that solid. It normalizes the print pose and updates assembly placements without changing the approved shape.

Then run `tools/create_jobs.py --part RearRetainer`, regenerate native CAD with `ATLASKI_OPTION=rear-release` and the native macro, run `tools/check_rear_retainer_fit.py`, and run full validation. The original print baseline remains unchanged; the revision record explicitly authorizes the changed retainer hash. Do not rerun historical candidate generators against current assemblies without restoring their recorded source revision.
