"""Engine-level regression tests (no GUI, no network).

Run with the project venv:
    yt_downloader_gui_tabs/venv/bin/python tests/test_engine.py

These exist because the ad-hoc harnesses kept living in /tmp and getting
wiped: everything here is deterministic and offline (yt-dlp is stubbed).
"""
import os
import sys
import tempfile

# Import the engine from the repo root regardless of where the test is run
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import downloader_engine as de  # noqa: E402

FAILS = []


def check(name, ok, extra=""):
    print(f"  {'ok  ' if ok else 'FAIL'}  {name}{'' if ok else '   <- ' + str(extra)}")
    if not ok:
        FAILS.append(name)


# ─── URL handling ────────────────────────────────────────────────
print("=== url handling ===")
check("pure playlist", de._playlist_id("https://www.youtube.com/playlist?list=PL1") == "PL1")
check("watch+list is a video",
      de._playlist_id("https://www.youtube.com/watch?v=abc&list=PL1") is None)
check("plain video", de._playlist_id("https://youtu.be/abc") is None)
check("&pp= stripped", de._clean_url("https://youtu.be/x?si=1&pp=abc")
      == "https://youtu.be/x?si=1")

# ─── Sizes ───────────────────────────────────────────────────────
print("\n=== size maths ===")
check("single format", de._info_size({"filesize": 500}) == 500)
check("approx accepted", de._info_size({"filesize_approx": 700}) == 700)
check("merged parts summed",
      de._info_size({"requested_formats": [{"filesize": 100}, {"filesize": 200}]}) == 300)
check("unknown part → 0",
      de._info_size({"requested_formats": [{"filesize": 100}, {}]}) == 0)

# ─── Language names / caption filtering ──────────────────────────
print("\n=== caption languages ===")
check("plain code", de._lang_name("en") == "English")
check("region", de._lang_name("pt-BR") == "Portuguese (Brazil)")
check("script", de._lang_name("zh-Hans") == "Chinese (Simplified)")
check("unknown code", de._lang_name("xx") == "XX")

FILTERED = {
    "subtitles": {"en": [{"ext": "vtt"}]},
    "automatic_captions": {
        "en": [{"ext": "vtt"}],                          # duplicate of manual
        "en-orig": [{"ext": "vtt"}],                     # same words as manual
        "fr": [{"ext": "vtt"}],                          # genuine auto track
        "af": [{"ext": "json3", "name": "Afrikaans"}],   # auto-translation
        "live_chat": [{"ext": "json3"}],                 # chat replay
    },
    "language": "en",
}
codes = [(lang["code"], lang["auto"]) for lang in de._subtitle_langs(FILTERED)]
check("manual + originals only", codes == [("en", False), ("fr", True)], codes)

# ─── Playlist payload ────────────────────────────────────────────
print("\n=== playlist payload ===")
de._ydl_run = lambda opts, url, download=False: {
    "title": "My List",
    "entries": [
        {"title": "One", "id": "aaa"},
        {"title": None, "url": "https://www.youtube.com/watch?v=bbb"},
        None,
        {"title": "Three", "id": "ccc"},
    ],
}
eng = de.DownloaderEngine(tempfile.mkdtemp())
payload = eng.get_info("https://www.youtube.com/playlist?list=PLx")
check("type", payload.get("type") == "playlist", payload)
check("count drops empty entries", payload.get("count") == 3, payload)
check("id → watch url",
      payload["entries"][0]["url"] == "https://www.youtube.com/watch?v=aaa")
check("missing title numbered", payload["entries"][1]["title"] == "Video 2")

# ─── Sequential playlist download ────────────────────────────────
print("\n=== playlist download ===")
seen = []
keep_seen = []


def fake_dl(url, format_id=None, progress_callback=None, download_path=None,
            should_cancel=None, subs=None, keep_srt=True):
    seen.append((url, subs))
    keep_seen.append(keep_srt)
    if url.endswith("bbb"):
        return {"error": "boom"}
    return {"status": "ok", "title": url}


