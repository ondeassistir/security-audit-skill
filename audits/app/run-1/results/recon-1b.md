**Recon 1b: principals, authority and controls (ondeassistir/app @ 0e3d1440)**

## 1. Lower-trust principals and what they can do by design

| Principal | Entry | Actions it has by design |
|---|---|---|
| **Any local app, or a web page via BROWSABLE** | Exported `.MainActivity`: `https://www.ondeassistir.tv/*` (autoVerify), `ondeassistir://callback`, `ondeassistir://open` (`app/src/main/AndroidManifest.xml:164-199`) | Opens native pages, opens site pages in a Custom Tab, and delivers sign-in callbacks (§2). It can also send **arbitrary intent extras**: `PhoneActivity.route` copies every extra of the incoming intent onto the internal intent with `intent?.extras?.let(next::putExtras)` (`phone/PhoneActivity.kt:332`). |
| Any local app | Exported `SplashScreenActivity` and `tv.TvLauncherActivity` (MAIN launchers, `Manifest:124-146`) | Neither reads intent data (`SplashScreenActivity.kt:59-98`). |
| Any local app | Exported `widget.HeartWidgetConfigActivity` (`Manifest:260-268`) | Opens a screen that shows the signed-in account's heart teams. Writes Glance state for any widget id it is given (`widget/HeartWidgetConfigActivity.kt:80-120`). Ids resolve only to this app's widgets. |
| Any local app | Exported widget receivers (`Manifest:235-280`) | `APPWIDGET_UPDATE` only. |
| Facebook SDK browser return | `com.facebook.CustomTabActivity`, exported, `fb<appid>` scheme (`Manifest:113-122`) | SDK-owned. |
| **FCM sender (onde-server / Firebase project)** | `MyFirebaseMessagingService`, protected by `c2dm.permission.SEND` (`Manifest:201-209`) | Posts notifications with any title and body. Makes the app fetch any `matchImageUrl` (`MyFirebaseMessagingService.kt:137,384,500-519`). Opens any http(s) link from a campaign (`data/notifications/CampaignPush.kt:47-53`). **Adds any unknown data key as an intent extra** on the PhoneActivity intent (`CampaignPush.kt:85`, `platform/CampaignNotifications.kt:115`). That includes PhoneActivity's own control extras (`EXTRA_SIGNED_IN`, `EXTRA_RECOVERY`, `EXTRA_OWN_CODE`). Pushes also trigger widget refresh and forwarding to the watch. |
| **Paired Wear node, same package** | Phone `WatchMessageListenerService`, exported, path `/onde/mute-match` (`Manifest:226-233`, `WatchMessageListenerService.kt:19-39`) | Mutes any fixture id and cancels notifications by tag. |
| **Phone, to the watch** | Wear `MatchNotificationListenerService`, path `/onde/match-notification` (`wear/src/main/AndroidManifest.xml:68-78`) | Posts any title or body on the watch. Makes the watch fetch any image URL with `HttpURLConnection` and follow redirects (`wear/.../MatchNotificationListenerService.kt:40-134`). |
| **Server / Remote Config data** | Ktor GETs, PostgREST, Remote Config | Chooses which packages and links the TV and Wear ChannelLaunchers start (`tv/channels/ChannelLauncher.kt:40-60`, `wear/.../presentation/ChannelLauncher.kt:22-46`). Sets `android_min_version_code` (`VersionChecker.kt:101-122`). Turns auth flows on or off: `native_social_login`, `native_own_auth_v2` (`phone/NativeUiSwitch.kt:50-110`, `app/build.gradle.kts:45-63`). |
| **Signed-in user** | Supabase PostgREST with their JWT; onde-server `/auth/*`, `/notifications/match-subscribe`, device routes | Reads and writes their own `user_*` and `filmes_*` rows. Registers an FCM token. Changes their password. |
| Cloudflare Stream embed page | WebView with JavaScript and DOM storage on (`phone/platform/StreamVideo.kt:27-33`) | `https://iframe.videodelivery.net/$videoId`, where `videoId` comes from the `match_videos` row. No JS bridge and no `WebViewClient` (navigation is left to the default). |

## 2. Authentication or peer identity at each entry surface

