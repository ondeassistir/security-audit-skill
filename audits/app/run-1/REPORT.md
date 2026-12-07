# Onde Android app security audit — run 1

## 1. Run scope and method

- **Target:** `ondeassistir/app` (phone/TV app, Wear module and build files), branch `ccr-7f0167f1-d4qm1r`, commit `0e3d1440` (clean tree). Branch of APK 101 (the forced-update build); main is 40e9b4bb.
- **Profile:** `standard` (full audit, six phases). **Prior runs:** none for this repository, so this is the first full audit. The backend findings live in `audits/onde-server/run-1` and `run-2`, and this run cross-references them.
- **In scope:** `app/ (phone/TV app module: src/main, manifests, build.gradle.kts, proguard)`; `wear/`; `build.gradle.kts`; `settings.gradle.kts`; `gradle/ (version catalog, wrapper properties)`; `gradle.properties`; `repo-wide: committed secrets`.
- **Out of scope (recorded as `out_of_scope` ledger units, not as covered):** app/src/test, app/src/androidTest (context only); docs/ and *.md (context only).
- **Execution boundary:** source review only. The container has no Android SDK, Gradle or Robolectric caches, and fetching them was not allowed, so no app code, unit test or build ran. No device, emulator, deployed endpoint, Supabase project or Firebase project was contacted. Every decisive runtime fact was therefore recorded as `needs_validation`, with a JVM unit test or device check that would settle it. That is why this run has no confirmed findings. It is not evidence that the leads are false.
- **Budget:** 120 agent invocations (accepted with "Standard, both"). **Spent:** 30. That is 4 reconnaissance, 12 hunters in one wave, 1 post-wave critic plus 1 distinct final-clean critic, 6 Phase 3 candidate verifiers and 6 Phase 5 record verifiers.
- **Run status:** `complete`.

## 2. Security posture summary

The app's weak area is the **browser-to-app sign-in hand-off**. Supabase browser sign-in and password-reset links use the implicit flow without PKCE, and they return bearer access and refresh tokens to the unclaimed `ondeassistir://` custom scheme. Another installed app can register the same scheme and receive them. In the other direction, `NativeAuthCallback` adopts whatever session arrives on `ondeassistir://callback` without checking that this device started the flow. A web page or app can therefore sign the device into an attacker-controlled account (login CSRF).

The exported `MainActivity` copies caller extras into `PhoneActivity`. That lets another app set `EXTRA_RECOVERY` and open the password sheet that skips the current-password check, on whatever account is signed in.

Sign-out has two gaps. The device's FCM token stays bound to the signed-out user, so that user's pushes keep arriving. If the access token had already expired, the Supabase refresh token is never revoked.

Campaign push custom keys can overwrite the vetted link extra. The server's `validateContent` rejects dotted keys, which probably blocks this today, so treat it mainly as hardening.

Everything else that was checked held up: cleartext policy, the widget and FileProvider surfaces, Wear IPC, PostgREST filter building, WebView video players, local storage and build/supply chain.

## 3. Confirmed findings

None. Nothing could be executed in this source-only run, so no lead could be shown to break a boundary. The six leads below are unconfirmed, not cleared.

## 4. NEEDS VALIDATION

6 source-grounded leads whose decisive fact is outside the repository or cannot run in the sandbox. **These are not confirmed vulnerabilities and have no severity.** Full plans are in [NEEDS-VALIDATION.md](NEEDS-VALIDATION.md).

