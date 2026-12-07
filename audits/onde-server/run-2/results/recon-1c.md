# onde-server run 2 (aeab46f) recon 1c: where untrusted input enters, what it becomes, and where it lands

This was read-only. I ran no code and used no network. The diff from e794c3a is 21 files.

## 0. Trust primitives in this run

**`requireBasicAuth`** (`middleware/auth.js:113-124`) now has two branches:
- A `Bearer` header goes to `requireOpsAdmin` (`middleware/ops-admin.js:15-47`): an HS256 JWT check plus a lookup in `admin_users`, cached per token for 5 min, with the cache cleared once it passes 500 entries.
- A `Basic` header is still accepted **whenever `HTTP_USER` and `HTTP_PASS` are both set** (`auth.js:133-141`, constant-time sha256 compare). Whether Basic is really off is a deployment fact. REMEDIATION says the variables were removed, but `render.yaml:38-41` still declares them.
- A 401 still sends `WWW-Authenticate: Bearer, Basic realm=...` (`:122`).

**`requireAdminOrApiKey`** (`auth.js:204-212`) accepts a Bearer equal to `API_SECRET_KEY` (now `safeEqual`). Any other Bearer falls through to an admin token check.

**`requireApiKey`** (`auth.js:41`) and **`requireApiSecret`** (`auth.js:61`) still use a plain `!==` compare, not constant-time.

**`bindDeviceUser`** (`auth.js:167-200`, new):
- No Bearer: the request is let through unless `DEVICE_ROUTES_REQUIRE_AUTH==='true'`.
- Even with that flag on, a `POST /app/heartbeat` with an empty `user_id` is still allowed (`:149-153`).
- With a Bearer: the token is verified, `user_id` must equal the token's `sub` (403 otherwise), and `user_id` is filled in from the token.

**`requireUser`** (`auth.js:74-100`) calls `verifyAccessToken` (`services/own-auth.js:355-366`): HS256 only, `aud=authenticated`, `role=authenticated`, `sub` required.

**`clientIp`** (`middleware/client-ip.js:13-24`, new):
- Uses `CF-Connecting-IP` only when `TRUST_CF_CONNECTING_IP==='true'`.
- Otherwise uses the **last** `X-Forwarded-For` entry, then `req.ip`. `trust proxy` is not set.
- This is only correct if exactly one appending proxy sits in front and port 3000 is not reachable directly.
- `ipRateLimit` (`:31-51`) is an in-memory map that is cleared entirely once it passes `maxKeys`.

**CORS** (`server.js:61-91`), `credentials:true`. Allowed:
- the fixed list plus `CORS_EXTRA_ORIGINS`
- **new:** `https://dashboard.ondeassistir.tv` (`:71`)
- **new:** `^https://([\w-]+\.)?onde-admin\.pages\.dev$`, which includes Pages preview subdomains (`:79`)
- `*.lovable.app` and `*.lovableproject.com`, which any Lovable user can host (`:80-81`)

**Body parsing:** `express.json` with a 15 MB limit, global (`server.js:94`).

## 1. HTTP: anonymous surfaces

### Data proxies that spend paid API quota

**API-Football:**
- `/fixtures?id=` makes 5 upstream calls per request (`routes/fixtures.js:57-64`).
- The fixtures sub-routes `/rounds`, `/events`, `/lineups`, `/players`, `/statistics`, `/predictions` and `/odds` each call `fetchFromApi` (`:233-434`).
- `/predictions` (`routes/predictions.js:35`), `/leagues` (`routes/leagues.js:153`), `/players` (`routes/players.js:88`).
- None of these has a limit. **Run-1 N13 is still present.**

**`/trophies`** (`routes/trophies.js:30-79`) is fixed. It now takes numeric, de-duplicated ids (at most 20) and is rate limited per `clientIp` (`TROPHIES_RATE_LIMIT`, default 30/min).

**`/api/tennis/tournament/:id`** (`routes/tennis.js:16-45`) puts the raw `id` into the RapidAPI path with no validation or limit. **N14 is still present.**

