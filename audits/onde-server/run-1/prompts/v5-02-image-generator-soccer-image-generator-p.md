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

# Final record under review (verdict: needs_validation)

```json
{
  "verdict": "needs_validation",
  "fingerprint": "image-generator/soccer_image_generator.py:_open_template:caller-background-path-or-url",
  "title": "Anonymous background_url on /api/social/template-preview and /summary-preview reaches the sidecar's _open_template, which opens any local path and fetches any http(s) URL",
  "description": "POST /api/social/template-preview and POST /api/social/summary-preview need no authentication (routes/social.js has no middleware, and server.js:167 mounts it bare). Both take background_url from the request body and pass it, unchanged, through previewImage/previewSummary to the Python sidecar's /preview and /preview-summary. The sidecar uses that value as the template (app.py:148/187 and app.py:364, which reaches matchday_summary.py:408) and calls EnhancedSoccerImageGenerator._open_template on it. For an http(s) value, _open_template calls requests.get(tpl, timeout=15). There is no host allowlist and no redirect restriction. The whole response is held in memory and cached in template_cache, then decoded as an image. For any other value it calls os.path.exists and then Image.open(tpl), as the container's root user (the Dockerfile has no USER line). From source, the expected effects are: (1) A readable image-format file anywhere on the server is composited into the JPEG returned to the caller. (2) An image-typed response from an internal HTTP endpoint is read back the same way. (3) Any other internal URL is hit blind: download and decode errors are swallowed and the card falls back to a generated background. (4) The local-path branch is a file-existence oracle. An existing non-image file or a directory raises an exception that _open_template does not catch, and app.py:201-203 returns str(e), for example \"cannot identify image file '<path>'\". Node relays that text as a 502 (routes/social.js:641, 871). A missing path renders normally with a 200. A local sandbox check (check-1) observed the Node half for both routes: verbatim forwarding of local-path and internal-URL values, and relay of a sidecar error string. The Python half has not been observed locally.",
  "claimed_root_cause": "Neither routes/social.js nor services/image-generator.js nor image-generator/app.py validates background_url. EnhancedSoccerImageGenerator._open_template (soccer_image_generator.py:211-238) fetches any string starting with http:// or https:// and treats every other string as a filesystem path to open. It should accept only bundled files under image-generator/templates/ or the app's own Cloudflare Images delivery origin.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "routes/social.js",
      "line": 617,
      "scope": "POST /api/social/template-preview",
      "description": "Anonymous route (no router-level or mount-level auth; server.js:167). background_url is destructured from req.body at lines 618-621 with no validation."
    },
    {
      "kind": "propagation",
      "file": "routes/social.js",
      "line": 631,
      "scope": "POST /api/social/template-preview",
      "description": "background_url is passed unchanged to previewImage."
    },
    {
      "kind": "propagation",
      "file": "services/image-generator.js",
      "line": 351,
      "scope": "previewImage",
      "description": "postToFlask('/preview', {..., background_url: background_url ?? null, ...}) POSTs it to the sidecar on 127.0.0.1:5001."
    },
    {
      "kind": "propagation",
      "file": "image-generator/app.py",
      "line": 148,
      "scope": "preview",
      "description": "background = body.get('background_url'). Fallbacks apply only when the value is empty."
    },
    {
      "kind": "propagation",
      "file": "image-generator/app.py",
      "line": 187,
      "scope": "preview",
      "description": "generator.create_match_image(..., template_path=background, ...)."
    },
    {
      "kind": "propagation",
      "file": "image-generator/soccer_image_generator.py",
      "line": 289,
      "scope": "EnhancedSoccerImageGenerator.create_match_image",
      "description": "tpl = template_path when it is not None (line 271), then img = self._open_template(tpl). The result is resized and composited into the output JPEG."
    },
    {
      "kind": "sink",
      "file": "image-generator/soccer_image_generator.py",
      "line": 237,
      "scope": "EnhancedSoccerImageGenerator._open_template",
      "description": "After os.path.exists(tpl) (line 236), Image.open(tpl).convert('RGBA') opens an arbitrary caller-chosen local path. Exceptions here are not caught. For http(s) values, line 219 branches to requests.get(tpl, timeout=15) at line 223."
    }
  ],
  "evidence": [
    {
      "file": "image-generator/soccer_image_generator.py",
      "line": 223,
      "description": "requests.get(tpl, timeout=15) on any http(s) string: no host allowlist, redirects followed by default, full body read and cached. Download and decode failures are caught (lines 227-234) and return None, so URL fetches are blind unless the response decodes as an image."
    },
    {
      "file": "image-generator/app.py",
      "line": 203,
      "description": "The preview handler returns jsonify({'error': str(e)}), 500 for any exception, including Pillow's 'cannot identify image file ...' raised from the uncaught Image.open."
    },
    {
      "file": "services/image-generator.js",
      "line": 188,
      "description": "postToFlask turns a non-OK sidecar response into Error(json.error) with status 502, so the sidecar's error text is carried back."
    },
    {
      "file": "routes/social.js",
      "line": 641,
      "description": "template-preview relays error.message to the anonymous caller (status 502)."
    },
    {
      "file": "routes/social.js",
      "line": 855,
      "description": "summary-preview (route at line 832) passes the body's background_url unchanged to previewSummary (services/image-generator.js:307 posts it to /preview-summary). Errors are relayed at line 871."
    },
    {
      "file": "image-generator/app.py",
      "line": 364,
      "description": "preview_summary passes background=body.get('background_url') or None to summary_generator.render_preview."
    },
    {
      "file": "image-generator/matchday_summary.py",
      "line": 408,
      "description": "_summary_canvas calls the inherited _open_template(background) on the caller value (MatchdaySummaryGenerator subclasses EnhancedSoccerImageGenerator, line 98). The image is composited into the returned page."
    },
    {
      "file": "server.js",
      "line": 167,
      "description": "app.use('/api/social', socialRouter) with no auth middleware. CORS allows requests with no Origin header (server.js:62), so non-browser callers are unrestricted."
    },
    {
      "file": "Dockerfile",
      "line": 45,
      "description": "COPY . . puts the whole repository (including sources/) in the image. There is no USER directive, so the Node process and the Python child it spawns run as root."
    }
  ],
  "blockers": [
    "The Python sidecar cannot run in the parent-approved sandbox (Flask and pytz are missing; Python is not exposed through tools/sandbox.sh). So three decisive sidecar-side results remain unobserved: Pillow opening a caller-chosen local path and compositing it into the returned JPEG; the uncaught 'cannot identify image file' error for an existing non-image file versus a normal render for a missing path; and requests.get being issued for a caller URL. Only the Node half was observed locally: agents/v3-02-image-generator-soccer-image-generator-p/artifacts/out/check-1.txt shows verbatim forwarding of '/app/sources/dummy-fixture.png', 'http://127.0.0.1:9999/internal-dummy', '/app/.env' and '/app/package.json' to /preview and /preview-summary, and a stubbed sidecar 500 error string relayed to the anonymous caller as a 502 with that exact text.",
    "Deployment-side reachability and impact are not source-visible. It is not known whether the deployed Coolify container exposes /api/social publicly, which internal HTTP services are reachable from the container, and whether the container runs as root with readable image files outside templates/."
  ],
  "validation_plan": {
    "local": "In an isolated, network-less fixture container with Flask, pytz, Pillow and requests installed, an empty environment and dummy data only, start image-generator/app.py bound to loopback. Create dummy fixtures: a small solid-colour PNG at /fixture/outside.png (outside templates/), a text file at /fixture/note.txt, and no file at /fixture/missing.png. Also start a loopback HTTP stub on 127.0.0.1:9999 that records requests and returns a PNG at /img and HTTP 403 at /deny. POST /preview with positions={} and match_data={'league_id': 71} and each background_url in turn. Expected: (a) /fixture/outside.png gives 200, and the decoded JPEG shows the fixture colour as its background. (b) /fixture/note.txt gives 500 with error containing \"cannot identify image file '/fixture/note.txt'\". (c) /fixture/missing.png gives 200 with the generated gradient background. (d) http://127.0.0.1:9999/img gives a recorded GET, and the stub PNG is visible in the JPEG. (e) http://127.0.0.1:9999/deny gives a recorded GET and a 200 with the fallback background (blind). Repeat (a)-(c) against /preview-summary with matches=[one dummy match]. Optionally put Node server.js in front (sandboxed, dummy env) to confirm the end-to-end 200 data URL and 502 error relay through /api/social/template-preview.",
    "deployment": "The owner, not the auditor, should check on the deployed Coolify app without probing third parties: whether /api/social/template-preview and /api/social/summary-preview are reachable from the internet with no credentials; the effective container user (id inside the running container); and whether any image-format files outside image-generator/templates/ (for example under sources/) or image-typed internal HTTP services exist that the container can read or reach. Do this non-destructively: one request with background_url set to a bundled template's absolute path, which should render that template, and one with a nonexistent absolute path, which should render the fallback. The sidecar's own log line 'Using Figma template: <path>' confirms which branch ran."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-1 and were promoted by trusted parent code; you may read them and the harness sources in the named agents' scratch directories, but you must not write there.

```json
[
  {
    "coverage_id": "routes%2Fsocial.js%23router::services%2Freel.js%23fetch%20slide_urls%3B%20image-generator%2Fsoccer_image_generator.py%23background_url%3B%20services%2Freel-compose.js%23R2%20key::routes%2Fsocial.js::ATTACK-CLASSES.md%23Resource%20and%20file%20handling",
    "surface": "/api/social reel, preview, summary, short-video inputs",
    "boundary": "server-side fetch, local path open and R2 object keys",
    "attack_class": "Resource and file handling",
    "checks": [
      {
        "agent_id": "h02-social-files",
        "reviewed_paths": [
          "server.js",
          "routes/social.js",
          "services/reel.js",
          "services/reel-compose.js"
        ],
        "invariant": "slide_urls on POST /api/social/generate-reel-multi must only fetch the app's own published R2 objects. Fetched bytes must not reach the public bucket from an arbitrary origin.",
        "method": "local",
        "result": "Sandboxed dispatch with no headers. slide_urls ['http://10.0.0.5:8080/internal-403'] made a recorded GET to that internal URL, and the 500 response echoed 'could not fetch http://10.0.0.5:8080/internal-403 (HTTP 403)', which works as a status oracle. slide_urls ['http://169.254.169.254/latest/meta-data/'] with slug 'day-2026-12-04' made a recorded GET to the metadata-style URL. The fetched bytes (8 bytes, image/jpeg) were then forwarded as image0 under key 'day-2026-12-04' to the R2-writing encoder, and the response was 200. No scheme, host, size or redirect restriction applies.",
        "artifact": "agents/h02-social-files/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "h02-social-files",
        "reviewed_paths": [
          "routes/social.js",
          "services/image-generator.js"
        ],
        "invariant": "background_url on /api/social/template-preview and /api/social/summary-preview must be limited to the bundled templates or the app's Cloudflare Images origin before it reaches the sidecar.",
        "method": "local",
        "result": "With the sidecar health stubbed ready, an anonymous template-preview with background_url '/app/sources/some-private-image.png' was forwarded unchanged to http://127.0.0.1:5001/preview. An anonymous summary-preview with background_url 'http://169.254.169.254/latest/meta-data/' was forwarded unchanged to /preview-summary. Both returned the sidecar image as a 200 data URL to the caller. No validation exists on the Node side.",
        "artifact": "agents/h02-social-files/artifacts/out/check-2.txt"
      },
      {
        "agent_id": "h02-social-files",
        "reviewed_paths": [
          "image-generator/app.py",
          "image-generator/soccer_image_generator.py",
          "image-generator/matchday_summary.py"
        ],
        "invariant": "The sidecar _open_template must not open caller-chosen local paths or internal URLs.",
        "method": "source",
        "result": "app.py:148 and app.py:364 take background_url from the body. soccer_image_generator.py:219-231 calls requests.get on any http(s) URL (redirects followed, no size cap) and decodes the result as an image. Lines 236-237 call os.path.exists and then Image.open on any local path, as the root container user. The image is composited into the returned JPEG. For a non-image existing file, str(e) ('cannot identify image file ...') is returned (app.py:201-203, routes/social.js:641); a missing path falls back silently, which gives a file-existence oracle. Not executable here because Flask and pytz are missing.",
        "artifact": null
      },
      {
        "agent_id": "h02-social-files",
        "reviewed_paths": [
          "routes/social.js",
          "services/reel-compose.js",
          "services/reel.js",
          "routes/fixtures.js",
          "reel-encoder/server.js"
        ],
        "invariant": "Caller-influenced R2 object keys must stay inside their fixed prefixes.",
        "method": "source",
        "result": "sanitiseReelKey (reel-compose.js:593-597) collapses anything outside [A-Za-z0-9._-] and caps length at 80. The local check showed slug '../../social-media/reels/123' becoming '..-..-social-media-reels-123'. Summary keys use groupingSlug with fixed filenames. The single-reel key uses api_football_id only after a matches row lookup, and rows come from API-Football numeric ids (routes/fixtures.js add-match). No traversal or prefix escape was found. Overwriting canonical slugs (e.g. a date slug) depends only on the route having no authentication, which the peer access-control unit owns.",
        "artifact": null
      },
      {
        "agent_id": "h02-social-files",
        "reviewed_paths": [
          "routes/social.js",
          "services/reel-compose.js"
        ],
        "invariant": "Local file serving and audio selection must stay inside their directories.",
        "method": "source",
        "result": "/template-backgrounds/:filename applies path.basename, a strict regex and a startsWith(TEMPLATES_DIR + sep) check, so it holds. audio_id is resolved only by exact id lookup against a readdir listing (resolveAudioTrack), so it holds.",
        "artifact": null
      },
      {
        "agent_id": "h02-social-files",
        "reviewed_paths": [
          "services/short-video.js",
          "routes/social.js"
        ],
        "invariant": "Caller video_url downloads for TikTok and YouTube must not be reachable without platform credentials.",
        "method": "source",
        "result": "publishTiktokReel and publishYoutubeShort exchange the caller refresh_token with the server client secret before downloadVideo runs (short-video.js:156-167, 264-265). An invalid token throws before the fetch, so the SSRF is gated on a valid refresh token for this app's client. The download itself is uncapped (arrayBuffer) and has no host allowlist; this is recorded as hardening.",
        "artifact": null
      },
      {
        "agent_id": "h02-social-files",
        "reviewed_paths": [
          "image-generator/cover.py",
          "image-generator/summary_layout.py",
          "image-generator/soccer_image_generator.py",
          "image-generator/config_soccer.py",
          "image-generator/app.py"
        ],
        "invariant": "Other sidecar inputs must not select local paths or arbitrary hosts.",
        "method": "source",
        "result": "The cover background and logo overrides are not exposed by /generate-cover. Team, league and channel logo URLs are built on the fixed imagedelivery.net host (USE_LOGO_PROXY=False), so caller ids only change the path on that host. The summary layout contains no path or URL keys. The league template path is used only for ids in LEAGUES_WITH_TEMPLATES.",
        "artifact": null
      },
      {
        "agent_id": "v3-02-image-generator-soccer-image-generator-p",
        "reviewed_paths": [
          "Dockerfile",
          "image-generator/app.py",
          "image-generator/matchday_summary.py",
          "image-generator/soccer_image_generator.py",
          "routes/social.js",
          "server.js",
          "services/image-generator.js"
        ],
        "invariant": "Phase 3 independent verification of image-generator/soccer_image_generator.py:_open_template:caller-background-path-or-url",
        "method": "source",
        "result": "needs_validation: The Python sidecar cannot run in the parent-approved sandbox (Flask and pytz are missing; Python is not exposed through tools/sandbox.sh). So three decisive sidecar-side results remain unobserved: Pillow opening a caller-chosen local path and compositing it into the returned JPEG; the uncaught 'cannot identify image file' error for an existing non-image file versus a normal render for a missing path; and requests.get being issued for a caller URL. Only the Node half was observed locally: agents/v3-02-image-generator-soccer-image-generator-p/artifacts/out/check-1.txt shows verbatim forwarding of '/app/sources/dummy-fixture.png', 'http://127.0.0.1:9999/internal-dummy', '/app/.env' and '/app/package.json' to /preview and /preview-summary, and a stubbed sidecar 500 error string relayed to the anonymous caller as a 502 with that exact text.; Deployment-side reachability and impact are not source-visible. It is not known whether the deployed Coolify container exposes /api/social publicly, which internal HTTP services are reachable from the container, and whether the container runs as root with readable image files outside templates/.",
        "artifact": null
      },
      {
        "agent_id": "v3-02-image-generator-soccer-image-generator-p",
        "reviewed_paths": [
          "Dockerfile",
          "image-generator/app.py",
          "image-generator/matchday_summary.py",
          "image-generator/soccer_image_generator.py",
          "routes/social.js",
          "server.js",
          "services/image-generator.js"
        ],
        "invariant": "Phase 3 independent local reproduction for image-generator/soccer_image_generator.py:_open_template:caller-background-path-or-url",
        "method": "local",
        "result": "needs_validation: The Python sidecar cannot run in the parent-approved sandbox (Flask and pytz are missing; Python is not exposed through tools/sandbox.sh). So three decisive sidecar-side results remain unobserved: Pillow opening a caller-chosen local path and compositing it into the returned JPEG; the uncaught 'cannot identify image file' error for an existing non-image file versus a normal render for a missing path; and requests.get being issued for a caller URL. Only the Node half was observed locally: agents/v3-02-image-generator-soccer-image-generator-p/artifacts/out/check-1.txt shows verbatim forwarding of '/app/sources/dummy-fixture.png', 'http://127.0.0.1:9999/internal-dummy', '/app/.env' and '/app/package.json' to /preview and /preview-summary, and a stubbed sidecar 500 error string relayed to the anonymous caller as a 502 with that exact text.; Deployment-side reachability and impact are not source-visible. It is not known whether the deployed Coolify container exposes /api/social publicly, which internal HTTP services are reachable from the container, and whether the container runs as root with readable image files outside templates/.",
        "artifact": "agents/v3-02-image-generator-soccer-image-generator-p/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "v3-27-services-reel-js-resolveslideimages-unre",
        "reviewed_paths": [
          "reel-encoder/server.js",
          "routes/social.js",
          "server.js",
          "services/reel-compose.js",
          "services/reel.js"
        ],
        "invariant": "Phase 3 independent verification of services/reel.js:resolveSlideImages:unrestricted-slide-url-fetch",
        "method": "source",
        "result": "confirmed: Case A: one recorded GET to http://10.0.0.7:2375/version with the default redirect mode, sent anonymously. The route returned 500 {\"error\":\"Failed to generate combined reel: slide 1: could not fetch http://10.0.0.7:2375/version (HTTP 404)\"}. Case B: a recorded GET to http://127.0.0.1:5001/health, then a POST to the encoder. Its form had key='day-2026-12-05', slideCount='1', image0 of type image/jpeg whose content equalled the fetched marker bytes. The route returned 200 with slug 'day-2026-12-05' (agents/v3-27-services-reel-js-resolveslideimages-unre/artifacts/out/check-1.txt).",
        "artifact": null
      },
      {
        "agent_id": "v3-27-services-reel-js-resolveslideimages-unre",
        "reviewed_paths": [
          "reel-encoder/server.js",
          "routes/social.js",
          "server.js",
          "services/reel-compose.js",
          "services/reel.js"
        ],
        "invariant": "Phase 3 independent local reproduction for services/reel.js:resolveSlideImages:unrestricted-slide-url-fetch",
        "method": "local",
        "result": "confirmed: Case A: one recorded GET to http://10.0.0.7:2375/version with the default redirect mode, sent anonymously. The route returned 500 {\"error\":\"Failed to generate combined reel: slide 1: could not fetch http://10.0.0.7:2375/version (HTTP 404)\"}. Case B: a recorded GET to http://127.0.0.1:5001/health, then a POST to the encoder. Its form had key='day-2026-12-05', slideCount='1', image0 of type image/jpeg whose content equalled the fetched marker bytes. The route returned 200 with slug 'day-2026-12-05' (agents/v3-27-services-reel-js-resolveslideimages-unre/artifacts/out/check-1.txt).",
        "artifact": "agents/v3-27-services-reel-js-resolveslideimages-unre/artifacts/out/check-1.txt"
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

### CLOUD-AND-DEPLOYMENT.md

## Validation rules (apply before reporting ANY finding here)

1. Establish the active source path and effective deployment object; otherwise use `needs_validation` and state which rendered manifest or owner-observed attachment is missing.
2. Name the lower-trust caller/workload, cloud or application identity, controllable selector, affected resource, and unauthorized operation or disclosure.
3. Verify provider and orchestrator defaults at the pinned version. Do not assume a public IP, reachable metadata service, permissive firewall, or absent admission attachment.
4. Local validation may render templates, evaluate policy, inspect container/user namespaces in an isolated fixture, or run an emulator with dummy identities. Do not probe live endpoints or alter shared cloud resources.
5. Return `confirmed` only with a complete active source trace and concrete boundary result. Return `needs_validation` with the exact deployed policy, identity attachment, overlay, network, or drift observation needed.

# Your agent identity and execution boundary

- verifier_id: `v5-02-image-generator-soccer-image-generator-p`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-02-image-generator-soccer-image-generator-p/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-02-image-generator-soccer-image-generator-p/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-1/tools/sandbox.sh v5-02-image-generator-soccer-image-generator-p <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v5-02-image-generator-soccer-image-generator-p/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If a replacement record cites a local result you produced, name it as agents/v5-02-image-generator-soccer-image-generator-p/artifacts/out/check-N.txt (the parent promotes it after you return).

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
