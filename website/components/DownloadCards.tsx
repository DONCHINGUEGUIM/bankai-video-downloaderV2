"use client";

import { useEffect, useState, type MouseEvent } from "react";
import { site } from "@/lib/site";

type Platform = "windows" | "linux" | "android";

/**
 * Platform detection for the "Recommended for your system" badge.
 *
 * Runs after mount so server and client HTML match (no hydration warning),
 * and stays best-effort: an unknown user agent simply gets no badge.
 */
function detect(): Platform {
  const ua = navigator.userAgent.toLowerCase();
  if (ua.includes("android")) return "android";
  if (ua.includes("win")) return "windows";
  if (ua.includes("linux") || ua.includes("x11")) return "linux";
  return "windows";
}

/** Cursor-following glow for the download cards (pure CSS variables). */
function track(event: MouseEvent<HTMLDivElement>) {
  const el = event.currentTarget;
  const rect = el.getBoundingClientRect();
  el.style.setProperty("--mx", `${event.clientX - rect.left}px`);
  el.style.setProperty("--my", `${event.clientY - rect.top}px`);
}

function WindowsIcon() {
  return (
    <svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor" aria-hidden>
      <path d="M3 5.6l7.3-1v7.1H3V5.6zm8.6-1.2L21 3v8.7h-9.4V4.4zM3 12.9h7.3V20L3 18.4v-5.5zm8.6 0H21V21l-9.4-1.3v-6.8z" />
    </svg>
  );
}

function LinuxIcon() {
  return (
    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden>
      <path d="M12 3c-2.2 0-3.5 1.6-3.5 3.7 0 1.3-.4 2-1.2 3.1C6.2 11.3 5 13 5 15.2 5 18.4 8 21 12 21s7-2.6 7-5.8c0-2.2-1.2-3.9-2.3-5.4-.8-1.1-1.2-1.8-1.2-3.1C15.5 4.6 14.2 3 12 3z" />
      <circle cx="10.4" cy="7.3" r=".9" fill="currentColor" stroke="none" />
      <circle cx="13.6" cy="7.3" r=".9" fill="currentColor" stroke="none" />
      <path d="M11 9.6c.4.5 1.6.5 2 0" />
    </svg>
  );
}

function AndroidIcon() {
  return (
    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" aria-hidden>
      <path d="M5 17v-4a7 7 0 0 1 14 0v4" />
      <path d="M5 17a7 7 0 0 0 14 0" />
      <path d="M7.5 6.5L6 4.2M16.5 6.5L18 4.2" />
      <circle cx="9.5" cy="10.5" r=".8" fill="currentColor" stroke="none" />
      <circle cx="14.5" cy="10.5" r=".8" fill="currentColor" stroke="none" />
    </svg>
  );
}

function Arrow() {
  return (
    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" aria-hidden>
      <path d="M12 4v12M6 12l6 6 6-6" />
      <path d="M5 21h14" />
    </svg>
  );
}

export default function DownloadCards() {
  const [os, setOs] = useState<Platform | null>(null);
  const [copied, setCopied] = useState(false);

  useEffect(() => setOs(detect()), []);

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(
        `git clone ${site.repo}.git && cd bankai-video-downloaderV2 && ./run.sh`,
      );
      setCopied(true);
      window.setTimeout(() => setCopied(false), 1800);
    } catch {
      // Clipboard blocked (http, permissions) — the command stays readable
      setCopied(false);
    }
  };

  const windows = site.downloads.windows;
  const linux = site.downloads.linux;
  const android = site.downloads.android;

  return (
    <div className="dl-grid">
      {/* ── Windows ── */}
      <div
        className={`dl-card ${os === "windows" ? "is-primary" : ""}`}
        onMouseMove={track}
      >
        <div className="dl-top">
          <div className="dl-icon"><WindowsIcon /></div>
          <div>
            <div className="dl-name">Windows</div>
            <div className="dl-meta">{windows.meta}</div>
          </div>
          {os === "windows" ? (
            <span className="dl-badge">Yours</span>
          ) : (
            <span className="dl-badge">Portable</span>
          )}
        </div>
        <div className="dl-file">{windows.file}</div>
        <p className="dl-note">
          Unzip and run. ffmpeg and the JS runtime ship inside — no installer,
          no admin rights, no Node.
        </p>
        <a className="btn btn-primary" href={windows.url}>
          <Arrow /> Download {windows.size}
        </a>
      </div>

      {/* ── Linux ── */}
      <div
        className={`dl-card ${os === "linux" ? "is-primary" : ""}`}
        onMouseMove={track}
      >
        <div className="dl-top">
          <div className="dl-icon"><LinuxIcon /></div>
          <div>
            <div className="dl-name">Linux</div>
            <div className="dl-meta">{linux.meta}</div>
          </div>
          {os === "linux" ? (
            <span className="dl-badge">Yours</span>
          ) : (
            <span className="dl-badge">tar.gz</span>
          )}
        </div>
        <div className="dl-file">{linux.file}</div>
        <p className="dl-note">
          Needs <code>ffmpeg</code> and <code>python3-tk</code> from your
          package manager. No tarball yet? Run it from source:
        </p>
        <div className="code">
          <span>git clone … &amp;&amp; ./run.sh</span>
          <button onClick={copy} aria-label="Copy the source command">
            {copied ? "copied ✓" : "copy"}
          </button>
        </div>
        <a className="btn" href={linux.url}>
          <Arrow /> Download {linux.size}
        </a>
      </div>

      {/* ── Android ── */}
      <div
        className={`dl-card ${os === "android" ? "is-primary" : ""}`}
        onMouseMove={track}
      >
        <div className="dl-top">
          <div className="dl-icon"><AndroidIcon /></div>
          <div>
            <div className="dl-name">Android</div>
            <div className="dl-meta">{android.meta}</div>
          </div>
          {os === "android" ? (
            <span className="dl-badge">Yours</span>
          ) : (
            <span className="dl-badge">APK</span>
          )}
        </div>
        <div className="dl-file">{android.file}</div>
        <p className="dl-note">
          Paste a link, pick up to 4K and let it download in the background.
          Signed build, installs directly — Android warns once about apps from
          outside the Play Store.
        </p>
        <a
          className={`btn ${os === "android" ? "btn-primary" : ""}`}
          href={android.url}
        >
          <Arrow /> Download {android.size}
        </a>
      </div>
    </div>
  );
}
