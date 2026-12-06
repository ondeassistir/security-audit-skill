## Recon 1d: local execution and deployment visibility (onde-server @ aeab46f)

### Changes since run 1 (e794c3a → aeab46f, 7 commits: 57cb70e, f21c274, 7514161, 3a31e0f, 038073d, 2acefb1, aeab46f)
- **Build and deploy definitions did not change.** `Dockerfile`, `.dockerignore`, `render.yaml`, `package*.json`, `reel-encoder/*` and `image-generator/*` are all outside the diff.
  - The Coolify image still copies the whole repo, `sources/` included (`Dockerfile:44`), runs as root (no `USER`), exposes 3000 and starts with `node server.js` (`Dockerfile:62`).
  - `render.yaml:38-41` still declares `HTTP_USER`/`HTTP_PASS`.
- **New test file:** `test/security-fixes.test.js` (143 lines). `test/own-auth*.test.js` gained a `bindDeviceUser` test and a `TRUST_CF_CONNECTING_IP` test.
- **New modules:** `middleware/client-ip.js` and `routes/admin-tools.js`, mounted at `server.js:178`.
- **New controls and the exact conditions under which they apply:**
  - **`requireBasicAuth`** (`middleware/auth.js:113-125`):
    - A `Bearer` header goes to `requireOpsAdmin`, which checks the JWT with `SUPABASE_JWT_SECRET` and then looks up `admin_users`. The result is cached per token for 5 minutes (`middleware/ops-admin.js:12-41`).
    - **Basic still passes whenever `HTTP_USER` and `HTTP_PASS` are both set** (`auth.js:138-146`, compared in constant time).
    - Whether Basic is really closed in production therefore depends on deployed env.
  - **`requireAdminOrApiKey`** (`auth.js:205-213`): the `API_SECRET_KEY` comparison is now constant time. A non-matching Bearer falls through to the admin check.
  - **`bindDeviceUser`** (`auth.js:173-198`):
    - A request with no token is accepted unless `DEVICE_ROUTES_REQUIRE_AUTH === 'true'`.
    - Even with that flag on, a `/app/heartbeat` with no `user_id` is still allowed (`auth.js:153-157`).
    - When a Bearer token is sent, the body's `user_id` is bound to the token's user.
  - **`clientIp`** (`middleware/client-ip.js:13-24`): uses the last `X-Forwarded-For` hop, then `req.ip`. `CF-Connecting-IP` is used only when `TRUST_CF_CONNECTING_IP === 'true'`.
  - **`ipRateLimit`**: in memory, per process, fixed window, wiped completely once it holds 20k keys (`client-ip.js:30-50`). Used by `/trophies` at `TROPHIES_RATE_LIMIT` (default 30/min, `routes/trophies.js:33`).
  - **Admin gates on mounts** (`server.js:155,164,172-174,178`):
    - `/admin/standings`, `/cloudflare`, `/admin/tools` and `/fixtures-rounds/admin` (`routes/fixtures-rounds.js`) use `requireBasicAuth`.
    - `/api/social` uses `requireOpsAdmin`, except `GET /template-backgrounds` (regex at `server.js:173`).
    - `ensureAdmin` in `routes/fixtures.js:37` is now `requireBasicAuth`.
  - **Reels:**
    - `allowedSlideUrl` allows only `https` URLs under the `R2_PUBLIC_BASE_URL` origin plus `/social-media/`, with no redirects, a 20 s timeout and a 15 MB cap (`services/reel.js:227-256,285`).
    - ElevenLabs `voice_id` must match `^[A-Za-z0-9]{1,64}$`, and text is capped at `MAX_VOICE_TEXT_CHARS` (default 2500) (`reel.js:384-389`).
  - **`match-videos`:** a forced refresh needs Basic (`routes/videos.js:92`). Because Basic is meant to be removed, nobody can force a refresh, and an uncached match still triggers one anonymous fetch.
  - **SQL:** `sql/own-auth/03_sign_in_hardening.sql` is new and adds `user_deleted`, which is mapped to 403 at `services/own-auth.js:435`.
