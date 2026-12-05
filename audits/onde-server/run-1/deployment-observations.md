# Owner-authorized deployment observations (read-only), 2026-12-04

These were gathered with the access the owner granted: Coolify API, Supabase SQL (read-only queries) and the Cloudflare API, plus one public DNS lookup. No requests were sent to the live onde-server API, no configuration was changed, and no secret values were printed. Secrets were checked only for whether they are set, and compared by hash.

## Source state that is deployed

- Coolify app `onde-server-api` (and `reel-encoder`) deploys `ondeassistir/onde-server` branch `claude/merge-vultr-coolify-into-production`, head `61bafb7`.
- The audited commit `e794c3a` (branch `ccr-7f0167f1-d4qm1r`) is **ahead** of production: `61bafb7` is its merge base. Production does not have "Own sign-in, part 2" (Discord sign-in, carried-over Supabase sessions, local JWT checks).
- Differences that matter: `middleware/auth.js`, `middleware/ops-admin.js`, `routes/own-auth.js`, `services/own-auth.js` and `sql/own-auth/02_*`. No other audited route file differs, `routes/fixtures.js` included.

## Coolify

| App | Memory limit | Public route | Relevant env (state only) |
|---|---|---|---|
| onde-server-api | 1536 MiB, no swap; the Python sidecar runs as a child in the same container | `https://api.ondeassistir.tv` **and** `http://www.pu9ltpz5pwmv0ln7ht3110vs.216.128.169.26.sslip.io` | REEL_ENCODER_TOKEN set (64 chars); REEL_ENCODER_URL is the internal host `reel-encoder:8080`; SUPABASE_URL is project `npbufiuowwvhyoscwrff`; COOLIFY_API_TOKEN set (note: a control-plane token sits in the API container's env) |
| reel-encoder | 2 GiB | `https://api.ondeassistir.tv/reel-encoder` (publicly routed) | REEL_ENCODER_TOKEN set, the **same value** as the API's (compared by SHA-256) |

## DNS

- `api.ondeassistir.tv` resolves to `216.128.169.26`, the Vultr origin and the same IP as the sslip.io route. It is **not** proxied through Cloudflare, so clients connect straight to the origin.

## Supabase (main project "Roxo Database", `npbufiuowwvhyoscwrff`)

| Table | RLS | anon/authenticated privileges | Policies |
|---|---|---|---|
| notifications_campaigns, notification_journeys | on | none | none |
| app_user_activity | on | none | n/a |
| matches | on | anon and authenticated have full DML grants | public SELECT; `authenticated` ALL only if `is_admin(auth.uid())` |
| rounds_cache, standings_cache | on | full DML grants | public SELECT only |
| broadcasts, match_details, match_youtube_videos, seasons, team_statistics, teams_leagues_season, transfers | **off** | anon SELECT only (no INSERT/UPDATE/DELETE) | n/a |

- `notif_claim_due_campaigns` claims `status='scheduled' AND scheduled_at <= now() AND (server_scope IS NULL OR server_scope = p_scope)`.
- `notif_touch_activity(p_user_id, …)` is SECURITY INVOKER. For any user id that already exists (in tokens, activity or users), it upserts `app_user_activity`, setting `last_seen_at=now()`, `open_count+1` and the platform/app_version the caller passes. When a token is given, it also sets `user_fcm_tokens.last_seen_at`.
- `matches`: only `match_id` and `api_football_id` are NOT NULL. Public-facing columns include `is_featured`, `banner_*`, `youtube_link` and `ai_*`.
- Deployed `onde_auth_sign_in` accepts the providers google and facebook. On a new identity with a verified email, it links to the **oldest non-deleted, non-anonymous user with that email, whether or not that email was ever confirmed**. A new user stores the email even when it is unverified. The existing-identity branch does not check `deleted_at`.
- auth.users: 3,905 total; **6** non-anonymous, non-deleted users have an email that was never confirmed; **0** soft-deleted users.

## Cloudflare

- The API token available to this session can read zones and Pages projects, but **not** DNS records or API tokens. So the permissions of onde-server's `CLOUDFLARE_API_TOKEN` (N9) remain unobserved.
- No Pages project hosts the admin panel. Its hosting (N4) is still unknown.

## Render (second live deployment)

- Render web service `onde-server` (starter plan, **not suspended**, auto-deploy on) serves `https://onde-server.onrender.com` from branch `demian/youthful-cannon-tbmetc`. Its live deploy is commit `5060b67` (2026-11-18), which is 31 commits **behind** the Coolify production head `61bafb7` and is an ancestor of it. So every finding present at `61bafb7` is also present there, plus whatever was fixed after `5060b67`.
- The Android app (`ondeassistir/app`, `MainActivity.kt:108`) still uses `https://onde-server.onrender.com` as `NOTIFICATION_API_BASE_URL` for `POST /register-fcm-token` and `POST /update-preferences`, with no Authorization header. So this deployment is live attack surface, and the app needs a backwards-compatible token route.
- Its environment was not read. Whether it shares secrets and the Supabase project with Coolify, and whether it also runs the background workers (risking duplicate notification sends), is unverified.
- Reported by the migration session (its own checks of Coolify and Render, not re-observed here):
  - Render's onde-server runs the production background workers: live-match sync and notifications. Coolify onde-server-api has `DISABLE_WORKERS=true`. So Render can't be retired until the workers move.
  - Render uses the same Supabase project as Coolify.
- Render's `server.js` (5060b67) mounts `/cloudflare`, `/api/social`, `/admin/standings`, `/fixtures` and `/fixtures-rounds` with no authentication, the same as Coolify. So the high-severity `/cloudflare` finding is open there too (checked in source).
- The admin panel is a Render static site (`onde-futebol-admin`). It builds from branch `ccr-54dccd37-v038vt` with auto-deploy off (as reported by the migration session).
- `COOLIFY_API_TOKEN` is used by `services/ops/coolify.js` for the admin-only `/ops` dashboard (`requireOpsAdmin`). Keep it, and narrow its Coolify permissions.
- The admin panel's `VITE_NOTIFICATION_SERVER_URL` and `VITE_API_BASE_URL` both point at `https://onde-server.onrender.com` (reported by the migration session from the live bundle). So the admin's `/api/social` and `/admin/cloudflare` traffic goes to Render.
- The admin bundle carried every `VITE_` variable set on the Render static site, because `getEnvVar` read `import.meta.env[name]` dynamically and a debug log listed `Object.keys(import.meta.env)`. Reported by the migration session (names only). Reproduced here with a canary build: an unused `VITE_` variable appeared in `dist/` before the fix and not after it (onde-futebol-admin `23a2f83`).
  - Secrets that shipped without any browser use: the Cloudflare API token, the Firebase server key and the tennis API key.
  - Secrets that still ship by design: the Basic Auth pair, the R2 keys and the API-Football key. They need to move server-side and then be rotated.

## Fixes applied (with the owner's approval), 2026-12-04

- Coolify `onde-server-api` deployed `f21c274` (branch `claude/merge-vultr-coolify-into-production`, fast-forwarded from `61bafb7`). The deploy finished at 04:17:39 UTC and Coolify reports it `running:healthy`.
  - Checks without a login: `/health` 200; `/cloudflare/images`, `/admin/standings/x`, `/api/social/reel-voices`, `/notifications/v2/campaigns` and `/fixtures-rounds/admin/cache` 401; `/api/social/template-backgrounds` 200; `/trophies` with 21 ids 400.
- Supabase `npbufiuowwvhyoscwrff`: migration `own_auth_03_sign_in_hardening` applied. Before applying, the live `onde_auth_sign_in` was checked against the version the migration was written from.
  - New identities link only to accounts with a confirmed email.
  - A new user's email is stored only when it is verified and no other account holds it.
  - A deleted account can no longer sign in through an existing identity.
  - Function grants are unchanged.
- The admin panel (Render static site) went live at 03:33:54 UTC with `23a2f83`: the admin token on `/api/social`, and no unused `VITE_` secrets in the bundle.
- Pending:
  - Render `onde-server`: `6cded44` is planned for 08:40 UTC.
  - Then the admin panel `894b7c2`, which sends the session token instead of the Basic pair.
  - Then the owner deletes `VITE_API_USER/PASS` from the admin's environment and rotates `HTTP_USER/HTTP_PASS`.
- Render `onde-server` deployed `6cded44` at 04:28:51 UTC (migration session). Then it deployed `b0fe8f0`, which adds the admin's custom domain `https://dashboard.ondeassistir.tv` to the CORS list, live at 05:48 UTC.
- Admin panel `894b7c2` live at 04:30:16 UTC. It sends the admin's session token and contains no Basic pair; the migration session checked the live bundle.
- The owner deleted `VITE_API_USER/PASS` from the admin's environment and rotated `HTTP_USER/HTTP_PASS` on Render and Coolify. Coolify was restarted to apply it, and `CORS_EXTRA_ORIGINS` was added there.
- The owner confirmed that the Images, Notifications and Social tabs work at `dashboard.ondeassistir.tv`.
- Remaining: the R2 keys and the API-Football key still ship in the admin bundle. They need to move server-side, then be rotated.
- 06:00 UTC (migration session): the owner removed `HTTP_USER/HTTP_PASS` from Render and Coolify and redeployed both. HTTP Basic is now off on both servers: a made-up pair and a request with no auth both get 401 JSON. Admin access is the Supabase session plus `admin_users` only. A side effect: `match-videos?refresh=true` (gated on Basic) is no longer available to anyone.

## Admin keys moved server-side, admin on Cloudflare Pages, keys rotated (2026-12-04)

- **Server:** new `/admin/tools` routes behind the admin token:
  - `PUT r2/:key`, allowed only for `broadcast-schedule.json`, `disney.xml` and `disney_tennis.xml`, with a 5 MB limit
  - `GET r2-check`
  - `GET api-football/{fixtures,teams}`, with checked query parameters
  - Render went live on `2f11071` at 07:11:48 UTC. The migration session checked it: `/health` 200; `r2-check` 401 with no auth and with a made-up Basic; preflights 204 for dashboard and `onde-admin.pages.dev`; a look-alike origin is refused; the workers restarted with no duplicate sends.
  - Coolify got the same routes in `2acefb1`, deployed 21:06 UTC by the migration session with the owner's OK.
- **Admin (`onde-futebol-admin` `e493f20`):** R2 uploads, the R2 check and API-Football lookups go through the server. The R2 and API-Football variables are no longer read, and the AWS SDK loader is removed. A canary build with dummy values in those variables had none of them in `dist/`. The owner tested every tab against the live server.
- **Cloudflare:**
  - Pages project `onde-admin`: GitHub source, production branch `ccr-54dccd37-v038vt`, previews only for `security/*`, and 5 public build variables only.
  - Access app "Onde admin panel": `onde-admin.pages.dev`, `*.onde-admin.pages.dev` and `dashboard.ondeassistir.tv`; one-time PIN; 24 h sessions; allowed only for the 2 `admin_users` emails. It was created before any build and extended to the dashboard before the DNS change.
  - DNS `dashboard` now points to `onde-admin.pages.dev`, proxied.
  - The migration session checked with no cookies: the dashboard root, `index.html`, a JS asset, the `pages.dev` root and a preview address all return 302 to the Access login, and none served content.
- **Old Render static site `onde-futebol-admin`:** suspended by the owner. Its last build (`894b7c2`) had inlined the R2 values.
- **API-Football key rotation:**
  - Coolify: 7 apps (`onde-fixtures`, `onde-players`, `onde-server-api`, `onde-team-maps`, `onde-teams`, `refresh-matches`, `transfers`), prod and preview, now read `{{environment.API_FOOTBALL_KEY}}`. They were restarted 17:01–17:10 UTC. The in-container fingerprint `sha256[:8]=465dc692` is the same in all 7 and differs from the old key (`7c54fc78`).
  - Render: the stored value has the same fingerprint, and Render was redeployed at 20:09 UTC.
  - The owner revoked the old key.
- **R2 token rotation:**
  - Render and every Coolify app holding R2 credentials have the same new fingerprints (access key `50584858`, secret `2b94a154`); `epg-grab`, `filmes`, `onde-leagues`, `onde-server-api`, `reel-encoder` and `social-media` use shared variables.
  - Those 6 Coolify apps were restarted at about 21:15 UTC; `api.ondeassistir.tv/health` 200 afterwards. Render loaded the new key at its 20:09 UTC redeploy (the owner saved it before then).
  - The owner deleted the old token.
- **Own sign-in part 2 (`2acefb1`) review:** the server now checks access tokens locally (HS256 only, `aud` and `role` `authenticated`, `exp`). The migration session confirmed that both Supabase stacks publish an empty JWKS, so they sign with HS256, and that Coolify's `SUPABASE_JWT_SECRET` matches. Sign-out and bans now apply only when the access token expires (about 1 h).
- **Not verified here:** this sandbox cannot reach `*.onrender.com`, `*.pages.dev`, `dashboard.ondeassistir.tv` or Supabase, so those checks were run by the migration session and are reported as its results.

## Render gets the rest of the audit fixes (2026-12-05)

- `c9de73e` (branch `render-audit-fixes`, a port of `57cb70e`) fast-forwarded the deploy branch from `2f11071` at 03:05 UTC and was live at 03:07:06 UTC, in the window the owner approved.
  - Before the deploy, the migration session searched the app's full history, the website, the admin and the job repos. Nothing calls the changed routes in a way they now refuse, and the tokenless device path is kept.
  - Render's `R2_PUBLIC_BASE_URL` is unset, so the reel slide allow-list uses the `pub-f578…r2.dev` default, which the admin uses.
- Checks run by the migration session from onde-db at 03:36–03:40 UTC:

  | Request | Result |
  |---|---|
  | `/health` | 200 |
  | `/trophies` with 21 ids | 400 (2 ids: 200) |
  | `/fixtures-rounds/admin/cache` | 401 |
  | `/fixtures/search-matches` | 401 |
  | `/match-videos` with an unknown region | 400 |
  | `match-subscribe` with no token | 401 |
  | `register-fcm-token` with no token | 400 (body validation; the tokenless path is kept) |
  | Website CORS preflight | 204 |

  - The workers restarted at 03:07:02. The send log had 3 sends, none twice. All Supabase calls go to `login.ondeassistir.tv`.
- Found during the checks:
  - Without admin, `match-videos?refresh=true` falls back to a normal first fetch for an uncached match. That is about 20 YouTube searches, which hit 429 during the test.
  - The forced-refresh gate checks Basic Auth, which no longer exists, so admins can't force a refresh either.
  - Both are recorded as follow-ups in `REMEDIATION.md`.
