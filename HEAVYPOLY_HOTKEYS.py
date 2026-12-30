bl_info = {
    "name": "Heavypoly Hotkeys",
    "description": "Hotkeys",
    "author": "Vaughan Ling",
    "version": (0, 2, 0),
    "blender": (5, 2, 0),
    "location": "",
    "warning": "",
    "wiki_url": "",
    "category": "Hotkeys"
    }

import bpy
import os
import sys

def kmi_props_setattr(kmi_props, attr, value):
    try:
        setattr(kmi_props, attr, value)
    except AttributeError:
        print("Warning: property '%s' not found in keymap item '%s'" %
              (attr, kmi_props.__class__.__name__))
    except Exception as e:
        print("Warning: %r" % e)

def Keymap_Heavypoly():

    wm = bpy.context.window_manager
    kc = wm.keyconfigs.addon
    k_viewfit = 'MIDDLEMOUSE'
    k_manip = 'LEFTMOUSE'
    k_cursor = 'RIGHTMOUSE'
    k_nav = 'MIDDLEMOUSE'
    k_menu = 'SPACE'
    k_select = 'LEFTMOUSE'


    def Global_Keys():

        kmi = km.keymap_items.new("screen.userpref_show","TAB","PRESS", ctrl=True)
        # kmi = km.keymap_items.new("view3d.smart_scale","S","PRESS")
        kmi = km.keymap_items.new("wm.window_fullscreen_toggle","F11","PRESS")
        kmi = km.keymap_items.new('screen.animation_play', 'PERIOD', 'PRESS')
        #kmi = km.keymap_items.new("view3d.hp_duplicate_move","D","PRESS", shift=True)
#        kmi = km.keymap_items.new("wm.call_menu_pie","SPACE","PRESS", shift=True).properties.name='HP_MT_popup_uber'
#        kmi = km.keymap_items.new("wm.call_menu_pie","Z","PRESS").properties.name='HP_MT_popup_uber'
        kmi = km.keymap_items.new("popup.hp_properties", 'P',"PRESS", ctrl=True, shift=True)
        kmi = km.keymap_items.new("popup.hp_materials", 'V',"PRESS", shift=True)
    # kmi = km.keymap_items.new('gpencil.blank_frame_add', 'B', 'PRESS', key_modifier='FOUR')
# "ACCENT_GRAVE"
#Window
    km = kc.keymaps.new('Window', space_type='EMPTY', region_type='WINDOW', modal=False)
    Global_Keys()
    # object.hide_viewport does not exist (5.2); H is Object Mode's own hide.
    kmi = km.keymap_items.new('wm.save_homefile', 'U', 'PRESS', ctrl=True)
    kmi = km.keymap_items.new('transform.translate', 'SPACE', 'PRESS')
    #kmi = km.keymap_items.new('object.modal_translate', 'SPACE', 'PRESS')

    kmi = km.keymap_items.new('view3d.smart_delete', 'X', 'PRESS')
    kmi = km.keymap_items.new('mesh.dissolve_mode', 'X', 'PRESS',ctrl=True)
#kmi = km.keymap_items.new('transform.resize', 'SPACE', 'PRESS', alt=True)
    kmi = km.keymap_items.new('transform.rotate', 'C', 'PRESS')
    kmi = km.keymap_items.new("wm.call_menu_pie", k_menu,"PRESS",ctrl=True ,shift=True, alt=True).properties.name="HP_MT_pie_areas"
    kmi = km.keymap_items.new("wm.call_menu_pie", 'TAB',"PRESS",shift=True).properties.name="HP_MT_pie_areas"
    kmi = km.keymap_items.new("wm.revert_without_prompt","N","PRESS", alt=True)
    kmi = km.keymap_items.new("screen.redo_last","D","PRESS")
    kmi = km.keymap_items.new('wm.console_toggle', 'TAB', 'PRESS', ctrl=True, shift=True)

    kmi = km.keymap_items.new("wm.call_menu_pie","S","PRESS", ctrl=True).properties.name="HP_MT_pie_save"
    kmi = km.keymap_items.new("wm.call_menu_pie","S","PRESS", ctrl=True, shift=True).properties.name="HP_MT_pie_importexport"
    kmi = km.keymap_items.new('script.reload', 'U', 'PRESS', shift=True)
    kmi = km.keymap_items.new("screen.repeat_last","THREE","PRESS", ctrl=True, shift=True)
    kmi = km.keymap_items.new("ed.undo","TWO","PRESS", ctrl=True, shift=True)
    kmi = km.keymap_items.new('screen.frame_jump', 'PERIOD', 'PRESS', shift=True)



# Map Image
    km = kc.keymaps.new('Image', space_type='IMAGE_EDITOR', region_type='WINDOW', modal=False)
    Global_Keys()
    kmi = km.keymap_items.new('image.view_all', k_viewfit, 'PRESS', ctrl=True, shift=True)
    kmi_props_setattr(kmi.properties, 'fit_view', True)
    kmi = km.keymap_items.new('image.view_pan', k_nav, 'PRESS', shift=True)
    kmi = km.keymap_items.new('image.view_zoom', k_nav, 'PRESS', ctrl=True)

# Map Node Editor
    km = kc.keymaps.new('Node Editor', space_type='NODE_EDITOR', region_type='WINDOW', modal=False)
    kmi = km.keymap_items.new('node.view_selected', k_viewfit, 'PRESS', ctrl=True, shift=True)
# Map View2D
    km = kc.keymaps.new('View2D', space_type='EMPTY', region_type='WINDOW', modal=False)

# Map Animation
    km = kc.keymaps.new('Animation', space_type='EMPTY', region_type='WINDOW', modal=False)
    kmi = km.keymap_items.new('anim.change_frame', k_nav, 'PRESS')
    kmi = km.keymap_items.new('anim.change_frame', k_select, 'PRESS', alt = True)
    kmi = km.keymap_items.new('action.select_box', 'LEFTMOUSE', 'CLICK_DRAG', shift=True)
    kmi_props_setattr(kmi.properties, 'mode', 'ADD')
    kmi = km.keymap_items.new('action.select_box', 'LEFTMOUSE', 'CLICK_DRAG', ctrl=True)
    kmi_props_setattr(kmi.properties, 'mode', 'SUB')
    kmi = km.keymap_items.new('action.select_box', 'LEFTMOUSE', 'CLICK_DRAG')
    kmi_props_setattr(kmi.properties, 'mode', 'SET')
