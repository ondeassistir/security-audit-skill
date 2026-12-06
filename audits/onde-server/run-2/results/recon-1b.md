**Recon 1b at aeab46f: principals, authority and controls**

**Run-1 changes in this area:** 21 files changed between e794c3a and aeab46f. The ones that affect identity and authorization are `middleware/auth.js`, the new `middleware/client-ip.js` and `routes/admin-tools.js`, `routes/fcm.js`, `routes/notifications.js`, `routes/fixtures*.js`, `routes/videos.js`, `routes/trophies.js`, `routes/cloudflare.js`, `server.js`, `services/reel.js`, `services/own-auth.js`, and SQL `02`/`03`.

## 1. Principals and what each can do by design

- **Anonymous internet.** Can call every route without middleware:
  - all GET data routes: fixtures, leagues, players, teams, matches, transfers, partidas, predictions, filmes, page-content reads, `/match-details` (`server.js:114`)
  - `/standings` (`routes/standings.js:130`)
  - `/fixtures-rounds` GET (`routes/fixtures-rounds.js:81`)
  - `/trophies`, now rate-limited
  - `/match-videos` (`routes/videos.js:48`)
  - `/api/tennis/tournament/:id`
  - FCM device routes; `/stats` device counts (`routes/fcm.js:348`)
  - `/api/social/template-backgrounds*` (`server.js:173-174`)
  - `/auth/*`
- **Signed-in user.** HS256 token with `aud=authenticated`, `role=authenticated` (`services/own-auth.js:459-470`), checked by `requireUser` (`middleware/auth.js:74-100`). Can:
  - manage their own team and match subscriptions (`routes/notifications.js:369-570`)
  - bind their own FCM token (`middleware/auth.js:167-198`)
  - use GET and PUT `/auth/user`, where PUT merges `user_metadata` (`services/own-auth.js:593-602`)
- **Admin (changed).** A user token plus a row in `admin_users`, checked by `requireOpsAdmin` (`middleware/ops-admin.js:327-359`). `requireBasicAuth` now sends any `Bearer` header to `requireOpsAdmin` (`middleware/auth.js:113-126`). Admins can:
  - run, pause, restart and deploy Coolify apps (`routes/ops.js:96-125`)
  - use `/api/social` (`server.js:173-175`)
  - write the three R2 feed files and use the API-Football proxy (`/admin/tools`, `routes/admin-tools.js`)
  - use notifications v1/v2 admin, `/image`, `/cloudflare`, `/admin/cloudflare`, `/admin/standings`, `/fixtures-rounds/admin`, and the fixtures admin routes
  - send campaigns and FCM through `requireAdminOrApiKey` (`middleware/auth.js:205-213`)
- **Basic Auth holder.** Still accepted in source when both `HTTP_USER` and `HTTP_PASS` are set (`middleware/auth.js:120,135-143`). The comparison is now constant-time (`:129-132`). Per REMEDIATION, the variables were removed from both servers; that is a deployment fact.
- **Service keys:**
  - `API_SECRET_KEY`: FCM sends and `/api/notifications/campaign` via `requireAdminOrApiKey`, compared constant-time (`middleware/auth.js:209`).
  - `API_SECRET`: page-content generation and the Cloudflare Pages deploy hook (`routes/page-content.js:450,479,535`), checked by `requireApiSecret` (`middleware/auth.js:58-65`) with a plain `!==`, not constant-time.
  - `requireApiKey` (`middleware/auth.js:22-49`) also uses a plain `!==`. It is imported but no route in scope uses it (`routes/notifications.js:23`).
- **Reel-encoder token holder.** `X-Reel-Token`, plain `===` (`reel-encoder/server.js:229-231`).
- **Loopback or co-located process.** The Flask sidecar has no authentication (`image-generator/app.py:386`, bound to `0.0.0.0`).

## 2. Authentication at each entry surface

- **User and admin tokens.** `verifyAccessToken` uses `jose` with `algorithms:['HS256']`, `audience:'authenticated'`, and requires `role==='authenticated'` (`services/own-auth.js:459-470`).
  - There is no issuer check, so tokens issued by Supabase Auth with the same secret are accepted.
  - There is no session or revocation lookup, so a token stays valid for its full 1-hour TTL (`:130`).
