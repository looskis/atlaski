# Structural screening history

These reports compare the r2 tight-fit retainer and X plates with proposed reinforcement. They were produced against base commit `f4444c0c3a545b0351ceeaf1ea0388288b6a1cf2`. Statements that a candidate has not been promoted describe that historical review stage.

The washer-supported candidate was subsequently accepted and promoted as r3. The active approval, geometry hash and numerical comparison are in `source/revisions/rear-retainer-r3-approval.json` and `validation/rear-retainer-reinforcement-analysis.json`. Use `tools/rebuild_tight_rear_retainer.py` for the active production geometry.

The exploratory scripts in this directory read the working tree and intermediate `.build/` outputs. Reproducing the original comparison requires the base-commit geometry; do not run them against r3 and interpret the output as the original comparison. The original solver evidence is retained in `rear-access-stress/solver-evidence.zip`.

All results are idealized structural screening, not physical qualification of a printed rack. The accepted 0.341 mm displacement is for a 30 N comparison load, a homogeneous 2000 MPa elastic solid and idealized washer supports.
