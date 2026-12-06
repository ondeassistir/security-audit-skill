I read the repository without changing anything. There was no network use, no build and no tests run. Source facts only, for `/home/user/audit-src/app` @ `0e3d1440`.

## 1. Product, users, operators, trust-sensitive actions
- **Product.** "Onde Assistir", package `tv.ondeassistir.onde` (`app/build.gradle.kts:68`). It lists sports and films and shows where to watch them. One APK has three front ends, and a Wear OS APK uses the same applicationId (`wear/build.gradle.kts:15`).
  - Native phone app in Compose (`app/src/main/java/tv/ondeassistir/onde/phone/`).
  - Glance home-screen widgets (`.../onde/widget/`).
  - Android TV (`.../onde/tv/`).
  - The WebView shell has been removed; `MainActivity` is now only a link router (`CLAUDE.md:479-485`, `MainActivity.kt:15-27`).
- **Users.** Anonymous viewers and signed-in viewers. Sign-in is Google/Facebook through onde-server, Discord with PKCE through onde-server, or email/Discord through Supabase Auth GoTrue at `https://login.ondeassistir.tv/auth/v1` (`core/session/AuthApi.kt:144`, `OwnAuthApi.kt:53,64,82`, `CLAUDE.md:448-540`).
- **Operators.**
  - The developer/owner signs Play releases locally (`keystore.properties`, which is not in the repo: `app/build.gradle.kts:6-9,24-33`).
  - Firebase Remote Config switches decide which flows are live: `native_social_login`, `native_own_auth_v2`, `native_filmes` (`app/build.gradle.kts:35-62`, `phone/NativeUiSwitch.kt`).
  - onde-server admins send FCM campaigns.
- **Trust-sensitive actions in the app:**
  - Sign-in and the OAuth callback via `ondeassistir://callback`. `NativeAuthCallback.take` keeps a session from any callback (`platform/NativeAuthCallback.kt:36,42`; flagged as open in `CLAUDE.md:204`).
  - Own-code redemption via the `EXTRA_OWN_CODE` intent extra (`phone/PhoneActivity.kt:225-229,296,337`).
  - Token refresh and rotation.
  - FCM token registration and heartbeat (`platform/PushTokens.kt:34`, `platform/AppHeartbeat.kt:56`, `platform/DeviceRoutes.kt:11`).
  - Supabase REST writes to user tables: favorites, lists, reviews, settings (`docs/database/user_*.sql`).
  - Opening external URLs that come from pushes and announcements (`data/notifications/CampaignPush.kt:50,76`, `data/announcements/Announcements.kt:122`).
  - Watch mute messages (`WatchMessageListenerService.kt:19-20`).
  - Age-signal gating of ads (`data/user/AgeSignals.kt`).

## 2. Languages, frameworks, build, runtimes, deployment
- **Languages.** Kotlin. There are 487 `.kt`/`.java` files, 111 of them tests. Two helper scripts are Python: `tools/symbols.py` and `tools/taste_sounds.py`.
- **Build system:**
  - Gradle Kotlin DSL, wrapper 8.13 (`gradle/wrapper/gradle-wrapper.properties`).
  - AGP 8.13.2, Kotlin 2.1.0, google-services 4.4.2, Crashlytics plugin 3.0.8 (`build.gradle.kts:3-7`).
  - `gradle/libs.versions.toml` lists stale versions (AGP 8.10.1, Kotlin 2.0.21) that the module files don't use.
  - Modules `:app` and `:wear` (`settings.gradle.kts`). Version code 502 / name 2.0, shared by both (`gradle.properties:30-31`).
- **SDK levels.**
  - `:app`: compile/target SDK 36, min SDK 26, Java/JVM 17 (`app/build.gradle.kts:22,69-70,107-112`).
  - `:wear`: min SDK 30 (`wear/build.gradle.kts:16`).
- **Release build settings.**
  - `:app`: minify and shrinkResources on (`app/build.gradle.kts:93-99`). No `debuggable` override.
  - `:wear` release: minify on, no signingConfig (`wear/build.gradle.kts:23-30`).
- **Build-time inputs:**
  - `-PondeServerUrl` sets `BuildConfig.ONDE_SERVER_URL` (default `https://api.ondeassistir.tv`).
  - `-PfilmesApiUrl`.
  - `-PondeFilmes`, `-PondeNativeLogin`, `-PondeOwnAuthV2`, `-PondeCrashlyticsUpload` (`app/build.gradle.kts:38-82`).
- **Key libraries (`app/build.gradle.kts:125-212`):**
  - Firebase BOM 34.11.0: messaging, auth, analytics, crashlytics, config.
  - play-services-ads 25.2.0 + Vungle mediation, UMP, play-services-auth, Credential Manager 1.5.0 + googleid.
  - play-services-wearable 19.0.0.
  - Facebook login/sdk pinned to **`latest.release`** (`:151-152`), which is unpinned.
  - supabase-kt BOM 3.2.2 (postgrest-kt, auth-kt), Ktor 3.0.3, kotlinx-serialization.
  - Glance 1.1.1, WorkManager, Compose/TV material, Coil 2.7.0, androidsvg.
  - androidx.webkit 1.12.1, androidx.browser (Custom Tabs).
  - android-youtube-player 12.1.0 (WebView-based).
  - Play app-update/review/age-signals 0.0.6.
