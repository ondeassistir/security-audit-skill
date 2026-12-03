# onde-server run 1 — leads needing validation

Each entry below is source-grounded, but the fact that would decide it lies outside the repository or could not run in the audit sandbox. The entries have **no severity** and are **not confirmed vulnerabilities**. Deployment checks are read-only observations for the owner. None of them asks for audit traffic against production.

## N1. Anonymous /api/social/summary-preview passes unbounded canvas dimensions to the shared Pillow sidecar

`image-generator/app.py:preview:unbounded-canvas-size` · affected boundary: operator-owned paid API spend and model output

POST /api/social/summary-preview has no authentication: server.js:167 mounts socialRouter with no middleware. A caller can supply a non-empty matches[] array, which skips the database lookup, along with canvas_width and canvas_height. Node forwards both values unchanged to the in-container Flask sidecar at /preview-summary; the only Node check is that both are truthy. This forwarding was observed locally through the real middleware chain. With no auth headers, the request returned 200, made no database call, and sent canvas_width/canvas_height 8000/8000, and '20000'/'20000' as strings, verbatim to the sidecar (agents/v5-01-image-generator-app-py-preview-unbounded/artifacts/out/check-1.txt). Flask int()-casts the values with no upper bound and passes the size to MatchdaySummaryGenerator.render_preview. With no background_url, the base canvas comes from _create_beautiful_background(size). That function allocates Image.new('RGBA', size), draws about max(w,h)/10 filled ellipses at full canvas scale, so CPU grows roughly with the cube of the side length, then allocates a second full-size RGBA pattern buffer and composites the two. _render_page then allocates a full-size RGBA overlay, alpha-composites again and allocates a full-size RGB final buffer. Several w*h*4-byte buffers are alive at once: for 8000x8000 each RGBA buffer is about 256 MB. Node's 60 s AbortController only ends Node's wait. The Flask worker keeps rendering, and app.run uses Flask's default threaded server, so concurrent renders pile up. Possible shared effects: memory exhaustion or CPU monopolisation of the sidecar that also serves the admin's card and reel rendering, and an OOM kill that could reach the Node API in the same container. These depend on deployment memory limits and OOM topology that the source does not show. Corrections to the hunter's wording: /template-preview does not reach the unclamped size. previewImage (services/image-generator.js:351-359) does not forward canvas_width/canvas_height, and neither does /image/preview, which sits behind Basic Auth. The unclamped size at app.py:144 is reachable only by a direct request to the sidecar port, which binds 0.0.0.0:5001 and is a separate network-reachability fact. The 512 MB comment in services/reel.js describes the legacy Render instance, not the current Coolify container.

**Claimed root cause.** No upper bound or type check is applied to canvas_width/canvas_height anywhere on the summary-preview path: routes/social.js:832-858, services/image-generator.js:315 and image-generator/app.py:354. The caller-chosen size goes straight into Image.new and the ellipse loop in soccer_image_generator.py:437-460, and into the overlay and final buffers in matchday_summary.py:366 and :386. app.py:144 has the same unclamped pattern for /preview, but no Node route forwards a size to it.

### Source trace

1. **entrypoint** `routes/social.js:832` `POST /api/social/summary-preview` — Anonymous handler (server.js:167 mounts socialRouter with no middleware). A non-empty req.body.matches is used as-is with no DB lookup. canvas_width and canvas_height are destructured from req.body with no validation and passed to previewSummary at line 857.
2. **propagation** `services/image-generator.js:315` `previewSummary` — Forwards canvas_width/canvas_height verbatim to the Flask /preview-summary endpoint whenever both are truthy. postToFlask (line 175) aborts only Node's fetch after GENERATE_TIMEOUT_MS.
3. **propagation** `image-generator/app.py:354` `preview_summary` — size = (int(width), int(height)) if width and height else None; no clamp. The size is passed to summary_generator.render_preview with background=body.get('background_url') or None.
4. **propagation** `image-generator/matchday_summary.py:410` `_summary_canvas` — _open_template(None) returns None, so this returns self._create_beautiful_background(size).convert('RGBA') at the caller's size.
5. **sink** `image-generator/soccer_image_generator.py:437` `_create_beautiful_background` — Image.new('RGBA', size) allocates w*h*4 bytes. The loop at line 444 draws max(size)//10 filled ellipses at full scale, a second full-size RGBA pattern buffer is allocated at line 460, and the two are alpha-composited.

### Verified evidence

- `routes/social.js:857` — Local check agents/v5-01-image-generator-app-py-preview-unbounded/artifacts/out/check-1.txt, run through the parent sandbox. child_process.spawn was replaced by an inert stand-in, so no Python ran, and the fetch stub answered /health. The real startImageGenerator/waitForFlask then set the ready flag. Anonymous POST /api/social/summary-preview, dispatched through the real server.js middleware with no headers and {matches:[{dummy}], canvas_width:8000, canvas_height:8000}, returned 200 with no Supabase call. The body sent to http://127.0.0.1:5001/preview-summary carried canvas_width=8000, canvas_height=8000 and background_url=null. String values '20000'/'20000' were also forwarded unchanged.
- `image-generator/matchday_summary.py:366` — _render_page allocates a further full-size RGBA overlay. Line 385 alpha-composites it and line 386 allocates a full-size RGB final buffer, so several caller-sized buffers are alive at once.
- `services/image-generator.js:26` — GENERATE_TIMEOUT_MS = 60_000 is used only by Node's AbortController (lines 174-175). Nothing cancels the running Python render.
- `image-generator/app.py:386` — app.run(host='0.0.0.0', port=port, debug=False) uses the Flask development server, which is threaded by default (Flask>=3.1 per requirements), so concurrent oversized renders run in parallel in one process.
- `server.js:90` — Only upstream bound is the 15 MB express.json body limit. It does not limit the numeric canvas size, and there is no route-level auth or rate limit on /api/social.
- `services/image-generator.js:351` — previewImage (used by /api/social/template-preview and Basic-Auth /image/preview) does not forward canvas_width/canvas_height, so the unclamped size at app.py:144 is not reachable through Node. Only a direct request to the sidecar port could reach it. This narrows the hunter's sibling-path claim.
- `services/reel.js:15` — Source comment says the 512 MB instance hosting both Node and the Python generator is Render's (legacy render.yaml). The current Coolify container's memory limit is not visible in the repo (Dockerfile sets none).

### Exact blockers

- The real growth of memory and CPU for render_preview at increasing caller sizes was not observed. Python target code cannot run through the approved sandbox runner, which runs only Node and lacks Flask/pytz. Running it on the host outside the runner is prohibited.
- The shared impact depends on deployment facts outside the repository: the memory limit of the Coolify onde-server container (the Dockerfile sets none), whether the Node process and the Python child share one cgroup and OOM domain, which process the kernel OOM killer chooses, and Coolify's restart behaviour. Recovery inside the source is limited: services/image-generator.js restarts the sidecar at most 5 times per 60 s and then gives up.

### Bounded local resolution

In an isolated sandbox with no network, a read-only target, Python 3, Pillow>=11 and pytz installed, ulimit -v 2 GiB and a 60 s CPU limit: import image-generator/matchday_summary.py and call MatchdaySummaryGenerator().render_preview([one dummy match dict], '<tmp>/out.jpg', is_vertical=False, layout={}, size=(n, n), background=None) for n = 1000, 2000, 4000. Record peak RSS (resource.getrusage ru_maxrss) and wall time for each, and stop once the growth trend (memory roughly 4 bytes x n^2 x number of live buffers, CPU superlinear) is clear. Do not go beyond 4000. The Node side, verbatim forwarding of the anonymous route, is already observed in agents/v5-01-image-generator-app-py-preview-unbounded/artifacts/out/check-1.txt.

### Owner-observed deployment check

