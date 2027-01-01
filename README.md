# Hamro Bid

## Overview

Async bidding platform API built with FastAPI + PostgreSQL , with real-time bidding over WebSocket fanned out through Redis pub/sub so events reach subscribers across multiple Uvicorn workers.

## Tech stack

- FastAPI + SQLModel (async SQLAlchemy 2.x) + asyncpg
- PostgreSQL 16 (Docker)
- Redis 7 — pub/sub for WS fanout + sorted sets for watcher presence
- WebSocket (/ws) — single connection per client, subscribe per item
- JWT auth (access 15 min + refresh) via HttpOnly cookies
- Google OAuth 2.0 — ID token verification with google-auth
- pwdlib (argon2) for password and OTP hashing
- Docker Compose — postgres, redis, backend (2 Uvicorn workers)

## Architecture

```
Flutter client
   |  HTTP (REST)                    WS (wss://.../ws)
   v                                    v
FastAPI (Uvicorn, 2 workers) -- Redis pub/sub ("bids" channel)
   |                                    |
   | asyncpg                            | ZSET presence:{item_id}
   v                                    v
PostgreSQL                          Redis
```

- REST handles auth, items, bids, watchlist, stats, profile, uploads.
- WS is read-mostly: client sends subscribe / unsubscribe / ping; server pushes data, watchers, subscribed.
- Bid writes go through REST only — validation, row lock, and transaction live there.
- Redis pub/sub carries events between workers; each worker has one subscriber task that fans out to its local sockets.
- Watcher presence is a Redis sorted set per item (score = last heartbeat), pruned after 30s — stale clients disappear automatically.

### Key design choices

Bid integrity — publish after commit:

1. POST /items/{item_id}/bid locks the item row (SELECT ... FOR UPDATE), validates amount >= current_price + increment (and reserve/end rules), inserts Bid, updates Items.current_price/current_bidder, commits.
2. Only after a successful commit does the handler publish {"type":"data", ...} to Redis.
3. Rejected bids raise before commit -> nothing is published. Clients never see a price the DB doesn't have.

Why Redis:

- With --workers 2, each worker holds its own dict[item_id, set[WebSocket]]. A bid handled by worker 2 can't reach sockets on worker 1 via memory — Redis pub/sub is the bus.
- Channel "bids" carries both data (top-5 snapshot + bidders count) and watchers events; every event carries item_id, and each worker fans out to its local sockets for that item.
- In-memory fanout was implemented first and works single-worker; Redis was added to be multi-worker correct and to learn pub/sub + sorted sets.

WebSocket protocol:

- One connection per client, token passed as Cookie: access_token=<jwt> on the handshake.
- Client -> server: {"type":"subscribe","item_id":...}, {"type":"unsubscribe",...}, {"type":"ping"}.
- Server -> client:
    - {"type":"subscribed","item_id":...} (personal) — triggers REST resync
    - {"type":"data","item_id":...,"item":[top 5 bids...],"bidders":N} (broadcast)
    - {"type":"watchers","item_id":...,"watchers":W} (broadcast)
- ping every 15s from client refreshes presence (ZADD) and keeps Cloudflare tunnel connections from idling out.
- Close codes: 4401 invalid/expired token, 4404 item not found.

Auth:

- Access token 15 min, refresh token 7 days, both HttpOnly; Secure; SameSite=lax cookies.
- Stateless JWT; refresh-once on 401 client-side (no refresh loop).
- Google OAuth: Flutter obtains an idToken, backend verifies it with google-auth (verify_oauth2_token, audience = Web client ID), then issues the same JWTs.
- Account separation: local and Google accounts aren't auto-linked by email; conflicts return 409.

Password reset (OTP):

- Table password_reset_otp: user_id, otp_hash (argon2), expires_at (10 min), attempts, success.
- POST /auth/request-otp -> DB-based rate limit (count rows in last hour >= 5 -> 429), generate 6-digit OTP with secrets, hash, store, send via existing mail service.
- POST /auth/reset-password -> latest success = false, unexpired row; wrong code increments attempts (capped), success sets success = true and updates password_hash.
- Generic response on forgot prevents account enumeration.

Items, watchlist, stats:

- List endpoints join Users (seller name) and ItemImages via array_agg(...) FILTER (...), grouped by Items.id — no N+1.
- Search: Items.title.icontains(q, autoescape=True) combined with category filter (ILIKE '%q%'). For scale, add pg_trgm GIN index.
- Watchlist toggles by item_id (no watchlist ID needed client-side).
- Stats endpoint returns {active_bids, watchlists, active_listings, wins}.
- wins: current_bidder == user AND end_time <= now AND reserve_bid <= current_price.

## Database schema

Tables: users, items, bids, item_images, watchlists, refresh_tokens, otps.

![Database Design](docs/db/db_diagram.png)

Key constraints/indexes:

- users.email unique
- items.seller_id, items.current_bidder FK -> users.id ON DELETE SET NULL
- bids.item_id -> items.id ON DELETE CASCADE
- item_images unique (item_id, position), position 0..4
- indexes: items(seller_id, end_time), items(category, end_time), bids(item_id, amount), bids(user_id, created_at)

