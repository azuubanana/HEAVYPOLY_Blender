"""Built-in Screencast Keys overlay for Blender 5.2.

Draws recently pressed keyboard keys and mouse buttons in the corner of the
3D View, for recording tutorials. Toggle it from the "HP Tools" N-panel tab
(HEAVYPOLY_panel_tools.py).

Why this exists alongside HP_OT_setup_screencast (HEAVYPOLY_setup.py):
that operator helps enable the real, official Screencast Keys extension
(GPL, extensions.blender.org) - the preferred option, and the reason
nothing here is a copy of it (see CLAUDE.md on GPL). But as of testing on
1.29.0, the official extension's *listing* on extensions.blender.org
rejects install on Blender 5.2.0/windows-x64 ("not found in the remote
repository") even though its own manifest declares no upper version bound -
an upstream indexing gap, not a bug in this add-on. Until that's fixed
upstream, this from-scratch overlay is the only working option for
students on 5.2. Keep both buttons: switch back to recommending the real
extension once it installs cleanly again.

This does NOT record video or audio - nothing here can capture the screen.
It only draws the key overlay; pair it with whatever screen recorder you
already use (OBS, QuickTime, Xbox Game Bar, ...).

Written from scratch against the 5.2 API, without ever reading the GPL
extension's source. Text is blf; the mouse picture is filled triangles
through the gpu module's UNIFORM_COLOR shader. No bgl (removed in 5.0, see
CLAUDE.md) and no line primitives: wide lines need a different shader on
Metal, and most students are on a Mac - so every stroke is built as a thin
band of triangles.

Mouse picture (Show Mouse): a line-art mouse sits in the chosen corner, in
one colour (white or black, the Color setting, shared with the text). A
button fills in for as long as it is held, a middle click fills only the
wheel, scrolling fills the wheel and shows an arrow, and held modifiers are
written next to it. The inside of the mouse is see-through, so a filled
button keeps a small gap from the lines around it - otherwise the wheel
would disappear into a fill of the same colour. Blender has no "is this
button down right now" query, so held state is tracked from PRESS/RELEASE
events - and another modal operator (box select, transform) can swallow the
RELEASE. `_note_event_gap` covers that: this operator's own timer delivers
an event every 0.1 s, so a longer silence means something else had the
events, and the held buttons are dropped.

Implementation note: a single toggle operator is used for both start and
stop. The first invocation goes modal and keeps running in the background
(PASS_THROUGH on every event, so it never intercepts a shortcut). A second
invocation - from clicking the panel button again - is a *different*
operator instance; it just flips the shared "running" flag back to False and
finishes immediately. The original modal loop notices the flag on its next
event or timer tick and tears itself down there. This is the standard way to
run a background modal operator in Blender; see HEAVYPOLY_draw_primitives.py
for the (non-background) modal + draw_handler pattern this borrows from.
"""

import time

import math

import bpy
import blf
from bpy.props import BoolProperty, EnumProperty, IntProperty


# How long an entry stays on screen after being pressed, how many are kept
# around at once, and how long before expiry it spends fading out.
ENTRY_LIFETIME = 2.5
MAX_ENTRIES = 8
FADE_TAIL = 0.6