| # | Title | Repository trace | Exact blocker | Bounded local next step | Owner-observed deployment check |
|---|---|---|---|---|---|
| N1 | Supabase browser sign-in and password-reset links return bearer access and refresh tokens to the unclaimed ondeassistir:// custom scheme without PKCE | `app/src/main/java/tv/ondeassistir/onde/phone/ui/auth/ProviderSignIn.kt:33` → `app/src/main/AndroidManifest.xml:187` | No Android device or emulator is available, and local execution is prohibited this run. | On a test device or emulator with a debug build of commit 0e3d1440 and a dummy Supabase test account, install a minimal second test app. | The owner confirms in the Supabase dashboard (Authentication > URL Configuration) that ondeassistir://callback is an allowed redirect URL, and checks the recovery email template to see whether it deli… |
| N2 | Any app or web page can sign the device into another account through ondeassistir://callback (login CSRF / session fixation) | `app/src/main/AndroidManifest.xml:183` → `app/src/main/java/tv/ondeassistir/onde/phone/platform/NativeAuthCallback.kt:61` | Local execution is not available in this run: no Android SDK, emulator, Gradle or Robolectric, and fetching them is prohibited. | On an emulator with a debug build and a dummy Supabase project, sign in as dummy user A. | Owner checks: confirm whether onde-server /register-fcm-token stores the device token under the JWT subject of the request, and check RLS on favorites, follows, reviews and preferences for user_id = a… |
| N3 | Caller-supplied EXTRA_RECOVERY, forwarded by the exported MainActivity, opens the new-password sheet that skips the current-password check | `app/src/main/AndroidManifest.xml:165` → `app/src/main/java/tv/ondeassistir/onde/phone/core/session/AuthApi.kt:85` | Deployment fact: whether the production GoTrue at login.ondeassistir.tv enforces reauthentication for password updates (GOTRUE_SECURITY_UPDATE_PASSWORD_REQUIRE_REAUTHENTICATION / the dashboard's 'Secure password change',… | On an emulator with a debug build, sign in with a dummy email/password account (A). | The owner checks, without changing it, whether the production Supabase/GoTrue auth config has GOTRUE_SECURITY_UPDATE_PASSWORD_REQUIRE_REAUTHENTICATION (dashboard: Authentication > 'Secure password cha… |
| N4 | Sign-out leaves the device's FCM token bound to the signed-out user | `app/src/main/java/tv/ondeassistir/onde/phone/ui/profile/ProfileViewModel.kt:171` → `app/src/main/java/tv/ondeassistir/onde/MyFirebaseMessagingService.kt:76` | onde-server source and deployed behaviour are outside this repository. | Source-check onde-server's routes/fcm.js (the /register-fcm-token upsert key and any /unregister-token route), the /app/heartbeat handler (whether a body without user_id updates or nulls user_fcm_toke… | Owner-observed and non-destructive, with a dummy account and a test device. |
| N5 | Sign-out does not revoke the Supabase refresh token when the stored access token has already expired | `app/src/main/java/tv/ondeassistir/onde/phone/AppGraph.kt:351` → `app/src/main/java/tv/ondeassistir/onde/phone/core/session/AuthApi.kt:101` | Whether the deployed GoTrue at login.ondeassistir.tv keeps an unrevoked refresh token usable after the client discards it, and for how long, is not in the repository. | Add a JVM unit test of SessionManager with a fake AuthApi (or a Ktor MockEngine HttpClient recording requests) and a fixed clock. | Owner-observed, with a dedicated dummy account on a non-production or owner-approved Supabase project. |
| N6 | A campaign push's custom keys can overwrite the vetted EXTRA_LINK, so a tap can open any URI scheme through openExternal | `app/src/main/java/tv/ondeassistir/onde/MyFirebaseMessagingService.kt:86` → `app/src/main/java/tv/ondeassistir/onde/phone/platform/AndroidPhoneActions.kt:52` | Who can put the key tv.ondeassistir.onde.phone.extra.CAMPAIGN_LINK into campaign or journey push data cannot be seen from this repository. | In a debug build, add a JVM or Robolectric unit test that calls CampaignPush.parse with {type: campaign, title: t, body: b, url: https://www.ondeassistir.tv/, tv.ondeassistir.onde.phone.extra.CAMPAIGN… | Owner, read-only: (1) list the applied RLS policies and table grants on notifications_campaigns and notification_journeys. |

## 5. Hardening notes and positive source patterns

These notes come from hunters' `hardening` lists kept in ledger bookkeeping. They are **not findings**: none of them is a demonstrated boundary violation on its own.

**whole app** (Obvious things)

- app/src/main/java/tv/ondeassistir/onde/HttpPostRequest.kt is unused legacy code (an arbitrary-URL POST helper); delete it so a future caller cannot reintroduce an unchecked URL sink.
- PRIVACY_URL uses http://auth.ondeassistir.tv/fb/fb-privacy.html (AuthBrand.kt:22, ProfileScreen.kt:1085); switch it to https so a network attacker cannot rewrite the privacy page linked from the sign-in screens.
- .gitignore covers keystore.properties and local.properties but not *.jks, *.keystore or .env; add those patterns to protect future local signing material.
- NativeProviderSignIn requests the Google ID token without a nonce and sends a classic Facebook access token. Replay resistance and audience/app binding therefore depend entirely on onde-server, which is audited separately. Consider GetGoogleIdOption.setNonce with a server-issued nonce.
- The Supabase anon key appears in two places (VersionChecker.kt:32 and SupabaseRest.kt:35). It is public by design; consolidate it into one constant to avoid drift.

**build and release inputs** (Mutable and unbound build inputs)

- app/build.gradle.kts:152-153 resolves com.facebook.android:facebook-login and facebook-android-sdk as latest.release, so a release build silently takes whatever Meta last published. Pin exact versions and add Gradle dependency locking or gradle/verification-metadata.xml so release inputs are reviewed and checksum-bound.
- gradle/wrapper/gradle-wrapper.properties has no distributionSha256Sum. Add the published SHA-256 for gradle-8.13-bin.zip and check the tracked gradle-wrapper.jar (sha256 e996d452...c9e637) against Gradle's published wrapper checksums, for example in CI.
- wear/build.gradle.kts release buildType has no signingConfig. Give it the same signing setup as :app (or document the external signing step) so the watch APK that ships under the same applicationId is signed consistently.
- app/release/*.aab are committed build outputs that include the R8 proguard.map. Move release artifacts out of git (to Play or private storage) so old mappings and binaries are not distributed with the source.
- VersionChecker.fetchMinimumRequiredVersion returns 0 on any error, so the forced-update gate fails open, and deep links into MainActivity skip it. If the gate is ever used to retire vulnerable versions, enforce the minimum version on the server instead.

**exported MainActivity link router extras** (Exported service, activity, receiver, or provider overreach)

- PhoneActivity.route (PhoneActivity.kt:332): copy only an allowlist of extras the app itself sets (sport and campaign analytics from its own PendingIntents), and strip RECOVERY, SIGNED_IN, SIGN_IN_ERROR, OWN_CODE, OWN_PROVIDER, PATH and CAMPAIGN_LINK from caller intents. Better, carry them in an app-private nonce or PendingIntent-only path. Separately, bind passwordRecoveryReturned to the session NativeAuthCallback just stored from a type=recovery fragment.
- An injected CAMPAIGN_TYPE plus CAMPAIGN_LINK makes openExternal (AndroidPhoneActions.kt:48-69) fire ACTION_VIEW for any scheme, bypassing CampaignPush.parse's http/https limit (CampaignPush.kt:50). There is no grant and the caller could do the same itself. A file:// link causes an uncaught FileUriExposedException (self-crash). Re-check the scheme in openExternal.
- An injected OWN_CODE consumes the single-use PKCE verifier (SessionStore.takeOwnVerifier), cancelling a user's in-flight Discord sign-in. This is a nuisance only, because PKCE binds the code server-side.
- EXTRA_SIGNED_IN=false plus EXTRA_SIGN_IN_ERROR lets a caller show a 'sign-in failed' snackbar containing attacker text when loginMode == 'on' (PhoneActivity.kt:247, 255-256). Campaign and sport analytics extras can be spoofed by any caller.

**ondeassistir://callback deep link (sign-in and recovery fragments, own_code)** (OAuth/OIDC request and callback binding)

- An injected ondeassistir://callback?own_error=x (or own_code) calls takeOAuthStarted and cancels a user's pending native sign-in. This only causes a spurious 'sign-in failed' message (NativeAuthCallback.kt:48-50).
- After the fix, also show which account a callback signed in to (email) and ask for confirmation before replacing an existing signed-in session.
- Suggested fix for the candidate: write the callback session only when takeOAuthStarted(now) is true, or better, when a stored state/PKCE verifier from beginOAuth matches. Handle recovery the same way: accept type=recovery only when requestPasswordReset recorded a pending reset within a time window, and never overwrite a different signed-in account without confirmation.

**network transport and external URL opening** (API-key exposure and unsafe transport)

- AndroidManifest.xml:74 sets usesCleartextTraffic=true app-wide with no networkSecurityConfig. No credentialed endpoint is http today, but adding a network_security_config with cleartextTrafficPermitted=false (or limited to the specific image hosts that need it) would stop a future http base URL or token-bearing fetch from silently downgrading.
- PRIVACY_URL uses http://auth.ondeassistir.tv/fb/fb-privacy.html (phone/ui/auth/AuthBrand.kt:22, phone/ui/profile/ProfileScreen.kt:1085). Switch it to https so the privacy policy shown at sign-in cannot be altered by an on-path attacker.
- AndroidPhoneActions.openExternal (lines 48-70) accepts any URI scheme from DB (WatchOptions.kt:128 channel.link, FilmesTitleScreen), push and intent extras (PhoneActivity.kt:199). Allowlist http/https (and the vetted streaming-app schemes, if any). A file:// value would also hit the platform's default FileUriExposedException on ACTION_VIEW, which is not caught (only ActivityNotFoundException is) and would crash the activity.
- LinkRouter SITES (navigation/Routes.kt:551) treats http://www.ondeassistir.tv and http://ondeassistir.tv as the site. That is harmless today because they only map to internal paths, but listing only https origins keeps the router consistent with transport intent.

**widgets, widget config activity, FileProvider, PendingIntents, TV/Wear channel l** (File-open and intent authority confusion)

- app/src/main/res/xml/provider_paths.xml: narrow cache-path from '.' to 'share/' so the FileProvider can only ever name the score-card share directory.
- app/proguard-rules.pro: remove the leftover keep rules for @JavascriptInterface and MainActivity 'AndroidBridge'; no bridge exists, and the rules would quietly keep one if it were reintroduced.
- app/src/main/java/tv/ondeassistir/onde/phone/platform/StreamVideo.kt: set a WebViewClient that allows only iframe.videodelivery.net and the Cloudflare Stream hosts, and set allowFileAccess=false and allowContentAccess=false explicitly. Today navigations leave the WebView for the default browser handler.
- app/src/main/java/tv/ondeassistir/onde/phone/platform/StreamVideo.kt: reject match_videos.video_id values with characters outside [A-Za-z0-9] before building the iframe.videodelivery.net URL.
- app/src/main/java/tv/ondeassistir/onde/tv/channels/ChannelLauncher.kt and wear/src/main/java/tv/ondeassistir/onde/wear/presentation/ChannelLauncher.kt: allow only http/https for the ACTION_VIEW fallback link and only a valid package-name pattern for appPackage, to match whatever scheme restriction openExternal adopts.

**FCM data messages (campaign, sport, soccer)** (Chained vulnerabilities and trust boundaries)

- CampaignNotifications.openIntent should put push.extras under a namespaced Bundle (or drop keys that start with tv.ondeassistir.onde.) before it sets its own extras. openExternal should also enforce an http/https (plus known-app) scheme allowlist regardless of the caller.
- The legacy soccer path passes matchImageUrl to Coil with no scheme check (MyFirebaseMessagingService.kt:137, 503-509), so file:, content: or android.resource URIs would be decoded into the notification icon. Restrict it to https, as CampaignPush and SportPush do.
- SportNotifications.download decodes an https image with BitmapFactory.decodeStream with no byte or pixel bound (SportNotifications.kt:139-154). Use the app's sized Coil loader as CampaignNotifications does.
- CampaignPush accepts http:// image URLs and External links (CampaignPush.kt:50, 76), and the app allows cleartext. A network attacker can swap the campaign image, or the page an http campaign link opens. Require https.
- The soccer push path logs the full data payload at Log.d (MyFirebaseMessagingService.kt:82). This is stripped in phone release builds, but debug and test builds expose push content in logcat.

**Wear data layer: /onde/mute-match and /onde/match-notification; watch image fetc** (IPC peer-authentication gaps)

- wear/src/main/java/tv/ondeassistir/onde/wear/notification/MatchNotificationListenerService.kt downloadBitmap: restrict matchImageUrl to https, disable cross-scheme redirects, and bound the decode (BitmapFactory.Options inJustDecodeBounds plus inSampleSize, or Coil with .size() as the phone does) so a cleartext or oversized image cannot crash the watch notification listener.
- wear/src/main/AndroidManifest.xml: usesCleartextTraffic=true and allowBackup=true on the watch are not needed by the https match endpoint. Prefer a network security config that denies cleartext.
- wear module: Log.d/Log.w calls (image URLs, fixture ids) are not stripped by the wear proguard rules, unlike the phone app. They hold low-sensitivity data, but stripping them would match the phone build.
- app/src/main/java/tv/ondeassistir/onde/WatchMessageListenerService.kt: the peer can pass any notificationTag and cancel any of the app's own phone notifications. Binding the cancel to the computed match_<fixtureId> tag/group would narrow it, though the same-app peer is already trusted.

**Supabase PostgREST client queries and writes** (Injection)

- PostgrestQuery.quote (app/src/main/java/tv/ondeassistir/onde/phone/core/net/SupabaseRest.kt:103) escapes '"' but not '\', and RESERVED omits '\'. A value ending in a backslash would break out of an isIn quoted list. Current callers pass DB ids or the user's own picks, and every write keeps eq user_id, so there is no boundary impact today. Escape backslash first, as SearchRepository.ilike does.
- PostgrestQuery.or(expression) accepts a raw string. All current callers interpolate numeric ids, timestamps or pre-quoted terms. A typed helper (orEq(columns, value) with mandatory quoting) would keep future link-derived strings, such as the String NFL teamId, from becoming logic-tree syntax.
- Tennis category slugs from App Links reach filter("category","ilike.<slug>") without escaping the LIKE wildcards % and _ (TennisRepository.kt:513/525/533). The only effect is a wrong public tournament match, on anon-readable data. Consider eq on a stored category slug instead.
- docs/database/app_announcements.sql: SELECT on app_announcements is granted to anon with policy 'enabled OR auth.uid() = ANY(preview_user_ids)', and AnnouncementsRepository selects preview_user_ids. Enabled announcements therefore expose their preview tester UUIDs to any anon reader. Consider dropping that column from the client select and the anon grant (server-side context).

**native and own sign-in flows (Google, Facebook, Discord PKCE, email, refresh, ca** (JWT verification and claim binding)

- NativeProviderSignIn.google (NativeProviderSignIn.kt:44-48) builds GetGoogleIdOption without setNonce, so the Google ID token sent to onde-server /auth/google is not bound to this sign-in attempt. Replay resistance depends on onde-server's aud/exp checks (server-side, audited separately). Add a server-issued nonce.
- OwnAuthApi.facebook sends a raw Facebook user access token. Whether onde-server checks that the token was issued to the Onde app id (debug_token app_id) and not to some other Facebook app is a server-side check outside this repository; the onde-server audit should confirm it.
- SessionStore.takeOwnVerifier (SessionStore.kt:626-632) consumes the pending PKCE verifier on any incoming own_code, including one injected by another app or page, so a sign-in in progress can be cancelled. This affects availability only: the injected code cannot be redeemed without the verifier.
- SessionManager.exchange (UserSession.kt:179-183) does not check that the renewed token's sub equals the stored session's sub, and keeps the old 'user' object when the answer has none. Asserting that sub is unchanged on renewal (and dropping the cached user when it changes) would guard against a server or carry-over mix-up.

**sign-out, account switch, device restore** (Account switch, logout, and device restore leakage)

- SessionStore.webSignOutPending is set at sign-out but never read anywhere: the WebView shell it served is gone (MainActivity is now only a link router). Remove it. Also consider calling WebStorage/CookieManager removeAll at sign-out, so that WebView storage left by older shell versions (possibly holding a website session) does not outlive sign-out or travel in backups.
- SessionManager.signOut clears the local store before contacting the server. That is good for local state, but a failed or skipped server logout is silent. Consider retrying revocation later, or refreshing first so a usable access token exists for /logout.
- Per-device preferences in OndeAppPrefs (sport alert settings, app mode, Filmes country, time zone, muted matches, last auth method) survive sign-out and carry over to the next account. This is low sensitivity and not a boundary finding.

**session and secret storage, backup and logs** (Credential-store and local-secret boundary mismatch)

- Exclude the session keys from backup and device transfer. They are supabase_session, supabase_access_token, own_auth_pkce_verifier and supabase_native_oauth_started_at, and all live in sharedpref OndeAppPrefs.xml. Either move them into their own prefs file and add <exclude domain="sharedpref" path="OndeSession.xml"/> under both full-backup-content and data-extraction-rules cloud-backup/device-transfer, or set allowBackup=false. Today the template rule files (res/xml/backup_rules.xml, res/xml/data_extraction_rules.xml) back up the refresh token by default, and a restore brings a live refresh token to the new device.
- wear/src/main/AndroidManifest.xml:14 sets allowBackup=true with no rules. Apply the same explicit exclusions if the watch ever stores session or user data.
- Session tokens are plaintext in MODE_PRIVATE SharedPreferences. Optional defense in depth: wrap the refresh token with an Android Keystore AES-GCM key that is non-exportable, so it cannot be restored onto another device. Keystore keys are not backed up, so a restored session would fail closed and the user would sign in again.

## 6. Coverage summary

Ledger: **17 units**: **5 candidate** (produced at least one independently decided record), **10 covered** (checked, no candidate), **0 blocked**, **0 deferred**, **2 out of scope**. The units were seeded by reconnaissance and worked in one hunting wave of 12 hunters.

- The post-wave-1 critic and the **distinct final-clean critic both returned a clean pass**: no missing units, no reassignments, `stop: true`. One hunter proposed a Wear `ChannelLauncher` unit, which was not added because an existing unit already owns it. Prompts and results are in `critic/`.
- All 6 candidate fingerprints had a fresh Phase 3 verifier and a fresh Phase 5 record verifier. Phase 5 verified 5 records unchanged and made one non-material wording correction. Final records: 0 confirmed, 6 needs_validation, 0 rejected.
- Known limits: nothing could be executed (no SDK or build). Not observed: the Supabase Auth settings (flow type, redirect allow-list, session time-box and refresh-token rotation), Firebase project configuration, Play signing and App Links verification. Each blocker is named in NEEDS-VALIDATION.md.

