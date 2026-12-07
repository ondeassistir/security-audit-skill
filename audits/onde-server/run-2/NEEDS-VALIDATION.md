# onde-server run 2 — leads needing validation

Each entry below is source-grounded, but the fact that would decide it lies outside the repository or could not run in the audit sandbox. The entries have **no severity** and are **not confirmed vulnerabilities**. Deployment checks are read-only observations for the owner. None of them asks for audit traffic against production.

## N1. Python image-generator sidecar listens on 0.0.0.0:5001 with no authentication, so any workload that can reach the container on port 5001 bypasses the Express admin gates and can use the background_url URL fetch and local-file loader

`image-generator/app.py:app.run:host-0.0.0.0-unauthenticated` · affected boundary: network reachability, token fail-open, secret inheritance, container privileges

services/image-generator.js says the Flask sidecar runs on a private loopback port and only talks to it over http://127.0.0.1:5001. Express gates the callers: /image behind requireBasicAuth, and /api/social behind requireOpsAdmin. The Flask app itself calls app.run(host='0.0.0.0'), so it listens on every container interface, and none of its routes check a credential. POST /preview reads background_url from the JSON body and passes it as template_path to create_match_image. POST /preview-summary passes it to render_preview. In both cases _open_template either fetches any http(s) URL with requests.get (timeout 15s, no host allowlist, and the response is cached for the life of the process) or opens any existing local path with Image.open. The decoded image is then rendered into the base64 JPEG the route returns. A peer that can open a TCP connection to the onde-server container on port 5001 therefore gets three things without any credential. It can make server-side requests from the onde-server network position and see the result when the target returns a decodable image. It can read image-format files from the container filesystem as rendered pixels. It can also run caller-sized Pillow work in a process that inherits the full Express environment, including SUPABASE_SERVICE_KEY. Possible peers include a container on a shared Coolify Docker network or a Render private-network service. Source alone cannot show whether any lower-trust workload can reach that port in either deployment. The Dockerfile only EXPOSEs 3000, and the Coolify docs tell operators not to expose 5001.

**Claimed root cause.** image-generator/app.py:386 runs app.run(host='0.0.0.0', ...). This widens a listener whose only intended client is Express over 127.0.0.1 (services/image-generator.js:22) to every container interface, and the Flask routes /preview and /preview-summary have no authentication of their own. All protection therefore rests on deployment network placement, which the code does not control.

### Source trace

1. **entrypoint** `image-generator/app.py:386` `__main__` — Flask listens on host 0.0.0.0 at IMAGE_GENERATOR_PORT (5001), on every container interface. The process is started by spawnFlask() as 'python3 app.py', so this __main__ block runs.
2. **propagation** `image-generator/app.py:104` `preview` — POST /preview is registered with no auth decorator or credential check. It reads positions, match_data and background_url from the JSON body (line 128).
3. **propagation** `image-generator/app.py:148` `preview` — background = body.get('background_url'), with no scheme, host or path validation.
4. **propagation** `image-generator/app.py:190` `preview` — The caller-controlled background is passed as template_path to generator.create_match_image, which calls _open_template(tpl) (soccer_image_generator.py:289).
5. **sink** `image-generator/soccer_image_generator.py:223` `_open_template` — requests.get(tpl, timeout=15) fetches any http/https URL. Otherwise line 237 opens any existing local path with Image.open. The image is drawn into the JPEG that the route returns as base64.

### Verified evidence

- `image-generator/app.py:386` — app.run(host='0.0.0.0', port=port, debug=False)
- `services/image-generator.js:22` — INTERNAL_URL = http://127.0.0.1:<port>. The module header (line 4) says the sidecar runs 'on a private loopback port', so loopback is the only intended client path.
- `server.js:177` — Express gates the sidecar-backed /image routes with requireBasicAuth, and line 173-174 gates /api/social with requireOpsAdmin. A direct TCP connection to :5001 skips both.
- `image-generator/app.py:364` — POST /preview-summary also passes the caller's background_url to summary_generator.render_preview, which calls _open_template (matchday_summary.py:408) with no auth.
- `services/image-generator.js:93` — childEnv = { ...process.env, ... }: the sidecar inherits the full Express environment, including SUPABASE_SERVICE_KEY and the other server secrets.
- `Dockerfile:53` — Only EXPOSE 3000 is declared. 5001 is not published by the image, but EXPOSE does not restrict container-to-container traffic on a shared Docker network.
- `docs/coolify-deploy.md:137` — The docs say IMAGE_GENERATOR_PORT is container-internal and tell operators 'Do not expose it; the Express app proxies to it over loopback'. This is an operator instruction, not a code control.
- `render.yaml:81` — The older Render deployment also runs the sidecar with IMAGE_GENERATOR_PORT=5001 in the same process tree. Its reachability from Render private-network peers is a deployment fact.

### Exact blockers

- Whether the production Coolify onde-server container shares a Docker network with any lower-trust container that can open TCP connections to its port 5001. Examples are Coolify's default destination network or a custom network shared with the internet-facing reel-encoder or other apps on the Vultr host. Source cannot show this.
- Whether the Coolify app's Ports Mappings or network-alias settings publish port 5001, and whether the older Render service (c9de73e) is reachable on 5001 from other services on Render's private network.
- Local reproduction of the unauthenticated /preview fetch or open is not possible in the approved sandbox: Flask and pytz are not available there, and loopback is down so no socket test can run. The unauthenticated route and the 0.0.0.0 bind are therefore established from source only.

### Bounded local resolution

In an isolated fixture with Flask, Pillow and requests available, set dummy SUPABASE_URL and SUPABASE_SERVICE_KEY (or SOCIAL_TEMPLATE_CONFIG_DISABLED=true), start image-generator/app.py, and attach a second network namespace to the fixture bridge. From that namespace, POST /preview with a minimal positions and match_data and background_url set to (a) a fixture HTTP server serving a dummy PNG, and (b) a fixture-local PNG path such as /tmp/fixture/dummy.png. Assert both requests return 200 with an image that contains the fixture pixels and that the fixture server logged the fetch, with no credentials sent. Regression: change the bind to host='127.0.0.1' and assert the second namespace can no longer connect, while Express on loopback still can.

### Owner-observed deployment check

Owner-observed only; do not send requests to the production sidecar. On the Coolify host, run 'docker inspect <onde-server container>' and list .NetworkSettings.Networks, then run 'docker network inspect <each network>' to list the other attached containers. Note whether the reel-encoder or any third-party app shares a network. Check the Coolify app's Ports Mappings and network-alias settings for 5001. For the Render deployment, confirm whether other services in the same workspace and region can reach onde-server on its private hostname at port 5001.

## N2. Image-generator sidecar allocates Pillow canvases at any caller-chosen size; admins reach it through Node, and any peer that can connect to port 5001 reaches it directly

`image-generator/app.py:preview:unbounded-canvas-size` · affected boundary: Caller-chosen integer canvas dimensions versus Pillow canvas allocation and LANCZOS resize (soccer_image_generator.py:269,309) in the shared sidecar process, which has no auth of its own

POST /preview (app.py:142-144) and POST /preview-summary (app.py:353-354) on the Flask sidecar convert caller canvas_width and canvas_height into a Pillow size with int() and apply no upper bound. On /preview-summary, layout.canvas does the same when the canvas fields are omitted and there is no remote template override (matchday_summary.py:178-179, 227-228). Each render keeps several full-size buffers alive at once. With no background, there is the gradient base from _create_beautiful_background (soccer_image_generator.py:437, plus a second RGBA pattern buffer at :460), the RGBA overlay (matchday_summary.py:366), the alpha_composite result (:385) and the RGB final buffer (:386), followed by a full-size JPEG encode. With a background, a LANCZOS resize to the requested size happens first (:419; soccer_image_generator.py:309). The radial-gradient loop draws about max(size)/10 filled ellipses, so CPU cost grows faster than the pixel count. A small JSON body can therefore ask for gigabytes of memory and a long CPU burst. Node's 60 s AbortController (services/image-generator.js:26, 174-175) does not stop the Python work, and the Flask development server is threaded by default, so concurrent requests add up. Reachability at aeab46f: (1) Through Node, only the admin-gated POST /api/social/summary-preview forwards the dimensions. server.js:173-174 applies requireOpsAdmin. A local check got 401 for an anonymous request and 200 for a dummy admin, and the 100000x100000 dimensions reached the sidecar body unchanged (agents/s12-sidecar-canvas/artifacts/out/check-1.txt). The Node previewImage paths (/api/social/template-preview, /image/preview) do not forward a canvas size. Because the Node path is admin-only, the run-1 anonymous path is closed. (2) The sidecar has no authentication and binds 0.0.0.0:5001 (app.py:386), so any network peer that can reach that port can send oversized /preview or /preview-summary requests directly. The Dockerfile EXPOSEs only 3000, so that reachability is a deployment fact. If memory runs out, the OOM killer may kill the Python child or the Node process, since both are in one container. Node respawns the sidecar at most 5 times in 60 s (services/image-generator.js:29-30, 76-87, 110-128). After that, nothing calls spawnFlask again (server.js:207 is the only startImageGenerator call), and sidecar-backed routes return 503 until Node restarts.

**Claimed root cause.** Neither the sidecar (image-generator/app.py:144, :354; matchday_summary.py:227-228 for layout.canvas) nor the Node proxy (routes/social.js:832-858, services/image-generator.js:315) checks caller canvas dimensions against a maximum width, height or pixel count before Pillow allocates canvases at that size. Image.new does not apply Pillow's MAX_IMAGE_PIXELS decompression-bomb check, and the code never sets that limit anyway. The sidecar itself has no authentication on a 0.0.0.0 bind.

### Source trace

1. **entrypoint** `routes/social.js:832` `router.post('/summary-preview')` — Admin-gated handler (server.js:173-174 requireOpsAdmin) that destructures canvas_width/canvas_height and layout from req.body with no validation. A non-empty matches[] is used as-is. The lower-trust alternative entry is a direct connection to the unauthenticated sidecar at app.py:354 / app.py:144 (bind at app.py:386).
2. **propagation** `routes/social.js:855` `previewSummary call` — Passes canvas_width/canvas_height (line 857) and layout through unchanged
3. **propagation** `services/image-generator.js:315` `previewSummary` — Spreads canvas_width/canvas_height into the JSON posted to http://127.0.0.1:5001/preview-summary whenever both are truthy, with no cap or type check
4. **propagation** `image-generator/app.py:354` `preview_summary` — size = (int(width), int(height)) with no range check, passed to summary_generator.render_preview. The sidecar has no authentication and binds 0.0.0.0 (app.py:386).
5. **propagation** `image-generator/matchday_summary.py:364` `_render_page` — Calls _summary_canvas(size). With no background this returns _create_beautiful_background(size) (line 410): full-size RGBA base and pattern buffers plus about max(size)/10 ellipses. With a background, it resizes the background to size with LANCZOS (line 419).
6. **sink** `image-generator/matchday_summary.py:386` `_render_page` — More full-size allocations: the RGBA overlay at line 366, alpha_composite at line 385, the RGB final buffer at line 386, then a full-size JPEG encode

### Verified evidence

- `image-generator/app.py:144` — /preview: size = (int(width), int(height)) from caller canvas_width/canvas_height with no bound. No Node route forwards a size here (previewImage omits canvas keys, observed in check-1), so only a direct sidecar connection reaches it.
- `image-generator/app.py:354` — /preview-summary: size from the caller's canvas dimensions with no bound. Non-numeric values raise outside the try block and return 500; negative values raise ValueError.
- `image-generator/matchday_summary.py:228` — When canvas_width/height are omitted, render_preview (line 178-179) uses _summary_canvas_size. With no remote template override, it returns int(layout.canvas[0]), int(layout.canvas[1]) from the caller-merged layout, with no bound.
- `image-generator/soccer_image_generator.py:437` — _create_beautiful_background allocates Image.new('RGBA', size), draws ellipses from max(size)//2 down in steps of 5 (line 457), then allocates a second full-size RGBA pattern buffer (line 460) and composites it (line 471)
- `image-generator/soccer_image_generator.py:309` — The /preview renderer resizes the template to the caller size with LANCZOS, then allocates a full-size overlay (line 315) and a full-size final RGB image (line 353)
- `image-generator/app.py:386` — app.run(host='0.0.0.0', port=port, debug=False): no authentication, all interfaces, threaded by default in the Flask development server
- `services/image-generator.js:76` — shouldRestart: after MAX_RESTARTS_PER_WINDOW=5 exits within RESTART_WINDOW_MS=60000 (lines 29-30), it returns false and the sidecar is not respawned. server.js:207 is the only startImageGenerator call.
- `services/image-generator.js:26` — GENERATE_TIMEOUT_MS=60000 only aborts Node's fetch (lines 174-175). The Python render keeps running.
- `server.js:174` — requireOpsAdmin gates every /api/social route except GET template-backgrounds. A local check (agents/s12-sidecar-canvas/artifacts/out/check-1.txt) got 401 for an anonymous request and 200 for a dummy admin, and canvas_width=canvas_height=100000 was forwarded verbatim to the sidecar /preview-summary body.
- `Dockerfile:53` — Only port 3000 is EXPOSEd. Whether any lower-trust network can reach 5001 depends on the Coolify/Docker network configuration, which is not in the repo.

### Exact blockers

- Memory and CPU growth of render_preview / create_match_image at increasing canvas sizes was not observed. The approved sandbox runner executes only Node and lacks Flask and pytz, and running the Python target code outside the runner is prohibited.
- Through Node the path is admin-only (observed). A lower-trust principal reaches the bug only by connecting directly to TCP 5001. That depends on deployment facts outside the repository: the Coolify/Docker network mode, published ports, and which other containers, tenants or hosts share a network with the onde-server container.
- The shared impact depends on the onde-server container's memory limit (the Dockerfile sets none), on which process the kernel OOM killer picks (the Python child or Node), and on Coolify's container restart policy.

### Bounded local resolution

In an isolated container with no network, a read-only target, Python 3 with Flask, Pillow and pytz, a memory cgroup of about 1 GiB and a 60 s CPU limit: with cwd set to image-generator/ and that directory on sys.path (as app.py:26-28 does), run `import config_soccer as config; from matchday_summary import MatchdaySummaryGenerator; g = MatchdaySummaryGenerator(config)`. Then call g.render_preview([one dummy match], '<tmp>/out.jpg', is_vertical=False, layout={}, size=(n, n), background=None) for n = 1080, 2000 and 4000, one call at a time. Record peak RSS (ru_maxrss) and wall time for each. Stop once memory scales with about 4 bytes x n^2 x the number of live buffers and CPU grows superlinearly. Do not exceed 4000 and do not run calls concurrently. Regression test after the fix: canvas_width/canvas_height (and layout.canvas) that are non-integer, non-positive, or have a width*height above the cap (for example 2160x2700 or 4096x4096) must return 400 from /preview and /preview-summary before any Image.new call.

### Owner-observed deployment check

The owner checks on the Coolify host, read-only: docker inspect of the onde-server container for published ports (is 5001 mapped?), the network mode (host or bridge) and the attached networks, and lists the other containers or services that share those networks and could reach TCP 5001. They record the container's memory limit and restart policy, and confirm that Node and the /opt/venv/bin/python3 app.py child share that one cgroup. Do not send oversized requests to production. If a staging test is wanted, send one /api/social/summary-preview request as a dummy admin with a single dummy match, no background_url and canvas 3000x3000, watch the sidecar's VmHWM, and abort well before the limit.

## N3. Sidecar background_url still fetches any URL or opens any local path; a non-admin can only reach it through the legacy Basic pair on /image/preview when HTTP_USER/HTTP_PASS are set

`image-generator/soccer_image_generator.py:_open_template:caller-background-path-or-url` · affected boundary: server-side fetch, local path open and R2 object keys

