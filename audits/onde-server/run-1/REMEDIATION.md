# Remediation status: onde-server run 1

**As of:** 2026-12-04, 21:30 UTC.

The findings in `findings.json`, `REPORT.md` and `FINDINGS-DETAIL.md` describe the audited commit `e794c3a`. Those files are left unchanged; this file records what has been fixed since then and where each fix is live.

## Deployments

| Deployment | Serves | Live commit | Branch |
|---|---|---|---|
| Coolify `onde-server-api` | `https://api.ondeassistir.tv` (workers off) | `2acefb1` | `claude/merge-vultr-coolify-into-production` |
| Render `onde-server` | `https://onde-server.onrender.com`: Android app, admin panel, all background workers | `2f11071` | `demian/youthful-cannon-tbmetc` |
| Cloudflare Pages `onde-admin` | `https://dashboard.ondeassistir.tv`, behind Cloudflare Access | `e493f20` (onde-futebol-admin) | `ccr-54dccd37-v038vt` |

The Coolify commits come in this order:
1. `57cb70e`: the audit fixes
2. `f21c274`: admin routes accept the admin's token
3. `7514161`: CORS for dashboard.ondeassistir.tv
4. `3a31e0f`: admin tools
5. `038073d`: CORS for the Pages admin
6. `2acefb1`: own sign-in part 2, from the migration session

Render runs a **partial port** on top of its older base `5060b67`:
1. `3dddd71`: closes `/cloudflare`, `/admin/standings` and `/api/social`
2. `6cded44`: admin token check
3. `b0fe8f0`: CORS for the dashboard
4. `cd210bb`: admin tools
5. `2f11071`: CORS for the Pages admin

The rest of `57cb70e` was **not** ported to Render. Render is planned to be retired around 16 Dec, once the workers move to Coolify.

## Confirmed findings

Status per deployment: **Fixed**, **Admin-only** (anonymous access is closed and the remaining risk needs an admin session), or **Open**.

