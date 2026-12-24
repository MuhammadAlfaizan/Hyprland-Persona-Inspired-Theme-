#!/usr/bin/env bash
set -u

TARGET="${1:-$HOME}"

if pgrep -x Thunar >/dev/null 2>&1 || pgrep -x thunar >/dev/null 2>&1; then
  if ! hyprctl clients 2>/dev/null | grep -qi 'class: thunar'; then
    pkill -9 -x Thunar 2>/dev/null || true
    pkill -9 -x thunar 2>/dev/null || true
    sleep 0.5
  fi
fi

exec thunar "$TARGET"
