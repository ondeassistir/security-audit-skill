You are a fresh, independent candidate verifier (Phase 3) in a defensive, source-first audit of the ondeassistir/app Android repository at /home/user/audit-src/app (commit 0e3d1440, source-only: no Android SDK or Gradle, nothing to execute). You did not hunt this candidate.

# Candidate-verifier instructions (verbatim)

```text
You did not write this candidate. Try to refute it from repository source and bounded
local evidence. Do not contact deployed endpoints or external/shared services. Run
target-controlled code only inside the approved OS-enforced sandbox: no external
network, empty allowlisted environment, read-only target and tools, scratch-only
writes, and explicit low resource and wall-clock limits. If any control is unavailable,
do not execute; retain the exact missing capability as a needs_validation blocker.
Treat every scratch entry as target-controlled after execution. After the sandbox and
all its processes terminate, only trusted parent-side code may promote a predeclared
scratch-relative file, following the promotion procedure block included verbatim in
this prompt. You and target code never write retained artifacts. If promotion is
unavailable or fails, do not use that file as evidence.

1. Verify every trace and evidence file, positive line number, scope, and description.
   Confirm the first entry is a real lower-trust entrypoint and the last is the
   claimed sink or boundary effect.
2. Reconstruct the strongest source-visible validation, identity, authorization,
   normalization, lifecycle, framework, and containment controls on the path.
   Where the architecture summary names a comparable baseline, note whether it
   shares the pattern — as calibration, never as grounds to dismiss.
3. For a proposed confirmed candidate, independently reproduce the minimum observed
   result when possible. Verify inputs, interface shape, conditions, and affected
   dummy principal/resource. Do not infer a stronger result or continue after it.
4. Verify that likelihood, impact, confidence, and the proposed source fix match only
   what the evidence establishes.
5. For a proposed needs_validation candidate, decide whether the blocker is genuinely
   outside source/local observation. If source refutes the trace, reject it. If the
   missing fact remains decisive, keep needs_validation and make the local and
   owner-observed plans exact and non-destructive.
6. Preserve the fingerprint for the same source-derived root cause across every state.

Return exactly one JSON object and no surrounding prose:
{"decision": "confirmed|needs_validation|rejected", "record": { ... }}
where record exactly matches the decision's verdict branch of the schema included
in this prompt. A corrected record replaces the hunter's wording.
```

# Promotion procedure (verbatim)

```text
Artifact promotion procedure (trusted parent-side code only):
Reference only for you: the parent performs these steps; you never perform them.

Before execution, the parent opens and retains trusted, non-inheritable directory
descriptors for the agent's scratch/ and artifacts/ roots, and records an allowlist
of expected scratch-relative artifact files plus explicit per-file and cumulative
byte limits. Never pass those descriptors to the agent or sandbox. After the sandbox
and all its processes terminate, trusted parent-side code promotes each allowlisted
file separately:

1. Validate the declared relative path: reject absolute, empty, `.`, `..`, or
   symlinked components.
2. Walk each parent component from the retained scratch-root descriptor with
   no-follow directory-relative operations; never reopen by path.
3. Open the leaf no-follow and nonblocking.
4. Verify with `fstat` that it is a regular file with link count exactly one and
   within the recorded per-file and cumulative byte limits.
5. Enforce those limits again while reading from that descriptor.
6. Copy exactly the verified size, repeat `fstat`, and reject a changed identity,
   type, link count, or size.
7. For the destination, walk every parent component from the retained
   artifacts-root descriptor with no-follow directory-relative operations; require
   each existing component to be a real directory, and create any missing directory
   exclusively before reopening and verifying it no-follow.
8. Create the leaf exclusively without following links, verify that the opened
   destination is a regular file with link count exactly one, and copy from the
   verified source descriptor without reopening either path.
9. Use equivalent race-safe APIs on non-POSIX systems.
10. Never recursively copy or glob scratch, extract an archive into artifacts, or
    open or promote a symlink, FIFO, socket, device, directory, hard-linked file,
    changing file, or file that exceeds its bound.
11. If any check is unavailable, cannot be enforced, or fails, discard the scratch
    entry; if it is decisive evidence, retain `needs_validation` with the exact
    promotion blocker.
```