# Map DOPESHEET_EDITOR
    km = kc.keymaps.new('Dopesheet', space_type='DOPESHEET_EDITOR', region_type='WINDOW', modal=False)
    Global_Keys()
    #Dopesheet transform fix
    kmi = km.keymap_items.new('transform.transform', 'SPACE', 'PRESS', repeat=True)
    kmi.properties.mode = 'TIME_TRANSLATE'
    print(f"Created keymap: {km.name}")
    print(f"Added keymap item: {kmi.idname} ({kmi.type})")


    # 5.2: the time.* operators are gone (anim.* / action.* replace them).
    kmi = km.keymap_items.new('anim.change_frame', k_select, 'PRESS', alt = True)
    kmi = km.keymap_items.new('anim.start_frame_set', 'S', 'PRESS')
    kmi = km.keymap_items.new('anim.end_frame_set', 'E', 'PRESS')
    kmi = km.keymap_items.new('action.view_all', k_viewfit, 'PRESS', ctrl=True, shift=True)

# Map Graph Editor
    km = kc.keymaps.new('Graph Editor', space_type='GRAPH_EDITOR', region_type='WINDOW', modal=False)
    Global_Keys()
    kmi = km.keymap_items.new('graph.view_selected', k_viewfit, 'PRESS', ctrl=True, shift=True)
    kmi = km.keymap_items.new('graph.cursor_set', k_select, 'PRESS', alt = True)
    kmi = km.keymap_items.new('graph.select_box', 'LEFTMOUSE', 'CLICK_DRAG', shift=True)
    kmi_props_setattr(kmi.properties, 'mode', 'ADD')
    kmi = km.keymap_items.new('graph.select_box', 'LEFTMOUSE', 'CLICK_DRAG', ctrl=True)
    kmi_props_setattr(kmi.properties, 'mode', 'SUB')
    kmi = km.keymap_items.new('graph.select_box', 'LEFTMOUSE', 'CLICK_DRAG')
    kmi_props_setattr(kmi.properties, 'mode', 'SET')
# Map UV Editor
    km = kc.keymaps.new('UV Editor', space_type='EMPTY', region_type='WINDOW', modal=False)
    Global_Keys()
    kmi = km.keymap_items.new('image.view_selected', k_viewfit, 'PRESS', ctrl=True, shift=True)
    kmi = km.keymap_items.new("wm.call_menu_pie", k_menu,"PRESS",ctrl=True, alt=True).properties.name="HP_MT_pie_rotate90"
# Map Mask Editing
#    km = kc.keymaps.new('Mask Editing', space_type='EMPTY', region_type='WINDOW', modal=False)
#3D View
    km = kc.keymaps.new('3D View', space_type='VIEW_3D', region_type='WINDOW', modal=False)
    Global_Keys()
    kmi = km.keymap_items.new("view3d.smart_scale","S","PRESS")
    kmi = km.keymap_items.new("view3d.hp_draw","D","PRESS", ctrl=True)
#    kmi = km.keymap_items.new('view3d.render_border', 'B', 'PRESS', shift=True)
#    kmi = km.keymap_items.new('view3d.clear_render_border', 'B', 'PRESS', shift=True, ctrl=True)
    kmi = km.keymap_items.new('mesh.hp_extrude', 'SPACE', 'PRESS', shift=True)

    kmi = km.keymap_items.new('view3d.render_border', 'B', 'PRESS',shift=True, ctrl=True)
    kmi = km.keymap_items.new("wm.call_menu_pie", k_menu,"PRESS",ctrl=True ,shift=True, alt=True).properties.name="HP_MT_pie_areas"
    kmi = km.keymap_items.new('view3d.view_selected', k_nav, 'PRESS', ctrl=True, shift=True)
    kmi = km.keymap_items.new('view3d.move', k_nav, 'PRESS', shift=True)
    kmi = km.keymap_items.new('view3d.zoom', k_nav, 'PRESS', ctrl=True)
    kmi = km.keymap_items.new('view3d.rotate', k_nav, 'PRESS')
    kmi = km.keymap_items.new('view3d.manipulator', k_manip, 'PRESS')
    kmi = km.keymap_items.new("wm.call_menu_pie", k_menu,"PRESS",ctrl=True).properties.name="HP_MT_pie_select"
    kmi = km.keymap_items.new("wm.call_menu_pie", k_menu, 'PRESS',ctrl=True, alt=True).properties.name="HP_MT_pie_rotate90"
    kmi = km.keymap_items.new("wm.call_menu_pie", 'V', 'PRESS').properties.name="HP_MT_pie_view"
    kmi = km.keymap_items.new('wm.call_menu_pie', k_menu,'PRESS',ctrl=True, shift=True).properties.name="HP_MT_pie_pivots"
    kmi = km.keymap_items.new('object.hp_paste_image_plane', 'V', 'PRESS', ctrl=True, shift=True)
    kmi = km.keymap_items.new("wm.call_menu_pie","Z","PRESS").properties.name="HP_MT_pie_shading"
    kmi = km.keymap_items.new("wm.call_menu_pie","D","PRESS",ctrl=True, shift=True).properties.name="HP_MT_pie_specials"
    kmi = km.keymap_items.new("wm.call_menu_pie","ONE","PRESS").properties.name="HP_MT_pie_modifiers"
    kmi = km.keymap_items.new("wm.call_menu_pie","X","PRESS",shift=True).properties.name="HP_MT_pie_symmetry"
    kmi = km.keymap_items.new('wm.call_menu_pie', 'B', 'PRESS',ctrl=True).properties.name="HP_MT_pie_boolean"
    kmi = km.keymap_items.new("screen.repeat_last","Z","PRESS",ctrl=True, alt=True)
    kmi = km.keymap_items.new("screen.repeat_last","WHEELINMOUSE","PRESS",ctrl=True, shift=True, alt=True)
    kmi = km.keymap_items.new("ed.undo","WHEELOUTMOUSE","PRESS",ctrl=True, shift=True, alt=True)
    kmi = km.keymap_items.new("view3d.screencast_keys","U","PRESS",alt=True)
    kmi = km.keymap_items.new('view3d.select_lasso', 'LEFTMOUSE', 'CLICK_DRAG', shift=True, ctrl=True)
    kmi = km.keymap_items.new('view3d.select_box', 'LEFTMOUSE', 'CLICK_DRAG',ctrl=True).properties.mode='SUB'
    kmi = km.keymap_items.new('view3d.select_box', 'LEFTMOUSE', 'CLICK_DRAG',shift=True).properties.mode='ADD'
    kmi = km.keymap_items.new('view3d.select_box', 'LEFTMOUSE', 'CLICK_DRAG').properties.mode='SET'
    kmi = km.keymap_items.new("wm.search_menu","FIVE","PRESS")
    kmi = km.keymap_items.new("view3d.subdivision_toggle","TAB","PRESS")
    # kmi = km.keymap_items.new("view3d.smart_snap_cursor","RIGHTMOUSE","PRESS",ctrl=True)
    kmi = km.keymap_items.new("view3d.smart_snap_origin","RIGHTMOUSE","PRESS",ctrl=True, shift=True)
    kmi = km.keymap_items.new("view3d.smart_snap_cursor","RIGHTMOUSE","PRESS",ctrl=True)
    kmi = km.keymap_items.new("view3d.smart_snap_origin_collection","RIGHTMOUSE","PRESS",ctrl=True, shift=True, alt=True)


