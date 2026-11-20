# Pig hand motion test v01

## Scope

User request: 测试张手和握把动作。
G4 asset-level offline Blender test, not a Gate acceptance or Unity integration.
Source: ../wrist_original_repaired_v01/Pig_Wrist_Original_Repaired_v01.blend.
Original source is preserved. No Unity scene, prefab, or Android build was changed.

## Delivered

- Pig_Hand_Motion_Test_v01.blend: 6,904 triangles, 19 bones.
- Action TEST_Open_Grip_Release_30fps: frames 1–61 at 30 fps.
- Open at frame 1; close by frame 16; hold through 31; release by 46; hold open through 61.
- open_grip_release.gif and .mp4: 31 rendered samples, every second source frame, played at 15 fps.
- motion_validation.json: all 61 frames sampled numerically, with per-hand contact measurements.

## Results

- Sampled 1,281 wrist/hand edges per frame. Worst length relative to rest: 1.84236×; no sampled frame exceeds 2×.
- At full grip, maximum sampled vertex displacement from open: 0.05563 m.
- Frame 16: left hand has 5 sampled vertices more than 1 mm inside the handlebar, deepest 0.02193 m; right has 4, deepest 0.01669 m.
- Whole sequence: deepest sampled penetration 0.03210 m.
- Last frame returns to the open pose with zero measured vertex difference.

## Assessment

Continuous motion test delivered. Grip quality: NOT PASSED. Original fused finger surface and single-segment finger bones still do not make a natural closed grip. The wrist edge threshold only measures stretching; it does not prove good anatomy or absence of folds. Rendered open/closed views visibly show fingers beside the bar rather than wrapping around it.

Contact measurements use ray parity on the closed handlebar mesh and nearest-surface vertex distances. They are not an exact triangle intersection or complete self-collision test. Initial normal-sign contact measurements were rejected and replaced by ray parity before final reporting.

## Suggested next task

Correct finger hinge axes/pivots and palm-to-grip alignment together, then repeat this complete motion/contact test before importing into Unity. No corrective changes are included in this test deliverable.
