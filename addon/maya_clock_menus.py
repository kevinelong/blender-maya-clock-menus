"""
Maya-Style Clock Menus for Blender
==================================
Radial menus where every slot has a keyboard number laid out like a clock face,
clockwise from the top:

    slot:   top  1st  2nd  3rd ...                      (any count up to 12)
    key:     0    1    2    3   4 5 6 7 8 9  -  =

  4 slots  -> 0 top, 1 right, 2 bottom, 3 left
  12 slots -> 0 at 12 o'clock, 1-9 at 1-9 o'clock, "-" at 10, "=" at 11

How to use a menu
  * Press the trigger key, then press the slot's number key; or
  * hold the trigger, flick toward a slot and release; or
  * tap the trigger to leave it open, then click a slot or press its number.
  * Esc or right-click cancels. Middle mouse and wheel still navigate.

Triggers (change in KEYS; check Preferences > Keymap for clashes)
  Space        hub     (Maya hotbox idea; set USE_SPACE_HUB = False to skip)
  Shift+Alt+Q  select / component modes
  Shift+Alt+W  modeling tools (changes with vertex / edge / face mode)
  Shift+Alt+E  tool settings
  Shift+Alt+R  create primitives

Differences from Maya
  * Blender's right-click and Shift+right-click are taken, so keyboard triggers.
  * Maya's menus are chosen by mouse drag only; the number keys are an addition.
  * Blender's built-in pies are not used because their number-key mapping cannot
    be changed; this add-on draws its own menu with bpy/gpu/blf.

Install: Preferences > Add-ons > Install from Disk (Blender 4.2+), enable it.
Only the layout logic was tested outside Blender. Drawing and operator calls
need a test run in your Blender build.
"""

bl_info = {
    "name": "Maya-Style Clock Menus",
    "author": "Starter set",
    "version": (0, 2, 0),
    "blender": (4, 2, 0),
    "location": "3D Viewport: Space, Shift+Alt+Q / W / E / R",
    "description": "Radial menus with clock-face number keys, inspired by Maya",
    "category": "Interface",
}

import math

CLOCK_KEYS = "0123456789-="          # slot 0 is the top, then clockwise
_EVENT_FOR_KEY = {
    "0": "ZERO", "1": "ONE", "2": "TWO", "3": "THREE", "4": "FOUR",
    "5": "FIVE", "6": "SIX", "7": "SEVEN", "8": "EIGHT", "9": "NINE",
    "-": "MINUS", "=": "EQUAL",
}
_KEY_FOR_EVENT = {v: k for k, v in _EVENT_FOR_KEY.items()}
_KEY_FOR_EVENT.update({f"NUMPAD_{d}": str(d) for d in range(10)})
_KEY_FOR_EVENT.update({"NUMPAD_MINUS": "-"})

DEAD_ZONE = 28       # pixels from centre where nothing is highlighted
RADIUS = 120         # pixels from centre to item centre

KEYS = {"select": "Q", "tools": "W", "settings": "E", "create": "R"}
USE_SPACE_HUB = True


# ---------- pure layout logic (testable without Blender) --------------------

def slot_angle(index, count):
    """Degrees clockwise from the top for a slot."""
    return index * 360.0 / count


def key_for_slot(index):
    return CLOCK_KEYS[index]


def slot_for_key(char, count):
    i = CLOCK_KEYS.find(char)
    return i if 0 <= i < count else None


def slot_for_offset(dx, dy, count, dead_zone=DEAD_ZONE):
    """Slot nearest to the direction (dx, dy) from the centre; None in dead zone."""
    if math.hypot(dx, dy) < dead_zone:
        return None
    angle = math.degrees(math.atan2(dx, dy)) % 360.0     # 0 = up, clockwise
    return int(round(angle / (360.0 / count))) % count


# ---------- menu definitions ------------------------------------------------
# An item is (label, action). An action is a function taking (context).

