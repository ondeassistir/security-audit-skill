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
  "fingerprint": "services/reel.js:generateVoiceOver:unbounded-text-raw-voiceId",
  "title": "Anonymous reel narration spends the operator's ElevenLabs credits on caller text of any length, and a raw voice_id lets the caller redirect the keyed request to other ElevenLabs API paths",
  "description": "POST /api/social/generate-reel and POST /api/social/generate-reel-multi are mounted with no authentication (server.js:167; routes/social.js has no router-level middleware). Both take voice_script and voice_id from the request body. When voice_over is true and voice_script is not blank, the trimmed script is passed unchanged to generateVoiceOver. That function POSTs it to ElevenLabs text-to-speech with the operator's xi-api-key header. ElevenLabs bills text-to-speech per character, and the only bound on the script in source is the 15mb JSON body limit (server.js:90). voice_id is placed raw into the URL path by template interpolation. Fetch resolves the URL with the WHATWG parser, so '../' segments move the request to another path under api.elevenlabs.io, '?' adds caller-chosen query parameters, and a trailing '#' turns the code's own '?output_format=...' into a fragment that is never sent. The caller therefore sends a keyed POST with body {text, model_id, voice_settings} to an api.elevenlabs.io path of their choosing, for example /v1/sound-generation. The host cannot be changed. GET /api/social/reel-voices lists the account's voice ids to anonymous callers, so any of the account's voices, including custom ones, can be chosen. If ElevenLabs returns 200, the audio is sent to the encoder, muxed into the reel and uploaded to the public R2 bucket under social-media/reels/ (or social-media/reels/multi/), and the route returns the public video_url. When ElevenLabs refuses a request, its error detail, including quota messages, is echoed in the route's 500 response.",
  "root_cause": "generateVoiceOver (services/reel.js:336-371) trusts both its text and requestedVoiceId arguments. It interpolates voiceId into `https://api.elevenlabs.io/v1/text-to-speech/${voiceId}?output_format=...` with no format check, no allowlist and no encodeURIComponent. The anonymous routes pass voice_script.trim() and voice_id straight from req.body (routes/social.js:704 and 729 for /generate-reel; 1162 and 1197 for /generate-reel-multi) with no length cap and no voice-id validation. No authentication guards the /api/social mount.",
  "intended_behavior": "Only an authenticated admin can start a reel render that synthesizes narration. Narration text is capped to what fits the reel's runtime, for example a fixed character limit derived from the maximum clip length. voice_id must match ElevenLabs' id format and be one of the account's listed voices, and it is URL-encoded as a single path segment so it can only select a voice under /v1/text-to-speech/.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "routes/social.js",
      "line": 659,
      "scope": "POST /api/social/generate-reel",
      "description": "Anonymous handler on the unguarded /api/social mount (server.js:167). It destructures voice_over, voice_script and voice_id from req.body. The only checks are api_football_id present and matching a matches row, duration between 3 and 60 seconds, and no reel currently in flight."
    },
    {
      "kind": "propagation",
      "file": "routes/social.js",
      "line": 704,
      "scope": "POST /api/social/generate-reel",
      "description": "voiceText = voice_script.trim(), with no length bound and no type check beyond optional-chained trim."
    },
    {
      "kind": "propagation",
      "file": "routes/social.js",
      "line": 729,
      "scope": "POST /api/social/generate-reel",
      "description": "voiceId: voice_id is passed unvalidated into generateReel."
    },
    {
      "kind": "propagation",
      "file": "services/reel.js",
      "line": 617,
      "scope": "generateReel",
      "description": "generateVoiceOver(voiceText.trim(), voicePath, voiceId) is called whenever the text is not blank."
    },
    {
      "kind": "propagation",
      "file": "services/reel.js",
      "line": 341,
      "scope": "generateVoiceOver",
      "description": "voiceId = requestedVoiceId || ELEVENLABS_VOICE_ID || DEFAULT_VOICE_ID, with no format check or allowlist."
    },
    {
      "kind": "sink",
      "file": "services/reel.js",
      "line": 345,
      "scope": "generateVoiceOver",
      "description": "Keyed POST to `https://api.elevenlabs.io/v1/text-to-speech/${voiceId}?output_format=mp3_44100_128`, with header xi-api-key = ELEVENLABS_API_KEY and the caller's full text in the JSON body. The WHATWG URL parsing used by fetch removes dot segments, and the fragment is not sent."
    }
  ],
  "evidence": [
    {
      "file": "services/reel.js",
      "line": 345,
      "description": "voiceId is interpolated into the URL path as raw template text, with no encodeURIComponent."
    },
    {
      "file": "server.js",
      "line": 167,
      "description": "app.use('/api/social', socialRouter) is mounted with no auth middleware, unlike the Basic-Auth mounts nearby (for example server.js:161 and 169)."
    },
    {
      "file": "server.js",
      "line": 90,
      "description": "The only size control on the script is express.json({ limit: '15mb' })."
    },
    {
      "file": "routes/social.js",
      "line": 1162,
      "description": "/generate-reel-multi takes voiceText = voice_script.trim() the same way, and passes voice_id unvalidated at line 1197 into generateMultiReel, which calls generateVoiceOver."
    },
    {
      "file": "routes/social.js",
      "line": 529,
      "description": "GET /reel-voices returns listVoices() (voice id, name and preview_url for every voice in the account) to anonymous callers."
    },
    {
      "file": "services/reel-compose.js",
      "line": 563,
      "description": "The single-reel output is uploaded to social-media/reels/{apiFootballId}.mp4 in the public R2 bucket (multi reels go to social-media/reels/multi/{key}.mp4 at line 686). The route returns the resulting video_url."
    },
    {
      "file": "services/reel.js",
      "line": 360,
      "description": "ElevenLabs error detail, including quota messages, becomes the thrown message, which the route echoes in its 500 response."
    }
  ],
  "conditions": [
    {
      "kind": "authentication_level",
      "description": "None: any internet client that can reach onde-server."
    },
    {
      "kind": "system_configuration",
      "description": "ELEVENLABS_API_KEY is configured on onde-server, as the admin voice-over feature requires."
    },
    {
      "kind": "data_state",
      "description": "For /generate-reel, api_football_id must exist in matches. For /generate-reel-multi, every supplied api_football_id must exist, or only slide_urls are supplied. No other reel can be rendering at that moment: renders are single-flight, so a concurrent request gets 429."
    },
    {
      "kind": "third_party_dependency",
      "description": "ElevenLabs' own per-request character limit, per-key credit quota and per-endpoint request validation are outside the repository. They cap what one request can spend, and they decide whether a redirected path such as /v1/sound-generation accepts the {text, model_id, voice_settings} body. Each request ElevenLabs accepts spends operator credits on caller-chosen text."
    }
  ],
  "execution": {
    "attacker_perspective": "Unauthenticated internet client sending JSON POSTs to /api/social/generate-reel or /api/social/generate-reel-multi with no headers.",
    "payloads": [
      "POST /api/social/generate-reel {\"api_football_id\":2002,\"audio_id\":\"\",\"duration\":10,\"voice_over\":true,\"voice_script\":\"<51,000 characters of caller text>\"}",
      "POST /api/social/generate-reel {\"api_football_id\":2002,\"audio_id\":\"\",\"duration\":10,\"voice_over\":true,\"voice_script\":\"Ola.\",\"voice_id\":\"../../v1/sound-generation#\"}",
      "POST /api/social/generate-reel {\"api_football_id\":2002,\"audio_id\":\"\",\"duration\":10,\"voice_over\":true,\"voice_script\":\"Ola.\",\"voice_id\":\"abc?enable_logging=false#\"}",
      "POST /api/social/generate-reel-multi {\"api_football_ids\":[2002,2003],\"audio_id\":\"\",\"slide_duration\":3,\"voice_over\":true,\"voice_script\":\"<51,000 characters of caller text>\",\"voice_id\":\"../../v1/sound-generation#\"}"
    ],
    "instructions": [
      "In the parent sandbox (no network, read-only target), set dummy ELEVENLABS_API_KEY and ANTHROPIC_API_KEY and REEL_ENCODER_URL=http://127.0.0.1:9/compose. Shape the matches .single() and .in() results to return dummy rows 2002 and 2003, and stub fetch so ElevenLabs and the encoder answer 200.",
      "Import the real server.js and dispatch each payload through globalThis.__expressApps[0].dispatch with empty headers.",
      "For each ElevenLabs fetch, record the raw URL, the URL as normalized by Node's native WHATWG Request constructor (new Request(url).url), whether the operator xi-api-key header is attached, and the character length of the JSON text field. Count the encoder posts. The output is in agents/v3-25-services-reel-js-generatevoiceover-unbou/artifacts/out/check-1.txt."
    ],
    "observed_result": "(agents/v3-25-services-reel-js-generatevoiceover-unbou/artifacts/out/check-1.txt)\n\nPayload 1: status 200. One POST to https://api.elevenlabs.io/v1/text-to-speech/pNInz6obpgDQGcFmaJgB?output_format=mp3_44100_128 carried the operator key and all 50,999 trimmed characters. One encoder post followed, and the public video_url was returned.\n\nPayload 2: status 200. The raw URL .../v1/text-to-speech/../../v1/sound-generation#?output_format=mp3_44100_128 was normalized by native Request to https://api.elevenlabs.io/v1/sound-generation; the fragment is not sent. It was POSTed with the operator key and the caller's text.\n\nPayload 3: the effective request was /v1/text-to-speech/abc?enable_logging=false, with output_format pushed into the unsent fragment.\n\nPayload 4: /generate-reel-multi sent 50,999 characters with the operator key to the normalized /v1/sound-generation URL, and returned 200 with a video_url.\n\nWhat ElevenLabs actually does with these requests was not observed, because it is an external service."
  },
  "remediation": {
    "strategy": "Require admin authentication for every reel, voice-listing and other paid route under /api/social. Cap narration length to what the reel can hold. Validate voice_id against a strict id format and the account's voice list, and URL-encode it as a single path segment. Do not echo raw ElevenLabs error details to callers.",
    "code_changes": [
      {
        "file_name": "services/reel.js",
        "fixed_code": "const MAX_NARRATION_CHARS = 1500;\nconst VOICE_ID_RE = /^[A-Za-z0-9]{16,40}$/;\nexport async function generateVoiceOver(text, outputPath, requestedVoiceId) {\n  const apiKey = process.env.ELEVENLABS_API_KEY;\n  if (!apiKey) throw new Error('ELEVENLABS_API_KEY not configured on the server');\n  if (typeof text !== 'string' || !text.trim() || text.length > MAX_NARRATION_CHARS) throw new Error('narration must be 1-1500 characters');\n  const voiceId = requestedVoiceId || process.env.ELEVENLABS_VOICE_ID || DEFAULT_VOICE_ID;\n  if (typeof voiceId !== 'string' || !VOICE_ID_RE.test(voiceId)) throw new Error('invalid voice id');\n  if (requestedVoiceId && !(await listVoices()).some((v) => v.id === voiceId)) throw new Error('unknown voice id');\n  const resp = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${encodeURIComponent(voiceId)}?output_format=mp3_44100_128`, { /* unchanged */ });\n  // ...\n}"
      },
      {
        "file_name": "routes/social.js",
        "fixed_code": "router.use(['/generate-reel', '/generate-reel-multi', '/reel-voices'], requireBasicAuth);\n// in both reel handlers, before any paid call:\nif (voice_script !== undefined && (typeof voice_script !== 'string' || voice_script.length > 1500)) {\n  return res.status(400).json({ error: 'voice_script must be a string of at most 1500 characters' });\n}\nif (voice_id !== undefined && (typeof voice_id !== 'string' || !/^[A-Za-z0-9]{16,40}$/.test(voice_id))) {\n  return res.status(400).json({ error: 'invalid voice_id' });\n}"
      }
    ]
  },
  "severity": {
    "likelihood": {
      "score": "high",
      "reason": "No credentials are needed. One JSON POST does it, and an anonymous route lists the voice ids. The only friction is a valid api_football_id and the single-flight lock."
    },
    "impact": {
      "score": "medium",
      "reason": "Operator-paid ElevenLabs credits are spent on attacker-chosen text in the account's voices, up to ElevenLabs' own per-request limit and per-key quota. The keyed POST can be redirected to other api.elevenlabs.io paths, though whether those accept the fixed body is an ElevenLabs fact. The resulting narration is published at an operator-branded public R2 URL. Because rendering is single-flight, the admin reel feature is unavailable while abuse runs. The key is not disclosed, and the host cannot be changed."
    },
    "overall_severity": "medium"
  },
  "confidence": {
    "score": "high",
    "reason": "The source trace is complete and every cited line was checked at commit e794c3a. An independent sandboxed dispatch through the real server.js recorded the keyed ElevenLabs requests on both routes, and Node's native Request constructor confirmed the dot-segment normalization. Only ElevenLabs' server-side behavior is unobserved, and it does not change the source defect."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-1 and were promoted by trusted parent code; you may read them and the harness sources in the named agents' scratch directories, but you must not write there.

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
      },
      {
        "agent_id": "v3-01-image-generator-app-py-preview-unbounded",
        "reviewed_paths": [
          "image-generator/app.py",
          "image-generator/matchday_summary.py",
          "image-generator/soccer_image_generator.py",
          "routes/social.js",
          "server.js",
          "services/image-generator.js",
          "services/reel.js"
        ],
        "invariant": "Phase 3 independent verification of image-generator/app.py:preview:unbounded-canvas-size",
        "method": "source",
        "result": "needs_validation: The real growth of memory and CPU for render_preview at increasing caller sizes was not observed. Python target code cannot run through the approved sandbox runner, which runs only Node and lacks Flask/pytz. Running it on the host outside the runner is prohibited.; Whether the Node /summary-preview route forwards the size cannot be observed end to end either. postToFlask requires the module-private imageGeneratorReady flag, which is set only after a real sidecar answers /health. The runner disables the sidecar (DISABLE_IMAGE_GENERATOR=true), and spawning it would execute target Python outside the approved controls.; The shared impact depends on deployment facts outside the repository: the memory limit of the Coolify onde-server container (the Dockerfile sets none), whether the Node process and the Python child share one cgroup and OOM domain, which process the kernel OOM killer chooses, and Coolify's restart behaviour. Recovery inside the source is limited: services/image-generator.js restarts the sidecar at most 5 times per 60 s and then gives up.",
        "artifact": null
      },
      {
        "agent_id": "v3-19-routes-social-js-anthropic-generation-an",
        "reviewed_paths": [
          "middleware/auth.js",
          "routes/social.js",
          "server.js"
        ],
        "invariant": "Phase 3 independent verification of routes/social.js:anthropic-generation:anonymous-unmetered-spend",
        "method": "source",
        "result": "confirmed: Through the real server.js middleware chain with no auth headers: /generate-caption returned 200 and made 1 Anthropic call (claude-sonnet-5, max_tokens 500). /generate-caption-multi with 2000 ids returned 200; all 2000 ids were passed to .in(), 2000 matches were echoed back, and it made 1 Anthropic call (max_tokens 700) built from all returned rows. Five identical repeats made 5 more Anthropic calls. A request from a different IP was also served. No 401 or 429 occurred at any point (agents/v3-19-routes-social-js-anthropic-generation-an/artifacts/out/check-1.txt).",
        "artifact": null
      },
      {
        "agent_id": "v3-19-routes-social-js-anthropic-generation-an",
        "reviewed_paths": [
          "middleware/auth.js",
          "routes/social.js",
          "server.js"
        ],
        "invariant": "Phase 3 independent local reproduction for routes/social.js:anthropic-generation:anonymous-unmetered-spend",
        "method": "local",
        "result": "confirmed: Through the real server.js middleware chain with no auth headers: /generate-caption returned 200 and made 1 Anthropic call (claude-sonnet-5, max_tokens 500). /generate-caption-multi with 2000 ids returned 200; all 2000 ids were passed to .in(), 2000 matches were echoed back, and it made 1 Anthropic call (max_tokens 700) built from all returned rows. Five identical repeats made 5 more Anthropic calls. A request from a different IP was also served. No 401 or 429 occurred at any point (agents/v3-19-routes-social-js-anthropic-generation-an/artifacts/out/check-1.txt).",
        "artifact": "agents/v3-19-routes-social-js-anthropic-generation-an/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "v3-25-services-reel-js-generatevoiceover-unbou",
        "reviewed_paths": [
          "routes/social.js",
          "server.js",
          "services/reel-compose.js",
          "services/reel.js"
        ],
        "invariant": "Phase 3 independent verification of services/reel.js:generateVoiceOver:unbounded-text-raw-voiceId",
        "method": "source",
        "result": "confirmed: (agents/v3-25-services-reel-js-generatevoiceover-unbou/artifacts/out/check-1.txt)\n\nPayload 1: status 200. One POST to https://api.elevenlabs.io/v1/text-to-speech/pNInz6obpgDQGcFmaJgB?output_format=mp3_44100_128 carried the operator key and all 50,999 trimmed characters. One encoder post followed, and the public video_url was returned.\n\nPayload 2: status 200. The raw URL .../v1/text-to-speech/../../v1/sound-generation#?output_format=mp3_44100_128 was normalized by native Request to https://api.elevenlabs.io/v1/sound-generation; the fragment is not sent. It was POSTed with the operator key and the caller's text.\n\nPayload 3: the effective request was /v1/text-to-speech/abc?enable_logging=false, with output_format pushed into the unsent fragment.\n\nPayload 4: /generate-reel-multi sent 50,999 characters with the operator key to the normalized /v1/sound-generation URL, and returned 200 with a video_url.\n\nWhat ElevenLabs actually does with these requests was not observed, because it is an external service.",
        "artifact": null
      },
      {
        "agent_id": "v3-25-services-reel-js-generatevoiceover-unbou",
        "reviewed_paths": [
          "routes/social.js",
          "server.js",
          "services/reel-compose.js",
          "services/reel.js"
        ],
        "invariant": "Phase 3 independent local reproduction for services/reel.js:generateVoiceOver:unbounded-text-raw-voiceId",
        "method": "local",
        "result": "confirmed: (agents/v3-25-services-reel-js-generatevoiceover-unbou/artifacts/out/check-1.txt)\n\nPayload 1: status 200. One POST to https://api.elevenlabs.io/v1/text-to-speech/pNInz6obpgDQGcFmaJgB?output_format=mp3_44100_128 carried the operator key and all 50,999 trimmed characters. One encoder post followed, and the public video_url was returned.\n\nPayload 2: status 200. The raw URL .../v1/text-to-speech/../../v1/sound-generation#?output_format=mp3_44100_128 was normalized by native Request to https://api.elevenlabs.io/v1/sound-generation; the fragment is not sent. It was POSTed with the operator key and the caller's text.\n\nPayload 3: the effective request was /v1/text-to-speech/abc?enable_logging=false, with output_format pushed into the unsent fragment.\n\nPayload 4: /generate-reel-multi sent 50,999 characters with the operator key to the normalized /v1/sound-generation URL, and returned 200 with a video_url.\n\nWhat ElevenLabs actually does with these requests was not observed, because it is an external service.",
        "artifact": "agents/v3-25-services-reel-js-generatevoiceover-unbou/artifacts/out/check-1.txt"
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

# Your agent identity and execution boundary

- verifier_id: `v5-25-services-reel-js-generatevoiceover-unbou`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-25-services-reel-js-generatevoiceover-unbou/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-25-services-reel-js-generatevoiceover-unbou/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-1/tools/sandbox.sh v5-25-services-reel-js-generatevoiceover-unbou <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v5-25-services-reel-js-generatevoiceover-unbou/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If a replacement record cites a local result you produced, name it as agents/v5-25-services-reel-js-generatevoiceover-unbou/artifacts/out/check-N.txt (the parent promotes it after you return).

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

Final answer: exactly one JSON object with no surrounding prose and no markdown fence — either {"decision":"verified","fingerprint":"services/reel.js:generateVoiceOver:unbounded-text-raw-voiceId"} when every required check passes, or {"decision":"replace","reason":"...","record":{...}} with a complete corrected record. In the reason, state whether the change is material (verdict promotion, root cause, trace, execution input or observed result, demonstrated impact, or severity) or only non-material wording/line corrections. A replacement trace must be a single chain: first entry kind entrypoint, last kind sink, every other entry propagation.