- **Wear libraries.** Ktor, Wear Compose, Tiles/ProtoLayout, horologist-tiles (`wear/build.gradle.kts:44-76`).
- **Deployment as visible locally:**
  - Signed AAB to Play, built on the owner's machine. Test APKs are signed with the debug key (`CLAUDE.md:62-70`).
  - Three old AABs are committed: `app/release/app-release1.0-beta.aab`, `app-release1.1.aab`, `app-release1.1.1.aab`. `output-metadata.json` there says versionCode 3.
  - Wear is standalone (`wear/src/main/AndroidManifest.xml:25-27`).
- **Backends the app calls:**
  - onde-server at `api.ondeassistir.tv`. Wear calls `https://api.ondeassistir.tv/partidas` (`wear/.../data/RemoteMatchRepository.kt:24`).
  - Supabase at `https://login.ondeassistir.tv` (`core/net/SupabaseRest.kt:33`).
  - Cloudflare Stream, imagedelivery.net, YouTube, and `http://auth.ondeassistir.tv` for the privacy page over cleartext (`ui/auth/AuthBrand.kt:22`, `ui/profile/ProfileScreen.kt:1085`).

## 3. Entry points and subsystem boundaries

### Phone manifest (`app/src/main/AndroidManifest.xml`)
- **Application flags.** `allowBackup="true"` with template (empty) `backup_rules`/`data_extraction_rules` (`:64-67`, `res/xml/backup_rules.xml`, `res/xml/data_extraction_rules.xml`). `usesCleartextTraffic="true"` (`:74`). There is no networkSecurityConfig and no `res/xml/network_security_config*`.
- **Exported entry points:**
  - `com.facebook.CustomTabActivity`, exported, scheme `@string/fb_login_protocol_scheme` (`:113-122`).
  - `SplashScreenActivity`, LAUNCHER (`:124-132`).
  - `tv.TvLauncherActivity`, LEANBACK (`:135-146`).
  - `MainActivity`, exported link router (`:164-199`), with three filters:
    - `https://www.ondeassistir.tv/.*` with `autoVerify` (App Link).
    - `ondeassistir://callback`.
    - `ondeassistir://open`.
  - `MyFirebaseMessagingService`, permission `c2dm.SEND` (`:201-209`).
  - `WatchMessageListenerService`, exported, `wear://*/onde/mute-match` (`:226-233`).
  - Widget receivers `SoccerWidgetReceiver`, `FavoritesWidgetReceiver`, `HeartTeamWidgetReceiver`, exported for APPWIDGET_UPDATE (`:235-280`).
  - `HeartWidgetConfigActivity`, exported for APPWIDGET_CONFIGURE (`:260-268`).
- **Not exported:**
  - `PhoneActivity`, singleTask (`:154-160`), receiving extras `EXTRA_PATH`/`OWN_CODE`/`SIGNED_IN`/`RECOVERY` (`phone/PhoneActivity.kt:287-300`).
  - `ForcedUpdateActivity` (no filter).
  - `MuteMatchReceiver`, `WidgetAlarmReceiver`, `HeartLiveStopReceiver`.
  - FacebookContentProvider (`:304-307`).
  - FileProvider `tv.ondeassistir.onde.fileprovider` with grantUriPermissions; its only path is `cache-path "."` (`:308-316`, `res/xml/provider_paths.xml:3`).
- **Embedded identifiers (manifest).** AdMob app ID (`:78-80`); Facebook app ID and client token in meta-data (`:296-297`).

### Routing
- `MainActivity.onCreate`/`onNewIntent` call `PhoneActivity.route` (`MainActivity.kt:16-26`, `PhoneActivity.kt:329-357`).
- `LinkRouter` lives at `phone/navigation/Routes.kt:381`; `sitePath` at `:539` accepts `http://www.ondeassistir.tv` (`:551`); `fromDeepLink` at `:558`.
- `NativeAuthCallback.isCallback`/`take` are at `platform/NativeAuthCallback.kt:36,42`.

### FCM
- `onMessageReceived` at `MyFirebaseMessagingService.kt:76`, `onNewToken` at `:171`.
- Campaign extras are read in `PhoneActivity.kt:190-208`.

### WebViews
- `CloudflareStreamVideo` uses JS + DOM storage and no WebViewClient, loading `iframe.videodelivery.net/$videoId` (`phone/platform/StreamVideo.kt:19-35`).
- The YouTube player library (`platform/YouTubeVideo.kt`).
- No `addJavascriptInterface` remains in main sources. ProGuard still keeps `@JavascriptInterface` members of `MainActivity` (`app/proguard-rules.pro:30-37`).

