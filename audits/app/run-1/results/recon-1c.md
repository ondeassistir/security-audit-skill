# Recon 1c: entry surfaces, copies and sinks — ondeassistir/app @ 0e3d1440

## 1. Deep links and exported activities (mobile, local IPC)

**`MainActivity`** is exported with no UI (`app/src/main/AndroidManifest.xml:164-199`). It accepts three link filters:
- `https://www.ondeassistir.tv/*` with `autoVerify` (`:171-181`)
- `ondeassistir://callback` (`:183-188`), a custom scheme any app can also register
- `ondeassistir://open` (`:193-198`), also a custom scheme

`MainActivity.kt:18,24` passes every intent to `PhoneActivity.route` (`phone/PhoneActivity.kt:329-358`). Paths below are under `app/src/main/java/tv/ondeassistir/onde/` unless they start with `wear/` or `app/`.

**Extras copied into a private activity.** `route` copies all of the caller's extras into the intent it builds for the non-exported `PhoneActivity` (`PhoneActivity.kt:332`; `:155-156` declares it not exported). An external app can therefore set any internal extra:
- **`EXTRA_PATH`** (`:287`, read at `:321`): only reaches native pages through `LinkRouter.resolve`. Limited.
- **`EXTRA_OWN_CODE` / `EXTRA_OWN_PROVIDER`** (`:225-232`): calls `redeemOwnCode`. The redeem needs a stored PKCE verifier no older than 15 minutes (`core/session/SessionStore.kt:186-192`). An attacker could only use this while a Discord sign-in is pending, and the verifier is consumed even when the code is not the user's.
- **`EXTRA_SIGNED_IN` / `EXTRA_SIGN_IN_ERROR`** (`:242-251`): fake sign-in analytics, and an attacker-chosen string in a snackbar when `loginMode=="on"`.
- **`EXTRA_RECOVERY=true`** (`:216-218`): `passwordRecoveryReturned()` (`core/session/UserSession.kt:221-224`) opens the "new password" sheet for whoever is signed in, with no current-password check. The password update then uses the existing session (`UserSession.kt:240-246`).
- **`CampaignNotifications.EXTRA_TYPE` + `EXTRA_LINK`** (`PhoneActivity.kt:190-200`): the link goes to `openWebPath` or `openExternal`. `openExternal` (`phone/platform/AndroidPhoneActions.kt:48-70`) parses any URI and starts `ACTION_VIEW`, preferring non-browser apps. `openWebPath` (`:72-76`) accepts any string starting with `http`, so it opens the URL in a Custom Tab as given. Analytics extras are also forgeable (`:191-197`, `:205-206`).
- Later intents take the same path through `onNewIntent` (`PhoneActivity.kt:176-182`).

**Callback session injection.** `NativeAuthCallback.take` (`phone/platform/NativeAuthCallback.kt:42-64`) handles any `ondeassistir://callback` link:
- `?own_code=` / `?own_error=` (`:46-50`) clears the OAuth-started mark.
- The fragment is parsed (`core/session/StoredSession.kt:100-117`) into `access_token`, `refresh_token`, `expires_*` and `type`. The JWT is decoded with no signature check; only `sub` and `exp` are needed (`core/session/UserSession.kt:427-440`).
- With `type=recovery` the session is **written unconditionally** (`NativeAuthCallback.kt:55-57`).
- Otherwise the session is written even when no sign-in was started here (`:60-61`; the `startedHere` check only decides the UI outcome).
- `SessionStore.write` (`core/session/SessionStore.kt:142-146`) replaces `supabase_session` and `supabase_access_token` in `OndeAppPrefs`.

**Effect:** any browser page or app can fire the link and replace the user's session with another account's tokens (login CSRF). The app then uses that token for all writes:
- Supabase REST: `core/net/SupabaseRest.kt:281-283`
- onde-server: `core/net/OndeServerApi.kt:92-110`
- device routes: `phone/platform/DeviceRoutes.kt:27-48`
- the push-token and heartbeat bodies carry that `user_id` (`phone/platform/PushTokens.kt:34-37`, `phone/platform/AppHeartbeat.kt:79-101`)

**Sign-in tokens in a custom-scheme fragment.** The Supabase implicit OAuth flow is `authorizeUrl` → `redirect_to=ondeassistir://callback` (`core/session/AuthApi.kt:149,158-159`). The password-reset redirect uses the same callback (`UserSession.kt:215-218`). Tokens arrive in the fragment of a scheme other apps can register. Only the Discord path to onde-server uses PKCE (`UserSession.kt:286-296`, `core/session/Pkce.kt`, `core/session/OwnAuthApi.kt:52-53`).

