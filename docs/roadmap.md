# Roadmap

## Blender-core-first layout
Blender's modeling culture centers on a small set of operators. Keep them one flick away
in every edit mode, not only in one component mode
([tool reference](https://www.zachsimms.com/3d/blender/modeling/)):

Level 1 (fixed core, same slots in vertex, edge and face mode):
Extrude (E), Inset (I), Bevel (Ctrl+B), Loop Cut (Ctrl+R), Knife (K), Merge (M),
Dissolve (Ctrl+X), Fill / Bridge / Grid Fill.

Level 2 (mode-specific): slides, connect path (J), poke, rip (V), triangulate, flip normals, separate (P).

Also near the surface:
- Edge/Vertex Slide (G G), Shrink/Fatten (Alt+S), Crease (Shift+E), Limited Dissolve
- Mirror and Symmetrize, Spin, Subdivide
- Modifier menu: Subdivision Surface, Mirror, Bevel, Solidify, Boolean
- Repeat Last (Shift+R), Repeat History, Adjust Last Operation (F9)
- Loop select (Alt+click), ring select, shortest path (Ctrl+click), proportional editing (O)
- Shading pie (Z), pivot pie (.), snap pie (Shift+S)
- Hard-surface add-on hooks (BoxCutter, Hard Ops) when installed

## Other planned items
- Transform menu: select, move, rotate, scale, last tool
- Recorded two- or three-step action macros on one slot
- Resolve trigger clashes with Landfall and Maya Workflow Kit
- Test in Blender 4.2 LTS, 5.2 LTS and 5.3
- Optional shareable menu presets as JSON
