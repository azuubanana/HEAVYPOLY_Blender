"""N-panel tab for operators that have no keyboard shortcut.

Lives in the 3D View sidebar (press N) under the "HP" tab (called "HP Tools"
until Dec 2026 - shortened because sidebar tabs are vertical), as a few
small collapsible panels instead of one long one:

    Support     Copy Diagnostic Report, Screencast Keys (+ Display Options)
    Image       the clipboard-image tools
    Color       Random Island Colors
    Settings    Save Reminder

Blender remembers which ones are open, so a student can fold away what they
never use. Support is first: it is what a student is sent to when something
does not work ("copy the report", "turn on Screencast Keys and send me a
screenshot").

The buttons grey themselves out when their operator's poll fails (for example
Key Out Background needs something selected), so the panels stay visible in
every mode and tell the user why a command is unavailable rather than hiding.

The whole tab can be switched off from Preferences (enable_hp_tools_panel)
so it doesn't have to always be there while something in it is still being
tried out - see HEAVYPOLY_setup.py.
"""

import bpy

BUTTON_SCALE = 1.2  # a little roomy for pen tablets, without the 1.5 sprawl


def _prefs(context):
    addon = context.preferences.addons.get(__package__)
    return addon.preferences if addon is not None else None


class _HPToolsPanel:
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "HP"
    hp_icon = 'NONE'

    @classmethod
    def poll(cls, context):
        prefs = _prefs(context)
        if prefs is None:
            return True  # preferences not registered yet; fail open
        return prefs.enable_hp_tools_panel

    def draw_header(self, context):
        self.layout.label(text="", icon=self.hp_icon)

    def buttons(self):
        column = self.layout.column(align=True)
        column.scale_y = BUTTON_SCALE
        return column


class HP_PT_tools_support(_HPToolsPanel, bpy.types.Panel):
    bl_label = "Support"
    bl_order = 10
    hp_icon = 'QUESTION'

    def draw(self, context):
        column = self.buttons()
        column.operator("hp.copy_diagnostic",
                        text="Copy Diagnostic Report", icon='COPYDOWN')
        # The built-in key and mouse overlay (HEAVYPOLY_screencast_keys.py).
        running = context.window_manager.hp_screencast_running
        column.operator("view3d.hp_screencast_keys_toggle",
                        text="Screencast Keys",
                        icon='PAUSE' if running else 'REC',
                        depress=running)


class HP_PT_tools_screencast_options(_HPToolsPanel, bpy.types.Panel):
    bl_label = "Display Options"
    bl_parent_id = "HP_PT_tools_support"
    bl_options = {'DEFAULT_CLOSED'}
    hp_icon = 'OPTIONS'

    def draw(self, context):
        wm = context.window_manager
        column = self.layout.column(align=True)
        row = column.row(align=True)
        row.prop(wm, "hp_screencast_corner", text="")
        row.prop(wm, "hp_screencast_font_size", text="")
        column.row(align=True).prop(wm, "hp_screencast_color", expand=True)
        column.prop(wm, "hp_screencast_show_mouse")
        sub = column.row()
        sub.active = wm.hp_screencast_show_mouse
        sub.prop(wm, "hp_screencast_mouse_size")


class HP_PT_tools_image(_HPToolsPanel, bpy.types.Panel):
    bl_label = "Image"
    bl_order = 20
    hp_icon = 'IMAGE_DATA'

    def draw(self, context):
        column = self.buttons()
        column.operator("object.hp_paste_image_plane",
                        text="Paste Image as Plane", icon='IMAGE_REFERENCE')
        column.operator("object.hp_key_out_background",
                        text="Key Out Background", icon='IMAGE_ALPHA')
        column.operator("object.hp_cutout_mesh",
                        text="Cut Out to Mesh", icon='MESH_DATA')
        column.operator("object.hp_separate_islands",
                        text="Separate Islands", icon='MOD_EXPLODE')


class HP_PT_tools_color(_HPToolsPanel, bpy.types.Panel):
    bl_label = "Color"
    bl_order = 30
    hp_icon = 'COLOR'

    def draw(self, context):
        column = self.buttons()
        column.operator("object.hp_random_island_colors",
                        text="Random Island Colors", icon='GROUP_VCOL')


class HP_PT_tools_settings(_HPToolsPanel, bpy.types.Panel):
    bl_label = "Settings"
    bl_order = 40
    bl_options = {'DEFAULT_CLOSED'}
    hp_icon = 'PREFERENCES'

    def draw(self, context):
        prefs = _prefs(context)
        if prefs is None:
            self.layout.label(text="Preferences not loaded yet")
            return
        column = self.layout.column(align=True)
        column.prop(prefs, "save_reminder", text="Save Reminder")
        sub = column.row()
        sub.active = prefs.save_reminder
        sub.prop(prefs, "save_reminder_minutes")


classes = (
    HP_PT_tools_support,
    HP_PT_tools_screencast_options,
    HP_PT_tools_image,
    HP_PT_tools_color,
    HP_PT_tools_settings,
)
register, unregister = bpy.utils.register_classes_factory(classes)


if __name__ == "__main__":
    register()
