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
  "fingerprint": "app:phone/AppGraph.kt:signOut:fcm-token-not-unbound",
  "title": "Sign-out leaves the device's FCM token bound to the signed-out user",
  "description": "When a user signs out (Perfil → Sair), the app clears only local session state and in-memory rows. It does not call FirebaseMessaging.deleteToken, and it sends onde-server no unregister or unbind request. Nothing in app/src/main does either. While the user was signed in, PushTokens.register sent POST /register-fcm-token {user_id, fcm_token, device_type, language}, which bound this device's token to that user. After sign-out, PushTokens.register sends nothing because DeviceRoutes.post returns null when the body is null. The heartbeat sends only fcm_token, device_type and app_version. On the device, MyFirebaseMessagingService.onMessageReceived shows campaign, sport and soccer pushes without checking whether anyone is signed in. The repository's own docs say sport pushes pick their audience from user_sport_favorites rows by user_id and are sent to the tokens from /register-fcm-token. If onde-server works that way and does not clear the binding on an anonymous heartbeat, the previous user's personal pushes keep arriving on the signed-out device and are visible to whoever uses it next. Examples are bells for followed teams or drivers, sport alerts and per-user campaigns. They show followed teams or fixtures and campaign content, which is low-sensitivity data. The binding changes only if another account later signs in with notifications allowed, because the server upserts on fcm_token according to the hunter. That upsert is not visible in this repository.",
  "claimed_root_cause": "AppGraph.signOut and SessionManager.signOut (UserSession.kt:330-355) clear only local state: the session store, in-memory rows and the analytics logout. No lifecycle step undoes the push-token binding that PushTokens.register created. The app never deletes the Firebase token and never asks onde-server to remove the user_fcm_tokens user binding. The FCM receive path has no client-side check that the user is still signed in.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/ui/profile/ProfileViewModel.kt",
      "line": 171,
      "scope": "ProfileViewModel.signOut",
      "description": "The user taps Sair (ProfileScreen.kt:615), which calls graph.signOut()."
    },
    {
      "kind": "propagation",
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/AppGraph.kt",
      "line": 351,
      "scope": "AppGraph.signOut",
      "description": "Calls session.signOut(), then refreshes the user's in-memory rows with null. There is no push-token step."
    },
    {
      "kind": "propagation",
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt",
      "line": 330,
      "scope": "SessionManager.signOut",
      "description": "Clears the store, sets the session to null, emits AccountEvent.SignedOut and revokes the auth session (own-auth /logout, or GoTrue logout when the access token is still unexpired). Nothing touches the FCM token or user_fcm_tokens."
    },
    {
      "kind": "propagation",
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/platform/PushTokens.kt",
      "line": 30,
      "scope": "PushTokens.register",
      "description": "While the user was signed in, this bound the token to user_id through POST /register-fcm-token. After sign-out, the body lambda returns null for a null userId, so nothing is sent."
    },
    {
      "kind": "propagation",
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/platform/DeviceRoutes.kt",
      "line": 29,
      "scope": "DeviceRoutes.post",
      "description": "A null body returns null before any request is made, so no rebind or unbind is sent."
    },
    {
      "kind": "propagation",
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/platform/AppHeartbeat.kt",
      "line": 56,
      "scope": "AppHeartbeat.onForeground",
      "description": "After sign-out, the heartbeat reports only fcm_token, device_type and app_version, with no bearer token. Whether the server drops the user binding on this anonymous heartbeat is not visible in this repository."
    },
    {
      "kind": "sink",
      "file": "app/src/main/java/tv/ondeassistir/onde/MyFirebaseMessagingService.kt",
      "line": 76,
      "scope": "MyFirebaseMessagingService.onMessageReceived",
      "description": "Shows campaign (line 86), sport (line 98) and soccer pushes without checking session state. Any push still sent to the device token because of the old user binding is displayed on the signed-out device."
    }
  ],
  "evidence": [
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/AppGraph.kt",
      "line": 352,
      "description": "`session.signOut()` is followed only by null refreshes of pins, subscriptions, follows, preferred team, sports favorites, heart teams and the filmes library and lists. No FirebaseMessaging.deleteToken or unregister call exists anywhere in app/src/main: a grep for deleteToken, unregister-token and user_fcm_tokens finds none."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt",
      "line": 332,
      "description": "store.clear() and the auth logout are the only server and storage effects of SessionManager.signOut. There is no push-token cleanup."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/platform/PushTokens.kt",
      "line": 36,
      "description": "The registration body carries user_id with fcm_token, device_type and language, which creates the binding from this user to this device."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/platform/AppHeartbeat.kt",
      "line": 38,
      "description": "user_id is added only when it is non-blank, so a signed-out heartbeat carries only the fcm_token."
    },
    {
      "file": "docs/sports-notifications.md",
      "line": 158,
      "description": "The repository's design doc says sport pushes pick their audience from user_sport_favorites by user_id and are sent to the tokens from /register-fcm-token. This is a doc statement of server design, not server source."
    },
    {
      "file": "docs/campaign-notifications.md",
      "line": 43,
      "description": "Documents that when signed out, token registration sends nothing and the heartbeat goes with no token or user_id. No unbind on sign-out is documented."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/MyFirebaseMessagingService.kt",
      "line": 86,
      "description": "CampaignPush, SportPush and soccer notifications are shown without any session or user check. The only gates are filmesOnly mode and per-kind alert preferences."
    }
  ],
  "blockers": [
    "onde-server source and deployed behaviour are outside this repository. It cannot be observed here whether match bells, sport notifications and per-user campaigns are targeted by user_fcm_tokens.user_id, and whether an anonymous /app/heartbeat with only fcm_token clears or overwrites the user_id binding for that token.",
    "No device, emulator or test FCM project is available to observe whether the previous user's pushes arrive after sign-out. Local execution is prohibited in this run."
  ],
  "validation_plan": {
    "local": "Source-check onde-server's routes/fcm.js (the /register-fcm-token upsert key and any /unregister-token route), the /app/heartbeat handler (whether a body without user_id updates or nulls user_fcm_tokens.user_id for that fcm_token), and the send paths for soccer bells, sport_notification_events and per-user campaigns or journeys. Confirm that they select tokens by user_id and do not re-check session or last-heartbeat ownership.",
    "deployment": "Owner-observed and non-destructive, with a dummy account and a test device. Sign in, allow notifications and follow a test team (or target the dummy user with a test campaign, isTest=true). Confirm the user_fcm_tokens row for the device token carries the dummy user_id. Sign out, bring the app to the foreground so the anonymous heartbeat is sent, then re-inspect that row. Send a user-targeted test campaign or trigger the followed team's bell and record whether it is shown on the signed-out device. Delete the test row afterwards."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/app/run-1 and were promoted by trusted parent code; you may read them and the harness sources in the named agents' scratch directories, but you must not write there.

```json
[
  {
    "coverage_id": "app%2Fsrc%2Fmain%2Fjava%2Ftv%2Fondeassistir%2Fonde%2Fphone%2Fcore%2Fsession%2FUserSession.kt%23signOut::app%2Fsrc%2Fmain%2Fjava%2Ftv%2Fondeassistir%2Fonde%2Fphone%2FAppGraph.kt%23signOut%20cleanup::app%2Fsrc%2Fmain%2Fjava%2Ftv%2Fondeassistir%2Fonde%2Fphone%2Fcore%2Fsession::DESKTOP-MOBILE-AND-LOCAL-IPC.md%23Account%20switch%2C%20logout%2C%20and%20device%20restore%20leakage",
    "surface": "sign-out, account switch, device restore",
    "boundary": "UserSession.signOut, push token and widget/state cleanup",
    "attack_class": "Account switch, logout, and device restore leakage",
    "checks": [
      {
        "agent_id": "a06-signout",
        "reviewed_paths": [
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/SessionStore.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/AuthApi.kt"
        ],
        "invariant": "Sign-out revokes the device's refresh token on the server in every local session state, not only when the access token is still unexpired",
        "method": "source",
        "result": "SessionManager.signOut clears the local store (SessionStore.clear removes supabase_session and supabase_access_token) and then, for Supabase Auth sessions, calls AuthApi.signOut (POST /logout?scope=local) only when stored.expiresAt is after now (UserSession.kt:347). When the access token has expired but a refresh token is held, which is the normal state of an app resumed after more than about an hour, no revocation is sent and the refresh token is not refreshed first. The refresh token stays valid on the server after the user signs out. The onde-server (ownAuth) path always posts the refresh token to /logout. Whether GoTrue refresh tokens outlive the logout depends on deployment settings, so this is needs_validation.",
        "artifact": null
      },
      {
        "agent_id": "a06-signout",
        "reviewed_paths": [
          "app/src/main/java/tv/ondeassistir/onde/phone/AppGraph.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/platform/PushTokens.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/platform/DeviceRoutes.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/platform/AppHeartbeat.kt"
        ],
        "invariant": "Sign-out unbinds the device's FCM token from the signed-out user so that user's personal pushes stop reaching the device",
        "method": "source",
        "result": "AppGraph.signOut (lines 351-359) only calls session.signOut and refreshes the user's in-memory rows with null. Nothing in the app calls FirebaseMessaging.deleteToken or onde-server's DELETE /unregister-token/:token (no reference anywhere in app/src/main). PushTokens.register sends nothing when signed out (DeviceRoutes body gets userId null). AppHeartbeat sends only fcm_token when signed out, and its server-side effect on the user binding is not visible. As a result, the user_fcm_tokens row that binds this device's token to the previous user remains after a plain sign-out. A rebind happens only if another account later signs in with notifications allowed (the server upserts on fcm_token). Server-side targeting is a deployment fact, so this is needs_validation.",
        "artifact": null
      },
      {
        "agent_id": "a06-signout",
        "reviewed_paths": [
          "app/src/main/java/tv/ondeassistir/onde/widget/WidgetUpdater.kt",
          "app/src/main/java/tv/ondeassistir/onde/widget/HeartLive.kt",
          "app/src/main/java/tv/ondeassistir/onde/widget/core/WidgetData.kt",
          "app/src/main/java/tv/ondeassistir/onde/widget/HeartWidgetConfigActivity.kt"
        ],
        "invariant": "Widgets and the heart-team live notification stop showing the previous account's data after sign-out",
        "method": "source",
        "result": "WidgetData.favorites and WidgetData.heart return SIGNED_OUT when session.valid() is null. HeartLive.wanted requires a non-null session, and WidgetUpdater.refreshAll and refreshHeart clear HeartLive when it is not wanted. HeartWidgetConfigActivity shows the preferred team only while signed in. The refresh runs on PhoneActivity onStop (WidgetRefresh.request), so the previous account's widget content is replaced at the next refresh. No finding: these show followed-team schedules only, which is low sensitivity.",
        "artifact": null
      },
      {
        "agent_id": "a06-signout",
        "reviewed_paths": [
          "app/src/main/java/tv/ondeassistir/onde/phone/AppGraph.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt"
        ],
        "invariant": "In-memory user rows and the avatar are dropped at sign-out and re-keyed on account change",
        "method": "source",
        "result": "AppGraph.signOut refreshes pins, subscriptions, followed teams and players, preferred team, sports favorites, heart teams, filmes library and lists with null. The avatar collector clears the avatar when userId becomes null (AppGraph.kt:268-279). Per-user effects in init are keyed by distinctUntilChanged userId. changePassword refuses a session for another userId (UserSession.kt:256). No cross-account leak found here.",
        "artifact": null
      },
      {
        "agent_id": "v3-04-app-phone-appgraph-kt-signout-fcm-token",
        "reviewed_paths": [
          "app/src/main/java/tv/ondeassistir/onde/MyFirebaseMessagingService.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/AppGraph.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/platform/AppHeartbeat.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/platform/DeviceRoutes.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/platform/PushTokens.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/ui/profile/ProfileViewModel.kt",
          "docs/campaign-notifications.md",
          "docs/sports-notifications.md"
        ],
        "invariant": "Phase 3 independent verification of app:phone/AppGraph.kt:signOut:fcm-token-not-unbound",
        "method": "source",
        "result": "needs_validation: onde-server source and deployed behaviour are outside this repository. It cannot be observed here whether match bells, sport notifications and per-user campaigns are targeted by user_fcm_tokens.user_id, and whether an anonymous /app/heartbeat with only fcm_token clears or overwrites the user_id binding for that token.; No device, emulator or test FCM project is available to observe whether the previous user's pushes arrive after sign-out. Local execution is prohibited in this run.",
        "artifact": null
      },
      {
        "agent_id": "v3-05-app-phone-core-session-usersession-kt-se",
        "reviewed_paths": [
          "app/src/main/java/tv/ondeassistir/onde/phone/AppGraph.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/PhoneActivity.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/AuthApi.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/SessionStore.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt"
        ],
        "invariant": "Phase 3 independent verification of app:phone/core/session/UserSession.kt:SessionManager.signOut:expired-access-token-skips-refresh-token-revocation",
        "method": "source",
        "result": "needs_validation: Whether the deployed GoTrue at login.ondeassistir.tv keeps an unrevoked refresh token usable after the client discards it, and for how long, is not in the repository. This depends on the sessions time-box, inactivity timeout, and refresh-token rotation and reuse-interval settings, and it decides whether any concrete post-sign-out access exists.; Local execution is unavailable this run (no Android SDK, Gradle or Robolectric caches, and fetching them is prohibited), so the JVM unit test that would observe signOut's call sequence cannot be run.; No device or emulator is available to observe the real request sequence, or how often the expired-access state is reached at Sair given the onResume renewal and the 30-second renewal tick.",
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

### DATA-ISOLATION-AND-LIFECYCLE.md

## Validation rules (apply before reporting ANY finding here)

1. Name attacker or lower-trust principal, protected data/state, affected owner/tenant, alternate copy or operation, and unauthorized disclosure or mutation.
2. Cite both intended source-of-truth policy and the path that omits or disagrees with it. Confirm another layer does not enforce the same tenant/lifecycle condition.
3. Use local dummy tenants and non-sensitive fixtures to prove cross-scope access or stale lifecycle behavior. Stop at the minimum observable record or operation.
4. If external cache, object storage, replicas, analytics, backup, or retention policy is required, classify `needs_validation` and state the owner-observed check.
5. Return `confirmed` only with complete lineage and concrete boundary impact. Return `needs_validation` with the exact unresolved storage, ACL, invalidation, retention, or restore fact.

### DESKTOP-MOBILE-AND-LOCAL-IPC.md

## Validation rules (apply before reporting ANY finding here)

1. Name the attacker starting capability, OS/app principal crossed, entry channel, accepted argument or state, and unauthorized operation or disclosure.
2. Confirm OS sandbox, peer credential, signing, entitlement, permission, user-consent, and installer controls that apply. Unknown packaging/runtime facts require `needs_validation`.
3. For webview bridges, cite both navigation/origin control and privileged native sink. For IPC, cite peer authentication and per-resource authorization. For helpers, verify final normalized destination.
4. Keep local tests bounded and use dummy content/accounts. Stop after proving the boundary result; do not extend proof into persistence or broader system modification.
5. Return `confirmed` only with a complete source and local evidence chain. Return `needs_validation` with the exact OS, manifest, signing, ACL, or device-lifecycle fact required.

# Your agent identity and execution boundary

- verifier_id: `v5-04-app-phone-appgraph-kt-signout-fcm-token`
- scratch (only place you may write): /home/user/security-audit-skill/audits/app/run-1/agents/v5-04-app-phone-appgraph-kt-signout-fcm-token/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/app/run-1/agents/v5-04-app-phone-appgraph-kt-signout-fcm-token/artifacts/
- Promotion allowlist: out/check-1.txt .. out/check-5.txt; per-file limit 262144 bytes, cumulative 1048576 bytes.
- Do not modify target source, other agents' directories or any shared run file. Do not install packages. Do not use the network. Never contact deployed endpoints or external/shared services.

## Local execution: not available this run
No Android SDK, Gradle caches or Robolectric jars exist on this machine, and fetching them is prohibited. Do not run gradle,
gradlew, java, kotlinc, adb, emulators, or any target code; do not use the network. This is a source-only review.
Every check you report must use method "source" with artifact null (you may read the committed release AABs under app/release/
as zip listings with unzip -l / unzip -p into memory only, which is not target execution; still report them as method "source").
Where a decisive fact needs a running device, the server, Supabase RLS state, Remote Config values, Firebase/Play settings, or
assetlinks.json, record needs_validation with the exact blocker instead of guessing.

If a replacement record cites a local result you produced, name it as agents/v5-04-app-phone-appgraph-kt-signout-fcm-token/artifacts/out/check-N.txt (the parent promotes it after you return).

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

Final answer: exactly one JSON object with no surrounding prose and no markdown fence — either {"decision":"verified","fingerprint":"app:phone/AppGraph.kt:signOut:fcm-token-not-unbound"} when every required check passes, or {"decision":"replace","reason":"...","record":{...}} with a complete corrected record. In the reason, state whether the change is material (verdict promotion, root cause, trace, execution input or observed result, demonstrated impact, or severity) or only non-material wording/line corrections. A replacement trace must be a single chain: first entry kind entrypoint, last kind sink, every other entry propagation.
