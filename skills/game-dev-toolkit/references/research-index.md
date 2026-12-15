# Open-source game tools

Research snapshot · 15 December 2026

Use the project links for implementation details and the release links to verify compatibility. Numbers below identify the snapshot. The license column covers each main repository. Check plugins, source art, examples and any redistributed dependencies separately.

| Project | Release observed | License | Useful when |
|---|---|---|---|
| [Material Maker](https://github.com/RodZill4/material-maker) | [1.8](https://github.com/RodZill4/material-maker/releases) | MIT | Author reusable tiling textures and wear masks |
| [Effekseer](https://github.com/effekseer/Effekseer) | [1.80.8](https://github.com/effekseer/Effekseer/releases) | MIT | Author effects or bake cross-engine sprite sheets |
| [meshoptimizer](https://github.com/zeux/meshoptimizer) | [1.3](https://github.com/zeux/meshoptimizer/releases) | MIT | Use for specific asset processing jobs |
| [FastNoise Lite](https://github.com/Auburn/FastNoiseLite) | [1.1.1](https://github.com/Auburn/FastNoiseLite/releases) | MIT | Use for specific procedural patterns |
| [Terrain3D](https://github.com/TokisanGames/Terrain3D) | [1.1.0](https://github.com/TokisanGames/Terrain3D/releases) | MIT | Outdoor Godot heightfields |
| [Voxel Tools](https://github.com/Zylann/godot_voxel) | [1.7](https://github.com/Zylann/godot_voxel/releases) | MIT | Consider for editable 3D terrain in Godot |
| [Recast Navigation](https://github.com/recastnavigation/recastnavigation) | [1.6.0](https://github.com/recastnavigation/recastnavigation/releases) | zlib | Study the algorithms and try engine APIs first |
| [Jolt Physics](https://github.com/jrouwe/JoltPhysics) | [5.7.0](https://github.com/jrouwe/JoltPhysics/releases) | MIT | Rigid bodies in Godot or a custom runtime |
| [ozz-animation](https://github.com/guillaumeblanc/ozz-animation) | [0.17.0](https://github.com/guillaumeblanc/ozz-animation/releases) | MIT | Reserve for custom character playback |
| [Wicked Engine](https://github.com/turanszkij/WickedEngine) | [0.72.156](https://github.com/turanszkij/WickedEngine/releases) | MIT | Read for graphics techniques |

## How to read the shortlist

- Material Maker and Effekseer can deliver engine-independent textures. Keep editable originals and review the exported maps or sheets inside the game.
- Terrain3D and Voxel Tools target Godot. Compare equivalent capabilities in Unity and Unreal using the [world guide](world-and-assets.md).
- Jolt, Recast, meshoptimizer and FastNoise Lite are portable libraries. Some engines already use portions of them internally. Check the exact feature exposed by your build in the [movement guide](movement-and-performance.md) or [world guide](world-and-assets.md).
- ozz-animation is a playback library. For a missing human motion, search the [CMU trial guide](humanoid-motion.md) first.
- Wicked Engine is a complete engine and a source of graphics implementation examples.

## When revisiting a tool

Record the engine and package versions, target platform, renderer, import format, runtime dependencies, distribution terms and a representative comparison. Verify package compatibility separately from repository activity. A successful editor import still needs a player or export test.

The engine links in these guides use Godot stable, Unity 6 documentation and Unreal Engine documentation as starting points. Use the documentation branch for the actual project. No third-party software or animation data is included.
