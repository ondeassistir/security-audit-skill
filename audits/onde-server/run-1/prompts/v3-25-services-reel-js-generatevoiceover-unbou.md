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
  "fingerprint": "services/reel.js:generateVoiceOver:unbounded-text-raw-voiceId",
  "title": "Anonymous reel narration spends the operator's ElevenLabs credits on caller text of any length, with voice_id path injection into the ElevenLabs API",
  "description": "POST /api/social/generate-reel and /generate-reel-multi take voice_script and voice_id from an unauthenticated body. generateVoiceOver then sends the whole trimmed script to ElevenLabs text-to-speech with the operator's xi-api-key. ElevenLabs bills per character, and the script has no length cap (only the 15mb body limit). voice_id is interpolated raw into the request path: '../' segments, '?' and '#' let the caller send the same keyed POST (body {text, model_id, voice_settings}) to other api.elevenlabs.io endpoints, such as /v1/sound-generation, or add query parameters. Any voice in the account can be chosen, including custom or cloned voices that /api/social/reel-voices lists anonymously. The synthesized audio is muxed into the reel, uploaded to the public R2 bucket under the operator's social-media/reels/ prefix, and its URL is returned. The result is a free, operator-funded speech service that speaks arbitrary text in the operator's voices and publishes it under the operator's brand.",
  "root_cause": "generateVoiceOver (services/reel.js:336-371) trusts its text and requestedVoiceId arguments. The routes pass voice_script and voice_id straight from req.body (routes/social.js:704/729 and 1162/1197) with no length limit, no voice-id allowlist or format check, and no encodeURIComponent on the path segment.",
  "intended_behavior": "Only an authenticated admin can synthesize narration. The narration text is capped to what fits the reel duration, for example about 2.4 words per second times 90 seconds. voice_id must match the ElevenLabs id format and be one of the account's listed voices, and it is URL-encoded as a single path segment.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "routes/social.js",
      "line": 659,
      "scope": "POST /generate-reel",
      "description": "Anonymous handler on the unguarded /api/social mount (server.js:167). It destructures voice_over, voice_script and voice_id from req.body."
    },
    {
      "kind": "propagation",
      "file": "routes/social.js",
      "line": 704,
      "scope": "POST /generate-reel",
      "description": "voiceText = voice_script.trim(), with no length bound."
    },
    {
      "kind": "propagation",
      "file": "routes/social.js",
      "line": 729,
      "scope": "POST /generate-reel",
      "description": "voiceId: voice_id is passed unvalidated to generateReel."
    },
    {
      "kind": "propagation",
      "file": "services/reel.js",
      "line": 617,
      "scope": "generateReel",
      "description": "generateVoiceOver(voiceText.trim(), voicePath, voiceId)."
    },
    {
      "kind": "propagation",
      "file": "services/reel.js",
      "line": 341,
      "scope": "generateVoiceOver",
      "description": "voiceId = requestedVoiceId || env default, with no validation."
    },
    {
      "kind": "sink",
      "file": "services/reel.js",
      "line": 345,
      "scope": "generateVoiceOver",
      "description": "POST to `https://api.elevenlabs.io/v1/text-to-speech/${voiceId}?output_format=...` with header xi-api-key: ELEVENLABS_API_KEY and body {text}; fetch normalizes dot segments and drops the fragment."
    }
  ],
  "evidence": [
    {
      "file": "services/reel.js",
      "line": 345,
      "description": "Raw template interpolation of voiceId into the URL path."
    },
    {
      "file": "routes/social.js",
      "line": 1162,
      "description": "/generate-reel-multi variant: voice_script is used verbatim, and voice_id is passed at line 1197."
    },
    {
      "file": "routes/social.js",
      "line": 529,
      "description": "/reel-voices lists the account's voice ids, names and preview URLs to anonymous callers, which gives voice_id values to use."
    },
    {
      "file": "services/reel-compose.js",
      "line": 563,
      "description": "The synthesized audio ends up in social-media/reels/{api_football_id}.mp4 in the public R2 bucket; the route returns its video_url."
    },
    {
      "file": "services/reel.js",
      "line": 360,
      "description": "ElevenLabs error detail, including quota state, is echoed back through the route's 500 message."
    }
  ],
  "conditions": [
    {
      "kind": "authentication_level",
      "description": "None: any internet client."
    },
    {
      "kind": "system_configuration",
      "description": "ELEVENLABS_API_KEY is configured on onde-server (required for the admin voice-over feature)."
    },
    {
      "kind": "data_state",
      "description": "The api_football_id exists in matches, and no other reel is rendering at that moment; reels are single-flight, so a concurrent request gets 429."
    },
    {
      "kind": "third_party_dependency",
      "description": "ElevenLabs' own per-request character limit and per-key credit quota cap the cost of one request; they are outside the repository. Each accepted request still spends credits for up to that limit on caller-chosen text."
    }
  ],
  "execution": {
    "attacker_perspective": "Unauthenticated internet client posting JSON to /api/social/generate-reel.",
    "payloads": [
      "POST /api/social/generate-reel {\"api_football_id\":1001,\"audio_id\":\"\",\"duration\":10,\"voice_over\":true,\"voice_script\":\"<101,400 characters of caller text>\"}",
      "POST /api/social/generate-reel {\"api_football_id\":1001,\"voice_over\":true,\"voice_script\":\"Mensagem arbitraria.\",\"voice_id\":\"../../v1/sound-generation#\"}",
      "POST /api/social/generate-reel {\"api_football_id\":1001,\"voice_over\":true,\"voice_script\":\"Mensagem arbitraria.\",\"voice_id\":\"VOICE_ID_FROM_REEL_VOICES?enable_logging=false#\"}"
    ],
    "instructions": [
      "In the parent sandbox (no network), set dummy ELEVENLABS_API_KEY, ANTHROPIC_API_KEY and REEL_ENCODER_URL=http://127.0.0.1:9/compose. Shape the matches.single() row and stub fetch so ElevenLabs and the encoder return 200.",
      "Import server.js and dispatch each payload with empty headers.",
      "For each ElevenLabs fetch, record the raw URL, its WHATWG-resolved form (new URL(url)), whether the operator key header is present, and the JSON text length."
    ],
    "observed_result": "Payload 1: status 200; ElevenLabs POST to /v1/text-to-speech/pNInz6obpgDQGcFmaJgB with the operator key and 101,399 text characters; the job was then posted to the encoder and a public reel video_url returned. Payload 2: the raw URL '/v1/text-to-speech/../../v1/sound-generation#?output_format=...' resolves to https://api.elevenlabs.io/v1/sound-generation, POSTed with the operator key. Payload 3: resolves to /v1/text-to-speech/VOICE_ID_FROM_REEL_VOICES?enable_logging=false, with the caller's query replacing output_format. With voice_over and no script, Claude's output was sent to ElevenLabs."
  },
  "remediation": {
    "strategy": "Require admin authentication for reel generation. Cap narration length to what the reel can hold. Validate voice_id against a strict id format and the account's voice list. Encode it as a single path segment.",
    "code_changes": [
      {
        "file_name": "services/reel.js",
        "fixed_code": "const MAX_NARRATION_CHARS = 1500;\nconst VOICE_ID_RE = /^[A-Za-z0-9]{16,40}$/;\nexport async function generateVoiceOver(text, outputPath, requestedVoiceId) {\n  const apiKey = process.env.ELEVENLABS_API_KEY;\n  if (!apiKey) throw new Error('ELEVENLABS_API_KEY not configured on the server');\n  if (typeof text !== 'string' || !text.trim() || text.length > MAX_NARRATION_CHARS) throw new Error('narration must be 1-1500 characters');\n  const voiceId = requestedVoiceId || process.env.ELEVENLABS_VOICE_ID || DEFAULT_VOICE_ID;\n  if (!VOICE_ID_RE.test(voiceId)) throw new Error('invalid voice id');\n  if (requestedVoiceId && !(await listVoices()).some((v) => v.id === voiceId)) throw new Error('unknown voice id');\n  const resp = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${encodeURIComponent(voiceId)}?output_format=mp3_44100_128`, { /* unchanged */ });\n  // ...\n}"
      },
      {
        "file_name": "routes/social.js",
        "fixed_code": "router.use(['/generate-reel', '/generate-reel-multi', '/reel-voices'], requireBasicAuth);\nif (voice_script !== undefined && (typeof voice_script !== 'string' || voice_script.length > 1500)) {\n  return res.status(400).json({ error: 'voice_script must be at most 1500 characters' });\n}"
      }
    ]
  },
  "severity": {
    "likelihood": {
      "score": "high",
      "reason": "No credentials needed; a single JSON POST does it, and the voice ids are listed by an anonymous route."
    },
    "impact": {
      "score": "medium",
      "reason": "Operator-paid ElevenLabs credits are spent on attacker-chosen text in the operator's voices. A request can be redirected to other paid ElevenLabs POST endpoints, and the attacker's narration is published at an operator-branded public URL. Reel rendering is single-flight, which limits throughput but also means the admin's reel feature is blocked while abuse runs. The key is not disclosed, and the host cannot be changed."
    },
    "overall_severity": "medium"
  },
  "confidence": {
    "score": "high",
    "reason": "The source trace is complete, and the sandboxed dispatch recorded the exact keyed requests. URL resolution was computed with the same WHATWG parser that fetch uses."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-1 and were promoted by trusted parent code; you may read them.

```json
[
  {
    "coverage_id": "routes%2Fsocial.js%23router::routes%2Fsocial.js%23Anthropic%2FElevenLabs%2Fsidecar%20invocations::routes%2Fsocial.js::ATTACK-CLASSES.md%23Feature%20abuse%20and%20data%20leakage",
    "surface": "/api/social caption, reel, image, voice routes",
    "boundary": "operator-owned paid API spend and model output",
    "attack_class": "Feature abuse and data leakage",
    "checks": [
      {
        "agent_id": "h03-social-spend-ai",
        "reviewed_paths": [
          "server.js",
          "routes/social.js"
        ],
        "invariant": "Operator-paid Anthropic generations on /api/social are reachable only by an authenticated admin and are bounded per request (cardinality) and per caller (quota/cache).",
        "method": "local",
        "result": "Through the real server.js middleware chain with no headers: POST /api/social/generate-caption returned 200 and issued one Anthropic messages.create (claude-sonnet-5, max_tokens 500); five identical repeats issued five more paid calls (no cache, no rate limit); POST /api/social/generate-caption-multi with 2000 api_football_ids passed all 2000 ids to .in(), built one prompt from all 2000 returned rows and issued an Anthropic call (max_tokens 700). No auth, quota or array-length bound exists in source; only the 15mb JSON body limit (server.js:90).",
        "artifact": "agents/h03-social-spend-ai/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "h03-social-spend-ai",
        "reviewed_paths": [
          "routes/social.js",
          "services/reel.js",
          "services/reel-compose.js"
        ],
        "invariant": "ElevenLabs text-to-speech (billed per character on the operator key) is only invoked with bounded, operator-intended narration, and voice_id is validated/encoded so it can only select a voice under /v1/text-to-speech/.",
        "method": "local",
        "result": "Anonymous POST /api/social/generate-reel {voice_over:true, voice_script:<101,400 chars>} sent all 101,399 characters to https://api.elevenlabs.io/v1/text-to-speech/<default voice> with the operator xi-api-key, then posted the result to the encoder and returned the public reel video_url (200). voice_id '../../v1/sound-generation#' produced a request URL that WHATWG/fetch resolves to https://api.elevenlabs.io/v1/sound-generation (POST, operator key, caller text); voice_id '<id>?enable_logging=false#' injected query parameters and dropped output_format. With voice_over and no script, Claude output was spoken by ElevenLabs. An unrelated sandbox Wasm-memory warning (undici under the 2 GiB AS limit) did not affect the recorded calls.",
        "artifact": "agents/h03-social-spend-ai/artifacts/out/check-2.txt"
      },
      {
        "agent_id": "h03-social-spend-ai",
        "reviewed_paths": [
          "routes/social.js",
          "services/image-generator.js",
          "image-generator/app.py",
          "image-generator/matchday_summary.py",
          "image-generator/soccer_image_generator.py"
        ],
        "invariant": "Caller-supplied render dimensions for the shared image-generator sidecar are clamped before any pixel buffer is allocated.",
        "method": "source",
        "result": "Anonymous /api/social/summary-preview forwards canvas_width/canvas_height verbatim (routes/social.js:857, services/image-generator.js:315); app.py:354 does int(width), int(height) with no bound; with no background_url, matchday_summary.py:410 calls _create_beautiful_background(size), which allocates Image.new('RGBA', size) (soccer_image_generator.py:437) and draws ~max(size)/10 filled ellipses (line 444), i.e. memory O(w*h) and CPU roughly cubic in the side length, followed by two more full-size buffers (matchday_summary.py:366,386). /template-preview reaches the same unclamped size via app.py:144. Node aborts its wait after 60s but the Flask worker keeps rendering. Python target code cannot run in the sandbox (Flask/pytz absent), so the shared-memory effect is needs_validation.",
        "artifact": null
      },
      {
        "agent_id": "h03-social-spend-ai",
        "reviewed_paths": [
          "routes/page-content.js"
        ],
        "invariant": "Model output that is stored and published (page_content) is produced only by an authorized caller from inputs a lower-trust principal cannot write, and generation cost is gated.",
        "method": "source",
        "result": "POST /generate-page-content and /pre-generate-daily are behind requireApiSecret (lines 450, 479; gate strength is peer-owned); prompt inputs come from matches, leagues, channels_index and teams_map_full rows written by workers/admins, not by any anonymous route in this unit; generation is cached by matches_hash and manually_edited rows are never overwritten. Output is stored without encoding and served publicly by GET /page-content*, but the HTML renderer (Astro site) is outside the repository, so no source-visible rendering sink exists here. No finding for this unit.",
        "artifact": null
      },
      {
        "agent_id": "h03-social-spend-ai",
        "reviewed_paths": [
          "routes/social.js",
          "services/reel.js"
        ],
        "invariant": "Third-party text that enters caption/narration prompts cannot cause a model-driven action or durable write for a different principal.",
        "method": "source",
        "result": "Caption and narration prompts are built from matches rows (API-Football data) plus the requester's own title; the model has no tools, its output is returned only to the requester (/generate-caption*) or spoken into the reel the same requester asked for (/generate-reel*). No cross-principal context, durable model-output write, or model-chosen sink argument exists in these routes, so indirect injection has no boundary to cross here.",
        "artifact": null
      },
      {
        "agent_id": "h03-social-spend-ai",
        "reviewed_paths": [
          "services/reel.js",
          "services/reel-compose.js"
        ],
        "invariant": "The process-wide reel single-flight flag is always released, and caller-controlled temp-dir prefixes cannot make mkdtemp fail.",
        "method": "source",
        "result": "sanitiseReelKey caps keys at 80 characters of [A-Za-z0-9._-] (reel-compose.js:593-597) and the single-reel prefix uses an api_football_id that must match a DB row, so a caller cannot force ENAMETOOLONG. However reelInFlight=true is set before fs.mkdtemp and outside the try/finally (reel.js:596-597, 664-665), so any environmental mkdtemp failure (ENOSPC, EMFILE, EACCES) leaves every later reel request answering 429 until restart; recorded as hardening.",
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

### AI-AND-LLM.md

## Validation rules (apply before reporting ANY finding here)

1. Name the crossed boundary and observable result: attacker, affected principal or shared resource, execution identity, target, and unauthorized or unrequested action or disclosure.
2. For confused-deputy authority claims, prove the tool lacks requester-and-resource authorization and that the attacker cannot perform the same action normally. For action-binding claims, instead prove attacker-controlled content caused an action under the affected principal's authority that the principal did not intentionally request or approve. Valid generic authorization does not establish that intent.
3. For memory or retrieval claims, cite both the attacker-controlled write and the later cross-principal read or privileged decision. A shared record without a reachable consumer is not enough.
4. For action binding, establish the intentional request or normalized approved object, if any, and compare it with the object the handler uses. Confirm a locally observable unrequested action, mutation, duplicate, or authority change without extending the test into harmful execution. For schema disagreement, compare the normalized validated object with the handler's object.
5. For MCP identity claims, verify the authenticated connection, request correlation, tool namespace, and effective credential. Mark `needs_validation` if external server identity or deployment routing is required.
6. Return `confirmed` findings only with a complete source trace and meaningful result. Return `needs_validation` for a specific unresolved boundary fact and state the bounded local or owner-observed check needed to resolve it.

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

- verifier_id: `v3-25-services-reel-js-generatevoiceover-unbou`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v3-25-services-reel-js-generatevoiceover-unbou/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v3-25-services-reel-js-generatevoiceover-unbou/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-1/tools/sandbox.sh v3-25-services-reel-js-generatevoiceover-unbou <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v3-25-services-reel-js-generatevoiceover-unbou/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If your record cites a local result you produced, name it in execution.instructions or observed_result as agents/v3-25-services-reel-js-generatevoiceover-unbou/artifacts/out/check-N.txt (the parent promotes it after you return).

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

Final answer: exactly one JSON object {"decision": ..., "record": {...}} with no surrounding prose and no markdown fence. The record must include "verdict" equal to the decision and keep the fingerprint `services/reel.js:generateVoiceOver:unbounded-text-raw-voiceId` unless you establish a genuinely different root cause.