**Link parsing:**
- `LinkRouter.sitePath` (`phone/navigation/Routes.kt:539-546`) accepts http and https site prefixes, with a `/` or `?` boundary (`:551`) and `ondeassistir://open`.
- `fromDeepLink` (`:558-572`) rewrites `/match_details?id=` to `/match/$id`.
- `resolve` (`:413-437`) and `resolvePage` (`:439-495`) URL-decode segments (`:398-399`). Filmes ids are regex-checked (`:497-533`).
- A path with no native page opens `SITE_URL + SitePaths.forWebsite(path)` in a Custom Tab (`PhoneActivity.kt:351-370`), so it stays on that host.

**Other exported components:**
- `com.facebook.CustomTabActivity` with the scheme `fb<appid>` (`app/src/main/AndroidManifest.xml:113-122`).
- `SplashScreenActivity` and `tv.TvLauncherActivity` (launcher only; neither reads the intent).
- `widget.HeartWidgetConfigActivity` (`:260-268`, exported, no permission). It takes any `EXTRA_APPWIDGET_ID` (`widget/HeartWidgetConfigActivity.kt:80-83`) and writes Glance state for it (`:109-122`).
- Three widget receivers (`:235-280`). Glance callbacks: `widget/SoccerWidget.kt:133-139`, `widget/FavoritesWidget.kt:110`.
- Not exported: `MuteMatchReceiver`, `WidgetAlarmReceiver`, `HeartLiveStopReceiver`, FileProvider and FacebookContentProvider.

## 2. FCM messages (cloud events)

`MyFirebaseMessagingService` is exported and protected by the `c2dm.SEND` permission (`app/src/main/AndroidManifest.xml:201-209`).

**Logging:** `onMessageReceived` logs the whole data payload (`MyFirebaseMessagingService.kt:82`) and its fields (`:138-148`, `:417-423`). Release builds strip `Log.d/i/v` (`app/proguard-rules.pro:78-84`); `w/e` stay.

**Campaign pushes** (`phone/data/notifications/CampaignPush.kt:67-88`):
- `url`/`link` become `Destination.Page`, `WebPage` or `External` (any http or https URL) (`:44-53`).
- **Every unknown key is copied as an intent extra** (`:86`; `phone/platform/CampaignNotifications.kt:115`) onto the `PhoneActivity` PendingIntent (`:105-123`, `:88`, immutable). A push can therefore set `EXTRA_RECOVERY`, `EXTRA_OWN_CODE`, `EXTRA_PATH` and similar.
- `imageUrl` (http or https) is fetched through Coil (`CampaignNotifications.kt:126-142`).

**Sport pushes:** `path` must start with `/` and `image` with `https` (`phone/data/notifications/SportAlerts.kt:79-92`). The PendingIntent is built at `phone/platform/SportNotifications.kt:112,130-135`.

**Soccer pushes:**
- `matchId` is put into `https://www.ondeassistir.tv/match_details?id=$matchId` (`MyFirebaseMessagingService.kt:317-322`) on an explicit, immutable PendingIntent (`:328-343`).
- `matchImageUrl` goes to Coil `.data(imageUrl)` with no scheme filter (`:500-509`).
- Title, body, tag and group are copied into the mute broadcast extras (`:348-363`) and **forwarded to the watch** (`:455-492`).

**Token refresh:** `onNewToken` → `PushTokens.register` → `POST /register-fcm-token` (`PushTokens.kt:30-37`).

## 3. Wear data layer and watch inputs

**Phone `WatchMessageListenerService`** (exported, path prefix `/onde/mute-match`, `app/src/main/AndroidManifest.xml:226-233`): JSON `fixtureId`/tag/group → `MuteMatchReceiver.muteMatch` (prefs `onde_notification_prefs`) and a notification cancel (`WatchMessageListenerService.kt:19-38`). The source node is not checked; platform same-signature delivery is the only control.

**Watch `MatchNotificationListenerService`** (`wear/src/main/AndroidManifest.xml:68-78`): JSON from the phone → a notification (`wear/.../notification/MatchNotificationListenerService.kt:40-54`). It then downloads `matchImageUrl` with `HttpURLConnection` (`:109-133`):
- follows redirects
- cleartext is allowed (`wear/src/main/AndroidManifest.xml:20`)
- no size cap; `decodeStream`
- logs the URL at warning level

**`WatchMuteReceiver`** (not exported) sends `/onde/mute-match` back to the phone (`wear/.../notification/WatchMuteReceiver.kt:40-58`).

