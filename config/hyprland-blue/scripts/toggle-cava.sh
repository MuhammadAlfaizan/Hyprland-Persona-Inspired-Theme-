#!/usr/bin/env bash
set -u

PATTERN='waybar -c .*cava\.jsonc'

if pgrep -f "$PATTERN" >/dev/null 2>&1; then
  pkill -f "$PATTERN"
  echo "Visualizer CAVA dimatikan."
else
  nohup waybar -c "$HOME/.config/waybar/cava.jsonc" \
    -s "$HOME/.config/waybar/cava.css" >/tmp/waybar-cava-persona5.log 2>&1 &
  echo "Visualizer CAVA dinyalakan."
fi