MODIFIER_TYPES = {
    'LEFT_SHIFT', 'RIGHT_SHIFT', 'LEFT_CTRL', 'RIGHT_CTRL',
    'LEFT_ALT', 'RIGHT_ALT', 'OSKEY',
}
MOUSE_LABELS = {
    # Matches Blender's own manual/tooltip abbreviations, so students see
    # the same terms here as they do elsewhere in Blender.
    'LEFTMOUSE': "LMB",
    'RIGHTMOUSE': "RMB",
    'MIDDLEMOUSE': "MMB",
}
# Events we never want to show, either because they're not a "press" a
# student made (timers, deactivate) or because scrolling was deliberately
# left out to keep the overlay from filling up during navigation.
IGNORED_TYPES = {
    'MOUSEMOVE', 'INBETWEEN_MOUSEMOVE', 'TIMER', 'TIMER0', 'TIMER1',
    'TIMER_REPORT', 'TIMER_JOBS', 'TIMER_AUTOSAVE', 'WINDOW_DEACTIVATE',
    'TEXTINPUT', 'WHEELUPMOUSE', 'WHEELDOWNMOUSE', 'WHEELINMOUSE',
    'WHEELOUTMOUSE', 'NDOF_MOTION', 'MOUSESMARTZOOM',
    'ACTIONZONE_AREA', 'ACTIONZONE_REGION', 'ACTIONZONE_FULLSCREEN', 'NONE',
}
KEY_LABELS = {
    'SPACE': "Space", 'RET': "Enter", 'NUMPAD_ENTER': "Enter", 'ESC': "Esc",
    'TAB': "Tab", 'BACK_SPACE': "Backspace", 'DEL': "Delete",
    'LEFT_ARROW': "←", 'RIGHT_ARROW': "→",
    'UP_ARROW': "↑", 'DOWN_ARROW': "↓",
    'PERIOD': ".", 'COMMA': ",", 'SEMI_COLON': ";", 'QUOTE': "'",
    'MINUS': "-", 'EQUAL': "=", 'SLASH': "/", 'BACK_SLASH': "\\",
    'LEFT_BRACKET': "[", 'RIGHT_BRACKET': "]", 'GRAVE': "`",
    'ZERO': "0", 'ONE': "1", 'TWO': "2", 'THREE': "3", 'FOUR': "4",
    'FIVE': "5", 'SIX': "6", 'SEVEN': "7", 'EIGHT': "8", 'NINE': "9",
}

# Module-level so a fresh operator invocation (the "stop" click) can signal
# the already-running instance without holding a reference to it.
_state = {
    "handle": None, "timer": None, "history": [],
    # Mouse picture: buttons currently down, when each was last pressed,
    # the last wheel tick (direction, time), held modifiers, and when the
    # modal loop last saw any event at all.
    "held": set(), "pressed_at": {}, "wheel": None, "mods": (),
    "last_event": 0.0,
}

# A click shorter than this still lights its button this long, so a quick
# tap is visible in a 30 fps recording.
MIN_LIT = 0.2
WHEEL_LIT = 0.3
# Longer than this without a single event (our timer ticks every 0.1 s)
# means another modal operator had the events - see the module docstring.
EVENT_GAP = 0.25
WHEEL_DIRECTIONS = {'WHEELUPMOUSE': 1, 'WHEELDOWNMOUSE': -1}

COLORS = {'WHITE': (1.0, 1.0, 1.0), 'BLACK': (0.0, 0.0, 0.0)}


def _key_label(event_type):
    if event_type in KEY_LABELS:
        return KEY_LABELS[event_type]
    if event_type.startswith("NUMPAD_"):
        return "Numpad " + event_type[len("NUMPAD_"):].replace('_', ' ').title()
    return event_type.replace('_', ' ').title()


def _chord_label(event):
    base = MOUSE_LABELS.get(event.type) or _key_label(event.type)

    mods = []
    if event.ctrl:
        mods.append("Ctrl")
    if event.alt:
        mods.append("Alt")
    if event.shift:
        mods.append("Shift")
    if event.oskey:
        mods.append("Cmd")
    if mods:
        return " + ".join(mods) + " + " + base
    return base


def _reset_mouse_state():
    _state["held"] = set()
    _state["pressed_at"] = {}
    _state["wheel"] = None
    _state["mods"] = ()
    _state["last_event"] = 0.0


def _note_event_gap(event, now):
    """Drop held buttons after a silence: their RELEASE went to another
    modal operator. A PRESS arriving right now is real, so it is kept."""
    last = _state["last_event"]
    _state["last_event"] = now
    if last and now - last > EVENT_GAP and _state["held"]:
        _state["held"].clear()


