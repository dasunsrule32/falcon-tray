# AGENTS.md

Guidance for AI coding agents (and humans) working on Falcon Tray (repo and command: `falcon-tray`).

## What this is

A per-user system tray menu for the CrowdStrike Falcon sensor on Linux. It starts and
stops `falcon-sensor.service` through `systemctl` and can follow a work-hours schedule.
It is unofficial and not affiliated with CrowdStrike. Keep it vendor-neutral and
organization-neutral: no company names, tenant IDs, customer IDs, hostnames or
network-specific wording in code, docs or defaults.

## Layout

| Path | Purpose |
|---|---|
| `bin/falcon-tray` | The whole app: one Python 3 script, GTK 3 + Ayatana AppIndicator via PyGObject |
| `data/falcon-tray.desktop.in` | Autostart / app menu entry; `@BINDIR@` and `@ICON@` are filled in by `install.sh` |
| `data/50-falcon-tray.rules.in` | polkit rule; `@USER@` is filled in by `install.sh` |
| `data/icons/` | Tray icons `falcon-tray-{on,off,busy,error}.svg` (green = connected, gray + slash = stopped, yellow = connecting, red + badge = error). Generated, don't hand-edit |
| `tools/gen_icons.py` | Source of the logo, banner and icon shapes and colors; run `uv run tools/gen_icons.py` after editing |
| `docs/logo.svg` | Project logo (generated); the banner and app menu entry are built from it |
| `docs/social-preview.{svg,png}` | README header banner and GitHub social preview (generated). Re-upload the PNG in repo settings after it changes |
| `tests/` | pytest suite: schedule logic and generated-icon checks; `conftest.py` stubs `gi` so no GTK is needed |
| `pyproject.toml`, `uv.lock` | Dev tooling only (pytest, ruff) managed by uv; the app has no PyPI dependencies |
| `install.sh`, `uninstall.sh` | Per-user install and removal (bash) |

## Design rules

- **Click opens the menu.** The icon itself never starts or stops the sensor.
- **Never block the GTK main loop.** `systemctl stop` can take up to a minute while
  the sensor shuts down. Run it with `Gio.Subprocess` and handle the result in a
  callback, as `run()` / `done()` do.
- **Stay light on resources.** No file watchers and no tight polling. The only
  recurring work is `systemctl is-active` every `POLL_SECONDS` (20 s). Config is read
  at startup and reloaded on demand (menu item or `SIGHUP`).
- **The schedule acts only at window edges** (and once at login). A manual Start or
  Stop holds until the next edge. Keep that behavior unless a change is requested.
- **Least privilege.** The polkit rule allows only `start`, `stop` and `restart` on
  only `falcon-sensor.service` for only the installing user. Don't widen it, and
  never add `sudo` calls to the tray itself.
- **No new dependencies** beyond PyGObject, GTK 3, Ayatana AppIndicator and
  `notify-send`. `kdialog` / `zenity` stay optional.
- Config lives in `~/.config/falcon-tray/config.json`; overrides in `state.json`.
  New config keys need a default in `DEFAULT_CONFIG` and a line in the README.

## Artwork

The logo is original and must stay clearly distinct from CrowdStrike's trademarked
falcon logo: keep the shield + falcon-head profile style, and don't copy vendor
artwork or colors exactly. Tray icons share the logo's shapes but drop fine detail
(sheen, chest bars, beak edge, eye highlight) and enlarge the eye so they stay legible at small sizes.

Generated SVGs must not use `<clipPath>`, `clip-path`, `<mask>` or filters. KDE Plasma
renders tray icons with QtSvg, which ignores them, so an icon that looks right in a
browser draws wrong in the panel. `tools/gen_icons.py` clips shapes in Python instead,
and `tests/test_icons.py` enforces this.

## Checks before committing

```bash
uv run pytest
uv run ruff check
bash -n install.sh uninstall.sh
shellcheck install.sh uninstall.sh      # if available
```

Use `uv` for all Python tooling (not bare `pip`). Add or update tests in
`tests/test_schedule.py` for any schedule change. GUI behavior has no automated tests,
so say what you tested by hand.

## Conventions

- Conventional commit subjects (`feat:`, `fix:`, `docs:`, `refactor:`, `test:`).
- Keep the README in sync with menu items, config keys and install steps.
- Don't run `install.sh` on a machine where you aren't asked to; it replaces the
  user's running tray and installs a polkit rule with `sudo`.