#Mesh
    km = kc.keymaps.new(name='Mesh')
    Global_Keys()
    # Double move operator
    #kmi = km.keymap_items.new("wm.modal_move_operator", 'SPACE', 'PRESS')
    #kmi = km.keymap_items.new('wm.toolbar', 'SPACE', 'PRESS')
    kmi = km.keymap_items.new('view3d.render_border', 'Z', 'PRESS', shift=True)
    # kmi = km.keymap_items.new('view3d.clear_render_border', 'Z', 'PRESS', shift=True, ctrl=True)
    kmi = km.keymap_items.new("mesh.dupli_extrude_cursor", 'E', 'PRESS')
    kmi = km.keymap_items.new("transform.edge_bevelweight", 'E', 'PRESS', ctrl=True, shift=True)
    #kmi = km.keymap_items.new('transform.translate', 'LEFTMOUSE', 'CLICK_DRAG')
    kmi = km.keymap_items.new('view3d.select_through_border', 'LEFTMOUSE', 'CLICK_DRAG')
    kmi = km.keymap_items.new('view3d.select_through_border_add', 'LEFTMOUSE', 'CLICK_DRAG',shift=True)
    kmi = km.keymap_items.new('view3d.select_through_border_sub', 'LEFTMOUSE', 'CLICK_DRAG',ctrl=True)
    kmi = km.keymap_items.new("wm.call_menu_pie","A","PRESS", shift=True).properties.name="HP_MT_pie_add"
    kmi = km.keymap_items.new("wm.call_menu","W","PRESS").properties.name="VIEW3D_MT_edit_mesh_context_menu"
    kmi = km.keymap_items.new("screen.userpref_show","TAB","PRESS", ctrl=True)
    kmi = km.keymap_items.new("view3d.subdivision_toggle","TAB","PRESS")
#    kmi = km.keymap_items.new('mesh.select_all', k_select, 'CLICK', ctrl=True)
#    kmi_props_setattr(kmi.properties, 'action', 'INVERT')
    kmi = km.keymap_items.new('mesh.shortest_path_pick', 'LEFTMOUSE', 'CLICK',ctrl=True, shift=True).properties.use_fill=True
    kmi = km.keymap_items.new('mesh.select_linked', k_select, 'DOUBLE_CLICK')
    kmi_props_setattr(kmi.properties, 'delimit', {'SEAM'})
    kmi = km.keymap_items.new('mesh.select_linked', k_select, 'DOUBLE_CLICK', shift=True)
    kmi_props_setattr(kmi.properties, 'delimit', {'SEAM'})
    kmi = km.keymap_items.new('mesh.select_more', 'WHEELINMOUSE', 'PRESS',ctrl=True, shift=True)
    kmi = km.keymap_items.new('mesh.select_less', 'WHEELOUTMOUSE', 'PRESS',ctrl=True, shift=True)
    kmi = km.keymap_items.new('mesh.select_more', 'Z', 'PRESS',alt=True)
    kmi = km.keymap_items.new('mesh.select_next_item', 'WHEELINMOUSE', 'PRESS', shift=True)
    kmi = km.keymap_items.new('mesh.select_next_item', 'Z', 'PRESS', shift=True)
    kmi = km.keymap_items.new('mesh.select_prev_item', 'WHEELOUTMOUSE', 'PRESS', shift=True)
    kmi = km.keymap_items.new('mesh.edgering_select', k_select, 'DOUBLE_CLICK', alt=True).properties.extend = False
    # 5.2 split mesh.loop_multi_select into select_edge_loop_multi / select_edge_ring_multi.
    kmi = km.keymap_items.new('mesh.select_edge_loop_multi', k_select, 'DOUBLE_CLICK', alt=True, shift=True)
    kmi = km.keymap_items.new('mesh.loop_select', k_select, 'PRESS', alt=True, shift=True).properties.extend = True
    kmi = km.keymap_items.new('mesh.loop_select', k_select, 'PRESS', alt=True).properties.extend = False
    kmi = km.keymap_items.new('mesh.normals_make_consistent', 'N', 'PRESS', ctrl=True).properties.inside = False
    kmi = km.keymap_items.new("wm.call_menu_pie","FOUR","PRESS").properties.name="GPENCIL_PIE_tool_palette"
    kmi = km.keymap_items.new("mesh.select_prev_item","TWO","PRESS")
    kmi = km.keymap_items.new("mesh.select_next_item","THREE","PRESS")
    kmi = km.keymap_items.new("mesh.select_less","TWO","PRESS", ctrl=True)
    kmi = km.keymap_items.new("mesh.select_more","THREE","PRESS", ctrl=True)
    kmi = km.keymap_items.new("mesh.inset", "SPACE", "PRESS", alt=True)
    kmi = km.keymap_items.new("mesh.push_and_slide","G","PRESS", shift=True)
#    kmi_props_setattr(kmi.properties, 'use_even_offset', True)
    kmi = km.keymap_items.new('object.separate_and_select', 'P', 'PRESS')
    kmi = km.keymap_items.new('mesh.bridge_edge_loops', 'B', 'PRESS', shift=True)
    kmi = km.keymap_items.new('mesh.bridge_edge_loops', 'B', 'PRESS', ctrl=True, shift=True).properties.number_cuts = 12
    kmi = km.keymap_items.new('transform.edge_bevelweight','B', 'PRESS', alt=True).properties.value = 1
    kmi = km.keymap_items.new('view3d.smart_bevel','B', 'PRESS')
    kmi = km.keymap_items.new('mesh.merge', 'J', 'PRESS', ctrl=True)
    kmi_props_setattr(kmi.properties, 'type', 'LAST')
    kmi = km.keymap_items.new('mesh.hp_unhide', 'H', 'PRESS', ctrl=True, shift=True)
#Grease Pencil
    km = kc.keymaps.new('Grease Pencil', space_type='EMPTY', region_type='WINDOW', modal=False)
    Global_Keys()
    # gpencil.* was replaced by grease_pencil.* in 4.3; see Keymap_Heavypoly_GP()
    # kmi = km.keymap_items.new('gpencil.select_box', k_select,'CLICK_DRAG')
    # kmi_props_setattr(kmi.properties, 'mode', 'SET')
    # kmi_props_setattr(kmi.properties, 'wait_for_input',False)
    # kmi = km.keymap_items.new('gpencil.select_box', k_select,'CLICK_DRAG', ctrl=True)
    # kmi_props_setattr(kmi.properties, 'mode', 'SUB')
    # kmi_props_setattr(kmi.properties, 'wait_for_input',False)
    # kmi = km.keymap_items.new('gpencil.select_box', k_select, 'CLICK_DRAG', shift=True)
    # kmi_props_setattr(kmi.properties, 'mode', 'ADD')
    # kmi_props_setattr(kmi.properties, 'wait_for_input',False)
