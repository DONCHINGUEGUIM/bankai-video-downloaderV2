"""UI-level tests for the multi-select subtitle picker (no network).

Run with the project venv:
    yt_downloader_gui_tabs/venv/bin/python tests/test_ui.py

The window is withdrawn immediately, background threads are stubbed out and
messageboxes are replaced with recorders, so the whole run is silent and
deterministic. Every assertion drives the real widgets (button.invoke(),
checkbox.toggle()) instead of calling the handlers directly, so a broken
layout — a checkbox that is not in the card, a button wired to the wrong
callback — fails the test too.
"""
import os
import sys
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import customtkinter as ctk  # noqa: E402

import app as appmod  # noqa: E402

FAILS = []


def check(name, ok, extra=""):
    print(f"  {'ok  ' if ok else 'FAIL'}  {name}{'' if ok else '   <- ' + str(extra)}")
    if not ok:
        FAILS.append(name)


# ─── Harness: no threads, no dialogs ─────────────────────────────
# Background work (analysis, thumbnails, downloads) must never touch the
# network here; the tests call the render methods directly instead.
appmod._thread = lambda fn: None

DIALOGS = []


def _record(kind):
    def inner(title=None, message=None, **kw):
        DIALOGS.append((kind, title, message))
    return inner


appmod.messagebox = types.SimpleNamespace(
    showerror=_record("error"), showwarning=_record("warning"),
    showinfo=_record("info"), askyesno=lambda *a, **k: True,
)


def widgets(root, kind, text=None):
    """Every descendant of `root` of type `kind` (optionally matching text)."""
    found = []

    def walk(w):
        if isinstance(w, kind) and (text is None or w.cget("text") == text):
            found.append(w)
        for child in w.winfo_children():
            walk(child)

    walk(root)
    return found


def checkbox(root, prefix):
    """The checkbox whose label starts with `prefix` (e.g. 'English')."""
    for cb in widgets(root, ctk.CTkCheckBox):
        if cb.cget("text").startswith(prefix):
            return cb
    raise AssertionError(f"no checkbox starting with {prefix!r} in the card")


def button(root, text):
    found = widgets(root, ctk.CTkButton, text)
    if not found:
        raise AssertionError(f"no button labelled {text!r} in the card")
    return found[0]


def button_like(root, needle):
    """The first button whose label contains `needle`."""
    for btn in widgets(root, ctk.CTkButton):
        if needle in btn.cget("text"):
            return btn
    raise AssertionError(f"no button containing {needle!r}: "
                         f"{[b.cget('text') for b in widgets(root, ctk.CTkButton)]}")


def entry_text(root):
    entries = widgets(root, ctk.CTkEntry)
    return entries[0].get() if entries else None


VIDEO = {
    "title": "A video",
    "duration": 125,
    "channel": "A channel",
    "available_resolutions": ["1080p (~120 MB)", "720p (~60 MB)"],
    "subtitle_langs": [
        {"code": "en", "name": "English", "auto": False},
        {"code": "de", "name": "German", "auto": False},
        {"code": "fr", "name": "French", "auto": True},
    ],
}

PLAYLIST = {
    "type": "playlist",
    "title": "A list",
    "count": 3,
    "entries": [
        {"title": "One", "url": "https://www.youtube.com/watch?v=aaa"},
        {"title": "Two", "url": "https://www.youtube.com/watch?v=bbb"},
        {"title": "Three", "url": "https://www.youtube.com/watch?v=ccc"},
    ],
}

print("=== ui: setup ===")
app = appmod.App()
app.withdraw()
card = app._tabs[0]
check("starts with no subtitle choices", card.sub_btn.cget("state") == "disabled")

# ─── Video card ─────────────────────────────────────────────────
print("\n=== ui: video card ===")
card._on_info(dict(VIDEO))
check("button enabled by the video's tracks",
      card.sub_btn.cget("state") == "normal", card.sub_btn.cget("state"))
check("summary starts at None", card.sub_btn.cget("text") == "None",
      card.sub_btn.cget("text"))
