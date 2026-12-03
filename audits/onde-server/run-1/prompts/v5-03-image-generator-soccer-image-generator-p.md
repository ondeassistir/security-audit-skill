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
  "fingerprint": "image-generator/soccer_image_generator.py:_open_template:unbounded-background-download-and-decode",
  "title": "An anonymous caller's background_url is downloaded in full and decoded to RGBA in the shared Pillow sidecar, with no byte, total-time or pixel limit tighter than Pillow's default",
  "description": "The anonymous routes POST /api/social/template-preview (routes/social.js:617) and POST /api/social/summary-preview (routes/social.js:832) take background_url from the request body. They forward it unchanged to the local Flask sidecar's /preview (services/image-generator.js:351) and /preview-summary (services/image-generator.js:307) endpoints. There it becomes template_path (image-generator/app.py:148, 190) or background (image-generator/app.py:364) and reaches EnhancedSoccerImageGenerator._open_template. For an http(s) value, _open_template calls requests.get(tpl, timeout=15) without stream=True and without a Content-Length or streamed byte check (soccer_image_generator.py:223), so the whole body is buffered in memory. The 15s timeout applies to connect and to each read, so it is not a total deadline. The function then runs Image.open(BytesIO(data)).convert('RGBA') (soccer_image_generator.py:231). Nothing under image-generator/ sets Image.MAX_IMAGE_PIXELS, so Pillow's default applies: about 89.5M pixels gives only a DecompressionBombWarning, and Pillow raises an error only above about 179M pixels. A small, highly compressible image just under that limit (for example about 13000x13000 in a single colour) would need about 169M pixels x 4 bytes, roughly 676 MB, for the RGBA buffer alone, plus the decoded source buffer. The strongest source-visible controls do not prevent this. The _BoundedCache (soccer_image_generator.py:57-66, 48 MB default) only limits retained encoded bytes and does not cache items larger than its budget; it does not limit the size of each request's download or decode. Node's 60s AbortController (services/image-generator.js:175) only abandons Node's own wait; the Flask worker keeps running, and app.run() at image-generator/app.py:386 uses Werkzeug's threaded development server, so concurrent requests each allocate at the same time. The sidecar is a child process of the Node server on the same instance; the code comments describe a 512 MB budget (services/reel.js:16, soccer_image_generator.py:41). If the Python child is killed, Node restarts it at most 5 times in 60s and then gives up (services/image-generator.js:28-30, 78-81). After that, every preview and generation request returns 503 until the whole service restarts, so recovery is poor. Correction to the hunter's trace: the template_path=background call is at app.py:190, not 187. Separate from the existing SSRF/local-path candidate for the same function, and from the uncapped canvas_width/canvas_height sizing in the preview handlers, which are different root causes.",
  "claimed_root_cause": "_open_template (image-generator/soccer_image_generator.py:210-235) accepts a remote body of any size, with no streamed byte cap and no total deadline (line 223), buffers it in full (line 225), and decodes it to RGBA (line 231) with no pixel limit tighter than Pillow's default decompression-bomb threshold. It runs in a threaded sidecar process that shares the instance's memory with the Node server and has a capped restart policy.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "routes/social.js",
      "line": 617,
      "scope": "router.post('/template-preview')",
      "description": "Anonymous route (/api/social is mounted with no auth) reads background_url from req.body and passes it to previewImage; /summary-preview at line 832 does the same with previewSummary"
    },
    {
      "kind": "propagation",
      "file": "services/image-generator.js",
      "line": 351,
      "scope": "previewImage",
      "description": "background_url is posted unchanged to Flask /preview (and to /preview-summary at line 307) through postToFlask"
    },
    {
      "kind": "propagation",
      "file": "services/image-generator.js",
      "line": 175,
      "scope": "postToFlask",
      "description": "A 60s AbortController only cancels Node's fetch; nothing cancels the Flask worker thread"
    },
    {
      "kind": "propagation",
      "file": "image-generator/app.py",
      "line": 148,
      "scope": "preview",
      "description": "background = body.get('background_url') is passed as template_path=background to create_match_image at line 190"
    },
    {
      "kind": "propagation",
      "file": "image-generator/soccer_image_generator.py",
      "line": 289,
      "scope": "create_match_image",
      "description": "img = self._open_template(tpl), where tpl is the caller's template_path"
    },
    {
      "kind": "propagation",
      "file": "image-generator/soccer_image_generator.py",
      "line": 223,
      "scope": "_open_template",
      "description": "requests.get(tpl, timeout=15) with no stream and no size check; response.content is buffered in full at line 225"
    },
    {
      "kind": "sink",
      "file": "image-generator/soccer_image_generator.py",
      "line": 231,
      "scope": "_open_template",
      "description": "Image.open(BytesIO(data)).convert('RGBA') fully decodes and converts the caller's image under Pillow's default MAX_IMAGE_PIXELS"
    }
  ],
  "evidence": [
    {
      "file": "image-generator/soccer_image_generator.py",
      "line": 223,
      "description": "requests.get(tpl, timeout=15): the timeout covers connect and each read, not the total time; there is no stream=True and no Content-Length or byte-count check"
    },
    {
      "file": "image-generator/soccer_image_generator.py",
      "line": 231,
      "description": "Full decode plus RGBA conversion; no Image.MAX_IMAGE_PIXELS override exists anywhere under image-generator/"
    },
    {
      "file": "image-generator/soccer_image_generator.py",
      "line": 57,
      "description": "_BoundedCache.put limits only the retained encoded bytes across requests (48 MB default, line 92); it does not limit the size of one request's download or decoded pixel buffer"
    },
    {
      "file": "image-generator/matchday_summary.py",
      "line": 408,
      "description": "_summary_canvas calls the same inherited _open_template with the caller's background from /preview-summary (app.py:364)"
    },
    {
      "file": "image-generator/app.py",
      "line": 386,
      "description": "app.run(host='0.0.0.0', port=port, debug=False): Werkzeug development server, threaded by default, so concurrent previews allocate in parallel"
    },
    {
      "file": "services/image-generator.js",
      "line": 175,
      "description": "The 60s abort applies on the Node side only; work in the sidecar continues after Node gives up"
    },
    {
      "file": "services/image-generator.js",
      "line": 79,
      "description": "Restart policy gives up after 5 sidecar restarts within 60s (lines 28-30, 78-81), leaving the image generator unavailable until the service restarts"
    },
    {
      "file": "services/reel.js",
      "line": 16,
      "description": "Source comment describes a 512MB instance shared by Node and the other processes"
    },
    {
      "file": "image-generator/requirements.txt",
      "line": 9,
      "description": "Pillow>=11.0.0 is a version floor only, so the deployed version and its default decompression-bomb limits are not pinned"
    }
  ],
  "blockers": [
    "The sidecar's Python code cannot run in the parent-approved sandbox runner: Flask and pytz are missing, and the host's Pillow and requests are not exposed through tools/sandbox.sh. Running target Python outside the runner is not permitted, so no bounded local check of peak memory was possible.",
    "Shared impact depends on deployment facts outside the repository: the Coolify container memory limit for onde-server, whether Node and the Python sidecar share one cgroup, which process the OOM killer selects, the installed Pillow version, and whether any runtime setting changes Image.MAX_IMAGE_PIXELS."
  ],
  "validation_plan": {
    "local": "In an isolated sandbox with no network, a read-only target, Pillow and requests installed but not Flask, and an address-space cap of about 1.5 GiB, import image-generator/soccer_image_generator.py with a minimal config stub. Replace requests.get with a stub that returns an object whose .content is a single-colour PNG of about 13000x13000 pixels (under 1 MB) and whose raise_for_status() does nothing. Call EnhancedSoccerImageGenerator(config)._open_template('https://fixture.invalid/bg.png'). Record peak RSS (resource.getrusage), confirm the call emits only DecompressionBombWarning and returns a 13000x13000 RGBA image, and confirm the cache does not retain it. In a second run, stub a local in-process HTTP server that sends one byte every 10s, call the real requests.get(url, timeout=15), and confirm that total elapsed time exceeds 15s while the call keeps going. Stop each run at a fixed wall-clock limit.",
    "deployment": "Owner check, non-destructive and without sending the payload: read the Coolify memory limit for the onde-server application, run `pip show Pillow` and `python3 -c \"from PIL import Image; print(Image.MAX_IMAGE_PIXELS)\"` inside the running container, confirm from /proc/<pid>/cgroup that node and the python3 app.py child share one cgroup, and check whether any reverse proxy in front of /api/social adds request rate limits or timeouts. If the limit is near the 512 MB noted in source, one decode of about 676 MB in the sidecar would exceed it. Repeated kills then hit the 5-restarts-per-60s cap in services/image-generator.js."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-1 and were promoted by trusted parent code; you may read them and the harness sources in the named agents' scratch directories, but you must not write there.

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
      },
      {
        "agent_id": "v3-03-image-generator-soccer-image-generator-p",
        "reviewed_paths": [
          "image-generator/app.py",
          "image-generator/matchday_summary.py",
          "image-generator/requirements.txt",
          "image-generator/soccer_image_generator.py",
          "routes/social.js",
          "services/image-generator.js",
          "services/reel.js"
        ],
        "invariant": "Phase 3 independent verification of image-generator/soccer_image_generator.py:_open_template:unbounded-background-download-and-decode",
        "method": "source",
        "result": "needs_validation: The sidecar's Python code cannot run in the parent-approved sandbox runner: Flask and pytz are missing, and the host's Pillow and requests are not exposed through tools/sandbox.sh. Running target Python outside the runner is not permitted, so no bounded local check of peak memory was possible.; Shared impact depends on deployment facts outside the repository: the Coolify container memory limit for onde-server, whether Node and the Python sidecar share one cgroup, which process the OOM killer selects, the installed Pillow version, and whether any runtime setting changes Image.MAX_IMAGE_PIXELS.",
        "artifact": null
      },
      {
        "agent_id": "v3-26-services-reel-js-resolveslideimages-unbo",
        "reviewed_paths": [
          "reel-encoder/server.js",
          "routes/social.js",
          "server.js",
          "services/reel.js"
        ],
        "invariant": "Phase 3 independent verification of services/reel.js:resolveSlideImages:unbounded-slide-download-holds-reel-lock",
        "method": "source",
        "result": "confirmed: From agents/v3-26-services-reel-js-resolveslideimages-unbo/artifacts/out/check-1.txt: slide-00 bytes written = 16777216 (all 16 MiB). Both fixture fetches were called with no options (signal=false, optsKeys=[]). At about 1s, 3s and 5s, with 4, 14 and 24 bytes trickled, request A was still pending, B generate-reel-multi got 429 and C generate-reel got 429. The '2 slide(s) ready' log appeared only after the trickled body was ended, at 5.0s, so the lock was held for exactly as long as the caller-controlled body kept flowing. This matches the hunter's independent check-2, which used a 12 MiB body and a body that never finishes.",
        "artifact": null
      },
      {
        "agent_id": "v3-26-services-reel-js-resolveslideimages-unbo",
        "reviewed_paths": [
          "reel-encoder/server.js",
          "routes/social.js",
          "server.js",
          "services/reel.js"
        ],
        "invariant": "Phase 3 independent local reproduction for services/reel.js:resolveSlideImages:unbounded-slide-download-holds-reel-lock",
        "method": "local",
        "result": "confirmed: From agents/v3-26-services-reel-js-resolveslideimages-unbo/artifacts/out/check-1.txt: slide-00 bytes written = 16777216 (all 16 MiB). Both fixture fetches were called with no options (signal=false, optsKeys=[]). At about 1s, 3s and 5s, with 4, 14 and 24 bytes trickled, request A was still pending, B generate-reel-multi got 429 and C generate-reel got 429. The '2 slide(s) ready' log appeared only after the trickled body was ended, at 5.0s, so the lock was held for exactly as long as the caller-controlled body kept flowing. This matches the hunter's independent check-2, which used a 12 MiB body and a body that never finishes.",
        "artifact": "agents/v3-26-services-reel-js-resolveslideimages-unbo/artifacts/out/check-1.txt"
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

# Your agent identity and execution boundary

- verifier_id: `v5-03-image-generator-soccer-image-generator-p`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-03-image-generator-soccer-image-generator-p/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-03-image-generator-soccer-image-generator-p/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-1/tools/sandbox.sh v5-03-image-generator-soccer-image-generator-p <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v5-03-image-generator-soccer-image-generator-p/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If a replacement record cites a local result you produced, name it as agents/v5-03-image-generator-soccer-image-generator-p/artifacts/out/check-N.txt (the parent promotes it after you return).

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

Final answer: exactly one JSON object with no surrounding prose and no markdown fence — either {"decision":"verified","fingerprint":"image-generator/soccer_image_generator.py:_open_template:unbounded-background-download-and-decode"} when every required check passes, or {"decision":"replace","reason":"...","record":{...}} with a complete corrected record. In the reason, state whether the change is material (verdict promotion, root cause, trace, execution input or observed result, demonstrated impact, or severity) or only non-material wording/line corrections. A replacement trace must be a single chain: first entry kind entrypoint, last kind sink, every other entry propagation.