#Image Paint
    km = kc.keymaps.new(name='Image Paint')
    kmi = km.keymap_items.new('paint.sample_color', 'S', 'PRESS')
#Object Mode
    km = kc.keymaps.new(name='Object Mode')
    Global_Keys()
    # kmi = km.keymap_items.new('view3d.smart_bevel','B', 'PRESS')
    #kmi = km.keymap_items.new('object.select_all', k_select, 'CLICK_DRAG')
    #kmi_props_setattr(kmi.properties, 'action', 'DESELECT')
#    kmi = km.keymap_items.new('object.select_all', k_select, 'CLICK', ctrl=True)
#    kmi_props_setattr(kmi.properties, 'action', 'INVERT')
    kmi = km.keymap_items.new('object.hide_view_clear', 'H', 'PRESS', ctrl=True, shift=True)
    # Stock Alt+H (Show Hidden Objects) is missing from Object Mode on
    # Azusa's 5.2 install - Key-Binding search shows no Object Mode entry,
    # while the menu item and a hand-assigned Alt+H both work. Bind it here
    # so it works out of the box.
    kmi = km.keymap_items.new('object.hide_view_clear', 'H', 'PRESS', alt=True)

#Sculpt Mode
    km = kc.keymaps.new(name='Sculpt')
    Global_Keys()
    kmi = km.keymap_items.new("wm.call_menu_pie", 'V', 'PRESS').properties.name="HP_MT_pie_view"

# Map Curve
    km = kc.keymaps.new('Curve', space_type='EMPTY', region_type='WINDOW', modal=False)
    kmi = km.keymap_items.new('curve.subdivide', 'R', 'PRESS', ctrl=True)
    Global_Keys()
    kmi = km.keymap_items.new('curve.select_linked', k_select, 'DOUBLE_CLICK', shift=True)
    kmi = km.keymap_items.new('curve.select_linked_pick', k_select, 'DOUBLE_CLICK')
    kmi = km.keymap_items.new('curve.reveal', 'H', 'PRESS', ctrl=True, shift=True)
    kmi = km.keymap_items.new('curve.shortest_path_pick', k_select, 'PRESS', ctrl=True, shift=True)
    kmi = km.keymap_items.new('curve.draw', 'LEFTMOUSE', 'PRESS', alt=True)

# Outliner
    km = kc.keymaps.new('Outliner', space_type='OUTLINER', region_type='WINDOW', modal=False)
    kmi = km.keymap_items.new('outliner.show_active', k_nav, 'PRESS', ctrl=True, shift=True)
    Global_Keys()

    kmi = km.keymap_items.new('wm.delete_without_prompt', 'X', 'PRESS')

# Lattice
    km = kc.keymaps.new(name='Lattice')
    Global_Keys()
    kmi = km.keymap_items.new('view3d.select_box', 'LEFTMOUSE', 'CLICK_DRAG', shift=False, ctrl=False)
    kmi = km.keymap_items.new('view3d.select_box', 'LEFTMOUSE', 'CLICK_DRAG', shift=True, ctrl=False)
    kmi_props_setattr(kmi.properties, 'mode', 'ADD')
    kmi = km.keymap_items.new('view3d.select_box', 'LEFTMOUSE', 'CLICK_DRAG', shift=False, ctrl=True)
    kmi_props_setattr(kmi.properties, 'mode', 'SUB')





# ---------------------------------------------------------------- 5.x additions

# Grease Pencil keymap names moved around in 4.3 (GPv3). Try every spelling.
# NOT "Grease Pencil" - that one is the annotation keymap and is live in the
# 3D View in every mode, so a double click registered there ate the mesh one.
GP_EDIT_KEYMAPS = (
    "Grease Pencil Edit Mode",
    "Grease Pencil Stroke Edit Mode",
)
GP_PAINT_KEYMAPS = (
    "Grease Pencil Paint Mode",
    "Grease Pencil Stroke Paint Mode",
)
GP_SCULPT_KEYMAPS = (
    "Grease Pencil Sculpt Mode",
    "Grease Pencil Stroke Sculpt Mode",
)

# Mode keymaps where Blender puts transform.translate on a plain LMB
# click-drag (from _template_items_transform_actions). Mode keymaps are
# checked before the generic 3D View keymap that holds HEAVYPOLY's
# view3d.select_box, so any of these left active swallows the drag and
# moves the selection instead of box-selecting.
DRAG_TRANSLATE_KEYMAPS = (
    "Object Mode",
    "Curve",
    "Curves",
    "Pose",
) + GP_EDIT_KEYMAPS
# Modes that object.transfer_mode can hop between.
TRANSFER_MODE_KEYMAPS = (
    "Sculpt",
    "Vertex Paint",
    "Weight Paint",
    "Image Paint",
) + GP_PAINT_KEYMAPS + GP_SCULPT_KEYMAPS


def _existing_keymap_names(candidates):
    """Return only the keymap names Blender actually ships in this version."""
    kc = bpy.context.window_manager.keyconfigs.get('Blender')
    if kc is None:
        return list(candidates)
    found = [name for name in candidates if kc.keymaps.get(name)]
    return found or [candidates[0]]


def Keymap_Heavypoly_GP():
    """Double click selects a whole stroke, the way it does on meshes."""
    kc = bpy.context.window_manager.keyconfigs.addon
    if kc is None:
        return
    for name in _existing_keymap_names(GP_EDIT_KEYMAPS):
        km = kc.keymaps.new(name, space_type='EMPTY', region_type='WINDOW', modal=False)
        kmi = km.keymap_items.new('grease_pencil.hp_select_linked_pick',
                                  'LEFTMOUSE', 'DOUBLE_CLICK')
        kmi_props_setattr(kmi.properties, 'extend', False)
        kmi = km.keymap_items.new('grease_pencil.hp_select_linked_pick',
                                  'LEFTMOUSE', 'DOUBLE_CLICK', shift=True)
        kmi_props_setattr(kmi.properties, 'extend', True)
        print("[HEAVYPOLY] GP double click select registered in '%s'" % name)


def Keymap_Heavypoly_TransferMode():
    """Alt+LMB hops to whatever object is under the cursor, keeping the mode."""
    kc = bpy.context.window_manager.keyconfigs.addon
    if kc is None:
        return
    if not hasattr(bpy.ops.object, "transfer_mode"):
        print("[HEAVYPOLY] object.transfer_mode not available - skipped")
        return
    for name in TRANSFER_MODE_KEYMAPS:
        try:
            km = kc.keymaps.new(name=name)
            km.keymap_items.new('object.transfer_mode', 'LEFTMOUSE', 'PRESS', alt=True)
        except Exception as e:
            print("[HEAVYPOLY] transfer_mode not bound in '%s': %r" % (name, e))



