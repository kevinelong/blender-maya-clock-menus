"""
Maya-Style Modeling Pies for Blender
====================================
A small starter set of four context-sensitive pie menus modelled on Maya's
modeling marking menus.

Default keys (edit KEYS below; check Preferences > Keymap for clashes):
    Space        Hub pie (Maya hotbox idea): opens the four pies below plus
                 Play/Pause, Menu Search, Frame Selected and Quad View.
                 Set USE_SPACE_HUB = False to leave Space alone.
    Shift+Alt+Q  Select / component modes   (Maya: right-click object, Alt+Q)
    Shift+Alt+W  Modeling tools             (Maya: Shift+right-click)
    Shift+Alt+E  Tool settings              (Maya: Ctrl+Shift+right-click)
    Shift+Alt+R  Create primitives          (Maya: Shift+right-click on empty space)

SIMILARITIES TO MAYA
  * Menus change with context: object mode vs edit mode, and with the active
    component mode (vertex / edge / face) in the tools pie.
  * Layers by purpose: select, edit, settings, create.
  * Directional gestures: flick and release, so the gesture becomes muscle memory.

DIFFERENCES FROM MAYA
  * Blender cannot reuse Maya's mouse+modifier triggers: Shift+right-click moves
    the 3D cursor and right-click opens the context menu, so these pies use
    keyboard combinations instead.
  * Blender pies have 8 slots; Maya marking menus can be deeper and are
    customizable per zone. Extra items go in submenus here.
  * Maya's hotbox (Space) has no equivalent here; Blender's F3 search and
    Space (tool search / play) fill part of that role.
  * Tool names differ (Maya Multi-Cut ~ Blender Knife; Insert Edge Loop ~ Loop
    Cut; Target Weld ~ Merge At Cursor / Snap), and Blender modes are
    Tab-based rather than selection masks.

Install: Preferences > Add-ons > Install from Disk (Blender 4.2+), enable it.
Tested for syntax only; operator names are standard Blender 4.x/5.x ones, but
test in your build.
"""

bl_info = {
    "name": "Maya-Style Modeling Pies",
    "author": "Starter set",
    "version": (0, 1, 0),
    "blender": (4, 2, 0),
    "location": "3D Viewport: Shift+Alt+Q / W / E / R",
    "description": "Context-sensitive pie menus inspired by Maya marking menus",
    "category": "Interface",
}

import bpy
from bpy.types import Menu

# --- Edit these to change the hotkeys -------------------------------------
KEYS = {
    "VIEW3D_MT_pie_maya_select": "Q",
    "VIEW3D_MT_pie_maya_tools": "W",
    "VIEW3D_MT_pie_maya_settings": "E",
    "VIEW3D_MT_pie_maya_create": "R",
}
USE_SPACE_HUB = True
# ---------------------------------------------------------------------------

# Pie slot order in Blender: left, right, bottom, top,
# top-left, top-right, bottom-left, bottom-right.


def _op(pie, idname, text, icon="NONE", **props):
    op = pie.operator(idname, text=text, icon=icon)
    for k, v in props.items():
        setattr(op, k, v)
    return op


def _submenu(pie, menu_idname, text, icon="NONE"):
    op = pie.operator("wm.call_menu", text=text, icon=icon)
    op.name = menu_idname


class VIEW3D_MT_pie_maya_select(Menu):
    bl_label = "Select / Modes"

    def draw(self, context):
        pie = self.layout.menu_pie()
        if context.mode == "EDIT_MESH":
            _op(pie, "mesh.select_mode", "Vertex", "VERTEXSEL", type="VERT")      # left
            _op(pie, "mesh.select_mode", "Face", "FACESEL", type="FACE")          # right
            _op(pie, "mesh.select_mode", "Edge", "EDGESEL", type="EDGE")          # bottom
            _op(pie, "object.mode_set", "Object Mode", "OBJECT_DATAMODE", mode="OBJECT")  # top
            _op(pie, "mesh.select_all", "Select All", "SELECT_SET", action="SELECT")      # top-left
            _op(pie, "mesh.select_all", "Invert", "SELECT_DIFFERENCE", action="INVERT")   # top-right
            _op(pie, "mesh.select_all", "Deselect All", "SELECT_SUBTRACT", action="DESELECT")  # bottom-left
            _submenu(pie, "VIEW3D_MT_edit_mesh_select_similar", "Select Similar", "RESTRICT_SELECT_OFF")  # bottom-right
        else:
            _op(pie, "object.mode_set", "Edit Mode", "EDITMODE_HLT", mode="EDIT")
            _op(pie, "object.mode_set", "Sculpt Mode", "SCULPTMODE_HLT", mode="SCULPT")
            _op(pie, "object.select_all", "Deselect All", "SELECT_SUBTRACT", action="DESELECT")
            _op(pie, "object.mode_set", "Object Mode", "OBJECT_DATAMODE", mode="OBJECT")
            _op(pie, "object.select_all", "Select All", "SELECT_SET", action="SELECT")
            _op(pie, "object.select_all", "Invert", "SELECT_DIFFERENCE", action="INVERT")
            _submenu(pie, "VIEW3D_MT_object_apply", "Apply", "CHECKMARK")
            _submenu(pie, "VIEW3D_MT_object_parent", "Parent", "CON_CHILDOF")


