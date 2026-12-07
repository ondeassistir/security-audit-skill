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
  "fingerprint": "app:PhoneActivity.route:extras-copy:EXTRA_RECOVERY-skips-current-password",
  "title": "Caller-supplied EXTRA_RECOVERY, forwarded by the exported MainActivity, opens the new-password sheet that skips the current-password check",
  "description": "MainActivity is exported, has BROWSABLE VIEW filters for https://www.ondeassistir.tv, ondeassistir://callback and ondeassistir://open, and needs no permission. It calls PhoneActivity.route, which copies every caller extra into the explicit intent for the non-exported PhoneActivity. For an ondeassistir://open or website link, NativeAuthCallback.take returns null, so nothing is overwritten or removed. PhoneActivity.signInReturned treats tv.ondeassistir.onde.phone.extra.RECOVERY=true as proof that a password-reset link came back. It calls SessionManager.passwordRecoveryReturned, which turns recovery mode on whenever any session is stored. PhoneApp then shows NewPasswordSheet(changing=false). That sheet asks only for the new password twice and calls updatePassword, which sends PUT /auth/v1/user {password} with only the stored access token. Perfil's 'Alterar senha' takes a different path: changePassword signs in with the current password and checks the userId first, and it is offered only to accounts where hasPassword is true. Who can exploit this: another installed app can open the sheet without a user gesture, and a web page can open it through a Chrome intent:// URI after a tap. In either case the victim types the password, so neither gains the password by this alone. The real gain is for someone who briefly holds the unlocked, signed-in phone. They can open the sheet, for example by visiting their own page in the phone's browser and tapping an intent:// link. They can then set a password they know without knowing the current one and without access to the reset email, and use it to sign in to the account elsewhere. This holds unless GoTrue requires reauthentication for password updates. For an account that only uses social login, the hidden sheet may even add a password, depending on how GoTrue treats that session.",
  "claimed_root_cause": "PhoneActivity.route (PhoneActivity.kt:332) copies untrusted caller extras into the internal PhoneActivity intent, and a non-callback link removes none of the app's internal control keys. signInReturned (PhoneActivity.kt:216-218) accepts EXTRA_RECOVERY as proof of a verified recovery link without checking that NativeAuthCallback produced it. passwordRecoveryReturned (UserSession.kt:221-223) turns recovery mode on for any existing session, rather than only for the session NativeAuthCallback just stored from a type=recovery fragment.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "app/src/main/AndroidManifest.xml",
      "line": 165,
      "scope": "MainActivity (exported=true, BROWSABLE)",
      "description": "Exported link handler with no permission. Its VIEW filters cover https://www.ondeassistir.tv/*, ondeassistir://callback and ondeassistir://open. Any app (explicit or implicit intent) or a Chrome intent:// URI can supply extras. MainActivity.onCreate/onNewIntent pass the raw intent to PhoneActivity.route."
    },
    {
      "kind": "propagation",
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/PhoneActivity.kt",
      "line": 332,
      "scope": "PhoneActivity.route",
      "description": "intent?.extras?.let(next::putExtras) copies every caller extra, including EXTRA_RECOVERY, into the explicit intent for the non-exported PhoneActivity. For ondeassistir://open/ NativeAuthCallback.take returns null (not a callback), and next is started with the copied extras (lines 347-357)."
    },
    {
      "kind": "propagation",
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/PhoneActivity.kt",
      "line": 217,
      "scope": "PhoneActivity.signInReturned",
      "description": "Called from onCreate (line 120) and onNewIntent (line 179). hasExtra(EXTRA_RECOVERY) with getBooleanExtra == true calls graph.session.passwordRecoveryReturned() with no check of where the extra came from."
    },
    {
      "kind": "propagation",
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt",
      "line": 223,
      "scope": "SessionManager.passwordRecoveryReturned",
      "description": "_recovering.value = _session.value != null: recovery mode turns on for whatever account is already signed in."
    },
    {
      "kind": "propagation",
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/PhoneApp.kt",
      "line": 245,
      "scope": "PhoneApp",
      "description": "recovering == true shows NewPasswordSheet(onDismiss = endPasswordRecovery), with changing left at its default of false."
    },
    {
      "kind": "propagation",
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/ui/auth/PasswordReset.kt",
      "line": 312,
      "scope": "NewPasswordSheet.save",
      "description": "With changing=false, save() checks only the length and the confirmation (lines 297-302) and calls graph.session.updatePassword(password). No current password is asked for or checked."
    },
    {
      "kind": "sink",
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/core/session/AuthApi.kt",
      "line": 85,
      "scope": "AuthApi.updatePassword",
      "description": "PUT $BASE/user with body {password}, authorized only by the stored access token (reached through SessionManager.updatePassword, UserSession.kt:240-242)."
    }
  ],
  "evidence": [
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/PhoneActivity.kt",
      "line": 332,
      "description": "Unfiltered copy of caller extras into the internal intent. Only a NativeAuthCallback outcome (lines 333-343) overwrites a subset of keys, and an open/website link removes nothing."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/PhoneActivity.kt",
      "line": 216,
      "description": "EXTRA_RECOVERY is trusted from the intent. Its only legitimate producer is route() lines 335-336, after NativeAuthCallback.take returns PasswordRecovery."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/platform/NativeAuthCallback.kt",
      "line": 55,
      "description": "A genuine recovery happens only when the callback fragment has type=recovery and a session, which is then stored (line 56). The injected path skips this entirely and reuses the existing session."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt",
      "line": 253,
      "description": "Strongest source-visible control: changePassword signs in with the current password and checks that the userId matches before updatePassword. The recovery path skips it."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/ui/profile/ProfileScreen.kt",
      "line": 359,
      "description": "Perfil offers 'Alterar senha' (changing=true) only when account.hasPassword is true. The injected recovery sheet has no such gate."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt",
      "line": 241,
      "description": "updatePassword needs only a valid stored session (valid()), then calls auth.updatePassword with that access token."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/ui/auth/PasswordReset.kt",
      "line": 298,
      "description": "The current-password requirement applies only when changing=true, and line 308 routes to changePassword only in that case."
    }
  ],
  "blockers": [
    "Deployment fact: whether the production GoTrue at login.ondeassistir.tv enforces reauthentication for password updates (GOTRUE_SECURITY_UPDATE_PASSWORD_REQUIRE_REAUTHENTICATION / the dashboard's 'Secure password change', which needs a nonce for sessions that are not recent). If it is enforced, PUT /user without a nonce is refused, and the impact shrinks to an unprompted UI sheet. This is not visible in the repository.",
    "Deployment fact: whether sessions from Google/Facebook/Discord sign-in through onde-server are GoTrue sessions that PUT /user accepts, and whether GoTrue then adds an email/password login to an account that only uses social login. This decides whether the bypass also reaches accounts that Perfil deliberately hides 'Alterar senha' from.",
    "Runtime fact: there is no device or emulator this run (no Android SDK; execution is prohibited), so it cannot be observed that the merged manifest keeps MainActivity exported with these filters, that the forwarded boolean extra reaches PhoneActivity, and that NewPasswordSheet appears."
  ],
  "validation_plan": {
    "local": "On an emulator with a debug build, sign in with a dummy email/password account (A). Run: adb shell am start -a android.intent.action.VIEW -d 'ondeassistir://open/' --ez tv.ondeassistir.onde.phone.extra.RECOVERY true -n tv.ondeassistir.onde/.MainActivity. Expect the 'Criar nova senha' sheet with no current-password field. Enter a new dummy password and record the HTTP status of PUT /auth/v1/user (against a local GoTrue or a test project, never production). Then confirm that signing in as A with the new password works from a second dummy client. Repeat from a local test page in Chrome with intent://open/#Intent;scheme=ondeassistir;package=tv.ondeassistir.onde;B.tv.ondeassistir.onde.phone.extra.RECOVERY=true;end to confirm the browser path. Repeat with a dummy social-only account to see whether a password gets added. Regression test: after route() stops forwarding caller extras (or strips the internal EXTRA_* keys) and recovery is bound to a session NativeAuthCallback just stored, the same intents must not open the sheet, while a real type=recovery callback still does.",
    "deployment": "The owner checks, without changing it, whether the production Supabase/GoTrue auth config has GOTRUE_SECURITY_UPDATE_PASSWORD_REQUIRE_REAUTHENTICATION (dashboard: Authentication > 'Secure password change') enabled. The owner also confirms whether onde-server's social sign-in issues GoTrue sessions that PUT /user accepts, and whether such a call adds a password to an account that only uses social login."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/app/run-1 and were promoted by trusted parent code; you may read them and the harness sources in the named agents' scratch directories, but you must not write there.

```json
[
  {
    "coverage_id": "app%2Fsrc%2Fmain%2FAndroidManifest.xml%23MainActivity%20%28exported%29::app%2Fsrc%2Fmain%2Fjava%2Ftv%2Fondeassistir%2Fonde%2Fphone%2FPhoneActivity.kt%23route::app%2Fsrc%2Fmain%2Fjava%2Ftv%2Fondeassistir%2Fonde%2Fphone::DESKTOP-MOBILE-AND-LOCAL-IPC.md%23Exported%20service%2C%20activity%2C%20receiver%2C%20or%20provider%20overreach",
    "surface": "exported MainActivity link router extras",
    "boundary": "PhoneActivity.route extra copying into non-exported PhoneActivity",
    "attack_class": "Exported service, activity, receiver, or provider overreach",
    "checks": [
      {
        "agent_id": "a02-router-extras",
        "reviewed_paths": [
          "app/src/main/AndroidManifest.xml",
          "app/src/main/java/tv/ondeassistir/onde/MainActivity.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/PhoneActivity.kt"
        ],
        "invariant": "Internal-only PhoneActivity control extras (RECOVERY, SIGNED_IN, OWN_CODE, SIGN_IN_ERROR, PATH, campaign TYPE/LINK) can only be set by the app itself, not by callers of the exported BROWSABLE MainActivity.",
        "method": "source",
        "result": "Violated. MainActivity (manifest line 165, exported, BROWSABLE filters for https://www.ondeassistir.tv, ondeassistir://callback and ondeassistir://open, no permission) calls PhoneActivity.route, which copies every caller extra into the explicit intent for non-exported PhoneActivity (PhoneActivity.kt:332). Only a NativeAuthCallback outcome overwrites a subset of keys; for an ondeassistir://open or https link nothing is stripped. PhoneActivity then treats those extras as app-originated (signInReturned 215-252, notificationOpened 189-209, pathFrom 320-321). Another app can send them with an explicit or implicit intent. A web page can send string and boolean extras through a Chrome intent:// URI after a user gesture.",
        "artifact": null
      },
      {
        "agent_id": "a02-router-extras",
        "reviewed_paths": [
          "app/src/main/java/tv/ondeassistir/onde/phone/PhoneActivity.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/PhoneApp.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/ui/auth/PasswordReset.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/AuthApi.kt"
        ],
        "invariant": "The 'set a new password without the current one' sheet only opens after a real password-reset link or code. Otherwise a password change goes through Perfil's current-password check.",
        "method": "source",
        "result": "Violated client-side. An injected EXTRA_RECOVERY=true calls passwordRecoveryReturned (PhoneActivity.kt:216-218), which sets recovering=true whenever any session exists (UserSession.kt:221-223). PhoneApp.kt:244-245 then shows NewPasswordSheet with changing=false. Its save() skips the current-password check and calls updatePassword (PasswordReset.kt:298-312), which does PUT /auth/v1/user {password} with only the stored access token (UserSession.kt:240-245, AuthApi.kt:84-88). The normal path, changePassword (UserSession.kt:253-258), re-authenticates with the current password first. Whether GoTrue itself requires reauthentication is a deployment fact.",
        "artifact": null
      },
      {
        "agent_id": "a02-router-extras",
        "reviewed_paths": [
          "app/src/main/java/tv/ondeassistir/onde/phone/PhoneActivity.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/SessionStore.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/platform/NativeAuthCallback.kt"
        ],
        "invariant": "An injected OWN_CODE or SIGNED_IN extra cannot sign the device into another account.",
        "method": "source",
        "result": "Holds in the app. redeemOwnCode requires a pending PKCE verifier from takeOwnVerifier (SessionStore.kt:67-73, single use, time-boxed) and sends it with the code (UserSession.kt:303-312). An attacker's code was issued against the attacker's own challenge, so it only redeems if the server does not bind code to challenge (server fact, out of scope). This adds nothing beyond the ondeassistir://callback?own_code= URL path owned by the peer callback unit. An injected extra does consume the user's pending verifier, cancelling an in-flight Discord sign-in (nuisance only). EXTRA_SIGNED_IN=true only re-reads the existing stored session and emits sign-in analytics (UserSession.kt:318-324); it does not change the account.",
        "artifact": null
      },
      {
        "agent_id": "a02-router-extras",
        "reviewed_paths": [
          "app/src/main/java/tv/ondeassistir/onde/phone/PhoneActivity.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/platform/AndroidPhoneActions.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/platform/CampaignNotifications.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/data/notifications/CampaignPush.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/navigation/Routes.kt"
        ],
        "invariant": "Campaign links opened from a notification tap are limited to the http/https destinations CampaignPush.parse allows, and EXTRA_PATH only reaches native routes.",
        "method": "source",
        "result": "The scheme limit is bypassed but the impact is low. CampaignPush.kt:50 limits External to http(s). An injected CAMPAIGN_TYPE plus CAMPAIGN_LINK reaches openExternal (PhoneActivity.kt:198-199), which sends ACTION_VIEW for any scheme (AndroidPhoneActions.kt:48-69). The implicit intent carries no grant flags, and the caller could send the same VIEW itself, so no new authority is gained. A file:// link would raise FileUriExposedException, which is not caught (self-crash). Campaign analytics can also be spoofed. An injected EXTRA_PATH is handled by the same LinkRouter/openPath as a deep link; a non-native path only opens a Custom Tab, which the caller could open itself.",
        "artifact": null
      },
      {
        "agent_id": "v3-03-app-phoneactivity-route-extras-copy-extr",
        "reviewed_paths": [
          "app/src/main/AndroidManifest.xml",
          "app/src/main/java/tv/ondeassistir/onde/phone/PhoneActivity.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/PhoneApp.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/AuthApi.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/platform/NativeAuthCallback.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/ui/auth/PasswordReset.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/ui/profile/ProfileScreen.kt"
        ],
        "invariant": "Phase 3 independent verification of app:PhoneActivity.route:extras-copy:EXTRA_RECOVERY-skips-current-password",
        "method": "source",
        "result": "needs_validation: Deployment fact: whether the production GoTrue at login.ondeassistir.tv enforces reauthentication for password updates (GOTRUE_SECURITY_UPDATE_PASSWORD_REQUIRE_REAUTHENTICATION / the dashboard's 'Secure password change', which needs a nonce for sessions that are not recent). If it is enforced, PUT /user without a nonce is refused, and the impact shrinks to an unprompted UI sheet. This is not visible in the repository.; Deployment fact: whether sessions from Google/Facebook/Discord sign-in through onde-server are GoTrue sessions that PUT /user accepts, and whether GoTrue then adds an email/password login to an account that only uses social login. This decides whether the bypass also reaches accounts that Perfil deliberately hides 'Alterar senha' from.; Runtime fact: there is no device or emulator this run (no Android SDK; execution is prohibited), so it cannot be observed that the merged manifest keeps MainActivity exported with these filters, that the forwarded boolean extra reaches PhoneActivity, and that NewPasswordSheet appears.",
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

# Your agent identity and execution boundary

- verifier_id: `v5-03-app-phoneactivity-route-extras-copy-extr`
- scratch (only place you may write): /home/user/security-audit-skill/audits/app/run-1/agents/v5-03-app-phoneactivity-route-extras-copy-extr/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/app/run-1/agents/v5-03-app-phoneactivity-route-extras-copy-extr/artifacts/
- Promotion allowlist: out/check-1.txt .. out/check-5.txt; per-file limit 262144 bytes, cumulative 1048576 bytes.
- Do not modify target source, other agents' directories or any shared run file. Do not install packages. Do not use the network. Never contact deployed endpoints or external/shared services.

## Local execution: not available this run
No Android SDK, Gradle caches or Robolectric jars exist on this machine, and fetching them is prohibited. Do not run gradle,
gradlew, java, kotlinc, adb, emulators, or any target code; do not use the network. This is a source-only review.
Every check you report must use method "source" with artifact null (you may read the committed release AABs under app/release/
as zip listings with unzip -l / unzip -p into memory only, which is not target execution; still report them as method "source").
Where a decisive fact needs a running device, the server, Supabase RLS state, Remote Config values, Firebase/Play settings, or
assetlinks.json, record needs_validation with the exact blocker instead of guessing.

If a replacement record cites a local result you produced, name it as agents/v5-03-app-phoneactivity-route-extras-copy-extr/artifacts/out/check-N.txt (the parent promotes it after you return).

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

Final answer: exactly one JSON object with no surrounding prose and no markdown fence — either {"decision":"verified","fingerprint":"app:PhoneActivity.route:extras-copy:EXTRA_RECOVERY-skips-current-password"} when every required check passes, or {"decision":"replace","reason":"...","record":{...}} with a complete corrected record. In the reason, state whether the change is material (verdict promotion, root cause, trace, execution input or observed result, demonstrated impact, or severity) or only non-material wording/line corrections. A replacement trace must be a single chain: first entry kind entrypoint, last kind sink, every other entry propagation.
