"""N-panel tab for operators that have no keyboard shortcut.

Lives in the 3D View sidebar (press N) under the "HP Tools" tab. This is the
home for commands that are useful but not worth a hotkey — right now the two
clipboard-image tools, with room for more as they arrive.

The buttons grey themselves out when their operator's poll fails (for example
Key Out Background needs something selected), so the panel stays visible in
every mode and tells the user why a command is unavailable rather than hiding.

The whole panel can be switched off from Preferences (enable_hp_tools_panel)
so it doesn't have to always be there while something in it is still being
tried out — see HEAVYPOLY_setup.py.
"""

import bpy


class HP_PT_tools(bpy.types.Panel):
    bl_label = "HEAVYPOLY Tools"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "HP Tools"

    @classmethod
    def poll(cls, context):
        addon = context.preferences.addons.get(__package__)
        if addon is None:
            return True  # preferences not registered yet; fail open
        return addon.preferences.enable_hp_tools_panel

    def draw(self, context):
        layout = self.layout

        column = layout.column(align=True)
        column.scale_y = 1.5  # roomy targets for pen tablets
        column.label(text="Image", icon='IMAGE_DATA')
        column.operator("object.hp_paste_image_plane",
                        text="Paste Image as Plane", icon='IMAGE_REFERENCE')
        column.operator("object.hp_key_out_background",
                        text="Key Out Background", icon='IMAGE_ALPHA')
        column.operator("object.hp_cutout_mesh",
                        text="Cut Out to Mesh", icon='MESH_DATA')
        column.operator("object.hp_separate_islands",
                        text="Separate Islands", icon='MOD_EXPLODE')

        layout.separator()
        column = layout.column(align=True)
        column.scale_y = 1.5
        column.label(text="Color", icon='COLOR')
        column.operator("object.hp_random_island_colors",
                        text="Random Island Colors", icon='GROUP_VCOL')

        layout.separator()
        column = layout.column(align=True)
        column.scale_y = 1.5
        column.label(text="Support", icon='QUESTION')
        column.operator("hp.copy_diagnostic",
                        text="Copy Diagnostic Report", icon='COPYDOWN')
        # Save Reminder is for everyone, so it stays visible here instead of
        # living in the optional recording section below.
        addon = context.preferences.addons.get(__package__)
        if addon is not None:
            column.prop(addon.preferences, "save_reminder",
                        text="Save Reminder")

        # Recording tools are for whoever records tutorials, not for most
        # students: hidden until switched on in the add-on preferences.
        if addon is None or not addon.preferences.enable_recording_tools:
            return

        layout.separator()
        column = layout.column(align=True)
        column.scale_y = 1.5
        column.label(text="Recording / Teaching", icon='VIEW_CAMERA')
        # The built-in overlay (HEAVYPOLY_screencast_keys.py). The button for
        # the official Screencast Keys add-on was taken out of this panel at
        # Azusa's request (Dec 2026); it is still in the add-on preferences.
        wm = context.window_manager
        running = wm.hp_screencast_running
        column.operator("view3d.hp_screencast_keys_toggle",
                        text="Stop Built-in Overlay" if running else "Start Built-in Overlay",
                        icon='PAUSE' if running else 'REC',
                        depress=running)
        row = column.row(align=True)
        row.prop(wm, "hp_screencast_corner", text="")
        row.prop(wm, "hp_screencast_font_size", text="")
        column.row(align=True).prop(wm, "hp_screencast_color", expand=True)
        column.prop(wm, "hp_screencast_show_mouse")
        sub = column.row()
        sub.active = wm.hp_screencast_show_mouse
        sub.prop(wm, "hp_screencast_mouse_size")


classes = (
    HP_PT_tools,
)
register, unregister = bpy.utils.register_classes_factory(classes)


if __name__ == "__main__":
    register()