class VIEW3D_MT_pie_maya_tools(Menu):
    bl_label = "Modeling Tools"

    def draw(self, context):
        pie = self.layout.menu_pie()
        if context.mode != "EDIT_MESH":
            _op(pie, "object.duplicate_move", "Duplicate", "DUPLICATE")
            _op(pie, "object.join", "Join", "SNAP_FACE_CENTER")
            _op(pie, "object.shade_smooth", "Shade Smooth", "SHADING_RENDERED")
            _op(pie, "object.shade_flat", "Shade Flat", "SHADING_SOLID")
            _op(pie, "object.transform_apply", "Apply Transforms", "CHECKMARK",
                location=False, rotation=True, scale=True)
            _op(pie, "object.origin_set", "Origin to Geometry", "OBJECT_ORIGIN", type="ORIGIN_GEOMETRY")
            _submenu(pie, "OBJECT_MT_modifier_add", "Add Modifier", "MODIFIER")
            _op(pie, "object.delete", "Delete", "TRASH")
            return

        sel = context.tool_settings.mesh_select_mode  # (vert, edge, face)
        if sel[0]:      # vertex tools
            _op(pie, "transform.vert_slide", "Slide Vertex", "SNAP_VERTEX")
            _op(pie, "mesh.vert_connect_path", "Connect Path", "VERTEXSEL")
            _op(pie, "mesh.knife_tool", "Knife (Multi-Cut)", "SCULPTMODE_HLT", use_occlude_geometry=True)
            _submenu(pie, "VIEW3D_MT_edit_mesh_merge", "Merge", "AUTOMERGE_ON")
            _op(pie, "mesh.bevel", "Bevel", "MOD_BEVEL", affect="VERTICES")
            _op(pie, "mesh.rip_move", "Rip", "FORCE_LENNARDJONES")
            _op(pie, "mesh.dissolve_verts", "Dissolve", "X")
            _submenu(pie, "VIEW3D_MT_edit_mesh_delete", "Delete", "TRASH")
        elif sel[1]:    # edge tools
            _op(pie, "transform.edge_slide", "Edge Slide", "SNAP_EDGE")
            _op(pie, "mesh.bridge_edge_loops", "Bridge", "MOD_SCREW")
            _op(pie, "mesh.loopcut_slide", "Loop Cut", "MOD_MULTIRES")
            _op(pie, "mesh.bevel", "Bevel", "MOD_BEVEL", affect="EDGES")
            _op(pie, "mesh.knife_tool", "Knife (Multi-Cut)", "SCULPTMODE_HLT", use_occlude_geometry=True)
            _op(pie, "mesh.subdivide", "Subdivide", "MOD_SUBSURF")
            _submenu(pie, "VIEW3D_MT_edit_mesh_merge", "Merge", "AUTOMERGE_ON")
            _submenu(pie, "VIEW3D_MT_edit_mesh_delete", "Delete", "TRASH")
        else:           # face tools
            _op(pie, "view3d.edit_mesh_extrude_move_normal", "Extrude", "ORIENTATION_NORMAL")
            _op(pie, "mesh.inset", "Inset", "FULLSCREEN_EXIT")
            _op(pie, "mesh.poke", "Poke", "MESH_CONE")
            _op(pie, "mesh.bevel", "Bevel", "MOD_BEVEL", affect="EDGES")
            _op(pie, "mesh.separate", "Separate", "UNLINKED", type="SELECTED")
            _op(pie, "mesh.flip_normals", "Flip Normals", "NORMALS_FACE")
            _op(pie, "mesh.quads_convert_to_tris", "Triangulate", "MOD_TRIANGULATE")
            _submenu(pie, "VIEW3D_MT_edit_mesh_delete", "Delete", "TRASH")


