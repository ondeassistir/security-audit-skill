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
  "fingerprint": "routes/social.js:router:unauthenticated-mount-api-social",
  "title": "/api/social/* has no authentication: anonymous callers overwrite public R2 summary cards and reels, and spend server-credentialed render, TTS, encoder and LLM work",
  "description": "server.js mounts the social-media router at /api/social with no middleware. None of the router's handlers checks who is calling, and the router has no router.use guard either. Any client that can reach onde-server can call the admin dashboard's social-media back end. POST /generate-summary takes date, slug, title and subtitle from the request body. It sends the caller's headline and subtitle to the image-generator sidecar, then writes the rendered pages and manifest.json to social-media/summary/<slug-or-date>/ using the server's R2 credentials. That is the same dated key that GET /summary later reads for the dashboard's 'publish today's summary' flow, so an anonymous caller can replace that day's card. POST /generate-reel and /generate-reel-multi send caller-written narration to ElevenLabs with the server's API key. They then send the job to the reel encoder with the server's X-Reel-Token. The encoder runs the same services/reel-compose.js, which stores the result at social-media/reels/<api_football_id>.mp4 or social-media/reels/multi/<slug>.mp4. GET /reels lists those objects for publishing. The same open mount also exposes the Anthropic caption routes and the TikTok/YouTube publishers. The publishers attach the server's OAuth client secrets to any refresh token the caller sends. The sibling /image router reaches the same sidecar and requires Basic Auth.",
  "root_cause": "server.js:167 runs app.use('/api/social', socialRouter) with no authentication middleware. routes/social.js has no router-level guard and no per-route authorization on any handler, including the POST routes that change state and use the R2 write credentials, the reel-encoder token, or the Anthropic, ElevenLabs, TikTok and Google keys. Comparable admin surfaces are gated: /image (server.js:169) and /admin/cloudflare (server.js:161) use requireBasicAuth, and /ops uses requireOpsAdmin.",
  "intended_behavior": "Only authenticated admin-panel operators should be able to trigger social-media renders, write or overwrite objects in the public R2 bucket, drive the reel encoder, or spend the server's Anthropic, ElevenLabs, TikTok and Google credentials. Anonymous requests should get 401 before any of that work starts, as they do on /image/generate.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "server.js",
      "line": 167,
      "scope": "app.use('/api/social', socialRouter)",
      "description": "The router is mounted for every caller with no middleware. The only middleware registered before it is cors (line 59) and express.json (line 90), and neither authenticates. Compare line 169, where /image uses requireBasicAuth."
    },
    {
      "kind": "propagation",
      "file": "routes/social.js",
      "line": 897,
      "scope": "router.post('/generate-summary')",
      "description": "The handler has no auth check. date, slug, title, subtitle and format come straight from req.body (lines 898-901). The only gate is the R2-configuration check at line 914."
    },
    {
      "kind": "propagation",
      "file": "routes/social.js",
      "line": 935,
      "scope": "groupingSlug({slug,date,seed})",
      "description": "The caller's slug, or the date when no slug is given (lines 757-760), becomes the R2 grouping key. A plain date therefore targets the same dated object that GET /summary serves."
    },
    {
      "kind": "propagation",
      "file": "routes/social.js",
      "line": 940,
      "scope": "generateSummaryImages({matches,format,title,subtitle,max_pages})",
      "description": "The caller's title and subtitle go to the sidecar renderer through services/image-generator.js:250 (postToFlask '/generate-summary')."
    },
    {
      "kind": "propagation",
      "file": "routes/social.js",
      "line": 958,
      "scope": "uploadToR2(`${SUMMARY_KEY_PREFIX}${setSlug}/${filename}`)",
      "description": "Each rendered page is written to social-media/summary/<slug>/{feed,vertical}-N.jpg. The manifest is written at line 978."
    },
    {
      "kind": "sink",
      "file": "services/reel-compose.js",
      "line": 497,
      "scope": "uploadToR2 -> r2Client.send(new PutObjectCommand)",
      "description": "PutObject runs with the server's R2 access key against the configured public bucket and replaces any object already at that key."
    }
  ],
  "evidence": [
    {
      "file": "server.js",
      "line": 167,
      "description": "app.use('/api/social', socialRouter) has no auth middleware."
    },
    {
      "file": "server.js",
      "line": 169,
      "description": "app.use('/image', requireBasicAuth, imagesRouter): the sibling sidecar-render path requires Basic Auth."
    },
    {
      "file": "routes/social.js",
      "line": 413,
      "description": "The comment 'Unlike POST /image/generate (basic auth, ...)' shows the authors knew the parallel path is gated. Lines 607-609 make the same point."
    },
    {
      "file": "routes/social.js",
      "line": 1008,
      "description": "GET /summary reads social-media/summary/<slug>/manifest.json from public R2 for the dashboard's publish-today flow (comment at lines 1001-1006). An anonymously overwritten manifest and card become the content offered for publishing."
    },
    {
      "file": "routes/social.js",
      "line": 703,
      "description": "generate-reel uses voice_script from the anonymous request body as the narration text (lines 703-704)."
    },
    {
      "file": "services/reel.js",
      "line": 394,
      "description": "postToEncoder adds the server's REEL_ENCODER_TOKEN as X-Reel-Token to jobs built from anonymous input."
    },
    {
      "file": "services/reel-compose.js",
      "line": 563,
      "description": "The reel is stored at the fixed key social-media/reels/<apiFootballId>.mp4, or social-media/reels/multi/<slug>.mp4 at line 686. The remote encoder runs the same reel-compose.js (reel-encoder/server.js:61), so regenerating a reel replaces the library copy that GET /reels (social.js:1350) lists."
    },
    {
      "file": "services/short-video.js",
      "line": 133,
      "description": "The TikTok refresh exchange sends TIKTOK_CLIENT_SECRET with the refresh_token the caller supplies. This is reachable anonymously through /api/social/tiktok-reel (social.js:1306)."
    },
    {
      "file": "middleware/ops-admin.js",
      "line": 5,
      "description": "A source comment says the Basic Auth credentials ship inside the admin's JavaScript. The stronger operator control, requireOpsAdmin (JWT plus admin_users), already exists and is the better gate for these routes."
    }
  ],
  "conditions": [
    {
      "kind": "authentication_level",
      "description": "None. The caller sends no credentials."
    },
    {
      "kind": "network_routing",
      "description": "The attacker's network can reach onde-server's /api/social path. The Dockerfile exposes the Express port (3000), and the admin panel calls these routes directly."
    },
    {
      "kind": "system_configuration",
      "description": "The summary overwrite needs R2 credentials configured on onde-server; without them generate-summary returns 503 before rendering. The reel overwrite needs REEL_ENCODER_URL and REEL_ENCODER_TOKEN (or in-process ffmpeg plus R2), and narration needs ELEVENLABS_API_KEY."
    },
    {
      "kind": "environmental_dependency",
      "description": "The image-generator sidecar must be running so renders succeed. Matches must exist for the chosen date or IDs."
    },
    {
      "kind": "user_interaction",
      "description": "An admin has to publish the tampered asset from the dashboard before it reaches the brand's social accounts. The public R2 overwrite itself needs no interaction."
    }
  ],
  "execution": {
    "attacker_perspective": "Unauthenticated client with no credentials, calling onde-server's /api/social routes directly.",
    "payloads": [
      "POST /image/generate {\"match_data\":{...},\"format\":\"feed\"} (no headers; control)",
      "POST /image/generate with Authorization: Basic eDp5 (wrong credentials; control)",
      "POST /api/social/generate-summary {\"date\":\"2026-12-04\",\"title\":\"V3 DUMMY TITLE\",\"subtitle\":\"v3 dummy sub\",\"format\":\"both\"} (no headers)",
      "POST /api/social/generate-reel {\"api_football_id\":202,\"audio_id\":\"\",\"duration\":8,\"voice_over\":true,\"voice_script\":\"v3 dummy narration\"} (no headers)"
    ],
    "instructions": [
      "The independent harness scratch/v3-social.mjs sets only dummy env values: HTTP_USER/PASS, R2_*, ELEVENLABS_API_KEY, REEL_ENCODER_URL=http://127.0.0.1:9/compose, REEL_ENCODER_TOKEN, a nonexistent PYTHON_BIN and TMPDIR=cwd. It shapes the stubbed Supabase rows to one dummy match (api_football_id 202) and stubs the sidecar and encoder responses.",
      "It imports the real server.js, starts the sidecar stand-in, and dispatches each payload through globalThis.__expressApps[0].dispatch with an empty headers object, except the wrong-Basic control.",
      "Run: tools/sandbox.sh v3-20-routes-social-js-router-unauthenticated v3-social.mjs check-1. Controls: no network, read-only target, uid 65534, allowlisted env, prlimit CPU 60s / AS 2 GiB, 90s timeout. Output: agents/v3-20-routes-social-js-router-unauthenticated/artifacts/out/check-1.txt. It agrees with the hunter's agents/h01-social-access/artifacts/out/check-1.txt."
    ],
    "observed_result": "agents/v3-20-routes-social-js-router-unauthenticated/artifacts/out/check-1.txt shows the following. /image/generate returned 401 'Authentication required.' with no credentials and 401 'Authentication failed.' with wrong Basic credentials, with no outbound calls either time. Anonymous POST /api/social/generate-summary with only a date returned 200 with slug '2026-12-04'. It sent the sidecar a body with title 'V3 DUMMY TITLE' and subtitle 'v3 dummy sub', then recorded S3 PutObjectCommand to Bucket=v3-bucket for Key=social-media/summary/2026-12-04/feed-1.jpg, vertical-1.jpg and manifest.json. Anonymous POST /api/social/generate-reel returned 200. It first POSTed to api.elevenlabs.io/v1/text-to-speech/... with the server's xi-api-key header and text 'v3 dummy narration', then POSTed to the encoder http://127.0.0.1:9/compose with the server's X-Reel-Token header and apiFootballId=202. The encoder-side R2 write of social-media/reels/202.mp4 happens in the separate encoder process. Locally it is source-traced (reel-compose.js:563), not observed."
  },
  "remediation": {
    "strategy": "Gate the whole social router at the mount point, and fix the root cause by authorizing per operator rather than with the shared Basic credential. Prefer requireOpsAdmin (bearer token plus an admin_users row), because middleware/ops-admin.js says the Basic credentials ship in the admin panel's JavaScript. Apply requireBasicAuth at minimum so the routes match /image right away. If GET /template-backgrounds/:filename must stay public for the canvas editor, carve out only that read-only route explicitly. Regression test: dispatch every /api/social route with no Authorization header, assert 401, and assert zero s3, fetch and anthropic entries in globalThis.__calls.",
    "code_changes": [
      {
        "file_name": "server.js",
        "fixed_code": "import { requireOpsAdmin } from './middleware/ops-admin.js';\n// ...\napp.use('/api/social', requireOpsAdmin, socialRouter); // operator-only: R2 writes, encoder token, paid API keys"
      }
    ]
  },
  "severity": {
    "likelihood": {
      "score": "high",
      "reason": "No credential or precondition is needed beyond reaching the server. The routes and their request bodies are documented in the source and called by the admin panel's client code."
    },
    "impact": {
      "score": "medium",
      "reason": "An anonymous caller can overwrite operator-owned public R2 objects with headlines and narration they choose: the dated summary cards and their manifests, and the reel MP4s in the publishing library. They can also spend the server-credentialed encoder, TTS and LLM quota. Getting content onto the brand's social accounts still needs an admin to publish the tampered asset. No user data or server secret is disclosed."
    },
    "overall_severity": "medium"
  },
  "confidence": {
    "score": "high",
    "reason": "There is a complete source trace from the unguarded mount to PutObject. An independent sandboxed run of the real route code reproduced the anonymous R2 writes to the dated summary key and the credentialed ElevenLabs and encoder calls. In the same run, the Basic-Auth sibling rejected both anonymous and wrong-credential requests."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-1 and were promoted by trusted parent code; you may read them and the harness sources in the named agents' scratch directories, but you must not write there.

```json
[
  {
    "coverage_id": "routes%2Fsocial.js%23router::server.js%23app.use%28%27%2Fapi%2Fsocial%27%2C%20socialRouter%29::routes%2Fsocial.js::ATTACK-CLASSES.md%23Access%20control",
    "surface": "/api/social/* (all routes)",
    "boundary": "server.js mount without middleware",
    "attack_class": "Access control",
    "checks": [
      {
        "agent_id": "h01-social-access",
        "reviewed_paths": [
          "server.js",
          "middleware/auth.js",
          "routes/social.js",
          "routes/images.js",
          "sources/onde-futebol-admin/server/notificationServer.js",
          "sources/onde-futebol-admin/src/SocialMediaDashboard.jsx"
        ],
        "invariant": "Every /api/social route that uses server authority (R2 write credentials, reel-encoder token, Anthropic/ElevenLabs keys, TikTok/Google client secrets) must sit behind the same admin control that its sibling routes have, such as Basic Auth on /image and /admin/cloudflare.",
        "method": "source",
        "result": "server.js:167 mounts socialRouter with no middleware, and routes/social.js has no router-level or per-route guard on any of its 25 handlers. The sibling /image router, which makes the same sidecar render/preview calls, is behind requireBasicAuth (server.js:169), and social.js:413 and :607-609 say so in comments. The legacy notificationServer.js also served /api/social/* openly, and the admin dashboard calls these routes with no Authorization header. This makes the anonymous internet the weakest parallel path to the sidecar renders and to the public R2 writes.",
        "artifact": null
      },
      {
        "agent_id": "h01-social-access",
        "reviewed_paths": [
          "routes/social.js",
          "services/reel.js",
          "services/reel-compose.js",
          "services/reel-library.js",
          "services/image-generator.js",
          "services/short-video.js"
        ],
        "invariant": "State-changing work on shared, publicly served assets (R2 summary cards and manifests, reel MP4s in the reel library) must not accept caller-chosen keys or content from an unauthenticated principal.",
        "method": "source",
        "result": "generate-summary takes slug, date, title and subtitle from the body (social.js:898-901). groupingSlug (social.js:757-763) turns slug or date into the key, and uploadToR2 (reel-compose.js:484-503) writes social-media/summary/<slug>/feed-N.jpg and manifest.json with the server's R2 credentials. That overwrites the nightly cron's card for that date, which GET /summary (social.js:1008-1028) later serves to the dashboard for publishing. generate-reel and generate-reel-multi pass caller voice_script, voice_id and slug through to the ElevenLabs TTS call (reel.js:617, 685), then to the encoder with X-Reel-Token (reel.js:394), and finally to the fixed or slug keys social-media/reels/<id>.mp4 and social-media/reels/multi/<slug>.mp4 (reel-compose.js:563, 686). Those keys are what GET /reels lists for publishing. tiktok-reel and youtube-short attach TIKTOK_CLIENT_SECRET or GOOGLE_CLIENT_SECRET to whatever refresh token the caller sends (short-video.js:127-135, 240-248). graph/* and fb-reel use only tokens the caller supplies.",
        "artifact": null
      },
      {
        "agent_id": "h01-social-access",
        "reviewed_paths": [
          "server.js",
          "routes/social.js",
          "services/reel.js",
          "services/reel-compose.js",
          "services/image-generator.js",
          "services/short-video.js",
          "middleware/auth.js"
        ],
        "invariant": "Anonymous requests to /api/social state-changing routes are rejected before any server-credentialed side effect, as anonymous requests to /image/generate are.",
        "method": "local",
        "result": "I imported the real server.js through the parent stubs, with dummy env only, and sent requests with no headers. POST /image/generate returned 401 with no outbound calls. POST /api/social/generate-summary {date,slug:'2026-12-03',title:'H01 DUMMY HEADLINE'} returned 200. It forwarded the caller's title to the sidecar and recorded S3 PutObject to dummy-bucket keys social-media/summary/2026-12-03/feed-1.jpg and social-media/summary/2026-12-03/manifest.json. POST /api/social/generate-reel {api_football_id:101,voice_over:true,voice_script:'h01 dummy narration text'} returned 200 after an ElevenLabs TTS POST (xi-api-key header, text = caller script) and an encoder POST that carried the X-Reel-Token header and apiFootballId=101 with a voice file. POST /api/social/generate-caption returned 200 after one Anthropic messages.create call. POST /api/social/tiktok-reel sent client_key, client_secret, grant_type and refresh_token to the TikTok token endpoint for a caller-supplied refresh token.",
        "artifact": "agents/h01-social-access/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "v3-20-routes-social-js-router-unauthenticated",
        "reviewed_paths": [
          "middleware/ops-admin.js",
          "routes/social.js",
          "server.js",
          "services/reel-compose.js",
          "services/reel.js",
          "services/short-video.js"
        ],
        "invariant": "Phase 3 independent verification of routes/social.js:router:unauthenticated-mount-api-social",
        "method": "source",
        "result": "confirmed: agents/v3-20-routes-social-js-router-unauthenticated/artifacts/out/check-1.txt shows the following. /image/generate returned 401 'Authentication required.' with no credentials and 401 'Authentication failed.' with wrong Basic credentials, with no outbound calls either time. Anonymous POST /api/social/generate-summary with only a date returned 200 with slug '2026-12-04'. It sent the sidecar a body with title 'V3 DUMMY TITLE' and subtitle 'v3 dummy sub', then recorded S3 PutObjectCommand to Bucket=v3-bucket for Key=social-media/summary/2026-12-04/feed-1.jpg, vertical-1.jpg and manifest.json. Anonymous POST /api/social/generate-reel returned 200. It first POSTed to api.elevenlabs.io/v1/text-to-speech/... with the server's xi-api-key header and text 'v3 dummy narration', then POSTed to the encoder http://127.0.0.1:9/compose with the server's X-Reel-Token header and apiFootballId=202. The encoder-side R2 write of social-media/reels/202.mp4 happens in the separate encoder process. Locally it is source-traced (reel-compose.js:563), not observed.",
        "artifact": null
      },
      {
        "agent_id": "v3-20-routes-social-js-router-unauthenticated",
        "reviewed_paths": [
          "middleware/ops-admin.js",
          "routes/social.js",
          "server.js",
          "services/reel-compose.js",
          "services/reel.js",
          "services/short-video.js"
        ],
        "invariant": "Phase 3 independent local reproduction for routes/social.js:router:unauthenticated-mount-api-social",
        "method": "local",
        "result": "confirmed: agents/v3-20-routes-social-js-router-unauthenticated/artifacts/out/check-1.txt shows the following. /image/generate returned 401 'Authentication required.' with no credentials and 401 'Authentication failed.' with wrong Basic credentials, with no outbound calls either time. Anonymous POST /api/social/generate-summary with only a date returned 200 with slug '2026-12-04'. It sent the sidecar a body with title 'V3 DUMMY TITLE' and subtitle 'v3 dummy sub', then recorded S3 PutObjectCommand to Bucket=v3-bucket for Key=social-media/summary/2026-12-04/feed-1.jpg, vertical-1.jpg and manifest.json. Anonymous POST /api/social/generate-reel returned 200. It first POSTed to api.elevenlabs.io/v1/text-to-speech/... with the server's xi-api-key header and text 'v3 dummy narration', then POSTed to the encoder http://127.0.0.1:9/compose with the server's X-Reel-Token header and apiFootballId=202. The encoder-side R2 write of social-media/reels/202.mp4 happens in the separate encoder process. Locally it is source-traced (reel-compose.js:563), not observed.",
        "artifact": "agents/v3-20-routes-social-js-router-unauthenticated/artifacts/out/check-1.txt"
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

- verifier_id: `v5-20-routes-social-js-router-unauthenticated`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-20-routes-social-js-router-unauthenticated/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-20-routes-social-js-router-unauthenticated/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-1/tools/sandbox.sh v5-20-routes-social-js-router-unauthenticated <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v5-20-routes-social-js-router-unauthenticated/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If a replacement record cites a local result you produced, name it as agents/v5-20-routes-social-js-router-unauthenticated/artifacts/out/check-N.txt (the parent promotes it after you return).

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

Final answer: exactly one JSON object with no surrounding prose and no markdown fence — either {"decision":"verified","fingerprint":"routes/social.js:router:unauthenticated-mount-api-social"} when every required check passes, or {"decision":"replace","reason":"...","record":{...}} with a complete corrected record. In the reason, state whether the change is material (verdict promotion, root cause, trace, execution input or observed result, demonstrated impact, or severity) or only non-material wording/line corrections. A replacement trace must be a single chain: first entry kind entrypoint, last kind sink, every other entry propagation.
