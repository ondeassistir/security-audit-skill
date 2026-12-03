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
  "fingerprint": "routes/own-auth.js:clientKey:unconditional-cf-connecting-ip-trust",
  "title": "/auth limiter is keyed on a caller-supplied cf-connecting-ip header, so it can be bypassed or used to lock out a chosen client's sign-in and refresh",
  "description": "All /auth routes (google, facebook, refresh, logout, user GET/PUT, code, discord, discord/callback) share one abuse control: a limit of 20 requests a minute per key, held in process memory. clientKey (routes/own-auth.js:45-54) takes that key from the cf-connecting-ip request header whenever the header is present. It does not check that the request came from Cloudflare, and it does not check the value's format or length. server.js sets no trust proxy and has no middleware that sanitises headers before app.use('/auth', ...) at line 143. If the deployed ingress passes a caller-supplied CF-Connecting-IP through to Express, two things follow. (1) An anonymous caller who sends a new value on each request is never limited. Each /auth/facebook request then makes a Graph debug_token call that carries the app id and app secret, and other routes make Discord exchanges and service-role RPCs, all with no cap. (2) A caller who sends another client's address as the value fills that client's bucket, so the victim's /auth/refresh and sign-in requests get 429 for the rest of each window while the attacker keeps going. To aim this, the attacker needs the victim's key (their public IP, or the address the proxy appends). This was reproduced locally against the real server.js. The repository does not establish whether production lets a client-supplied CF-Connecting-IP reach Express. The deployment docs suggest api.ondeassistir.tv resolves straight to the Vultr/Coolify origin, not to a Cloudflare edge. The limiter is not what stops credential guessing: refresh tokens and one-time codes are 32 random bytes, and code redemption also needs the PKCE verifier. Its security role is limiting cost and amplification, plus the per-client lockout.",
  "claimed_root_cause": "routes/own-auth.js clientKey (lines 45-47) returns req.get('cf-connecting-ip') without condition whenever the header is present. That value is the only input to the key that rateLimited (line 27) uses for every /auth handler (lines 67 and 90). No source-visible layer ensures that only Cloudflare can set the header: there is no trust proxy setting, no check of the remote address against Cloudflare's ranges, no header stripping in server.js, and no ingress configuration in the repository.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "server.js",
      "line": 143,
      "scope": "app.use('/auth', createOwnAuthRouter())",
      "description": "The /auth router is mounted for anonymous callers. Before it, server.js has only cors (line 59) and express.json (line 90). It sets no trust proxy and does no header sanitising."
    },
    {
      "kind": "propagation",
      "file": "routes/own-auth.js",
      "line": 67,
      "scope": "createOwnAuthRouter handle()",
      "description": "Every JSON /auth route calls rateLimited(clientKey(req)) before doing any work. The redirect handler at line 90 does the same for /auth/discord and /auth/discord/callback."
    },
    {
      "kind": "propagation",
      "file": "routes/own-auth.js",
      "line": 46,
      "scope": "clientKey",
      "description": "req.get('cf-connecting-ip') is read and returned trimmed at line 47 whenever it is present. The X-Forwarded-For fallback and the req.ip fallback are then never reached."
    },
    {
      "kind": "sink",
      "file": "routes/own-auth.js",
      "line": 27,
      "scope": "rateLimited",
      "description": "The hits map is keyed on the caller-chosen value. An unseen key starts a fresh count at line 31, so a rotated value is never limited. A forged value equal to another client's key raises that client's count past LIMIT at line 38, and the handler then returns 429 too_many_requests."
    }
  ],
  "evidence": [
    {
      "file": "routes/own-auth.js",
      "line": 42,
      "description": "The comment says onde-server does not set trust proxy and relies on Cloudflare's header first. That assumption holds only if every request passes through Cloudflare and the origin cannot be reached any other way."
    },
    {
      "file": "routes/own-auth.js",
      "line": 47,
      "description": "if (cf) return cf.trim(); accepts any caller-supplied value, with no check of its source, format or length."
    },
    {
      "file": "test/own-auth.test.js",
      "line": 262,
      "description": "The unit test asserts that cf-connecting-ip overrides X-Forwarded-For. The limiter test at lines 252-254 shows that a different cf-connecting-ip value gets a fresh bucket."
    },
    {
      "file": "docs/coolify-deploy.md",
      "line": 148,
      "description": "Deployment instructions say to point the DNS A record at the Vultr IP so Coolify's proxy can get the Let's Encrypt certificate. Cloudflare is not mentioned as an edge proxy."
    },
    {
      "file": "docs/coolify-deploy.md",
      "line": 205,
      "description": "Containers cannot reach https://api.ondeassistir.tv because it is the server's own public IP. This suggests the hostname resolves to the origin, not to Cloudflare."
    },
    {
      "file": "docs/coolify-deploy.md",
      "line": 49,
      "description": "An optional Ports Mappings 3000:3000 setting bypasses the proxy and publishes Express on the host directly. Both cf-connecting-ip and X-Forwarded-For would then be fully controlled by the caller."
    },
    {
      "file": "services/own-auth.js",
      "line": 105,
      "description": "Each /auth/facebook request that gets past the limiter makes a Graph debug_token call whose URL carries appId|appSecret, followed by a /me call when the token is valid."
    }
  ],
  "blockers": [
    "The repository does not show whether production api.ondeassistir.tv is proxied by Cloudflare, or whether the Vultr origin (Coolify's proxy on 443, or a published host port 3000) accepts direct connections from the internet.",
    "The repository holds no Coolify proxy (Traefik/Caddy) configuration. So it is not known whether the deployed ingress passes, overwrites or strips a client-supplied CF-Connecting-IP header before it reaches Express. That decides whether the limiter key is caller-controlled in production."
  ],
  "validation_plan": {
    "local": "Done in the parent sandbox against the real server.js with stubbed dependencies and req.ip fixed at the proxy address 10.0.1.5 (agents/v3-17-routes-own-auth-js-clientkey-uncondition/artifacts/out/check-1.txt). Results:\n- Control: 25 headerless POST /auth/refresh requests gave 20 x 400 and 5 x 429.\n- 50 POST /auth/refresh requests, each with a different cf-connecting-ip, all returned 400 (none 429).\n- 40 POST /auth/facebook requests with rotating cf-connecting-ip produced 40 recorded Graph debug_token calls that carry the dummy app secret.\n- A victim keyed by X-Forwarded-For 203.0.113.50 got 400 missing_token before the attack and 429 too_many_requests after 21 attacker requests forging cf-connecting-ip: 203.0.113.50.\nThis matches the hunter's agents/h14-auth-limiter/artifacts/out/check-1.txt. Regression test for a fix: when the request's remote address is outside the configured Cloudflare ranges, a forged cf-connecting-ip must be ignored, so 21 requests from one socket address get 429 whatever the header says.",
    "deployment": "Owner-observed, non-destructive checks:\n1. Run dig +short api.ondeassistir.tv and confirm whether it returns Cloudflare anycast addresses or the Vultr origin IP.\n2. In Coolify, confirm whether onde-server has a Ports Mappings entry (such as 3000:3000). Check whether the host firewall allows inbound 80/443/3000 from anywhere or only from Cloudflare's ranges.\n3. Review the Coolify proxy (Traefik/Caddy) configuration for any rule that sets or strips CF-Connecting-IP.\n4. Temporarily log req.get('cf-connecting-ip') and req.socket.remoteAddress for /auth/refresh. Then send a single POST /auth/refresh {} with the header 'CF-Connecting-IP: 192.0.2.1' from an owner-controlled machine, once to the public hostname and once directly to the origin IP with the Host header set. If 192.0.2.1 appears in the log for either request, the limiter key is caller-controlled in production. Remove the logging afterwards."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-1 and were promoted by trusted parent code; you may read them and the harness sources in the named agents' scratch directories, but you must not write there.

```json
[
  {
    "coverage_id": "routes%2Fown-auth.js%23clientKey::cf-connecting-ip%20and%20X-Forwarded-For%20header%20trust::routes%2Fown-auth.js::WEB-PROTOCOL-AND-AUTH.md%23Host%20and%20forwarded-header%20trust",
    "surface": "/auth/* per-IP rate limiter (sign-in, refresh, code redeem, logout)",
    "boundary": "caller-controlled cf-connecting-ip / X-Forwarded-For headers versus the only abuse control on the own-auth endpoints",
    "attack_class": "Host and forwarded-header trust",
    "checks": [
      {
        "agent_id": "h14-auth-limiter",
        "reviewed_paths": [
          "routes/own-auth.js",
          "server.js",
          "test/own-auth.test.js"
        ],
        "invariant": "The /auth/* limiter's key must come from an address that the trusted ingress sets, not from a header the caller can supply.",
        "method": "source",
        "result": "clientKey (routes/own-auth.js:45-54) returns the cf-connecting-ip request header whenever it is present, with no check that the request came from Cloudflare. It falls back to the last X-Forwarded-For hop and then to req.ip. server.js does not set trust proxy and adds no header-sanitising middleware before app.use('/auth', ...) at line 143. Both the JSON handler (line 67) and the Discord redirect handler (line 90) send every /auth route through rateLimited(clientKey(req)). The unit test at test/own-auth.test.js:260-264 confirms that cf-connecting-ip takes precedence over X-Forwarded-For.",
        "artifact": null
      },
      {
        "agent_id": "h14-auth-limiter",
        "reviewed_paths": [
          "routes/own-auth.js",
          "server.js"
        ],
        "invariant": "A caller must not be able to bypass the 20/min limit, or use up another client's limit, by choosing the cf-connecting-ip value.",
        "method": "local",
        "result": "The real server.js was run in the sandbox with req.ip fixed at the proxy address 10.0.1.5. Sixty POST /auth/refresh {} requests, each with a different cf-connecting-ip, all returned 400 and none returned 429. The control (sixty requests with one fixed key) returned 20 x 400 and 40 x 429. A victim whose X-Forwarded-For hop is 198.51.100.23 got 400 before the attack. After 21 attacker requests that forged cf-connecting-ip: 198.51.100.23, the same victim got 429 too_many_requests on both /auth/refresh and /auth/google.",
        "artifact": "agents/h14-auth-limiter/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "h14-auth-limiter",
        "reviewed_paths": [
          "routes/own-auth.js"
        ],
        "invariant": "The hits map must stay bounded, and pruning it must not cost each request work that grows with the number of attacker-chosen keys.",
        "method": "local",
        "result": "16,000 /auth/logout requests were sent, each with a unique 200-character cf-connecting-ip. The first 10,000 took about 31-42 ms per 2,000 requests. Once the map held more than 10,000 live entries, 382, 428 and 482 ms per 2,000: roughly a tenfold rise that keeps growing with the map. The cause is that every new key now triggers a full scan of the map (routes/own-auth.js:32-34), and that scan removes nothing while the entries are still inside the 60 s window. Heap grew 8.1 MB. No saturation test was run.",
        "artifact": "agents/h14-auth-limiter/artifacts/out/check-2.txt"
      },
      {
        "agent_id": "h14-auth-limiter",
        "reviewed_paths": [
          "docs/coolify-deploy.md",
          "reel-encoder/README.md",
          "Dockerfile"
        ],
        "invariant": "Find out whether the deployed ingress sets or strips cf-connecting-ip before requests reach Express.",
        "method": "source",
        "result": "The repository does not settle this. docs/coolify-deploy.md:147-149 says to point the DNS A record at the Vultr IP and to let Coolify's proxy issue the Let's Encrypt certificate. docs/coolify-deploy.md:204-209 and reel-encoder/README.md:96-98 and 120-123 say that https://api.ondeassistir.tv from inside the server times out because it reaches the server's own public IP. Both point to the domain resolving straight to the Vultr origin (Coolify's proxy) rather than to a Cloudflare edge, which would set cf-connecting-ip. docs/coolify-deploy.md:47-50 also documents an optional 3000:3000 port mapping that skips the proxy altogether. No proxy configuration in the repo strips cf-connecting-ip.",
        "artifact": null
      },
      {
        "agent_id": "h14-auth-limiter",
        "reviewed_paths": [
          "services/own-auth.js",
          "sql/own-auth/02_discord_and_supabase_sessions.sql"
        ],
        "invariant": "Find what the limiter protects: credential guessing versus provider and database work.",
        "method": "source",
        "result": "The limiter does not protect against credential guessing. Refresh tokens and one-time codes are 32 random bytes (services/own-auth.js:50-52, 537). Redeeming a code also needs the PKCE verifier. Imported Supabase refresh tokens are matched only against unrevoked rows (sql/own-auth/02_discord_and_supabase_sessions.sql:196-201). Google tokens are verified by signature. So bypassing the limiter allows unlimited anonymous Facebook Graph debug_token and /me calls made with the app secret (services/own-auth.js:105-115), Discord token exchanges, and RPCs to the service-role database. The limiter's effect on other users is the per-key lockout shown above.",
        "artifact": null
      },
      {
        "agent_id": "h14-auth-limiter",
        "reviewed_paths": [
          "middleware/auth.js",
          "routes/fcm.js"
        ],
        "invariant": "Check whether the same header-trust pattern appears in other limiters inside this unit.",
        "method": "source",
        "result": "No other limiter trusts cf-connecting-ip or X-Forwarded-For. middleware/auth.js:158 rateLimit keys on req.ip and is not mounted anywhere. The heartbeat limiter in routes/fcm.js:19-29 keys on the user or device and clears its map at 50k entries. No variant within this unit's scope.",
        "artifact": null
      },
      {
        "agent_id": "v3-17-routes-own-auth-js-clientkey-uncondition",
        "reviewed_paths": [
          "docs/coolify-deploy.md",
          "routes/own-auth.js",
          "server.js",
          "services/own-auth.js",
          "test/own-auth.test.js"
        ],
        "invariant": "Phase 3 independent verification of routes/own-auth.js:clientKey:unconditional-cf-connecting-ip-trust",
        "method": "source",
        "result": "needs_validation: The repository does not show whether production api.ondeassistir.tv is proxied by Cloudflare, or whether the Vultr origin (Coolify's proxy on 443, or a published host port 3000) accepts direct connections from the internet.; The repository holds no Coolify proxy (Traefik/Caddy) configuration. So it is not known whether the deployed ingress passes, overwrites or strips a client-supplied CF-Connecting-IP header before it reaches Express. That decides whether the limiter key is caller-controlled in production.",
        "artifact": null
      },
      {
        "agent_id": "v3-17-routes-own-auth-js-clientkey-uncondition",
        "reviewed_paths": [
          "docs/coolify-deploy.md",
          "routes/own-auth.js",
          "server.js",
          "services/own-auth.js",
          "test/own-auth.test.js"
        ],
        "invariant": "Phase 3 independent local reproduction for routes/own-auth.js:clientKey:unconditional-cf-connecting-ip-trust",
        "method": "local",
        "result": "needs_validation: The repository does not show whether production api.ondeassistir.tv is proxied by Cloudflare, or whether the Vultr origin (Coolify's proxy on 443, or a published host port 3000) accepts direct connections from the internet.; The repository holds no Coolify proxy (Traefik/Caddy) configuration. So it is not known whether the deployed ingress passes, overwrites or strips a client-supplied CF-Connecting-IP header before it reaches Express. That decides whether the limiter key is caller-controlled in production.",
        "artifact": "agents/v3-17-routes-own-auth-js-clientkey-uncondition/artifacts/out/check-1.txt"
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

### RESOURCE-EXHAUSTION-AND-AVAILABILITY.md

## Validation rules (apply before reporting ANY finding here)

1. Name untrusted input, requester work, service amplification or retained resource, shared blast radius, and recovery. Missing limits without concrete shared impact are hardening.
2. Confirm no source-visible upstream, parser, queue, tenant, or framework bound prevents the path. Unknown deployed controls require `needs_validation`.
3. For superlinear behavior, establish the accepted complexity and bounded local growth. For leaks, show repeatable retention after cleanup should occur. For fatal paths, identify process/supervisor isolation.
4. Prioritize by low requester work, unauthenticated reachability, cross-tenant scope, persistence, and poor recovery; do not validate with availability impact.
5. Return `confirmed` only with safe local proof and meaningful shared effect. Return `needs_validation` with the exact upstream limit, topology, quota, or recovery observation an owner must check.

### WEB-PROTOCOL-AND-AUTH.md

## Validation rules (apply before reporting ANY finding here)

1. Apply a source-visibility gate. Proxy chains, edge cache keys, IdP policy, certificate trust, browser cookie behavior, secrets, and deployed auth modes may be outside the repository. Record a precise `needs_validation` candidate instead of asserting missing infrastructure behavior.
2. For framing and cache findings, name both components and the divergent parse/key. Confirm cross-request, cross-user, or private-response impact with bounded local fixtures.
3. For token, MFA, passkey, account-link, recovery, API-key, and mTLS findings, cite the verification line and missing principal/session/resource/origin/audience/action/assurance binding. Prove the server accepts the invalid transition or credential.
4. For CSRF, name the ambient credential, state-changing route, accepted cross-site request shape, browser cookie policy, and missing effective check. Read-only actions and routes requiring a non-ambient bearer token do not qualify.
5. Verify framework and library defaults. If version or configuration is unknown, use `needs_validation`; do not turn an unverified critical claim into a lower-severity confirmed finding.
6. Return `confirmed` only with a complete source trace and observable unauthorized identity, state, or disclosure. For `needs_validation`, name the missing fact and safe local or owner-observed check that resolves it.

# Your agent identity and execution boundary

- verifier_id: `v5-17-routes-own-auth-js-clientkey-uncondition`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-17-routes-own-auth-js-clientkey-uncondition/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-17-routes-own-auth-js-clientkey-uncondition/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-1/tools/sandbox.sh v5-17-routes-own-auth-js-clientkey-uncondition <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v5-17-routes-own-auth-js-clientkey-uncondition/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If a replacement record cites a local result you produced, name it as agents/v5-17-routes-own-auth-js-clientkey-uncondition/artifacts/out/check-N.txt (the parent promotes it after you return).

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

Final answer: exactly one JSON object with no surrounding prose and no markdown fence — either {"decision":"verified","fingerprint":"routes/own-auth.js:clientKey:unconditional-cf-connecting-ip-trust"} when every required check passes, or {"decision":"replace","reason":"...","record":{...}} with a complete corrected record. In the reason, state whether the change is material (verdict promotion, root cause, trace, execution input or observed result, demonstrated impact, or severity) or only non-material wording/line corrections. A replacement trace must be a single chain: first entry kind entrypoint, last kind sink, every other entry propagation.
