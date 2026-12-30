# CLAUDE.md — working notes for this repository

Context for anyone (human or AI) picking this up. Read this before changing code.

---

## What this repository is

A fork of [HEAVYPOLY](https://github.com/HEAVYPOLY/HEAVYPOLY_Blender) by Vaughan
Ling, updated for **Blender 5.2** and repackaged as an extension.

The lineage is:

```
HEAVYPOLY/HEAVYPOLY_Blender     original, MIT, last targeted ~3.6-4.0
  └─ Renart84/HEAVYPOLY_Blender  community fork for 4.1-4.5
       └─ this fork              5.2, restructured as an extension
```

**Licence is MIT.** Keep `LICENSE.md` and the `Copyright (c) 2022 Vaughan Ling`
line intact. Do not paste in code from GPL add-ons — that would force the whole
fork to GPL. Algorithms and ideas are fine; copied source is not.

**Who uses it.** Azusa Tojo teaches a Japanese-language Blender course; the
students are the primary audience. Most of them are beginners and many are on
macOS. Anything that adds a manual step, a hidden folder, or an OS-specific
instruction costs real support time.

---

## Structure

The add-on files sit at the repository root (that is what an extension zip
wants — `blender_manifest.toml` must be at the archive root).

```
blender_manifest.toml    extension manifest; version lives here
__init__.py              imports every module and registers them in order
HEAVYPOLY_*.py           the add-on itself
HP_Nodes.blend           geometry node groups used by the Specials pie
HP_Startup.blend         shipped startup file (5.2, contains "HP Modeling")
HP_Check.py              standalone diagnostic, not imported by the add-on
build_release.py         release tool — NOT part of the add-on
docs/                    GitHub Pages: the extension repository
  index.json             what Blender reads
  heavypoly-<ver>.zip    the built add-on
```

`docs/` and `build_release.py` are excluded from the zip by `build_release.py`.

---

## Releasing

From the repository root:

```
python build_release.py 1.20.0
git add -A && git commit -m "Release 1.20.0" && git push
```

That bumps the manifest, builds `docs/heavypoly-<ver>.zip`, hashes it,
regenerates `docs/index.json`, and deletes the previous zip. **Never hand-edit
`docs/index.json`** — the hash has to match the archive or installs fail.

A correct build reports **35 files, 0.6 MB** (was 34 before
`HEAVYPOLY_macos_keys.py` in 1.31.34, 33 before
`HEAVYPOLY_screencast_keys.py`, 32 before `HEAVYPOLY_panel_tools.py` in
1.20.0). If the count or size jumps, something that should be excluded got
swept in.

Students install by adding this repository URL once:

```
https://azuubanana.github.io/HEAVYPOLY_Blender/index.json
```

Blender then handles updates. On first enable the add-on applies itself
automatically (keymap, preferences, startup file) and opens a new file.

### Beta channel

`python build_release.py 1.20.0 --beta` writes to `docs/beta/` instead —
`https://azuubanana.github.io/HEAVYPOLY_Blender/beta/index.json`. It never
touches `blender_manifest.toml`, `README.md` or `docs/index.json` on disk
(only the copy of the manifest packed inside the beta zip gets the version
bump), so pushing a beta build can't affect students on the real repository.
That means a beta push doesn't need the same caution an official release
does.

```
python build_release.py 1.20.1 --beta
git add docs/beta && git commit -m "Beta 1.20.1" && git push
```

Add the beta URL once in Preferences > Get Extensions > Repositories and
Blender's normal "Check for Updates" picks up new beta builds — no manual
zip handling. Bump the version on every beta rebuild, even a small fix, or
Blender won't see it as an update (it compares version strings, not
content). Whichever version was last approved on the beta channel is the
one to build again without `--beta` to promote it to the real release.