## API overview

Full collection in APIdog (link/export file in repo). Summary:

### API spec

- Full OpenAPI 3.1 spec: [`docs/api/openapi.json`](docs/api/openapi.json)
- Import it into Swagger Editor / Insomnia / Postman / APIdog to explore.
- Or run the backend and open `/docs` (Swagger UI) or `/redoc`.

| Method | Path                             | Auth           | Description                                        |
| ------ | -------------------------------- | -------------- | -------------------------------------------------- |
| POST   | `/api/v1/users/register`         | –              | Register local user                                |
| POST   | `/api/v1/users/login`            | –              | Login, sets cookies                                |
| DELETE | `/api/v1/users/logout`           | ✓              | Logout, clears cookies                             |
| POST   | `/api/v1/users/refresh`          | refresh cookie | Refresh access token                               |
| GET    | `/api/v1/users/whoami`           | ✓              | Current user profile                               |
| DELETE | `/api/v1/users/deleteMe`         | ✓              | Delete current account                             |
| POST   | `/api/v1/users/auth/google`      | –              | Verify Google ID token, login/register             |
| POST   | `/api/v1/users/requestOtp`       | –              | Send password-reset OTP (`{email}`)                |
| PATCH  | `/api/v1/users/resetPassword`    | –              | Verify OTP + set new password                      |
| PATCH  | `/api/v1/users/pfp`              | ✓              | Upload profile image (multipart, field `file`)     |
| GET    | `/api/v1/users/pfp/{user_id}`    | ✓              | Fetch profile image                                |
| GET    | `/api/v1/users/stats`            | ✓              | Counts for profile                                 |
| GET    | `/api/v1/items/`                 | ✓              | Biddable list (`category`, `q`, `limit`, `offset`) |
| POST   | `/api/v1/items/`                 | ✓              | Create item (multipart `userfiles` + fields)       |
| DELETE | `/api/v1/items/?item_id=`        | ✓              | Remove item                                        |
| GET    | `/api/v1/items/details?item_id=` | ✓              | Single item details                                |
| GET    | `/api/v1/items/image/{filename}` | –              | Serve item image                                   |
| GET    | `/api/v1/items/my`               | ✓              | User's listings (all)                              |
| GET    | `/api/v1/items/myActive`         | ✓              | User's active listings                             |
| GET    | `/api/v1/items/wins`             | ✓              | Auctions won                                       |
| GET    | `/api/v1/items/loss`             | ✓              | Auctions lost                                      |
| POST   | `/api/v1/{item_id}/bid?amount=`  | ✓              | Place bid (row-locked transaction)                 |
| GET    | `/api/v1/mybids`                 | ✓              | User's bid items                                   |
| GET    | `/api/v1/myActivebids`           | ✓              | Active bids with `my_top_bid`                      |
| GET    | `/api/v1/watchlists/`            | ✓              | List watchlist items                               |
| POST   | `/api/v1/watchlists/?item_id=`   | ✓              | Add to watchlist                                   |
| DELETE | `/api/v1/watchlists/?item_id=`   | ✓              | Remove from watchlist                              |
| WS     | `/ws`                            | cookie         | Realtime `data` / `watchers` events                |

## Running with Docker

```
cp .env.example .env   # fill values
docker compose up -d --build
docker compose ps
docker compose logs -f backend
```

- postgres and redis are internal services; ports 5432/6379 are published for local tooling.
- Backend runs 2 Uvicorn workers behind Docker port 8000; DB init happens once in entrypoint.sh before workers start (avoids concurrent CREATE TYPE races).
- .env is injected at runtime via compose interpolation — not baked into the image.
- Verify Redis subscriber: docker compose exec redis redis-cli PUBSUB NUMSUB bids -> 2.

## Environment variables

See .env.example: DB_URL (overridden in compose to host postgres), REDIS_URL, JWT_SECRET, JWT_ALGORITHM, MAIL_*, GOOGLE_CLIENT_ID.

## Environment variables — how to get each value

Copy `.env.example` to `.env` and fill in the values below.