# Modes that expose a mirror / symmetry toggle.
SYMMETRY_KEYMAPS = (
    "Mesh",
    "Sculpt",
    "Vertex Paint",
    "Weight Paint",
    "Image Paint",
)


def Keymap_Heavypoly_Symmetry():
    """Ctrl+Shift+X / Y / Z toggles symmetry for whichever mode you're in."""
    kc = bpy.context.window_manager.keyconfigs.addon
    if kc is None:
        return
    for name in SYMMETRY_KEYMAPS:
        try:
            km = kc.keymaps.new(name=name)
        except Exception as e:
            print("[HEAVYPOLY] symmetry keymap '%s' failed: %r" % (name, e))
            continue
        for axis in ('X', 'Y', 'Z'):
            kmi = km.keymap_items.new('object.hp_toggle_symmetry', axis, 'PRESS',
                                      ctrl=True, shift=True)
            kmi_props_setattr(kmi.properties, 'axis', axis)



def disable_pie_kmi(km, menu_name, type, value, shift=False, ctrl=False,
                    alt=False, retries=10):
    """Disable a stock pie menu by the menu it opens.

    wm.call_menu_pie is used by both Blender and HEAVYPOLY, so matching on the
    operator alone would switch off our own pie as well.
    """
    wm = bpy.context.window_manager
    kc = wm.keyconfigs.get('Blender')
    keymap = kc.keymaps.get(km) if kc else None
    if keymap is None:
        print("[HEAVYPOLY] keymap '%s' not found - skipped" % km)
        return

    for kmi in keymap.keymap_items:
        if kmi.idname != 'wm.call_menu_pie':
            continue
        if (kmi.type, kmi.value, kmi.shift, kmi.ctrl, kmi.alt) != (type, value, shift, ctrl, alt):
            continue
        if getattr(kmi.properties, 'name', None) != menu_name:
            continue
        kmi.active = False
        print("Disabled pie", menu_name)
        return

    if retries > 0:
        bpy.app.timers.register(
            lambda: disable_pie_kmi(km, menu_name, type, value, shift, ctrl,
                                    alt, retries - 1),
            first_interval=0.1)



def Keymap_Heavypoly_TransformModal(retries=20):
    """Space locks to Y while a transform is running.

    Move / Rotate / Scale share the Transform Modal Map, so one entry covers
    all three. X and Z are Blender defaults and left alone.

    Modal key-maps are rejected by the add-on keyconfig ("Modal key-maps not
    supported for add-on key-config"), so repurpose the stock Space = Confirm
    entry in the user keyconfig instead of adding a new one. Changing an
    existing item rather than appending keeps this reversible.
    """
    kc = bpy.context.window_manager.keyconfigs.user
    km = kc.keymaps.get('Transform Modal Map') if kc else None
    if km is None:
        if retries > 0:
            bpy.app.timers.register(
                lambda: Keymap_Heavypoly_TransformModal(retries - 1),
                first_interval=0.2)
        else:
            print("[HEAVYPOLY] Transform Modal Map not found")
        return

    for kmi in km.keymap_items:
        if kmi.type != 'SPACE' or kmi.value != 'PRESS':
            continue
        if kmi.propvalue == 'AXIS_Y':
            return          # already done
        if kmi.propvalue == 'CONFIRM':
            try:
                kmi.propvalue = 'AXIS_Y'
                kmi.active = True
                print("[HEAVYPOLY] Space = Y axis lock registered")
            except Exception as e:
                print("[HEAVYPOLY] could not repurpose Space: %r" % (e,))
            return

    print("[HEAVYPOLY] no Space entry in Transform Modal Map to repurpose")


def Keymap_Heavypoly_TransformModal_Restore():
    """Put Space back to Confirm when the add-on is switched off."""
    kc = bpy.context.window_manager.keyconfigs.user
    km = kc.keymaps.get('Transform Modal Map') if kc else None
    if km is None:
        return
    for kmi in km.keymap_items:
        if kmi.type == 'SPACE' and kmi.propvalue == 'AXIS_Y':
            try:
                kmi.propvalue = 'CONFIRM'
            except Exception:
                pass
            return


def disable_modal_kmi(km, propvalue, type, value, retries=10):
    """Switch off a stock entry in a modal keymap.

    Modal items are identified by propvalue rather than an operator name.
    """
    wm = bpy.context.window_manager
    kc = wm.keyconfigs.get('Blender')
    keymap = kc.keymaps.get(km) if kc else None
    if keymap is None:
        print("[HEAVYPOLY] modal keymap '%s' not found - skipped" % km)
        return

    for kmi in keymap.keymap_items:
        if getattr(kmi, 'propvalue', None) != propvalue:
            continue
        if (kmi.type, kmi.value) != (type, value):
            continue
        kmi.active = False
        print("Disabled modal", propvalue)
        return

    if retries > 0:
        bpy.app.timers.register(
            lambda: disable_modal_kmi(km, propvalue, type, value, retries - 1),
            first_interval=0.1)


#Function to disable keymap confict
def disable_default_kmi(km=None, idname=None, retries=1):
    wm = bpy.context.window_manager

    if not (km and idname) or retries < 1:
        return

    # the default keyconfig
    kc = wm.keyconfigs.get('Blender')
    keymap = kc.keymaps.get(km) if kc else None
    if keymap is None:
        # Keymap names change between Blender versions - never abort register()
        print("[HEAVYPOLY] keymap '%s' not found - skipped" % km)
        return
    for kmi in keymap.keymap_items:
        if kmi.idname == idname:
            kmi.active = False
            print("Disabled", kmi.name)
            return

    # add some delay
    bpy.app.timers.register(
        lambda: disable_default_kmi(km, idname,retries - 1),
        first_interval=0.1)
    
def disable_specific_kmi(km=None, idname=None, type=None, value=None, shift=None, ctrl=None, alt=None,  retries=1):
    wm = bpy.context.window_manager
    if not (km and idname) or retries < 1:
        return
    # the default keyconfig
    kc = wm.keyconfigs.get('Blender')
    keymap = kc.keymaps.get(km) if kc else None
    if keymap is None:
        print("[HEAVYPOLY] keymap '%s' not found - skipped" % km)
        return
    for kmi in keymap.keymap_items:
        if kmi.idname == idname and kmi.type == type and kmi.value == value and kmi.shift == shift and kmi.ctrl == ctrl and kmi.alt == alt:
            kmi.active = False
            print("Disabled", kmi.name)
            return

    # add some delay
    bpy.app.timers.register(
        lambda: disable_specific_kmi(km, idname, type, value, shift, ctrl, alt, retries - 1),
        first_interval=0.1)

