I read the build files, manifests, tests, packaging and docs, and checked what this machine provides. Everything below is from reading files and probing the host: I ran no builds or tests, made no network calls and wrote no files. The one thing that matters most: the runnable test suite cannot run offline yet. There is no Android SDK at `/opt/android-sdk`, the Gradle cache is essentially empty, and Robolectric downloads its `android-all` jars at runtime.

## 1. Offline tests and fixtures that check trust boundaries
**Test harness:** about 108 JVM/Robolectric unit tests under `app/src/test/java`, one Wear test (`wear/src/test/.../wear/data/MatchMappingTest.kt`), and one placeholder instrumented test (`app/src/androidTest/.../ExampleInstrumentedTest.kt`).
- `app/src/test/resources/robolectric.properties` swaps in a plain `android.app.Application` so the AdMob SDK makes no network calls during tests.
- `FakeBackend.kt` (`app/src/test/java/tv/ondeassistir/onde/phone/FakeBackend.kt`) is a Ktor `MockEngine` that plays canned PostgREST, Supabase Auth and onde-server rows. It records every request and every write, including the Bearer token sent (`Write.token`). It can simulate refusals (`failWritesWith`, `failReads`, `missingColumns`). 27 test files use it.
- The data it plays is in `app/src/test/resources/backend/rest/*.json`, `backend/server/*.json` and `filmes-api/*.json`. All of it is dummy data, written for a clock pinned to 2026-10-03T18:00Z.

**Tests that already touch trust boundaries (all dummy data, MockEngine only, no real hosts):**
- **Auth and session**
  - `phone/core/session/StoredSessionTest.kt`: tokens in the callback fragment, the account taken from the token.
  - `OwnSignInTest.kt`: Discord PKCE verifier, refusal versus fallback, rotated-token races.
  - `OwnAuthSessionTest.kt`: a proxy's error page never ends the session; the user comes from the session.
  - `SessionManagerTest.kt`: refresh tokens work once; sign-out tells the WebView.
  - `phone/ui/auth/ProviderSignInTest.kt`.
- **Deep links and callbacks**
  - `phone/platform/NativeAuthCallbackTest.kt`: one-time code, foreign links are not callbacks, reset links.
  - `phone/navigation/LinkRouterTest.kt`: host and path allowlist, http/https and bare-host variants.
  - `MainActivityRouteTest.kt`: an unknown site page goes to the external browser, an orphan sign-in callback.
  - `phone/PhoneActivityLaunchTest.kt`.
- **Device routes**
  - `phone/platform/DeviceRoutesTest.kt`: the token is attached only when signed in, one retry after a 401, no FCM registration when signed out.
  - `AppHeartbeatTest.kt`.
