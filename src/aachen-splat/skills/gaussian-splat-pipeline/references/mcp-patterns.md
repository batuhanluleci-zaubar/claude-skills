# MCP Patterns — driving the Unreal editor for splat work

Server: `unreal-mcp` @ `http://127.0.0.1:8000/mcp` (in-editor). **Only works while the AachenUnreal editor is open.**

## Discovery flow — ALWAYS

`list_toolsets` → `describe_toolset(<id>)` → `call_tool(...)`

> 🚫 **Never invent a toolset id, tool name, or argument signature.** Confirm against the live server first. Several early docs in this project hallucinated tool APIs. The server's error message prints the real schema — read it instead of guessing twice.

## Call convention (the #1 time-waster)

`call_tool` takes **`toolset_name` (full dotted) + `tool_name` (LEAF only)** as separate params:

```
call_tool(
  toolset_name: "editor_toolset.toolsets.scene.SceneTools",
  tool_name: "add_to_scene_from_asset",
  arguments: { ... }
)
```
Passing the full dotted name as `tool_name` fails with "Tool not found".

## Verified capability map (checked live 2026-07-21)

| Need | Available? |
|---|---|
| Load an **existing** level | ✅ `SceneTools.load_level` |
| **Create a new empty level** | ❌ **NOT AVAILABLE** — manual `File → New Level → Empty` |
| **Import a file** (`.ply`, mesh, …) | ❌ **NOT AVAILABLE** — manual Content Browser drag, or a python commandlet |
| Place an actor | ✅ `SceneTools.add_to_scene_from_asset` / `add_to_scene_from_class` (supports snap_to_ground) |
| Find floor height | ✅ `SceneTools.trace_world` (downward line trace) |
| Save an actor | ⚠️ `SceneTools.save_actor` **fails for non-World-Partition levels** ("not an external actor asset"). Use `AssetTools.save_assets(["/Game/Aachen/Maps/GaussianSplatScene"])` to save the level. |
| Read/write object properties | ✅ `ObjectTools.get_properties` / `set_properties` / `list_properties` |
| Enable/disable a plugin | ✅ `PluginToolset.SetPluginEnabled` (**effective next editor restart**) |
| List plugins | ✅ `PluginToolset.ListDiscoveredPlugins` / `ListEnabledPlugins` / `IsEnabled` |
| Viewport screenshot | ✅ `EditorAppToolset.CaptureViewport` |
| Inspect an actor's components | ✅ `ActorTools.get_components` |

## Hard-won gotchas

- **`ObjectTools.set_properties`: `values` is a JSON *string*, not an object.**
  `values: "{\"prop\":{\"refPath\":\"/Game/X.X\"}}"`. Passing a real object silently returns `false`.
  `get_properties` likewise *returns* a JSON string.
- **`CaptureViewport`**: `captureTransform`, `annotations`, `bShowUI` are all effectively **required**. The PNG comes back base64 in `returnValue.image.data` of a *text* content block.
  - ⚠️ **Its toolset id is `EditorToolset.EditorAppToolset`** — *not* the `editor_toolset.toolsets.*` namespace the other editor tools use. Both namespaces coexist on this server; `list_toolsets` is the only authority.
  - A content-rich capture blows the tool-result token limit and is spilled to a file. Decode with `scratchpad/shot.py <dump> <out.png>` (largest base64 run = the image), then `sips -Z 1100` before viewing. **Payload size is itself a signal**: ~160 KB ≈ an empty/black frame, multi-MB ≈ real content.
- **`ActorTools.set_actor_transform` takes a single `xform` object** (`{location, rotation, scale}`), not top-level `location`/`rotation`/`scale`. Unset fields mean "don't change" for existing actors — but pass all three anyway (see the project memory on this resetting fields).
- **Mesh/object-ref args need the FULL object path** (`/Game/X/SKM_Y.SKM_Y`), not the package path.
- **`find_assets`** requires `folder_path` **and** `name` (pass `""` to list all); `asset_type` wants a class object path (`/Script/Engine.AnimSequence`).
- **Argument names differ from docstrings**: `list_properties`/`get_properties` take `instance` (not `object`); `BlueprintTools` takes `blueprint`/`graph` as `{"refPath": ...}` objects; `write_graph_dsl` takes `code`.
- **Level-actor instance overrides shadow the BP template.** After changing a template, **delete and respawn** the actor.
- **Component transforms must be tuned through the BP template**, not a placed/PIE instance — instance pokes look right in the viewport but never reach PIE.
- **Batch when possible**: the editor server holds every response ~16 s, so one `ProgrammaticToolset.execute_tool_script` round trip beats 90 individual calls. ⚠️ Its sandbox has **no `import unreal`** — it can only orchestrate other MCP tools.

