#!/usr/bin/env python3
"""Parent-owned: seed coverage-ledger.json for run-1 (wave 1)."""
import json, urllib.parse, unicodedata, sys

RUN = "/home/user/security-audit-skill/audits/onde-server/run-2"

def enc(s):
    s = unicodedata.normalize("NFC", s)
    return urllib.parse.quote(s.encode("utf-8"), safe="-._~")

def cid(r):
    parts = [r["surface"], r["boundary"], r["subsystem"], r["attack_class"]]
    if "lifecycle" in r:
        parts.append(r["lifecycle"])
    return "::".join(enc(p) for p in parts)

def comp(file, *classes):
    return [f"{file}#Core discipline", *[f"{file}#{c}" for c in classes], f"{file}#Universal moves", f"{file}#Validation rules"]

WEB = "WEB-PROTOCOL-AND-AUTH.md"; RES = "RESOURCE-EXHAUSTION-AND-AVAILABILITY.md"; AI = "AI-AND-LLM.md"
DATA = "DATA-ISOLATION-AND-LIFECYCLE.md"; CLOUD = "CLOUD-AND-DEPLOYMENT.md"; AC = "ATTACK-CLASSES.md"

COMMON_EXCL = [
    {"block": "CLIENT-SIDE.md#Core discipline", "reason": "No browser/SPA code in scope; admin panel source is not in this repository."},
    {"block": "PROTOCOLS-RPC-AND-MESSAGING.md#Core discipline", "reason": "No RPC framework, broker or queue; FCM is reached only through firebase-admin sends."},
    {"block": "SUPPLY-CHAIN-AND-RELEASE.md#Core discipline", "reason": "No CI, release or signing pipeline in the repository; Docker build-context inclusion is assigned under CLOUD-AND-DEPLOYMENT."},
    {"block": "MEMORY-SAFETY-AND-BINARY.md#Core discipline", "reason": "No native or unsafe code in scope; ffmpeg and Pillow are third-party binaries invoked with argument arrays."},
    {"block": "DESKTOP-MOBILE-AND-LOCAL-IPC.md#Core discipline", "reason": "No desktop or mobile app code in scope."},
]

U = []
def unit(label, refs, paths, ordinary, comps, extra_excl=()):
    u = {
        "coverage_id": cid(refs), "canonical_refs": refs,
        "surface": label[0], "boundary": label[1], "subsystem": label[2], "attack_class": label[3],
        "starting_paths": paths, "ordinary_attack_class_block": ordinary,
        "selected_companion_blocks": comps, "excluded_blocks": list(extra_excl) + COMMON_EXCL,
        "prior_status": "none", "attempts": [], "wave": 1, "status": "planned", "agent_id": None,
        "reviewed_paths": [], "local_checks": [], "result_fingerprints": [], "unresolved": [],
    }
    U.append(u)

# U1 social: access control on every /api/social route
unit(("/api/social/* (all routes)", "server.js mount without middleware", "routes/social.js + services/reel*, short-video", "Access control"),
     {"surface": "routes/social.js#router", "boundary": "server.js#app.use('/api/social', socialRouter)", "subsystem": "routes/social.js", "attack_class": f"{AC}#Access control"},
     ["server.js", "routes/social.js", "services/reel.js", "services/reel-compose.js", "services/reel-library.js", "services/short-video.js"],
     f"{AC}#Access control", comp(WEB, "API-key scope and resource binding"))
# U2 social: SSRF / file / object-key handling
unit(("/api/social reel, preview, summary, short-video inputs", "server-side fetch, local path open and R2 object keys", "routes/social.js + services/reel*, short-video + image-generator", "Resource and file handling"),
     {"surface": "routes/social.js#router", "boundary": "services/reel.js#fetch slide_urls; image-generator/soccer_image_generator.py#background_url; services/reel-compose.js#R2 key", "subsystem": "routes/social.js", "attack_class": f"{AC}#Resource and file handling"},
     ["routes/social.js", "services/reel.js", "services/reel-compose.js", "services/short-video.js", "image-generator/app.py", "image-generator/soccer_image_generator.py", "image-generator/matchday_summary.py", "image-generator/cover.py"],
     f"{AC}#Resource and file handling", comp(CLOUD, "Object and signed-URL policy confusion"))
