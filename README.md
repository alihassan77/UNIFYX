<p align="center">
  <img src="assets/banner.svg" alt="UNIFYX - Unity UI integration skill by Ali" width="100%">
</p>

# UNIFYX

**UNIFYX: Unity UI integration skill by Ali.** A Claude Code skill that puts exported sprites into a Unity UI prefab so it matches a reference mock, reusing the project's own sprites, fonts and conventions.

Give Claude the sprites (a SLYCE export or a folder of PNGs), the mock and the target prefab, and say "build this prefab like the mock" (or "adjust the prefab to the mock"). UNIFYX:

- **studies** a sibling prefab of the same kind and copies its hierarchy, components, script lists and canvas size;
- **places** every piece with FUZIO's placement maths (centre anchors, `anchoredPosition = (cx − W/2, H/2 − cy)`, bottom layer first);
- **stretches instead of exporting**: 9-slice / 3-slice Sliced Images for boxes, buttons and bars; corner radius from `pixelsPerUnitMultiplier`;
- **tints instead of exporting**: flat colours from the white circle / white box, gradients with Gradient2, soft glows from the feathered circle;
- **reuses** shared-pool sprites by visual match and existing TMP fonts/materials (never edits the pool, never creates fonts);
- **checks** the result: renders the prefab, overlays it on the mock, measures each element's offset (in place ≤ 1 px) and fixes what is off, at most 3 rounds.

It works in the open Unity Editor through Unity MCP.

## Install

Python 3.8+ with Pillow (numpy optional).

```
python scripts/install_skill.py --link   # live link to this folder (for polishing)
python scripts/install_skill.py          # copy
```

## Files

- [SKILL.md](SKILL.md): the workflow
- [reference/integration_rules.md](reference/integration_rules.md): every integration rule (from FUZIO)
- [reference/house_rules.md](reference/house_rules.md): Ali's feedback; add new feedback here
- [reference/unity_snippets.md](reference/unity_snippets.md): C# blocks for `Unity_RunCommand`
- [scripts/mock_compare.py](scripts/mock_compare.py): `grid`, `simulate`, `compare`

Related skills: **SLYCE** (PSD → sprites), **TYVO** (styled TMP fonts), **TYPORAFT** (title PSDs).