- **Run-1 items still present in this area:**
  - **N8:** the reel-encoder token check fails open and is not constant time: `return !TOKEN || req.headers['x-reel-token'] === TOKEN` (`reel-encoder/server.js:230`).
  - Both the encoder (`reel-encoder/server.js:267`) and the Flask sidecar (`image-generator/app.py:384-386`) bind `0.0.0.0`.
  - The sidecar inherits the full parent environment (`services/image-generator.js:93`).
  - Container runs as root and copies the whole repo (see above).
  - The campaign scheduler ignores `DISABLE_WORKERS` (`server.js:199-202`).
  - C10/N10 are still open by default.

### 1. Offline tests and fixtures usable with dummy data inside the sandbox
`node_modules` is absent. The parent stubs (`run-2/tools/stubs/register.mjs`, `hooks.mjs`) map express, supabase-js, axios, dotenv, cors, firebase-admin, the Anthropic SDK, the S3 client, jose, ffmpeg-static and minimist. Any other bare import resolves to `generic.mjs`.

- **Pure-logic tests that need no stubs or only trivial ones:**
  - `filmes`, `fixtures-scope`, `ops`, `players`, `squads`, `teams`, `sport-alerts` and `firebase-key` (uses `node:crypto`).
  - `short-video` (injected `fetchImpl`).
  - `reel-library`, `notifications`, `sport-notifications`, `volleyball-alerts` and `reel-cover-pipeline`. These set dummy `SUPABASE_*` values and need the supabase stub.
- **`test/security-fixes.test.js`, the best fit for checking trust boundaries.** Which parts work:
  - **Runnable through stubs, no sockets:**
    - `allowedSlideUrl` (L15-26)
    - `cacheKey` (L28)
    - `hasValidBasicAuth` (L34)
    - `ipRateLimit`/`clientIp` with mock req/res (L61)
    - `bindDeviceUser` under `DEVICE_ROUTES_REQUIRE_AUTH` (L120-143)
  - **Need adapting:** L43, L75 and L97 call `app.listen(0)` and then `fetch`. Under the express stub, `listen` is a no-op (`stubs/express.mjs:116`) and `fetch` is globally replaced (`hooks.mjs:3-10`). These must be rewritten to use `__expressApps[0].dispatch(...)`, or run against real express (not available).
- **`own-auth-part2.test.js`:** the new `bindDeviceUser` test (L337-357) is usable with HS256 tokens through the jose stub.
- **`own-auth.test.js`:** **not loadable.** It imports `generateKeyPair`, `exportJWK` and `createLocalJWKSet` (L5), which the jose stub lacks (`stubs/jose.mjs` exports only `SignJWT`, `jwtVerify`, `createRemoteJWKSet` and `decodeJwt`). Its route tests use real sockets (L214-216).
- **Not runnable:**
  - `reel-compose.test.js` needs real `ffmpeg-static` plus `execFileSync`.
  - `image-generator/test_cover.py` needs `config_soccer`/`cover`; Flask and pytz are absent locally, Pillow 13.0.0 is present.
  - `reel-encoder/selftest.js` hits a live endpoint and R2.
- **Whole-app harness from run 1:** import `server.js` with `DISABLE_WORKERS`, `DISABLE_IMAGE_GENERATOR` and the scheduler flags set to off, then dispatch through the real middleware. This can exercise every new gate:
  - `HTTP_USER`/`HTTP_PASS` set vs unset
  - `DEVICE_ROUTES_REQUIRE_AUTH`
  - `TRUST_CF_CONNECTING_IP`
  - `SUPABASE_JWT_SECRET` (32+ characters)
- **Stub caveats:**
  - `express.json`/`text`/`raw` are passthroughs, so the 15 MB and 5 MB body limits are not enforced (`server.js:94`, `routes/admin-tools.js:50`).
  - The stub fetch response has no `body` stream, so `readCapped` (`reel.js:245`) throws unless the harness supplies `__fetchResult` with a body.