**`/match-videos/:matchId`** (`routes/videos.js:48-130`):
- New validation: `region` is reduced to the known list (`:9-16,73-82`), `regionCode` must be 2 letters, `matchId` must be numeric.
- `refresh=true` is honoured only when `hasValidBasicAuth` passes (`:91`). An admin Bearer token is **not** accepted there, so with Basic unset nobody can force a refresh.
- An uncached match still triggers an anonymous YouTube search. **C9 is partly open.**

**`/standings`, public** (`routes/standings.js:130-136,100-121`): **`ttl=0` still forces a fresh API-Football fetch, and the server then `upsert`s the result into the shared `standings_cache`.** Neither `league` nor `season` is validated. Run 1's fix (C12/C14) only covered `/fixtures-rounds` and the admin standings mount, so this public path stays open. It has the same shape as the fixed `/fixtures-rounds` issue.

**`/fixtures-rounds`** (`routes/fixtures-rounds.js:81-101`) is fixed: numeric `league`, 4-digit `season`, `current` must be `true` or `false`, `ttl` is ignored, `current` answers are kept in memory only, and the memory cache is capped at 2000.

### PostgREST filter strings built from raw input (`.or()`)

| Location | Input | Status |
|---|---|---|
| `routes/fixtures.js:184` | `team` | raw, **still present** |
| `routes/fixtures.js:187` and `:562` | `status.split(',')` | raw, **still present** |
| `routes/transfers.js:30` | `team` | raw, **still present** |
| `routes/fixtures.js:548` | h2h pair | parsed to int, safe |
| `routes/social.js:197` | `q` | raw, now admin-only |
| `routes/players.js:149,195` | search | runs through `cleanSearch` (sanitiser not reviewed) |
| `routes/notifications-v2.js:288-293,466` | search | quoted plus `cleanSearch`, admin-only |
| `routes/filmes.js:158` | `tmdbId` | goes through `p.id` |

A query value that arrives as an array also makes `.split` throw, which returns a 500.

### Filmes and other reads

- `/filmes/v1/*` (`routes/filmes.js:73-354`): the cache key is now JSON-encoded (`:33-37`). **C11 is fixed.**
- `/match-details` (`server.js:114-144`): int-parsed, and echoes `req.query`.
- `/page-content`, `/page-content/bulk`, `/page-content/recent` (`routes/page-content.js:338-447`) serve stored Anthropic output publicly. That is a stored-copy sink: model output becomes public content.

### FCM device routes (fcm router mounted at `/`)

**`POST /register-fcm-token`** (`routes/fcm.js:177-218`) uses `bindDeviceUser`, then `upsert` into `user_fcm_tokens` with `onConflict:'fcm_token'`.
- With no Bearer, any `user_id` can still be bound to any token, and an existing token's owner can be reassigned (flag off).
- Even with the flag on, a signed-in user can upsert **another device's `fcm_token`** onto their own id. The route does not check who currently owns the token.
- **C10 is partly open.**

**`POST /app/heartbeat`** (`fcm.js:380-404`) calls the `notif_touch_activity` RPC.
- Flag off: an anonymous `user_id` is accepted. **N10 is still open.**
- Flag on: an anonymous call with only `fcm_token` is allowed.
- Rate key is `user_id||fcm_token`.

**`DELETE /unregister-token/:token`** (`fcm.js:221-237`) is anonymous and deletes by token value.

**`GET /stats`** (`fcm.js:348-371`) is anonymous and returns device counts.

### `/auth/*` (`routes/own-auth.js:58-101`)

