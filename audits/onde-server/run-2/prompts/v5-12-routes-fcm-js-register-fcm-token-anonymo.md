You are a fresh, independent `research` record verifier (Phase 5) in a defensive, source-first audit of the onde-server repository at /home/user/audit-src/onde-server (commit aeab46f). You did not hunt this candidate, did not perform its Phase 3 validation, and did not write this record. Check the structured record below against the current source with fresh eyes; do not rely on any hunter write-up.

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

Prior state: this is the final Phase 4 record.

# Final record under review (verdict: confirmed)

```json
{
  "verdict": "confirmed",
  "fingerprint": "routes/fcm.js:register-fcm-token-anonymous-user-id-binding",
  "title": "POST /register-fcm-token without a token can still file an attacker's push token under any user_id, because the binding is off unless DEVICE_ROUTES_REQUIRE_AUTH=true",
  "description": "The run-1 fix put bindDeviceUser in front of POST /register-fcm-token. That middleware ties user_id to the token's subject only when the Authorization header starts with exactly 'Bearer '. Any other request goes straight to the handler with its body unchanged. That covers a request with no Authorization header, and one whose scheme is written differently, such as lowercase 'bearer', which takes the same tokenless path. Such a request is refused only when DEVICE_ROUTES_REQUIRE_AUTH is exactly 'true'. Nothing in the repository sets that flag (no Dockerfile, config or docs entry), so by default it is off. The handler then upserts {user_id: body.user_id, fcm_token: body.fcm_token} into user_fcm_tokens with the service-role client. An anonymous caller who knows a victim's user UUID can therefore attach the caller's own FCM token to the victim's account. Recipient lookups by user_id (services/audience.js tokensForUsers, used by user-targeted sends and campaigns) then include the attacker's token for that victim. A signed-in user gets the same result by leaving out the header or writing the scheme in lowercase.",
  "root_cause": "bindDeviceUser (middleware/auth.js:168-174) treats a missing header, or one that does not start with exactly 'Bearer ', as a legacy client and calls next() without touching req.body. It refuses such a request only when process.env.DEVICE_ROUTES_REQUIRE_AUTH === 'true'. The register handler (routes/fcm.js:179-199) then trusts body.user_id as the owner of the upserted user_fcm_tokens row.",
  "intended_behavior": "A user_fcm_tokens row should belong to the authenticated caller (req.user.id). A request without a valid user token should never be able to choose which user a push token is bound to. The only tokenless call should be the signed-out heartbeat that carries no user_id.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "routes/fcm.js",
      "line": 177,
      "scope": "router.post('/register-fcm-token', bindDeviceUser, ...), mounted at '/' by server.js:169",
      "description": "Public device route. The only middleware in front of it is bindDeviceUser; server.js adds only cors and express.json before the mount."
    },
    {
      "kind": "propagation",
      "file": "middleware/auth.js",
      "line": 169,
      "scope": "bindDeviceUser",
      "description": "A header that does not start with exactly 'Bearer ' (absent, or lowercase 'bearer') takes the tokenless branch."
    },
    {
      "kind": "propagation",
      "file": "middleware/auth.js",
      "line": 170,
      "scope": "bindDeviceUser",
      "description": "Refused only when DEVICE_ROUTES_REQUIRE_AUTH === 'true'. Otherwise line 173 calls next() with body.user_id unchanged."
    },
    {
      "kind": "propagation",
      "file": "routes/fcm.js",
      "line": 179,
      "scope": "register handler",
      "description": "user_id, fcm_token and device_type are read from req.body and copied into the row (lines 186-191)."
    },
    {
      "kind": "sink",
      "file": "routes/fcm.js",
      "line": 199,
      "scope": "register handler: supabase.from('user_fcm_tokens').upsert(row, {onConflict:'fcm_token'})",
      "description": "Service-role upsert stores the caller's fcm_token under the user_id named in the body."
    }
  ],
  "evidence": [
    {
      "file": "middleware/auth.js",
      "line": 170,
      "description": "The env-conditional refusal is the only control on the tokenless path, and nothing in the repository sets DEVICE_ROUTES_REQUIRE_AUTH."
    },
    {
      "file": "middleware/auth.js",
      "line": 188,
      "description": "The user_id-to-subject check (403 on mismatch) runs only inside the 'Bearer ' branch."
    },
    {
      "file": "routes/fcm.js",
      "line": 186,
      "description": "The upserted row is built from the body's user_id."
    },
    {
      "file": "services/audience.js",
      "line": 272,
      "description": "tokensForUsers selects user_fcm_tokens with .in('user_id', chunk) (line 275), so the attacker's row is sent to whenever the victim is targeted."
    }
  ],
  "conditions": [
    {
      "kind": "system_configuration",
      "description": "DEVICE_ROUTES_REQUIRE_AUTH is unset or not exactly 'true'. This is the source default; no repository config sets it."
    },
    {
      "kind": "authentication_level",
      "description": "None. A signed-in user can also bypass the binding by leaving out the header or writing the scheme in lowercase."
    },
    {
      "kind": "data_state",
      "description": "The attacker knows the victim's user UUID. The impact shows only when the victim is later targeted by a send that picks recipients by user_id."
    },
    {
      "kind": "third_party_dependency",
      "description": "Actual delivery to the attacker's handset depends on FCM accepting a valid attacker token for the same Firebase project. That was not observed locally."
    }
  ],
  "execution": {
    "attacker_perspective": "An anonymous internet client (or any signed-in user) with its own FCM registration token who knows a victim's user UUID.",
    "payloads": [
      "POST /register-fcm-token with no Authorization header and JSON body {\"user_id\":\"11111111-1111-4111-8111-111111111111\",\"fcm_token\":\"attacker-device-token-dummy\",\"device_type\":\"android\"}",
      "The same request with 'Authorization: bearer <valid HS256 token for user 22222222-2222-4222-8222-222222222222>' (lowercase scheme)"
    ],
    "instructions": [
      "In the parent sandbox (tools/sandbox.sh, stubs, dummy SUPABASE_JWT_SECRET, DEVICE_ROUTES_REQUIRE_AUTH unset), import server.js and dispatch through globalThis.__expressApps[0]. Mint an attacker token with services/own-auth.js signAccessToken({id: attacker}).",
      "T1: no Authorization header, body user_id=victim. T2: lowercase 'bearer' with the attacker's token, body user_id=victim. T3 (control): 'Bearer' with the attacker's token, body user_id=victim. T4 (control): 'Bearer' with the attacker's token and no user_id. Record the status codes and globalThis.__calls. Output: agents/v3-11-routes-fcm-js-register-fcm-token-anonymo/artifacts/out/check-1.txt",
      "Repeat with DEVICE_ROUTES_REQUIRE_AUTH=true. Output: agents/v3-11-routes-fcm-js-register-fcm-token-anonymo/artifacts/out/check-2.txt"
    ],
    "observed_result": "Flag unset (check-1.txt): T1 and T2 each returned 201 'Token registered successfully'. Each made a single supabase upsert on user_fcm_tokens with user_id=11111111-1111-4111-8111-111111111111 (the victim), fcm_token=attacker-device-token-dummy and onConflict fcm_token. T3 returned 403 with no DB call. T4 upserted under the attacker's own id. Flag=true (check-2.txt): T1 and T2 returned 401 with no DB call; T3 returned 403; T4 returned 201 under the attacker's id. The env flag is the only thing standing between an anonymous request and the victim-owned upsert. Downstream push delivery was not re-run here; the recipient selection by user_id is shown in source (services/audience.js:272-275) and was observed in run 1."
  },
  "remediation": {
    "strategy": "On /register-fcm-token, always require a valid user token and take user_id only from req.user.id. Reject a body user_id that differs from it. Match the Authorization scheme case-insensitively. Keep the tokenless allowance only for the signed-out heartbeat that has no user_id. Until old app builds are retired, set DEVICE_ROUTES_REQUIRE_AUTH=true in deployment and make enforcement the default in code. Separately, consider not letting the fcm_token-keyed upsert move a token that already belongs to a different user.",
    "code_changes": [
      {
        "file_name": "middleware/auth.js",
        "fixed_code": "export async function bindDeviceUser(req, res, next) {\n  const header = req.headers.authorization || '';\n  const m = /^bearer\\s+(.+)$/i.exec(header);\n  if (!m) {\n    if (process.env.DEVICE_ROUTES_REQUIRE_AUTH !== 'false' && !anonymousDeviceCallAllowed(req)) {\n      return res.status(401).json({ error: 'Unauthorized', message: 'Authentication token required' });\n    }\n    if (req.body) delete req.body.user_id; // a tokenless call can never name a user\n    return next();\n  }\n  // ...existing verification of m[1] and user_id binding (403 on mismatch, then req.body.user_id = user.id)...\n}"
      }
    ]
  },
  "severity": {
    "likelihood": {
      "score": "low",
      "reason": "No authentication is needed and the source default leaves the route open. However, the attacker needs the victim's user UUID, and no reviewed public route exposes user ids."
    },
    "impact": {
      "score": "low",
      "reason": "The attacker receives copies of pushes targeted at the victim (mostly sports alerts and campaign text) and can attach junk token rows to any account. Nothing beyond push content is disclosed or changed. This matches the run-1 calibration for the same root cause."
    },
    "overall_severity": "low"
  },
  "confidence": {
    "score": "high",
    "reason": "The source path from the public route through the tokenless branch to the service-role upsert is complete. A sandboxed dispatch through the real middleware and handler showed the victim-owned upsert with the flag unset, plus 401 with the flag set and 403 for a mismatched Bearer token. Only FCM handset delivery and the deployed flag value were outside local observation."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-2 and were promoted by trusted parent code; you may read them and the harness sources in the named agents' scratch directories, but you must not write there.

```json
[
  {
    "coverage_id": "routes%2Ffcm.js%23token%20and%20heartbeat%20routes%3B%20routes%2Fnotifications.js%23subscription%20routes::middleware%2Fauth.js%23requireUser%20and%20req.user.id%20binding::routes%2Ffcm.js%2Broutes%2Fnotifications.js::DATA-ISOLATION-AND-LIFECYCLE.md%23Missing%20tenant%20or%20owner%20enforcement",
    "surface": "/register-fcm-token, /unregister-token/:token, /app/heartbeat, /notifications/subscribe|subscriptions|match-subscribe",
    "boundary": "user_id ownership binding of tokens and subscriptions",
    "attack_class": "Access control",
    "checks": [
      {
        "agent_id": "s07-device-user-scope",
        "reviewed_paths": [
          "routes/fcm.js",
          "middleware/auth.js",
          "server.js"
        ],
        "invariant": "POST /register-fcm-token must bind the upserted user_fcm_tokens row to the authenticated caller, not to a body user_id, in the default configuration",
        "method": "local",
        "result": "With DEVICE_ROUTES_REQUIRE_AUTH unset, an anonymous POST /register-fcm-token with body user_id=<victim> returned 201, and the supabase upsert on user_fcm_tokens carried user_id=<victim> and the attacker's fcm_token (onConflict fcm_token). The same happened with a lowercase 'bearer' scheme (A6), because bindDeviceUser only recognises 'Bearer ' and otherwise takes the tokenless path. A Bearer token naming a different user_id was rejected with 403 (A3). An anonymous heartbeat naming the victim's user_id reached rpc notif_touch_activity with p_user_id=<victim> and p_fcm_token=<attacker token> (A2).",
        "artifact": "agents/s07-device-user-scope/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "s07-device-user-scope",
        "reviewed_paths": [
          "routes/fcm.js",
          "middleware/auth.js"
        ],
        "invariant": "With DEVICE_ROUTES_REQUIRE_AUTH=true the tokenless paths are closed except the signed-out heartbeat that has no user_id",
        "method": "local",
        "result": "With the flag set to true, A1, A2 and A6 returned 401 with no DB call. A5 (heartbeat with fcm_token only) was still accepted as designed. A signed-in caller could still upsert a known FCM token that belongs to someone else under its own user_id (A4, onConflict fcm_token moves ownership), and anonymous DELETE /unregister-token/:token still deleted by token value (C1). Both need knowledge of the victim's FCM registration token and are recorded as hardening.",
        "artifact": "agents/s07-device-user-scope/artifacts/out/check-2.txt"
      },
      {
        "agent_id": "s07-device-user-scope",
        "reviewed_paths": [
          "routes/notifications.js",
          "middleware/auth.js",
          "services/own-auth.js"
        ],
        "invariant": "Run-1 confirmed routes/notifications.js:team-subscription-user-id-from-request: the team-subscription routes must use req.user.id and reject a foreign user_id",
        "method": "local",
        "result": "Fixed at aeab46f. ownUserId (routes/notifications.js:355-361) returns 403 when a foreign user_id is supplied, and otherwise uses req.user.id (the token's sub claim, which verifyAccessToken requires). Locally, B1 and B2 with an attacker token naming the victim returned 403 with no DB call. B3 deleted only for the attacker's own id. B4 without a token returned 401. The match-subscribe routes (472-558) also use only req.user.id.",
        "artifact": "agents/s07-device-user-scope/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "v3-10-routes-fcm-js-app-heartbeat-anonymous-us",
        "reviewed_paths": [
          "docs/notifications.md",
          "middleware/auth.js",
          "routes/fcm.js",
          "routes/notifications-v2.js"
        ],
        "invariant": "Phase 3 independent verification of routes/fcm.js:app-heartbeat-anonymous-user-id",
        "method": "source",
        "result": "needs_validation: The definition of notif_touch_activity is not in this repository. It lives in onde-futebol-admin database/migrations/20261105_notifications_v2.sql. Unknown: what it writes for p_user_id (app_user_activity last_seen_at/first_seen or a heartbeat marker), whether it ignores unknown ids, and whether a call with both p_user_id and p_fcm_token inserts, binds or moves that token's user_fcm_tokens.user_id.; How notif_audience_page and the inactive-journey selection read app_user_activity (require_heartbeat, inactiveForDays, activeWithinDays) is not source-visible here. The downstream push-targeting effect therefore cannot be traced end to end.; The deployed value of DEVICE_ROUTES_REQUIRE_AUTH on the Coolify and Render services has not been observed. With it set to 'true', the victim-naming path returns 401. Render also runs an older partial port (c9de73e) that may lack bindDeviceUser entirely.; The route side is reproduced locally in agents/v3-10-routes-fcm-js-app-heartbeat-anonymous-us/artifacts/out/check-1.txt (H1-H7), pending parent promotion. The database effect cannot be observed without the external migration.",
        "artifact": null
      },
      {
        "agent_id": "v3-10-routes-fcm-js-app-heartbeat-anonymous-us",
        "reviewed_paths": [
          "docs/notifications.md",
          "middleware/auth.js",
          "routes/fcm.js",
          "routes/notifications-v2.js"
        ],
        "invariant": "Phase 3 independent local reproduction for routes/fcm.js:app-heartbeat-anonymous-user-id",
        "method": "local",
        "result": "needs_validation: The definition of notif_touch_activity is not in this repository. It lives in onde-futebol-admin database/migrations/20261105_notifications_v2.sql. Unknown: what it writes for p_user_id (app_user_activity last_seen_at/first_seen or a heartbeat marker), whether it ignores unknown ids, and whether a call with both p_user_id and p_fcm_token inserts, binds or moves that token's user_fcm_tokens.user_id.; How notif_audience_page and the inactive-journey selection read app_user_activity (require_heartbeat, inactiveForDays, activeWithinDays) is not source-visible here. The downstream push-targeting effect therefore cannot be traced end to end.; The deployed value of DEVICE_ROUTES_REQUIRE_AUTH on the Coolify and Render services has not been observed. With it set to 'true', the victim-naming path returns 401. Render also runs an older partial port (c9de73e) that may lack bindDeviceUser entirely.; The route side is reproduced locally in agents/v3-10-routes-fcm-js-app-heartbeat-anonymous-us/artifacts/out/check-1.txt (H1-H7), pending parent promotion. The database effect cannot be observed without the external migration.",
        "artifact": "agents/v3-10-routes-fcm-js-app-heartbeat-anonymous-us/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "v3-11-routes-fcm-js-register-fcm-token-anonymo",
        "reviewed_paths": [
          "middleware/auth.js",
          "routes/fcm.js",
          "services/audience.js"
        ],
        "invariant": "Phase 3 independent verification of routes/fcm.js:register-fcm-token-anonymous-user-id-binding",
        "method": "source",
        "result": "confirmed: Flag unset (check-1.txt): T1 and T2 each returned 201 'Token registered successfully'. Each made a single supabase upsert on user_fcm_tokens with user_id=11111111-1111-4111-8111-111111111111 (the victim), fcm_token=attacker-device-token-dummy and onConflict fcm_token. T3 returned 403 with no DB call. T4 upserted under the attacker's own id. Flag=true (check-2.txt): T1 and T2 returned 401 with no DB call; T3 returned 403; T4 returned 201 under the attacker's id. The env flag is the only thing standing between an anonymous request and the victim-owned upsert. Downstream push delivery was not re-run here; the recipient selection by user_id is shown in source (services/audience.js:272-275) and was observed in run 1.",
        "artifact": null
      },
      {
        "agent_id": "v3-11-routes-fcm-js-register-fcm-token-anonymo",
        "reviewed_paths": [
          "middleware/auth.js",
          "routes/fcm.js",
          "services/audience.js"
        ],
        "invariant": "Phase 3 independent local reproduction for routes/fcm.js:register-fcm-token-anonymous-user-id-binding",
        "method": "local",
        "result": "confirmed: Flag unset (check-1.txt): T1 and T2 each returned 201 'Token registered successfully'. Each made a single supabase upsert on user_fcm_tokens with user_id=11111111-1111-4111-8111-111111111111 (the victim), fcm_token=attacker-device-token-dummy and onConflict fcm_token. T3 returned 403 with no DB call. T4 upserted under the attacker's own id. Flag=true (check-2.txt): T1 and T2 returned 401 with no DB call; T3 returned 403; T4 returned 201 under the attacker's id. The env flag is the only thing standing between an anonymous request and the victim-owned upsert. Downstream push delivery was not re-run here; the recipient selection by user_id is shown in source (services/audience.js:272-275) and was observed in run 1.",
        "artifact": "agents/v3-11-routes-fcm-js-register-fcm-token-anonymo/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "v3-11-routes-fcm-js-register-fcm-token-anonymo",
        "reviewed_paths": [
          "middleware/auth.js",
          "routes/fcm.js",
          "services/audience.js"
        ],
        "invariant": "Phase 3 independent local reproduction for routes/fcm.js:register-fcm-token-anonymous-user-id-binding",
        "method": "local",
        "result": "confirmed: Flag unset (check-1.txt): T1 and T2 each returned 201 'Token registered successfully'. Each made a single supabase upsert on user_fcm_tokens with user_id=11111111-1111-4111-8111-111111111111 (the victim), fcm_token=attacker-device-token-dummy and onConflict fcm_token. T3 returned 403 with no DB call. T4 upserted under the attacker's own id. Flag=true (check-2.txt): T1 and T2 returned 401 with no DB call; T3 returned 403; T4 returned 201 under the attacker's id. The env flag is the only thing standing between an anonymous request and the victim-owned upsert. Downstream push delivery was not re-run here; the recipient selection by user_id is shown in source (services/audience.js:272-275) and was observed in run 1.",
        "artifact": "agents/v3-11-routes-fcm-js-register-fcm-token-anonymo/artifacts/out/check-2.txt"
      }
    ]
  }
]
```

# Architecture facts (architecture.md)

# onde-server: architecture summary (run 2, commit aeab46f, branch claude/merge-vultr-coolify-into-production)

## 1. Product, principals, authority, protected resources
Backend for ondeassistir.tv: sports/films data, FCM push, social-media asset generation, its own GoTrue-compatible sign-in, and an ops dashboard. One Express app (`server.js`). Run 1 audited `e794c3a`; seven commits since then (21 files, +771/−120) applied the run-1 fixes, added `/admin/tools`, a client-IP helper and a device-route token binding.

Principals:
- **Anonymous internet:** every route without middleware.
- **Signed-in user:** HS256 token (`aud`/`role` = `authenticated`, no `iss` check, no revocation lookup) via `requireUser` (`middleware/auth.js:74-100`).
- **Admin:** a user token plus an `admin_users` row via `requireOpsAdmin` (5-min per-token cache, `middleware/ops-admin.js`). `requireBasicAuth` now routes any `Bearer` header there and still accepts Basic **when `HTTP_USER` and `HTTP_PASS` are both set** (deployment says they are removed).
- **Service keys:** `API_SECRET_KEY` (`requireAdminOrApiKey`, constant-time, non-matching Bearer falls through to admin check); `API_SECRET` (`requireApiSecret`, plain `!==`).
- **Reel-encoder token holder** (`X-Reel-Token`, fails open when unset).

Protected resources: Supabase via the service-role client (RLS never applies), push reach, paid quota (API-Football, YouTube, RapidAPI tennis, Anthropic, ElevenLabs), public R2 objects and feed files, Cloudflare Images, publishing accounts, Coolify control plane, user PII and FCM tokens, server secrets (inherited by the Python sidecar).

## 2. Comparable baseline
`services/own-auth.js` reimplements Supabase Auth (GoTrue). GoTrue links identities by email only when the provider asserts verification; SQL 03 now matches that and also requires the existing account to be confirmed. Facebook emails are still treated as verified whenever present.

## 3. Stack, deployment, offline limits
- Node 22 ESM, Express 4; Python Flask sidecar on `0.0.0.0:5001`; separate reel-encoder on `0.0.0.0:8080`.
- Coolify Dockerfile (root, `COPY . .`), workers off there (`DISABLE_WORKERS=true`); Render runs an older partial port (`c9de73e`) with workers, not audited separately.
- Local execution: `node_modules` absent. Parent sandbox `tools/sandbox.sh` (no network, loopback down, read-only target, 64 MiB tmpfs, uid 65534, allowlisted env, prlimit/timeout) with stubs; harnesses import `server.js` and call `globalThis.__expressApps[0].dispatch(...)`. Stub caveats: body-size limits not enforced; fetch responses have no body stream unless shaped.

## 4. Entry surfaces and important paths
- **Anonymous data proxies:** `/fixtures*` (5 upstream calls for `?id=`), `/predictions`, `/leagues`, `/players`, `/trophies` (now capped and rate-limited), `/match-videos` (uncached first fetch still anonymous), `/api/tennis/tournament/:id`, **public `/standings?ttl=0`** (forced fetch plus shared `standings_cache` upsert, unvalidated `league`/`season` into the URL).
- **PostgREST `.or()` filters** with raw `team`/`status` (`routes/fixtures.js:184,187,562`, `routes/transfers.js:30`).
- **FCM device routes** (mounted at `/`): `/register-fcm-token` and `/app/heartbeat` via `bindDeviceUser` (tokenless accepted unless `DEVICE_ROUTES_REQUIRE_AUTH=true`; signed-out heartbeat always allowed); upsert keyed on `fcm_token`; anonymous `DELETE /unregister-token/:token` and `/stats`.
- **`/auth/*`:** Google/Facebook/Discord, refresh with Supabase carry-over, logout, `PUT /user`, Discord state with PKCE challenge from caller; limiter on `clientIp`.
- **Admin-gated:** `/api/social/*` (except template-backgrounds GET), `/cloudflare`, `/admin/*`, `/admin/tools` (R2 feed-file writes, API-Football proxy), `/notifications*`, `/ops/*`, FCM sends with caller `data`, page-content generation.
- **Internal:** sidecar (`background_url` fetch or local path open, unbounded canvas), encoder (raw `apiFootballId` as R2 key).
- **Workers/scheduler:** campaign scheduler runs regardless of `DISABLE_WORKERS`; stored campaign rows sent as stored.

## 5. Trust boundaries and strongest control
- Internet → admin/cost actions: mount-level gates (new); env-conditional Basic fallback.
- Internet → user data: `requireUser`; owner binding per route (team subscriptions now token-bound).
- Device routes: optional token binding behind a flag.
- Rate-limit keys: last `X-Forwarded-For` hop; correct only behind exactly one appending proxy.
- Server → sidecar/encoder: network placement; encoder token optional.
- CORS with credentials for fixed origins, `*.onde-admin.pages.dev`, `*.lovable.app`, `*.lovableproject.com`.

## 6. Starting paths
`server.js`, `middleware/{auth,ops-admin,client-ip}.js`, `routes/{admin-tools,fcm,notifications,own-auth,standings,fixtures,fixtures-rounds,transfers,videos,trophies,tennis,social,cloudflare,page-content,campaign}.js`, `services/{own-auth,reel,reel-compose,short-video,image-generator,campaigns}.js`, `sql/own-auth/`, `image-generator/`, `reel-encoder/`, `workers/`, `Dockerfile`.

## 7. Prior coverage (run 1, `audits/onde-server/run-1`)
Run 1: 14 confirmed, 15 needs_validation, 0 rejected. Source changed for every confirmed record (fixes), so none is carried as same-source; each area becomes a `prior_confirmed_changed_source` revalidation unit where hunters must check the fix and its bypasses. Prior needs_validation records (N1–N15) are priority input, not suppression keys: N5, N7, N8, N13, N14, N15 and the sidecar caps are unchanged in source. Prior out-of-scope units (`sources/`, `melhores-momentos/`, `scripts/`) stay out of scope. New surfaces: `/admin/tools`, `client-ip`, `bindDeviceUser`, new CORS origins, SQL 03/02 ordering.

## 8. Companion selection
- **WEB-PROTOCOL-AND-AUTH.md:** JWT claim binding, OAuth callback binding, account linking, session invalidation, API-key/Basic scope, forwarded-header trust.
- **RESOURCE-EXHAUSTION-AND-AVAILABILITY.md:** anonymous paid-API work, unbounded downloads and caches.
- **AI-AND-LLM.md:** Anthropic output stored and served publicly.
- **DATA-ISOLATION-AND-LIFECYCLE.md:** FCM token ownership, deleted-user lifecycle, migration defaults.
- **CLOUD-AND-DEPLOYMENT.md:** sidecar/encoder reachability, secret inheritance, container root, R2 object policy.
- **CLIENT-SIDE.md (Credentialed CORS trust only):** the server's credentialed CORS allow-list now includes wildcard third-party hosting patterns.
- **Not selected:** PROTOCOLS-RPC (no brokers), SUPPLY-CHAIN (no CI or release pipeline; build context under CLOUD), MEMORY-SAFETY (no native code), DESKTOP-MOBILE (no app code; audited separately in `audits/app/run-1`).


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
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v5-12-routes-fcm-js-register-fcm-token-anonymo/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v5-12-routes-fcm-js-register-fcm-token-anonymo/artifacts/
- Promotion allowlist: out/check-1.txt .. out/check-5.txt; per-file limit 262144 bytes, cumulative 1048576 bytes.
- Do not modify target source, other agents' directories or any shared run file. Do not install packages. Do not use the network. Never contact deployed endpoints or external/shared services.

## Local execution facility (parent-approved OS-enforced sandbox)
`node_modules` is absent and must not be installed. The parent provides a sandbox runner that enforces every
required control (fresh network namespace with no external route, private mount namespace with the target and
run directory read-only, target-process writes limited to a 64 MiB tmpfs, uid 65534 with no_new_privs, empty
environment from an allowlist, prlimit CPU 60s / AS 2 GiB / NPROC 128 / FSIZE 20 MiB / NOFILE 512, timeout 90s).
It preloads parent-owned stand-ins (/home/user/security-audit-skill/audits/onde-server/run-2/tools/stubs/) for express, @supabase/supabase-js, axios, firebase-admin,
@anthropic-ai/sdk, @aws-sdk/client-s3, cors, dotenv, ffmpeg-static, minimist and jose (jose stand-in = HS256-only
reimplementation with node:crypto; createRemoteJWKSet always fails). Read the stub sources before relying on them.

How to use it:
1. Write a harness ESM file (name matching ^[A-Za-z0-9][A-Za-z0-9._-]*\.mjs$) into YOUR scratch dir.
2. In the harness set any dummy env in process.env BEFORE importing target code, then e.g.
   `await import('/home/user/audit-src/onde-server/server.js'); const app = globalThis.__expressApps[0];`
   `const r = await app.dispatch('DELETE', '/admin/standings/purge/all', { headers: {}, body: {} });`
   `console.log(r.status, JSON.stringify(r.body)); console.log(JSON.stringify(globalThis.__calls));`
   app.listen is a no-op recorder (no socket, no workers). globalThis.__calls records supabase (table + method
   chain), axios, fetch (url + method), s3 (command + input), fcm and anthropic calls. You may shape results with
   globalThis.__supabaseResult = (call) => ({data, error}), globalThis.__fetchResult = (url, opts) => ({status, body}),
   globalThis.__axiosResult = (cfg) => ({status, data}). End with process.exit(0).
   Pure modules can also be imported directly (e.g. services/*.js) and zero-dependency tests run as harnesses.
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-2/tools/sandbox.sh v5-12-routes-fcm-js-register-fcm-token-anonymo <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v5-12-routes-fcm-js-register-fcm-token-anonymo/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Stub notes for run 2: the S3 stand-in also exports HeadBucketCommand; loopback is DOWN in the sandbox network namespace, so no socket tests (use in-process dispatch). Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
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
