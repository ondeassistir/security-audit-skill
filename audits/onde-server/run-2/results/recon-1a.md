# onde-server recon 1a: product, stack and local operation (run 2, commit `aeab46f`)

## 0. What changed since run 1 (`e794c3a` to `aeab46f`)

The worktree is not shallow. Seven commits were added: `57cb70e` (audit fixes), `f21c274`, `7514161`, `3a31e0f`, `038073d`, `2acefb1` and `aeab46f`. They change 21 files (+771/−120).

The run-1 REMEDIATION says the live Coolify commit is `2acefb1`. The target is one commit newer: `aeab46f` ("a signed-out heartbeat may skip the token").

**(a) Facts that changed in my area**

- **New router.** `routes/admin-tools.js` is mounted at `/admin/tools` behind `requireBasicAuth` (`server.js:39,178`). It has three routes:
  - `PUT /r2/:key`: the key must be in an allow-list of 3 feed files; body up to 5 MB; written with the server's R2 key (`admin-tools.js:21-26,49-71`).
  - `GET /r2-check` (`admin-tools.js:73`).
  - `GET /api-football/:endpoint`: only `fixtures` and `teams`; query keys must match `^[a-z_]{1,20}$` and values are at most 100 characters (`admin-tools.js:84-109`).
- **`requireBasicAuth` has new semantics** (`middleware/auth.js:113-125`):
  - A `Bearer` token is sent on to `requireOpsAdmin` (valid JWT plus a row in `admin_users`).
  - `Basic` is accepted only through `hasValidBasicAuth`, a SHA-256 plus `timingSafeEqual` comparison (`auth.js:128-143`).
  - With no credentials it returns 401 JSON. The old 500 for missing `HTTP_USER`/`HTTP_PASS` is gone.
- **`requireAdminOrApiKey`** (`auth.js:205-213`): a Bearer value that is not `API_SECRET_KEY` (compared constant-time) now falls through to `requireBasicAuth`, and so to `requireOpsAdmin`. It no longer returns 401.
- **New `middleware/client-ip.js`:**
  - `clientIp` uses the last `X-Forwarded-For` hop. `CF-Connecting-IP` is trusted only when `TRUST_CF_CONNECTING_IP=true` (`client-ip.js:13-24`).
  - `ipRateLimit` is an in-memory fixed window with at most 20k keys. When full, the map is cleared (`client-ip.js:30-50`).
  - `routes/own-auth.js:43` now sets `clientKey = clientIp`.
- **Mounts in `server.js`:**
  - `/admin/standings` and `/cloudflare` are now gated (`server.js:155,164`).
  - `/api/social` is gated by `requireOpsAdmin` except `GET /template-backgrounds[/:file]` (`server.js:173-174`).
- **CORS allow-list** (`server.js:71,79`): adds `dashboard.ondeassistir.tv` and the pattern `^https://([\w-]+\.)?onde-admin\.pages\.dev$`. The lovable wildcard patterns and `credentials: true` are unchanged (`server.js:80-81,90`).
- **Route-level gates:**
  - `fixtures.js:37`: `ensureAdmin = requireBasicAuth`.
  - `fixtures-rounds.js:147`: `/admin` is gated. The public `ttl=0` is dropped, and `league`/`season` must be numeric (`fixtures-rounds.js:23-80`).
- **`routes/notifications.js:352-441`:** the subscription routes take the user from the token. A `user_id` that differs gets 403.
- **`routes/fcm.js:177,380`:** `/register-fcm-token` and `/app/heartbeat` use `bindDeviceUser` (`auth.js:167-198`).
- **Input caps and validation:**
  - `trophies.js`: at most 20 numeric ids, de-duplicated, plus `ipRateLimit` (`TROPHIES_RATE_LIMIT`, default 30/min).
  - `videos.js`: canonical `KNOWN_REGIONS`, a numeric `matchId`, and `refresh=true` honoured only when `hasValidBasicAuth`.
  - `cloudflare.js:180-187`: `imageId` must match a regex and is encoded.
  - `filmes.js`: JSON cache key.
