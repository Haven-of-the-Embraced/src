# Haven of the Embraced

Haven of the Embraced (Haven) is a text-based Multi-User Dungeon (MUD) based on the ROM 2.4 codebase.

---

## Quickstart with Docker (Recommended for Contributors)

Works on **Windows, macOS, and Linux** with zero manual setup:

```bash
git clone https://github.com/Haven-of-the-Embraced/src.git havenmud
cd havenmud
docker compose up --build
```

Connect with any MUD client or telnet to `localhost:4000`.

- To stop cleanly (saving state): `docker compose down`
- Optional configuration: `cp .env.template .env` to customize `HAVEN_PORT`, `RESEND_API_KEY` (for in-game email), or point `HAVEN_AREA_DIR` / `HAVEN_DATA_DIR` / `HAVEN_PLAYER_DIR` at an external bundle.

---

## Native Linux Build & Test

Requires `gcc`, `make`, and `libcrypt-dev`:

```bash
# Clean build (safe for live binaries; swaps rom atomically on link)
make -C src new -j2

# Boot, run 3 game loops, and exit cleanly (CI smoke test)
(cd src && ./rom 4055 testrun)
```

Optional warning audit (shows `-Wall` warnings without changing the default build):

```bash
make -C src new -j2 WARN=1
```

---

## Repository Layout

| Path | Purpose |
| :--- | :--- |
| `src/` | C server source, headers, and `Makefile` |
| `area/` | Core tracked areas (`limbo.are`, `codespecii.are`; external `.are` files are gitignored) |
| `data/` | Core data files (`area.lst`, `help.dat`, `command.dat`, `social.dat`, etc.) |
| `scripts/` | Python email helper (`send_email.py`), Discord bot (`discord_bot/`), systemd units |
| `.github/workflows/` | `ci.yml` (PR/push checks) and `deploy-production.yml` (Havenlive release deploy) |

---

## Production Releases (Havenlive — Port `2000`)

1. Merge changes to `master` (all PRs must pass `ci.yml`: native build + `testrun`, Docker smoke test, and Python syntax check).
2. Publish a **GitHub Release** (with a new tag).
3. `.github/workflows/deploy-production.yml` will:
   - Run `verify` (`make -C src new -j2` + `./rom 4055 testrun`) on the release tag.
   - SSH into `/home/havenlive`, back up `src/rom` → `src/rom.prev`, update `src/` and `scripts/` only (never touching live `area/`, `data/`, or `player/`), and run an atomic `make -C src new -j2`.
4. Log into Havenlive (port `2000`) and run `copyover` to switch to the new binary without dropping players.

### Rollback
- **Via GitHub Actions:** Go to **Actions → Deploy Production → Run workflow** and enter the previous release tag.
- **On the server:** Restore `cp -f /home/havenlive/src/rom.prev /home/havenlive/src/rom` and run `copyover` in-game.

---

## License

ROM, Diku, and Merc licenses apply to derived code. Original HavenMUD team contributions are published under [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/legalcode).
