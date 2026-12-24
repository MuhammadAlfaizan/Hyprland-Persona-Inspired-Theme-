#!/usr/bin/env bash
# Install the Hyprland Blue desktop theme.
# Usage: ./install.sh [--login|--no-login]
# Existing configuration is backed up before anything is replaced.
set -euo pipefail
MODE="ask"
case "${1:-}" in
  --login) MODE="login" ;;
  --no-login) MODE="no-login" ;;
  "") ;;
  *) echo "Usage: $0 [--login|--no-login]"; exit 2 ;;
esac
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
STAMP="$(date +%Y%m%d-%H%M%S)"; BACKUP="$HOME/hyprland-blue-backup-$STAMP"; mkdir -p "$BACKUP"
echo "Backing up existing configuration to: $BACKUP"
for dir in hypr waybar wofi rofi kitty mako dunst hyprland-blue xdg-desktop-portal gtk-3.0 gtk-4.0; do
  if [ -e "$HOME/.config/$dir" ]; then cp -a "$HOME/.config/$dir" "$BACKUP/"; echo "  backed up: $dir"; fi
done
echo "Installing desktop dependencies..."
sudo apt install -y waybar wofi kitty playerctl mako-notifier cava swaybg python3-pil papirus-icon-theme fonts-cascadia-code fonts-firacode xdg-desktop-portal xdg-desktop-portal-hyprland xdg-desktop-portal-gtk
echo "Installing desktop configuration..."
for dir in hypr waybar wofi kitty mako hyprland-blue; do rm -rf "$HOME/.config/$dir"; cp -a "$ROOT/config/$dir" "$HOME/.config/$dir"; done
rm -rf "$HOME/.cache/hyprland-blue"
mkdir -p "$HOME/.config/xdg-desktop-portal" "$HOME/.local/share/applications"
cp "$ROOT/applications/close-apps-menu.desktop" "$HOME/.local/share/applications/"
chmod +x "$HOME/.config/hyprland-blue/scripts/"*.sh "$HOME/.config/hyprland-blue/scripts/"*.py
sed -i "s|__HOME__|$HOME|g" "$HOME/.config/wofi/style.css" "$HOME/.config/wofi/power-style.css"
cat > "$HOME/.config/xdg-desktop-portal/hyprland-portals.conf" <<'EOF'
[preferred]
default=hyprland;gtk
org.freedesktop.impl.portal.FileChooser=gtk
EOF
python3 - <<'PY'
import configparser, os
for version in ("gtk-3.0", "gtk-4.0"):
    path = os.path.expanduser(f"~/.config/{version}/settings.ini")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    config = configparser.ConfigParser(); config.optionxform = str; config.read(path)
    if not config.has_section("Settings"): config.add_section("Settings")
    config.set("Settings", "gtk-icon-theme-name", "Papirus-Dark")
    config.set("Settings", "gtk-font-name", "Noto Sans 11")
    config.set("Settings", "gtk-application-prefer-dark-theme", "1")
    with open(path, "w") as file: config.write(file)
PY
pkill -x dunst 2>/dev/null || true; pkill -x waybar 2>/dev/null || true
pkill -x cava 2>/dev/null || true; pkill -x mako 2>/dev/null || true; sleep 0.5
hyprctl reload >/dev/null 2>&1 || true; setsid -f mako >/dev/null 2>&1 || true
"$HOME/.config/hyprland-blue/scripts/set-wallpaper.sh" || true
"$HOME/.config/hyprland-blue/scripts/restart-bars.sh" || true
echo "Desktop installed. Backup: $BACKUP"
if [ "$MODE" = "ask" ]; then
  printf "Install the blue greetd login screen too? [y/N] "; read -r answer || answer=""
  case "$answer" in y|Y|yes|YES) MODE="login" ;; *) MODE="no-login" ;; esac
fi
if [ "$MODE" = "login" ]; then
  echo "Installing the greetd login screen..."
  sudo apt install -y greetd tuigreet cage python3-gi gir1.2-gtk-3.0 xcursor-themes
  id _greetd >/dev/null; command -v start-hyprland >/dev/null; command -v cage >/dev/null
  python3 -m py_compile "$ROOT/login/greeter.py"
  python3 -c "import gi; gi.require_version('Gtk','3.0'); from gi.repository import Gtk; print('GTK3 OK')"
  GREETD_BACKUP="/etc/greetd/config.toml.bak-$STAMP"; sudo mkdir -p /etc/greetd/hyprland-blue-login
  if [ -f /etc/greetd/config.toml ]; then sudo cp /etc/greetd/config.toml "$GREETD_BACKUP"; echo "Previous greetd configuration backed up to: $GREETD_BACKUP"; fi
  sudo cp "$ROOT/login/greeter.py" "$ROOT/login/background.png" /etc/greetd/hyprland-blue-login/
  sudo chmod 755 /etc/greetd/hyprland-blue-login/greeter.py; sudo chmod 644 /etc/greetd/hyprland-blue-login/background.png
  sudo tee /etc/greetd/config.toml >/dev/null <<'EOF'
[terminal]
vt = 1

[default_session]
command = "cage -s -- python3 /etc/greetd/hyprland-blue-login/greeter.py"
user = "_greetd"
EOF
  sudo systemctl mask getty@tty1.service; sudo systemctl set-default graphical.target; sudo systemctl enable greetd
  echo "Login screen installed. Shut down and start the machine again to use it."
  echo "Recovery: press Ctrl+Alt+F2, log in, then run:"
  echo "  sudo cp $GREETD_BACKUP /etc/greetd/config.toml"
  echo "  sudo systemctl restart greetd"
else
  echo "Login screen was not changed."
fi
echo "Done. Log out and back in for a clean session."
