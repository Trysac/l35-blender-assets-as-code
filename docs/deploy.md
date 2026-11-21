# Deploy and distribution

| Target | How | Needs |
|---|---|---|
| Gallery on Cloudflare Pages (`lowpoly.<domain>`) | `make deploy` | `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID`, `PORTFOLIO_DOMAIN` |
| Release zips | `make release` → `dist/release/` + `SHA256SUMS.txt`; upload to a GitHub Release | Miguel (repository private) |
| itch.io (price 0) | upload the four zips | Miguel's account |
| Fab, Unity Asset Store (free listings) | publisher accounts of R27-P09 / R27-P01 | Miguel |
