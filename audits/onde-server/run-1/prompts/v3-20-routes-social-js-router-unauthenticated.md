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
  "fingerprint": "routes/social.js:router:unauthenticated-mount-api-social",
  "title": "/api/social/* has no authentication: anonymous callers overwrite public R2 summary cards and reels, and spend server-credentialed render, TTS and LLM work",
  "description": "server.js mounts the social-media router at /api/social with no middleware, and none of its handlers checks the caller. Any internet client can call the admin dashboard's social-media back end. POST /generate-summary renders a card with a caller-chosen headline and subtitle, then writes it and its manifest with the server's R2 credentials to social-media/summary/<slug>/ in the public bucket. Passing the date as the slug overwrites the nightly cron's card for that day. GET /summary then hands the overwritten card to the dashboard's 'publish today's summary' flow. POST /generate-reel and /generate-reel-multi synthesize caller-written narration with the server's ElevenLabs key and send the job to the reel encoder with the server's X-Reel-Token. The result is written to social-media/reels/<api_football_id>.mp4 or social-media/reels/multi/<slug>.mp4, the objects that GET /reels lists for posting to Facebook, Instagram, TikTok and YouTube. The same open mount exposes the Anthropic caption routes and the TikTok/YouTube publishers, which attach the server's OAuth client secrets to any refresh token the caller sends. The sibling /image router, which makes the same sidecar calls, requires Basic Auth.",
  "root_cause": "server.js:167 calls app.use('/api/social', socialRouter) with no auth middleware, and routes/social.js defines every handler (state-changing POSTs that use R2 credentials, the encoder token and paid API keys included) with no authorization check. Comparable admin surfaces are gated: /image and /admin/cloudflare use requireBasicAuth at server.js:169 and :161.",
  "intended_behavior": "Only the admin panel's operators should be able to trigger social-media renders, write or overwrite objects in the public R2 bucket, drive the reel encoder, or spend the server's Anthropic, ElevenLabs, TikTok and Google credentials. Anonymous requests should get 401 before any of that work starts, as they do on /image/generate.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "server.js",
      "line": 167,
      "scope": "app.use('/api/social', socialRouter)",
      "description": "The router is mounted for every internet caller with no middleware. Compare server.js:169, where /image uses requireBasicAuth."
    },
    {
      "kind": "propagation",
      "file": "routes/social.js",
      "line": 897,
      "scope": "router.post('/generate-summary')",
      "description": "There is no auth check. date, slug, title and subtitle come straight from req.body (lines 898-901)."
    },
    {
      "kind": "propagation",
      "file": "routes/social.js",
      "line": 935,
      "scope": "groupingSlug({slug,date,seed})",
      "description": "The caller's slug or date becomes the R2 grouping key, so slug '2026-12-03' targets the nightly cron's object for that day."
    },
    {
      "kind": "propagation",
      "file": "routes/social.js",
      "line": 940,
      "scope": "generateSummaryImages({matches,format,title,subtitle,max_pages})",
      "description": "The caller's headline and subtitle go to the sidecar renderer (services/image-generator.js:250)."
    },
    {
      "kind": "propagation",
      "file": "routes/social.js",
      "line": 958,
      "scope": "uploadToR2(`${SUMMARY_KEY_PREFIX}${setSlug}/${filename}`)",
      "description": "Each rendered page is written to social-media/summary/<slug>/feed-N.jpg; the manifest follows at line 978."
    },
    {
      "kind": "sink",
      "file": "services/reel-compose.js",
      "line": 497,
      "scope": "uploadToR2 -> r2Client.send(new PutObjectCommand)",
      "description": "PutObject runs with the server's R2 access key against the public bucket and overwrites any existing object at that key."
    }
  ],
  "evidence": [
    {
      "file": "server.js",
      "line": 167,
      "description": "app.use('/api/social', socialRouter) has no middleware."
    },
    {
      "file": "server.js",
      "line": 169,
      "description": "app.use('/image', requireBasicAuth, imagesRouter): the sibling sidecar-render path requires Basic Auth."
    },
    {
      "file": "routes/social.js",
      "line": 413,
      "description": "The comment 'Unlike POST /image/generate (basic auth, ...)' shows the developers knew the parallel path is gated."
    },
    {
      "file": "routes/social.js",
      "line": 1008,
      "description": "GET /summary reads social-media/summary/<slug>/manifest.json from public R2 for the dashboard's publish-today flow, so an overwritten manifest and card become the content offered for publishing."
    },
    {
      "file": "routes/social.js",
      "line": 703,
      "description": "generate-reel takes voice_script from the anonymous body as the narration text."
    },
    {
      "file": "services/reel.js",
      "line": 394,
      "description": "postToEncoder adds the server's REEL_ENCODER_TOKEN as X-Reel-Token to jobs built from anonymous input."
    },
    {
      "file": "services/reel-compose.js",
      "line": 563,
      "description": "The reel is stored at fixed key social-media/reels/<apiFootballId>.mp4 (multi: social-media/reels/multi/<slug>.mp4 at line 686), so a regeneration replaces the library copy that GET /reels offers for posting."
    },
    {
      "file": "services/short-video.js",
      "line": 133,
      "description": "The TikTok refresh exchange sends TIKTOK_CLIENT_SECRET with the caller-supplied refresh_token, reachable anonymously through /api/social/tiktok-reel (social.js:1306)."
    }
  ],
  "conditions": [
    {
      "kind": "authentication_level",
      "description": "None. The caller sends no credentials."
    },
    {
      "kind": "network_routing",
      "description": "onde-server's /api/social path is reachable from the attacker's network. The Dockerfile exposes the Express port, and the admin panel calls it directly."
    },
    {
      "kind": "system_configuration",
      "description": "The summary overwrite needs R2 credentials configured on onde-server; otherwise generate-summary returns 503 before rendering. The reel overwrite needs REEL_ENCODER_URL/REEL_ENCODER_TOKEN (or in-process ffmpeg plus R2) and ELEVENLABS_API_KEY for narration."
    },
    {
      "kind": "environmental_dependency",
      "description": "The image-generator sidecar is running, so renders succeed."
    },
    {
      "kind": "user_interaction",
      "description": "Posting the tampered asset to the brand's social accounts needs an admin to publish it from the dashboard. The public R2 overwrite itself needs no interaction."
    }
  ],
  "execution": {
    "attacker_perspective": "Unauthenticated internet client with no credentials, calling onde-server's /api/social routes directly.",
    "payloads": [
      "POST /image/generate {\"match_data\":{...},\"format\":\"feed\"} (no headers; control)",
      "POST /api/social/generate-summary {\"date\":\"2026-12-03\",\"slug\":\"2026-12-03\",\"title\":\"H01 DUMMY HEADLINE\",\"subtitle\":\"h01 dummy subtitle\",\"format\":\"feed\"} (no headers)",
      "POST /api/social/generate-reel {\"api_football_id\":101,\"audio_id\":\"\",\"duration\":10,\"voice_over\":true,\"voice_script\":\"h01 dummy narration text\"} (no headers)",
      "POST /api/social/generate-caption {\"api_football_id\":101} (no headers)",
      "POST /api/social/tiktok-reel {\"refresh_token\":\"caller-dummy-rt\",\"video_url\":\"http://127.0.0.1:9/v.mp4\",\"caption\":\"x\"} (no headers)"
    ],
    "instructions": [
      "Harness scratch/h01-social.mjs sets only dummy env values (HTTP_USER/PASS, R2_*, ANTHROPIC/ELEVENLABS keys, REEL_ENCODER_URL=http://127.0.0.1:9/compose, REEL_ENCODER_TOKEN, TIKTOK_CLIENT_KEY/SECRET). It sets PYTHON_BIN to a nonexistent path so no Python runs, and TMPDIR to the writable tmpfs root. It shapes stubbed Supabase rows to one dummy match and stubbed sidecar/encoder responses.",
      "It imports the real server.js, starts the sidecar stand-in (readiness comes from the stubbed /health fetch), and dispatches each payload through globalThis.__expressApps[0].dispatch with an empty headers object.",
      "Run: tools/sandbox.sh h01-social-access h01-social.mjs check-1. Controls: no network, read-only target, uid 65534, empty allowlisted env, prlimit CPU 60s/AS 2GiB, 90s timeout. Then compare response status and recorded globalThis.__calls (s3/fetch/anthropic) for each request."
    ],
    "observed_result": "/image/generate returned 401 'Authentication required.' with no outbound calls. /api/social/generate-summary returned 200 with slug '2026-12-03'. It sent the sidecar a body with title 'H01 DUMMY HEADLINE' and recorded s3 PutObjectCommand Bucket=dummy-bucket for Key=social-media/summary/2026-12-03/feed-1.jpg and Key=social-media/summary/2026-12-03/manifest.json. /api/social/generate-reel returned 200 after a POST to api.elevenlabs.io/v1/text-to-speech/... with the xi-api-key header and text 'h01 dummy narration text', followed by a POST to the encoder http://127.0.0.1:9/compose with the X-Reel-Token header, apiFootballId=101 and has_voice=true. /api/social/generate-caption returned 200 after one Anthropic messages.create (claude-sonnet-5, max_tokens 500). /api/social/tiktok-reel POSTed client_key, client_secret, grant_type and refresh_token to open.tiktokapis.com/v2/oauth/token/ before failing at the stubbed init step."
  },
  "remediation": {
    "strategy": "Gate the whole social router at the mount point with the admin control its siblings use, and move per-operator authorization (requireOpsAdmin, or Basic Auth as on /image) in front of every state-changing or credential-spending route. If GET /template-backgrounds/:filename must stay public for the canvas editor, carve out only that read-only route explicitly. Regression test: dispatch every /api/social route with no Authorization header and assert 401, plus zero s3/fetch/anthropic calls in globalThis.__calls.",
    "code_changes": [
      {
        "file_name": "server.js",
        "fixed_code": "app.use('/api/social', requireBasicAuth, socialRouter); // same admin tier as /image and /admin/cloudflare"
      }
    ]
  },
  "severity": {
    "likelihood": {
      "score": "high",
      "reason": "No credential or precondition is needed. The routes and their request bodies are documented in the repository and called by the admin panel's client code."
    },
    "impact": {
      "score": "medium",
      "reason": "An anonymous caller can overwrite operator-owned public R2 objects, the dated summary cards and their manifests and the reel MP4s in the publishing library, with attacker-chosen headlines and narration. They can also run server-credentialed encoder, TTS and LLM work. Reaching the brand's social accounts still needs an admin to publish the tampered asset. No user data or server secret is disclosed."
    },
    "overall_severity": "medium"
  },
  "confidence": {
    "score": "high",
    "reason": "There is a complete source trace from the unguarded mount to PutObject, and the real route code was observed locally doing the anonymous R2 writes and the credentialed outbound calls, with the Basic-Auth sibling rejecting the same anonymous request as a control."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-1 and were promoted by trusted parent code; you may read them.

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

# Prior records with the same fingerprint

None (first run).

# Your agent identity and execution boundary

- verifier_id: `v3-20-routes-social-js-router-unauthenticated`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v3-20-routes-social-js-router-unauthenticated/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v3-20-routes-social-js-router-unauthenticated/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-1/tools/sandbox.sh v3-20-routes-social-js-router-unauthenticated <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v3-20-routes-social-js-router-unauthenticated/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If your record cites a local result you produced, name it in execution.instructions or observed_result as agents/v3-20-routes-social-js-router-unauthenticated/artifacts/out/check-N.txt (the parent promotes it after you return).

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

Final answer: exactly one JSON object {"decision": ..., "record": {...}} with no surrounding prose and no markdown fence. The record must include "verdict" equal to the decision and keep the fingerprint `routes/social.js:router:unauthenticated-mount-api-social` unless you establish a genuinely different root cause.