Workflow in practice (Azusa's preference, August 2026): she lives on the
beta channel going forward, testing every iteration from there. Claude
builds and pushes beta freely, bumping the version each time — that part
never needs to wait for a go-ahead, since it can't reach students. Only the
final official push (no `--beta`) needs her explicit "this is legit, ship
it", since that's the one students actually receive. Source code for a
feature under beta testing stays on its own branch and is only merged into
`master` at that final promotion — so `master`'s tracked source doesn't
carry half-finished work while it's still being tried out.

**Betas are not necessarily built from master.** 1.31.7–1.31.11 were built
from the feature branches under test — a local `beta/<ver>-integration`
branch merging every unmerged branch — with only `docs/beta` committed
onto master. So before building a beta, diff the current beta zip against
master to find its real source, and build from an integration of *all*
branches under test, or the new beta silently drops a feature Azusa is
still trying (1.31.2–1.31.5 lost the Shift+X fix that way). Before
promoting, merge every source branch into a release branch and compare
each file of the approved beta zip with the merged tree, CRLF-normalised:
only the version in `blender_manifest.toml` may differ. Release 1.31.11
(2026-10-21) merged `claude/xenodochial-satoshi-f55452` and
`claude/shift-x-mirror-pie-77e5e6` that way, so master is the single
source again until the next feature branch. Release 1.31.17 (2026-10-30)
promoted the whole 1.31.12–1.31.17 beta line the same way from
`claude/heavypoly-config-diagnosis-a81be8` (which had been fast-forwarded
onto `claude/dead-ops-gp-depth-startup-lite`), so master is again the
single source.
Betas 1.31.18–1.31.19 were built from `claude/ctrl-b-boolean-pie-fix-1b28a6`
and 1.31.20–1.31.21 from that branch plus `claude/object-mode-drag-box-select`
(Object Mode drag = box select on Mac; 1.31.21 also drops the duplicate
`object.origin_set_to_bottom`). Release 1.31.21 (2026-11-27, Azusa confirmed
beta 1.31.21 on her Mac) promoted both via `release/1.31.21` - built on her
Mac, zip compared file by file against the approved beta - so master is the
single source again.
Beta 1.31.22 (2026-11-27) carried a viewport-rotate-inertia prototype
(`HEAVYPOLY_view_inertia.py`, off by default) from a branch Azusa then
asked to delete: it showed no visible effect for her, and raising
Preferences > Navigation > Orbit Sensitivity to 1 degree (her own setting,
deliberately not a HEAVYPOLY default) fixed the pen orbit feel instead.
Beta 1.31.23 is master rebuilt, so the beta channel is master again.
Betas 1.31.24-1.31.25 (2026-11-28) are built from
`claude/startup-64-samples` (startup viewport samples 16 -> 64; 1.31.24 also
had HP Tools Light/Full viewport buttons, dropped again in 1.31.25 at
Azusa's request). That branch, now the startup file only, is the source to
integrate for the next beta and to merge at promotion.
Beta 1.31.26 (2026-11-29) = master + `claude/startup-64-samples` +
`claude/object-mode-s-smart-scale` (S in Object Mode = smart scale again on
Mac, see the keymap table).

Beta 1.31.26 = `claude/startup-64-samples` + `claude/object-mode-s-smart-scale`
(checked by diffing the zip). Beta 1.31.27 (2026-12-18) adds
`claude/save-alert-duplication-559e88`: the Save Reminder no longer stacks a
new popup every interval while the previous one is still open (Azusa came
back from a meal to ~10 of them) - `_save_state["open"]` is set in `invoke`,
cleared in `execute`/`cancel`/save/load, and the interval restarts when the
popup is answered. Built from local `beta/1.31.27-integration`; all three
branches are the source to integrate for the next beta and at promotion.
Unverified in the GUI: that Esc on the dialog reaches `cancel()`.
Release 1.31.27 (2026-12-24) promoted all three via `release/1.31.27` -
zip compared file by file against beta 1.31.27, only the README download
link differed - so master is the single source again.
Beta 1.31.28 (2026-12-27) = master + `claude/screencastkeys-mouse-feature-d03c2a`
(built-in screencast overlay draws a mouse picture, see *Tutorial-recording
mode* under Open work). That branch is the source to integrate for the next
beta and to merge at promotion. Beta 1.31.29 (2026-12-28), same branch:
adds the Mouse Size slider. Beta 1.31.30 (2026-12-28), same branch: line-art
one-colour mouse, official Screencast Keys button out of HP Tools. Beta
1.31.31 (2026-12-29), same branch: Recording / Teaching section hidden unless
`Show Recording Tools` is on in the preferences.
Betas 1.31.28-1.31.31 were built from `claude/screencastkeys-mouse-feature-d03c2a`
(checked by diffing the 1.31.31 zip: `panel_tools`, `screencast_keys`,
`setup` match that branch). Beta 1.31.32 (2026-12-30, built on Azusa's
Windows machine) = that branch + `claude/macos-ctrl-space-alert`, via local
`beta/1.31.32-integration`. The new branch adds `HEAVYPOLY_macos_keys.py`,
so a correct build is now **35 files** (still 0.6 MB). It reads
`com.apple.symbolichotkeys` (ids 60/61) and `com.apple.HIToolbox` through
`/usr/bin/defaults export`, and while macOS holds Ctrl+Space it shows a
one-time popup (marker file `HP_macos_ctrl_space_shown` in the config
folder), an HP Tools panel "macOS Shortcut Conflict", and a `[macOS]`
section in the diagnostic report. The decision logic passed 8 synthetic
cases headless on Windows; **nothing of it has run on a Mac yet** - the
plist shape, the input-source count and the settings URL are from memory,
not from a real machine. Azusa then installed 1.31.32 from the beta
channel on her Mac and reported it working ("成功！！！", 2026-12-30); which
of the four checks (popup, panel, settings button, panel clearing after the
untick) she saw was not spelled out. Correction the same day: she saw the
HP Tools warning but never the popup. 1.31.32 fired it once, 8 s after
register, and wrote its marker whether or not anyone saw it - so a start
with the shortcut off, or an update with Preferences open, lost it for
good. Beta 1.31.33: the timer polls all session, holds back while a
temporary window (Preferences) is open, and the marker
(`HP_macos_ctrl_space_ok`) is written only when OK is pressed. Forced on
Windows (`IS_MAC`/`status` patched) the dialog opens; from a timer it
appears at the last mouse position, bottom-left if the mouse never entered
the window. Azusa confirmed the 1.31.33 popup on her Mac (2026-12-30). Beta 1.31.34: the help
text follows the macOS language (`defaults read -g AppleLanguages`) -
Japanese menu names on a Mac set to Japanese, English otherwise. This is
the one agreed exception to *No Japanese in the UI* (Azusa, 2026-12-30):
the names are macOS's own, and a student's Mac shows them in Japanese. The
Japanese menu names are from memory, not checked against a Japanese Mac.
Azusa also asked whether the check slows Blender: 1.31.32-33 started two
`defaults` processes every few seconds on a Mac; 1.31.34 re-reads only when
the two plist files' mtimes change (1000 polls = 2 reads in a test), plus
every 30 s while the warning is showing. Nothing runs on Windows or Linux. Azusa
confirmed on a brand-new macOS user account set to Japanese (2026-12-30)
that the HP Tools warning shows in Japanese with 1.31.34; whether the
Japanese menu names match System Settings word for word was open until she
checked them the same day (「あってた！」).
Release 1.31.34 (2026-12-30, Azusa: 「公式リリースする」) promoted both
branches via `release/1.31.34`, built on her Windows machine: the merged
tree matched the approved beta 1.31.34 zip file by file, only the manifest
version differed, and the release zip differs from the beta zip only in the
README download link. Master is the single source again. No What's New
entry was added for it (that would have changed the approved files).
Beta 1.31.35 (2026-12-30) = master + `claude/hp-tools-minimal`: HP Tools is
five small panels (Support / Display Options / Image / Color / Settings)
instead of one, each with its header icon via `draw_header` - Azusa liked
the little icons and asked for a more minimal look. Screencast Keys is one
toggle in Support, always visible: a student's screenshot with the keys on
it is what settled the macOS Ctrl+Space case, so it should be easy to point
at. `enable_recording_tools` and `hp.setup_screencast` (the helper for the
official GPL add-on) are removed at her request. Checked on Windows 5.2.6:
panel screenshot, HP_Check 0 missing, pie still opens. Not yet seen on a
Mac. Beta 1.31.36, same branch: the sidebar tab is `HP` instead of
`HP Tools` (Azusa: 「タブ名だけ」), with README, What's New and the
preference label following; older What's New entries still say HP Tools.
She declined a README tip about mapping Caps Lock to Control for now. Azusa
reported 1.31.36 working on her Mac ("Worked!", 2026-12-30) - not promoted
yet, and her Mac runs Karabiner (see *Running Blender on Azusa's Mac*).
Beta 1.31.37 (2026-12-30) = `claude/mac-q-selection-pie`, which is stacked
on `claude/hp-tools-minimal` (so merging it at promotion brings both): on a
Mac only, plain Q in the `3D View` keymap opens the Selection pie, next to
Ctrl+Space (`apply_mac_q()` in `HEAVYPOLY_HOTKEYS.py`, tracked apart from
`addon_keymaps`). Azusa's idea: Control is hard to reach on a Mac, macOS
can take Ctrl+Space, and "does Q open it?" tells a macOS problem from a
HEAVYPOLY one. Mac only because non-beginners may use Quick Favorites, the
one stock user of plain Q (Window keymap, checked after 3D View, so nothing
is disabled; no mode keymap binds plain Q in the 5.2.6 preset). Preference
`mac_q_select_pie` ("Q Opens Selection Pie (macOS)", default on, drawn only
on a Mac) removes it live. The macOS warning text mentions Q while the
binding exists. Checked on Windows 5.2.6 with `IS_MAC` forced: Q opens the
pie in Edit Mode, the preference removes and restores the item, a second
`register()` leaves one copy; unforced, Q is still Quick Favorites.
Azusa on her Mac with 1.31.37 (2026-12-30): Q opens the pie, unticking the
preference brings Quick Favorites back, and typing Q in text fields works
(「うまくいった！！」). Which macOS user (Karabiner or the stock one) was not
said; plain Q is not remapped by her Karabiner either way. Not promoted
yet. This is the first piece of the on-hold macOS
keymap adaptation, started with Azusa, not solo.
Beta 1.31.38 (2026-12-30) = `claude/hp-update-notice`, stacked on
`claude/mac-q-selection-pie` (merging it at promotion brings all three):
the HP tab shows an "Update Available" panel (old -> new version, an
`Update HEAVYPOLY` button that is Blender's own `extensions.package_install`,
"Then restart Blender.") while a newer HEAVYPOLY is listed. Azusa asked how
students could notice an update. The add-on never goes online: it reads the
listing Blender saves at `<repo directory>/.blender_ext/index.json`
(`update_status()` in `HEAVYPOLY_panel_tools.py`, cached by mtime). Blender
refreshes that listing at startup at most once every 24 h, and only for
repositories with `use_sync_on_startup` (RNA default False in 5.2.6) and
with online access allowed - so `enable_startup_check_once()` switches it on
for our repository one time (flag `startup_update_check_set` in the add-on
preferences; a user who turns it off again keeps it off). Tested on Windows
5.2.6 with a local `file://` repository (installed 1.31.38, repository
offering a test-only 1.31.39): Azusa happened to see the test window twice,
saw the panel and pressed Update both times - the install went from 1.31.38
to 1.31.39 on disk each time. The one-time switch passed headless. No
screenshot of the panel was kept, and nothing of it has run on a Mac. The
notice cannot announce 1.31.38 itself: it first shows for the build after.
Beta 1.31.39 (2026-12-30): the same source rebuilt, only so that a 1.31.38
install has something to announce on the real beta repository.
Azusa saw the notice on the real beta repository with 1.31.38 -> 1.31.39
(「でた～！」, 2026-12-30). Beta 1.31.40, same branch: the update notice
(version line and button) and the head lines of the macOS shortcut warning
use `layout.alert` - Blender's red, the only warning colour an add-on has -
and the Support panel header shows the installed version in grey
(`draw_header_preset`), both at her request. The update notice was
screenshotted on Windows 5.2.6; the red macOS warning has not been seen.
Azusa then checked 1.31.40 on her Mac (2026-12-30): the macOS warning is
red (「赤くなってた！」). Betas 1.31.35-1.31.40 are all confirmed by her and
not promoted yet.
Release 1.31.40 (2026-12-30, Azusa: 「公式リリースする」) promoted the whole
1.31.35-1.31.40 line via `release/1.31.40`, built on her Windows machine:
`claude/hp-update-notice` (which contains `claude/mac-q-selection-pie` and
`claude/hp-tools-minimal`) merged, the tree matched the approved beta
1.31.40 zip file by file except the manifest version, and the release zip
differs from the beta zip only in the README download link. Master is the
single source again. Students on 1.31.34 get no in-panel notice for this
one (the notice arrives with it); it first shows for the release after.

### Two maintainers, two Claude Code setups (December 2026)

Azusa and Julien Gauthier both work on this repository, each from their own
machine with their own Claude Code. Decided by Azusa on 2026-12-24:

- **Either of them can approve an official release.** Where this file says
  the official push needs Azusa's explicit go-ahead, read "Azusa's or
  Julien's". It still needs one of them to say so in words - Claude never
  promotes on its own.
- **Beta builds stay free on both sides**, but both push to the same
  `docs/beta`. Before every build: `git pull`, read the version in
  `docs/beta/index.json`, and bump past it. Two builds with the same version
  number means Blender shows no update for one of them.
- **Before an official release, `git pull` and check what the other side
  changed** since the last release. Do not promote a beta you did not build
  without diffing its zip against the tree (see *Betas are not necessarily
  built from master*).
- **Write findings here.** This file is the only thing both Claude setups
  share; the per-machine memory folders are not. Anything learned on one
  machine (for example how HEAVYPOLY behaves on a newer Blender) goes
  into this file, with the machine and Blender version it was seen on.
- **Machine-specific notes are Azusa's unless they say otherwise**: the
  Windows path under *Working style* and everything under *Running Blender
  on Azusa's Mac*. On another machine, find the local Blender first and add
  a matching section instead of trusting those paths.

### Which Blender versions get which build (agreed direction, not built yet)

Discussed 2026-12-24, **not implemented**: the manifest still has only
`blender_version_min = "5.2.0"` and `build_release.py` still writes a single
index entry and deletes the previous zip.

Blender's extension client filters `index.json` by its own version
(`min <= blender < max`, the max is exclusive) and the index may hold
several entries with the same `id` as long as their ranges do not overlap -
read from `bl_pkg/cli/blender_ext.py` in 5.2 (`repository_filter_skip`,
`pkg_manifest_detect_duplicates`), not yet tried end to end. So one
repository URL can serve every Blender version, and students never need a
second URL. The plan:

- The official channel carries `blender_version_max` = the first Blender
  version nobody has confirmed. Widen it one version at a time as someone
  actually uses HEAVYPOLY there (Julien is the one expected to try 5.3;
  Azusa stays on the LTS). As of 2026-12-24 nobody has run HEAVYPOLY on
  5.3 yet - Azusa: 「まだ5.3はこれから」.
- The beta channel has no upper bound, so testers on newer Blender keep
  getting builds.
- If a fix for a newer Blender would break an older one, freeze the older
  line as its own index entry (own zip, own range) instead of dropping it.
  `build_release.py` needs to learn to keep such an entry.
- Features that are generally useful (not tied to one Blender version) get
  tried on the other supported versions too, so every line receives them
  rather than only the newest. Azusa, 2026-12-24: 「いいアプデみたいな機能は
  他のバージョンでも試す感じにしよう」 - the reading "test on each
  supported version, then ship to all of them" is Claude's interpretation.
- Never put something on the official URL that breaks Blender 5.2 LTS:
  the class and the YouTube guide both hand out that URL for 5.2.

### The `.git`-in-the-zip trap

`build_release.py` excludes a `.git` *directory*. In a normal clone that's
enough — but in a **git worktree**, `.git` is a plain text file (a `gitdir:
...` pointer), not a directory, so the directory-only filter didn't catch it
and it was silently getting zipped up as a top-level file when a beta build
was tried from a Claude Code worktree. Both `EXCLUDE_DIRS` and
`EXCLUDE_FILES` list it now. Found by actually inspecting a test build's
file list — a reminder that "the file count matches" is a cheaper check
than it looks, but "open the zip and read the file list" is the one that
actually catches this class of bug.

### The `.blend1`-in-the-zip trap

Saving `HP_Startup.blend` from Blender (also headless via
`wm.save_mainfile()`) leaves a `HP_Startup.blend1` backup next to it.
`git add -A` committed it and `build_release.py` zipped it: beta 1.31.13
came out as **35 files, 0.8 MB** instead of 34 / 0.6 MB — the count check
caught it. `.blend1` is now in `EXCLUDE_SUFFIXES` and in `.gitignore`;
1.31.14 is the clean rebuild. Whenever the file count or size moves,
list the archive before pushing.

---

## Hard-won knowledge

Things that cost hours to work out. Please don't re-derive them.

### Blender API changes that bit us

| Symptom | Cause |
|---|---|
| Two whole files silently missing | `bgl` was **removed in 5.0**. `import bgl` at the top killed `draw_primitives` and `select_through_border` |
| Specials pie laid out wrong | Blender **silently skips** layout items whose operator doesn't exist, so every slot after the missing one shifts by one position |
| Auto Smooth broken | 4.1 turned it into an Essentials node group. Use `bpy.ops.object.shade_auto_smooth()`; never hard-code the asset path or socket ids (`Input_1` etc. change between versions) |
| Console flooded | EEVEE Next dropped `shadow_cube_size`, `shadow_cascade_size`, `use_shadow_high_bitdepth`, `use_soft_shadows`, `shadow_buffer_bias`. Panels warned on every redraw |
| Sculpt symmetry did nothing | **`tool_settings.sculpt.use_symmetry_*` still exists in 5.2 but is inert.** The Symmetry panel reads `mesh.use_mirror_*`. Check the mesh first |
| Paint panels erroring | 5.0 moved `unified_paint_settings` onto the mode-specific `Paint` struct |
| Transparency flicker | 4.2 replaced `blend_method` with `surface_render_method`; `DITHERED` avoids sort artefacts, `BLENDED` does not |
| GP operators missing | GPv3 (4.3) renamed `gpencil.*` to `grease_pencil.*`. There is no `_pick` variant of `select_linked` |
| Sculpt brush buttons raising on every redraw | `paint.brush_select` is **gone in 5.2** (brush assets). `layout.operator()` returns `None` for an unknown idname, so the Properties panel's `draw()` raised each redraw. Use `brush.asset_activate` with `asset_library_type='ESSENTIALS'` and `relative_asset_identifier="brushes/essentials_brushes-mesh_sculpt.blend/Brush/<Name>"`; the names are the Essentials asset names (`Inflate/Deflate`, `Crease Polish`, `Flatten/Contrast`, `Fill/Deepen`), copied from Blender's own 5.2 keymap |
| View pie greyed (numpad views, View Cam, Align), New Cam traceback | Not the add-on: the viewport's `region_3d.lock_rotation` — "Rotation" under N panel > View > View Lock, newly drawn in 5.2 right under "Camera to View", easy to flip by accident — fails every operator using `ED_operator_rv3d_user_region_poll` plus `camera_to_view`. New Cam now refuses with a readable error and the pie shows a lock hint |
| Boolean cutter visible (and casting a shadow) in Rendered viewport | `hide_render` only covers the final render; the viewport engine still draws a WIRE object. The old `cycles_visibility.*` lines were commented out since 3.0 removed them. Beta 1.31.18 sets `Object.visible_camera/shadow/diffuse/glossy/transmission/volume_scatter = False` on every `_Cutter` (also retro-fixes old cutters on the next Ctrl+B boolean) | Beta 1.31.19: Toggle Cutters no longer tracebacks in a file without a Cutters collection, and the dead `vertex_colors.active_index` line (printed `Invalid loop byte attribute index 0` on every non-live boolean) is gone. Every other pie item was exercised headless on 5.2.2 and passed |
| GP strokes drawn from the Selection pie came out as a chain of chopped blobs | `stroke_depth_order = '3D'` on a lumpy low-poly surface: every stroke fragment is depth-sorted against the mesh, so the parts that dip under it vanish. Blender's default `'2D'` draws the stroke whole (meshes still occlude the object). Azusa confirmed by flipping the object's Viewport Display > Stroke Depth Order; `Draw with GP` now leaves it at 2D and lifts the surface offset to 0.03 |
| Hotkeys, pie slots and popup buttons that silently did nothing | Operators renamed or removed by 4.x–5.2: `mesh.loop_multi_select` → `select_edge_loop_multi` / `select_edge_ring_multi`; `time.*` → `anim.change_frame`, `anim.start/end_frame_set`, `action.view_all`; `scene.light_cache_bake/free` → `object.lightprobe_cache_bake/free(subset='ALL')`; `gpencil.layer_*` / `stroke_change_color` / `stroke_separate` → `grease_pencil.layer_*` / `stroke_material_set` / `separate(mode='SELECTED')`; `object.gpencil_add` → `grease_pencil_add`; `preferences.keyconfig_restore` → `keymap.restore_to_default()` per user keymap. `mesh.duplicate_extrude` and `object.hide_viewport` never existed in 4.x/5.x and were removed (the Uber popup slot now holds Duplicate) |

### Traps specific to this add-on

**`hasattr(bpy.ops.x, "y")` is always True.** `bpy.ops` resolves lazily. To test
whether an operator exists, call it and catch the exception.

**Modal keymaps cannot go in the add-on keyconfig.** Blender raises
"Modal key-maps not supported for add-on key-config". `Space` = Y-axis lock is
therefore done by repurposing the stock `CONFIRM` entry in the *user*
keyconfig, and put back on unregister.

**Register hotkeys last.** `kmi.properties.axis = 'X'` silently fails if the
operator isn't registered yet — you get `property 'axis' not found` warnings and
every binding falls back to its default. `__init__.py` calls
`HEAVYPOLY_HOTKEYS.register()` after every other module for this reason.

**`unregister()` used to re-register.** The original code called
`Keymap_Heavypoly()` from `unregister()`, stacking another copy of every
shortcut on each reload. One user ended up with 25 bindings on `E` and 17
duplicate workspaces. `register()` now clears `addon_keymaps` first.

**A failed `register()` leaves classes behind.** Blender switches the add-on off
but does not call `unregister()`, so re-enabling fails with "already registered
as a subclass". `register()` now calls `unregister()` on its own exception.

**One `bl_idname` in two modules kicks out the first.** `HP_OT_set_origin_to_bottom`
(`object.origin_set_to_bottom`) was defined identically in both
`HEAVYPOLY_pie_specials.py` and `HEAVYPOLY_pie_extra.py`. Blender logs
`has been registered before, unregistering previous` and keeps the later one,
so `pie_specials.unregister()` failed with `missing bl_rna` on every quit and
reload. Fixed on `claude/object-mode-drag-box-select` (Nov 2026) by deleting
the copy in `pie_extra`; its menu still calls the operator by idname. Before
adding an operator, grep the idname across the repo.

**An in-place extension update can leave a half-registered state.** After
updating 1.27→1.28 the preferences section vanished and Ctrl+Space went
dead; the code was fine — a restart fixed everything. The update reloads
modules in a live session, and sometimes that lands halfway. First response
to "something broke right after an update" is always: restart Blender,
then diagnose.

### Keymap conflicts — the recurring one

HEAVYPOLY binds over Blender's defaults but does not always remove them. When
two items share a key **inside the same keymap**, both fire.

Found and fixed so far:

| Key | Blender's entry | Effect before |
|---|---|---|
| `E` (Mesh) | `view3d.edit_mesh_extrude_move_normal` | Double extrude, vertex followed the mouse |
| `Z` (3D View) | `VIEW3D_MT_shading_pie` | Two pies at once |
| `Ctrl+Shift+X` (paint modes) | `paint.sample_color` | Symmetry toggle never reached |
| `Space` (Transform Modal) | `CONFIRM` | Y-axis lock impossible |
| `Tab` (Object Non-modal) | `object.editmode_toggle` | First press entered Edit Mode (making the Outliner's mode-dot column appear); subdiv toggle only fired from the second press. Object Non-modal is checked before the generic 3D View keymap, but after Mesh — hence the press-count asymmetry |
| `LMB drag` (Grease Pencil Edit Mode) | `transform.translate` (from `_template_items_transform_actions`) | Drag moved the stroke instead of box-selecting, whatever tool was highlighted - mode keymaps are checked before the generic 3D View keymap that holds our `view3d.select_box`. Object Mode / Curve / Curves / Pose already had the same item disabled; `disable_stock_gp_drag()` (by key, both keyconfigs) does it for GP since 1.31.12 |
| `Shift+X` (Object Mode) | `object.delete` (the delete-globally copy) | Delete confirmation dialog instead of the symmetry pie — in Object Mode only, since the pie lives in the later-checked 3D View keymap. `disable_default_kmi` missed it twice over: it stops at the first `object.delete` match and never touches `keyconfigs.user`. Fixed by `disable_stock_delete()` (both keyconfigs, both X variants), same recipe as Tab |
| `Ctrl+Space` (Screen) | `screen.screen_full_area` | Area maximized in every editor except the 3D View (where our select pie wins, region keymaps come first). Azusa asked for it off. `disable_stock_maximize()`, plain Ctrl+Space only; Maximize stays in the Areas pie |
| `Alt+H` (Object Mode) | *missing* `object.hide_view_clear` | Not a conflict: on Azusa's 5.2 install the stock Object Mode Alt+H entry is simply absent from Key-Binding search (present in older versions); menu item and a hand-assigned Alt+H work. HEAVYPOLY now binds it itself (1.31.9). Cause of the disappearance unknown. HEAVYPOLY's Ctrl+Shift+H in Object Mode also didn't fire for her — unexplained, check if Alt+H from the add-on keyconfig fails the same way |
| `LMB drag` (Object Mode, on Azusa's Mac) | `transform.translate` | Drag moved the object instead of box-selecting (Nov 2026). The disable went through `disable_specific_kmi` (default keyconfig only, idname match, one retry) - the recipe that already missed for Tab and Shift+X. Beta 1.31.20: `disable_stock_drag_translate()` (the GP recipe, by key, both keyconfigs) now covers Object Mode / Curve / Curves / Pose / GP Edit Mode; the console prints one `disabled transform.translate on LMB drag` line per keymap it switched off |
| `S` (Object Mode, on Azusa's Mac) | `transform.resize` | Plain scale instead of HEAVYPOLY's `view3d.smart_scale` (scale, then apply so the object reads 1.0 again) - Azusa: 「スケールするたびに一に戻るはずなんだが」(Nov 2026). Same class as the drag: the disable was `disable_default_kmi` (default keyconfig, first idname match). Beta 1.31.26: `disable_stock_object_scale()`, by key, both keyconfigs. `disable_default_kmi` still guards `screen.animation_play` (Object Mode / Window / Frames) and `wm.call_menu` (Mesh) - next suspects if a Mac reports those |
| `V` (Sculpt) | `brush.asset_activate` (Draw brush) | Sculpt keymap is checked before 3D View, so V picked the Draw brush instead of the View pie. The old `paint.brush_select` disable matched nothing on 5.2. `disable_stock_sculpt_v()` matches plain V by key in both keyconfigs, same recipe as Tab |

**`Ctrl+Space` dead on a Mac = macOS, not the keymap (Dec 2026).** With two
or more input sources (every student with Japanese input), macOS uses
⌃Space for "Select the previous input source" and takes it before the pie
opens - the input language switches instead. A student on Mac 5.2.6
reported it; Azusa reproduced it on her Mac and the Selection pie came back
the moment she unticked System Settings > Keyboard > Keyboard Shortcuts... >
Input Sources > "Select the previous input source" (and "Select next source
in Input menu", ⌃⌥Space, which would hit the Rotate 90 pie). A key overlay
can still show Control + Space while this happens, so "Blender sees the
keys" does not rule it out. Ruled out on Windows with a fresh profile and
the released 1.31.27 zip: on both 5.2.2 and 5.2.6 the binding is active in
`3D View` and a simulated Ctrl+Space opens the pie
(`--enable-event-simulate`, `window.event_simulate`, then
`screen.screenshot`; timers need `persistent=True` because first-enable
setup loads a new file). Not yet explained: Ctrl+Shift+Space and Ctrl+B
also failed for Azusa before the untick (Ctrl+B may have been Edit Mode,
where stock bevel wins), and her usual customised install seemed to work
on the same Mac. Since Release 1.31.34 the add-on warns about it
(`HEAVYPOLY_macos_keys.py`: popup until OK is pressed, HP Tools panel,
`[macOS]` section in the diagnostic report, Japanese text on a Japanese
Mac) - see *Betas are not necessarily built from master* for the history.

**One input source is enough (2026-12-30).** Azusa removed every input
source but one on her Mac, left both shortcuts ticked, and Ctrl+Space still
did not open the pie (「ひとつでもだめだ」) - so this is every Mac with the
default shortcuts, not only those with Japanese input. Through 1.31.40
`evaluate()` warned only with two or more sources; on
`claude/great-albattani-vy8oko` it ignores the count (still printed in the
diagnostic report). README follows. Beta 1.31.41 (2026-12-30) = master +
that branch, built in a cloud session; only `docs/beta` went onto master.
Azusa on her Mac with 1.31.41 the same day: the red HP tab warning shows
(「赤い警告が出た」) - she did not say in so many words that the Mac was
still on one input source at that moment. Release 1.31.41 (2026-12-30,
Azusa: 「1.31.41 を公式リリース」) promoted it via `release/1.31.41`, built
in a cloud session: the merged tree matched the beta 1.31.41 zip file by
file except the manifest version, and the release zip differs from the beta
zip only in the README download link. Master is the single source again.
Beta 1.31.42 (2026-12-30) = master + `claude/great-albattani-vy8oko`: the
warning's closing line and the README no longer name the Globe (fn) key -
on Azusa's English-language Mac it was set to "Do Nothing", so it is not a
switch everyone has. Japanese: 英数／かな only (her wording); English: the
menu bar's input menu (Claude's choice, a US keyboard has no 英数／かな).
That line shows only when Q does not open the pie. Not seen on a Mac.
Release 1.31.42 (2026-12-30, Azusa: 「1.31.42 を公式リリース」, without a
Mac check of that line) promoted it via `release/1.31.42`, cloud session:
tree matched the beta zip except the manifest version, release zip differs
only in the README download link. Master is the single source again.
Azusa handed the install link to students two days earlier (2026-12-28),
so students are spread over 1.31.27-1.31.42; only 1.31.40 and later show
the in-panel update notice.
Beta 1.31.43 (2026-12-30) = master + `claude/great-albattani-vy8oko`:
the Manual Setup section of the add-on preferences is gone (Apply Keymap /
Apply Preferences / Install Startup File / Load Workspaces / Replace
Workspaces, operators included) - Azusa asked whether every button was
needed and took the recommendation; Set Up HEAVYPOLY runs all of it, and
Replace Workspaces could delete a user's own workspaces. Troubleshooting is
unchanged. Checked in a cloud session on Linux 5.2.6, clean profile, zip
installed as an extension, headless: registers, the preferences `draw()`
runs against a stand-in layout with Troubleshooting open and closed, every
operator it names exists, the five removed ones do not. Not seen in the
GUI. A Linux 5.2.6 can be fetched from download.blender.org for this.
The panel's own labels still say "Apply All" for the button named
Set Up HEAVYPOLY - left as is.
Release 1.31.43 (2026-12-30, Azusa: 「1.31.43 を公式リリース」, without a GUI
check of the preferences) promoted it via `release/1.31.43`, cloud session:
tree matched the beta zip except the manifest version, release zip differs
only in the README download link. Master is the single source again.

**How to diagnose:** Preferences > Keymap, `Key-Binding` tab, type the chord.
Entries under *different* keymaps (Mesh vs Sculpt vs 3D View) are fine — those
are different modes. Two entries under the *same* keymap heading are the bug.

`wm.call_menu_pie` needs `disable_pie_kmi()`, which matches on the menu name;
matching on the operator alone would disable our own pie too.

**Beware the keymap named `Grease Pencil`.** It is the annotation keymap and is
live in the 3D View in *every* mode. Registering a double click there ate the
mesh double click. Use `Grease Pencil Edit Mode`.

**Disabling by idname in the default keyconfig can silently miss.** The
`disable_*` helpers edit `keyconfigs['Blender']` and match on the operator
name. For Tab in `Object Non-modal` that did nothing on a real 5.2 install —
either the idname differs from 4.x or the entry that actually fires is the
copy in `keyconfigs.user`. `disable_stock_tab()` matches by key alone, skips
our own binding, covers both keyconfigs, and prints what it switched off.
If another disable ever "doesn't take", suspect the same two causes first.

**Our own disables read as user edits.** Disabling a stock item in
`keyconfigs.user` marks it `is_user_modified`, so the preferences panel said
"1 shortcut(s) changed from the defaults" forever (survives reinstalls —
the disable is re-applied on every register). `_modified_keymap_count()`
now skips entries listed in `INTENTIONAL_DISABLES`; add to that list when
disabling anything else in the user keyconfig.

**HP_Check must know about extension paths.** `bpy.utils.script_paths()`
does not include `.../<version>/extensions/`, so on a normal extension
install the report said "0 files found" while everything worked. It now
also walks `user_resource('EXTENSIONS')` and the directories of loaded
`bl_ext.*.HEAVYPOLY_*` modules, and matches module names on the last dotted
part.

**HP_Check's `op_exists()` trusted `hasattr`.** Same lazy-resolution trap
as above: `hasattr(bpy.ops.paint, "brush_select")` is True on 5.2, so the
report said "missing operators: 0" while the Properties panel was raising.
Since 1.31.10 it calls `get_rna_type()`, which raises for an absent
operator, and it also scans the folder next to the script so a working
copy can be checked headless (`blender -b --python HP_Check.py`). The
honest count turned up ~22 more absent operators referenced from guarded
or dead code — see Open work.

### Cleaning up duplicates

`Clean Up Duplicates` compares keymap items including their **properties**. An
earlier version ignored properties, decided every `wm.call_menu_pie` binding was
the same item, and deleted nearly every HEAVYPOLY shortcut. If you touch that
signature function, keep the properties in it.

---

## Design decisions and why

**Extension, not a config folder.** The old install meant copying folders into
`AppData` (hidden) or `Blender.app/Contents/Resources` (needs "Show Package
Contents"). That was where beginners gave up. One repository URL replaces it.

**Setup applies itself on first enable.** No dialog, no hunting through the
Add-ons tab. It opens a new file at the end, because the startup file is only
visible in a fresh scene — applying without reloading produced a half-applied
state that confused people.

**The startup file is copied on disk, not loaded.** `Set Up HEAVYPOLY` copies
`HP_Startup.blend` over `config/startup.blend`. The current scene is untouched;
`File > New` picks it up. Users can override with
`File > Defaults > Save Startup File` afterwards.

**Two keymap backups, deliberately separate.** `HP_keymap_backup.py` is the
user's manual save; `HP_keymap_autosave.py` is written automatically before any
destructive repair. Sharing one file meant a rescue could overwrite the good
copy.

**`Reset Keymap to HP Default` calls `restore_to_default()` per keymap.**
`bpy.ops.preferences.keyconfig_restore()` did nothing in 5.2. Without the
per-keymap reset, anything deleted from the stock keymap stayed deleted.

**No Japanese in the UI.** Deliberate — the students are learning Blender in
English so that tutorials and error messages are searchable.

---

## Open work

- **macOS verification.** Until Nov 2026 nothing here had been tested on a
  Mac. Now partly possible from Claude Code on Azusa's Mac (see *Running
  Blender on Azusa's Mac*). Most students are on macOS and historically
  that is where HEAVYPOLY broke.
- **macOS keymap adaptation.** Cmd (`oskey`) instead of Ctrl where it makes
  sense. Blanket replacement is unsafe — `Ctrl+S` and friends would collide.
  Needs a list of the chords that actually hurt on a Mac. **On hold by
  Azusa's request (July 2026): she wants to work through it together when
  she has time, since it needs her Mac for testing. Don't start it solo.**
- **Cut-out meshes.** Confirmed working by Azusa (1.20.x). Shipped as
  `Cut Out to Mesh` (`object.hp_cutout_mesh`): contour tracing, not the grid
  approximation originally planned — Azusa asked for the Leafig-style result.
  Written from scratch; the Leafig zip was deliberately never opened (paid
  add-on, GPL). 1.21.0 added Inset (mask erosion), Origin (Keep/Center/
  Bottom), Thickness (managed Solidify) and `Separate Islands`. 1.23.0 made
  the cutoff per-image (Otsu; fixed 0.5 shredded pale soft-brushed images),
  guessed the background from the image border, and added Min Size. 1.24.0
  added Fill = Grid (Quads): integral-image cell coverage, rim corners
  snapped to the traced outline (only within 1.5 cells, so filled pinholes
  don't yank verts to the silhouette) — for pieces that get animated.
  1.25.0: the grid is built PER ISLAND (one shared grid webbed neighbouring
  leaves together — cells touching two islands bridged them), pixels are
  labelled by island via point-in-polygon against the raw outlines, and a
  Separate Islands checkbox in the redo panel splits pieces with per-piece
  origins. Cut Out cannot run on an already-separated piece — it always
  rebuilds from the whole image; that is why the option lives inside it.
  1.26.0–1.27.0 tried to tighten the grid rim (inside-corner snapping,
  outline midpoints, debris culling) and **made it worse**: more moving
  verts meant more crossings and flipped faces, and culling the debris
  disconnected the mesh, which Separate Islands then turned into a pile of
  objects. 1.28.0 rolled the rim back to the 1.25 behaviour Azusa preferred
  (outside-corner snap only). Lesson: on soft-brushed outlines, every extra
  vertex you move is a new chance to self-intersect — keep the snapping
  minimal and let the texture's alpha hide the rest. 1.27.0's Show
  Wireframe option survived the rollback. Pixel Error is Triangles-only
  since 1.28.0 (in grid mode it only degraded the snap targets), and the
  tuning props are SKIP_SAVE so experiments don't leak into the next run.

**Backspace-to-reset does not work in redo panels.** Azusa hit this tuning
the cut-out: hovering a value in the F9 panel and pressing Backspace does
nothing. Blender limitation, not ours — nothing to hook from an add-on.
Workaround: run the operator again from the panel button; invoke re-derives
the auto values (channel, background, cutoff) from the image.
- **N-panel tab.** Confirmed working (1.20.x): `HP Tools` sidebar tab
  (`HEAVYPOLY_panel_tools.py`). 1.21.0 added `Separate Islands` and
  `Copy Diagnostic Report` (runs HP_Check, clipboard) plus a What's New
  popup after updates — those still need verifying. Can be switched off
  entirely from Preferences (`enable_hp_tools_panel`, checked in the panel's
  `poll()`) — added August 2026 so a feature being tried out in the panel
  doesn't have to be visible to everyone while it's still unverified.
- **Tab conflict — fixed, confirmed.** The 1.20.0 idname-match disable did
  nothing on Azusa's machine; 1.20.1's `disable_stock_tab()` (match by key,
  both keyconfigs) works — she confirmed Tab toggles subdiv on the first
  press. Side effect: the disable reads as a user edit, see
  `INTENTIONAL_DISABLES` in `HEAVYPOLY_setup.py`.
- **Tutorial-recording mode.** Azusa's idea (July 2026): one toggle that
  preps Blender for recording a tutorial — big visible mouse pointer, keys
  on screen. 1.29.0 shipped the ingredients (Screencast Keys helper button,
  save reminder); the giant-pointer part is NOT solved: Blender cannot
  resize the OS cursor, so the honest options are the OS accessibility
  setting (recommended to her) or a custom modal overlay that follows the
  mouse (fragile, only draws inside its own area — do not attempt casually,
  see the 1.26/1.27 lesson). Never bundle Screencast Keys itself: GPL — that
  is a licensing mechanic (GPL requires anything it's mixed into to become
  GPL too), not a call Azusa made personally; don't attribute the reasoning
  to her in future notes, just state the constraint.
  **August 2026 — confirmed broken, not just "not yet tried":** Azusa
  dragged the real Screencast Keys zip onto Blender 5.2.0/windows-x64 and
  got "The extension dropped was not found in the remote repository" from
  the `extensions.blender.org` install dialog. The add-on's own
  `blender_manifest.toml` declares `blender_version_min = "4.2.0"` with no
  upper bound, so this is `extensions.blender.org`'s own listing rejecting
  5.2 (an upstream indexing gap), not a bug in HEAVYPOLY or user error.
  Added `HEAVYPOLY_screencast_keys.py` as a from-scratch, MIT, in-add-on
  key/mouse overlay (blf-only draw handler + a background modal operator
  that PASS_THROUGHs every event, so it can't eat a shortcut) as a stopgap
  next to the existing helper button in the "Recording / Teaching" section —
  never read the GPL source, see the module's own docstring. Switch back to
  recommending the real extension once its listing installs cleanly on 5.2
  again. Unverified in Blender; test via the beta channel before promoting.
  **Mouse picture (beta 1.31.28, Dec 2026).** Azusa asked for the built-in
  overlay to show a mouse instead of the text "RMB". `Show Mouse` (on by
  default, HP Tools > Recording / Teaching) draws a mouse in the chosen
  corner: buttons light up while held, the wheel flashes with an arrow on
  scroll, held modifiers are written next to it, and clicks no longer add
  "LMB" lines to the history. Its height is its own `Mouse Size` slider
  (pixels, default 120, added in beta 1.31.29 when Azusa asked for a bigger
  mouse - before that it followed Text Size at ~83 px). Drawn as filled triangles with `gpu`
  `UNIFORM_COLOR` only - no line primitives, because wide lines need the
  polyline shader on Metal. Blender has no "is this button down" query, so
  held state comes from PRESS/RELEASE events and a modal operator (box
  select, transform) can swallow the RELEASE; `_note_event_gap` drops held
  buttons after 0.25 s without any event (the overlay's own timer ticks
  every 0.1 s). Logic and geometry tested headless on 5.2.2 (Windows);
  the actual drawing, and whether a button stays lit after a very short
  drag, are unverified in the GUI.
  **Beta 1.31.30 (2026-12-28): line art, one colour.** Azusa sent a plain
  outline mouse icon as the look she wants (「こんなシンプルなのでいいんでは」):
  no filled body, no orange. The mouse is now strokes only (bands of
  triangles, see-through inside) in a single `Color` (White / Black, HP
  Tools, shared with the text); a held button fills in with that same
  colour, keeping a small gap from the lines so the wheel stays readable; a
  middle click fills only the wheel; scrolling fills the wheel and shows an
  arrow. The 1.31.28 look (white rim, dark body, orange) is gone. Same
  beta: the `Screencast Keys (Official Add-on)` button is out of HP Tools
  at her request (still in the add-on preferences). Edges are not
  anti-aliased - unverified how that looks in the real viewport.
  Azusa on 1.31.30: 「いいかんじです」.
  **Beta 1.31.31 (2026-12-29): hidden by default.** Azusa asked whether the
  overlay belongs in HEAVYPOLY at all; decision: keep it (no second add-on
  to maintain) but hide it from students. Preferences > `Show Recording
  Tools` (`enable_recording_tools`, default off) gates the whole Recording
  / Teaching section of HP Tools. `Save Reminder` moved up into the Support
  section so it stays visible for everyone.
- **Random Island Colors.** Beta 1.31.5 (August 2026) added Color Per:
  Island / Face — Face mode writes one flat color per polygon into the
  same attribute on the `CORNER` domain (the attribute is recreated when
  the domain changes, so switching modes just overwrites). 1.31.4: 1.31.2
  confirmed
  working by Azusa (bake + auto material on bare objects); she then asked
  for the node to appear in the Shader Editor by itself. 1.31.3 auto-
  connected it into Base Color; she preferred it merely *placed*, so
  1.31.4 made it an enum, In Materials: Place Node (default — drop the
  Color Attribute node next to the Principled BSDF, unconnected, material
  look unchanged) / Connect (also replace Base Color's input) / Nothing.
  Idempotent — re-runs reuse the node instead of stacking copies. EEVEE
  still does not support the shader Geometry node's Random Per Island
  output (Cycles only, confirmed against the 5.2 manual), so
  `object.hp_random_island_colors` (HP Tools > Color) bakes a finished
  random color per connected island into a `POINT`/`FLOAT_COLOR` color
  attribute named `Island Colors` — union-find over the edges, hues walked
  by golden ratio from a seeded start so few-island meshes still get
  well-separated colors. Redo panel: Seed, Saturation, Brightness, Show in
  Solid View (flips the viewport to Attribute coloring), Add Material If
  Missing (shared `HP Island Colors` material: Color Attribute node →
  Principled Base Color — only added when the object has zero materials).
  Re-running overwrites only that attribute; hand-painted attributes are
  untouched. Promoted in Release 1.31.11 (October 2026) together with the
  Shift+X fix, the Ctrl+Space disable, the Alt+H binding, the 5.2 sculpt
  brush buttons, V in Sculpt and the New Cam view-lock message — all
  confirmed by Azusa on beta 1.31.11.
- **Dead operator references — fixed in beta 1.31.14 (October 2026).**
  The honest HP_Check had listed 22 operators that no longer exist in 5.2;
  all call sites were ported (see the API table) and `HP_Check` now reports
  0 missing. The Materials popup's GP layer list was rebuilt for GPv3 on
  `template_grease_pencil_layer_tree()` with a plain-list fallback if the
  tree template refuses to draw inside the popup — watch the console for
  `[HEAVYPOLY] layer tree template failed` the first time it opens.
  Promoted in Release 1.31.17 (October 2026); the GP layer list in the
  Materials popup was still unverified at that point.
- **Startup file viewport cost (October 2026).** A student's new MacBook
  was unusably slow with HEAVYPOLY while vanilla Blender was fine; Azusa's
  and Julien's Macs were not. `HP_Startup.blend` had EEVEE viewport samples
  at **512** (Blender default 16), Raytracing and Fast GI on, and the
  default workspace in Material Preview — every view change re-rendered
  up to 512 samples. 1.31.14 ships the startup with viewport samples 16,
  Raytracing and Fast GI off (render samples stay 512). Not yet confirmed
  on the slow machine; if a Mac is still slow, the next suspects are
  Material Preview with shadows/cavity on the default screen and the
  N-panel overlays. Edit the .blend headless (`blender -b HP_Startup.blend
  --python-expr ...` then `wm.save_mainfile()`), it keeps all screens.
- **GP Sculpt starts on the Grab brush (beta 1.31.15, Oct 2026).** Azusa's
  request. The "first tool" in GP Sculpt is the scene's saved GP sculpt brush
  (`tool_settings.gpencil_sculpt_paint.brush_asset_reference`), which
  HP_Startup.blend had as the stock Smooth. Changed in the startup file only,
  headless: `--factory-startup HP_Startup.blend`, enter SCULPT_GREASE_PENCIL
  on the GPencil object, `brush.asset_activate` Grab from the ESSENTIALS
  library, back to Object Mode, save, delete the `.blend1`. Azusa declined a
  runtime switch for existing files (「これからの startup だけでいい」).
- **Square color picker (beta 1.31.16, Oct 2026).** `Apply Preferences` sets
  `preferences.view.color_picker_type = 'SQUARE_HS'` (Square HS + V, the 3.6
  look) because the 5.x circular default greys toward the centre and Azusa
  found it hard to use. Users can still change it in Preferences > Interface.
  Beta 1.31.17: preference defaults live in `VIEW_PREFERENCE_DEFAULTS`,
  tagged with the version that introduced them; `_apply_new_preferences()`
  (startup timer) sets the ones newer than `applied_prefs_version` once
  after an update, so students get a new default without pressing
  anything, and a later change of theirs is never overridden. Add new
  view defaults to that table, not to `_apply_preferences` directly.
- **Startup Raytracing back on (beta 1.31.17, promoted in Release 1.31.17).** Azusa compared 4.5 and
  5.2 side by side: without Raytracing + Fast GI (AO method) the 5.2
  viewport has no ambient occlusion and looks flat. Both are on again;
  viewport samples stay at 16, which was the real cost on the slow Mac.
- **Viewport samples 16 -> 64 (betas 1.31.24-1.31.25, Nov 2026, branch
  `claude/startup-64-samples`).** With 16 samples the EEVEE viewport stops
  accumulating while AO and soft-shadow grain is still visible; Azusa hit
  it the moment she added a light ("this noise never happened before").
  Diffing the startup at 1.10 / 1.31.14 / 1.31.17 showed the *only*
  remaining difference from the original was 512 -> 16 - the Raytracing
  restore itself was right. 64 is the compromise (grain gone, 1/8 of the
  original post-stop GPU work). Beta 1.31.24 also had HP Tools > Viewport
  Light / Full buttons (16 + Raytracing off / 64 + Raytracing + Fast GI);
  Azusa dropped them in 1.31.25 - she would rather tell students to raise
  Render Properties > Sampling > Viewport themselves than add a switch.
  So the branch is the one-byte startup change only.
- **Old Releases.** `v1.2.1` on the Releases page still has the pre-extension
  layout. Delete it or mark it deprecated so nobody installs it by hand.
- **UV workflow.** Unrelated to the add-on so far, but the reason several of
  these features exist: sphere projection mangles UVs on concave areas (lips,
  eyelids) of head meshes built from many spheres. Colour attributes and Grease
  Pencil sidestep UVs entirely, which is why `Draw with GP` and the clipboard
  paste exist.

---

## Working style that has been effective

**Blender CAN be run headless from the assistant side** (found October 2026):
a portable 5.2.2 lives at `C:\Users\Azusa\Downloads\blender-5.2.2-windows-x64\blender-5.2.2-windows-x64\blender.exe`.
`blender -b --factory-startup --python HEAVYPOLY_pie_boolean.py --python
<test>.py` registers one module (its `__main__` guard calls `register()`) and
lets a test script drive the operators on real data - that is how the whole
Boolean pie was verified for 1.31.19 (21 cases). Use it for anything that
doesn't need a window: API existence (`get_rna_type()`, `hasattr` on RNA
structs), operator logic, startup-file edits. Invoke-only operators need an
`execute` shim in the test. Anything visual (viewport shading, pies, keymaps
firing) is still **a hypothesis until Azusa confirms it**. Since Nov 2026 the
same is possible on Azusa's Mac, GUI included - see *Running Blender on
Azusa's Mac* below. What has worked:

1. State the suspected cause explicitly before changing anything.
2. Prefer changes that report what they did — the symmetry operator prints
   `toggled Mesh.use_mirror_x -> True`, which is how the inert
   `tool_settings.sculpt` property was finally caught.
3. Ask for the system console output. `HP_Check.py` exists for the same reason.
4. Failing loudly beats failing silently. Guarded lookups print a `[HEAVYPOLY]`
   line rather than swallowing the error.

### Running Blender on Azusa's Mac (Nov 2026)

- **Her keyboard goes through Karabiner-Elements (17.0.0), so Blender does
  not receive what is printed on the keys.** Read from her live config
  (`~/.config/karabiner/karabiner.json`) by the Mac-side Claude session on
  2026-12-30; the consequences below are a reading of the config, not
  tested. While Blender is frontmost: fn, left control and left option all
  arrive as Left Ctrl; left command arrives as Left Alt; the number row
  1-0 arrives as Numpad 1-0, `=` as Numpad +, `-` as Numpad - (with any
  other modifiers held). In other apps: left command -> Option, left
  control -> Command, left option -> Control. Everywhere: right command ->
  英数, right option -> かな. So on her Mac Blender never sees Cmd
  (`oskey`) or the number row: an `oskey` binding or a Cmd conflict is
  invisible to her, number-row bindings (`ONE` = Modifiers pie, Ctrl+2 /
  Ctrl+3) cannot be exercised as is, and Ctrl/Alt chords land as on a PC
  keyboard. **"Works on Azusa's Mac" is not evidence about a student's Mac
  for modifiers or number keys** - students send real Option, real Cmd and
  the real number row. Karabiner's config is per macOS user, so a brand-new
  user account (how the macOS Ctrl+Space warning was checked) is the
  stock-Mac test. Not to be handed to students as is: it breaks the
  number-row shortcuts on the cheat sheet and Cmd+C/V in Blender, and
  Karabiner needs system-extension and input-monitoring approval. A
  Blender-only "fn -> Control" rule is the one piece worth offering, as an
  optional extra (discussed 2026-12-30, nothing built).

- The Blender she uses is `/Applications/Blender 5.2.app` (5.2.0 LTS), a
  **portable** install: config and extensions live in
  `Contents/Resources/portable/{config,extensions}`, not in
  `~/Library/Application Support/Blender/5.2`. HEAVYPOLY is at
  `portable/extensions/azuubanana_github_io/heavypoly`. `/Applications/Blender.app`
  is 4.3.2 and `Blender 3.app` is a second 5.2 without HEAVYPOLY - don't
  point her at those.
- `Blender -b` (headless) does **not** build the Python keymap preset, so
  keymap dumps there come back empty and the `disable_*` helpers print
  `keymap ... not found`. It is fine for `HP_Check.py` and register errors.
- To read the live keymaps: start the GUI binary with `--python script.py`,
  do the work in `bpy.app.timers.register(fn, first_interval=4.0)`, set
  `bpy.context.preferences.use_preferences_save = False` and `os._exit(0)`
  so nothing is written back. The window flashes for a few seconds.
- Her prefs (checked with 1.31.17) had Object Mode `transform.translate` on
  LMB drag **inactive in `keyconfigs['Blender']` but active in
  `keyconfigs.user`** - the Object Mode keymap was already user-modified, so
  the default-keyconfig disable never propagated. That is the general
  mechanism behind every "the disable didn't take" entry above.
- The lock warning `locking .../azuubanana_github_io failed: Operation not
  permitted` appeared when Blender was launched from the assistant's
  sandbox; confirm it in her own Terminal before treating it as a bug.

**Tell Azusa when her slides go stale** (her request, 2026-12-30). She
keeps HEAVYPOLY install / update slides for the class by hand, and Claude
cannot see them. Whenever a change alters what a student sees or does there
(install or update steps, tab and button names, a new warning), say so in
the report with a short list of what changed and which channel it is on.

For feature requests Azusa prefers: list the interpretations, offer options with
a recommendation and the trade-offs, ask the open questions, then implement once
she confirms. She will say when to skip that and just build.
