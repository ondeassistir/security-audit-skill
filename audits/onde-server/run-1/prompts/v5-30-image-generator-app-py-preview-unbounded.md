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

# This is a proposed MATERIAL replacement

An earlier Phase 5 verifier (v5-01-image-generator-app-py-preview-unbounded) proposed the record below as a material replacement. Reason given: Treat this as material. The verdict, fingerprint, root cause, trace, impact framing and severity are unchanged, but the change adds a new local observed result and removes a blocker. Every cited source location was rechecked at e794c3a and matches: server.js:167 and :90, routes/social.js:832-858, services/image-generator.js:26/174-175/315/351, image-generator/app.py:144/354/386, matchday_summary.py:366/385/386/410 (MatchdaySummaryGenerator extends EnhancedSoccerImageGenerator), and soccer_image_generator.py:437/444/460/471. The ellipse count max(size)//10 and the cubic fill cost are correct. Flask>=3.1 app.run is threaded by default. previewImage does not forward a canvas size. Blocker 2 was not decisive: it could be answered locally without running any Python. In the parent sandbox, the harness replaced child_process.spawn with an inert stand-in and the fetch stub answered /health, so the real startImageGenerator/waitForFlask set the ready flag. Anonymous POST /api/social/summary-preview, dispatched through the real server.js chain, returned 200 with no Supabase call. The sidecar request body carried canvas_width/canvas_height 8000/8000 (numbers) and '20000'/'20000' (strings) unchanged, with background_url null (agents/v5-01-image-generator-app-py-preview-unbounded/artifacts/out/check-1.txt). The replacement removes that blocker, adds the result as evidence, and drops the now-done Node step from the local plan. Blockers 1 and 3 remain decisive, so the verdict stays needs_validation.

Flagged material changes: claimed_root_cause changed

