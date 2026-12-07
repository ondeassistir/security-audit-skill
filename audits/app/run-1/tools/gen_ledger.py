#!/usr/bin/env python3
"""Parent-owned: seed coverage-ledger.json for app run 1."""
import json, urllib.parse, unicodedata
RUN="/home/user/security-audit-skill/audits/app/run-1"
def enc(s): return urllib.parse.quote(unicodedata.normalize("NFC",s).encode(),safe="-._~")
def cid(r): return "::".join(enc(r[k]) for k in ("surface","boundary","subsystem","attack_class"))
def comp(f,*cs): return [f"{f}#Core discipline",*[f"{f}#{c}" for c in cs],f"{f}#Universal moves",f"{f}#Validation rules"]
AC="ATTACK-CLASSES.md"; DM="DESKTOP-MOBILE-AND-LOCAL-IPC.md"; WEB="WEB-PROTOCOL-AND-AUTH.md"; DATA="DATA-ISOLATION-AND-LIFECYCLE.md"; SC="SUPPLY-CHAIN-AND-RELEASE.md"
M="app/src/main/java/tv/ondeassistir/onde"
EXCL=[{"block":"CLIENT-SIDE.md#Core discipline","reason":"No first-party web code; WebViews load third-party embeds with no JS bridge and are covered by DESKTOP-MOBILE webview classes."},
 {"block":"PROTOCOLS-RPC-AND-MESSAGING.md#Core discipline","reason":"No custom protocol or broker; Wear data-layer messages are covered as local IPC."},
 {"block":"CLOUD-AND-DEPLOYMENT.md#Core discipline","reason":"No infrastructure or deployment config in the repository."},
 {"block":"AI-AND-LLM.md#Core discipline","reason":"No model or LLM integration in the app."},
 {"block":"MEMORY-SAFETY-AND-BINARY.md#Core discipline","reason":"No native code in the repository."},
 {"block":"RESOURCE-EXHAUSTION-AND-AVAILABILITY.md#Core discipline","reason":"Client-only app; the one unbounded decode (watch image fetch) is assigned to the Wear unit."}]
U=[]
def unit(label,refs,paths,ordinary,comps):
    U.append({"coverage_id":cid(refs),"canonical_refs":refs,"surface":label[0],"boundary":label[1],"subsystem":label[2],"attack_class":label[3],
      "starting_paths":paths,"ordinary_attack_class_block":ordinary,"selected_companion_blocks":comps,"excluded_blocks":EXCL,
      "prior_status":"none","attempts":[],"wave":1,"status":"planned","agent_id":None,"reviewed_paths":[],"local_checks":[],"result_fingerprints":[],"unresolved":[]})
MAN="app/src/main/AndroidManifest.xml"
unit(("ondeassistir://callback deep link (sign-in and recovery fragments, own_code)","NativeAuthCallback.take session adoption","phone/platform + phone/core/session","OAuth/OIDC request and callback binding"),
 {"surface":f"{MAN}#MainActivity ondeassistir://callback","boundary":f"{M}/phone/platform/NativeAuthCallback.kt#take","subsystem":f"{M}/phone/core/session","attack_class":f"{WEB}#OAuth/OIDC request and callback binding"},
 [MAN,f"{M}/MainActivity.kt",f"{M}/phone/platform/NativeAuthCallback.kt",f"{M}/phone/core/session",f"{M}/phone/PhoneActivity.kt"],f"{AC}#Access control",
 comp(DM,"Custom-scheme and deep-link ambiguity","App and account handoff confusion")+comp(WEB,"OAuth/OIDC request and callback binding","Session fixation and invalidation","Password reset and broader recovery"))
