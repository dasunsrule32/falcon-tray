#!/usr/bin/env bash
# Install falcon-tray for the current user.
#   ./install.sh              install the tray, autostart entry and polkit rule
#   ./install.sh --no-polkit  skip the polkit rule (start/stop will ask for a password)
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bindir="${BINDIR:-$HOME/.local/bin}"
autostart_dir="${XDG_CONFIG_HOME:-$HOME/.config}/autostart"
data_home="${XDG_DATA_HOME:-$HOME/.local/share}"
apps_dir="$data_home/applications"
icon_dir="$data_home/falcon-tray/icons"
polkit_rule="/etc/polkit-1/rules.d/50-falcon-tray.rules"
want_polkit=1

for arg in "$@"; do
  case "$arg" in
    --no-polkit) want_polkit=0 ;;
    -h|--help) sed -n '2,4p' "$0"; exit 0 ;;
    *) echo "Unknown option: $arg" >&2; exit 2 ;;
  esac
done

if [[ $EUID -eq 0 ]]; then
  echo "Run this as your normal user, not root. It uses sudo only for the polkit rule." >&2
  exit 1
fi

missing=()
python3 - <<'EOF' 2>/dev/null || missing+=("python-gobject + gtk3 + libayatana-appindicator (GObject bindings)")
import gi
gi.require_version("Gtk", "3.0")
gi.require_version("AyatanaAppIndicator3", "0.1")
from gi.repository import Gtk, AyatanaAppIndicator3
EOF
command -v notify-send >/dev/null || missing+=("notify-send (libnotify)")
if (( ${#missing[@]} )); then
  echo "Missing dependencies:" >&2
  printf '  - %s\n' "${missing[@]}" >&2
  echo "See README.md for package names on your distro." >&2
  exit 1
fi

if ! systemctl cat falcon-sensor.service >/dev/null 2>&1; then
  echo "Warning: falcon-sensor.service was not found. Install the Falcon sensor first;" >&2
  echo "the tray will show it as stopped until then." >&2
fi

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

install -Dm755 "$here/bin/falcon-tray" "$bindir/falcon-tray"
install -Dm644 -t "$icon_dir" "$here"/data/icons/*.svg
sed -e "s|@BINDIR@|$bindir|g" -e "s|@ICON@|$icon_dir/falcon-tray-on.svg|g" "$here/data/falcon-tray.desktop.in" > "$tmp/falcon-tray.desktop"
install -Dm644 "$tmp/falcon-tray.desktop" "$autostart_dir/falcon-tray.desktop"
install -Dm644 "$tmp/falcon-tray.desktop" "$apps_dir/falcon-tray.desktop"
echo "Installed $bindir/falcon-tray and the autostart entry."

if (( want_polkit )); then
  sed "s|@USER@|$USER|g" "$here/data/50-falcon-tray.rules.in" > "$tmp/50-falcon-tray.rules"
  sudo install -Dm644 "$tmp/50-falcon-tray.rules" "$polkit_rule"
  echo "Installed $polkit_rule for user $USER."
fi

# (Re)start the tray in the current session.
pkill -f "^python3 .*/falcon-tray$" 2>/dev/null || true
if [[ -n "${WAYLAND_DISPLAY:-}${DISPLAY:-}" ]]; then
  nohup "$bindir/falcon-tray" >/dev/null 2>&1 &
  disown
  echo "falcon-tray is running. It also starts at every login."
else
  echo "No graphical session found; falcon-tray will start at your next login."
fi
