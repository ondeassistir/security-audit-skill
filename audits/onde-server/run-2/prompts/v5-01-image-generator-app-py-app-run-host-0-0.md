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
  "fingerprint": "image-generator/app.py:app.run:host-0.0.0.0-unauthenticated",
  "title": "Python image-generator sidecar listens on 0.0.0.0:5001 with no authentication, so any workload that can reach the container on port 5001 bypasses the Express admin gates and can use the background_url URL fetch and local-file loader",
  "description": "services/image-generator.js says the Flask sidecar runs on a private loopback port and only talks to it over http://127.0.0.1:5001. Express gates the callers: /image behind requireBasicAuth, and /api/social behind requireOpsAdmin. The Flask app itself calls app.run(host='0.0.0.0'), so it listens on every container interface, and none of its routes check a credential. POST /preview reads background_url from the JSON body and passes it as template_path to create_match_image. POST /preview-summary passes it to render_preview. In both cases _open_template either fetches any http(s) URL with requests.get (timeout 15s, no host allowlist, and the response is cached for the life of the process) or opens any existing local path with Image.open. The decoded image is then rendered into the base64 JPEG the route returns. A peer that can open a TCP connection to the onde-server container on port 5001 therefore gets three things without any credential. It can make server-side requests from the onde-server network position and see the result when the target returns a decodable image. It can read image-format files from the container filesystem as rendered pixels. It can also run caller-sized Pillow work in a process that inherits the full Express environment, including SUPABASE_SERVICE_KEY. Possible peers include a container on a shared Coolify Docker network or a Render private-network service. Source alone cannot show whether any lower-trust workload can reach that port in either deployment. The Dockerfile only EXPOSEs 3000, and the Coolify docs tell operators not to expose 5001.",
  "claimed_root_cause": "image-generator/app.py:386 runs app.run(host='0.0.0.0', ...). This widens a listener whose only intended client is Express over 127.0.0.1 (services/image-generator.js:22) to every container interface, and the Flask routes /preview and /preview-summary have no authentication of their own. All protection therefore rests on deployment network placement, which the code does not control.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "image-generator/app.py",
      "line": 386,
      "scope": "__main__",
      "description": "Flask listens on host 0.0.0.0 at IMAGE_GENERATOR_PORT (5001), on every container interface. The process is started by spawnFlask() as 'python3 app.py', so this __main__ block runs."
    },
    {
      "kind": "propagation",
      "file": "image-generator/app.py",
      "line": 104,
      "scope": "preview",
      "description": "POST /preview is registered with no auth decorator or credential check. It reads positions, match_data and background_url from the JSON body (line 128)."
    },
    {
      "kind": "propagation",
      "file": "image-generator/app.py",
      "line": 148,
      "scope": "preview",
      "description": "background = body.get('background_url'), with no scheme, host or path validation."
    },
    {
      "kind": "propagation",
      "file": "image-generator/app.py",
      "line": 190,
      "scope": "preview",
      "description": "The caller-controlled background is passed as template_path to generator.create_match_image, which calls _open_template(tpl) (soccer_image_generator.py:289)."
    },
    {
      "kind": "sink",
      "file": "image-generator/soccer_image_generator.py",
      "line": 223,
      "scope": "_open_template",
      "description": "requests.get(tpl, timeout=15) fetches any http/https URL. Otherwise line 237 opens any existing local path with Image.open. The image is drawn into the JPEG that the route returns as base64."
    }
  ],
  "evidence": [
    {
      "file": "image-generator/app.py",
      "line": 386,
      "description": "app.run(host='0.0.0.0', port=port, debug=False)"
    },
    {
      "file": "services/image-generator.js",
      "line": 22,
      "description": "INTERNAL_URL = http://127.0.0.1:<port>. The module header (line 4) says the sidecar runs 'on a private loopback port', so loopback is the only intended client path."
    },
    {
      "file": "server.js",
      "line": 177,
      "description": "Express gates the sidecar-backed /image routes with requireBasicAuth, and line 173-174 gates /api/social with requireOpsAdmin. A direct TCP connection to :5001 skips both."
    },
    {
      "file": "image-generator/app.py",
      "line": 364,
      "description": "POST /preview-summary also passes the caller's background_url to summary_generator.render_preview, which calls _open_template (matchday_summary.py:408) with no auth."
    },
    {
      "file": "services/image-generator.js",
      "line": 93,
      "description": "childEnv = { ...process.env, ... }: the sidecar inherits the full Express environment, including SUPABASE_SERVICE_KEY and the other server secrets."
    },
    {
      "file": "Dockerfile",
      "line": 53,
      "description": "Only EXPOSE 3000 is declared. 5001 is not published by the image, but EXPOSE does not restrict container-to-container traffic on a shared Docker network."
    },
    {
      "file": "docs/coolify-deploy.md",
      "line": 137,
      "description": "The docs say IMAGE_GENERATOR_PORT is container-internal and tell operators 'Do not expose it; the Express app proxies to it over loopback'. This is an operator instruction, not a code control."
    },
    {
      "file": "render.yaml",
      "line": 81,
      "description": "The older Render deployment also runs the sidecar with IMAGE_GENERATOR_PORT=5001 in the same process tree. Its reachability from Render private-network peers is a deployment fact."
    }
  ],
  "blockers": [
    "Whether the production Coolify onde-server container shares a Docker network with any lower-trust container that can open TCP connections to its port 5001. Examples are Coolify's default destination network or a custom network shared with the internet-facing reel-encoder or other apps on the Vultr host. Source cannot show this.",
    "Whether the Coolify app's Ports Mappings or network-alias settings publish port 5001, and whether the older Render service (c9de73e) is reachable on 5001 from other services on Render's private network.",
    "Local reproduction of the unauthenticated /preview fetch or open is not possible in the approved sandbox: Flask and pytz are not available there, and loopback is down so no socket test can run. The unauthenticated route and the 0.0.0.0 bind are therefore established from source only."
  ],
  "validation_plan": {
    "local": "In an isolated fixture with Flask, Pillow and requests available, set dummy SUPABASE_URL and SUPABASE_SERVICE_KEY (or SOCIAL_TEMPLATE_CONFIG_DISABLED=true), start image-generator/app.py, and attach a second network namespace to the fixture bridge. From that namespace, POST /preview with a minimal positions and match_data and background_url set to (a) a fixture HTTP server serving a dummy PNG, and (b) a fixture-local PNG path such as /tmp/fixture/dummy.png. Assert both requests return 200 with an image that contains the fixture pixels and that the fixture server logged the fetch, with no credentials sent. Regression: change the bind to host='127.0.0.1' and assert the second namespace can no longer connect, while Express on loopback still can.",
    "deployment": "Owner-observed only; do not send requests to the production sidecar. On the Coolify host, run 'docker inspect <onde-server container>' and list .NetworkSettings.Networks, then run 'docker network inspect <each network>' to list the other attached containers. Note whether the reel-encoder or any third-party app shares a network. Check the Coolify app's Ports Mappings and network-alias settings for 5001. For the Render deployment, confirm whether other services in the same workspace and region can reach onde-server on its private hostname at port 5001."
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

- verifier_id: `v5-01-image-generator-app-py-app-run-host-0-0`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v5-01-image-generator-app-py-app-run-host-0-0/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v5-01-image-generator-app-py-app-run-host-0-0/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-2/tools/sandbox.sh v5-01-image-generator-app-py-app-run-host-0-0 <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v5-01-image-generator-app-py-app-run-host-0-0/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Stub notes for run 2: the S3 stand-in also exports HeadBucketCommand; loopback is DOWN in the sandbox network namespace, so no socket tests (use in-process dispatch). Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If a replacement record cites a local result you produced, name it as agents/v5-01-image-generator-app-py-app-run-host-0-0/artifacts/out/check-N.txt (the parent promotes it after you return).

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

Final answer: exactly one JSON object with no surrounding prose and no markdown fence — either {"decision":"verified","fingerprint":"image-generator/app.py:app.run:host-0.0.0.0-unauthenticated"} when every required check passes, or {"decision":"replace","reason":"...","record":{...}} with a complete corrected record. In the reason, state whether the change is material (verdict promotion, root cause, trace, execution input or observed result, demonstrated impact, or severity) or only non-material wording/line corrections. A replacement trace must be a single chain: first entry kind entrypoint, last kind sink, every other entry propagation.
