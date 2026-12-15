# Movement and performance

## A group jams at a gate

Search for **agent clearance**, **navmesh bake radius**, **local avoidance**, **slot assignment**, **path corridor** and **flow fields**. [Recast](https://github.com/recastnavigation/recastnavigation) builds navigation meshes, Detour queries them and DetourCrowd handles local movement. These have separate failure modes.

| Reproduce the problem | Inspect first | Candidate change |
|---|---|---|
| One unit cannot cross an open gate | Navigation input geometry, width, agent radius, slope and links | Fix the navigable surface or link before tuning avoidance |
| One crosses, ten stall | Desired velocities, occupied slots and formation width | Queue or narrow the group near the gate, then restore slots after exit |
| Two groups meet and oscillate | Reciprocal adjustments and conflicting priorities | Test yielding or short-lived lane assignments |
| A placed building blocks only the visuals | Runtime obstacle updates and stale paths | Update the affected area and replan for affected agents |
| Frame spike on a mass order | Requests, path overlap and time spent rebuilding | Compare staggered requests or shared paths when destinations overlap |

- **Godot** — Inspect [baked navigation geometry](https://docs.godotengine.org/en/stable/tutorials/navigation/navigation_using_navigationmeshes.html) and [NavigationAgent3D](https://docs.godotengine.org/en/stable/classes/class_navigationagent3d.html). Check how the controller consumes safe velocity. [Godot imports Recast](https://github.com/godotengine/godot/blob/master/thirdparty/README.md#recastnavigation) for baking.
- **Unity** — Inspect [AI Navigation](https://docs.unity3d.com/6000.0/Documentation/Manual/com.unity.ai.navigation.html) with NavMeshSurface, agent types, NavMeshAgent and links. Compare obstacle carving with a local avoidance response for moving obstructions.
- **Unreal** — Visualize the [Recast NavMesh](https://dev.epicgames.com/documentation/unreal-engine/basic-navigation-in-unreal-engine). Verify that the floor contributes navigation data and that movement consumes generated paths. Evaluate [Detour Crowd or RVO](https://dev.epicgames.com/documentation/unreal-engine/using-avoidance-with-the-navigation-system-in-unreal-engine) separately.

Record last arrival, stuck count, unintended crossings, formation recovery and CPU time. For a custom grid, replay the same commands on a small test map before considering replacement.

## Objects jitter, fall through floors or cost too much

Search for **fixed timestep**, **collision filtering**, **continuous collision detection**, **joint limits** and **sleeping bodies**. Isolate one body and a simple floor. Check units, collision shapes, transforms, joint anchors and whether both animation and simulation write the same pose. Reintroduce scene complexity one factor at a time.

- **Godot** — Check the project's actual 3D backend. [Jolt](https://docs.godotengine.org/en/stable/tutorials/physics/using_jolt_physics.html) is integrated and newer projects can already use it. Confirm behavior of custom shapes, joints and queries.
- **Unity** — Start with [built-in 3D physics](https://docs.unity3d.com/6000.0/Documentation/Manual/PhysicsOverview.html). Compare Rigidbody settings, colliders, layers and fixed-step timing. Keep 2D physics decisions separate.
- **Unreal** — Use [Chaos](https://dev.epicgames.com/documentation/en-us/unreal-engine/physics-in-unreal-engine) and inspect collision responses, physics assets and the transition from animation to simulation.

Compare peak active bodies, resting stability, repeatability and time per physics step at the intended load. Evaluate standalone [Jolt Physics](https://github.com/jrouwe/JoltPhysics) when the application owns simulation or a measured limitation warrants integration.

## Many characters drop the frame rate

Measure idle, locomotion, dense interactions and a camera turn with the same actors. Split controller updates, pose sampling, bone refresh, skinning, shadows and draw calls. Search for **animation culling**, **pose sharing**, **update rate**, **skinning cost** and **animation LOD**.

- **Godot** — Use the [Profiler](https://docs.godotengine.org/en/stable/tutorials/scripting/debug/the_profiler.html) and isolate [AnimationTree](https://docs.godotengine.org/en/stable/classes/class_animationtree.html) updates from scripted pose evaluation and rendering.
- **Unity** — Use the [Unity Profiler](https://docs.unity3d.com/6000.0/Documentation/Manual/Profiler.html) on a player build. Compare Animator, scripts, physics and rendering. Test culling against gameplay events and root movement.
- **Unreal** — Use [Unreal Insights](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-insights-in-unreal-engine) to identify expensive ticks. The [Animation Budget Allocator](https://dev.epicgames.com/documentation/unreal-engine/animation-budget-allocator-in-unreal-engine) operates on budgeted skeletal mesh components. Custom pose calculations may require separate scheduling.

Try lower-frequency distant poses or shared sampling only if the cost is there. Check contacts, response time, event delivery and motion on returning to view. [ozz-animation](https://github.com/guillaumeblanc/ozz-animation) is most relevant when a project owns clip conversion and playback. It cannot solve unrelated rendering costs.

## Investigating a renderer

Use [Wicked Engine](https://github.com/turanszkij/WickedEngine) as a standalone C++ rendering reference. Pick a measured problem such as visibility or shadow cost. Trace one technique, then check the current engine's equivalent and platform support. Test it on the same scene and quality settings before proposing an architecture change.
