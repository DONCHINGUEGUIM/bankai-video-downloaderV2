# BanKai — landing page

Static Next.js site for **BanKai Downloader**. It uses the same palette as the
desktop app (`Theme` in `../app.py`), so the site and the product look like one
thing.

## Run it

```bash
npm install
npm run dev      # http://localhost:3000
```

## Build it

```bash
npm run build
```

`next.config.ts` sets `output: "export"`, so the result is plain files in
`out/` — no Node process needed in production. Upload that folder to any static
host (GitHub Pages, Cloudflare Pages, Netlify, an nginx directory…).

## Where things live

| File | Purpose |
| --- | --- |
| `lib/site.ts` | Repo URL, release asset names, sizes, version. **Edit download links here.** |
| `app/page.tsx` | All sections: hero, downloads, features, speed, FAQ, footer |
| `app/globals.css` | The whole design system — tokens, animations, layout |
| `components/DownloadCards.tsx` | Platform cards + OS detection + copy button |
| `components/Reveal.tsx` | Scroll-in animation (one `IntersectionObserver`) |

No CSS framework, no animation library, no image assets beyond `icon.png`:
the app-window mock in the hero is pure CSS, and every icon is inline SVG.

## Deploying

The site is published to **Cloudflare Pages** as `bankai-downloader.pages.dev`
(and the custom domain **`ytbankai.kost7.store`**, DNS in the same Cloudflare
account: CNAME `ytbankai` → `bankai-downloader.pages.dev`, proxied).
`.github/workflows/deploy-site.yml` builds and uploads `out/` on every push
that touches `website/`. Two repository secrets are needed — see the header
of that workflow.

First-time manual deploy, no CI involved:

```bash
npx wrangler login                     # one browser click
npx wrangler pages project create bankai-downloader --production-branch main
npx wrangler pages deploy out --project-name=bankai-downloader
```

To attach a custom domain (e.g. `bankai.example.com`), add the domain in the
Pages project settings. Because Pages serves project sites from the domain
root, no rebuild or base-path change is required — `NEXT_PUBLIC_BASE_PATH`
stays unset.

GitHub Pages is the alternative host: set
`NEXT_PUBLIC_BASE_PATH=/bankai-video-downloaderV2` at build time there, since
project sites live under `https://<user>.github.io/<repo>/`.


## Download links

Both buttons point at the newest GitHub release, so they start working as soon
as a tag is pushed:

```
https://github.com/DONCHINGUEGUIM/bankai-video-downloaderV2/releases/latest/download/<file>
```

| Platform | Expected asset |
| --- | --- |
| Windows | `BanKaiDownloader-windows-x64.zip` (built by CI) |
| Linux | `BanKaiDownloader-linux-x64.tar.gz` (built by CI) |
| Android | `BanKaiDownloader-android.apk` (release-signed build from the private `bankai-android-downloader` repo, attached by hand) |

Android is a direct APK: keep the filename fixed so the `/releases/latest/`
URL never needs changing. To publish a new build:

```bash
cp app/build/outputs/apk/release/app-release.apk /tmp/BanKaiDownloader-android.apk
gh release upload <tag> /tmp/BanKaiDownloader-android.apk --clobber
```