- The rate limit is now keyed on `clientIp` (20/min). **N12 is fixed on this path.**
- `google`: JWKS check, `iss`/`aud` against `GOOGLE_CLIENT_IDS` (`services/own-auth.js:63-89`).
- `facebook`: `debug_token` check, but `email_verified: !!email` (`own-auth.js:135`). **Facebook email is still treated as verified.**
- `refresh` falls back to `onde_auth_session_from_supabase` for tokens of 255 characters or fewer (`:458-478`).
- `logout` revokes only the hash of the onde-server session (`:561-565`, SQL 01 `:238-247`). An un-migrated Supabase refresh token is not revoked. **N7 appears to be still present.**
- `PUT /user` merges `data` (at most 8 KB) into user metadata through `onde_auth_user_update`.
- `code` is a PKCE redeem.
- `GET /discord` signs a `state` carrying `redirectTo`, and `returnTarget` (`:246-252`) only allows `app` or an exact entry in `OWN_AUTH_WEB_REDIRECTS`. The `/discord/callback` redirect goes to `claims.r` from the signed state.
- **SQL:** `03_sign_in_hardening.sql` (new) adds three rules: links only to accounts with a confirmed email, stores an email for a new user only when the provider verified it and no other account holds it, and refuses `user_deleted`. Code maps that error at `own-auth.js:437`. **C2 and N6 are fixed.**
- **SQL ordering hazard:** `02_...sql` must run *after* 03. Re-running 03 on its own replaces `onde_auth_sign_in` with a version that only allows google and facebook, which silently drops Discord (`03:30` vs `02:37`).

### `/api/social` template backgrounds

`GET /api/social/template-backgrounds[/:filename]` is exempted from the gate (`server.js:173-174`, regex on `req.path`, GET only). It uses a basename, a `[\w.-]+\.(png|jpe?g)` check and a prefix check, and sends `Access-Control-Allow-Origin: *` (`routes/social.js:557-604`).

## 2. HTTP: admin and service-gated surfaces

**`/api/social/*`** (`server.js:173-175`) now requires `requireOpsAdmin`: an admin token only, Basic not accepted. **C3, C4 and N1–N3 are now admin-only.** What remains behind the gate:

- **`generate-caption`, `generate-caption-multi`, reel narration:** prompts built from `matches` rows go to Anthropic (`social.js:213+,323+,466-505`). There is no cap on match ids (**C3 cap still missing**).
- **`template-preview` and `summary-preview`** (`:617-656,832-895`) pass `background_url`, `positions`, `layout`, `canvas_width/height`, `page` and caller-built `matches` unchanged to the sidecar (`services/image-generator.js:298-311,337-355`). In the sidecar, `_open_template` (`image-generator/soccer_image_generator.py:210-237`) does one of two things:
  - an `http(s)://` value is fetched with `requests.get` (redirects followed, 15 s timeout, **no size cap**) and cached;
  - anything else is checked with `os.path.exists` and then `Image.open`, an arbitrary local path decoded as an image.

  Canvas size is an unbounded `int()` (`app.py:142-146,353-354`). **N1–N3 have no caps.**
- **`generate-reel` and `generate-reel-multi`** (`social.js:659-742,1102-1219`):
  - `slide_urls` now pass `allowedSlideUrl`: https, same origin as `R2_PUBLIC_BASE_URL`, under `social-media/`, no dot or encoded segments (`services/reel.js:241-253`).
  - Fetch is now 20 s, `redirect:'error'`, and capped at 15 MB (`:281-288`).
  - `voice_id` must match `^[A-Za-z0-9]{1,64}$` and is URL-encoded; text is capped by `MAX_VOICE_TEXT_CHARS`, default 2500 (`:383-393`).
  - The lock is released even if `mkdtemp` fails.
  - **C6, C7 and C8 are fixed.**
  - The single-reel R2 key is `social-media/reels/${api_football_id}.mp4` (`reel-compose.js:563-564`). It is the raw body value, constrained only by the `.eq()` match against an int column.
  - Multi-reel and summary keys go through `sanitiseReelKey` (`reel-compose.js:593-597`).
- **`generate-summary`** writes `social-media/summary/<slug>/…` to R2 (`social.js:897-1005`). **`GET /summary`** fetches the manifest from the fixed `R2_PUBLIC_BASE_URL` (`:1008-1030`).
- **`tiktok-reel` and `youtube-short`** (`social.js:1306-1347`): `downloadVideo` (`services/short-video.js:52-56`) fetches the caller's `video_url` with **any host and no size cap**, using the server's TikTok/Google client secrets. It is admin-only now, but not fixed.
- **`fb-reel`** (`social.js:1224-1299`): the caller's `page_id` goes into the Graph URL path and the caller's `access_token` is used.
- **`graph/*`** (`:1392-1460`) relays to `graph.facebook.com/v21.0/${endpoint}`. The wildcard path, query and body are passed through; no server token is added.

