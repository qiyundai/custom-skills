# World and asset workflows

Choose by the visual result and the kind of data that must change during play. Each section includes search terms for finding examples specific to the installed engine release.

## Painted metal looks like plastic, or repeated walls all look identical

Search for **tileable wear mask**, **roughness breakup**, **macro variation** and the target shader's **mask packing**. Author broad wear and fine detail separately in [Material Maker](https://github.com/RodZill4/material-maker). Bake maps with [batch export](https://rodzill4.github.io/material-maker/doc/command_line.html). Keep per-object tint, wetness and changes over time in the engine. Place chips on real edges with mesh-aware masking when needed.

- **Godot** — Start with [StandardMaterial3D](https://docs.godotengine.org/en/stable/classes/class_standardmaterial3d.html) and imported textures. Use a shader for dynamic mixing or coordinate variation.
- **Unity** — Identify Built-in, URP or HDRP. Test one Lit material and check smoothness versus roughness, channel layout and normal convention. Use [Shader Graph](https://docs.unity3d.com/6000.0/Documentation/Manual/com.unity.shadergraph.html) for reusable variation where supported.
- **Unreal** — Try a parent material with [instances](https://dev.epicgames.com/documentation/en-us/unreal-engine/instanced-materials-in-unreal-engine) and parameters for age, tint and roughness. Compare [Texture Graph](https://dev.epicgames.com/documentation/unreal-engine/getting-started-with-texture-graph-in-unreal-engine) for in-editor authoring. Evaluate [Material Maker's UE export](https://rodzill4.github.io/material-maker/doc/export.html) against existing import tooling.

Check color textures versus linear masks, grazing light and repetition at gameplay zoom on two props. Compare memory, shader cost and readability in motion.

## Effects disappear in crowds or obscure the action

Search for **flipbook**, **texture sheet animation**, **Sub UV**, **particle overdraw** and **premultiplied alpha**. [Effekseer](https://github.com/effekseer/Effekseer) can [record a sprite sheet](https://effekseer.github.io/Helps/16x/Tool/en/ToolReference/record.html). Bake a short repeatable puff or spark. Retain depth-dependent motion and world interaction in the runtime simulation.

- **Godot** — Try [GPUParticles3D](https://docs.godotengine.org/en/stable/classes/class_gpuparticles3d.html) with animated billboards, or test the [Effekseer integration](https://effekseer.github.io/Help_Godot/v4/en/how-to-use.html) for editable effects.
- **Unity** — Try [Particle System texture sheets](https://docs.unity3d.com/6000.0/Documentation/Manual/PartSysTexSheetAnimModule.html) for a burst. Check render pipeline and device support before choosing [VFX Graph](https://docs.unity3d.com/6000.0/Documentation/Manual/com.unity.visualeffectgraph.html) for heavier simulations.
- **Unreal** — Start with [Niagara's flipbook baker and Sub UV playback](https://dev.epicgames.com/documentation/unreal-engine/niagara-flipbook-baker-quick-start-guide-in-unreal-engine). Verify [plugin support](https://effekseer.github.io/en/download.html) before introducing another runtime.

Test a single event, overlapping bursts, off-axis cameras, light and dark backgrounds, and reduced effects. Compare recognition of the event and peak GPU cost.

## Outdoor ground, caves or excavation

Search for **heightfield**, **terrain splat maps**, **terrain holes**, **chunk streaming** and **runtime voxel edits**. Distinguish a hillside, a fixed bridge with a path beneath it and a tunnel the player can dig anywhere.

- **Godot** — [Terrain3D](https://github.com/TokisanGames/Terrain3D) suits sculpting, foliage and outdoor terrain LOD. [Voxel Tools](https://github.com/Zylann/godot_voxel) supports editable volumes and streamed chunks. Check [module versus GDExtension](https://voxel-tools.readthedocs.io/en/latest/getting_the_module/) and export templates.
- **Unity** — Start with [Terrain](https://docs.unity3d.com/6000.0/Documentation/Manual/terrain-UsingTerrains.html) for heightfields. Use a hole plus authored meshes for a fixed cave. For arbitrary digging, evaluate a maintained Unity voxel solution or chunked mesh system.
- **Unreal** — Start with [Landscape](https://dev.epicgames.com/documentation/unreal-engine/landscape-sculpt-mode-in-unreal-engine) and [visibility holes](https://dev.epicgames.com/documentation/unreal-engine/landscape-visibility-tool-in-unreal-engine) for fixed entrances. For editable volumes evaluate a compatible voxel system. Retain procedural geometry when an existing map generator already owns elevations.

Test a seam, steep slope, tunnel and affected agent routes. For editing, change a chunk boundary, revisit it after streaming and reload the save. Measure collision and navigation rebuild stalls.

## Ground looks repetitive or random placement breaks play

Search for **domain warping**, **cellular noise**, **seeded placement** and **exclusion masks**. Try [FastNoise Lite](https://github.com/Auburn/FastNoiseLite) for broken shorelines or clustered vegetation. Bake static masks when possible.

- **Godot** — Use [FastNoiseLite](https://docs.godotengine.org/en/stable/classes/class_fastnoiselite.html) directly.
- **Unity** — Start with [Mathf.PerlinNoise](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/Mathf.PerlinNoise.html) for 2D variation. Consider FastNoise Lite's C# implementation for other noise families.
- **Unreal** — Try [FMath Perlin noise](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Core/FMath/PerlinNoise2D) or [PCG Spatial Noise](https://dev.epicgames.com/documentation/unreal-engine/procedural-content-generation-framework-node-reference-in-unreal-engine) for placement.

Protect authored path widths, entrances and sightlines. Check seams using world coordinates. If exact reproducibility matters, compare saved samples on target platforms.

## Imported models are too heavy

Search for **mesh simplification**, **LOD screen size**, **vertex cache** and **glTF quantization**. First distinguish geometry load from draw calls, shading, overdraw or skinning cost. [meshoptimizer](https://github.com/zeux/meshoptimizer) and [gltfpack](https://github.com/zeux/meshoptimizer/blob/master/gltf/README.md) are useful for offline processing. Check supported input formats and decoder extensions before compressing.

- **Godot** — [Import LOD generation](https://docs.godotengine.org/en/stable/tutorials/3d/mesh_lod.html) already uses meshoptimizer. Inspect its output before a separate pass.
- **Unity** — Supply appropriate mesh levels to [LOD Group](https://docs.unity3d.com/6000.0/Documentation/Manual/class-LODGroup.html) and test transitions at the target camera distance.
- **Unreal** — Compare [automatic static LODs](https://dev.epicgames.com/documentation/unreal-engine/static-mesh-automatic-lod-generation-in-unreal-engine), [skeletal LODs](https://dev.epicgames.com/documentation/unreal-engine/skeletal-mesh-lods-in-unreal-engine) or [Nanite](https://dev.epicgames.com/documentation/unreal-engine/nanite-technical-details) where supported.

Compare equivalent silhouettes in a packaged build. Inspect named nodes, pivots, material slots, UV borders, joint bends and shadows. Record frame time and memory alongside source size.