The run-1 anonymous route is closed. /api/social now sits behind requireOpsAdmin, except GET template-backgrounds (server.js:173-174). In the sandbox, anonymous POST /api/social/template-preview and /summary-preview return 401, and so does a Basic header sent to /api/social, even the correct one. The sidecar itself has not changed. In app.py:148, /preview takes body.background_url as the template, and create_match_image passes it to _open_template (soccer_image_generator.py:211-238). _open_template sends a requests.get to any http(s) string, with no host allowlist and redirects followed by default (line 223). Any other string that os.path.exists accepts goes to Image.open (lines 236-237), with no confinement to image-generator/templates/. The decoded image is resized and composited into the JPEG returned to the caller. Exceptions from the local-path branch are not caught, and app.py:201-203 returns str(e), which postToFlask relays as a 502. POST /image/preview (routes/images.js:59) still forwards background_url through previewImage (services/image-generator.js:351-355). Its gate is requireBasicAuth (server.js:177). That gate sends Bearer tokens to requireOpsAdmin, but it still accepts HTTP Basic whenever HTTP_USER and HTTP_PASS are both set (middleware/auth.js:120,135-142). The comment at auth.js:106-111 says that pair used to ship in the admin's public JavaScript bundle. Local check agents/v3-02-image-generator-soccer-image-generator-p/artifacts/out/check-1.txt was run with dummy HTTP_USER/HTTP_PASS set. There, the correct Basic pair passed the gate on /image/preview and reached postToFlask, which returned 503 'image generator is not ready' because no sidecar runs in the sandbox. A wrong pair, no credentials, and the same pair after the env vars were unset each got 401. /preview-summary (app.py:364 → matchday_summary.py:408) reaches the same opener, but only through /api/social/summary-preview, which is admin-only now. Use by a genuine admin is not counted as a finding. The lower-trust path exists only if the legacy, previously public Basic pair is still configured on a running deployment, or if the sidecar port can be reached directly.

**Claimed root cause.** The sidecar does not validate background_url. _open_template treats any http(s) string as a URL to fetch (no scheme, host or redirect restriction) and any other string as a filesystem path to open, without confining it to image-generator/templates/. Neither services/image-generator.js nor routes/images.js validates the value, so the only protection is the Node gate in front. One of those gates, requireBasicAuth on /image, still accepts a Basic credential pair that was previously shipped in public JS, whenever HTTP_USER and HTTP_PASS are both set.

### Source trace

1. **entrypoint** `server.js:177` `app.use('/image', requireBasicAuth, imagesRouter)` — /image is gated by requireBasicAuth. It sends Bearer tokens to requireOpsAdmin, but it accepts HTTP Basic whenever HTTP_USER and HTTP_PASS are both set (middleware/auth.js:120, 135-142). The comment at auth.js:108-111 says this pair used to ship in the admin's public JS bundle.
2. **propagation** `routes/images.js:59` `router.post('/preview')` — Destructures background_url from req.body (line 61). Only positions/match_data shape and format are checked. Passes background_url to previewImage (line 73).
3. **propagation** `services/image-generator.js:355` `previewImage` — postToFlask('/preview', {..., background_url: background_url ?? null}) forwards the value unchanged to the sidecar on 127.0.0.1:5001.
4. **propagation** `image-generator/app.py:148` `preview` — background = body.get('background_url'). Fallbacks apply only when the value is empty. It is passed as template_path to generator.create_match_image (line 187).
5. **sink** `image-generator/soccer_image_generator.py:223` `EnhancedSoccerImageGenerator._open_template` — For any http(s) string: requests.get(tpl, timeout=15), with no host allowlist and redirects followed. Any other existing path goes to Image.open(tpl) at line 237 after os.path.exists at line 236, with no directory confinement. The resulting image is composited into the returned JPEG (create_match_image, line 289 onward).

### Verified evidence

- `server.js:173` — /api/social now requires requireOpsAdmin, except GET template-backgrounds. Locally, anonymous and Basic requests to /api/social/template-preview and /summary-preview both get 401 (artifacts/out/check-1.txt), so the run-1 anonymous path is closed.
- `middleware/auth.js:139` — hasValidBasicAuth returns false unless HTTP_USER and HTTP_PASS are both set. Reachability by a non-admin therefore depends on this environment condition. With the variables unset, the same Basic header gets 401 (check-1).
- `middleware/auth.js:108` — The transition comment says the Basic pair 'used to ship inside the admin's public JavaScript bundle' and should be unset or rotated.
- `image-generator/soccer_image_generator.py:236` — os.path.exists(tpl) followed by Image.open(tpl).convert('RGBA'), with no confinement to templates/. The exception is not caught here.
- `image-generator/app.py:203` — /preview returns jsonify({'error': str(e)}), 500 for any exception, so Pillow's 'cannot identify image file <path>' text can come back. postToFlask (services/image-generator.js:188-193) relays it as a 502, which /image/preview returns.
- `image-generator/app.py:364` — /preview-summary passes background_url to render_preview, which reaches the same _open_template (matchday_summary.py:408). That route is reached only through /api/social/summary-preview, which is now admin-gated.
- `image-generator/app.py:386` — The sidecar binds 0.0.0.0. The Dockerfile EXPOSEs only 3000 (Dockerfile:53), so whether the sidecar can be reached directly depends on the deployment.

### Exact blockers

- Deciding fact: whether HTTP_USER and HTTP_PASS are still both set on any running deployment (Coolify, and Render running c9de73e), and if so, whether they still equal the pair that shipped in the admin's public JS. The owner reports they were removed, but this is not observed. If they are unset or rotated, only admins reach the sink and the finding drops to hardening.
- The Python sidecar cannot run in the parent-approved sandbox (Flask/pytz are not available through tools/sandbox.sh). The sidecar-side effects are therefore unobserved: a local image composited into the JPEG, the existence oracle through the 'cannot identify image file' error, and requests.get issued for a caller URL. Locally, the Node path was observed only up to postToFlask, which returned 503 'image generator is not ready' (agents/v3-02-image-generator-soccer-image-generator-p/artifacts/out/check-1.txt).
- Whether port 5001 on the sidecar can be reached from outside the container is a deployment fact owned by a peer unit (image-generator Flask app reachability).

### Bounded local resolution

In an isolated, network-less fixture with Flask, pytz, Pillow and requests, an empty environment and dummy data, run app.test_client(). POST /preview with positions={'home_name':{'x':250,'y':530}} and match_data={'league_id':71,'kickoff':'2026-12-05T19:00:00Z','home_team':'Home','away_team':'Away'}. Send each of these as background_url: (a) a dummy solid-colour PNG outside templates/, which should return 200 with that colour as the background; (b) a dummy text file, which should return 500 with 'cannot identify image file'; (c) a missing path, which should return 200 with the gradient fallback; (d) a loopback stub URL serving a PNG, which should produce a recorded GET and the stub image in the output. Then put the sandboxed Node server.js in front with dummy HTTP_USER/HTTP_PASS and confirm a Basic POST /image/preview returns the composited image or the relayed 502 text. Add a regression test that rejects anything except https on the operator's template CDN host or a basename resolved under image-generator/templates/.

### Owner-observed deployment check

Without sending any request to the deployment, the owner checks every running instance (Coolify and Render) to see whether HTTP_USER and HTTP_PASS are unset, or rotated away from the value that shipped in past admin bundles. The owner also checks whether port 5001 is published or reachable from outside the container network. If the Basic pair is still active, the owner rotates or unsets it before testing anything.

## N4. The Pillow sidecar downloads and decodes a caller's background_url with no byte cap, no total deadline and no pixel limit tighter than Pillow's default, and only direct sidecar exposure gives lower-trust reach

`image-generator/soccer_image_generator.py:_open_template:unbounded-background-download-and-decode` · affected boundary: anonymous caller-chosen remote resource size versus Node process memory and tmp disk, and sidecar memory on the shared instance

The Flask sidecar's POST /preview (image-generator/app.py:104) takes background_url from the JSON body (line 148) and passes it as template_path to create_match_image (line 187). That calls _open_template (soccer_image_generator.py:289). POST /preview-summary (app.py:364) reaches the same function through matchday_summary.py:408. For an http(s) value, _open_template calls requests.get(tpl, timeout=15) (line 223) without stream=True and without a Content-Length or byte check, and buffers response.content in full. The 15 s timeout covers the connect and each read, so it is not a total deadline. The function then runs Image.open(BytesIO(data)).convert('RGBA') (line 231). Nothing under image-generator/ sets Image.MAX_IMAGE_PIXELS. With Pillow's default, an image of about 89.5 MP gives only a DecompressionBombWarning, and Pillow raises an error only above about 179 MP. A small, highly compressible image just under that limit therefore needs up to about 700 MB for the RGBA buffer, not the roughly 358 MB the hunter stated. _BoundedCache.put (line 60) skips values over 48 MiB but still returns them for decode. It caches small encoded bodies, so repeating a URL decodes it again without downloading it. Node's 60 s abort (services/image-generator.js:175) only cancels Node's own wait. The sidecar is a child of the Node server and shares the instance with it; it also renders the reel and scheduled cards through generateImage. Reach at aeab46f: /api/social/template-preview and /summary-preview are now behind requireOpsAdmin (server.js:173-174), and /image/preview is behind requireBasicAuth (server.js:177). requireBasicAuth sends Bearer tokens to requireOpsAdmin. It accepts Basic only when HTTP_USER and HTTP_PASS are both set, and those are the admin's own shared credentials, not a lower-trust principal. A local check confirmed this: anonymous requests and wrong Basic credentials get 401. With the env pair set, the correct Basic credentials pass the gate and reach postToFlask (503 not ready, because the sidecar is not spawned in the harness). Without the env pair, every request gets 401. Every Node-side path is therefore admin-equivalent, and an admin who triggers this only harms their own service. Lower-trust reach remains only if the sidecar's unauthenticated 0.0.0.0:5001 listener (app.py:386) can be reached directly. The Dockerfile exposes only port 3000; the actual network placement on Coolify or Render is not visible in the repository.

**Claimed root cause.** _open_template (image-generator/soccer_image_generator.py:210-238) fetches a caller-chosen remote background with no streamed byte cap and no total deadline (line 223), buffers the whole body, and decodes it to RGBA (line 231) under only Pillow's default decompression-bomb threshold. It runs in an unauthenticated sidecar that binds 0.0.0.0 and shares the instance with the Node server.

### Source trace

1. **entrypoint** `image-generator/app.py:104` `@app.route('/preview') preview` — Unauthenticated Flask route (no before_request or token check anywhere in app.py) that accepts a JSON body directly if port 5001 is reachable; Node's admin-gated /image/preview (routes/images.js:59) and /api/social/template-preview forward here too
2. **propagation** `image-generator/app.py:148` `preview` — background = body.get('background_url') is taken unchanged from the caller
3. **propagation** `image-generator/app.py:187` `preview` — generator.create_match_image(..., template_path=background, ...)
4. **propagation** `image-generator/soccer_image_generator.py:289` `EnhancedSoccerImageGenerator.create_match_image` — img = self._open_template(tpl) with the caller's template_path
5. **propagation** `image-generator/soccer_image_generator.py:223` `_open_template` — requests.get(tpl, timeout=15) without stream=True or a size check; response.content is buffered in full (lines 225-226)
6. **sink** `image-generator/soccer_image_generator.py:231` `_open_template` — Image.open(BytesIO(data)).convert('RGBA') fully decodes the image under Pillow's default MAX_IMAGE_PIXELS (warning only up to about 179 MP)

### Verified evidence

- `image-generator/soccer_image_generator.py:60` — _BoundedCache.put returns values over max_bytes (48 MiB default) uncached, but still returns them for decode; it bounds only retained encoded bytes, never one request's download or pixel buffer
- `services/image-generator.js:175` — The 60 s AbortController timer cancels only Node's fetch; the Flask render keeps running
- `image-generator/app.py:386` — app.run(host='0.0.0.0', port=port, debug=False): an unauthenticated listener on all interfaces (Werkzeug threaded by default, although INTEGRATION.md:476 calls it single-threaded)
- `server.js:177` — app.use('/image', requireBasicAuth, imagesRouter): the Node route requires an admin Bearer token or the HTTP_USER/HTTP_PASS admin Basic pair (middleware/auth.js:113-143); /api/social is requireOpsAdmin-gated at server.js:173-174. Local check agents/v3-03-image-generator-soccer-image-generator-p/artifacts/out/check-1.txt (env pair set): anonymous 401, wrong Basic 401, correct Basic passes to postToFlask (503 not ready). check-2.txt (env pair unset): all 401
- `Dockerfile:53` — Only port 3000 is exposed; whether 5001 is reachable from outside the container depends on the deployment network, which is not in the repository
- `services/image-generator.js:79` — The restart cap (5 restarts in 60 s) leaves imageGeneratorReady false after repeated sidecar deaths, so every preview and card render returns 503 until Node restarts
- `image-generator/requirements.txt:9` — Pillow>=11.0.0 sets only a version floor, so the deployed decompression-bomb defaults are not pinned

### Exact blockers