def disable_stock_tab(retries=10):
    """Switch off whatever Blender put on plain Tab in Object Non-modal.

    Matching object.editmode_toggle by name in the default keyconfig did
    nothing on a real 5.2 install - either the idname changed or the live
    entry is the copy in keyconfigs.user. So: match by key alone, skip our
    own subdivision toggle, check both keyconfigs, and print every entry
    that gets switched off so the console shows what was actually there.
    """
    wm = bpy.context.window_manager
    found = False
    for kc in (wm.keyconfigs.get('Blender'), wm.keyconfigs.user):
        if kc is None:
            continue
        km = kc.keymaps.get('Object Non-modal')
        if km is None:
            continue
        for kmi in km.keymap_items:
            if (kmi.type == 'TAB' and kmi.value == 'PRESS'
                    and not kmi.shift and not kmi.ctrl and not kmi.alt
                    and not kmi.oskey
                    and kmi.idname != 'view3d.subdivision_toggle'):
                found = True
                if kmi.active:
                    kmi.active = False
                    print("[HEAVYPOLY] disabled %s on Tab (%s / %s)"
                          % (kmi.idname, kc.name, km.name))
    if not found:
        if retries > 0:
            bpy.app.timers.register(lambda: disable_stock_tab(retries - 1),
                                    first_interval=0.2)
        else:
            print("[HEAVYPOLY] no stock Tab entry found in Object Non-modal")


def disable_stock_delete(retries=10):
    """Switch off Blender's object.delete entries on X in Object Mode.

    Shift+X there is the stock "delete globally" binding; Object Mode is
    checked before the generic 3D View keymap, so it ate HEAVYPOLY's
    Shift+X symmetry pie in Object Mode only - Edit Mode was fine, which
    is what gave it away. disable_default_kmi() couldn't catch it: it
    stops after the first object.delete match and only edits the 'Blender'
    keyconfig, while the entry that actually fires is the copy in
    keyconfigs.user - the same two failure modes as the stock Tab entry,
    so this follows disable_stock_tab(). Plain X stays covered too
    (HEAVYPOLY's own delete there is view3d.smart_delete, a different
    idname, so it is never matched).
    """
    wm = bpy.context.window_manager
    found = False
    for kc in (wm.keyconfigs.get('Blender'), wm.keyconfigs.user):
        if kc is None:
            continue
        km = kc.keymaps.get('Object Mode')
        if km is None:
            continue
        for kmi in km.keymap_items:
            if (kmi.idname == 'object.delete' and kmi.type == 'X'
                    and kmi.value == 'PRESS'
                    and not kmi.ctrl and not kmi.alt and not kmi.oskey):
                found = True
                if kmi.active:
                    kmi.active = False
                    print("[HEAVYPOLY] disabled object.delete on %s (%s / %s)"
                          % ("Shift+X" if kmi.shift else "X", kc.name, km.name))
    if not found:
        if retries > 0:
            bpy.app.timers.register(lambda: disable_stock_delete(retries - 1),
                                    first_interval=0.2)
        else:
            print("[HEAVYPOLY] no stock object.delete on X found in Object Mode")


def disable_stock_maximize(retries=10):
    """Switch off Blender's Ctrl+Space "Toggle Maximize Area".

    It lives in the Screen keymap, so it is live in every editor. In the
    3D View HEAVYPOLY's Ctrl+Space select pie wins, but in the Shader
    Editor, Outliner etc. Ctrl+Space blew the area up to full screen.
    Maximize is still in the Areas pie (Ctrl+Shift+Alt+Space). Only plain
    Ctrl+Space is matched; Ctrl+Alt+Space (fullscreen area) is left alone.
    Same recipe as disable_stock_delete(): both keyconfigs, print what
    was switched off.
    """
    wm = bpy.context.window_manager
    found = False
    for kc in (wm.keyconfigs.get('Blender'), wm.keyconfigs.user):
        if kc is None:
            continue
        km = kc.keymaps.get('Screen')
        if km is None:
            continue
        for kmi in km.keymap_items:
            if (kmi.idname == 'screen.screen_full_area' and kmi.type == 'SPACE'
                    and kmi.value == 'PRESS' and kmi.ctrl
                    and not kmi.shift and not kmi.alt and not kmi.oskey):
                found = True
                if kmi.active:
                    kmi.active = False
                    print("[HEAVYPOLY] disabled screen.screen_full_area on Ctrl+Space (%s / %s)"
                          % (kc.name, km.name))
    if not found:
        if retries > 0:
            bpy.app.timers.register(lambda: disable_stock_maximize(retries - 1),
                                    first_interval=0.2)
        else:
            print("[HEAVYPOLY] no stock Ctrl+Space maximize found in Screen")


def disable_stock_sculpt_v(retries=10):
    """Switch off whatever Blender put on plain V in the Sculpt keymap.

    Azusa's call: V in Sculpt Mode opens HEAVYPOLY's View pie, not a brush.
    Up to 4.x the stock entry was paint.brush_select; 5.2 removed that
    operator and binds brush.asset_activate (Draw brush) instead. Matching
    by idname in the default keyconfig alone has silently missed before
    (see disable_stock_tab), so: match by key, skip our own View pie
    binding, cover both keyconfigs, and print what was switched off.
    """
    wm = bpy.context.window_manager
    found = False
    for kc in (wm.keyconfigs.get('Blender'), wm.keyconfigs.user):
        if kc is None:
            continue
        km = kc.keymaps.get('Sculpt')
        if km is None:
            continue
        for kmi in km.keymap_items:
            if (kmi.type == 'V' and kmi.value == 'PRESS'
                    and not kmi.shift and not kmi.ctrl and not kmi.alt
                    and not kmi.oskey
                    and kmi.idname != 'wm.call_menu_pie'):
                found = True
                if kmi.active:
                    kmi.active = False
                    print("[HEAVYPOLY] disabled %s on V (%s / %s)"
                          % (kmi.idname, kc.name, km.name))
    if not found:
        if retries > 0:
            bpy.app.timers.register(lambda: disable_stock_sculpt_v(retries - 1),
                                    first_interval=0.2)
        else:
            print("[HEAVYPOLY] no stock V entry found in Sculpt")