### 2. Processes that could run in an isolated loopback namespace
- **Candidates:**
  - `server.js` (port 3000) with workers, scheduler (`NOTIFICATION_SCHEDULER_ENABLED=false`, `NOTIFICATION_JOURNEYS_ENABLED=false`) and sidecar disabled. Supabase points at `127.0.0.1:9`. It still needs real npm deps for a socket run.
  - `reel-encoder/server.js` (8080) with `REEL_ENCODER_TOKEN` unset or set. Only `@aws-sdk/client-s3` is missing (stub) and it needs ffmpeg (`/usr/bin/ffmpeg` exists).
  - The Flask sidecar is **not** a candidate: Flask is not installed.
- **Blocker:** loopback is DOWN in a fresh netns.
  - A probe of `unshare --net` gave `ENETUNREACH` on 127.0.0.1.
  - The `sandbox.sh:31` comment "loopback up if possible" has no command behind it, and no `ip` binary exists.
  - So no socket-based test works today. The in-process stub dispatch is the only path.
  - Bringing `lo` up would need a parent-side step (e.g. an ioctl as root before `setpriv`).

### 3. Commands prohibited for this run
- **Dependency fetches:** `npm install`/`npm ci` (root and `reel-encoder/`), `pip install -r image-generator/requirements.txt`, `pip install imageio-ffmpeg`. The `ffmpeg-static` postinstall downloads about 80 MB.
- **Builds and deploys:** `docker build` (`Dockerfile`, `reel-encoder/Dockerfile`), and the Render build and start commands (`render.yaml:8,11`).
- **Paid or provider APIs and shared state:**
  - `node reel-encoder/selftest.js <url>` writes and deletes R2 objects.
  - All `package.json` worker scripts: `youtube-worker*` (YouTube quota), `sync-kickoffs`/`sync-scores`/`update-broadcasts` (API-Football plus Supabase writes), `fetch-fixtures*` and `update-matches*` (target files are absent from `workers/`).
  - `npm start` or `npm run dev` with real env: workers, scheduler, FCM, Anthropic, ElevenLabs, R2, Cloudflare Images, and the Coolify API via `/ops`.
  - Applying any `sql/**` to Supabase.
  - Anything that sources a real `.env`.
- **Allowed:** `npm test` / `node --test` only inside `sandbox.sh` with stubs, never on the host.

### 4. Deployed facts that need validation if decisive
- **Basic-credential env:** whether `HTTP_USER`/`HTTP_PASS` are unset on Coolify (and Render). If set, every `requireBasicAuth` mount accepts Basic.
- **Other env flags:**
  - `DEVICE_ROUTES_REQUIRE_AUTH` (REMEDIATION says not yet set)
  - `TRUST_CF_CONNECTING_IP`
  - `SUPABASE_JWT_SECRET` set and 32+ characters
  - `DISABLE_WORKERS=true` on Coolify
  - scheduler flags and `SERVER_LABEL`
  - `R2_PUBLIC_BASE_URL` (the slide allowlist origin, `services/reel-compose.js:78`)
  - `REEL_ENCODER_TOKEN` on the encoder (N8)
  - `TROPHIES_RATE_LIMIT`, `MAX_VOICE_TEXT_CHARS`
- **Network and proxy:**
  - Traefik appends the real peer as the last `X-Forwarded-For` hop, which `clientIp` assumes.
  - Whether ports 5001 and 8080 are reachable from outside or from other containers on the Coolify network.
  - Cloudflare Access in front of `dashboard.ondeassistir.tv`.
  - The origin is not proxied through Cloudflare yet.
- **Data and resources:**
  - Supabase: SQL 02/03 applied, `admin_users` contents, service-role key scope.
  - Container limits (Coolify 2g on the encoder).
  - Render actually runs c9de73e, not this tree.
- **Key hygiene:** rotation of `COOLIFY_API_TOKEN`, `API_SECRET_KEY` and the other keys listed in REMEDIATION.