- **`/auth` sign-in:**
  - Google: JWKS, issuer and audience from `GOOGLE_CLIENT_IDS` (`services/own-auth.js:167-197`).
  - Facebook: `debug_token`, `app_id` match, and `appsecret_proof`. Any email returned is treated as verified (`:200-243`).
  - Discord: code exchange; email counts as verified only when `verified===true` (`:269-328`).
  - Rate limit: 20 requests per minute per `clientIp` (`routes/own-auth.js:23-56`).
- **Client IP (changed).** `clientIp` (`middleware/client-ip.js:13-24`) uses the last `X-Forwarded-For` hop, and trusts `CF-Connecting-IP` only when `TRUST_CF_CONNECTING_IP=true`. The last hop is only reliable if a proxy that appends to XFF sits in front, which is a deployment fact. Without one, the client chooses its own key.
- **Discord browser flow** (`services/own-auth.js:608-665`):
  - The state is an HS256 JWT signed with a key derived from the JWT secret (`:366-389`) and carries the challenge and return target.
  - Return targets are `app` or an exact match in `OWN_AUTH_WEB_REDIRECTS` (`:350-357`).
  - The authorize URL uses `prompt:'none'` (`:622`).
  - The PKCE challenge is whatever the caller sends; it is not bound to any browser cookie. So anyone who starts a flow holds the verifier, and the one-time `own_code` delivered to the return target is the only secret. An app-scheme or web-URL leak would turn into the victim's session. This is unchanged since run 1.
- **Device routes (changed).** `bindDeviceUser` (`middleware/auth.js:167-198`):
  - With a `Bearer` token, the user is verified and a mismatched `user_id` gets 403.
  - Without a token, the request is accepted unless `DEVICE_ROUTES_REQUIRE_AUTH==='true'`.
  - Even with the flag on, a heartbeat with no `user_id` is still allowed anonymously (`anonymousDeviceCallAllowed`, `:151-155`; added by commit aeab46f).
- **Admin cache.** `requireOpsAdmin` caches each verified token for 5 minutes (`middleware/ops-admin.js:324-325,333-337,352`).
  - The cache entry is not limited by the token's `exp`, so a token can keep working up to about 5 minutes after it expires.
  - Removing someone from `admin_users` also takes up to 5 minutes to apply.
  - The whole cache is cleared when it passes 500 entries (`:351`).
- **Reel encoder.** Fails open when `REEL_ENCODER_TOKEN` is empty (`reel-encoder/server.js:64,230,269`). `/health` and `/ping` are deliberately unauthenticated. The server sends the header only when the token is set (`services/reel.js:442`).
- **CORS.** Credentials are allowed for a fixed list plus patterns for `*.onde-admin.pages.dev` (new), `*.lovable.app`, `*.lovableproject.com`, and `CORS_EXTRA_ORIGINS` (`server.js:61-91`). A request with no `Origin` header is allowed. Authentication is by header, not cookie.

## 3. Per-resource authorization and owner scope

- **Database.** Every server query uses the service-role client (`db.js:6-10`), so RLS never applies. Owner scope is enforced only in route code.
- **Team subscriptions (changed, C13 fixed).** `ownUserId` takes the user from the token and returns 403 on a mismatch (`routes/notifications.js:399-405`), used at `:369`, `:407` and `:438`.
- **Match subscriptions.** Use `req.user.id` (`:472-570`).
- **FCM register.**
  - Upsert is keyed on `fcm_token` (`routes/fcm.js:197-205`). A signed-in user can therefore rebind any FCM token they know to their own account.
  - Without a token, any `user_id`/`fcm_token` pair is accepted while the flag is off, so C10 is still present by default.