unit(("exported MainActivity link router extras","PhoneActivity.route extra copying into non-exported PhoneActivity","phone (navigation and PhoneActivity)","Exported service, activity, receiver, or provider overreach"),
 {"surface":f"{MAN}#MainActivity (exported)","boundary":f"{M}/phone/PhoneActivity.kt#route","subsystem":f"{M}/phone","attack_class":f"{DM}#Exported service, activity, receiver, or provider overreach"},
 [MAN,f"{M}/MainActivity.kt",f"{M}/phone/PhoneActivity.kt",f"{M}/phone/navigation/Routes.kt",f"{M}/phone/platform/AndroidPhoneActions.kt",f"{M}/phone/core/session/UserSession.kt"],f"{AC}#Access control",
 comp(DM,"Exported service, activity, receiver, or provider overreach","File-open and intent authority confusion","Pending-action and user-presence confusion"))
unit(("FCM data messages (campaign, sport, soccer)","MyFirebaseMessagingService and CampaignPush parsing to intents, links, images, watch forwarding","phone/data/notifications + phone/platform","Chained vulnerabilities and trust boundaries"),
 {"surface":f"{M}/MyFirebaseMessagingService.kt#onMessageReceived","boundary":f"{M}/phone/data/notifications/CampaignPush.kt#parse","subsystem":f"{M}/phone/data/notifications","attack_class":f"{AC}#Chained vulnerabilities and trust boundaries"},
 [f"{M}/MyFirebaseMessagingService.kt",f"{M}/phone/data/notifications",f"{M}/phone/platform/CampaignNotifications.kt",f"{M}/phone/platform/SportNotifications.kt",f"{M}/phone/PhoneActivity.kt"],f"{AC}#Chained vulnerabilities and trust boundaries",
 comp(DM,"IPC peer-authentication gaps","File-open and intent authority confusion"))
unit(("Wear data layer: /onde/mute-match and /onde/match-notification; watch image fetch","GMS same-signature delivery; no app-level peer or payload checks","wear + phone WatchMessageListenerService","IPC peer-authentication gaps"),
 {"surface":f"{M}/WatchMessageListenerService.kt; wear/src/main/java#MatchNotificationListenerService","boundary":"Wear Data Layer same-package delivery","subsystem":"wear","attack_class":f"{DM}#IPC peer-authentication gaps"},
 [MAN,"wear/src/main/AndroidManifest.xml",f"{M}/WatchMessageListenerService.kt","wear/src/main/java","wear/build.gradle.kts"],f"{AC}#Resource and file handling",
 comp(DM,"IPC peer-authentication gaps","Claimed principal versus channel identity"))
unit(("session and secret storage, backup and logs","OndeAppPrefs plaintext; allowBackup with empty rules; Log calls","phone/core/storage + res/xml","Credential-store and local-secret boundary mismatch"),
 {"surface":f"{M}/phone/core/storage/KeyValueStore.kt#OndeAppPrefs","boundary":f"{MAN}#allowBackup + res/xml/backup_rules.xml","subsystem":f"{M}/phone/core/storage","attack_class":f"{DM}#Credential-store and local-secret boundary mismatch"},
 [MAN,"app/src/main/res/xml",f"{M}/phone/core/storage",f"{M}/phone/core/session/SessionStore.kt",f"{M}/VersionChecker.kt","app/proguard-rules.pro"],f"{AC}#Cryptography and secrets",
 comp(DM,"Credential-store and local-secret boundary mismatch")+comp(DATA,"Export and backup scope expansion","Analytics, logs, traces, and diagnostics as alternate readers"))
unit(("sign-out, account switch, device restore","UserSession.signOut, push token and widget/state cleanup","phone/core/session + widget","Account switch, logout, and device restore leakage"),
 {"surface":f"{M}/phone/core/session/UserSession.kt#signOut","boundary":f"{M}/phone/AppGraph.kt#signOut cleanup","subsystem":f"{M}/phone/core/session","attack_class":f"{DM}#Account switch, logout, and device restore leakage"},
 [f"{M}/phone/core/session",f"{M}/phone/AppGraph.kt",f"{M}/phone/platform/PushTokens.kt",f"{M}/phone/platform/DeviceRoutes.kt",f"{M}/phone/platform/AppHeartbeat.kt",f"{M}/widget"],f"{AC}#Business logic",
 comp(DM,"Account switch, logout, and device restore leakage")+comp(DATA,"Stale authorization and derived copy use"))