def op(idname, **props):
    def run(context):
        mod, name = idname.split(".")
        getattr(getattr(bpy.ops, mod), name)("INVOKE_DEFAULT", **props)
    return run


def menu(name):
    return op("wm.call_menu", name=name)


def sub(menu_id):
    def run(context):
        bpy.ops.wm.maya_clock("INVOKE_DEFAULT", menu=menu_id)
    return run


def toggle(get_owner, prop):
    def run(context):
        owner = get_owner(context)
        if owner is not None:
            setattr(owner, prop, not getattr(owner, prop))
    return run


def _hub(context):
    return [
        ("Select / Modes", sub("select")),
        ("Modeling Tools", sub("tools")),
        ("Tool Settings", sub("settings")),
        ("Create", sub("create")),
        ("Play / Pause", op("screen.animation_play")),
        ("Menu Search", op("wm.search_menu")),
        ("Frame Selected", op("view3d.view_selected")),
        ("Quad View", op("screen.region_quadview")),
    ]


def _select(context):
    if context.mode == "EDIT_MESH":
        return [
            ("Vertex", op("mesh.select_mode", type="VERT")),
            ("Edge", op("mesh.select_mode", type="EDGE")),
            ("Face", op("mesh.select_mode", type="FACE")),
            ("Object Mode", op("object.mode_set", mode="OBJECT")),
            ("Select All", op("mesh.select_all", action="SELECT")),
            ("Invert", op("mesh.select_all", action="INVERT")),
            ("Deselect All", op("mesh.select_all", action="DESELECT")),
            ("Select Similar", menu("VIEW3D_MT_edit_mesh_select_similar")),
        ]
    return [
        ("Edit Mode", op("object.mode_set", mode="EDIT")),
        ("Sculpt Mode", op("object.mode_set", mode="SCULPT")),
        ("Object Mode", op("object.mode_set", mode="OBJECT")),
        ("Select All", op("object.select_all", action="SELECT")),
        ("Invert", op("object.select_all", action="INVERT")),
        ("Deselect All", op("object.select_all", action="DESELECT")),
        ("Apply", menu("VIEW3D_MT_object_apply")),
        ("Parent", menu("VIEW3D_MT_object_parent")),
    ]


def _tools(context):
    if context.mode != "EDIT_MESH":
        return [
            ("Duplicate", op("object.duplicate_move")),
            ("Join", op("object.join")),
            ("Shade Smooth", op("object.shade_smooth")),
            ("Shade Flat", op("object.shade_flat")),
            ("Apply Transforms", op("object.transform_apply", location=False, rotation=True, scale=True)),
            ("Origin to Geometry", op("object.origin_set", type="ORIGIN_GEOMETRY")),
            ("Add Modifier", menu("OBJECT_MT_modifier_add")),
            ("Delete", op("object.delete")),
        ]
    vert, edge, _face = context.tool_settings.mesh_select_mode
    if vert:
        return [
            ("Slide Vertex", op("transform.vert_slide")),
            ("Connect Path", op("mesh.vert_connect_path")),
            ("Knife", op("mesh.knife_tool", use_occlude_geometry=True)),
            ("Merge", menu("VIEW3D_MT_edit_mesh_merge")),
            ("Bevel", op("mesh.bevel", affect="VERTICES")),
            ("Rip", op("mesh.rip_move")),
            ("Dissolve", op("mesh.dissolve_verts")),
            ("Delete", menu("VIEW3D_MT_edit_mesh_delete")),
        ]
    if edge:
        return [
            ("Edge Slide", op("transform.edge_slide")),
            ("Bridge", op("mesh.bridge_edge_loops")),
            ("Loop Cut", op("mesh.loopcut_slide")),
            ("Bevel", op("mesh.bevel", affect="EDGES")),
            ("Knife", op("mesh.knife_tool", use_occlude_geometry=True)),
            ("Subdivide", op("mesh.subdivide")),
            ("Merge", menu("VIEW3D_MT_edit_mesh_merge")),
            ("Delete", menu("VIEW3D_MT_edit_mesh_delete")),
        ]
    return [
        ("Extrude", op("view3d.edit_mesh_extrude_move_normal")),
        ("Inset", op("mesh.inset")),
        ("Poke", op("mesh.poke")),
        ("Bevel", op("mesh.bevel", affect="EDGES")),
        ("Separate", op("mesh.separate", type="SELECTED")),
        ("Flip Normals", op("mesh.flip_normals")),
        ("Triangulate", op("mesh.quads_convert_to_tris")),
        ("Delete", menu("VIEW3D_MT_edit_mesh_delete")),
    ]


