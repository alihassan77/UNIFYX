---
name: unifyx
description: UNIFYX, Unity UI integration skill by Ali. Builds or adjusts a Unity UI prefab from exported sprites (a SLYCE export, loose PNGs or sprites already in the project) so it matches a reference mock (image, PSD composite or screenshot), working in the open Unity Editor through Unity MCP. Places every piece with FUZIO's placement maths, stretches boxes with 9-slice / 3-slice Sliced Images instead of new art, draws flat colours with the tinted white circle/box, rebuilds gradients (Gradient2) and soft glows, reuses shared-pool sprites and existing TMP fonts/materials, sets components (raycast, masks, layout, animator), then renders the prefab, overlays it on the mock and fixes offsets until it lines up. Use whenever someone wants sprites put into a prefab, a prefab built or matched "like this mock", UI integrated or re-skinned in Unity, a popup/button/banner/icon/title prefab assembled, colours or sizes adjusted to a reference, or a PSD/SLYCE export turned into Unity UI.
---

# UNIFYX: Unity UI integration skill by Ali

You get sprites and a reference mock; you build (or fix) a Unity UI prefab that looks like the mock, reuses as much as possible, and stays editable for the team (animation, re-skins). Everything is done in the **open Unity Editor** through Unity MCP; the mock comparison is done with `scripts/mock_compare.py`.

```
<skill>/
  SKILL.md                         this file (workflow)
  README.md                        team guide
  reference/integration_rules.md   FUZIO's integration rules: placement, slicing/stretching, tints, gradients, soft glow, text, reuse, components, validation
  reference/house_rules.md         Ali's feedback rules (add new feedback here)
  reference/unity_snippets.md      tested C# blocks for Unity_RunCommand (load/save prefab, place, slice, tint, Gradient2, TMP, render)
  scripts/mock_compare.py          grid / measure / overlay / diff (best offset) between a Unity render and the mock
  scripts/install_skill.py         installs into ~/.claude/skills/unifyx
  assets/banner.svg                README banner (same look as SLYCE, TYVO, TYPORAFT)
```

`UFX="python <skill>/scripts/mock_compare.py"` below.

## Safety (never break these)

- **Shared pool is read-only.** Never edit, re-import or change the import settings of a shared-pool sprite or its `.meta`. If an asset-level setting must differ, copy the sprite into the output folder and say why.
- **Write only what the task names**: the output folder (or the prefab the user pointed at) and its `Sprite/`, `Prefab/`, `Animation/` subfolders. "No tree and other files changing" means exactly that: touch nothing else, not sibling prefabs, not scripts.
- **No git in game projects** (HexaSort etc.): never commit, merge, push, stash or discard there unless Ali says so in this session.
- **Edit only what the feedback targets.** Ali hand-edits prefabs and clips between turns: read the current state before every change and never regenerate a whole hierarchy/clip to fix one aspect.
- **Never claim it matches** unless the render-vs-mock check below says so; if Unity could not render, say the check was simulated.

## Workflow

1. **Connect.** Check Unity MCP (`ToolSearch "unity"`; tools `Unity_RunCommand`, `Unity_GetConsoleLogs`, `Unity_Camera_Capture`). Run a one-line command (`Application.unityVersion`, `productName`, colour space, render pipeline). If it is not connected, ask Ali to open the project / restart the bridge. Only if he says to continue without it, edit prefab YAML (rules in `unity_snippets.md` > YAML fallback) and preview with a simulated render.
2. **Gather inputs** (ask only for what is missing): the mock (image path or pasted image), the sprites (SLYCE output folder with `manifest.json`, a folder of PNGs, or sprites already in the project), the target (new prefab path, or the existing prefab to adjust), the shared pool folder(s). Look for a **sibling prefab** of the same kind (other event icons, other popups) – it is the template for hierarchy, components, canvas size, script fields and animator states.
3. **Study before touching** (read-only):
   - the sibling/template prefab: hierarchy, which components and custom scripts (`ThemeImages`-style lists, Animator), canvas reference size, how it draws boxes (sliced? tinted Circle-M?), which TMP fonts/materials;
   - the sprites: size, borders, PPU, whether they are white/greyscale (tintable);
   - the mock: `$UFX grid --mock <mock>` draws a measuring grid; establish the **mock → prefab scale** from one known element (a sprite whose placed size is known, or the canvas width 1125).
4. **Plan the layout** as a short table: node name, sprite (or tint/kit sprite), treatment (whole / sliced / 3-slice / tinted fill / gradient box / soft glow / pool / TMP), anchoredPosition, sizeDelta, order. With a SLYCE `manifest.json`, take placed bounds and treatments from it (see integration_rules.md > From a SLYCE manifest); otherwise measure from the mock. For tricky layouts **simulate first**: `$UFX simulate --layout layout.json --sprites <dir> --mock <mock> ...` composes the sprites at the planned rects beside the mock, so positions are right before Unity is touched.
5. **Build in Unity** with `Unity_RunCommand` (snippets in `unity_snippets.md`): `PrefabUtility.LoadPrefabContents` (existing) or a new root, set every RectTransform/Image/TMP per `integration_rules.md`, fill custom script lists, `SaveAsPrefabAsset`, `UnloadPrefabContents`. One command per logical step; log every node's final rect. **Clean values:** round every position, size and scale the skill writes to 1 decimal place, and pivots to 2, before saving. Check the logged rects and fix any long decimal (house_rules.md > Short inspector values). Then `Unity_GetConsoleLogs` for errors.
6. **Check against the mock.** Render the prefab (snippet *Render prefab to PNG*: temporary Screen Space Camera canvas at the reference size, sRGB RenderTexture, flatten on the mock's background colour) and run `$UFX compare --render render.png --mock mock.png --out <dir>`: overlay, diff map, global SSIM/MAE and, per listed element, the best offset within ±4 px. An element is **in place** at ≤ 1 px. Fix only what is off (position, size, tint, slice multiplier, font size/spacing), re-render, re-compare. **Goal one pass, cap 3 rounds**, then report what is still off and ask.
7. **Report**: prefab path; per node what it uses (sprite, sliced/tinted/pool/TMP + font+material); what was reused from the pool or kit; colours used (hex + alpha); anything approximated (TMP looks, glows); the compare result (in place N/M, SSIM) with the overlay image (send it with SendUserFile); what was not touched.

Small follow-ups ("move the tree up", "darker purple", "use the green button") need no new plan: read the current values, change just that, re-render, compare.

## Animation requests (when asked)

Follow integration_rules.md > Animation: keyframe clips on the prefab's own images, same state names/controller layout as the sibling prefab, first and last frames equal to the built pose, loops seamless, idles subtle. Check every curve path exists in the prefab. Preview it in Unity (or as a GIF from the curves when Unity is unavailable, and say so).
