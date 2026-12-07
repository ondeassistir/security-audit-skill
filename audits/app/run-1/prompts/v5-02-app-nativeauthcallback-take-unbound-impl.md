You are a fresh, independent `research` record verifier (Phase 5) in a defensive, source-first audit of the ondeassistir/app Android repository at /home/user/audit-src/app (commit 0e3d1440; source-only, no Android SDK or Gradle, nothing executes). You did not hunt this candidate, did not perform its Phase 3 validation, and did not write this record. Check the structured record below against the current source with fresh eyes; do not rely on any hunter write-up.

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
  "fingerprint": "app:NativeAuthCallback.take:unbound-implicit-callback-session-adoption",
  "title": "Any app or web page can sign the device into another account through ondeassistir://callback (login CSRF / session fixation)",
  "description": "MainActivity is exported and has a BROWSABLE VIEW filter for ondeassistir://callback. Any installed app, or any web page through a link or intent, can open that route. PhoneActivity.route passes the URI to NativeAuthCallback.take. If the fragment has a non-empty access_token and refresh_token, take() saves them as the app-wide session in OndeAppPrefs. It checks no state, nonce or PKCE, and nothing records that the app started a sign-in. For type=recovery it writes the session before any check. Otherwise it writes the session at line 61 and only then uses the startedHere flag, which picks the UI outcome but does not gate the write. An attacker signs in to their own Supabase account and puts their own tokens into a callback link. When the victim opens the link, the victim's session is replaced. On the next onResume, graph.refreshSession reloads the store. The session collector sees a new userId and runs SignedInFollowUp.run for it: it sets the shell's Supabase user token, stores the userId, applies consent and registers the device FCM token through onde-server using the injected session. The victim's later favorites, follows, pins, reviews and settings go to the attacker's account, where the attacker can read them. With &type=recovery, route() also adds EXTRA_RECOVERY. PhoneActivity then calls passwordRecoveryReturned, which opens the 'Criar nova senha' sheet for the injected account. The attacker gives up their own refresh token in this attack. The victim's tokens are not disclosed. The account switch is visible in the UI, so a victim who notices it can sign out.",
  "claimed_root_cause": "NativeAuthCallback.take (NativeAuthCallback.kt:52-61) saves StoredSession.fromCallbackFragment to SessionStore whenever the fragment has both tokens. For type=recovery it writes at lines 55-57 with no check. Otherwise it writes at line 61 whether or not takeOAuthStarted returned true; startedHere (line 60) only selects the returned Outcome (line 62). The Supabase browser sign-in uses the implicit flow (AuthApi.authorizeUrl, AuthApi.kt:158-159, no state or code_challenge), so the callback carries nothing the app could check. StoredSession.from only decodes sub and exp without verification (UserSession.kt:427-434). Nothing ties the callback to a sign-in or password reset that this app started.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "app/src/main/AndroidManifest.xml",
      "line": 183,
      "scope": "MainActivity intent-filter (exported=true, line 166)",
      "description": "VIEW + DEFAULT + BROWSABLE filter for scheme ondeassistir, host callback, with no permission. Any app or web page can deliver a caller-chosen URI, fragment included."
    },
    {
      "kind": "propagation",
      "file": "app/src/main/java/tv/ondeassistir/onde/MainActivity.kt",
      "line": 18,
      "scope": "MainActivity.onCreate (also onNewIntent, line 24)",
      "description": "The caller's intent goes to PhoneActivity.route unchanged."
    },
    {
      "kind": "propagation",
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/PhoneActivity.kt",
      "line": 333,
      "scope": "PhoneActivity.route",
      "description": "NativeAuthCallback.take(from, intent?.data) runs on the caller's URI before any other check."
    },
    {
      "kind": "propagation",
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/platform/NativeAuthCallback.kt",
      "line": 53,
      "scope": "NativeAuthCallback.take",
      "description": "StoredSession.fromCallbackFragment builds a session from the fragment's access_token/refresh_token. Its only checks are that both are present and that the JWT's sub and exp decode."
    },
    {
      "kind": "sink",
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/platform/NativeAuthCallback.kt",
      "line": 61,
      "scope": "NativeAuthCallback.take",
      "description": "store.write(session) replaces the app-wide session whether or not this app started a sign-in; startedHere is used only afterwards, at line 62. The type=recovery branch writes even earlier, at line 56, with no check at all."
    }
  ],
  "evidence": [
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/platform/NativeAuthCallback.kt",
      "line": 55,
      "description": "With type=recovery and a parsable session, the session is written and PasswordRecovery is returned, with no started check or binding."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/platform/NativeAuthCallback.kt",
      "line": 60,
      "description": "takeOAuthStarted is checked here, but its result does not gate the store.write on line 61."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/core/session/AuthApi.kt",
      "line": 158,
      "description": "authorizeUrl builds /authorize?provider=..&redirect_to=ondeassistir://callback with no state or code_challenge (implicit flow, per the comment at lines 155-156)."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/core/session/StoredSession.kt",
      "line": 100,
      "description": "fromCallbackFragment needs only non-empty access_token and refresh_token, then calls from(), which only decodes the JWT claims."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt",
      "line": 427,
      "description": "decodeJwtClaims reads sub and exp without verifying the token. A genuine token from the attacker's own account is accepted by design."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/core/session/SessionStore.kt",
      "line": 23,
      "description": "write() overwrites supabase_session and the access token and clears the pending web sign-out, replacing the victim's session."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/PhoneActivity.kt",
      "line": 94,
      "description": "When the session's userId changes, followUp.run(userId, accessToken) runs (line 97). SignedInFollowUp.run sets the shell's Supabase user token, stores the userId, applies consent and registers the FCM token (SignedInFollowUp.kt:26-34) for the injected account."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/AppGraph.kt",
      "line": 365,
      "description": "refreshSession, called from PhoneActivity.onResume (line 169), reloads the stored session and refreshes pins, subscriptions and followed teams and players for the injected account."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/PhoneActivity.kt",
      "line": 216,
      "description": "When EXTRA_RECOVERY is true, graph.session.passwordRecoveryReturned() is called."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt",
      "line": 221,
      "description": "passwordRecoveryReturned reloads the store and sets recovering for whatever session the callback stored, which opens the new-password sheet."
    }
  ],
  "blockers": [
    "Local execution is not available in this run: no Android SDK, emulator, Gradle or Robolectric, and fetching them is prohibited. So the session adoption and the follow-up writes could not be observed on a device, and the confirmed branch needs a bounded local observed result.",
    "Two facts are server-side or deployment facts that are not visible in this repository: whether onde-server /register-fcm-token binds the device token to the JWT subject of the injected session, and which rows Supabase RLS lets the injected account write. These decide the extent of the push-reach and data-redirection impact."
  ],
  "validation_plan": {
    "local": "On an emulator with a debug build and a dummy Supabase project, sign in as dummy user A. Without starting any sign-in, run: adb shell am start -a android.intent.action.VIEW -d 'ondeassistir://callback#access_token=<dummy user B access token>&refresh_token=<B refresh token>&expires_in=3600'. Alternatively, open that link from a test app or a local HTML page. Check four things: OndeAppPrefs supabase_session holds B's sub; the UI shows B signed in; the userId pref is B's; and a favorite added afterwards is stored under B's user_id. Repeat with &type=recovery appended and check that the new-password sheet opens for B. Stop there and do not submit a password. Regression: after the fix, both invocations must leave A's session unchanged and show no recovery sheet.",
    "deployment": "Owner checks: confirm whether onde-server /register-fcm-token stores the device token under the JWT subject of the request, and check RLS on favorites, follows, reviews and preferences for user_id = auth.uid(). Suggested fix: move the Supabase browser sign-in to PKCE (flow_type=pkce with a stored code_verifier exchanged at /token?grant_type=pkce), or at minimum write the callback session only when takeOAuthStarted is true. Handle password recovery through the code-entry path (verifyRecoveryCode) or a PKCE recovery that the app started, and ask the user to confirm before replacing an existing signed-in session with a different sub."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/app/run-1 and were promoted by trusted parent code; you may read them and the harness sources in the named agents' scratch directories, but you must not write there.

```json
[
  {
    "coverage_id": "app%2Fsrc%2Fmain%2FAndroidManifest.xml%23MainActivity%20ondeassistir%3A%2F%2Fcallback::app%2Fsrc%2Fmain%2Fjava%2Ftv%2Fondeassistir%2Fonde%2Fphone%2Fplatform%2FNativeAuthCallback.kt%23take::app%2Fsrc%2Fmain%2Fjava%2Ftv%2Fondeassistir%2Fonde%2Fphone%2Fcore%2Fsession::WEB-PROTOCOL-AND-AUTH.md%23OAuth%2FOIDC%20request%20and%20callback%20binding",
    "surface": "ondeassistir://callback deep link (sign-in and recovery fragments, own_code)",
    "boundary": "NativeAuthCallback.take session adoption",
    "attack_class": "OAuth/OIDC request and callback binding",
    "checks": [
      {
        "agent_id": "a01-callback",
        "reviewed_paths": [
          "app/src/main/AndroidManifest.xml",
          "app/src/main/java/tv/ondeassistir/onde/MainActivity.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/PhoneActivity.kt"
        ],
        "invariant": "Only the app's own browser sign-in may deliver a callback, or the callback route must check that the app started the flow",
        "method": "source",
        "result": "MainActivity is exported and has a BROWSABLE VIEW filter for scheme ondeassistir, host callback (AndroidManifest.xml:164-188). It calls PhoneActivity.route (MainActivity.kt:229/235), which calls NativeAuthCallback.take on intent.data (PhoneActivity.kt:333) before any check. Any installed app or any web page can invoke the callback route.",
        "artifact": null
      },
      {
        "agent_id": "a01-callback",
        "reviewed_paths": [
          "app/src/main/java/tv/ondeassistir/onde/phone/platform/NativeAuthCallback.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/SessionStore.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/StoredSession.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/AuthApi.kt"
        ],
        "invariant": "The callback's session must be adopted only when it answers a pending sign-in this app started, bound by state/nonce or PKCE",
        "method": "source",
        "result": "No binding exists. authorizeUrl (AuthApi.kt:158-159) sends no state and no PKCE challenge (implicit flow). take() writes any fragment session that has a non-empty access_token and refresh_token. For type=recovery it does so before any started check (NativeAuthCallback.kt:55-57). Otherwise it writes the session at line 61 whether or not takeOAuthStarted returned true; startedHere only decides which UI outcome is returned (line 62). StoredSession.from only base64-decodes sub and exp (UserSession.kt:427-434). SessionStore.write replaces the current session and clears the pending web sign-out (SessionStore.kt:23-27).",
        "artifact": null
      },
      {
        "agent_id": "a01-callback",
        "reviewed_paths": [
          "app/src/main/java/tv/ondeassistir/onde/phone/PhoneActivity.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt"
        ],
        "invariant": "The adopted injected session must not be bound to the victim's device-level resources without the user's consent",
        "method": "source",
        "result": "PhoneActivity.onResume calls graph.refreshSession (PhoneActivity.kt:166-169). The session collector then runs followUp.run for a new userId, which covers consent and push-token registration (PhoneActivity.kt:90-97). The device's FCM token and all later writes (favorites, follows, reviews, settings) therefore go to the injected account. With type=recovery, passwordRecoveryReturned (UserSession.kt:229-232) opens the NewPasswordSheet for the injected account.",
        "artifact": null
      },
      {
        "agent_id": "a01-callback",
        "reviewed_paths": [
          "app/src/main/java/tv/ondeassistir/onde/phone/platform/NativeAuthCallback.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/SessionStore.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt"
        ],
        "invariant": "An own_code callback (Discord through onde-server) must be redeemable only with the verifier of a sign-in this app started",
        "method": "source",
        "result": "Holds client-side. redeemOwnCode needs takeOwnVerifier, which is single-use and limited to a 15-minute window (SessionStore.kt:67-73; UserSession.kt:303-305). With no pending sign-in it throws no_pending_sign_in. An injected code from the attacker's own flow is bound to the attacker's code_challenge, so it should fail against the victim's verifier. That depends on onde-server enforcing PKCE, which is a server-side fact outside this unit. An injected own_error or own_code still consumes the started mark (NativeAuthCallback.kt:49), which only cancels a pending sign-in.",
        "artifact": null
      },
      {
        "agent_id": "v3-02-app-nativeauthcallback-take-unbound-impl",
        "reviewed_paths": [
          "app/src/main/AndroidManifest.xml",
          "app/src/main/java/tv/ondeassistir/onde/MainActivity.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/AppGraph.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/PhoneActivity.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/AuthApi.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/SessionStore.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/StoredSession.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/platform/NativeAuthCallback.kt"
        ],
        "invariant": "Phase 3 independent verification of app:NativeAuthCallback.take:unbound-implicit-callback-session-adoption",
        "method": "source",
        "result": "needs_validation: Local execution is not available in this run: no Android SDK, emulator, Gradle or Robolectric, and fetching them is prohibited. So the session adoption and the follow-up writes could not be observed on a device, and the confirmed branch needs a bounded local observed result.; Two facts are server-side or deployment facts that are not visible in this repository: whether onde-server /register-fcm-token binds the device token to the JWT subject of the injected session, and which rows Supabase RLS lets the injected account write. These decide the extent of the push-reach and data-redirection impact.",
        "artifact": null
      }
    ]
  }
]
```

# Architecture facts (architecture.md)

# ondeassistir/app: architecture summary (run 1, commit 0e3d1440, branch ccr-7f0167f1-d4qm1r)

## 1. Product, principals, authority, protected resources
"Onde Assistir" Android app, package `tv.ondeassistir.onde`: a Compose phone app, Glance widgets, an Android TV front end in the same APK, and a standalone Wear OS APK under the same applicationId. It lists sports and films and where to watch them. Users sign in with Google/Facebook (via onde-server `/auth/*`), Discord (onde-server with PKCE), or email (Supabase GoTrue at `login.ondeassistir.tv`, implicit flow redirecting to `ondeassistir://callback`).

Principals and peers:
- **Other apps on the device and web pages** (BROWSABLE): exported `MainActivity` link router (`https://www.ondeassistir.tv/*` App Link, `ondeassistir://callback`, `ondeassistir://open`), exported widget config activity and receivers, launcher activities.
- **FCM sender** (onde-server or anyone holding the Firebase project's send credential): campaign, sport and soccer pushes.
- **Paired Wear node** of the same package/signature: `/onde/mute-match` (phone) and `/onde/match-notification` (watch).
- **Server and database data**: onde-server, PostgREST rows, Remote Config, `app_config` (links, packages, flags, min version).
- **Signed-in user**: own Supabase rows (RLS) and own onde-server routes.
- **Owner/operator**: builds and signs releases locally; Remote Config switches (`native_social_login`, `native_own_auth_v2`, `native_filmes`).

Protected resources: the user's session (access and refresh tokens), account integrity (which account the device is signed into; password change), the user's rows (favorites, lists, reviews, settings, follows), push reach and FCM token binding, the device (intents the app launches, URLs it opens), and the release/signing chain.

## 2. Comparable baseline
supabase-kt/GoTrue native apps and RFC 8252 (OAuth for native apps): PKCE with S256, a claimed https redirect or a custom scheme where the app verifies it started the flow. Here only the Discord path uses PKCE; the Supabase implicit flow delivers tokens in a custom-scheme fragment.

## 3. Stack, build, offline limits
Kotlin, Gradle KTS (AGP 8.13.2, Kotlin 2.1.0), compile/target SDK 36, min 26 (Wear min 30). Firebase (FCM, Crashlytics, Remote Config, Auth), AdMob plus Vungle, Credential Manager, Facebook SDK (`latest.release`), supabase-kt 3.2.2, Ktor 3.0.3, Glance, Coil, androidx.webkit, android-youtube-player. Release: minify plus shrinkResources; `Log.v/d/i` stripped in the phone app only. **No local execution this run:** no Android SDK, no Gradle or Robolectric caches; building would need prohibited network fetches. Review is source-only; committed old AABs can be inspected as zip files.

## 4. Entry surfaces and important paths
- `MainActivity` → `PhoneActivity.route` copies **all** caller extras to the internal intent (`phone/PhoneActivity.kt:332`): `EXTRA_RECOVERY`, `EXTRA_SIGNED_IN`, `EXTRA_OWN_CODE`, campaign `EXTRA_TYPE`/`EXTRA_LINK` → `openExternal` (`ACTION_VIEW`, any scheme).
- `ondeassistir://callback` → `NativeAuthCallback.take` stores any fragment `access_token`/`refresh_token` as the session, even when no sign-in was started; `type=recovery` always stored (`platform/NativeAuthCallback.kt:42-64`).
- FCM `onMessageReceived`: campaign unknown keys become intent extras; links (http/https) opened; image URLs fetched; content forwarded to the watch.
- Wear data layer both directions; watch fetches any image URL with redirects and cleartext.
- Sessions in plaintext SharedPreferences `OndeAppPrefs`; `allowBackup=true` with empty rules; `usesCleartextTraffic=true` on phone and watch.
- PostgREST `or()` strings built from ids/slugs; `isIn` quoting only.
- WebView for Cloudflare Stream (JS on, no WebViewClient); YouTube player library.
- DB-sourced URLs and packages to `openExternal` and the TV/Wear ChannelLaunchers.
- Forced update from `app_config` (fails open); Remote Config auth switches.
- Build: `latest.release` Facebook SDK, wrapper without checksum, committed AABs, Wear release unsigned config, Crashlytics mapping upload.

## 5. Trust boundaries and strongest control
- Other app/web → session: none on the callback (no state/nonce check); PKCE only for own-code.
- Other app → internal screens: non-exported `PhoneActivity`, defeated by extra copying.
- FCM → device actions: Firebase send credential custody (server-side).
- Wear peer → phone: GMS same-signature delivery.
- App → server: TLS by default (no pinning), cleartext allowed.
- Local storage → backup/device transfer: none (empty rules).
- User data: server RLS (only `docs/database/*.sql`, applied state unknown).

## 6. Starting paths
`app/src/main/AndroidManifest.xml`, `MainActivity.kt`, `phone/PhoneActivity.kt`, `phone/platform/{NativeAuthCallback,AndroidPhoneActions,CampaignNotifications,DeviceRoutes,PushTokens,AppHeartbeat,NativeProviderSignIn,StreamVideo,YouTubeVideo}.kt`, `phone/core/session/*`, `phone/core/net/*`, `phone/data/notifications/*`, `MyFirebaseMessagingService.kt`, `WatchMessageListenerService.kt`, `widget/*`, `tv/channels/*`, `wear/src/main/**`, `VersionChecker.kt`, `app/build.gradle.kts`, `wear/build.gradle.kts`, `settings.gradle.kts`, `gradle/`, `res/xml/*`, `docs/database/*.sql` (context).

## 7. Prior coverage
No prior ledger or findings exist for this repository; this is the first run. The backend's run-1/run-2 audits are context only.

## 8. Companion selection
- **DESKTOP-MOBILE-AND-LOCAL-IPC.md:** custom-scheme/App Link callbacks, exported components and extras, Wear data-layer peers, credential storage, account switch/logout/restore, WebView, update path.
- **WEB-PROTOCOL-AND-AUTH.md:** OAuth/OIDC callback binding, session fixation, JWT claim use, password recovery, API-key exposure and unsafe transport.
- **DATA-ISOLATION-AND-LIFECYCLE.md:** backup/export scope, logs as alternate readers, client-supplied owner ids under RLS, stale tokens after sign-out.
- **SUPPLY-CHAIN-AND-RELEASE.md:** dynamic dependency versions, wrapper and build inputs, release signing and committed artifacts.
- **Not selected:** CLIENT-SIDE (no first-party web code; the WebView loads third-party embeds without bridges, covered by DESKTOP-MOBILE webview classes), PROTOCOLS-RPC (no custom protocol; Wear messages under local IPC), CLOUD (no infrastructure in repo), AI (none), MEMORY-SAFETY (no native code), RESOURCE-EXHAUSTION (client-only; unbounded watch image decode covered under the Wear unit).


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

### DESKTOP-MOBILE-AND-LOCAL-IPC.md

## Validation rules (apply before reporting ANY finding here)

1. Name the attacker starting capability, OS/app principal crossed, entry channel, accepted argument or state, and unauthorized operation or disclosure.
2. Confirm OS sandbox, peer credential, signing, entitlement, permission, user-consent, and installer controls that apply. Unknown packaging/runtime facts require `needs_validation`.
3. For webview bridges, cite both navigation/origin control and privileged native sink. For IPC, cite peer authentication and per-resource authorization. For helpers, verify final normalized destination.
4. Keep local tests bounded and use dummy content/accounts. Stop after proving the boundary result; do not extend proof into persistence or broader system modification.
5. Return `confirmed` only with a complete source and local evidence chain. Return `needs_validation` with the exact OS, manifest, signing, ACL, or device-lifecycle fact required.

### WEB-PROTOCOL-AND-AUTH.md

## Validation rules (apply before reporting ANY finding here)

1. Apply a source-visibility gate. Proxy chains, edge cache keys, IdP policy, certificate trust, browser cookie behavior, secrets, and deployed auth modes may be outside the repository. Record a precise `needs_validation` candidate instead of asserting missing infrastructure behavior.
2. For framing and cache findings, name both components and the divergent parse/key. Confirm cross-request, cross-user, or private-response impact with bounded local fixtures.
3. For token, MFA, passkey, account-link, recovery, API-key, and mTLS findings, cite the verification line and missing principal/session/resource/origin/audience/action/assurance binding. Prove the server accepts the invalid transition or credential.
4. For CSRF, name the ambient credential, state-changing route, accepted cross-site request shape, browser cookie policy, and missing effective check. Read-only actions and routes requiring a non-ambient bearer token do not qualify.
5. Verify framework and library defaults. If version or configuration is unknown, use `needs_validation`; do not turn an unverified critical claim into a lower-severity confirmed finding.
6. Return `confirmed` only with a complete source trace and observable unauthorized identity, state, or disclosure. For `needs_validation`, name the missing fact and safe local or owner-observed check that resolves it.

# Your agent identity and execution boundary

- verifier_id: `v5-02-app-nativeauthcallback-take-unbound-impl`
- scratch (only place you may write): /home/user/security-audit-skill/audits/app/run-1/agents/v5-02-app-nativeauthcallback-take-unbound-impl/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/app/run-1/agents/v5-02-app-nativeauthcallback-take-unbound-impl/artifacts/
- Promotion allowlist: out/check-1.txt .. out/check-5.txt; per-file limit 262144 bytes, cumulative 1048576 bytes.
- Do not modify target source, other agents' directories or any shared run file. Do not install packages. Do not use the network. Never contact deployed endpoints or external/shared services.

## Local execution: not available this run
No Android SDK, Gradle caches or Robolectric jars exist on this machine, and fetching them is prohibited. Do not run gradle,
gradlew, java, kotlinc, adb, emulators, or any target code; do not use the network. This is a source-only review.
Every check you report must use method "source" with artifact null (you may read the committed release AABs under app/release/
as zip listings with unzip -l / unzip -p into memory only, which is not target execution; still report them as method "source").
Where a decisive fact needs a running device, the server, Supabase RLS state, Remote Config values, Firebase/Play settings, or
assetlinks.json, record needs_validation with the exact blocker instead of guessing.

If a replacement record cites a local result you produced, name it as agents/v5-02-app-nativeauthcallback-take-unbound-impl/artifacts/out/check-N.txt (the parent promotes it after you return).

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

Final answer: exactly one JSON object with no surrounding prose and no markdown fence — either {"decision":"verified","fingerprint":"app:NativeAuthCallback.take:unbound-implicit-callback-session-adoption"} when every required check passes, or {"decision":"replace","reason":"...","record":{...}} with a complete corrected record. In the reason, state whether the change is material (verdict promotion, root cause, trace, execution input or observed result, demonstrated impact, or severity) or only non-material wording/line corrections. A replacement trace must be a single chain: first entry kind entrypoint, last kind sink, every other entry propagation.