eng.download = fake_dl
res = eng.download_playlist("https://www.youtube.com/playlist?list=PLx",
                            subs=["en"], keep_srt=False)
check("downloaded 2", len(res["downloaded"]) == 2, res)
check("failed 1", len(res["failed"]) == 1, res)
check("sequential order",
      [u.rsplit("=", 1)[-1] for u, _ in seen] == ["aaa", "bbb", "ccc"], seen)
check("subs forwarded", all(s == ["en"] for _, s in seen), seen)
check("keep_srt forwarded", all(k is False for k in keep_seen), keep_seen)

seen.clear()
eng.download_playlist("https://www.youtube.com/playlist?list=PLx", only={2})
check("only={2} fetches one",
      [u.rsplit("=", 1)[-1] for u, _ in seen] == ["bbb"], seen)

seen.clear()
res = eng.download_playlist("https://www.youtube.com/playlist?list=PLx",
                            should_cancel=lambda: len(seen) >= 1)
check("cancel stops mid-list", res.get("cancelled") is True and len(seen) == 1, res)

# ─── JS runtime selection (deno bundled, node fallback) ──────────
print("\n=== js runtime ===")
tmp = tempfile.mkdtemp()
fake_deno = os.path.join(tmp, "deno")   # win32 looks for deno.exe
open(fake_deno, "w").close()
sys.frozen = True
sys._MEIPASS = tmp
check("bundled deno preferred", de._get_deno_path() == fake_deno)
opts = de._js_runtime_opts()
check("deno offered with its path",
      opts["js_runtimes"].get("deno") == {"path": fake_deno}, opts)
check("node kept as fallback", opts["js_runtimes"].get("node") == {}, opts)
os.remove(fake_deno)
check("no deno → node only", "deno" not in de._js_runtime_opts()["js_runtimes"])
del sys.frozen
del sys._MEIPASS

# ─── Download speed: HLS first + parallel segments ───────────────
print("\n=== speed ===")
SEL = "bestvideo[height<=720]+bestaudio/best[height<=720]"
check("hls rendition preferred",
      de._hls_first(SEL).startswith(
          "bestvideo[protocol^=m3u8][height<=720]+bestaudio[protocol^=m3u8]/"),
      de._hls_first(SEL))
check("original fallbacks preserved",
      de._hls_first(SEL).endswith("/" + SEL), de._hls_first(SEL))
check("audio-only prefers hls",
      de._hls_first("bestaudio/best") == "bestaudio[protocol^=m3u8]/bestaudio/best",
      de._hls_first("bestaudio/best"))
check("bare format id untouched", de._hls_first("137") == "137")

# Two streams (video, then audio) each report 0-100%: the bar must not fall
# back to 0 when the audio transfer starts.
pcts = []
opts_seen = {}


def grab(opts, url, download=False):
    opts_seen.clear()
    opts_seen.update(opts)
    return None


de._ydl_run = grab
# The playlist section above replaced eng.download with a stub — bind the
# real method back for this check.
eng.download = de.DownloaderEngine.download.__get__(eng, de.DownloaderEngine)
eng.download("https://x/1", format_id=SEL, progress_callback=pcts.append,
             download_path=tmp)
hook = opts_seen["progress_hooks"][0]
hook({"status": "downloading", "total_bytes": 1000, "downloaded_bytes": 980})
hook({"status": "finished"})
hook({"status": "downloading", "total_bytes": 100, "downloaded_bytes": 33})
hook({"status": "downloading", "total_bytes": 100, "downloaded_bytes": 100})
check("bar never goes backwards",
      pcts == sorted(pcts) and pcts[-1] == 100.0, pcts)
check("already rewritten is not doubled",
      de._hls_first("bestvideo[protocol^=m3u8]+bestaudio")
      == "bestvideo[protocol^=m3u8]+bestaudio")

