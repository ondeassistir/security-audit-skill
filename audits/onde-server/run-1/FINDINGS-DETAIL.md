# onde-server run 1 — confirmed finding details

This file covers each confirmed record of medium severity or higher, copied from `findings.json`. All reproductions are bounded local sandbox runs that used dummy credentials, dummy principals and stubbed upstreams. None of them is guidance for live testing.

## Anyone can list, upload and delete Cloudflare Images through the unauthenticated /cloudflare mount

`server.js:app.use:/cloudflare:missing-requireBasicAuth` · **high** · confidence high

server.js mounts the Cloudflare Images proxy router twice. At /admin/cloudflare it sits behind requireBasicAuth. At /cloudflare it has no middleware at all. The router has no auth of its own. An anonymous internet caller can therefore make the server send requests to the Cloudflare Images API with its CLOUDFLARE_API_TOKEN, and can:
- list every image in the account, ids included (GET /cloudflare/images, GET /cloudflare/folders)
- upload any multipart body up to 10 MB, with the caller's own form fields, forwarded as is (POST /cloudflare/images)
- delete any image by id (DELETE /cloudflare/images/:imageId)
The anonymous list call returns the ids, so an attacker can delete every image the site serves, or delete an image and upload new content in its place. GET /cloudflare/config also returns the first 8 characters of the account id and the token length. The original service mounted this router only behind basicAuth. Every admin-panel client in the repo calls only /admin/cloudflare. So /cloudflare is an unintended, weaker parallel path to admin-only operations.

**Root cause.** server.js:160 registers app.use('/cloudflare', cloudflareRouter) with no requireBasicAuth. routes/cloudflare.js does no authentication itself: its only per-route middleware, checkCloudflareConfig, checks only that the env vars are set. Access control depends entirely on the mount, and this mount has none.

**Intended behavior.** Cloudflare Images management is an admin-panel function. Every path to cloudflareRouter should require the Basic Auth admin tier, as server.js:161 (/admin/cloudflare) does and as the original sources/onde-futebol/server.js:393 did. An anonymous request should get 401 (or 404 once the mount is removed) and make no call to api.cloudflare.com.

### Trace