| ID | Sev | Finding (short) | Fix | Coolify | Render |
|---|---|---|---|---|---|
| C1 | high | Unauthenticated `/cloudflare` mount | Mount gated (Coolify) or removed (Render) | Fixed | Fixed |
| C2 | medium | Unverified email captures a later verified sign-in | SQL `03_sign_in_hardening` (applied to the Supabase cloud project; part 2's SQL 02 is built on it) | Fixed (database is shared) | Fixed |
| C3 | medium | Anonymous Anthropic generations on `/api/social` | `/api/social` requires an admin token. The cap on match ids is not added | Admin-only | Admin-only |
| C4 | medium | `/api/social/*` has no authentication | Same gate | Fixed | Fixed |
| C5 | medium | `/trophies` makes one paid call per id | Numeric, de-duplicated, at most 20 ids, rate limit per client | Fixed | **Open** |
| C6 | medium | Reel narration spends ElevenLabs credits; raw `voice_id` | Admin gate; text capped; `voice_id` validated and encoded | Fixed | Admin-only (no cap or validation) |
| C7 | medium | `slide_urls` download has no cap and holds the reel lock | Admin gate; 20 s timeout, 15 MB cap; lock always released | Fixed | Admin-only |
| C8 | medium | SSRF through `slide_urls` | Admin gate; only our R2 `social-media/` prefix allowed | Fixed | Admin-only (no origin allow-list) |
| C9 | medium | `match-videos?refresh=true` burns YouTube quota | Canonical region list; refresh needed Basic Auth, which is now removed, so refresh is off | Fixed | **Open** |
| C10 | low | `/register-fcm-token` binds any token to any user | If a token is sent, its user must match `user_id`. Tokenless requests are still accepted until `DEVICE_ROUTES_REQUIRE_AUTH=true` (waiting for the app) | Partly fixed | **Open** |
| C11 | low | Filmes cache poisoning through cache keys | JSON-encoded cache keys | Fixed | **Open** |
| C12 | low | `current=true` overwrites the shared `rounds_cache` row | Validation; `current` answers kept only in memory; public `ttl=0` ignored | Fixed | **Open** |
| C13 | low | Team subscriptions trust the `user_id` sent in the request | User taken from the token; a mismatch gets 403 | Fixed | **Open** |
| C14 | low | Anonymous list and purge of the standings and rounds caches | Both admin routes gated | Fixed | Partly fixed (`/admin/standings` gated; `/fixtures-rounds/admin` **open**) |

## Needs-validation items

| ID | Item (short) | Status |
|---|---|---|
| N1–N3 | `summary-preview` / `template-preview` reach the Pillow sidecar | Admin-only on both servers (the `/api/social` gate). No size, path or byte caps were added |
| N4 | Shared Basic Auth credential in the admin's JavaScript | **Resolved.** `HTTP_USER`/`HTTP_PASS` were removed from both servers, and admin routes take the admin's token. The admin is behind Cloudflare Access, and its bundle carries no server keys |
| N5 | Campaign scheduler doesn't re-check the content or author of stored campaigns | Not addressed |
| N6 | Sign-in issues sessions to soft-deleted accounts | Fixed in SQL 03 (`user_deleted`) |
| N7 | `/auth/logout` leaves a carried-over Supabase refresh token usable | Not checked. Own sign-in part 2 (`2acefb1`, migration session) changed this area |
| N8 | Reel encoder `/compose` is open when `REEL_ENCODER_TOKEN` is unset | Not addressed. Check that the token is set on the encoder |
| N9 | Dot segments in `imageId` | Fixed on Coolify (validated and encoded). Admin-only on Render |
| N10 | `/app/heartbeat` accepts any `user_id` | Same as C10 on Coolify. **Open** on Render |
| N11 | No-op `ensureAdmin` in fixtures | Fixed on Coolify. **Open** on Render |
| N12 | `/auth` rate limit keyed on a caller-sent `cf-connecting-ip` | Fixed on Coolify: last `X-Forwarded-For` hop; CF header trusted only with `TRUST_CF_CONNECTING_IP=true` |
| N13 | Anonymous API-Football proxy routes with no limit | Not addressed (only `/trophies` got a limit) |
| N14 | Anonymous `/api/tennis/tournament/:id` spends the tennis quota | Not addressed |
| N15 | Wiki-to-main table copy relies on per-table RLS | Not addressed |

## Exposure found during deployment, and its remediation

- **The admin panel bundle shipped secrets.** It was a public Render static site, and every `VITE_` variable was inlined. Fixes:
  - `env.js` now uses static lookups, so unused variables are no longer inlined (`23a2f83`).
  - The Basic pair was removed (`894b7c2`).
  - R2 uploads and API-Football calls moved to the server's `/admin/tools` routes (`e493f20`).
  - The admin moved to Cloudflare Pages behind Access, allowing only the 2 `admin_users` emails.
  - The old Render static site is **suspended**; deleting it is pending.
- **Keys rotated by the owner:**
  - `HTTP_USER`/`HTTP_PASS`: rotated, then removed.
  - API-Football key: new key on Render and on 7 Coolify apps through one environment shared variable; the old key is **revoked**.
  - R2 token: new token on Render and the R2 Coolify apps, mostly through shared variables; the old token is **deleted**.
- **Still to rotate (recommended):** `COOLIFY_API_TOKEN`, `RENDER_API_KEY` and `API_SECRET_KEY`. They sat in the static site's settings without a `VITE_` prefix, so they were probably not in the bundle. Also the Cloudflare API token, Firebase server key and tennis API key, which shipped in the bundle before `23a2f83`.

## Open follow-ups

1. **Render:** either port the rest of `57cb70e`, or retire Render (planned around 16 Dec). Until then C5, C9, C10, C11, C12, C13, C14 (`/fixtures-rounds/admin`), N10 and N11 stay open there.
2. Set `DEVICE_ROUTES_REQUIRE_AUTH=true` once the Android app sends tokens. This closes C10 and N10.
3. Put Cloudflare's proxy in front of `api.ondeassistir.tv` after the 8 Dec database switch (a reminder is scheduled for 9 Dec); then consider `TRUST_CF_CONNECTING_IP`.
4. N5, N7, N8, N13, N14 and N15, plus the C3 cap on match ids.
5. Narrow `COOLIFY_API_TOKEN`'s permissions.
6. `match-videos?refresh=true` has had no working gate since Basic Auth was removed. Move it to the admin token if it's needed.