- **`services/reel.js`:**
  - `allowedSlideUrl` allows https only, on the same origin as `R2_PUBLIC_BASE_URL`, under `/social-media/`. It rejects dot segments and `%2e%2e`, `%2f`, `%5c`. Fetches use `redirect:'error'`, a 20 s timeout and a 15 MB cap.
  - `voiceId` must match `^[A-Za-z0-9]{1,64}$` and is encoded. Narration text is capped at `MAX_VOICE_TEXT_CHARS` (default 2500).
  - The reel lock is released even when `mkdtemp` fails.
- **SQL:**
  - New `sql/own-auth/03_sign_in_hardening.sql`: linking needs `email_confirmed_at` (`:55`); a new user keeps the email only if it is verified and not already held (`:62-66`); a deleted user is refused with `user_deleted` (`:43-46`).
  - SQL 02 is rebased onto 03, with Discord added (`02_…sql:1-115`).
  - The documented order is now 01, then 03, then 02 (`docs/own-auth.md:66`). `services/own-auth.js:435` maps `user_deleted` to 403.
- **Tests:** new `test/security-fixes.test.js` (8 tests); `own-auth*.test.js` extended.

**(b) New controls and the conditions under which they apply**

- **Basic Auth on admin mounts:** works only while both `HTTP_USER` and `HTTP_PASS` are set (`auth.js:138`).
  - REMEDIATION says these are removed in production. `render.yaml:44-47` still declares both.
- **Forced YouTube refresh:** needs Basic, so with Basic removed nobody can force one (`videos.js:92`).
- **Device routes** (`auth.js:167-173`, `anonymousDeviceCallAllowed` at `auth.js:153-157`):
  - With no Bearer token, the request is accepted unless `DEVICE_ROUTES_REQUIRE_AUTH=true`.
  - Even with the flag on, `POST /app/heartbeat` with no `user_id` and only `fcm_token` is still allowed anonymously.
  - With a Bearer token, `user_id` must match the signed-in user.
- **CF header:** `CF-Connecting-IP` is trusted only with `TRUST_CF_CONNECTING_IP=true`.
- **Slide allow-list:** follows `R2_PUBLIC_BASE_URL`, which defaults to `https://pub-f578…r2.dev` (`services/reel-compose.js:78-81`).
- **Ops-admin token cache:** 5 minutes, cleared when it exceeds 500 entries (`ops-admin.js:12-13,39`). This now also covers every `requireBasicAuth` Bearer path.

**(c) Run-1 open items still present**

- **N8:** the reel-encoder fails open when `REEL_ENCODER_TOKEN` is unset (`reel-encoder/server.js:64,230`). The token is also compared non-constant-time.
- **`requireApiKey` and `requireApiSecret`** still compare with `!==` (`auth.js:41,61`).
- **`DELETE /unregister-token/:token` is anonymous** (`fcm.js:221`). `GET /stats` (`fcm.js:348`) has no middleware either; it is mounted at `/` (`server.js:169`).
- **N13:** the anonymous API-Football proxies have no limit. **N14:** `/api/tennis/tournament/:id` has no auth (`tennis.js:16`).
- **Facebook email is treated as verified whenever present** (`services/own-auth.js:124-125,135`). SQL 03 now requires a confirmed account owner before linking, but a Facebook email still counts as verified.
- **Sidecar exposure:** the sidecar binds `0.0.0.0` (`image-generator/app.py:386`) and inherits the full parent environment minus `PORT` (`services/image-generator.js:93-94`).
- **Dockerfile:** runs as root (no `USER`) and copies the whole tree with `COPY . .` (`Dockerfile:43`). `.dockerignore` excludes only `.git`, `node_modules` and env/log/mp4 files, so `sources/` and similar folders are still included.
- **`/api/social` has no cap on match ids (C3).** The N1–N3 Pillow previews have no size or path caps.
- **No `trust proxy` setting.** `clientIp` assumes the nearest proxy appends exactly one hop.

## 1. Product, users, operators, trust-sensitive actions

**Product.** Consolidated backend for the ondeassistir.tv / onde-futebol sports-listings site, the Android app and the admin panel (`server.js:1-7`, `package.json:4`). It serves football, tennis and film data, FCM push, social-media image/reel/caption generation, its own sign-in (`/auth`, `server.js:147`) and an ops dashboard (`/ops`, `server.js:150`).

