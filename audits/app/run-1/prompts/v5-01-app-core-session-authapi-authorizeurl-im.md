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
  "fingerprint": "app/core/session/AuthApi.authorizeUrl:implicit-flow-custom-scheme-token-delivery",
  "title": "Supabase browser sign-in and password-reset links return bearer access and refresh tokens to the unclaimed ondeassistir:// custom scheme without PKCE",
  "description": "The app opens Supabase GoTrue's /authorize page in a Custom Tab with redirect_to=ondeassistir://callback. It does this for Discord whenever native_own_auth_v2 is off, and for Google/Facebook whenever native sign-in is unavailable, refused by the device, or onde-server is unreachable. Both Remote Config switches default to false. The URL has no code_challenge or code_challenge_method, so GoTrue uses the implicit flow and redirects to ondeassistir://callback#access_token=...&refresh_token=.... The 'Esqueci minha senha' request (auth.recover) uses the same custom-scheme redirect, so recovery sessions (type=recovery) are delivered the same way. The custom scheme is not owned by this app, and no verifier ties the returned tokens to the app instance that started the flow. A different installed app that declares a VIEW/BROWSABLE filter for ondeassistir://callback might receive the redirect, either by direct resolution or because the user picks it in a disambiguation chooser. If so, it gets a renewable Supabase session (an access token plus a refresh token) for the victim's account: their favorites, lists, reviews and settings under RLS. A recovery link also lets it set a new password. The app's own Discord path through onde-server uses S256 PKCE on the same scheme, and Pkce.kt says this is so that an intercepted code from another app registered for the same link is useless. The Supabase path has no such protection. Whether interception happens on real devices depends on Android intent resolution with a competing app installed, and on whether the deployed GoTrue allowlist accepts the redirect. Neither can be observed from source.",
  "claimed_root_cause": "AuthApi.authorizeUrl (AuthApi.kt:158-159) and SessionManager.requestPasswordReset (UserSession.kt:215-217, via AuthApi.recover at AuthApi.kt:68-69) build GoTrue requests with redirect_to set to the custom scheme ondeassistir://callback (AuthApi.kt:149). They send no PKCE code_challenge, so GoTrue returns the session as bearer tokens in the redirect fragment, and any app able to receive that URI can use them. The fix is the PKCE flow (code_challenge plus code_challenge_method=s256 on /authorize and /recover, then /token?grant_type=pkce with an app-held verifier) or a verified https App Link redirect.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/ui/auth/ProviderSignIn.kt",
      "line": 33,
      "scope": "signInWithProvider.browser",
      "description": "A provider button in the sign-in sheet calls browser() -> actions.openAuthPage(session.beginOAuth(key)). It does this always for Discord (not in NATIVE_PROVIDERS, line 45), and for Google/Facebook when the native token is Unavailable or onde-server throws OwnAuthUnavailable (fallBack)."
    },
    {
      "kind": "propagation",
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt",
      "line": 295,
      "scope": "SessionManager.beginOAuth",
      "description": "The PKCE own-code branch (line 289) applies only to provider 'discord' when ownAuth is wired and ownSignIn() (NativeUiSwitch.ownAuthV2Enabled) is true. Otherwise it returns AuthApi.authorizeUrl(provider)."
    },
    {
      "kind": "propagation",
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/core/session/AuthApi.kt",
      "line": 159,
      "scope": "AuthApi.authorizeUrl",
      "description": "Builds $BASE/authorize?provider=...&redirect_to=ondeassistir%3A%2F%2Fcallback with no code_challenge or code_challenge_method, which selects GoTrue's implicit flow (session in the fragment)."
    },
    {
      "kind": "propagation",
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/platform/AndroidPhoneActions.kt",
      "line": 163,
      "scope": "AndroidPhoneActions.openAuthPage",
      "description": "Launches the URL in a Custom Tab (falling back to ACTION_VIEW). The final redirect to the custom scheme is handed to Android intent resolution, not to a specific package."
    },
    {
      "kind": "sink",
      "file": "app/src/main/AndroidManifest.xml",
      "line": 187,
      "scope": "MainActivity intent-filter ondeassistir://callback",
      "description": "A plain (non-verifiable) custom-scheme VIEW/BROWSABLE filter. Any other installed app can declare the same filter, and the redirect URI carries access_token and refresh_token in its fragment."
    }
  ],
  "evidence": [
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/core/session/AuthApi.kt",
      "line": 158,
      "description": "authorizeUrl. The KDoc just above (lines 154-157) says 'signInWithOAuth, implicit flow: Supabase sends the browser back to CALLBACK with the session in the fragment'. The URL carries no PKCE parameters, and a grep of AuthApi.kt finds no flow_type, code_challenge or pkce."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/core/session/AuthApi.kt",
      "line": 149,
      "description": "CALLBACK = \"ondeassistir://callback\": a custom scheme, not the verified https App Link (www.ondeassistir.tv) that the manifest also declares."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/core/session/AuthApi.kt",
      "line": 68,
      "description": "recover(email, redirectTo) posts /recover with only redirect_to (no code_challenge), so the reset email link also returns an implicit-flow session."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt",
      "line": 217,
      "description": "requestPasswordReset passes AuthApi.CALLBACK as the recovery redirect, so type=recovery sessions travel the same custom-scheme route."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/core/session/StoredSession.kt",
      "line": 100,
      "description": "fromCallbackFragment needs and keeps both access_token and refresh_token from the fragment, so the delivered credential is a renewable session, not a short-lived token."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/core/session/Pkce.kt",
      "line": 10,
      "description": "The contrasting control on the same scheme: Discord's own-code path uses S256 PKCE so that 'another app that registered the same ondeassistir:// link cannot use an intercepted code'. The Supabase path has no equivalent."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/NativeUiSwitch.kt",
      "line": 102,
      "description": "The Remote Config defaults are native_social_login=false and native_own_auth_v2=false (and the local reads default to false at lines 60 and 75). Unless the console enables them, Google, Facebook and Discord all use the implicit Supabase browser path."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt",
      "line": 420,
      "description": "OWN_BROWSER_PROVIDERS = setOf(\"discord\"): only Discord can ever take the PKCE path. A Google/Facebook browser fallback always uses the implicit flow."
    }
  ],
  "blockers": [
    "No Android device or emulator is available, and local execution is prohibited this run. Whether a second installed app that declares VIEW/BROWSABLE ondeassistir://callback receives the redirect from the Custom Tab cannot be observed from source. It might get it silently, or only when the user picks it in a disambiguation chooser, depending on Android version and browser.",
    "The deployed Supabase GoTrue configuration is not in this repository: whether ondeassistir://callback is on the Auth redirect URL allowlist, and whether the recovery email template links to the implicit verify URL ({{ .ConfirmationURL }}) rather than a token-hash or PKCE form. The flow type for /authorize itself is decided by the client request, and the request here carries no code_challenge.",
    "The Remote Config values actually live in production for native_social_login and native_own_auth_v2 are a deployment fact. They decide how often the implicit path is used in practice (always for password reset, regardless)."
  ],
  "validation_plan": {
    "local": "On a test device or emulator with a debug build of commit 0e3d1440 and a dummy Supabase test account, install a minimal second test app. Its exported activity declares action VIEW, categories DEFAULT and BROWSABLE, and data scheme=ondeassistir host=callback, and it only logs the received URI (no network). With native_own_auth_v2 forced off, start the Discord browser sign-in from the sheet and complete it with a test Discord account. Record on Android 12+ and on an older API: whether the redirect goes to the test app, to MainActivity, or to a chooser, and whether the logged fragment contains access_token and refresh_token. Repeat with Google, forcing the native path Unavailable, and with a password-reset email for the dummy account opened on the device, checking for type=recovery. Do not use any token beyond confirming that it is present. Revoke the test sessions afterwards.",
    "deployment": "The owner confirms in the Supabase dashboard (Authentication > URL Configuration) that ondeassistir://callback is an allowed redirect URL, and checks the recovery email template to see whether it delivers the session in a fragment. The owner also reads the current Remote Config values of native_social_login and native_own_auth_v2 to establish how many sign-ins use the implicit browser path."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/app/run-1 and were promoted by trusted parent code; you may read them and the harness sources in the named agents' scratch directories, but you must not write there.

```json
[
  {
    "coverage_id": "app%2Fsrc%2Fmain%2Fjava%2Ftv%2Fondeassistir%2Fonde%2Fphone%2Fcore%2Fsession%2FOwnAuthApi.kt%3B%20AuthApi.kt::app%2Fsrc%2Fmain%2Fjava%2Ftv%2Fondeassistir%2Fonde%2Fphone%2Fcore%2Fsession%2FUserSession.kt%23renew%2Fadopt::app%2Fsrc%2Fmain%2Fjava%2Ftv%2Fondeassistir%2Fonde%2Fphone%2Fcore%2Fsession::WEB-PROTOCOL-AND-AUTH.md%23JWT%20verification%20and%20claim%20binding",
    "surface": "native and own sign-in flows (Google, Facebook, Discord PKCE, email, refresh, carry-over, fallbacks)",
    "boundary": "OwnAuthApi/AuthApi/UserSession token handling",
    "attack_class": "JWT verification and claim binding",
    "checks": [
      {
        "agent_id": "a07-signin-flows",
        "reviewed_paths": [
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/StoredSession.kt"
        ],
        "invariant": "Client-side JWT handling must not be treated as verification: any decoded claim (sub, exp) must only drive local UI/renewal timing, with the server verifying signature, iss, aud.",
        "method": "source",
        "result": "decodeJwtClaims (UserSession.kt:427-440) decodes sub/exp without verifying and is documented as such; StoredSession.userId (StoredSession.kt:30) uses the unverified sub only to label the session and to name the owner in writes, which server RLS checks against auth.uid(). The app accepts no authority from an unverified claim beyond what the bearer token already carries. Sessions come only from AuthApi/OwnAuthApi responses over https (default ONDE_SERVER_URL https://api.ondeassistir.tv in app/build.gradle.kts:76, Supabase https://login.ondeassistir.tv), or from the callback fragment (owned by the peer callback unit). No app-side JWT-verification failure within this unit.",
        "artifact": null
      },
      {
        "agent_id": "a07-signin-flows",
        "reviewed_paths": [
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/OwnAuthApi.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/AuthApi.kt"
        ],
        "invariant": "Refresh and carry-over must send a refresh token only to the issuer (or the documented carry-over peer), serialize single-use rotation, and must not end a valid session because of an unauthenticated error page.",
        "method": "source",
        "result": "renew() serializes under renewLock (UserSession.kt:121) and rechecks the store after a refusal (142-146). exchange() (158-185) sends ownAuth sessions only to onde-server and Supabase sessions to onde-server's /auth/refresh only when native_own_auth_v2 is on (documented carry-over), falling back to Supabase on OwnAuthUnavailable or a refusal. OwnAuthApi.read (OwnAuthApi.kt:95-104) ends a session only on onde-server's own error codes within 4xx, so a proxy or CDN page cannot sign the user out. Both endpoints are https. Held.",
        "artifact": null
      },
      {
        "agent_id": "a07-signin-flows",
        "reviewed_paths": [
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/SessionStore.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/Pkce.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/OwnAuthApi.kt"
        ],
        "invariant": "Discord own-code sign-in must bind the returned code to a verifier that only this app instance holds (PKCE S256), single use and time-bounded.",
        "method": "source",
        "result": "beginOAuth (UserSession.kt:286-296) creates a 32-byte SecureRandom verifier and its S256 challenge (Pkce.kt). The verifier is stored with a timestamp (SessionStore.kt:622-623) and taken once within 15 minutes (626-632). redeemOwnCode (UserSession.kt:303-312) refuses a code when no verifier is pending. A code injected by another app or page cannot be redeemed without the verifier, provided onde-server binds the code to its challenge (server-side fact; the onde-server audit covers it). The pending verifier is consumed by any incoming own_code, so an injected code cancels a real sign-in in progress; that is availability only (see hardening).",
        "artifact": null
      },
      {
        "agent_id": "a07-signin-flows",
        "reviewed_paths": [
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/AuthApi.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/platform/AndroidPhoneActions.kt",
          "app/src/main/AndroidManifest.xml",
          "app/src/main/java/tv/ondeassistir/onde/phone/ui/auth/ProviderSignIn.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/NativeUiSwitch.kt"
        ],
        "invariant": "Browser-based sign-in and recovery must deliver credentials to the app in a form that only the initiating app can redeem (RFC 8252: PKCE or a claimed https redirect), not as bearer tokens on an unclaimed custom scheme.",
        "method": "source",
        "result": "AuthApi.authorizeUrl (AuthApi.kt:158-159) starts Supabase's implicit flow with redirect_to=ondeassistir://callback and no flow_type=pkce or code_challenge. requestPasswordReset (UserSession.kt:215-217) uses the same custom-scheme redirect. The access_token and refresh_token come back in the fragment of a custom-scheme URI that any installed app can also declare (AndroidManifest.xml:183-188). This path is the default for Discord whenever native_own_auth_v2 is off, and the fallback for Google and Facebook whenever native login is off, unavailable, or onde-server is unreachable (ProviderSignIn.kt:33-61, NativeUiSwitch defaults false). Recorded as a needs_validation candidate because the intent resolution with a competing app installed has to be observed on a device.",
        "artifact": null
      },
      {
        "agent_id": "a07-signin-flows",
        "reviewed_paths": [
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/ui/auth/PasswordReset.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/ui/auth/EmailSignIn.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/platform/NativeProviderSignIn.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/ui/auth/SignInSheet.kt"
        ],
        "invariant": "Password change and recovery must apply to the account currently signed in, and native provider tokens must go only to onde-server.",
        "method": "source",
        "result": "changePassword (UserSession.kt:253-259) re-authenticates with the current password and refuses a different sub (line 256) before updatePassword. updatePassword uses valid() (241) and writes the user back only when the access token is unchanged (243). verifyRecoveryCode adopts only the session that Supabase returns for the email and code the user typed. Native Google and Facebook tokens go only to OwnAuthApi.google/facebook over https. The callback-injected recovery session (type=recovery stored unconditionally) belongs to the peer callback unit. Held within this unit.",
        "artifact": null
      },
      {
        "agent_id": "v3-01-app-core-session-authapi-authorizeurl-im",
        "reviewed_paths": [
          "app/src/main/AndroidManifest.xml",
          "app/src/main/java/tv/ondeassistir/onde/phone/NativeUiSwitch.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/AuthApi.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/Pkce.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/StoredSession.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/platform/AndroidPhoneActions.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/ui/auth/ProviderSignIn.kt"
        ],
        "invariant": "Phase 3 independent verification of app/core/session/AuthApi.authorizeUrl:implicit-flow-custom-scheme-token-delivery",
        "method": "source",
        "result": "needs_validation: No Android device or emulator is available, and local execution is prohibited this run. Whether a second installed app that declares VIEW/BROWSABLE ondeassistir://callback receives the redirect from the Custom Tab cannot be observed from source. It might get it silently, or only when the user picks it in a disambiguation chooser, depending on Android version and browser.; The deployed Supabase GoTrue configuration is not in this repository: whether ondeassistir://callback is on the Auth redirect URL allowlist, and whether the recovery email template links to the implicit verify URL ({{ .ConfirmationURL }}) rather than a token-hash or PKCE form. The flow type for /authorize itself is decided by the client request, and the request here carries no code_challenge.; The Remote Config values actually live in production for native_social_login and native_own_auth_v2 are a deployment fact. They decide how often the implicit path is used in practice (always for password reset, regardless).",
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

### WEB-PROTOCOL-AND-AUTH.md

## Validation rules (apply before reporting ANY finding here)

1. Apply a source-visibility gate. Proxy chains, edge cache keys, IdP policy, certificate trust, browser cookie behavior, secrets, and deployed auth modes may be outside the repository. Record a precise `needs_validation` candidate instead of asserting missing infrastructure behavior.
2. For framing and cache findings, name both components and the divergent parse/key. Confirm cross-request, cross-user, or private-response impact with bounded local fixtures.
3. For token, MFA, passkey, account-link, recovery, API-key, and mTLS findings, cite the verification line and missing principal/session/resource/origin/audience/action/assurance binding. Prove the server accepts the invalid transition or credential.
4. For CSRF, name the ambient credential, state-changing route, accepted cross-site request shape, browser cookie policy, and missing effective check. Read-only actions and routes requiring a non-ambient bearer token do not qualify.
5. Verify framework and library defaults. If version or configuration is unknown, use `needs_validation`; do not turn an unverified critical claim into a lower-severity confirmed finding.
6. Return `confirmed` only with a complete source trace and observable unauthorized identity, state, or disclosure. For `needs_validation`, name the missing fact and safe local or owner-observed check that resolves it.

# Your agent identity and execution boundary

- verifier_id: `v5-01-app-core-session-authapi-authorizeurl-im`
- scratch (only place you may write): /home/user/security-audit-skill/audits/app/run-1/agents/v5-01-app-core-session-authapi-authorizeurl-im/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/app/run-1/agents/v5-01-app-core-session-authapi-authorizeurl-im/artifacts/
- Promotion allowlist: out/check-1.txt .. out/check-5.txt; per-file limit 262144 bytes, cumulative 1048576 bytes.
- Do not modify target source, other agents' directories or any shared run file. Do not install packages. Do not use the network. Never contact deployed endpoints or external/shared services.

## Local execution: not available this run
No Android SDK, Gradle caches or Robolectric jars exist on this machine, and fetching them is prohibited. Do not run gradle,
gradlew, java, kotlinc, adb, emulators, or any target code; do not use the network. This is a source-only review.
Every check you report must use method "source" with artifact null (you may read the committed release AABs under app/release/
as zip listings with unzip -l / unzip -p into memory only, which is not target execution; still report them as method "source").
Where a decisive fact needs a running device, the server, Supabase RLS state, Remote Config values, Firebase/Play settings, or
assetlinks.json, record needs_validation with the exact blocker instead of guessing.

If a replacement record cites a local result you produced, name it as agents/v5-01-app-core-session-authapi-authorizeurl-im/artifacts/out/check-N.txt (the parent promotes it after you return).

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

Final answer: exactly one JSON object with no surrounding prose and no markdown fence — either {"decision":"verified","fingerprint":"app/core/session/AuthApi.authorizeUrl:implicit-flow-custom-scheme-token-delivery"} when every required check passes, or {"decision":"replace","reason":"...","record":{...}} with a complete corrected record. In the reason, state whether the change is material (verdict promotion, root cause, trace, execution input or observed result, demonstrated impact, or severity) or only non-material wording/line corrections. A replacement trace must be a single chain: first entry kind entrypoint, last kind sink, every other entry propagation.
