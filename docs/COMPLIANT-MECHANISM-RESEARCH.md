# Compliant retention and release for the rear Mac cage

**Decision update, 2026-11-27:** the user selected the original [screw-fastened rear retainer](../options/rear-release/README.md). The recommendations below are retained as historical research; the compliant-retention concepts are not the selected design.

Research date: 2026-11-26. Status: concept review, not qualified hardware or a change to the print jobs.

## Recommendation

Prototype a **positive hook latch operated by one accessible rear pad**, preferably as a replaceable spring cartridge. Keep the front facade unchanged. Use rigid locating features to position the C-retainer and carry its loads; use the compliant element to engage and retract the hook. Arrange the closed state with little or no imposed spring deflection. Start with a straight leaf; fold it into a U only if the available length demands it. The next alternative is a guided flexure slider if a straight button motion or linkage between remote retention points proves necessary.

This is an engineering recommendation for this rack, not a demonstrated fit. A compliant latch can eliminate the two service screws, but releasing it does not by itself remove the C-retainer around the power mechanism and cables. **Press, then manually pull** is the first target. Treat assisted pop-out as a separate second feature, after the release path works.

The central principle has direct precedent: Bayer describes a rigid lug on one side and a releasable hook on the other, and recommends the joint return to a stress-free state after assembly. That is a promising starting point for an always-installed retainer. [Bayer guide, PDF pp. 3–5](https://fab.cba.mit.edu/classes/S62.12/people/vernelle.noel/Plastic_Snap_fit_design.pdf).

## What the existing project establishes

- [Rear-release assembly](../options/rear-release/README.md): six separate C-retainers, each fastened by two M3 × 8 screws. The power actuator mounts on the retainer. The existing cage carries the body; front lips and the rear retainer block fore/aft escape.
- [Rear-release parameters](../source/parameters/rear-release.json): nominal axial cassette clearance is 0.15 mm; the retainer opens to the right in world X. This clearance is not a measured usable push-to-release stroke.
- [Printing guidance](PRINTING.md): the retainer prints rear-spine-face down, with support for thinner arms. The enclosure target is 0.10 mm total clearance against the measured device. This is a device/enclosure fit target, not evidence of sliding force. No material or print process is qualified for a load rating.
- [Existing compliant power pivot](../options/front-release/alternatives/compliant-pivot/README.md): the user reported the 2.25 mm travel PLA version worked on 2026-11-23. Its leaf bends briefly and returns; that report does not establish retention duty, fatigue life or suitability for permanent preload.

“Rear axis” and “MagMe cage” are interpreted here as the project's rear-release Mac mini assembly. The user permits any release feel but explicitly wants the front facade preserved.

### Geometry reviewed directly

The following were measured by loading the existing BREP solids with FreeCAD and applying their recorded assembly placements on 2026-11-26. These are nominal CAD dimensions, not physical measurements or validation of a new mechanism.

| Existing feature | Inspection result | Design consequence |
|---|---|---|
| [RearRetainer master](../source/print-masters/rear-RearRetainer.brep) | Print-orientation bounding box: 69 × 151 × 15.85 mm | Plenty of overall height does not establish free space for a spring; the C opening serves cables and the actuator. |
| [RearPortal master](../source/print-masters/rear-RearPortal.brep) | Print-orientation bounding box: 217 × 153.4 × 6 mm | Keepers need a deliberate attachment and load path into this portal. |
| [Three retainer placements](../source/assemblies/rear-release.json) | 70 mm pitch; 69 mm overall width, leaving 1 mm between adjacent bounding boxes | Do not assume room for side-squeeze fingers or outward-flexing tabs between bays. |
| Retainer screw locations in the same assembly | 143 mm between upper/lower screw centers | Two replacement tabs at those locations should not be assumed comfortable to pinch simultaneously. Favor one accessible pad or a deliberate sequential release. |
| [Existing service-path evidence](../validation/baseline/rear-release-geometry.json) | Retainer moves 80 mm rearward, then 60 mm sideways; recorded for all six bays | A snap latch alone does not remove this cable-clearing maneuver. These are stages of the existing checked path, not proven minimum clearances. |

The three print-master solids inspected (retainer, portal and power lever) reported valid in FreeCAD. No new latch geometry, interference sweep or strength simulation was performed.

## Ten candidate architectures

These are ten design candidates, **not ten unrelated physical principles**. Folded leaves and detents are snap-fit variants; a living hinge needs a latch; an ejector needs a retaining mechanism. Suitability is project-specific engineering judgment, not a published ranking.

| Candidate | How it works | Project fit and main tradeoff | Decision |
|---|---|---|---|
| **1. Cantilever hook with release pad** | A leaf bends while its hook passes a keeper, then returns behind a shoulder. Press the pad to clear the shoulder. | Few parts; positive retention with little rest deflection. Must prevent pull loads from peeling the hook open. Needs leaf length and an overtravel stop. | **First prototype.** |
| **2. U-shaped / folded-leaf hook** | The hook moves through a longer bending path folded into the available space. | Useful if a straight leaf cannot fit. Curved roots and coupled arm motion complicate strain prediction; narrow slots need reliable printing. | **Packaging variant of 1.** |
| **3. Torsion-bar rocker** | Pressing one side twists supporting bars and lifts the opposite hook. | Natural thumb action and mechanical advantage. Twisting FDM bars introduces a different failure mode from the existing bending leaf. | Compare if rocker access is better. |
| **4. Flexure-guided slider / parallelogram** | Parallel leaves guide a carriage carrying the hook; a pad translates it to unlock. | More controlled withdrawal; can drive a rigid link between remote catches. Consumes area; parasitic motion and stop alignment matter. | **Second architecture.** |
| **5. Bistable over-centre flexure** | A toggle crosses an energy barrier between closed and open states. | Can stay open without holding a pad. More nonlinear tuning and print sensitivity; bistability alone proves neither retention strength nor low stored strain. | Only if stay-open is useful. |
| **6. Annular snap or split collet** | A ring expands over a bead, or fingers spread around a plug; squeeze/collar release disengages it. | Natural around round interfaces. Poor match to this open rectangular C-retainer and cable route; needs a new pin/collar interface. | Low priority. |
| **7. Flexural detent** | A leaf-mounted bump sits in a recess and rides out when pulled hard enough. | Simple click-in/pull-out feel. Intentional and accidental cable pull use the same release direction; threshold depends on friction and wear. | Auxiliary feedback, not first-choice sole retention. |
| **8. Living-hinge swing-away gate** | A thin web lets the gate swing; a separate hook secures its free end. | Keeps gate attached, but needs a sweep around neighbors and cables. Hinge cycling and gate load are separate demands. | Only after proving a clear swing route. |
| **9. Push-push / touch latch** | An indexing track or state mechanism alternates between captured and released after an inward push. | Typically a hybrid with sliding contacts, springs and overtravel. The present axial gap does not establish enough travel; must also preserve facade. | Defer. |
| **10. Separate ejector leaf or flexure lever** | A preloaded leaf moves the released part; alternatively a user-driven lever pushes it during release. | Creates separation after unlocking. Stored-energy leaves dwell under preload; user-driven levers need more finger travel. Neither is a latch. | Optional second phase. |

Primary mechanism evidence: [Bayer pp. 4–6](https://fab.cba.mit.edu/classes/S62.12/people/vernelle.noel/Plastic_Snap_fit_design.pdf) distinguishes bending, torsion and annular snaps, noting that slotted annular forms can be bending fingers. [BASF Parts II and V](https://stuff.mit.edu/afs/athena/course/2/2.75/resources/random/Snap-Fit%20Design%20Manual.pdf) covers U/L packaging alternatives. [Hao, He and Awtar, 2019](https://doi.org/10.1016/j.mechmachtheory.2019.103593) analyzes compact parallelogram guidance; its published abstract supports the motion principle, not this latch's fit. [Opdahl, Jensen and Howell, 1998](https://www.et.byu.edu/~bdjensen/publications/byubistablepaper.pdf) explains and experimentally checks compliant bistability. [Protolabs' living-hinge guide](https://www.hubs.com/knowledge-base/how-design-living-hinges-3d-printing/) distinguishes molded hinge practice from printed prototypes.

For concrete interaction precedents, [Southco E4](https://media.southco.com/media/static/Literature/e4.en.pdf) combines push-to-open with ejection; its small version specifies **1.6 mm required overtravel**. [Southco 93](https://media.southco.com/media/static/Literature/93.en.pdf) provides button opening with a separate optional ejector spring. These illustrate motion budgeting and separation of functions; they are not compatible replacement recommendations, and their load ratings do not transfer to a print.

## Three rear-only concepts worth comparing

**A — rigid locating hooks plus one releasable leaf.** Seat one end of the retainer in rigid pockets; the other end snaps closed. One rear pad retracts the latch. This minimizes synchronization and compliant parts. It requires a deliberate lift/translation to disengage the fixed hooks, so first prove that motion around the power module and cable bundle. The front remains untouched.

**B — one pad, guided slider and two retention points.** Keep two retention locations, connected through a rigid member moved by a compact compliant guide. Do not assume two distant tabs can be pinched simultaneously. Check connecting-member bending, unequal engagement, and whether one catch can appear closed while the other is unseated. Provide an inspection opening or visible engagement indication where practical.

**C — concept A plus short assisted separation.** Initially make a linked lever nudge only the retainer away from its keeper while keeping it captured. Test that before adding a spring intended to move the Mac itself. For stored-energy ejection, measure resistance over the actual stroke and use a positive travel stop. Cable stiffness is not a reliable return spring or travel limiter.

All three must keep the power-button function independent. A retention pad must not accidentally press or jam the power actuator. **Replacing the retainer screws does not yet make the whole service operation tool-free:** the current removal sequence still requires release of the small power lever. A complete tool-free design must also provide a verified actuator retraction, disconnect or removal step, or a revised rear actuator that clears the service path. These are proposed requirements; none has passed a new interference or service-path check.

### Expected print-job impact

The front facade and shared cage/enclosure are constraints to preserve. A first rear-only prototype would replace the `RearRetainer` design from `options/rear-release/jobs/03-RearRetainer-x3-unsliced.3mf`, initially printing just one retainer and its spring cartridge. The existing screw holes could potentially hold fixed keeper adapters, making those screws installation hardware rather than service fasteners. Adapter thickness, nut access and the 0.15 mm axial gap must be checked before claiming compatibility. If adapters cannot fit, revise the rear portal (`02-RearPortal-unsliced.3mf`) while preserving the front facade. A fully tool-free power-actuator revision would be a separate rear-part change.

Do not replace any current print plate with the conceptual mechanism sketches. The existing front-release compliant power-pivot cartridge is evidence of one working flexure, not a geometrically compatible rear-retainer latch.

## Sizing calculations and limits

For a straight uniform rectangular leaf, ideal fixed root, small elastic displacement and transverse tip force:

```text
I = b t³ / 12
k = 3 E I / L³ = E b t³ / (4 L³)
F = k δ
ε_root ≈ 3 t δ / (2 L²)
```

`L` is flexible length, `t` thickness in the bending direction, `b` width, `E` the relevant printed-material modulus, and `δ` transverse hook displacement. These are the uniform-beam relations in [BASF Part III, PDF p. 9](https://stuff.mit.edu/afs/athena/course/2/2.75/resources/random/Snap-Fit%20Design%20Manual.pdf), consistent with the end-loaded cantilever relation in [ASQ's Mechanical Design Reliability Handbook, hosted by NASA, printed p. 21](https://extapps.ksc.nasa.gov/Reliability/Documents/Mechanical-Design-Reliability-Monograph.pdf).

Illustrative geometry only: `L = 25 mm`, `t = 1.2 mm`, `b = 8 mm`, `δ = 1 mm` gives nominal root strain **0.288%**. This is not a proposed part size or allowable strain. An arbitrary illustrative `E = 2,000 N/mm²` gives ideal transverse force **0.44 N**; that modulus has not been measured for this project. Finger force also depends on leverage, friction, other catches and base deformation.

Own deductions: doubling length quarters strain and reduces stiffness eightfold at fixed thickness; increasing width raises force without lowering nominal strain; increasing thickness raises strain linearly and stiffness cubically at fixed displacement. Making a spring thicker is not a general durability fix.

Do not apply this straight-beam formula directly to U-shaped leaves, torsion bars, constrained sliders or bistable toggles. Root fillets, short-beam effects, flexible mountings, contact and large deflection require better modeling or measurements. Required hook deflection includes overlap **plus tolerance and misalignment**. Hook bearing/pullout strength needs a separate check: release force and retention capacity are different quantities.

## Printing, material and life

[Protolabs' snap-fit guidance](https://www.hubs.com/knowledge-base/how-design-snap-fit-joints-3d-printing/) identifies root stress concentration, creep under constant load, cyclic fatigue and fit tolerances. It recommends tapered arms, root fillets, favorable build direction and locating lugs. Its nominal FDM clearance suggestion is a starting guide, not a replacement for printer-specific coupon measurements.

For this design, orient the spring so principal bending stresses run along deposited roads where practical; avoid a root dependent on peeling layers apart. Inspect the sliced web, seam and slots. A replaceable cartridge can print flat even if the retainer needs another orientation. Add an overtravel stop, then verify that stop and its support under excessive finger force.

| Material route | Use here | What remains unproven |
|---|---|---|
| Existing PLA | Quick geometry/action comparisons; the project already has a working momentary flexure. | Retention duty, warm dwell, cyclic life and accidental-pull resistance. |
| Unfilled PETG | Practical first comparison; Prusa describes good printability, tenacity and layer adhesion. [Prusa PETG](https://help.prusa3d.com/article/petg_2059). | Creep/fatigue of the exact grade/profile. Generic heat-resistance language is not a qualified service-temperature limit. |
| Unfilled PA / nylon | Candidate spring material; thin sections can remain flexible. [Prusa nylon](https://help.prusa3d.com/article/polyamide-nylon_167188). | Drying, warping and moisture-conditioned dimensions/stiffness. |
| PP cartridge or hinge | Worth exploring for a folding hinge; printed PP is bendable in thin sections. [Prusa PP](https://help.prusa3d.com/article/polypropylene-pp_167126). | Bed adhesion/warping; molded PP hinge reputation does not establish FDM hinge life. |
| Separate TPU pad / tether | Possible anti-rattle pad or flexible tether; a design idea, not a selected grade. | A soft pad alone provides neither a positive stop nor a predictable latch threshold. |

Do not select carbon/glass-filled filament merely because it is advertised as stronger. Repeated elastic strain must be established for the exact grade, orientation and process. Tensile elongation at break is not an allowable repeated-flexure strain.

The primary experiment [Stankevics et al., 2025, *Viscoelastic Creep of 3D-Printed PETG Samples*](https://www.mdpi.com/2073-4360/17/15/2075) measured time-dependent deformation under constant stress and direction-dependent elastic response. Its specimens/loads differ from this rack: it supports investigating creep, not assigning our latch a lifetime. An ejector held bent also needs stress-relaxation testing at fixed displacement, which differs from constant-stress creep.

## Minimum useful prototype comparison

1. Record required holding load, acceptable finger force, service cycles, actual rear temperature and cable layout. No numeric load rating is justified without these inputs.
2. Print straight-leaf, folded-leaf and guided-slider coupons using the intended filament/profile/orientation. Vary overlap and clearance independently of thickness. Measure engagement/release force, residual set and whether the hook clears before the stop.
3. Fit one dummy-loaded bay. Check complete/incomplete engagement, straight/skewed pull, inadvertent pad contact, power-actuator independence and manual release with cables present.
4. Repeat cycles and warm closed-state dwell, recording force/displacement changes. Include fixed-deflection dwell for any ejector. Select cycle counts and load factors from intended use; an arbitrary 100-cycle test is screening, not a lifetime claim.
5. Check all six populated bays and full removal/reinstallation, including hand access. A cleared hook is only the start of that path.

No current STL, 3MF, STEP or print list was modified by this research. Select the concept before creating a single-bay CAD prototype and physical trial.