**Users and operators**

| Principal | How they are recognised |
|---|---|
| Anonymous internet | Routes with no middleware |
| App users | HS256 JWT checked by `requireUser` (`auth.js:74-100`) |
| Admins | Bearer token plus `admin_users` through `requireOpsAdmin` (`ops-admin.js:15-47`), or the transitional Basic pair |
| Service callers | `API_SECRET_KEY` (`auth.js:22,205`) and `API_SECRET` (`auth.js:58`; page-content routes `page-content.js:450,479,535`) |
| Reel-encoder caller | `X-Reel-Token` |

**Trust-sensitive actions**

- **Push sends:** `fcm.js:242,283,317` (send-event, send-bulk, send-to-all) and `campaign.js:138`.
- **Device registration:** token registration and heartbeat (`fcm.js:177,380`).
- **Team subscriptions:** `notifications.js:369-536`.
- **Sign-in and account linking:** `/auth/*`.
- **Ops controls:** Coolify run, restart and redeploy (`routes/ops.js:22`).
- **Storage and image writes:** R2 feed-file writes (`admin-tools.js:49`) and Cloudflare Images upload/delete.
- **Paid AI and publishing:** Anthropic, ElevenLabs, TikTok, YouTube and Facebook publishing (`social.js:213-1434`).
- **Shared-cache writes:** `rounds_cache` and standings.
- **All DB access uses the service-role client** (`db.js:6-10`).

## 2. Languages, frameworks, runtimes, deployment

- **Node** (engines `>=22`), ESM, Express 4.
- **Dependencies** (`package.json:28-41`): `@anthropic-ai/sdk ^0.78`, `@aws-sdk/client-s3`, `@supabase/supabase-js ^2.57`, `axios`, `cors`, `dotenv`, `ffmpeg-static`, `firebase-admin ^12`, `jose ^5.10`, `minimist`, `tslib`. A `package-lock.json` is present.
- **Python Flask sidecar** (`image-generator/app.py:23,35`). Requirements are minimum versions, not exact pins: `Flask>=3.1`, `Pillow>=11`, `requests`, `pytz`, `imageio-ffmpeg` (`image-generator/requirements.txt`).
- **Coolify image** (`Dockerfile`):
  - Base `node:22-bookworm-slim`; apt installs `python3`, `python3-venv` and `ffmpeg`.
  - A venv at `/opt/venv`, then `npm ci --omit=dev`.
  - `EXPOSE 3000` and a HEALTHCHECK on `/health`.
  - Environment sets `NODE_ENV`, `PORT=3000`, `IMAGE_GENERATOR_PORT=5001`, `PYTHON_BIN` and `FFMPEG_PATH`.
- **Render (legacy):** `render.yaml` runs `npm install && pip install …` and `node --max-old-space-size=192 server.js`. It declares env vars only (`sync:false`), including `HTTP_USER`/`HTTP_PASS`.
- **reel-encoder** (`reel-encoder/Dockerfile`): `node:22-alpine` plus apk ffmpeg, its own `package.json` (only `@aws-sdk/client-s3`), listens on `0.0.0.0:8080`. Its build context is the repo root, and it copies `services/reel-compose.js` and `assets/reel-audio`.

## 3. Entry points and subsystem boundaries

- **`server.js`** binds `0.0.0.0:PORT` (`:183`). After listening it starts:
  - Firebase.
  - The workers, unless `DISABLE_WORKERS=true` (`:190-197`): `workers/live-sync.js`, `notification-engine.js` and `sport-notifications.js`.
  - `campaign-scheduler.js`, always (`:202`).
  - The Python sidecar, unless `DISABLE_IMAGE_GENERATOR=true` (`:206`).