**`/cloudflare` and `/admin/cloudflare`** (`server.js:164-165`) now sit behind `requireBasicAuth`. `imageId` is validated and URL-encoded (`routes/cloudflare.js:180-187`). The multipart body (`express.raw`, 10 MB) is forwarded unchanged to the Images upload (`:144-155`). **C1 and N9 are fixed.**

**`/admin/standings`** (`server.js:155`) and **`/fixtures-rounds/admin`** (`fixtures-rounds.js:147`) are now gated. In `/fixtures`, `ensureAdmin` is now `requireBasicAuth` (`fixtures.js:36`), covering `refresh-match`, `search-matches` and `add-match`, which write to `matches`. **C14 and N11 are fixed.**

**`/admin/tools`** (new, `routes/admin-tools.js`, gated at `server.js:178`):
- `PUT /r2/:key` writes to R2 only for an allowlist of 3 keys, with a `text` body of up to 5 MB (`:50-72`). The body can be any content of the allowlisted type: these are public feed files.
- `GET /r2-check`.
- `GET /api-football/:endpoint` allows only `fixtures` and `teams`. Query keys must match `^[a-z_]{1,20}$` and values are 100 characters or fewer. The upstream status and body are returned (`:86-109`).

**Other gated routes:**
- `/image/*` (`server.js:177`, `routes/images.js:26-82`) sends `match_data`, `positions` and `background_url` to the sidecar, which has the same sinks as above.
- `/notifications/*` admin routes (`routes/notifications.js:46-664`).
- `/notifications/v2/*` (`router.use(requireBasicAuth)`, `notifications-v2.js:58`): campaigns are checked by `validateContent` (https image, URL-like or `ondeassistir://` link, `services/campaigns.js:60-86`).
- **Pushes with caller-supplied FCM `data`** (`requireAdminOrApiKey`): `/send-event`, `/send-bulk` and `/send-to-all` (`fcm.js:242-345`), and `/api/notifications/campaign` (`routes/campaign.js:138+`). The caller's `data` reaches the FCM data payload without the `validateContent` checks, so deep-link or url fields can come straight from the caller.
- Team subscriptions now take the user from the token, and a mismatched `user_id` gets a 403 (`notifications.js:355-450`). **C13 is fixed.** Match subscriptions already used `req.user.id`.
- `/page-content` generation, `pre-generate-daily` and `trigger-build` use `requireApiSecret` (non-constant-time) (`page-content.js:450-551`). Model output is upserted into `page_content` (`:315`) and served anonymously.
- `/ops/*` uses `requireOpsAdmin`. App and task selectors are resolved against the Coolify overview before calling `services/ops/coolify.js:19,49` (default URL `http://coolify:8080/api/v1`).

## 3. Internal network surfaces

**Image-generator sidecar** (`image-generator/app.py:386`):
- Binds `0.0.0.0:5001` with no auth. Routes: `/generate`, `/preview`, `/generate-summary`, `/generate-cover`, `/preview-summary`.
- Spawned with `{...process.env}` (`services/image-generator.js:93-100`), so it holds every server secret. The comment there says PORT is stripped, but it is not.
- The Dockerfile only `EXPOSE`s 3000, so whether 5001 is reachable depends on the container network.
- `remote_config.py:55-84` reads `background_url` and positions from Supabase. That is a stored-copy path: whoever can write the template-config table controls which URLs the sidecar fetches and which local paths it opens.

**Reel encoder** (`reel-encoder/server.js`):
- `0.0.0.0:8080`.
- `authorised()` is `!TOKEN || header === TOKEN` (`:229-231`): it **fails open when the token is unset**, and the compare is not constant-time. **N8 is still present.**
- Body capped at 64 MB (`:79-96`), multipart parsed by undici.
- On the single path, the **raw `apiFootballId` form field becomes the R2 key** (`:206-212` → `reel-compose.js:563-564`). Only the temp-dir slug is sanitised (`:179`).
- `/health` and `/ping` are anonymous.

**onde-server to encoder:** `REEL_ENCODER_URL`, token header only when set (`services/reel.js:442-450,528-530`).

## 4. Files, configuration and dependencies

