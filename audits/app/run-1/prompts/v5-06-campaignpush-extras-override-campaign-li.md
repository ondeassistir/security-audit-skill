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
  "fingerprint": "campaignpush-extras-override-campaign-link-openexternal",
  "title": "A campaign push's custom keys can overwrite the vetted EXTRA_LINK, so a tap can open any URI scheme through openExternal",
  "description": "Campaign and journey pushes copy every unknown data key into the tap intent after the app has set its own vetted link or path. If a push's data includes the key tv.ondeassistir.onde.phone.extra.CAMPAIGN_LINK, that value replaces the link that passed the http/https check. On a tap, PhoneActivity sends it to openExternal, which fires ACTION_VIEW with any scheme, for example another app's custom deep-link scheme, market:, tel: or sms:. The same works with tv.ondeassistir.onde.phone.extra.PATH, but that only picks an in-app page. All of this is confirmed from the app source. Whether it crosses a trust boundary is not. One piece of context comes from onde-server source at aeab46f (not this repository): its campaign and journey content validator (services/campaigns.js validateContent) only accepts data keys that match ^[A-Za-z][A-Za-z0-9_]*$. That regex rejects the dotted extra names, so the server's own create, update, test and journey routes cannot deliver this key. Yet campaignPushData and journeyPushData (services/campaigns.js:200-224) spread the stored campaign.data and journey.data without checking them again. So the override is reachable only by (a) a principal who can write notifications_campaigns.data or notification_journeys.data directly, bypassing validateContent (applied RLS and grants unknown), or (b) a holder of the Firebase send credential, who already controls every push field. If only the operator can do either, this is defense-in-depth hardening of the app's client-side scheme gate, not a vulnerability. A stronger, separate root cause reaches the same sink: MainActivity forwards all caller extras through PhoneActivity.route (PhoneActivity.kt:332), so other apps on the device can already set EXTRA_LINK. That needs its own fingerprint and does not settle this one.",
  "claimed_root_cause": "CampaignPush.parse keeps every non-KNOWN data key as an extra (CampaignPush.kt:85). CampaignNotifications.openIntent writes those extras (CampaignNotifications.kt:115) after the destination-specific EXTRA_PATH or EXTRA_LINK (lines 108-113). The keys are not namespaced and are not filtered against the app's own extra names, so the scheme gate in CampaignPush.destination (CampaignPush.kt:50) can be bypassed. openExternal (AndroidPhoneActions.kt:48-69) has no scheme check of its own.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "app/src/main/java/tv/ondeassistir/onde/MyFirebaseMessagingService.kt",
      "line": 86,
      "scope": "MyFirebaseMessagingService.onMessageReceived",
      "description": "FCM data with type=campaign or type=journey is parsed by CampaignPush.parse and shown by CampaignNotifications.show, before any other handling."
    },
    {
      "kind": "propagation",
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/data/notifications/CampaignPush.kt",
      "line": 85,
      "scope": "CampaignPush.parse",
      "description": "extras = data.filterKeys { it !in KNOWN }. Any key outside the 14 known names is kept verbatim, including the app's internal extra names."
    },
    {
      "kind": "propagation",
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/platform/CampaignNotifications.kt",
      "line": 115,
      "scope": "CampaignNotifications.openIntent",
      "description": "push.extras are put after EXTRA_PATH or EXTRA_LINK (lines 108-113), so they overwrite the vetted link or path. Only EXTRA_TYPE, EXTRA_CAMPAIGN_ID, EXTRA_JOURNEY_ID, EXTRA_FIXTURE_ID and EXTRA_IS_TEST are set again afterwards (lines 117-121)."
    },
    {
      "kind": "propagation",
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/platform/CampaignNotifications.kt",
      "line": 88,
      "scope": "CampaignNotifications.show",
      "description": "The intent becomes the notification's immutable content PendingIntent for the non-exported PhoneActivity."
    },
    {
      "kind": "propagation",
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/PhoneActivity.kt",
      "line": 198,
      "scope": "PhoneActivity.notificationOpened",
      "description": "On a tap (called from onCreate at line 121 and onNewIntent at line 180), when EXTRA_TYPE is present, EXTRA_LINK is read. A link that is not a site path goes to actions.openExternal(link) (line 199)."
    },
    {
      "kind": "sink",
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/platform/AndroidPhoneActions.kt",
      "line": 52,
      "scope": "AndroidPhoneActions.openExternal",
      "description": "Builds ACTION_VIEW on url.toUri() with any scheme (NEW_TASK and REQUIRE_NON_BROWSER on API 30+), then tries a Custom Tab, then a plain ACTION_VIEW."
    }
  ],
  "evidence": [
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/data/notifications/CampaignPush.kt",
      "line": 50,
      "description": "The intended gate: an External destination must start with https:// or http://. Any other scheme falls back to the fixture page or Home."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/data/notifications/CampaignPush.kt",
      "line": 61,
      "description": "The KNOWN set does not include the app's intent extra names, so those keys go into extras."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/platform/CampaignNotifications.kt",
      "line": 45,
      "description": "EXTRA_LINK is the fixed string tv.ondeassistir.onde.phone.extra.CAMPAIGN_LINK, so a push author can name it."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/platform/CampaignNotifications.kt",
      "line": 111,
      "description": "EXTRA_LINK is set from the vetted External destination, then overwritten at line 115."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/PhoneActivity.kt",
      "line": 287,
      "description": "EXTRA_PATH is tv.ondeassistir.onde.phone.extra.PATH. When overridden, pathFrom (line 321) only selects an in-app page."
    },
    {
      "file": "app/src/main/java/tv/ondeassistir/onde/phone/platform/AndroidPhoneActions.kt",
      "line": 49,
      "description": "openExternal parses any string as a Uri and has no scheme allowlist."
    }
  ],
  "blockers": [
    "Who can put the key tv.ondeassistir.onde.phone.extra.CAMPAIGN_LINK into campaign or journey push data cannot be seen from this repository. onde-server's validateContent (services/campaigns.js:79, onde-server source at aeab46f, context only) rejects dotted keys on its API routes. So the decisive facts are: (1) the applied RLS and grants on notifications_campaigns.data and notification_journeys.data, which campaignPushData and journeyPushData spread without checking again; (2) whether the deployed onde-server matches aeab46f; (3) who holds the Firebase send credential. If only the operator can write those columns or send FCM directly, the author is the same principal who already controls every push field, and this is hardening.",
    "No Android runtime or build in this run, so the result (tap, overridden EXTRA_LINK, ACTION_VIEW with a non-http scheme) was not observed on a device or in a unit test."
  ],
  "validation_plan": {
    "local": "In a debug build, add a JVM or Robolectric unit test that calls CampaignPush.parse with {type: campaign, title: t, body: b, url: https://www.ondeassistir.tv/, tv.ondeassistir.onde.phone.extra.CAMPAIGN_LINK: dummytest://x}. Pass the result to CampaignNotifications.openIntent and assert getStringExtra(EXTRA_LINK). Before the fix it equals dummytest://x; after the fix it must stay the vetted URL. On an emulator, also show this notification and tap it with a local test app that registers dummytest:// for ACTION_VIEW. Check that the test app's activity starts. Use only dummy values; do not use real schemes such as tel:.",
    "deployment": "Owner, read-only: (1) list the applied RLS policies and table grants on notifications_campaigns and notification_journeys. Check whether any role other than the service role (anon, authenticated, an admin-panel key) can update the data column. (2) Confirm the deployed onde-server enforces the validateContent key regex on every route that writes campaign or journey data, including the test-send route (routes/notifications-v2.js:616). (3) Confirm the Firebase Admin/FCM send credential and onde-server's API_SECRET_KEY and Basic credential are held only by the operator, and that none appear in public admin-panel JavaScript (onde-server N4/N5). Source fix either way: in openIntent, apply push.extras first, or drop any key starting with tv.ondeassistir.onde. or equal to an app extra name. Also put an http/https allowlist in notificationOpened before openExternal."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/app/run-1 and were promoted by trusted parent code; you may read them and the harness sources in the named agents' scratch directories, but you must not write there.

```json
[
  {
    "coverage_id": "app%2Fsrc%2Fmain%2Fjava%2Ftv%2Fondeassistir%2Fonde%2FMyFirebaseMessagingService.kt%23onMessageReceived::app%2Fsrc%2Fmain%2Fjava%2Ftv%2Fondeassistir%2Fonde%2Fphone%2Fdata%2Fnotifications%2FCampaignPush.kt%23parse::app%2Fsrc%2Fmain%2Fjava%2Ftv%2Fondeassistir%2Fonde%2Fphone%2Fdata%2Fnotifications::ATTACK-CLASSES.md%23Chained%20vulnerabilities%20and%20trust%20boundaries",
    "surface": "FCM data messages (campaign, sport, soccer)",
    "boundary": "MyFirebaseMessagingService and CampaignPush parsing to intents, links, images, watch forwarding",
    "attack_class": "Chained vulnerabilities and trust boundaries",
    "checks": [
      {
        "agent_id": "a03-fcm",
        "reviewed_paths": [
          "app/src/main/java/tv/ondeassistir/onde/phone/data/notifications/CampaignPush.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/platform/CampaignNotifications.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/PhoneActivity.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/platform/AndroidPhoneActions.kt"
        ],
        "invariant": "A campaign push's tap may only open the link that passed CampaignPush.destination's http/https gate. Unknown push keys must not overwrite the app's internal intent extras.",
        "method": "source",
        "result": "Violated. CampaignPush.parse keeps every unknown data key as an extra (CampaignPush.kt:85). CampaignNotifications.openIntent writes those extras after it sets EXTRA_PATH or EXTRA_LINK (CampaignNotifications.kt:108-115), so a key named tv.ondeassistir.onde.phone.extra.CAMPAIGN_LINK or ...extra.PATH replaces the vetted value. Only EXTRA_TYPE, the campaign and journey ids, the fixture id and isTest are re-set afterwards. On a tap, PhoneActivity.notificationOpened passes EXTRA_LINK to openExternal (PhoneActivity.kt:198-199), which sends ACTION_VIEW with any scheme (AndroidPhoneActions.kt:48-66). That skips the http/https check at CampaignPush.kt:50. In context only, onde-server's buildPushData spreads the admin's content.data into the push data (onde-server services/push.js:72-74), so a campaign author's custom keys reach the device.",
        "artifact": null
      },
      {
        "agent_id": "a03-fcm",
        "reviewed_paths": [
          "app/src/main/java/tv/ondeassistir/onde/phone/PhoneActivity.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/core/session/UserSession.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/platform/CampaignNotifications.kt"
        ],
        "invariant": "Push-supplied extras must not drive sign-in, recovery or session state in PhoneActivity.signInReturned.",
        "method": "source",
        "result": "Contained. FCM data values are always strings. EXTRA_RECOVERY and EXTRA_SIGNED_IN are read with getBooleanExtra, so a string value reads as false. The worst result is the 'recovery link expired' or 'sign-in failed' snackbar plus a refresh() (PhoneActivity.kt:216-251). EXTRA_OWN_CODE reaches redeemOwnCode, but that call needs a pending PKCE verifier (UserSession.kt:305), and the attacker's code is bound to the attacker's own challenge. A push therefore cannot switch the device's account. An injected EXTRA_PATH only selects an in-app page.",
        "artifact": null
      },
      {
        "agent_id": "a03-fcm",
        "reviewed_paths": [
          "app/src/main/java/tv/ondeassistir/onde/MyFirebaseMessagingService.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/platform/SportNotifications.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/data/notifications/SportAlerts.kt"
        ],
        "invariant": "The sport and soccer push paths must open only app-owned destinations, with scheme-restricted image fetches.",
        "method": "source",
        "result": "Mostly held. Sport pushes take a path that must start with '/' (into EXTRA_PATH) and an https-only image (SportAlerts.kt:79-90), and their intent carries no push extras (SportNotifications.kt:130-135). Legacy soccer pushes build a fixed-host URL, https://www.ondeassistir.tv/match_details?id=..., and the matchId can only change its query or fragment (MyFirebaseMessagingService.kt:317-321). Gaps: the soccer matchImageUrl reaches Coil with no scheme check (MyFirebaseMessagingService.kt:137, 500-509), and the sport image decode has no byte or pixel bound (SportNotifications.kt:139-154). Both are recorded as hardening. Forwarding to the watch (MyFirebaseMessagingService.kt:455-493) belongs to the Wear peer unit.",
        "artifact": null
      },
      {
        "agent_id": "v3-06-campaignpush-extras-override-campaign-li",
        "reviewed_paths": [
          "app/src/main/java/tv/ondeassistir/onde/MyFirebaseMessagingService.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/PhoneActivity.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/data/notifications/CampaignPush.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/platform/AndroidPhoneActions.kt",
          "app/src/main/java/tv/ondeassistir/onde/phone/platform/CampaignNotifications.kt"
        ],
        "invariant": "Phase 3 independent verification of campaignpush-extras-override-campaign-link-openexternal",
        "method": "source",
        "result": "needs_validation: Who can put the key tv.ondeassistir.onde.phone.extra.CAMPAIGN_LINK into campaign or journey push data cannot be seen from this repository. onde-server's validateContent (services/campaigns.js:79, onde-server source at aeab46f, context only) rejects dotted keys on its API routes. So the decisive facts are: (1) the applied RLS and grants on notifications_campaigns.data and notification_journeys.data, which campaignPushData and journeyPushData spread without checking again; (2) whether the deployed onde-server matches aeab46f; (3) who holds the Firebase send credential. If only the operator can write those columns or send FCM directly, the author is the same principal who already controls every push field, and this is hardening.; No Android runtime or build in this run, so the result (tap, overridden EXTRA_LINK, ACTION_VIEW with a non-http scheme) was not observed on a device or in a unit test.",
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

- verifier_id: `v5-06-campaignpush-extras-override-campaign-li`
- scratch (only place you may write): /home/user/security-audit-skill/audits/app/run-1/agents/v5-06-campaignpush-extras-override-campaign-li/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/app/run-1/agents/v5-06-campaignpush-extras-override-campaign-li/artifacts/
- Promotion allowlist: out/check-1.txt .. out/check-5.txt; per-file limit 262144 bytes, cumulative 1048576 bytes.
- Do not modify target source, other agents' directories or any shared run file. Do not install packages. Do not use the network. Never contact deployed endpoints or external/shared services.

## Local execution: not available this run
No Android SDK, Gradle caches or Robolectric jars exist on this machine, and fetching them is prohibited. Do not run gradle,
gradlew, java, kotlinc, adb, emulators, or any target code; do not use the network. This is a source-only review.
Every check you report must use method "source" with artifact null (you may read the committed release AABs under app/release/
as zip listings with unzip -l / unzip -p into memory only, which is not target execution; still report them as method "source").
Where a decisive fact needs a running device, the server, Supabase RLS state, Remote Config values, Firebase/Play settings, or
assetlinks.json, record needs_validation with the exact blocker instead of guessing.

If a replacement record cites a local result you produced, name it as agents/v5-06-campaignpush-extras-override-campaign-li/artifacts/out/check-N.txt (the parent promotes it after you return).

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

Final answer: exactly one JSON object with no surrounding prose and no markdown fence — either {"decision":"verified","fingerprint":"campaignpush-extras-override-campaign-link-openexternal"} when every required check passes, or {"decision":"replace","reason":"...","record":{...}} with a complete corrected record. In the reason, state whether the change is material (verdict promotion, root cause, trace, execution input or observed result, demonstrated impact, or severity) or only non-material wording/line corrections. A replacement trace must be a single chain: first entry kind entrypoint, last kind sink, every other entry propagation.