check("hint empty while nothing is chosen", card.sub_hint.cget("text") == "",
      card.sub_hint.cget("text"))

card._open_subtitles()
overlay = app._overlay
check("picker opened", overlay is not None and overlay.winfo_exists())
check("all three tracks listed", len(widgets(overlay, ctk.CTkCheckBox)) == 4,
      [cb.cget("text") for cb in widgets(overlay, ctk.CTkCheckBox)])
check("auto track is marked",
      "auto" in checkbox(overlay, "French").cget("text"))
check("video card has no 'all available' row",
      not any(cb.cget("text").startswith("All available")
              for cb in widgets(overlay, ctk.CTkCheckBox)))
check("keep .srt ticked by default",
      checkbox(overlay, "Keep the .srt").get() == 1)

checkbox(overlay, "English").toggle()
checkbox(overlay, "German").toggle()
button(overlay, "Apply").invoke()
check("overlay closed on apply",
      app._overlay is None or not app._overlay.winfo_exists())
check("two codes chosen", card._chosen_subs() == ["en", "de"], card._chosen_subs())
check("summary names the first + count",
      card.sub_btn.cget("text") == "English (en) + 1 more",
      card.sub_btn.cget("text"))
check("hint says embedded + kept",
      card.sub_hint.cget("text") == "embedded in the video + .srt kept",
      card.sub_hint.cget("text"))
check("keep_srt on", card._keep_srt is True)

# Reopen: ticks must survive, then drop the .srt files
card._open_subtitles()
overlay = app._overlay
check("existing ticks restored",
      checkbox(overlay, "English").get() == 1
      and checkbox(overlay, "German").get() == 1)
check("auto track left unticked", checkbox(overlay, "French").get() == 0)
checkbox(overlay, "Keep the .srt").toggle()
button(overlay, "Apply").invoke()
check("keep_srt off", card._keep_srt is False)
check("hint says embedded only",
      card.sub_hint.cget("text") == "embedded in the video",
      card.sub_hint.cget("text"))

# Cancel must not touch the selection
card._open_subtitles()
overlay = app._overlay
checkbox(overlay, "French").toggle()
checkbox(overlay, "Keep the .srt").toggle()
button(overlay, "Cancel").invoke()
check("cancel keeps the old choice", card._chosen_subs() == ["en", "de"],
      card._chosen_subs())
check("cancel keeps keep_srt off", card._keep_srt is False)

# ─── MP3 ────────────────────────────────────────────────────────
print("\n=== ui: mp3 ===")
card.q_menu.set("Audio Only (MP3)")
card._open_subtitles()
overlay = app._overlay
keep_cb = checkbox(overlay, "Keep the .srt")
check("keep checkbox disabled for mp3",
      str(keep_cb.cget("state")) == "disabled", keep_cb.cget("state"))
check("note explains why",
      any("nothing to embed" in lbl.cget("text")
          for lbl in widgets(overlay, ctk.CTkLabel)),
      [lbl.cget("text") for lbl in widgets(overlay, ctk.CTkLabel)])
button(overlay, "Apply").invoke()
check("mp3 forces keep_srt on", card._keep_srt is True)
check("hint says .srt next to the MP3",
      card.sub_hint.cget("text") == ".srt files next to the MP3",
      card.sub_hint.cget("text"))

# ─── Playlist card ──────────────────────────────────────────────
print("\n=== ui: playlist card ===")
card._on_info(dict(PLAYLIST))
check("playlist card", card.is_playlist is True)
check("common languages offered", len(card._sub_langs) > 0)
card._open_subtitles()
overlay = app._overlay
all_cb = checkbox(overlay, "All available")
check("'all available' row present", all_cb is not None)
langs = [cb for cb in widgets(overlay, ctk.CTkCheckBox)
         if not cb.cget("text").startswith(("All available", "Keep"))]
check("languages enabled before 'all'",
      all(str(cb.cget("state")) != "disabled" for cb in langs))
