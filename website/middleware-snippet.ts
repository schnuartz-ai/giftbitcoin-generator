/**
 * Strict headers for the offline gift voucher generator (Next.js middleware).
 *
 * Integration notes for next-clavastack:
 * - Import or paste `applyGiftGeneratorHeaders` into `src/middleware.ts`.
 * - Call it on the English rewrite response for `/gift-bitcoin-lightning/generator`
 *   and on the response returned by `intlMiddleware(request)` for
 *   `/de/bitcoin-lightning-verschenken/generator`.
 * - Do not apply these headers to the landing pages, only to the generator.
 * - OpenNext merges next.config `headers()` with middleware headers by
 *   concatenation, which would produce invalid duplicates (e.g.
 *   `X-Frame-Options: DENY, SAMEORIGIN`). Keep `X-Frame-Options`,
 *   `Referrer-Policy` and `Permissions-Policy` out of the global
 *   `next.config.mjs` rule and set the site defaults in middleware instead;
 *   the generator then overrides them with single strict values.
 * - Add the service worker header rules from `next.config.mjs` (headers()) for
 *   `/gift-bitcoin-lightning/sw.js` and `/de/bitcoin-lightning-verschenken/sw.js`:
 *   `Service-Worker-Allowed`, a minimal SW CSP and `Cache-Control: no-cache`.
 */
import type { NextResponse } from "next/server";

const isDev = process.env.NODE_ENV !== "production";

export function applyGiftGeneratorHeaders(response: NextResponse) {
  const csp = [
    "default-src 'none'",
    `script-src 'self' 'unsafe-inline'${isDev ? " 'unsafe-eval'" : ""}`,
    "style-src 'self' 'unsafe-inline'",
    "img-src 'self' blob: data:",
    "font-src 'self'",
    "media-src 'self'",
    "worker-src 'self'",
    `connect-src 'self'${isDev ? " ws: wss:" : ""}`,
    "object-src 'none'",
    "base-uri 'self'",
    "form-action 'none'",
    "frame-src 'none'",
    "frame-ancestors 'none'",
    "manifest-src 'self'",
    "upgrade-insecure-requests",
  ].join("; ");

  response.headers.set("Content-Security-Policy", csp);
  response.headers.set("Referrer-Policy", "no-referrer");
  response.headers.set("X-Frame-Options", "DENY");
  response.headers.set("X-Content-Type-Options", "nosniff");
  response.headers.set("Cross-Origin-Resource-Policy", "same-origin");
  response.headers.set("Cache-Control", "no-store, max-age=0");
  response.headers.set(
    "Permissions-Policy",
    "camera=(), microphone=(), geolocation=(), payment=()",
  );
  return response;
}
