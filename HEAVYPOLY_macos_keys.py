"""macOS takes Ctrl+Space before Blender sees it - tell the user.

With two or more keyboard input sources (English + Japanese, say), macOS
uses Control+Space for "Select the previous input source" and
Control+Option+Space for "Select next source in Input menu". HEAVYPOLY's
Selection pie (Ctrl+Space) and Rotate 90 pie (Ctrl+Alt+Space) then never
open; the input language switches instead.

Nothing here changes a macOS setting. It only reads two preference domains
and, when the shortcut is in the way, shows:

  * a popup, once per Blender profile,
  * a warning panel in the HP Tools tab until the shortcut is switched off.

On Windows and Linux the module registers its classes and does nothing.
"""

import os
import sys
import time
import plistlib
import subprocess

import bpy
from bpy.types import Operator, Panel

IS_MAC = sys.platform == "darwin"

# Symbolic hotkey ids, from com.apple.symbolichotkeys.
HOTKEY_PREVIOUS_SOURCE = "60"   # default Control+Space
HOTKEY_NEXT_SOURCE = "61"       # default Control+Option+Space

KEYCODE_SPACE = 49
MOD_SHIFT = 0x20000
MOD_CTRL = 0x40000
MOD_OPTION = 0x80000
MOD_CMD = 0x100000
MOD_MASK = MOD_SHIFT | MOD_CTRL | MOD_OPTION | MOD_CMD

SETTINGS_URL = "x-apple.systempreferences:com.apple.Keyboard-Settings.extension"

_cache = {"time": 0.0, "status": None}
CACHE_SECONDS = 5.0


def _read_domain(domain):
    """Return a macOS preference domain as a dict, or None.

    `defaults export` asks the preferences daemon, so it sees a change the
    moment the user makes it; the plist on disk can lag behind by a while.
    """
    try:
        proc = subprocess.run(["/usr/bin/defaults", "export", domain, "-"],
                              capture_output=True, timeout=3)
        if proc.returncode == 0 and proc.stdout:
            return plistlib.loads(proc.stdout)
    except Exception as e:
        print("[HEAVYPOLY] defaults export %s failed: %r" % (domain, e))
    path = os.path.expanduser("~/Library/Preferences/%s.plist" % domain)
    try:
        with open(path, "rb") as f:
            return plistlib.load(f)
    except Exception as e:
        print("[HEAVYPOLY] could not read %s: %r" % (path, e))
    return None


def count_input_sources(hitoolbox):
    """Number of keyboard input sources the user can switch between.

    None when it cannot be told. A Japanese input method lists itself
    several times (the method plus one entry per mode), so entries sharing
    a bundle count once. Palettes such as the emoji viewer do not count.
    """
    if not isinstance(hitoolbox, dict):
        return None
    sources = hitoolbox.get("AppleEnabledInputSources")
    if not isinstance(sources, list):
        return None
    seen = set()
    for src in sources:
        if not isinstance(src, dict):
            continue
        if src.get("InputSourceKind") == "Non Keyboard Input Method":
            continue
        key = (src.get("Bundle ID")
               or src.get("KeyboardLayout Name")
               or src.get("KeyboardLayout ID"))
        if key is not None:
            seen.add(key)
    return len(seen)


def hotkey_uses(symbolic, hotkey_id, modifiers):
    """Is this symbolic hotkey switched on and bound to <modifiers>+Space?

    An entry that is missing, or has no key recorded, is on its macOS
    default - which is exactly the Space chord we are asking about.
    """
    hotkeys = symbolic.get("AppleSymbolicHotKeys") if isinstance(symbolic, dict) else None
    entry = hotkeys.get(hotkey_id) if isinstance(hotkeys, dict) else None
    if not isinstance(entry, dict):
        return True
    if not entry.get("enabled", True):
        return False
    value = entry.get("value")
    params = value.get("parameters") if isinstance(value, dict) else None
    if not isinstance(params, (list, tuple)) or len(params) < 3:
        return True
    try:
        return (int(params[1]) == KEYCODE_SPACE
                and (int(params[2]) & MOD_MASK) == modifiers)
    except (TypeError, ValueError):
        return True


def evaluate(symbolic, hitoolbox):
    """Decide what is blocked from the two preference dicts. Pure function."""
    sources = count_input_sources(hitoolbox)
    # With a single input source macOS has nothing to switch to and lets
    # the keys through. Unknown counts as "could be several".
    several = sources is None or sources >= 2
    ctrl_space = several and hotkey_uses(symbolic, HOTKEY_PREVIOUS_SOURCE, MOD_CTRL)
    ctrl_alt_space = several and hotkey_uses(symbolic, HOTKEY_NEXT_SOURCE,
                                             MOD_CTRL | MOD_OPTION)
    return {
        "input_sources": sources,
        "ctrl_space": bool(ctrl_space),
        "ctrl_alt_space": bool(ctrl_alt_space),
        "blocked": bool(ctrl_space or ctrl_alt_space),
        "readable": symbolic is not None or hitoolbox is not None,
    }