1. **entrypoint** `server.js:160` `app.use('/cloudflare', cloudflareRouter)` — The router is mounted for all methods with no auth middleware. The app-level middleware before it is only cors (which lets requests with no Origin header through) and express.json. Compare server.js:161, which mounts the same router at /admin/cloudflare behind requireBasicAuth.
2. **propagation** `routes/cloudflare.js:91` `router.get('/images')` — An anonymous list request passes checkCloudflareConfig only. It is forwarded to the Cloudflare images/v1 list API with Authorization: Bearer CLOUDFLARE_API_TOKEN, and the full image list, ids included, goes back to the caller.
3. **propagation** `routes/cloudflare.js:144` `router.post('/images')` — The anonymous caller's raw multipart body (up to 10mb) and Content-Type are forwarded to the Cloudflare upload API with the server's bearer token.
4. **sink** `routes/cloudflare.js:182` `router.delete('/images/:imageId')` — fetch(DELETE https://api.cloudflare.com/client/v4/accounts/${CLOUDFLARE_ACCOUNT_ID}/images/v1/${imageId}) is sent with Authorization: Bearer CLOUDFLARE_API_TOKEN for a caller who sent no credentials.

### Evidence

- `server.js:160` — app.use('/cloudflare', cloudflareRouter); with no middleware.
- `server.js:161` — app.use('/admin/cloudflare', requireBasicAuth, cloudflareRouter); is the intended control on the parallel mount of the same router.
- `middleware/auth.js:104` — requireBasicAuth is the admin-tier check. It answers 401 'Authentication required.' when no Basic header is sent, but it is applied only to the /admin/cloudflare mount.
- `routes/cloudflare.js:11` — checkCloudflareConfig is the only per-route middleware. It checks only that CLOUDFLARE_ACCOUNT_ID and CLOUDFLARE_API_TOKEN are set.
- `routes/cloudflare.js:22` — GET /config has no auth and returns the account id prefix and the token length.
- `sources/onde-futebol/server.js:393` — The original service mounted cloudflareRouter only at /admin/cloudflare, behind basicAuth.
- `sources/onde-futebol-admin/src/App.jsx:886` — The admin panel deletes through /admin/cloudflare/images/:id with Basic credentials. Every client reference in the repo (App.jsx:197,663,734,779,886,931 and SocialMediaDashboard.jsx:742) uses /admin/cloudflare, so nothing needs the anonymous mount.

### Bounded local reproduction

- **Dummy principal:** An anonymous internet client with no credentials, sending ordinary HTTP requests with no Origin header to the API server.
- **Native input:**
  - `GET /cloudflare/config`
  - `GET /cloudflare/images?page=1&per_page=100`
  - `GET /cloudflare/folders`
  - `POST /cloudflare/images (Content-Type: multipart/form-data; boundary=x, dummy body with id field promo/banner-1)`
  - `DELETE /cloudflare/images/promo%2Fbanner-1`
  - `GET|POST|DELETE /admin/cloudflare/images[/promo%2Fbanner-1] with no Authorization (control)`
  - `DELETE /admin/cloudflare/images/promo%2Fbanner-1 with dummy Basic credentials (positive control)`
- **Instructions:**
  1. Run the harness in the parent-approved sandbox (tools/sandbox.sh: no network, read-only target, uid 65534, empty allowlisted env) with dummy env CLOUDFLARE_ACCOUNT_ID=acctdummy42, CLOUDFLARE_API_TOKEN=cf-dummy-bearer-xyz, HTTP_USER=dummyadmin and HTTP_PASS=dummypass. Have it import the real /home/user/onde-server/server.js.
  2. Set globalThis.__fetchResult to record each upstream method and URL and whether the Authorization header equals 'Bearer cf-dummy-bearer-xyz'. Have it return a dummy success body listing the image promo/banner-1.
  3. Send each payload through globalThis.__expressApps[0].dispatch. Compare the /cloudflare results with the same requests sent to /admin/cloudflare, both without credentials and with valid dummy Basic credentials.
  4. Output: agents/v3-24-server-js-app-use-cloudflare-missing-req/artifacts/out/check-1.txt

**Observed output.** Every anonymous /cloudflare request returned 200:
- GET /config returned {configured:true, accountId:'acctdumm...', tokenLength:19} and made no upstream call.
- GET /images and GET /folders each made an upstream GET to .../accounts/acctdummy42/images/v1?page=1&per_page=100 carrying the server bearer token, and returned the image id promo/banner-1 and the folder promo.
- POST /images made an upstream POST to .../images/v1 carrying the server bearer and the caller's Content-Type.
- DELETE /images/promo%2Fbanner-1 made an upstream DELETE to .../images/v1/promo/banner-1 carrying the server bearer.
The same anonymous GET, POST and DELETE on /admin/cloudflare/* returned 401 'Authentication required.' and made no upstream call. With valid dummy Basic credentials, DELETE /admin/cloudflare/... made the same upstream DELETE. So the anonymous mount reaches exactly the admin-only operation (agents/v3-24-server-js-app-use-cloudflare-missing-req/artifacts/out/check-1.txt). This matches the hunter's independent result in agents/h04-unauth-admin-routes/artifacts/out/check-1.txt. Routing ran through the parent's Express stand-in, and the Cloudflare side was stubbed, so the actual deletion at Cloudflare was not observed.

**Invariant this proves.** Cloudflare Images management is an admin-panel function. Every path to cloudflareRouter should require the Basic Auth admin tier, as server.js:161 (/admin/cloudflare) does and as the original sources/onde-futebol/server.js:393 did. An anonymous request should get 401 (or 404 once the mount is removed) and make no call to api.cloudflare.com.

### Conditions and containment

- **authentication_level** — None. The caller sends no credential.
- **system_configuration** — CLOUDFLARE_ACCOUNT_ID and CLOUDFLARE_API_TOKEN are set (docs/coolify-deploy.md lists them), and the token has the Images read/edit permission the admin panel's list, upload and delete need. If they are not set, checkCloudflareConfig returns 500 for list, upload and delete.
- **network_routing** — The Express app is reachable by the attacker. server.js listens on 0.0.0.0 on PORT (default 3000), the Dockerfile exposes 3000, and the public site and browser admin panel call this API directly. The repository shows no reverse-proxy rule that restricts /cloudflare paths.

### Remediation and regression

Remove the unauthenticated /cloudflare mount, since no client in the repo uses it, or put requireBasicAuth on it, so that every path to cloudflareRouter enforces the admin tier. As defense in depth, consider applying auth inside routes/cloudflare.js (router.use(requireBasicAuth)) so a future mount cannot expose it by accident. Add a regression test: anonymous GET, POST and DELETE on /cloudflare/* return 401 or 404 and make no fetch to api.cloudflare.com. Separately consider rotating CLOUDFLARE_API_TOKEN if the deployment has been exposed.

`server.js`:

```js
// app.use('/cloudflare', cloudflareRouter);  // removed: anonymous duplicate of the admin router
app.use('/admin/cloudflare', requireBasicAuth, cloudflareRouter);
```

**Severity rationale.** Likelihood high: No credential or precondition is needed beyond the feature being configured. The path is the admin path without the /admin prefix, and the same anonymous list endpoint returns every image id to target. Impact high: An anonymous caller can make the server use its Cloudflare credential to delete any or all images in the site's Cloudflare Images account. They can also upload arbitrary content to that account and replace a deleted image with their own. These are admin-only integrity and availability effects on a shared site resource that visitors see. The exposure is limited to the Images API operations the router implements; the token itself is not disclosed.

## An account pre-registered with an unverified email captures a later verified sign-in for that email

`own-auth/onde_auth_sign_in/email-link-to-unconfirmed-account` · **medium** · confidence high

An attacker can sign in with Discord (verified:false) or with Google (email_verified:false) using an email address the provider has not verified. That sign-in creates an auth.users row holding the email, with email_confirmed_at = NULL. Later the real owner of the address signs in with a provider that asserts the email is verified. onde_auth_sign_in then finds the attacker's row by email equality alone and attaches the owner's identity to it. The attacker's own identity stays on the account, so both people sign in to the same user id. The attacker sees the owner's identities and profile metadata, and anything later stored under that user id: follows, subscriptions, FCM tokens, and any admin_users grant made to that id later. Linking into the account does not set email_confirmed_at, so the account keeps showing as unconfirmed.

**Root cause.** In sql/own-auth/02_discord_and_supabase_sessions.sql, onde_auth_sign_in picks the account to link to with `lower(u.email) = v_email and u.deleted_at is null and not u.is_anonymous` (line 58). It never requires u.email_confirmed_at, so a verified identity can link into an account that has never proved it owns the email. The new-user branch (lines 65-77) also stores an unverified provider email in auth.users.email (line 72). GoTrue's baseline has RemoveUnconfirmedIdentities; nothing here strips the other identities from an unconfirmed account when a verified identity links in.

**Intended behavior.** Email-based linking should attach a new identity only to an account that has proved it owns the email (email_confirmed_at is not null). An unverified provider email must never become a link target. Either do not store it in auth.users.email, or remove the unconfirmed account's other identities when a verified identity links in, as GoTrue does.

### Trace

1. **entrypoint** `routes/own-auth.js:106` `GET /auth/discord/callback` — Anonymous attacker completes a Discord browser sign-in with their own Discord account. That account's email is set to the victim's address but is not verified. The router is mounted at /auth with no auth middleware (server.js:143).
2. **propagation** `services/own-auth.js:204` `verifyDiscord` — emailVerified = me.verified === true && !!email evaluates to false. The unverified email is still returned in the identity (line 203).
3. **propagation** `services/own-auth.js:536` `ownAuth.browserCallback` — signInUser(identity) calls onde_auth_sign_in with p_email set to the victim's address and p_email_verified = false (services/own-auth.js:421-428).
4. **propagation** `sql/own-auth/02_discord_and_supabase_sessions.sql:72` `onde_auth_sign_in new-user insert` — The new auth.users row stores email = victim's address, with email_confirmed_at NULL. The attacker's Discord identity is inserted at line 88.
5. **propagation** `routes/own-auth.js:79` `POST /auth/google` — Later the victim signs in with Google. ownAuth.signIn (services/own-auth.js:446-447) verifies the ID token, which asserts email_verified=true for the same address, and calls signInUser.
6. **propagation** `sql/own-auth/02_discord_and_supabase_sessions.sql:58` `onde_auth_sign_in email lookup` — No identity exists yet for this Google sub, and the email is verified. The account to link to is chosen by email equality, deleted_at and is_anonymous only, with no email_confirmed_at check, so the attacker-created user is selected.
7. **sink** `sql/own-auth/02_discord_and_supabase_sessions.sql:88` `onde_auth_sign_in identity insert` — The victim's Google identity is inserted with user_id = the attacker's account. The attacker's Discord identity stays, so both credentials produce access tokens for the same sub.

### Evidence

- `sql/own-auth/02_discord_and_supabase_sessions.sql:58` — `where lower(u.email) = v_email and u.deleted_at is null and not u.is_anonymous`: does not require the target account's email to be confirmed.
- `sql/own-auth/02_discord_and_supabase_sessions.sql:72` — An unverified v_email is written to auth.users.email. email_confirmed_at is set only when p_email_verified is true.
- `services/own-auth.js:203` — verifyDiscord keeps me.email whatever me.verified says. verifyGoogle (line 78) likewise keeps payload.email when email_verified is false.
- `sql/own-auth/02_discord_and_supabase_sessions.sql:80` — The link branch only appends the provider to raw_app_meta_data.providers. It neither confirms the email nor removes the unconfirmed account's other identities (no RemoveUnconfirmedIdentities equivalent).
- `sql/own-auth/01_own_auth.sql:122` — The original definition has the same lookup predicate. 02 replaces it.
- `sql/own-auth/01_own_auth.sql:58` — onde_auth_user_json returns every identity on the user, including the provider_id and identity_data (name, email, avatar), to whoever holds a token for that user via GET /auth/user.

### Bounded local reproduction

- **Dummy principal:** Anonymous internet user with a third-party account that carries the victim's email unverified, signing up before the victim does.
- **Native input:**
  - `Discord /users/@me fixture: {"id":"910000000000000001","username":"mallory","discriminator":"0","email":"Victim@Example.test","verified":false}`
  - `Google ID token claims (HS256 test key standing in for JWKS): {"iss":"https://accounts.google.com","aud":"dummy-google-client","sub":"g-victim-9","email":"victim@example.test","email_verified":true,"name":"Victim Person"}`
- **Instructions:**
  1. Run inside the parent sandbox (tools/sandbox.sh): no network namespace route, read-only target, uid 65534. Start a throwaway Postgres 16 with its data dir in the sandbox tmpfs, listening only on an abstract unix socket in the private network namespace. Create a minimal auth.users/identities/sessions/refresh_tokens stand-in, including GoTrue's unique users_email_partial_key index. Load the real sql/own-auth/01_own_auth.sql, then 02_discord_and_supabase_sessions.sql.
  2. Build ownAuth from the real services/own-auth.js, with rpc bridged to the SQL functions. Use the real verifyDiscord with a fetch stand-in that returns the Discord fixture, and the real verifyGoogle with an HS256 test key as jwks.
  3. Run the attacker's Discord flow (browserStart -> browserCallback -> redeem). Then run signIn('google', token) as the victim. Then run the attacker's Discord flow again and auth.user(access_token).
  4. Controls: a verified->verified link (should link); an unverified newcomer against an existing email (should not link); the proposed fix predicate applied to a scratch copy of the function in the same throwaway DB.
  5. Output: agents/v3-06-own-auth-onde-auth-sign-in-email-link-to/artifacts/out/check-1.txt

**Observed output.** agents/v3-06-own-auth-onde-auth-sign-in-email-link-to/artifacts/out/check-1.txt. V1: the attacker's Discord sign-in created user e3171314-... with email victim@example.test and email_confirmed_at NULL. V2: the victim's Google sign-in returned the same user id (same as attacker: true), which now has identities discord:910000000000000001 and google:g-victim-9. email_confirmed_at is still NULL after the link. V3: the attacker's next Discord sign-in returned the same user. The attacker's GET /auth/user listed [discord mallory#0, google g-victim-9 'Victim Person'], and the victim's and attacker's access tokens carry the same sub. Controls: a verified->verified link joins the same user (intended). An unverified newcomer for an existing email is refused (database_error), not linked. With the lookup requiring email_confirmed_at and the unverified email not stored, attacker and victim got separate user ids.

**Invariant this proves.** Email-based linking should attach a new identity only to an account that has proved it owns the email (email_confirmed_at is not null). An unverified provider email must never become a link target. Either do not store it in auth.users.email, or remove the unconfirmed account's other identities when a verified identity links in, as GoTrue does.

### Conditions and containment

- **authentication_level** — The attacker needs only a Discord account, or a Google account, whose email is set to the victim's address but not verified. No onde credentials are needed.
- **data_state** — No auth.users row with the victim's email exists yet; the victim registers after the attacker. If one already exists, the attacker's unverified sign-in fails on the unique email index (observed as database_error).
- **third_party_dependency** — The provider returns an unverified email together with a verified=false or email_verified=false flag. Discord's /users/@me exposes email and verified as separate fields, and the code explicitly handles both flags.
- **system_configuration** — Discord (DISCORD_CLIENT_ID/SECRET) or Google (GOOGLE_CLIENT_IDS) sign-in is configured, and sql/own-auth/02 is deployed.
- **user_interaction** — The victim later signs in for the first time with a provider that asserts a verified email for that address (Google, verified Discord, or Facebook).

### Remediation and regression

In onde_auth_sign_in, link only into accounts with a confirmed email: add `and u.email_confirmed_at is not null` to the lookup. Store v_email in auth.users.email for a new user only when p_email_verified is true. Both changes are needed: an unconfirmed row that keeps the email would otherwise make the verified owner's own insert fail on the unique email index. Alternatively, as GoTrue does, when a verified identity links into an unconfirmed account, delete that account's other identities and set email_confirmed_at. Clean up existing rows that have email set, email_confirmed_at null and only unverified identities. Regression test: an unverified Discord sign-in followed by a verified Google sign-in for the same email must yield two different user ids.

`sql/own-auth/02_discord_and_supabase_sessions.sql`:

```sql
    if v_email is not null and p_email_verified then
      select u.id into v_user_id
      from auth.users u
      where lower(u.email) = v_email and u.email_confirmed_at is not null
        and u.deleted_at is null and not u.is_anonymous
      order by u.created_at
      limit 1;
    end if;
    ...
        '00000000-0000-0000-0000-000000000000', v_user_id, 'authenticated', 'authenticated',
        case when p_email_verified then v_email end,               -- never store an unverified email
        case when v_email is not null and p_email_verified then v_now end,
```

**Severity rationale.** Likelihood low: The attacker must target a specific email address before its owner registers, and the owner must later sign in with a verified-email provider. Setup is cheap and needs no privileges, but timing and targeting limit it. Impact medium: The attacker gets persistent, unnoticed shared access to the victim's onde account: the victim's identities and profile metadata, plus everything later stored under that user id (follows, subscriptions, FCM tokens, notification settings). If that id is later added to admin_users, the attacker also gets ops access. It does not reach other users' accounts.

## Anonymous callers trigger unmetered, operator-paid Anthropic generations on /api/social, with no bound on how many matches go into one prompt

`routes/social.js:anthropic-generation:anonymous-unmetered-spend` · **medium** · confidence high

The /api/social router is mounted with no authentication or rate-limit middleware (server.js:167). The router itself never calls router.use. Its AI routes call Anthropic with the operator's ANTHROPIC_API_KEY on every request: /generate-caption (routes/social.js:282), /generate-caption-multi (line 379), and, when voice_over is set without a voice_script, the narration steps of /generate-reel (generateReelScript, line 499) and /generate-reel-multi (generateMultiReelScript, line 1065). There is no per-caller quota and no result cache, so identical requests are billed again each time. The repository has a rateLimit middleware (middleware/auth.js:158), but nothing applies it to this router. /generate-caption-multi accepts an api_football_ids array of any length. Every matching row is formatted into one user prompt, so one anonymous request can put thousands of matches into a single paid input. An anonymous internet client can therefore spend the operator's Anthropic budget and use up the account's rate or credit limits. Once they run out, the admin's caption and narration features fail. The attacker pays only for HTTP requests.

**Root cause.** Paid model calls are made from route handlers that have no authentication, no per-caller budget or rate limit, no response cache keyed on the match set, and no cap on the length of api_football_ids (routes/social.js:213-317, 323-411, 464-508, 1042-1074). The router is mounted at server.js:167 with no guard, and the existing rateLimit and requireBasicAuth middleware (middleware/auth.js:104, 158) are not applied to it.

**Intended behavior.** Only an authenticated admin or service caller can trigger Anthropic generations. Each request is bounded in input size, with a small maximum number of matches. Generation is rate-limited per caller and globally, and cached per match set, so repeated requests are not billed again.

### Trace

1. **entrypoint** `server.js:167` `app.use('/api/social', socialRouter)` — The social router is mounted with no authentication or rate-limit middleware. Only cors (which allows requests with no Origin) and the 15mb JSON body parser (server.js:90) come before it. Compare /image at server.js:169, which uses requireBasicAuth.
2. **propagation** `routes/social.js:326` `POST /generate-caption-multi` — The only check on api_football_ids is that it is a non-empty array. There is no upper bound on its length.
3. **propagation** `routes/social.js:334` `POST /generate-caption-multi` — Every id goes into .in('api_football_id', ...). Every returned row is formatted into matchContexts (lines 340-360), and they are joined into one user prompt (line 376).
4. **propagation** `routes/social.js:121` `getAnthropicClient` — Lazily creates one Anthropic client with the operator's ANTHROPIC_API_KEY. Every caller shares it.
5. **sink** `routes/social.js:379` `POST /generate-caption-multi` — client.messages.create (claude-sonnet-5, max_tokens 700) is billed to the operator on every anonymous request. The same sink appears at line 282 (/generate-caption, max_tokens 500), line 499 (single-reel narration) and line 1065 (multi-reel narration).

### Evidence

- `server.js:167` — The /api/social mount has no middleware. routes/social.js imports no auth middleware and never calls router.use.
- `routes/social.js:213` — /generate-caption checks only that api_football_id is present, then calls Anthropic at line 282. There is no cache or quota, so identical requests are billed again.
- `routes/social.js:326` — The only validation of api_football_ids is Array.isArray(...) && length > 0. There is no maximum.
- `routes/social.js:707` — /generate-reel with voice_over and no voice_script calls generateReelScript, which makes one more Anthropic call (line 499) per anonymous request.
- `middleware/auth.js:158` — A rateLimit middleware exists in the repository but is not applied to /api/social. Its only definition is here, and it is never mounted on this router.
- `routes/social.js:316` — Upstream Anthropic error text is echoed to the anonymous caller. This shows the caller when the key's quota or credit has run out.

### Bounded local reproduction

- **Dummy principal:** An unauthenticated internet client sends JSON POSTs to /api/social with no credentials.
- **Native input:**
  - `POST /api/social/generate-caption {"api_football_id":1001}`
  - `POST /api/social/generate-caption-multi {"api_football_ids":[5000,5001,...,6999]}`
- **Instructions:**
  1. In the parent sandbox (no network; Anthropic and Supabase stubbed; ANTHROPIC_API_KEY set to a dummy value), import the real server.js and send each payload through globalThis.__expressApps[0].dispatch with empty headers.
  2. Shape the Supabase results so that matches .eq().single() returns one row and matches .in() returns one row per requested id.
  3. Count the anthropic entries in globalThis.__calls for each request. Repeat the single caption request five times, then send a multi request from a different client IP. Output: agents/v3-19-routes-social-js-anthropic-generation-an/artifacts/out/check-1.txt

**Observed output.** Through the real server.js middleware chain with no auth headers: /generate-caption returned 200 and made 1 Anthropic call (claude-sonnet-5, max_tokens 500). /generate-caption-multi with 2000 ids returned 200; all 2000 ids were passed to .in(), 2000 matches were echoed back, and it made 1 Anthropic call (max_tokens 700) built from all returned rows. Five identical repeats made 5 more Anthropic calls. A request from a different IP was also served. No 401 or 429 occurred at any point (agents/v3-19-routes-social-js-anthropic-generation-an/artifacts/out/check-1.txt).

**Invariant this proves.** Only an authenticated admin or service caller can trigger Anthropic generations. Each request is bounded in input size, with a small maximum number of matches. Generation is rate-limited per caller and globally, and cached per match set, so repeated requests are not billed again.

### Conditions and containment

- **authentication_level** — None. Any internet client that can reach onde-server can call these routes.
- **system_configuration** — ANTHROPIC_API_KEY is configured. It must be for the admin caption and narration features to work.
- **data_state** — The supplied api_football_id values exist in the matches table. The ids are publicly listed through /api/social/search-matches and the public fixtures routes.
- **network_routing** — No edge proxy, WAF or gateway in front of onde-server adds authentication or rate limiting for /api/social. None is visible in the repository.
- **third_party_dependency** — How many ids fit in one .in() filter depends on the PostgREST or gateway URL-length limit. The cost of each request depends on Anthropic pricing and on the account's rate and credit limits. Both are outside the repository.

### Remediation and regression

Put the AI routes behind the admin credential that the rest of the admin tier uses. Add a per-caller and global daily budget or rate limit to every Anthropic call site. Cap api_football_ids at a small maximum, for example 30. Cache captions per (sorted match set, match status) so repeated requests are not billed again. Return a generic error instead of upstream error text.

`routes/social.js`:

```js
import { requireBasicAuth, rateLimit } from '../middleware/auth.js';
const MAX_CAPTION_MATCHES = 30;
router.use(['/generate-caption', '/generate-caption-multi', '/generate-reel', '/generate-reel-multi'], requireBasicAuth, rateLimit);
// in /generate-caption-multi:
if (!Array.isArray(api_football_ids) || api_football_ids.length === 0 || api_football_ids.length > MAX_CAPTION_MATCHES) {
  return res.status(400).json({ error: `api_football_ids must hold 1-${MAX_CAPTION_MATCHES} ids` });
}
// in every catch block:
res.status(502).json({ error: 'Caption generation failed' }); // do not echo upstream error.message
```

**Severity rationale.** Likelihood high: No credentials are needed, match ids are publicly listed, and a simple request loop is enough. Impact medium: The attacker can directly and repeatedly spend the operator's Anthropic budget and use up its rate or credit limits, which disables the admin's caption and narration features. There is no data disclosure or integrity effect. Each request's cost is bounded by max_tokens and by how many ids fit in the database query.

## /api/social/* has no authentication: anonymous callers overwrite public R2 summary cards and reels, and spend server-credentialed render, TTS, encoder and LLM work

`routes/social.js:router:unauthenticated-mount-api-social` · **medium** · confidence high

server.js mounts the social-media router at /api/social with no middleware. None of the router's handlers checks who is calling, and the router has no router.use guard either. Any client that can reach onde-server can call the admin dashboard's social-media back end. POST /generate-summary takes date, slug, title and subtitle from the request body. It sends the caller's headline and subtitle to the image-generator sidecar, then writes the rendered pages and manifest.json to social-media/summary/<slug-or-date>/ using the server's R2 credentials. That is the same dated key that GET /summary later reads for the dashboard's 'publish today's summary' flow, so an anonymous caller can replace that day's card. POST /generate-reel and /generate-reel-multi send caller-written narration to ElevenLabs with the server's API key. They then send the job to the reel encoder with the server's X-Reel-Token. The encoder runs the same services/reel-compose.js, which stores the result at social-media/reels/<api_football_id>.mp4 or social-media/reels/multi/<slug>.mp4. GET /reels lists those objects for publishing. The same open mount also exposes the Anthropic caption routes and the TikTok/YouTube publishers. The publishers attach the server's OAuth client secrets to any refresh token the caller sends. The sibling /image router reaches the same sidecar and requires Basic Auth.

**Root cause.** server.js:167 runs app.use('/api/social', socialRouter) with no authentication middleware. routes/social.js has no router-level guard and no per-route authorization on any handler, including the POST routes that change state and use the R2 write credentials, the reel-encoder token, or the Anthropic, ElevenLabs, TikTok and Google keys. Comparable admin surfaces are gated: /image (server.js:169) and /admin/cloudflare (server.js:161) use requireBasicAuth, and /ops uses requireOpsAdmin.

**Intended behavior.** Only authenticated admin-panel operators should be able to trigger social-media renders, write or overwrite objects in the public R2 bucket, drive the reel encoder, or spend the server's Anthropic, ElevenLabs, TikTok and Google credentials. Anonymous requests should get 401 before any of that work starts, as they do on /image/generate.

### Trace

1. **entrypoint** `server.js:167` `app.use('/api/social', socialRouter)` — The router is mounted for every caller with no middleware. The only middleware registered before it is cors (line 59) and express.json (line 90), and neither authenticates. Compare line 169, where /image uses requireBasicAuth.
2. **propagation** `routes/social.js:897` `router.post('/generate-summary')` — The handler has no auth check. date, slug, title, subtitle and format come straight from req.body (lines 898-901). The only gate is the R2-configuration check at line 914.
3. **propagation** `routes/social.js:935` `groupingSlug({slug,date,seed})` — The caller's slug, or the date when no slug is given (lines 757-760), becomes the R2 grouping key. A plain date therefore targets the same dated object that GET /summary serves.
4. **propagation** `routes/social.js:940` `generateSummaryImages({matches,format,title,subtitle,max_pages})` — The caller's title and subtitle go to the sidecar renderer through services/image-generator.js:250 (postToFlask '/generate-summary').
5. **propagation** `routes/social.js:958` `uploadToR2(`${SUMMARY_KEY_PREFIX}${setSlug}/${filename}`)` — Each rendered page is written to social-media/summary/<slug>/{feed,vertical}-N.jpg. The manifest is written at line 978.
6. **sink** `services/reel-compose.js:497` `uploadToR2 -> r2Client.send(new PutObjectCommand)` — PutObject runs with the server's R2 access key against the configured public bucket and replaces any object already at that key.

### Evidence

- `server.js:167` — app.use('/api/social', socialRouter) has no auth middleware.
- `server.js:169` — app.use('/image', requireBasicAuth, imagesRouter): the sibling sidecar-render path requires Basic Auth.
- `routes/social.js:413` — The comment 'Unlike POST /image/generate (basic auth, ...)' shows the authors knew the parallel path is gated. Lines 607-609 make the same point.
- `routes/social.js:1008` — GET /summary reads social-media/summary/<slug>/manifest.json from public R2 for the dashboard's publish-today flow (comment at lines 1001-1006). An anonymously overwritten manifest and card become the content offered for publishing.
- `routes/social.js:703` — generate-reel uses voice_script from the anonymous request body as the narration text (lines 703-704).
- `services/reel.js:394` — postToEncoder adds the server's REEL_ENCODER_TOKEN as X-Reel-Token to jobs built from anonymous input.
- `services/reel-compose.js:563` — The reel is stored at the fixed key social-media/reels/<apiFootballId>.mp4, or social-media/reels/multi/<slug>.mp4 at line 686. The remote encoder runs the same reel-compose.js (reel-encoder/server.js:61), so regenerating a reel replaces the library copy that GET /reels (social.js:1350) lists.
- `services/short-video.js:133` — The TikTok refresh exchange sends TIKTOK_CLIENT_SECRET with the refresh_token the caller supplies. This is reachable anonymously through /api/social/tiktok-reel (social.js:1306).
- `middleware/ops-admin.js:5` — A source comment says the Basic Auth credentials ship inside the admin's JavaScript. The stronger operator control, requireOpsAdmin (JWT plus admin_users), already exists and is the better gate for these routes.

### Bounded local reproduction

- **Dummy principal:** Unauthenticated client with no credentials, calling onde-server's /api/social routes directly.
- **Native input:**
  - `POST /image/generate {"match_data":{...},"format":"feed"} (no headers; control)`
  - `POST /image/generate with Authorization: Basic eDp5 (wrong credentials; control)`
  - `POST /api/social/generate-summary {"date":"2026-12-04","title":"V3 DUMMY TITLE","subtitle":"v3 dummy sub","format":"both"} (no headers)`
  - `POST /api/social/generate-reel {"api_football_id":202,"audio_id":"","duration":8,"voice_over":true,"voice_script":"v3 dummy narration"} (no headers)`
- **Instructions:**
  1. The independent harness scratch/v3-social.mjs sets only dummy env values: HTTP_USER/PASS, R2_*, ELEVENLABS_API_KEY, REEL_ENCODER_URL=http://127.0.0.1:9/compose, REEL_ENCODER_TOKEN, a nonexistent PYTHON_BIN and TMPDIR=cwd. It shapes the stubbed Supabase rows to one dummy match (api_football_id 202) and stubs the sidecar and encoder responses.
  2. It imports the real server.js, starts the sidecar stand-in, and dispatches each payload through globalThis.__expressApps[0].dispatch with an empty headers object, except the wrong-Basic control.
  3. Run: tools/sandbox.sh v3-20-routes-social-js-router-unauthenticated v3-social.mjs check-1. Controls: no network, read-only target, uid 65534, allowlisted env, prlimit CPU 60s / AS 2 GiB, 90s timeout. Output: agents/v3-20-routes-social-js-router-unauthenticated/artifacts/out/check-1.txt. It agrees with the hunter's agents/h01-social-access/artifacts/out/check-1.txt.

**Observed output.** agents/v3-20-routes-social-js-router-unauthenticated/artifacts/out/check-1.txt shows the following. /image/generate returned 401 'Authentication required.' with no credentials and 401 'Authentication failed.' with wrong Basic credentials, with no outbound calls either time. Anonymous POST /api/social/generate-summary with only a date returned 200 with slug '2026-12-04'. It sent the sidecar a body with title 'V3 DUMMY TITLE' and subtitle 'v3 dummy sub', then recorded S3 PutObjectCommand to Bucket=v3-bucket for Key=social-media/summary/2026-12-04/feed-1.jpg, vertical-1.jpg and manifest.json. Anonymous POST /api/social/generate-reel returned 200. It first POSTed to api.elevenlabs.io/v1/text-to-speech/... with the server's xi-api-key header and text 'v3 dummy narration', then POSTed to the encoder http://127.0.0.1:9/compose with the server's X-Reel-Token header and apiFootballId=202. The encoder-side R2 write of social-media/reels/202.mp4 happens in the separate encoder process. Locally it is source-traced (reel-compose.js:563), not observed.

**Invariant this proves.** Only authenticated admin-panel operators should be able to trigger social-media renders, write or overwrite objects in the public R2 bucket, drive the reel encoder, or spend the server's Anthropic, ElevenLabs, TikTok and Google credentials. Anonymous requests should get 401 before any of that work starts, as they do on /image/generate.

### Conditions and containment

- **authentication_level** — None. The caller sends no credentials.
- **network_routing** — The attacker's network can reach onde-server's /api/social path. The Dockerfile exposes the Express port (3000), and the admin panel calls these routes directly.
- **system_configuration** — The summary overwrite needs R2 credentials configured on onde-server; without them generate-summary returns 503 before rendering. The reel overwrite needs REEL_ENCODER_URL and REEL_ENCODER_TOKEN (or in-process ffmpeg plus R2), and narration needs ELEVENLABS_API_KEY.
- **environmental_dependency** — The image-generator sidecar must be running so renders succeed. Matches must exist for the chosen date or IDs.
- **user_interaction** — An admin has to publish the tampered asset from the dashboard before it reaches the brand's social accounts. The public R2 overwrite itself needs no interaction.

### Remediation and regression

Gate the whole social router at the mount point, and fix the root cause by authorizing per operator rather than with the shared Basic credential. Prefer requireOpsAdmin (bearer token plus an admin_users row), because middleware/ops-admin.js says the Basic credentials ship in the admin panel's JavaScript. Apply requireBasicAuth at minimum so the routes match /image right away. If GET /template-backgrounds/:filename must stay public for the canvas editor, carve out only that read-only route explicitly. Regression test: dispatch every /api/social route with no Authorization header, assert 401, and assert zero s3, fetch and anthropic entries in globalThis.__calls.

`server.js`:

```js
import { requireOpsAdmin } from './middleware/ops-admin.js';
// ...
app.use('/api/social', requireOpsAdmin, socialRouter); // operator-only: R2 writes, encoder token, paid API keys
```

**Severity rationale.** Likelihood high: No credential or precondition is needed beyond reaching the server. The routes and their request bodies are documented in the source and called by the admin panel's client code. Impact medium: An anonymous caller can overwrite operator-owned public R2 objects with headlines and narration they choose: the dated summary cards and their manifests, and the reel MP4s in the publishing library. They can also spend the server-credentialed encoder, TTS and LLM quota. Getting content onto the brand's social accounts still needs an admin to publish the tampered asset. No user data or server secret is disclosed.

## Anonymous /trophies?players= or ?coachs= makes one paid API-Football call per listed id, with no cap

`routes/trophies.js:unbounded-players-coachs-fanout` · **medium** · confidence high

GET /trophies is mounted with no authentication or rate-limit middleware. When the players (or coachs) query value is present, the handler splits it on '-' and sends one parallel API-Football /trophies request per element. Each request carries the server's x-apisports-key. The list is not capped, deduplicated or validated: repeated ids and even empty elements each cause a call. The only limit on N is the request-line and header size that the front proxy and Node accept. Node's default 16 KiB allows roughly 8000 elements with 1-character ids. So one anonymous GET can use thousands of calls from the API-Football quota, and the client can repeat it without limit. The live-sync worker uses the same API_FOOTBALL_KEY quota for live fixtures and match state.

**Root cause.** routes/trophies.js:53-61 maps every element of players.split('-') or coachs.split('-') to fetchFromApi('/trophies', ...) and runs them together with Promise.all. There is no maximum length, no dedupe, no numeric check, no cache and no auth. The rateLimit middleware in middleware/auth.js:158 is never mounted on this router (server.js:156) or anywhere else.

**Intended behavior.** Each anonymous request should cause a small, fixed number of upstream calls. That means a small maximum list size, deduplicated numeric ids, ideally a per-id cache, and a per-client rate limit on anonymous routes that spend the shared API-Football key.

### Trace

1. **entrypoint** `server.js:156` `app.use('/trophies', trophiesRouter)` — The router is mounted with no authentication or rate-limit middleware. The only app-wide middleware before it is cors and express.json (server.js:59-90), and neither limits anonymous non-browser requests.
2. **propagation** `routes/trophies.js:30` `router.get('/')` — players and coachs are taken directly from req.query. The only check is that some parameter is present (line 32).
3. **propagation** `routes/trophies.js:53` `router.get('/')` — players.split('-') produces an array whose size the caller controls. coachs.split('-') at line 58 follows the same pattern.
4. **sink** `routes/trophies.js:54` `router.get('/')` — One fetchFromApi('/trophies', {player: id}) call is made per element, all at once through Promise.all at line 55 (coach variant at lines 59-60). fetchFromApi (lines 10-23) sends API_HEADERS, which holds the server's API-Football key, to https://v3.football.api-sports.io.

### Evidence

- `routes/trophies.js:8` — API_HEADERS holds process.env.API_FOOTBALL_KEY and is attached to every fan-out fetch (line 18).
- `routes/trophies.js:13` — Empty values are skipped rather than rejected, so empty elements from a string of hyphens still each send an unparameterised /trophies request.
- `middleware/auth.js:158` — A per-IP rateLimit middleware exists but is not mounted on any route. Grep finds no import or use outside its definition and a legacy copy under sources/.
- `services/api-football.js:15` — The worker-side API-Football client uses the same API_FOOTBALL_KEY, so route-driven calls and worker calls draw on the same plan quota.
- `workers/live-sync.js:36` — The live-sync worker fetches fixtures through that shared client (also at line 119), and its own code expects 429 rate-limit responses. If the quota is exhausted, live match syncing for all users stops until the quota resets.

### Bounded local reproduction

- **Dummy principal:** An anonymous client with no credentials sends one GET request to the public /trophies endpoint with a long hyphen-separated players or coachs list.
- **Native input:**
  - `GET /trophies?players=1-2-3-...-1500 (6410-byte URL)`
  - `GET /trophies?coachs=1-2-3-...-300`
  - `GET /trophies?players=7-7-7-...(3000 times)`
  - `GET /trophies?players=------...(49 hyphens)`
- **Instructions:**
  1. Run inside the parent sandbox (tools/sandbox.sh: no network, read-only target, recording fetch stand-in) with the dummy API_FOOTBALL_KEY=dummy-apf-key. Import the real /home/user/onde-server/server.js and dispatch each GET with no auth headers through globalThis.__expressApps[0].dispatch.
  2. Count the fetch calls recorded in globalThis.__calls whose URL contains /trophies, and capture the x-apisports-key header passed to fetch. The output is in agents/v3-22-routes-trophies-js-unbounded-players-coa/artifacts/out/check-1.txt.

**Observed output.** Through the real router with no credentials, every request returned 200. players with 5 ids made 5 API-Football /trophies calls. players with 1500 ids (6410-byte URL) made 1500. coachs with 300 ids made 300. 3000 copies of the same id made 3000, so there is no dedupe. 49 hyphens (50 empty elements) made 50. Every call carried the server key header (dummy-apf-key). A single player=1 request made 1 call. Output: agents/v3-22-routes-trophies-js-unbounded-players-coa/artifacts/out/check-1.txt. This matches the hunter's independent result (N=10/500/2000 gave exactly N calls).

**Invariant this proves.** Each anonymous request should cause a small, fixed number of upstream calls. That means a small maximum list size, deduplicated numeric ids, ideally a per-id cache, and a per-client rate limit on anonymous routes that spend the shared API-Football key.

### Conditions and containment

- **authentication_level** — None. Any anonymous internet client can reach GET /trophies.
- **third_party_dependency** — How much damage this does depends on the API-Football plan's daily request quota or per-call billing. Either way, one request spends N upstream calls.
- **system_configuration** — N per request is limited only by the maximum request-line and header size of the deployed front proxy and Node (Node default 16 KiB, about 8000 elements with 1-character ids). Clients can repeat requests without limit because no rate limiter is mounted.

### Remediation and regression

Parse players and coachs into deduplicated numeric ids. Reject an empty list, or one with more than a small maximum (for example 20), with 400 before any upstream call. Also add a per-client rate limit to the anonymous API-Football proxy routers, including /trophies. Do not mount the existing middleware/auth.js rateLimit unchanged. It keys on req.user?.id || req.ip, and onde-server does not set trust proxy, so behind the Coolify/Traefik proxy req.ip is the proxy's address. The repository says this itself at routes/own-auth.js:42-43 and routes/fcm.js:15-18. Mounted as it is, every anonymous client would share one 100-requests-per-minute bucket, and one client could cut off /trophies (and every other route sharing that Map) for all users. Key the limiter on the address the nearest proxy appended to X-Forwarded-For, falling back to req.ip, as clientKey does in routes/own-auth.js:46-54. Trust cf-connecting-ip only if the owner confirms that Cloudflare fronts the origin and direct-to-origin traffic is blocked. Also prune expired entries so the Map stays bounded. Optionally cache trophies per id. Regression tests: players with 21 distinct ids returns 400 with no upstream call. players=1-1 makes exactly one call. players=--- returns 400. With X-Forwarded-For set to two different addresses, each gets its own bucket, and the request over the limit from one address returns 429 with no upstream call while the other address still gets 200.

`routes/trophies.js`:

```js
const MAX_IDS = 20;
const parseIds = (v) => [...new Set(String(v).split('-').filter(s => /^\d{1,9}$/.test(s)))];
// ...
} else if (players) {
  const playerIds = parseIds(players);
  if (!playerIds.length || playerIds.length > MAX_IDS) return res.status(400).json({ error: `players must list 1-${MAX_IDS} numeric ids` });
  const results = await Promise.all(playerIds.map(id => fetchFromApi('/trophies', { player: id })));
  finalResponse = results.flatMap(r => r.response || []);
} else if (coachs) {
  const coachIds = parseIds(coachs);
  if (!coachIds.length || coachIds.length > MAX_IDS) return res.status(400).json({ error: `coachs must list 1-${MAX_IDS} numeric ids` });
  const results = await Promise.all(coachIds.map(id => fetchFromApi('/trophies', { coach: id })));
  finalResponse = results.flatMap(r => r.response || []);
}
```

`middleware/auth.js`:

```js
// No `trust proxy` is set, so req.ip is the reverse proxy's address. Key on the address
// the nearest proxy appended to X-Forwarded-For (as routes/own-auth.js clientKey does).
function clientAddress(req) {
  const xff = req.get?.('x-forwarded-for');
  if (xff) {
    const parts = xff.split(',').map(s => s.trim()).filter(Boolean);
    if (parts.length) return parts[parts.length - 1];
  }
  return req.ip || 'unknown';
}

export function rateLimit(req, res, next) {
  const identifier = req.user?.id ? `u:${req.user.id}` : `ip:${clientAddress(req)}`;
  const now = Date.now();
  if (requestCounts.size > 50_000) {
    for (const [k, v] of requestCounts) if (now > v.resetTime) requestCounts.delete(k);
  }
  const entry = requestCounts.get(identifier);
  if (!entry || now > entry.resetTime) {
    requestCounts.set(identifier, { count: 1, resetTime: now + RATE_LIMIT_WINDOW });
    return next();
  }
  if (entry.count >= RATE_LIMIT_MAX_REQUESTS) {
    return res.status(429).json({ error: 'Too Many Requests', message: 'Rate limit exceeded. Try again later.' });
  }
  entry.count++;
  next();
}
```

`server.js`:

```js
import { requireBasicAuth, rateLimit } from './middleware/auth.js';
// ...
app.use('/trophies', rateLimit, trophiesRouter);
```

**Severity rationale.** Likelihood high: The attacker needs no credentials, only one simple GET request, and the server key is attached server-side. Impact medium: One request spends thousands of paid upstream calls on the quota the live-sync worker also uses. Exhausting it breaks live match data and the API-Football-backed routes for all users until the quota resets, or adds per-call cost. No data is exposed, and the service recovers when the quota resets.

## Anonymous reel narration spends the operator's ElevenLabs credits on caller text of any length, and a raw voice_id lets the caller redirect the keyed request to other ElevenLabs API paths

`services/reel.js:generateVoiceOver:unbounded-text-raw-voiceId` · **medium** · confidence high

POST /api/social/generate-reel and POST /api/social/generate-reel-multi are mounted with no authentication (server.js:167; routes/social.js has no router-level middleware). Both take voice_script and voice_id from the request body. When voice_over is true and voice_script is not blank, the trimmed script is passed unchanged to generateVoiceOver. That function POSTs it to ElevenLabs text-to-speech with the operator's xi-api-key header. ElevenLabs bills text-to-speech per character, and the only bound on the script in source is the 15mb JSON body limit (server.js:90). voice_id is placed raw into the URL path by template interpolation. Fetch resolves the URL with the WHATWG parser, so '../' segments move the request to another path under api.elevenlabs.io, '?' adds caller-chosen query parameters, and a trailing '#' turns the code's own '?output_format=...' into a fragment that is never sent. The caller therefore sends a keyed POST with body {text, model_id, voice_settings} to an api.elevenlabs.io path of their choosing, for example /v1/sound-generation. The host cannot be changed. GET /api/social/reel-voices lists the account's voice ids to anonymous callers, so any of the account's voices, including custom ones, can be chosen. If ElevenLabs returns 200, the audio is sent to the encoder, muxed into the reel and uploaded to the public R2 bucket under social-media/reels/ (or social-media/reels/multi/), and the route returns the public video_url. When ElevenLabs refuses a request, its error detail, including quota messages, is echoed in the route's 500 response.

**Root cause.** generateVoiceOver (services/reel.js:336-371) trusts both its text and requestedVoiceId arguments. It interpolates voiceId into `https://api.elevenlabs.io/v1/text-to-speech/${voiceId}?output_format=...` with no format check, no allowlist and no encodeURIComponent. The anonymous routes pass voice_script.trim() and voice_id straight from req.body (routes/social.js:704 and 729 for /generate-reel; 1162 and 1197 for /generate-reel-multi) with no length cap and no voice-id validation. No authentication guards the /api/social mount.

**Intended behavior.** Only an authenticated admin can start a reel render that synthesizes narration. Narration text is capped to what fits the reel's runtime, for example a fixed character limit derived from the maximum clip length. voice_id must match ElevenLabs' id format and be one of the account's listed voices, and it is URL-encoded as a single path segment so it can only select a voice under /v1/text-to-speech/.

### Trace

1. **entrypoint** `routes/social.js:659` `POST /api/social/generate-reel` — Anonymous handler on the unguarded /api/social mount (server.js:167). It destructures voice_over, voice_script and voice_id from req.body. The only checks are api_football_id present and matching a matches row, duration between 3 and 60 seconds, and no reel currently in flight.
2. **propagation** `routes/social.js:704` `POST /api/social/generate-reel` — voiceText = voice_script.trim(), with no length bound and no type check beyond optional-chained trim.
3. **propagation** `routes/social.js:729` `POST /api/social/generate-reel` — voiceId: voice_id is passed unvalidated into generateReel.
4. **propagation** `services/reel.js:617` `generateReel` — generateVoiceOver(voiceText.trim(), voicePath, voiceId) is called whenever the text is not blank.
5. **propagation** `services/reel.js:341` `generateVoiceOver` — voiceId = requestedVoiceId || ELEVENLABS_VOICE_ID || DEFAULT_VOICE_ID, with no format check or allowlist.
6. **sink** `services/reel.js:345` `generateVoiceOver` — Keyed POST to `https://api.elevenlabs.io/v1/text-to-speech/${voiceId}?output_format=mp3_44100_128`, with header xi-api-key = ELEVENLABS_API_KEY and the caller's full text in the JSON body. The WHATWG URL parsing used by fetch removes dot segments, and the fragment is not sent.

### Evidence

- `services/reel.js:345` — voiceId is interpolated into the URL path as raw template text, with no encodeURIComponent.
- `server.js:167` — app.use('/api/social', socialRouter) is mounted with no auth middleware, unlike the Basic-Auth mounts nearby (for example server.js:161 and 169).
- `server.js:90` — The only size control on the script is express.json({ limit: '15mb' }).
- `routes/social.js:1162` — /generate-reel-multi takes voiceText = voice_script.trim() the same way, and passes voice_id unvalidated at line 1197 into generateMultiReel, which calls generateVoiceOver.
- `routes/social.js:529` — GET /reel-voices returns listVoices() (voice id, name and preview_url for every voice in the account) to anonymous callers.
- `services/reel-compose.js:563` — The single-reel output is uploaded to social-media/reels/{apiFootballId}.mp4 in the public R2 bucket (multi reels go to social-media/reels/multi/{key}.mp4 at line 686). The route returns the resulting video_url.
- `services/reel.js:360` — ElevenLabs error detail, including quota messages, becomes the thrown message, which the route echoes in its 500 response.

### Bounded local reproduction

- **Dummy principal:** Unauthenticated internet client sending JSON POSTs to /api/social/generate-reel or /api/social/generate-reel-multi with no headers.
- **Native input:**
  - `POST /api/social/generate-reel {"api_football_id":2002,"audio_id":"","duration":10,"voice_over":true,"voice_script":"<51,000 characters of caller text>"}`
  - `POST /api/social/generate-reel {"api_football_id":2002,"audio_id":"","duration":10,"voice_over":true,"voice_script":"Ola.","voice_id":"../../v1/sound-generation#"}`
  - `POST /api/social/generate-reel {"api_football_id":2002,"audio_id":"","duration":10,"voice_over":true,"voice_script":"Ola.","voice_id":"abc?enable_logging=false#"}`
  - `POST /api/social/generate-reel-multi {"api_football_ids":[2002,2003],"audio_id":"","slide_duration":3,"voice_over":true,"voice_script":"<51,000 characters of caller text>","voice_id":"../../v1/sound-generation#"}`
- **Instructions:**
  1. In the parent sandbox (no network, read-only target), set dummy ELEVENLABS_API_KEY and ANTHROPIC_API_KEY and REEL_ENCODER_URL=http://127.0.0.1:9/compose. Shape the matches .single() and .in() results to return dummy rows 2002 and 2003, and stub fetch so ElevenLabs and the encoder answer 200.
  2. Import the real server.js and dispatch each payload through globalThis.__expressApps[0].dispatch with empty headers.
  3. For each ElevenLabs fetch, record the raw URL, the URL as normalized by Node's native WHATWG Request constructor (new Request(url).url), whether the operator xi-api-key header is attached, and the character length of the JSON text field. Count the encoder posts. The output is in agents/v3-25-services-reel-js-generatevoiceover-unbou/artifacts/out/check-1.txt.

**Observed output.** (agents/v3-25-services-reel-js-generatevoiceover-unbou/artifacts/out/check-1.txt)

Payload 1: status 200. One POST to https://api.elevenlabs.io/v1/text-to-speech/pNInz6obpgDQGcFmaJgB?output_format=mp3_44100_128 carried the operator key and all 50,999 trimmed characters. One encoder post followed, and the public video_url was returned.

Payload 2: status 200. The raw URL .../v1/text-to-speech/../../v1/sound-generation#?output_format=mp3_44100_128 was normalized by native Request to https://api.elevenlabs.io/v1/sound-generation; the fragment is not sent. It was POSTed with the operator key and the caller's text.

Payload 3: the effective request was /v1/text-to-speech/abc?enable_logging=false, with output_format pushed into the unsent fragment.

Payload 4: /generate-reel-multi sent 50,999 characters with the operator key to the normalized /v1/sound-generation URL, and returned 200 with a video_url.

What ElevenLabs actually does with these requests was not observed, because it is an external service.

**Invariant this proves.** Only an authenticated admin can start a reel render that synthesizes narration. Narration text is capped to what fits the reel's runtime, for example a fixed character limit derived from the maximum clip length. voice_id must match ElevenLabs' id format and be one of the account's listed voices, and it is URL-encoded as a single path segment so it can only select a voice under /v1/text-to-speech/.

### Conditions and containment

- **authentication_level** — None: any internet client that can reach onde-server.
- **system_configuration** — ELEVENLABS_API_KEY is configured on onde-server, as the admin voice-over feature requires.
- **data_state** — For /generate-reel, api_football_id must exist in matches. For /generate-reel-multi, every supplied api_football_id must exist, or only slide_urls are supplied. No other reel can be rendering at that moment: renders are single-flight, so a concurrent request gets 429.
- **third_party_dependency** — ElevenLabs' own per-request character limit, per-key credit quota and per-endpoint request validation are outside the repository. They cap what one request can spend, and they decide whether a redirected path such as /v1/sound-generation accepts the {text, model_id, voice_settings} body. Each request ElevenLabs accepts spends operator credits on caller-chosen text.

### Remediation and regression

Require admin authentication for every reel, voice-listing and other paid route under /api/social. Cap narration length to what the reel can hold. Validate voice_id against a strict id format and the account's voice list, and URL-encode it as a single path segment. Do not echo raw ElevenLabs error details to callers.

`services/reel.js`:

```js
const MAX_NARRATION_CHARS = 1500;
const VOICE_ID_RE = /^[A-Za-z0-9]{16,40}$/;
export async function generateVoiceOver(text, outputPath, requestedVoiceId) {
  const apiKey = process.env.ELEVENLABS_API_KEY;
  if (!apiKey) throw new Error('ELEVENLABS_API_KEY not configured on the server');
  if (typeof text !== 'string' || !text.trim() || text.length > MAX_NARRATION_CHARS) throw new Error('narration must be 1-1500 characters');
  const voiceId = requestedVoiceId || process.env.ELEVENLABS_VOICE_ID || DEFAULT_VOICE_ID;
  if (typeof voiceId !== 'string' || !VOICE_ID_RE.test(voiceId)) throw new Error('invalid voice id');
  if (requestedVoiceId && !(await listVoices()).some((v) => v.id === voiceId)) throw new Error('unknown voice id');
  const resp = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${encodeURIComponent(voiceId)}?output_format=mp3_44100_128`, { /* unchanged */ });
  // ...
}
```

`routes/social.js`:

```js
router.use(['/generate-reel', '/generate-reel-multi', '/reel-voices'], requireBasicAuth);
// in both reel handlers, before any paid call:
if (voice_script !== undefined && (typeof voice_script !== 'string' || voice_script.length > 1500)) {
  return res.status(400).json({ error: 'voice_script must be a string of at most 1500 characters' });
}
if (voice_id !== undefined && (typeof voice_id !== 'string' || !/^[A-Za-z0-9]{16,40}$/.test(voice_id))) {
  return res.status(400).json({ error: 'invalid voice_id' });
}
```

**Severity rationale.** Likelihood high: No credentials are needed. One JSON POST does it, and an anonymous route lists the voice ids. The only friction is a valid api_football_id and the single-flight lock. Impact medium: Operator-paid ElevenLabs credits are spent on attacker-chosen text in the account's voices, up to ElevenLabs' own per-request limit and per-key quota. The keyed POST can be redirected to other api.elevenlabs.io paths, though whether those accept the fixed body is an ElevenLabs fact. The resulting narration is published at an operator-branded public R2 URL. Because rendering is single-flight, the admin reel feature is unavailable while abuse runs. The key is not disclosed, and the host cannot be changed.

## Anonymous slide_urls download has no size cap or deadline and holds the process-wide reel lock, blocking all reel generation

`services/reel.js:resolveSlideImages:unbounded-slide-download-holds-reel-lock` · **medium** · confidence high

Anyone can call POST /api/social/generate-reel-multi without authentication and pass up to 10 slide_urls of their choosing. In services/reel.js, resolveSlideImages fetches each URL with no AbortSignal, no total deadline and no byte limit. It buffers the whole body with resp.arrayBuffer() and writes it into a per-job directory under os.tmpdir(). This runs inside the process-wide withReelLock, after reelInFlight has been set to true. The flag is cleared only when the whole job settles. Both reel routes answer 429 while the flag is set. So a caller who points one slide at a server that keeps sending a byte now and then holds the lock and the flag for as long as that body keeps flowing, and every other operator's /generate-reel and /generate-reel-multi request is refused for that whole time. Undici's default body timeout only measures the gap between chunks, so it does not end a trickle. A caller who points a slide at a large body makes Node buffer all of it and write it to tmp. Two things were demonstrated locally: the lock was held for the whole length of the trickled body, and a 16 MiB body was written in full with no length check. Process-wide memory exhaustion, Content-Encoding decode amplification and ffmpeg cost from oversized images were not demonstrated, and the severity does not rely on them.

**Root cause.** resolveSlideImages (services/reel.js:246) calls fetch(slide.url) with no options, so there is no signal or deadline. It then reads the whole body with resp.arrayBuffer() and passes it to fs.writeFile (services/reel.js:251) with no Content-Length check and no streamed byte check. generateMultiReel calls it inside withReelLock right after reelInFlight=true (services/reel.js:663-664), and the flag is reset only in finally (services/reel.js:699). The routes use isReelInFlight() (services/reel.js:573) to refuse every other caller with 429 (routes/social.js:685, 1132). The only bounds visible in source are the slide count (routes/social.js:1115, MAX_REEL_SLIDES=10) and, outside the repo, undici's per-chunk idle timeouts. Neither limits total bytes or total time.

**Intended behavior.** Each caller-supplied slide download should have a short total deadline and a streamed byte cap close to what a slide needs. The sibling encoder already rejects request bodies over 64 MiB (reel-encoder/server.js:87). A slow or oversized source should fail only that job, quickly, and release the reel lock and flag so other operators are not blocked.

### Trace

1. **entrypoint** `server.js:167` `app.use('/api/social', socialRouter)` — Social router mounted with no authentication middleware; routes/social.js has no router.use auth either
2. **propagation** `routes/social.js:1102` `router.post('/generate-reel-multi')` — slide_urls taken from the anonymous request body; only the combined count is checked (line 1115)
3. **propagation** `routes/social.js:1191` `router.post('/generate-reel-multi')` — Slides of the form {url} passed to generateMultiReel
4. **propagation** `services/reel.js:664` `generateMultiReel` — reelInFlight=true inside the process-wide withReelLock; cleared only in the finally block at line 699 when the whole job settles
5. **propagation** `services/reel.js:246` `resolveSlideImages` — fetch(slide.url) called with no options: no AbortSignal, no deadline, no size limit
6. **sink** `services/reel.js:251` `resolveSlideImages` — Whole body buffered with arrayBuffer() and written to the os.tmpdir() job directory with no byte cap; the lock and flag stay held until the body completes

### Evidence

- `services/reel.js:246` — const resp = await fetch(slide.url); no options object, so no AbortSignal or total deadline
- `services/reel.js:251` — await fs.writeFile(imagePath, Buffer.from(await resp.arrayBuffer())); full-body buffering with no Content-Length or streamed length check
- `services/reel.js:573` — isReelInFlight() exposes the process-wide flag that both routes use to refuse every other caller
- `services/reel.js:699` — reelInFlight=false only in finally, after slide download, composition and upload all settle
- `routes/social.js:1132` — generate-reel-multi returns 429 while any reel is in flight; generate-reel does the same at line 685
- `routes/social.js:1115` — Only the slide count is bounded (MAX_REEL_SLIDES=10, services/reel-compose.js:302); nothing bounds the bytes or time per slide
- `reel-encoder/server.js:87` — Sibling control: the encoder caps its request body at 64 MiB, but the Node-side download that feeds it has no cap

### Bounded local reproduction

- **Dummy principal:** Anonymous internet client that can host a slow or large HTTP response
- **Native input:**
  - `POST /api/social/generate-reel-multi {"slide_urls":["http://big.verifier.invalid/a.jpg","http://trickle.verifier.invalid/b.jpg"],"slug":"verifier-a"}; fixtures: a.jpg = 16 MiB stream, b.jpg = 1 byte every 200 ms until released`
  - `POST /api/social/generate-reel-multi {"slide_urls":["http://other.verifier.invalid/x.jpg"],"slug":"verifier-b"}`
  - `POST /api/social/generate-reel {"api_football_id":1}`
- **Instructions:**
  1. Run in the parent sandbox (no external network, uid 65534, 64 MiB tmpfs, AS 2 GiB, CPU 60s, timeout 90s). Import the real server.js, then replace globalThis.fetch with in-process fixtures that return real Response streams for the two fixture hosts and record the options passed
  2. Send request A without awaiting it, then wait for slide-00.jpg under TMPDIR/reel-multi-verifier-a-*. At about 1s, 3s and 5s, send requests B and C with no auth headers. Then end the trickled body and watch for the 'slide(s) ready' log
  3. Run: tools/sandbox.sh v3-26-services-reel-js-resolveslideimages-unbo v1.mjs check-1 TMPDIR=<scratch>/run; output in agents/v3-26-services-reel-js-resolveslideimages-unbo/artifacts/out/check-1.txt

**Observed output.** From agents/v3-26-services-reel-js-resolveslideimages-unbo/artifacts/out/check-1.txt: slide-00 bytes written = 16777216 (all 16 MiB). Both fixture fetches were called with no options (signal=false, optsKeys=[]). At about 1s, 3s and 5s, with 4, 14 and 24 bytes trickled, request A was still pending, B generate-reel-multi got 429 and C generate-reel got 429. The '2 slide(s) ready' log appeared only after the trickled body was ended, at 5.0s, so the lock was held for exactly as long as the caller-controlled body kept flowing. This matches the hunter's independent check-2, which used a 12 MiB body and a body that never finishes.

**Invariant this proves.** Each caller-supplied slide download should have a short total deadline and a streamed byte cap close to what a slide needs. The sibling encoder already rejects request bodies over 64 MiB (reel-encoder/server.js:87). A slow or oversized source should fail only that job, quickly, and release the reel lock and flag so other operators are not blocked.

### Conditions and containment

- **authentication_level** — None: /api/social is mounted without auth at server.js:167 (tracked separately as the unauthenticated /api/social mount)
- **third_party_dependency** — The caller controls an HTTP server reachable from the onde-server instance that can send a large body or trickle bytes slowly enough to stay under undici's per-chunk body timeout
- **data_state** — No other reel is in flight when the request arrives, so this request passes the isReelInFlight check and takes the lock

### Remediation and regression

Download each slide with a total deadline and a streamed byte cap, and check Content-Length first. Reject non-image or oversized content before ffmpeg. Move reelInFlight=true and mkdtemp inside the try so the flag is always cleared. Downloading caller URLs before taking the lock, or giving the whole job a deadline, also stops one slow source from blocking other operators. Optionally restrict slide_urls to the project's own R2/CDN origin.

`services/reel.js`:

```js
const SLIDE_MAX_BYTES = 15 * 1024 * 1024;
const SLIDE_FETCH_TIMEOUT_MS = 20_000;

