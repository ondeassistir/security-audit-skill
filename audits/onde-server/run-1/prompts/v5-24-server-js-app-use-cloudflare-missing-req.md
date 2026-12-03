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

# Final record under review (verdict: confirmed)

```json
{
  "verdict": "confirmed",
  "fingerprint": "server.js:app.use:/cloudflare:missing-requireBasicAuth",
  "title": "Anyone can list, upload and delete Cloudflare Images through the unauthenticated /cloudflare mount",
  "description": "server.js mounts the Cloudflare Images proxy router twice. At /admin/cloudflare it sits behind requireBasicAuth. At /cloudflare it has no middleware at all. The router has no auth of its own. An anonymous internet caller can therefore make the server send requests to the Cloudflare Images API with its CLOUDFLARE_API_TOKEN, and can:\n- list every image in the account, ids included (GET /cloudflare/images, GET /cloudflare/folders)\n- upload any multipart body up to 10 MB, with the caller's own form fields, forwarded as is (POST /cloudflare/images)\n- delete any image by id (DELETE /cloudflare/images/:imageId)\nThe anonymous list call returns the ids, so an attacker can delete every image the site serves, or delete an image and upload new content in its place. GET /cloudflare/config also returns the first 8 characters of the account id and the token length. The original service mounted this router only behind basicAuth. Every admin-panel client in the repo calls only /admin/cloudflare. So /cloudflare is an unintended, weaker parallel path to admin-only operations.",
  "root_cause": "server.js:160 registers app.use('/cloudflare', cloudflareRouter) with no requireBasicAuth. routes/cloudflare.js does no authentication itself: its only per-route middleware, checkCloudflareConfig, checks only that the env vars are set. Access control depends entirely on the mount, and this mount has none.",
  "intended_behavior": "Cloudflare Images management is an admin-panel function. Every path to cloudflareRouter should require the Basic Auth admin tier, as server.js:161 (/admin/cloudflare) does and as the original sources/onde-futebol/server.js:393 did. An anonymous request should get 401 (or 404 once the mount is removed) and make no call to api.cloudflare.com.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "server.js",
      "line": 160,
      "scope": "app.use('/cloudflare', cloudflareRouter)",
      "description": "The router is mounted for all methods with no auth middleware. The app-level middleware before it is only cors (which lets requests with no Origin header through) and express.json. Compare server.js:161, which mounts the same router at /admin/cloudflare behind requireBasicAuth."
    },
    {
      "kind": "propagation",
      "file": "routes/cloudflare.js",
      "line": 91,
      "scope": "router.get('/images')",
      "description": "An anonymous list request passes checkCloudflareConfig only. It is forwarded to the Cloudflare images/v1 list API with Authorization: Bearer CLOUDFLARE_API_TOKEN, and the full image list, ids included, goes back to the caller."
    },
    {
      "kind": "propagation",
      "file": "routes/cloudflare.js",
      "line": 144,
      "scope": "router.post('/images')",
      "description": "The anonymous caller's raw multipart body (up to 10mb) and Content-Type are forwarded to the Cloudflare upload API with the server's bearer token."
    },
    {
      "kind": "sink",
      "file": "routes/cloudflare.js",
      "line": 182,
      "scope": "router.delete('/images/:imageId')",
      "description": "fetch(DELETE https://api.cloudflare.com/client/v4/accounts/${CLOUDFLARE_ACCOUNT_ID}/images/v1/${imageId}) is sent with Authorization: Bearer CLOUDFLARE_API_TOKEN for a caller who sent no credentials."
    }
  ],
  "evidence": [
    {
      "file": "server.js",
      "line": 160,
      "description": "app.use('/cloudflare', cloudflareRouter); with no middleware."
    },
    {
      "file": "server.js",
      "line": 161,
      "description": "app.use('/admin/cloudflare', requireBasicAuth, cloudflareRouter); is the intended control on the parallel mount of the same router."
    },
    {
      "file": "middleware/auth.js",
      "line": 104,
      "description": "requireBasicAuth is the admin-tier check. It answers 401 'Authentication required.' when no Basic header is sent, but it is applied only to the /admin/cloudflare mount."
    },
    {
      "file": "routes/cloudflare.js",
      "line": 11,
      "description": "checkCloudflareConfig is the only per-route middleware. It checks only that CLOUDFLARE_ACCOUNT_ID and CLOUDFLARE_API_TOKEN are set."
    },
    {
      "file": "routes/cloudflare.js",
      "line": 22,
      "description": "GET /config has no auth and returns the account id prefix and the token length."
    },
    {
      "file": "sources/onde-futebol/server.js",
      "line": 393,
      "description": "The original service mounted cloudflareRouter only at /admin/cloudflare, behind basicAuth."
    },
    {
      "file": "sources/onde-futebol-admin/src/App.jsx",
      "line": 886,
      "description": "The admin panel deletes through /admin/cloudflare/images/:id with Basic credentials. Every client reference in the repo (App.jsx:197,663,734,779,886,931 and SocialMediaDashboard.jsx:742) uses /admin/cloudflare, so nothing needs the anonymous mount."
    }
  ],
  "conditions": [
    {
      "kind": "authentication_level",
      "description": "None. The caller sends no credential."
    },
    {
      "kind": "system_configuration",
      "description": "CLOUDFLARE_ACCOUNT_ID and CLOUDFLARE_API_TOKEN are set (docs/coolify-deploy.md lists them), and the token has the Images read/edit permission the admin panel's list, upload and delete need. If they are not set, checkCloudflareConfig returns 500 for list, upload and delete."
    },
    {
      "kind": "network_routing",
      "description": "The Express app is reachable by the attacker. server.js listens on 0.0.0.0 on PORT (default 3000), the Dockerfile exposes 3000, and the public site and browser admin panel call this API directly. The repository shows no reverse-proxy rule that restricts /cloudflare paths."
    }
  ],
  "execution": {
    "attacker_perspective": "An anonymous internet client with no credentials, sending ordinary HTTP requests with no Origin header to the API server.",
    "payloads": [
      "GET /cloudflare/config",
      "GET /cloudflare/images?page=1&per_page=100",
      "GET /cloudflare/folders",
      "POST /cloudflare/images (Content-Type: multipart/form-data; boundary=x, dummy body with id field promo/banner-1)",
      "DELETE /cloudflare/images/promo%2Fbanner-1",
      "GET|POST|DELETE /admin/cloudflare/images[/promo%2Fbanner-1] with no Authorization (control)",
      "DELETE /admin/cloudflare/images/promo%2Fbanner-1 with dummy Basic credentials (positive control)"
    ],
    "instructions": [
      "Run the harness in the parent-approved sandbox (tools/sandbox.sh: no network, read-only target, uid 65534, empty allowlisted env) with dummy env CLOUDFLARE_ACCOUNT_ID=acctdummy42, CLOUDFLARE_API_TOKEN=cf-dummy-bearer-xyz, HTTP_USER=dummyadmin and HTTP_PASS=dummypass. Have it import the real /home/user/onde-server/server.js.",
      "Set globalThis.__fetchResult to record each upstream method and URL and whether the Authorization header equals 'Bearer cf-dummy-bearer-xyz'. Have it return a dummy success body listing the image promo/banner-1.",
      "Send each payload through globalThis.__expressApps[0].dispatch. Compare the /cloudflare results with the same requests sent to /admin/cloudflare, both without credentials and with valid dummy Basic credentials.",
      "Output: agents/v3-24-server-js-app-use-cloudflare-missing-req/artifacts/out/check-1.txt"
    ],
    "observed_result": "Every anonymous /cloudflare request returned 200:\n- GET /config returned {configured:true, accountId:'acctdumm...', tokenLength:19} and made no upstream call.\n- GET /images and GET /folders each made an upstream GET to .../accounts/acctdummy42/images/v1?page=1&per_page=100 carrying the server bearer token, and returned the image id promo/banner-1 and the folder promo.\n- POST /images made an upstream POST to .../images/v1 carrying the server bearer and the caller's Content-Type.\n- DELETE /images/promo%2Fbanner-1 made an upstream DELETE to .../images/v1/promo/banner-1 carrying the server bearer.\nThe same anonymous GET, POST and DELETE on /admin/cloudflare/* returned 401 'Authentication required.' and made no upstream call. With valid dummy Basic credentials, DELETE /admin/cloudflare/... made the same upstream DELETE. So the anonymous mount reaches exactly the admin-only operation (agents/v3-24-server-js-app-use-cloudflare-missing-req/artifacts/out/check-1.txt). This matches the hunter's independent result in agents/h04-unauth-admin-routes/artifacts/out/check-1.txt. Routing ran through the parent's Express stand-in, and the Cloudflare side was stubbed, so the actual deletion at Cloudflare was not observed."
  },
  "remediation": {
    "strategy": "Remove the unauthenticated /cloudflare mount, since no client in the repo uses it, or put requireBasicAuth on it, so that every path to cloudflareRouter enforces the admin tier. As defense in depth, consider applying auth inside routes/cloudflare.js (router.use(requireBasicAuth)) so a future mount cannot expose it by accident. Add a regression test: anonymous GET, POST and DELETE on /cloudflare/* return 401 or 404 and make no fetch to api.cloudflare.com. Separately consider rotating CLOUDFLARE_API_TOKEN if the deployment has been exposed.",
    "code_changes": [
      {
        "file_name": "server.js",
        "fixed_code": "// app.use('/cloudflare', cloudflareRouter);  // removed: anonymous duplicate of the admin router\napp.use('/admin/cloudflare', requireBasicAuth, cloudflareRouter);"
      }
    ]
  },
  "severity": {
    "likelihood": {
      "score": "high",
      "reason": "No credential or precondition is needed beyond the feature being configured. The path is the admin path without the /admin prefix, and the same anonymous list endpoint returns every image id to target."
    },
    "impact": {
      "score": "high",
      "reason": "An anonymous caller can make the server use its Cloudflare credential to delete any or all images in the site's Cloudflare Images account. They can also upload arbitrary content to that account and replace a deleted image with their own. These are admin-only integrity and availability effects on a shared site resource that visitors see. The exposure is limited to the Images API operations the router implements; the token itself is not disclosed."
    },
    "overall_severity": "high"
  },
  "confidence": {
    "score": "high",
    "reason": "The source trace is complete and short. The sibling mount at server.js:161 and the original baseline both show the intended Basic Auth control, and no source-visible layer protects /cloudflare. An independent sandboxed dispatch through the real server.js middleware chain showed anonymous list, upload and delete reaching the Cloudflare API with the server token, while /admin/cloudflare returned 401. The remaining assumptions are standard Express 4 mount semantics (emulated by the stand-in) and Cloudflare honoring its own valid token."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-1 and were promoted by trusted parent code; you may read them and the harness sources in the named agents' scratch directories, but you must not write there.

```json
[
  {
    "coverage_id": "routes%2Fcloudflare.js%23router::server.js%23app.use%28%27%2Fcloudflare%27%2C%20cloudflareRouter%29::routes%2Fcloudflare.js::ATTACK-CLASSES.md%23Access%20control",
    "surface": "/cloudflare/* and /admin/cloudflare/*",
    "boundary": "duplicate router mount, one without Basic Auth; imageId into Cloudflare API path",
    "attack_class": "Access control",
    "checks": [
      {
        "agent_id": "h04-unauth-admin-routes",
        "reviewed_paths": [
          "server.js",
          "routes/cloudflare.js",
          "middleware/auth.js",
          "sources/onde-futebol/server.js",
          "sources/onde-futebol-admin/src/App.jsx"
        ],
        "invariant": "Only the Basic-Auth admin tier may reach Cloudflare Images list, upload and delete, which use the server's CLOUDFLARE_API_TOKEN. This must hold on every mount of the router, and imageId must stay inside the images/v1 resource path.",
        "method": "source",
        "result": "server.js:160 mounts the same cloudflareRouter at /cloudflare with no middleware. server.js:161 mounts it at /admin/cloudflare behind requireBasicAuth. routes/cloudflare.js has no auth of its own; its only check is checkCloudflareConfig. The older baseline, sources/onde-futebol/server.js:393, mounted the router only behind basicAuth. The admin panel (sources/onde-futebol-admin/src/App.jsx:663,734,779,886) calls only /admin/cloudflare with Basic credentials, so nothing in the repo needs the anonymous mount: it is a weaker parallel path. routes/cloudflare.js:183 puts the decoded :imageId into the Cloudflare API URL without encoding and without rejecting dot segments. This happens on both mounts.",
        "artifact": null
      },
      {
        "agent_id": "h04-unauth-admin-routes",
        "reviewed_paths": [
          "server.js",
          "routes/cloudflare.js",
          "middleware/auth.js"
        ],
        "invariant": "A request with no Authorization header must not make the server call the Cloudflare Images API with its bearer token, and imageId must not escape /accounts/<id>/images/v1/.",
        "method": "local",
        "result": "Imported the real server.js in the sandbox with dummy env and sent anonymous requests. GET /cloudflare/config returned 200 {configured:true, accountId:'dummyacc...', tokenLength:14}. GET /cloudflare/images returned 200 with the image list; the upstream GET carried the server bearer. DELETE /cloudflare/images/logos%2Fteam-33.png returned 200; the upstream DELETE went to .../images/v1/logos/team-33.png with the server bearer. POST /cloudflare/images returned 200; the upstream POST went to .../images/v1 with the server bearer. DELETE /cloudflare/images/..%2F..%2Fstream%2Fdummyvideo produced the URL .../images/v1/../../stream/dummyvideo, which the WHATWG URL parser normalizes to /client/v4/accounts/dummyacct0001/stream/dummyvideo. The same anonymous DELETE and GET on /admin/cloudflare/* returned 401 and made no upstream call.",
        "artifact": "agents/h04-unauth-admin-routes/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "v3-10-routes-cloudflare-js-delete-images-image",
        "reviewed_paths": [
          "routes/cloudflare.js",
          "server.js",
          "sources/onde-futebol-admin/src/App.jsx",
          "sources/onde-futebol/server.js"
        ],
        "invariant": "Phase 3 independent verification of routes/cloudflare.js:DELETE-images-imageId:unencoded-path-interpolation",
        "method": "source",
        "result": "needs_validation: The permission scope of the deployed CLOUDFLARE_API_TOKEN is not in the repository. If it is limited to Cloudflare Images edit on this account, a traversed DELETE to stream, workers, user/tokens and similar paths is rejected by Cloudflare, and the traversal adds nothing beyond what the in-scope Images delete already allows.; Whether the deployed reverse proxy in front of the Coolify container passes encoded slashes (%2F) in the request path to Express unchanged is a deployment fact the repository does not show. Some proxies reject or decode them.; Locally, only the outbound URL and the bearer were observed, using parent stand-ins for express (decodeURIComponent param decoding, matching Express 4) and fetch (a recorder). The normalized target came from Node's WHATWG URL parser, because undici could not be instantiated under the sandbox memory limit. No request to the Cloudflare API may be made. Local result: agents/v3-10-routes-cloudflare-js-delete-images-image/artifacts/out/check-1.txt.",
        "artifact": null
      },
      {
        "agent_id": "v3-10-routes-cloudflare-js-delete-images-image",
        "reviewed_paths": [
          "routes/cloudflare.js",
          "server.js",
          "sources/onde-futebol-admin/src/App.jsx",
          "sources/onde-futebol/server.js"
        ],
        "invariant": "Phase 3 independent local reproduction for routes/cloudflare.js:DELETE-images-imageId:unencoded-path-interpolation",
        "method": "local",
        "result": "needs_validation: The permission scope of the deployed CLOUDFLARE_API_TOKEN is not in the repository. If it is limited to Cloudflare Images edit on this account, a traversed DELETE to stream, workers, user/tokens and similar paths is rejected by Cloudflare, and the traversal adds nothing beyond what the in-scope Images delete already allows.; Whether the deployed reverse proxy in front of the Coolify container passes encoded slashes (%2F) in the request path to Express unchanged is a deployment fact the repository does not show. Some proxies reject or decode them.; Locally, only the outbound URL and the bearer were observed, using parent stand-ins for express (decodeURIComponent param decoding, matching Express 4) and fetch (a recorder). The normalized target came from Node's WHATWG URL parser, because undici could not be instantiated under the sandbox memory limit. No request to the Cloudflare API may be made. Local result: agents/v3-10-routes-cloudflare-js-delete-images-image/artifacts/out/check-1.txt.",
        "artifact": "agents/v3-10-routes-cloudflare-js-delete-images-image/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "v3-24-server-js-app-use-cloudflare-missing-req",
        "reviewed_paths": [
          "middleware/auth.js",
          "routes/cloudflare.js",
          "server.js",
          "sources/onde-futebol-admin/src/App.jsx",
          "sources/onde-futebol/server.js"
        ],
        "invariant": "Phase 3 independent verification of server.js:app.use:/cloudflare:missing-requireBasicAuth",
        "method": "source",
        "result": "confirmed: Every anonymous /cloudflare request returned 200:\n- GET /config returned {configured:true, accountId:'acctdumm...', tokenLength:19} and made no upstream call.\n- GET /images and GET /folders each made an upstream GET to .../accounts/acctdummy42/images/v1?page=1&per_page=100 carrying the server bearer token, and returned the image id promo/banner-1 and the folder promo.\n- POST /images made an upstream POST to .../images/v1 carrying the server bearer and the caller's Content-Type.\n- DELETE /images/promo%2Fbanner-1 made an upstream DELETE to .../images/v1/promo/banner-1 carrying the server bearer.\nThe same anonymous GET, POST and DELETE on /admin/cloudflare/* returned 401 'Authentication required.' and made no upstream call. With valid dummy Basic credentials, DELETE /admin/cloudflare/... made the same upstream DELETE. So the anonymous mount reaches exactly the admin-only operation (agents/v3-24-server-js-app-use-cloudflare-missing-req/artifacts/out/check-1.txt). This matches the hunter's independent result in agents/h04-unauth-admin-routes/artifacts/out/check-1.txt. Routing ran through the parent's Express stand-in, and the Cloudflare side was stubbed, so the actual deletion at Cloudflare was not observed.",
        "artifact": null
      },
      {
        "agent_id": "v3-24-server-js-app-use-cloudflare-missing-req",
        "reviewed_paths": [
          "middleware/auth.js",
          "routes/cloudflare.js",
          "server.js",
          "sources/onde-futebol-admin/src/App.jsx",
          "sources/onde-futebol/server.js"
        ],
        "invariant": "Phase 3 independent local reproduction for server.js:app.use:/cloudflare:missing-requireBasicAuth",
        "method": "local",
        "result": "confirmed: Every anonymous /cloudflare request returned 200:\n- GET /config returned {configured:true, accountId:'acctdumm...', tokenLength:19} and made no upstream call.\n- GET /images and GET /folders each made an upstream GET to .../accounts/acctdummy42/images/v1?page=1&per_page=100 carrying the server bearer token, and returned the image id promo/banner-1 and the folder promo.\n- POST /images made an upstream POST to .../images/v1 carrying the server bearer and the caller's Content-Type.\n- DELETE /images/promo%2Fbanner-1 made an upstream DELETE to .../images/v1/promo/banner-1 carrying the server bearer.\nThe same anonymous GET, POST and DELETE on /admin/cloudflare/* returned 401 'Authentication required.' and made no upstream call. With valid dummy Basic credentials, DELETE /admin/cloudflare/... made the same upstream DELETE. So the anonymous mount reaches exactly the admin-only operation (agents/v3-24-server-js-app-use-cloudflare-missing-req/artifacts/out/check-1.txt). This matches the hunter's independent result in agents/h04-unauth-admin-routes/artifacts/out/check-1.txt. Routing ran through the parent's Express stand-in, and the Cloudflare side was stubbed, so the actual deletion at Cloudflare was not observed.",
        "artifact": "agents/v3-24-server-js-app-use-cloudflare-missing-req/artifacts/out/check-1.txt"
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

### WEB-PROTOCOL-AND-AUTH.md

## Validation rules (apply before reporting ANY finding here)

1. Apply a source-visibility gate. Proxy chains, edge cache keys, IdP policy, certificate trust, browser cookie behavior, secrets, and deployed auth modes may be outside the repository. Record a precise `needs_validation` candidate instead of asserting missing infrastructure behavior.
2. For framing and cache findings, name both components and the divergent parse/key. Confirm cross-request, cross-user, or private-response impact with bounded local fixtures.
3. For token, MFA, passkey, account-link, recovery, API-key, and mTLS findings, cite the verification line and missing principal/session/resource/origin/audience/action/assurance binding. Prove the server accepts the invalid transition or credential.
4. For CSRF, name the ambient credential, state-changing route, accepted cross-site request shape, browser cookie policy, and missing effective check. Read-only actions and routes requiring a non-ambient bearer token do not qualify.
5. Verify framework and library defaults. If version or configuration is unknown, use `needs_validation`; do not turn an unverified critical claim into a lower-severity confirmed finding.
6. Return `confirmed` only with a complete source trace and observable unauthorized identity, state, or disclosure. For `needs_validation`, name the missing fact and safe local or owner-observed check that resolves it.

# Your agent identity and execution boundary

- verifier_id: `v5-24-server-js-app-use-cloudflare-missing-req`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-24-server-js-app-use-cloudflare-missing-req/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-24-server-js-app-use-cloudflare-missing-req/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-1/tools/sandbox.sh v5-24-server-js-app-use-cloudflare-missing-req <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v5-24-server-js-app-use-cloudflare-missing-req/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If a replacement record cites a local result you produced, name it as agents/v5-24-server-js-app-use-cloudflare-missing-req/artifacts/out/check-N.txt (the parent promotes it after you return).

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

Final answer: exactly one JSON object with no surrounding prose and no markdown fence — either {"decision":"verified","fingerprint":"server.js:app.use:/cloudflare:missing-requireBasicAuth"} when every required check passes, or {"decision":"replace","reason":"...","record":{...}} with a complete corrected record. In the reason, state whether the change is material (verdict promotion, root cause, trace, execution input or observed result, demonstrated impact, or severity) or only non-material wording/line corrections. A replacement trace must be a single chain: first entry kind entrypoint, last kind sink, every other entry propagation.