def status(force=False):
    """Current state on this machine, or None when not on macOS."""
    if not IS_MAC:
        return None
    now = time.monotonic()
    if not force and _cache["status"] is not None and now - _cache["time"] < CACHE_SECONDS:
        return _cache["status"]
    symbolic = _read_domain("com.apple.symbolichotkeys")
    hitoolbox = _read_domain("com.apple.HIToolbox")
    st = evaluate(symbolic, hitoolbox)
    if not st["readable"]:
        # Could not read anything: say nothing rather than cry wolf.
        st["blocked"] = st["ctrl_space"] = st["ctrl_alt_space"] = False
    _cache["status"] = st
    _cache["time"] = now
    return st


def report_lines():
    """Lines for HP_Check's diagnostic report."""
    st = status(force=True)
    if st is None:
        return []
    lines = ["macOS keyboard input sources: %s"
             % ("unknown" if st["input_sources"] is None else st["input_sources"])]
    if not st["readable"]:
        lines.append("macOS keyboard shortcuts: could not be read")
    elif st["blocked"]:
        if st["ctrl_space"]:
            lines.append("!! macOS takes Control+Space (Select the previous input "
                         "source) - the Selection pie cannot open")
        if st["ctrl_alt_space"]:
            lines.append("!! macOS takes Control+Option+Space (Select next source in "
                         "Input menu) - the Rotate 90 pie cannot open")
    else:
        lines.append("macOS does not take Control+Space")
    return lines


def _draw_help(layout, st):
    col = layout.column(align=True)
    if st["ctrl_space"]:
        col.label(text="macOS is using Control+Space to switch", icon='ERROR')
        col.label(text="keyboard languages, so the Selection Pie")
        col.label(text="cannot open.")
    else:
        col.label(text="macOS is using Control+Option+Space to", icon='ERROR')
        col.label(text="switch keyboard languages, so the Rotate 90")
        col.label(text="Pie cannot open.")
    col.separator()
    col.label(text="To fix it, in System Settings:")
    col.label(text="1. Keyboard > Keyboard Shortcuts...")
    col.label(text="2. Input Sources")
    col.label(text="3. Untick both \"Select ... input source\" items")
    col.label(text="4. Done")
    col.separator()
    col.label(text="Switch languages with the Globe (fn) key instead.")
    layout.operator("hp.macos_open_keyboard_settings", icon='PREFERENCES')


class HP_OT_macos_open_keyboard_settings(Operator):
    """Open the macOS Keyboard settings"""
    bl_idname = "hp.macos_open_keyboard_settings"
    bl_label = "Open Keyboard Settings"

    def execute(self, context):
        if not IS_MAC:
            self.report({'INFO'}, "Only needed on macOS")
            return {'CANCELLED'}
        try:
            subprocess.Popen(["/usr/bin/open", SETTINGS_URL])
        except Exception as e:
            self.report({'ERROR'}, "Could not open System Settings: %r" % (e,))
            return {'CANCELLED'}
        _cache["status"] = None
        return {'FINISHED'}


class HP_OT_macos_ctrl_space_help(Operator):
    """Explain why Ctrl+Space does not open the Selection Pie on this Mac"""
    bl_idname = "hp.macos_ctrl_space_help"
    bl_label = "Ctrl+Space is taken by macOS"
    bl_options = {'INTERNAL'}

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self, width=380)

    def draw(self, context):
        st = status() or {"ctrl_space": True, "ctrl_alt_space": False}
        _draw_help(self.layout, st)

    def execute(self, context):
        return {'FINISHED'}


class HP_PT_macos_keys(Panel):
    bl_label = "macOS Shortcut Conflict"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "HP Tools"
    bl_order = -1

    @classmethod
    def poll(cls, context):
        st = status()
        return bool(st and st["blocked"])

    def draw(self, context):
        _draw_help(self.layout, status())


def _marker_path():
    try:
        folder = bpy.utils.user_resource('CONFIG')
    except Exception:
        return None
    return os.path.join(folder, "HP_macos_ctrl_space_shown") if folder else None


def _popup_once():
    """Show the explanation once per Blender profile. Runs from a timer."""
    st = status(force=True)
    if not st or not st["blocked"]:
        return None
    marker = _marker_path()
    if marker and os.path.exists(marker):
        return None
    wm = bpy.context.window_manager
    if not wm.windows:
        return 1.0
    print("[HEAVYPOLY] macOS takes Ctrl+Space for input source switching "
          "(input sources: %s)" % (st["input_sources"],))
    try:
        with bpy.context.temp_override(window=wm.windows[0]):
            bpy.ops.hp.macos_ctrl_space_help('INVOKE_DEFAULT')
    except Exception as e:
        print("[HEAVYPOLY] macOS shortcut popup failed: %r" % (e,))
        return None
    if marker:
        try:
            with open(marker, "w") as f:
                f.write("shown\n")
        except Exception as e:
            print("[HEAVYPOLY] could not write %s: %r" % (marker, e))
    return None


classes = (
    HP_OT_macos_open_keyboard_settings,
    HP_OT_macos_ctrl_space_help,
    HP_PT_macos_keys,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    if IS_MAC:
        # After the first-run setup has opened its new file (that load
        # drops non-persistent timers) and after the What's New popup.
        bpy.app.timers.register(_popup_once, first_interval=8.0, persistent=True)


def unregister():
    if bpy.app.timers.is_registered(_popup_once):
        bpy.app.timers.unregister(_popup_once)
    for cls in reversed(classes):
        try:
            bpy.utils.unregister_class(cls)
        except Exception:
            pass


if __name__ == "__main__":
    register()