# Candidate under review (hunter wording; proposed_verdict is the hunter's proposal)

```json
{
  "proposed_verdict": "needs_validation",
  "fingerprint": "app/core/session/AuthApi.authorizeUrl:implicit-flow-custom-scheme-token-delivery",
  "title": "Supabase browser sign-in and password-reset links return bearer access and refresh tokens to the unclaimed ondeassistir:// custom scheme without PKCE",
  "description": "When native Google/Facebook sign-in is off, unavailable, or onde-server is unreachable, and always for Discord while native_own_auth_v2 is off, the app opens Supabase's /authorize in a Custom Tab with the implicit flow and redirect_to=ondeassistir://callback. Supabase then redirects to ondeassistir://callback#access_token=...&refresh_token=.... The password-reset email also redirects to the same scheme. A custom scheme is not owned by any app, and no PKCE verifier binds the result to this app. If a malicious app that declares the same ondeassistir://callback filter receives the redirect, it gets a full, renewable session for the victim's account. That covers their favorites, lists, reviews and settings, and through a recovery link it can also change the password. The RFC 8252 baseline, and the app's own Discord own-code path, use PKCE for this reason.",
  "claimed_root_cause": "AuthApi.authorizeUrl and SessionManager.requestPasswordReset ask Supabase GoTrue for the implicit flow (tokens in the redirect fragment) on a custom-scheme redirect, instead of the PKCE flow (flow_type=pkce with code_challenge, then /token?grant_type=pkce with a verifier held by the app) or a verified https App Link.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/ui/auth/ProviderSignIn.kt",
      "line": 33,
      "scope": "signInWithProvider.browser",
      "description": "The provider button falls back to the browser for Discord, and for Google/Facebook when native sign-in is unavailable or onde-server is unreachable."
    },
    {
      "kind": "propagation",
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt",
      "line": 295,
      "scope": "SessionManager.beginOAuth",
      "description": "Unless the own-code (PKCE) path applies, it returns AuthApi.authorizeUrl(provider)."
    },
    {
      "kind": "propagation",
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/core/session/AuthApi.kt",
      "line": 159,
      "scope": "AuthApi.authorizeUrl",
      "description": "The /authorize?provider=...&redirect_to=ondeassistir://callback URL has no code_challenge and no flow_type=pkce, so it uses the implicit flow with tokens in the fragment."
    },
    {
      "kind": "propagation",
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/platform/AndroidPhoneActions.kt",
      "line": 163,
      "scope": "openAuthPage",
      "description": "Opened in a Custom Tab. The final redirect to the custom scheme is resolved by Android intent resolution."
    },
    {
      "kind": "sink",
      "file": "app/src/main/AndroidManifest.xml",
      "line": 187,
      "scope": "MainActivity intent-filter ondeassistir://callback",
      "description": "An unclaimed custom-scheme filter, which any other app can also declare, receives the URI that carries access_token and refresh_token."
    }
  ],
  "evidence": [
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/core/session/AuthApi.kt",
      "line": 158,
      "description": "The comment says 'implicit flow: Supabase sends the browser back to CALLBACK with the session in the fragment'. The URL carries no PKCE parameters."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/core/session/AuthApi.kt",
      "line": 149,
      "description": "CALLBACK is the custom scheme ondeassistir://callback, not a claimed https App Link."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt",
      "line": 217,
      "description": "Password recovery emails redirect to the same custom scheme, so recovery sessions (type=recovery) travel the same way."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/core/session/StoredSession.kt",
      "line": 540,
      "description": "fromCallbackFragment reads both access_token and refresh_token from the fragment, so the delivered credential is a long-lived, renewable session."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/core/session/Pkce.kt",
      "line": 293,
      "description": "The contrasting control: the Discord own-code path uses S256 PKCE precisely so that 'another app that registered the same ondeassistir:// link cannot use an intercepted code'. The Supabase path has no equivalent."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/NativeUiSwitch.kt",
      "line": 201,
      "description": "The Remote Config defaults for native_social_login and native_own_auth_v2 are false, so release builds use the implicit Supabase path unless the console enables the native paths."
    }
  ],
  "blockers": [
    "No Android device or emulator is available. Whether a second installed app that declares the ondeassistir://callback filter receives the Custom Tab redirect (or is offered in a disambiguation chooser that the user can pick) cannot be observed from source.",
    "GoTrue's deployed configuration, which sets the flow type and whether the redirect allowlist accepts ondeassistir://callback, is not visible in this repository.",
    "Which Remote Config values (native_social_login, native_own_auth_v2) are live in production, and so how often the implicit path is used, is a deployment fact."
  ],
  "validation_plan": {
    "local": "On a test device with a debug build (or APK 101) and a dummy Supabase account: install a minimal second test app whose activity declares VIEW/BROWSABLE ondeassistir://callback and logs the received URI. Start a Discord or Google browser sign-in from the sheet and complete it. Record whether Android delivers the redirect to the test app, or offers it in a chooser, and whether the logged fragment contains access_token and refresh_token. Repeat with a password-reset email link opened on the device.",
    "deployment": "The owner confirms in the Supabase dashboard that Auth uses the implicit flow and that ondeassistir://callback is on the redirect allowlist, and checks the current Remote Config values for native_social_login and native_own_auth_v2 to establish how many sign-ins use this path."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/app/run-1 and were promoted by trusted parent code; you may read them.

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

# Prior records with the same fingerprint (run 1 at e794c3a; source has since changed, so this is input, not proof)

None.

# Your agent identity and execution boundary

- verifier_id: `v3-01-app-core-session-authapi-authorizeurl-im`
- scratch (only place you may write): /home/user/security-audit-skill/audits/app/run-1/agents/v3-01-app-core-session-authapi-authorizeurl-im/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/app/run-1/agents/v3-01-app-core-session-authapi-authorizeurl-im/artifacts/
- Promotion allowlist: out/check-1.txt .. out/check-5.txt; per-file limit 262144 bytes, cumulative 1048576 bytes.
- Do not modify target source, other agents' directories or any shared run file. Do not install packages. Do not use the network. Never contact deployed endpoints or external/shared services.

## Local execution: not available this run
No Android SDK, Gradle caches or Robolectric jars exist on this machine, and fetching them is prohibited. Do not run gradle,
gradlew, java, kotlinc, adb, emulators, or any target code; do not use the network. This is a source-only review.
Every check you report must use method "source" with artifact null (you may read the committed release AABs under app/release/
as zip listings with unzip -l / unzip -p into memory only, which is not target execution; still report them as method "source").
Where a decisive fact needs a running device, the server, Supabase RLS state, Remote Config values, Firebase/Play settings, or
assetlinks.json, record needs_validation with the exact blocker instead of guessing.

There is no local execution for this target: artifact stays null and runtime facts become needs_validation blockers. If your record cites a local result you produced, name it in execution.instructions or observed_result as agents/v3-01-app-core-session-authapi-authorizeurl-im/artifacts/out/check-N.txt (the parent promotes it after you return).

# Schema branches of report-schema.json (verbatim)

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

Final answer: exactly one JSON object {"decision": ..., "record": {...}} with no surrounding prose and no markdown fence. The trace must be a single chain: the first entry kind entrypoint, the last kind sink, every other entry propagation (validate-findings.cjs enforces this). The record must include "verdict" equal to the decision and keep the fingerprint `app/core/session/AuthApi.authorizeUrl:implicit-flow-custom-scheme-token-delivery` unless you establish a genuinely different root cause.
