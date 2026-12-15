---
name: game-dev-toolkit
description: Choose and validate game development techniques, assets and tools in Godot, Unity and Unreal Engine. Use for gameplay feel, humanoid animation and CMU mocap, terrain, materials, VFX, crowds, physics, procedural generation, mesh processing and game performance.
---

# Game Dev Toolkit

Start with what the player should see or feel. Identify the engine version, rendering path, target hardware, camera distance and current implementation when they affect the decision. Follow the project's art direction and constraints. For an established game, work within its engine unless the task calls for comparing engines.

## Find the right starting point

| Player-visible goal or problem | First place to look |
|---|---|
| Believable walk, sprint, idle, braking, climbing, lifting, recovery or two-person interaction | [Motion capture field guide](references/humanoid-motion.md) for trial IDs, BVH preparation, retargeting and contact tests |
| Distinct surfaces, legible effects, natural ground, caves, procedural variation or efficient imported meshes | [World and asset workflows](references/world-and-assets.md) for engine paths and authoring tools |
| Crowd jams, physics contacts, expensive animation or unexplained frame spikes | [Movement and performance](references/movement-and-performance.md) for symptom-specific tests |
| Comparing libraries, finding upstream code, reviewing an existing dependency or checking releases | [Research index](references/research-index.md) for ten projects, their scope and source links |

For a task that spans several areas, start with the symptom that most affects the player. Read the relevant section and continue the requested work. Skip unrelated research for routine fixes.

## Turn a lead into a decision

- Identify what already owns the behavior. A pose problem can come from the clip, retargeting, blending or controller speed. A navigation problem can come from geometry, steering or slot assignment.
- Compare the engine's existing feature with the smallest useful alternative. A reusable texture, clip or mesh can often cross engines without a runtime plugin. Check the target importer and packaged build.
- Treat release numbers as dated leads. Before adoption, check current upstream support for the exact editor, renderer and export target. Track original sources, conversion steps and terms for each asset.
- Choose a representative test at gameplay scale. Compare the same camera, input, workload and hardware. Include a failure case such as a hard stop, a crowded gate or overlapping effects. Keep originals for comparison.
- When the request is implementation, implement and verify the relevant change within scope. When advising, name the first trial, the reason to choose it and what result would change the decision. Separate observed results from predictions.

When preserving a new finding, capture the symptom, search terms, source, engine version, integration route, test and limitations. Keep project-specific evidence in the project's own records. Only put transferable findings and public sources in a shared copy.