### Session and storage
- Sessions are kept in SharedPreferences `OndeAppPrefs`, MODE_PRIVATE and unencrypted (`core/storage/KeyValueStore.kt:21-39`, `core/session/SessionStore.kt:8-13`).
- `VersionChecker` reads the key `supabase_access_token` (`VersionChecker.kt:33-34`).

### Embedded keys (values not printed)
- Supabase anon JWT, present at `core/net/SupabaseRest.kt:34-35` and duplicated at `VersionChecker.kt:32`.
- Firebase API key, present in `app/google-services.json:31` (project `onde-6f794`).
- `server_client_id`, `facebook_app_id` and `facebook_client_token`, present at `res/values/strings.xml:5,7,9`.

### Logging
- 101 `Log.*` calls in main sources.

### Wear (`wear/src/main/AndroidManifest.xml`)
- `usesCleartextTraffic="true"` (`:20`).
- Exported `presentation.MainActivity` (`:38-48`).
- `MatchTileService`, BIND_TILE_PROVIDER (`:51-63`).
- `MatchNotificationListenerService`, exported, `wear://*/onde/match-notification` (`:68-78`; handler at `notification/MatchNotificationListenerService.kt:40-41`).
- `WatchMuteReceiver`, not exported (`:81-83`).

### Subsystems
- `phone/core/{net,session,storage}` (HTTP, auth, persistence).
- `phone/data/*` (repositories).
- `phone/ui/*` (screens).
- `phone/platform/*` (Android glue: push, ads, auth providers, heartbeat).
- `widget/` (Glance + WorkManager).
- `tv/`.
- `wear/`.
- `docs/database/*.sql`: SQL the owner runs in Supabase, which defines user tables and RLS context.

## 4. Offline build/test commands (not run)
These are documented in `CLAUDE.md:43-70`:
- `./gradlew :app:compileDebugKotlin`
- `./gradlew :app:testDebugUnitTest` (about 671 Robolectric tests; the test app is a plain `Application`, per `app/src/test/resources/robolectric.properties`)
- `./gradlew :app:testDebugUnitTest --tests '<pattern>'`
- `./gradlew :wear:testDebugUnitTest` (`wear/src/test`)
- `assembleRelease` with the injected debug-keystore signing props

**Write locations:**
- `app/build/`, `wear/build/` (results in `app/build/test-results/testDebugUnitTest/*.xml`).
- `.gradle/`, `.kotlin/`, `~/.gradle/` (wrapper dist and caches).
- `~/.android/` (debug keystore).
- Robolectric's android-all jars are cached under `~/.m2` or similar.

**Target-controlled inputs these commands process:**
- `*.gradle.kts`: arbitrary Kotlin script code. It loads `keystore.properties` if present (`app/build.gradle.kts:6-9`).
- `gradle.properties`, `gradle/wrapper/gradle-wrapper.properties` (distribution URL) and the committed `gradle/wrapper/gradle-wrapper.jar`.
- `settings.gradle.kts`: plugin repositories and the foojay toolchain resolver 0.10.0.
- `google-services.json`, read by the plugin.
- ProGuard rules.
- Test fixtures in `app/src/test/resources/{backend,filmes-api}`.

**Offline is not viable as configured.** Builds resolve dependencies from Google/Maven Central/Plugin Portal, including the dynamic `latest.release` Facebook dependency, and the foojay resolver may download JDKs.

## 5. Comparable software and protocols (source-grounded)
- **Supabase Auth (GoTrue) and supabase-kt `auth-kt`.** The app uses `/auth/v1` directly, and onde-server reimplements GoTrue token semantics (`core/session/AuthApi.kt:144`, `CLAUDE.md:514-540`).
- **OAuth 2.0 PKCE S256 for native apps (RFC 7636 / RFC 8252 pattern).** `core/session/Pkce.kt`, `OwnAuthApi.kt:53`, with the custom-scheme redirect `ondeassistir://callback`.
- **Android App Links** (`autoVerify`) for `www.ondeassistir.tv`.
- **Firebase Cloud Messaging and the Wear Data Layer message APIs**, as used in standard Google samples.
- No other source-grounded comparison.

## 6. Missing toolchains and runtime limits
- Java and javac are present at `/usr/bin`. A system Gradle 8.14.3 is at `/opt/gradle`, which doesn't match the wrapper's 8.13.
- **No Android SDK.** `ANDROID_HOME` is unset and `/opt/android-sdk` is absent; `CLAUDE.md:52-55` says to download it, which is not allowed here.
- No `~/.gradle/caches`, no `~/.gradle/wrapper/dists`, no `~/.m2`, no `~/.android` (so no debug keystore).
- No `local.properties` and no `keystore.properties`.
- No emulator or adb.
- Consequence: you can't compile, run unit tests, Robolectric, lint, or build an APK/AAB without network access. Analysis is limited to static source reading, plus inspection of the committed AABs (`app/release/*.aab`) as zip archives.
