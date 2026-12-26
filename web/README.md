# HavenMUD Website (`web/`)

The official Next.js 15 / React 19 website and browser-based MUD client (`@xterm/xterm`) for **Haven of the Embraced**.

## Architecture

| Component | Path | Purpose |
| :--- | :--- | :--- |
| Custom HTTP + WS server | `server.js` | Serves Next.js and bridges `/api/ws` WebSocket connections to the MUD TCP port (strips Telnet IAC, forwards GMCP `201`, optionally sends HAProxy PROXY v1 header) |
| Live player list API | `app/api/who/route.js` | Read-only endpoint reading `WEB_WHO_PATH` (`web_who.json`) |
| Browser web client | `app/play/` | `@xterm/xterm` client with GMCP status HUD |
| Wiki & helpfiles | `app/wiki/` | Searchable wiki reading `app/wiki/wikiData.json` |
| Wiki build scripts | `scripts/` | `parse_help.py`, `compile_wiki.py`, and `update_website.sh` |

## Local Development

```bash
cd web
cp .env.example .env   # optional; defaults work for local dev
npm install
npm run dev
```

To test against a local `havenmud` instance (e.g. `docker compose up` on port `4000`):

```bash
MUD_HOST=127.0.0.1 MUD_PORT=4000 WEB_WHO_PATH=../data/web_who.json npm run dev
```

## Environment Variables

Copy `web/.env.example` to `web/.env` (gitignored) and configure as needed:

| Variable | Default | Description |
| :--- | :--- | :--- |
| `NODE_ENV` | `production` | Node environment (`production` for PM2) |
| `HOSTNAME` | `localhost` | Bind address (use `127.0.0.1` behind Nginx) |
| `PORT` | `3000` | HTTP port |
| `MUD_HOST` | `127.0.0.1` | MUD TCP host for `/api/ws` bridge |
| `MUD_PORT` | `2000` | MUD TCP port (`4000` in Docker dev) |
| `MUD_PROXY_PROTOCOL` | `false` | Set `true` **only after** the MUD server supports HAProxy PROXY v1 headers |
| `WEB_WHO_PATH` | `../data/web_who.json` | Read-only path to `web_who.json` |
| `HELP_DAT_PATH` | `../../data/help.dat` | Source `help.dat` for `scripts/parse_help.py` |
| `PARSED_HELPS_DIR` | `./parsed_helps` | Intermediate parsed markdown directory (gitignored) |
| `PM2_APP_NAME` | `havenmud-web` | PM2 process name for `scripts/update_website.sh` |
| `LOGFILE` | `./update_website.log` | Log file for `scripts/update_website.sh` (set empty to log to stdout) |

## Generating Wiki Data

The tracked `app/wiki/wikiData.json` is a minimal placeholder so public clones and CI builds work cleanly without exposing server-specific helpfiles.

To generate live wiki data from `help.dat`:

```bash
# Parse and compile only:
python3 web/scripts/parse_help.py
python3 web/scripts/compile_wiki.py

# Or run the full pipeline (parse -> compile -> npm run build -> pm2 restart):
./web/scripts/update_website.sh
```

Set `SKIP_PM2=1` and `NO_LOGFILE=1` to dry-run `update_website.sh` without restarting PM2.

## Production Deployment (Nginx + PM2)

### 1. First-Time Setup

Run the website directly out of the unified `havenmud` repository checkout (where `web/` sits alongside `src/` and `data/`), so there is no second clone to maintain. Because of that layout, the default relative paths (`WEB_WHO_PATH=../data/web_who.json` and `HELP_DAT_PATH=../../data/help.dat`) work out of the box.

```bash
cd /path/to/havenmud/web
cp .env.example .env
# Review .env (e.g., MUD_PORT, MUD_PROXY_PROTOCOL=false until MUD copyover)
npm ci
./scripts/update_website.sh
```

### 2. PM2 Process Manager

Start the app using the included `ecosystem.config.cjs` (reads `web/.env` automatically):

```bash
cd /path/to/havenmud/web
pm2 start ecosystem.config.cjs
pm2 save
```

After updating `web/.env`:

```bash
pm2 restart havenmud-web --update-env
pm2 status
pm2 logs havenmud-web --lines 20
```

### 3. Nginx Reverse Proxy

Ensure `/api/ws` forwards WebSocket upgrade headers and client IP headers so `server.js` can pass the real client IP via PROXY protocol:

```nginx
location / {
    proxy_pass http://127.0.0.1:3000;
    proxy_http_version 1.1;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
}

location /api/ws {
    proxy_pass http://127.0.0.1:3000;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_read_timeout 3600s;
}
```

Always validate before reloading:

```bash
sudo nginx -t && sudo systemctl reload nginx
```

### 4. Cron Job (Optional)

To automatically refresh the wiki from live `help.dat`:

```cron
0 4 * * * /path/to/havenmud/web/scripts/update_website.sh
```

### 5. PROXY Protocol Rollout Order

`MUD_PROXY_PROTOCOL` defaults to `false` so web and MUD deploys remain decoupled:
1. Deploy the MUD release and run in-game `copyover`.
2. Set `MUD_PROXY_PROTOCOL=true` in `web/.env`.
3. Run `pm2 restart havenmud-web --update-env`.
4. To roll back, set `MUD_PROXY_PROTOCOL=false` and restart PM2.
