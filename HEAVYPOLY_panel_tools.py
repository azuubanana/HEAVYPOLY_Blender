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
from bpy.props import EnumProperty


# The two EEVEE viewport presets. FULL is what HP_Startup.blend ships
# (Raytracing + Fast GI for ambient occlusion, 64 viewport samples so the
# grain converges); LIGHT is the October 2026 rescue for a MacBook that
# could not keep up - 16 samples and no raytracing. Scene settings, so the
# choice is saved with the file and nothing runs in the background.
VIEWPORT_PRESETS = {
    'LIGHT': {"taa_samples": 16, "use_raytracing": False},
    'FULL': {"taa_samples": 64, "use_raytracing": True, "use_fast_gi": True},
}


class HP_OT_viewport_quality(bpy.types.Operator):
    """Switch the EEVEE viewport between the full HEAVYPOLY look and a light one for machines that struggle"""
    bl_idname = "scene.hp_viewport_quality"
    bl_label = "Viewport Quality"
    bl_options = {'REGISTER', 'UNDO'}

    mode: EnumProperty(
        name="Mode",
        items=(
            ('LIGHT', "Light",
             "Viewport samples 16, Raytracing off - for slow machines"),
            ('FULL', "Full",
             "Viewport samples 64, Raytracing and Fast GI on - the default look"),
        ),
        default='FULL',
    )

    def execute(self, context):
        eevee = context.scene.eevee
        for attr, value in VIEWPORT_PRESETS[self.mode].items():
            try:
                setattr(eevee, attr, value)
            except Exception as e:
                print("[HEAVYPOLY] could not set scene.eevee.%s: %r" % (attr, e))
        self.report({'INFO'}, "Viewport: %s (samples %d, raytracing %s)"
                    % (self.mode.title(), eevee.taa_samples,
                       "on" if eevee.use_raytracing else "off"))
        for area in context.screen.areas:
            if area.type == 'VIEW_3D':
                area.tag_redraw()
        return {'FINISHED'}


def viewport_preset(scene):
    """Which preset the scene currently matches, or None if neither."""
    eevee = scene.eevee
    for name, values in VIEWPORT_PRESETS.items():
        if all(getattr(eevee, attr, None) == value for attr, value in values.items()):
            return name
    return None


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
        column.label(text="Viewport", icon='RESTRICT_RENDER_OFF')
        current = viewport_preset(context.scene)
        row = column.row(align=True)
        row.operator("scene.hp_viewport_quality", text="Light",
                     depress=(current == 'LIGHT')).mode = 'LIGHT'
        row.operator("scene.hp_viewport_quality", text="Full",
                     depress=(current == 'FULL')).mode = 'FULL'

        layout.separator()
        column = layout.column(align=True)
        column.scale_y = 1.5
        column.label(text="Support", icon='QUESTION')
        column.operator("hp.copy_diagnostic",
                        text="Copy Diagnostic Report", icon='COPYDOWN')

        layout.separator()
        column = layout.column(align=True)
        column.scale_y = 1.5
        column.label(text="Recording / Teaching", icon='VIEW_CAMERA')
        column.operator("hp.setup_screencast",
                        text="Screencast Keys (Official Add-on)", icon='WINDOW')

        # Stopgap for as long as the official add-on's extensions.blender.org
        # listing rejects Blender 5.2 installs - see HEAVYPOLY_screencast_keys.py.
        wm = context.window_manager
        running = wm.hp_screencast_running
        column.operator("view3d.hp_screencast_keys_toggle",
                        text="Stop Built-in Overlay" if running else "Start Built-in Overlay",
                        icon='PAUSE' if running else 'REC',
                        depress=running)
        row = column.row(align=True)
        row.prop(wm, "hp_screencast_corner", text="")
        row.prop(wm, "hp_screencast_font_size", text="")

        addon = context.preferences.addons.get(__package__)
        if addon is not None:
            column.prop(addon.preferences, "save_reminder",
                        text="Save Reminder")


classes = (
    HP_OT_viewport_quality,
    HP_PT_tools,
)
register, unregister = bpy.utils.register_classes_factory(classes)


if __name__ == "__main__":
    register()
