You are a fresh, independent candidate verifier (Phase 3) in a defensive, source-first audit of the onde-server repository at /home/user/onde-server (commit e794c3a). You did not hunt this candidate.

# Candidate-verifier instructions (verbatim)

```text
You did not write this candidate. Try to refute it from repository source and bounded
local evidence. Do not contact deployed endpoints or external/shared services. Run
target-controlled code only inside the approved OS-enforced sandbox: no external
network, empty allowlisted environment, read-only target and tools, scratch-only
writes, and explicit low resource and wall-clock limits. If any control is unavailable,
do not execute; retain the exact missing capability as a needs_validation blocker.
Treat every scratch entry as target-controlled after execution. After the sandbox and
all its processes terminate, only trusted parent-side code may promote a predeclared
scratch-relative file, following the promotion procedure block included verbatim in
this prompt. You and target code never write retained artifacts. If promotion is
unavailable or fails, do not use that file as evidence.

1. Verify every trace and evidence file, positive line number, scope, and description.
   Confirm the first entry is a real lower-trust entrypoint and the last is the
   claimed sink or boundary effect.
2. Reconstruct the strongest source-visible validation, identity, authorization,
   normalization, lifecycle, framework, and containment controls on the path.
   Where the architecture summary names a comparable baseline, note whether it
   shares the pattern — as calibration, never as grounds to dismiss.
3. For a proposed confirmed candidate, independently reproduce the minimum observed
   result when possible. Verify inputs, interface shape, conditions, and affected
   dummy principal/resource. Do not infer a stronger result or continue after it.
4. Verify that likelihood, impact, confidence, and the proposed source fix match only
   what the evidence establishes.
5. For a proposed needs_validation candidate, decide whether the blocker is genuinely
   outside source/local observation. If source refutes the trace, reject it. If the
   missing fact remains decisive, keep needs_validation and make the local and
   owner-observed plans exact and non-destructive.
6. Preserve the fingerprint for the same source-derived root cause across every state.

Return exactly one JSON object and no surrounding prose:
{"decision": "confirmed|needs_validation|rejected", "record": { ... }}
where record exactly matches the decision's verdict branch of the schema included
in this prompt. A corrected record replaces the hunter's wording.
```

# Promotion procedure (verbatim)

```text
Artifact promotion procedure (trusted parent-side code only):
Reference only for you: the parent performs these steps; you never perform them.

Before execution, the parent opens and retains trusted, non-inheritable directory
descriptors for the agent's scratch/ and artifacts/ roots, and records an allowlist
of expected scratch-relative artifact files plus explicit per-file and cumulative
byte limits. Never pass those descriptors to the agent or sandbox. After the sandbox
and all its processes terminate, trusted parent-side code promotes each allowlisted
file separately:

1. Validate the declared relative path: reject absolute, empty, `.`, `..`, or
   symlinked components.
2. Walk each parent component from the retained scratch-root descriptor with
   no-follow directory-relative operations; never reopen by path.
3. Open the leaf no-follow and nonblocking.
4. Verify with `fstat` that it is a regular file with link count exactly one and
   within the recorded per-file and cumulative byte limits.
5. Enforce those limits again while reading from that descriptor.
6. Copy exactly the verified size, repeat `fstat`, and reject a changed identity,
   type, link count, or size.
7. For the destination, walk every parent component from the retained
   artifacts-root descriptor with no-follow directory-relative operations; require
   each existing component to be a real directory, and create any missing directory
   exclusively before reopening and verifying it no-follow.
8. Create the leaf exclusively without following links, verify that the opened
   destination is a regular file with link count exactly one, and copy from the
   verified source descriptor without reopening either path.
9. Use equivalent race-safe APIs on non-POSIX systems.
10. Never recursively copy or glob scratch, extract an archive into artifacts, or
    open or promote a symlink, FIFO, socket, device, directory, hard-linked file,
    changing file, or file that exceeds its bound.
11. If any check is unavailable, cannot be enforced, or fails, discard the scratch
    entry; if it is decisive evidence, retain `needs_validation` with the exact
    promotion blocker.
```