**Environment and config:**
- Secrets used: `SUPABASE_SERVICE_KEY` (service-role client, `db.js:6-10`), `SUPABASE_JWT_SECRET`, `API_SECRET[_KEY]`, `HTTP_USER/PASS`, Firebase, R2, Cloudflare, TikTok, Google, Discord, Facebook, ElevenLabs, Anthropic, `COOLIFY_API_TOKEN`.
- Security switches: `DEVICE_ROUTES_REQUIRE_AUTH`, `TRUST_CF_CONNECTING_IP`, `CORS_EXTRA_ORIGINS`, `OWN_AUTH_WEB_REDIRECTS` / `OWN_AUTH_APP_CALLBACK`, `REEL_ENCODER_TOKEN`, `R2_PUBLIC_BASE_URL` (which also sets the slide allowlist origin), `REEL_AUDIO_DIR`, `FFMPEG_PATH`, `PYTHON_BIN`.
- `VITE_TENNIS_API_*` fallbacks remain (`tennis.js:19-22`).

**Files:**
- Audio ids resolve only against a listing of `REEL_AUDIO_DIR` (`reel-compose.js:123-132`).
- ffmpeg is spawned with temp paths. The ffmpeg path is resolved via `execFileSync python3` (`reel-compose.js:58`).

**Deployment:**
- `Dockerfile` runs as root, `COPY . .` (excluded by `.dockerignore`: `.env*`, `node_modules`, `*.mp4`; `sources/` and `melhores-momentos/` are still copied), runs `npm ci`, and uses unpinned pip `requirements.txt`.
- `package.json` uses caret ranges, and `npm ci` uses the lockfile.
- The scripts reference `workers/fixtures-fetcher.js` and `update-matches.js`, which do not exist.
- No CI exists in scope.

**Secrets scan:** no live secrets found in scope. `test/ops.test.js:43` has an AKIA-shaped fixture (test data).

## 5. Outbound data and worker inputs

The workers (`live-sync`, `notification-engine`, `sport-notifications`, `campaign-scheduler`) read API-Football, YouTube and Supabase rows (sports tables, `notifications_campaigns`, `notif_claim_due_campaigns`) and turn them into push text through `services/notification.js`. **N5 is still present:** the scheduler does not re-check stored campaign content. The workers start unless `DISABLE_WORKERS==='true'`; the scheduler is independent of that flag (`server.js:190-202`).

## 6. Summary for the run-1 deltas

**(a) What changed since run 1:**
- Admin auth moved to Bearer admin tokens, with Basic as an env-conditional fallback.
- New `/admin/tools`.
- New CORS origins.
- New device binding.
- New `clientIp`.
- Gating of `/cloudflare`, `/api/social`, `/admin/standings`, `/fixtures-rounds/admin` and the `/fixtures` admin routes.
- Input validation on trophies, videos, rounds, slides, voice and `imageId`.
- SQL 03, and SQL 02 rebased on it.

**(b) Conditions under which the new controls actually apply:**
- Basic stays live while `HTTP_USER` and `HTTP_PASS` are both set.
- Device auth applies only with `DEVICE_ROUTES_REQUIRE_AUTH=true`, with the heartbeat exception.
- The CF header is trusted only with `TRUST_CF_CONNECTING_IP=true`. Otherwise the last XFF hop is used, which assumes one proxy.
- The slide allowlist follows `R2_PUBLIC_BASE_URL`.
- The voice cap is set by `MAX_VOICE_TEXT_CHARS`.
- The trophies limit is set by `TROPHIES_RATE_LIMIT`.
- A forced video refresh requires Basic only; admin tokens are not accepted there.

**(c) Run-1 items still present:**
- **Still present:** C9 (partly), C10/N10 (plus FCM-token reassignment for a signed-in user), N5, N7, N8, N13, N14, the C3 cap, the N1–N3 sidecar caps, `.or()` injection in fixtures and transfers, the unbounded `video_url` download, Facebook email treated as verified, and the full environment inherited by the sidecar.
- **New:** the public `/standings?ttl=0` forced refresh plus shared-cache upsert, which was not caught in run 1.
- **New:** the SQL 03/02 ordering hazard.