- **`workers/youtube-worker.js`** is a CLI only (`package.json:13-16`).
- **Inline handlers in `server.js`:** `GET /health` (`:97`) and `GET /match-details` (`:114`).
- **Mounts** are at `server.js:147-178` (listed in section 0).
- **Sidecar:** spawned by `services/image-generator.js:89-103` and called at `http://127.0.0.1:5001` (`:22`). It listens on `0.0.0.0` (`image-generator/app.py:386`).
- **Encoder:** `services/reel.js:442-450` POSTs to `REEL_ENCODER_URL` with the optional `X-Reel-Token`. The encoder routes are `GET /health|/ping|/container-health` and `POST /compose`, matched on the last path segment (`reel-encoder/server.js:225-254`).
- **SQL:**
  - `sql/own-auth/01-03`: `SECURITY DEFINER` functions, `search_path ''`.
  - `sql/sport_notifications.sql`, `sql/fixtures-single-table/`, `sql/wiki-migration/`, `sql/ops-dashboard/`.
- **Note:** the `package.json:17-23` scripts point to `workers/fixtures-fetcher.js` and `workers/update-matches.js`, which do not exist.

## 4. Build and test commands that could run offline (not run)

- **`npm test`**, i.e. `node --test "test/*.test.js"` (`package.json:10`).
  - Needs `node_modules`, which is absent.
  - Writes: none, except `reel-compose.test.js`, which uses `mkdtempSync` under `os.tmpdir()` and runs `ffmpeg` through `ffmpeg-static`.
- **Tests that need packages:**
  - `express`: `own-auth*`, `security-fixes`.
  - `jose`: `own-auth*`.
  - `ffmpeg-static`: `reel-compose`.
  - Transitively `@supabase/supabase-js` and `axios`: `security-fixes` imports `services/reel.js` and `routes/filmes.js`; `notifications` imports `routes/fcm.js`; `sport-notifications`.
  - `security-fixes.test.js:5-7` sets placeholder Supabase env pointing at `127.0.0.1:9`.
- **Pure-relative imports, likely zero-dependency** (run 1 ran these): `filmes`, `fixtures-scope`, `ops`, `players`, `short-video`, `sport-alerts`, `squads`, `teams`. `firebase-key` imports `services/firebase.js`, which pulls in `firebase-admin`.
- **Python:** `image-generator/test_cover.py` needs Pillow. Flask is not needed for it.
- **Inputs processed:** test fixtures only, plus `test/*` and `services/*`.
- **The parent sandbox is the bounded route** for running the real `server.js` with stubs: `/home/user/security-audit-skill/audits/onde-server/run-2/tools/sandbox.sh` (no network, read-only target, 64 MiB tmpfs, uid 65534, env allow-list), with `tools/stubs/`.
- **Build commands are not runnable offline:** `docker build .`, `docker build -f reel-encoder/Dockerfile .`, `npm ci`, `pip install`.

## 5. Comparable software

- **`services/own-auth.js` and `docs/own-auth.md:3-38`** explicitly reimplement Supabase Auth (GoTrue): the same `auth.users` and `auth.identities` rows, HS256 tokens that PostgREST and RLS accept, rotating refresh tokens, carry-over of Supabase refresh tokens, and a Discord PKCE code flow. GoTrue is the baseline.
- **Linking difference:**
  - GoTrue links accounts by email only when the provider asserts the email is verified.
  - SQL 03 matches that and also requires the existing account's email to be confirmed.
  - But Facebook emails are treated as verified whenever present (`services/own-auth.js:124`).
- **No other source-grounded comparable.**

## 6. Missing toolchains and runtime limits

- **Present:** node v22.23.5 (`/opt/node22/bin/node`), npm, `/usr/bin/ffmpeg`, Python 3.13.18 with Pillow 13.0.0.
- **Missing:** `node_modules` and `reel-encoder/node_modules`; Flask and `pytz` are not importable.
- **Docker** is installed but the daemon is unusable.
- **Not visible in the repo:** no Supabase, Postgres or Firebase, and no production env values. Whether `HTTP_USER`/`HTTP_PASS`, `DEVICE_ROUTES_REQUIRE_AUTH`, `TRUST_CF_CONNECTING_IP`, `REEL_ENCODER_TOKEN` and `R2_PUBLIC_BASE_URL` are set can only come from REMEDIATION.md, not from source.
- **SQL behaviour** can only be checked statically, because no database is available.
- **Secrets:** none read or printed. The only fixed value seen is the public R2 default origin at `services/reel-compose.js:80`, which is a URL, not a secret.