class VIEW3D_MT_pie_maya_settings(Menu):
    bl_label = "Tool Settings"

    def draw(self, context):
        pie = self.layout.menu_pie()
        ts = context.tool_settings
        sd = context.space_data
        obj = context.object
        pie.prop(ts, "use_snap", text="Snapping", icon="SNAP_ON", toggle=True)                       # left
        pie.prop(ts, "use_proportional_edit", text="Proportional", icon="PROP_ON", toggle=True)       # right
        if obj is not None and obj.type == "MESH":                                                    # bottom
            pie.prop(obj.data, "use_mirror_x", text="Mirror X", icon="MOD_MIRROR", toggle=True)
        else:
            pie.separator()
        _op(pie, "wm.call_menu_pie", "Pivot", "PIVOT_BOUNDBOX", name="VIEW3D_MT_pivot_pie")           # top
        if sd is not None and sd.type == "VIEW_3D":
            pie.prop(sd.shading, "show_xray", text="X-Ray", icon="XRAY", toggle=True)                 # top-left
            pie.prop(sd.overlay, "show_wireframes", text="Wire Overlay", icon="MOD_WIREFRAME", toggle=True)  # top-right
        else:
            pie.separator(); pie.separator()
        _op(pie, "wm.call_menu_pie", "Orientation", "ORIENTATION_GLOBAL", name="VIEW3D_MT_orientations_pie")  # bottom-left
        pie.prop(ts, "use_snap_align_rotation", text="Snap Align", icon="SNAP_NORMAL", toggle=True)   # bottom-right


class VIEW3D_MT_pie_maya_create(Menu):
    bl_label = "Create"

    def draw(self, context):
        pie = self.layout.menu_pie()
        _op(pie, "mesh.primitive_cylinder_add", "Cylinder", "MESH_CYLINDER")
        _op(pie, "mesh.primitive_cube_add", "Cube", "MESH_CUBE")
        _op(pie, "mesh.primitive_plane_add", "Plane", "MESH_PLANE")
        _op(pie, "mesh.primitive_uv_sphere_add", "Sphere", "MESH_UVSPHERE")
        _op(pie, "mesh.primitive_cone_add", "Cone", "MESH_CONE")
        _op(pie, "mesh.primitive_torus_add", "Torus", "MESH_TORUS")
        _op(pie, "mesh.primitive_circle_add", "Circle", "MESH_CIRCLE")
        _op(pie, "mesh.primitive_grid_add", "Grid", "MESH_GRID")


class VIEW3D_MT_pie_maya_hub(Menu):
    bl_label = "Hub"

    def draw(self, context):
        pie = self.layout.menu_pie()
        _op(pie, "wm.call_menu_pie", "Select / Modes", "RESTRICT_SELECT_OFF", name="VIEW3D_MT_pie_maya_select")   # left
        _op(pie, "wm.call_menu_pie", "Modeling Tools", "MODIFIER", name="VIEW3D_MT_pie_maya_tools")              # right
        _op(pie, "wm.call_menu_pie", "Tool Settings", "PREFERENCES", name="VIEW3D_MT_pie_maya_settings")         # bottom
        _op(pie, "wm.call_menu_pie", "Create", "ADD", name="VIEW3D_MT_pie_maya_create")                          # top
        _op(pie, "screen.animation_play", "Play / Pause", "PLAY")                                                # top-left
        _op(pie, "wm.search_menu", "Menu Search", "VIEWZOOM")                                                    # top-right
        _op(pie, "view3d.view_selected", "Frame Selected", "ZOOM_SELECTED")                                      # bottom-left
        _op(pie, "screen.region_quadview", "Quad View", "MESH_GRID")                                             # bottom-right


classes = (
    VIEW3D_MT_pie_maya_hub,
    VIEW3D_MT_pie_maya_select,
    VIEW3D_MT_pie_maya_tools,
    VIEW3D_MT_pie_maya_settings,
    VIEW3D_MT_pie_maya_create,
)
_keymaps = []


def register():
    for c in classes:
        bpy.utils.register_class(c)
    kc = bpy.context.window_manager.keyconfigs.addon
    if kc:
        km = kc.keymaps.new(name="3D View", space_type="VIEW_3D")
        for cls in classes:
            if cls is VIEW3D_MT_pie_maya_hub:
                if not USE_SPACE_HUB:
                    continue
                kmi = km.keymap_items.new("wm.call_menu_pie", "SPACE", "PRESS")
            else:
                kmi = km.keymap_items.new("wm.call_menu_pie", KEYS[cls.__name__], "PRESS", shift=True, alt=True)
            kmi.properties.name = cls.__name__
            _keymaps.append((km, kmi))


def unregister():
    for km, kmi in _keymaps:
        km.keymap_items.remove(kmi)
    _keymaps.clear()
    for c in reversed(classes):
        bpy.utils.unregister_class(c)


if __name__ == "__main__":
    register()
