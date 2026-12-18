import Reveal from "@/components/Reveal";
import DownloadCards from "@/components/DownloadCards";
import { site } from "@/lib/site";

/* Small helper set: every icon is inline SVG, so the page ships zero images. */
const icons = {
  subtitles: (
    <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" aria-hidden>
      <rect x="3" y="5" width="18" height="14" rx="3" />
      <path d="M7 14h4M14 14h3M7 10h10" />
    </svg>
  ),
  keep: (
    <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden>
      <path d="M4 7h9l2 2h5v9a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2z" />
      <path d="M9 16l2 2 4-4" />
    </svg>
  ),
  playlist: (
    <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" aria-hidden>
      <path d="M4 7h11M4 12h11M4 17h7" />
      <path d="M17 14l4 3-4 3z" fill="currentColor" stroke="none" />
    </svg>
  ),
  bolt: (
    <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden>
      <path d="M13 2L5 14h6l-1 8 8-12h-6l1-8z" />
    </svg>
  ),
  tabs: (
    <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" aria-hidden>
      <rect x="3" y="6" width="12" height="12" rx="2" />
      <path d="M8 3h11a2 2 0 0 1 2 2v11" />
    </svg>
  ),
  folder: (
    <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden>
      <path d="M3 6a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6z" />
    </svg>
  ),
  github: (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden>
      <path d="M12 2a10 10 0 0 0-3.16 19.49c.5.09.68-.22.68-.48v-1.7c-2.78.6-3.37-1.34-3.37-1.34-.45-1.16-1.11-1.47-1.11-1.47-.91-.62.07-.61.07-.61 1 .07 1.53 1.03 1.53 1.03.9 1.53 2.36 1.09 2.94.83.09-.65.35-1.09.63-1.34-2.22-.25-4.56-1.11-4.56-4.95 0-1.09.39-1.98 1.03-2.68-.1-.25-.45-1.27.1-2.65 0 0 .84-.27 2.75 1.02a9.5 9.5 0 0 1 5 0c1.91-1.29 2.75-1.02 2.75-1.02.55 1.38.2 2.4.1 2.65.64.7 1.03 1.59 1.03 2.68 0 3.85-2.34 4.7-4.57 4.95.36.31.68.92.68 1.85v2.74c0 .27.18.58.69.48A10 10 0 0 0 12 2z" />
    </svg>
  ),
};

const features = [
  {
    icon: icons.subtitles,
    title: "Several subtitles, one file",
    body: "Tick English, German, French — each becomes its own soft subtitle track inside the video. Switch them in VLC, mpv or any player, no re-encoding.",
  },
  {
    icon: icons.keep,
    title: "Keep or drop the .srt",
    body: "Embedded-only, or embedded plus the .srt files beside the video? A single switch decides, and the choice sticks for the session.",
  },
  {
    icon: icons.playlist,
    title: "Whole playlists",
    body: "Paste a playlist, tick the episodes you want with their sizes and a running total, then walk away. One bad video never aborts the run.",
  },
  {
    icon: icons.bolt,
    title: "Line-speed transfers",
    body: "YouTube caps each connection. BanKai pulls 16 parallel segments over HLS — measured 8.4 MB/s where a single stream managed 0.3.",
  },
  {
    icon: icons.tabs,
    title: "Tabs, in parallel",
    body: "Download a video while a playlist grinds along in another tab. Each keeps its own progress, cancel button and completion card.",
  },
  {
    icon: icons.folder,
    title: "A folder picker that remembers",
    body: "Quick places, your recent folders and a paste-able path bar — in the app's own theme, not the grey system dialog.",
  },
];