- **FCM unregister.** `DELETE /unregister-token/:token` is anonymous, and holding the token is the only authority (`routes/fcm.js:221-236`).
- **Heartbeat.** An anonymous `user_id` is accepted while the flag is off (N10). It is rate-limited per key at `routes/fcm.js:21-29,385`.
- **Ops actions.** `:app` and `:task` must appear in the Coolify overview (`routes/ops.js:50-58`). Each action is audited with the admin's email through `ops_log_action` (`:34-39`).
- **Notifications v2.** Gated by `router.use(requireBasicAuth)` (`routes/notifications-v2.js:58`). Campaigns record no author and are not re-checked at send time: the scheduler executes claimed rows as stored (`workers/campaign-scheduler.js` about `:107-121`), so N5 is still present.
- **Admin tools (new).**
  - R2 writes are limited to an allowlist of three keys and a 5 MB cap (`routes/admin-tools.js:84-89,113-135`).
  - The API-Football proxy allows only `fixtures` and `teams`, with query keys matching `/^[a-z_]{1,20}$/` and values up to 100 characters (`:149-172`).
- **Cloudflare (changed).** `imageId` is regex-checked and encoded (`routes/cloudflare.js:183-191`). `/config` is now behind the gate.
- **Own-auth SQL.**
  - Every `onde_auth_*` function is `SECURITY DEFINER` with `search_path=''` and is executable only by `service_role` (`sql/own-auth/01_own_auth.sql:255-265`, `02:156-166`).
  - Session and code tables have RLS on with no policies, and `anon`/`authenticated` have no access (`01:35-36`, `02:17-18`).
  - `03` relies on `CREATE OR REPLACE` keeping the existing grants (`03:3`). It has no explicit grant or revoke of its own.

## 4. Process, workload and IPC authority

- **Sidecar.** The Flask child gets a full copy of `process.env` (`services/image-generator.js:93-100`), binds `0.0.0.0:5001`, and has no authentication. Node calls it at `127.0.0.1` (`:21-22`). Whether it can be reached from outside is a deployment fact.
- **Container.** Neither Dockerfile has a `USER` line, so both run as root (`Dockerfile`, `reel-encoder/Dockerfile`). The main image runs `COPY . .`, and `.dockerignore` does not exclude `sources/`, `analysis/` or `scripts/`. Only port 3000 is exposed.
- **Coolify.** `COOLIFY_API_TOKEN` is sent to `COOLIFY_API_URL`, which defaults to `http://coolify:8080/api/v1` (`services/ops/coolify.js:10-22`). The token's actual scope is a deployment fact; REMEDIATION says narrowing it is still pending.
- **Workers.**
  - `DISABLE_WORKERS==='true'` turns off live-sync, the notification engine and sport notifications (`server.js:190-197`).
  - The campaign scheduler always starts (`server.js:202`), gated only by `NOTIFICATION_SCHEDULER_ENABLED` and `NOTIFICATION_JOURNEYS_ENABLED`.
- **Slide URLs (new).** `allowedSlideUrl` accepts only `https`, the R2 public origin, and the `/social-media/` prefix. It rejects credentials in the URL and encoded dot segments. Fetches have a 20 s timeout, `redirect:'error'` and a 15 MB cap (`services/reel.js:686-719,729-740`).
- **Voice requests (new).** `voiceId` must match `^[A-Za-z0-9]{1,64}$`. Text is capped by `MAX_VOICE_TEXT_CHARS`, default 2500 (`services/reel.js:749,757-768`).
- **Facebook Graph relay.** Passes a caller-chosen endpoint path straight through (`routes/social.js:1392-1463`). It is now admin-only.

## 5. Privilege changes, revocation, recovery and fallbacks

- **Identity linking (C2, changed).** In SQL `03` and `02`, a new identity links to an existing account only when the email is verified and the account's email is confirmed and not deleted (`03:51-58`). A new user keeps the email only if it was verified and no other non-SSO account holds it (`03:61-66`).
- **Deleted and banned accounts:**
  - A deleted account can no longer sign in through an existing identity (`03:41-46`; mapped to 403 at `services/own-auth.js:539`).
  - Ban is checked after sign-in (`03:96-99`).
  - Refresh revokes the session for deleted or banned users (`01:228-230`). Code redeem (`02:54-57`) and the Supabase carry-over (`02:114-117`) return nothing for them.
  - `/auth/user` PUT updates only rows with `deleted_at` null (`02:150`).