def disable_stock_object_scale(retries=10):
    """Switch off Blender's plain S (transform.resize) in Object Mode.

    S in the 3D View is HEAVYPOLY's view3d.smart_scale: scale, then bake
    the result into the mesh so the object reads 1.0 again. The stock
    Object Mode keymap has transform.resize on the same key and is checked
    before the 3D View keymap, so when that entry is live the plain scale
    wins and nothing is applied - which is what Azusa saw on her Mac
    (Nov 2026). The disable used to go through disable_default_kmi
    (default keyconfig only, first idname match), the recipe that already
    missed for Tab, Shift+X and LMB drag. Same fix: match by key in both
    keyconfigs, skip our own items, print what was switched off. Alt+S
    (Clear Scale) and Shift+S are left alone.
    """
    wm = bpy.context.window_manager
    found = False
    for kc in (wm.keyconfigs.get('Blender'), wm.keyconfigs.user):
        if kc is None:
            continue
        km = kc.keymaps.get('Object Mode')
        if km is None:
            continue
        for kmi in km.keymap_items:
            if (kmi.type == 'S' and kmi.value == 'PRESS'
                    and not kmi.shift and not kmi.ctrl and not kmi.alt
                    and not kmi.oskey
                    and kmi.idname == 'transform.resize'):
                found = True
                if kmi.active:
                    kmi.active = False
                    print("[HEAVYPOLY] disabled %s on S (%s / %s)"
                          % (kmi.idname, kc.name, km.name))
    if not found:
        if retries > 0:
            bpy.app.timers.register(lambda: disable_stock_object_scale(retries - 1),
                                    first_interval=0.2)
        else:
            print("[HEAVYPOLY] no stock transform.resize on S found in Object Mode")


def disable_stock_drag_translate(retries=10, keymaps=None):
    """Switch off Blender's drag-to-move in every mode keymap that has it.

    Azusa's call: dragging in the 3D View box-selects, whatever tool is
    highlighted in the toolbar. The stock Object Mode / Curve / Curves /
    Pose / Grease Pencil Edit Mode keymaps carry transform.translate on a
    plain LMB click-drag (from _template_items_transform_actions), and mode
    keymaps are checked before the generic 3D View one, so each of them
    swallowed the drag before HEAVYPOLY's view3d.select_box could see it.

    Until 1.31.20 only the GP keymaps got this treatment; Object Mode,
    Curve and Curves went through disable_specific_kmi (default keyconfig
    only, matched by operator name, one retry), which is the recipe that
    already silently missed for Tab and Shift+X - and on Azusa's Mac
    (Nov 2026) a drag in Object Mode moved the object. Same recipe as
    disable_stock_tab(): match by key in both keyconfigs, skip our own
    items, print what was switched off, and retry briefly per keymap in
    case it is not built yet.
    """
    wm = bpy.context.window_manager
    if keymaps is None:
        keymaps = DRAG_TRANSLATE_KEYMAPS
    missing = []
    for km_name in keymaps:
        found = False
        for kc in (wm.keyconfigs.get('Blender'), wm.keyconfigs.user):
            if kc is None:
                continue
            km = kc.keymaps.get(km_name)
            if km is None:
                continue
            for kmi in km.keymap_items:
                if (kmi.type == 'LEFTMOUSE' and kmi.value == 'CLICK_DRAG'
                        and not kmi.shift and not kmi.ctrl and not kmi.alt
                        and not kmi.oskey
                        and kmi.idname == 'transform.translate'):
                    found = True
                    if kmi.active:
                        kmi.active = False
                        print("[HEAVYPOLY] disabled %s on LMB drag (%s / %s)"
                              % (kmi.idname, kc.name, km.name))
        if not found:
            missing.append(km_name)
    if missing:
        if retries > 0:
            bpy.app.timers.register(
                lambda: disable_stock_drag_translate(retries - 1, tuple(missing)),
                first_interval=0.2)
        else:
            # The GP keymap has two spellings and only one exists; the rest
            # really should be there, so say which ones were not.
            absent = [n for n in missing if n not in GP_EDIT_KEYMAPS]
            if absent:
                print("[HEAVYPOLY] no stock LMB drag transform.translate found in: %s"
                      % ", ".join(absent))


def get_active_kmi(space: str, **kwargs) -> bpy.types.KeyMapItem:
    kc = bpy.context.window_manager.keyconfigs.active
    km = kc.keymaps.get(space)
    if km:
        for kmi in km.keymap_items:
            for key, val in kwargs.items():
                if getattr(kmi, key) != val and val is not None:
                    break
            else:
                return kmi


def deactivate_kmi(space: str, **kwargs):
    """Deactivate a stock keymap item if it exists.

    get_active_kmi() returns None when the keymap or the item is missing,
    which happens whenever Blender renames a keymap between versions.
    Assigning to None used to raise AttributeError and abort register(),
    leaving every later conflict-removal unapplied.
    """
    try:
        kmi = get_active_kmi(space, **kwargs)
    except Exception as e:
        print("[HEAVYPOLY] keymap lookup failed for '%s': %r" % (space, e))
        return
    if kmi is None:
        print("[HEAVYPOLY] keymap item not found in '%s' (%s) - skipped" % (space, kwargs))
        return
    kmi.active = False
    print("Disabled", kmi.name)


# Every keymap item this add-on adds, so unregister() can take them away again.
addon_keymaps = []

# --- macOS: Q as a second key for the Selection pie -------------------------
# Ctrl+Space is awkward on a Mac twice over: Control sits in the far corner,
# and with two input sources macOS takes the chord for itself (see
# HEAVYPOLY_macos_keys.py). Plain Q is free in every mode keymap of the stock
# 5.2 keymap - its only user is Quick Favorites in the Window keymap, which
# is checked after the 3D View keymap, so nothing needs disabling: inside the
# 3D View Q opens the pie, everywhere else it is still Quick Favorites.
# Mac only (Azusa, 2026-12-30): non-beginners on Windows may use Quick
# Favorites. It also splits a bug report in one question: Q opens the pie
# but Ctrl+Space does not = macOS has the chord; neither = HEAVYPOLY.
# Tracked apart from addon_keymaps so the preference can switch it live.
IS_MAC = sys.platform == "darwin"
_mac_q_items = []


def _mac_q_enabled():
    addon = bpy.context.preferences.addons.get(__package__)
    if addon is None or addon.preferences is None:
        return True
    return getattr(addon.preferences, "mac_q_select_pie", True)


def _remove_mac_q():
    for km, kmi in _mac_q_items:
        try:
            km.keymap_items.remove(kmi)
        except Exception:
            pass
    _mac_q_items.clear()


def apply_mac_q():
    """Add or remove the Q binding to match the platform and the preference."""
    _remove_mac_q()
    if not IS_MAC or not _mac_q_enabled():
        return
    kc = bpy.context.window_manager.keyconfigs.addon
    if kc is None:
        return
    km = kc.keymaps.new('3D View', space_type='VIEW_3D', region_type='WINDOW', modal=False)
    kmi = km.keymap_items.new("wm.call_menu_pie", 'Q', 'PRESS')
    kmi.properties.name = "HP_MT_pie_select"
    _mac_q_items.append((km, kmi))
    print("[HEAVYPOLY] macOS: Q also opens the Selection pie")


def _snapshot(kc):
    """Remember which keymap items already existed, per keymap."""
    if kc is None:
        return {}
    return {km.name: {kmi.id for kmi in km.keymap_items} for km in kc.keymaps}


def _record_new_items(kc, before):
    """Store whatever appeared since the snapshot."""
    if kc is None:
        return
    for km in kc.keymaps:
        known = before.get(km.name, set())
        for kmi in km.keymap_items:
            if kmi.id not in known:
                addon_keymaps.append((km, kmi))


