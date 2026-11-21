# ADR-0009 — Gallery on Cloudflare Pages at `lowpoly.<PORTFOLIO_DOMAIN>` · `revisable-por-miguel`

- Status: accepted (revisable-por-miguel) · Date: 2026-11-21

## Context
The sheet said GitHub Pages; the protocol says Cloudflare Pages on the single portfolio domain. L35
has no subdomain in its sheet.

## Decision
Pages project `lowpoly-sampler`, subdomain `lowpoly`. `make deploy` stops without the Cloudflare
variables. Security headers in `site/public/_headers`.

## Consequences
Static, USD 0; Miguel can rename the subdomain.