const faq = [
  {
    q: "Is it really free?",
    a: "Yes. BanKai is open source, has no ads, no accounts and no telemetry. The code is on GitHub under the same account that publishes the builds.",
  },
  {
    q: "Windows says the app is unsafe — is that expected?",
    a: "The executable is not code-signed, so SmartScreen shows a warning the first time. Choose More info → Run anyway, or build it yourself from source.",
  },
  {
    q: "Where do my downloads go?",
    a: "~/Downloads by default. The SAVE TO row changes it for every tab, the choice is remembered between launches, and the folder picker keeps your recent ones one click away.",
  },
  {
    q: "Do I need ffmpeg or Node installed?",
    a: "No. The Windows build bundles ffmpeg and deno, so subtitle embedding, merging and YouTube's signature challenge all work on a bare machine. On Linux, install ffmpeg and python3-tk.",
  },
  {
    q: "Is there a phone app?",
    a: "Yes — a native Android 10+ app (Kotlin + Jetpack Compose) in the same dark cyan/pink theme: paste a link, pick up to 4K, download with a foreground service and keep a local history. It is a direct 5 MB signed APK; because it does not come from the Play Store, Android shows the usual 'unknown app' prompt on first install.",
  },
];

export default function Home() {
  return (
    <>
      {/* Ambient decoration */}
      <div className="aura" aria-hidden />
      <div className="grid" aria-hidden />

      <header className="nav">
        <div className="container nav-inner">
          <a className="brand" href="#top">
            <img src="/icon.png" alt="" width={28} height={28} />
            {site.name}
          </a>
          <nav className="nav-links">
            <a href="#downloads">Download</a>
            <a href="#features">Features</a>
            <a href="#speed">Speed</a>
            <a href="#faq">FAQ</a>
          </nav>
          <div className="nav-cta">
            <a className="btn btn-sm btn-ghost" href={site.repo}>
              {icons.github} GitHub
            </a>
            <a className="btn btn-sm btn-primary" href="#downloads">
              Get the app
            </a>
          </div>
        </div>
      </header>

      <main id="top">
        {/* ── Hero ─────────────────────────────────────────── */}
        <section className="hero">
          <div className="container hero-grid">
            <div>
              <span className="badge">
                <span className="dot" />
                {site.version} · free &amp; open source
              </span>

              <h1>
                Every video you love,
                <br />
                downloaded <span className="grad">beautifully</span>.
              </h1>

              <p className="lead">
                A dark-glass desktop downloader for YouTube. Batch playlists,
                embed several subtitle languages in one pass, and pull files at
                the speed your line actually has.
              </p>

              <div className="hero-actions">
                <a className="btn btn-primary" href="#downloads">
                  Download for your system
                </a>
                <a className="btn btn-ghost" href={site.repo}>
                  {icons.github} View source
                </a>
              </div>

              <div className="hero-note">
                <span><i className="tick">✓</i> Windows · Linux · Android</span>
                <span><i className="tick">✓</i> ffmpeg + deno bundled</span>
                <span><i className="tick">✓</i> no ads, no accounts</span>
              </div>
            </div>

            {/* Pure-CSS replica of the app window — no screenshots to age */}
            <div className="mock" aria-hidden>
              <div className="mock-bar">
                <i /><i /><i />
                <span className="mock-brand">BANKAI</span>
                <span className="mock-tab">Tab 1</span>
              </div>
              <div className="mock-body">
                <div className="mock-url">
                  <span>https://youtube.com/watch?v=…</span>
                  <span className="caret" />
                  <span className="mock-go">→</span>
                </div>
                <div className="mock-card">
                  <div className="mock-thumb">
                    <div className="mock-play"><span /></div>
                  </div>
                  <div className="mock-lines">
                    <b />
                    <b />
                  </div>
                  <div className="mock-row">
                    <span className="mock-pill">1080p · HLS</span>
                    <span className="mock-pill">English + 2</span>
                    <span className="mock-dl">Download</span>
                  </div>
                  <div className="mock-subs">
                    <span className="mock-tag">English</span>
                    <span className="mock-tag">Deutsch</span>
                    <span className="mock-tag">Français</span>
                  </div>
                  <div className="mock-progress"><span /></div>
                  <div className="mock-meta">
                    <span>72% · 8.4 MB/s</span>
                    <span>0:14 left</span>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div className="container strip">
            <span className="pill">Multi-language subtitles</span>
            <span className="pill">Playlist batching</span>
            <span className="pill">16 parallel segments</span>
            <span className="pill">Themed folder picker</span>
            <span className="pill">Download history</span>
            <span className="pill">MP3 extraction</span>
          </div>
        </section>

        {/* ── Downloads ────────────────────────────────────── */}
        <section className="section" id="downloads">
          <div className="container">
            <Reveal>
              <div className="section-head">
                <span className="eyebrow">Get the app</span>
                <h2>One download, nothing else to install</h2>
                <p>
                  Pick your platform. Desktop builds are produced by CI from
                  the tagged source; Android is the release-signed APK from
                  the same codebase.
                </p>
              </div>
            </Reveal>

            <Reveal>
              <DownloadCards />
            </Reveal>

            <Reveal>
              <p className="speed-foot" style={{ marginTop: 22 }}>
                Older builds live on the{" "}
                <a href={site.releases} style={{ color: "var(--cyan)" }}>
                  releases page
                </a>
                . Android is a direct 5 MB APK, updated alongside the desktop
                builds.
              </p>
            </Reveal>
          </div>
        </section>

        {/* ── Features ─────────────────────────────────────── */}
        <section className="section" id="features">
          <div className="container">
            <Reveal>
              <div className="section-head">
                <span className="eyebrow">What it does</span>
                <h2>Small app, obsessive details</h2>
                <p>
                  Everything here exists because downloading a video properly
                  is more than a URL field and a progress bar.
                </p>
              </div>
            </Reveal>

            <Reveal stagger>
              <div className="features">
                {features.map((f) => (
                  <article className="feature" key={f.title}>
                    <div className="ico">{f.icon}</div>
                    <h3>{f.title}</h3>
                    <p>{f.body}</p>
                  </article>
                ))}
              </div>
            </Reveal>
          </div>
        </section>

        {/* ── Speed ────────────────────────────────────────── */}
        <section className="section" id="speed">
          <div className="container">
            <Reveal>
              <div className="section-head">
                <span className="eyebrow">Speed</span>
                <h2>The cap was per connection, not per line</h2>
                <p>
                  YouTube throttles each TCP stream. Pulling sixteen HLS
                  segments at once turns that ceiling into a suggestion — same
                  file, same quality, measured on a 15 Mbit line.
                </p>
              </div>
            </Reveal>

            <Reveal stagger>
              <div className="speed-wrap">
                <div className="speed-card">
                  <div className="speed-label">Single connection</div>
                  <div className="speed-value">0.3 MB/s</div>
                  <div className="bar slow"><span /></div>
                  <p className="speed-foot">
                    What a plain yt-dlp download of the same 1080p file
                    managed. It looks stuck because it is.
                  </p>
                </div>
                <div className="speed-card win">
                  <div className="speed-label">BanKai · 16 segments</div>
                  <div className="speed-value">8.4 MB/s</div>
                  <div className="bar fast"><span /></div>
                  <p className="speed-foot">
                    149 MB in 20 seconds. The link was saturated, not the app.
                  </p>
                </div>
              </div>
            </Reveal>
          </div>
        </section>

        {/* ── FAQ ──────────────────────────────────────────── */}
        <section className="section" id="faq">
          <div className="container">
            <Reveal>
              <div className="section-head">
                <span className="eyebrow">FAQ</span>
                <h2>Fair questions</h2>
              </div>
            </Reveal>

            <Reveal>
              <div className="faq">
                {faq.map((item) => (
                  <details className="qa" key={item.q}>
                    <summary>{item.q}</summary>
                    <p>{item.a}</p>
                  </details>
                ))}
              </div>
            </Reveal>
          </div>
        </section>
      </main>

      <footer className="footer">
        <div className="container footer-inner">
          <a className="brand" href="#top" style={{ fontSize: 15 }}>
            <img src="/icon.png" alt="" width={24} height={24} />
            {site.fullName}
          </a>
          <span>
            Made by {site.author} · © {site.year}. All rights reserved.
          </span>
          <div className="footer-links">
            <a href={site.repo}>GitHub</a>
            <a href={site.issues}>Issues</a>
            <a href={site.releases}>Releases</a>
          </div>
        </div>
      </footer>
    </>
  );
}
