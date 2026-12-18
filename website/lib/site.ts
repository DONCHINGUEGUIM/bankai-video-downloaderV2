/**
 * One place for every outbound link and the numbers shown on the page.
 * Changing the repo or the asset names here updates the whole site.
 */

const REPO = "https://github.com/DONCHINGUEGUIM/bankai-video-downloaderV2";
const LATEST = `${REPO}/releases/latest`;

/**
 * Base path for GitHub Pages *project* sites, where the site is served from
 * https://<user>.github.io/<repo>/ instead of the domain root.
 *
 * Set at build time, e.g. `NEXT_PUBLIC_BASE_PATH=/bankai-video-downloaderV2`.
 * Leave it empty (or unset) when the site is served from a custom domain such
 * as bankai.example.com — that is the plan, so both are supported.
 *
 * It must match `basePath` in next.config.ts; Next does not read this value
 * itself, so next.config.ts reads the same variable.
 */
export const basePath = process.env.NEXT_PUBLIC_BASE_PATH ?? "";

/** Prefix a file in `public/` with the base path. */
export const asset = (path: string) => `${basePath}${path}`;

export const site = {
  name: "BanKai",
  fullName: "BanKai Downloader",
  tagline: "Download YouTube, beautifully.",
  repo: REPO,
  issues: `${REPO}/issues`,
  releases: LATEST,
  version: "v2.0",
  author: "Herun",
  year: 2026,
  // Assets attached to the newest release. The Windows and Linux files are
  // produced by the CI jobs in build-windows.yml; the Android APK is the
  // release-signed build from the private bankai-android-downloader repo,
  // uploaded by hand under this fixed name.
  downloads: {
    windows: {
      file: "BanKaiDownloader-windows-x64.zip",
      url: `${LATEST}/download/BanKaiDownloader-windows-x64.zip`,
      size: "138 MB",
      meta: "Windows 10 / 11 · 64-bit",
    },
    linux: {
      file: "BanKaiDownloader-linux-x64.tar.gz",
      url: `${LATEST}/download/BanKaiDownloader-linux-x64.tar.gz`,
      size: "~135 MB",
      meta: "Linux · x86_64 · glibc",
    },
    android: {
      file: "BanKaiDownloader-android.apk",
      url: `${LATEST}/download/BanKaiDownloader-android.apk`,
      size: "5 MB",
      meta: "Android 10+ · universal",
    },
  },
} as const;