def _settings(context):
    ts = context.tool_settings
    sd = context.space_data
    obj = context.object

    def state(flag):
        return "on" if flag else "off"

    items = [
        (f"Snapping [{state(ts.use_snap)}]", toggle(lambda c: c.tool_settings, "use_snap")),
        (f"Proportional [{state(ts.use_proportional_edit)}]", toggle(lambda c: c.tool_settings, "use_proportional_edit")),
    ]
    if obj is not None and obj.type == "MESH":
        items.append((f"Mirror X [{state(obj.data.use_mirror_x)}]", toggle(lambda c: c.object.data, "use_mirror_x")))
    else:
        items.append(("Mirror X [n/a]", lambda c: None))
    items.append(("Pivot", op("wm.call_menu_pie", name="VIEW3D_MT_pivot_pie")))
    if sd is not None and sd.type == "VIEW_3D":
        items.append((f"X-Ray [{state(sd.shading.show_xray)}]", toggle(lambda c: c.space_data.shading, "show_xray")))
        items.append((f"Wire Overlay [{state(sd.overlay.show_wireframes)}]", toggle(lambda c: c.space_data.overlay, "show_wireframes")))
    items.append(("Orientation", op("wm.call_menu_pie", name="VIEW3D_MT_orientations_pie")))
    items.append((f"Snap Align [{state(ts.use_snap_align_rotation)}]", toggle(lambda c: c.tool_settings, "use_snap_align_rotation")))
    return items


def _create(context):
    return [
        ("Cube", op("mesh.primitive_cube_add")),
        ("Cylinder", op("mesh.primitive_cylinder_add")),
        ("Sphere", op("mesh.primitive_uv_sphere_add")),
        ("Plane", op("mesh.primitive_plane_add")),
        ("Cone", op("mesh.primitive_cone_add")),
        ("Torus", op("mesh.primitive_torus_add")),
        ("Circle", op("mesh.primitive_circle_add")),
        ("Grid", op("mesh.primitive_grid_add")),
    ]


MENUS = {"hub": _hub, "select": _select, "tools": _tools, "settings": _settings, "create": _create}


# ---------- Blender side ----------------------------------------------------
try:
    import bpy
    import blf
    import gpu
    from gpu_extras.batch import batch_for_shader
    _HAVE_BPY = True
except ImportError:          # allows testing the layout logic outside Blender
    _HAVE_BPY = False