# ─── Subtitle options ────────────────────────────────────────────
print("\n=== subtitle options ===")
captured = {}


def capture(opts, url, download=False):
    captured.clear()
    captured.update(opts)
    return {} if not download else None


de._ydl_run = capture
real_download = de.DownloaderEngine.download.__get__(eng, de.DownloaderEngine)
eng.download = real_download

eng.download("https://x/1", format_id="720", subs=["en"],
             download_path=tmp)
check("writesubtitles", captured.get("writesubtitles") is True)
check("writeautomaticsub", captured.get("writeautomaticsub") is True)
check("langs", captured.get("subtitleslangs") == ["en"])
keys = [pp["key"] for pp in captured.get("postprocessors", [])]
check("convert then embed",
      keys[-2:] == ["FFmpegSubtitlesConvertor", "FFmpegEmbedSubtitle"], keys)
check("embed keeps .srt",
      captured["postprocessors"][-1].get("already_have_subtitle") is True)

eng.download("https://x/1", format_id="audio_only", subs=["en"],
             download_path=tmp)
keys = [pp["key"] for pp in captured.get("postprocessors", [])]
check("mp3 skips embedding", "FFmpegEmbedSubtitle" not in keys, keys)

eng.download("https://x/1", format_id="720", subs=["en", "fr"],
             keep_srt=False, download_path=tmp)
check("several languages at once",
      captured.get("subtitleslangs") == ["en", "fr"],
      captured.get("subtitleslangs"))
check("keep_srt=False lets yt-dlp delete the .srt",
      "already_have_subtitle" not in captured["postprocessors"][-1],
      captured["postprocessors"][-1])

eng.download("https://x/1", format_id="720", subs=["en"],
             keep_srt=True, download_path=tmp)
check("keep_srt=True keeps the .srt",
      captured["postprocessors"][-1].get("already_have_subtitle") is True,
      captured["postprocessors"][-1])

eng.download("https://x/1", format_id="audio_only", subs=["en"],
             keep_srt=False, download_path=tmp)
check("mp3 never embeds regardless of keep_srt",
      "FFmpegEmbedSubtitle" not in
      [pp["key"] for pp in captured.get("postprocessors", [])])

# The GUI always hands over a full selector (see _format_for), never a bare
# height — a bare "720" is a format *id* to yt-dlp and stays untouched.
eng.download("https://x/1", format_id=SEL, download_path=tmp)
check("no subs → no subtitle opts",
      not any("sub" in key for key in captured),
      [key for key in captured if "sub" in key])
check("segments fetched in parallel",
      captured.get("concurrent_fragment_downloads") == de.CONCURRENT_FRAGMENTS,
      captured.get("concurrent_fragment_downloads"))
check("download format prefers hls",
      str(captured.get("format", "")).startswith("bestvideo[protocol^=m3u8]"),
      captured.get("format"))

# 'all' must be resolved, never handed to yt-dlp as-is
probe = {
    "subtitles": {"en": [{"ext": "vtt"}]},
    "automatic_captions": {
        "fr": [{"ext": "vtt"}],
        "af": [{"ext": "json3", "name": "Afrikaans"}],
    },
    "language": "en",
}
order = []


def probe_then_download(opts, url, download=False):
    order.append(download)
    if download:
        captured.clear()
        captured.update(opts)
        return None
    return probe


de._ydl_run = probe_then_download
eng.download("https://x/1", format_id="720", subs=["all"], download_path=tmp)
check("all → extracts first", order[:2] == [False, True], order)
check("all → explicit codes", captured.get("subtitleslangs") == ["en", "fr"],
      captured.get("subtitleslangs"))

print()
if FAILS:
    print(f"FAILED ({len(FAILS)}): {FAILS}")
    sys.exit(1)
print("ALL CHECKS PASSED")