def _track_mouse(event, now):
    """Update the mouse picture's state from one event."""
    _note_event_gap(event, now)

    mods = []
    if event.ctrl:
        mods.append("Ctrl")
    if event.alt:
        mods.append("Alt")
    if event.shift:
        mods.append("Shift")
    if event.oskey:
        mods.append("Cmd")
    _state["mods"] = tuple(mods)

    if event.type in MOUSE_LABELS:
        if event.value == 'PRESS':
            _state["held"].add(event.type)
            _state["pressed_at"][event.type] = now
        elif event.value == 'RELEASE':
            _state["held"].discard(event.type)
    elif event.type in WHEEL_DIRECTIONS:
        _state["wheel"] = (WHEEL_DIRECTIONS[event.type], now)


def _button_lit(button, now):
    if button in _state["held"]:
        return True
    return now - _state["pressed_at"].get(button, 0.0) < MIN_LIT


def _record(event, show_mouse=False):
    if event.value != 'PRESS' or event.is_repeat:
        return
    if event.type in IGNORED_TYPES or event.type in MODIFIER_TYPES:
        return
    # With the mouse picture on, a click is shown there instead of adding
    # an "LMB" line for every single click.
    if show_mouse and event.type in MOUSE_LABELS:
        return

    label = _chord_label(event)
    history = _state["history"]
    now = time.time()
    # The same physical press can arrive twice in edge cases (e.g. a
    # keymap item consuming then re-emitting it); collapse those.
    if history and history[-1]["label"] == label and now - history[-1]["time"] < 0.15:
        return
    history.append({"label": label, "time": now})
    del history[:-MAX_ENTRIES]


def _prune():
    now = time.time()
    history = _state["history"]
    history[:] = [entry for entry in history if now - entry["time"] < ENTRY_LIFETIME]


# --- mouse picture geometry (pure Python, no bpy - testable headless) ----
# Everything below returns a flat list of points, three per triangle.

def _arc(cx, cy, radius, start, end, segments=16):
    return [(cx + radius * math.cos(start + (end - start) * i / segments),
             cy + radius * math.sin(start + (end - start) * i / segments))
            for i in range(segments + 1)]


def _capsule(cx, low_y, high_y, radius):
    """Closed outline of a pill standing upright: half circles centred on
    (cx, high_y) and (cx, low_y). Convex, counter-clockwise."""
    return (_arc(cx, high_y, radius, 0.0, math.pi)
            + _arc(cx, low_y, radius, math.pi, 2.0 * math.pi))


def _quad(a, b, c, d):
    return [a, b, c, a, c, d]


def _ring(outer, inner):
    """The band between two outlines with the same number of points."""
    tris = []
    count = len(outer)
    for i in range(count):
        k = (i + 1) % count
        tris += _quad(outer[i], outer[k], inner[k], inner[i])
    return tris


def _fan(points):
    """Fill a convex outline."""
    tris = []
    for i in range(1, len(points) - 1):
        tris += [points[0], points[i], points[i + 1]]
    return tris


def _band(points, thickness):
    """A stroke of the given thickness along an open, gently curved path."""
    half = thickness / 2.0
    sides = []
    last = len(points) - 1
    for i, (px, py) in enumerate(points):
        ax, ay = points[max(i - 1, 0)]
        bx, by = points[min(i + 1, last)]
        dx, dy = bx - ax, by - ay
        length = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / length * half, dx / length * half
        sides.append(((px + nx, py + ny), (px - nx, py - ny)))
    tris = []
    for (a_up, a_down), (b_up, b_down) in zip(sides, sides[1:]):
        tris += _quad(a_down, b_down, b_up, a_up)
    return tris


def _rect(x0, y0, x1, y1):
    return _quad((x0, y0), (x1, y0), (x1, y1), (x0, y1))