all_cb.toggle()
check("'all' disables the language boxes",
      all(str(cb.cget("state")) == "disabled" for cb in langs),
      [(cb.cget("text"), cb.cget("state")) for cb in langs])
button(overlay, "Apply").invoke()
check("resolves to ['all']", card._chosen_subs() == ["all"], card._chosen_subs())
check("summary says all available",
      card.sub_btn.cget("text") == "All available", card.sub_btn.cget("text"))

# Untick 'all' again → individual choice comes back
card._open_subtitles()
overlay = app._overlay
checkbox(overlay, "All available").toggle()
checkbox(overlay, "English").toggle()
button(overlay, "Apply").invoke()
check("single language after unticking 'all'",
      card._chosen_subs() == ["en"], card._chosen_subs())

# ─── Download plumbing ──────────────────────────────────────────
print("\n=== ui: download plumbing ===")
runs = []
appmod._thread = lambda fn: fn()          # run the worker inline
card._run_dl = lambda *a, **k: runs.append(("video", a, k))
card._run_playlist = lambda *a, **k: runs.append(("playlist", a, k))

# Video: English + German, no .srt left behind
card._on_info(dict(VIDEO))
card._set_subtitle_langs(VIDEO["subtitle_langs"])
card._sub_picked = {"en", "de"}
card._keep_srt = False
card.q_menu.set("1080p (~120 MB)")
card._start_download("1080p (~120 MB)")
kind, args, kwargs = runs[-1]
check("video worker called", kind == "video", runs[-1])
check("subs reach _run_dl", args[2] == ["en", "de"], args)
check("keep_srt reaches _run_dl", args[3] is False, args)

# Playlist: same choice must ride along
runs.clear()
card._on_info(dict(PLAYLIST))
card._sub_all = True
card._keep_srt = True
card._start_download(card.q_menu.get())
kind, args, kwargs = runs[-1]
check("playlist worker called", kind == "playlist", runs[-1])
check("subs reach _run_playlist", args[3] == ["all"], args)
check("keep_srt reaches _run_playlist", args[4] is True, args)

# ─── Clearing the link ──────────────────────────────────────────
print("\n=== ui: clear ===")
# _clear_url leaves a running job alone, so stand the card down first — the
# stubbed worker above never reached its own cleanup.
card.btn_cancel.grid_remove()
card._clear_url()
check("no choices after clear", card._sub_langs == [] and card._sub_picked == set())
check("button disabled after clear",
      card.sub_btn.cget("state") == "disabled", card.sub_btn.cget("state"))
check("summary back to None", card.sub_btn.cget("text") == "None",
      card.sub_btn.cget("text"))
check("no dialogs raised", DIALOGS == [], DIALOGS)

# ─── Folder picker ──────────────────────────────────────────────
print("\n=== ui: folder picker ===")
import tempfile

saved, remembered = [], []
# Keep the real helpers: the on-disk section below restores them.
real_save, real_remember = appmod._save_download_folder, appmod._remember_folder
real_load = appmod._load_recent_folders
appmod._save_download_folder = lambda p: saved.append(p)
appmod._remember_folder = lambda p: remembered.append(p)

root_dir = tempfile.mkdtemp()
for name in ("videos", "music", ".hidden"):
    os.makedirs(os.path.join(root_dir, name))

app.download_folder = root_dir
card._pick_folder()
overlay = app._overlay
check("picker opened", overlay is not None and overlay.winfo_exists())
check("starts in the current folder", entry_text(overlay) == root_dir,
      entry_text(overlay))

labels = [b.cget("text") for b in widgets(overlay, ctk.CTkButton)]
check("lists sub-folders",
      any("videos" in lbl for lbl in labels) and any("music" in lbl for lbl in labels),
      labels)
check("hides dot-folders", not any(".hidden" in lbl for lbl in labels), labels)
check("offers a way back up", any("\u2191" in lbl for lbl in labels), labels)

button_like(overlay, "videos").invoke()
check("clicking a folder enters it",
      entry_text(overlay) == os.path.join(root_dir, "videos"), entry_text(overlay))