- **Refresh tokens.** Rotated on every use. Reusing an old token revokes the session (`01:189-223`). The sliding TTL is 180 days.
- **Supabase carry-over.** A live Supabase refresh token revokes its Supabase session and becomes an onde session (`02:72-135`). For 30 seconds afterwards, the old token can rotate the new session again (`02:100-112`).
- **Logout (N7, still present).** `signOut` revokes only onde sessions matching `refresh_hash` or `previous_hash` (`services/own-auth.js:667-670`, `01:238-247`). A Supabase refresh token that was never carried over is not revoked and still works at `/auth/refresh`.
- **No early access-token revocation.** Neither `requireUser` nor `requireOpsAdmin` checks deleted, banned or revoked state, so an access token stays usable for up to 1 hour, plus the 5-minute admin cache.
- **JWT secret check.** `checkJwtSecret` refuses sign-in if the secret is under 32 characters or fails to verify the anon or service key (`services/own-auth.js:413-428`).
- **Forced video refresh.** `/match-videos?refresh=true` still requires `hasValidBasicAuth` (`routes/videos.js:92,97`). The admin's `Bearer` token is not accepted there, so with Basic removed nobody can force a refresh. An uncached first fetch is still anonymous.
- **Rounds cache (C12, changed).** `ttl` is ignored on `/fixtures-rounds`. `current=true` results stay in memory only. League and season must be numeric (`routes/fixtures-rounds.js:265-346`).

## 6. Source-visible controls versus deployment facts

| Control | Depends on |
|---|---|
| Basic Auth path live | `HTTP_USER`/`HTTP_PASS` set (`middleware/auth.js:136-139`). Still listed in `render.yaml:38-41` and `.env.example:27` |
| Device auth enforced | `DEVICE_ROUTES_REQUIRE_AUTH=true` (`middleware/auth.js:170`). Not in `.env.example` |
| Rate-limit key integrity | A trusted proxy appending to XFF; `TRUST_CF_CONNECTING_IP` (`middleware/client-ip.js:13-24`) |
| Encoder authentication | `REEL_ENCODER_TOKEN` set on the encoder (`reel-encoder/server.js:64`) |
| Sidecar isolation | Network or port exposure of 5001 |
| Slide allowlist origin | `R2_PUBLIC_BASE_URL` / its default (`services/reel.js:698`) |
| Admin set | Contents of the `admin_users` table; Cloudflare Access on the admin panel (not visible in source) |
| SQL hardening live | Which of `01`/`02`/`03` are applied, and in what order (`docs/own-auth.md:66`) |
| Coolify blast radius | Scope of `COOLIFY_API_TOKEN` |
| Allowed web return targets | `OWN_AUTH_WEB_REDIRECTS` |
| Extra CORS origins | `CORS_EXTRA_ORIGINS`; lovable patterns are always allowed |

## Run-1 open items in this area that still appear present

- **C10/N10:** device routes accept requests with no token by default.
- **N5:** the campaign scheduler does not re-check content or author.
- **N7:** logout leaves a carried-over Supabase refresh token usable.
- **N8:** the encoder fails open when its token is unset.
- **N13:** anonymous paid-API proxy routes have no limit. This includes `/standings?ttl=0`, which forces a fresh API-Football call and an upsert of the shared `standings_cache`. `league` and `season` are unvalidated and are put into the URL unencoded (`routes/standings.js:89-121,130-137`), so a caller can add extra query parameters.
- **N14:** anonymous tennis route spends quota.
- **C9:** only partly fixed (the anonymous first fetch remains).
- **N1–N3:** no size, path or byte caps on the sidecar previews; now admin-only.
- **Since run 1, still unchanged:**
  - The Flask sidecar inherits the full environment and binds `0.0.0.0`.
  - Both containers run as root.
  - `requireApiSecret` and `requireApiKey` use non-constant-time comparison.
  - FCM tokens can be rebound by `fcm_token`.
  - `/unregister-token` and `/stats` are anonymous.