- Lower-trust reach depends on whether the sidecar's unauthenticated 0.0.0.0:5001 listener is reachable from outside the onde-server container on Coolify or Render. The repository exposes only port 3000, and the network placement is not observable. All Node-side entry points need an admin Bearer token or the admin's own HTTP_USER/HTTP_PASS Basic pair, so they are not a lower-trust boundary.
- The Python sidecar cannot run in the parent-approved sandbox runner (Flask and pytz are missing, and the host's Pillow and requests are not exposed), so peak memory for a bounded fixture is not observed.
- Shared impact depends on deployment facts outside the repository: the container memory limit, whether node and the python3 child share one cgroup, which process the OOM killer selects, the installed Pillow version, and the supervisor's restart behaviour.

### Bounded local resolution

In an isolated sandbox with no network, a read-only target, Pillow and requests installed and RLIMIT_AS of about 1.5 GiB, import image-generator/soccer_image_generator.py with a minimal config stub. Replace requests.get with a stub whose .content is a single-colour PNG of about 13000x13000 pixels (under 1 MB) and whose raise_for_status() does nothing. Call EnhancedSoccerImageGenerator(config)._open_template('https://fixture.invalid/bg.png'). Record peak RSS with resource.getrusage, confirm that only DecompressionBombWarning is emitted and that a 13000x13000 RGBA image is returned, and confirm that a second call with the same URL decodes again without calling the stub. Separately, stub an in-process response that yields one byte every 10 s and confirm that the total elapsed time exceeds 15 s. Stop each run at a fixed wall-clock limit. Add regression tests for a streamed byte cap (stream=True with iter_content and a Content-Length check), a total deadline, and an explicit dimension or MAX_IMAGE_PIXELS check before convert('RGBA').

### Owner-observed deployment check

Owner checks, non-destructive and without sending the payload. (1) From outside the host, check whether TCP 5001 on the onde-server instance or its Coolify or Render network answers GET /health, and from a sibling container on the same Docker network, check the same. (2) Read the container memory limit and confirm from /proc/<pid>/cgroup whether node and the python3 app.py child share one cgroup. (3) Run `python3 -c "import PIL; from PIL import Image; print(PIL.__version__, Image.MAX_IMAGE_PIXELS)"` in the running container. (4) Report whether HTTP_USER and HTTP_PASS are set. If 5001 is not reachable from outside, this is admin-only hardening; the fix is to bind the sidecar to 127.0.0.1 and add the byte, deadline and pixel caps.

## N5. Shared HTTP Basic admin credential still grants full admin authority whenever HTTP_USER/HTTP_PASS are set

`middleware/auth.js:requireBasicAuth:shared-admin-credential-in-client-bundle` · affected boundary: shared Basic Auth, API keys, ops-admin JWT + admin_users

requireBasicAuth sends any Bearer header to requireOpsAdmin, which binds the token to a person in admin_users. It still accepts one shared HTTP_USER/HTTP_PASS Basic pair whenever both variables are set. That pair is not tied to admin_users and passes every requireBasicAuth and requireAdminOrApiKey route: all of /notifications/v2/* (the user explorer with every user's email, and /users/:id with raw FCM device tokens, follows, preferences and activity; campaign and journey sends), the notifications.js admin routes (including /notifications/send to tokens the caller chooses), /send-event, /send-bulk, /send-to-all, /api/notifications/campaign, /image, /admin/tools, /cloudflare, /admin/cloudflare, /admin/standings and the fixtures admin routes. Only /ops refuses Basic. The owner's comment (middleware/auth.js:108-111) says this pair used to ship in the admin's public JavaScript bundle. The in-repo legacy admin source (sources/onde-futebol-admin/src/App.jsx:34-35) does read VITE_API_USER/VITE_API_PASS into client code. render.yaml still declares HTTP_USER/HTTP_PASS for the Render service. The verifier ran the real server.js routes in the sandbox with dummy values (agents/v3-04-middleware-auth-js-requirebasicauth-shar/artifacts/out/check-1.txt). With the pair unset, Basic returned 401. With HTTP_USER=dummyuser and HTTP_PASS=dummypass, the Basic header alone returned 200 on POST /send-to-all, which made one sendEachForMulticast to every audience token [tok-a, tok-b]. It also returned 200 on GET /notifications/v2/users (dummy email) and on GET /notifications/v2/users/u-a (FCM token tok-a), with no admin_users lookup. No auth and a wrong password returned 401, and Basic on /ops/overview returned 401. The owner reports the pair was removed from both servers, but this audit has not observed that. If it is still set on either deployment with the leaked value or any value an outsider holds, that person has full non-ops admin authority: push to every device and export user PII.

**Claimed root cause.** hasValidBasicAuth (middleware/auth.js:135-141) accepts a static shared credential from the environment as full admin authority, with no principal, admin_users binding, expiry or revocation. The only thing that turns it off is the deployment leaving HTTP_USER or HTTP_PASS unset. The credential is reported to have been exposed in a public client bundle, and source cannot show whether it has been removed or rotated.

### Source trace

1. **entrypoint** `routes/notifications-v2.js:58` `router.use(requireBasicAuth)` — Every internet-reachable /notifications/v2/* route, including the user explorer and campaign or journey sends, is gated only by requireBasicAuth.
2. **propagation** `middleware/auth.js:120` `requireBasicAuth` — A header starting with 'Basic ' that passes hasValidBasicAuth calls next() directly. Only the Bearer branch (line 116-118) reaches requireOpsAdmin and its admin_users check.
3. **propagation** `middleware/auth.js:139` `hasValidBasicAuth` — Returns true whenever HTTP_USER and HTTP_PASS are both set and the decoded user:pass matches them (constant-time). There is no per-person identity, flag or expiry.
4. **sink** `routes/notifications-v2.js:384` `GET /users/:id` — Returns each device's raw fcm_token for any user id, alongside email, follows, preferences and activity (the user explorer at line 324 lists every user's email).

### Verified evidence

- `middleware/auth.js:108` — Owner comment: Basic with HTTP_USER/HTTP_PASS 'still works while both are set'. The pair 'used to ship inside the admin's public JavaScript bundle'. Unset or rotate it to stop Basic.
- `middleware/auth.js:139` — The gate depends only on the two environment variables. Source has no feature flag, expiry or admin_users binding for Basic.
- `middleware/auth.js:212` — requireAdminOrApiKey falls through to requireBasicAuth for any header that is not the service key, so Basic also reaches /send-event, /send-bulk, /send-to-all (routes/fcm.js:242,283,317) and /api/notifications/campaign (routes/campaign.js:138).
- `routes/fcm.js:336` — /send-to-all sends the caller's title, body and data to every registered device token collected by getAllFcmTokens.
- `middleware/ops-admin.js:5` — Server comment: Basic Auth is not enough for /ops because 'its credentials ship inside the admin's JavaScript'. The push and PII routes still accept it.
- `render.yaml:38` — The Render service definition still declares HTTP_USER and HTTP_PASS (lines 38, 40) as deployment variables.
- `sources/onde-futebol-admin/src/App.jsx:34` — The legacy in-repo admin client reads API_USER/VITE_API_USER and API_PASS/VITE_API_PASS into browser code at module scope (lines 34-35). Vite inlines these into the built bundle.
- `routes/notifications-v2.js:324` — GET /users returns userId and email for every user, paginated (line 344-345).

### Exact blockers

- Whether HTTP_USER and HTTP_PASS are both still set on any running onde-server instance (the Coolify deployment, and the older Render port c9de73e, whose render.yaml still declares both) is a deployment fact. The owner reports they were removed, but this audit has not observed that.
- Whether any set HTTP_USER/HTTP_PASS values equal the values that shipped in a past or current public admin bundle (that is, whether the credential was rotated) is a secret and deployment fact. The deployed admin bundle is not in this repository.

### Bounded local resolution

Done in the sandbox with dummy values (agents/v3-04-middleware-auth-js-requirebasicauth-shar/artifacts/out/check-1.txt). With HTTP_USER/HTTP_PASS unset, Basic returned 401 on /notifications/v2/users and /send-to-all. With dummy values set, Basic alone returned 200 on POST /send-to-all (sendEachForMulticast to [tok-a, tok-b]), on GET /notifications/v2/users (dummy email) and on GET /notifications/v2/users/u-a (FCM token tok-a), with zero admin_users lookups. No auth and a wrong password returned 401, and Basic on /ops/overview returned 401. Source fix: remove the Basic branch from requireBasicAuth (or gate it behind an explicit, default-off, time-boxed flag), drop HTTP_USER/HTTP_PASS from render.yaml and the env docs, and add a regression test that Basic returns 401 on /notifications/v2/users and /send-to-all even with both variables set.

### Owner-observed deployment check

Owner-observed and read-only. In the Coolify and Render dashboards, list the environment variable names (never print the values) for every running onde-server service, including the Render c9de73e port and any old Render services that HANDOFF.md says were consolidated. Confirm HTTP_USER and HTTP_PASS are absent. If either is present, rotate or unset it, then confirm the current admin build sends only Bearer tokens: in a fresh browser profile, search the deployed admin's index.html, env-config.js and JS assets for 'Basic ' header construction and API_USER/API_PASS keys. Compare any candidate value only by SHA-256, and send no push or user-explorer requests to production.

## N6. Campaign scheduler sends any stored campaign or journey row to its audience without re-checking content or author (unchanged at aeab46f)

`onde-server:services/campaigns.js:executeCampaign:stored-campaign-row-sent-without-revalidation` · affected boundary: third-party and stored data turned into pushes, campaigns and public content

workers/campaign-scheduler.js claims due notifications_campaigns rows through the RPC notif_claim_due_campaigns. The claim is limited to rows whose server_scope is this server's SERVER_LABEL or NULL. Each claimed row goes to executeCampaign, which sends the stored title, body, link_url, image_url and data to the row's audience through sendEachForMulticast, using the server's Firebase credentials. A legacy old-panel row with target_type 'all' and no audience column resolves to {mode:'all'}, which is every registered device. runJourneys does the same for every enabled notification_journeys row with a NULL or matching server_scope. runJourney builds the payload from the stored row without validateJourney. Content validation (validateContent: title at most 120 characters, https-only image, parseable link, safe data keys) runs only in buildCampaignRow and validateJourney. Only the /notifications/v2 router calls them, behind requireBasicAuth. The consumer checks no authorship (created_by) and no content. server.js:202 starts the scheduler regardless of DISABLE_WORKERS, so it also runs on the Coolify deployment unless NOTIFICATION_SCHEDULER_ENABLED=false. None of the scheduler, campaign, push, audience or notifications-v2 files changed between e794c3a and aeab46f. In the cited set, server.js changed outside this path, and services/own-auth.js gained a one-line user_deleted error mapping that does not touch signAccessToken. I ran my own sandboxed check at aeab46f (agents/v3-05-onde-server-services-campaigns-js-execut/artifacts/out/check-1.txt), with the scheduler at its production default (enabled). One schedulerTick claimed a row shaped like the old admin panel's browser insert: target_type 'all', target_data {}, an arbitrary created_by, no audience and no server_scope. Its 130-character title, http:// image and javascript: link are all rejected by validateContent. The tick resolved the audience as {mode:'all'}, sent the unchanged content to both dummy tokens in one sendEachForMulticast call (data.url = data.link = 'javascript:alert(1)'), and patched the row to status 'sent'. The hunter's check (agents/s10-workers-migration/artifacts/out/check-1.txt) shows the same for an audience-'all' scheduled row and for runJourney. The repository ships the admin panel's original migration (sources/onde-futebol-admin/database/migrations/create_notifications_campaigns.sql:44-59). It lets any auth.role() = 'authenticated' session INSERT, UPDATE and DELETE notifications_campaigns. own-auth signs every app user's access token with SUPABASE_JWT_SECRET and role 'authenticated' (services/own-auth.js:327). If those policies and the matching table grants still exist, any signed-in app user could insert a due row through PostgREST. The server would then push the attacker's text and links (javascript:, intent:) to every device. docs/notifications.md:6 says only that the v2 migration, which is not in this repository, made the tables unreachable with the anon key. It does not say whether the authenticated write policies were dropped. That deployment fact decides whether this is exploitable.

**Claimed root cause.** Push content and authorship are enforced at only one writer, the Basic-Auth admin route (buildCampaignRow/validateJourney). The privileged consumer (schedulerTick -> runDueCampaigns -> executeCampaign; runJourneys -> runJourney) treats every row in notifications_campaigns or notification_journeys as validated and written by an admin. Any principal that can write those tables directly through PostgREST gets unvalidated content delivered to the row's audience, up to every device, under the server's FCM identity.

### Source trace

1. **entrypoint** `workers/campaign-scheduler.js:89` `runDueCampaigns` — supabase.rpc('notif_claim_due_campaigns', {p_claimed_by, p_scope: SERVER_LABEL, p_limit: 3}) claims due rows whose server_scope is SERVER_LABEL or NULL (comment at lines 11-13). Content and author are whatever any table writer stored.
2. **propagation** `workers/campaign-scheduler.js:121` `runDueCampaigns` — Each claimed row is passed unchanged to executeCampaign. The only check is lateness (lines 108-119); there is no content or created_by check.
3. **propagation** `services/campaigns.js:266` `executeCampaign` — campaignAudience normalises the stored audience or maps legacy target_type 'all' to {mode:'all'}. campaignPushData (line 267) builds the data map from the stored title/body/link_url/image_url/data. validateContent is never called.
4. **propagation** `services/push.js:289` `deliverToAudience` — Pages through every token of the audience via audiencePages (the notif_audience_page RPC or the user_fcm_tokens fallback) and sends each page.
5. **sink** `services/push.js:182` `sendMessageToTokens` — admin.messaging().sendEachForMulticast sends the stored content to every device in the batch with the server's Firebase credentials.

### Verified evidence

- `services/campaigns.js:104` — validateContent runs only inside buildCampaignRow; validateJourney (line 382) is the journey equivalent. Only routes/notifications-v2.js calls them (lines 492, 508, 654, 662), and that router sits behind router.use(requireBasicAuth) at line 58.
- `services/campaigns.js:245` — executeCampaign trusts the stored row. Its only checks are the DEAD_MATCH and kickoff-passed checks for kickoff-relative campaigns (lines 250-263). It has no validateContent, created_by or server_scope check.
- `services/campaigns.js:462` — runJourney builds journeyPushData from the stored journey row without validateJourney and delivers it at line 478. runJourneys selects every enabled journey with a NULL or matching server_scope (workers/campaign-scheduler.js:128-132).
- `server.js:202` — startCampaignScheduler() is called outside the DISABLE_WORKERS block (lines 190-197). The Coolify deployment (DISABLE_WORKERS=true) therefore runs it unless NOTIFICATION_SCHEDULER_ENABLED=false.
- `sources/onde-futebol-admin/database/migrations/create_notifications_campaigns.sql:44` — The bundled original policies let any auth.role() = 'authenticated' session INSERT (lines 44-47), UPDATE (50-53) and DELETE (56-59) notifications_campaigns. Whether they are still deployed is not visible in this repository.
- `services/own-auth.js:327` — signAccessToken gives every signed-in app user an HS256 token with aud and role 'authenticated'. It is signed with the project JWT secret 'so RLS and PostgREST treat it as theirs', so any surviving 'authenticated' write policy is usable by ordinary app users.
- `docs/notifications.md:6` — Strongest source-visible control, stated but not shown: 'The notification tables are no longer reachable with the public anon key' after the v2 migration, whose SQL is not in this repository. It does not say whether the 'authenticated' write policies were dropped.
- `services/campaigns.js:51` — Even on the validated path, isUrlLike accepts any parseable scheme (javascript:, intent:), so link_url is not limited to https or the app's deep-link scheme.

### Exact blockers

- The deployed RLS policies and table grants for public.notifications_campaigns and public.notification_journeys (anon and authenticated roles) are not in this repository. The bundled original migration allows 'authenticated' INSERT/UPDATE/DELETE on notifications_campaigns. Whether onde-futebol-admin's 20261105_notifications_v2.sql dropped those policies, and what it set for notification_journeys, can only be checked in the owner's database or that repository.
- The body of notif_claim_due_campaigns is not in this repository: which statuses and scheduled_at condition it claims, and whether it claims rows with a NULL server_scope or a NULL audience. Only the comment at workers/campaign-scheduler.js:11-13 documents it.

### Bounded local resolution

Done in the parent sandbox at aeab46f. agents/v3-05-onde-server-services-campaigns-js-execut/artifacts/out/check-1.txt runs schedulerTick with the scheduler at its production default and a stubbed claim that returns one legacy old-panel row (target_type 'all', no audience or server_scope, arbitrary created_by, 130-character title, http image, javascript: link). The row went to both dummy tokens through sendEachForMulticast with the content unchanged and was patched 'sent'. agents/s10-workers-migration/artifacts/out/check-1.txt covers an audience-'all' row and runJourney. Regression after a fix: the same harnesses must show validateContent/validateJourney errors, the row marked failed and zero FCM calls.

### Owner-observed deployment check

Owner, read-only, in the Supabase SQL editor: (1) select tablename, policyname, roles, cmd, qual, with_check from pg_policies where tablename in ('notifications_campaigns','notification_journeys'); (2) select table_name, grantee, privilege_type from information_schema.role_table_grants where grantee in ('anon','authenticated') and table_name in ('notifications_campaigns','notification_journeys'); (3) select pg_get_functiondef('public.notif_claim_due_campaigns'::regproc). Confirmed if a policy plus a table grant lets anon or authenticated INSERT or UPDATE either table (for example 'Authenticated users can create campaigns' still exists) and the claim function picks up due 'scheduled' rows with a NULL server_scope. Disproved if only service_role can write both tables. Do not insert or update rows in production.

## N7. Access tokens from onde-server always say is_anonymous=false and amr=oauth, even for anonymous Supabase sessions carried over through /auth/refresh

`own-auth/signAccessToken/is_anonymous-claim-hardcoded-false` · affected boundary: own token issuance, OAuth/OIDC binding, account linking, session revocation

signAccessToken puts fixed values into every access token it signs: is_anonymous:false, aal:'aal1' and an amr entry with method 'oauth'. It never reads them from the account. The Supabase carry-over function onde_auth_session_from_supabase accepts any unrevoked auth.refresh_tokens row and turns it into an onde-server session. It refuses only deleted or banned users, so anonymous auth.users rows are converted too. If anonymous sign-ins are enabled in GoTrue, an anonymous user can send its own Supabase refresh token to the unauthenticated POST /auth/refresh. It gets back a token signed with the project JWT secret (aud and role 'authenticated') whose is_anonymous claim is false, while the user object in the same response (and GET /auth/user) says is_anonymous=true. Supabase's documented way to keep anonymous users out of tables or Storage is an RLS or Storage policy on auth.jwt()->>'is_anonymous'. Any such policy would treat these tokens as permanent users. The minted token still carries app_metadata, which for GoTrue anonymous users normally holds provider 'anonymous', and onde_provider is taken from that same provider. So a policy that checks app_metadata would still tell the two apart. Only checks on the is_anonymous claim (or on amr) are affected. The server's own data access uses the service-role client and never reads is_anonymous, so no in-repository route depends on the wrong claim. Whether anyone is affected depends on deployment facts this repository does not contain.

**Claimed root cause.** Claim binding: services/own-auth.js:336-339 hard-codes aal, amr and is_anonymous:false instead of taking them from the user row it receives (user.is_anonymous is in that row, from onde_auth_user_json at sql/own-auth/01_own_auth.sql:68). sql/own-auth/02_discord_and_supabase_sessions.sql:205-238 converts the refresh tokens of anonymous users without refusing them, and the server does not pass the flag into the token. So the token claims an identity class (permanent, OAuth-authenticated) that the account does not have.

### Source trace

1. **entrypoint** `routes/own-auth.js:70` `POST /auth/refresh` — Unauthenticated route (rate-limited only) passes req.body.refresh_token and the User-Agent to auth.refresh.
2. **propagation** `services/own-auth.js:468` `ownAuth.refresh` — If onde_auth_session_refresh finds no own session and the token is at most 255 characters, calls onde_auth_session_from_supabase with the raw token. The returned row.user goes to sessionResponse unchanged (line 477).
3. **propagation** `sql/own-auth/02_discord_and_supabase_sessions.sql:226` `onde_auth_session_from_supabase` — For a valid auth.refresh_tokens row it refuses only users with deleted_at set or a current ban (226-229). Anonymous users are converted into an onde_auth_sessions row, and onde_auth_user_json (241) returns their is_anonymous=true.
4. **sink** `services/own-auth.js:339` `signAccessToken` — The token is signed with the project JWT secret, with is_anonymous:false, aal1 and amr [{method:'oauth'}] whatever the user row says. verifyAccessToken/requireUser accept it, and PostgREST/RLS would accept it as a non-anonymous authenticated user.

### Verified evidence

- `services/own-auth.js:336` — aal:'aal1', amr method 'oauth' (337) and is_anonymous:false (339) are constants in signAccessToken, not derived from the user or the session.
- `sql/own-auth/01_own_auth.sql:68` — onde_auth_user_json returns the account's real is_anonymous, so the server has the value in row.user when it signs the token but does not put it in the token.
- `sql/own-auth/02_discord_and_supabase_sessions.sql:227` — The only user-state refusal in the carry-over is deleted_at or banned_until. There is no 'not u.is_anonymous' check, although the email-linking branch at line 61 does exclude anonymous users, so the code knows about anonymous accounts.
- `services/own-auth.js:477` — refresh signs the token from row.user. In an independent sandbox run where the carry-over returned a user with is_anonymous:true, the response user had is_anonymous=true while the token claims had is_anonymous=false, amr ['oauth'], aal1, aud/role 'authenticated', and verifyAccessToken accepted the token (agents/v3-06-own-auth-signaccesstoken-is-anonymous-cl/artifacts/out/check-1.txt).

### Exact blockers

- Whether anonymous sign-ins are enabled for the project's Supabase Auth (GoTrue configuration, not in this repository). If they are disabled, no anonymous auth.refresh_tokens rows can exist and the carry-over cannot produce the mismatch.
- Whether any RLS policy, Storage policy or other consumer of user JWTs uses the is_anonymous claim (or amr) to restrict anonymous users. No such policy is in the in-scope source, and onde-server's own routes use the service-role client and never read the claim. Without such a consumer, the wrong claim crosses no boundary.

### Bounded local resolution

Already reproduced with a fake rpc in the parent sandbox: when the carry-over returns a user with is_anonymous:true and app_metadata.provider 'anonymous', auth.refresh returns a token whose claims are is_anonymous=false, amr ['oauth'], aal1, aud/role 'authenticated', and verifyAccessToken accepts it (agents/v3-06-own-auth-signaccesstoken-is-anonymous-cl/artifacts/out/check-1.txt). Fix: in signAccessToken set is_anonymous: user.is_anonymous === true and derive amr from the provider ('anonymous' for anonymous users). Or refuse anonymous users in onde_auth_session_from_supabase by adding 'or u.is_anonymous' to the refusal at 02:226-229. Regression test: a carry-over user with is_anonymous:true either yields a token whose is_anonymous claim is true or is refused with 401.

### Owner-observed deployment check

Owner-observed, read-only: (1) In the Supabase dashboard, Authentication > Sign In / Providers, check whether 'Allow anonymous sign-ins' is on. Also run select count(*) from auth.users where is_anonymous to see whether anonymous accounts exist. (2) Run select schemaname, tablename, policyname, qual, with_check from pg_policies where qual ilike '%is_anonymous%' or with_check ilike '%is_anonymous%' or qual ilike '%amr%' (this covers storage.objects policies too) to list policies that depend on the claim. The mismatch is reachable only if (1) is enabled or anonymous rows exist and (2) returns at least one policy. Do not mint tokens against production to test this.

## N8. /auth/logout answers 204 for a Supabase Auth refresh token that has not been carried over, and leaves it usable at /auth/refresh

`own-auth/signOut/supabase-refresh-token-not-revoked` · affected boundary: own token issuance, OAuth/OIDC binding, account linking, session revocation

POST /auth/logout needs no authentication. It hashes the submitted refresh_token and calls only onde_auth_session_revoke. That function revokes onde_auth_sessions rows whose refresh_hash or previous_hash matches the hash. A Supabase Auth refresh token that was never carried over matches no row. The function returns false, signOut throws that result away, and the route still answers 204. The token's auth.refresh_tokens row keeps revoked=false. Anyone who still holds the token can later POST it to /auth/refresh. refresh() then falls back to onde_auth_session_from_supabase, which accepts any unrevoked auth.refresh_tokens row with a live session and creates a new onde-server session for that user with a 180-day sliding refresh token. Independent route-level reproduction (agents/v3-07-own-auth-signout-supabase-refresh-token/artifacts/out/check-1.txt) used the real server.js routing with the RPC results stubbed. POST /auth/logout with a 12-character token returned 204 and called only rpc:onde_auth_session_revoke. POST /auth/refresh with the same token then returned 200 with an access token, after calling onde_auth_session_refresh and then onde_auth_session_from_supabase with the same token. The SQL that keeps the row usable is read from source (02:208, 01:246). It was not executed here. Run 1's verifier v3-08 ran it on a throwaway Postgres. Real-world impact depends on a client actually sending a Supabase token to onde's /auth/logout. The Android app source checked out locally at /home/user/audit-src/app (commit 0e3d1440) does not do this. UserSession.signOut (app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt:330-357) calls OwnAuthApi.signOut (POST /auth/logout) only when the stored session is marked ownAuth. A Supabase session is marked ownAuth only after onde's /auth/refresh has carried it over (UserSession.kt:177-180), and by then the stored refresh token is an onde token. Every other session goes to GoTrue's /auth/v1/logout?scope=local (AuthApi.kt:101-107). OwnAuthSessionTest.kt:132-136 asserts this split. The in-repo admin panels use supabase.auth.signOut(). The website's sign-out code is not available locally, and neither is whether GoTrue's /logout is still deployed.

**Claimed root cause.** signOut (services/own-auth.js:563-566) calls only onde_auth_session_revoke(sha256(token)) and ignores the boolean it returns. That function (sql/own-auth/01_own_auth.sql:238-251) updates only public.onde_auth_sessions. /auth/refresh honours a second kind of credential: live auth.refresh_tokens rows, through onde_auth_session_from_supabase (services/own-auth.js:467-475; sql/own-auth/02_discord_and_supabase_sessions.sql:184-238). Logout has no revoke counterpart for that kind, so it does not invalidate every credential that refresh accepts.

### Source trace

1. **entrypoint** `routes/own-auth.js:71` `POST /auth/logout` — Unauthenticated route. It passes req.body.refresh_token to auth.signOut, and handle() (line 59) answers 204 because the work function returns undefined.
2. **propagation** `services/own-auth.js:565` `ownAuth.signOut` — Calls only onde_auth_session_revoke with p_refresh_hash = sha256(token). The boolean result is discarded, so a token that matched nothing still resolves.
3. **propagation** `sql/own-auth/01_own_auth.sql:246` `onde_auth_session_revoke` — Updates only public.onde_auth_sessions rows that match refresh_hash or previous_hash. auth.refresh_tokens is never touched, so a Supabase token stays revoked=false.
4. **propagation** `services/own-auth.js:467` `ownAuth.refresh` — A later POST /auth/refresh with the same token finds no own session, and because the token is 255 characters or fewer it falls back to onde_auth_session_from_supabase with the raw token.
5. **sink** `sql/own-auth/02_discord_and_supabase_sessions.sql:236` `onde_auth_session_from_supabase` — The token row is found by r.token = p_token and not r.revoked (line 208), so it still matches after logout. A new onde_auth_sessions row is inserted for the same user, expiring in p_ttl_days (180).

### Verified evidence

- `sql/own-auth/02_discord_and_supabase_sessions.sql:208` — The carry-over accepts any auth.refresh_tokens row that is not revoked and has a live auth.sessions row. Only this refresh path ever sets revoked=true (lines 231-233). Logout has no equivalent.
- `sql/own-auth/02_discord_and_supabase_sessions.sql:176` — Design comment: the apps and the website hold Supabase Auth refresh tokens (12 characters, auth.refresh_tokens) that are carried over through /auth/refresh.
- `docs/own-auth.md:35` — Documents that /auth/refresh takes Supabase Auth refresh tokens. Line 28 documents POST /auth/logout {refresh_token} -> 204, and line 13 states the plan to remove GoTrue entirely.
- `docs/own-auth.md:91` — Notes that the app still uses Supabase Auth's own endpoints, including /auth/v1/logout, for sessions GoTrue issued. This is the path that today revokes Supabase sessions on sign-out.
- `routes/own-auth.js:59` — handle() returns 204 whenever the work function resolves to undefined, so the caller cannot tell a revoked session from a token that matched nothing.

### Exact blockers

- Website sign-out behaviour (client code not in either local repository): does the ondeassistir.tv website ever send POST /auth/logout to onde-server with a Supabase Auth refresh token that has not been carried over? The local Android source (/home/user/audit-src/app at 0e3d1440, UserSession.kt:330-357 and OwnAuthSessionTest.kt:132-136) sends only onde-issued or already carried-over tokens to onde's /auth/logout and sends Supabase sessions to GoTrue /auth/v1/logout?scope=local. Whether that local checkout matches the shipped build is also not established.
- Deployment fact: is GoTrue's /auth/v1/logout still served for the production database? If GoTrue is removed as docs/own-auth.md plans, the app's Supabase-session sign-out fails silently (UserSession.kt:348-355). That would be a related gap in the client, not this server root cause, and onde's /auth/logout would be the only server sign-out left for such tokens.

### Bounded local resolution

Done: agents/v3-07-own-auth-signout-supabase-refresh-token/artifacts/out/check-1.txt (sandbox, server.js in-process dispatch, RPC results stubbed: revoke=false, own refresh=null, carry-over=dummy session). POST /auth/logout {refresh_token:'abcDEF123xyz'} returned 204, and the only RPC was onde_auth_session_revoke. POST /auth/refresh with the same token returned 200 with an access token for the dummy user, after onde_auth_session_refresh and then onde_auth_session_from_supabase(p_token = the same token). Run 1's v3-08 reproduced the SQL half on a throwaway Postgres: revoked stayed f and refresh returned 200. A Postgres server is not available in this sandbox (only the psql client is), so it was not re-run. Optional repeat with a disposable Postgres 16: apply 01, 03 and 02 plus minimal auth.users, auth.sessions and auth.refresh_tokens stubs, seed a dummy user and a live 12-character token, run select public.onde_auth_session_revoke(encode(sha256('<tok>'),'hex')) and then select public.onde_auth_session_from_supabase('<tok>', ...), and confirm the second call returns a session_id. No local step can settle the client blocker.

### Owner-observed deployment check

Owner check, non-destructive, with a dummy test account only. (1) Review the production website's sign-out code, or watch its network log, for a session that still holds a Supabase Auth refresh token. Does sign-out call POST https://<onde-server>/auth/logout with that token, or Supabase's /auth/v1/logout? (2) Confirm the shipped Android build matches the local UserSession.signOut logic. (3) Confirm whether GoTrue /auth/v1/logout is still served. If (1) shows onde's /auth/logout receiving a Supabase token, run select revoked from auth.refresh_tokens where token = '<test token>' after sign-out and expect false. Source fix: in signOut, when onde_auth_session_revoke returns false and the token is 255 characters or fewer, call a new service-role-only SQL function that marks the matching auth.refresh_tokens row and every token in its auth.sessions family revoked, mirroring 02:230-234.

## N9. SQL 01 tells operators to re-run it after the database move, which would restore the old, unhardened onde_auth_sign_in

`own-auth/sql-01/rerun-reverts-sign-in-hardening` · affected boundary: own token issuance, OAuth/OIDC binding, account linking, session revocation

The sign-in hardening exists only in the CREATE OR REPLACE onde_auth_sign_in definitions in 03_sign_in_hardening.sql and 02_discord_and_supabase_sessions.sql. Those definitions link an email only to a confirmed owner, keep an email on a new user only when it is verified and unclaimed, and refuse deleted accounts. 01_own_auth.sql still contains the older onde_auth_sign_in, and its header tells operators to run it again on the self-hosted database after the move. The file says it is 'safe to run more than once', and docs/own-auth.md calls the move a no-op. If 01 is re-applied after 03 and 02, the old function silently replaces the live one, and the grants in 01 are applied again. A sign-in to POST /auth/google or /auth/facebook would then go back to the old behaviour. Suppose a victim has no identity yet for that provider, and someone has registered an account with the victim's email that was never confirmed. The victim's later verified provider sign-in would then link to that account, which is the run-1 email-link-to-unconfirmed-account issue. A soft-deleted account could also sign in again through an identity it already had. New users would keep provider emails that were never verified. All Discord sign-ins would fail: the RPC raises unsupported_provider, the server maps it to database_error, and the Discord callback redirects back to the app with own_error=database_error. Source alone does not show that anyone will re-run 01, or which definition is live on each database.

**Claimed root cause.** 01_own_auth.sql:84-170 keeps an out-of-date definition of public.onde_auth_sign_in, a security-relevant SECURITY DEFINER function. It has no email_confirmed_at check on the email-link branch (119-124), no deleted_at refusal on the identity branch (114-117), and it stores unverified emails on new users (136). The same file tells operators to re-apply it on the self-hosted database (01:11-12) and calls itself safe to re-run (01:10). The only warning against re-running 01 is in the UNDO comment of 02 (02:282-283). docs/own-auth.md:96 tells operators that nothing changes after the move.

### Source trace

1. **entrypoint** `routes/own-auth.js:68` `POST /auth/google (and /auth/facebook at line 69)` — Anonymous internet sign-in route. It passes the provider token to auth.signIn.
2. **propagation** `services/own-auth.js:448` `ownAuth.signIn` — After the provider token is verified, it calls signInUser with the provider identity, its email and emailVerified.
3. **propagation** `services/own-auth.js:422` `signInUser` — Calls the database RPC onde_auth_sign_in. Whichever definition was applied last on that database decides how the identity is linked.
4. **propagation** `sql/own-auth/01_own_auth.sql:11` `file header operator instruction` — Tells operators to run 01 again on the self-hosted database after the move. Doing so after 03 and 02 replaces the hardened definition.
5. **propagation** `sql/own-auth/01_own_auth.sql:84` `create or replace function public.onde_auth_sign_in` — The old definition. It replaces the live function and allows only google and facebook (line 103).
6. **sink** `sql/own-auth/01_own_auth.sql:119` `onde_auth_sign_in email-link branch` — Links a verified provider email to the oldest non-deleted, non-anonymous account with that email, without checking email_confirmed_at (lines 120-124). The identity branch (lines 114-117) also returns deleted users without a deleted_at refusal.

### Verified evidence

- `sql/own-auth/01_own_auth.sql:10` — The file says it is 'Safe to run more than once', which encourages a re-run.
- `sql/own-auth/01_own_auth.sql:136` — New users get the provider email even when it is unverified (email_confirmed_at stays null). The hardened versions drop it.
- `sql/own-auth/03_sign_in_hardening.sql:55` — The confirmed-owner predicate (u.email_confirmed_at is not null) that a re-run of 01 removes.
- `sql/own-auth/03_sign_in_hardening.sql:44` — The user_deleted refusal on the identity branch that a re-run of 01 removes.
- `sql/own-auth/02_discord_and_supabase_sessions.sql:37` — The current definition, which adds 'discord'. A re-run of 01 drops Discord and makes Discord sign-ins raise unsupported_provider.
- `sql/own-auth/02_discord_and_supabase_sessions.sql:283` — The author's own UNDO note: running 01 'would drop 03's protections'. This is the only warning, and it sits in an UNDO comment.
- `docs/own-auth.md:96` — The setup docs say nothing changes after the move to the self-hosted database ('the SQL is in the dump'). They do not warn against re-running 01.
- `docs/own-auth.md:66` — The documented apply order is 01, then 03, then 02, and production has 01 and 03 since 4 Dec 2026. Any later application of 01 reverts the hardening.

### Exact blockers

- Deployment state is not visible in source. It is unknown which onde_auth_sign_in definition is live on each database the server uses, in particular on the self-hosted database after the planned move, and whether an operator has re-applied, or will re-apply, 01_own_auth.sql there after 03 and 02.
- The exploit path also depends on a deployment fact: whether the target database holds, or can still get, accounts with email_confirmed_at null. That would happen if GoTrue email signup without confirmation is enabled, or if the dump contains existing unconfirmed accounts.
- The local reproduction needs the SQL files to run against a disposable Postgres. The approved sandbox runner (tools/sandbox.sh) runs only Node harnesses. A Postgres 16 install exists on the host, but running target SQL outside the approved runner is forbidden, so this verifier made no local observation.

### Bounded local resolution

In an approved sandbox that provides a disposable Postgres with no network: create a stub auth schema (auth.users with id, aud, role, email, email_confirmed_at, deleted_at, banned_until, is_anonymous, is_sso_user, raw_app_meta_data, raw_user_meta_data, the token columns, the timestamps and instance_id; auth.identities with id default gen_random_uuid(), provider_id, user_id, provider, identity_data, email, and the timestamps; auth.refresh_tokens and auth.sessions stubs) and a service_role role. Apply 01, 03, 02, then 01 again. Step 1: insert dummy account A with email victim@example.test and email_confirmed_at null. Call select public.onde_auth_sign_in('google','g1','victim@example.test',true,'{}') and check whether the returned id equals A. After only 01, 03, 02 it should be a new user with a null email. Step 2: set deleted_at on A and call it again with ('google','g1',...). The expected result is no user_deleted exception. Step 3: call ('discord','d1','x@example.test',true,'{}') and check for unsupported_provider. Stop at these return values.

### Owner-observed deployment check

Owner check, read-only, on every live database (current Supabase and the self-hosted one after the move): select pg_get_functiondef('public.onde_auth_sign_in(text,text,text,boolean,jsonb)'::regprocedure). Confirm the output contains 'email_confirmed_at is not null', 'user_deleted' and 'discord'. Also check the Auth setting for email-signup confirmation (whether it is required). Source fix: remove onde_auth_sign_in from 01_own_auth.sql, or replace it with the 02 definition. Delete the 're-run after the move' instruction at 01:11-12 and the 'safe to run more than once' claim for that function. Add an explicit warning to docs/own-auth.md that 01 must never be re-applied after 03 and 02. Better still, fold 01, 03 and 02 into one idempotent migration whose final state is the hardened function.

## N10. Reel encoder accepts unauthenticated /compose jobs and writes public R2 reel objects under caller-chosen keys when REEL_ENCODER_TOKEN is unset or empty

`reel-encoder/server.js:authorised:token-fail-open` · affected boundary: network reachability, token fail-open, secret inheritance, container privileges

The reel-encoder is a separate Coolify app: a Node http server on 0.0.0.0:8080 that holds the R2 write credentials. Its only access control on POST /compose and GET /container-health is authorised() (reel-encoder/server.js:229-231): `return !TOKEN || req.headers['x-reel-token'] === TOKEN`. TOKEN is process.env.REEL_ENCODER_TOKEN || '' (line 64), so an unset or empty variable lets every request through. At startup the server only logs a warning (line 269) and keeps serving. The source comment at line 255 says no other layer checks the token any more. The retired Cloudflare Worker it replaced rejected requests when the token was empty (worker/index.js:70,88). reel-encoder/README.md:70 gives the app the public path https://api.ondeassistir.tv/reel-encoder, and README.md:84 says nothing else guards the URL. onde-server sends X-Reel-Token only when its own variable is set (services/reel.js:442), so a deployment where both sides lack the token works without errors and hides the gap.

If the token is empty, any caller who can reach the encoder can submit a multipart job. Each job holds a request body of up to 64 MiB in memory and runs ffmpeg for a clip of up to 60s. Encodes run one at a time (the busy flag), so while an attacker's job runs, legitimate jobs get 429. The service then writes the caller's image, and the MP4 made from it, to the R2 bucket with the encoder's credentials; the result is served under R2_PUBLIC_BASE_URL. On the single-card path, handleCompose passes the raw apiFootballId to composeAndUpload (server.js:176,206). sanitiseReelKey is applied only to the temp-directory slug (line 179). composeAndUpload therefore builds social-media/reels/${apiFootballId}.mp4 and .jpg from the raw value (services/reel-compose.js:563-564). A caller can overwrite any match reel or thumbnail, or a combined reel under social-media/reels/multi/. They can also place literal '/' and '..' segments in the object key. The multi path sanitises its key correctly (reel-compose.js:663,686).

I reproduced this independently with the unmodified handler and real /usr/bin/ffmpeg (agents/v3-09-reel-encoder-server-js-authorised-token/artifacts/out/check-1.txt). With REEL_ENCODER_TOKEN='' and no header, single-card jobs returned 200. They issued PutObject for social-media/reels/v3-dummy-1.{mp4,jpg}, social-media/reels/multi/v3-dummy-day.{mp4,jpg} and social-media/reels/../v3-dummy-escape.{mp4,jpg}. As calibration, the multi path turned key '../../v3-dummy' into social-media/reels/multi/..-..-v3-dummy. GET /container-health returned 200. With a token set, a missing or wrong header returned 401 with no PutObject, and the correct header returned 200. The source is unchanged since run 1. Whether production is exposed depends on two deployment facts the repository does not show: the encoder's runtime token, and whether the public route exists.

**Claimed root cause.** authorised() in reel-encoder/server.js:229-231 treats an empty REEL_ENCODER_TOKEN as 'no authentication required' instead of refusing to serve, and the startup path only warns (line 269). A second defect on the same path: composeAndUpload (services/reel-compose.js:563-564) builds the single-card R2 key from the unsanitised apiFootballId. handleCompose applies sanitiseReelKey (server.js:179) only to the temp-directory name.

### Source trace

1. **entrypoint** `reel-encoder/server.js:254` `http.createServer handler` — A POST whose last path segment is /compose reaches the compose branch, for example /reel-encoder/compose through the documented Coolify path, or /compose after prefix stripping.
2. **propagation** `reel-encoder/server.js:64` `module init` — TOKEN = process.env.REEL_ENCODER_TOKEN || ''; an unset or empty variable becomes the empty string.
3. **propagation** `reel-encoder/server.js:230` `authorised` — `return !TOKEN || req.headers['x-reel-token'] === TOKEN;` returns true for every request when TOKEN is empty, so the check at line 257 never rejects.
4. **propagation** `reel-encoder/server.js:179` `handleCompose` — sanitiseReelKey(key || apiFootballId) names only the temp directory (line 185); the raw apiFootballId read at line 176 is kept for the upload.
5. **propagation** `reel-encoder/server.js:206` `handleCompose` — The caller's image, the optional voice and cover, and the raw apiFootballId are passed to composeAndUpload.
6. **propagation** `services/reel-compose.js:563` `composeAndUpload` — videoKey = `social-media/reels/${apiFootballId}.mp4`; thumbKey at line 564 is built the same way. Both use the raw caller value.
7. **sink** `services/reel-compose.js:497` `uploadToR2` — PutObjectCommand writes the caller-derived MP4 and JPG to the R2 bucket under the caller-chosen key with the encoder's credentials. The returned URL is under R2_PUBLIC_BASE_URL.

### Verified evidence

- `reel-encoder/server.js:230` — The token check fails open when REEL_ENCODER_TOKEN is empty.
- `reel-encoder/server.js:255` — Source comment: nothing in front of the service checks the token any more (the Worker did), so this check is the only control.
- `reel-encoder/server.js:269` — An unset token only logs a warning; the server still listens on 0.0.0.0 (line 267) and serves /compose.
- `reel-encoder/worker/index.js:88` — The retired Worker failed closed when env.REEL_ENCODER_TOKEN was empty; line 70 does the same for /container-health.
- `reel-encoder/README.md:70` — The documented Coolify domain is https://api.ondeassistir.tv/reel-encoder, a public path.
- `reel-encoder/README.md:84` — REEL_ENCODER_TOKEN is documented as Required because 'nothing else guards this URL'. This is a deployment instruction, not an enforced control.
- `services/reel.js:442` — onde-server sends X-Reel-Token only when its own REEL_ENCODER_TOKEN is set, so a deployment where both sides lack it works without errors.
- `services/reel-compose.js:563` — The single-card R2 key interpolates the raw apiFootballId.
- `services/reel-compose.js:593` — sanitiseReelKey collapses anything outside [A-Za-z0-9._-] to '-'. The multi path applies it (lines 663,686); the single-card key does not.
- `reel-encoder/server.js:87` — readBody caps each request at 64 MiB. Combined with the one-at-a-time busy flag (line 68), unauthenticated jobs consume encoder memory and CPU and make legitimate jobs fail with 429 while they run.

### Exact blockers

- Whether the production reel-encoder Coolify app has a non-empty REEL_ENCODER_TOKEN in its runtime environment. This is a deployment setting not in the repository. With a non-empty token, the local check shows /compose returns 401 to callers without the secret and issues no PutObject.
- Whether https://api.ondeassistir.tv/reel-encoder, or another externally reachable address such as a published host port 8080, currently routes to the reel-encoder container. The README states this route, but no proxy configuration is committed.
- Secondary: whether R2 stores keys that contain '..' segments literally, so that public URL clients normalise the path and resolve it to a different object, or whether R2 normalises the key. This decides only whether apiFootballId can affect objects outside social-media/reels/. Overwriting other match reels and social-media/reels/multi/ combined reels needs no such fact.

### Bounded local resolution

Done independently in the parent sandbox: agents/v3-09-reel-encoder-server-js-authorised-token/artifacts/out/check-1.txt, from harness scratch/verify-enc.mjs run with NODE_OPTIONS=--disable-wasm-trap-handler. The harness loads the unmodified reel-encoder/server.js, maps its ./services/reel-compose.js import to the repository file (the image's COPY layout), captures http.createServer and drives the real handler in memory. It uses real /usr/bin/ffmpeg and the parent S3 stand-in. Results with REEL_ENCODER_TOKEN='' and no header: apiFootballId=v3-dummy-1, multi/v3-dummy-day and ../v3-dummy-escape each returned 200, with PutObject social-media/reels/v3-dummy-1.{mp4,jpg}, social-media/reels/multi/v3-dummy-day.{mp4,jpg} and social-media/reels/../v3-dummy-escape.{mp4,jpg}. The multi path with key ../../v3-dummy was sanitised to social-media/reels/multi/..-..-v3-dummy. GET /container-health returned 200. Results with REEL_ENCODER_TOKEN=v3-dummy-token: a missing or wrong header returned 401 with no PutObject, and the correct header returned 200. Regression test after the fix: start server.js with the token unset and assert that the process refuses to start, or that /compose and /container-health return 401 or 503 with no PutObject. Also post apiFootballId='a/b' and '../x' and assert a 400 with no PutObject.

### Owner-observed deployment check

The owner checks the following without sending any request to the encoder. (1) In Coolify, open the reel-encoder app's runtime environment and confirm REEL_ENCODER_TOKEN is present and non-empty, and that it equals onde-server's REEL_ENCODER_TOKEN. (2) Confirm the current container startup log does not contain '[reel-encoder] REEL_ENCODER_TOKEN is unset — requests are unauthenticated'. (3) In Coolify's domain and proxy settings, confirm whether api.ondeassistir.tv/reel-encoder is attached to this app and whether port 8080 is published on the host. If the token is empty and the route is reachable, the finding is confirmed for production. If the token is set, the fail-open remains a latent hardening defect. In either case the fix is: make authorised() fail closed (refuse to start, or return 503 on /compose and /container-health when TOKEN is empty), compare the token in constant time, and build the single-card key from sanitiseReelKey(apiFootballId), or require it to match ^[0-9]+$.

## N11. Anonymous /app/heartbeat passes a caller-chosen user_id and fcm_token to notif_touch_activity when DEVICE_ROUTES_REQUIRE_AUTH is unset

`routes/fcm.js:app-heartbeat-anonymous-user-id` · affected boundary: user_id ownership binding of tokens and subscriptions

server.js:169 mounts fcmRouter at '/'. POST /app/heartbeat (routes/fcm.js:380) is guarded only by bindDeviceUser. When the Authorization header does not start with the exact string 'Bearer ', bindDeviceUser calls next() unless DEVICE_ROUTES_REQUIRE_AUTH === 'true' (middleware/auth.js:169-174). A lowercase 'bearer' header takes the same tokenless path. On that path the body's user_id is never bound to an authenticated subject. The handler then calls the service-role RPC notif_touch_activity with p_user_id=<caller-chosen user_id> and p_fcm_token=<caller-chosen token>. The route comment (routes/fcm.js:374-378) and docs/notifications.md (lines 64-67 and 114-122) say this RPC feeds app_user_activity.last_seen_at. That value drives the require_heartbeat filter of the 'inactive' journeys and the inactivity audience segments. An anonymous caller who knows a victim's user UUID could therefore mark the victim as recently active, or as a heartbeat user, which changes which lifecycle pushes the victim gets. Depending on the RPC body, the call might also bind or move the caller's token onto the victim. A local sandbox run of the real server.js reproduced the route side with DEVICE_ROUTES_REQUIRE_AUTH unset. An anonymous call naming the victim's user_id with an attacker-chosen fcm_token returned 200 and invoked notif_touch_activity with the victim's p_user_id and that p_fcm_token. An anonymous call and a lowercase 'bearer' call that named only the victim's user_id also returned 200 and invoked it with the victim's p_user_id and p_fcm_token null. Because heartbeatAllowed keys on the caller-chosen id, 20 anonymous calls for the victim's id made the victim's next heartbeat return 429 for that minute. With the flag set to 'true', calls naming a user_id without a valid Bearer token returned 401 with no DB call. Token-only signed-out heartbeats were still accepted, as designed. A valid Bearer token naming another user is rejected with 403 (s07 check A3). The RPC body is not in this repository, so what it writes for the database is unverified.

**Claimed root cause.** bindDeviceUser (middleware/auth.js:168-174) lets any request without an exact 'Bearer ' prefix through unless DEVICE_ROUTES_REQUIRE_AUTH === 'true'. On that tokenless path the body user_id stays unbound to an authenticated subject. The heartbeat handler (routes/fcm.js:381-394) passes it, with a caller-chosen fcm_token, to the service-role RPC notif_touch_activity. The per-identity limiter heartbeatAllowed (routes/fcm.js:21-30, called at 385) keys on the same caller-chosen value.

### Source trace

1. **entrypoint** `routes/fcm.js:380` `router.post('/app/heartbeat', bindDeviceUser, ...), fcmRouter mounted at '/' (server.js:169)` — Public route reachable by any internet caller. Its only guard is bindDeviceUser.
2. **propagation** `middleware/auth.js:170` `bindDeviceUser tokenless branch` — A header without the exact 'Bearer ' prefix (absent, or lowercase 'bearer') reaches next() unless DEVICE_ROUTES_REQUIRE_AUTH === 'true'. req.body.user_id is not bound to a subject on this path.
3. **propagation** `routes/fcm.js:381` `heartbeat handler body destructuring` — user_id, fcm_token, device_type and app_version are taken from req.body. Line 385 rate-limits on String(user_id || fcm_token), a value the caller chooses.
4. **sink** `routes/fcm.js:389` `supabase.rpc('notif_touch_activity', {p_user_id, p_platform, p_app_version, p_fcm_token})` — The service-role client runs the activity-recording RPC with the caller's user_id and token. The RPC's writes are defined outside this repository.

### Verified evidence

- `routes/fcm.js:390` — p_user_id is String(user_id).slice(0, 100). The caller's value is only truncated, with no subject binding on the tokenless path.
- `routes/fcm.js:393` — p_fcm_token is the caller-chosen token, passed together with the caller-chosen user id.
- `routes/fcm.js:376` — The route comment says it feeds app_user_activity.last_seen_at, which the 'not opened for N days' journeys use.
- `middleware/auth.js:154` — anonymousDeviceCallAllowed allows a tokenless call only for a heartbeat without user_id. The flag therefore closes the victim-naming path, but it is off unless explicitly set to 'true'.
- `middleware/auth.js:169` — Only the exact 'Bearer ' prefix enters token verification. Any other header, including lowercase 'bearer', takes the tokenless path.
- `routes/fcm.js:21` — heartbeatAllowed keys on the caller-supplied id. Locally, 20 anonymous calls for the victim's id made the victim's next heartbeat return 429 for that minute.
- `docs/notifications.md:64` — require_heartbeat (default on): inactive journeys consider only users whose app has called POST /app/heartbeat at least once.
- `docs/notifications.md:118` — Docs: a token-only call counts as an open for the token's user, and ids that match no known user or device are ignored. Whether a user_id plus token pair rebinds the token is not stated.
- `routes/notifications-v2.js:368` — The admin user view reads app_user_activity by user_id, so this is product state used by admin tooling.

### Exact blockers

- The definition of notif_touch_activity is not in this repository. It lives in onde-futebol-admin database/migrations/20261105_notifications_v2.sql. Unknown: what it writes for p_user_id (app_user_activity last_seen_at/first_seen or a heartbeat marker), whether it ignores unknown ids, and whether a call with both p_user_id and p_fcm_token inserts, binds or moves that token's user_fcm_tokens.user_id.
- How notif_audience_page and the inactive-journey selection read app_user_activity (require_heartbeat, inactiveForDays, activeWithinDays) is not source-visible here. The downstream push-targeting effect therefore cannot be traced end to end.
- The deployed value of DEVICE_ROUTES_REQUIRE_AUTH on the Coolify and Render services has not been observed. With it set to 'true', the victim-naming path returns 401. Render also runs an older partial port (c9de73e) that may lack bindDeviceUser entirely.
- The route side is reproduced locally in agents/v3-10-routes-fcm-js-app-heartbeat-anonymous-us/artifacts/out/check-1.txt (H1-H7), pending parent promotion. The database effect cannot be observed without the external migration.

### Bounded local resolution

Apply onde-futebol-admin database/migrations/20261105_notifications_v2.sql to a disposable local Postgres. Seed dummy users A (attacker) and B (victim). Seed user_fcm_tokens rows ('token-A' owned by A, 'token-B' owned by B). Set B's app_user_activity.last_seen_at 30 days back, or leave B with no row. As service_role, call notif_touch_activity(p_user_id => B, p_platform => null, p_app_version => null, p_fcm_token => null) and check whether B's last_seen_at or heartbeat marker changes. Then call it with p_user_id => B and p_fcm_token => 'token-A', and check whether user_fcm_tokens.user_id for 'token-A' changes to B or a new row appears. Also call it with a random unknown UUID and confirm that no row is created. Run notif_audience_page with {mode:'segment', inactiveForDays:14} and the inactive-journey candidate query before and after, and check whether B drops out or becomes eligible. Route-side behaviour is already shown in agents/v3-10-routes-fcm-js-app-heartbeat-anonymous-us/artifacts/out/check-1.txt.

### Owner-observed deployment check

Read-only owner checks. Confirm the value of DEVICE_ROUTES_REQUIRE_AUTH in the Coolify and Render service settings, and which commit Render runs. In the Supabase SQL editor run SELECT pg_get_functiondef('public.notif_touch_activity'::regproc), and also for notif_audience_page and the journey selection function. Confirm which tables and columns they write and read for p_user_id and p_fcm_token, and whether user_fcm_tokens.user_id can change. Do not send heartbeats to the deployed endpoint.

## N12. Anonymous API-Football proxy routes still make uncached calls with the server key on every request, and only /trophies has a per-client limit

`routes/public-proxies:anonymous-api-football-no-rate-limit` · affected boundary: per-request paid upstream calls and unbounded caches

Run-1 N13 is still open at aeab46f. These routes need no authentication, and each request calls API-Football with the server's API_FOOTBALL_KEY. None of them has a response cache or a per-client limit:
- GET /fixtures?id= makes 5 upstream calls per request.
- GET /fixtures?team=&last|next=, GET /fixtures/{rounds,events,lineups,players,statistics,predictions,odds}, GET /predictions?fixture= and GET /leagues?id= (for a league in the leagues table) make 1 call each.
- The players leaderboards make a live call when no stored rows exist for the league and season.

Public GET /standings still honours ttl=0. That skips the memory cache and the standings_cache table, so every such request makes a fresh upstream call and upserts the shared standings_cache row for a league/season the caller chooses. /fixtures-rounds no longer honours ttl=0 and only accepts numeric league and season. Even so, each new numeric league/season pair costs one call and writes one persistent rounds_cache row. /trophies is now capped at 20 ids per request and 30 requests a minute per client address. That still allows 600 upstream calls a minute per address, with no cache.

This was reproduced locally through the real server.js routing, with fetch and axios stubbed and one client address:
- 10 /fixtures?id=1 requests made 50 api-sports.io calls.
- 10 /predictions requests made 10 calls, and 10 /fixtures/odds requests made 10.
- 10 /standings?ttl=0 requests made 10 calls and 10 standings_cache upserts. Without ttl the same requests made 0 calls.
- 10 invented numeric /fixtures-rounds leagues made 10 calls and 10 rounds_cache upserts.
- 31 /trophies requests with 20 ids each gave 30 x 200, then a 429, after 600 calls.

Whether this exhausts or overbills the API-Football plan depends on two things outside the repository. One is the plan's quota and overage policy; the plan is shared with the live-sync workers. The other is any edge rate limit or cache.

**Claimed root cause.** The public routers call fetch or axios directly with process.env.API_FOOTBALL_KEY, with no cache in front of them and no per-client limiter:
- routes/fixtures.js:20-33 fetchFromApi, used at lines 59-63, 83 and 233-434
- routes/predictions.js:35
- routes/standings.js:94, forced by ttl === '0' at line 137, which skips the cache checks at lines 104-115
- routes/fixtures-rounds.js:19
- routes/leagues.js:153
- routes/players.js:359

server.js:148-160 mounts these routers with no limiter. The only global middleware is cors and express.json (lines 61 and 94). The generic rateLimit in middleware/auth.js:223 is never mounted. ipRateLimit is used only on /trophies (routes/trophies.js:33), and that budget is multiplied by up to 20 upstream ids per request (MAX_IDS at line 32).

### Source trace

1. **entrypoint** `server.js:149` `app.use('/fixtures', fixturesRouter)` — Mounted with no auth or rate-limit middleware. /predictions (148), /fixtures-rounds (152), /leagues (153), /standings (154), /players (156) and /trophies (160) are mounted the same way. The only global middleware is cors (61) and express.json (94).
2. **propagation** `routes/fixtures.js:58` `router.get('/') id branch` — Any anonymous ?id= request without ids runs five fetchFromApi calls in parallel (lines 59-63). Nothing is cached.
3. **propagation** `routes/standings.js:137` `publicRouter.get('/')` — forceFresh = ttl === '0' comes straight from the anonymous query string. getCachedStandings then skips the memory and standings_cache lookups, fetches at line 94 and upserts the shared row at line 121.
4. **sink** `routes/fixtures.js:28` `fetchFromApi` — fetch to https://v3.football.api-sports.io with header x-apisports-key = process.env.API_FOOTBALL_KEY (API_HEADERS, line 17). Each call spends quota on the server's key.

### Verified evidence

- `routes/standings.js:121` — Each forced fetch upserts the shared standings_cache row for the league and season the caller chose.
- `routes/trophies.js:33` — ipRateLimit allows 30 requests a minute per clientIp. With MAX_IDS = 20 (line 32), that is 600 upstream calls a minute per client address.
- `routes/predictions.js:35` — axios.get to API-Football /predictions with the server key on every anonymous request. Nothing is cached.
- `routes/fixtures-rounds.js:19` — The fetch to API-Football runs for every numeric league/season pair not seen before, and the result is upserted into the persistent rounds_cache table. ttl=0 is no longer honoured on this route.
- `routes/leagues.js:153` — For a league id that exists in the leagues table, fetch to API-Football /leagues?id= runs on every request. Nothing is cached.
- `routes/players.js:359` — When no leaderboard rows exist for the caller's league and season, or the table query fails, the route makes a live API-Football call each time.
- `middleware/auth.js:223` — The generic rateLimit middleware is defined but not mounted anywhere. A grep finds ipRateLimit used only in routes/trophies.js.

### Exact blockers

- The API-Football plan's daily and per-minute request quota is not in the repository, and neither is what happens when it is exceeded: a hard 429 or billed overage. The Render live-sync worker shares this plan.
- The repository does not show whether an edge layer in front of api.ondeassistir.tv rate-limits or caches these GET routes. Candidates are Coolify Traefik middlewares, a WAF, or Cloudflare. Per middleware/client-ip.js comments, the domain currently resolves straight to the origin.

### Bounded local resolution

Done, sandbox output in agents/v3-12-routes-public-proxies-anonymous-api-foot/artifacts/out/check-1.txt. The harness dispatches through the real server.js with fetch and axios stubbed and one X-Forwarded-For address, and gave these counts:
- /fixtures?id=1: 10 requests, 50 api-sports.io calls.
- /predictions?fixture=1: 10 requests, 10 calls.
- /fixtures/odds?fixture=1: 10 requests, 10 calls.
- /standings?league=39&season=2024&ttl=0: 10 requests, 10 calls and 10 standings_cache upserts.
- The same request without ttl: 0 calls.
- Invented numeric /fixtures-rounds leagues: 10 requests, 10 calls and 10 rounds_cache upserts.
- /fixtures-rounds with ttl=0 on a cached key: 0 calls.
- /trophies with 20 ids: 31 requests gave 30 x 200 and then a 429, after 600 calls.

Nothing more can be decided locally.

### Owner-observed deployment check

Two read-only checks for the owner; no live probing is needed:
1. On the API-Football dashboard, read the plan's daily and per-minute limits, the overage policy, and recent usage.
2. In the Coolify Traefik labels and middlewares for onde-server-api, and any Cloudflare or WAF rules, check for a per-IP rate limit or cache rule on /fixtures, /predictions, /standings, /fixtures-rounds, /leagues, /players and /trophies.

If nothing there bounds anonymous volume, the fix is to:
- mount ipRateLimit on these routers,
- stop honouring ttl=0 on public /standings,
- validate numeric league and season,
- add short-TTL caches keyed on validated ids,
- weight the /trophies limit by id count.

## N13. Anonymous /standings?ttl=0 can overwrite the shared standings_cache row with an upstream error body by spelling season or league differently

`routes/standings.js:getCachedStandings:unnormalized-league-season-shared-cache-key` · affected boundary: shared cache rows written from anonymous requests

GET /standings is mounted at server.js:154 with no auth middleware. It reads league, season and ttl from the query string and does not validate them. ttl === '0' forces an upstream fetch and a write to the shared row (routes/standings.js:137). getCachedStandings builds the in-memory key from the raw strings (line 101). fetchStandingsFromAPI puts the same raw strings into the API-Football URL without encoding (line 93) and only checks resp.ok (line 95). The raw strings and the fetched payload are then upserted into the shared standings_cache table (line 121), with no check of the payload's errors, results or response fields. If league_id and season are integer columns and the conflict key is (league_id, season), PostgREST casts season '02024' (or ' 2024') to 2024. The anonymous write then replaces the real (39, 2024) row, while the upstream request carried the literal malformed value. If API-Football answers that value with HTTP 200 and an errors-only body, that body is stored with a fresh updated_at. For 6 h, and longer if the request is repeated, every process whose memory cache is cold reads it at line 111 and serves it to all clients asking for that league and season. Repeating with ttl=0 keeps it in place. The same lack of a payload check also means an anonymous ttl=0 on the correctly spelled key stores any HTTP-200 error body the provider returns at that moment, such as a quota message. That path needs no database cast but still depends on the provider's behavior. Sandbox check agents/v3-13-routes-standings-js-getcachedstandings-u/artifacts/out/check-1.txt reproduced the source-visible part with a stubbed Supabase client and a stubbed fetch. An anonymous GET /standings?league=39&season=02024&ttl=0 fetched https://v3.football.api-sports.io/standings?league=39&season=02024 and upserted {league_id:'39', season:'02024', payload:<simulated errors body>}. An anonymous GET /standings?league=39&season=2024&ttl=0, with a simulated 200 error body, upserted {league_id:'39', season:'2024', payload:<errors body>}. Two facts were simulated, not observed: the database cast and conflict behavior, and the provider's answer.

**Claimed root cause.** routes/standings.js does not validate or normalize league and season. The raw strings form the memory key (line 101) and the upstream URL (line 93). The shared database row is keyed by whatever the database casts those strings to (line 121). Any resp.ok payload is cached, including an API error object (line 95). The public ttl=0 switch (line 137) lets any anonymous caller force the fetch and the shared write. The sibling routes/fixtures-rounds.js (lines 84-92) closes the same pattern: it requires ^\d{1,6}$ and ^\d{4}$ and passes Number() values.

### Source trace

1. **entrypoint** `routes/standings.js:130` `publicRouter.get('/') mounted at /standings (server.js:154), no auth` — Raw req.query league, season and ttl are read. The only check is that league and season are non-empty. ttl === '0' sets forceFresh (line 137).
2. **propagation** `routes/standings.js:101` `getCachedStandings` — The memory key `${league}_${season}` is built from the raw strings ('39_02024'), so it is separate from the victim's in-process key '39_2024'.
3. **propagation** `routes/standings.js:93` `fetchStandingsFromAPI` — The upstream URL `...?league=${league}&season=${season}` carries the raw '02024', with no encoding. Only resp.ok is checked (line 95), so an HTTP 200 body holding errors is returned as the payload.
4. **sink** `routes/standings.js:121` `getCachedStandings` — upsert({league_id: league, season, payload, updated_at: now}) on the shared standings_cache with the raw strings and no onConflict. With integer columns and a (league_id, season) key, '02024' resolves to the victim's (39, 2024) row. Later cold-cache reads at line 111 return it as fresh for 6 h.

### Verified evidence

- `routes/standings.js:137` — The public ttl=0 forces an upstream fetch and a shared-row write for any anonymous caller.
- `routes/standings.js:93` — league and season are interpolated into the upstream URL raw, without validation or encoding.
- `routes/standings.js:95` — Only the HTTP status is checked. The payload's errors, results or response fields are not inspected before caching.
- `routes/standings.js:121` — The shared row is upserted with the raw query strings and no onConflict. Row identity depends on the database schema and its casting, unlike the raw memory key at line 101.
- `routes/standings.js:111` — Any instance with a cold memory cache reads the shared row by league_id and season and serves it when updated_at is less than 6 h old.
- `routes/standings.js:208` — The admin purge uses .neq('league_id', -1), which hints that league_id is numeric. The DDL itself is not in the repository.
- `server.js:154` — app.use('/standings', standingsRouter) has no auth middleware, while /admin/standings (line 155) is behind requireBasicAuth.
- `routes/fixtures-rounds.js:84` — The sibling route checks league ^\d{1,6}$ and season ^\d{4}$ and passes Number() values to every key. /standings has no equivalent control.

### Exact blockers

- The standings_cache DDL (column types and primary or unique key) is not in the repository; it is only listed in analysis/onde-futebol — Server Codebase Analysis.md:96, with no schema. With text columns, '02024' gets its own row and the victim row is untouched. With a surrogate primary key, the upsert inserts a duplicate instead of replacing the row. Only integer columns with a (league_id, season) conflict key give the claimed overwrite.
- Whether API-Football answers a malformed value (season=02024, ' 2024', a zero-padded league) with HTTP 200 and an errors or empty body, rather than a non-2xx status or correctly normalized data, is a provider fact. The same fact decides whether a quota or other error body arrives with HTTP 200 on the correctly spelled key. Both local runs simulated this answer.

### Bounded local resolution

Apply the real standings_cache DDL, exported by the owner, to a local disposable Postgres with PostgREST and no external network. Point a copy of the getCachedStandings logic at it with a stubbed fetch that returns a 200 errors body for season '02024'. Seed row (39, 2024) with a valid payload, run upsert {league_id:'39', season:'02024', ...} through PostgREST, and check whether row (39, 2024) was replaced, a separate row was created, or the request was rejected. The code-path part is already observed in agents/v3-13-routes-standings-js-getcachedstandings-u/artifacts/out/check-1.txt.

### Owner-observed deployment check

Owner-observed only. In the Supabase dashboard, read the standings_cache column types and its primary or unique constraints, without changing them. In a staging deployment with a test API-Football key and a staging database, request GET /standings?league=39&season=02024&ttl=0 once, record the provider's HTTP status and body and the resulting standings_cache rows, then purge the staging row. Do not send ttl=0 or malformed values against production.

## N14. Public /standings keeps every caller-chosen league/season string in a process cache that is never evicted

`routes/standings.js:memoryCache-unbounded-unvalidated-keys` · affected boundary: per-request paid upstream calls and unbounded caches

Anonymous GET /standings (server.js:154, no auth or limiter on the mount) takes req.query.league and req.query.season with only a presence check (routes/standings.js:131-134). It passes them unchanged to getCachedStandings, which builds the key `${league}_${season}` (line 101). When the API-Football fetch returns a 2xx, the route stores memoryCache[key] = { payload, ts } (line 120) in a module-level plain object (line 16). That object has no size limit, no eviction and no sweep. The 6-hour TTL (line 105) is checked only when a key is read again, so an expired entry stays in memory until the same key is requested, and only then is it overwritten. The only removal paths are the admin-gated DELETE /admin/standings/purge and /purge/all (lines 197-210). Each entry holds the caller-sized key (bounded only by the HTTP request-line and header limits in front of Node, about 16 KB by default in Node) plus the upstream JSON body.

Local reproduction in the parent sandbox, with an in-process dispatch and a stubbed upstream (agents/v3-14-routes-standings-js-memorycache-unbounde/artifacts/out/check-1.txt):
- Upstream 429: 2000 distinct 4 KB league values retained 0.16 MiB. Nothing is cached because the non-2xx throws at line 95 before line 120.
- Upstream 200: 2000 distinct 4 KB values retained 8.23 MiB after GC (about 4.3 KB per request). Repeating one key made 0 upstream calls.
- After moving the clock 7 hours past the TTL, 2000 more keys raised retained heap to 16.33 MiB, so the expired entries were not released. An expired key, when requested again, was fetched again.
- 2000 short keys (league=39, varying season) retained 0.62 MiB.

This matches the hunter's s05 check-5 result. The sibling cache in routes/fixtures-rounds.js validates league/season as numbers (line 84) and clears itself at MEMORY_CACHE_MAX = 2000 (lines 27, 71-76). This route has neither control.

Whether this matters in practice depends on facts outside the repository. Every new cached entry costs one paid API-Football call, and an entry is retained only when API-Football answers 2xx. So growth toward the deployment's memory limit is bounded by the API-Football plan's per-minute and per-day quota, and by whether it returns 2xx for invalid, long or extra-parameter league values. Note that league is put into the upstream URL unencoded at line 93, so a value such as `39&x=<random>` can make the key unique while the upstream request stays otherwise valid. The deployment memory limit (reported as 1536 MiB shared with the Python sidecar) is not in the repository. If the process were pushed to OOM, the restart would drop every in-process cache and the image-generator sidecar in the same container.

**Claimed root cause.** routes/standings.js:120 writes memoryCache[`${league}_${season}`] for any 2xx upstream answer, and the key comes from raw query strings. No format check exists (lines 131-138 only test presence). memoryCache (line 16) is a plain object with no maximum size, no eviction and no periodic sweep. The 6-hour TTL (line 105) only decides whether an entry is reused, never whether it is removed.

### Source trace

1. **entrypoint** `server.js:154` `app.use('/standings', standingsRouter)` — Public mount for anonymous callers, with no auth or rate-limit middleware (compare line 155, where the admin router is mounted with requireBasicAuth).
2. **propagation** `routes/standings.js:138` `publicRouter.get('/')` — Raw req.query league and season, checked only for presence at line 132, are passed to getCachedStandings.
3. **propagation** `routes/standings.js:101` `getCachedStandings` — The cache key is built by string interpolation of the unvalidated league and season values.
4. **sink** `routes/standings.js:120` `getCachedStandings` — memoryCache[key] = { payload, ts } runs for every 2xx upstream answer. There is no size bound and nothing ever removes the entry.

### Verified evidence

- `routes/standings.js:16` — const memoryCache = {} is a module-level object with no size cap.
- `routes/standings.js:105` — The TTL is checked only on read. An expired entry is skipped but not deleted.
- `routes/standings.js:95` — A non-2xx upstream status throws before line 120, so only 2xx answers are retained (shown locally: 429 left 0.16 MiB after 2000 requests).
- `routes/standings.js:93` — league and season go into the API-Football URL unencoded, so extra query parameters can make a key unique while the upstream request stays otherwise valid. Whether upstream answers 2xx to such a request is not visible in the repository.
- `routes/standings.js:207` — The only removal path for the whole cache is the admin purge (/admin/standings/purge/all, mounted behind requireBasicAuth at server.js:155).
- `routes/fixtures-rounds.js:72` — The sibling rounds cache clears itself at MEMORY_CACHE_MAX (2000, line 27) and rejects non-numeric league/season values (line 84). Neither control exists in standings.js.

### Exact blockers

- Outside the repository: whether API-Football's /standings returns an HTTP 2xx (which is cached) or a non-2xx (which is not cached) for arbitrary, non-numeric, very long or extra-parameter league/season values, and for numeric but nonexistent ids. Unknown for the same reason: how many calls per minute and per day the deployed API-Football plan allows before it stops answering 2xx. Together these set the only real limit on how many unique entries an anonymous caller can add.
- Outside the repository: the deployed container memory limit (reported as 1536 MiB, shared with the Python sidecar), the request-line and header size limit of the Coolify reverse proxy in front of Node (which caps the size of each key), and the RSS growth actually seen in onde-server-api. These decide whether retained growth can reach OOM and restart the process, or remains ordinary memory use.

### Bounded local resolution

Done in the parent sandbox with a stubbed upstream: agents/v3-14-routes-standings-js-memorycache-unbounde/artifacts/out/check-1.txt (harness scratch/v14.mjs). Upstream 429: 2000 distinct 4 KB keys retained 0.16 MiB. Upstream 200: +8.23 MiB (about 4.3 KB per request) and no upstream call when a key is repeated. After the clock was moved 7 hours past the TTL, 2000 more keys gave +16.33 MiB in total, so expired entries were not released. Short numeric-style keys: 0.62 MiB per 2000. No further local step can settle the upstream status behavior or the deployment limits.

### Owner-observed deployment check

Non-destructive, owner-run, in a non-production context with the owner's own key. Call API-Football /standings once each with league=<non-numeric string>, league=<4 KB string>, league=39&x=1 (URL-encoded as the server would send it) and league=999999, all with season=2025. Record the HTTP status (2xx versus non-2xx) and the plan's documented per-minute and per-day limits, plus the status returned when a limit is exceeded. Read the Coolify proxy's maximum request-line/header size and the container memory limit from Coolify settings. Watch RSS of onde-server-api in Coolify metrics over normal traffic to establish the baseline. Do not run load tests against production.

## N15. Anonymous /api/tennis/tournament/:id spends the operator's RapidAPI tennis quota once per request, with no auth, cache or rate limit

`routes/tennis.js:tournament-proxy:anonymous-uncached-rapidapi-spend` · affected boundary: anonymous internet request versus operator-paid RapidAPI tennis quota (TENNIS_API_KEY), with no cache, rate limit or auth

This route is unchanged since run 1 (N14 has not been addressed). At aeab46f, server.js:176 mounts the tennis router with no auth or rate-limit middleware. The only global middleware are cors and express.json. cors (server.js:64) accepts any request that has no Origin header, and express.json only parses the body. On every request, routes/tennis.js reads the server-held TENNIS_API_KEY (or the VITE_TENNIS_API_KEY fallback). It then builds https://<TENNIS_API_HOST>/api/tennis/tournament/${id} from the caller's unvalidated id and fetches it with x-rapidapi-key. Nothing checks the caller first. There is no cache lookup, no deduplication and no per-client limit. The shared rateLimit in middleware/auth.js:223 is still defined, but nothing mounts it. I reproduced this independently in the sandbox through the real server.js router, with a dummy key and a recording fetch stub (agents/v3-16-routes-tennis-js-tournament-proxy-anonym/artifacts/out/check-1.txt). 40 identical anonymous requests from one IP, sent with no headers, returned 40x 200 and made 40 upstream fetches to tennisapi1.p.rapidapi.com. 5 distinct ids made 5 more. All 45 calls carried the server key, and none returned 429. This matches the hunter's check-3 (50+10). The real-world effect is not visible in source, and there are two possibilities. Under a hard-capped plan, an attacker can use up the quota and break the admin tournament import (sources/onde-futebol-admin/src/App.jsx:6276) until the quota resets. Under an overage plan, the attacker runs up the operator's RapidAPI bill. Either outcome needs two things in the current Coolify deployment: the key is set there, and no edge rate limit sits in front of /api/tennis. The tennis key also shipped in the admin bundle before 23a2f83. That is a separate issue from this route.

**Claimed root cause.** routes/tennis.js:16-42 fetches https://<host>/api/tennis/tournament/${id} with x-rapidapi-key set to TENNIS_API_KEY (or VITE_TENNIS_API_KEY) on every request. Nothing comes before that call: no auth check, no id validation, no cache and no per-client limit. server.js:176 mounts the router bare. middleware/auth.js:223 rateLimit is defined but mounted nowhere.

### Source trace

1. **entrypoint** `server.js:176` `app.use('/api/tennis', tennisRouter)` — The tennis router is mounted with no auth or rate-limit middleware. The only global middleware before it are cors (it accepts requests with no Origin) and express.json (it only parses bodies).
2. **propagation** `routes/tennis.js:17` `router.get('/tournament/:id')` — id comes from the decoded path parameter, and nothing checks its format, type or length.
3. **propagation** `routes/tennis.js:19` `router.get('/tournament/:id')` — The server-held TENNIS_API_KEY (or the VITE_TENNIS_API_KEY fallback) is read on every request, and nothing checks the caller. Without a key, the route returns 500 at line 25 and makes no upstream call.
4. **propagation** `routes/tennis.js:33` `router.get('/tournament/:id')` — The upstream URL is built from the configured host and the caller's id. There is no cache lookup or deduplication before it.
5. **sink** `routes/tennis.js:36` `router.get('/tournament/:id')` — fetch to the RapidAPI tennis host with x-rapidapi-key set to the server key (line 39). This is one paid upstream call per anonymous request.

### Verified evidence

- `routes/tennis.js:39` — x-rapidapi-key: tennisApiKey is attached to every call the route proxies, whoever the caller is.
- `middleware/auth.js:223` — rateLimit (100/min per user or IP) is defined, but server.js and routes/ never mount it. The only route-level limiters are in own-auth.js and the /trophies ipRateLimit.
- `server.js:64` — The cors origin callback allows any request without an Origin header, so scripted clients reach the route with no restriction.
- `sources/onde-futebol-admin/src/App.jsx:6276` — The only in-repo caller is the admin's tournament-import form. It sends a plain GET to /api/tennis/tournament/${id} with no credentials, so quota exhaustion would break this admin feature.
- `.env.example:46` — TENNIS_API_KEY is part of the documented server configuration. The legacy render.yaml:56 provisions it too. Whether the Coolify deployment sets it is not visible.

### Exact blockers

- The RapidAPI tennis plan's request quota, and whether calls over it are hard-blocked or billed as overage, are not in the repository. This decides whether the impact is denial of the admin tournament import or operator spend.
- Whether TENNIS_API_KEY or VITE_TENNIS_API_KEY is set for onde-server in the current Coolify deployment is not visible. Without a key, the route returns 500 and makes no upstream call.
- Whether an edge layer (Cloudflare, or Traefik middleware in Coolify) applies a per-IP rate limit, bot rule or cache to /api/tennis/* is not visible in source.

### Bounded local resolution

Already observed in agents/v3-16-routes-tennis-js-tournament-proxy-anonym/artifacts/out/check-1.txt. Setup: parent sandbox, real server.js router, TENNIS_API_KEY=dummy-tennis-key-v316, recording fetch stub, no network. 40 identical anonymous GET /api/tennis/tournament/2363 requests from IP 198.51.100.9 with no headers returned 40x 200 and made 40 fetches to https://tennisapi1.p.rapidapi.com/api/tennis/tournament/2363. 5 distinct ids made 5 more. All 45 calls carried the dummy server key, and none returned 429. This matches agents/s05-paid-proxies-limiter/artifacts/out/check-3.txt. Regression test after the fix, with the same harness: (1) an anonymous request returns 401/403 and makes zero upstream fetches; (2) a non-numeric id returns 400 and makes zero fetches; (3) repeated identical ids make at most one upstream fetch within the cache TTL; (4) requests over the per-client limit return 429 and make no fetch.

### Owner-observed deployment check

All checks are read-only and done by the owner. Nobody probes the live service. (1) In Coolify, check whether TENNIS_API_KEY or VITE_TENNIS_API_KEY is set on the onde-server API application. (2) In the RapidAPI developer dashboard for the tennis subscription, record the plan quota, whether overage is billed or hard-blocked, current usage, and any unexplained volume to /api/tennis/tournament/*. (3) In the Cloudflare and Coolify/Traefik configuration, check for any rate-limit, WAF or cache rule covering /api/tennis/*. If the key is set and no edge limit exists, the impact is operator spend on an overage plan, or loss of admin tournament imports until reset on a hard-capped plan.

## N16. Credentialed CORS trusts every *.lovable.app / *.lovableproject.com origin, so a browser-cached admin Basic credential could be used cross-origin

`server.js:cors:lovable-wildcard-credentialed-with-cached-basic` · affected boundary: server.js corsOptions origin callback

The global CORS origin callback (server.js:61-91) allows any origin matching ^https://([\w-]+\.)*lovable\.app$ or ^https://([\w-]+\.)*lovableproject\.com$. It also sets credentials: true, so those origins get a reflected Access-Control-Allow-Origin and Access-Control-Allow-Credentials: true. These are shared hosting domains, and if anyone can publish there, any publisher's page is a trusted credentialed origin. The anchored patterns resist suffix tricks: lovable.app.evil.test was blocked. In-scope source sets no cookies and uses no cookie auth, so Bearer tokens kept in admin JavaScript are not ambient. The only ambient credential is HTTP Basic cached by the browser. requireBasicAuth sends 'WWW-Authenticate: Bearer, Basic realm="Restricted"' on every 401, and while HTTP_USER and HTTP_PASS are both set it accepts a valid Basic header. If an admin entered that credential in the browser's native prompt (for example by opening an admin API URL directly), the browser may attach it to fetch(..., {credentials:'include'}) from an allowed lovable origin. That page could then read GET /notifications/v2/users (user emails, device counts, platforms) and GET /notifications/v2/users/:id (FCM tokens, preferences, activity). After a preflight that the cors middleware would accept, it could also send POSTs such as campaign creation or sends. Without cached Basic in a browser, or with HTTP_USER/HTTP_PASS unset, no ambient credential exists and the wildcard is hardening only.

**Claimed root cause.** server.js:80-81 grants credentialed CORS (server.js:90) to third-party wildcard hosting domains. middleware/auth.js:124 advertises Basic on every admin 401, and auth.js:120/139 accept Basic when HTTP_USER/HTTP_PASS are set. Browsers cache Basic credentials entered in their prompt and may attach them to credentialed cross-origin requests.

### Source trace

1. **entrypoint** `server.js:80` `cors origin callback allowedPatterns` — A cross-origin request from any https://<label>.lovable.app origin (line 81 does the same for lovableproject.com) matches, and the callback allows it.
2. **propagation** `server.js:90` `cors options` — credentials: true, so the reflected origin also gets Access-Control-Allow-Credentials: true, which lets the page read credentialed responses.
3. **propagation** `routes/notifications-v2.js:58` `router.use(requireBasicAuth)` — All /notifications/v2 routes (mounted at server.js:166) are gated only by requireBasicAuth.
4. **propagation** `middleware/auth.js:120` `requireBasicAuth` — A Basic header that the browser attached automatically passes when hasValidBasicAuth holds, which requires HTTP_USER and HTTP_PASS to be set (auth.js:139).
5. **propagation** `middleware/auth.js:124` `requireBasicAuth 401` — Every 401 carries 'WWW-Authenticate: Bearer, Basic realm="Restricted"', which can make a browser on a direct visit prompt for Basic credentials and cache them for the API origin.
6. **sink** `routes/notifications-v2.js:324` `GET /notifications/v2/users` — Returns user emails, device counts, platforms and followed teams. With credentialed CORS the response is readable by the allowed cross-origin page. GET /users/:id (line 356) also returns raw FCM tokens.

### Verified evidence

- `server.js:81` — The lovableproject.com wildcard sits beside lovable.app (line 80), and credentials: true is at line 90. The prior local check agents/s09-admin-tier-cors/artifacts/out/check-1.txt ran the verbatim callback. It ALLOWED https://attacker-demo.lovable.app and https://x.y.lovableproject.com, and BLOCKED https://lovable.app.evil.test, https://evil.example and null.
- `middleware/auth.js:139` — hasValidBasicAuth returns false unless both HTTP_USER and HTTP_PASS are set, so the cached-Basic route exists only in that configuration. check-1.txt shows Basic reads /notifications/v2/users with dummy env set and gets 401 with it unset, and that the 401 carries the Basic challenge.
- `routes/notifications-v2.js:384` — GET /users/:id maps user_fcm_tokens rows to devices[].token = t.fcm_token, so raw push tokens are disclosed to whoever passes requireBasicAuth.

### Exact blockers

- Deployment configuration: whether HTTP_USER and HTTP_PASS are both set on any running instance (Coolify or the older Render port). The owner reports they were removed; this audit has not observed it.
- Deployed usage: whether any admin has ever entered the Basic credential in a browser's native auth prompt for the API origin, so that it is cached as an HTTP auth entry. Credentials sent only as an Authorization header from admin JavaScript are not cached and are not ambient.
- Third-party platform and browser behavior: whether an arbitrary third party can publish a page under *.lovable.app or *.lovableproject.com, and whether current browsers attach cached HTTP Basic auth entries to fetch(..., {credentials:'include'}) cross-origin. No browser is available in the sandbox, and the cors stand-in is a no-op, so the real response headers cannot be observed locally.

### Bounded local resolution

On an isolated machine with a real browser and the real cors package: run a dummy copy of server.js with dummy HTTP_USER/HTTP_PASS and a stubbed Supabase that returns a dummy user row. Open http://api.test/notifications/v2/users directly and enter the dummy credentials in the browser prompt. Map attacker-demo.lovable.app to a second local server over TLS with a local CA (hosts file). From that page run fetch('https://api.test/notifications/v2/users',{credentials:'include'}).then(r=>r.text()) and record whether a Basic Authorization header was sent and whether the body is readable. Repeat with no prompt-entered credential (expect 401), and with the lovable patterns removed or HTTP_USER/HTTP_PASS unset (expect CORS failure or 401). Fix: drop the lovable wildcards from the credentialed allow-list (or list exact first-party preview origins via CORS_EXTRA_ORIGINS), remove the Basic branch and stop sending the Basic challenge in requireBasicAuth.

### Owner-observed deployment check

The owner confirms, without sending live traffic, that HTTP_USER and HTTP_PASS are unset on every instance, including Render. If either is set, the owner also confirms whether any admin has authenticated through the browser's Basic prompt, rotates the credential, and confirms whether any lovable-hosted preview actually needs credentialed access to this API.

## N17. Wiki-to-main table copy drops privileges and relies on Wiki's per-table RLS, which may leave migrated public tables writable with the main anon key (unchanged at aeab46f)

`sql/wiki-migration/03_copy_tables.sh:pg_restore:no-privileges-migrated-tables-inherit-main-anon-default-grants` · affected boundary: Main project's PostgREST anon/authenticated roles (the anon key ships in the apps; own-auth issues role=authenticated tokens) versus migrated public tables that the service-role server serves as trusted data. The boundary depends on the privilege and RLS state that the migration's pg_dump/pg_restore defaults leave behind.

03_copy_tables.sh --apply copies every table that 02_compare.sql marked MIGRATE and that is absent from main into main's public schema. For each batch it runs pg_dump -Fc --no-owner --no-privileges --section=<s> (line 66), then pg_restore --no-owner --no-privileges --single-transaction --exit-on-error into MAIN_DB_URL (line 67). Wiki's GRANT/REVOKE ACL entries are never restored. Each table is created by the connecting role and gets main's pg_default_acl for that role in schema public. The loop at line 55 runs pre-data for every batch first, then data, then post-data, and each batch commits on its own. ENABLE ROW LEVEL SECURITY and CREATE POLICY are post-data objects, so they reach main last and only for tables that had them in Wiki. No file in sql/wiki-migration issues REVOKE, GRANT, ALTER DEFAULT PRIVILEGES or ENABLE ROW LEVEL SECURITY; the only grep hit is a comment in 00_setup_link.sql:47. 04_verify.sql:47-55 decides PASS/FAIL on error, existence, partition-parent status, content identity and missing rows only. It never checks relrowsecurity, policies or ACLs. 05_cleanup.sql states that it does not touch any migrated table. The README (line 72) says the copy brings over 'schema, indexes, RLS, sequences, data' and does not mention that privileges are reset. Nothing else under sql/ later enables RLS or revokes privileges on match_details, broadcasts, transfers, team_statistics, teams_leagues_season, seasons, match_youtube_videos or the fixtures_league_* tables. The repo does do this for service-role-only tables elsewhere (sql/own-auth/01_own_auth.sql:35-36). Under Supabase's usual default privileges, any migrated table that had RLS off in Wiki becomes writable through main's PostgREST. That reaches anyone holding the public anon key or an own-auth role=authenticated token (services/own-auth.js:329-331). The service-role server serves those rows as trusted public data, for example anonymous GET /match-details (server.js:122-131, match_details.details and broadcasts.channels spread into the response), /transfers (routes/transfers.js:27) and getCachedVideos (services/youtube.js:520). This conflicts with the stated policy that writes are by service_role only (sql/fixtures-single-table/README.md:20). The end state depends on deployment facts that are not in the repository.

**Claimed root cause.** The migration resets each copied table's privileges to main's default ACL (pg_dump/pg_restore --no-privileges at 03_copy_tables.sh:66-67). For RLS and policies it depends entirely on each Wiki table's own state, which arrives only in the final post-data pass. It never sets an explicit access state (ENABLE ROW LEVEL SECURITY plus REVOKE of writes from anon/authenticated) on the migrated public tables, and its verify and cleanup steps never check or repair RLS or grants. Wiki tables were only ever reached with the Wiki service key, so tables with RLS off there are plausible, and in main they would become anon-writable.

### Source trace

1. **entrypoint** `sql/wiki-migration/03_copy_tables.sh:55` `three-pass loop (--apply)` — Runs pre-data for all MIGRATE batches, then data, then post-data, each batch committing separately. RLS enablement and policies come last and only where Wiki had them.
2. **propagation** `sql/wiki-migration/03_copy_tables.sh:66` `pg_dump per section/batch` — --no-owner --no-privileges leaves Wiki's GRANT/REVOKE entries out of the archive.
3. **propagation** `sql/wiki-migration/03_copy_tables.sh:67` `pg_restore into MAIN_DB_URL` — --no-owner --no-privileges --single-transaction: tables are created by the restoring role in main public and take main's pg_default_acl, which on Supabase usually grants ALL to anon and authenticated. Nothing revokes it.
4. **propagation** `sql/wiki-migration/04_verify.sql:47` `verify_report result update (lines 47-55)` — PASS/FAIL depends only on error, existence, partition parent, content identity and missing rows. relrowsecurity, policies and ACLs are never checked, so an anon-writable end state passes verification.
5. **sink** `server.js:122` `GET /match-details (anonymous)` — The service-role client reads match_details.details (line 122) and broadcasts.channels (line 123) and returns them as stored to anonymous callers. If those tables are anon-writable, rows tampered with through PostgREST become public site and app content.

### Verified evidence

- `sql/wiki-migration/03_copy_tables.sh:67` — pg_restore --no-owner --no-privileges --single-transaction --exit-on-error -d "$MAIN_DB_URL". The matching pg_dump on line 66 also uses --no-privileges. No REVOKE, GRANT or ENABLE ROW LEVEL SECURITY appears anywhere in sql/wiki-migration.
- `sql/wiki-migration/README.md:72` — Says the copy brings over 'schema, indexes, RLS, sequences, data'. Privileges are not preserved, and RLS comes over only where Wiki had it.
- `sql/wiki-migration/05_cleanup.sql:2` — Cleanup 'Does not touch any migrated table'. It drops only wiki_fdw, wiki_srv and wiki_mig.
- `sql/fixtures-single-table/README.md:20` — Stated intended policy for data tables: RLS on, anon/authenticated may read, writes are service_role only.
- `sql/own-auth/01_own_auth.sql:35` — Calibration: elsewhere the repo explicitly pairs ENABLE ROW LEVEL SECURITY with 'revoke all ... from anon, authenticated' (line 36). The migration does neither.
- `db.js:2` — States that the Onde Wiki project was retired and its tables now live in main, which indicates the migration path was applied.
- `services/own-auth.js:331` — Every signed-in app user receives an access token with role 'authenticated', signed with the project JWT secret, which PostgREST accepts. This is in addition to the anon key shipped in the apps.
- `routes/transfers.js:27` — Anonymous /transfers reads transfers through the service-role client and serves the rows as stored.
- `services/youtube.js:520` — getCachedVideos reads match_youtube_videos through the service-role client and serves the cached videos as stored.

### Exact blockers

- Main project's pg_default_acl for the restoring role in schema public is a deployment fact not visible in the repository. Supabase's usual default grants ALL on tables to anon, authenticated and service_role.
- The relrowsecurity flag and policies of each Wiki table at dump time are not visible in source. If every copied table had RLS enabled with no permissive anon/authenticated write policy, the end state is safe.
- Which of match_details, broadcasts, transfers, team_statistics, teams_leagues_season, seasons, match_youtube_videos and the fixtures_league_* tables were actually MIGRATE (vs MERGE/SKIP) is decided at run time by wiki_mig.compare_report and to_regclass, and is not visible in source.
- Any later RLS or grant fixes applied through the Supabase dashboard or migrations outside this repository cannot be seen here.
- The approved sandbox (tools/sandbox.sh) runs only Node harnesses, so no approved isolated Postgres instance exists. A local pg_dump/pg_restore run would in any case confirm only generic default-ACL behaviour, not the decisive deployment state.

### Bounded local resolution

In a disposable, network-isolated Postgres 16 cluster, create roles anon and authenticated. In the target database run 'alter default privileges for role <restoring role> in schema public grant all on tables to anon, authenticated'. In the source database create t_off (RLS disabled) and t_on (RLS enabled with a select-only policy for anon). Run the exact commands from 03_copy_tables.sh:66-67 for each section in order (pre-data, data, post-data). After each pass, record has_table_privilege('anon', t, 'INSERT') and pg_class.relrowsecurity. Expected: t_off ends with RLS off and anon INSERT true, and t_on gets RLS only after post-data.

### Owner-observed deployment check

Owner, read-only, on the main project: select c.relname, c.relrowsecurity, has_table_privilege('anon', c.oid, 'INSERT') ins, has_table_privilege('anon', c.oid, 'UPDATE') upd, has_table_privilege('anon', c.oid, 'DELETE') del, has_table_privilege('authenticated', c.oid, 'INSERT') auth_ins from pg_class c join pg_namespace n on n.oid = c.relnamespace where n.nspname = 'public' and c.relkind in ('r','p') and (c.relname in ('match_details','broadcasts','transfers','team_statistics','teams_leagues_season','seasons','match_youtube_videos') or c.relname like 'fixtures\_league\_%') order by 2, 1. Then run select * from pg_policies where schemaname='public' and tablename in that set, and select pg_get_userbyid(defaclrole), defaclacl from pg_default_acl where defaclnamespace='public'::regnamespace. If wiki_mig.compare_report still exists, list its MIGRATE rows. Also check the Supabase Security Advisor lint 'RLS disabled in public'. Confirmed by any migrated table with relrowsecurity = false and an anon/authenticated write privilege, or with a permissive anon/authenticated write policy. No write test is needed.