| Variable           | What it is                                        | How to get / set it                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| ------------------ | ------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `JWT_SECRET`       | HMAC key used to sign access/refresh JWTs         | Generate any long random string: `openssl rand -hex 32` (or `python -c "import secrets; print(secrets.token_hex(32))"`). Changing it invalidates all existing tokens.                                                                                                                                                                                                                                                                                                                         |
| `JWT_ALGORITHM`    | JWT signing algorithm                             | Keep `HS256` (must match what `jwt.decode` expects in `validate_token`).                                                                                                                                                                                                                                                                                                                                                                                                                      |
| `DB_USERNAME`      | PostgreSQL user                                   | Your choice for local dev (e.g. `roshan`). Must match `POSTGRES_USER` in `docker-compose.yml` and the user in `DB_URL`.                                                                                                                                                                                                                                                                                                                                                                       |
| `DB_PASSWORD`      | PostgreSQL password                               | Your choice for local dev. Must match `POSTGRES_PASSWORD` in compose and `DB_URL`.                                                                                                                                                                                                                                                                                                                                                                                                            |
| `DB_DATABASE`      | PostgreSQL database name                          | Your choice (e.g. `hamrobid_db`). Must match `POSTGRES_DB`.                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| `DB_URL`           | Async SQLAlchemy connection string                | `postgresql+asyncpg://<DB_USERNAME>:<DB_PASSWORD>@<host>:<port>/<DB_DATABASE>`. For host runs use `localhost:5432`; **inside Docker Compose** the host is overridden to the `postgres` service name automatically — keep the host as `localhost` in `.env`.                                                                                                                                                                                                                                   |
| `MAIL_USERNAME`    | Gmail address used to send OTP emails             | Your Gmail address (or a dedicated throwaway Gmail account).                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| `MAIL_EMAIL`       | Address shown as sender                           | Usually the same as `MAIL_USERNAME`.                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| `MAIL_PASSWORD`    | Gmail **App Password** (not your normal password) | 1) Enable 2-Step Verification on the Google account. 2) Go to Google Account → Security → App passwords. 3) Create an app password (name it e.g. "HamroBid") and copy the 16-character value (spaces may be shown; keep/remove them consistently with your mail code). Regular account passwords will fail SMTP auth.                                                                                                                                                                         |
| `KEY`              | Android **debug SHA-1** fingerprint               | Used only to register the Android OAuth client. Get it with: `keytool -list -v -keystore ~/.android/debug.keystore -alias androiddebugkey -storepass android -keypass android` (on Windows use the JDK's `keytool.exe`, e.g. Android Studio's `jbr/bin/keytool.exe`). Copy the `SHA1:` line. Paste it into Google Cloud Console → Credentials → Android OAuth client. Not needed by the backend at runtime.                                                                                   |
| `GOOGLE_CLIENT_ID` | **Web** OAuth 2.0 client ID                       | Google Cloud Console → APIs & Services → Credentials → Create credentials → OAuth client ID → Application type **Web application**. Copy the client ID (`...apps.googleusercontent.com`). This same ID is used by Flutter (`GoogleSignIn.initialize(serverClientId: ...)`) and by the backend `verify_oauth2_token(..., GOOGLE_CLIENT_ID)` — it must match in both places. You also need an **Android** OAuth client with your package name + SHA-1 for sign-in to work on a physical device. |

Notes:

- `.env` is git-ignored and excluded from the Docker image; values are injected at runtime by Docker Compose via `${VAR}` interpolation.
- Do not commit real secrets. Use `.env.example` (keys only, no values) as the committed template.
- For Google Sign-In on Android, add your test Google account under **OAuth consent screen → Test users** if the consent screen is in Testing mode.

## API testing

Manual API testing done with [APIdog](https://apidog.com/); collection exported at [`docs/api/apidog.json`](docs/api/apidog.json); As Markdown [`docs/api/apidog.md`](docs/api/apidog.md).

Covered:

- Auth: register, login, logout, refresh, Google OAuth, OTP request/reset (attempt limit + expiry + rate limit)
- Items: create (multipart images), list with category + `q` filters, details, my/myActive/wins/loss, delete
- Bids: place bid (valid, below increment, ended auction), my bids, active bids
- Watchlist: list, add, remove
- Images: item image and profile picture endpoints
- Realtime WS: subscribe, watchers, live bid fanout across 2 workers (verified via two clients + `redis-cli`)

## Known trade-offs / future work

- Email ownership isn't verified on local registration (OTP mail infrastructure exists — would reuse it); accounts are not auto-linked across auth methods.
- JWTs are stateless; no revocation list — password reset doesn't invalidate existing access tokens until expiry (15 min).
- No automated pytest suite; manual API testing via APIdog collection.
- Presence count is pruned lazily (on read/heartbeat), stale entries may linger up to 30s.
- Single Redis channel "bids" — fine at this scale; per-item channels/streams if throughput grows.

## Demo

| Feature                             | Preview                            |
| ----------------------------------- | ---------------------------------- |
| Homepage + search / category filter | ![Homepage](docs/homepage.gif)     |
| Create auction                      | ![Add item](docs/add_item.gif)     |
| Live bidding (1)                    | ![Live bid](docs/live_bid.gif)     |
| Live bidding (2)                    | ![Live bid 2](docs/live_bid_2.gif) |
| Place bid                           | ![Create bid](docs/create_bid.gif) |
| Watchlist                           | ![Watchlist](docs/watchlist.gif)   |
| Register                            | ![Register](docs/register.gif)     |
| Login / logout                      | ![Logout](docs/logout.gif)         |
| Google OAuth                        | ![OAuth](docs/oauth.gif)           |
| Password reset (OTP)                | ![OTP](docs/otp.gif)               |
| Edit profile picture                | ![Edit PFP](docs/edit_pfp.gif)     |
