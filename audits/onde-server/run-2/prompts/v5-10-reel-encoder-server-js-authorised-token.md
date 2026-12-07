You are a fresh, independent `research` record verifier (Phase 5) in a defensive, source-first audit of the onde-server repository at /home/user/audit-src/onde-server (commit aeab46f). You did not hunt this candidate, did not perform its Phase 3 validation, and did not write this record. Check the structured record below against the current source with fresh eyes; do not rely on any hunter write-up.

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

Prior state: this is the final Phase 4 record.

# Final record under review (verdict: needs_validation)

```json
{
  "verdict": "needs_validation",
  "fingerprint": "reel-encoder/server.js:authorised:token-fail-open",
  "title": "Reel encoder accepts unauthenticated /compose jobs and writes public R2 reel objects under caller-chosen keys when REEL_ENCODER_TOKEN is unset or empty",
  "description": "The reel-encoder is a separate Coolify app: a Node http server on 0.0.0.0:8080 that holds the R2 write credentials. Its only access control on POST /compose and GET /container-health is authorised() (reel-encoder/server.js:229-231): `return !TOKEN || req.headers['x-reel-token'] === TOKEN`. TOKEN is process.env.REEL_ENCODER_TOKEN || '' (line 64), so an unset or empty variable lets every request through. At startup the server only logs a warning (line 269) and keeps serving. The source comment at line 255 says no other layer checks the token any more. The retired Cloudflare Worker it replaced rejected requests when the token was empty (worker/index.js:70,88). reel-encoder/README.md:70 gives the app the public path https://api.ondeassistir.tv/reel-encoder, and README.md:84 says nothing else guards the URL. onde-server sends X-Reel-Token only when its own variable is set (services/reel.js:442), so a deployment where both sides lack the token works without errors and hides the gap.\n\nIf the token is empty, any caller who can reach the encoder can submit a multipart job. Each job holds a request body of up to 64 MiB in memory and runs ffmpeg for a clip of up to 60s. Encodes run one at a time (the busy flag), so while an attacker's job runs, legitimate jobs get 429. The service then writes the caller's image, and the MP4 made from it, to the R2 bucket with the encoder's credentials; the result is served under R2_PUBLIC_BASE_URL. On the single-card path, handleCompose passes the raw apiFootballId to composeAndUpload (server.js:176,206). sanitiseReelKey is applied only to the temp-directory slug (line 179). composeAndUpload therefore builds social-media/reels/${apiFootballId}.mp4 and .jpg from the raw value (services/reel-compose.js:563-564). A caller can overwrite any match reel or thumbnail, or a combined reel under social-media/reels/multi/. They can also place literal '/' and '..' segments in the object key. The multi path sanitises its key correctly (reel-compose.js:663,686).\n\nI reproduced this independently with the unmodified handler and real /usr/bin/ffmpeg (agents/v3-09-reel-encoder-server-js-authorised-token/artifacts/out/check-1.txt). With REEL_ENCODER_TOKEN='' and no header, single-card jobs returned 200. They issued PutObject for social-media/reels/v3-dummy-1.{mp4,jpg}, social-media/reels/multi/v3-dummy-day.{mp4,jpg} and social-media/reels/../v3-dummy-escape.{mp4,jpg}. As calibration, the multi path turned key '../../v3-dummy' into social-media/reels/multi/..-..-v3-dummy. GET /container-health returned 200. With a token set, a missing or wrong header returned 401 with no PutObject, and the correct header returned 200. The source is unchanged since run 1. Whether production is exposed depends on two deployment facts the repository does not show: the encoder's runtime token, and whether the public route exists.",
  "claimed_root_cause": "authorised() in reel-encoder/server.js:229-231 treats an empty REEL_ENCODER_TOKEN as 'no authentication required' instead of refusing to serve, and the startup path only warns (line 269). A second defect on the same path: composeAndUpload (services/reel-compose.js:563-564) builds the single-card R2 key from the unsanitised apiFootballId. handleCompose applies sanitiseReelKey (server.js:179) only to the temp-directory name.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "reel-encoder/server.js",
      "line": 254,
      "scope": "http.createServer handler",
      "description": "A POST whose last path segment is /compose reaches the compose branch, for example /reel-encoder/compose through the documented Coolify path, or /compose after prefix stripping."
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
      "description": "`return !TOKEN || req.headers['x-reel-token'] === TOKEN;` returns true for every request when TOKEN is empty, so the check at line 257 never rejects."
    },
    {
      "kind": "propagation",
      "file": "reel-encoder/server.js",
      "line": 179,
      "scope": "handleCompose",
      "description": "sanitiseReelKey(key || apiFootballId) names only the temp directory (line 185); the raw apiFootballId read at line 176 is kept for the upload."
    },
    {
      "kind": "propagation",
      "file": "reel-encoder/server.js",
      "line": 206,
      "scope": "handleCompose",
      "description": "The caller's image, the optional voice and cover, and the raw apiFootballId are passed to composeAndUpload."
    },
    {
      "kind": "propagation",
      "file": "services/reel-compose.js",
      "line": 563,
      "scope": "composeAndUpload",
      "description": "videoKey = `social-media/reels/${apiFootballId}.mp4`; thumbKey at line 564 is built the same way. Both use the raw caller value."
    },
    {
      "kind": "sink",
      "file": "services/reel-compose.js",
      "line": 497,
      "scope": "uploadToR2",
      "description": "PutObjectCommand writes the caller-derived MP4 and JPG to the R2 bucket under the caller-chosen key with the encoder's credentials. The returned URL is under R2_PUBLIC_BASE_URL."
    }
  ],
  "evidence": [
    {
      "file": "reel-encoder/server.js",
      "line": 230,
      "description": "The token check fails open when REEL_ENCODER_TOKEN is empty."
    },
    {
      "file": "reel-encoder/server.js",
      "line": 255,
      "description": "Source comment: nothing in front of the service checks the token any more (the Worker did), so this check is the only control."
    },
    {
      "file": "reel-encoder/server.js",
      "line": 269,
      "description": "An unset token only logs a warning; the server still listens on 0.0.0.0 (line 267) and serves /compose."
    },
    {
      "file": "reel-encoder/worker/index.js",
      "line": 88,
      "description": "The retired Worker failed closed when env.REEL_ENCODER_TOKEN was empty; line 70 does the same for /container-health."
    },
    {
      "file": "reel-encoder/README.md",
      "line": 70,
      "description": "The documented Coolify domain is https://api.ondeassistir.tv/reel-encoder, a public path."
    },
    {
      "file": "reel-encoder/README.md",
      "line": 84,
      "description": "REEL_ENCODER_TOKEN is documented as Required because 'nothing else guards this URL'. This is a deployment instruction, not an enforced control."
    },
    {
      "file": "services/reel.js",
      "line": 442,
      "description": "onde-server sends X-Reel-Token only when its own REEL_ENCODER_TOKEN is set, so a deployment where both sides lack it works without errors."
    },
    {
      "file": "services/reel-compose.js",
      "line": 563,
      "description": "The single-card R2 key interpolates the raw apiFootballId."
    },
    {
      "file": "services/reel-compose.js",
      "line": 593,
      "description": "sanitiseReelKey collapses anything outside [A-Za-z0-9._-] to '-'. The multi path applies it (lines 663,686); the single-card key does not."
    },
    {
      "file": "reel-encoder/server.js",
      "line": 87,
      "description": "readBody caps each request at 64 MiB. Combined with the one-at-a-time busy flag (line 68), unauthenticated jobs consume encoder memory and CPU and make legitimate jobs fail with 429 while they run."
    }
  ],
  "blockers": [
    "Whether the production reel-encoder Coolify app has a non-empty REEL_ENCODER_TOKEN in its runtime environment. This is a deployment setting not in the repository. With a non-empty token, the local check shows /compose returns 401 to callers without the secret and issues no PutObject.",
    "Whether https://api.ondeassistir.tv/reel-encoder, or another externally reachable address such as a published host port 8080, currently routes to the reel-encoder container. The README states this route, but no proxy configuration is committed.",
    "Secondary: whether R2 stores keys that contain '..' segments literally, so that public URL clients normalise the path and resolve it to a different object, or whether R2 normalises the key. This decides only whether apiFootballId can affect objects outside social-media/reels/. Overwriting other match reels and social-media/reels/multi/ combined reels needs no such fact."
  ],
  "validation_plan": {
    "local": "Done independently in the parent sandbox: agents/v3-09-reel-encoder-server-js-authorised-token/artifacts/out/check-1.txt, from harness scratch/verify-enc.mjs run with NODE_OPTIONS=--disable-wasm-trap-handler. The harness loads the unmodified reel-encoder/server.js, maps its ./services/reel-compose.js import to the repository file (the image's COPY layout), captures http.createServer and drives the real handler in memory. It uses real /usr/bin/ffmpeg and the parent S3 stand-in. Results with REEL_ENCODER_TOKEN='' and no header: apiFootballId=v3-dummy-1, multi/v3-dummy-day and ../v3-dummy-escape each returned 200, with PutObject social-media/reels/v3-dummy-1.{mp4,jpg}, social-media/reels/multi/v3-dummy-day.{mp4,jpg} and social-media/reels/../v3-dummy-escape.{mp4,jpg}. The multi path with key ../../v3-dummy was sanitised to social-media/reels/multi/..-..-v3-dummy. GET /container-health returned 200. Results with REEL_ENCODER_TOKEN=v3-dummy-token: a missing or wrong header returned 401 with no PutObject, and the correct header returned 200. Regression test after the fix: start server.js with the token unset and assert that the process refuses to start, or that /compose and /container-health return 401 or 503 with no PutObject. Also post apiFootballId='a/b' and '../x' and assert a 400 with no PutObject.",
    "deployment": "The owner checks the following without sending any request to the encoder. (1) In Coolify, open the reel-encoder app's runtime environment and confirm REEL_ENCODER_TOKEN is present and non-empty, and that it equals onde-server's REEL_ENCODER_TOKEN. (2) Confirm the current container startup log does not contain '[reel-encoder] REEL_ENCODER_TOKEN is unset — requests are unauthenticated'. (3) In Coolify's domain and proxy settings, confirm whether api.ondeassistir.tv/reel-encoder is attached to this app and whether port 8080 is published on the host. If the token is empty and the route is reachable, the finding is confirmed for production. If the token is set, the fail-open remains a latent hardening defect. In either case the fix is: make authorised() fail closed (refuse to start, or return 503 on /compose and /container-health when TOKEN is empty), compare the token in constant time, and build the single-card key from sanitiseReelKey(apiFootballId), or require it to match ^[0-9]+$."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-2 and were promoted by trusted parent code; you may read them and the harness sources in the named agents' scratch directories, but you must not write there.

```json
[
  {
    "coverage_id": "image-generator%2Fapp.py%23Flask%20app%3B%20reel-encoder%2Fserver.js%23http%20server::reel-encoder%2Fserver.js%23authorised%3B%20services%2Fimage-generator.js%23spawn%20env::image-generator%2Breel-encoder%2BDockerfile::CLOUD-AND-DEPLOYMENT.md%23Unexpected%20service%20or%20management-plane%20reachability",
    "surface": "image-generator Flask app and reel-encoder HTTP server",
    "boundary": "network reachability, token fail-open, secret inheritance, container privileges",
    "attack_class": "Cloud and deployment",
    "checks": [
      {
        "agent_id": "s03-sidecar-encoder",
        "reviewed_paths": [
          "reel-encoder/server.js",
          "services/reel-compose.js"
        ],
        "invariant": "The reel encoder /compose route must refuse callers that lack the shared X-Reel-Token, and a caller-supplied apiFootballId must not choose arbitrary R2 object keys",
        "method": "local",
        "result": "An in-process sandbox harness captured the http.createServer handler, used a fake ffmpeg in tmpfs and the S3 stand-in, and called the handler directly. With REEL_ENCODER_TOKEN unset: POST /reel-encoder/compose with no header and apiFootballId='../../feeds/dummy-target' returned 200. It issued PutObject Key='social-media/reels/../../feeds/dummy-target.mp4' and '.jpg'. POST /compose with apiFootballId='multi/day-2026-09-05' returned 200 and wrote 'social-media/reels/multi/day-2026-09-05.mp4', which is the namespace that combined reels use. GET /container-health returned 200. With REEL_ENCODER_TOKEN=dummy-token-123, a missing or wrong header returned 401.",
        "artifact": "agents/s03-sidecar-encoder/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "s03-sidecar-encoder",
        "reviewed_paths": [
          "reel-encoder/server.js",
          "reel-encoder/worker/index.js",
          "services/reel.js",
          "reel-encoder/README.md"
        ],
        "invariant": "Run-1 revalidation: has the token fail-open in authorised() been fixed, and do sibling controls behave the same way?",
        "method": "source",
        "result": "git diff e794c3a..aeab46f shows no change to reel-encoder/, services/reel-compose.js, image-generator/, services/image-generator.js, Dockerfile, .dockerignore or docs/coolify-deploy.md. authorised() (server.js:229-231) still returns true when TOKEN is empty, and the startup path only warns (server.js:269). The retired Cloudflare Worker sibling (worker/index.js:70,88) fails closed when the token is unset, so the Coolify server is weaker than the control it replaced. services/reel.js:442 sends the header only when its own token is set. The README documents a public route, https://api.ondeassistir.tv/reel-encoder, and states that nothing else guards the URL.",
        "artifact": null
      },
      {
        "agent_id": "s03-sidecar-encoder",
        "reviewed_paths": [
          "image-generator/app.py",
          "services/image-generator.js",
          "image-generator/soccer_image_generator.py",
          "server.js",
          "routes/images.js",
          "Dockerfile",
          "docs/coolify-deploy.md"
        ],
        "invariant": "The Python sidecar should be reachable only from Express over loopback, because its routes have no auth of their own and rely on Express gates such as requireBasicAuth on /image and the admin mounts on /api/social",
        "method": "source",
        "result": "app.py:386 binds host='0.0.0.0', but services/image-generator.js (header comment and line 22) assumes a private loopback port. The Flask routes /preview and /preview-summary have no authentication. They accept background_url, which is fetched with requests.get (soccer_image_generator.py:223) or opened as a local path (soccer_image_generator.py:237). The Dockerfile only EXPOSEs 3000, and the docs say not to map 5001. Whether another container on a shared Coolify or Render network can reach container:5001 is a deployment fact.",
        "artifact": null
      },
      {
        "agent_id": "s03-sidecar-encoder",
        "reviewed_paths": [
          "services/image-generator.js",
          "image-generator/app.py",
          "image-generator/remote_config.py",
          "Dockerfile",
          ".dockerignore",
          "reel-encoder/Dockerfile"
        ],
        "invariant": "Inherited secrets and the build context must not expose credentials to a lower-trust reader",
        "method": "source",
        "result": "spawnFlask() gives the child the full process.env (services/image-generator.js:93), although the sidecar only reads SUPABASE_URL/SUPABASE_SERVICE_KEY and a few flags (remote_config.py:55-63). No sidecar route returns the environment, and errors return only str(e) from Pillow or requests, so I found no reader. .dockerignore excludes .env and .env.*, and git ls-files shows only .env.example files. Both images run as root, with no reachable operation that crosses into the host. These are hardening items only.",
        "artifact": null
      },
      {
        "agent_id": "v3-01-image-generator-app-py-app-run-host-0-0",
        "reviewed_paths": [
          "Dockerfile",
          "docs/coolify-deploy.md",
          "image-generator/app.py",
          "image-generator/soccer_image_generator.py",
          "render.yaml",
          "server.js",
          "services/image-generator.js"
        ],
        "invariant": "Phase 3 independent verification of image-generator/app.py:app.run:host-0.0.0.0-unauthenticated",
        "method": "source",
        "result": "needs_validation: Whether the production Coolify onde-server container shares a Docker network with any lower-trust container that can open TCP connections to its port 5001. Examples are Coolify's default destination network or a custom network shared with the internet-facing reel-encoder or other apps on the Vultr host. Source cannot show this.; Whether the Coolify app's Ports Mappings or network-alias settings publish port 5001, and whether the older Render service (c9de73e) is reachable on 5001 from other services on Render's private network.; Local reproduction of the unauthenticated /preview fetch or open is not possible in the approved sandbox: Flask and pytz are not available there, and loopback is down so no socket test can run. The unauthenticated route and the 0.0.0.0 bind are therefore established from source only.",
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
        "result": "needs_validation: Whether the production reel-encoder Coolify app has a non-empty REEL_ENCODER_TOKEN in its runtime environment. This is a deployment setting not in the repository. With a non-empty token, the local check shows /compose returns 401 to callers without the secret and issues no PutObject.; Whether https://api.ondeassistir.tv/reel-encoder, or another externally reachable address such as a published host port 8080, currently routes to the reel-encoder container. The README states this route, but no proxy configuration is committed.; Secondary: whether R2 stores keys that contain '..' segments literally, so that public URL clients normalise the path and resolve it to a different object, or whether R2 normalises the key. This decides only whether apiFootballId can affect objects outside social-media/reels/. Overwriting other match reels and social-media/reels/multi/ combined reels needs no such fact.",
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
        "result": "needs_validation: Whether the production reel-encoder Coolify app has a non-empty REEL_ENCODER_TOKEN in its runtime environment. This is a deployment setting not in the repository. With a non-empty token, the local check shows /compose returns 401 to callers without the secret and issues no PutObject.; Whether https://api.ondeassistir.tv/reel-encoder, or another externally reachable address such as a published host port 8080, currently routes to the reel-encoder container. The README states this route, but no proxy configuration is committed.; Secondary: whether R2 stores keys that contain '..' segments literally, so that public URL clients normalise the path and resolve it to a different object, or whether R2 normalises the key. This decides only whether apiFootballId can affect objects outside social-media/reels/. Overwriting other match reels and social-media/reels/multi/ combined reels needs no such fact.",
        "artifact": "agents/v3-09-reel-encoder-server-js-authorised-token/artifacts/out/check-1.txt"
      }
    ]
  }
]
```

# Architecture facts (architecture.md)

# onde-server: architecture summary (run 2, commit aeab46f, branch claude/merge-vultr-coolify-into-production)

## 1. Product, principals, authority, protected resources
Backend for ondeassistir.tv: sports/films data, FCM push, social-media asset generation, its own GoTrue-compatible sign-in, and an ops dashboard. One Express app (`server.js`). Run 1 audited `e794c3a`; seven commits since then (21 files, +771/−120) applied the run-1 fixes, added `/admin/tools`, a client-IP helper and a device-route token binding.

Principals:
- **Anonymous internet:** every route without middleware.
- **Signed-in user:** HS256 token (`aud`/`role` = `authenticated`, no `iss` check, no revocation lookup) via `requireUser` (`middleware/auth.js:74-100`).
- **Admin:** a user token plus an `admin_users` row via `requireOpsAdmin` (5-min per-token cache, `middleware/ops-admin.js`). `requireBasicAuth` now routes any `Bearer` header there and still accepts Basic **when `HTTP_USER` and `HTTP_PASS` are both set** (deployment says they are removed).
- **Service keys:** `API_SECRET_KEY` (`requireAdminOrApiKey`, constant-time, non-matching Bearer falls through to admin check); `API_SECRET` (`requireApiSecret`, plain `!==`).
- **Reel-encoder token holder** (`X-Reel-Token`, fails open when unset).

Protected resources: Supabase via the service-role client (RLS never applies), push reach, paid quota (API-Football, YouTube, RapidAPI tennis, Anthropic, ElevenLabs), public R2 objects and feed files, Cloudflare Images, publishing accounts, Coolify control plane, user PII and FCM tokens, server secrets (inherited by the Python sidecar).

## 2. Comparable baseline
`services/own-auth.js` reimplements Supabase Auth (GoTrue). GoTrue links identities by email only when the provider asserts verification; SQL 03 now matches that and also requires the existing account to be confirmed. Facebook emails are still treated as verified whenever present.

## 3. Stack, deployment, offline limits
- Node 22 ESM, Express 4; Python Flask sidecar on `0.0.0.0:5001`; separate reel-encoder on `0.0.0.0:8080`.
- Coolify Dockerfile (root, `COPY . .`), workers off there (`DISABLE_WORKERS=true`); Render runs an older partial port (`c9de73e`) with workers, not audited separately.
- Local execution: `node_modules` absent. Parent sandbox `tools/sandbox.sh` (no network, loopback down, read-only target, 64 MiB tmpfs, uid 65534, allowlisted env, prlimit/timeout) with stubs; harnesses import `server.js` and call `globalThis.__expressApps[0].dispatch(...)`. Stub caveats: body-size limits not enforced; fetch responses have no body stream unless shaped.

## 4. Entry surfaces and important paths
- **Anonymous data proxies:** `/fixtures*` (5 upstream calls for `?id=`), `/predictions`, `/leagues`, `/players`, `/trophies` (now capped and rate-limited), `/match-videos` (uncached first fetch still anonymous), `/api/tennis/tournament/:id`, **public `/standings?ttl=0`** (forced fetch plus shared `standings_cache` upsert, unvalidated `league`/`season` into the URL).
- **PostgREST `.or()` filters** with raw `team`/`status` (`routes/fixtures.js:184,187,562`, `routes/transfers.js:30`).
- **FCM device routes** (mounted at `/`): `/register-fcm-token` and `/app/heartbeat` via `bindDeviceUser` (tokenless accepted unless `DEVICE_ROUTES_REQUIRE_AUTH=true`; signed-out heartbeat always allowed); upsert keyed on `fcm_token`; anonymous `DELETE /unregister-token/:token` and `/stats`.
- **`/auth/*`:** Google/Facebook/Discord, refresh with Supabase carry-over, logout, `PUT /user`, Discord state with PKCE challenge from caller; limiter on `clientIp`.
- **Admin-gated:** `/api/social/*` (except template-backgrounds GET), `/cloudflare`, `/admin/*`, `/admin/tools` (R2 feed-file writes, API-Football proxy), `/notifications*`, `/ops/*`, FCM sends with caller `data`, page-content generation.
- **Internal:** sidecar (`background_url` fetch or local path open, unbounded canvas), encoder (raw `apiFootballId` as R2 key).
- **Workers/scheduler:** campaign scheduler runs regardless of `DISABLE_WORKERS`; stored campaign rows sent as stored.

## 5. Trust boundaries and strongest control
- Internet → admin/cost actions: mount-level gates (new); env-conditional Basic fallback.
- Internet → user data: `requireUser`; owner binding per route (team subscriptions now token-bound).
- Device routes: optional token binding behind a flag.
- Rate-limit keys: last `X-Forwarded-For` hop; correct only behind exactly one appending proxy.
- Server → sidecar/encoder: network placement; encoder token optional.
- CORS with credentials for fixed origins, `*.onde-admin.pages.dev`, `*.lovable.app`, `*.lovableproject.com`.

## 6. Starting paths
`server.js`, `middleware/{auth,ops-admin,client-ip}.js`, `routes/{admin-tools,fcm,notifications,own-auth,standings,fixtures,fixtures-rounds,transfers,videos,trophies,tennis,social,cloudflare,page-content,campaign}.js`, `services/{own-auth,reel,reel-compose,short-video,image-generator,campaigns}.js`, `sql/own-auth/`, `image-generator/`, `reel-encoder/`, `workers/`, `Dockerfile`.

## 7. Prior coverage (run 1, `audits/onde-server/run-1`)
Run 1: 14 confirmed, 15 needs_validation, 0 rejected. Source changed for every confirmed record (fixes), so none is carried as same-source; each area becomes a `prior_confirmed_changed_source` revalidation unit where hunters must check the fix and its bypasses. Prior needs_validation records (N1–N15) are priority input, not suppression keys: N5, N7, N8, N13, N14, N15 and the sidecar caps are unchanged in source. Prior out-of-scope units (`sources/`, `melhores-momentos/`, `scripts/`) stay out of scope. New surfaces: `/admin/tools`, `client-ip`, `bindDeviceUser`, new CORS origins, SQL 03/02 ordering.

## 8. Companion selection
- **WEB-PROTOCOL-AND-AUTH.md:** JWT claim binding, OAuth callback binding, account linking, session invalidation, API-key/Basic scope, forwarded-header trust.
- **RESOURCE-EXHAUSTION-AND-AVAILABILITY.md:** anonymous paid-API work, unbounded downloads and caches.
- **AI-AND-LLM.md:** Anthropic output stored and served publicly.
- **DATA-ISOLATION-AND-LIFECYCLE.md:** FCM token ownership, deleted-user lifecycle, migration defaults.
- **CLOUD-AND-DEPLOYMENT.md:** sidecar/encoder reachability, secret inheritance, container root, R2 object policy.
- **CLIENT-SIDE.md (Credentialed CORS trust only):** the server's credentialed CORS allow-list now includes wildcard third-party hosting patterns.
- **Not selected:** PROTOCOLS-RPC (no brokers), SUPPLY-CHAIN (no CI or release pipeline; build context under CLOUD), MEMORY-SAFETY (no native code), DESKTOP-MOBILE (no app code; audited separately in `audits/app/run-1`).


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

- verifier_id: `v5-10-reel-encoder-server-js-authorised-token`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v5-10-reel-encoder-server-js-authorised-token/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v5-10-reel-encoder-server-js-authorised-token/artifacts/
- Promotion allowlist: out/check-1.txt .. out/check-5.txt; per-file limit 262144 bytes, cumulative 1048576 bytes.
- Do not modify target source, other agents' directories or any shared run file. Do not install packages. Do not use the network. Never contact deployed endpoints or external/shared services.

## Local execution facility (parent-approved OS-enforced sandbox)
`node_modules` is absent and must not be installed. The parent provides a sandbox runner that enforces every
required control (fresh network namespace with no external route, private mount namespace with the target and
run directory read-only, target-process writes limited to a 64 MiB tmpfs, uid 65534 with no_new_privs, empty
environment from an allowlist, prlimit CPU 60s / AS 2 GiB / NPROC 128 / FSIZE 20 MiB / NOFILE 512, timeout 90s).
It preloads parent-owned stand-ins (/home/user/security-audit-skill/audits/onde-server/run-2/tools/stubs/) for express, @supabase/supabase-js, axios, firebase-admin,
@anthropic-ai/sdk, @aws-sdk/client-s3, cors, dotenv, ffmpeg-static, minimist and jose (jose stand-in = HS256-only
reimplementation with node:crypto; createRemoteJWKSet always fails). Read the stub sources before relying on them.

How to use it:
1. Write a harness ESM file (name matching ^[A-Za-z0-9][A-Za-z0-9._-]*\.mjs$) into YOUR scratch dir.
2. In the harness set any dummy env in process.env BEFORE importing target code, then e.g.
   `await import('/home/user/audit-src/onde-server/server.js'); const app = globalThis.__expressApps[0];`
   `const r = await app.dispatch('DELETE', '/admin/standings/purge/all', { headers: {}, body: {} });`
   `console.log(r.status, JSON.stringify(r.body)); console.log(JSON.stringify(globalThis.__calls));`
   app.listen is a no-op recorder (no socket, no workers). globalThis.__calls records supabase (table + method
   chain), axios, fetch (url + method), s3 (command + input), fcm and anthropic calls. You may shape results with
   globalThis.__supabaseResult = (call) => ({data, error}), globalThis.__fetchResult = (url, opts) => ({status, body}),
   globalThis.__axiosResult = (cfg) => ({status, data}). End with process.exit(0).
   Pure modules can also be imported directly (e.g. services/*.js) and zero-dependency tests run as harnesses.
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-2/tools/sandbox.sh v5-10-reel-encoder-server-js-authorised-token <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v5-10-reel-encoder-server-js-authorised-token/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Stub notes for run 2: the S3 stand-in also exports HeadBucketCommand; loopback is DOWN in the sandbox network namespace, so no socket tests (use in-process dispatch). Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If a replacement record cites a local result you produced, name it as agents/v5-10-reel-encoder-server-js-authorised-token/artifacts/out/check-N.txt (the parent promotes it after you return).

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
