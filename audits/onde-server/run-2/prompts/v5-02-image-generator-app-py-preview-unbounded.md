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
  "fingerprint": "image-generator/app.py:preview:unbounded-canvas-size",
  "title": "Image-generator sidecar allocates Pillow canvases at any caller-chosen size; admins reach it through Node, and any peer that can connect to port 5001 reaches it directly",
  "description": "POST /preview (app.py:142-144) and POST /preview-summary (app.py:353-354) on the Flask sidecar convert caller canvas_width and canvas_height into a Pillow size with int() and apply no upper bound. On /preview-summary, layout.canvas does the same when the canvas fields are omitted and there is no remote template override (matchday_summary.py:178-179, 227-228). Each render keeps several full-size buffers alive at once. With no background, there is the gradient base from _create_beautiful_background (soccer_image_generator.py:437, plus a second RGBA pattern buffer at :460), the RGBA overlay (matchday_summary.py:366), the alpha_composite result (:385) and the RGB final buffer (:386), followed by a full-size JPEG encode. With a background, a LANCZOS resize to the requested size happens first (:419; soccer_image_generator.py:309). The radial-gradient loop draws about max(size)/10 filled ellipses, so CPU cost grows faster than the pixel count. A small JSON body can therefore ask for gigabytes of memory and a long CPU burst. Node's 60 s AbortController (services/image-generator.js:26, 174-175) does not stop the Python work, and the Flask development server is threaded by default, so concurrent requests add up. Reachability at aeab46f: (1) Through Node, only the admin-gated POST /api/social/summary-preview forwards the dimensions. server.js:173-174 applies requireOpsAdmin. A local check got 401 for an anonymous request and 200 for a dummy admin, and the 100000x100000 dimensions reached the sidecar body unchanged (agents/s12-sidecar-canvas/artifacts/out/check-1.txt). The Node previewImage paths (/api/social/template-preview, /image/preview) do not forward a canvas size. Because the Node path is admin-only, the run-1 anonymous path is closed. (2) The sidecar has no authentication and binds 0.0.0.0:5001 (app.py:386), so any network peer that can reach that port can send oversized /preview or /preview-summary requests directly. The Dockerfile EXPOSEs only 3000, so that reachability is a deployment fact. If memory runs out, the OOM killer may kill the Python child or the Node process, since both are in one container. Node respawns the sidecar at most 5 times in 60 s (services/image-generator.js:29-30, 76-87, 110-128). After that, nothing calls spawnFlask again (server.js:207 is the only startImageGenerator call), and sidecar-backed routes return 503 until Node restarts.",
  "claimed_root_cause": "Neither the sidecar (image-generator/app.py:144, :354; matchday_summary.py:227-228 for layout.canvas) nor the Node proxy (routes/social.js:832-858, services/image-generator.js:315) checks caller canvas dimensions against a maximum width, height or pixel count before Pillow allocates canvases at that size. Image.new does not apply Pillow's MAX_IMAGE_PIXELS decompression-bomb check, and the code never sets that limit anyway. The sidecar itself has no authentication on a 0.0.0.0 bind.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "routes/social.js",
      "line": 832,
      "scope": "router.post('/summary-preview')",
      "description": "Admin-gated handler (server.js:173-174 requireOpsAdmin) that destructures canvas_width/canvas_height and layout from req.body with no validation. A non-empty matches[] is used as-is. The lower-trust alternative entry is a direct connection to the unauthenticated sidecar at app.py:354 / app.py:144 (bind at app.py:386)."
    },
    {
      "kind": "propagation",
      "file": "routes/social.js",
      "line": 855,
      "scope": "previewSummary call",
      "description": "Passes canvas_width/canvas_height (line 857) and layout through unchanged"
    },
    {
      "kind": "propagation",
      "file": "services/image-generator.js",
      "line": 315,
      "scope": "previewSummary",
      "description": "Spreads canvas_width/canvas_height into the JSON posted to http://127.0.0.1:5001/preview-summary whenever both are truthy, with no cap or type check"
    },
    {
      "kind": "propagation",
      "file": "image-generator/app.py",
      "line": 354,
      "scope": "preview_summary",
      "description": "size = (int(width), int(height)) with no range check, passed to summary_generator.render_preview. The sidecar has no authentication and binds 0.0.0.0 (app.py:386)."
    },
    {
      "kind": "propagation",
      "file": "image-generator/matchday_summary.py",
      "line": 364,
      "scope": "_render_page",
      "description": "Calls _summary_canvas(size). With no background this returns _create_beautiful_background(size) (line 410): full-size RGBA base and pattern buffers plus about max(size)/10 ellipses. With a background, it resizes the background to size with LANCZOS (line 419)."
    },
    {
      "kind": "sink",
      "file": "image-generator/matchday_summary.py",
      "line": 386,
      "scope": "_render_page",
      "description": "More full-size allocations: the RGBA overlay at line 366, alpha_composite at line 385, the RGB final buffer at line 386, then a full-size JPEG encode"
    }
  ],
  "evidence": [
    {
      "file": "image-generator/app.py",
      "line": 144,
      "description": "/preview: size = (int(width), int(height)) from caller canvas_width/canvas_height with no bound. No Node route forwards a size here (previewImage omits canvas keys, observed in check-1), so only a direct sidecar connection reaches it."
    },
    {
      "file": "image-generator/app.py",
      "line": 354,
      "description": "/preview-summary: size from the caller's canvas dimensions with no bound. Non-numeric values raise outside the try block and return 500; negative values raise ValueError."
    },
    {
      "file": "image-generator/matchday_summary.py",
      "line": 228,
      "description": "When canvas_width/height are omitted, render_preview (line 178-179) uses _summary_canvas_size. With no remote template override, it returns int(layout.canvas[0]), int(layout.canvas[1]) from the caller-merged layout, with no bound."
    },
    {
      "file": "image-generator/soccer_image_generator.py",
      "line": 437,
      "description": "_create_beautiful_background allocates Image.new('RGBA', size), draws ellipses from max(size)//2 down in steps of 5 (line 457), then allocates a second full-size RGBA pattern buffer (line 460) and composites it (line 471)"
    },
    {
      "file": "image-generator/soccer_image_generator.py",
      "line": 309,
      "description": "The /preview renderer resizes the template to the caller size with LANCZOS, then allocates a full-size overlay (line 315) and a full-size final RGB image (line 353)"
    },
    {
      "file": "image-generator/app.py",
      "line": 386,
      "description": "app.run(host='0.0.0.0', port=port, debug=False): no authentication, all interfaces, threaded by default in the Flask development server"
    },
    {
      "file": "services/image-generator.js",
      "line": 76,
      "description": "shouldRestart: after MAX_RESTARTS_PER_WINDOW=5 exits within RESTART_WINDOW_MS=60000 (lines 29-30), it returns false and the sidecar is not respawned. server.js:207 is the only startImageGenerator call."
    },
    {
      "file": "services/image-generator.js",
      "line": 26,
      "description": "GENERATE_TIMEOUT_MS=60000 only aborts Node's fetch (lines 174-175). The Python render keeps running."
    },
    {
      "file": "server.js",
      "line": 174,
      "description": "requireOpsAdmin gates every /api/social route except GET template-backgrounds. A local check (agents/s12-sidecar-canvas/artifacts/out/check-1.txt) got 401 for an anonymous request and 200 for a dummy admin, and canvas_width=canvas_height=100000 was forwarded verbatim to the sidecar /preview-summary body."
    },
    {
      "file": "Dockerfile",
      "line": 53,
      "description": "Only port 3000 is EXPOSEd. Whether any lower-trust network can reach 5001 depends on the Coolify/Docker network configuration, which is not in the repo."
    }
  ],
  "blockers": [
    "Memory and CPU growth of render_preview / create_match_image at increasing canvas sizes was not observed. The approved sandbox runner executes only Node and lacks Flask and pytz, and running the Python target code outside the runner is prohibited.",
    "Through Node the path is admin-only (observed). A lower-trust principal reaches the bug only by connecting directly to TCP 5001. That depends on deployment facts outside the repository: the Coolify/Docker network mode, published ports, and which other containers, tenants or hosts share a network with the onde-server container.",
    "The shared impact depends on the onde-server container's memory limit (the Dockerfile sets none), on which process the kernel OOM killer picks (the Python child or Node), and on Coolify's container restart policy."
  ],
  "validation_plan": {
    "local": "In an isolated container with no network, a read-only target, Python 3 with Flask, Pillow and pytz, a memory cgroup of about 1 GiB and a 60 s CPU limit: import image-generator/matchday_summary.py and call MatchdaySummaryGenerator().render_preview([one dummy match], '<tmp>/out.jpg', is_vertical=False, layout={}, size=(n, n), background=None) for n = 1080, 2000 and 4000, one call at a time. Record peak RSS (ru_maxrss) and wall time for each. Stop once memory scales with about 4 bytes x n^2 x the number of live buffers and CPU grows superlinearly. Do not exceed 4000 and do not run calls concurrently. Regression test after the fix: canvas_width/canvas_height (and layout.canvas) that are non-integer, non-positive, or have a width*height above the cap (for example 2160x2700 or 4096x4096) must return 400 from /preview and /preview-summary before any Image.new call.",
    "deployment": "The owner checks on the Coolify host, read-only: docker inspect of the onde-server container for published ports (is 5001 mapped?), the network mode (host or bridge) and the attached networks, and lists the other containers or services that share those networks and could reach TCP 5001. They record the container's memory limit and restart policy, and confirm that Node and the /opt/venv/bin/python3 app.py child share that one cgroup. Do not send oversized requests to production. If a staging test is wanted, send one /api/social/summary-preview request as a dummy admin with a single dummy match, no background_url and canvas 3000x3000, watch the sidecar's VmHWM, and abort well before the limit."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-2 and were promoted by trusted parent code; you may read them and the harness sources in the named agents' scratch directories, but you must not write there.

```json
[
  {
    "coverage_id": "image-generator%2Fapp.py%23POST%20%2Fpreview%3B%20POST%20%2Fpreview-summary::caller%20canvas_width%2Fcanvas_height%20to%20Pillow%20allocation%20in%20the%20sidecar::image-generator%2Bservices%2Fimage-generator.js::RESOURCE-EXHAUSTION-AND-AVAILABILITY.md%23Decompression%20and%20representation%20amplification",
    "surface": "image-generator/app.py POST /preview (app.py:104-144) and POST /preview-summary (app.py:314-354) canvas_width/canvas_height, reached directly on the sidecar port (app.py:386, host 0.0.0.0) and through the admin/Basic paths /api/social/summary-preview (routes/social.js:826-857 -> services/image-generator.js:293-315) and /image/preview",
    "boundary": "Caller-chosen integer canvas dimensions versus Pillow canvas allocation and LANCZOS resize (soccer_image_generator.py:269,309) in the shared sidecar process, which has no auth of its own",
    "attack_class": "Decompression and representation amplification",
    "checks": [
      {
        "agent_id": "s12-sidecar-canvas",
        "reviewed_paths": [
          "server.js",
          "routes/social.js",
          "services/image-generator.js",
          "middleware/ops-admin.js"
        ],
        "invariant": "Anonymous callers must not reach the sidecar's /preview-summary through Node, and Node should bound canvas_width/canvas_height before forwarding them",
        "method": "local",
        "result": "I ran the check in sandbox.sh with a stubbed spawn, so no Python process started, and a stubbed fetch. An anonymous POST /api/social/summary-preview with canvas_width=canvas_height=100000 got 401, because server.js:173-174 now runs requireOpsAdmin. That closes the anonymous Node path that run 1 reported. A dummy admin token (HS256 with a dummy secret, admin_users row stubbed) got 200. The body sent to http://127.0.0.1:5001/preview-summary still carried canvas_width=100000 and canvas_height=100000, so Node does not bound them anywhere (routes/social.js:833-858, then services/image-generator.js:315). /api/social/template-preview calls previewImage(), and its sidecar /preview body has no canvas keys. So the Node-side previewImage path (/api/social/template-preview, /image/preview) cannot set the canvas size.",
        "artifact": "agents/s12-sidecar-canvas/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "s12-sidecar-canvas",
        "reviewed_paths": [
          "image-generator/app.py",
          "image-generator/soccer_image_generator.py",
          "image-generator/matchday_summary.py"
        ],
        "invariant": "Before Pillow allocates, the sidecar should limit caller canvas dimensions to a maximum pixel count",
        "method": "source",
        "result": "No bound exists. app.py:142-144 (/preview) and app.py:353-354 (/preview-summary) pass int(canvas_width), int(canvas_height) to the renderer unchecked. matchday_summary.py:227-228 does the same for layout.canvas. The renderers then allocate full-size RGBA/RGB buffers: soccer_image_generator.py:309 (LANCZOS resize), :312/437/460 (gradient background), :315 (overlay) and :353 (final), and matchday_summary.py:366, 386 and 419. Image.new does not check MAX_IMAGE_PIXELS, and that limit is never set anyway. Negative values raise ValueError and give a 500. A non-numeric value at app.py:144/354 is outside the try block and also gives a 500. A MemoryError from a request that is impossible to satisfy is caught by the except Exception handler. The size that hurts is one that fits in virtual memory but exceeds the container's limit (for example 20000x20000 is about 1.6 GB per RGBA buffer, with several buffers alive at once). Flask's app.run defaults to threaded=True, so concurrent requests multiply that. The 60 s abort in Node (services/image-generator.js:175) does not cancel the Python work.",
        "artifact": null
      },
      {
        "agent_id": "s12-sidecar-canvas",
        "reviewed_paths": [
          "image-generator/app.py",
          "services/image-generator.js",
          "Dockerfile",
          "render.yaml"
        ],
        "invariant": "Who can reach the unbounded canvas, and how the shared sidecar recovers",
        "method": "source",
        "result": "Three paths reach it. (1) Admins only, through the Node route /api/social/summary-preview (requireOpsAdmin). (2) Anyone who can connect to port 5001: app.py:386 binds 0.0.0.0 with no auth. That reachability is the peer-owned root cause image-generator/app.py:app.run:host-0.0.0.0-unauthenticated. The Dockerfile only EXPOSEs 3000 (Dockerfile:53), so whether a lower-trust network can reach 5001 is a deployment fact. (3) /preview on the sidecar takes canvas dimensions directly. For recovery, services/image-generator.js:76-87,110-128 restarts a crashed sidecar at most 5 times in 60 s and then stops for good. After that, every /image/*, social generate and preview route returns 503 until Node restarts. The sidecar also shares the container's memory cgroup with Node, so an OOM kill may take out the Node process instead.",
        "artifact": null
      },
      {
        "agent_id": "v3-20-image-generator-app-py-preview-unbounded",
        "reviewed_paths": [
          "Dockerfile",
          "image-generator/app.py",
          "image-generator/matchday_summary.py",
          "image-generator/soccer_image_generator.py",
          "routes/social.js",
          "server.js",
          "services/image-generator.js"
        ],
        "invariant": "Phase 3 independent verification of image-generator/app.py:preview:unbounded-canvas-size",
        "method": "source",
        "result": "needs_validation: Memory and CPU growth of render_preview / create_match_image at increasing canvas sizes was not observed. The approved sandbox runner executes only Node and lacks Flask and pytz, and running the Python target code outside the runner is prohibited.; Through Node the path is admin-only (observed). A lower-trust principal reaches the bug only by connecting directly to TCP 5001. That depends on deployment facts outside the repository: the Coolify/Docker network mode, published ports, and which other containers, tenants or hosts share a network with the onde-server container.; The shared impact depends on the onde-server container's memory limit (the Dockerfile sets none), on which process the kernel OOM killer picks (the Python child or Node), and on Coolify's container restart policy.",
        "artifact": null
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

### RESOURCE-EXHAUSTION-AND-AVAILABILITY.md

## Validation rules (apply before reporting ANY finding here)

1. Name untrusted input, requester work, service amplification or retained resource, shared blast radius, and recovery. Missing limits without concrete shared impact are hardening.
2. Confirm no source-visible upstream, parser, queue, tenant, or framework bound prevents the path. Unknown deployed controls require `needs_validation`.
3. For superlinear behavior, establish the accepted complexity and bounded local growth. For leaks, show repeatable retention after cleanup should occur. For fatal paths, identify process/supervisor isolation.
4. Prioritize by low requester work, unauthenticated reachability, cross-tenant scope, persistence, and poor recovery; do not validate with availability impact.
5. Return `confirmed` only with safe local proof and meaningful shared effect. Return `needs_validation` with the exact upstream limit, topology, quota, or recovery observation an owner must check.

# Your agent identity and execution boundary

- verifier_id: `v5-02-image-generator-app-py-preview-unbounded`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v5-02-image-generator-app-py-preview-unbounded/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v5-02-image-generator-app-py-preview-unbounded/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-2/tools/sandbox.sh v5-02-image-generator-app-py-preview-unbounded <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v5-02-image-generator-app-py-preview-unbounded/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Stub notes for run 2: the S3 stand-in also exports HeadBucketCommand; loopback is DOWN in the sandbox network namespace, so no socket tests (use in-process dispatch). Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If a replacement record cites a local result you produced, name it as agents/v5-02-image-generator-app-py-preview-unbounded/artifacts/out/check-N.txt (the parent promotes it after you return).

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

Final answer: exactly one JSON object with no surrounding prose and no markdown fence — either {"decision":"verified","fingerprint":"image-generator/app.py:preview:unbounded-canvas-size"} when every required check passes, or {"decision":"replace","reason":"...","record":{...}} with a complete corrected record. In the reason, state whether the change is material (verdict promotion, root cause, trace, execution input or observed result, demonstrated impact, or severity) or only non-material wording/line corrections. A replacement trace must be a single chain: first entry kind entrypoint, last kind sink, every other entry propagation.
