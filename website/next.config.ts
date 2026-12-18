import type { NextConfig } from "next";

/**
 * Static export: the whole site becomes plain HTML/CSS/JS in `out/`, so it
 * can live on GitHub Pages, Cloudflare Pages or any dumb file host — no
 * server, no runtime, nothing to keep alive.
 */
const nextConfig: NextConfig = {
  output: "export",
  images: { unoptimized: true },
  trailingSlash: true,
  // GitHub Pages project sites live under /<repo>/, custom domains at the
  // root. One env var covers both; see lib/site.ts for the matching helper.
  basePath: process.env.NEXT_PUBLIC_BASE_PATH || undefined,
};

export default nextConfig;
