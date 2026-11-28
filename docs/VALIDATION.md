# Validation and limitations

`validation/release-checks.json` records the current packaging checks. `validation/baseline/` preserves the earlier design checks; `validation/master-links.json` records the mapping from existing assembly geometry to the consolidated print masters.

The cleanup originally preserved all 29 selected STL files byte-for-byte. The 2026-11-27 tight-fit rear-retainer revision changes one STL and its three-copy plate; the other 28 STL files, including the current front-release rear portal and power lever, remain preserved. The original baseline is retained and the authorized revision is recorded in `source/revisions/rear-retainer-tight-fit.json`. The original 13 shared/front-release 3MF plates are preserved. Five new unsliced rear-release plates arrange the existing rear-release meshes. Both complete assemblies are regenerated from the same solid masters used by their print parts.

Release validation checks STL closure, solid validity, print orientation and master/mesh surface dimensions and volume; plate geometry and quantities; both complete STEP/native exports; all 57 printed instances per option; documentation links; and known private paths/metadata. Whole-assembly STEP volume tolerance is 0.01%, allowing numerical integration variation in detailed reference-device geometry; printed-solid export tolerance is 0.005%, with individual part dimensions also checked within 0.001 mm. Surface bounds are measured from tessellated faces because the JetKVM reference contains trimmed spline control points outside its physical boundary. Plate volumes are calculated in double precision around their centers to avoid translation-dependent mesh rounding. See the report for actual differences and thresholds.

Earlier recorded checks cover rear-release collision, retainer removal, nut insertion and driver access, and the front-release power-actuator interface. Those checks are evidence about the recorded geometry; they are not a new structural analysis or physical qualification. Baseline JSON records can contain historical relative filenames that now live in the local archive. They are not active build dependencies.

## Reported physical result

On 2026-11-23, the user reported that the PLA compliant-pivot version with 2.25 mm nominal tip travel and a 1 mm raised nose worked. The [physical test record](../options/front-release/alternatives/compliant-pivot/physical-test.json) pins this report to the print artifact hashes. This is evidence of reported successful function, not measured actuation force, release clearance, fatigue life or performance across all six bays. The installation route used was not reported.

## Still requiring physical verification

- Printer/material behavior at the measured enclosure's 0.10 mm total nominal clearance.
- Approximately 1 mm power-button travel, comfortable actuation force and reliable release.
- Fastener fit with actual hardware, especially assumed countersink angle, network nuts and extrusion T-nuts.
- Load capacity, long-term creep, cable bend radii, antenna clearance and Beryl retention force.
- Rear-release service access with real cables and populated neighboring equipment.

The rear-release option remains a prototype. The front-release option is the current printing design, not a claim that a complete six-Mac rack has passed physical testing. Keep the small actuator parts replaceable and test one position before duplicating them.

## Tight-fit rear retainer

`tools/check_rear_retainer_fit.py` fails on the original retainer and passes when the three bearing fingers are present. It checks no enclosure interference at the seated position, contact at 0.05 mm rearward displacement, 0.30 mm portal relief, and sampled removal paths for all six bays. See [results](../validation/rear-retainer-tight-fit.json). This is geometric evidence, not a continuous collision sweep or a measurement of clamping force, printed tolerances, lateral holding friction or long-term creep.

## Approved reinforced rear retainer (r3)

The active retainer is the exact washer-supported geometry accepted on 2026-11-27. The user accepted approximately 0.34 mm modeled displacement under the 30 N comparison load. The [analysis record](../validation/rear-retainer-reinforcement-analysis.json) retains the two mesh sizes, idealized support assumptions and limitations. The [approval record](../source/revisions/rear-retainer-r3-approval.json) pins the approved assembly-space solid. Rebuilding normalizes only the print pose; it does not alter that geometry.

The prior thin-arm tight-fit master and record remain in `source/revisions/`. Hardware changes to two M3 × 16 socket-head screws plus two M3 flat washers per retainer; the twelve existing retainer nuts are reused. The [reinforcement check](../validation/rear-retainer-reinforced.json) verifies the approved solid, hardware clearance, nut coverage and print bounds. The removal-path check covers both rows. Simulation acceptance is not a physical print qualification.