You are the new independent verifier the contract requires: recheck the current source and independently reproduce any decisive local result it cites (write your own harness in your scratch; you may read the proposer's harness and artifact but must not rely on them). Return verified only if the replacement is correct as written.

# Final record under review (verdict: needs_validation)

```json
{
  "verdict": "needs_validation",
  "fingerprint": "image-generator/app.py:preview:unbounded-canvas-size",
  "title": "Anonymous /api/social/summary-preview passes unbounded canvas dimensions to the shared Pillow sidecar",
  "description": "POST /api/social/summary-preview has no authentication: server.js:167 mounts socialRouter with no middleware. A caller can supply a non-empty matches[] array, which skips the database lookup, along with canvas_width and canvas_height. Node forwards both values unchanged to the in-container Flask sidecar at /preview-summary; the only Node check is that both are truthy. This forwarding was observed locally through the real middleware chain. With no auth headers, the request returned 200, made no database call, and sent canvas_width/canvas_height 8000/8000, and '20000'/'20000' as strings, verbatim to the sidecar (agents/v5-01-image-generator-app-py-preview-unbounded/artifacts/out/check-1.txt). Flask int()-casts the values with no upper bound and passes the size to MatchdaySummaryGenerator.render_preview. With no background_url, the base canvas comes from _create_beautiful_background(size). That function allocates Image.new('RGBA', size), draws about max(w,h)/10 filled ellipses at full canvas scale, so CPU grows roughly with the cube of the side length, then allocates a second full-size RGBA pattern buffer and composites the two. _render_page then allocates a full-size RGBA overlay, alpha-composites again and allocates a full-size RGB final buffer. Several w*h*4-byte buffers are alive at once: for 8000x8000 each RGBA buffer is about 256 MB. Node's 60 s AbortController only ends Node's wait. The Flask worker keeps rendering, and app.run uses Flask's default threaded server, so concurrent renders pile up. Possible shared effects: memory exhaustion or CPU monopolisation of the sidecar that also serves the admin's card and reel rendering, and an OOM kill that could reach the Node API in the same container. These depend on deployment memory limits and OOM topology that the source does not show. Corrections to the hunter's wording: /template-preview does not reach the unclamped size. previewImage (services/image-generator.js:351-359) does not forward canvas_width/canvas_height, and neither does /image/preview, which sits behind Basic Auth. The unclamped size at app.py:144 is reachable only by a direct request to the sidecar port, which binds 0.0.0.0:5001 and is a separate network-reachability fact. The 512 MB comment in services/reel.js describes the legacy Render instance, not the current Coolify container.",
  "claimed_root_cause": "No upper bound or type check is applied to canvas_width/canvas_height anywhere on the summary-preview path: routes/social.js:832-858, services/image-generator.js:315 and image-generator/app.py:354. The caller-chosen size goes straight into Image.new and the ellipse loop in soccer_image_generator.py:437-460, and into the overlay and final buffers in matchday_summary.py:366 and :386. app.py:144 has the same unclamped pattern for /preview, but no Node route forwards a size to it.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "routes/social.js",
      "line": 832,
      "scope": "POST /api/social/summary-preview",
      "description": "Anonymous handler (server.js:167 mounts socialRouter with no middleware). A non-empty req.body.matches is used as-is with no DB lookup. canvas_width and canvas_height are destructured from req.body with no validation and passed to previewSummary at line 857."
    },
    {
      "kind": "propagation",
      "file": "services/image-generator.js",
      "line": 315,
      "scope": "previewSummary",
      "description": "Forwards canvas_width/canvas_height verbatim to the Flask /preview-summary endpoint whenever both are truthy. postToFlask (line 175) aborts only Node's fetch after GENERATE_TIMEOUT_MS."
    },
    {
      "kind": "propagation",
      "file": "image-generator/app.py",
      "line": 354,
      "scope": "preview_summary",
      "description": "size = (int(width), int(height)) if width and height else None; no clamp. The size is passed to summary_generator.render_preview with background=body.get('background_url') or None."
    },
    {
      "kind": "propagation",
      "file": "image-generator/matchday_summary.py",
      "line": 410,
      "scope": "_summary_canvas",
      "description": "_open_template(None) returns None, so this returns self._create_beautiful_background(size).convert('RGBA') at the caller's size."
    },
    {
      "kind": "sink",
      "file": "image-generator/soccer_image_generator.py",
      "line": 437,
      "scope": "_create_beautiful_background",
      "description": "Image.new('RGBA', size) allocates w*h*4 bytes. The loop at line 444 draws max(size)//10 filled ellipses at full scale, a second full-size RGBA pattern buffer is allocated at line 460, and the two are alpha-composited."
    }
  ],
  "evidence": [
    {
      "file": "routes/social.js",
      "line": 857,
      "description": "Local check agents/v5-01-image-generator-app-py-preview-unbounded/artifacts/out/check-1.txt, run through the parent sandbox. child_process.spawn was replaced by an inert stand-in, so no Python ran, and the fetch stub answered /health. The real startImageGenerator/waitForFlask then set the ready flag. Anonymous POST /api/social/summary-preview, dispatched through the real server.js middleware with no headers and {matches:[{dummy}], canvas_width:8000, canvas_height:8000}, returned 200 with no Supabase call. The body sent to http://127.0.0.1:5001/preview-summary carried canvas_width=8000, canvas_height=8000 and background_url=null. String values '20000'/'20000' were also forwarded unchanged."
    },
    {
      "file": "image-generator/matchday_summary.py",
      "line": 366,
      "description": "_render_page allocates a further full-size RGBA overlay. Line 385 alpha-composites it and line 386 allocates a full-size RGB final buffer, so several caller-sized buffers are alive at once."
    },
    {
      "file": "services/image-generator.js",
      "line": 26,
      "description": "GENERATE_TIMEOUT_MS = 60_000 is used only by Node's AbortController (lines 174-175). Nothing cancels the running Python render."
    },
    {
      "file": "image-generator/app.py",
      "line": 386,
      "description": "app.run(host='0.0.0.0', port=port, debug=False) uses the Flask development server, which is threaded by default (Flask>=3.1 per requirements), so concurrent oversized renders run in parallel in one process."
    },
    {
      "file": "server.js",
      "line": 90,
      "description": "Only upstream bound is the 15 MB express.json body limit. It does not limit the numeric canvas size, and there is no route-level auth or rate limit on /api/social."
    },
    {
      "file": "services/image-generator.js",
      "line": 351,
      "description": "previewImage (used by /api/social/template-preview and Basic-Auth /image/preview) does not forward canvas_width/canvas_height, so the unclamped size at app.py:144 is not reachable through Node. Only a direct request to the sidecar port could reach it. This narrows the hunter's sibling-path claim."
    },
    {
      "file": "services/reel.js",
      "line": 15,
      "description": "Source comment says the 512 MB instance hosting both Node and the Python generator is Render's (legacy render.yaml). The current Coolify container's memory limit is not visible in the repo (Dockerfile sets none)."
    }
  ],
  "blockers": [
    "The real growth of memory and CPU for render_preview at increasing caller sizes was not observed. Python target code cannot run through the approved sandbox runner, which runs only Node and lacks Flask/pytz. Running it on the host outside the runner is prohibited.",
    "The shared impact depends on deployment facts outside the repository: the memory limit of the Coolify onde-server container (the Dockerfile sets none), whether the Node process and the Python child share one cgroup and OOM domain, which process the kernel OOM killer chooses, and Coolify's restart behaviour. Recovery inside the source is limited: services/image-generator.js restarts the sidecar at most 5 times per 60 s and then gives up."
  ],
  "validation_plan": {
    "local": "In an isolated sandbox with no network, a read-only target, Python 3, Pillow>=11 and pytz installed, ulimit -v 2 GiB and a 60 s CPU limit: import image-generator/matchday_summary.py and call MatchdaySummaryGenerator().render_preview([one dummy match dict], '<tmp>/out.jpg', is_vertical=False, layout={}, size=(n, n), background=None) for n = 1000, 2000, 4000. Record peak RSS (resource.getrusage ru_maxrss) and wall time for each, and stop once the growth trend (memory roughly 4 bytes x n^2 x number of live buffers, CPU superlinear) is clear. Do not go beyond 4000. The Node side, verbatim forwarding of the anonymous route, is already observed in agents/v5-01-image-generator-app-py-preview-unbounded/artifacts/out/check-1.txt.",
    "deployment": "The owner reads the onde-server Coolify service's configured memory limit and confirms whether the Node process and the /opt/venv/bin/python3 app.py child share that one container cgroup. In staging only, the owner sends one /api/social/summary-preview request with a single dummy match, no background_url, and canvas_width=canvas_height=3000. They watch the sidecar's RSS (for example with docker stats or /proc/<pid>/status VmHWM) and its render time, and abort before the container approaches its limit. They also confirm that no reverse proxy or WAF in front of port 3000 requires authentication or rate-limits /api/social/*."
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
      },
      {
        "agent_id": "v5-19-routes-social-js-anthropic-generation-an",
        "reviewed_paths": [
          "middleware/auth.js",
          "routes/social.js",
          "server.js"
        ],
        "invariant": "Phase 5 independent record verification of routes/social.js:anthropic-generation:anonymous-unmetered-spend",
        "method": "source",
        "result": "verified: verified. record checks passed",
        "artifact": null
      },
      {
        "agent_id": "v5-01-image-generator-app-py-preview-unbounded",
        "reviewed_paths": [
          "image-generator/app.py",
          "image-generator/matchday_summary.py",
          "image-generator/soccer_image_generator.py",
          "routes/social.js",
          "server.js",
          "services/image-generator.js",
          "services/reel.js"
        ],
        "invariant": "Phase 5 independent record verification of image-generator/app.py:preview:unbounded-canvas-size",
        "method": "source",
        "result": "replace: pending_material. Treat this as material. The verdict, fingerprint, root cause, trace, impact framing and severity are unchanged, but the change adds a new local observed result and removes a blocker. Every cited source location was rechecked at e794c3a and matches: server.js:167 and :90, routes/social.js:832-858, services/image-generator.js:26/174-175/315/351, image-generator/app.py:144/354/386, matchday_summary.py:366/385/386/410 (MatchdaySummaryGenerator extends EnhancedSoccerImageGenerator), and soccer_image_generator.py:437/444/460/471. The ellipse count max(size)//10 and the cubic fill cost are correct. Flask>=3.1 app.run is threaded by default. previewImage does not forward a canvas size. Blocker 2 was not decisive: it could be answered locally without running any Python. In the parent sandbox, the harness replaced child_process.spawn with an inert stand-in and the fetch stub answered /health, so the real startImageGenerator/waitForFlask set the ready flag. Anonymous POST /api/social/summary-preview, dispatched through the real server.js chain, returned 200 with no Supabase call. The sidecar request body carried canvas_width/canvas_height 8000/8000 (numbers) and '20000'/'20000' (strings) unchanged, with background_url null (agents/v5-01-image-generator-app-py-preview-unbounded/artifacts/out/check-1.txt). The replacement removes that blocker, adds the result as evidence, and drops the now-done Node step from the local plan. Blockers 1 and 3 remain decisive, so the verdict stays needs_validation.",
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

# Your agent identity and execution boundary

- verifier_id: `v5-30-image-generator-app-py-preview-unbounded`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-30-image-generator-app-py-preview-unbounded/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-30-image-generator-app-py-preview-unbounded/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-1/tools/sandbox.sh v5-30-image-generator-app-py-preview-unbounded <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v5-30-image-generator-app-py-preview-unbounded/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If a replacement record cites a local result you produced, name it as agents/v5-30-image-generator-app-py-preview-unbounded/artifacts/out/check-N.txt (the parent promotes it after you return).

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