- **FCM payload parsing**
  - `phone/data/notifications/CampaignPushTest.kt` and `SportPushTest.kt` ("what is missing or unsafe is left out").
  - `phone/platform/CampaignNotificationsTest.kt` (another site's link goes to the browser).
- **WebView**
  - `phone/platform/YouTubeVideoTest.kt`: the player is loaded at the app's address.
- **Wear:** `MatchMappingTest.kt` is pure JUnit.

**Gap:** nothing tests exported-component intent spoofing, the `FileProvider`, the JS bridge, or the Wear `/onde/mute-match` path. New Robolectric tests on the same harness could cover them with dummy data.

**Running these needs, before any isolation:** Android SDK platform 36, build-tools, the AGP 8.13.2 and Kotlin 2.1.0 plugins, every Maven dependency, and Robolectric `android-all` for SDK 34 and 36. None of it is on disk. A pre-seeded, read-only Gradle and Robolectric cache, run with `--offline` and `robolectric.offline=true`, would be required.

## 2. Processes that could use an isolated loopback-only network namespace
- **Gradle unit tests** (`:app:testDebugUnitTest`, `:wear:testDebugUnitTest`), once the caches above are pre-seeded. The tests use Ktor `MockEngine`, not sockets, so even loopback is not needed.
- **`tools/taste_sounds.py`**: local audio synthesis plus `ffmpeg` (`tools/taste_sounds.py:105`). It writes into `app/src/main/res/raw` (line 21) and the system temp directory (line 94), so it would need to run against a scratch copy, not the target.
- **Not usable offline:** `tools/symbols.py:78-80` fetches from raw.githubusercontent.com and writes into the source tree (line 108).
- No mock-server or compose overlays exist in the repo. There is no Docker, CI config or environment overlay.

## 3. Commands that fetch, publish, or touch shared state (all prohibited this run)
- **Every `./gradlew` or `gradle` invocation** while caches are cold:
  - It downloads the Gradle 8.13 distribution (`gradle/wrapper/gradle-wrapper.properties:5`).
  - It resolves plugins and libraries from Google, Maven Central and the Gradle Plugin Portal, plus the foojay toolchain resolver (`settings.gradle.kts:2-14`).
  - Facebook uses `latest.release`, a dynamic version that is non-reproducible and a supply-chain risk (`app/build.gradle.kts:152-153`).
  - Robolectric fetches `android-all` (noted at CLAUDE.md:56).
- **Release builds** (`assembleRelease` / `bundleRelease`): Crashlytics uploads the R8 mapping to Firebase by default (`app/build.gradle.kts:66,102-104`; task `uploadCrashlyticsMappingFileRelease`). `google-services` processes `app/google-services.json`.
- **SDK setup** (CLAUDE.md:52-57): `sdkmanager` and the dl.google.com download.
- **`tools/symbols.py`** (network).
- **Git pushes and production operations:** `git push` (CLAUDE.md working rules), `adb install/shell` against devices (`docs/tv-app.md:485-492`, `docs/native-rollout.md:59,130`), Remote Config publishing and Play uploads (`docs/native-rollout.md`).
- **SQL in `docs/database/*.sql`**: written for the live Supabase/onde-server database.
- **Any call to** api.ondeassistir.tv, login.ondeassistir.tv, Firebase, AdMob/Liftoff, Facebook or Google identity.

## 4. Deployed controls that source cannot establish (needs_validation if decisive)
- **Feature-flag state.** Release builds default `NATIVE_FILMES`, `NATIVE_LOGIN` and `OWN_AUTH_V2` to `"remote"` (`app/build.gradle.kts:81-83`). Their values come from Firebase Remote Config (`native_filmes`, `native_social_login`, `native_own_auth_v2`) at `phone/NativeUiSwitch.kt:24-42,93-104`, so live console values decide whether native sign-in and own-auth v2 are active.
- **Shipping APK 101 build flags.** CLAUDE.md:66-70 says test APKs are release builds signed with the debug key, built with properties such as `-PondeNativeLogin=true` (CLAUDE.md:463). The exact `-P` overrides for APK 101 (`ondeServerUrl`, `filmesApiUrl`, login mode) are not recorded.
- **Play-store release signing.** It uses `keystore.properties`, which is gitignored and missing (`app/build.gradle.kts:6-10,25-34`). The user builds it locally (CLAUDE.md:71).
- **The `:wear` release has no `signingConfig` at all** (`wear/build.gradle.kts:22-29`).
- **App-link verification.** `autoVerify` is set for `https://www.ondeassistir.tv` (`app/src/main/AndroidManifest.xml:171-179`). Whether `assetlinks.json` is served and which certificate fingerprints it lists cannot be seen from source.
- **Server-side checks the app relies on:**
  - onde-server token checks and its `/register-fcm-token` and `/app/heartbeat` authorization.
  - Supabase RLS behind the embedded anon key.
  - Google OAuth Android client SHA-1s (CLAUDE.md:458).
  - Firebase FCM sender restrictions.
  - Restrictions on the `google-services.json` API key.
- **Cloud-backup exposure.** `allowBackup="true"` with empty backup and data-extraction rules (`AndroidManifest.xml:64-67`; `res/xml/backup_rules.xml`, `data_extraction_rules.xml`). Whether session tokens actually land in backups depends on runtime storage paths.
- **Cleartext.** `usesCleartextTraffic="true"` on both apps (`app/src/main/AndroidManifest.xml:74`, `wear/src/main/AndroidManifest.xml:20`), with no `networkSecurityConfig`. There are hardcoded http URLs: the privacy page at `phone/ui/auth/AuthBrand.kt:22` and `phone/ui/profile/ProfileScreen.kt:1085`. Push and announcement links accept http (`data/notifications/CampaignPush.kt:50,76`; `data/announcements/Announcements.kt:122`).
- **Release log stripping and minification** are configured (`app/proguard-rules.pro:79-85`; `isMinifyEnabled` at `app/build.gradle.kts:94`, `wear/build.gradle.kts:24`). Whether they take effect needs the shipped binary.

**Embedded values (presence only):**
- Supabase anon JWT: `phone/core/net/SupabaseRest.kt:34-35`.
- Firebase API key and OAuth client IDs: `app/google-services.json:10,17,25,29-31,38`.
- Facebook app ID and client token, via string resources: `AndroidManifest.xml:296-297`.
- The public default debug-keystore password and test-key hashes: CLAUDE.md:65-70,463-466. These are not secret.

**Stale committed artifacts:** `app/release/*.aab` (1.0-beta, 1.1, 1.1.1) and `output-metadata.json` (versionCode 3). These are not the APK 101 path.

## 5. Final source path per deployment mode (only where the repo fixes it)
- **onde-server base:** `BuildConfig.ONDE_SERVER_URL`, defaulting to `https://api.ondeassistir.tv` unless `-PondeServerUrl` is passed (`app/build.gradle.kts:76-77`). It is used by `phone/core/net/OndeServerApi.kt:83`, `phone/core/session/OwnAuthApi.kt:39` and `tv/data/RemoteTvMatchRepository.kt:26`.
- **Filmes API:** defaults to `https://api.ondeassistir.tv/filmes/v1` (`app/build.gradle.kts:79-80`), used in `phone/data/filmes/FilmesApi.kt:30`.
- **Wear:** hardcoded `https://api.ondeassistir.tv` at `wear/.../data/RemoteMatchRepository.kt:24`.
- **Supabase / auth:** `https://login.ondeassistir.tv` (`SupabaseRest.kt:33`; `AuthApi.kt:144`).
- **Entry points:**
  - Phone launcher: `.SplashScreenActivity` (`AndroidManifest.xml:125-130`).
  - TV: `.tv.TvLauncherActivity` (LEANBACK, :136-144).
  - Deep links: `.MainActivity` (:165-197), which also hosts the WebView.
  - Native screens: `.phone.PhoneActivity` (:155).
  - Wear: `wear/src/main/AndroidManifest.xml`.
- **Version:** `ondeVersionCode=502` and `2.0` for both modules (`gradle.properties:30-31`).
- **Not fixed by the repo:** the Remote Config flags, the `-P` overrides used for APK 101, and the release signing key.

## 6. Can this machine enforce the required sandbox?
Root, kernel 6.18, no seccomp, `NoNewPrivs=0`.

| Control | Status |
|---|---|
| No external network | Available. `unshare -n` gives a namespace with only `lo` (verified). Unprivileged user namespaces work (`unshare -Urn`). |
| Read-only target and toolchain mounts | Available. `unshare -m` with a bind remount `ro` was tested: writes fail with EROFS. |
| Empty allowlisted environment | Achievable with `env -i`. The default environment is not empty: it carries `JAVA_TOOL_OPTIONS` (proxy and trust-store settings) and `HTTPS_PROXY`. These must be cleared. |
| CPU, memory, process limits | cgroup v1 `memory`, `pids`, `cpu` are mounted rw. As root a cgroup can be created, but it is manual, and systemd is "offline", so `systemd-run` is unusable. |
| File-size, process, address-space, wall-clock limits | `prlimit` (fsize, nproc, as, cpu) and `timeout` are available. |
| Disk quota | No per-scratch quota. ext4 with no project quota was found. A size-capped tmpfs scratch would be needed. |
| Tools | bwrap, nsjail and firejail are absent. Only raw `unshare`, `setpriv` and `prlimit`. |

**Verdict:** the primitives exist but nothing combines them. The bigger blocker is that the toolchain and dependency caches are missing, and getting them needs prohibited network fetches. **Target-controlled execution (Gradle, Robolectric) is blocked this run.** Running static file reads only is unaffected.

## 7. Can trusted parent-side code promote scratch files safely?
No promotion helper exists in the repo or the environment. Python 3 offers what one would need: `O_NOFOLLOW`, `O_NONBLOCK`, `O_EXCL`, `dir_fd` support (`os.open in os.supports_dir_fd` is True), and `fstat`. The required checks can be built:
- `openat`-style walking from a confined root with `O_NOFOLLOW|O_DIRECTORY` on every parent;
- `O_NONBLOCK` with an `fstat` S_ISREG check;
- destination creation with `O_CREAT|O_EXCL|O_NOFOLLOW` through parent descriptors;
- per-file and cumulative byte caps while copying.

There is no `openat2` / `RESOLVE_BENEATH` wrapper. Until such a predeclared helper is written and reviewed, **using scratch files as evidence is blocked**.
