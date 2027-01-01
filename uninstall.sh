#!/usr/bin/env bash
# Remove falcon-tray. The Falcon sensor itself is not touched.
#   ./uninstall.sh          remove the tray, icons, autostart entry and polkit rule
#   ./uninstall.sh --purge  also remove ~/.config/falcon-tray (settings and overrides)
set -euo pipefail

bindir="${BINDIR:-$HOME/.local/bin}"
config_home="${XDG_CONFIG_HOME:-$HOME/.config}"
purge=0
[[ "${1:-}" == "--purge" ]] && purge=1

pkill -f "^python3 .*/falcon-tray$" 2>/dev/null || true
rm -f "$bindir/falcon-tray" \
      "$config_home/autostart/falcon-tray.desktop" \
      "${XDG_DATA_HOME:-$HOME/.local/share}/applications/falcon-tray.desktop"
rm -rf "${XDG_DATA_HOME:-$HOME/.local/share}/falcon-tray"
if [[ -e /etc/polkit-1/rules.d/50-falcon-tray.rules ]]; then
  sudo rm -f /etc/polkit-1/rules.d/50-falcon-tray.rules
fi
(( purge )) && rm -rf "$config_home/falcon-tray"
echo "falcon-tray removed."