- **`ondeassistir://callback` with a Supabase implicit-flow fragment** (`platform/NativeAuthCallback.kt:42-64`)
  - Any `access_token` + `refresh_token` pair in the fragment is **stored as the app session whether or not a sign-in was started**:
    - `store.write(session)` runs before the `startedHere` check (`:60-62`).
    - `type=recovery` is written unconditionally (`:55-57`).
  - The token is not verified. `decodeJwtClaims` only base64-decodes `sub` and `exp` (`core/session/UserSession.kt:426-440`).
  - Origin is not authenticated. The custom scheme can be claimed by any app, and the implicit flow sends tokens to it (`core/session/AuthApi.kt:148-159`).
  - The 15-minute `OAUTH_WINDOW` (`core/session/SessionStore.kt:115-120,155`) only decides whether a "signed in" event is raised, not whether the session is kept.
- **`?own_code=` (Discord through onde-server)**
  - PKCE S256 with a 32-byte SecureRandom verifier (`core/session/Pkce.kt:298-307`).
  - The verifier is single-use and lasts 15 minutes (`SessionStore.kt:128-138`).
  - Redemption requires it (`UserSession.kt:303-312`), so an injected code without a matching pending verifier is refused.
  - `own_error` and `provider` are taken from the link as-is (`NativeAuthCallback.kt:46-50`).
- **Injected extras through `MainActivity`**
  - `EXTRA_RECOVERY=true` calls `passwordRecoveryReturned()`, which opens the "new password" flow for whatever session is current (`PhoneActivity.kt:216-224`, `UserSession.kt:221-224`).
  - `EXTRA_SIGNED_IN` and `EXTRA_SIGN_IN_ERROR` produce sign-in events and messages (`PhoneActivity.kt:242-251`).
  - `EXTRA_OWN_CODE` goes to redeem and is gated by PKCE.
  - A campaign `EXTRA_TYPE` together with `EXTRA_LINK` makes the app open **any URI** (`PhoneActivity.kt:190-200`). It goes through `openExternal`, which runs `ACTION_VIEW` on any scheme with `FLAG_ACTIVITY_REQUIRE_NON_BROWSER`, then a Custom Tab (`platform/AndroidPhoneActions.kt:48-70`).
  - `EXTRA_PATH` only resolves to native routes (`PhoneApp.kt:289-294`, `navigation/Routes.kt:558-571`).
- **FCM**: authenticity comes from the Firebase/GMS SEND permission and possession of the FCM project credentials (server side). The app does no payload signing or sender check (`MyFirebaseMessagingService.kt:76-169`).
- **Wear Data Layer**: no app-level check of node id or payload (`WatchMessageListenerService.kt:19-39`). Peer identity depends on GMS: same package and same signing certificate on a paired node. Wear release signing is not configured in `wear/build.gradle.kts:22-30`.
- **App-link verification** for `www.ondeassistir.tv` depends on the site's `assetlinks.json`, which is not in this repo.
- **Native Google sign-in**
  - Credential Manager ID token for `server_client_id` (`res/values/strings.xml:5`), requested with no nonce (`platform/NativeProviderSignIn.kt:43-53`).
  - Sent to `/auth/google` (`core/session/OwnAuthApi.kt:202`). The server checks it.
- **Native Facebook sign-in**: the SDK access token is sent to `/auth/facebook` (`NativeProviderSignIn.kt:73-97`, `OwnAuthApi.kt:204`). The audience is checked by the server (`debug_token`).
- **Email and password**: GoTrue `/token`, `/signup`, `/recover`, `/verify`, `PUT /user` using the embedded anon key (`AuthApi.kt:43-129`).
  - `changePassword` re-authenticates with the current password and checks the same `sub` (`UserSession.kt:253-259`).
  - Recovery by link or OTP sets `_recovering` (`UserSession.kt:215-232`).
- **onde-server device routes**
  - When signed in, requests carry `Bearer` plus `user_id` taken from the token's (unverified) `sub`.
  - When signed out, the heartbeat still goes out with only the FCM token (`platform/DeviceRoutes.kt:164-189`, `platform/AppHeartbeat.kt:79-104`).
  - `PushTokens.register` sends nothing when signed out (`platform/PushTokens.kt:30-42`).
  - The server-side 403/401 enforcement is claimed only in a comment (`DeviceRoutes.kt:164-168`). It is an unobserved fact gated by `DEVICE_ROUTES_REQUIRE_AUTH`.

## 3. Per-resource authorization and owner scope

