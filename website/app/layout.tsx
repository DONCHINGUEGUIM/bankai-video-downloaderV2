import type { Metadata, Viewport } from "next";
import "./globals.css";
import { asset, site } from "@/lib/site";

export const metadata: Metadata = {
  title: `${site.fullName} — fast, multi-subtitle YouTube downloads`,
  description:
    "A dark-glass desktop downloader for YouTube: batch playlists, embed several subtitle languages at once, and download at your line speed. Free and open source.",
  // Explicit icon path (not app/icon.png) so it follows BASE_PATH on GitHub
  // Pages project sites instead of pointing at the domain root.
  icons: { icon: asset("/icon.png"), apple: asset("/icon.png") },
  openGraph: {
    title: site.fullName,
    description:
      "Batch playlists, multi-language subtitles, line-speed downloads. Free and open source.",
    type: "website",
  },
};

export const viewport: Viewport = {
  themeColor: "#06060E",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <head>
        {/* Runtime font fetch: keeps the build offline-proof while still
            looking sharp. Swap for next/font if the site ever needs to work
            with zero external requests. */}
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link
          rel="preconnect"
          href="https://fonts.gstatic.com"
          crossOrigin="anonymous"
        />
        <link
          href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Space+Grotesk:wght@500;600;700&display=swap"
          rel="stylesheet"
        />
      </head>
      <body>{children}</body>
    </html>
  );
}