unit(("native and own sign-in flows (Google, Facebook, Discord PKCE, email, refresh, carry-over, fallbacks)","OwnAuthApi/AuthApi/UserSession token handling","phone/core/session + phone/platform/NativeProviderSignIn","JWT verification and claim binding"),
 {"surface":f"{M}/phone/core/session/OwnAuthApi.kt; AuthApi.kt","boundary":f"{M}/phone/core/session/UserSession.kt#renew/adopt","subsystem":f"{M}/phone/core/session","attack_class":f"{WEB}#JWT verification and claim binding"},
 [f"{M}/phone/core/session",f"{M}/phone/platform/NativeProviderSignIn.kt",f"{M}/phone/NativeUiSwitch.kt",f"{M}/phone/ui/auth"],f"{AC}#Access control",
 comp(WEB,"JWT verification and claim binding","OAuth/OIDC request and callback binding","Account linking and identity collision","Password reset and broader recovery"))
unit(("network transport and external URL opening","cleartext allowed, no NSC; openExternal/openWebPath of server, DB and push URLs","phone/core/net + phone/platform/AndroidPhoneActions","API-key exposure and unsafe transport"),
 {"surface":f"{MAN}#usesCleartextTraffic; {M}/phone/platform/AndroidPhoneActions.kt#openExternal","boundary":"platform TLS defaults; URL scheme checks","subsystem":f"{M}/phone/core/net","attack_class":f"{WEB}#API-key exposure and unsafe transport"},
 [MAN,f"{M}/phone/core/net",f"{M}/phone/platform/AndroidPhoneActions.kt",f"{M}/phone/data/announcements",f"{M}/phone/ui/details/WatchOptions.kt",f"{M}/phone/ui/auth/AuthBrand.kt"],f"{AC}#Feature abuse and data leakage",
 comp(WEB,"API-key exposure and unsafe transport")+comp(DM,"File-open and intent authority confusion"))
unit(("WebViews (Cloudflare Stream embed, YouTube player)","WebView settings, navigation handling, absent bridges","phone/platform","Navigation-origin to bridge confusion"),
 {"surface":f"{M}/phone/platform/StreamVideo.kt; YouTubeVideo.kt","boundary":"WebView settings and navigation","subsystem":f"{M}/phone/platform","attack_class":f"{DM}#Navigation-origin to bridge confusion"},
 [f"{M}/phone/platform/StreamVideo.kt",f"{M}/phone/platform/YouTubeVideo.kt","app/proguard-rules.pro",f"{M}/phone/ui/soccer/details/SoccerMatchScreen.kt"],None,
 comp(DM,"Navigation-origin to bridge confusion","Over-broad native bridge capabilities","Webview file and universal access"))
unit(("Supabase PostgREST client queries and writes","client-built filters and user_id fields under server RLS","phone/core/net/SupabaseRest + phone/data","Injection"),
 {"surface":f"{M}/phone/core/net/SupabaseRest.kt#or/filter/isIn","boundary":"server RLS (docs/database/*.sql)","subsystem":f"{M}/phone/data","attack_class":f"{AC}#Injection"},
 [f"{M}/phone/core/net/SupabaseRest.kt",f"{M}/phone/data","docs/database"],f"{AC}#Injection",
 comp(DATA,"Missing tenant or owner enforcement","Policy and query disagreement"))