## Splat-specific object model

Plugin: `Plugins/UnrealGaussianSplatting/` (laiwei0304, ported to 5.8 here).

- Actor class: **`AGaussianSplatActor`** — has `DefaultUniformScale` (**default 100**, compensates COLMAP↔UE scale) and a `SplatComponent`.
- Component: **`UGaussianSplatComponent`** (a `UPrimitiveComponent`)

| Property | Default | Purpose |
|---|---|---|
| `Asset` | – | the `UGaussianSplatAsset` to render |
| `PreviewRenderMode` | `Billboards` | ⚠️ **`CreateSceneProxy()` returns `nullptr` unconditionally — there is NO SceneProxy path.** Both modes render through the same ViewExtension + RDG compute; `Points` only swaps the shader (and skips covariance). If Billboards draws nothing, Points draws nothing either. |
| `MaxRenderPoints` | 250,000 | **The GPU-cost dial for BOTH modes.** Sets the per-frame bitonic-sort size. **≤833k verified safe on Apple Silicon; 2,000,000 blacks out the whole frame.** |
| `DensityScale` | 1.0 | `Stride = round(1/DensityScale)` — stride-samples the *whole* cloud. Use it with `MaxRenderPoints` so you thin evenly instead of truncating to the first N splats. |
| `OpacityScale` | 1.0 | global alpha multiplier |
| `PointSize` | 2.0 | **Covariance scale factor** (shader uses `PointSize × 0.35`), so **2.86 ≈ physically correct**. In `Points` mode it behaves like a quad size. |
| `bDepthSort`, `bFrustumCull` | true | declared but unused by the ViewExtension path |

**Current working config** (`/Game/Aachen/Maps/GaussianSplatScene` → `Festsaal_Splat`, saved 2026-07-21):
actor scale **100**, `MaxRenderPoints` 1,000,000 + `DensityScale` 0.4 (⇒ 833k drawn), `PointSize` 2.86,
`PreviewRenderMode` Billboards. Hall = 16.4 × 36.3 × 7.5 m with the floor at Z≈0.

**Coordinate note:** the importer applies a COLMAP→UE conversion `(x,y,z) → (z, x, −y)`. If the hall comes in sideways/upside-down, fix it with **actor rotation** — never edit the source file.

**Runtime alternative to Content-Browser import:** the plugin exposes Blueprint helpers `LoadGaussianAssetFromFile(FilePath, OutError)` → transient asset → `SetGaussianAsset(Component, Asset)`. Path must be a real disk path, not a `/Game/...` path. Runtime-loaded assets are transient (not saved as `.uasset`).

## Commandlets (for what MCP can't do)

```
UnrealEditor-Cmd <project>.uproject -run=pythonscript -script="<file>.py" \
    -DisablePlugins=ModelContextProtocol
```
- Asset-level APIs work (Geometry Script, imports, BP subobjects). **Level/editor-world APIs do NOT** (no `LevelEditorSubsystem`/`EditorActorSubsystem`).
- **Always end the script with `os._exit(0)` after saving.** A `Py_FinalizeEx` SIGSEGV otherwise fires *after* the work completes — harmless but it pops a macOS crash dialog every run. `-DisablePlugins` does **not** cure it.
- FBX export from a commandlet needs `-AllowCommandletRendering`.

## Loop skeletons

**A — Visual tuning (primitives verified)**
```
1. place/adjust AGaussianSplatActor        (SceneTools / ObjectTools)
2. CaptureViewport                          (EditorAppToolset)
3. LOOK at the returned image and judge
4. if wrong -> set_properties (scale / rotation / Z) -> goto 2
5. stop when the stated criterion is met, or after N iterations
```
State the stop criterion *before* looping — e.g. "hall upright, floor at Z=0, scale within ~10% of 10 m". Cap iterations; a visual loop without a cap does not terminate.

**B — Camera coverage (UNPROVEN: design only after one manual run)**
```
generate poses -> MRQ render -> inspect frames for gaps -> adjust -> repeat
```
Do not encode this as automation until Phase 2 has been executed successfully by hand at least once.

**C — Training watch:** use the built-in `/loop` with a long interval (1200 s+). Don't poll fast; nothing changes minute-to-minute.