async function downloadSlide(url, dest) {
  const ctrl = new AbortController();
  const signal = AbortSignal.any([ctrl.signal, AbortSignal.timeout(SLIDE_FETCH_TIMEOUT_MS)]);
  const resp = await fetch(url, { signal });
  if (!resp.ok) throw new Error(`could not fetch ${url} (HTTP ${resp.status})`);
  if (Number(resp.headers.get('content-length')) > SLIDE_MAX_BYTES) { ctrl.abort(); throw new Error(`${url} exceeds ${SLIDE_MAX_BYTES} bytes`); }
  const chunks = []; let total = 0;
  for await (const chunk of resp.body) {
    total += chunk.byteLength;
    if (total > SLIDE_MAX_BYTES) { ctrl.abort(); throw new Error(`${url} exceeds ${SLIDE_MAX_BYTES} bytes`); }
    chunks.push(chunk);
  }
  await fs.writeFile(dest, Buffer.concat(chunks));
}
// in resolveSlideImages: if (slide.url) { const imagePath = path.join(tmpDir, filename); await downloadSlide(slide.url, imagePath); imagePaths.push(imagePath); sources.add('url'); continue; }
// in generateReel/generateMultiReel: let tmpDir; try { reelInFlight = true; tmpDir = await fs.mkdtemp(...); ... } finally { reelInFlight = false; if (tmpDir) fs.rm(tmpDir, { recursive: true, force: true }).catch(() => {}); }
```

**Severity rationale.** Likelihood high: The route is unauthenticated. One request plus one slow HTTP response that the attacker controls is enough, and it costs the attacker almost nothing. Impact medium: Reel generation, both single and combined, is refused to every operator for as long as the attacker keeps the slide body trickling. Recovery may need the source to stop or a process restart. Uncapped bodies are written to shared tmp. The effect is limited to the reel feature. Process-wide memory exhaustion was not demonstrated.

## Anonymous SSRF through slide_urls in /api/social/generate-reel-multi, with fetched image bytes published to the public R2 bucket

`services/reel.js:resolveSlideImages:unrestricted-slide-url-fetch` · **medium** · confidence high

POST /api/social/generate-reel-multi reads slide_urls from the request body. Each URL goes unchanged to a server-side fetch() with no restriction on scheme, host, port, redirects or size. An anonymous caller can therefore make onde-server send GET requests to internal, loopback and link-local addresses. The route returns the error message to the caller, and that message contains the target URL and its HTTP status ('could not fetch <url> (HTTP n)'). This works as an internal status and endpoint oracle. A refused connection surfaces as a different fetch error, which also tells the caller whether a port is open. When the target answers 2xx, the bytes are written as a slide and sent as image0 to the reel encoder under the caller's grouping slug. The encoder is reel-encoder in production (or composeAndUploadMulti in-process). It runs ffmpeg on the slides and uploads social-media/reels/multi/<slug>.mp4 to the public R2 bucket. Without a cover frame, it also uploads the raw first slide verbatim as social-media/reels/multi/<slug>.jpg. Internal responses that ffmpeg can decode as images can thus be read back publicly. The same path lets any caller put attacker-hosted imagery into the official bucket under any sanitised slug, including canonical day slugs.

**Root cause.** resolveSlideImages (services/reel.js:245-251) calls fetch(slide.url) directly. The route (routes/social.js:1111, 1152) passes caller slide_urls through with only an array check and a combined count check. No code restricts slide sources to the app's own R2_PUBLIC_BASE_URL summary objects, which the route and function comments describe as the intended source. The /api/social router is mounted with no authentication (server.js:167).

**Intended behavior.** slide_urls should accept only https URLs under R2_PUBLIC_BASE_URL with the social-media/summary/ prefix, or the route should take summary slugs and resolve them server-side. Fetches should refuse redirects and cap the body size. Errors should not echo the upstream URL or status to the caller.

### Trace

1. **entrypoint** `routes/social.js:1102` `POST /generate-reel-multi` — Anonymous route handler. slide_urls and slug are destructured from req.body on lines 1103-1107. The router is mounted without middleware at server.js:167.
2. **propagation** `routes/social.js:1111` `POST /generate-reel-multi` — Any array is accepted as urls. The only check is the combined count against MAX_REEL_SLIDES (line 1115).
3. **propagation** `routes/social.js:1152` `POST /generate-reel-multi` — Each caller URL becomes a {url} slide unchanged.
4. **propagation** `routes/social.js:1191` `POST /generate-reel-multi` — The slides and the caller-derived grouping slug are passed to generateMultiReel.
5. **propagation** `services/reel.js:669` `generateMultiReel` — resolveSlideImages is called with the caller slides.
6. **sink** `services/reel.js:246` `resolveSlideImages` — fetch(slide.url) is sent to the caller-chosen destination with default options, so redirects are followed.

### Evidence

- `services/reel.js:248` — A non-2xx upstream puts the URL and HTTP status into the thrown error. The route sends it to the caller at routes/social.js:1213, which makes a status oracle.
- `services/reel.js:251` — The whole response body is buffered with arrayBuffer() with no size cap and written as the slide file.
- `services/reel.js:558` — The slide bytes, sent as image0..N together with the caller key, are posted to the reel encoder. Without REEL_ENCODER_URL, line 697 composes and uploads in-process instead.
- `reel-encoder/server.js:150` — The encoder passes the received slides and key to composeAndUploadMulti, which does the ffmpeg encode and the R2 writes.
- `services/reel-compose.js:686` — The video object key is social-media/reels/multi/<sanitised caller slug>.mp4 in the public bucket (sanitiseReelKey stops prefix escape but lets the caller choose any slug).
- `services/reel-compose.js:689` — After a successful ffmpeg encode, slides[0] is uploaded verbatim as the public thumbnail with content type image/jpeg. Without a cover, slides[0] holds the raw fetched bytes.
- `server.js:167` — /api/social is mounted with no authentication middleware.

### Bounded local reproduction

- **Dummy principal:** Unauthenticated internet client calling the public onde-server API.
- **Native input:**
  - `POST /api/social/generate-reel-multi {"slide_urls":["http://10.0.0.7:2375/version"],"audio_id":"","slug":"v327-probe"}`
  - `POST /api/social/generate-reel-multi {"slide_urls":["http://127.0.0.1:5001/health"],"audio_id":"","slug":"day-2026-12-05"}`
- **Instructions:**
  1. In the parent sandbox (no network, stubbed fetch and S3), run agents/v3-27-services-reel-js-resolveslideimages-unre/scratch/v327check1.mjs with TMPDIR set to the tmpfs and REEL_ENCODER_URL=http://reel-encoder.invalid/compose. It imports the real server.js and dispatches both payloads with empty headers.
  2. The harness wraps fetch. It returns 404 for the internal host:port, returns marker bytes 'INTERNAL-SECRET-IMAGE-BYTES-v327' for the loopback URL, and records every fetch URL plus the encoder FormData (key, slideCount, image0 content). Output is in agents/v3-27-services-reel-js-resolveslideimages-unre/artifacts/out/check-1.txt.
  3. The ffmpeg decode and the R2 PutObject on the encoder were not executed locally (no ffmpeg or encoder process in the sandbox). They are established from source at reel-encoder/server.js:150 and services/reel-compose.js:678-689.

**Observed output.** Case A: one recorded GET to http://10.0.0.7:2375/version with the default redirect mode, sent anonymously. The route returned 500 {"error":"Failed to generate combined reel: slide 1: could not fetch http://10.0.0.7:2375/version (HTTP 404)"}. Case B: a recorded GET to http://127.0.0.1:5001/health, then a POST to the encoder. Its form had key='day-2026-12-05', slideCount='1', image0 of type image/jpeg whose content equalled the fetched marker bytes. The route returned 200 with slug 'day-2026-12-05' (agents/v3-27-services-reel-js-resolveslideimages-unre/artifacts/out/check-1.txt).

**Invariant this proves.** slide_urls should accept only https URLs under R2_PUBLIC_BASE_URL with the social-media/summary/ prefix, or the route should take summary slugs and resolve them server-side. Fetches should refuse redirects and cap the body size. Errors should not echo the upstream URL or status to the caller.

### Conditions and containment

- **authentication_level** — None. The /api/social router has no auth middleware.
- **data_state** — No reel render may be in flight, or the route returns 429.
- **network_routing** — Which internal, loopback or link-local hosts the onde-server container can reach depends on the deployed Coolify network. The status oracle needs only the request to be sent. Public read-back also needs the target to return a 2xx body that ffmpeg decodes as an image, and the request must not use cover=true.
- **system_configuration** — The R2 write needs R2 credentials on the reel encoder (production, REEL_ENCODER_URL set) or on onde-server (in-process path). The bucket is served publicly at R2_PUBLIC_BASE_URL.

### Remediation and regression

Allow slide sources only from this app's R2 public summary prefix, or accept summary slugs and build the URLs server-side. Refuse redirects, cap the body size, and return a generic error without the upstream URL or status. Separately, add authentication to /api/social (owned by the peer access-control unit).

`services/reel.js`:

```js
const SLIDE_PREFIX = `${R2_PUBLIC_BASE_URL}/social-media/summary/`;
const MAX_SLIDE_BYTES = 8 * 1024 * 1024;
function assertAllowedSlideUrl(raw) {
  let u; try { u = new URL(raw); } catch { throw new Error('invalid slide url'); }
  if (u.protocol !== 'https:' || u.username || u.password || !u.href.startsWith(SLIDE_PREFIX)) {
    throw new Error('slide urls must point at published summary pages');
  }
  return u.href;
}
// in resolveSlideImages:
let resp;
try { resp = await fetch(assertAllowedSlideUrl(slide.url), { redirect: 'error' }); }
catch { throw new Error(`slide ${index + 1}: could not be fetched`); }
if (!resp.ok) throw new Error(`slide ${index + 1}: could not be fetched`);
const len = Number(resp.headers.get('content-length') || 0);
if (len > MAX_SLIDE_BYTES) throw new Error('slide too large');
const buf = Buffer.from(await resp.arrayBuffer());
if (buf.length > MAX_SLIDE_BYTES) throw new Error('slide too large');
```

**Severity rationale.** Likelihood high: One anonymous request with no prerequisites reaches the fetch. The route has no middleware and needs no knowledge beyond a URL. Impact medium: The server can be used to reach internal networks, and the error text gives a status and port oracle. Image-typed internal responses can be read back publicly. Arbitrary content can be placed in the official public bucket under any reel slug. Non-image internal responses are not returned to the caller, and the set of reachable internal services depends on the deployment.

## Anonymous /match-videos/:id?refresh=true forces 28 to 400 uncached YouTube search.list calls per request

`services/youtube.js:match-videos-refresh-search-fanout` · **medium** · confidence high

The public GET /match-videos/:matchId route is mounted at both /videos and the root, with no auth and no rate limiter. Any caller can send refresh=true to skip the 24-hour cache and can choose the region list. YouTubeService.fetchMatchVideos then makes one search.list call for each approved channel in the chosen regions, for each query variant (up to 5) and for each of the 4 video types. The code counts each call at 100 YouTube quota units. The default region (BR) makes 28 search calls (2,800 units). All regions together make 80 calls over 20 distinct channels (8,000 units) when results come back, and 400 calls (40,000 units) when nothing matches. 40,000 units is four times YouTube's default daily project quota of 10,000 units. Each call carries the server's YOUTUBE_API_KEY. The match id must exist in fixtures or in match_details. The cache can also be bypassed without refresh=true: any new region string, such as an extra unknown code, misses the cache key and runs the full fan-out.

**Root cause.** routes/videos.js:72 skips getCachedVideos whenever the caller sends refresh=true. Regions come from the caller's region string (lines 41 and 61-63) and are not checked against an allowlist, and the raw string also serves as the cache key (services/youtube.js:517, 502). services/youtube.js:332-369 loops over 4 types and up to 5 queries, and searchVideos (lines 208-229) makes one axios search call per approved channel. No auth middleware, rate limiter (middleware/auth.js rateLimit is never mounted), per-match refresh cooldown or per-request search budget sits on this path.

**Intended behavior.** Anonymous callers should only be able to read cached video results. Refreshes should come from a background job or an authenticated admin path, with a per-match cooldown. Region input should be limited to known codes in a canonical form, and each refresh should have a small, fixed search budget.

### Trace

1. **entrypoint** `server.js:159` `app.use('/', videosRouter)` — The videos router is mounted at the root (and at /videos on line 158) with no auth or rate-limit middleware. The only global middleware is cors, which lets requests with no Origin through, and express.json.
2. **propagation** `routes/videos.js:72` `router.get('/match-videos/:matchId')` — refresh=true skips the getCachedVideos lookup. The caller's region string (default 'BR', line 41) is split on commas into the region list (lines 61-63).
3. **propagation** `routes/videos.js:187` `processMatchVideos` — Once the match is found in fixtures (or in match_details as a fallback), calls youtubeService.fetchMatchVideos with the caller-chosen regions.
4. **propagation** `services/youtube.js:341` `YouTubeService.fetchMatchVideos` — For each of the 4 VIDEO_KEYWORDS types, runs up to 5 query variants and calls searchVideos with every approved channel. It stops early only at 5 or more videos, or after 3 queries once some videos exist.
5. **sink** `services/youtube.js:228` `YouTubeService.searchVideos` — Makes one axios GET to https://www.googleapis.com/youtube/v3/search per approved channel, with key set to the server's YOUTUBE_API_KEY, and adds 100 to quotaUsed (line 229).

### Evidence

- `services/youtube.js:303` — getApprovedChannels (lines 108-126) returns the deduplicated union of channels for the requested regions: 7 for BR and 20 distinct across all 8 regions.
- `services/youtube.js:363` — The "Don't burn quota" stop only applies after 3 queries and only when some videos were found. With no results, all 5 queries run for every type.
- `services/youtube.js:502` — The cache upsert keys rows on the caller's raw region string. getCachedVideos (line 517) reads with the same raw string and a 24-hour TTL (line 533), so a new region string misses the cache even without refresh=true.
- `routes/videos.js:212` — The response includes quota_used. It is a running total kept for the life of the process on the singleton service, not a per-request figure, so every response also reveals the server's total YouTube spend since startup.
- `middleware/auth.js:158` — A rateLimit middleware is defined here, but no route or app.use mounts it, so nothing source-visible limits anonymous calls to this route.

### Bounded local reproduction

- **Dummy principal:** An anonymous client sends one GET to the public match-videos endpoint for any existing match id, with refresh=true and optionally every region code.
- **Native input:**
  - `GET /match-videos/555?league=39&season=2024&refresh=true`
  - `GET /videos/match-videos/555?league=39&season=2024&refresh=true`
  - `GET /match-videos/555?league=39&season=2024&refresh=true&region=BR,US,UK,ES,IT,DE,FR,GLOBAL`
  - `GET /match-videos/555?league=39&season=2024&region=BR,US,UK,ES,IT,DE,FR,GLOBAL,q1`
- **Instructions:**
  1. In the parent sandbox (tools/sandbox.sh: no network, read-only target, uid 65534, empty env plus a dummy YOUTUBE_API_KEY), import the real server.js and dispatch each payload through globalThis.__expressApps[0].dispatch with no headers. Harness-only change: setTimeout delays of 100 ms or more are cut to 0.
  2. Supabase stand-in returns one fixture row (external_id 555, league 39, kickoff 2024-03-02), two team names and a league name. match_youtube_videos returns a fresh row (fetched_at now) only for a chosen region key; other keys get PGRST116.
  3. The axios stand-in returns one item per search (results case) or zero items (no-results case). Count the recorded calls to https://www.googleapis.com/youtube/v3/search and check each one's key param. Output: agents/v3-28-services-youtube-js-match-videos-refresh/artifacts/out/check-1.txt

**Observed output.** agents/v3-28-services-youtube-js-match-videos-refresh/artifacts/out/check-1.txt: Control without refresh and with a fresh BR cache row: 200 cached, 0 YouTube calls. With refresh=true and the same fresh cache row: 28 search calls over 7 channels plus 4 videos calls, at both /match-videos and /videos/match-videos. All regions with results: 80 search calls over 20 distinct channels. All regions with no results: 400 search calls (40,000 units at the code's 100 units per call). Without refresh, a new region key (all regions plus 'q1') missed the cache and made 80 search calls. The match_details fallback with a non-year season made 28 calls. An unknown match returned 404 with 0 calls. Every search call carried the server key, and each refresh upserted a cache row keyed by the raw region string.

**Invariant this proves.** Anonymous callers should only be able to read cached video results. Refreshes should come from a background job or an authenticated admin path, with a per-match cooldown. Region input should be limited to known codes in a canonical form, and each refresh should have a small, fixed search budget.

### Conditions and containment

- **authentication_level** — None. Any anonymous client that sends no Origin header, or an allowed one, reaches the route.
- **data_state** — The matchId must exist in fixtures (for the given league and a year season) or in match_details. Unknown ids return 404 with no YouTube calls.
- **third_party_dependency** — The real-world effect depends on the YouTube Data API quota of the Google Cloud project behind YOUTUBE_API_KEY (10,000 units per day by default). Whether other features, such as the separate melhores-momentos app, share that key or project is a deployment fact. Any edge rate limiter in front of the service is not in the repository.

### Remediation and regression

Do not let anonymous requests trigger refreshes. Serve the cache only, and refresh from the background job or an authenticated admin path with a per-match cooldown (for example, skip if fetched_at is under 1 hour old). Canonicalise regions against the known code set: uppercase, deduplicate, sort, and allow at most 2. Then build both the channel list and the cache key from that canonical list, so new strings cannot miss the cache. Cap total searches per refresh, for example one query per type and a fixed channel limit. Stop returning the process-wide quota_used in responses. Regression tests: an anonymous refresh=true makes 0 YouTube calls; region=BR,q1 is rejected or uses the BR cache key; at most N search calls per refresh.

`routes/videos.js`:

```js
const ALLOWED_REGIONS = new Set(['BR','US','UK','ES','IT','DE','FR','GLOBAL']);
const regionList = [...new Set(String(region).split(',').map(r => r.trim().toUpperCase()))].sort();
if (!regionList.length || regionList.length > 2 || !regionList.every(r => ALLOWED_REGIONS.has(r))) {
  return res.status(400).json({ error: 'region must be 1-2 known codes' });
}
const regions = regionList.length === 1 ? regionList[0] : regionList;
// Anonymous callers never bypass the cache; refreshes run in the background worker or an authenticated admin route.
const cachedVideos = await youtubeService.getCachedVideos(parseInt(matchId, 10), regions);
if (cachedVideos) { /* return cached as before */ }
return res.status(404).json({ error: 'videos not yet available' });
```

**Severity rationale.** Likelihood high: A single anonymous GET with a public match id and refresh=true is enough. No secret or special header is needed, and no source-visible rate limit applies. Impact medium: One all-regions no-result request spends 40,000 units, and a default request spends 2,800, of the server's shared YouTube quota. Under a default-sized quota, one or a few requests stop YouTube video lookups for every user until the daily reset. The effect is limited to availability and spend; there is no data exposure.

