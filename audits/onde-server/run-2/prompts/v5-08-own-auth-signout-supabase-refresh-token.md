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

# Final record under review (verdict: needs_validation)

```json
{
  "verdict": "needs_validation",
  "fingerprint": "own-auth/signOut/supabase-refresh-token-not-revoked",
  "title": "/auth/logout answers 204 for a Supabase Auth refresh token that has not been carried over, and leaves it usable at /auth/refresh",
  "description": "POST /auth/logout needs no authentication. It hashes the submitted refresh_token and calls only onde_auth_session_revoke. That function revokes onde_auth_sessions rows whose refresh_hash or previous_hash matches the hash. A Supabase Auth refresh token that was never carried over matches no row. The function returns false, signOut throws that result away, and the route still answers 204. The token's auth.refresh_tokens row keeps revoked=false. Anyone who still holds the token can later POST it to /auth/refresh. refresh() then falls back to onde_auth_session_from_supabase, which accepts any unrevoked auth.refresh_tokens row with a live session and creates a new onde-server session for that user with a 180-day sliding refresh token. Independent route-level reproduction (agents/v3-07-own-auth-signout-supabase-refresh-token/artifacts/out/check-1.txt) used the real server.js routing with the RPC results stubbed. POST /auth/logout with a 12-character token returned 204 and called only rpc:onde_auth_session_revoke. POST /auth/refresh with the same token then returned 200 with an access token, after calling onde_auth_session_refresh and then onde_auth_session_from_supabase with the same token. The SQL that keeps the row usable is read from source (02:208, 01:246). It was not executed here. Run 1's verifier v3-08 ran it on a throwaway Postgres. Real-world impact depends on a client actually sending a Supabase token to onde's /auth/logout. The Android app source checked out locally at /home/user/audit-src/app (commit 0e3d1440) does not do this. UserSession.signOut (app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt:330-357) calls OwnAuthApi.signOut (POST /auth/logout) only when the stored session is marked ownAuth. A Supabase session is marked ownAuth only after onde's /auth/refresh has carried it over (UserSession.kt:177-180), and by then the stored refresh token is an onde token. Every other session goes to GoTrue's /auth/v1/logout?scope=local (AuthApi.kt:101-107). OwnAuthSessionTest.kt:132-136 asserts this split. The in-repo admin panels use supabase.auth.signOut(). The website's sign-out code is not available locally, and neither is whether GoTrue's /logout is still deployed.",
  "claimed_root_cause": "signOut (services/own-auth.js:563-566) calls only onde_auth_session_revoke(sha256(token)) and ignores the boolean it returns. That function (sql/own-auth/01_own_auth.sql:238-251) updates only public.onde_auth_sessions. /auth/refresh honours a second kind of credential: live auth.refresh_tokens rows, through onde_auth_session_from_supabase (services/own-auth.js:467-475; sql/own-auth/02_discord_and_supabase_sessions.sql:184-238). Logout has no revoke counterpart for that kind, so it does not invalidate every credential that refresh accepts.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "routes/own-auth.js",
      "line": 71,
      "scope": "POST /auth/logout",
      "description": "Unauthenticated route. It passes req.body.refresh_token to auth.signOut, and handle() (line 58) answers 204 because the work function returns undefined."
    },
    {
      "kind": "propagation",
      "file": "services/own-auth.js",
      "line": 565,
      "scope": "ownAuth.signOut",
      "description": "Calls only onde_auth_session_revoke with p_refresh_hash = sha256(token). The boolean result is discarded, so a token that matched nothing still resolves."
    },
    {
      "kind": "propagation",
      "file": "sql/own-auth/01_own_auth.sql",
      "line": 246,
      "scope": "onde_auth_session_revoke",
      "description": "Updates only public.onde_auth_sessions rows that match refresh_hash or previous_hash. auth.refresh_tokens is never touched, so a Supabase token stays revoked=false."
    },
    {
      "kind": "propagation",
      "file": "services/own-auth.js",
      "line": 467,
      "scope": "ownAuth.refresh",
      "description": "A later POST /auth/refresh with the same token finds no own session, and because the token is 255 characters or fewer it falls back to onde_auth_session_from_supabase with the raw token."
    },
    {
      "kind": "sink",
      "file": "sql/own-auth/02_discord_and_supabase_sessions.sql",
      "line": 236,
      "scope": "onde_auth_session_from_supabase",
      "description": "The token row is found by r.token = p_token and not r.revoked (line 208), so it still matches after logout. A new onde_auth_sessions row is inserted for the same user, expiring in p_ttl_days (180)."
    }
  ],
  "evidence": [
    {
      "file": "sql/own-auth/02_discord_and_supabase_sessions.sql",
      "line": 208,
      "description": "The carry-over accepts any auth.refresh_tokens row that is not revoked and has a live auth.sessions row. Only this refresh path ever sets revoked=true (lines 231-233). Logout has no equivalent."
    },
    {
      "file": "sql/own-auth/02_discord_and_supabase_sessions.sql",
      "line": 176,
      "description": "Design comment: the apps and the website hold Supabase Auth refresh tokens (12 characters, auth.refresh_tokens) that are carried over through /auth/refresh."
    },
    {
      "file": "docs/own-auth.md",
      "line": 35,
      "description": "Documents that /auth/refresh takes Supabase Auth refresh tokens. Line 28 documents POST /auth/logout {refresh_token} -> 204, and line 13 states the plan to remove GoTrue entirely."
    },
    {
      "file": "docs/own-auth.md",
      "line": 91,
      "description": "Notes that the app still uses Supabase Auth's own endpoints, including /auth/v1/logout, for sessions GoTrue issued. This is the path that today revokes Supabase sessions on sign-out."
    },
    {
      "file": "routes/own-auth.js",
      "line": 58,
      "description": "handle() returns 204 whenever the work function resolves to undefined, so the caller cannot tell a revoked session from a token that matched nothing."
    }
  ],
  "blockers": [
    "Website sign-out behaviour (client code not in either local repository): does the ondeassistir.tv website ever send POST /auth/logout to onde-server with a Supabase Auth refresh token that has not been carried over? The local Android source (/home/user/audit-src/app at 0e3d1440, UserSession.kt:330-357 and OwnAuthSessionTest.kt:132-136) sends only onde-issued or already carried-over tokens to onde's /auth/logout and sends Supabase sessions to GoTrue /auth/v1/logout?scope=local. Whether that local checkout matches the shipped build is also not established.",
    "Deployment fact: is GoTrue's /auth/v1/logout still served for the production database? If GoTrue is removed as docs/own-auth.md plans, the app's Supabase-session sign-out fails silently (UserSession.kt:348-355). That would be a related gap in the client, not this server root cause, and onde's /auth/logout would be the only server sign-out left for such tokens."
  ],
  "validation_plan": {
    "local": "Done: agents/v3-07-own-auth-signout-supabase-refresh-token/artifacts/out/check-1.txt (sandbox, server.js in-process dispatch, RPC results stubbed: revoke=false, own refresh=null, carry-over=dummy session). POST /auth/logout {refresh_token:'abcDEF123xyz'} returned 204, and the only RPC was onde_auth_session_revoke. POST /auth/refresh with the same token returned 200 with an access token for the dummy user, after onde_auth_session_refresh and then onde_auth_session_from_supabase(p_token = the same token). Run 1's v3-08 reproduced the SQL half on a throwaway Postgres: revoked stayed f and refresh returned 200. A Postgres server is not available in this sandbox (only the psql client is), so it was not re-run. Optional repeat with a disposable Postgres 16: apply 01, 03 and 02 plus minimal auth.users, auth.sessions and auth.refresh_tokens stubs, seed a dummy user and a live 12-character token, run select public.onde_auth_session_revoke(encode(sha256('<tok>'),'hex')) and then select public.onde_auth_session_from_supabase('<tok>', ...), and confirm the second call returns a session_id. No local step can settle the client blocker.",
    "deployment": "Owner check, non-destructive, with a dummy test account only. (1) Review the production website's sign-out code, or watch its network log, for a session that still holds a Supabase Auth refresh token. Does sign-out call POST https://<onde-server>/auth/logout with that token, or Supabase's /auth/v1/logout? (2) Confirm the shipped Android build matches the local UserSession.signOut logic. (3) Confirm whether GoTrue /auth/v1/logout is still served. If (1) shows onde's /auth/logout receiving a Supabase token, run select revoked from auth.refresh_tokens where token = '<test token>' after sign-out and expect false. Source fix: in signOut, when onde_auth_session_revoke returns false and the token is 255 characters or fewer, call a new service-role-only SQL function that marks the matching auth.refresh_tokens row and every token in its auth.sessions family revoked, mirroring 02:230-234."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-2 and were promoted by trusted parent code; you may read them and the harness sources in the named agents' scratch directories, but you must not write there.

```json
[
  {
    "coverage_id": "routes%2Fown-auth.js%23createOwnAuthRouter::services%2Fown-auth.js%23ownAuth::services%2Fown-auth.js%2Bsql%2Fown-auth::WEB-PROTOCOL-AND-AUTH.md%23JWT%20verification%20and%20claim%20binding",
    "surface": "/auth/* sign-in, refresh, logout, user, code, discord",
    "boundary": "own token issuance, OAuth/OIDC binding, account linking, session revocation",
    "attack_class": "Authentication",
    "checks": [
      {
        "agent_id": "s08-own-auth",
        "reviewed_paths": [
          "services/own-auth.js",
          "middleware/auth.js",
          "middleware/ops-admin.js"
        ],
        "invariant": "Access tokens are accepted only with a valid HS256 signature from the server-pinned secret, aud=authenticated, role=authenticated, a sub claim and an unexpired exp. Google ID tokens are checked for issuer, audience and signature through JWKS. Facebook tokens must have app_id equal to our app and me.id equal to debug user_id. Discord codes are exchanged with the client secret and the fixed redirect_uri.",
        "method": "source",
        "result": "verifyAccessToken (services/own-auth.js:355-366) pins algorithms ['HS256'] and the audience, and checks role and sub. jose checks exp by default. There is no iss check, but only Supabase/GoTrue tokens use this secret with aud=authenticated, and anon and service_role tokens fail the role check. The state JWT uses a derived key (stateKey, lines 282-285) with its own audience, so it cannot pass as an access token. verifyGoogle (63-93) passes issuer and audience to jwtVerify with the remote JWKS and honours email_verified. verifyFacebook (96-139) binds app_id and user_id. verifyDiscord sets emailVerified only when me.verified===true. requireOpsAdmin binds admin rights to claims.sub through the admin_users table. Nothing in source accepts an invalid token or a token for another service.",
        "artifact": null
      },
      {
        "agent_id": "s08-own-auth",
        "reviewed_paths": [
          "sql/own-auth/03_sign_in_hardening.sql",
          "sql/own-auth/02_discord_and_supabase_sessions.sql"
        ],
        "invariant": "Revalidation of run-1 confirmed own-auth/onde_auth_sign_in/email-link-to-unconfirmed-account and needs_validation own-auth/onde_auth_sign_in/identity-branch-ignores-deleted_at.",
        "method": "source",
        "result": "Closed in the current SQL definitions. Email linking now requires p_email_verified and u.email_confirmed_at is not null (03:51-58, 02:58-65). A new user keeps the email only when it is verified and no other account holds it (03:62-66, 02:69-73). The identity branch raises user_deleted when deleted_at is set (03:42-46, 02:49-53). Code redeem (02:166-169), own refresh (01:226-232) and Supabase carry-over (02:226-229) all refuse deleted and banned users. The banned check after a link raises and rolls back the whole RPC. One residual dependency is recorded under hardening: the fix holds only while GoTrue email signups need confirmation. A separate needs_validation records the risk that re-running SQL 01 reinstates the old function.",
        "artifact": null
      },
      {
        "agent_id": "s08-own-auth",
        "reviewed_paths": [
          "services/own-auth.js",
          "sql/own-auth/02_discord_and_supabase_sessions.sql",
          "routes/own-auth.js"
        ],
        "invariant": "Discord browser flow: state is signed and bound to provider, challenge and an allow-listed return target. The one-time code can be redeemed only once, before expiry, with a verifier matching the challenge.",
        "method": "source",
        "result": "Current source enforces this. readState verifies the HS256 derived key and the audience, and checks claims.p===provider. returnTarget accepts only 'app' or an exact OWN_AUTH_WEB_REDIRECTS entry. onde_auth_code_redeem matches code_hash and challenge with used_at null and expires_at > now (02:159-162). CHALLENGE and VERIFIER regexes are enforced. Login-CSRF in either direction fails, because the victim's client holds a different verifier. One residual issue is a hardening note: the state is not bound to the starting client and the flow uses prompt=none, so a co-resident app that claims ondeassistir:// can start its own flow.",
        "artifact": null
      },
      {
        "agent_id": "s08-own-auth",
        "reviewed_paths": [
          "services/own-auth.js",
          "routes/own-auth.js",
          "sql/own-auth/01_own_auth.sql",
          "sql/own-auth/02_discord_and_supabase_sessions.sql",
          "server.js"
        ],
        "invariant": "Revalidation of run-1 needs_validation own-auth/signOut/supabase-refresh-token-not-revoked: POST /auth/logout must revoke whatever refresh credential /auth/refresh would accept.",
        "method": "local",
        "result": "Still open. signOut calls only onde_auth_session_revoke(sha256(token)), which matches refresh_hash or previous_hash of own sessions only (01:238-251), and ignores the boolean result. The route answers 204. In-process dispatch of POST /auth/logout with a 12-character Supabase-style token returned status 204. The only RPC recorded was onde_auth_session_revoke. The same token passed to auth.refresh afterwards still reaches onde_auth_session_from_supabase, which converts any unrevoked auth.refresh_tokens row (02:205-238).",
        "artifact": "agents/s08-own-auth/artifacts/out/check-2.txt"
      },
      {
        "agent_id": "s08-own-auth",
        "reviewed_paths": [
          "services/own-auth.js",
          "sql/own-auth/02_discord_and_supabase_sessions.sql",
          "sql/own-auth/01_own_auth.sql"
        ],
        "invariant": "Claims in a minted access token (is_anonymous, amr, aal) must reflect the account and how it authenticated, including sessions carried over from Supabase.",
        "method": "local",
        "result": "signAccessToken hard-codes is_anonymous:false, aal:'aal1' and amr method 'oauth' (services/own-auth.js:336-339). The harness used a fake rpc whose Supabase carry-over returned a user with is_anonymous:true. The token from auth.refresh carried is_anonymous=false and amr=oauth, with aud and role both 'authenticated'. The SQL carry-over (02:205-238) does not exclude anonymous users. The same harness showed signOut issuing only the own-session revoke RPC.",
        "artifact": "agents/s08-own-auth/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "s08-own-auth",
        "reviewed_paths": [
          "sql/own-auth/01_own_auth.sql",
          "sql/own-auth/02_discord_and_supabase_sessions.sql",
          "docs/own-auth.md"
        ],
        "invariant": "SQL apply order 01, then 03, then 02 must not let a later documented step reinstate the pre-hardening onde_auth_sign_in.",
        "method": "source",
        "result": "01_own_auth.sql:11-12 says to run it 'again on the self-hosted database after the move'. Its CREATE OR REPLACE onde_auth_sign_in (01:84-170) has no email_confirmed_at check, no deleted_at refusal in the identity branch, and stores unverified emails on new users. 02's UNDO note (02:282-283) warns that running 01 drops 03's protections. docs/own-auth.md says production has 01 and 03 and that 'the SQL is in the dump'. Source alone does not show which definition is live after the database move.",
        "artifact": null
      },
      {
        "agent_id": "v3-06-own-auth-signaccesstoken-is-anonymous-cl",
        "reviewed_paths": [
          "routes/own-auth.js",
          "services/own-auth.js",
          "sql/own-auth/01_own_auth.sql",
          "sql/own-auth/02_discord_and_supabase_sessions.sql"
        ],
        "invariant": "Phase 3 independent verification of own-auth/signAccessToken/is_anonymous-claim-hardcoded-false",
        "method": "source",
        "result": "needs_validation: Whether anonymous sign-ins are enabled for the project's Supabase Auth (GoTrue configuration, not in this repository). If they are disabled, no anonymous auth.refresh_tokens rows can exist and the carry-over cannot produce the mismatch.; Whether any RLS policy, Storage policy or other consumer of user JWTs uses the is_anonymous claim (or amr) to restrict anonymous users. No such policy is in the in-scope source, and onde-server's own routes use the service-role client and never read the claim. Without such a consumer, the wrong claim crosses no boundary.",
        "artifact": null
      },
      {
        "agent_id": "v3-06-own-auth-signaccesstoken-is-anonymous-cl",
        "reviewed_paths": [
          "routes/own-auth.js",
          "services/own-auth.js",
          "sql/own-auth/01_own_auth.sql",
          "sql/own-auth/02_discord_and_supabase_sessions.sql"
        ],
        "invariant": "Phase 3 independent local reproduction for own-auth/signAccessToken/is_anonymous-claim-hardcoded-false",
        "method": "local",
        "result": "needs_validation: Whether anonymous sign-ins are enabled for the project's Supabase Auth (GoTrue configuration, not in this repository). If they are disabled, no anonymous auth.refresh_tokens rows can exist and the carry-over cannot produce the mismatch.; Whether any RLS policy, Storage policy or other consumer of user JWTs uses the is_anonymous claim (or amr) to restrict anonymous users. No such policy is in the in-scope source, and onde-server's own routes use the service-role client and never read the claim. Without such a consumer, the wrong claim crosses no boundary.",
        "artifact": "agents/v3-06-own-auth-signaccesstoken-is-anonymous-cl/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "v3-08-own-auth-sql-01-rerun-reverts-sign-in-ha",
        "reviewed_paths": [
          "docs/own-auth.md",
          "routes/own-auth.js",
          "services/own-auth.js",
          "sql/own-auth/01_own_auth.sql",
          "sql/own-auth/02_discord_and_supabase_sessions.sql",
          "sql/own-auth/03_sign_in_hardening.sql"
        ],
        "invariant": "Phase 3 independent verification of own-auth/sql-01/rerun-reverts-sign-in-hardening",
        "method": "source",
        "result": "needs_validation: Deployment state is not visible in source. It is unknown which onde_auth_sign_in definition is live on each database the server uses, in particular on the self-hosted database after the planned move, and whether an operator has re-applied, or will re-apply, 01_own_auth.sql there after 03 and 02.; The exploit path also depends on a deployment fact: whether the target database holds, or can still get, accounts with email_confirmed_at null. That would happen if GoTrue email signup without confirmation is enabled, or if the dump contains existing unconfirmed accounts.; The local reproduction needs the SQL files to run against a disposable Postgres. The approved sandbox runner (tools/sandbox.sh) runs only Node harnesses. A Postgres 16 install exists on the host, but running target SQL outside the approved runner is forbidden, so this verifier made no local observation.",
        "artifact": null
      },
      {
        "agent_id": "v3-07-own-auth-signout-supabase-refresh-token",
        "reviewed_paths": [
          "docs/own-auth.md",
          "routes/own-auth.js",
          "services/own-auth.js",
          "sql/own-auth/01_own_auth.sql",
          "sql/own-auth/02_discord_and_supabase_sessions.sql"
        ],
        "invariant": "Phase 3 independent verification of own-auth/signOut/supabase-refresh-token-not-revoked",
        "method": "source",
        "result": "needs_validation: Website sign-out behaviour (client code not in either local repository): does the ondeassistir.tv website ever send POST /auth/logout to onde-server with a Supabase Auth refresh token that has not been carried over? The local Android source (/home/user/audit-src/app at 0e3d1440, UserSession.kt:330-357 and OwnAuthSessionTest.kt:132-136) sends only onde-issued or already carried-over tokens to onde's /auth/logout and sends Supabase sessions to GoTrue /auth/v1/logout?scope=local. Whether that local checkout matches the shipped build is also not established.; Deployment fact: is GoTrue's /auth/v1/logout still served for the production database? If GoTrue is removed as docs/own-auth.md plans, the app's Supabase-session sign-out fails silently (UserSession.kt:348-355). That would be a related gap in the client, not this server root cause, and onde's /auth/logout would be the only server sign-out left for such tokens.",
        "artifact": null
      },
      {
        "agent_id": "v3-07-own-auth-signout-supabase-refresh-token",
        "reviewed_paths": [
          "docs/own-auth.md",
          "routes/own-auth.js",
          "services/own-auth.js",
          "sql/own-auth/01_own_auth.sql",
          "sql/own-auth/02_discord_and_supabase_sessions.sql"
        ],
        "invariant": "Phase 3 independent local reproduction for own-auth/signOut/supabase-refresh-token-not-revoked",
        "method": "local",
        "result": "needs_validation: Website sign-out behaviour (client code not in either local repository): does the ondeassistir.tv website ever send POST /auth/logout to onde-server with a Supabase Auth refresh token that has not been carried over? The local Android source (/home/user/audit-src/app at 0e3d1440, UserSession.kt:330-357 and OwnAuthSessionTest.kt:132-136) sends only onde-issued or already carried-over tokens to onde's /auth/logout and sends Supabase sessions to GoTrue /auth/v1/logout?scope=local. Whether that local checkout matches the shipped build is also not established.; Deployment fact: is GoTrue's /auth/v1/logout still served for the production database? If GoTrue is removed as docs/own-auth.md plans, the app's Supabase-session sign-out fails silently (UserSession.kt:348-355). That would be a related gap in the client, not this server root cause, and onde's /auth/logout would be the only server sign-out left for such tokens.",
        "artifact": "agents/v3-07-own-auth-signout-supabase-refresh-token/artifacts/out/check-1.txt"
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
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v5-08-own-auth-signout-supabase-refresh-token/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v5-08-own-auth-signout-supabase-refresh-token/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-2/tools/sandbox.sh v5-08-own-auth-signout-supabase-refresh-token <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v5-08-own-auth-signout-supabase-refresh-token/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Stub notes for run 2: the S3 stand-in also exports HeadBucketCommand; loopback is DOWN in the sandbox network namespace, so no socket tests (use in-process dispatch). Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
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
