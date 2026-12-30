"""N-panel tab for operators that have no keyboard shortcut.

Lives in the 3D View sidebar (press N) under the "HP" tab (called "HP Tools"
until Dec 2026 - shortened because sidebar tabs are vertical), as a few
small collapsible panels instead of one long one:

    Update      only while a newer HEAVYPOLY is waiting (see below)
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

import json
import os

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


# ---------------------------------------------------------------------------
# Update notice
#
# Blender downloads each remote repository's listing itself and keeps it in
# <repository folder>/.blender_ext/index.json. Reading that file tells us
# whether a newer HEAVYPOLY is waiting, without this add-on ever going
# online. Blender refreshes the listing at startup at most once a day, and
# only for repositories with "Check for Updates on Startup" on - which is
# why enable_startup_check_once() below turns that on for our repository.

PKG_ID = "heavypoly"
_update_cache = {"path": None, "mtime": None, "latest": ""}


def _version_tuple(version):
    try:
        return tuple(int(part) for part in str(version).split("."))
    except Exception:
        return None


def own_repo():
    """(repository, index) HEAVYPOLY was installed from, or (None, -1)."""
    parts = (__package__ or "").split(".")
    if len(parts) < 3 or parts[0] != "bl_ext":
        return None, -1
    try:
        repos = bpy.context.preferences.extensions.repos
    except Exception:
        return None, -1
    for index, repo in enumerate(repos):
        if repo.module == parts[1]:
            return repo, index
    return None, -1


_own_version_cache = {"mtime": None, "version": ""}


def _own_version():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "blender_manifest.toml")
    cache = _own_version_cache
    try:
        mtime = os.stat(path).st_mtime
        if cache["mtime"] == mtime:
            return cache["version"]
        version = ""
        with open(path, encoding="utf-8") as f:
            for line in f:
                if line.startswith("version"):
                    version = line.split("=", 1)[1].strip().strip('"')
                    break
        cache.update(mtime=mtime, version=version)
        return version
    except Exception:
        return ""


def _fits_this_blender(entry):
    current = tuple(bpy.app.version)
    low = _version_tuple(entry.get("blender_version_min") or "0")
    high = entry.get("blender_version_max")
    if low is not None and current < low:
        return False
    if high:
        high = _version_tuple(high)
        if high is not None and current >= high:
            return False
    return True


def _latest_listed(directory):
    """Newest HEAVYPOLY version in Blender's saved listing, "" if unknown."""
    path = os.path.join(directory, ".blender_ext", "index.json")
    try:
        mtime = os.stat(path).st_mtime
    except OSError:
        return ""
    cache = _update_cache
    if cache["path"] == path and cache["mtime"] == mtime:
        return cache["latest"]
    latest, latest_key = "", None
    try:
        with open(path, encoding="utf-8") as f:
            listing = json.load(f)
        for entry in listing.get("data", ()):
            if entry.get("id") != PKG_ID or not _fits_this_blender(entry):
                continue
            key = _version_tuple(entry.get("version", ""))
            if key is not None and (latest_key is None or key > latest_key):
                latest, latest_key = entry["version"], key
    except Exception as e:
        print("[HEAVYPOLY] could not read %s: %r" % (path, e))
    cache.update(path=path, mtime=mtime, latest=latest)
    return latest


def update_status():
    """{"installed", "latest", "repo_index"} while an update waits, else None."""
    repo, index = own_repo()
    if repo is None or not repo.use_remote_url:
        return None
    latest = _latest_listed(repo.directory)
    installed = _own_version()
    new, old = _version_tuple(latest), _version_tuple(installed)
    if new is None or old is None or new <= old:
        return None
    return {"installed": installed, "latest": latest, "repo_index": index}


def enable_startup_check_once():
    """Turn on "Check for Updates on Startup" for our repository, one time.

    Without it Blender never refreshes the listing and the notice above can
    not appear. Done once and recorded in the add-on preferences, so a user
    who switches it off again keeps it off.
    """
    try:
        prefs = _prefs(bpy.context)
        repo, _index = own_repo()
        if prefs is None or repo is None or prefs.startup_update_check_set:
            return None
        if repo.use_remote_url and not repo.use_sync_on_startup:
            repo.use_sync_on_startup = True
            print("[HEAVYPOLY] turned on Check for Updates on Startup "
                  "for the repository '%s'" % (repo.name,))
        prefs.startup_update_check_set = True
    except Exception as e:
        print("[HEAVYPOLY] could not set the startup update check: %r" % (e,))
    return None


class HP_PT_tools_update(_HPToolsPanel, bpy.types.Panel):
    bl_label = "Update Available"
    bl_order = 0
    hp_icon = 'IMPORT'

    @classmethod
    def poll(cls, context):
        return super().poll(context) and update_status() is not None

    def draw(self, context):
        status = update_status()
        if status is None:
            return
        layout = self.layout
        # alert = Blender's red, so the notice is hard to miss.
        layout.alert = True
        layout.label(text="HEAVYPOLY %s  \u2192  %s"
                     % (status["installed"], status["latest"]))
        column = self.buttons()
        props = column.operator("extensions.package_install",
                                text="Update HEAVYPOLY", icon='IMPORT')
        props.repo_index = status["repo_index"]
        props.pkg_id = PKG_ID
        props.enable_on_install = True
        note = layout.row()
        note.alert = False
        note.label(text="Then restart Blender.")


class HP_PT_tools_support(_HPToolsPanel, bpy.types.Panel):
    bl_label = "Support"
    bl_order = 10
    hp_icon = 'QUESTION'

    def draw_header_preset(self, context):
        # The installed version, small and grey at the right of the header:
        # "which version are you on?" is the first support question.
        row = self.layout.row()
        row.active = False
        row.label(text=_own_version())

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
    HP_PT_tools_update,
    HP_PT_tools_support,
    HP_PT_tools_screencast_options,
    HP_PT_tools_image,
    HP_PT_tools_color,
    HP_PT_tools_settings,
)
_register_classes, _unregister_classes = bpy.utils.register_classes_factory(classes)


def register():
    _register_classes()
    # Persistent: the first-run setup loads a new file, which drops ordinary
    # timers. A little late, so the preferences class is registered by then.
    bpy.app.timers.register(enable_startup_check_once, first_interval=3.0,
                            persistent=True)


def unregister():
    if bpy.app.timers.is_registered(enable_startup_check_once):
        bpy.app.timers.unregister(enable_startup_check_once)
    _unregister_classes()


if __name__ == "__main__":
    register()
