# Ali's integration house rules

Feedback Ali gave while building FUZIO and integrating prefabs, in his words where possible. Add new feedback at the bottom with the date. The skill follows these over any default.

## Reuse first
- "Don't check for pixels match, check for the visual match, I can view manually later." Use shared-pool sprites (plain white circle, red close button, green connect button…) when they look the same. (2026-11-02)
- "Use from the shared pool just (without changing the image setting of shared pool); if visual similarity doesn't exist, export sprite in the output folder." (2026-11-02)
- "If any bg color is flat that should also be made from the flat white circle and colour can be adjusted in, so we can reuse the maximum sprites." (2026-11-02)
- Missing kit sprites go to the output `Sprites` folder, "rather than disturbing the shared pool folder". (2026-10-31)
- It may learn from the project's prefabs (house style) – only to settle near-ties. (2026-11-02)
- **What counts as the shared pool:** common UI assets meant to be shared, such as buttons, banners, popup backgrounds, the white circle/box and close buttons. A sprite that belongs to another feature (a DonutCraze smoke, a LibertyLights flame or glow) is **not** shared pool. (2026-12-08)
- **Borrowed sprites get copied.** When a sprite comes from another feature's folder rather than the shared pool, copy it into this feature's own folder (e.g. `Sprites/Thematic/<Theme>/Icon/`), rename it for this feature (e.g. `BakersShop-Smoke.png`), copy its import settings, and point the prefab at the copy. Only true shared-pool sprites are referenced in place. (2026-12-08)

## Layers
- Hidden layers are ignored, and "hidden layers beneath any layer should also be ignored" (fully covered layers). (2026-11-02)

## Text
- Plain text → TMP "using the existing material to reach as close as possible". (2026-11-02)
- Title in TMP too "if font visual is just with gradient stroke near to existing material"; image only "if it's clearly visually very far and very illustrative", max 512 × 512. Title bar **0.75**; "for all other text use the most identical one". No setting for this (clean UX). (2026-11-02)
- Changing the colour of an existing material's text to keep it live is the right call ("RECEIVE 300 COINS"). (2026-11-02)
- Fonts with complex styles (bevel, shadows, emboss) are what counts as unmatched; basic ones use available fonts as close as possible. (2026-10-31)

## Sizes and art
- Standard canvas 1125 × 2436; 1870 × 2436 is for background art, exported to 2048. (2026-10-31)
- New art: "sprites should be smaller and optimized, like 128×128, or if bigger 256 / 512, keep the exports in square formats". (2026-11-15)
- Pad, don't upscale. (2026-10-31)

## Prefabs and scope
- Keep each slice a separate object "so later I can work on animation". (2026-10-26)
- "No tree and other files changings": touch only what was asked. (2026-12-03)
- Feedback on one aspect changes only that aspect; Ali hand-edits between turns – read the current state, never overwrite his edits wholesale. (RescueStreak)
- No git actions in game projects ("no merge on hexa side"); no commits/pushes on your own. (2026-10-31, 2026-11-15)
- Working from chat: confirm decisions in chat; nothing big runs without his OK. (2026-11-02)

## Animation
- Keyframes applied to the images directly. (2026-11-02)
- "Idle should be smooth", loop with a subtle jump and ~3 s delay; "unlock should not be resizing from zero; all clips' initial and last frame should be same"; clips must not move the default pose. (2026-12-03)
- Squash and stretch "very subtle", keep the original feel; start and end frames similar. (2026-11-15)
- Parts animation: if the parts' visual identity drops below 0.7, keep the whole sprite. (2026-11-02)

## Pure art icons (no UI in the mock) – BakersShop, 2026-12-08
- **Shadows from the mock.** If the mock shows a shadow (behind the base, or cast on the green hex top), find the glow sprite in the same feature folder (e.g. `<Theme>-IconGlow`) and build the shadow from it as an Image: stretch it to the shadow's shape, tint it to match the mock (for example a dark green such as `#006749` on grass), and put it first under the icon parent so it draws under the art. Don't leave out a shadow just because no "shadow" sprite was exported.
- **Group by export, pivot at the base.** Parts exported together belong under one parent named after them. Everything placed in or on the oven top (back wall, breads, the top itself) goes under an `OvenTop` parent, so it can be animated as one piece. Set that parent's pivot at the bottom of the art (for example `(0.46, 0.11)`) so scaling grows it up from where it sits, instead of from its centre.
- **Short inspector values.** Positions, sizes, pivots, scales and multipliers get at most one decimal place (two for pivots, which go from 0 to 1): `4.5`, not `4.445563454356`. Round after measuring from the mock, then check the render again. This applies to every value the skill writes: each integration has to come out clean. Messy values on older nodes carried over from a template are not this task's to fix. Leave them as they are, and don't list them as problems in reviews.
