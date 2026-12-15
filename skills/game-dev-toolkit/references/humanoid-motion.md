# Believable humanoid motion

Use this when a character skates, floats, marches mechanically, slides into an idle or carries an object without showing its weight. Pick a movement with similar posture, speed, load and intent. A clean capture of a different action can be less useful than a short section of a closer match.

## Find the action

Search the [CMU Graphics Lab database](https://mocap.cs.cmu.edu/) or the [searchable text list of BVH trials](https://sites.google.com/a/cgspeed.com/cgspeed/motion-capture/the-motionbuilder-friendly-bvh-conversion-release-of-cmus-motion-capture-database/bvh-conversion-release-motions-list) by verb and object. Search one subject or take at a time. CMU asks visitors to avoid crawling its database. These are candidates to preview.

| Outcome | Trial IDs | What to inspect |
|---|---|---|
| Relaxed or purposeful walking | `07_01`, `35_02` | Contact through toe-off, lateral weight transfer and opposing shoulder turn |
| Jog or run | `35_18`, `35_24` | Flight, pelvis rise and heel recovery at the intended speed |
| Responsive start and stop | `143_03`, `143_02` | First push, braking steps and final shift onto the supporting foot |
| Quiet standing, alert posture, glance | `77_02`, `77_03`, `77_04` | Small shifts before layering breathing and eye direction |
| Pick up a toolbox or carry a loaded suitcase | `143_10`, `70_03` | Hand contact, trunk compensation and asymmetry in the stride |
| Cross a low obstacle or climb a ladder | `143_14`, `13_33` | Foot clearance, hand contact and actual obstacle dimensions |
| Signal, wave or point | `15_08`, `13_27` | Silhouette and readable pause at gameplay distance |
| Get up from front, side or back | `140_01`, `140_03`, `140_08` | Choose by initial orientation and check which limbs take weight |
| Help another person stand | `22_01` and `23_01` | Keep both performers on the same timeline and in a shared coordinate frame |

## Prepare one test clip

1. Obtain the matching skeleton and motion from CMU, or locate the subject archive in [Bruce Hahne's 2010 MotionBuilder-friendly BVH conversion](https://sites.google.com/a/cgspeed.com/cgspeed/motion-capture/the-motionbuilder-friendly-bvh-conversion-release-of-cmus-motion-capture-database). The [conversion notes](https://sites.google.com/a/cgspeed.com/cgspeed/motion-capture/the-motionbuilder-friendly-bvh-conversion-release-of-cmus-motion-capture-database/readme-motionbuilder-2010-release) describe an added **first-frame T-pose**. Use it for mapping, then trim it from playback. Check the release and frame numbering before reusing someone else's sample range.
2. Inspect the BVH time step, scale, forward direction, rest axes and root path. In a compatible DCC tool, map to the actual rig and bake the required tracks for a supported import format. Keep the source intact. Check rotation and distance on a short export before batching.
3. For a loop, mark consecutive equivalent events such as two left heel strikes. Avoid a duplicated end pose. For a transition, retain anticipation, contact and settling. For a pair, preserve relative offsets when changing the origin.
4. Decide who moves the character. For controller-driven travel remove net horizontal root travel while retaining pelvis rise and weight shift. For animation-driven travel consume the root displacement once. As a starting estimate, a 1.4 m stride over 0.8 s implies 1.75 m/s. At 2.1 m/s the matching rate is 1.2×. If that looks rushed, try a different gait.
5. Preserve the source trial, conversion edition, time span, sample indexing, export rate, root policy, scale and attribution beside the derived clip.

## Engine handoff

- **Godot** — For a GLB with a mapped humanoid skeleton, use [BoneMap and SkeletonProfileHumanoid](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/retargeting_3d_skeletons.html) on source and target. Check rest-pose differences and root naming. Set up travel blends in [AnimationTree](https://docs.godotengine.org/en/stable/classes/class_animationtree.html). Inspect root displacement after blending.
- **Unity** — Import the rig and clip with a valid [Humanoid Avatar](https://docs.unity3d.com/6000.0/Documentation/Manual/AvatarCreationandSetup.html), verify the bone mapping and use [Humanoid retargeting](https://docs.unity3d.com/6000.0/Documentation/Manual/Retargeting.html) with the Animator. Check the clip's [Root Transform settings](https://docs.unity3d.com/6000.0/Documentation/Manual/RootMotion.html) and whether the controller or Animator applies movement. For non-humanoid rigs evaluate a compatible Generic skeleton.
- **Unreal** — Create source and target IK Rigs, define retarget roots and limb chains, align poses, then preview through the [IK Retargeter](https://dev.epicgames.com/documentation/en-us/unreal-engine/retargeting-bipeds-with-ik-rig-in-unreal-engine). Inspect foot and hand goals on the target proportions. Test the exported sequence through the actual runtime blend and movement path.

## Diagnose from evidence

Record the reference, fitted clip and gameplay result from matched side and front views. Compare both feet at contact, maximum loading, heel lift and toe release. Sample equivalent gait phases, even if frame rates differ. Check a normal-speed pass at player zoom and slow down the faulty interval.

| Observation | Next check |
|---|---|
| Pops once per loop | Calibration frame, duplicated endpoint or mismatched contact phase |
| Looks good in preview but skates in game | Compare planted foot displacement in world space with controller speed, root motion and blend weights |
| Knee snaps or never extends | Check effective leg length, trailing foot reach and pelvis height before smoothing rotations |
| Toe clips or heel floats | Inspect the sole on the deformed mesh and each foot's flat support angle separately |
| Motion feels weightless | Check whether the pelvis loads the supporting leg, shoulders counter-rotate and the head compensates |
| Carried object drifts | Measure each wrist relative to the object and check target arm reach |
| Two actors separate | Compare shared origin, frame zero, scale and time warping of both clips |

## Use and credit

[CMU's terms](https://mocap.cs.cmu.edu/) allow inclusion in commercial products and prohibit direct resale of the data, including converted data. Check the [FAQ](https://mocap.cs.cmu.edu/faqs.php) and the chosen conversion's terms before distribution. A game and a clip marketplace pack are different uses. This guide contains lookup information only.

Suggested credit when using Hahne's conversion — Motion data from Carnegie Mellon University Graphics Lab, supported by NSF grant EIA-0196217. BVH conversion by Bruce Hahne.
