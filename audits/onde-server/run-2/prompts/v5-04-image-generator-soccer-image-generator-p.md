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
  "fingerprint": "image-generator/soccer_image_generator.py:_open_template:unbounded-background-download-and-decode",
  "title": "The Pillow sidecar downloads and decodes a caller's background_url with no byte cap, no total deadline and no pixel limit tighter than Pillow's default, and only direct sidecar exposure gives lower-trust reach",
  "description": "The Flask sidecar's POST /preview (image-generator/app.py:104) takes background_url from the JSON body (line 148) and passes it as template_path to create_match_image (line 187). That calls _open_template (soccer_image_generator.py:289). POST /preview-summary (app.py:364) reaches the same function through matchday_summary.py:408. For an http(s) value, _open_template calls requests.get(tpl, timeout=15) (line 223) without stream=True and without a Content-Length or byte check, and buffers response.content in full. The 15 s timeout covers the connect and each read, so it is not a total deadline. The function then runs Image.open(BytesIO(data)).convert('RGBA') (line 231). Nothing under image-generator/ sets Image.MAX_IMAGE_PIXELS. With Pillow's default, an image of about 89.5 MP gives only a DecompressionBombWarning, and Pillow raises an error only above about 179 MP. A small, highly compressible image just under that limit therefore needs up to about 700 MB for the RGBA buffer, not the roughly 358 MB the hunter stated. _BoundedCache.put (line 60) skips values over 48 MiB but still returns them for decode. It caches small encoded bodies, so repeating a URL decodes it again without downloading it. Node's 60 s abort (services/image-generator.js:175) only cancels Node's own wait. The sidecar is a child of the Node server and shares the instance with it; it also renders the reel and scheduled cards through generateImage. Reach at aeab46f: /api/social/template-preview and /summary-preview are now behind requireOpsAdmin (server.js:173-174), and /image/preview is behind requireBasicAuth (server.js:177). requireBasicAuth sends Bearer tokens to requireOpsAdmin. It accepts Basic only when HTTP_USER and HTTP_PASS are both set, and those are the admin's own shared credentials, not a lower-trust principal. A local check confirmed this: anonymous requests and wrong Basic credentials get 401. With the env pair set, the correct Basic credentials pass the gate and reach postToFlask (503 not ready, because the sidecar is not spawned in the harness). Without the env pair, every request gets 401. Every Node-side path is therefore admin-equivalent, and an admin who triggers this only harms their own service. Lower-trust reach remains only if the sidecar's unauthenticated 0.0.0.0:5001 listener (app.py:386) can be reached directly. The Dockerfile exposes only port 3000; the actual network placement on Coolify or Render is not visible in the repository.",
  "claimed_root_cause": "_open_template (image-generator/soccer_image_generator.py:210-238) fetches a caller-chosen remote background with no streamed byte cap and no total deadline (line 223), buffers the whole body, and decodes it to RGBA (line 231) under only Pillow's default decompression-bomb threshold. It runs in an unauthenticated sidecar that binds 0.0.0.0 and shares the instance with the Node server.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "image-generator/app.py",
      "line": 104,
      "scope": "@app.route('/preview') preview",
      "description": "Unauthenticated Flask route (no before_request or token check anywhere in app.py) that accepts a JSON body directly if port 5001 is reachable; Node's admin-gated /image/preview (routes/images.js:59) and /api/social/template-preview forward here too"
    },
    {
      "kind": "propagation",
      "file": "image-generator/app.py",
      "line": 148,
      "scope": "preview",
      "description": "background = body.get('background_url') is taken unchanged from the caller"
    },
    {
      "kind": "propagation",
      "file": "image-generator/app.py",
      "line": 187,
      "scope": "preview",
      "description": "generator.create_match_image(..., template_path=background, ...)"
    },
    {
      "kind": "propagation",
      "file": "image-generator/soccer_image_generator.py",
      "line": 289,
      "scope": "EnhancedSoccerImageGenerator.create_match_image",
      "description": "img = self._open_template(tpl) with the caller's template_path"
    },
    {
      "kind": "propagation",
      "file": "image-generator/soccer_image_generator.py",
      "line": 223,
      "scope": "_open_template",
      "description": "requests.get(tpl, timeout=15) without stream=True or a size check; response.content is buffered in full (lines 225-226)"
    },
    {
      "kind": "sink",
      "file": "image-generator/soccer_image_generator.py",
      "line": 231,
      "scope": "_open_template",
      "description": "Image.open(BytesIO(data)).convert('RGBA') fully decodes the image under Pillow's default MAX_IMAGE_PIXELS (warning only up to about 179 MP)"
    }
  ],
  "evidence": [
    {
      "file": "image-generator/soccer_image_generator.py",
      "line": 60,
      "description": "_BoundedCache.put returns values over max_bytes (48 MiB default) uncached, but still returns them for decode; it bounds only retained encoded bytes, never one request's download or pixel buffer"
    },
    {
      "file": "services/image-generator.js",
      "line": 175,
      "description": "The 60 s AbortController timer cancels only Node's fetch; the Flask render keeps running"
    },
    {
      "file": "image-generator/app.py",
      "line": 386,
      "description": "app.run(host='0.0.0.0', port=port, debug=False): an unauthenticated listener on all interfaces (Werkzeug threaded by default, although INTEGRATION.md:476 calls it single-threaded)"
    },
    {
      "file": "server.js",
      "line": 177,
      "description": "app.use('/image', requireBasicAuth, imagesRouter): the Node route requires an admin Bearer token or the HTTP_USER/HTTP_PASS admin Basic pair (middleware/auth.js:113-143); /api/social is requireOpsAdmin-gated at server.js:173-174. Local check agents/v3-03-image-generator-soccer-image-generator-p/artifacts/out/check-1.txt (env pair set): anonymous 401, wrong Basic 401, correct Basic passes to postToFlask (503 not ready). check-2.txt (env pair unset): all 401"
    },
    {
      "file": "Dockerfile",
      "line": 53,
      "description": "Only port 3000 is exposed; whether 5001 is reachable from outside the container depends on the deployment network, which is not in the repository"
    },
    {
      "file": "services/image-generator.js",
      "line": 79,
      "description": "The restart cap (5 restarts in 60 s) leaves imageGeneratorReady false after repeated sidecar deaths, so every preview and card render returns 503 until Node restarts"
    },
    {
      "file": "image-generator/requirements.txt",
      "line": 9,
      "description": "Pillow>=11.0.0 sets only a version floor, so the deployed decompression-bomb defaults are not pinned"
    }
  ],
  "blockers": [
    "Lower-trust reach depends on whether the sidecar's unauthenticated 0.0.0.0:5001 listener is reachable from outside the onde-server container on Coolify or Render. The repository exposes only port 3000, and the network placement is not observable. All Node-side entry points need an admin Bearer token or the admin's own HTTP_USER/HTTP_PASS Basic pair, so they are not a lower-trust boundary.",
    "The Python sidecar cannot run in the parent-approved sandbox runner (Flask and pytz are missing, and the host's Pillow and requests are not exposed), so peak memory for a bounded fixture is not observed.",
    "Shared impact depends on deployment facts outside the repository: the container memory limit, whether node and the python3 child share one cgroup, which process the OOM killer selects, the installed Pillow version, and the supervisor's restart behaviour."
  ],
  "validation_plan": {
    "local": "In an isolated sandbox with no network, a read-only target, Pillow and requests installed and RLIMIT_AS of about 1.5 GiB, import image-generator/soccer_image_generator.py with a minimal config stub. Replace requests.get with a stub whose .content is a single-colour PNG of about 13000x13000 pixels (under 1 MB) and whose raise_for_status() does nothing. Call EnhancedSoccerImageGenerator(config)._open_template('https://fixture.invalid/bg.png'). Record peak RSS with resource.getrusage, confirm that only DecompressionBombWarning is emitted and that a 13000x13000 RGBA image is returned, and confirm that a second call with the same URL decodes again without calling the stub. Separately, stub an in-process response that yields one byte every 10 s and confirm that the total elapsed time exceeds 15 s. Stop each run at a fixed wall-clock limit. Add regression tests for a streamed byte cap (stream=True with iter_content and a Content-Length check), a total deadline, and an explicit dimension or MAX_IMAGE_PIXELS check before convert('RGBA').",
    "deployment": "Owner checks, non-destructive and without sending the payload. (1) From outside the host, check whether TCP 5001 on the onde-server instance or its Coolify or Render network answers GET /health, and from a sibling container on the same Docker network, check the same. (2) Read the container memory limit and confirm from /proc/<pid>/cgroup whether node and the python3 app.py child share one cgroup. (3) Run `python3 -c \"import PIL; from PIL import Image; print(PIL.__version__, Image.MAX_IMAGE_PIXELS)\"` in the running container. (4) Report whether HTTP_USER and HTTP_PASS are set. If 5001 is not reachable from outside, this is admin-only hardening; the fix is to bind the sidecar to 127.0.0.1 and add the byte, deadline and pixel caps."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-2 and were promoted by trusted parent code; you may read them and the harness sources in the named agents' scratch directories, but you must not write there.

```json
[
  {
    "coverage_id": "services%2Freel.js%23resolveSlideImages%3B%20image-generator%2Fsoccer_image_generator.py%23_open_template::caller-chosen%20remote%20resource%20size%20to%20Node%20and%20sidecar%20memory::services%2Freel.js%2Bimage-generator::RESOURCE-EXHAUSTION-AND-AVAILABILITY.md%23Unbounded%20buffering%20and%20cardinality",
    "surface": "/api/social/generate-reel-multi slide_urls downloads in Node; template-preview and summary-preview background_url downloads in the Pillow sidecar",
    "boundary": "anonymous caller-chosen remote resource size versus Node process memory and tmp disk, and sidecar memory on the shared instance",
    "attack_class": "Unbounded buffering and cardinality",
    "checks": [
      {
        "agent_id": "s02-social-files",
        "reviewed_paths": [
          "services/reel.js",
          "routes/social.js",
          "server.js"
        ],
        "invariant": "Node slide downloads are bounded per item and in aggregate, and lower-trust callers cannot trigger them",
        "method": "local",
        "result": "Same run as the first unit's check. The per-slide cap is 15 MiB (declared and streamed bodies both rejected), with a 20 s AbortSignal timeout and no redirects. Slide count is capped at MAX_REEL_SLIDES=10 (social.js:1114; reel.js:710), so the worst case is about 150 MiB on tmp disk and 200 s holding the reel lock. Only a signed-in admin can trigger it; anonymous callers get 401 and non-admin users 403. This closes the run-1 Node-side record.",
        "artifact": "agents/s02-social-files/artifacts/out/check-2.txt"
      },
      {
        "agent_id": "s02-social-files",
        "reviewed_paths": [
          "image-generator/soccer_image_generator.py",
          "image-generator/app.py",
          "services/image-generator.js",
          "routes/images.js"
        ],
        "invariant": "Sidecar background download and decode are bounded in bytes, pixels and total time",
        "method": "source",
        "result": "Unchanged. requests.get(tpl, timeout=15) reads response.content fully, with no byte cap (the timeout covers each read, not the whole download). Image.open(...).convert('RGBA') relies only on Pillow's default MAX_IMAGE_PIXELS. _BoundedCache skips objects larger than 48 MiB but still returns them for decode. The Node proxy times out at GENERATE_TIMEOUT_MS but does not cancel the Flask work.",
        "artifact": null
      },
      {
        "agent_id": "v3-03-image-generator-soccer-image-generator-p",
        "reviewed_paths": [
          "Dockerfile",
          "image-generator/app.py",
          "image-generator/requirements.txt",
          "image-generator/soccer_image_generator.py",
          "server.js",
          "services/image-generator.js"
        ],
        "invariant": "Phase 3 independent verification of image-generator/soccer_image_generator.py:_open_template:unbounded-background-download-and-decode",
        "method": "source",
        "result": "needs_validation: Lower-trust reach depends on whether the sidecar's unauthenticated 0.0.0.0:5001 listener is reachable from outside the onde-server container on Coolify or Render. The repository exposes only port 3000, and the network placement is not observable. All Node-side entry points need an admin Bearer token or the admin's own HTTP_USER/HTTP_PASS Basic pair, so they are not a lower-trust boundary.; The Python sidecar cannot run in the parent-approved sandbox runner (Flask and pytz are missing, and the host's Pillow and requests are not exposed), so peak memory for a bounded fixture is not observed.; Shared impact depends on deployment facts outside the repository: the container memory limit, whether node and the python3 child share one cgroup, which process the OOM killer selects, the installed Pillow version, and the supervisor's restart behaviour.",
        "artifact": null
      },
      {
        "agent_id": "v3-03-image-generator-soccer-image-generator-p",
        "reviewed_paths": [
          "Dockerfile",
          "image-generator/app.py",
          "image-generator/requirements.txt",
          "image-generator/soccer_image_generator.py",
          "server.js",
          "services/image-generator.js"
        ],
        "invariant": "Phase 3 independent local reproduction for image-generator/soccer_image_generator.py:_open_template:unbounded-background-download-and-decode",
        "method": "local",
        "result": "needs_validation: Lower-trust reach depends on whether the sidecar's unauthenticated 0.0.0.0:5001 listener is reachable from outside the onde-server container on Coolify or Render. The repository exposes only port 3000, and the network placement is not observable. All Node-side entry points need an admin Bearer token or the admin's own HTTP_USER/HTTP_PASS Basic pair, so they are not a lower-trust boundary.; The Python sidecar cannot run in the parent-approved sandbox runner (Flask and pytz are missing, and the host's Pillow and requests are not exposed), so peak memory for a bounded fixture is not observed.; Shared impact depends on deployment facts outside the repository: the container memory limit, whether node and the python3 child share one cgroup, which process the OOM killer selects, the installed Pillow version, and the supervisor's restart behaviour.",
        "artifact": "agents/v3-03-image-generator-soccer-image-generator-p/artifacts/out/check-1.txt"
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

### RESOURCE-EXHAUSTION-AND-AVAILABILITY.md

## Validation rules (apply before reporting ANY finding here)

1. Name untrusted input, requester work, service amplification or retained resource, shared blast radius, and recovery. Missing limits without concrete shared impact are hardening.
2. Confirm no source-visible upstream, parser, queue, tenant, or framework bound prevents the path. Unknown deployed controls require `needs_validation`.
3. For superlinear behavior, establish the accepted complexity and bounded local growth. For leaks, show repeatable retention after cleanup should occur. For fatal paths, identify process/supervisor isolation.
4. Prioritize by low requester work, unauthenticated reachability, cross-tenant scope, persistence, and poor recovery; do not validate with availability impact.
5. Return `confirmed` only with safe local proof and meaningful shared effect. Return `needs_validation` with the exact upstream limit, topology, quota, or recovery observation an owner must check.

# Your agent identity and execution boundary

- verifier_id: `v5-04-image-generator-soccer-image-generator-p`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v5-04-image-generator-soccer-image-generator-p/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v5-04-image-generator-soccer-image-generator-p/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-2/tools/sandbox.sh v5-04-image-generator-soccer-image-generator-p <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v5-04-image-generator-soccer-image-generator-p/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Stub notes for run 2: the S3 stand-in also exports HeadBucketCommand; loopback is DOWN in the sandbox network namespace, so no socket tests (use in-process dispatch). Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If a replacement record cites a local result you produced, name it as agents/v5-04-image-generator-soccer-image-generator-p/artifacts/out/check-N.txt (the parent promotes it after you return).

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