**Watch HTTP:**
- Anonymous `https://api.ondeassistir.tv/partidas` (`wear/.../data/RemoteMatchRepository.kt:24`).
- `Broadcast.appPackage`/`link` from that feed → `getLaunchIntentForPackage`, the Play Store or `ACTION_VIEW` of any link (`wear/.../presentation/ChannelLauncher.kt:22-46`).
- The tile service is protected by `BIND_TILE_PROVIDER`.

## 4. Server and database data reaching sinks

**Clients:**
- Ktor `PhoneHttp` with default TLS (`core/net/PhoneHttp.kt:16-27`).
- `OndeServerApi` at `BuildConfig.ONDE_SERVER_URL`, default `https://api.ondeassistir.tv` (`app/build.gradle.kts:76-80`).
- Supabase REST at `https://login.ondeassistir.tv` (`core/net/SupabaseRest.kt:32-35`).
- A legacy supabase-kt client (`VersionChecker.kt:29-83`).
- `HttpPostRequest` is unused.

**PostgREST `or()` strings built from values:**
- `phone/data/soccer/SoccerPagesRepository.kt:208`: deep-link team slug → `TeamSlugs.normalize`.
- `phone/data/nfl/NflRepository.kt:363`, `phone/data/nba/NbaRepository.kt:333`, `phone/data/volley/VolleyRepository.kt:339`, `phone/data/user/UserRepository.kt:435,521`: ids.
- `isIn` quotes reserved characters (`SupabaseRest.kt:63-64,103-107`). `or`/`filter` do not.
- Reach is limited to the victim's own read queries under RLS.

**Edge function, RPC and Filmes API:**
- TMDB edge function with the user's search term (`phone/data/filmes/FilmesRepository.kt:657,674`).
- RPC `filmes_review_authors` (`phone/data/filmes/FilmesReviews.kt:174`).
- `FILMES_API_URL` (`phone/data/filmes/FilmesApi.kt:30`).

**`openExternal` fed by database or API values:**
- channel links (`phone/ui/details/WatchOptions.kt:128`)
- volley score-sheet and report URLs (`phone/ui/volley/VolleyMatchScreen.kt:253-254`)
- Filmes links (`phone/ui/filmes/FilmesTitleScreen.kt:156`)
- tennis links (`phone/ui/tennis/TennisHome.kt:132`)
- announcement `External` (`phone/data/announcements/Announcements.kt:118-131`; `phone/ui/announcements/AnnouncementSheet.kt:141`)

**TV:** `tv/channels/ChannelLauncher.kt:30-100` opens the broadcast's package, `market://` or a web intent for its link. `TvForcedUpdateScreen.kt:97` opens `market://`.

**WebView:** only `CloudflareStreamVideo` (`phone/platform/StreamVideo.kt:19-39`):
- JavaScript and DOM storage on, autoplay without a gesture
- no `WebViewClient`, no JavaScript bridge
- URL is `https://iframe.videodelivery.net/$videoId`, with `videoId` taken from `match_videos` rows (`phone/ui/soccer/details/SoccerMatchScreen.kt:518`)

The proguard file still keeps `@JavascriptInterface` on `MainActivity` (`app/proguard-rules.pro:30-36`), but that is stale; no bridge is left. The YouTube player library uses an origin of `https://<packageName>` (`phone/platform/YouTubeVideo.kt:207`).

**Other external inputs:**
- Remote Config flags `native_filmes`, `native_social_login` and `native_own_auth_v2` (`phone/NativeUiSwitch.kt:89-100`).
- Forced update from `app_config` (`VersionChecker.kt:104-122`, `SplashScreenActivity.kt:50-65`).
- Ads (AdMob plus Liftoff mediation) and UMP consent.

## 5. Token and credential storage, and copies

The session lives in `OndeAppPrefs` under `supabase_session` (full JSON with `refresh_token`) and `supabase_access_token` (`core/session/SessionStore.kt:200-208`, `core/storage/KeyValueStore.kt:232-250`):
- plain `MODE_PRIVATE` SharedPreferences, no encryption
- the PKCE verifier sits in the same file (`SessionStore.kt:182-183`)

Other copies of the token:
- an in-memory copy in the legacy `SupabaseClient` (`VersionChecker.kt:62-82`)
- the `UserSession` StateFlow
- headers for Supabase, onde-server and `DeviceRoutes`

**Backup:** `allowBackup="true"` and the backup and data-extraction rules are empty templates (`app/src/main/AndroidManifest.xml:64-67`; `app/src/main/res/xml/backup_rules.xml`, `data_extraction_rules.xml`), so the session prefs are included in backup and device transfer. The watch also has `allowBackup=true`.

**Native sign-in:**
- Google ID token via Credential Manager → `/auth/google` (`phone/platform/NativeProviderSignIn.kt:108-136`).
- Facebook access token → `/auth/facebook`.
- Error types are logged at warning level (`:128-153`).
- A test-mode dialog shows sign-in details as selectable text (`AndroidPhoneActions.kt:134-156`).