def register():
    # Apply Keymap / Apply All call this again, so clear our previous items
    # first. Without this every press stacked another copy of every shortcut.
    if addon_keymaps:
        print("[HEAVYPOLY] clearing %d previously registered items" % len(addon_keymaps))
        unregister()

    kc = bpy.context.window_manager.keyconfigs.addon
    before = _snapshot(kc)

    Keymap_Heavypoly()
    Keymap_Heavypoly_GP()
    Keymap_Heavypoly_TransferMode()
    Keymap_Heavypoly_Symmetry()
    Keymap_Heavypoly_TransformModal()

    _record_new_items(kc, before)
    print("[HEAVYPOLY] registered %d keymap items" % len(addon_keymaps))
    apply_mac_q()
    # S is our smart_scale (3D View keymap); the stock Object Mode resize on
    # the same key is checked first and skips the auto-apply. Both
    # keyconfigs, matched by key - see disable_stock_object_scale().
    disable_stock_object_scale()
    # Stock LMB drag = transform.translate in Object Mode / Curve / Curves /
    # Pose / GP Edit Mode hid our box select (mode keymaps are checked before
    # the 3D View keymap). Both keyconfigs, matched by key - the old
    # default-keyconfig-only disable did not take on Azusa's Mac.
    disable_stock_drag_translate()
    # Stock delete sits on both X and Shift+X in Object Mode; the Shift+X
    # copy shadowed the symmetry pie (Object Mode is checked before the
    # 3D View keymap). Covers both keyconfigs, unlike disable_default_kmi.
    disable_stock_delete()
    # Ctrl+Space maximized the area in every editor but the 3D View.
    disable_stock_maximize()
    disable_default_kmi('Object Mode', 'screen.animation_play')

    disable_specific_kmi('Grease Pencil Edit Mode', 'wm.call_menu','X','PRESS',False,False,False)

    disable_default_kmi('Window', 'screen.animation_play')

    disable_default_kmi('Frames', 'screen.animation_play')

    disable_default_kmi('Mesh', 'wm.call_menu')
    # E is HEAVYPOLY's Extrude to Cursor. Blender puts its own extrude on the
    # same key in the same keymap, so both fired and the new vertex followed
    # the mouse instead of staying put.
    disable_specific_kmi('Mesh', 'view3d.edit_mesh_extrude_move_normal',
                         'E', 'PRESS', False, False, False)
    # Z is HEAVYPOLY's shading pie; Blender's own shading pie sits on the same
    # key. Matched by menu name so we don't switch off our own.
    disable_pie_kmi('3D View', 'VIEW3D_MT_shading_pie', 'Z', 'PRESS')
    # Ctrl+Shift+X is HEAVYPOLY's symmetry toggle. Blender puts the colour
    # sampler on the same key in every paint mode, and that fired first, which
    # is why symmetry only worked in Edit Mode.
    for _paint_km in ('Sculpt', 'Vertex Paint', 'Image Paint'):
        disable_specific_kmi(_paint_km, 'paint.sample_color',
                             'X', 'PRESS', True, True, False)
    disable_specific_kmi('Weight Paint', 'paint.weight_sample_group',
                         'X', 'PRESS', True, True, False)
    # Tab is HEAVYPOLY's subdivision toggle, but Blender's stock Tab (toggle
    # Edit Mode) lives in the Object Non-modal keymap, which is checked
    # before the generic 3D View keymap where ours sits. So in Object Mode
    # the first press entered Edit Mode - that is also what makes the
    # mode-dot column appear in the Outliner - and only the second press,
    # now resolved through the Mesh keymap, reached the subdivision toggle.
    # Mode switching stays available through the selection pie.
    # Matching on the operator name in the default keyconfig was not enough
    # on Azusa's machine, so this matches by key alone and covers the user
    # keyconfig too.
    disable_stock_tab()

    # V in Sculpt Mode must open HEAVYPOLY's View pie (our own binding sits
    # in the Sculpt keymap). 5.2 removed paint.brush_select and put
    # brush.asset_activate (Draw brush) on V instead; disable_stock_sculpt_v()
    # matches by key in both keyconfigs so it cannot silently miss.
    disable_specific_kmi('Sculpt', 'paint.brush_select','V','PRESS',False,False,False)
    disable_specific_kmi('Sculpt', 'brush.asset_activate','V','PRESS',False,False,False)
    disable_stock_sculpt_v()
    # V is HEAVYPOLY's view pie (3D View keymap), but in Edit Mode Blender's
    # stock Rip (mesh.rip_move) sits on plain V in the Mesh keymap, which is
    # checked first - so V ripped instead of opening the pie (and in face
    # select just errored, eating the key). Rip stays available via Alt+V
    # and the mesh menus.
    disable_specific_kmi('Mesh', 'mesh.rip_move','V','PRESS',False,False,False)
    
    disable_specific_kmi('3D View Tool: Select Box', 'view3d.select_box','LEFTMOUSE','CLICK_DRAG',False,False,False)
    disable_specific_kmi('3D View Tool: Select Box', 'view3d.select_box','LEFTMOUSE','CLICK_DRAG',True,False,False)
    disable_specific_kmi('3D View Tool: Select Box', 'view3d.select_box','LEFTMOUSE','CLICK_DRAG',False,True,False)
    disable_specific_kmi('3D View Tool: Select Box', 'view3d.select_box','LEFTMOUSE','CLICK_DRAG',True,True,False)
    
    
    deactivate_kmi("3D View Tool: Move",
                   idname="transform.translate",
                   type='LEFTMOUSE',
                   value='CLICK_DRAG',
                   shift=False,
                   ctrl=False,
                   alt=False)
    deactivate_kmi("Mesh",
                   idname="wm.call_menu",
                   type='X',
                   shift=False,
                   ctrl=False,
                   alt=False)
    # Blender 4.3+ renamed the Grease Pencil keymaps, so try both spellings.
    for _gp_km in ("Grease Pencil Edit Mode", "Grease Pencil Edit Mode Legacy"):
        deactivate_kmi(_gp_km,
                       idname="wm.call_menu",
                       type='X',
                       shift=False,
                       ctrl=False,
                       alt=False)
    deactivate_kmi("Frames",
                   idname="screen.animation_play",
                   type='SPACE',
                   shift=True,
                   ctrl=True,
                   alt=False)

        

    


def unregister():
    Keymap_Heavypoly_TransformModal_Restore()
    _remove_mac_q()
    # This used to call Keymap_Heavypoly() again, which registered a second
    # copy of every shortcut instead of removing the first.
    for km, kmi in reversed(addon_keymaps):
        try:
            km.keymap_items.remove(kmi)
        except Exception:
            pass
    addon_keymaps.clear()

if __name__ == "__main__":
    register()
