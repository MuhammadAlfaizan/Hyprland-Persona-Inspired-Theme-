#!/usr/bin/env bash
set -u

BASE="$HOME/.config/hyprland-blue/wallpaper/base.png"
OUT="$HOME/.cache/hyprland-blue/wallpaper.png"
SCRIPT="$HOME/.config/hyprland-blue/scripts/make-wallpaper.py"

if command -v python3 >/dev/null 2>&1 && [ -f "$SCRIPT" ]; then
  python3 "$SCRIPT" --base "$BASE" --out "$OUT" || true
fi
[ -f "$OUT" ] || OUT="$BASE"
[ -f "$OUT" ] || exit 0

if command -v swww >/dev/null 2>&1; then
  swww query >/dev/null 2>&1 || (swww-daemon >/dev/null 2>&1 & sleep 1)
  swww img "$OUT" --transition-type wipe --transition-angle 30
elif command -v swaybg >/dev/null 2>&1; then
  pkill -x swaybg 2>/dev/null || true
  nohup swaybg -i "$OUT" -m fill >/tmp/swaybg-persona5.log 2>&1 &
elif command -v hyprpaper >/dev/null 2>&1; then
  hyprctl hyprpaper preload "$OUT" >/dev/null 2>&1 || true
  hyprctl hyprpaper wallpaper ",$OUT" >/dev/null 2>&1 || true
else
  echo "No swww/swaybg/hyprpaper found. Install one: sudo apt install swaybg"
  echo "Wallpaper-nya ada di: $OUT"
fi