button_like(overlay, "\u2191").invoke()
check(".. goes back up", entry_text(overlay) == root_dir, entry_text(overlay))

# A path that does not exist must be explained, not silently accepted
entry = widgets(overlay, ctk.CTkEntry)[0]
entry.delete(0, "end")
entry.insert(0, os.path.join(root_dir, "nope"))
button(overlay, "Go").invoke()
texts = [lbl.cget("text") for lbl in widgets(overlay, ctk.CTkLabel)]
check("bad path explained",
      any("not an existing folder" in t for t in texts), texts)
check("bad path not adopted", entry_text(overlay) == os.path.join(root_dir, "nope"))

# Paste a good path and confirm
target = os.path.join(root_dir, "music")
entry.delete(0, "end")
entry.insert(0, target)
button(overlay, "Go").invoke()
check("Go navigates", entry_text(overlay) == target, entry_text(overlay))

button(overlay, "Save here").invoke()
check("folder applied app-wide", app.download_folder == target, app.download_folder)
check("folder persisted", saved == [target], saved)
check("folder remembered", remembered == [target], remembered)
check("overlay closed on save",
      app._overlay is None or not app._overlay.winfo_exists())
check("SAVE TO label refreshed", "music" in card.folder_lbl.cget("text"),
      card.folder_lbl.cget("text"))

# Cancel must change nothing
before = app.download_folder
card._pick_folder()
overlay = app._overlay
button(overlay, "Cancel").invoke()
check("cancel keeps the folder", app.download_folder == before)
check("cancel closes the picker",
      app._overlay is None or not app._overlay.winfo_exists())

# Recent chips: whatever was picked before is one click away
appmod._load_recent_folders = lambda: [root_dir, target]
card._pick_folder()
overlay = app._overlay
check("recent folders offered",
      any("RECENT" in lbl.cget("text") for lbl in widgets(overlay, ctk.CTkLabel)),
      [lbl.cget("text") for lbl in widgets(overlay, ctk.CTkLabel)])
chips = [b for b in widgets(overlay, ctk.CTkButton)
         if "\u2026" in b.cget("text") or root_dir in b.cget("text")
         or "~" in b.cget("text")]
check("recent chip is navigable", bool(chips), [b.cget("text") for b in chips])
if chips:
    chips[0].invoke()
    check("recent chip jumps there", entry_text(overlay) in (root_dir, target),
          entry_text(overlay))
app._close_overlay()

# ─── Remembered folders on disk ─────────────────────────────────
print("\n=== ui: remembered folders ===")
import json

cfg = tempfile.mkdtemp()
appmod.SETTINGS_FILE = os.path.join(cfg, "settings.json")
appmod.HISTORY_DIR = cfg
appmod._save_download_folder = real_save       # undo the spies
appmod._remember_folder = real_remember
appmod._load_recent_folders = real_load
videos = os.path.join(root_dir, "videos")

appmod._remember_folder(root_dir)
check("remembered folder is first", appmod._load_recent_folders()[0] == root_dir,
      appmod._load_recent_folders())
appmod._remember_folder(videos)
check("newest first",
      appmod._load_recent_folders()[:2] == [videos, root_dir],
      appmod._load_recent_folders())
appmod._remember_folder(root_dir)
check("no duplicates", appmod._load_recent_folders() == [root_dir, videos],
      appmod._load_recent_folders())
os.rmdir(target)
check("deleted folders dropped",
      target not in appmod._load_recent_folders(),
      appmod._load_recent_folders())

# A folder picked the very first time still shows up as "recent"
with open(appmod.SETTINGS_FILE, "w") as f:
    json.dump({"download_folder": videos}, f)
check("saved folder counts as recent",
      appmod._load_recent_folders()[0] == videos, appmod._load_recent_folders())

app.destroy()

print()
if FAILS:
    print(f"FAILED ({len(FAILS)}): {FAILS}")
    sys.exit(1)
print("ALL CHECKS PASSED")