## 6. Files and content providers

- FileProvider `tv.ondeassistir.onde.fileprovider` covers `cache-path "."`, i.e. the whole cache directory (`app/src/main/res/xml/provider_paths.xml:3`).
- The only grant is the score-card PNG in `cache/share/` (`phone/ui/share/ScoreCardSheet.kt:181-183`; `AndroidPhoneActions.kt:90-104`), shared with a read grant and ClipData.
- Widget images are cached in `cacheDir` under a hashed URL key (`widget/core/WidgetImages.kt:35-96`).
- Widget state files live in `filesDir/datastore` (`widget/WidgetStateDefinition.kt:62-63`).
- The screenshot callback only triggers a UI offer (`phone/platform/ScreenCaptures.kt:27-31`).

## 7. Network security and TLS

- `usesCleartextTraffic="true"` on the phone (`app/src/main/AndroidManifest.xml:74`) and the watch (`wear/src/main/AndroidManifest.xml:20`). There is no `network_security_config` and no pinning.
- Cleartext paths that are reachable:
  - `http://www.ondeassistir.tv` and `http://ondeassistir.tv` are accepted as site links (`Routes.kt:551`)
  - campaign `External` and image URLs over http (`CampaignPush.kt:50,76`)
  - `openWebPath` keeps an `http` URL as given (`AndroidPhoneActions.kt:74`)
  - the privacy link is `http://auth.ondeassistir.tv/fb/fb-privacy.html` (`phone/ui/auth/AuthBrand.kt:22`, `phone/ui/profile/ProfileScreen.kt:1085`)
  - the watch image fetch

## 8. Embedded keys (values not reproduced)

- Supabase anon JWT (`role=anon`, expiry in 2035), in two places: `core/net/SupabaseRest.kt:34-35` and `VersionChecker.kt` near line 32.
- Firebase API key and OAuth clients in `app/google-services.json:15-39` (committed).
- Facebook app ID and **client token** in `app/src/main/res/values/strings.xml:7-9`, also referenced at `app/src/main/AndroidManifest.xml:296-297`.
- Google server client ID at `strings.xml:5`.
- AdMob app ID at `app/src/main/AndroidManifest.xml:80`.
- Cloudflare Images account hash, repeated in URLs (for example `wear/.../data/MatchDto.kt:200-203`).

These are all client-public keys. No service-role key, keystore or `.env` file is tracked; `keystore.properties` is gitignored and loaded at `app/build.gradle.kts:5-10`.

## 9. Build, release and dependencies

- **Release:** `isMinifyEnabled` and `isShrinkResources` are on and nothing sets `debuggable` (`app/build.gradle.kts:93-105`). The watch release has minify on (`wear/build.gradle.kts:23-29`), but there is no `wear/proguard-rules.pro`, so its logs are not stripped.
- **Build-time URLs:** `-PondeServerUrl` and `-PfilmesApiUrl` can point the build at another server (`app/build.gradle.kts:76-80`).
- **Dynamic dependency versions:** `facebook-login:latest.release` and `facebook-android-sdk:latest.release` (`app/build.gradle.kts:152-153`).
- **Pre-release dependencies:** `age-signals:0.0.6` and `core-splashscreen:1.2.0-alpha02`.
- **Repositories:** google (group-filtered) and mavenCentral, with `FAIL_ON_PROJECT_REPOS` (`settings.gradle.kts:1-23`).
- **Tooling:** `gradle-wrapper.jar` is committed; `distributionUrl` has no SHA-256 (`gradle/wrapper/gradle-wrapper.properties:4`).
- There is no CI configuration. `.idea/` files are tracked.

## 10. Parallel paths to the same effect

**Session replaced:**
1. the callback fragment (`NativeAuthCallback.kt:55-61`)
2. `type=recovery` (`:55-57`)
3. own-code redeem (needs the verifier)
4. legacy `fromAccessToken` read from prefs (`SessionStore.kt:137-138`)

**Arbitrary URL opened:**
1. extras forwarded through exported `MainActivity` (`EXTRA_LINK`)
2. campaign push links and unknown-key extras
3. announcement links
4. channel and volley links from the database
5. TV and watch broadcast links

**Recovery UI forced:** `EXTRA_RECOVERY` sent by another app through `MainActivity`; a campaign push extra; a real recovery callback.

**Watch notification content:** FCM data → phone notification → data layer → watch fetch of an attacker-chosen URL if the FCM sender is compromised.

**Mute state:** `MuteMatchReceiver` (not exported, immutable PendingIntent) and the data-layer mute message.