# U3 social: spend + AI
unit(("/api/social caption, reel, image, voice routes", "operator-owned paid API spend and model output", "routes/social.js + services/reel.js", "Feature abuse and data leakage"),
     {"surface": "routes/social.js#router", "boundary": "routes/social.js#Anthropic/ElevenLabs/sidecar invocations", "subsystem": "routes/social.js", "attack_class": f"{AC}#Feature abuse and data leakage"},
     ["routes/social.js", "services/reel.js", "services/image-generator.js", "routes/page-content.js"],
     f"{AC}#Feature abuse and data leakage",
     comp(RES, "Pre-authentication work imbalance", "Unbounded buffering and cardinality") + comp(AI, "Indirect injection through retrieved or ingested content", "Insecure output rendering", "Tool-argument injection into a downstream sink"))
# U4 cloudflare
unit(("/cloudflare/* and /admin/cloudflare/*", "duplicate router mount, one without Basic Auth; imageId into Cloudflare API path", "routes/cloudflare.js", "Access control"),
     {"surface": "routes/cloudflare.js#router", "boundary": "server.js#app.use('/cloudflare', cloudflareRouter)", "subsystem": "routes/cloudflare.js", "attack_class": f"{AC}#Access control"},
     ["server.js", "routes/cloudflare.js"], f"{AC}#Access control", comp(WEB, "API-key scope and resource binding"))
# U5 admin cache routes
unit(("/admin/standings/*, /fixtures-rounds/admin/*, /fixtures/refresh-match|search-matches|add-match", "missing admin middleware and no-op ensureAdmin", "routes/standings.js + routes/fixtures-rounds.js + routes/fixtures.js", "Access control"),
     {"surface": "routes/standings.js#adminRouter; routes/fixtures-rounds.js#/admin; routes/fixtures.js#ensureAdmin routes", "boundary": "routes/fixtures.js#ensureAdmin", "subsystem": "routes/standings.js+routes/fixtures-rounds.js+routes/fixtures.js", "attack_class": f"{AC}#Access control"},
     ["server.js", "routes/standings.js", "routes/fixtures-rounds.js", "routes/fixtures.js"], f"{AC}#Access control", [])
# U6 injection in public proxies
unit(("public query/path parameters of fixtures, transfers, social search, tennis, players, teams", "PostgREST filter strings and upstream API URL paths", "routes/fixtures.js + routes/transfers.js + routes/tennis.js + routes/social.js + routes/players.js + routes/teams.js", "Injection"),
     {"surface": "routes/fixtures.js#GET /; routes/transfers.js#GET /; routes/tennis.js#GET /tournament/:id; routes/social.js#GET /search-matches", "boundary": "supabase-js .or() filter strings; upstream URL interpolation", "subsystem": "routes (public data proxies)", "attack_class": f"{AC}#Injection"},
     ["routes/fixtures.js", "routes/transfers.js", "routes/tennis.js", "routes/social.js", "routes/players.js", "routes/teams.js", "services/players.js"], f"{AC}#Injection", [])
# U7 resource exhaustion on public proxies
unit(("anonymous data proxies and in-memory caches", "per-request paid upstream calls and unbounded caches", "routes (public data proxies)", "Resource exhaustion"),
     {"surface": "routes/fixtures.js#GET /; routes/predictions.js#GET /; routes/videos.js#GET /match-videos/:matchId; routes/standings.js#GET /; routes/fixtures-rounds.js#GET /; routes/trophies.js#GET /", "boundary": "absence of rate limiting and cache bounds", "subsystem": "routes (public data proxies)", "attack_class": f"{RES}#Pre-authentication work imbalance"},
     ["routes/fixtures.js", "routes/predictions.js", "routes/videos.js", "services/youtube.js", "routes/standings.js", "routes/fixtures-rounds.js", "routes/trophies.js", "routes/leagues.js", "routes/players.js"], None,
     comp(RES, "Pre-authentication work imbalance", "Database and downstream query amplification", "Unbounded buffering and cardinality"),
     [{"block": f"{AC}#Injection", "reason": "Assigned to the separate public-proxy injection unit."}])
