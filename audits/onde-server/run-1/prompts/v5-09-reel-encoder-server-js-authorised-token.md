You are a fresh, independent `research` record verifier (Phase 5) in a defensive, source-first audit of the onde-server repository at /home/user/onde-server (commit e794c3a). You did not hunt this candidate, did not perform its Phase 3 validation, and did not write this record. Check the structured record below against the current source with fresh eyes; do not rely on any hunter write-up.

# Phase 5 contract (verbatim from VALIDATION-AND-REPORTING.md)

### Phase 5: Verify the final records with fresh eyes

Launch one fresh `research` verifier per final `confirmed` and `needs_validation` record, in parallel. This verifier checks the structured record, not the hunter write-up, and remains inside source/local boundaries.

In a `quick` run, Phase 3 and Phase 5 merge: the Phase 3 verifier also performs these record checks and returns the final schema-shaped record, so each candidate gets one fresh independent reviewer instead of two. Every other profile keeps the two passes separate. Never skip independent review of a `confirmed` record in any profile.

For `confirmed`, require it to check:

1. Every repository-relative trace/evidence path, line, scope, and described operation.
2. Real entry interface and exact local input shape.
3. Every condition, parser/policy step, source-visible preventing layer, and observed local result.
4. Affected principal/resource and demonstrated impact.
5. Severity separation: realistic likelihood, demonstrated impact, overall no greater than impact.
6. Remediation strategy and any `code_changes`, including whether the fix enforces the invariant without merely moving trust.

For `needs_validation`, require it to check:

1. The source path is real and supports only the `claimed_root_cause` stated.
2. Every listed blocker is decisive and not already answerable locally.
3. The candidate names a boundary and a possible concrete result rather than a generic concern.
4. At least one validation-plan field is present and exact. `local` uses a bounded fixture; `deployment` asks an owner to observe a configuration, identity, route, policy, or runtime fact. Do not invent a plan for an inapplicable context, and never send audit traffic to a deployment.
5. The fingerprint matches prior/current records for the same root cause.

Each verifier returns exactly one JSON object: `{"decision":"verified","fingerprint":"..."}` or `{"decision":"replace","reason":"...","record":{...}}`, with no surrounding prose. A replacement record must match its `confirmed`, `needs_validation`, or `rejected` schema branch. Treat a malformed or prose-wrapped Phase 5 result the same way as in Phase 3: discard it without repairing it and re-run with a fresh verifier when the budget permits.

Do not apply a Phase 5 replacement as final when it promotes a record to a stronger verdict, including any promotion to `confirmed`, or materially changes the root cause, trace, execution input or observed result, demonstrated impact, or severity. Give that complete replacement to a new independent verifier that did not hunt, perform Phase 3 validation, or propose the Phase 5 replacement. The new verifier rechecks the current source and independently reproduces any decisive local result under the execution boundary, then returns `verified` or another replacement. Apply a material replacement only after this fresh verification. If another material replacement results, repeat with a fresh verifier. If budget or independence is unavailable, remove the disputed record from `findings.json`, keep its ledger unit as an unresolved candidate, and set `run_status: "incomplete"` with an exact `incomplete_reason`. Non-material wording or repository-line corrections may be applied directly when they do not change meaning or evidence.

After every applied replacement, rerun both validators and update linked ledger decisions. If a final verifier identifies a separate root cause, assign a new fingerprint and send it through independent candidate validation before inclusion. Set `run_status: "complete"` only when every ledger candidate has an independent final disposition and every retained record passes Phase 5.

Do not verify only `confirmed` records. A misleading `needs_validation` handoff wastes owner time and can preserve a false premise.

# Final record under review (verdict: needs_validation)