The owner reads the onde-server Coolify service's configured memory limit and confirms whether the Node process and the /opt/venv/bin/python3 app.py child share that one container cgroup. In staging only, the owner sends one /api/social/summary-preview request with a single dummy match, no background_url, and canvas_width=canvas_height=3000. They watch the sidecar's RSS (for example with docker stats or /proc/<pid>/status VmHWM) and its render time, and abort before the container approaches its limit. They also confirm that no reverse proxy or WAF in front of port 3000 requires authentication or rate-limits /api/social/*.

## N2. Anonymous background_url on /api/social/template-preview and /summary-preview reaches the sidecar's _open_template, which opens any local path and fetches any http(s) URL

`image-generator/soccer_image_generator.py:_open_template:caller-background-path-or-url` · affected boundary: server-side fetch, local path open and R2 object keys

POST /api/social/template-preview and POST /api/social/summary-preview need no authentication (routes/social.js has no middleware, and server.js:167 mounts it bare). Both take background_url from the request body and pass it, unchanged, through previewImage/previewSummary to the Python sidecar's /preview and /preview-summary. The sidecar uses that value as the template (app.py:148/187 and app.py:364, which reaches matchday_summary.py:408) and calls EnhancedSoccerImageGenerator._open_template on it. For an http(s) value, _open_template calls requests.get(tpl, timeout=15). There is no host allowlist and no redirect restriction. The whole response is held in memory and cached in template_cache, then decoded as an image. For any other value it calls os.path.exists and then Image.open(tpl), as the container's root user (the Dockerfile has no USER line). From source, the expected effects are: (1) A readable image-format file anywhere on the server is composited into the JPEG returned to the caller. (2) An image-typed response from an internal HTTP endpoint is read back the same way. (3) Any other internal URL is hit blind: download and decode errors are swallowed and the card falls back to a generated background. (4) The local-path branch is a file-existence oracle. An existing non-image file or a directory raises an exception that _open_template does not catch, and app.py:201-203 returns str(e), for example "cannot identify image file '<path>'". Node relays that text as a 502 (routes/social.js:641, 871). A missing path renders normally with a 200. A local sandbox check (check-1) observed the Node half for both routes: verbatim forwarding of local-path and internal-URL values, and relay of a sidecar error string. The Python half has not been observed locally.

**Claimed root cause.** Neither routes/social.js nor services/image-generator.js nor image-generator/app.py validates background_url. EnhancedSoccerImageGenerator._open_template (soccer_image_generator.py:211-238) fetches any string starting with http:// or https:// and treats every other string as a filesystem path to open. It should accept only bundled files under image-generator/templates/ or the app's own Cloudflare Images delivery origin.

### Source trace

1. **entrypoint** `routes/social.js:617` `POST /api/social/template-preview` — Anonymous route (no router-level or mount-level auth; server.js:167). background_url is destructured from req.body at lines 618-621 with no validation.
2. **propagation** `routes/social.js:631` `POST /api/social/template-preview` — background_url is passed unchanged to previewImage.
3. **propagation** `services/image-generator.js:351` `previewImage` — postToFlask('/preview', {..., background_url: background_url ?? null, ...}) POSTs it to the sidecar on 127.0.0.1:5001.
4. **propagation** `image-generator/app.py:148` `preview` — background = body.get('background_url'). Fallbacks apply only when the value is empty.
5. **propagation** `image-generator/app.py:187` `preview` — generator.create_match_image(..., template_path=background, ...).
6. **propagation** `image-generator/soccer_image_generator.py:289` `EnhancedSoccerImageGenerator.create_match_image` — tpl = template_path when it is not None (line 271), then img = self._open_template(tpl). The result is resized and composited into the output JPEG.
7. **sink** `image-generator/soccer_image_generator.py:237` `EnhancedSoccerImageGenerator._open_template` — After os.path.exists(tpl) (line 236), Image.open(tpl).convert('RGBA') opens an arbitrary caller-chosen local path. Exceptions here are not caught. For http(s) values, line 219 branches to requests.get(tpl, timeout=15) at line 223.

### Verified evidence

- `image-generator/soccer_image_generator.py:223` — requests.get(tpl, timeout=15) on any http(s) string: no host allowlist, redirects followed by default, full body read and cached. Download and decode failures are caught (lines 227-234) and return None, so URL fetches are blind unless the response decodes as an image.
- `image-generator/app.py:203` — The preview handler returns jsonify({'error': str(e)}), 500 for any exception, including Pillow's 'cannot identify image file ...' raised from the uncaught Image.open.
- `services/image-generator.js:188` — postToFlask turns a non-OK sidecar response into Error(json.error) with status 502, so the sidecar's error text is carried back.
- `routes/social.js:641` — template-preview relays error.message to the anonymous caller (status 502).
- `routes/social.js:855` — summary-preview (route at line 832) passes the body's background_url unchanged to previewSummary (services/image-generator.js:307 posts it to /preview-summary). Errors are relayed at line 871.
- `image-generator/app.py:364` — preview_summary passes background=body.get('background_url') or None to summary_generator.render_preview.
- `image-generator/matchday_summary.py:408` — _summary_canvas calls the inherited _open_template(background) on the caller value (MatchdaySummaryGenerator subclasses EnhancedSoccerImageGenerator, line 98). The image is composited into the returned page.
- `server.js:167` — app.use('/api/social', socialRouter) with no auth middleware. CORS allows requests with no Origin header (server.js:62), so non-browser callers are unrestricted.
- `Dockerfile:45` — COPY . . puts the whole repository (including sources/) in the image. There is no USER directive, so the Node process and the Python child it spawns run as root.

### Exact blockers

- The Python sidecar cannot run in the parent-approved sandbox (Flask and pytz are missing; Python is not exposed through tools/sandbox.sh). So three decisive sidecar-side results remain unobserved: Pillow opening a caller-chosen local path and compositing it into the returned JPEG; the uncaught 'cannot identify image file' error for an existing non-image file versus a normal render for a missing path; and requests.get being issued for a caller URL. Only the Node half was observed locally: agents/v3-02-image-generator-soccer-image-generator-p/artifacts/out/check-1.txt shows verbatim forwarding of '/app/sources/dummy-fixture.png', 'http://127.0.0.1:9999/internal-dummy', '/app/.env' and '/app/package.json' to /preview and /preview-summary, and a stubbed sidecar 500 error string relayed to the anonymous caller as a 502 with that exact text.
- Deployment-side reachability and impact are not source-visible. It is not known whether the deployed Coolify container exposes /api/social publicly, which internal HTTP services are reachable from the container, and whether the container runs as root with readable image files outside templates/.

### Bounded local resolution

In an isolated, network-less fixture container with Flask, pytz, Pillow and requests installed, an empty environment and dummy data only, start image-generator/app.py bound to loopback. Create dummy fixtures: a small solid-colour PNG at /fixture/outside.png (outside templates/), a text file at /fixture/note.txt, and no file at /fixture/missing.png. Also start a loopback HTTP stub on 127.0.0.1:9999 that records requests and returns a PNG at /img and HTTP 403 at /deny. POST /preview with a non-empty positions dict, positions={'home_name': {'x': 250, 'y': 530}}, because app.py:133 rejects an empty or falsy positions with 400. Use match_data={'league_id': 71, 'kickoff': '2026-12-05T19:00:00Z', 'home_team': 'Home', 'away_team': 'Away'} and send each background_url in turn. Expected: (a) /fixture/outside.png gives 200, and the decoded JPEG shows the fixture colour as its background. (b) /fixture/note.txt gives 500 with error containing "cannot identify image file '/fixture/note.txt'". (c) /fixture/missing.png gives 200 with the generated gradient background. (d) http://127.0.0.1:9999/img gives a recorded GET, and the stub PNG is visible in the JPEG. (e) http://127.0.0.1:9999/deny gives a recorded GET and a 200 with the fallback background (blind). Repeat (a)-(c) against /preview-summary with matches=[{'league_id': 71, 'kickoff': '2026-12-05T19:00:00Z', 'home_team': 'Home', 'away_team': 'Away'}] and format='feed'. Optionally put Node server.js in front (sandboxed, dummy env) to confirm the end-to-end 200 data URL and 502 error relay through /api/social/template-preview.

### Owner-observed deployment check

The owner, not the auditor, should check on the deployed Coolify app without probing third parties: whether /api/social/template-preview and /api/social/summary-preview are reachable from the internet with no credentials; the effective container user (id inside the running container); and whether any image-format files outside image-generator/templates/ (for example under sources/) or image-typed internal HTTP services exist that the container can read or reach. Do this non-destructively: one request with background_url set to a bundled template's absolute path, which should render that template, and one with a nonexistent absolute path, which should render the fallback. The sidecar's own log line 'Using Figma template: <path>' confirms which branch ran.

## N3. An anonymous caller's background_url is downloaded in full and decoded to RGBA in the shared Pillow sidecar, with no byte, total-time or pixel limit tighter than Pillow's default

`image-generator/soccer_image_generator.py:_open_template:unbounded-background-download-and-decode` · affected boundary: anonymous caller-chosen remote resource size versus Node process memory and tmp disk, and sidecar memory on the shared instance

The anonymous routes POST /api/social/template-preview (routes/social.js:617) and POST /api/social/summary-preview (routes/social.js:832) take background_url from the request body. They forward it unchanged to the local Flask sidecar's /preview (services/image-generator.js:351) and /preview-summary (services/image-generator.js:307) endpoints. There it becomes template_path (image-generator/app.py:148, 190) or background (image-generator/app.py:364) and reaches EnhancedSoccerImageGenerator._open_template; the summary path goes through MatchdaySummaryGenerator._summary_canvas (matchday_summary.py:408). For an http(s) value, _open_template calls requests.get(tpl, timeout=15) without stream=True and without a Content-Length or streamed byte check (soccer_image_generator.py:223), so the whole body is buffered in memory. The 15s timeout applies to connect and to each read, so it is not a total deadline. The function then runs Image.open(BytesIO(data)).convert('RGBA') (soccer_image_generator.py:231). Nothing under image-generator/ sets Image.MAX_IMAGE_PIXELS, so Pillow's default applies: about 89.5M pixels gives only a DecompressionBombWarning, and Pillow raises an error only above about 179M pixels. A small, highly compressible image just under that limit (for example about 13000x13000 in a single colour) would need about 169M pixels x 4 bytes, roughly 676 MB, for the RGBA buffer alone, plus the decoded source buffer. The strongest source-visible controls do not prevent this. The _BoundedCache (soccer_image_generator.py:57-66, 48 MB default) only limits retained encoded bytes. A small encoded body is cached, so repeating the request with the same URL skips the download and decodes again; the cache never limits the size of each request's download or decode. Node's 60s AbortController (services/image-generator.js:175) only abandons Node's own wait; the Flask worker keeps running, and app.run() at image-generator/app.py:386 uses Werkzeug's threaded development server (Flask defaults to threaded=True), so concurrent requests each allocate at the same time. The sidecar is a child process of the Node server on the same instance; source comments describe a 512 MB budget (services/reel.js:16, soccer_image_generator.py:43). If the Python child is killed, Node restarts it at most 5 times in 60s and then gives up (services/image-generator.js:29-30, 76-81, 118). After that, imageGeneratorReady stays false and every preview and generation request returns 503 until the whole service restarts, so recovery is poor. Separate from the existing SSRF/local-path candidate for the same function, and from the uncapped canvas_width/canvas_height sizing in the preview handlers, which are different root causes.

**Claimed root cause.** _open_template (image-generator/soccer_image_generator.py:210-238) accepts a remote body of any size, with no streamed byte cap and no total deadline (line 223), buffers it in full (lines 225-226), and decodes it to RGBA (line 231) with no pixel limit tighter than Pillow's default decompression-bomb threshold. It runs in a threaded sidecar process that shares the instance's memory with the Node server and has a capped restart policy.

### Source trace

1. **entrypoint** `routes/social.js:617` `router.post('/template-preview')` — Anonymous route (/api/social is mounted with no auth at server.js:167) reads background_url from req.body and passes it to previewImage; /summary-preview at line 832 does the same with previewSummary
2. **propagation** `services/image-generator.js:351` `previewImage` — background_url is posted unchanged to Flask /preview (and to /preview-summary at line 307) through postToFlask
3. **propagation** `services/image-generator.js:175` `postToFlask` — A 60s AbortController only cancels Node's fetch; nothing cancels the Flask worker thread
4. **propagation** `image-generator/app.py:148` `preview` — background = body.get('background_url') is passed as template_path=background to create_match_image at line 190
5. **propagation** `image-generator/soccer_image_generator.py:289` `create_match_image` — img = self._open_template(tpl), where tpl is the caller's template_path
6. **propagation** `image-generator/soccer_image_generator.py:223` `_open_template` — requests.get(tpl, timeout=15) with no stream and no size check; response.content is buffered in full at lines 225-226
7. **sink** `image-generator/soccer_image_generator.py:231` `_open_template` — Image.open(BytesIO(data)).convert('RGBA') fully decodes and converts the caller's image under Pillow's default MAX_IMAGE_PIXELS

### Verified evidence

- `image-generator/soccer_image_generator.py:223` — requests.get(tpl, timeout=15): the timeout covers connect and each read, not the total time; there is no stream=True and no Content-Length or byte-count check
- `image-generator/soccer_image_generator.py:231` — Full decode plus RGBA conversion; no Image.MAX_IMAGE_PIXELS override exists anywhere under image-generator/
- `image-generator/soccer_image_generator.py:57` — _BoundedCache.put limits only the retained encoded bytes across requests (48 MB default, line 93). A small encoded body is retained, so a repeated URL is decoded again without being downloaded; the cache does not limit the size of one request's download or decoded pixel buffer
- `image-generator/matchday_summary.py:408` — _summary_canvas (in MatchdaySummaryGenerator, a subclass of EnhancedSoccerImageGenerator) calls the same inherited _open_template with the caller's background from /preview-summary (app.py:364)
- `image-generator/app.py:386` — app.run(host='0.0.0.0', port=port, debug=False): Werkzeug development server, which Flask runs with threaded=True by default, so concurrent previews allocate in parallel
- `services/image-generator.js:175` — The 60s abort applies on the Node side only; work in the sidecar continues after Node gives up
- `services/image-generator.js:79` — Restart policy gives up after 5 sidecar restarts within 60s (lines 29-30, 76-81, 118). The exit handler sets imageGeneratorReady=false, so postToFlask returns 503 until the service restarts
- `services/reel.js:16` — Source comment describes Render's 512MB instance shared by Node and the Python image generator; soccer_image_generator.py:43 also refers to a 512MB container
- `image-generator/requirements.txt:9` — Pillow>=11.0.0 is a version floor only, so the deployed version and its default decompression-bomb limits are not pinned

### Exact blockers

- The sidecar's Python code cannot run in the parent-approved sandbox runner: Flask and pytz are missing, and the host's Pillow and requests are not exposed through tools/sandbox.sh. Running target Python outside the runner is not permitted, so no bounded local check of peak memory was possible.
- Shared impact depends on deployment facts outside the repository: the Coolify container memory limit for onde-server, whether Node and the Python sidecar share one cgroup, which process the OOM killer selects, the installed Pillow version, and whether any runtime setting changes Image.MAX_IMAGE_PIXELS.

### Bounded local resolution

In an isolated sandbox with no network, a read-only target, Pillow and requests installed but not Flask, and an address-space cap of about 1.5 GiB, import image-generator/soccer_image_generator.py with a minimal config stub. Replace requests.get with a stub that returns an object whose .content is a single-colour PNG of about 13000x13000 pixels (under 1 MB) and whose raise_for_status() does nothing. Call EnhancedSoccerImageGenerator(config)._open_template('https://fixture.invalid/bg.png'). Record peak RSS (resource.getrusage). Confirm the call emits only DecompressionBombWarning and returns a 13000x13000 RGBA image. Confirm that template_cache holds only the encoded bytes (len under 1 MB), and that a second call with the same URL decodes again without calling the stub. In a second run, stub a local in-process HTTP server that sends one byte every 10s, call the real requests.get(url, timeout=15), and confirm that total elapsed time exceeds 15s while the call keeps going. Stop each run at a fixed wall-clock limit.

### Owner-observed deployment check

Owner check, non-destructive and without sending the payload: read the Coolify memory limit for the onde-server application, run `pip show Pillow` and `python3 -c "from PIL import Image; print(Image.MAX_IMAGE_PIXELS)"` inside the running container, confirm from /proc/<pid>/cgroup that node and the python3 app.py child share one cgroup, and check whether any reverse proxy in front of /api/social adds request rate limits or timeouts. If the limit is near the 512 MB noted in source, one decode of about 676 MB in the sidecar would exceed it. Repeated kills then hit the 5-restarts-per-60s cap in services/image-generator.js.

## N4. A single shared Basic Auth credential, which the admin panel is built to carry in its public JavaScript, is enough on its own to push to every user and to export user emails and FCM tokens

`middleware/auth.js:requireBasicAuth:shared-admin-credential-in-client-bundle` · affected boundary: shared Basic Auth, API keys, ops-admin JWT + admin_users

requireBasicAuth (middleware/auth.js:104-133) accepts any request whose decoded user and password equal the static HTTP_USER and HTTP_PASS. It checks no principal, session, admin_users row or revocation. requireAdminOrApiKey hands every non-Bearer request to it. That credential is the only authority for these routes: broadcast and targeted push (/send-to-all, /send-bulk, /send-event, /api/notifications/campaign, /notifications/campaign, /notifications/send to arbitrary tokens), all /notifications/v2 campaign, journey and user-explorer routes (every user's email, plus a user's FCM tokens, follows and preferences), /image and /admin/cloudflare. onde-server's own comment in middleware/ops-admin.js:5-7 says these credentials ship inside the admin panel's JavaScript. The in-repo admin source agrees: it reads VITE_API_USER/VITE_API_PASS at module scope, builds 'Basic ' + btoa(user:pass) in the browser, and is deployed as a static Vite site whose login gate is client-side only. The repo docs say VITE_API_USER/PASS are the same values as the server's HTTP_USER/HTTP_PASS. Verifier check (agents/v3-04-middleware-auth-js-requirebasicauth-shar/artifacts/out/check-1.txt, dummy values, sandboxed) ran the real server.js routes. The Basic header alone got 200 on POST /send-to-all (one sendEachForMulticast to all audience tokens), on GET /notifications/v2/users (emails), on GET /notifications/v2/users/:id (FCM tokens) and on POST /notifications/send (caller-chosen tokens). No auth, a wrong password and a valid non-admin user token all got 401, and Basic got 401 on /ops. If the deployed admin bundle carries the production credential, anyone who loads the admin site's assets gets mass push and user PII export. That deployment fact is not in the repository.

**Claimed root cause.** The server authorises its highest-impact non-ops actions (mass push, targeted push and user PII export) with one shared static credential that has no principal binding, and the admin client is designed to embed that credential in its publicly served JavaScript. /ops already uses an admin-bound identity (user access token plus an admin_users row) and these routes do not.

### Source trace

1. **entrypoint** `routes/fcm.js:317` `POST /send-to-all` — Internet-reachable broadcast route, mounted at root (server.js:165), gated only by requireAdminOrApiKey.
2. **propagation** `middleware/auth.js:147` `requireAdminOrApiKey` — Any Authorization header that is not Bearer is delegated to requireBasicAuth. The Bearer branch returns 401 on mismatch, so user tokens are refused.
3. **propagation** `middleware/auth.js:124` `requireBasicAuth` — Calls next() when the decoded username and password equal the static HTTP_USER/HTTP_PASS. No user identity, admin_users row or revocation is checked.
4. **propagation** `routes/fcm.js:325` `POST /send-to-all handler` — getAllFcmTokens() collects every registered device token (collectAudience mode all).
5. **sink** `routes/fcm.js:336` `POST /send-to-all handler` — sendFcmNotifications sends the caller's title, body and data to every device.

### Verified evidence

- `middleware/ops-admin.js:5` — Server comment: 'Basic Auth is not enough here: its credentials ship inside the admin's JavaScript'. /ops moved to JWT plus admin_users, but the push and PII routes stayed on Basic Auth.
- `middleware/auth.js:104` — requireBasicAuth: one shared HTTP_USER/HTTP_PASS, compared directly, with no per-user binding or revocation.
- `sources/onde-futebol-admin/src/App.jsx:34` — Admin client reads apiUser/apiPass at module scope from window.ENV or VITE_API_USER/VITE_API_PASS. Vite inlines import.meta.env VITE_* values into the built JS.
- `sources/onde-futebol-admin/src/App.jsx:195` — Browser code builds 'Basic ' + btoa(`${apiUser}:${apiPass}`) and sends it to `${apiBaseUrl}/admin/cloudflare/images` (same pattern at 661, 727, 884, 929 and SocialMediaDashboard.jsx:741).
- `sources/onde-futebol-admin/src/App.jsx:8871` — The admin login is a client-side session check (!session ? <Login/>). The bundle that holds the credential is delivered before and regardless of login.
- `sources/onde-futebol-admin/render.yaml:50` — Admin panel is a static site (env: static, line 32; staticPublishPath ./dist) built with VITE_API_USER/VITE_API_PASS (lines 50, 52) as build variables.
- `sources/onde-futebol-admin/generate-env.js:8` — 'Credentials should use VITE_ prefix and be built into the bundle.'
- `sources/onde-futebol/CLOUDFLARE_PROXY_UPDATE.md:204` — Deployment guide: 'VITE_API_USER=your_admin_username (same as HTTP_USER in API)', and VITE_API_PASS is the same as HTTP_PASS.
- `image-generator/INTEGRATION.md:317` — In-repo integration guide tells the admin panel to build the Basic header from import.meta.env.VITE_HTTP_USER/VITE_HTTP_PASS. Line 27 says these are the credentials the admin panel already uses.
- `docs/notifications.md:3` — The admin panel's Notificações tab calls /notifications/v2/* with Basic Auth HTTP_USER/HTTP_PASS.
- `routes/notifications-v2.js:58` — router.use(requireBasicAuth) is the only gate for campaign create/send, journeys and the user explorer.
- `routes/notifications-v2.js:343` — GET /users returns userId and email for every user, paginated.
- `routes/notifications-v2.js:358` — GET /users/:id returns the user's FCM device tokens, follows, preferences, activity and match subscriptions.
- `routes/notifications.js:652` — POST /notifications/send pushes caller-chosen title and body to caller-supplied FCM tokens, behind Basic Auth only.
- `server.js:169` — /image (sidecar generation) is mounted behind the same Basic credential, and so is /admin/cloudflare (line 161).

### Exact blockers

- The deployed admin panel's built JavaScript is not in this repository. sources/onde-futebol-admin is a legacy copy, so source cannot show whether the current public bundle (or its runtime env-config.js) contains HTTP_USER/HTTP_PASS values.
- Whether the admin static site's index.html, env-config.js and JS assets can be fetched without authentication at the hosting layer is a deployment fact.
- Whether production HTTP_USER/HTTP_PASS on onde-server equal the values built into or injected into the admin bundle is a deployment and secret fact.

### Bounded local resolution

Done with dummy values in the sandbox (agents/v3-04-middleware-auth-js-requirebasicauth-shar/artifacts/out/check-1.txt). With the Basic header alone, POST /send-to-all returned 200 with one sendEachForMulticast to all audience tokens [tok-a, tok-b]. GET /notifications/v2/users returned 200 with user emails. GET /notifications/v2/users/u-a returned 200 with FCM tokens. POST /notifications/send returned 200 and pushed to caller-supplied tokens. No auth, a wrong password and a valid non-admin user Bearer token all returned 401, and Basic on /ops/overview returned 401. Optional owner-side step, no network: build sources/onde-futebol-admin with VITE_API_USER=dummyuser and VITE_API_PASS=dummypass, then search dist/assets for 'dummypass' to confirm Vite inlines it.

### Owner-observed deployment check

Owner-observed, read-only. In a fresh browser profile without signing in, download the deployed admin panel's index.html, /env-config.js and every referenced JS asset. Search them for the configured HTTP_USER value, for 'Basic ' header construction, and for API_USER/API_PASS keys in window.ENV. If a candidate value is found, compare its SHA-256 with the SHA-256 of onde-server's production HTTP_USER/HTTP_PASS, and never paste the values. Do not send push or user-explorer requests to production. If they match, rotate HTTP_USER/HTTP_PASS and move the push, campaign and user-explorer routes to requireOpsAdmin-style JWT plus admin_users checks.

## N5. Campaign scheduler pushes any stored campaign or journey row to its audience without re-checking the content or who wrote it

`onde-server:services/campaigns.js:executeCampaign:stored-campaign-row-sent-without-revalidation` · affected boundary: third-party and stored data turned into pushes, campaigns and public content

workers/campaign-scheduler.js claims due notifications_campaigns rows through notif_claim_due_campaigns, limited to rows whose server_scope is this server's SERVER_LABEL or NULL. It passes each claimed row to executeCampaign, which pushes the stored title, body, link, image and extra data with the server's Firebase credentials to the row's audience. A legacy row with target_type 'all' or audience {mode:'all'} goes to every registered device. Content validation (validateContent: title of at most 120 characters, https-only image, link must parse, safe data keys) and any authorship control exist only in the Basic-Auth admin route (routes/notifications-v2.js -> buildCampaignRow). The executor re-applies only audience normalization and the FCM payload build. runJourney does the same for notification_journeys rows, which runJourneys selects directly from the table. Two bounded local checks confirm this. In the hunter's check, schedulerTick claimed an invalid row and executeCampaign and runJourney sent it unchanged. In this verifier's check, agents/v3-30-onde-server-services-campaigns-js-execut/artifacts/out/check-1.txt, the real executeCampaign took a row shaped exactly like the old admin panel's direct browser insert: title, body, target_type 'all', target_data {}, an arbitrary created_by, no audience and no server_scope, with a 150-character title, http image and intent:// link that validateContent rejects. It resolved the audience as {mode:'all'}, sent the content to all three dummy tokens through sendEachForMulticast, and patched the row to 'sent'. The repository also ships the admin panel's original table migration (sources/onde-futebol-admin/database/migrations/create_notifications_campaigns.sql). That migration grants INSERT, UPDATE and DELETE on notifications_campaigns to any session where auth.role() = 'authenticated', and the bundled panel inserts scheduled rows from the browser. Ordinary app users receive role 'authenticated' tokens, from own-auth now and from Supabase Auth before it. If that policy is still deployed, any signed-in app user could insert a due row with NULL server_scope and the server would act as a confused deputy, pushing attacker-chosen text and links to every device. docs/notifications.md:6 says the v2 migration (database/migrations/20261105_notifications_v2.sql in onde-futebol-admin, not in this repository) made the notification tables unreachable with the public anon key. Whether that migration also dropped the 'authenticated' write policies is the decisive fact, and it is not visible in this repository's source.

**Claimed root cause.** Push content and authorship are checked only at one writer, the Basic-Auth admin REST route (buildCampaignRow/validateJourney). The privileged consumer (campaign scheduler -> executeCampaign, runJourneys -> runJourney) treats every row in notifications_campaigns or notification_journeys as validated and written by an admin. Any principal that can write those tables directly can therefore get unvalidated content delivered to the whole audience under the server's FCM identity. The repository's bundled admin migration shows such principals existed: every 'authenticated' session had INSERT/UPDATE.

### Source trace

1. **entrypoint** `workers/campaign-scheduler.js:89` `runDueCampaigns` — notif_claim_due_campaigns claims due rows scoped to SERVER_LABEL or NULL server_scope (comment at lines 11-13). Each row's content and author are whatever is stored in notifications_campaigns, which a direct table writer controls.
2. **propagation** `workers/campaign-scheduler.js:121` `runDueCampaigns` — Each claimed row goes straight to executeCampaign. The only check is the lateness check at line 109; there is no content validation and no author check.
3. **propagation** `services/campaigns.js:266` `executeCampaign` — campaignAudience only normalizes the stored audience, or maps legacy target_type 'all' to {mode:'all'} via legacyTargetToAudience. campaignPushData (line 267) builds the data map from the stored title/body/link_url/image_url/data. validateContent is not called.
4. **propagation** `services/push.js:289` `deliverToAudience` — Walks every token page of the audience via audiencePages/notif_audience_page and sends each page.
5. **sink** `services/push.js:182` `sendMessageToTokens` — admin.messaging().sendEachForMulticast sends the stored content to every device in the audience, in batches, using the server's Firebase credentials.

### Verified evidence

- `services/campaigns.js:104` — validateContent runs only inside buildCampaignRow. Only the admin route calls buildCampaignRow (routes/notifications-v2.js:492 POST /campaigns and :508 PATCH /campaigns/:id).
- `services/campaigns.js:245` — executeCampaign trusts the stored row. Its only checks are the DEAD_MATCH and kickoff-passed checks for kickoff-relative campaigns; it has no validateContent, no created_by check and no server_scope check.
- `services/campaigns.js:462` — runJourney builds journeyPushData from the stored journey row without validateJourney, then delivers via deliverToAudience (line 478).
- `services/audience.js:56` — normalizeAudience returns {mode:'all'} for mode 'all', and missing or non-object input defaults to 'all' (line 53). legacyTargetToAudience (line 97) maps target_type 'all' to {mode:'all'}, so a legacy-shaped row with no audience column reaches every device.
- `sources/onde-futebol-admin/database/migrations/create_notifications_campaigns.sql:44` — Tracked copy of the admin panel's original migration: RLS policies let any auth.role() = 'authenticated' session INSERT (line 44), UPDATE (line 50) and DELETE (line 56) notifications_campaigns. It is not known whether these policies remain in production.
- `sources/onde-futebol-admin/src/NotificationsDashboard.jsx:451` — The bundled old admin panel inserts status 'scheduled' campaign rows directly from the browser with the anon-key Supabase client and the user's session, relying on those 'authenticated' policies.
- `docs/notifications.md:6` — Strongest source-visible control, stated but not shown: 'The notification tables are no longer reachable with the public anon key' after the v2 migration, whose SQL is not in this repository. The wording does not say whether 'authenticated' write policies were dropped.
- `services/own-auth.js:330` — Every signed-in app user receives an HS256 token with aud/role 'authenticated'. docs/own-auth.md:9-10 states that PostgREST and RLS accept it, so any surviving 'authenticated' write policy can be used by ordinary app users.
- `workers/campaign-scheduler.js:7` — Comment and lines 76-84 confirm that the old panel wrote these rows, status changes included, from the browser, and that the scheduler still handles rows written that way.
- `services/campaigns.js:51` — Even on the validated path, isUrlLike accepts any parseable scheme (javascript:, intent:, file:), so link_url is not limited to https or app deep links.

### Exact blockers

- The deployed RLS policies and table grants for public.notifications_campaigns and public.notification_journeys (anon and authenticated roles) are not in this repository. The bundled original migration grants 'authenticated' INSERT/UPDATE/DELETE. Whether onde-futebol-admin database/migrations/20261105_notifications_v2.sql dropped those policies, and what it set for notification_journeys, can only be checked against the owner's database or that repository.
- The body of notif_claim_due_campaigns (which statuses, scheduled_at condition and server_scope values it claims, and whether it accepts legacy rows with a NULL audience) is not in this repository. The NULL-scope claim is documented only by the comment at workers/campaign-scheduler.js:11-13.
- Impact only, not the trust gap: whether the mobile app opens data.url/data.link with non-https schemes depends on app code that is not in this repository.

### Bounded local resolution

Already done in the parent sandbox. The hunter's check (agents/h10-workers-chains/artifacts/out/check-1.txt) ran schedulerTick and runJourney. This verifier's check (agents/v3-30-onde-server-services-campaigns-js-execut/artifacts/out/check-1.txt) sent a legacy old-panel-shaped row (target_type 'all', no audience or server_scope, content that validateContent rejects) through the real executeCampaign to all dummy tokens and saw it marked 'sent'. Regression after a fix: the same harnesses must show validateContent/validateJourney errors, the row marked failed, and zero FCM calls.

### Owner-observed deployment check

Owner, read-only, in the Supabase SQL editor. (1) select tablename, policyname, roles, cmd, qual, with_check from pg_policies where tablename in ('notifications_campaigns','notification_journeys'). (2) select table_name, grantee, privilege_type from information_schema.role_table_grants where grantee in ('anon','authenticated') and table_name in ('notifications_campaigns','notification_journeys'). (3) select pg_get_functiondef('public.notif_claim_due_campaigns'::regproc). Confirmed if any policy lets anon or authenticated INSERT or UPDATE either table (for example the original 'Authenticated users can create campaigns' / 'can update campaigns' policies still exist), together with table privileges, and the claim function selects status 'scheduled' rows with scheduled_at <= now() and NULL server_scope. Disproved if only service_role can write both tables. Do not insert or update rows in production.

## N6. Google/Facebook sign-in issues sessions to soft-deleted accounts whose identities still match

`own-auth/onde_auth_sign_in/identity-branch-ignores-deleted_at` · affected boundary: own token issuance, OAuth/OIDC binding, account linking, session revocation

In onde_auth_sign_in (sql/own-auth/02_discord_and_supabase_sessions.sql), the branch for an existing identity looks up auth.identities by (provider, provider_id) and never checks auth.users.deleted_at. The only lifecycle check after the lookup is banned_until (lines 92-95). The function also refreshes the deleted account's identity_data, raw_user_meta_data and last_sign_in_at, then returns the user. ownAuth.signIn then calls newSession, which uses onde_auth_session_create (no lifecycle check) and signs a 1-hour HS256 access token. requireUser (middleware/auth.js:72-97) validates that token statelessly and never consults the database, so the token works on user routes until it expires. Every other session path rejects deleted users: onde_auth_session_refresh (sql 01:227-231), onde_auth_code_redeem (sql 02:157-159), which covers the Discord browser flow, onde_auth_session_from_supabase (sql 02:218) and onde_auth_user_update (sql 02:253). The email-link branch of the same function also excludes deleted_at (sql 02:58). The hunter's isolated local Postgres run reproduced this: after deleted_at was set with identities left intact, Google sign-in returned an access token and a refresh token, verifyAccessToken accepted the access token, and refreshing that session returned 401. The impact is limited to one access window per sign-in, and the attacker can repeat sign-in. It is real only if production deletion sets deleted_at and leaves the original provider identity intact. GoTrue's own admin soft-delete obfuscates identities.provider_id, and a hard delete cascades the identities rows. Either would make the lookup miss, and sign-in would then create a fresh account instead. The repository contains no account-deletion code.

**Claimed root cause.** sql/own-auth/02_discord_and_supabase_sessions.sql lines 46-53: the existing-identity branch of onde_auth_sign_in resolves v_user_id from auth.identities with no join to or predicate on auth.users.deleted_at. Lines 92-95 enforce only banned_until before the function returns onde_auth_user_json. services/own-auth.js:447-448 then unconditionally calls newSession, which goes through onde_auth_session_create (sql/own-auth/01_own_auth.sql:174-186, no lifecycle check). The access token is signed for the deleted user's id. The original definition in sql/own-auth/01_own_auth.sql (lines 156-159) has the same gap.

### Source trace

1. **entrypoint** `routes/own-auth.js:79` `POST /auth/google (POST /auth/facebook at line 80)` — An unauthenticated caller presents a valid Google ID token (or Facebook access token) for a provider account whose identity row still maps to a soft-deleted auth.users row.
2. **propagation** `services/own-auth.js:447` `ownAuth.signIn -> signInUser` — After provider verification, signInUser calls the onde_auth_sign_in RPC with the provider id.
3. **propagation** `sql/own-auth/02_discord_and_supabase_sessions.sql:46` `onde_auth_sign_in existing-identity branch` — The identity lookup returns the deleted user's id with no deleted_at predicate. Only banned_until is checked (lines 92-95), and the user JSON is returned.
4. **sink** `services/own-auth.js:448` `ownAuth.signIn -> newSession` — onde_auth_session_create inserts a session row and signAccessToken issues an access token and a refresh token for the deleted user. requireUser later accepts the access token statelessly.

### Verified evidence

- `sql/own-auth/01_own_auth.sql:229` — onde_auth_session_refresh revokes the session and returns null when the user has deleted_at set or is banned. Sign-in has no deleted_at equivalent.
- `sql/own-auth/02_discord_and_supabase_sessions.sql:157` — onde_auth_code_redeem refuses deleted or banned users, so the Discord browser flow (signInUser at services/own-auth.js:536, then code redeem) is not affected. Only the direct Google and Facebook sign-in is.
- `sql/own-auth/02_discord_and_supabase_sessions.sql:58` — The email-link lookup in the same function excludes deleted users (u.deleted_at is null). This shows the lifecycle predicate is intended but is missing from the identity branch at lines 46-53.
- `sql/own-auth/02_discord_and_supabase_sessions.sql:92` — The only lifecycle check after user resolution is banned_until. deleted_at is not checked.
- `sql/own-auth/02_discord_and_supabase_sessions.sql:218` — onde_auth_session_from_supabase also rejects deleted users, so sign-in is the only session-issuing path without the check.
- `middleware/auth.js:86` — requireUser only verifies the JWT (verifyAccessToken) and never checks deleted_at in the database. A token issued at sign-in is therefore accepted for its full 1-hour lifetime.
- `services/own-auth.js:408` — newSession calls onde_auth_session_create and sessionResponse with no lifecycle check of its own.

### Exact blockers

- The account-deletion mechanism used in production is not in this repository: no route, service or SQL here sets deleted_at or deletes users. With GoTrue's admin soft-delete (should_soft_delete), identities.provider_id is obfuscated, and with a hard delete the identities rows are removed by cascade. Either way the identity lookup at sql 02:46-48 would not match, and the flaw could not be reached. The issue is reachable only if deletion sets auth.users.deleted_at (or otherwise marks the account deleted) and leaves the original Google or Facebook identity row intact, for example through the admin panel, a direct SQL update, or a custom job. Which of these is used cannot be determined from source or local observation.
- The local behaviour is already observed in the promoted hunter artifact agents/h07-own-auth/artifacts/out/check-1.txt, section B (lines 17-23), on an isolated Postgres 16 with a minimal auth.* stand-in schema. That run cannot show that real GoTrue-managed deletions leave identities in that state.

### Bounded local resolution

Already observed in agents/h07-own-auth/artifacts/out/check-1.txt section B. On an isolated local Postgres loaded with the real sql/own-auth/01 and 02 functions and dummy users only: create a user through onde_auth_sign_in('google', 'dummy-sub', ...), then set auth.users.deleted_at = now() and leave auth.identities untouched. Call the real ownAuth.signIn('google', ...) with a stubbed verifier returning provider id 'dummy-sub'. Expected and observed: a session row is created, verifyAccessToken accepts the access token with sub equal to the deleted user's id, and refreshing that session returns 401. Control: repeat with the identity's provider_id obfuscated, as GoTrue soft-delete does, or with the identity row deleted. The lookup should then miss, and a new, distinct user id should be created. Stop at that record.

### Owner-observed deployment check

Owner check, read-only and non-destructive: identify how accounts are deleted (Supabase/GoTrue admin API with or without should_soft_delete, the admin panel, SQL scripts or scheduled jobs). Run this query: select u.id, u.deleted_at, i.provider, i.provider_id from auth.users u join auth.identities i on i.user_id = u.id where u.deleted_at is not null and i.provider in ('google','facebook'). Any row whose provider_id is a genuine provider subject (not an obfuscated hash) means that account can sign in again and receive tokens. Optionally, delete a dedicated test account through the production mechanism, then rerun the query for that account only.

## N7. /auth/logout answers 204 for a carried-over Supabase refresh token but leaves it usable

`own-auth/signOut/supabase-refresh-token-not-revoked` · affected boundary: own token issuance, OAuth/OIDC binding, account linking, session revocation

POST /auth/refresh accepts a live Supabase Auth refresh token (auth.refresh_tokens) as a session credential and turns it into a 180-day onde-server session. POST /auth/logout takes the same body shape ({refresh_token}), but signOut only calls onde_auth_session_revoke, and that function only updates public.onde_auth_sessions. For a Supabase refresh token nothing matches. The boolean result (false) is thrown away and the route answers 204. auth.refresh_tokens.revoked stays false, so anyone still holding that token, for example a thief who copied it before the user signed out, can later exchange it at /auth/refresh for a new 180-day onde session for the same user. The server behaviour is reproduced locally through the real route and the real SQL. Whether this has any real-world impact depends on whether a shipped client sends a Supabase refresh token to onde's /auth/logout instead of calling Supabase's own /logout, and that client code is not in this repository. The admin panels that are in the repository sign out through supabase.auth.signOut() (GoTrue), which does not reach this path.

**Claimed root cause.** services/own-auth.js signOut (lines 562-565) calls only onde_auth_session_revoke(sha256(token)), which updates only public.onde_auth_sessions rows whose refresh_hash or previous_hash match (sql/own-auth/01_own_auth.sql:245-250). It ignores the false result. Logout has no counterpart to the auth.refresh_tokens credential class that refresh() accepts through onde_auth_session_from_supabase (services/own-auth.js:466-474; sql/own-auth/02_discord_and_supabase_sessions.sql:196-201). Logout therefore does not revoke every refresh credential that /auth/refresh honours.

### Source trace

1. **entrypoint** `routes/own-auth.js:82` `POST /auth/logout` — Unauthenticated route: it passes req.body.refresh_token to auth.signOut and answers 204 whenever signOut resolves (handle() at lines 69-70).
2. **propagation** `services/own-auth.js:564` `ownAuth.signOut` — Only onde_auth_session_revoke({p_refresh_hash: sha256(token)}) is called. Its boolean result is discarded, so a token that matched nothing still resolves, and the route answers 204.
3. **propagation** `sql/own-auth/01_own_auth.sql:247` `onde_auth_session_revoke` — The UPDATE matches only public.onde_auth_sessions.refresh_hash and previous_hash. auth.refresh_tokens is never touched, so a Supabase refresh token stays revoked=false.
4. **sink** `sql/own-auth/02_discord_and_supabase_sessions.sql:199` `onde_auth_session_from_supabase` — A later /auth/refresh (services/own-auth.js:466-474) finds the token by `r.token = p_token and not r.revoked`, then inserts a new onde_auth_sessions row with a 180-day expiry for the same user (lines 227-229).

### Verified evidence

- `services/own-auth.js:466` — refresh() falls back to onde_auth_session_from_supabase for any token of 255 characters or fewer that is not an onde session, so a Supabase refresh token is a credential that /auth/refresh accepts.
- `sql/own-auth/02_discord_and_supabase_sessions.sql:222` — Only the refresh path revokes Supabase tokens (the whole auth.sessions family). Logout has no equivalent.
- `sql/own-auth/02_discord_and_supabase_sessions.sql:167` — The design comment says the apps and the website hold Supabase Auth refresh tokens that are carried over through /auth/refresh, so this credential class is expected to reach onde-server.
- `docs/own-auth.md:28` — Documents POST /auth/logout {refresh_token} -> 204 as the sign-out endpoint, and line 13 says the plan is to remove Supabase Auth (GoTrue) entirely. After that, onde's /auth/logout would be the only sign-out endpoint for a client still holding a Supabase token.
- `sources/onde-futebol-admin/src/App.jsx:8859` — Calibration: the in-repo admin panel (and sources/onde-futebol/admin-panel/src/App.jsx:2614) signs out with supabase.auth.signOut(), which is GoTrue's /logout and revokes the Supabase session. That client does not reach onde's /auth/logout.
- `services/own-auth.js:562` — signOut takes only the refresh token and has no access-token or session_id input with which to locate and revoke the Supabase auth.sessions row.

### Exact blockers

- Whether the shipped Android app or the website (client code that is not in this repository) ever calls onde-server POST /auth/logout while still holding a Supabase Auth refresh token, instead of Supabase's own /auth/v1/logout or first refreshing through onde's /auth/refresh. The only in-repo clients (the admin panels) use supabase.auth.signOut(), which does not reach this path. Without such a client call, no user's sign-out is actually left incomplete.
- Whether Supabase Auth (GoTrue) /logout is still deployed. If it has been removed, as docs/own-auth.md plans, then onde's /auth/logout is the only sign-out endpoint available for a not-yet-migrated Supabase token. This is a deployment fact.

### Bounded local resolution

Reproduced independently by verifier v3-08 (agents/v3-08-own-auth-signout-supabase-refresh-token/artifacts/out/check-1.txt). Setup: real server.js router plus the real sql/own-auth 01 and 02 functions on a throwaway Postgres 16 in the sandbox, seeded with a dummy user, an auth.sessions row and a live 12-character auth.refresh_tokens row. Results: POST /auth/logout {refresh_token: <supabase token>} -> 204, and auth.refresh_tokens.revoked stays f. POST /auth/refresh with the same token -> 200, with a new access token and refresh token for the same user id and an onde session expiring in 180 days. Control: POST /auth/logout with the onde-issued refresh token -> 204, the onde session is revoked, and a later refresh -> 401 invalid_refresh_token. The hunter's check (agents/h07-own-auth/artifacts/out/check-1.txt section C) agrees. No further local step can settle the client-behaviour blocker.

### Owner-observed deployment check

Owner check, non-destructive, with a dummy test account only. In the current production Android app and website builds, sign in with a session that still holds a Supabase Auth refresh token (a pre-migration install, or sign in through Supabase Auth), then sign out before any refresh happens. Inspect the client's network log or source to see whether sign-out sends POST https://<onde-server>/auth/logout with that Supabase refresh token, or calls Supabase's /auth/v1/logout. If it calls onde's /auth/logout, query `select revoked from auth.refresh_tokens where token = '<that test token>'` and confirm it stays false. Also confirm whether GoTrue's /auth/v1/logout is still served. A source fix either way: in signOut, when onde_auth_session_revoke returns false and the token is 255 characters or fewer, revoke the matching auth.refresh_tokens row and its auth.sessions family, the same way onde_auth_session_from_supabase does at sql 02:221-225.

## N8. Reel encoder accepts unauthenticated /compose jobs and writes public R2 reels when REEL_ENCODER_TOKEN is unset

`reel-encoder/server.js:authorised:token-fail-open` · affected boundary: network reachability, token fail-open, secret inheritance, container privileges

The reel-encoder is a separate Coolify app (Node http on 0.0.0.0:8080) that holds R2 write credentials. Its README gives it the public domain path https://api.ondeassistir.tv/reel-encoder. Its only access control on POST /compose is authorised() (reel-encoder/server.js:229-231): `return !TOKEN || req.headers['x-reel-token'] === TOKEN`, where TOKEN defaults to '' when REEL_ENCODER_TOKEN is unset (line 64). When the variable is empty, any caller who reaches the service can POST a multipart job (image plus apiFootballId, or key plus image0..N). The service runs ffmpeg and issues PutObject for the resulting MP4 and JPG thumbnail in the public R2 bucket, using the encoder's credentials. On the single-card path, composeAndUpload builds the key as social-media/reels/${apiFootballId}.mp4 from the raw form value. handleCompose sanitises apiFootballId only for the temp-directory name (line 179), while the multi path uses sanitiseReelKey (reel-compose.js:663,686). A caller can therefore also choose keys under other sub-prefixes, for example social-media/reels/multi/<key>.mp4, the object name of a combined reel. The retired Cloudflare Worker failed closed when the token was empty (worker/index.js:70,88). The direct server only logs a startup warning (server.js:269) and serves the request anyway. onde-server sends X-Reel-Token only when its own variable is set (services/reel.js:394), so a deployment with both sides unset runs without errors. I reproduced this independently in the sandbox against the unmodified handler. With the token unset, unauthenticated POSTs returned 200 and wrote social-media/reels/12345.{mp4,jpg} and social-media/reels/multi/day-2026-09-05.{mp4,jpg}. With the token set, a missing or wrong header returned 401 with no S3 calls, and the correct header returned 200. Exploitability in production depends on whether the deployed encoder has a non-empty token and is reachable at the documented public path, and neither fact is visible in the repository.

**Claimed root cause.** authorised() in reel-encoder/server.js treats an empty REEL_ENCODER_TOKEN as 'no authentication required' rather than refusing to serve /compose (fail-open), and the startup path only warns. Secondary, same path: composeAndUpload builds the single-card R2 key from the unsanitised apiFootballId, while the multi path sanitises its key with sanitiseReelKey.

### Source trace

1. **entrypoint** `reel-encoder/server.js:254` `http.createServer handler` — POST requests whose last path segment is /compose (e.g. /reel-encoder/compose via the Coolify proxy, or /compose after prefix stripping) are dispatched to the token check and then handleCompose.
2. **propagation** `reel-encoder/server.js:64` `module init` — TOKEN = process.env.REEL_ENCODER_TOKEN || ''; an unset or empty variable becomes the empty string.
3. **propagation** `reel-encoder/server.js:230` `authorised` — `return !TOKEN || req.headers['x-reel-token'] === TOKEN;` returns true for every request when TOKEN is empty, so line 257 never rejects.
4. **propagation** `reel-encoder/server.js:179` `handleCompose` — sanitiseReelKey(key || apiFootballId) is used only to name the temp dir (slug); the raw apiFootballId is kept for the upload.
5. **propagation** `reel-encoder/server.js:206` `handleCompose` — The caller's uploaded image, optional voice/cover and raw apiFootballId are passed to composeAndUpload.
6. **propagation** `services/reel-compose.js:563` `composeAndUpload` — videoKey = `social-media/reels/${apiFootballId}.mp4` (thumbKey likewise at 564), built from the raw caller value.
7. **sink** `services/reel-compose.js:497` `uploadToR2` — PutObjectCommand writes the caller-composed MP4 and JPG to the R2 bucket with the encoder's credentials; the returned URL is under R2_PUBLIC_BASE_URL.

### Verified evidence

- `reel-encoder/server.js:230` — Token check fails open when REEL_ENCODER_TOKEN is empty.
- `reel-encoder/server.js:255` — Source comment: nothing in front of the service checks the token any more (the Cloudflare Worker did), so this check is the one that counts.
- `reel-encoder/server.js:269` — An unset token only produces a console warning ('requests are unauthenticated'); the server still listens on 0.0.0.0 and serves /compose.
- `reel-encoder/worker/index.js:88` — The retired Worker rejected /compose when env.REEL_ENCODER_TOKEN was empty (fail-closed); same pattern at line 70 for /container-health.
- `reel-encoder/README.md:70` — Documented Coolify domain is https://api.ondeassistir.tv/reel-encoder, a public path on onde-server's domain (line 77: Coolify strips the prefix).
- `reel-encoder/README.md:84` — REEL_ENCODER_TOKEN is documented as Required because 'nothing else guards this URL'; this is a deployment instruction, not an enforced control.
- `services/reel.js:394` — onde-server sends X-Reel-Token only when its own REEL_ENCODER_TOKEN is set, so a both-unset deployment works silently.
- `services/reel-compose.js:563` — Single-card R2 key interpolates raw apiFootballId.
- `services/reel-compose.js:686` — The multi path builds its key from sanitiseReelKey output (line 663), showing the intended containment the single-card path lacks.
- `services/reel-compose.js:593` — sanitiseReelKey collapses anything outside [A-Za-z0-9._-] (including '/') to '-'; it is not applied to the single-card key.

### Exact blockers

- Whether the production reel-encoder Coolify app has a non-empty REEL_ENCODER_TOKEN in its runtime environment is a deployment setting not present in the repository; with a non-empty token the /compose path returns 401 to callers without the secret.
- Whether https://api.ondeassistir.tv/reel-encoder (or another externally reachable address) actually routes to the reel-encoder container in production is an owner-observed proxy/domain fact; the README states it but no proxy configuration is committed.

### Bounded local resolution

Done independently in the parent sandbox: agents/v3-09-reel-encoder-server-js-authorised-token/artifacts/out/check-1.txt (harness scratch/verify-encoder.mjs, run with NODE_OPTIONS=--disable-wasm-trap-handler because undici's llhttp wasm could not reserve memory under the 2 GiB AS limit). A byte-identical copy of reel-encoder/server.js, with only the './services/reel-compose.js' import pointed at the repo's services/reel-compose.js (the image's COPY layout), was loaded with http.createServer captured and the real handler driven in memory, using the parent S3 stub and /usr/bin/ffmpeg. Token unset, no X-Reel-Token: apiFootballId=12345 returned 200 with PutObject social-media/reels/12345.mp4 and .jpg, and apiFootballId=multi/day-2026-09-05 returned 200 with PutObject social-media/reels/multi/day-2026-09-05.mp4 and .jpg. REEL_ENCODER_TOKEN=dummy-token: a missing header and a wrong header each returned 401 with no S3 calls, and the correct header returned 200 with the expected PutObject. No further local step can decide the deployment facts.

### Owner-observed deployment check

The owner checks these without sending any request to the encoder. (1) In Coolify, open the reel-encoder app's runtime environment and confirm REEL_ENCODER_TOKEN is present and non-empty. (2) In the container's current startup log, confirm that '[reel-encoder] REEL_ENCODER_TOKEN is unset — requests are unauthenticated' does not appear. (3) Confirm that onde-server's REEL_ENCODER_TOKEN matches. (4) In Coolify's domain/proxy settings, confirm whether api.ondeassistir.tv/reel-encoder routes to this container, and whether port 8080 is published on the host. If the token is empty and the route is public, the finding is confirmed for production. If the token is set, the fail-open remains a latent hardening defect: make authorised() fail closed (refuse to start, or return 503/401 on /compose and /container-health when TOKEN is empty), compare in constant time, and apply sanitiseReelKey to apiFootballId in composeAndUpload's key construction.

## N9. Dot segments in imageId let DELETE /cloudflare/images/:imageId send DELETEs to other Cloudflare API paths with the server token

`routes/cloudflare.js:DELETE-images-imageId:unencoded-path-interpolation` · affected boundary: duplicate router mount, one without Basic Auth; imageId into Cloudflare API path

Express 4 percent-decodes route parameters, so a request path segment such as ..%2F..%2Fstream%2Fx reaches the handler as req.params.imageId = '../../stream/x'. routes/cloudflare.js:183 puts that value into `https://api.cloudflare.com/client/v4/accounts/${CLOUDFLARE_ACCOUNT_ID}/images/v1/${imageId}` and does no encoding, no dot-segment rejection and no allowlist. fetch parses the URL with the WHATWG parser, which resolves the dot segments. The upstream DELETE that carries `Authorization: Bearer CLOUDFLARE_API_TOKEN` therefore goes to a path the caller picks: another resource under /client/v4/accounts/<account>/ (stream, workers/scripts and so on), or, with more '..' segments, a path outside the account prefix such as /client/v4/user/tokens/<id>. The router has no auth of its own. It is mounted with no middleware at /cloudflare (server.js:160), so an anonymous caller can reach it. It is also mounted behind the shared Basic credential at /admin/cloudflare (server.js:161), where a credential holder can go beyond the Images-only delete the admin panel offers. The older baseline (sources/onde-futebol/cloudflare_router.js:183) has the same interpolation but was mounted only behind Basic Auth (sources/onde-futebol/server.js:393). A sandbox check confirmed the outbound URL and the bearer token. Whether a DELETE outside Images does anything depends on the deployed token's permission scope, which is not in the repository. Anonymous deletion inside images/v1 through the unauthenticated mount is a separate root cause (the duplicate mount without auth) and is not counted here.

**Claimed root cause.** routes/cloudflare.js:179-183 takes the decoded :imageId from req.params and puts it into the Cloudflare API URL with no encodeURIComponent per segment and no rejection of '.', '..', '?' or '#'. The caller therefore controls the normalized path of an authenticated DELETE sent with CLOUDFLARE_API_TOKEN (line 187).

### Source trace

1. **entrypoint** `server.js:160` `app.use('/cloudflare', cloudflareRouter)` — Anonymous mount with no middleware. The same router is also mounted at server.js:161 behind requireBasicAuth.
2. **propagation** `routes/cloudflare.js:179` `router.delete('/images/:imageId') handler` — imageId comes from req.params. Express 4 decodes it with decodeURIComponent after matching one raw segment, so '..%2F..%2Fstream%2Fx' becomes '../../stream/x'. checkCloudflareConfig (line 11) only checks that the environment is set.
3. **sink** `routes/cloudflare.js:183` `fetch(`.../accounts/${CLOUDFLARE_ACCOUNT_ID}/images/v1/${imageId}`, {method:'DELETE'})` — The decoded value goes into the URL without encoding. WHATWG URL parsing resolves it to /client/v4/accounts/<account>/stream/x, or with more '..' segments to /client/v4/user/..., and the DELETE is sent with the server bearer token (line 187).

### Verified evidence

- `routes/cloudflare.js:183` — `https://api.cloudflare.com/client/v4/accounts/${CLOUDFLARE_ACCOUNT_ID}/images/v1/${imageId}`: imageId is interpolated with no encoding or validation.
- `routes/cloudflare.js:187` — The upstream DELETE carries `Authorization: Bearer ${CLOUDFLARE_API_TOKEN}`.
- `server.js:161` — The same router is also mounted behind requireBasicAuth at /admin/cloudflare, so the traversal works on both mounts.
- `sources/onde-futebol-admin/src/App.jsx:721` — Only the admin panel client restricts ids to [a-zA-Z0-9-_/.]. The server enforces no equivalent check.
- `sources/onde-futebol/server.js:393` — Calibration baseline: the older service mounted the same router (cloudflare_router.js:183 has the same interpolation) only behind basicAuth. The traversal pattern is shared, and the anonymous mount is new.

### Exact blockers

- The permission scope of the deployed CLOUDFLARE_API_TOKEN is not in the repository. If it is limited to Cloudflare Images edit on this account, a traversed DELETE to stream, workers, user/tokens and similar paths is rejected by Cloudflare, and the traversal adds nothing beyond what the in-scope Images delete already allows.
- Whether the deployed reverse proxy in front of the Coolify container passes encoded slashes (%2F) in the request path to Express unchanged is a deployment fact the repository does not show. Some proxies reject or decode them.
- Locally, only the outbound URL and the bearer were observed, using parent stand-ins for express (decodeURIComponent param decoding, matching Express 4) and fetch (a recorder). The normalized target came from Node's WHATWG URL parser, because undici could not be instantiated under the sandbox memory limit. No request to the Cloudflare API may be made. Local result: agents/v3-10-routes-cloudflare-js-delete-images-image/artifacts/out/check-1.txt.

### Bounded local resolution

Run agents/v3-10-routes-cloudflare-js-delete-images-image/scratch/h1.mjs under tools/sandbox.sh with dummy CLOUDFLARE_* and HTTP_* values. Before the fix (observed in check-1.txt): anonymous DELETE /cloudflare/images/..%2F..%2Fstream%2Fdummyvideo records the upstream DELETE https://api.cloudflare.com/client/v4/accounts/dummyacct0001/stream/dummyvideo; ..%2F..%2F..%2F..%2Fuser%2Ftokens%2Fdummytoken records https://api.cloudflare.com/client/v4/user/tokens/dummytoken; %2E%2E variants record /accounts/dummyacct0001/workers/scripts/dummyscript; dummy Basic on /admin/cloudflare gives the same result; anonymous /admin/cloudflare returns 401 with no upstream call. After the fix (each id segment validated against ^[A-Za-z0-9._-]+$, '.'/'..' rejected, and each segment passed through encodeURIComponent), assert that the route returns 400 for every traversal payload with no recorded fetch, and that logos%2Fteam-33.png still records .../images/v1/logos/team-33.png.

### Owner-observed deployment check

Non-destructive and owner-observed only. (1) In the Cloudflare dashboard, open My Profile or Account > API Tokens, select the token used as CLOUDFLARE_API_TOKEN and read its Permissions and Resources. If it grants anything beyond Account > Cloudflare Images > Edit for this one account (for example Stream, Workers Scripts, R2, DNS, Account Settings, or User > API Tokens), those DELETE endpoints are reachable through the traversal. (2) Check the reverse proxy configuration (Coolify/Traefik) for handling of encoded slashes, or look in the proxy access logs for an existing legitimate /admin/cloudflare/images/<folder>%2F<file> DELETE that reached the app with status 200. Do not send traversal requests to production.

## N10. Anonymous /app/heartbeat records app activity for any caller-supplied user_id

`routes/fcm.js:app-heartbeat-anonymous-user-id` · affected boundary: user_id ownership binding of tokens and subscriptions

POST /app/heartbeat is mounted with no authentication (server.js:165 mounts fcmRouter at '/', and the route has no middleware). It takes user_id, and optionally fcm_token, device_type and app_version, from the request body. It forwards them unchanged to the service-role RPC notif_touch_activity, and nothing compares them with an authenticated identity. The route comment and docs/notifications.md say this RPC feeds app_user_activity.last_seen_at. That value drives the 'inactive' journeys: require_heartbeat is on by default, so only users with at least one heartbeat are considered. It also drives the inactiveForDays and activeWithinDays audience segments. An anonymous caller who knows a victim's user UUID could therefore mark the victim as active, or as a heartbeat user. That would change which lifecycle pushes the victim gets or is left out of. The docs say ids that match no known user or device are ignored, so forging rows for unknown ids is unlikely. Whether the RPC also binds or rebinds p_fcm_token to p_user_id is unknown. A local sandbox run of the real server.js routes reproduced the route-side behaviour: anonymous calls return 200 and invoke notif_touch_activity with the victim's p_user_id and a caller-chosen p_fcm_token. The rate limiter keys on the same caller-chosen value. So an anonymous caller can also use up a victim's 20-per-minute bucket, and the victim's real heartbeats then get 429 for that minute. The RPC body is not in this repository, so what it actually writes is unverified.

**Claimed root cause.** routes/fcm.js:380-394 accepts user_id (and fcm_token) from an unauthenticated request body and passes them as p_user_id and p_fcm_token to a service-role RPC that records app activity. No requireUser check binds them to req.user.id. heartbeatAllowed (routes/fcm.js:21-29, called at 385) keys on the same caller-chosen value, so it limits per claimed identity, not per caller.

### Source trace

1. **entrypoint** `routes/fcm.js:380` `router.post('/app/heartbeat'), fcmRouter mounted at '/' with no middleware (server.js:165)` — Public route with no authentication middleware. Any internet caller can reach it.
2. **propagation** `routes/fcm.js:381` `heartbeat handler body destructuring` — user_id, fcm_token, device_type and app_version come from req.body with no identity check. Line 385 rate-limits on String(user_id || fcm_token), a value the caller chooses.
3. **sink** `routes/fcm.js:389` `supabase.rpc('notif_touch_activity', { p_user_id, p_platform, p_app_version, p_fcm_token })` — The service-role client (RLS bypassed) runs the activity-recording RPC with the caller's user_id and token. Its writes are defined outside this repository.

### Verified evidence

- `server.js:165` — app.use('/', fcmRouter) mounts the FCM routes with no auth middleware.
- `routes/fcm.js:376` — The route comment says it feeds app_user_activity.last_seen_at, which the 'not opened for N days' journeys use.
- `routes/fcm.js:390` — p_user_id: user_id ? String(user_id).slice(0, 100) : null. The caller's value is only truncated.
- `routes/fcm.js:393` — p_fcm_token: the caller-chosen token is passed alongside the caller-chosen user id.
- `routes/fcm.js:21` — heartbeatAllowed keys on the caller-supplied id. 20 calls a minute for a victim's id make the victim's own heartbeats return 429 for that minute.
- `docs/notifications.md:64` — require_heartbeat (default on): inactive journeys only consider users whose app has called POST /app/heartbeat at least once.
- `docs/notifications.md:118` — A token-only call counts as an open for the token's user. Ids that match no known user or device are ignored. The docs call the route public with a per-user/device limit, which suggests no arbitrary rows for unknown ids.
- `routes/notifications-v2.js:368` — The admin user view reads app_user_activity by user_id, so this table is product state shown and used by admin tooling.
- `services/audience.js:157` — The activity and audience SQL (notifications v2) lives in the onde-futebol-admin migration 20261105_notifications_v2.sql, not in this repository.

### Exact blockers

- The definition of notif_touch_activity is not in this repository. It lives in onde-futebol-admin database/migrations/20261105_notifications_v2.sql. Unknown: what it writes for p_user_id (for example an upsert of app_user_activity.last_seen_at, or a first-heartbeat flag), whether it checks that the id exists, and whether passing both p_user_id and p_fcm_token binds or moves that token to the user.
- How notif_audience_page and the inactive-journey selection read app_user_activity (inactiveForDays, activeWithinDays, require_heartbeat) is not source-visible here. The effect on which users get or are left out of pushes therefore cannot be traced end to end.
- The route side is reproduced locally: anonymous 200 with the victim's p_user_id and a caller-chosen p_fcm_token forwarded to the RPC; the limiter keys on the caller-chosen id (21st call 429, another id 200); a missing RPC returns 202. See agents/v3-11-routes-fcm-js-app-heartbeat-anonymous-us/artifacts/out/check-1.txt, pending parent promotion. The database effect cannot be observed without the external migration.

### Bounded local resolution

Apply onde-futebol-admin database/migrations/20261105_notifications_v2.sql to a disposable local Postgres. Seed two dummy users A and B and one user_fcm_tokens row for B ('victim-device-token'), and set B's app_user_activity.last_seen_at 30 days back, or leave it with no row. As service_role, call notif_touch_activity(p_user_id => B, p_platform => null, p_app_version => null, p_fcm_token => null). Check whether B's last_seen_at, or its heartbeat marker, changes. Then call it with p_user_id => B and p_fcm_token => 'attacker-device-token', and with p_user_id => A and p_fcm_token => 'victim-device-token'. Check whether user_fcm_tokens gains a row for B or moves B's token to A. Finally, run notif_audience_page with {mode:'segment', inactiveForDays:14} and the inactive-journey candidate query before and after the call, and check whether B drops out. Also call with a random unknown UUID and confirm that no row is created. Route-side behaviour is already shown in agents/v3-11-routes-fcm-js-app-heartbeat-anonymous-us/artifacts/out/check-1.txt.

### Owner-observed deployment check

The owner runs SELECT pg_get_functiondef('public.notif_touch_activity'::regproc) in the Supabase SQL editor for the deployed project (read-only). The owner confirms which tables and columns it writes for p_user_id and p_fcm_token, whether it ignores unknown ids, and whether it changes user_fcm_tokens.user_id. The owner also reads the definitions of notif_audience_page and the journey selection function to confirm they use app_user_activity.last_seen_at. Do not send heartbeats to the deployed endpoint.

## N11. No-op ensureAdmin lets anonymous callers attempt service-role inserts and overwrites of rows in the matches table

`routes/fixtures.js:ensureAdmin:no-op` · affected boundary: missing admin middleware and no-op ensureAdmin

routes/fixtures.js defines ensureAdmin as a pass-through (line 35), so POST /fixtures/add-match, POST /fixtures/refresh-match/:match_id and GET /fixtures/search-matches accept anonymous requests. server.js:145 mounts the fixtures router with no auth middleware, and only cors and express.json run before it. add-match takes a caller-chosen api_football_id, fetches that fixture from API-Football with the server key, and passes the result to supabase.from('matches').upsert() through the service-role client (db.js:8). refresh-match looks up an existing row by match_id, re-fetches its fixture, and calls supabase.from('matches').update(...).eq('match_id', ...). The caller chooses only the fixture id or the match_id. The data written comes from API-Football, not from the caller. transformFixture is an identity placeholder (line 36), so the object sent to PostgREST keeps API-Football's nested shape {fixture, league, teams, goals, score}. Every other source-visible reader and writer of matches uses flat columns: api_football_id, match_status, home_team, away_team, kickoff, league_id and league. Of the five nested keys, only `league` appears anywhere in the source as a matches column. Both handlers ignore the {error} returned by supabase and always answer 200 {success:true}, so a success response does not show that a row was written. Whether anonymous callers can actually create or overwrite matches rows depends on whether the deployed matches schema accepts these keys. If it does, the rows feed public listings and the push-notification and live-sync workers. search-matches by itself only repeats the anonymous API-Football proxying that GET /fixtures already offers, so it adds no new boundary crossing. The same no-op ensureAdmin is copied from the legacy baseline sources/onde-futebol/fixtures_router.js:47, so these routes were never protected.

**Claimed root cause.** routes/fixtures.js:35 implements ensureAdmin as (req, res, next) => next(). The admin-only match routes at lines 447, 462 and 473 therefore run for anonymous callers and reach service-role update and upsert calls on the matches table (lines 457 and 480). The write payload is the unmodified API-Football fixture object, because transformFixture at line 36 is an identity function.

### Source trace

1. **entrypoint** `server.js:145` `app.use('/fixtures', fixturesRouter)` — The fixtures router is mounted for anonymous internet callers with no auth middleware. Only cors (line 59) and express.json (line 90) run before it.
2. **propagation** `routes/fixtures.js:35` `ensureAdmin` — The placeholder middleware always calls next(), so the routes guarded by it perform no authentication or authorization check.
3. **propagation** `routes/fixtures.js:475` `router.post('/add-match')` — The caller-chosen api_football_id from req.body is fetched from API-Football with the server x-apisports-key. transformFixture (identity) returns the nested upstream object unchanged.
4. **sink** `routes/fixtures.js:480` `supabase.from('matches').upsert(matchData)` — The nested upstream fixture object is sent as an upsert to matches through the service-role client on behalf of an anonymous caller. The returned error is ignored and the handler always responds {success:true}.

### Verified evidence

- `routes/fixtures.js:35` — const ensureAdmin = (req, res, next) => next(); is a no-op guard on refresh-match (line 447), search-matches (line 462) and add-match (line 473).
- `routes/fixtures.js:36` — const transformFixture = (fixture) => fixture; so the raw API-Football shape {fixture, league, teams, goals, score} is the write payload.
- `routes/fixtures.js:457` — refresh-match: await supabase.from('matches').update(updatedMatch).eq('match_id', match_id); the error is ignored and the response is always {success:true}.
- `db.js:8` — The shared supabase client is created with SUPABASE_SERVICE_KEY, so RLS does not restrict these writes.
- `workers/live-sync.js:168` — The live-sync worker upserts flat rows into matches with onConflict 'api_football_id', using columns such as match_status, live_events and league_round.
- `routes/social.js:189` — A reader selects the flat matches columns api_football_id, home_team, away_team, league, kickoff, match_status, league_round_translated, league_id and broadcasts. No source names fixture, teams, goals or score as matches columns.
- `sources/onde-futebol/fixtures_router.js:47` — The legacy baseline has the identical no-op ensureAdmin, so these routes were never protected in the predecessor either.

### Exact blockers

- The matches table DDL is not in the repository. Only sources/onde-futebol/database/migration_new_notification_events.sql:17 alters it, adding lineups_available_at. Source alone cannot show whether PostgREST accepts an upsert or update whose top-level keys are fixture, league, teams, goals and score. If any key is not a column, PostgREST rejects the whole request (PGRST204) and nothing is written. The upsert also has no match_id or onConflict, so required-column constraints cannot be determined from source.
- Local sandbox evidence cannot settle this. In agents/v3-15-routes-fixtures-js-ensureadmin-no-op/artifacts/out/check-1.txt, anonymous POST /fixtures/add-match and POST /fixtures/refresh-match/1 reached matches.upsert and matches.update with the nested payload and returned 200 {success:true}. They returned the same 200 {success:true} when the stubbed client returned a PGRST204 unknown-column error. So the HTTP response does not show whether a row was written, and the stub applies no schema.

### Bounded local resolution

With the owner's exported DDL for public.matches (columns, NOT NULL constraints, primary key), start a throwaway local Postgres plus PostgREST on a loopback-only network. Then send the exact recorded bodies from agents/v3-15-routes-fixtures-js-ensureadmin-no-op/artifacts/out/check-1.txt. First, POST /matches with Prefer: resolution=merge-duplicates and body {"fixture":{...},"league":{...},"teams":{...},"goals":{...},"score":{...}}. Second, PATCH /matches?match_id=eq.1 with the same body against a seeded dummy row. Record whether each is rejected (PGRST204 unknown column, or a NOT NULL violation) or applied, and if applied, which columns changed. Use only dummy rows and discard the database afterwards.

### Owner-observed deployment check

The owner checks the definition of public.matches (Supabase dashboard > Table editor > matches, or information_schema.columns) for columns named fixture, teams, goals or score, and for the type of league. They also check whether match_id has a default. If all five keys are columns and the required columns are satisfiable, anonymous callers can insert rows for arbitrary API-Football fixtures and overwrite those columns on existing rows. Without sending any requests, the owner can also review PostgREST/API logs for POST or PATCH on matches originating from the server around anonymous POST /fixtures/add-match or /fixtures/refresh-match calls, and see whether they returned 2xx or 4xx. Whatever the schema shows, the source fix is the same: replace ensureAdmin with the existing admin middleware (requireBasicAuth or the ops-admin check) and check the supabase {error} before responding.

## N12. /auth limiter is keyed on a caller-supplied cf-connecting-ip header, so it can be bypassed or used to lock out a chosen client's sign-in and refresh

`routes/own-auth.js:clientKey:unconditional-cf-connecting-ip-trust` · affected boundary: caller-controlled cf-connecting-ip / X-Forwarded-For headers versus the only abuse control on the own-auth endpoints

All /auth routes (google, facebook, refresh, logout, user GET/PUT, code, discord, discord/callback) share one abuse control: a limit of 20 requests a minute per key, held in process memory. clientKey (routes/own-auth.js:45-54) takes that key from the cf-connecting-ip request header whenever the header is present. It does not check that the request came from Cloudflare, and it does not check the value's format or length. server.js sets no trust proxy and has no middleware that sanitises headers before app.use('/auth', ...) at line 143. If the deployed ingress passes a caller-supplied CF-Connecting-IP through to Express, two things follow. (1) An anonymous caller who sends a new value on each request is never limited. Each /auth/facebook request then makes a Graph debug_token call that carries the app id and app secret, and other routes make Discord exchanges and service-role RPCs, all with no cap. (2) A caller who sends another client's address as the value fills that client's bucket, so the victim's /auth/refresh and sign-in requests get 429 for the rest of each window while the attacker keeps going. To aim this, the attacker needs the victim's key (their public IP, or the address the proxy appends). This was reproduced locally against the real server.js. The repository does not establish whether production lets a client-supplied CF-Connecting-IP reach Express. The deployment docs suggest api.ondeassistir.tv resolves straight to the Vultr/Coolify origin, not to a Cloudflare edge. The limiter is not what stops credential guessing: refresh tokens and one-time codes are 32 random bytes, and code redemption also needs the PKCE verifier. Its security role is limiting cost and amplification, plus the per-client lockout.

**Claimed root cause.** routes/own-auth.js clientKey (lines 45-47) returns req.get('cf-connecting-ip') without condition whenever the header is present. That value is the only input to the key that rateLimited (line 27) uses for every /auth handler (lines 67 and 90). No source-visible layer ensures that only Cloudflare can set the header: there is no trust proxy setting, no check of the remote address against Cloudflare's ranges, no header stripping in server.js, and no ingress configuration in the repository.

### Source trace

1. **entrypoint** `server.js:143` `app.use('/auth', createOwnAuthRouter())` — The /auth router is mounted for anonymous callers. Before it, server.js has only cors (line 59) and express.json (line 90). It sets no trust proxy and does no header sanitising.
2. **propagation** `routes/own-auth.js:67` `createOwnAuthRouter handle()` — Every JSON /auth route calls rateLimited(clientKey(req)) before doing any work. The redirect handler at line 90 does the same for /auth/discord and /auth/discord/callback.
3. **propagation** `routes/own-auth.js:46` `clientKey` — req.get('cf-connecting-ip') is read and returned trimmed at line 47 whenever it is present. The X-Forwarded-For fallback and the req.ip fallback are then never reached.
4. **sink** `routes/own-auth.js:27` `rateLimited` — The hits map is keyed on the caller-chosen value. An unseen key starts a fresh count at line 31, so a rotated value is never limited. A forged value equal to another client's key raises that client's count past LIMIT at line 38, and the handler then returns 429 too_many_requests.

### Verified evidence

- `routes/own-auth.js:42` — The comment says onde-server does not set trust proxy and relies on Cloudflare's header first. That assumption holds only if every request passes through Cloudflare and the origin cannot be reached any other way.
- `routes/own-auth.js:47` — if (cf) return cf.trim(); accepts any caller-supplied value, with no check of its source, format or length.
- `test/own-auth.test.js:262` — The unit test asserts that cf-connecting-ip overrides X-Forwarded-For. The limiter test at lines 252-254 shows that a different cf-connecting-ip value gets a fresh bucket.
- `docs/coolify-deploy.md:148` — Deployment instructions say to point the DNS A record at the Vultr IP so Coolify's proxy can get the Let's Encrypt certificate. Cloudflare is not mentioned as an edge proxy.
- `docs/coolify-deploy.md:205` — Containers cannot reach https://api.ondeassistir.tv because it is the server's own public IP. This suggests the hostname resolves to the origin, not to Cloudflare.
- `docs/coolify-deploy.md:49` — An optional Ports Mappings 3000:3000 setting bypasses the proxy and publishes Express on the host directly. Both cf-connecting-ip and X-Forwarded-For would then be fully controlled by the caller.
- `services/own-auth.js:105` — Each /auth/facebook request that gets past the limiter makes a Graph debug_token call whose URL carries appId|appSecret, followed by a /me call when the token is valid.

### Exact blockers

- The repository does not show whether production api.ondeassistir.tv is proxied by Cloudflare, or whether the Vultr origin (Coolify's proxy on 443, or a published host port 3000) accepts direct connections from the internet.
- The repository holds no Coolify proxy (Traefik/Caddy) configuration. So it is not known whether the deployed ingress passes, overwrites or strips a client-supplied CF-Connecting-IP header before it reaches Express. That decides whether the limiter key is caller-controlled in production.

### Bounded local resolution

Done in the parent sandbox against the real server.js with stubbed dependencies and req.ip fixed at the proxy address 10.0.1.5 (agents/v3-17-routes-own-auth-js-clientkey-uncondition/artifacts/out/check-1.txt). Results:
- Control: 25 headerless POST /auth/refresh requests gave 20 x 400 and 5 x 429.
- 50 POST /auth/refresh requests, each with a different cf-connecting-ip, all returned 400 (none 429).
- 40 POST /auth/facebook requests with rotating cf-connecting-ip produced 40 recorded Graph debug_token calls that carry the dummy app secret.
- A victim keyed by X-Forwarded-For 203.0.113.50 got 400 missing_token before the attack and 429 too_many_requests after 21 attacker requests forging cf-connecting-ip: 203.0.113.50.
This matches the hunter's agents/h14-auth-limiter/artifacts/out/check-1.txt. Regression test for a fix: when the request's remote address is outside the configured Cloudflare ranges, a forged cf-connecting-ip must be ignored, so 21 requests from one socket address get 429 whatever the header says.

### Owner-observed deployment check

Owner-observed, non-destructive checks:
1. Run dig +short api.ondeassistir.tv and confirm whether it returns Cloudflare anycast addresses or the Vultr origin IP.
2. In Coolify, confirm whether onde-server has a Ports Mappings entry (such as 3000:3000). Check whether the host firewall allows inbound 80/443/3000 from anywhere or only from Cloudflare's ranges.
3. Review the Coolify proxy (Traefik/Caddy) configuration for any rule that sets or strips CF-Connecting-IP.
4. Temporarily log req.get('cf-connecting-ip') and req.socket.remoteAddress for /auth/refresh. Then send a single POST /auth/refresh {} with the header 'CF-Connecting-IP: 192.0.2.1' from an owner-controlled machine, once to the public hostname and once directly to the origin IP with the Host header set. If 192.0.2.1 appears in the log for either request, the limiter key is caller-controlled in production. Remove the logging afterwards.

## N13. Anonymous API-Football proxy routes make uncached calls with the server key on every request, with no per-client limit

`routes/public-proxies:anonymous-api-football-no-rate-limit` · affected boundary: per-request paid upstream calls and unbounded caches

Several routes that need no authentication call API-Football with the server's API_FOOTBALL_KEY on every request. There is no response cache and no per-client limit in front of them. GET /fixtures?id=N makes 5 upstream calls per request (fixtures, events, lineups, statistics, players). Each of these makes 1 upstream call per request: GET /fixtures?team=&last|next=, GET /fixtures/{rounds,events,lineups,players,statistics,predictions,odds}, GET /predictions?fixture= and GET /leagues?id= (when the league exists in the leagues table). GET /standings and GET /fixtures-rounds normally use a memory cache and a DB cache, but any caller can send ttl=0 to skip both and force a fresh upstream call. League or season strings the server has not seen before also miss the cache. Player leaderboards for league and season pairs with no stored rows fall back to a live call. The repository defines a rateLimit middleware, but nothing mounts it, and Express sets no global limiter. The 400 ms throttle in services/api-football.js only covers the live-sync worker, which uses the same key. Sustained anonymous traffic can therefore spend the API-Football quota that the live-sync worker also depends on. Whether that actually exhausts the quota depends on the plan's limits and on any edge rate limit or cache, and neither is in the repository.

**Claimed root cause.** The public data-proxy routes call fetch or axios directly with process.env.API_FOOTBALL_KEY. They have no response cache (or one that a caller-controlled ttl=0 bypasses) and no per-client rate limit. The only generic limiter, rateLimit in middleware/auth.js:158, is never mounted on any route or app.use. The throttle in services/api-football.js applies only to its own callers (workers/live-sync.js), not to the routes, so route traffic and the worker draw on the same key's quota with no source-visible budget between them.

### Source trace

1. **entrypoint** `server.js:145` `app.use('/fixtures', fixturesRouter)` — The fixtures router is mounted with no auth or rate-limit middleware. /predictions (line 144), /fixtures-rounds (148), /leagues (149) and /standings (150) are mounted the same way. The only global middleware is cors and express.json (lines 59 and 90).
2. **propagation** `routes/fixtures.js:54` `router.get('/') id branch` — When id is set and ids is not, five fetchFromApi calls run in parallel for every request (lines 56-62). The results are not cached.
3. **propagation** `routes/standings.js:137` `publicRouter.get('/')` — forceFresh = ttl === '0' comes straight from the anonymous query string. getCachedStandings (lines 100-122) then skips the memory and standings_cache lookups and calls fetchStandingsFromAPI every time. routes/fixtures-rounds.js:69 does the same for rounds.
4. **sink** `routes/fixtures.js:27` `fetchFromApi` — Calls fetch to https://v3.football.api-sports.io with the header x-apisports-key: API_FOOTBALL_KEY (line 16). Each anonymous request triggers one paid upstream call per invocation.

### Verified evidence

- `middleware/auth.js:158` — rateLimit (100 requests per minute per req.ip) is defined, but no route or app.use mounts it. The only other limiters are local to routes/own-auth.js (sign-in) and the heartbeat in routes/fcm.js.
- `routes/predictions.js:35` — axios.get to API-Football /predictions with the server key on every anonymous request. There is no cache.
- `routes/fixtures-rounds.js:69` — A caller-supplied ttl=0 sets forceFresh and skips both the memory cache and the rounds_cache table before the upstream fetch.
- `routes/leagues.js:153` — For an existing league id, fetch to API-Football /leagues?id= runs on every request with no cache.
- `routes/players.js:359` — When the leaderboard table has no rows for the caller's league and season, the route makes a live API-Football call each time.
- `workers/live-sync.js:119` — The live-sync worker calls API-Football through services/api-football.js with the same key and backs off on 429. Route traffic that exhausts the quota therefore also degrades match syncing.
- `routes/standings.js:105` — The memory and DB cache checks are skipped when forceFresh is true, so ttl=0 always reaches the upstream fetch at line 94.

### Exact blockers

- The API-Football plan's daily and per-minute request quota, and what happens when it is exceeded (hard 429 or paid overage), are not in the repository. Whether anonymous traffic can exhaust the quota shared with workers/live-sync.js cannot be decided from source.
- Whether an edge layer in front of the Coolify deployment (Cloudflare, WAF, or Traefik middleware) rate-limits or caches GET /fixtures, /predictions, /standings, /fixtures-rounds and /leagues is not visible in source. Such a layer would bound or remove the shared impact.

### Bounded local resolution

Observed in the sandbox through the real server.js routing (agents/v3-18-routes-public-proxies-anonymous-api-foot/artifacts/out/check-1.txt). 120 sequential anonymous GET /predictions?fixture=1 requests from one IP all returned 200 and made 120 axios calls carrying x-apisports-key. GET /fixtures?id=1 made 5 upstream calls per request (10 for 2 requests). Each of /fixtures?team=33&last=5, /fixtures/events, /fixtures/odds and /leagues?id=39 made 1 upstream call per request. Plain /standings made 1 call across 3 requests (cached), but /standings?...&ttl=0 and /fixtures-rounds?...&ttl=0 made 1 call per request (3 for 3). Nothing more can be decided locally.

### Owner-observed deployment check

The owner checks the API-Football dashboard for the plan's daily and per-minute limits, the overage policy, and recent usage split by caller if available. The owner also checks the Cloudflare and Coolify Traefik configuration for any per-IP rate limit or cache rule on /fixtures, /predictions, /standings, /fixtures-rounds, /leagues and /players. The live service does not need to be probed. If neither layer bounds anonymous request volume, the fix is to mount a per-IP limiter on these routers, ignore ttl=0 for unauthenticated callers, and add short TTL caches keyed on validated integer ids.

## N14. Anonymous /api/tennis/tournament/:id spends the operator's RapidAPI tennis quota once per request, with no auth, cache or rate limit

`routes/tennis.js:tournament-proxy:anonymous-uncached-rapidapi-spend` · affected boundary: anonymous internet request versus operator-paid RapidAPI tennis quota (TENNIS_API_KEY), with no cache, rate limit or auth

GET /api/tennis/tournament/:id is mounted at server.js:168 with no route middleware. On every request routes/tennis.js makes one upstream fetch to the RapidAPI tennis host and attaches the server-held TENNIS_API_KEY (or the VITE_TENNIS_API_KEY fallback). The only in-repo caller is the admin panel's tournament-import form, which sends no credentials. The route has no cache, no id validation and no per-client limit. The shared rateLimit middleware exists in middleware/auth.js but is never mounted. Global middleware does not gate the route either: cors accepts any request without an Origin header, and express.json only parses bodies. As a result, every anonymous scripted request costs the operator one RapidAPI call. Because the decoded :id is put straight into the upstream path, the caller can also choose other paths on the same host (the path-injection aspect is owned by a peer finding). I reproduced this locally in the sandbox through the real router (agents/v3-21-routes-tennis-js-tournament-proxy-anonym/artifacts/out/check-1.txt). 120 identical anonymous requests from one IP returned 120x 200 and made 120 upstream calls. 30 distinct ids made 30 more. A non-numeric id was forwarded too. All 151 calls carried the server key, and no 429 was returned. The source does not show the real-world effect. If the plan has a hard cap, attackers can use up the quota and break admin tournament imports until it resets. If it allows paid overage, they can run up the operator's RapidAPI bill. Either outcome needs the key to be set in the current Coolify deployment and no edge rate limit in front of the route.

**Claimed root cause.** routes/tennis.js:16-55 calls fetch on every request to https://<TENNIS_API_HOST>/api/tennis/tournament/${id} with x-rapidapi-key = TENNIS_API_KEY. There is no auth check, no cache lookup, and no id format check before the paid call. server.js:168 mounts the router with no auth or rate-limit middleware. middleware/auth.js:158 defines rateLimit, but nothing in the repo mounts it.

### Source trace

1. **entrypoint** `server.js:168` `app.use('/api/tennis', tennisRouter)` — Tennis router mounted with no auth or rate-limit middleware. The only global middleware are cors (server.js:59, which accepts requests without an Origin header) and express.json (server.js:90). Neither authenticates or limits.
2. **propagation** `routes/tennis.js:17` `router.get('/tournament/:id')` — id is read from the decoded path parameter with no format, numeric or length check. A non-numeric id was forwarded upstream in local check-1.
3. **propagation** `routes/tennis.js:33` `router.get('/tournament/:id')` — The upstream URL is built from the configured tennis host and the caller's id. There is no cache lookup or deduplication before it.
4. **sink** `routes/tennis.js:36` `router.get('/tournament/:id')` — fetch to the RapidAPI tennis host with x-rapidapi-key set to the server key (line 39). This is one billed upstream call per anonymous request, and the upstream body is relayed to the caller at line 55.

### Verified evidence

- `routes/tennis.js:19` — The server-held TENNIS_API_KEY (falling back to VITE_TENNIS_API_KEY) is read on every request and attached to the proxied call. If neither is set, the route returns 500 without calling upstream (line 25).
- `middleware/auth.js:158` — rateLimit middleware (100 requests/min per user or IP) is defined, but server.js, routes/ and services/ never mount it. The tennis route therefore has no source-visible per-client limit.
- `server.js:59` — Global cors middleware returns callback(null, true) when there is no Origin header, so scripted non-browser clients reach the route unrestricted.
- `sources/onde-futebol-admin/src/App.jsx:6276` — The only in-repo caller is the admin panel's tournament-import form. It builds /api/tennis/tournament/${tournamentId} and sends a plain GET with no credentials, so the paid proxy serves an admin feature but anyone can call it.
- `.env.example:46` — TENNIS_API_KEY is part of the server's documented configuration. legacy render.yaml:56 also provisions it, but the current Coolify deployment's environment is not visible in source.

### Exact blockers

- The RapidAPI tennis plan's request quota (daily or monthly), and whether calls beyond it are blocked (hard cap) or billed as per-request overage, are not in the repository. This fact decides whether the impact is operator spend or denial of the admin tournament-import feature.
- Whether TENNIS_API_KEY (or VITE_TENNIS_API_KEY) is actually set in the current Coolify deployment is not visible: render.yaml is legacy, and without the key the route returns 500 with no upstream call.
- Whether an edge layer in front of the Coolify deployment (Cloudflare, or Traefik middleware) applies a per-IP rate limit, bot rule or cache to /api/tennis/* is not visible in source.

### Bounded local resolution

Already observed in agents/v3-21-routes-tennis-js-tournament-proxy-anonym/artifacts/out/check-1.txt. Setup: sandbox, real server.js router, dummy TENNIS_API_KEY, recording fetch stub, no network. 120 identical anonymous GET /api/tennis/tournament/2363 requests from one IP with no headers returned 120x 200 and made 120 upstream fetches to https://tennisapi1.p.rapidapi.com/api/tennis/tournament/2363. 30 distinct ids made 30 more. GET /api/tennis/tournament/abc returned 200 and made 1 upstream fetch. All 151 calls carried the server x-rapidapi-key, and no 429 was returned. Regression test after the fix, using the same harness: an anonymous request returns 401/403 with zero upstream fetches; a non-numeric id returns 400 with zero upstream fetches; repeated identical ids make at most one upstream fetch within the cache TTL; requests over the per-client limit return 429 with no upstream fetch.

### Owner-observed deployment check

All checks are read-only and done by the owner; nobody probes the live service. (1) In the Coolify app settings, confirm whether TENNIS_API_KEY or VITE_TENNIS_API_KEY is set for onde-server. (2) In the RapidAPI developer dashboard for the tennis app, record the plan's quota, whether overage is billed or hard-blocked, current usage, and any unexplained request volume to /api/tennis/tournament/* in the analytics. (3) In the Cloudflare and Coolify/Traefik configuration, check for any rate-limit, WAF or cache rule covering /api/tennis/*. If the key is set and no edge limit exists, the impact is operator spend under an overage plan, or loss of admin imports until reset under a hard-capped plan.

## N15. Wiki-to-main table copy drops privileges and relies on Wiki's per-table RLS, which may leave migrated public tables writable with the main anon key

`sql/wiki-migration/03_copy_tables.sh:pg_restore:no-privileges-migrated-tables-inherit-main-anon-default-grants` · affected boundary: Main project's PostgREST anon/authenticated roles (the anon key ships in the apps; own-auth issues role=authenticated tokens) versus migrated public tables that the service-role server serves as trusted data. The boundary depends on the privilege and RLS state that the migration's pg_dump/pg_restore defaults leave behind.

03_copy_tables.sh copies every table that 02_compare.sql marked MIGRATE (absent from main) into the main project's public schema. Each batch uses pg_dump -Fc --no-owner --no-privileges --section=<s> followed by pg_restore --no-owner --no-privileges --single-transaction (lines 66-67). Wiki's GRANT/REVOKE entries are therefore never restored. Each table is created by the connecting role and gets main's pg_default_acl for that role in schema public. The script runs all pre-data batches, then all data batches, then all post-data batches (line 55), and each batch commits on its own. ENABLE ROW LEVEL SECURITY and CREATE POLICY are post-data objects, so RLS reaches main only for tables that had it in Wiki, and only after every table has been created and loaded. The script never enables RLS or revokes anon/authenticated privileges. 01_inventory.sql, 02_compare.sql and 04_verify.sql never compare relrowsecurity, policies or ACLs: 04_verify.sql:47-55 decides PASS/FAIL on content and existence only. 05_cleanup.sql removes only the wiki_fdw, wiki_srv and wiki_mig helpers. The README (line 72) says the copy carries 'schema, indexes, RLS, sequences, data'. That is true for policies, but privileges are reset to main's defaults. The source gives reason to think some Wiki tables had RLS off. All legacy Wiki access used the Wiki service key (sources/onde-futebol/db.js:13). Partitions were created with hand-run 'CREATE TABLE ... PARTITION OF fixtures' SQL containing no ENABLE ROW LEVEL SECURITY (sources/onde-futebol/fixtures_fetcher.js:151). Suppose main uses Supabase's usual default privileges (ALL on public tables to anon, authenticated and service_role). Then any copied table that had RLS off in Wiki is writable through main's PostgREST by anyone holding the public anon key or an own-auth role=authenticated token. Candidate tables are match_details, broadcasts, transfers, team_statistics, teams_leagues_season, seasons, match_youtube_videos and the 7,319 fixtures_league_* tables kept under fixtures_partitioned_old. Each is affected only if it was actually copied by this script rather than merged or skipped. The service-role server returns those rows as stored on anonymous endpoints: GET /match-details (server.js:118-131), /transfers, /teams/statistics fallback and getCachedVideos. Tampered rows would become public site and app content. That conflicts with the repo's stated policy: writes by service_role only (sql/fixtures-single-table/README.md:20), and no reach with the public anon key (docs/notifications.md:6). There is also a transient window between each table's pre-data commit and its post-data commit. In that window even tables that had RLS in Wiki are in main with default grants and no RLS. The end state depends on deployment facts that are not visible in the repository: main's default ACL, Wiki's per-table RLS flags at dump time, which tables were MIGRATE, and any later dashboard fixes.

**Claimed root cause.** The migration resets each copied table's access control to main's default privileges (pg_dump/pg_restore --no-privileges at 03_copy_tables.sh:66-67). It depends entirely on each Wiki source table's own RLS flag and policies, which are applied only in the final post-data pass. It never enables RLS or revokes anon/authenticated privileges on the migrated public tables, and none of its inventory, verify or cleanup steps checks or repairs RLS or grants.

### Source trace

1. **entrypoint** `sql/wiki-migration/03_copy_tables.sh:66` `per-section, per-batch loop (--apply)` — pg_dump of each batch of MIGRATE tables with --no-owner --no-privileges --section=<pre-data|data|post-data>, so Wiki's GRANT/REVOKE ACL entries are left out of the archive.
2. **propagation** `sql/wiki-migration/03_copy_tables.sh:67` `pg_restore into MAIN_DB_URL` — pg_restore --no-owner --no-privileges --single-transaction creates the tables in main public as the connecting role. Main's pg_default_acl for that role in public decides what anon and authenticated can do. Each batch commits on its own.
3. **propagation** `sql/wiki-migration/03_copy_tables.sh:55` `for section in pre-data data post-data` — Every table is created (pre-data) and loaded (data) before any post-data batch carries ENABLE ROW LEVEL SECURITY or CREATE POLICY. A table with RLS off in Wiki never gets RLS in main, and the script contains no ALTER TABLE ... ENABLE ROW LEVEL SECURITY or REVOKE.
4. **propagation** `sql/wiki-migration/04_verify.sql:47` `verify_report result update (lines 47-55)` — PASS/FAIL is decided only on error, existence, partition-parent status, content identity and missing rows. relrowsecurity, policies and ACLs are never compared. 05_cleanup.sql drops only the wiki_fdw, wiki_srv and wiki_mig helpers and leaves migrated tables untouched.
5. **sink** `server.js:118` `GET /match-details (anonymous)` — The service-role client reads match_details.details and broadcasts.channels and returns them verbatim to anonymous callers. If those tables are writable with the anon key, rows tampered with through PostgREST become public site and app content. The same pattern appears at routes/transfers.js:27, routes/teams.js:225 (team_statistics fallback) and services/youtube.js:520 (match_youtube_videos).

### Verified evidence

- `sql/wiki-migration/03_copy_tables.sh:67` — pg_restore --no-owner --no-privileges --single-transaction --exit-on-error into main. Line 66 is the matching pg_dump --no-owner --no-privileges. Neither the script nor any sibling migration file contains a REVOKE, GRANT or ENABLE ROW LEVEL SECURITY.
- `sql/wiki-migration/03_copy_tables.sh:55` — Passes run pre-data, then data, then post-data across all batches. Policies and RLS enablement (post-data) arrive last and only where Wiki had them.
- `sql/wiki-migration/README.md:72` — Says the copy brings over 'schema, indexes, RLS, sequences, data'. Privileges are not preserved, and RLS is carried only where Wiki had it.
- `sql/wiki-migration/04_verify.sql:47` — Verification is content and existence only. It has no RLS or ACL check.
- `sql/wiki-migration/05_cleanup.sql:2` — Cleanup states that it 'Does not touch any migrated table'. It drops only the FDW link and the helper schemas.
- `sql/fixtures-single-table/README.md:20` — Intended policy for main fixtures data: RLS on, anon and authenticated may read, writes are service_role only.
- `sql/fixtures-single-table/README.md:47` — fixtures_partitioned_old still holds the 7,319 migrated yearly tables until 04_drop_old_partitions.sql runs. Their RLS and ACL state comes from the Wiki copy.
- `docs/notifications.md:6` — Project intent that main tables are not reachable with the public anon key.
- `sources/onde-futebol/db.js:13` — Legacy Wiki access used only SUPABASE_WIKI_SERVICE_KEY, so Wiki tables never needed anon-scoped RLS to work.
- `sources/onde-futebol/fixtures_fetcher.js:151` — Wiki fixtures partitions were created by hand-run 'CREATE TABLE IF NOT EXISTS ... PARTITION OF fixtures' SQL with no ENABLE ROW LEVEL SECURITY. This makes RLS-off copied tables plausible but does not prove it.
- `db.js:2` — States that the Onde Wiki project was retired and its tables now live in main, which indicates the migration was applied.
- `sql/own-auth/01_own_auth.sql:36` — Calibration: elsewhere the repo explicitly pairs ENABLE ROW LEVEL SECURITY with 'revoke all ... from anon, authenticated' for service-role-only tables. The migration does neither.

### Exact blockers

- Main project's pg_default_acl for the restoring role in schema public is a deployment fact not visible in the repository. Supabase's usual setting grants ALL on tables to anon, authenticated and service_role.
- The relrowsecurity flag and policies of each Wiki table at dump time are not visible in source. If every copied table had RLS enabled with no permissive write policy for anon or authenticated, the end state is safe.
- Which of match_details, broadcasts, transfers, team_statistics, teams_leagues_season, seasons, match_youtube_videos and the fixtures_league_* tables were actually MIGRATE is decided by wiki_mig.compare_report and to_regclass at run time. Only those tables went through this path; MERGE and SKIP tables kept main's existing access state.
- Any later REVOKE or ENABLE ROW LEVEL SECURITY applied through the Supabase dashboard or an MCP migration outside this repository would close the exposure, and cannot be seen here.
- Postgres 16 server binaries exist on the host (/usr/lib/postgresql/16/bin), but the approved OS-enforced execution facility (tools/sandbox.sh) runs only Node harnesses. No approved sandboxed way exists to start a disposable Postgres and observe pg_dump section placement and default-ACL inheritance. Such a local check would only confirm generic pg_dump behaviour, not the decisive deployment state.

### Bounded local resolution

In a disposable, network-isolated Postgres 16 cluster: create roles anon and authenticated. In the target database, run 'alter default privileges for role <restoring role> in schema public grant all on tables to anon, authenticated'. In the source database, create t_off (RLS disabled) and t_on (RLS enabled with a select-only policy for anon). Run the exact commands from 03_copy_tables.sh:66-67 for each section in order: pg_dump -Fc --no-owner --no-privileges --section=<pre-data|data|post-data> -t public.t_off -t public.t_on, then pg_restore --no-owner --no-privileges --single-transaction --exit-on-error. After each pass, record has_table_privilege('anon', t, 'INSERT') and pg_class.relrowsecurity. Expected: anon INSERT is true on both tables after pre-data, RLS is on t_on only after post-data, and t_off ends with RLS off and anon INSERT true. Then, as role anon with RLS on t_on, confirm that an INSERT into t_off succeeds and an INSERT into t_on fails.

### Owner-observed deployment check

Owner runs, read-only on the main project: select c.relname, c.relrowsecurity, has_table_privilege('anon', c.oid, 'INSERT') ins, has_table_privilege('anon', c.oid, 'UPDATE') upd, has_table_privilege('anon', c.oid, 'DELETE') del, has_table_privilege('authenticated', c.oid, 'INSERT') auth_ins from pg_class c join pg_namespace n on n.oid = c.relnamespace where n.nspname = 'public' and c.relkind in ('r','p') and (c.relname in ('match_details','broadcasts','transfers','team_statistics','teams_leagues_season','seasons','match_youtube_videos') or c.relname like 'fixtures\_league\_%') order by 2, 1. Then run select * from pg_policies where schemaname = 'public' and tablename in (the same set), and select pg_get_userbyid(defaclrole), defaclacl from pg_default_acl where defaclnamespace = 'public'::regnamespace. If wiki_mig.compare_report still exists (05_cleanup.sql not yet run), list its MIGRATE rows. Also check the Supabase Security Advisor lint 'RLS disabled in public'. The finding is confirmed by any migrated table with relrowsecurity = false and an anon or authenticated write privilege, or with a permissive anon/authenticated write policy. No write test is needed.

