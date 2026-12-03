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
  "fingerprint": "own-auth/signOut/supabase-refresh-token-not-revoked",
  "title": "/auth/logout answers 204 for a carried-over Supabase refresh token but leaves it usable",
  "description": "POST /auth/refresh accepts a live Supabase Auth refresh token (auth.refresh_tokens) as a session credential and turns it into a 180-day onde-server session. POST /auth/logout takes the same body shape ({refresh_token}), but signOut only calls onde_auth_session_revoke, and that function only updates public.onde_auth_sessions. For a Supabase refresh token nothing matches. The boolean result (false) is thrown away and the route answers 204. auth.refresh_tokens.revoked stays false, so anyone still holding that token, for example a thief who copied it before the user signed out, can later exchange it at /auth/refresh for a new 180-day onde session for the same user. The server behaviour is reproduced locally through the real route and the real SQL. Whether this has any real-world impact depends on whether a shipped client sends a Supabase refresh token to onde's /auth/logout instead of calling Supabase's own /logout, and that client code is not in this repository. The admin panels that are in the repository sign out through supabase.auth.signOut() (GoTrue), which does not reach this path.",
  "claimed_root_cause": "services/own-auth.js signOut (lines 562-565) calls only onde_auth_session_revoke(sha256(token)), which updates only public.onde_auth_sessions rows whose refresh_hash or previous_hash match (sql/own-auth/01_own_auth.sql:245-250). It ignores the false result. Logout has no counterpart to the auth.refresh_tokens credential class that refresh() accepts through onde_auth_session_from_supabase (services/own-auth.js:466-474; sql/own-auth/02_discord_and_supabase_sessions.sql:196-201). Logout therefore does not revoke every refresh credential that /auth/refresh honours.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "routes/own-auth.js",
      "line": 82,
      "scope": "POST /auth/logout",
      "description": "Unauthenticated route: it passes req.body.refresh_token to auth.signOut and answers 204 whenever signOut resolves (handle() at lines 69-70)."
    },
    {
      "kind": "propagation",
      "file": "services/own-auth.js",
      "line": 564,
      "scope": "ownAuth.signOut",
      "description": "Only onde_auth_session_revoke({p_refresh_hash: sha256(token)}) is called. Its boolean result is discarded, so a token that matched nothing still resolves, and the route answers 204."
    },
    {
      "kind": "propagation",
      "file": "sql/own-auth/01_own_auth.sql",
      "line": 247,
      "scope": "onde_auth_session_revoke",
      "description": "The UPDATE matches only public.onde_auth_sessions.refresh_hash and previous_hash. auth.refresh_tokens is never touched, so a Supabase refresh token stays revoked=false."
    },
    {
      "kind": "sink",
      "file": "sql/own-auth/02_discord_and_supabase_sessions.sql",
      "line": 199,
      "scope": "onde_auth_session_from_supabase",
      "description": "A later /auth/refresh (services/own-auth.js:466-474) finds the token by `r.token = p_token and not r.revoked`, then inserts a new onde_auth_sessions row with a 180-day expiry for the same user (lines 227-229)."
    }
  ],
  "evidence": [
    {
      "file": "services/own-auth.js",
      "line": 466,
      "description": "refresh() falls back to onde_auth_session_from_supabase for any token of 255 characters or fewer that is not an onde session, so a Supabase refresh token is a credential that /auth/refresh accepts."
    },
    {
      "file": "sql/own-auth/02_discord_and_supabase_sessions.sql",
      "line": 222,
      "description": "Only the refresh path revokes Supabase tokens (the whole auth.sessions family). Logout has no equivalent."
    },
    {
      "file": "sql/own-auth/02_discord_and_supabase_sessions.sql",
      "line": 167,
      "description": "The design comment says the apps and the website hold Supabase Auth refresh tokens that are carried over through /auth/refresh, so this credential class is expected to reach onde-server."
    },
    {
      "file": "docs/own-auth.md",
      "line": 28,
      "description": "Documents POST /auth/logout {refresh_token} -> 204 as the sign-out endpoint, and line 13 says the plan is to remove Supabase Auth (GoTrue) entirely. After that, onde's /auth/logout would be the only sign-out endpoint for a client still holding a Supabase token."
    },
    {
      "file": "sources/onde-futebol-admin/src/App.jsx",
      "line": 8859,
      "description": "Calibration: the in-repo admin panel (and sources/onde-futebol/admin-panel/src/App.jsx:2614) signs out with supabase.auth.signOut(), which is GoTrue's /logout and revokes the Supabase session. That client does not reach onde's /auth/logout."
    },
    {
      "file": "services/own-auth.js",
      "line": 562,
      "description": "signOut takes only the refresh token and has no access-token or session_id input with which to locate and revoke the Supabase auth.sessions row."
    }
  ],
  "blockers": [
    "Whether the shipped Android app or the website (client code that is not in this repository) ever calls onde-server POST /auth/logout while still holding a Supabase Auth refresh token, instead of Supabase's own /auth/v1/logout or first refreshing through onde's /auth/refresh. The only in-repo clients (the admin panels) use supabase.auth.signOut(), which does not reach this path. Without such a client call, no user's sign-out is actually left incomplete.",
    "Whether Supabase Auth (GoTrue) /logout is still deployed. If it has been removed, as docs/own-auth.md plans, then onde's /auth/logout is the only sign-out endpoint available for a not-yet-migrated Supabase token. This is a deployment fact."
  ],
  "validation_plan": {
    "local": "Reproduced independently by verifier v3-08 (agents/v3-08-own-auth-signout-supabase-refresh-token/artifacts/out/check-1.txt). Setup: real server.js router plus the real sql/own-auth 01 and 02 functions on a throwaway Postgres 16 in the sandbox, seeded with a dummy user, an auth.sessions row and a live 12-character auth.refresh_tokens row. Results: POST /auth/logout {refresh_token: <supabase token>} -> 204, and auth.refresh_tokens.revoked stays f. POST /auth/refresh with the same token -> 200, with a new access token and refresh token for the same user id and an onde session expiring in 180 days. Control: POST /auth/logout with the onde-issued refresh token -> 204, the onde session is revoked, and a later refresh -> 401 invalid_refresh_token. The hunter's check (agents/h07-own-auth/artifacts/out/check-1.txt section C) agrees. No further local step can settle the client-behaviour blocker.",
    "deployment": "Owner check, non-destructive, with a dummy test account only. In the current production Android app and website builds, sign in with a session that still holds a Supabase Auth refresh token (a pre-migration install, or sign in through Supabase Auth), then sign out before any refresh happens. Inspect the client's network log or source to see whether sign-out sends POST https://<onde-server>/auth/logout with that Supabase refresh token, or calls Supabase's /auth/v1/logout. If it calls onde's /auth/logout, query `select revoked from auth.refresh_tokens where token = '<that test token>'` and confirm it stays false. Also confirm whether GoTrue's /auth/v1/logout is still served. A source fix either way: in signOut, when onde_auth_session_revoke returns false and the token is 255 characters or fewer, revoke the matching auth.refresh_tokens row and its auth.sessions family, the same way onde_auth_session_from_supabase does at sql 02:221-225."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-1 and were promoted by trusted parent code; you may read them and the harness sources in the named agents' scratch directories, but you must not write there.

```json
[
  {
    "coverage_id": "routes%2Fown-auth.js%23createOwnAuthRouter::services%2Fown-auth.js%23ownAuth::services%2Fown-auth.js%2Bsql%2Fown-auth::WEB-PROTOCOL-AND-AUTH.md%23JWT%20verification%20and%20claim%20binding",
    "surface": "/auth/* sign-in, refresh, logout, user, code, discord",
    "boundary": "own token issuance, OAuth/OIDC binding, account linking, session revocation",
    "attack_class": "Authentication",
    "checks": [
      {
        "agent_id": "h07-own-auth",
        "reviewed_paths": [
          "services/own-auth.js",
          "middleware/auth.js",
          "middleware/ops-admin.js"
        ],
        "invariant": "Access tokens are accepted only if they are HS256-signed with SUPABASE_JWT_SECRET, carry aud=authenticated and role=authenticated, have a sub, and are unexpired. The state JWT cannot pass as an access token, and an access token cannot pass as state.",
        "method": "source",
        "result": "verifyAccessToken (services/own-auth.js:355-366) pins algorithms ['HS256'], requires audience 'authenticated', sub, and role 'authenticated'. jose enforces exp. The anon and service_role keys are rejected because of role and aud. The state is signed with a key derived by HMAC(secret, 'onde-auth-state-v1') and uses aud 'onde-auth-state' (lines 262-285), so the two token types cannot cross over. Issuer is deliberately not pinned, so Supabase-issued tokens are accepted. Tokens stay valid for up to 1 hour after logout or ban, which matches the GoTrue baseline. requireUser and requireOpsAdmin both use this verifier. No defect.",
        "artifact": null
      },
      {
        "agent_id": "h07-own-auth",
        "reviewed_paths": [
          "services/own-auth.js",
          "routes/own-auth.js"
        ],
        "invariant": "The Google ID token is checked for signature, issuer, audience and sub. The Facebook token is checked against debug_token with the app_id bound and /me with appsecret_proof. The Discord code is exchanged with the fixed redirect_uri. The Discord browser flow binds signed state, an S256 PKCE challenge, an exact-match return target, and a single-use 2-minute code.",
        "method": "source",
        "result": "Google: jwtVerify uses the issuer list and the GOOGLE_CLIENT_IDS audience (line 69). Facebook: is_valid, app_id equality and the /me id must equal debug_token user_id (lines 108, 116). Discord: state is verified with its own key and aud and must match the provider (lines 529-530). returnTarget allows only exact matches (lines 246-253). The code is stored hashed together with its challenge, and onde_auth_code_redeem marks it used atomically with the challenge bound (sql 02:150-153). These controls hold.",
        "artifact": null
      },
      {
        "agent_id": "h07-own-auth",
        "reviewed_paths": [
          "sql/own-auth/01_own_auth.sql",
          "sql/own-auth/02_discord_and_supabase_sessions.sql",
          "services/own-auth.js"
        ],
        "invariant": "Email-based account linking may attach a new provider identity only to an account whose ownership of that email has been verified. Any path that issues a session or token must apply the same lifecycle predicates (deleted_at, banned_until). Logout must revoke every refresh credential that /auth/refresh accepts.",
        "method": "source",
        "result": "onde_auth_sign_in (sql 02:55-61) links a verified-email identity to the oldest auth.users row with that email. It checks deleted_at and is_anonymous but not email_confirmed_at. The new-user branch (sql 02:63-77) stores the provider email in auth.users.email even when p_email_verified is false. GoTrue guards this case with RemoveUnconfirmedIdentities; this code has no equivalent. The existing-identity branch (sql 02:46-53) never checks deleted_at, although the refresh, code-redeem, from_supabase and user_update paths do. onde_auth_session_revoke (sql 01:238-251) only touches onde_auth_sessions, but /auth/refresh also accepts live auth.refresh_tokens rows (services/own-auth.js:466-474).",
        "artifact": null
      },
      {
        "agent_id": "h07-own-auth",
        "reviewed_paths": [
          "routes/own-auth.js",
          "services/own-auth.js",
          "sql/own-auth/01_own_auth.sql",
          "sql/own-auth/02_discord_and_supabase_sessions.sql"
        ],
        "invariant": "End-to-end through the real services/own-auth.js and the real sql/own-auth/01 and 02 functions on an isolated local Postgres 16 (tmpfs data dir, unix socket only, minimal auth.* stand-in schema with GoTrue's unique email index, dummy users only): checks unverified-email pre-registration linking, deleted-user sign-in, logout of a carried-over Supabase token, and the control cases.",
        "method": "local",
        "result": "(A) A Discord sign-in with email victim@example.test and verified:false created a user whose email was stored and email_confirmed_at was null. A later Google sign-in with email_verified:true for the same email returned the same user id. The attacker's next Discord sign-in reached that account, and GET /auth/user listed the victim's Google identity (name 'Victim Person'). The mirror case also linked: a Google token with email_verified=false followed by a verified Discord sign-in. (B) After deleted_at was set, Google sign-in still issued an access token and a refresh token, and verifyAccessToken accepted the access token. Refreshing that session gave 401. (C) signOut with a Supabase refresh token resolved, which the route answers as 204. auth.refresh_tokens.revoked stayed false, and /auth/refresh then exchanged that token for a new 180-day onde session for the same user. (D) Controls held: the 30-second rotation grace worked, reuse after the grace returned 401 and revoked the session, a wrong PKCE verifier and a code replay were refused, a forged state was rejected, and an unlisted redirect_to was rejected.",
        "artifact": "agents/h07-own-auth/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "v3-07-own-auth-onde-auth-sign-in-identity-bran",
        "reviewed_paths": [
          "middleware/auth.js",
          "routes/own-auth.js",
          "services/own-auth.js",
          "sql/own-auth/01_own_auth.sql",
          "sql/own-auth/02_discord_and_supabase_sessions.sql"
        ],
        "invariant": "Phase 3 independent verification of own-auth/onde_auth_sign_in/identity-branch-ignores-deleted_at",
        "method": "source",
        "result": "needs_validation: The account-deletion mechanism used in production is not in this repository: no route, service or SQL here sets deleted_at or deletes users. With GoTrue's admin soft-delete (should_soft_delete), identities.provider_id is obfuscated, and with a hard delete the identities rows are removed by cascade. Either way the identity lookup at sql 02:46-48 would not match, and the flaw could not be reached. The issue is reachable only if deletion sets auth.users.deleted_at (or otherwise marks the account deleted) and leaves the original Google or Facebook identity row intact, for example through the admin panel, a direct SQL update, or a custom job. Which of these is used cannot be determined from source or local observation.; The local behaviour is already observed in the promoted hunter artifact agents/h07-own-auth/artifacts/out/check-1.txt, section B (lines 17-23), on an isolated Postgres 16 with a minimal auth.* stand-in schema. That run cannot show that real GoTrue-managed deletions leave identities in that state.",
        "artifact": null
      },
      {
        "agent_id": "v3-06-own-auth-onde-auth-sign-in-email-link-to",
        "reviewed_paths": [
          "routes/own-auth.js",
          "services/own-auth.js",
          "sql/own-auth/01_own_auth.sql",
          "sql/own-auth/02_discord_and_supabase_sessions.sql"
        ],
        "invariant": "Phase 3 independent verification of own-auth/onde_auth_sign_in/email-link-to-unconfirmed-account",
        "method": "source",
        "result": "confirmed: agents/v3-06-own-auth-onde-auth-sign-in-email-link-to/artifacts/out/check-1.txt. V1: the attacker's Discord sign-in created user e3171314-... with email victim@example.test and email_confirmed_at NULL. V2: the victim's Google sign-in returned the same user id (same as attacker: true), which now has identities discord:910000000000000001 and google:g-victim-9. email_confirmed_at is still NULL after the link. V3: the attacker's next Discord sign-in returned the same user. The attacker's GET /auth/user listed [discord mallory#0, google g-victim-9 'Victim Person'], and the victim's and attacker's access tokens carry the same sub. Controls: a verified->verified link joins the same user (intended). An unverified newcomer for an existing email is refused (database_error), not linked. With the lookup requiring email_confirmed_at and the unverified email not stored, attacker and victim got separate user ids.",
        "artifact": null
      },
      {
        "agent_id": "v3-06-own-auth-onde-auth-sign-in-email-link-to",
        "reviewed_paths": [
          "routes/own-auth.js",
          "services/own-auth.js",
          "sql/own-auth/01_own_auth.sql",
          "sql/own-auth/02_discord_and_supabase_sessions.sql"
        ],
        "invariant": "Phase 3 independent local reproduction for own-auth/onde_auth_sign_in/email-link-to-unconfirmed-account",
        "method": "local",
        "result": "confirmed: agents/v3-06-own-auth-onde-auth-sign-in-email-link-to/artifacts/out/check-1.txt. V1: the attacker's Discord sign-in created user e3171314-... with email victim@example.test and email_confirmed_at NULL. V2: the victim's Google sign-in returned the same user id (same as attacker: true), which now has identities discord:910000000000000001 and google:g-victim-9. email_confirmed_at is still NULL after the link. V3: the attacker's next Discord sign-in returned the same user. The attacker's GET /auth/user listed [discord mallory#0, google g-victim-9 'Victim Person'], and the victim's and attacker's access tokens carry the same sub. Controls: a verified->verified link joins the same user (intended). An unverified newcomer for an existing email is refused (database_error), not linked. With the lookup requiring email_confirmed_at and the unverified email not stored, attacker and victim got separate user ids.",
        "artifact": "agents/v3-06-own-auth-onde-auth-sign-in-email-link-to/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "v3-08-own-auth-signout-supabase-refresh-token",
        "reviewed_paths": [
          "docs/own-auth.md",
          "routes/own-auth.js",
          "services/own-auth.js",
          "sources/onde-futebol-admin/src/App.jsx",
          "sql/own-auth/01_own_auth.sql",
          "sql/own-auth/02_discord_and_supabase_sessions.sql"
        ],
        "invariant": "Phase 3 independent verification of own-auth/signOut/supabase-refresh-token-not-revoked",
        "method": "source",
        "result": "needs_validation: Whether the shipped Android app or the website (client code that is not in this repository) ever calls onde-server POST /auth/logout while still holding a Supabase Auth refresh token, instead of Supabase's own /auth/v1/logout or first refreshing through onde's /auth/refresh. The only in-repo clients (the admin panels) use supabase.auth.signOut(), which does not reach this path. Without such a client call, no user's sign-out is actually left incomplete.; Whether Supabase Auth (GoTrue) /logout is still deployed. If it has been removed, as docs/own-auth.md plans, then onde's /auth/logout is the only sign-out endpoint available for a not-yet-migrated Supabase token. This is a deployment fact.",
        "artifact": null
      },
      {
        "agent_id": "v3-08-own-auth-signout-supabase-refresh-token",
        "reviewed_paths": [
          "docs/own-auth.md",
          "routes/own-auth.js",
          "services/own-auth.js",
          "sources/onde-futebol-admin/src/App.jsx",
          "sql/own-auth/01_own_auth.sql",
          "sql/own-auth/02_discord_and_supabase_sessions.sql"
        ],
        "invariant": "Phase 3 independent local reproduction for own-auth/signOut/supabase-refresh-token-not-revoked",
        "method": "local",
        "result": "needs_validation: Whether the shipped Android app or the website (client code that is not in this repository) ever calls onde-server POST /auth/logout while still holding a Supabase Auth refresh token, instead of Supabase's own /auth/v1/logout or first refreshing through onde's /auth/refresh. The only in-repo clients (the admin panels) use supabase.auth.signOut(), which does not reach this path. Without such a client call, no user's sign-out is actually left incomplete.; Whether Supabase Auth (GoTrue) /logout is still deployed. If it has been removed, as docs/own-auth.md plans, then onde's /auth/logout is the only sign-out endpoint available for a not-yet-migrated Supabase token. This is a deployment fact.",
        "artifact": "agents/v3-08-own-auth-signout-supabase-refresh-token/artifacts/out/check-1.txt"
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

### WEB-PROTOCOL-AND-AUTH.md

## Validation rules (apply before reporting ANY finding here)

1. Apply a source-visibility gate. Proxy chains, edge cache keys, IdP policy, certificate trust, browser cookie behavior, secrets, and deployed auth modes may be outside the repository. Record a precise `needs_validation` candidate instead of asserting missing infrastructure behavior.
2. For framing and cache findings, name both components and the divergent parse/key. Confirm cross-request, cross-user, or private-response impact with bounded local fixtures.
3. For token, MFA, passkey, account-link, recovery, API-key, and mTLS findings, cite the verification line and missing principal/session/resource/origin/audience/action/assurance binding. Prove the server accepts the invalid transition or credential.
4. For CSRF, name the ambient credential, state-changing route, accepted cross-site request shape, browser cookie policy, and missing effective check. Read-only actions and routes requiring a non-ambient bearer token do not qualify.
5. Verify framework and library defaults. If version or configuration is unknown, use `needs_validation`; do not turn an unverified critical claim into a lower-severity confirmed finding.
6. Return `confirmed` only with a complete source trace and observable unauthorized identity, state, or disclosure. For `needs_validation`, name the missing fact and safe local or owner-observed check that resolves it.

# Your agent identity and execution boundary

- verifier_id: `v5-08-own-auth-signout-supabase-refresh-token`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-08-own-auth-signout-supabase-refresh-token/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-08-own-auth-signout-supabase-refresh-token/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-1/tools/sandbox.sh v5-08-own-auth-signout-supabase-refresh-token <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v5-08-own-auth-signout-supabase-refresh-token/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If a replacement record cites a local result you produced, name it as agents/v5-08-own-auth-signout-supabase-refresh-token/artifacts/out/check-N.txt (the parent promotes it after you return).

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

Final answer: exactly one JSON object with no surrounding prose and no markdown fence — either {"decision":"verified","fingerprint":"own-auth/signOut/supabase-refresh-token-not-revoked"} when every required check passes, or {"decision":"replace","reason":"...","record":{...}} with a complete corrected record. In the reason, state whether the change is material (verdict promotion, root cause, trace, execution input or observed result, demonstrated impact, or severity) or only non-material wording/line corrections. A replacement trace must be a single chain: first entry kind entrypoint, last kind sink, every other entry propagation.