```json
{
  "verdict": "needs_validation",
  "fingerprint": "reel-encoder/server.js:authorised:token-fail-open",
  "title": "Reel encoder accepts unauthenticated /compose jobs and writes public R2 reels when REEL_ENCODER_TOKEN is unset",
  "description": "The reel-encoder is a separate Coolify app (Node http on 0.0.0.0:8080) that holds R2 write credentials. Its README gives it the public domain path https://api.ondeassistir.tv/reel-encoder. Its only access control on POST /compose is authorised() (reel-encoder/server.js:229-231): `return !TOKEN || req.headers['x-reel-token'] === TOKEN`, where TOKEN defaults to '' when REEL_ENCODER_TOKEN is unset (line 64). When the variable is empty, any caller who reaches the service can POST a multipart job (image plus apiFootballId, or key plus image0..N). The service runs ffmpeg and issues PutObject for the resulting MP4 and JPG thumbnail in the public R2 bucket, using the encoder's credentials. On the single-card path, composeAndUpload builds the key as social-media/reels/${apiFootballId}.mp4 from the raw form value. handleCompose sanitises apiFootballId only for the temp-directory name (line 179), while the multi path uses sanitiseReelKey (reel-compose.js:663,686). A caller can therefore also choose keys under other sub-prefixes, for example social-media/reels/multi/<key>.mp4, the object name of a combined reel. The retired Cloudflare Worker failed closed when the token was empty (worker/index.js:70,88). The direct server only logs a startup warning (server.js:269) and serves the request anyway. onde-server sends X-Reel-Token only when its own variable is set (services/reel.js:394), so a deployment with both sides unset runs without errors. I reproduced this independently in the sandbox against the unmodified handler. With the token unset, unauthenticated POSTs returned 200 and wrote social-media/reels/12345.{mp4,jpg} and social-media/reels/multi/day-2026-09-05.{mp4,jpg}. With the token set, a missing or wrong header returned 401 with no S3 calls, and the correct header returned 200. Exploitability in production depends on whether the deployed encoder has a non-empty token and is reachable at the documented public path, and neither fact is visible in the repository.",
  "claimed_root_cause": "authorised() in reel-encoder/server.js treats an empty REEL_ENCODER_TOKEN as 'no authentication required' rather than refusing to serve /compose (fail-open), and the startup path only warns. Secondary, same path: composeAndUpload builds the single-card R2 key from the unsanitised apiFootballId, while the multi path sanitises its key with sanitiseReelKey.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "reel-encoder/server.js",
      "line": 254,
      "scope": "http.createServer handler",
      "description": "POST requests whose last path segment is /compose (e.g. /reel-encoder/compose via the Coolify proxy, or /compose after prefix stripping) are dispatched to the token check and then handleCompose."
    },
    {
      "kind": "propagation",
      "file": "reel-encoder/server.js",
      "line": 64,
      "scope": "module init",
      "description": "TOKEN = process.env.REEL_ENCODER_TOKEN || ''; an unset or empty variable becomes the empty string."
    },
    {
      "kind": "propagation",
      "file": "reel-encoder/server.js",
      "line": 230,
      "scope": "authorised",
      "description": "`return !TOKEN || req.headers['x-reel-token'] === TOKEN;` returns true for every request when TOKEN is empty, so line 257 never rejects."
    },
    {
      "kind": "propagation",
      "file": "reel-encoder/server.js",
      "line": 179,
      "scope": "handleCompose",
      "description": "sanitiseReelKey(key || apiFootballId) is used only to name the temp dir (slug); the raw apiFootballId is kept for the upload."
    },
    {
      "kind": "propagation",
      "file": "reel-encoder/server.js",
      "line": 206,
      "scope": "handleCompose",
      "description": "The caller's uploaded image, optional voice/cover and raw apiFootballId are passed to composeAndUpload."
    },
    {
      "kind": "propagation",
      "file": "services/reel-compose.js",
      "line": 563,
      "scope": "composeAndUpload",
      "description": "videoKey = `social-media/reels/${apiFootballId}.mp4` (thumbKey likewise at 564), built from the raw caller value."
    },
    {
      "kind": "sink",
      "file": "services/reel-compose.js",
      "line": 497,
      "scope": "uploadToR2",
      "description": "PutObjectCommand writes the caller-composed MP4 and JPG to the R2 bucket with the encoder's credentials; the returned URL is under R2_PUBLIC_BASE_URL."
    }
  ],
  "evidence": [
    {
      "file": "reel-encoder/server.js",
      "line": 230,
      "description": "Token check fails open when REEL_ENCODER_TOKEN is empty."
    },
    {
      "file": "reel-encoder/server.js",
      "line": 255,
      "description": "Source comment: nothing in front of the service checks the token any more (the Cloudflare Worker did), so this check is the one that counts."
    },
    {
      "file": "reel-encoder/server.js",
      "line": 269,
      "description": "An unset token only produces a console warning ('requests are unauthenticated'); the server still listens on 0.0.0.0 and serves /compose."
    },
    {
      "file": "reel-encoder/worker/index.js",
      "line": 88,
      "description": "The retired Worker rejected /compose when env.REEL_ENCODER_TOKEN was empty (fail-closed); same pattern at line 70 for /container-health."
    },
    {
      "file": "reel-encoder/README.md",
      "line": 70,
      "description": "Documented Coolify domain is https://api.ondeassistir.tv/reel-encoder, a public path on onde-server's domain (line 77: Coolify strips the prefix)."
    },
    {
      "file": "reel-encoder/README.md",
      "line": 84,
      "description": "REEL_ENCODER_TOKEN is documented as Required because 'nothing else guards this URL'; this is a deployment instruction, not an enforced control."
    },
    {
      "file": "services/reel.js",
      "line": 394,
      "description": "onde-server sends X-Reel-Token only when its own REEL_ENCODER_TOKEN is set, so a both-unset deployment works silently."
    },
    {
      "file": "services/reel-compose.js",
      "line": 563,
      "description": "Single-card R2 key interpolates raw apiFootballId."
    },
    {
      "file": "services/reel-compose.js",
      "line": 686,
      "description": "The multi path builds its key from sanitiseReelKey output (line 663), showing the intended containment the single-card path lacks."
    },
    {
      "file": "services/reel-compose.js",
      "line": 593,
      "description": "sanitiseReelKey collapses anything outside [A-Za-z0-9._-] (including '/') to '-'; it is not applied to the single-card key."
    }
  ],
  "blockers": [
    "Whether the production reel-encoder Coolify app has a non-empty REEL_ENCODER_TOKEN in its runtime environment is a deployment setting not present in the repository; with a non-empty token the /compose path returns 401 to callers without the secret.",
    "Whether https://api.ondeassistir.tv/reel-encoder (or another externally reachable address) actually routes to the reel-encoder container in production is an owner-observed proxy/domain fact; the README states it but no proxy configuration is committed."
  ],
  "validation_plan": {
    "local": "Done independently in the parent sandbox: agents/v3-09-reel-encoder-server-js-authorised-token/artifacts/out/check-1.txt (harness scratch/verify-encoder.mjs, run with NODE_OPTIONS=--disable-wasm-trap-handler because undici's llhttp wasm could not reserve memory under the 2 GiB AS limit). A byte-identical copy of reel-encoder/server.js, with only the './services/reel-compose.js' import pointed at the repo's services/reel-compose.js (the image's COPY layout), was loaded with http.createServer captured and the real handler driven in memory, using the parent S3 stub and /usr/bin/ffmpeg. Token unset, no X-Reel-Token: apiFootballId=12345 returned 200 with PutObject social-media/reels/12345.mp4 and .jpg, and apiFootballId=multi/day-2026-09-05 returned 200 with PutObject social-media/reels/multi/day-2026-09-05.mp4 and .jpg. REEL_ENCODER_TOKEN=dummy-token: a missing header and a wrong header each returned 401 with no S3 calls, and the correct header returned 200 with the expected PutObject. No further local step can decide the deployment facts.",
    "deployment": "The owner checks these without sending any request to the encoder. (1) In Coolify, open the reel-encoder app's runtime environment and confirm REEL_ENCODER_TOKEN is present and non-empty. (2) In the container's current startup log, confirm that '[reel-encoder] REEL_ENCODER_TOKEN is unset — requests are unauthenticated' does not appear. (3) Confirm that onde-server's REEL_ENCODER_TOKEN matches. (4) In Coolify's domain/proxy settings, confirm whether api.ondeassistir.tv/reel-encoder routes to this container, and whether port 8080 is published on the host. If the token is empty and the route is public, the finding is confirmed for production. If the token is set, the fail-open remains a latent hardening defect: make authorised() fail closed (refuse to start, or return 503/401 on /compose and /container-health when TOKEN is empty), compare in constant time, and apply sanitiseReelKey to apiFootballId in composeAndUpload's key construction."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-1 and were promoted by trusted parent code; you may read them and the harness sources in the named agents' scratch directories, but you must not write there.

```json
[
  {
    "coverage_id": "image-generator%2Fapp.py%23Flask%20app%3B%20reel-encoder%2Fserver.js%23http%20server::reel-encoder%2Fserver.js%23authorised%3B%20services%2Fimage-generator.js%23spawn%20env::image-generator%2Breel-encoder%2BDockerfile::CLOUD-AND-DEPLOYMENT.md%23Unexpected%20service%20or%20management-plane%20reachability",
    "surface": "image-generator Flask app and reel-encoder HTTP server",
    "boundary": "network reachability, token fail-open, secret inheritance, container privileges",
    "attack_class": "Cloud and deployment",
    "checks": [
      {
        "agent_id": "h09-sidecar-encoder",
        "reviewed_paths": [
          "reel-encoder/server.js",
          "services/reel-compose.js"
        ],
        "invariant": "POST /compose on the reel-encoder must reject a caller that does not present the shared X-Reel-Token before any encode or R2 write, including when REEL_ENCODER_TOKEN is unset or empty.",
        "method": "local",
        "result": "I loaded a verbatim copy of reel-encoder/server.js, changing only the './services/reel-compose.js' import to match the image's COPY layout. I called its captured http handler in the sandbox with a stub S3 client. With REEL_ENCODER_TOKEN unset, POST /reel-encoder/compose with no X-Reel-Token returned 200. It ran a real ffmpeg encode and issued PutObject for social-media/reels/multi/day-2026-09-05.mp4 and .jpg. The single-card path puts apiFootballId into the R2 key without sanitising it. With REEL_ENCODER_TOKEN=dummy-token, a request with no header and one with a wrong header each returned 401, with no S3 calls.",
        "artifact": "agents/h09-sidecar-encoder/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "h09-sidecar-encoder",
        "reviewed_paths": [
          "reel-encoder/Dockerfile",
          "reel-encoder/README.md",
          "reel-encoder/worker/index.js",
          "docs/coolify-deploy.md",
          "services/reel.js"
        ],
        "invariant": "The reel-encoder's public ingress must be protected by a token check that is always enforced, and the token must be required at every layer that fronts the encoder.",
        "method": "source",
        "result": "README.md:70 and :84 say the encoder is publicly routed at https://api.ondeassistir.tv/reel-encoder through Coolify's proxy, with no other guard ('nothing else guards this URL'). The retired Cloudflare Worker failed closed (worker/index.js:70,88 rejects when env.REEL_ENCODER_TOKEN is empty). The direct server that replaced it fails open (server.js:230). onde-server sends the header only when its own token is set (services/reel.js:394), so a deployment with both sides unset still works and shows no error. Whether production sets the token is a deployment fact the source cannot show.",
        "artifact": null
      },
      {
        "agent_id": "h09-sidecar-encoder",
        "reviewed_paths": [
          "image-generator/app.py",
          "services/image-generator.js",
          "Dockerfile",
          "routes/social.js",
          "routes/images.js",
          "server.js"
        ],
        "invariant": "The unauthenticated Flask sidecar must not give a lower-trust network peer any capability beyond what the internet already has through onde-server.",
        "method": "source",
        "result": "app.py:386 binds 0.0.0.0 using the Werkzeug development server, with no authentication. Node always calls it on 127.0.0.1 (services/image-generator.js:22). The Dockerfile EXPOSEs only 3000, and the Coolify docs say not to expose 5001. A direct caller gets /preview with background_url (remote fetch or local Image.open), /generate, /generate-summary and /generate-cover. Anonymous internet callers already reach the same sidecar functions through /api/social/template-preview and /api/social/summary-preview, which have no middleware (routes/social.js:613,833; server.js:167). Direct reachability therefore adds no new capability. Recorded as hardening; the anonymous route itself belongs to the peer social-route units.",
        "artifact": null
      },
      {
        "agent_id": "h09-sidecar-encoder",
        "reviewed_paths": [
          "services/image-generator.js",
          "image-generator/remote_config.py",
          "image-generator/soccer_image_generator.py",
          "image-generator/app.py"
        ],
        "invariant": "Secrets the sidecar inherits must not reach a caller-visible response, a caller-chosen host, process arguments or logs.",
        "method": "source",
        "result": "spawnFlask copies the whole parent environment except PORT into the child (services/image-generator.js:93-94). The Python code reads only SUPABASE_URL, SUPABASE_SERVICE_KEY, SUPABASE_ANON_KEY and SUPABASE_KEY. It sends the service key only to f'{SUPABASE_URL}/rest/v1/...', which comes from env (remote_config.py:83-89). Logo and background fetches to caller URLs send only User-Agent and Accept headers (soccer_image_generator.py:890-895). Error responses return str(e) from Pillow or requests, which contain no headers or env. I found no disclosure path; the over-broad inheritance is hardening.",
        "artifact": null
      },
      {
        "agent_id": "h09-sidecar-encoder",
        "reviewed_paths": [
          "Dockerfile",
          ".dockerignore",
          "render.yaml"
        ],
        "invariant": "The image build context and runtime user must not move secrets or host capability across a boundary that a lower-trust input can reach.",
        "method": "source",
        "result": ".dockerignore excludes .git, .env and .env.*. Recon found only placeholders in the tree, and COPY . . adds no secret. Neither the main image nor the reel-encoder image sets USER, so node, Python and ffmpeg run as root inside the container. No privileged mode, host mount or socket is declared in the repo. Running as root is hardening with no reachable crossing that the source shows. render.yaml is legacy and was not treated as active.",
        "artifact": null
      },
      {
        "agent_id": "v3-09-reel-encoder-server-js-authorised-token",
        "reviewed_paths": [
          "reel-encoder/README.md",
          "reel-encoder/server.js",
          "reel-encoder/worker/index.js",
          "services/reel-compose.js",
          "services/reel.js"
        ],
        "invariant": "Phase 3 independent verification of reel-encoder/server.js:authorised:token-fail-open",
        "method": "source",
        "result": "needs_validation: Whether the production reel-encoder Coolify app has a non-empty REEL_ENCODER_TOKEN in its runtime environment is a deployment setting not present in the repository; with a non-empty token the /compose path returns 401 to callers without the secret.; Whether https://api.ondeassistir.tv/reel-encoder (or another externally reachable address) actually routes to the reel-encoder container in production is an owner-observed proxy/domain fact; the README states it but no proxy configuration is committed.",
        "artifact": null
      },
      {
        "agent_id": "v3-09-reel-encoder-server-js-authorised-token",
        "reviewed_paths": [
          "reel-encoder/README.md",
          "reel-encoder/server.js",
          "reel-encoder/worker/index.js",
          "services/reel-compose.js",
          "services/reel.js"
        ],
        "invariant": "Phase 3 independent local reproduction for reel-encoder/server.js:authorised:token-fail-open",
        "method": "local",
        "result": "needs_validation: Whether the production reel-encoder Coolify app has a non-empty REEL_ENCODER_TOKEN in its runtime environment is a deployment setting not present in the repository; with a non-empty token the /compose path returns 401 to callers without the secret.; Whether https://api.ondeassistir.tv/reel-encoder (or another externally reachable address) actually routes to the reel-encoder container in production is an owner-observed proxy/domain fact; the README states it but no proxy configuration is committed.",
        "artifact": "agents/v3-09-reel-encoder-server-js-authorised-token/artifacts/out/check-1.txt"
      }
    ]
  }
]
```

# Architecture facts (architecture.md)

# onde-server — architecture summary (run-1, commit e794c3a, branch ccr-7f0167f1-d4qm1r)

## 1. Product, principals, authority, protected resources
Backend for the ondeassistir.tv / onde-futebol sports-listings site, mobile app and admin panel. One Express app (`server.js`) consolidates several older services and serves football/tennis/films data, push notifications (FCM), social-media asset generation (images, reels, captions), and its own sign-in (Google/Facebook/Discord, Supabase-session carry-over).

Principals:
- **Anonymous internet** — every route without middleware.
- **Signed-in app user** — HS256 access token (secret `SUPABASE_JWT_SECRET`) checked by `requireUser` (`middleware/auth.js:72`).
- **Basic Auth holder** — single shared `HTTP_USER`/`HTTP_PASS` (`middleware/auth.js:104`). Source comment (`middleware/ops-admin.js:5-7`) says these credentials ship inside the admin panel's JavaScript.
- **Ops admin** — user token plus a row in `admin_users` (`middleware/ops-admin.js`). Can run, restart and redeploy Coolify apps (`routes/ops.js`).
- **Service callers** — `API_SECRET_KEY` (FCM sends, campaigns) and `API_SECRET` (page-content generation, Cloudflare Pages deploy hook).
- **Reel-encoder token holder** — `X-Reel-Token` (`reel-encoder/server.js:229`).

Protected resources:
- Supabase via the **service-role** client (`db.js`), so RLS never applies to server queries.
- Push reach to every app user.
- Paid API quota: API-Football, YouTube, RapidAPI tennis, Anthropic, ElevenLabs.
- Public R2 bucket (reels, summaries), Cloudflare Images account, and the Facebook/TikTok/YouTube publishing paths.
- Coolify control plane.
- User PII (emails, FCM tokens, follows).
- Server secrets, all inherited by the Python child process.

## 2. Comparable baseline
`services/own-auth.js` reimplements Supabase Auth (GoTrue) token and refresh semantics: HS256 `aud=authenticated` tokens, rotating refresh tokens, PKCE code exchange. GoTrue accepts the same 1h stateless access-token window. GoTrue only links identities by email when the provider asserts a verified email.

## 3. Stack, deployment, offline limits
- **Runtime:** Node 22 ESM with Express 4, supabase-js, firebase-admin, jose, axios, Anthropic SDK and S3 client (for R2).
- **Python Flask sidecar** (`image-generator/app.py`): spawned by `services/image-generator.js` with the full parent environment. It binds `0.0.0.0:5001`; Node calls it on 127.0.0.1.
- **Deployment:** Dockerfile for Coolify (copies the whole repo, including `sources/`; runs as root; exposes 3000). `render.yaml` is legacy.
- **reel-encoder:** separate Coolify app, Node `http` on `0.0.0.0:8080`.
- **Local execution:** `node_modules` is absent and must not be installed, and Flask/pytz are missing. Parent-provided sandbox `tools/sandbox.sh`:
  - controls: no network, read-only target, writes only to a 64 MiB tmpfs, uid 65534, empty allowlisted env, prlimit + timeout
  - preloads parent-owned stand-ins (`tools/stubs/`) for express, supabase-js, axios, firebase-admin, Anthropic, S3, cors, dotenv and jose (jose is an HS256-only reimplementation)
  - lets a harness import the real `server.js` and call `globalThis.__expressApps[0].dispatch(method, url, {headers, body})` through the real middleware and routes, inspecting `globalThis.__calls` (recorded supabase/axios/fetch/s3/fcm/anthropic calls)
- **Zero-dependency unit tests** run directly: filmes, fixtures-scope, ops, players, short-video, sport-alerts, squads, teams.

## 4. Entry surfaces and important paths
- **Anonymous data proxies** call API-Football, YouTube and RapidAPI per request: `/fixtures*`, `/predictions`, `/trophies`, `/match-videos?refresh=true`, `/api/tennis/tournament/:id`.
- **Anonymous "admin" cache routes:**
  - `/admin/standings/*` (`server.js:151`, no middleware)
  - `/fixtures-rounds/admin/*`
  - `/fixtures/refresh-match|search-matches|add-match` (`ensureAdmin` is a no-op, `routes/fixtures.js:35`)
- **`/cloudflare/*`** is mounted with no auth (`server.js:160`). It is the same router as Basic-Auth `/admin/cloudflare`: upload, list and delete Cloudflare Images, with `imageId` interpolated into the API path.
- **`/api/social/*`** (`routes/social.js`) has no auth anywhere:
  - Anthropic captions
  - sidecar previews with `background_url` (http fetch or local `Image.open`)
  - reels: `slide_urls` are fetched server-side, then ffmpeg, then **public R2 writes** at caller-influenced keys
  - TikTok/YouTube uploads that use server client secrets and download a caller `video_url` with no size cap
  - a Facebook Graph relay
  - ElevenLabs `voiceId` path interpolation
- **FCM endpoints:**
  - `/register-fcm-token` (anonymous; binds a caller-supplied `user_id` to a token)
  - `/unregister-token/:token`
  - `/app/heartbeat` (anonymous `user_id`)
  - sends behind `requireAdminOrApiKey`
- **`/notifications/subscribe|subscriptions`** use `requireUser` but take `user_id` from the body or query (`routes/notifications.js:358-424`).
- **`/auth/*`:**
  - Google ID token (JWKS, iss/aud)
  - Facebook `debug_token` (email treated as verified)
  - Discord code flow with signed state and PKCE
  - email-based account linking to the oldest user
  - sign-in path does not check `deleted_at`
  - Supabase refresh-token import
- **PostgREST filter strings** take unsanitised caller input in `.or()` calls: `routes/fixtures.js:182,185,560`, `routes/transfers.js:30`, `routes/social.js:197`.
- **Workers** (`notification-engine`, `campaign-scheduler`, `live-sync`, `sport-notifications`) turn API-Football and DB rows into push text. Anthropic output is stored in `page_content` and served publicly.

## 5. Trust boundaries and strongest source-visible control
- **Internet to admin and cost actions:** route middleware only; many routes have none.
- **Internet to user data:** `requireUser`, but owner binding is per-route.
- **Admin tier:** one shared Basic credential, compared non-constant-time; no per-user revocation.
- **Ops:** JWT + `admin_users`, with a 5-minute per-token cache.
- **Server to sidecar:** none; reachability is a network fact.
- **Server to reel-encoder:** token, but the check fails open when the token is unset.
- **Server to third-party APIs:** server keys are attached to URLs built from caller input.
- **Own-auth SQL:** `SECURITY DEFINER`, executable only by `service_role`.

## 6. Starting paths
`server.js`, `middleware/`, `routes/social.js`, `routes/cloudflare.js`, `routes/standings.js`, `routes/fixtures-rounds.js`, `routes/fixtures.js`, `routes/fcm.js`, `routes/notifications.js`, `routes/notifications-v2.js`, `routes/own-auth.js`, `services/own-auth.js`, `sql/own-auth/`, `services/reel*.js`, `services/short-video.js`, `image-generator/`, `reel-encoder/`, `workers/`, `routes/page-content.js`, `routes/tennis.js`, `routes/transfers.js`, `Dockerfile`.

## 7. Prior coverage
No prior ledger or findings exist for this repo; this is the first run. The clone is shallow (one commit), so git-history secrets were not reviewable. Recon's committed-secrets sweep (whole tree plus tracked zips) found only placeholders.

## 8. Companion selection
- **WEB-PROTOCOL-AND-AUTH.md:** JWT, OAuth callbacks, account linking, sessions, API keys / Basic Auth.
- **RESOURCE-EXHAUSTION-AND-AVAILABILITY.md:** anonymous paid-API and ffmpeg/sidecar work, unbounded caches and downloads.
- **AI-AND-LLM.md:** Anthropic captions and page content built from third-party data, output stored and published.
- **DATA-ISOLATION-AND-LIFECYCLE.md:** per-user subscription and FCM-token ownership, deleted-user lifecycle.
- **CLOUD-AND-DEPLOYMENT.md:** sidecar and encoder reachability, secret inheritance, container root, R2 public objects.
- **Not selected:**
  - CLIENT-SIDE: no browser code in scope; CORS is handled under WEB/obvious.
  - PROTOCOLS-RPC: no brokers or RPC.
  - SUPPLY-CHAIN: no CI or release pipeline in the repo; build-context inclusion is covered under CLOUD.
  - MEMORY-SAFETY: no native code.
  - DESKTOP-MOBILE: no app code.


# Relevant validation rules

## Core validation rules

```text
## Candidate gate

1. A candidate needs a complete repository-relative source trace and evidence for the
   claimed root cause, including the strongest source-visible control.
2. A proposed confirmed record needs a bounded local observed result, meaningful impact
   across a stated boundary, complete conditions, and no visible preventing layer.
3. Do not strengthen a crash into code execution, ordinary work into shared availability,
   or a same-principal action into privilege gain.
4. If a required fact is not source-visible or locally observable, use
   needs_validation. Name exact blockers; do not give it severity or speculative completion.
5. A missing best practice with no affected principal/resource is excluded or hardening,
   not a finding. A candidate disproved by source is not needs_validation.
6. Use the same source-derived fingerprint for the same root cause in every state.
   It must match `^[A-Za-z0-9][A-Za-z0-9._:/@+-]*$` and must not include a line,
   wave, agent, severity, or verdict.
7. Return an empty candidate array when nothing survives these gates.
```

### CLOUD-AND-DEPLOYMENT.md

## Validation rules (apply before reporting ANY finding here)

1. Establish the active source path and effective deployment object; otherwise use `needs_validation` and state which rendered manifest or owner-observed attachment is missing.
2. Name the lower-trust caller/workload, cloud or application identity, controllable selector, affected resource, and unauthorized operation or disclosure.
3. Verify provider and orchestrator defaults at the pinned version. Do not assume a public IP, reachable metadata service, permissive firewall, or absent admission attachment.
4. Local validation may render templates, evaluate policy, inspect container/user namespaces in an isolated fixture, or run an emulator with dummy identities. Do not probe live endpoints or alter shared cloud resources.
5. Return `confirmed` only with a complete active source trace and concrete boundary result. Return `needs_validation` with the exact deployed policy, identity attachment, overlay, network, or drift observation needed.

# Your agent identity and execution boundary

- verifier_id: `v5-09-reel-encoder-server-js-authorised-token`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-09-reel-encoder-server-js-authorised-token/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-09-reel-encoder-server-js-authorised-token/artifacts/
- Promotion allowlist: out/check-1.txt .. out/check-5.txt; per-file limit 262144 bytes, cumulative 1048576 bytes.
- Do not modify target source, other agents' directories or any shared run file. Do not install packages. Do not use the network. Never contact deployed endpoints or external/shared services.

## Local execution facility (parent-approved OS-enforced sandbox)
`node_modules` is absent and must not be installed. The parent provides a sandbox runner that enforces every
required control (fresh network namespace with no external route, private mount namespace with the target and
run directory read-only, target-process writes limited to a 64 MiB tmpfs, uid 65534 with no_new_privs, empty
environment from an allowlist, prlimit CPU 60s / AS 2 GiB / NPROC 128 / FSIZE 20 MiB / NOFILE 512, timeout 90s).
It preloads parent-owned stand-ins (/home/user/security-audit-skill/audits/onde-server/run-1/tools/stubs/) for express, @supabase/supabase-js, axios, firebase-admin,
@anthropic-ai/sdk, @aws-sdk/client-s3, cors, dotenv, ffmpeg-static, minimist and jose (jose stand-in = HS256-only
reimplementation with node:crypto; createRemoteJWKSet always fails). Read the stub sources before relying on them.

How to use it:
1. Write a harness ESM file (name matching ^[A-Za-z0-9][A-Za-z0-9._-]*\.mjs$) into YOUR scratch dir.
2. In the harness set any dummy env in process.env BEFORE importing target code, then e.g.
   `await import('/home/user/onde-server/server.js'); const app = globalThis.__expressApps[0];`
   `const r = await app.dispatch('DELETE', '/admin/standings/purge/all', { headers: {}, body: {} });`
   `console.log(r.status, JSON.stringify(r.body)); console.log(JSON.stringify(globalThis.__calls));`
   app.listen is a no-op recorder (no socket, no workers). globalThis.__calls records supabase (table + method
   chain), axios, fetch (url + method), s3 (command + input), fcm and anthropic calls. You may shape results with
   globalThis.__supabaseResult = (call) => ({data, error}), globalThis.__fetchResult = (url, opts) => ({status, body}),
   globalThis.__axiosResult = (cfg) => ({status, data}). End with process.exit(0).
   Pure modules can also be imported directly (e.g. services/*.js) and zero-dependency tests run as harnesses.
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-1/tools/sandbox.sh v5-09-reel-encoder-server-js-authorised-token <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v5-09-reel-encoder-server-js-authorised-token/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If a replacement record cites a local result you produced, name it as agents/v5-09-reel-encoder-server-js-authorised-token/artifacts/out/check-N.txt (the parent promotes it after you return).

# Schema branches of report-schema.json (verbatim) — a replacement record must match one exactly

### `confirmed`

```json
{
  "type": "object",
  "description": "A source-grounded vulnerability that was independently demonstrated.",
  "properties": {
    "verdict": {
      "type": "string",
      "const": "confirmed"
    },
    "fingerprint": {
      "type": "string",
      "minLength": 1,
      "pattern": "^[A-Za-z0-9][A-Za-z0-9._:/@+-]*$",
      "description": "A stable source-derived identifier that does not change between validation states."
    },
    "title": {
      "type": "string",
      "minLength": 1,
      "visibleContent": true
    },
    "description": {
      "type": "string",
      "minLength": 1,
      "visibleContent": true
    },
    "root_cause": {
      "type": "string",
      "minLength": 1,
      "visibleContent": true
    },
    "intended_behavior": {
      "type": "string",
      "minLength": 1,
      "visibleContent": true
    },
    "trace": {
      "type": "array",
      "minItems": 1,
      "uniqueItems": true,
      "items": {
        "type": "object",
        "properties": {
          "kind": {
            "type": "string",
            "enum": [
              "entrypoint",
              "propagation",
              "sink"
            ]
          },
          "file": {
            "type": "string",
            "minLength": 1
          },
          "line": {
            "type": "integer",
            "minimum": 1
          },
          "scope": {
            "type": "string",
            "minLength": 1,
            "visibleContent": true
          },
          "description": {
            "type": "string",
            "minLength": 1,
            "visibleContent": true
          }
        },
        "required": [
          "kind",
          "file",
          "line",
          "scope",
          "description"
        ],
        "additionalProperties": false
      }
    },
    "evidence": {
      "type": "array",
      "minItems": 1,
      "uniqueItems": true,
      "items": {
        "type": "object",
        "properties": {
          "file": {
            "type": "string",
            "minLength": 1
          },
          "line": {
            "type": "integer",
            "minimum": 1
          },
          "description": {
            "type": "string",
            "minLength": 1,
            "visibleContent": true
          }
        },
        "required": [
          "file",
          "line",
          "description"
        ],
        "additionalProperties": false
      }
    },
    "conditions": {
      "type": "array",
      "uniqueItems": true,
      "items": {
        "type": "object",
        "properties": {
          "kind": {
            "type": "string",
            "enum": [
              "authentication_level",
              "authorization_role",
              "user_interaction",
              "system_configuration",
              "network_routing",
              "environmental_dependency",
              "data_state",
              "timing_dependency",
              "third_party_dependency"
            ]
          },
          "description": {
            "type": "string",
            "minLength": 1,
            "visibleContent": true
          }
        },
        "required": [
          "kind",
          "description"
        ],
        "additionalProperties": false
      }
    },
    "execution": {
      "type": "object",
      "description": "Target-neutral reproduction in the target's native interface.",
      "properties": {
        "attacker_perspective": {
          "type": "string",
          "minLength": 1,
          "visibleContent": true
        },
        "payloads": {
          "type": "array",
          "minItems": 1,
          "uniqueItems": true,
          "items": {
            "type": "string"
          }
        },
        "instructions": {
          "type": "array",
          "minItems": 1,
          "items": {
            "type": "string",
            "minLength": 1,
            "visibleContent": true
          }
        },
        "observed_result": {
          "type": "string",
          "minLength": 1,
          "visibleContent": true
        }
      },
      "required": [
        "attacker_perspective",
        "payloads",
        "instructions",
        "observed_result"
      ],
      "additionalProperties": false
    },
    "remediation": {
      "type": "object",
      "properties": {
        "strategy": {
          "type": "string",
          "minLength": 1,
          "visibleContent": true
        },
        "code_changes": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "file_name": {
                "type": "string",
                "minLength": 1
              },
              "fixed_code": {
                "type": "string"
              }
            },
            "required": [
              "file_name",
              "fixed_code"
            ],
            "additionalProperties": false
          }
        }
      },
      "required": [
        "strategy"
      ],
      "additionalProperties": false
    },
    "severity": {
      "type": "object",
      "properties": {
        "likelihood": {
          "type": "object",
          "properties": {
            "score": {
              "type": "string",
              "enum": [
                "informational",
                "low",
                "medium",
                "high",
                "critical"
              ]
            },
            "reason": {
              "type": "string",
              "minLength": 1,
              "visibleContent": true
            }
          },
          "required": [
            "score",
            "reason"
          ],
          "additionalProperties": false
        },
        "impact": {
          "type": "object",
          "properties": {
            "score": {
              "type": "string",
              "enum": [
                "informational",
                "low",
                "medium",
                "high",
                "critical"
              ]
            },
            "reason": {
              "type": "string",
              "minLength": 1,
              "visibleContent": true
            }
          },
          "required": [
            "score",
            "reason"
          ],
          "additionalProperties": false
        },
        "overall_severity": {
          "type": "string",
          "enum": [
            "informational",
            "low",
            "medium",
            "high",
            "critical"
          ]
        }
      },
      "required": [
        "likelihood",
        "impact",
        "overall_severity"
      ],
      "additionalProperties": false
    },
    "confidence": {
      "type": "object",
      "properties": {
        "score": {
          "type": "string",
          "enum": [
            "low",
            "medium",
            "high"
          ]
        },
        "reason": {
          "type": "string",
          "minLength": 1,
          "visibleContent": true
        }
      },
      "required": [
        "score",
        "reason"
      ],
      "additionalProperties": false
    }
  },
  "required": [
    "verdict",
    "fingerprint",
    "title",
    "description",
    "root_cause",
    "intended_behavior",
    "trace",
    "evidence",
    "conditions",
    "execution",
    "remediation",
    "severity",
    "confidence"
  ],
  "additionalProperties": false
}
```

### `needs_validation`

```json
{
  "type": "object",
  "description": "A source-grounded candidate whose decisive validation is blocked.",
  "properties": {
    "verdict": {
      "type": "string",
      "const": "needs_validation"
    },
    "fingerprint": {
      "type": "string",
      "minLength": 1,
      "pattern": "^[A-Za-z0-9][A-Za-z0-9._:/@+-]*$"
    },
    "title": {
      "type": "string",
      "minLength": 1,
      "visibleContent": true
    },
    "description": {
      "type": "string",
      "minLength": 1,
      "visibleContent": true
    },
    "claimed_root_cause": {
      "type": "string",
      "minLength": 1,
      "visibleContent": true
    },
    "trace": {
      "type": "array",
      "minItems": 1,
      "uniqueItems": true,
      "items": {
        "type": "object",
        "properties": {
          "kind": {
            "type": "string",
            "enum": [
              "entrypoint",
              "propagation",
              "sink"
            ]
          },
          "file": {
            "type": "string",
            "minLength": 1
          },
          "line": {
            "type": "integer",
            "minimum": 1
          },
          "scope": {
            "type": "string",
            "minLength": 1,
            "visibleContent": true
          },
          "description": {
            "type": "string",
            "minLength": 1,
            "visibleContent": true
          }
        },
        "required": [
          "kind",
          "file",
          "line",
          "scope",
          "description"
        ],
        "additionalProperties": false
      }
    },
    "evidence": {
      "type": "array",
      "minItems": 1,
      "uniqueItems": true,
      "items": {
        "type": "object",
        "properties": {
          "file": {
            "type": "string",
            "minLength": 1
          },
          "line": {
            "type": "integer",
            "minimum": 1
          },
          "description": {
            "type": "string",
            "minLength": 1,
            "visibleContent": true
          }
        },
        "required": [
          "file",
          "line",
          "description"
        ],
        "additionalProperties": false
      }
    },
    "blockers": {
      "type": "array",
      "minItems": 1,
      "uniqueItems": true,
      "items": {
        "type": "string",
        "minLength": 1,
        "visibleContent": true
      }
    },
    "validation_plan": {
      "type": "object",
      "properties": {
        "local": {
          "type": "string",
          "minLength": 1,
          "visibleContent": true
        },
        "deployment": {
          "type": "string",
          "minLength": 1,
          "visibleContent": true
        }
      },
      "additionalProperties": false
    }
  },
  "required": [
    "verdict",
    "fingerprint",
    "title",
    "description",
    "claimed_root_cause",
    "trace",
    "evidence",
    "blockers",
    "validation_plan"
  ],
  "additionalProperties": false
}
```

### `rejected`

```json
{
  "type": "object",
  "description": "A source-grounded candidate refuted during validation.",
  "properties": {
    "verdict": {
      "type": "string",
      "const": "rejected"
    },
    "fingerprint": {
      "type": "string",
      "minLength": 1,
      "pattern": "^[A-Za-z0-9][A-Za-z0-9._:/@+-]*$"
    },
    "title": {
      "type": "string",
      "minLength": 1,
      "visibleContent": true
    },
    "description": {
      "type": "string",
      "minLength": 1,
      "visibleContent": true
    },
    "claimed_root_cause": {
      "type": "string",
      "minLength": 1,
      "visibleContent": true
    },
    "trace": {
      "type": "array",
      "minItems": 1,
      "uniqueItems": true,
      "items": {
        "type": "object",
        "properties": {
          "kind": {
            "type": "string",
            "enum": [
              "entrypoint",
              "propagation",
              "sink"
            ]
          },
          "file": {
            "type": "string",
            "minLength": 1
          },
          "line": {
            "type": "integer",
            "minimum": 1
          },
          "scope": {
            "type": "string",
            "minLength": 1,
            "visibleContent": true
          },
          "description": {
            "type": "string",
            "minLength": 1,
            "visibleContent": true
          }
        },
        "required": [
          "kind",
          "file",
          "line",
          "scope",
          "description"
        ],
        "additionalProperties": false
      }
    },
    "evidence": {
      "type": "array",
      "minItems": 1,
      "uniqueItems": true,
      "items": {
        "type": "object",
        "properties": {
          "file": {
            "type": "string",
            "minLength": 1
          },
          "line": {
            "type": "integer",
            "minimum": 1
          },
          "description": {
            "type": "string",
            "minLength": 1,
            "visibleContent": true
          }
        },
        "required": [
          "file",
          "line",
          "description"
        ],
        "additionalProperties": false
      }
    },
    "reason": {
      "type": "string",
      "minLength": 1,
      "visibleContent": true
    }
  },
  "required": [
    "verdict",
    "fingerprint",
    "title",
    "description",
    "claimed_root_cause",
    "trace",
    "evidence",
    "reason"
  ],
  "additionalProperties": false
}
```

Final answer: exactly one JSON object with no surrounding prose and no markdown fence — either {"decision":"verified","fingerprint":"reel-encoder/server.js:authorised:token-fail-open"} when every required check passes, or {"decision":"replace","reason":"...","record":{...}} with a complete corrected record. In the reason, state whether the change is material (verdict promotion, root cause, trace, execution input or observed result, demonstrated impact, or severity) or only non-material wording/line corrections. A replacement trace must be a single chain: first entry kind entrypoint, last kind sink, every other entry propagation.