def _mouse_tris(x, y, height, lit_left, lit_right, lit_middle, wheel_dir):
    """The whole mouse as triangles in one colour. (x, y) is the bottom
    left corner; the width follows from the height and is returned too."""
    width = height * 0.62
    radius = width / 2.0
    stroke = max(2.0, height * 0.042)
    gap = stroke * 0.55         # between a filled button and the lines
    cx = x + radius
    top = y + height

    # Body outline.
    tris = _ring(_capsule(cx, y + radius, top - radius, radius),
                 _capsule(cx, y + radius, top - radius, radius - stroke))

    # Line under the buttons, sagging a little in the middle.
    edge_y = y + height * 0.54
    sag = height * 0.045

    def divider(px):
        u = (px - cx) / radius
        return edge_y - sag * (1.0 - u * u)

    steps = 16
    reach = radius - stroke / 2.0
    tris += _band([(cx - reach + 2.0 * reach * i / steps,
                    divider(cx - reach + 2.0 * reach * i / steps))
                   for i in range(steps + 1)], stroke)

    # Wheel: a small pill on the line between the buttons.
    wheel_half_w = stroke * 1.5
    wheel_half_h = height * 0.095
    wheel_y = y + height * 0.72
    cap = wheel_half_h - wheel_half_w   # centre-to-cap-centre distance
    wheel_outer = _capsule(cx, wheel_y - cap, wheel_y + cap, wheel_half_w)
    if lit_middle or wheel_dir:
        tris += _fan(wheel_outer)
    else:
        tris += _ring(wheel_outer, _capsule(cx, wheel_y - cap, wheel_y + cap,
                                            wheel_half_w - stroke))

    # Line between the buttons, above and below the wheel.
    tris += _rect(cx - stroke / 2.0, wheel_y + wheel_half_h - stroke / 2.0,
                  cx + stroke / 2.0, top - stroke / 2.0)
    tris += _rect(cx - stroke / 2.0, divider(cx),
                  cx + stroke / 2.0, wheel_y - wheel_half_h + stroke / 2.0)

    # A held button: filled in horizontal slices, because the shape that is
    # left between outline, divider, centre line and wheel is not convex.
    if lit_left or lit_right:
        outline_radius = radius - stroke - gap
        wheel_radius = wheel_half_w + gap

        def span(py):
            """(inner, outer) distance from the centre line at height py,
            or None where there is nothing to fill."""
            rise = py - (top - radius)
            if rise >= outline_radius:
                return None
            outer = (math.sqrt(outline_radius ** 2 - rise ** 2)
                     if rise > 0.0 else outline_radius)
            t = (py - stroke / 2.0 - gap - edge_y + sag) / sag
            if t <= 0.0:
                return None
            if t < 1.0:
                outer = min(outer, radius * math.sqrt(t))
            inner = stroke / 2.0 + gap
            off = abs(py - wheel_y) - cap
            if off <= 0.0:
                inner = max(inner, wheel_radius)
            elif off < wheel_radius:
                inner = max(inner, math.sqrt(wheel_radius ** 2 - off ** 2))
            return (inner, outer) if outer > inner else None

        slices = 40
        low = divider(cx) + stroke / 2.0 + gap
        high = top - stroke - gap
        rows = [(low + (high - low) * i / slices,
                 span(low + (high - low) * i / slices))
                for i in range(slices + 1)]
        for (y0, s0), (y1, s1) in zip(rows, rows[1:]):
            if s0 is None or s1 is None:
                continue
            for lit, side in ((lit_left, -1.0), (lit_right, 1.0)):
                if lit:
                    tris += _quad((cx + side * s0[0], y0), (cx + side * s0[1], y0),
                                  (cx + side * s1[1], y1), (cx + side * s1[0], y1))

    # Scroll direction: a small arrow in the body below the buttons.
    if wheel_dir:
        size = width * 0.17
        mid_y = y + height * 0.27
        tris += [(cx, mid_y + size * wheel_dir),
                 (cx - size, mid_y - size * wheel_dir),
                 (cx + size, mid_y - size * wheel_dir)]
    return tris, width


def _draw_tris(tris, color):
    import gpu
    from gpu_extras.batch import batch_for_shader

    shader = gpu.shader.from_builtin('UNIFORM_COLOR')
    batch = batch_for_shader(shader, 'TRIS', {"pos": tris})
    gpu.state.blend_set('ALPHA')
    shader.bind()
    shader.uniform_float("color", color)
    batch.draw(shader)
    gpu.state.blend_set('NONE')