# U8 user scope: fcm + notifications
unit(("/register-fcm-token, /unregister-token/:token, /app/heartbeat, /notifications/subscribe|subscriptions|match-subscribe", "user_id ownership binding of tokens and subscriptions", "routes/fcm.js + routes/notifications.js", "Access control"),
     {"surface": "routes/fcm.js#token and heartbeat routes; routes/notifications.js#subscription routes", "boundary": "middleware/auth.js#requireUser and req.user.id binding", "subsystem": "routes/fcm.js+routes/notifications.js", "attack_class": f"{DATA}#Missing tenant or owner enforcement"},
     ["routes/fcm.js", "routes/notifications.js", "middleware/auth.js", "services/audience.js", "services/push.js", "services/notification.js"], f"{AC}#Access control",
     comp(DATA, "Missing tenant or owner enforcement", "Stale authorization and derived copy use"))
# U9 own-auth
unit(("/auth/* sign-in, refresh, logout, user, code, discord", "own token issuance, OAuth/OIDC binding, account linking, session revocation", "routes/own-auth.js + services/own-auth.js + sql/own-auth", "Authentication"),
     {"surface": "routes/own-auth.js#createOwnAuthRouter", "boundary": "services/own-auth.js#ownAuth", "subsystem": "services/own-auth.js+sql/own-auth", "attack_class": f"{WEB}#JWT verification and claim binding"},
     ["routes/own-auth.js", "services/own-auth.js", "sql/own-auth/01_own_auth.sql", "sql/own-auth/02_discord_and_supabase_sessions.sql", "middleware/auth.js", "middleware/ops-admin.js", "docs/own-auth.md"], f"{AC}#Access control",
     comp(WEB, "JWT verification and claim binding", "OAuth/OIDC request and callback binding", "Account linking and identity collision", "Session fixation and invalidation") + comp(DATA, "Soft-delete and tombstone bypass"))
# U10 admin tier
unit(("/notifications/*, /notifications/v2/*, /image/*, /api/notifications/campaign, /send-*, /ops/*, /generate-page-content, /trigger-build", "shared Basic Auth, API keys, ops-admin JWT + admin_users", "middleware/auth.js + middleware/ops-admin.js + admin routes", "Access control"),
     {"surface": "routes/notifications-v2.js#router; routes/notifications.js#admin routes; routes/ops.js#router; routes/page-content.js#POST routes; routes/fcm.js#send routes", "boundary": "middleware/auth.js#requireBasicAuth; middleware/auth.js#requireAdminOrApiKey; middleware/ops-admin.js#requireOpsAdmin", "subsystem": "middleware+admin routes", "attack_class": f"{AC}#Access control"},
     ["middleware/auth.js", "middleware/ops-admin.js", "routes/notifications-v2.js", "routes/notifications.js", "routes/ops.js", "routes/page-content.js", "routes/fcm.js", "routes/campaign.js", "routes/images.js", "services/ops/coolify.js", "server.js"], f"{AC}#Access control",
     comp(WEB, "API-key scope and resource binding", "API-key exposure and unsafe transport", "Ordinary CSRF"))
# U11 sidecar + encoder + container
unit(("image-generator Flask app and reel-encoder HTTP server", "network reachability, token fail-open, secret inheritance, container privileges", "image-generator + reel-encoder + Dockerfile", "Cloud and deployment"),
     {"surface": "image-generator/app.py#Flask app; reel-encoder/server.js#http server", "boundary": "reel-encoder/server.js#authorised; services/image-generator.js#spawn env", "subsystem": "image-generator+reel-encoder+Dockerfile", "attack_class": f"{CLOUD}#Unexpected service or management-plane reachability"},
     ["image-generator/app.py", "services/image-generator.js", "reel-encoder/server.js", "reel-encoder/Dockerfile", "Dockerfile", ".dockerignore", "services/reel-compose.js", "docs/coolify-deploy.md"], f"{AC}#Resource and file handling",
     comp(CLOUD, "Unexpected service or management-plane reachability", "Secret exposure across workload boundaries", "Host or control-plane capability exposure", "Object and signed-URL policy confusion"))