if _HAVE_BPY:

    class WM_OT_maya_clock(bpy.types.Operator):
        """Radial menu with clock-face number keys"""
        bl_idname = "wm.maya_clock"
        bl_label = "Maya Clock Menu"

        menu: bpy.props.StringProperty(default="hub")

        def invoke(self, context, event):
            if context.area is None or context.area.type != "VIEW_3D":
                return {"CANCELLED"}
            self.items = MENUS[self.menu](context)[:12]
            if not self.items:
                return {"CANCELLED"}
            self.center = (event.mouse_region_x, event.mouse_region_y)
            self.trigger = event.type
            self.moved = False
            self.hover = None
            self.handle = bpy.types.SpaceView3D.draw_handler_add(
                self._draw, (context,), "WINDOW", "POST_PIXEL")
            context.window_manager.modal_handler_add(self)
            context.area.tag_redraw()
            return {"RUNNING_MODAL"}

        def _finish(self, context):
            bpy.types.SpaceView3D.draw_handler_remove(self.handle, "WINDOW")
            if context.area:
                context.area.tag_redraw()

        def _pick(self, context, index):
            self._finish(context)
            try:
                self.items[index][1](context)
            except Exception as exc:       # keep Blender usable if an operator fails
                self.report({"WARNING"}, f"{self.items[index][0]}: {exc}")
            return {"FINISHED"}

        def modal(self, context, event):
            n = len(self.items)
            if event.type in {"MIDDLEMOUSE", "WHEELUPMOUSE", "WHEELDOWNMOUSE"}:
                return {"PASS_THROUGH"}
            if event.type == "MOUSEMOVE":
                dx = event.mouse_region_x - self.center[0]
                dy = event.mouse_region_y - self.center[1]
                self.hover = slot_for_offset(dx, dy, n)
                self.moved = self.moved or self.hover is not None
                context.area.tag_redraw()
                return {"RUNNING_MODAL"}
            if event.type in {"ESC", "RIGHTMOUSE"} and event.value == "PRESS":
                self._finish(context)
                return {"CANCELLED"}
            if event.value == "PRESS" and event.type in _KEY_FOR_EVENT:
                slot = slot_for_key(_KEY_FOR_EVENT[event.type], n)
                if slot is not None:
                    return self._pick(context, slot)
                return {"RUNNING_MODAL"}
            if event.type == "LEFTMOUSE" and event.value == "PRESS":
                if self.hover is not None:
                    return self._pick(context, self.hover)
                self._finish(context)
                return {"CANCELLED"}
            if event.type == self.trigger and event.value == "RELEASE" and self.moved:
                if self.hover is not None:
                    return self._pick(context, self.hover)
                self._finish(context)
                return {"CANCELLED"}
            return {"RUNNING_MODAL"}

        def _draw(self, context):
            n = len(self.items)
            cx, cy = self.center
            font = 0
            blf.size(font, 15)
            shader = gpu.shader.from_builtin("UNIFORM_COLOR")
            gpu.state.blend_set("ALPHA")
            for i, (label, _action) in enumerate(self.items):
                a = math.radians(slot_angle(i, n))
                x = cx + RADIUS * math.sin(a)
                y = cy + RADIUS * math.cos(a)
                text = f"{key_for_slot(i)}  {label}"
                w, h = blf.dimensions(font, text)
                x0, y0 = x - w / 2 - 8, y - h / 2 - 6
                x1, y1 = x + w / 2 + 8, y + h / 2 + 6
                color = (0.9, 0.55, 0.1, 0.95) if i == self.hover else (0.1, 0.1, 0.1, 0.85)
                batch = batch_for_shader(
                    shader, "TRIS",
                    {"pos": [(x0, y0), (x1, y0), (x1, y1), (x0, y0), (x1, y1), (x0, y1)]})
                shader.bind()
                shader.uniform_float("color", color)
                batch.draw(shader)
                blf.color(font, 1, 1, 1, 1)
                blf.position(font, x - w / 2, y - h / 2, 0)
                blf.draw(font, text)
            gpu.state.blend_set("NONE")

    classes = (WM_OT_maya_clock,)
    _keymaps = []

    def register():
        for c in classes:
            bpy.utils.register_class(c)
        kc = bpy.context.window_manager.keyconfigs.addon
        if not kc:
            return
        km = kc.keymaps.new(name="3D View", space_type="VIEW_3D")
        if USE_SPACE_HUB:
            kmi = km.keymap_items.new("wm.maya_clock", "SPACE", "PRESS")
            kmi.properties.menu = "hub"
            _keymaps.append((km, kmi))
        for menu_id, key in KEYS.items():
            kmi = km.keymap_items.new("wm.maya_clock", key, "PRESS", shift=True, alt=True)
            kmi.properties.menu = menu_id
            _keymaps.append((km, kmi))

    def unregister():
        for km, kmi in _keymaps:
            km.keymap_items.remove(kmi)
        _keymaps.clear()
        for c in reversed(classes):
            bpy.utils.unregister_class(c)