- The client puts `user_id = session.userId` (the JWT `sub`) in every PostgREST write and filter:
  - `data/user/UserRepository.kt:120-555`
  - `data/filmes/FilmesTaste.kt:370-513`, `FilmesLists.kt:141-310`, `FilmesReviews.kt:174-277`, `FilmesLibrary.kt:162-238`
  - `ConsentManager.kt:157-254`, through `SupabaseClient` (`VersionChecker.kt:29-83`)
- The real enforcement is server-side RLS (`auth.uid()`). Policies exist only as docs SQL: `docs/database/*.sql`. Examples:
  - `user_app_settings.sql:41-52`, `filmes_taste.sql:177-288`
  - Admin gate `filmes_lists_can_edit()` is SECURITY DEFINER over `filmes_list_admins`/`admins` (`filmes_lists.sql:107-168`). It ships a placeholder admin email (`:124-127`).
  - Announcement preview gate (`app_announcements.sql:119-133`).
  - Whether these are applied in production is a deployment fact.
- Tokens issued by onde-server's own sign-in are sent to Supabase PostgREST as-is. This relies on the shared HS256 secret (server architecture §1).
- `/notifications/match-subscribe` sends only `fixture_id` with the bearer token, no `user_id` (`core/net/OndeServerApi.kt:61-79`).

## 4. Local, process, device, browser and build authority

- **Token storage**
  - Session JSON with the refresh token, plus a separate access token, is kept in plaintext SharedPreferences `OndeAppPrefs` (`SessionStore.kt:146-149`, `core/storage/KeyValueStore.kt:22-39`, `VersionChecker.kt:33-34,77-80`). `userId` is in the same file (`SignedInFollowUp.kt:28`). The PKCE verifier is also there (`SessionStore.kt:153`).
  - No EncryptedSharedPreferences or Keystore.
  - **Backup**: `allowBackup="true"`, and the backup rules and data-extraction rules are empty templates (`Manifest:64-67`, `res/xml/backup_rules.xml:8-13`, `res/xml/data_extraction_rules.xml:6-19`). Session tokens are therefore in cloud backup and device transfer.
  - The wear module also has `allowBackup="true"` (`wear/.../AndroidManifest.xml:14`).
- **Transport**
  - `usesCleartextTraffic="true"` on the app and on wear (`Manifest:74`, `wear/...Manifest:20`). There is no network security config and no pinning or custom TrustManager.
  - `http://` hosts are accepted as site links (`Routes.kt:551`) and as campaign link or image URLs (`CampaignPush.kt:50,76`).
  - `PRIVACY_URL` uses http (`ui/auth/AuthBrand.kt:22`, `ui/profile/ProfileScreen.kt:1085`).
  - The Wear image fetch uses `HttpURLConnection` with redirects on and any URL (`MatchNotificationListenerService.kt:109-134`).
- **Content providers**
  - `FileProvider` is not exported and uses `grantUriPermissions` with `cache-path "."`, which is the whole cache dir (`Manifest:308-316`, `res/xml/provider_paths.xml:3`). It is used for `cache/share/placar-*.png` (`ui/share/ScoreCardSheet.kt:181-183`, `AndroidPhoneActions.kt:90-101`).
  - The Facebook provider is not exported (`Manifest:304-307`).
- **PendingIntents**: all use explicit components with `FLAG_IMMUTABLE`:
  - `MyFirebaseMessagingService.kt:328-363`, `MuteMatchReceiver.kt:102-130`
  - `widget/HeartLive.kt:162-175`, `widget/WidgetRefresh.kt:56-61`
  - `CampaignNotifications.kt:88`, `SportNotifications.kt:112`, wear `MatchNotificationListenerService.kt:84-87`
- **Non-exported receivers**: `MuteMatchReceiver`, `WidgetAlarmReceiver`, `HeartLiveStopReceiver`, wear `WatchMuteReceiver` (`Manifest:221-223,283-288`, `wear Manifest:81-83`).
- **Embedded identifiers and keys**
  - Supabase anon JWT, present twice (`core/net/SupabaseRest.kt:34-35`, `VersionChecker.kt:32`). URL is `login.ondeassistir.tv`.
  - Facebook app id and client token (`strings.xml:7-9`), Google web client id (`strings.xml:5`).
  - AdMob app id (`Manifest:80`).
  - Firebase `google-services.json` is tracked, with an API key present (`app/google-services.json:31`).
  - No signing secrets are tracked. `keystore.properties` is gitignored and loaded from the root (`app/build.gradle.kts:6-33`).
