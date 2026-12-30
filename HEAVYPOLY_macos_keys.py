"""macOS takes Ctrl+Space before Blender sees it - tell the user.

With two or more keyboard input sources (English + Japanese, say), macOS
uses Control+Space for "Select the previous input source" and
Control+Option+Space for "Select next source in Input menu". HEAVYPOLY's
Selection pie (Ctrl+Space) and Rotate 90 pie (Ctrl+Alt+Space) then never
open; the input language switches instead.

Nothing here changes a macOS setting. It only reads two preference domains
and, when the shortcut is in the way, shows:

  * a popup on each start until the user presses OK on it,
  * a warning panel in the HP sidebar tab until the shortcut is switched off.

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

_cache = {"time": 0.0, "status": None, "stamp": None}
# Without readable plist files there is nothing to watch; fall back to time.
CACHE_SECONDS = 30.0
WATCHED_DOMAINS = ("com.apple.symbolichotkeys", "com.apple.HIToolbox")


def _plist_path(domain):
    return os.path.expanduser("~/Library/Preferences/%s.plist" % domain)


def _settings_stamp():
    """Modification times of the two plists, or None if neither is there.

    Two os.stat calls. status() only starts `defaults` again when this
    changes, so an idle Blender spends nothing on the check.
    """
    stamp = []
    for domain in WATCHED_DOMAINS:
        try:
            stamp.append(os.stat(_plist_path(domain)).st_mtime_ns)
        except OSError:
            stamp.append(None)
    return None if all(v is None for v in stamp) else tuple(stamp)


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
    path = _plist_path(domain)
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


_language = {"value": None}


def macos_language():
    """First preferred macOS language, e.g. 'ja-JP' or 'en-US'. Read once:
    a running app keeps its language until it is restarted anyway."""
    if _language["value"] is None:
        value = ""
        try:
            proc = subprocess.run(["/usr/bin/defaults", "read", "-g", "AppleLanguages"],
                                  capture_output=True, timeout=3, text=True)
            if proc.returncode == 0:
                # Output looks like:  (\n    "ja-JP",\n    "en-US"\n)
                for token in proc.stdout.replace("(", " ").replace(")", " ").split(","):
                    token = token.strip().strip('"').strip()
                    if token:
                        value = token
                        break
        except Exception as e:
            print("[HEAVYPOLY] could not read the macOS language: %r" % (e,))
        _language["value"] = value
    return _language["value"]


def use_japanese():
    return macos_language().lower().startswith("ja")


def status(force=False):
    """Current state on this machine, or None when not on macOS."""
    if not IS_MAC:
        return None
    now = time.monotonic()
    stamp = _settings_stamp()
    if not force and _cache["status"] is not None:
        if stamp is not None:
            # While the warning is up, look again every CACHE_SECONDS too:
            # macOS can take a while to write a change to the file.
            fresh = now - _cache["time"] < CACHE_SECONDS
            if stamp == _cache["stamp"] and (fresh or not _cache["status"]["blocked"]):
                return _cache["status"]
        elif now - _cache["time"] < CACHE_SECONDS:
            return _cache["status"]
    symbolic = _read_domain("com.apple.symbolichotkeys")
    hitoolbox = _read_domain("com.apple.HIToolbox")
    st = evaluate(symbolic, hitoolbox)
    if not st["readable"]:
        # Could not read anything: say nothing rather than cry wolf.
        st["blocked"] = st["ctrl_space"] = st["ctrl_alt_space"] = False
    _cache["status"] = st
    _cache["time"] = now
    _cache["stamp"] = stamp
    return st


def report_lines():
    """Lines for HP_Check's diagnostic report."""
    st = status(force=True)
    if st is None:
        return []
    lines = ["macOS language: %s" % (macos_language() or "unknown"),
             "macOS keyboard input sources: %s"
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


def _help_lines(st, japanese):
    """(headline lines, step lines, closing line, button label)."""
    if japanese:
        # The one place HEAVYPOLY shows Japanese: these are macOS's own menu
        # names, and a student whose Mac is in Japanese sees them in
        # Japanese - the English names would not match their screen.
        if st["ctrl_space"]:
            head = ["macOS が Control+Space を入力の切り替えに",
                    "使っているため、Selection パイが開けません。"]
        else:
            head = ["macOS が Control+Option+Space を入力の切り替えに",
                    "使っているため、Rotate 90 パイが開けません。"]
        steps = ["直し方（システム設定）：",
                 "1. キーボード > キーボードショートカット…",
                 "2. 入力ソース",
                 "3. 「前の入力ソースを選択」と",
                 "    「入力メニューの次のソースを選択」のチェックを外す",
                 "4. 完了"]
        tail = "入力の切り替えは 地球儀キー（fn）や 英数／かな でできます。"
        button = "キーボード設定を開く"
    else:
        if st["ctrl_space"]:
            head = ["macOS is using Control+Space to switch",
                    "keyboard languages, so the Selection Pie",
                    "cannot open."]
        else:
            head = ["macOS is using Control+Option+Space to",
                    "switch keyboard languages, so the Rotate 90",
                    "Pie cannot open."]
        steps = ["To fix it, in System Settings:",
                 "1. Keyboard > Keyboard Shortcuts...",
                 "2. Input Sources",
                 "3. Untick both \"Select ... input source\" items",
                 "4. Done"]
        tail = "Switch languages with the Globe (fn) key instead."
        button = "Open Keyboard Settings"
    if st["ctrl_space"] and _q_opens_pie():
        # Not a macOS menu name, but it sits in the same block of text.
        tail = ("Q キーでも Selection パイを開けます。" if japanese
                else "Until then, Q opens the Selection Pie too.")
    return head, steps, tail, button


def _q_opens_pie():
    try:
        from . import HEAVYPOLY_HOTKEYS
        return bool(HEAVYPOLY_HOTKEYS._mac_q_items)
    except Exception:
        return False


def _draw_help(layout, st):
    head, steps, tail, button = _help_lines(st, use_japanese())
    col = layout.column(align=True)
    # alert = Blender's red; the only "warning colour" an add-on can use.
    warn = col.column(align=True)
    warn.alert = True
    for i, line in enumerate(head):
        warn.label(text=line, icon='ERROR' if i == 0 else 'NONE', translate=False)
    col.separator()
    for line in steps:
        col.label(text=line, translate=False)
    col.separator()
    col.label(text=tail, translate=False)
    layout.operator("hp.macos_open_keyboard_settings", text=button,
                    icon='PREFERENCES', translate=False)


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
        # OK pressed: the user has read it. Clicking the dialog away does
        # not get here, so it is offered again on the next start.
        _acknowledge()
        return {'FINISHED'}


class HP_PT_macos_keys(Panel):
    bl_label = "macOS Shortcut Conflict"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "HP"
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
    return os.path.join(folder, "HP_macos_ctrl_space_ok") if folder else None


def _acknowledged():
    marker = _marker_path()
    return bool(marker and os.path.exists(marker))


def _acknowledge():
    marker = _marker_path()
    if not marker:
        return
    try:
        os.makedirs(os.path.dirname(marker), exist_ok=True)
        with open(marker, "w") as f:
            f.write("ok\n")
    except Exception as e:
        print("[HEAVYPOLY] could not write %s: %r" % (marker, e))


def _popup_window():
    """A main window showing a 3D View, or None while one is not usable.

    While the Preferences window (a temporary screen) is open the dialog
    would come up underneath it and the next click would dismiss it unseen
    - that is how the 1.31.32 popup went missing right after an update.
    """
    wm = bpy.context.window_manager
    found = None
    for window in wm.windows:
        screen = window.screen
        if screen is None:
            continue
        if getattr(screen, "is_temporary", False):
            return None
        if found is None and any(a.type == 'VIEW_3D' for a in screen.areas):
            found = window
    return found


_popup_state = {"shown": False}
POPUP_POLL_SECONDS = 4.0


def _popup_tick():
    """Offer the explanation until the user has pressed OK on it.

    Keeps polling for the whole session: the state can change while Blender
    runs (a second input source added, the shortcut switched back on), and
    right after an install the first-run setup is still loading a new file.
    Shown at most once per session; pressing OK records it for good,
    clicking the dialog away does not, so it comes back on the next start.
    """
    if _popup_state["shown"] or _acknowledged():
        return None
    st = status()
    if not st or not st["blocked"]:
        return POPUP_POLL_SECONDS
    window = _popup_window()
    if window is None:
        return POPUP_POLL_SECONDS
    print("[HEAVYPOLY] macOS takes Ctrl+Space for input source switching "
          "(input sources: %s) - showing the explanation" % (st["input_sources"],))
    try:
        with bpy.context.temp_override(window=window):
            bpy.ops.hp.macos_ctrl_space_help('INVOKE_DEFAULT')
    except Exception as e:
        print("[HEAVYPOLY] macOS shortcut popup failed: %r" % (e,))
        return POPUP_POLL_SECONDS
    _popup_state["shown"] = True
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
        # Persistent: the first-run setup loads a new file, which drops
        # ordinary timers. Starts after the What's New popup has had its turn.
        _popup_state["shown"] = False
        bpy.app.timers.register(_popup_tick, first_interval=8.0, persistent=True)


def unregister():
    if bpy.app.timers.is_registered(_popup_tick):
        bpy.app.timers.unregister(_popup_tick)
    for cls in reversed(classes):
        try:
            bpy.utils.unregister_class(cls)
        except Exception:
            pass


if __name__ == "__main__":
    register()