### 5. Final active source path per deployment mode (where the repo fixes it)
- **Coolify `onde-server-api` (Dockerfile):**
  - `/app/server.js`, run by node 22-bookworm-slim. No heap cap.
  - Sidecar `/app/image-generator/app.py` via `/opt/venv/bin/python3` (`Dockerfile:50`), listening on 5001.
  - ffmpeg is `/usr/bin/ffmpeg`.
  - Workers run unless `DISABLE_WORKERS=true`; the scheduler always starts.
- **Coolify reel-encoder** (`reel-encoder/Dockerfile`, context is the repo root):
  - `/app/server.js`, built from `reel-encoder/server.js`.
  - Plus `/app/services/reel-compose.js` and `/app/assets/reel-audio`, with `PORT=8080`.
- **Render** (`render.yaml`):
  - `node --max-old-space-size=192 server.js`, `PYTHON_BIN=python3` from PATH.
  - Workers are on (no `DISABLE_WORKERS`).
  - The deployed commit is not this one, so it is not deterministic from this tree.

### 6. Can the local platform enforce the required controls? (`run-2/tools/sandbox.sh`, identical to run 1 apart from paths)
| Control | Status |
|---|---|
| Empty allowlisted env | **Yes.** `env -i` plus fixed vars; extra `K=V` must match a regex (L19-23, L42-44) |
| No external network | **Yes.** `unshare --net`; loopback is also down (see section 2) |
| Read-only target | **Yes.** Bind remount ro (L36) |
| Read-only run directory | **Yes** (L37) |
| Read-only toolchain mounts | **No.** `/opt/node22` and `/usr` are not remounted; protection is DAC only (root-owned 755, runs as uid 65534) |
| Scratch-only writes | **Mostly.** 64 MiB tmpfs on `$S/run`. World-writable `/tmp`, `/var/tmp`, `/run/lock`, `/var/lib/php/sessions` and `/dev/shm` are covered by ro tmpfs (L32-34); the rest is DAC-protected |
| CPU | `prlimit --cpu=60` |
| Memory | `--as=2 GiB` (RLIMIT_AS, not a cgroup). cgroup v1 memory and pids controllers exist but are unused |
| Processes | `--nproc=128`, counted per uid 65534 and shared host-wide |
| File size | `--fsize=20 MiB` |
| Disk | tmpfs 64 MiB |
| Wall clock | `timeout -k 5 90` |
| Output | capped at 256 KiB |
| Other | PID namespace, `no_new_privs`, no seccomp |

**Verdict:** target-controlled execution is permitted for in-process stub harnesses. The gaps are toolchain read-only enforced only by DAC, and no working loopback.

### 7. Promotion of scratch files (`run-2/tools/promote.py`)
| Requirement | Status |
|---|---|
| Path confinement | **Present.** Rejects absolute paths and `.`, `..` or empty components |
| No-follow descriptor traversal | **Present.** `O_DIRECTORY` + `O_NOFOLLOW` walk from a scratch dir fd (L12,25-42) |
| Nonblocking regular-file source check | **Present.** Source opened `O_NOFOLLOW` + `O_NONBLOCK`, must be a regular file with `nlink==1`, re-checked after reading (L58-75) |
| No-follow traversal of destination parents | **Present.** Exclusive `mkdir` (L77) |
| Exclusive destination creation | **Present.** `O_CREAT` + `O_EXCL` + `O_NOFOLLOW` (L78) |
| Per-file size bound | **Present.** 256 KiB |
| Cumulative size bound | **Present.** 1 MiB per invocation |

Minor gaps:
- A failed write can leave a partial destination.
- The source fd leaks on error.
- The base `scratch`/`artifacts` path is opened with `O_NOFOLLOW` only on its last component; the earlier parts are parent-owned.

Practical limit: anything the target writes lands on the tmpfs inside the private mount namespace and disappears when the sandbox exits. Only parent-written `scratch/out/<name>.txt` and harness files can be promoted as evidence.