def _draw_text(font_id, text, x, y, color, alpha):
    # Drop shadow in the opposite tone, so the text stays legible over
    # any viewport content.
    shade = 0.0 if color[0] > 0.5 else 1.0
    blf.color(font_id, shade, shade, shade, alpha * (0.8 if shade == 0.0 else 0.5))
    blf.position(font_id, x + 1, y - 1, 0)
    blf.draw(font_id, text)

    blf.color(font_id, color[0], color[1], color[2], alpha)
    blf.position(font_id, x, y, 0)
    blf.draw(font_id, text)


def _draw_callback():
    context = bpy.context
    region = context.region
    if region is None:
        return

    _prune()
    history = _state["history"]
    wm = context.window_manager
    show_mouse = wm.hp_screencast_show_mouse
    if not history and not show_mouse:
        return

    corner = wm.hp_screencast_corner
    top_half = corner.startswith('TOP')
    right_half = corner.endswith('RIGHT')

    color = COLORS[wm.hp_screencast_color]
    font_size = wm.hp_screencast_font_size
    margin = 24
    line_height = int(font_size * 1.45)  # keeps entries from overlapping at any size
    font_id = 0
    blf.size(font_id, font_size)

    now = time.time()

    # The mouse sits in the corner itself; the text column moves over to
    # make room, and its first line is kept for the held modifiers.
    text_inset = margin
    first_line = 0
    if show_mouse:
        mouse_height = float(wm.hp_screencast_mouse_size)
        wheel = _state["wheel"]
        wheel_dir = wheel[0] if wheel and now - wheel[1] < WHEEL_LIT else 0
        mouse_y = region.height - margin - mouse_height if top_half else margin
        # The width is only known once the shapes are built, and the right
        # hand corners need it for x - so build at 0 and shift.
        tris, mouse_width = _mouse_tris(
            0.0, mouse_y, mouse_height,
            _button_lit('LEFTMOUSE', now), _button_lit('RIGHTMOUSE', now),
            _button_lit('MIDDLEMOUSE', now), wheel_dir)
        mouse_x = region.width - margin - mouse_width if right_half else margin
        tris = [(px + mouse_x, py) for px, py in tris]
        try:
            _draw_tris(tris, color + (1.0,))
        except Exception as error:  # never let a draw error spam every redraw
            if not _state.get("draw_error"):
                _state["draw_error"] = True
                print("[HEAVYPOLY] screencast mouse picture failed:", error)
        text_inset = margin + mouse_width + font_size * 0.6
        first_line = 1

    def line_y(index):
        if top_half:
            return region.height - margin - line_height - index * line_height
        return margin + index * line_height

    def line_x(text):
        if right_half:
            width, _height = blf.dimensions(font_id, text)
            return region.width - text_inset - width
        return text_inset

    if show_mouse and _state["mods"]:
        text = " + ".join(_state["mods"])
        _draw_text(font_id, text, line_x(text), line_y(0), color, 1.0)

    entries = list(reversed(history))  # newest first, closest to the corner
    for index, entry in enumerate(entries):
        remaining = ENTRY_LIFETIME - (now - entry["time"])
        alpha = 1.0 if remaining > FADE_TAIL else max(0.0, remaining / FADE_TAIL)
        text = entry["label"]
        _draw_text(font_id, text, line_x(text), line_y(index + first_line),
                   color, alpha)