- **Build and release**
  - Release has `isMinifyEnabled` and `isShrinkResources` on (`app/build.gradle.kts:93-105`). No `debuggable` override.
  - `Log.v/d/i` are stripped only in app release (`app/proguard-rules.pro:81-85`). `Log.w/e` remain, for example image URLs and exception messages. There is no strip rule in `wear/proguard-rules.pro`.
  - No token values are logged; only the "set/restored" messages at `VersionChecker.kt:68,81`.
  - FCM payload logs are `Log.d` (`MyFirebaseMessagingService.kt:77-83,138-148`).
  - The server URL is a build property (`app/build.gradle.kts:75-80`).
  - Dependencies: Facebook SDKs are pinned to `latest.release` (`app/build.gradle.kts:152-153`). There is no CI config and no dependency lock or verification metadata in the repo.
- **Obsolete JS-bridge rules**: proguard keeps `@JavascriptInterface` members of `MainActivity` (`proguard-rules.pro:30-37`), but no `addJavascriptInterface` exists in the source.

## 5. Privilege changes, confirmation, revocation, recovery and fallback

- **Session adoption**: any callback fragment, any `adopt` (`UserSession.kt:358-361`), and a re-read on every resume (`PhoneActivity.kt:166-170`, `AppGraph.kt:362-381`). There is no confirmation step when an account switches.
- **Renewal**
  - Mutex-serialized (`UserSession.kt:120-155`).
  - Supabase sessions are carried over to onde-server when `ownSignIn()` is on, and fall back to GoTrue refresh when onde-server is unavailable or refuses (`:158-185`).
  - A refusal only clears the session once the access token has lapsed (`:147-150`).
- **Revocation and sign-out**
  - Clears local state first and then sets `webSignOutPending`.
  - onde-server sessions: `/auth/logout` with the refresh token.
  - Supabase: `/logout?scope=local`, sent only if the access token is still valid.
  - Failures are swallowed (`UserSession.kt:330-355`, `AppGraph.kt:350-358`).
  - FCM tokens are not unregistered on sign-out (`AppGraph.kt:350-358` calls nothing in `PushTokens`).
- **Password recovery**: a link (`type=recovery`) or an OTP (`UserSession.kt:215-246`). The callback path and `EXTRA_RECOVERY` are reachable by any local app (§2).
- **Fallbacks**
  - `OwnAuthUnavailable` (any non-allowlisted status) sends the user to the browser or Supabase implicit flow (`OwnAuthApi.kt:191,256-280`).
  - The forced update fails open: any error returns 0 (`VersionChecker.kt:119-121`, `SplashScreenActivity.kt:87-93`).
  - `SupabaseClient` falls back to the anon key when there is no user token (`VersionChecker.kt:46-55`).
- **Feature switches**: auth modes (native login, own-auth v2) come from Remote Config (`NativeUiSwitch.kt:56-110`). Debug builds force native login on and show diagnostic dialogs (`AndroidPhoneActions.kt:134-157`, `PhoneActivity.kt:255-256`).
- **Mute state**: local SharedPreferences `onde_notification_prefs`. It can be changed from the watch with no confirmation (`MuteMatchReceiver.kt:29-67`).

## 6. Visible in source vs. dependent on unobserved deployment facts

**Visible in source**
- Exported component set and intent filters.
- Extras are copied unfiltered by `route`.
- The callback stores sessions unconditionally; implicit flow to a custom scheme.
- PKCE for Discord.
- Immutable explicit PendingIntents.
- Backup and cleartext configuration; plaintext token storage.
- Log stripping scope.
- Client-side `user_id` comes from an unverified JWT `sub`.

**Depends on unobserved facts**
- RLS policies actually applied: the docs SQL is not proof.
- onde-server enforcement of the token-to-`user_id` binding on the device routes, including the `DEVICE_ROUTES_REQUIRE_AUTH` flag.
- GoTrue redirect allowlist and implicit-flow configuration for `login.ondeassistir.tv`.
- Firebase project credential custody (who can send FCM).
- Google OAuth Android client SHA binding.
- Facebook app settings.
- `assetlinks.json` for app-link verification.
- Wear and phone signing certificate identity, which is what the Data Layer trusts.
- Remote Config values.
- `app_config.android_min_version_code`.
- Contents of `match_videos.videoId` and of server data driving ChannelLauncher packages and links.
- Play App Signing and keystore custody.
