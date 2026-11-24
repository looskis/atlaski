# Raised contact nose — reach calibration

This optional rigid lever raises the rounded button-contact tip **1.0 mm** above the previous hole-up lever. It keeps that lever's pivot, finger pad, stop contact and print orientation, and fits the same original or two-piece front-release mounts.

The change follows a physical print report on 2026-11-23: the PLA lever was approximately 1 mm short of reaching the button when fully pressed. This is an estimate, not a new measured button coordinate.

- [One lever, unsliced fit-trial plate](RaisedNoseLever-one-fit-trial-unsliced.3mf)
- [STL](RaisedNoseLever.stl) and [STEP](RaisedNoseLever.step)
- [Build source](build.py) and [geometry checks](checks.json)

Print at 100% scale in the supplied orientation. Test one before duplicating. The old device reference assumed only a 0.25 mm resting gap; raising the nose 1 mm predicts 0.75 mm interference with that reference. The physical report disagrees with it, so device clearance is explicitly unresolved. Confirm that the installed lever leaves the button fully released at rest and operates it before reaching the stop. Do not leave a preloaded button in service.

Only the local nose changes. The exported solid and closed mesh, 41 mount-clearance poses and added nose against six populated rack bays were checked. Device-reference intersections are recorded separately and are not counted as successful clearance checks. The existing three-set plates remain the previous version.

For a pivot-free experiment, see the [compliant-pivot prototype](../compliant-pivot/README.md). Project [licensing](../../../../LICENSE.md) applies.
