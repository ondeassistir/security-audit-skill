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
  "fingerprint": "image-generator/soccer_image_generator.py:_open_template:caller-background-path-or-url",
  "title": "Sidecar background_url still fetches any URL or opens any local path; a non-admin can only reach it through the legacy Basic pair on /image/preview when HTTP_USER/HTTP_PASS are set",
  "description": "The run-1 anonymous route is closed. /api/social now sits behind requireOpsAdmin, except GET template-backgrounds (server.js:173-174). In the sandbox, anonymous POST /api/social/template-preview and /summary-preview return 401, and so does a Basic header sent to /api/social, even the correct one. The sidecar itself has not changed. In app.py:148, /preview takes body.background_url as the template, and create_match_image passes it to _open_template (soccer_image_generator.py:211-238). _open_template sends a requests.get to any http(s) string, with no host allowlist and redirects followed by default (line 223). Any other string that os.path.exists accepts goes to Image.open (lines 236-237), with no confinement to image-generator/templates/. The decoded image is resized and composited into the JPEG returned to the caller. Exceptions from the local-path branch are not caught, and app.py:201-203 returns str(e), which postToFlask relays as a 502. POST /image/preview (routes/images.js:59) still forwards background_url through previewImage (services/image-generator.js:351-355). Its gate is requireBasicAuth (server.js:177). That gate sends Bearer tokens to requireOpsAdmin, but it still accepts HTTP Basic whenever HTTP_USER and HTTP_PASS are both set (middleware/auth.js:120,135-142). The comment at auth.js:106-111 says that pair used to ship in the admin's public JavaScript bundle. Local check agents/v3-02-image-generator-soccer-image-generator-p/artifacts/out/check-1.txt was run with dummy HTTP_USER/HTTP_PASS set. There, the correct Basic pair passed the gate on /image/preview and reached postToFlask, which returned 503 'image generator is not ready' because no sidecar runs in the sandbox. A wrong pair, no credentials, and the same pair after the env vars were unset each got 401. /preview-summary (app.py:364 → matchday_summary.py:408) reaches the same opener, but only through /api/social/summary-preview, which is admin-only now. Use by a genuine admin is not counted as a finding. The lower-trust path exists only if the legacy, previously public Basic pair is still configured on a running deployment, or if the sidecar port can be reached directly.",
  "claimed_root_cause": "The sidecar does not validate background_url. _open_template treats any http(s) string as a URL to fetch (no scheme, host or redirect restriction) and any other string as a filesystem path to open, without confining it to image-generator/templates/. Neither services/image-generator.js nor routes/images.js validates the value, so the only protection is the Node gate in front. One of those gates, requireBasicAuth on /image, still accepts a Basic credential pair that was previously shipped in public JS, whenever HTTP_USER and HTTP_PASS are both set.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "server.js",
      "line": 177,
      "scope": "app.use('/image', requireBasicAuth, imagesRouter)",
      "description": "/image is gated by requireBasicAuth. It sends Bearer tokens to requireOpsAdmin, but it accepts HTTP Basic whenever HTTP_USER and HTTP_PASS are both set (middleware/auth.js:120, 135-142). The comment at auth.js:108-111 says this pair used to ship in the admin's public JS bundle."
    },
    {
      "kind": "propagation",
      "file": "routes/images.js",
      "line": 59,
      "scope": "router.post('/preview')",
      "description": "Destructures background_url from req.body (line 61). Only positions/match_data shape and format are checked. Passes background_url to previewImage (line 73)."
    },
    {
      "kind": "propagation",
      "file": "services/image-generator.js",
      "line": 355,
      "scope": "previewImage",
      "description": "postToFlask('/preview', {..., background_url: background_url ?? null}) forwards the value unchanged to the sidecar on 127.0.0.1:5001."
    },
    {
      "kind": "propagation",
      "file": "image-generator/app.py",
      "line": 148,
      "scope": "preview",
      "description": "background = body.get('background_url'). Fallbacks apply only when the value is empty. It is passed as template_path to generator.create_match_image (line 187)."
    },
    {
      "kind": "sink",
      "file": "image-generator/soccer_image_generator.py",
      "line": 223,
      "scope": "EnhancedSoccerImageGenerator._open_template",
      "description": "For any http(s) string: requests.get(tpl, timeout=15), with no host allowlist and redirects followed. Any other existing path goes to Image.open(tpl) at line 237 after os.path.exists at line 236, with no directory confinement. The resulting image is composited into the returned JPEG (create_match_image, line 289 onward)."
    }
  ],
  "evidence": [
    {
      "file": "server.js",
      "line": 173,
      "description": "/api/social now requires requireOpsAdmin, except GET template-backgrounds. Locally, anonymous and Basic requests to /api/social/template-preview and /summary-preview both get 401 (artifacts/out/check-1.txt), so the run-1 anonymous path is closed."
    },
    {
      "file": "middleware/auth.js",
      "line": 139,
      "description": "hasValidBasicAuth returns false unless HTTP_USER and HTTP_PASS are both set. Reachability by a non-admin therefore depends on this environment condition. With the variables unset, the same Basic header gets 401 (check-1)."
    },
    {
      "file": "middleware/auth.js",
      "line": 108,
      "description": "The transition comment says the Basic pair 'used to ship inside the admin's public JavaScript bundle' and should be unset or rotated."
    },
    {
      "file": "image-generator/soccer_image_generator.py",
      "line": 236,
      "description": "os.path.exists(tpl) followed by Image.open(tpl).convert('RGBA'), with no confinement to templates/. The exception is not caught here."
    },
    {
      "file": "image-generator/app.py",
      "line": 203,
      "description": "/preview returns jsonify({'error': str(e)}), 500 for any exception, so Pillow's 'cannot identify image file <path>' text can come back. postToFlask (services/image-generator.js:188-193) relays it as a 502, which /image/preview returns."
    },
    {
      "file": "image-generator/app.py",
      "line": 364,
      "description": "/preview-summary passes background_url to render_preview, which reaches the same _open_template (matchday_summary.py:408). That route is reached only through /api/social/summary-preview, which is now admin-gated."
    },
    {
      "file": "image-generator/app.py",
      "line": 386,
      "description": "The sidecar binds 0.0.0.0. The Dockerfile EXPOSEs only 3000 (Dockerfile:53), so whether the sidecar can be reached directly depends on the deployment."
    }
  ],
  "blockers": [
    "Deciding fact: whether HTTP_USER and HTTP_PASS are still both set on any running deployment (Coolify, and Render running c9de73e), and if so, whether they still equal the pair that shipped in the admin's public JS. The owner reports they were removed, but this is not observed. If they are unset or rotated, only admins reach the sink and the finding drops to hardening.",
    "The Python sidecar cannot run in the parent-approved sandbox (Flask/pytz are not available through tools/sandbox.sh). The sidecar-side effects are therefore unobserved: a local image composited into the JPEG, the existence oracle through the 'cannot identify image file' error, and requests.get issued for a caller URL. Locally, the Node path was observed only up to postToFlask, which returned 503 'image generator is not ready' (agents/v3-02-image-generator-soccer-image-generator-p/artifacts/out/check-1.txt).",
    "Whether port 5001 on the sidecar can be reached from outside the container is a deployment fact owned by a peer unit (image-generator Flask app reachability)."
  ],
  "validation_plan": {
    "local": "In an isolated, network-less fixture with Flask, pytz, Pillow and requests, an empty environment and dummy data, run app.test_client(). POST /preview with positions={'home_name':{'x':250,'y':530}} and match_data={'league_id':71,'kickoff':'2026-12-05T19:00:00Z','home_team':'Home','away_team':'Away'}. Send each of these as background_url: (a) a dummy solid-colour PNG outside templates/, which should return 200 with that colour as the background; (b) a dummy text file, which should return 500 with 'cannot identify image file'; (c) a missing path, which should return 200 with the gradient fallback; (d) a loopback stub URL serving a PNG, which should produce a recorded GET and the stub image in the output. Then put the sandboxed Node server.js in front with dummy HTTP_USER/HTTP_PASS and confirm a Basic POST /image/preview returns the composited image or the relayed 502 text. Add a regression test that rejects anything except https on the operator's template CDN host or a basename resolved under image-generator/templates/.",
    "deployment": "Without sending any request to the deployment, the owner checks every running instance (Coolify and Render) to see whether HTTP_USER and HTTP_PASS are unset, or rotated away from the value that shipped in past admin bundles. The owner also checks whether port 5001 is published or reachable from outside the container network. If the Basic pair is still active, the owner rotates or unsets it before testing anything."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-2 and were promoted by trusted parent code; you may read them and the harness sources in the named agents' scratch directories, but you must not write there.

```json
[
  {
    "coverage_id": "routes%2Fsocial.js%23router::services%2Freel.js%23fetch%20slide_urls%3B%20image-generator%2Fsoccer_image_generator.py%23background_url%3B%20services%2Freel-compose.js%23R2%20key::routes%2Fsocial.js::ATTACK-CLASSES.md%23Resource%20and%20file%20handling",
    "surface": "/api/social reel, preview, summary, short-video inputs",
    "boundary": "server-side fetch, local path open and R2 object keys",
    "attack_class": "Resource and file handling",
    "checks": [
      {
        "agent_id": "s02-social-files",
        "reviewed_paths": [
          "server.js",
          "routes/social.js",
          "routes/images.js",
          "middleware/auth.js",
          "middleware/ops-admin.js",
          "services/reel.js",
          "services/reel-compose.js"
        ],
        "invariant": "Lower-trust callers cannot reach the slide_urls fetch or the sidecar background_url, and slide URLs are limited to the operator's R2 social-media/ prefix with a size cap, deadline and no redirects",
        "method": "local",
        "result": "In-process dispatch through the real server.js middleware: anonymous POST /api/social/template-preview, /summary-preview and /generate-reel-multi return 401 and a non-admin user token returns 403, with no fetch in either case. Basic credentials are refused on /api/social (401), but with HTTP_USER/HTTP_PASS set, Basic gets through requireBasicAuth on POST /image/preview and reaches previewImage with background_url. It stopped at 503 only because the sidecar is disabled in the sandbox. allowedSlideUrl rejects an off-origin host, http:, file:, userinfo@, a suffix-host trick, ../, %2e%2e and backslash. It accepts only same-origin paths under /social-media/; %252e%252e stays literal inside that prefix. resolveSlideImages passes redirect:'error' and an abort signal, and rejects a declared 16 MiB body and a streamed 16x1 MiB body at 15 MiB. Run-1 confirmed records services/reel.js:resolveSlideImages:unrestricted-slide-url-fetch and :unbounded-slide-download-holds-reel-lock are closed.",
        "artifact": "agents/s02-social-files/artifacts/out/check-2.txt"
      },
      {
        "agent_id": "s02-social-files",
        "reviewed_paths": [
          "routes/social.js",
          "services/reel.js",
          "services/reel-compose.js",
          "services/short-video.js"
        ],
        "invariant": "R2 object keys and tmp paths built from caller input stay inside their prefix",
        "method": "source",
        "result": "generateMultiReel keys go through sanitiseReelKey ([A-Za-z0-9._-], max 80 chars, reel-compose.js:593-597). /generate-summary uses groupingSlug before uploadToR2. /generate-reel passes the raw api_football_id into social-media/reels/${id}.mp4 (reel-compose.js:563) and into mkdtemp, but only after a matches row matches it with .eq (social.js:691-695), so only values that cast to an existing integer id reach it. This is admin-only and cannot escape the prefix. The short-video video_url pull is excluded per assignment (refresh-token gated).",
        "artifact": null
      },
      {
        "agent_id": "s02-social-files",
        "reviewed_paths": [
          "image-generator/app.py",
          "image-generator/soccer_image_generator.py",
          "image-generator/matchday_summary.py",
          "services/image-generator.js"
        ],
        "invariant": "Sidecar background_url is limited to the operator's template store or bundled templates",
        "method": "source",
        "result": "Unchanged since e794c3a. app.py:148 (/preview) and app.py:364 (/preview-summary) pass caller background_url to _open_template (soccer_image_generator.py:210-238; matchday_summary.py:408), which fetches any http(s) URL (line 223) or opens any existing local path (lines 236-237) and composites it into the returned JPEG. Only the Node gates restrict reachability.",
        "artifact": null
      },
      {
        "agent_id": "v3-02-image-generator-soccer-image-generator-p",
        "reviewed_paths": [
          "image-generator/app.py",
          "image-generator/soccer_image_generator.py",
          "middleware/auth.js",
          "routes/images.js",
          "server.js",
          "services/image-generator.js"
        ],
        "invariant": "Phase 3 independent verification of image-generator/soccer_image_generator.py:_open_template:caller-background-path-or-url",
        "method": "source",
        "result": "needs_validation: Deciding fact: whether HTTP_USER and HTTP_PASS are still both set on any running deployment (Coolify, and Render running c9de73e), and if so, whether they still equal the pair that shipped in the admin's public JS. The owner reports they were removed, but this is not observed. If they are unset or rotated, only admins reach the sink and the finding drops to hardening.; The Python sidecar cannot run in the parent-approved sandbox (Flask/pytz are not available through tools/sandbox.sh). The sidecar-side effects are therefore unobserved: a local image composited into the JPEG, the existence oracle through the 'cannot identify image file' error, and requests.get issued for a caller URL. Locally, the Node path was observed only up to postToFlask, which returned 503 'image generator is not ready' (agents/v3-02-image-generator-soccer-image-generator-p/artifacts/out/check-1.txt).; Whether port 5001 on the sidecar can be reached from outside the container is a deployment fact owned by a peer unit (image-generator Flask app reachability).",
        "artifact": null
      },
      {
        "agent_id": "v3-02-image-generator-soccer-image-generator-p",
        "reviewed_paths": [
          "image-generator/app.py",
          "image-generator/soccer_image_generator.py",
          "middleware/auth.js",
          "routes/images.js",
          "server.js",
          "services/image-generator.js"
        ],
        "invariant": "Phase 3 independent local reproduction for image-generator/soccer_image_generator.py:_open_template:caller-background-path-or-url",
        "method": "local",
        "result": "needs_validation: Deciding fact: whether HTTP_USER and HTTP_PASS are still both set on any running deployment (Coolify, and Render running c9de73e), and if so, whether they still equal the pair that shipped in the admin's public JS. The owner reports they were removed, but this is not observed. If they are unset or rotated, only admins reach the sink and the finding drops to hardening.; The Python sidecar cannot run in the parent-approved sandbox (Flask/pytz are not available through tools/sandbox.sh). The sidecar-side effects are therefore unobserved: a local image composited into the JPEG, the existence oracle through the 'cannot identify image file' error, and requests.get issued for a caller URL. Locally, the Node path was observed only up to postToFlask, which returned 503 'image generator is not ready' (agents/v3-02-image-generator-soccer-image-generator-p/artifacts/out/check-1.txt).; Whether port 5001 on the sidecar can be reached from outside the container is a deployment fact owned by a peer unit (image-generator Flask app reachability).",
        "artifact": "agents/v3-02-image-generator-soccer-image-generator-p/artifacts/out/check-1.txt"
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

- verifier_id: `v5-03-image-generator-soccer-image-generator-p`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v5-03-image-generator-soccer-image-generator-p/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v5-03-image-generator-soccer-image-generator-p/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-2/tools/sandbox.sh v5-03-image-generator-soccer-image-generator-p <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v5-03-image-generator-soccer-image-generator-p/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Stub notes for run 2: the S3 stand-in also exports HeadBucketCommand; loopback is DOWN in the sandbox network namespace, so no socket tests (use in-process dispatch). Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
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

Final answer: exactly one JSON object with no surrounding prose and no markdown fence — either {"decision":"verified","fingerprint":"image-generator/soccer_image_generator.py:_open_template:caller-background-path-or-url"} when every required check passes, or {"decision":"replace","reason":"...","record":{...}} with a complete corrected record. In the reason, state whether the change is material (verdict promotion, root cause, trace, execution input or observed result, demonstrated impact, or severity) or only non-material wording/line corrections. A replacement trace must be a single chain: first entry kind entrypoint, last kind sink, every other entry propagation.
