# UNIFYX integration rules

Every rule has an id (`3.2`) so feedback can point at it. Imported from FUZIO (spec sections 4, 9, 10, 12, 13, 14; verified in HexaSort, Unity 6000.3, Linear colour space, URP) and the SpecialMeta / RibbonBells mock work. Numbers in brackets are FUZIO spec sections. Where a rule came from Ali, house_rules.md has the wording.

## 1. Canvas and coordinates

- `1.1` **Reference resolution 1125 × 2436** for UI prefabs. Background-art PSDs/mocks are **1870 × 2436** (tablet width): the prefab root stays 1125 × 2436, the background Image is 1870 × 2436, centred, unstretched, overflowing both sides; UI positions are measured in the centred 1125 area (shift `cx` by (1870 − 1125)/2 = 372.5 px). [9.9]
- `1.2` Check the project's real canvases first: most HexaSort canvases are 1125 × 2436 match-height, but some hand-made popups use other sizes (Almedia: 780 × 1688, root Canvas). An existing prefab's own size wins.
- `1.3` **Placement maths** (document rect has origin top-left, y down; every node anchored at the centre of a document-sized parent): `anchoredPosition = (cx − W/2, H/2 − cy)`, `sizeDelta = (w, h)`, pivot (0.5, 0.5), rotation 0, scale 1. [12.2]
- `1.4` Children of a container (a box with its fill and frame, a group with its own rect) are converted **into the container's space**: subtract the container's anchoredPosition. Forgetting this double-offsets children (FUZIO M4 bug, SSIM 0.896 → 0.960 once fixed).
- `1.5` **Group nodes**: empty RectTransforms stretched over the parent (anchors 0–1, offsets 0).
- `1.6` **Draw order = sibling order**: bottom PSD layer / back-most piece first.
- `1.7` **Mock → prefab scale**: when the mock is a screenshot or a scaled image, take one element of known size (a sprite's placed size, the 1125 width, the hexa base) and derive `k = prefab px / mock px`; measure everything else with the same k and origin. Draw a grid on the mock (`mock_compare.py grid`) to read coordinates.

## 2. Sprites: size on screen

- `2.1` **Whole (Simple) sprite**: `sizeDelta = textureSize × (placedSize / exportedArtSize)` per axis, so the padding in the square texture is accounted for; `preserveAspect` off (the size is already exact). With a SLYCE/FUZIO manifest: rect = placed bounds expanded by `padding / scale`. [12.2, RectMath.TextureRect]
- `2.2` **Sliced sprite**: rect = **placed bounds + padding** (padding lies inside the borders), never the texture size (FUZIO M4 bug: sliced sprites drawn at texture size). [RectMath.SlicedRect]
- `2.3` Sprites were exported square power-of-two (32–1024), padded not upscaled; the title ≤ 512; backgrounds 2048 max. Do not rescale textures in Unity to "fix" a size; change the RectTransform.

## 3. Stretching with slices (instead of new art)

- `3.1` A box that is flat in the middle becomes **one 9-slice of the whole element** (fill and style together, never two layers): Image type **Sliced**, borders from the sprite (sprite editor / manifest), `sizeDelta` = the box size in the mock, `pixelsPerUnitMultiplier = 1` unless the corners must scale. [9.1 step 3, 9.2]
- `3.2` **3-slice**: only one axis is flat (vertical gradient → collapse horizontally only: left/right borders, top/bottom 0). Stretch only along the flat axis; the other axis keeps the sprite's height. Fill bars: cut straight by a mask and rounded at both ends. [9.3]
- `3.3` **Same sprite, many sizes**: buttons, panels, bars, ribbons of different sizes reuse one sliced sprite. Before exporting/creating a new sprite, ask "can an existing sliced sprite stretch to this?".
- `3.4` **Corner radius from the multiplier**: with the white circle (radius R px, border = R) sliced, `pixelsPerUnitMultiplier = R / r_target` gives corner radius r_target. Sprite PPU must equal the canvas reference PPU (100). Never bake strokes into the circle sprite: the multiplier would change the stroke width. Uneven radii / elliptic corners → a real sprite. [9.6]
- `3.5` Mesh type **Full Rect** for sliced sprites, Tight otherwise (only when importing new sprites into the output folder). [12.1]

## 4. Colours: tint, don't export

- `4.1` **Flat colour** (every visible pixel within 6/channel) box, button, background or decoration → kit sprite tinted with that colour, **alpha included** in Image colour: [9.10]
  - rounded rectangle, equal radii → white circle `Circle-M` (256 px, border 126), Sliced, multiplier = 126 / corner radius;
  - rectangle → white box `BoxSprite` (128 px), Sliced;
  - ellipse / circle → `Circle-M`, Simple, stretched.
  - HexaSort examples: reward panels and badge = `Circle-M` `#6640AB`; dim background = white box, black, alpha 0.77.
- `4.2` Only when drawing it that way matches the mock; a stroke, shadow or feathered edge means it is not flat.
- `4.3` **Tinting a grey/white sprite**: Image colour multiplies; only white/greyscale sprites are tintable. Never tint coloured art to "fix" its colour.
- `4.4` **Linear colour space** (HexaSort): Unity blends translucent layers in linear light, so semi-transparent tints look brighter/different than in Photoshop. Compare in Unity and compensate the colour/alpha in linear light rather than copying the Photoshop hex blindly.
- `4.5` Read colours from the mock by sampling the flat interior (median of a patch), not edges (anti-aliasing) or near glows.

## 5. Gradients (Gradient2, UI Extensions)

Linear gradient fill at 0/90/180/270° → **gradient box**: [9.4, 12.4]
- `5.1` Fill: Image `Circle-M` Sliced (multiplier for the corner radius), colour white, rect = shape bounds without effects; add `UnityEngine.UI.Extensions.Gradient2` **by type** (never by GUID; UI Extensions may live in Packages or Assets) and set through `SerializedObject`: `_gradientType` (Horizontal 0, Vertical 1), `_blendMode` = Multiply (2), `_modifyVertices` true, `_offset` 0, `_zoom` = scale/100 (0.1–10), `_effectGradient` keys.
- `5.2` Vertical: time 0 is the **bottom**. Photoshop −90° / 180° / reverse → reverse keys; reflected → mirror around 0.5. Midpoint ≠ 0.5 → extra key at the midpoint. Max 8 colour + 8 alpha keys (merge closest). Overlay opacity < 100 over a flat fill → pre-blend keys with the fill colour.
- `5.3` Frame (stroke/style) as a separate 9-sliced sprite above the fill, both children of the element node.
- `5.4` Radial / diamond / angle gradients are **not** Gradient2 (its radial modes rebuild the mesh and break sliced shapes) → soft glow (§6) or the exported sprite.

## 6. Soft glows and shaded boxes [9.5]

The team builds radial/edge-shaded looks from a feathered circle, not large exported textures:
- `6.1` Fill = edge colour (tinted `Circle-M` sliced) with a **Mask** (show graphic) or **RectMask2D** for square corners; children = `Glow-M` (soft circle, Simple, tinted, alpha) — one centred for radial, a concentric pair for a linear radial falloff, a row of up to 4 along long boxes, circles beyond an edge for a darker top/bottom, one at the centroid for a spot highlight; the frame on top.
- `6.2` Reference the glow by GUID **and sprite name** (a texture may hold several sprites; FUZIO once picked `B-Shadow` from the same texture).
- `6.3` Fit colour/alpha in linear light in a Linear project. If it cannot match, use the exported sprite and say so.
- `6.4` Title glows, reward shadows: `Glow-M` tinted (pool reuse).

## 7. Shared pool and kit reuse [4.1, 10.4, 10.6]

- `7.1` Kit sprites to look for in the pool: `Circle-M` (white circle), `Glow-M` (soft circle, rect 232×231, border 115/114), `BoxSprite` (white box), `Glow` (64 px radial), `Glow-Particle` (172 px). HexaSort pool: `Assets/_Features/_Views/_Commons/_SharedAssets/Sprites`.
- `7.2` Match by **visual similarity**, not pixels: draw the pool sprite the way the prefab would (sliced at the element's size, tinted) and compare; similarity = SSIM − 2·MAE/255. Ali reviews visual matches later. Examples: `Btn-Close` → `Close.png`; `Btn-Connect` → `GreenButtonNormal-Dark.png` (sliced).
- `7.3` Use pool sprites **as they are** (GUID reference; adapt only via Image colour, type, multiplier, RectTransform size/rotation/scale). If nothing looks the same, use the exported sprite in the output folder.
- `7.4` Never auto-substitute theme art, characters or reward art.
- `7.5` **House style**: when two choices look about equal, pick what the project's prefabs already use most (same sprite, same tint family, median multiplier, same font+material). Read prefabs as YAML; never learn from our own output.
- `7.6` A missing kit sprite is copied into the output `Sprite/` folder, never into the pool.

## 8. Text (TextMeshPro) [12.3]

- `8.1` **Every text is TMP** except the main title when it is clearly very far from every existing look (best similarity < **0.75**, fixed) or very illustrative (bevel, inner shadow, glow, satin, pattern, warp, shape lettering) → title image ≤ 512 × 512.
- `8.2` **Fonts/materials: reuse only.** Font map / kit fonts → same family in the project (ignore spaces/case) → kit Heading/Description → TMP default. Never create materials or font assets here (use TYVO for new styled fonts). Skip fonts missing glyphs and atlases with baked colours (check the material's `_MainTex`).
- `8.3` **Closest look**: try each font asset of the family with each project material from its atlas (plain SDF, underlay, outline, baked outline+shadow); fit size to the mock's ink (cap height for one line, width for several), then character/line spacing, then centre; pick the most similar. For non-title text always take the most identical look (no bar). Example HexaSort: plain → `LilitaOne-Regular SDF`; stroked+shadowed titles → `LilitaOne-Regular Outline_Extended ASCII_120 SDF`; yellow subtitle → `LilitaOne-Regular SDF 1` (dark underlay).
- `8.4` Colours as rich-text colour tags per run; a solid Colour Overlay replaces them; a vertical/horizontal linear gradient → TMP vertex gradient with its end colours. Layer and fill opacity go into the colour alpha. A different colour on a reused material is fine (text stays live).
- `8.5` Placement: centre the **ink**, not the box; single-line width fit by `characterSpacing` (cap ~8 % per gap); `\r` and U+0003 → `\n`; apply All Caps / Small Caps; trim trailing newlines. Known weak spot: two-line and lowercase text can sit 3–4 px off – check them in the overlay.
- `8.6` `raycastTarget` off on TMP.

## 9. Components and settings

- `9.1` **Raycast Target off** on every Image/TMP except button roles. [12.2]
- `9.2` Buttons: keep the project's button component/script from the sibling prefab; don't invent new scripts. **No runtime scripts** added beyond Unity built-ins and UI Extensions.
- `9.3` **Custom script lists** (e.g. `SpecialMetaMMButtonTheme.ThemeImages`, used for the locked tint) must list every image the sibling's list covers (shadows + all art), no empty slots. Fill them via `SerializedObject`.
- `9.4` Particles in canvas: `ParticleSystem` + `UIParticleSystem` (UI Extensions); texture from the pool (`Glow-Particle`) unless the reference has its own. Static reference image kept as resting frame only if asked. [14.1]
- `9.5` Flips: negative scale, or `UIFlippable` if the project prefers it. Rotations on the RectTransform.
- `9.6` Names: `Role-Variant` / `Role-Part` (`Btn-Red`, `FillBar-Fill`, `Popup-Frame`), root = the main name from the PSD/mock; keep clean existing names; match the sibling prefab's naming when adjusting one (`Base`, `Tree`, `Sofa`…).
- `9.7` Duplicates (same art resized/rotated/mirrored) reference one sprite with the transform on the RectTransform.

## 10. Checking against the mock [13]

- `10.1` Render: instantiate under a temporary Screen Space Camera canvas at the reference size, render to an **sRGB** RenderTexture, read back, destroy everything. A prefab with its own root Canvas: switch it to Screen Space Camera for the render (else it renders grey).
- `10.2` In a Linear project flatten the mock's transparency in linear light before comparing.
- `10.3` Metrics: whole-image SSIM (target ≥ 0.97) and MAE; per element: SSIM ≥ 0.98 and MAE ≤ 3/255 for exported pixels; **offset**: best shift within ±4 px, **in place ≤ 1 px**. TMP text and pool/tinted reuses are *visual* matches: they pass on placement, their pixel metrics are informational.
- `10.4` Always produce an overlay (50 %) and a diff map; show the overlay to Ali.
- `10.5` If the hand-made reference prefab is an earlier design (Almedia overlay SSIM 0.53), say so instead of chasing it.

## 11. From a SLYCE manifest

SLYCE (`<PSD folder>/<PSD name>/manifest.json`) already made the slicing decisions; UNIFYX only places and wires them:
- `11.1` `elements[]`: name, role, treatment → §2/§3 (whole, sliced, 3-slice), §4 (`tintedFills`: colour + kit sprite + multiplier), §5 (`gradients`: Gradient2 keys), duplicates → one sprite with transforms.
- `11.2` `sprites[]`: texture size, content rect, `scale`, `borders`, `padding`, `placedBounds` (PSD px) → rects per §2.
- `11.3` `texts[]`: string, font, size, colour, effects → §8.
- `11.4` `skipped[]` (fx, glows, particles) → rebuild with §6 / particles, or leave out and list.
- `11.5` Import new sprites into the output `Sprite/` folder with borders from the manifest (Sprite 2D/UI, Single, alpha is transparency, no mipmaps, Clamp, PPU 100, Full Rect when sliced), all in one `StartAssetEditing` block.

## 12. Animation (when asked) [14.2, RibbonBells]

- `12.1` Plain keyframe `AnimationClip`s on the prefab's own images + one `AnimatorController` on the root, in the feature's `Animation(s)/` folder; artists edit keys directly; no tween code.
- `12.2` Copy the **sibling's controller layout and state names** (e.g. `Empty` default, `Idle`, `ClickLockedState` → back to `Empty`, `EventUnlock`) – game code plays these names. Name clips like the sibling (`Idle-<Name>.anim`).
- `12.3` Keys **relative to the built pose**; **first and last frames equal the default pose** (no clip may start from scale 0 or leave things moved – "in clips all things moved up" was a bug). Loops seamless. Squash keeps the bottom planted (adjust anchoredY with scaleY).
- `12.4` Idles subtle (a few degrees, small breathe, a small hop with a delay, e.g. every 3 s); locked = interactive jump with a slight stagger; unlock = pieces appear in order without resizing from zero unless asked.
- `12.5` Never key eyes/mouth/face position unless asked. Validate: every curve path exists, times sorted and unique, clip length/loop flags right.
