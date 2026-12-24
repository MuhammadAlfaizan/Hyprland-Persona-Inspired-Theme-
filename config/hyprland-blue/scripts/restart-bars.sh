#!/usr/bin/env bash
set -u

pkill -x waybar 2>/dev/null || true
sleep 0.5

nohup waybar -c "$HOME/.config/waybar/cava.jsonc" \
  -s "$HOME/.config/waybar/cava.css" >/tmp/waybar-cava-persona5.log 2>&1 &
nohup waybar >/tmp/waybar-persona5.log 2>&1 &
nohup waybar -c "$HOME/.config/waybar/dock.jsonc" \
  -s "$HOME/.config/waybar/dock.css" >/tmp/waybar-dock-persona5.log 2>&1 &