class HP_OT_screencast_keys_toggle(bpy.types.Operator):
    """Show recently pressed keys and mouse buttons in the 3D View, for recording tutorials"""
    bl_idname = "view3d.hp_screencast_keys_toggle"
    bl_label = "Toggle Screencast Keys"

    def invoke(self, context, event):
        wm = context.window_manager
        if wm.hp_screencast_running:
            # A modal loop is already running; tell it to stop on its next
            # tick instead of reaching into it directly.
            wm.hp_screencast_running = False
            return {'FINISHED'}

        wm.hp_screencast_running = True
        _state["history"] = []
        _reset_mouse_state()
        _state["draw_error"] = False
        _state["handle"] = bpy.types.SpaceView3D.draw_handler_add(
            _draw_callback, (), 'WINDOW', 'POST_PIXEL')
        _state["timer"] = wm.event_timer_add(0.1, window=context.window)
        wm.modal_handler_add(self)
        return {'RUNNING_MODAL'}

    def modal(self, context, event):
        if not context.window_manager.hp_screencast_running:
            self._stop(context)
            return {'CANCELLED'}

        _track_mouse(event, time.time())
        _record(event, context.window_manager.hp_screencast_show_mouse)
        if context.area:
            context.area.tag_redraw()
        return {'PASS_THROUGH'}

    def _stop(self, context):
        wm = context.window_manager
        if _state["handle"] is not None:
            bpy.types.SpaceView3D.draw_handler_remove(_state["handle"], 'WINDOW')
            _state["handle"] = None
        if _state["timer"] is not None:
            try:
                wm.event_timer_remove(_state["timer"])
            except Exception:
                pass
            _state["timer"] = None
        _state["history"] = []
        _reset_mouse_state()
        if context.screen:
            for area in context.screen.areas:
                if area.type == 'VIEW_3D':
                    area.tag_redraw()


def _force_stop():
    """Remove the draw handler even if the modal loop never gets a last
    tick to clean up after itself - e.g. the add-on is disabled mid-recording."""
    if _state["handle"] is not None:
        try:
            bpy.types.SpaceView3D.draw_handler_remove(_state["handle"], 'WINDOW')
        except Exception:
            pass
        _state["handle"] = None
    _state["timer"] = None
    _state["history"] = []
    _reset_mouse_state()


classes = (
    HP_OT_screencast_keys_toggle,
)
_register_classes, _unregister_classes = bpy.utils.register_classes_factory(classes)


def register():
    _register_classes()
    bpy.types.WindowManager.hp_screencast_running = BoolProperty(default=False)
    bpy.types.WindowManager.hp_screencast_corner = EnumProperty(
        name="Corner",
        description="Where the key overlay is drawn in the 3D View",
        items=(
            ('BOTTOM_LEFT', "Bottom Left", ""),
            ('BOTTOM_RIGHT', "Bottom Right", ""),
            ('TOP_LEFT', "Top Left", ""),
            ('TOP_RIGHT', "Top Right", ""),
        ),
        default='BOTTOM_LEFT',
    )
    bpy.types.WindowManager.hp_screencast_font_size = IntProperty(
        name="Text Size",
        description="Size of the key overlay text in the 3D View",
        default=18, min=10, max=48,
    )
    bpy.types.WindowManager.hp_screencast_show_mouse = BoolProperty(
        name="Show Mouse",
        description="Draw a mouse whose buttons light up while they are "
                    "held, with the held modifier keys next to it",
        default=True,
    )
    bpy.types.WindowManager.hp_screencast_color = EnumProperty(
        name="Color",
        description="One color for the whole overlay: text, mouse lines "
                    "and the buttons that fill in while held",
        items=(
            ('WHITE', "White", "For dark viewports"),
            ('BLACK', "Black", "For bright viewports"),
        ),
        default='WHITE',
    )
    bpy.types.WindowManager.hp_screencast_mouse_size = IntProperty(
        name="Mouse Size",
        description="Height of the mouse picture in pixels, independent "
                    "of the text size",
        default=120, min=40, max=400, subtype='PIXEL',
    )


def unregister():
    _force_stop()
    _unregister_classes()
    del bpy.types.WindowManager.hp_screencast_mouse_size
    del bpy.types.WindowManager.hp_screencast_color
    del bpy.types.WindowManager.hp_screencast_show_mouse
    del bpy.types.WindowManager.hp_screencast_font_size
    del bpy.types.WindowManager.hp_screencast_corner
    del bpy.types.WindowManager.hp_screencast_running


if __name__ == "__main__":
    register()
