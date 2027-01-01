<p align="center">
  <img src="docs/social-preview.png" alt="Falcon Tray: tray menu for the CrowdStrike Falcon sensor on Linux, with work hours" width="100%">
</p>

A small system tray menu for the CrowdStrike Falcon sensor on Linux. Start and stop
`falcon-sensor.service` from the panel, and optionally have it follow your work hours.

CrowdStrike doesn't ship a desktop UI for the Linux sensor. This is an unofficial,
community tool and is not affiliated with or supported by CrowdStrike.

> **Check your organization's policy first.** Many organizations require the sensor to
> run at all times, and a stopped sensor shows the host as offline in the Falcon console.
> Only use this where stopping the sensor is allowed.

## What it does

Clicking the icon opens a menu. The icon itself never starts or stops anything.

- **Status**: the tray icon shows the sensor's state, and the first menu line says
  the same:

  | Icon | Meaning |
  |---|---|
  | Green | Connected: the sensor is running |
  | Yellow | Connecting: starting or stopping |
  | Red with a "!" badge | Error: the service failed, or the last start/stop failed |
  | Gray with a slash | Disconnected: the sensor is stopped |
- **Start sensor / Stop sensor**: runs `systemctl start|stop falcon-sensor` in the
  background. Stopping can take up to a minute while the sensor shuts down.
- **Stay on until**: +1h to +4h or Midnight, past the end of today's work hours.
  Choosing it again adds more time. Cancel stay-on returns to the normal schedule.
- **Pause schedule until next start**: no automatic start or stop until the next
  work-hours start. **Resume schedule** ends the pause early.
- **Work hours**: turn the schedule on or off, pick start and stop times (presets or a
  custom time), choose days, open or reload the config file.

### How the schedule works

When **Follow work hours** is on, the tray starts the sensor when a work window begins
and stops it when the window ends. It acts only at those edges, and once at login, so
a manual Start or Stop holds until the next edge. Overnight windows (for example
22:00-06:00) work too.

The schedule runs only while you're logged in, because the tray lives in your desktop
session. While you're logged out, the sensor stays in whatever state it was in.

## Requirements

- The Falcon sensor installed as `falcon-sensor.service`.
- A desktop with StatusNotifierItem / AppIndicator tray support: KDE Plasma, XFCE,
  Cinnamon, MATE, Budgie, LXQt and others work out of the box. GNOME needs the
  [AppIndicator and KStatusNotifierItem Support](https://extensions.gnome.org/extension/615/appindicator-support/)
  extension.
- Python 3 with GObject bindings, GTK 3, Ayatana AppIndicator and `notify-send`.
- Optional: `kdialog` or `zenity` for the "Custom..." time dialog.

| Distro | Packages |
|---|---|
| Arch / CachyOS / Manjaro | `python-gobject gtk3 libayatana-appindicator libnotify` |
| Debian / Ubuntu | `python3-gi gir1.2-gtk-3.0 gir1.2-ayatanaappindicator3-0.1 libnotify-bin` |
| Fedora | `python3-gobject gtk3 libayatana-appindicator-gtk3 libnotify` |

## Install

```bash
git clone https://github.com/dasunsrule32/falcon-tray.git
cd falcon-tray
./install.sh
```

Run it as your normal user. The installer:

- copies `falcon-tray` to `~/.local/bin/` (override with `BINDIR=...`) and its icons to
  `~/.local/share/falcon-tray/icons/`;
- adds an autostart entry to `~/.config/autostart/` and an app menu entry;
- installs a polkit rule at `/etc/polkit-1/rules.d/50-falcon-tray.rules` (uses `sudo`);
- starts the tray in your current session.

### About the polkit rule

Without it, every start or stop would ask for your password. The rule lets **only
your user** run `start`, `stop` and `restart` on **only** `falcon-sensor.service`.
Enabling, disabling or masking the service, and every other unit, still need normal
authentication. Skip it with `./install.sh --no-polkit`.

## Configuration

Settings are in `~/.config/falcon-tray/config.json`:

```json
{
  "enabled": true,
  "days": [0, 1, 2, 3, 4],
  "start": "08:00",
  "stop": "17:00",
  "start_note": ""
}
```

- `days`: 0 = Monday ... 6 = Sunday.
- `start` / `stop`: 24-hour `HH:MM`.
- `start_note`: optional text added to the notification after a start, for example
  `"Network access returns in a few minutes."`

Changes made from the menu apply right away. After editing the file by hand, choose
**Work hours -> Reload config file**, or run `pkill -HUP -f falcon-tray`. An invalid
file is rejected with a notification and the current settings are kept.

Active overrides (stay-on, pause) are kept in `~/.config/falcon-tray/state.json`, so
they survive a logout.

## Resource use

The tray idles in the GTK main loop. It checks the sensor's state with
`systemctl is-active` every 20 seconds and doesn't watch any files. Typical usage is
about 25 MB of memory and negligible CPU.

## Uninstall

```bash
./uninstall.sh           # remove the tray, icons, autostart entry and polkit rule
./uninstall.sh --purge   # also remove ~/.config/falcon-tray
```

The Falcon sensor itself is left alone.

## Repository layout

```
bin/falcon-tray                 the tray app (single Python script)
data/falcon-tray.desktop.in     autostart / app menu entry template
data/50-falcon-tray.rules.in    polkit rule template
data/icons/                     tray icons (connected, connecting, error, stopped)
tools/gen_icons.py              generates the logo, banner and tray icons
docs/logo.svg                   project logo
docs/social-preview.svg, .png   README banner and GitHub social preview
tests/                          pytest suite (schedule logic and icon checks, GTK stubbed out)
pyproject.toml, uv.lock         dev tooling for uv (pytest, ruff)
install.sh, uninstall.sh        per-user install and removal
AGENTS.md                       notes for AI coding agents working on the repo
LICENSE                         MIT License
```

## Development

Tests and linting run through [uv](https://docs.astral.sh/uv/). The tests stub out GTK,
so they don't need PyGObject or a desktop session:

```bash
uv run pytest        # schedule and icon tests
uv run ruff check    # lint
```

Artwork is generated, so edit `tools/gen_icons.py` rather than the SVGs and run
`uv run tools/gen_icons.py`. It rewrites the logo, banner and tray icons, and renders
the banner PNG when `rsvg-convert` is installed. After changing the banner, upload
`docs/social-preview.png` again under the repo's Settings -> Social preview.

To try a change without reinstalling, quit the running tray from its menu and run
`./bin/falcon-tray`.

## Logo

The falcon-and-shield logo is original artwork for this project. It is not
CrowdStrike's logo and doesn't imply any affiliation.

## License

Released under the [MIT License](LICENSE).