# U12 workers and stored-output chains
unit(("background workers and stored AI page content", "third-party and stored data turned into pushes, campaigns and public content", "workers/ + routes/page-content.js + services/campaigns.js", "Chained vulnerabilities and trust boundaries"),
     {"surface": "workers/notification-engine.js; workers/campaign-scheduler.js; workers/live-sync.js; workers/sport-notifications.js; routes/page-content.js", "boundary": "services/campaigns.js validation; services/push.js audience resolution", "subsystem": "workers+page-content", "attack_class": f"{AC}#Chained vulnerabilities and trust boundaries"},
     ["workers/notification-engine.js", "workers/campaign-scheduler.js", "workers/live-sync.js", "workers/sport-notifications.js", "services/campaigns.js", "services/audience.js", "services/push.js", "routes/page-content.js", "services/sport-alerts.js"], f"{AC}#Chained vulnerabilities and trust boundaries",
     comp(AI, "Indirect injection through retrieved or ingested content", "Insecure output rendering"))
# U13 wildcard
unit(("whole in-scope server", "any boundary not covered above", "repo (in scope)", "Wildcard"),
     {"surface": "server.js#app", "boundary": "repo-wide", "subsystem": "repo-in-scope", "attack_class": f"{AC}#Wildcard"},
     ["server.js", "routes", "services", "workers", "middleware"], f"{AC}#Wildcard", [])
# U14 obvious things + crypto
unit(("whole in-scope server", "basic exposures, secrets handling and secret comparison", "repo (in scope)", "Obvious things"),
     {"surface": "server.js#app", "boundary": "repo-wide", "subsystem": "repo-in-scope", "attack_class": f"{AC}#Obvious things"},
     ["server.js", "middleware/auth.js", "routes", "services", ".gitignore", ".dockerignore", "package-lock.json"], f"{AC}#Obvious things", [])
unit(("whole in-scope server", "secret handling, randomness and comparisons", "repo (in scope)", "Cryptography and secrets"),
     {"surface": "server.js#app", "boundary": "repo-wide", "subsystem": "repo-in-scope", "attack_class": f"{AC}#Cryptography and secrets"},
     ["middleware/auth.js", "services/own-auth.js", "reel-encoder/server.js", "routes/cloudflare.js", "services/ops", "services/firebase.js"], f"{AC}#Cryptography and secrets", [])

# out of scope
for path, why in [("sources", "Legacy pre-migration copies; not imported by server.js (still COPY'd into the image)."),
                  ("melhores-momentos", "Separate Python tool; not started by server.js or the Dockerfile."),
                  ("scripts", "Developer scripts that call deployed endpoints; not part of the served application.")]:
    refs = {"surface": path, "boundary": "outside run scope", "subsystem": path, "attack_class": f"{AC}#Wildcard"}
    U.append({"coverage_id": cid(refs), "canonical_refs": refs, "surface": path, "boundary": "outside run scope", "subsystem": path, "attack_class": "Wildcard",
              "starting_paths": [path], "ordinary_attack_class_block": f"{AC}#Wildcard", "selected_companion_blocks": [], "excluded_blocks": [],
              "prior_status": "none", "attempts": [], "wave": 1, "status": "out_of_scope", "agent_id": None, "reviewed_paths": [], "local_checks": [],
              "result_fingerprints": [], "unresolved": [why]})

U.sort(key=lambda u: u["coverage_id"])
json.dump(U, open(f"{RUN}/coverage-ledger.json", "w"), indent=2, ensure_ascii=False)
for u in U:
    print(u["attack_class"][:30].ljust(30), u["subsystem"][:60], "\n   ", u["coverage_id"][:110])