unit(("widgets, widget config activity, FileProvider, PendingIntents, TV/Wear channel launchers","exported widget components; provider paths; DB-driven package launches","widget + tv + wear presentation","File-open and intent authority confusion"),
 {"surface":f"{MAN}#widget receivers, HeartWidgetConfigActivity, FileProvider","boundary":"res/xml/provider_paths.xml; PendingIntent flags; ChannelLauncher","subsystem":f"{M}/widget",
  "attack_class":f"{DM}#File-open and intent authority confusion"},
 [MAN,"app/src/main/res/xml/provider_paths.xml",f"{M}/widget",f"{M}/tv/channels",f"{M}/phone/ui/share","wear/src/main/java"],f"{AC}#Resource and file handling",
 comp(DM,"File-open and intent authority confusion","Exported service, activity, receiver, or provider overreach"))
unit(("build and release inputs","Gradle dependency resolution, wrapper, signing configs, committed artifacts","build files","Mutable and unbound build inputs"),
 {"surface":"app/build.gradle.kts; wear/build.gradle.kts; settings.gradle.kts; gradle/","boundary":"dependency and wrapper pinning; release signing","subsystem":"build","attack_class":f"{SC}#Mutable and unbound build inputs"},
 ["app/build.gradle.kts","wear/build.gradle.kts","settings.gradle.kts","build.gradle.kts","gradle","gradle.properties","app/release",".gitignore"],None,
 comp(SC,"Mutable and unbound build inputs","Dependency source and namespace confusion","Release authorization and signing-policy gaps","Build-context inclusion"))
unit(("forced update, version check, Remote Config feature switches","VersionChecker/SplashScreenActivity min-version gate; NativeUiSwitch","app root + phone","Install, update, and repair path trust"),
 {"surface":f"{M}/VersionChecker.kt; {M}/SplashScreenActivity.kt","boundary":f"{M}/phone/NativeUiSwitch.kt","subsystem":f"{M}/(root)","attack_class":f"{DM}#Install, update, and repair path trust"},
 [f"{M}/VersionChecker.kt",f"{M}/SplashScreenActivity.kt",f"{M}/phone/NativeUiSwitch.kt",f"{M}/ForcedUpdateActivity.kt",f"{M}/tv"],f"{AC}#Business logic",
 comp(DM,"Install, update, and repair path trust"))
unit(("whole app","any boundary not covered above","repo","Wildcard"),
 {"surface":"app#all","boundary":"repo-wide","subsystem":"repo","attack_class":f"{AC}#Wildcard"},["app/src/main","wear/src/main"],f"{AC}#Wildcard",[])
unit(("whole app","basic exposures and embedded secrets","repo","Obvious things"),
 {"surface":"app#all","boundary":"repo-wide","subsystem":"repo","attack_class":f"{AC}#Obvious things"},["app/src/main","wear/src/main","app/google-services.json","app/src/main/res/values/strings.xml",".gitignore"],f"{AC}#Obvious things",[])
for path,why in [("app/src/test + app/src/androidTest","Tests; read as context only."),("docs (except docs/database as RLS context)","Documentation; context only.")]:
    refs={"surface":path,"boundary":"outside run scope","subsystem":path,"attack_class":f"{AC}#Wildcard"}
    U.append({"coverage_id":cid(refs),"canonical_refs":refs,"surface":path,"boundary":"outside run scope","subsystem":path,"attack_class":"Wildcard","starting_paths":[path.split(' ')[0]],
      "ordinary_attack_class_block":f"{AC}#Wildcard","selected_companion_blocks":[],"excluded_blocks":[],"prior_status":"none","attempts":[],"wave":1,"status":"out_of_scope",
      "agent_id":None,"reviewed_paths":[],"local_checks":[],"result_fingerprints":[],"unresolved":[why]})
U.sort(key=lambda u:u["coverage_id"])
json.dump(U,open(f"{RUN}/coverage-ledger.json","w"),indent=2,ensure_ascii=False)
for i,u in enumerate(U): print(i,u["status"],"|",u["attack_class"][:45],"|",u["surface"][:60])
