# Blender Maya Clock Menus

Radial menus for Blender modeling, inspired by Maya's marking menus and hotbox,
with every slot also reachable by a clock-face number key.

Status: starter design. The slot and key layout logic is tested outside Blender.
Drawing and operator calls have not been run in Blender yet; test in your build
(target Blender 4.2 LTS to 5.3).

## Clock-number keys

Slots run clockwise from the top. Keys are the number row:

    0 1 2 3 4 5 6 7 8 9 - =

- 4 slots: 0 top, 1 right, 2 bottom, 3 left
- 8 slots: 0 to 7 clockwise from the top
- 12 slots: 0 at 12 o'clock, 1 to 9 at 1 to 9 o'clock, `-` at 10, `=` at 11

## Install

Blender 4.2+: Preferences > Add-ons > Install from Disk, choose
`addon/maya_clock_menus.py`, enable it.

## Triggers (edit `KEYS` in the file)

| Keys | Menu |
|---|---|
| Space | Hub (hold, flick, release; or tap and pick). `USE_SPACE_HUB = False` to skip |
| Shift+Alt+Q | Select and modes |
| Shift+Alt+W | Modeling tools (changes with vertex, edge, face) |
| Shift+Alt+E | Tool settings |
| Shift+Alt+R | Create primitives |

Known clash: the Landfall add-on also uses Shift+Alt+Q. Check
Preferences > Keymap for conflicts.

## Docs

- [docs/menu-hierarchy.md](docs/menu-hierarchy.md) current menus and slot keys
- [docs/maya-blender-wings-keys.md](docs/maya-blender-wings-keys.md) tool and mode keys compared
- [docs/prior-art.md](docs/prior-art.md) similar projects found
- [docs/roadmap.md](docs/roadmap.md) planned changes, including a Blender-core-first layout
- `archive/maya_style_pies.py` earlier version using Blender's native pie menus

License: GPL-3.0 (see LICENSE.md).