# Candidate under review (hunter wording; proposed_verdict is the hunter's proposal)

```json
{
  "proposed_verdict": "confirmed",
  "fingerprint": "services/reel.js:resolveSlideImages:unbounded-slide-download-holds-reel-lock",
  "title": "Anonymous slide_urls download has no size cap or deadline and holds the process-wide reel lock, blocking all reel generation",
  "description": "POST /api/social/generate-reel-multi accepts up to 10 caller-chosen slide_urls with no authentication. services/reel.js resolveSlideImages fetches each one with no AbortSignal, timeout or byte limit, buffers the whole body in Node memory, and writes it to the shared temp directory. All of this happens inside the process-wide withReelLock while reelInFlight is true. A caller who points a slide at a server that trickles bytes (or never finishes the body) keeps the lock and flag held for as long as the connection lives. Meanwhile every operator's /generate-reel and /generate-reel-multi request gets 429, until the slow server lets go or the process restarts. A caller who points at a large or highly compressed body (undici's fetch decodes Content-Encoding) makes Node buffer an arbitrarily large ArrayBuffer and write it to tmp. Only the lock-hold denial and the uncapped byte write were demonstrated. Process-wide memory exhaustion and ffmpeg decode amplification from oversized slide dimensions (services/reel-compose.js runFfmpeg has no timeout) were not demonstrated and do not affect the severity.",
  "root_cause": "resolveSlideImages (services/reel.js:246-251) calls fetch(slide.url) without a signal and reads resp.arrayBuffer() with no Content-Length or streamed byte limit. It runs inside withReelLock after reelInFlight=true (services/reel.js:663-664), and the flag is cleared only when the job settles (:699). The routes rely on that flag to refuse other callers (routes/social.js:685,1132). The only source-visible bounds are the slide count (routes/social.js:1115) and undici's per-chunk idle timeouts, so neither bytes nor total time is limited.",
  "intended_behavior": "Each caller-supplied slide download should have a total deadline and a byte cap at about the size the encoder accepts (the encoder itself rejects bodies over 64 MiB at reel-encoder/server.js:87), and should check image dimensions before ffmpeg. A slow or oversized source should fail that one job quickly and release the reel lock, without blocking other operators.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "server.js",
      "line": 167,
      "scope": "app.use('/api/social', socialRouter)",
      "description": "Social router mounted with no authentication middleware"
    },
    {
      "kind": "propagation",
      "file": "routes/social.js",
      "line": 1102,
      "scope": "router.post('/generate-reel-multi')",
      "description": "Caller-supplied slide_urls taken from the body; only the count is checked (line 1115)"
    },
    {
      "kind": "propagation",
      "file": "routes/social.js",
      "line": 1191,
      "scope": "router.post('/generate-reel-multi')",
      "description": "Slides {url} passed to generateMultiReel"
    },
    {
      "kind": "propagation",
      "file": "services/reel.js",
      "line": 664,
      "scope": "generateMultiReel",
      "description": "reelInFlight=true inside the process-wide withReelLock; cleared only in finally at line 699"
    },
    {
      "kind": "propagation",
      "file": "services/reel.js",
      "line": 246,
      "scope": "resolveSlideImages",
      "description": "fetch(slide.url) with no signal, timeout or size limit"
    },
    {
      "kind": "sink",
      "file": "services/reel.js",
      "line": 251,
      "scope": "resolveSlideImages",
      "description": "Whole body buffered with arrayBuffer() and written to os.tmpdir() with no byte cap; the lock stays held until the body completes"
    }
  ],
  "evidence": [
    {
      "file": "services/reel.js",
      "line": 246,
      "description": "const resp = await fetch(slide.url); no options, so no AbortSignal and no deadline"
    },
    {
      "file": "services/reel.js",
      "line": 251,
      "description": "await fs.writeFile(imagePath, Buffer.from(await resp.arrayBuffer())); full-body buffering with no length check"
    },
    {
      "file": "services/reel.js",
      "line": 573,
      "description": "isReelInFlight() exposes the process-wide flag the routes use to refuse every other caller"
    },
    {
      "file": "routes/social.js",
      "line": 1132,
      "description": "generate-reel-multi returns 429 while any reel is in flight (generate-reel does the same at line 685)"
    },
    {
      "file": "routes/social.js",
      "line": 1115,
      "description": "Only the slide count is bounded; nothing bounds the bytes or the time per slide"
    },
    {
      "file": "reel-encoder/server.js",
      "line": 87,
      "description": "Sibling control: the encoder caps its request body at 64 MiB, while the Node-side download that feeds it has no cap"
    }
  ],
  "conditions": [
    {
      "kind": "authentication_level",
      "description": "None: /api/social is mounted without auth (recorded separately under routes/social.js:router:unauthenticated-mount-api-social)"
    },
    {
      "kind": "third_party_dependency",
      "description": "Caller controls an HTTP server reachable from the onde-server instance that can trickle or send a large body"
    },
    {
      "kind": "data_state",
      "description": "No other reel already in flight when the request arrives, so the request takes the lock"
    }
  ],
  "execution": {
    "attacker_perspective": "Anonymous internet client able to host a slow or large HTTP response",
    "payloads": [
      "POST /api/social/generate-reel-multi {\"slide_urls\":[\"http://big.fixture.invalid/a.jpg\",\"http://hang.fixture.invalid/b.jpg\"],\"slug\":\"harness-a\"}; fixture fetch: a.jpg = 12 MiB stream, b.jpg = 1 byte then the body never completes",
      "POST /api/social/generate-reel-multi {\"slide_urls\":[\"http://other.fixture.invalid/x.jpg\"],\"slug\":\"harness-b\"}",
      "POST /api/social/generate-reel {\"api_football_id\":1}"
    ],
    "instructions": [
      "In the parent sandbox (no network, uid 65534, 64 MiB tmpfs, AS 2 GiB, CPU 60s, timeout 90s), import the real server.js, then replace globalThis.fetch with in-process fixtures that return Response streams for the two fixture hosts and record whether an AbortSignal was passed",
      "Dispatch request A without awaiting it, poll TMPDIR for reel-multi-harness-a-*/slide-00.jpg, wait 3s, then dispatch request B and request C with no auth headers",
      "Run: tools/sandbox.sh h13-download-bounds h1.mjs check-2 TMPDIR=<scratch>/run"
    ],
    "observed_result": "A.slide-00 written bytes = 12582912 streamed = 12582912; both fixture fetches hasSignal=false; A still pending after 3s = true; B generate-reel-multi -> 429 'A reel is already being generated'; C generate-reel -> 429; the reel-multi temp dir was still present"
  },
  "remediation": {
    "strategy": "Download each slide with a total deadline (AbortSignal.timeout) and a streamed byte cap, checking Content-Length first. Reject non-image content and oversized dimensions before ffmpeg, add a timeout to ffmpeg, and put reelInFlight=true and mkdtemp inside the try so the flag is always cleared. Fetching slides before taking the lock, or giving the whole job a deadline, also stops one slow source from blocking other operators.",
    "code_changes": [
      {
        "file_name": "services/reel.js",
        "fixed_code": "const SLIDE_MAX_BYTES = 15 * 1024 * 1024;\nconst SLIDE_FETCH_TIMEOUT_MS = 20_000;\n\nasync function downloadSlide(url, dest) {\n  const resp = await fetch(url, { signal: AbortSignal.timeout(SLIDE_FETCH_TIMEOUT_MS) });\n  if (!resp.ok) throw new Error(`could not fetch ${url} (HTTP ${resp.status})`);\n  if (Number(resp.headers.get('content-length')) > SLIDE_MAX_BYTES) throw new Error(`${url} exceeds ${SLIDE_MAX_BYTES} bytes`);\n  const chunks = []; let total = 0;\n  for await (const chunk of resp.body) {\n    total += chunk.byteLength;\n    if (total > SLIDE_MAX_BYTES) { await resp.body.cancel().catch(() => {}); throw new Error(`${url} exceeds ${SLIDE_MAX_BYTES} bytes`); }\n    chunks.push(chunk);\n  }\n  await fs.writeFile(dest, Buffer.concat(chunks));\n}\n// in resolveSlideImages: if (slide.url) { const imagePath = path.join(tmpDir, filename); await downloadSlide(slide.url, imagePath); ... }\n// in generateReel/generateMultiReel: let tmpDir; try { reelInFlight = true; tmpDir = await fs.mkdtemp(...); ... } finally { reelInFlight = false; if (tmpDir) fs.rm(tmpDir, { recursive: true, force: true }).catch(() => {}); }"
      }
    ]
  },
  "severity": {
    "likelihood": {
      "score": "high",
      "reason": "Unauthenticated route; one request plus one slow socket is enough, and the attacker spends almost nothing"
    },
    "impact": {
      "score": "medium",
      "reason": "Reel generation (single and combined) is denied to every operator for as long as the attacker keeps the connection alive, and recovery can need a process restart. Uncapped bytes are written to shared tmp. Process-wide memory exhaustion was not demonstrated."
    },
    "overall_severity": "medium"
  },
  "confidence": {
    "score": "high",
    "reason": "Shown through the real route and middleware in the sandbox, and matches a direct reading of the source; the only bound outside the repo is undici's per-chunk idle timeout, which a trickling server avoids"
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-1 and were promoted by trusted parent code; you may read them.

```json
[
  {
    "coverage_id": "services%2Freel.js%23resolveSlideImages%3B%20image-generator%2Fsoccer_image_generator.py%23_open_template::caller-chosen%20remote%20resource%20size%20to%20Node%20and%20sidecar%20memory::services%2Freel.js%2Bimage-generator::RESOURCE-EXHAUSTION-AND-AVAILABILITY.md%23Unbounded%20buffering%20and%20cardinality",
    "surface": "/api/social/generate-reel-multi slide_urls downloads in Node; template-preview and summary-preview background_url downloads in the Pillow sidecar",
    "boundary": "anonymous caller-chosen remote resource size versus Node process memory and tmp disk, and sidecar memory on the shared instance",
    "attack_class": "Unbounded buffering and cardinality",
    "checks": [
      {
        "agent_id": "h13-download-bounds",
        "reviewed_paths": [
          "routes/social.js",
          "server.js",
          "services/reel.js",
          "services/reel-compose.js",
          "reel-encoder/server.js"
        ],
        "invariant": "Caller-chosen slide_urls downloads in /api/social/generate-reel-multi have a per-object byte cap, a total deadline, and cannot hold the process-wide reel lock indefinitely",
        "method": "source",
        "result": "server.js:167 mounts /api/social with no auth. routes/social.js:1115 caps only the slide count (MAX_REEL_SLIDES=10). services/reel.js:246 calls fetch(slide.url) with no signal or timeout, and :251 buffers the whole body with arrayBuffer() before writeFile to os.tmpdir(), with no Content-Length or streamed byte check. All of this runs inside withReelLock with reelInFlight=true (:663-664), and that flag is reset only in finally (:699). While it is set, both reel routes answer 429 (routes/social.js:685,1132). The only wait bound is undici's default per-chunk idle timeout (headers and body, 300s each), which a trickling server can avoid. The sibling encoder has a 64 MiB body cap (reel-encoder/server.js:87); the Node download has no equivalent.",
        "artifact": null
      },
      {
        "agent_id": "h13-download-bounds",
        "reviewed_paths": [
          "routes/social.js",
          "server.js",
          "services/reel.js"
        ],
        "invariant": "A slide fetch with no cap and no deadline holds reelInFlight and denies reel generation to every other caller",
        "method": "local",
        "result": "An anonymous POST /api/social/generate-reel-multi was sent through the real server.js with two in-process fixture URLs. The 12 MiB slide was written in full (slide-00.jpg = 12582912 bytes). Neither fetch got an AbortSignal (hasSignal=false). With the second body never finishing, request A was still pending after 3s. A second caller then got 429 on both generate-reel-multi and generate-reel, and the temp dir was still on disk. An unrelated undici WASM allocation rejection in the log comes from the 2 GiB address-space limit and is not on this path.",
        "artifact": "agents/h13-download-bounds/artifacts/out/check-2.txt"
      },
      {
        "agent_id": "h13-download-bounds",
        "reviewed_paths": [
          "services/reel.js"
        ],
        "invariant": "The reel-in-flight flag is cleared on every failure path",
        "method": "local",
        "result": "With an unwritable TMPDIR, mkdtemp at services/reel.js:665 threw EACCES. It runs after reelInFlight=true (:664) and outside the try/finally, so the flag was never reset: later generate-reel-multi and generate-reel calls returned 429 even though no job was running. The same ordering exists in generateReel (:596-597). Recorded as hardening; an anonymous caller cannot force a mkdtemp failure on its own.",
        "artifact": "agents/h13-download-bounds/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "h13-download-bounds",
        "reviewed_paths": [
          "routes/social.js",
          "services/image-generator.js",
          "image-generator/app.py",
          "image-generator/soccer_image_generator.py",
          "image-generator/matchday_summary.py",
          "image-generator/requirements.txt"
        ],
        "invariant": "A caller background_url sent to the Pillow sidecar is bounded in bytes, total time and decoded pixels before it allocates memory",
        "method": "source",
        "result": "/api/social/template-preview (routes/social.js:617,631) and /summary-preview (:832,855) forward background_url to Flask /preview and /preview-summary (services/image-generator.js:351,307). There it becomes template_path or background (image-generator/app.py:148,187,364) and reaches _open_template (soccer_image_generator.py:210; matchday_summary.py:408). That function calls requests.get(tpl, timeout=15) with no stream and no size check (:223), keeps the whole response.content (:225-226), then runs Image.open(...).convert('RGBA') (:231). Nothing in the repo lowers Image.MAX_IMAGE_PIXELS, so Pillow (>=11, per requirements.txt) only warns up to about 89.5M pixels and errors only above about 179M. That means a highly compressed image under 1 MB can make the sidecar allocate hundreds of MB. The requests timeout is per read, not a total deadline. Node aborts its own call after 60s (services/image-generator.js:175), but the Flask worker thread keeps running; the dev server is threaded by default (app.py:386). The sidecar cannot be run in the approved runner (Flask and pytz are missing, Pillow is not exposed).",
        "artifact": null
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

### RESOURCE-EXHAUSTION-AND-AVAILABILITY.md

## Validation rules (apply before reporting ANY finding here)

1. Name untrusted input, requester work, service amplification or retained resource, shared blast radius, and recovery. Missing limits without concrete shared impact are hardening.
2. Confirm no source-visible upstream, parser, queue, tenant, or framework bound prevents the path. Unknown deployed controls require `needs_validation`.
3. For superlinear behavior, establish the accepted complexity and bounded local growth. For leaks, show repeatable retention after cleanup should occur. For fatal paths, identify process/supervisor isolation.
4. Prioritize by low requester work, unauthenticated reachability, cross-tenant scope, persistence, and poor recovery; do not validate with availability impact.
5. Return `confirmed` only with safe local proof and meaningful shared effect. Return `needs_validation` with the exact upstream limit, topology, quota, or recovery observation an owner must check.

# Prior records with the same fingerprint

None (first run).

# Your agent identity and execution boundary

- verifier_id: `v3-26-services-reel-js-resolveslideimages-unbo`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v3-26-services-reel-js-resolveslideimages-unbo/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v3-26-services-reel-js-resolveslideimages-unbo/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-1/tools/sandbox.sh v3-26-services-reel-js-resolveslideimages-unbo <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v3-26-services-reel-js-resolveslideimages-unbo/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If your record cites a local result you produced, name it in execution.instructions or observed_result as agents/v3-26-services-reel-js-resolveslideimages-unbo/artifacts/out/check-N.txt (the parent promotes it after you return).

# Schema branches of report-schema.json (verbatim)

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

Final answer: exactly one JSON object {"decision": ..., "record": {...}} with no surrounding prose and no markdown fence. The record must include "verdict" equal to the decision and keep the fingerprint `services/reel.js:resolveSlideImages:unbounded-slide-download-holds-reel-lock` unless you establish a genuinely different root cause.
