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
  "fingerprint": "app:NativeAuthCallback.take:unbound-implicit-callback-session-adoption",
  "title": "Any app or web page can sign the device into an attacker's account through ondeassistir://callback (login CSRF / session fixation)",
  "description": "The exported, BROWSABLE ondeassistir://callback route takes access_token and refresh_token from the URI fragment and saves them as the app-wide session. It does this with no state, nonce, PKCE or pending-sign-in check, and also when the user never started a sign-in. An attacker signs in to their own Supabase account, copies their own tokens into a link, and gets the victim to open it from a web page or another app. The victim's own session is silently replaced. The app then runs its sign-in follow-up for the attacker's account, which includes registering the device's FCM push token. After that, the victim's favorites, follows, reviews and settings are written to the attacker's account, where the attacker can read them by signing in. A type=recovery fragment takes an earlier, unconditional branch and also opens the 'Criar nova senha' sheet for the attacker's account.",
  "claimed_root_cause": "NativeAuthCallback.take writes StoredSession.fromCallbackFragment to SessionStore whenever the fragment has both tokens: unconditionally for type=recovery (line 55-57), and otherwise at line 61 before checking startedHere. The Supabase sign-in uses the implicit flow (AuthApi.authorizeUrl, no state or PKCE). Nothing ties the callback to a sign-in or reset this app started, or to the account the user meant.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "app/src/main/AndroidManifest.xml",
      "line": 183,
      "scope": "MainActivity intent-filter",
      "description": "Exported MainActivity accepts VIEW + BROWSABLE ondeassistir://callback from any app or web page."
    },
    {
      "kind": "propagation",
      "file": "app/src/main/java/tv/ondeassistir/onde/MainActivity.kt",
      "line": 229,
      "scope": "MainActivity.onCreate",
      "description": "The caller's intent goes to PhoneActivity.route unchanged."
    },
    {
      "kind": "propagation",
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/PhoneActivity.kt",
      "line": 333,
      "scope": "PhoneActivity.route",
      "description": "NativeAuthCallback.take(from, intent.data) runs for the caller-supplied URI."
    },
    {
      "kind": "propagation",
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/platform/NativeAuthCallback.kt",
      "line": 53,
      "scope": "NativeAuthCallback.take",
      "description": "The fragment's access_token/refresh_token become a StoredSession. StoredSession.from only base64-decodes sub/exp."
    },
    {
      "kind": "sink",
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/platform/NativeAuthCallback.kt",
      "line": 61,
      "scope": "NativeAuthCallback.take",
      "description": "store.write(session) replaces the app-wide session whether or not a native sign-in was started (startedHere is checked only afterwards). The recovery branch at line 56 writes before even that."
    }
  ],
  "evidence": [
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/platform/NativeAuthCallback.kt",
      "line": 55,
      "description": "A type=recovery session is written and PasswordRecovery is returned with no started check."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/platform/NativeAuthCallback.kt",
      "line": 60,
      "description": "takeOAuthStarted is checked, but its result does not gate the store.write on the next line."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/core/session/AuthApi.kt",
      "line": 158,
      "description": "authorizeUrl builds /authorize?provider=..&redirect_to=ondeassistir://callback with no state or code_challenge, so the callback has nothing to verify."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/core/session/SessionStore.kt",
      "line": 23,
      "description": "write() overwrites supabase_session and supabase_access_token and clears the pending web sign-out, replacing the victim's session."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt",
      "line": 427,
      "description": "decodeJwtClaims only parses sub/exp, with no issuer or signature binding. A genuine token from the attacker's own account is accepted by design."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/PhoneActivity.kt",
      "line": 94,
      "description": "When the session's userId changes, followUp.run(userId, token) runs consent and push-token registration for the injected account."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt",
      "line": 229,
      "description": "passwordRecoveryReturned sets recovering for whatever session the callback stored."
    }
  ],
  "blockers": [
    "Local execution is prohibited this run (no Android SDK, emulator, Gradle or Robolectric), so the adoption could not be observed on a device.",
    "Whether onde-server's push-token registration binds the device token to the caller's JWT subject, and which rows Supabase RLS lets the injected account write, are server or deployment facts not visible in this repository.",
    "The confirmed branch needs a bounded local observed result, which is unavailable."
  ],
  "validation_plan": {
    "local": "On an emulator with a debug build and a dummy Supabase project: sign in as dummy user A. From a second app, or adb shell am start -a android.intent.action.VIEW -d 'ondeassistir://callback#access_token=<dummy user B access token>&refresh_token=<B refresh token>&expires_in=3600', invoke the callback without starting any sign-in. Check that OndeAppPrefs supabase_session now holds B's sub, the UI shows B signed in, and a favorite added afterwards belongs to B. Repeat with &type=recovery appended and check that the new-password sheet opens for B. Regression: after the fix, both invocations must leave A's session unchanged.",
    "deployment": "Owner check: confirm that onde-server's push-token registration stores the device token under the JWT subject of the request. Confirm that the GoTrue redirect allowlist for login.ondeassistir.tv includes ondeassistir://callback, the only route the legitimate flow uses. Consider moving the Supabase browser sign-in to PKCE (flow_type=pkce, code exchange with a stored verifier) and recovery to the code-entry path (verifyRecoveryCode)."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/app/run-1 and were promoted by trusted parent code; you may read them.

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

# Prior records with the same fingerprint (run 1 at e794c3a; source has since changed, so this is input, not proof)

None.

# Your agent identity and execution boundary

- verifier_id: `v3-02-app-nativeauthcallback-take-unbound-impl`
- scratch (only place you may write): /home/user/security-audit-skill/audits/app/run-1/agents/v3-02-app-nativeauthcallback-take-unbound-impl/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/app/run-1/agents/v3-02-app-nativeauthcallback-take-unbound-impl/artifacts/
- Promotion allowlist: out/check-1.txt .. out/check-5.txt; per-file limit 262144 bytes, cumulative 1048576 bytes.
- Do not modify target source, other agents' directories or any shared run file. Do not install packages. Do not use the network. Never contact deployed endpoints or external/shared services.

## Local execution: not available this run
No Android SDK, Gradle caches or Robolectric jars exist on this machine, and fetching them is prohibited. Do not run gradle,
gradlew, java, kotlinc, adb, emulators, or any target code; do not use the network. This is a source-only review.
Every check you report must use method "source" with artifact null (you may read the committed release AABs under app/release/
as zip listings with unzip -l / unzip -p into memory only, which is not target execution; still report them as method "source").
Where a decisive fact needs a running device, the server, Supabase RLS state, Remote Config values, Firebase/Play settings, or
assetlinks.json, record needs_validation with the exact blocker instead of guessing.

There is no local execution for this target: artifact stays null and runtime facts become needs_validation blockers. If your record cites a local result you produced, name it in execution.instructions or observed_result as agents/v3-02-app-nativeauthcallback-take-unbound-impl/artifacts/out/check-N.txt (the parent promotes it after you return).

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

Final answer: exactly one JSON object {"decision": ..., "record": {...}} with no surrounding prose and no markdown fence. The trace must be a single chain: the first entry kind entrypoint, the last kind sink, every other entry propagation (validate-findings.cjs enforces this). The record must include "verdict" equal to the decision and keep the fingerprint `app:NativeAuthCallback.take:unbound-implicit-callback-session-adoption` unless you establish a genuinely different root cause.
