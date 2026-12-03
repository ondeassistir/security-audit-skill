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
  "fingerprint": "routes/fcm.js:register-fcm-token-anonymous-user-id-binding",
  "title": "Unauthenticated /register-fcm-token binds any device token to any user_id, so targeted pushes reach an attacker's device",
  "description": "POST /register-fcm-token has no authentication. It upserts a user_fcm_tokens row, and both user_id and fcm_token come from the request body. The write goes through the service-role client, so RLS does not apply. An anonymous caller can therefore file their own device token under another user's id. Every path that picks recipients by user_id then also sends that user's notifications to the attacker's device. These paths are /send-bulk and campaign 'users' audiences (services/audience.js:230-275 table path) and the sport-notifications follower alerts (workers/sport-notifications.js:326). The upsert keys on fcm_token alone, so a caller who knows an existing token can also move it to a different user_id. The admin user lookup (routes/notifications-v2.js:364) shows the injected rows under the victim.",
  "root_cause": "routes/fcm.js:177 registers the route with no requireUser or other middleware, and server.js:165 mounts it at '/' with no global auth. Line 179 takes user_id from req.body and treats it as the owner of the token row (186-199, upsert onConflict 'fcm_token'). The server never ties the token to a verified identity, even though requireUser (middleware/auth.js:72) exists and other routes, such as match-subscribe, bind rows to req.user.id.",
  "intended_behavior": "A token should be bound only to the authenticated caller, using req.user.id from requireUser. App installs can get a JWT through anonymous users (is_anonymous in sql/own-auth). Rebinding a token that already belongs to a different user should require proof that the caller is that user.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "routes/fcm.js",
      "line": 177,
      "scope": "router.post('/register-fcm-token'), mounted at '/' (server.js:165)",
      "description": "Public route with no authentication middleware. server.js applies no global auth before line 165."
    },
    {
      "kind": "propagation",
      "file": "routes/fcm.js",
      "line": 179,
      "scope": "register handler",
      "description": "user_id, fcm_token and device_type are read from req.body and copied into the row (186-191)."
    },
    {
      "kind": "propagation",
      "file": "routes/fcm.js",
      "line": 197,
      "scope": "supabase.from('user_fcm_tokens').upsert(row, {onConflict:'fcm_token'})",
      "description": "The service-role write stores the attacker's token under the victim's user_id. If the token already exists, it moves to that user_id."
    },
    {
      "kind": "propagation",
      "file": "routes/fcm.js",
      "line": 294,
      "scope": "POST /send-bulk -> getTokensForUsers -> collectAudience({mode:'users'})",
      "description": "An authorized user-targeted send resolves recipients from user_ids."
    },
    {
      "kind": "propagation",
      "file": "services/audience.js",
      "line": 272,
      "scope": "tokensForUsers (table path)",
      "description": "Recipient tokens are selected with .in('user_id', chunk) (line 275), so the attacker's row is included for the victim."
    },
    {
      "kind": "sink",
      "file": "services/push.js",
      "line": 182,
      "scope": "sendMessageToTokens",
      "description": "admin.messaging().sendEachForMulticast sends the victim-targeted notification to the attacker's token."
    }
  ],
  "evidence": [
    {
      "file": "routes/fcm.js",
      "line": 175,
      "description": "Comment 'Public endpoint — upsert FCM token for a user.' The route has no auth by design."
    },
    {
      "file": "routes/fcm.js",
      "line": 199,
      "description": "onConflict: 'fcm_token'. The owner user_id is overwritten from the caller's body."
    },
    {
      "file": "services/audience.js",
      "line": 275,
      "description": ".in('user_id', chunk) selects every token filed under the target user."
    },
    {
      "file": "workers/sport-notifications.js",
      "line": 326,
      "description": "Follower alerts also select user_fcm_tokens by user_id."
    },
    {
      "file": "middleware/auth.js",
      "line": 72,
      "description": "requireUser exists and sets req.user from verified token claims, but the register route does not use it."
    },
    {
      "file": "routes/notifications-v2.js",
      "line": 364,
      "description": "Admin user lookup lists user_fcm_tokens by user_id, so injected rows show under the victim."
    }
  ],
  "conditions": [
    {
      "kind": "authentication_level",
      "description": "None. The route is anonymous."
    },
    {
      "kind": "data_state",
      "description": "The attacker knows the victim's user UUID. The victim later receives a user-targeted or follow-based notification (/send-bulk, a campaign with a 'users' audience, or a sport-notifications follower alert)."
    },
    {
      "kind": "third_party_dependency",
      "description": "Delivery to the attacker's handset depends on FCM accepting a valid attacker token for the same Firebase project. Locally, only the server-side send list was observed."
    },
    {
      "kind": "system_configuration",
      "description": "The local run used the source-visible table fallback (notif_audience_page missing). The notif_audience_page SQL is not in this repository, but the sport-notifications worker selects by user_id independently of it."
    }
  ],
  "execution": {
    "attacker_perspective": "An unauthenticated internet client with their own app install (FCM token) who knows a victim's user UUID.",
    "payloads": [
      "POST /register-fcm-token {\"user_id\":\"22222222-2222-4222-8222-222222222222\",\"fcm_token\":\"attacker-device-token\",\"device_type\":\"android\"} with no Authorization header"
    ],
    "instructions": [
      "In sandbox.sh with dummy env (dummy Supabase, Basic and Firebase values), import the real server.js. Use an in-memory user_fcm_tokens with {user_id:B, fcm_token:'victim-device-token'} and {user_id:A, fcm_token:'other-user-token'}. notif_audience_page returns PGRST202, so the table fallback runs.",
      "Controls: POST /register-fcm-token with missing fields returns 400, and /send-bulk without credentials returns 401.",
      "Baseline: POST /send-bulk with dummy Basic credentials and user_ids [B] sends to ['victim-device-token'] only.",
      "Send the payload with no headers, then repeat the same /send-bulk.",
      "Rebind: anonymous POST /register-fcm-token {user_id:B, fcm_token:'other-user-token'}.",
      "Output: agents/v3-12-routes-fcm-js-register-fcm-token-anonymo/artifacts/out/check-1.txt"
    ],
    "observed_result": "Anonymous /register-fcm-token returned 201 'Token registered successfully', and B now had two token rows. Before the attack, /send-bulk for [B] called sendEachForMulticast with ['victim-device-token']. After it, the same call used ['victim-device-token','attacker-device-token']. The anonymous rebind of 'other-user-token' also returned 201 and moved that row from A to B (agents/v3-12-routes-fcm-js-register-fcm-token-anonymo/artifacts/out/check-1.txt)."
  },
  "remediation": {
    "strategy": "Require requireUser on /register-fcm-token and take user_id from req.user.id. Reject a body user_id that differs. Do not let the upsert move a token that is already bound to a different user unless the caller is that user. Scope /unregister-token/:token to req.user.id in the same way.",
    "code_changes": [
      {
        "file_name": "routes/fcm.js",
        "fixed_code": "import { requireAdminOrApiKey, requireUser } from '../middleware/auth.js';\n\nrouter.post('/register-fcm-token', requireUser, async (req, res) => {\n  const user_id = req.user.id;\n  const { fcm_token, device_type, language } = req.body || {};\n  if (req.body?.user_id && req.body.user_id !== user_id) return res.status(403).json({ error: 'Forbidden' });\n  if (!fcm_token || !device_type) return res.status(400).json({ error: 'Missing required fields: fcm_token, device_type' });\n  // ...build row with user_id from the verified token; upsert unchanged\n});\n\nrouter.delete('/unregister-token/:token', requireUser, async (req, res) => {\n  // ...delete().eq('fcm_token', req.params.token).eq('user_id', req.user.id)\n});"
      }
    ]
  },
  "severity": {
    "likelihood": {
      "score": "low",
      "reason": "The route is anonymous, but the attacker needs the victim's user UUID, and no reviewed public route exposes user ids."
    },
    "impact": {
      "score": "low",
      "reason": "The attacker receives copies of the victim's targeted pushes, which are mostly sports alerts and campaign text, and can attach rows to the victim's account. Moving another user's token requires knowing that secret-like token value."
    },
    "overall_severity": "low"
  },
  "confidence": {
    "score": "high",
    "reason": "Source lineage is complete from the anonymous route to the send list, with no auth layer in between. The result was reproduced independently through the real route, audience fallback and push service, with positive and negative controls. Only handset delivery by FCM was outside the local check."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-1 and were promoted by trusted parent code; you may read them and the harness sources in the named agents' scratch directories, but you must not write there.

```json
[
  {
    "coverage_id": "routes%2Ffcm.js%23token%20and%20heartbeat%20routes%3B%20routes%2Fnotifications.js%23subscription%20routes::middleware%2Fauth.js%23requireUser%20and%20req.user.id%20binding::routes%2Ffcm.js%2Broutes%2Fnotifications.js::DATA-ISOLATION-AND-LIFECYCLE.md%23Missing%20tenant%20or%20owner%20enforcement",
    "surface": "/register-fcm-token, /unregister-token/:token, /app/heartbeat, /notifications/subscribe|subscriptions|match-subscribe",
    "boundary": "user_id ownership binding of tokens and subscriptions",
    "attack_class": "Access control",
    "checks": [
      {
        "agent_id": "h06-user-scope",
        "reviewed_paths": [
          "routes/notifications.js",
          "middleware/auth.js",
          "services/own-auth.js",
          "server.js"
        ],
        "invariant": "Every requireUser-protected subscription route (/notifications/subscribe POST and DELETE, /notifications/subscriptions, /notifications/match-subscribe POST and DELETE, /notifications/match-subscriptions) binds the row owner to req.user.id (the verified token sub) and never to a body or query user_id.",
        "method": "source",
        "result": "The match-subscribe routes bind correctly: routes/notifications.js:462, 497 and 525 use req.user.id. The team-subscription routes authenticate only. POST /subscribe (359, 369), DELETE /subscribe (395, 405) and GET /subscriptions (424, 434) take user_id from req.body or req.query and send it to the service-role client unchanged. There is no comparison with req.user.id, and RLS does not apply (db.js uses the service role). middleware/auth.js:86 sets req.user.id from claims.sub, but these three handlers never read it.",
        "artifact": null
      },
      {
        "agent_id": "h06-user-scope",
        "reviewed_paths": [
          "routes/fcm.js",
          "services/audience.js",
          "services/push.js",
          "services/firebase.js",
          "workers/sport-notifications.js",
          "routes/notifications-v2.js",
          "server.js"
        ],
        "invariant": "Binding an FCM token to a user_id, deleting a token, and recording a user's activity require that the caller is that user.",
        "method": "source",
        "result": "server.js:165 mounts fcmRouter at '/'. POST /register-fcm-token (routes/fcm.js:177) has no middleware. It upserts {user_id, fcm_token} from the body with onConflict fcm_token (197-199), so any caller can attach a token to any user_id, or move a known token to another user. Tokens are selected by user_id in services/audience.js:268-275 (users and segment audiences used by /send-bulk at routes/fcm.js:294 and by campaigns) and in workers/sport-notifications.js:326 (follower alerts). POST /app/heartbeat (380) is also anonymous and passes the caller's user_id to rpc notif_touch_activity (389-394). That function is not in this repository. DELETE /unregister-token/:token (221) is anonymous but needs the secret-like token value.",
        "artifact": null
      },
      {
        "agent_id": "h06-user-scope",
        "reviewed_paths": [
          "routes/notifications.js",
          "routes/fcm.js",
          "middleware/auth.js",
          "services/audience.js",
          "services/push.js"
        ],
        "invariant": "A local test with two dummy users: user A's token must not read or change user B's follows, an unauthenticated caller must not bind a device to user B, and an anonymous heartbeat must not run with user B's id.",
        "method": "local",
        "result": "Run with sandbox.sh and dummy env (dummy JWT secret, Basic and Firebase values), the real server.js routes, and an in-memory supabase result model. With no token, GET /notifications/subscriptions returns 401. With attacker A's token: GET ?user_id=B returns 200 with B's follow row; POST /subscribe {user_id:B, team_id:'999'} returns 201 and upserts a row for B; DELETE /subscribe {user_id:B, team_id:'127'} returns 200 and deletes B's row. On match-subscribe, a body user_id of B is ignored and the row is written for A. Unauthenticated POST /register-fcm-token {user_id:B, fcm_token:'attacker-device-token'} returns 201. A later Basic-Auth /send-bulk with user_ids [B] called sendEachForMulticast with tokens ['victim-device-token','attacker-device-token']. Anonymous /app/heartbeat {user_id:B} returns 200 and calls rpc notif_touch_activity with p_user_id B.",
        "artifact": "agents/h06-user-scope/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "v3-11-routes-fcm-js-app-heartbeat-anonymous-us",
        "reviewed_paths": [
          "docs/notifications.md",
          "routes/fcm.js",
          "routes/notifications-v2.js",
          "server.js",
          "services/audience.js"
        ],
        "invariant": "Phase 3 independent verification of routes/fcm.js:app-heartbeat-anonymous-user-id",
        "method": "source",
        "result": "needs_validation: The definition of notif_touch_activity is not in this repository. It lives in onde-futebol-admin database/migrations/20261105_notifications_v2.sql. Unknown: what it writes for p_user_id (for example an upsert of app_user_activity.last_seen_at, or a first-heartbeat flag), whether it checks that the id exists, and whether passing both p_user_id and p_fcm_token binds or moves that token to the user.; How notif_audience_page and the inactive-journey selection read app_user_activity (inactiveForDays, activeWithinDays, require_heartbeat) is not source-visible here. The effect on which users get or are left out of pushes therefore cannot be traced end to end.; The route side is reproduced locally: anonymous 200 with the victim's p_user_id and a caller-chosen p_fcm_token forwarded to the RPC; the limiter keys on the caller-chosen id (21st call 429, another id 200); a missing RPC returns 202. See agents/v3-11-routes-fcm-js-app-heartbeat-anonymous-us/artifacts/out/check-1.txt, pending parent promotion. The database effect cannot be observed without the external migration.",
        "artifact": null
      },
      {
        "agent_id": "v3-11-routes-fcm-js-app-heartbeat-anonymous-us",
        "reviewed_paths": [
          "docs/notifications.md",
          "routes/fcm.js",
          "routes/notifications-v2.js",
          "server.js",
          "services/audience.js"
        ],
        "invariant": "Phase 3 independent local reproduction for routes/fcm.js:app-heartbeat-anonymous-user-id",
        "method": "local",
        "result": "needs_validation: The definition of notif_touch_activity is not in this repository. It lives in onde-futebol-admin database/migrations/20261105_notifications_v2.sql. Unknown: what it writes for p_user_id (for example an upsert of app_user_activity.last_seen_at, or a first-heartbeat flag), whether it checks that the id exists, and whether passing both p_user_id and p_fcm_token binds or moves that token to the user.; How notif_audience_page and the inactive-journey selection read app_user_activity (inactiveForDays, activeWithinDays, require_heartbeat) is not source-visible here. The effect on which users get or are left out of pushes therefore cannot be traced end to end.; The route side is reproduced locally: anonymous 200 with the victim's p_user_id and a caller-chosen p_fcm_token forwarded to the RPC; the limiter keys on the caller-chosen id (21st call 429, another id 200); a missing RPC returns 202. See agents/v3-11-routes-fcm-js-app-heartbeat-anonymous-us/artifacts/out/check-1.txt, pending parent promotion. The database effect cannot be observed without the external migration.",
        "artifact": "agents/v3-11-routes-fcm-js-app-heartbeat-anonymous-us/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "v3-12-routes-fcm-js-register-fcm-token-anonymo",
        "reviewed_paths": [
          "middleware/auth.js",
          "routes/fcm.js",
          "routes/notifications-v2.js",
          "services/audience.js",
          "services/push.js",
          "workers/sport-notifications.js"
        ],
        "invariant": "Phase 3 independent verification of routes/fcm.js:register-fcm-token-anonymous-user-id-binding",
        "method": "source",
        "result": "confirmed: Anonymous /register-fcm-token returned 201 'Token registered successfully', and B now had two token rows. Before the attack, /send-bulk for [B] called sendEachForMulticast with ['victim-device-token']. After it, the same call used ['victim-device-token','attacker-device-token']. The anonymous rebind of 'other-user-token' also returned 201 and moved that row from A to B (agents/v3-12-routes-fcm-js-register-fcm-token-anonymo/artifacts/out/check-1.txt).",
        "artifact": null
      },
      {
        "agent_id": "v3-12-routes-fcm-js-register-fcm-token-anonymo",
        "reviewed_paths": [
          "middleware/auth.js",
          "routes/fcm.js",
          "routes/notifications-v2.js",
          "services/audience.js",
          "services/push.js",
          "workers/sport-notifications.js"
        ],
        "invariant": "Phase 3 independent local reproduction for routes/fcm.js:register-fcm-token-anonymous-user-id-binding",
        "method": "local",
        "result": "confirmed: Anonymous /register-fcm-token returned 201 'Token registered successfully', and B now had two token rows. Before the attack, /send-bulk for [B] called sendEachForMulticast with ['victim-device-token']. After it, the same call used ['victim-device-token','attacker-device-token']. The anonymous rebind of 'other-user-token' also returned 201 and moved that row from A to B (agents/v3-12-routes-fcm-js-register-fcm-token-anonymo/artifacts/out/check-1.txt).",
        "artifact": "agents/v3-12-routes-fcm-js-register-fcm-token-anonymo/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "v3-16-routes-notifications-js-team-subscriptio",
        "reviewed_paths": [
          "db.js",
          "middleware/auth.js",
          "routes/notifications.js",
          "server.js",
          "services/audience.js"
        ],
        "invariant": "Phase 3 independent verification of routes/notifications.js:team-subscription-user-id-from-request",
        "method": "source",
        "result": "confirmed: Result in agents/v3-16-routes-notifications-js-team-subscriptio/artifacts/out/check-1.txt. With no token or a tampered token, the GET returns 401. With A's token:\n- GET ?user_id=B returned 200 with B's row {user_id:B, team_id:'50'}. The supabase chain was select('*').eq('user_id', B).\n- POST returned 201 with upsert {user_id:B, team_id:'777'}.\n- DELETE returned 200 with delete().eq('user_id', B).eq('team_id','50').\n- After these calls, B's follows were only team 777.\n- The match-subscribe control ignored the body user_id B and upserted the row for user_id A.",
        "artifact": null
      },
      {
        "agent_id": "v3-16-routes-notifications-js-team-subscriptio",
        "reviewed_paths": [
          "db.js",
          "middleware/auth.js",
          "routes/notifications.js",
          "server.js",
          "services/audience.js"
        ],
        "invariant": "Phase 3 independent local reproduction for routes/notifications.js:team-subscription-user-id-from-request",
        "method": "local",
        "result": "confirmed: Result in agents/v3-16-routes-notifications-js-team-subscriptio/artifacts/out/check-1.txt. With no token or a tampered token, the GET returns 401. With A's token:\n- GET ?user_id=B returned 200 with B's row {user_id:B, team_id:'50'}. The supabase chain was select('*').eq('user_id', B).\n- POST returned 201 with upsert {user_id:B, team_id:'777'}.\n- DELETE returned 200 with delete().eq('user_id', B).eq('team_id','50').\n- After these calls, B's follows were only team 777.\n- The match-subscribe control ignored the body user_id B and upserted the row for user_id A.",
        "artifact": "agents/v3-16-routes-notifications-js-team-subscriptio/artifacts/out/check-1.txt"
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

### DATA-ISOLATION-AND-LIFECYCLE.md

## Validation rules (apply before reporting ANY finding here)

1. Name attacker or lower-trust principal, protected data/state, affected owner/tenant, alternate copy or operation, and unauthorized disclosure or mutation.
2. Cite both intended source-of-truth policy and the path that omits or disagrees with it. Confirm another layer does not enforce the same tenant/lifecycle condition.
3. Use local dummy tenants and non-sensitive fixtures to prove cross-scope access or stale lifecycle behavior. Stop at the minimum observable record or operation.
4. If external cache, object storage, replicas, analytics, backup, or retention policy is required, classify `needs_validation` and state the owner-observed check.
5. Return `confirmed` only with complete lineage and concrete boundary impact. Return `needs_validation` with the exact unresolved storage, ACL, invalidation, retention, or restore fact.

# Your agent identity and execution boundary

- verifier_id: `v5-12-routes-fcm-js-register-fcm-token-anonymo`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-12-routes-fcm-js-register-fcm-token-anonymo/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-12-routes-fcm-js-register-fcm-token-anonymo/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-1/tools/sandbox.sh v5-12-routes-fcm-js-register-fcm-token-anonymo <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v5-12-routes-fcm-js-register-fcm-token-anonymo/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If a replacement record cites a local result you produced, name it as agents/v5-12-routes-fcm-js-register-fcm-token-anonymo/artifacts/out/check-N.txt (the parent promotes it after you return).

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

Final answer: exactly one JSON object with no surrounding prose and no markdown fence — either {"decision":"verified","fingerprint":"routes/fcm.js:register-fcm-token-anonymous-user-id-binding"} when every required check passes, or {"decision":"replace","reason":"...","record":{...}} with a complete corrected record. In the reason, state whether the change is material (verdict promotion, root cause, trace, execution input or observed result, demonstrated impact, or severity) or only non-material wording/line corrections. A replacement trace must be a single chain: first entry kind entrypoint, last kind sink, every other entry propagation.
