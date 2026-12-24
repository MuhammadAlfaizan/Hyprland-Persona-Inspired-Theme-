# Hyprland Persona Inspired Theme

A blue, cyan, and yellow desktop theme for Hyprland with a floating top bar, a bottom dock, an audio visualizer, an application launcher, a custom power menu, and an optional animated greetd login screen.

## Features

- Hyprland Lua configuration
- Waybar top bar, bottom dock, and CAVA visualizer
- Wofi application launcher with a character panel
- Custom GTK power menu with Shutdown, Cancel, and Logout
- Kitty, Mako, wallpaper, and portal configuration
- Optional blue greetd login screen with animated bubbles
- Existing configuration is backed up before installation

## Requirements

- A Debian-based Linux distribution with `apt` for the included installer
- Hyprland 0.55 or newer with Lua configuration support
- `start-hyprland` available in `PATH`
- systemd
- A Wayland-capable graphics driver
- Recommended display resolution: 1920×1080 or similar
- Internet connection for installing packages

QEMU is not required. This setup can be installed directly on a laptop or desktop computer.

Tested on Kali GNU/Linux Rolling with Hyprland Lua configuration at approximately 1920×962 in QEMU. On real hardware, battery, brightness, audio, and cursor behavior may work more normally than in a virtual machine.

## Compatibility

- Kali, Debian, Ubuntu, and Linux Mint can use the included `install.sh` because it uses `apt`.
- Arch, Fedora, and openSUSE can use the configuration files, but the installer must be adapted for their package managers and package names.
- The optional greetd login screen can work on other Linux distributions as long as `greetd`, `cage`, GTK3, and systemd are available.
- The application menu is 900×560 and the dock/visualizer layout was designed around a 1920×1080 display. Smaller displays may need size adjustments.

## Installed by the desktop installer

The installer installs these packages automatically:

- `waybar`
- `wofi`
- `kitty`
- `playerctl`
- `mako-notifier`
- `cava`
- `swaybg`
- `python3-pil`
- `papirus-icon-theme`
- `fonts-cascadia-code`
- `fonts-firacode`
- `xdg-desktop-portal`
- `xdg-desktop-portal-hyprland`
- `xdg-desktop-portal-gtk`

## Installed by the optional login installer

If the login screen is selected, the installer also installs:

- `greetd`
- `tuigreet`
- `cage`
- `python3-gi`
- `gir1.2-gtk-3.0`
- `xcursor-themes`

The login installer also:

- backs up the previous greetd configuration
- installs the greeter to `/etc/greetd/hyprland-blue-login/`
- masks `getty@tty1.service`
- sets `graphical.target` as the default target
- enables `greetd`

## Optional applications used by shortcuts

These are not installed automatically:

- Brave Browser (`brave-browser`)
- Thunar file manager
- `grim` and `slurp` for screenshots
- `brightnessctl` for brightness keys
- PipeWire/WirePlumber (`wpctl`) for volume keys
- A media player supported by `playerctl`

## Installation

```bash
git clone https://github.com/MuhammadAlfaizan/Hyprland-Persona-Inspired-Theme-
cd hyprland-blue-theme
chmod +x install.sh
./install.sh
```

The installer asks before changing the login screen. To choose in advance:

```bash
./install.sh --login
./install.sh --no-login
```

Existing configuration is copied to `~/hyprland-blue-backup-<date>/`. The previous greetd configuration is copied to `/etc/greetd/config.toml.bak-<date>`. Log out and back in after installation.

## Keyboard shortcuts

| Shortcut | Action |
| --- | --- |
| `Super + Enter` | Open Kitty |
| `Super + D` | Open the application launcher |
| `Super + E` | Open the file manager |
| `Super + B` | Open Brave |
| `Super + Shift + Escape` | Open the power menu |
| `Super + Shift + B` | Restart the bars, dock, and visualizer |
| `Super + V` | Show or hide the visualizer |
| `Super + 1` to `Super + 0` | Switch workspace |
| `Super + Shift + 1` to `Super + Shift + 0` | Move the active window to a workspace |
| `Super + Q` | Close the active window |
| `Super + Shift + Q` | Log out |
| `Print` | Full-screen screenshot |
| `Super + Shift + Print` | Area screenshot |

## Repository layout

```text
config/
  hypr/             Hyprland configuration
  waybar/           Top bar, dock, and visualizer
  wofi/             Application launcher
  kitty/            Terminal
  mako/             Notifications
  hyprland-blue/    Scripts, assets, wallpaper, and CAVA settings
applications/       Desktop entries installed for the current user
login/              Optional greetd greeter and background
screenshots/        Screenshots of the setup
install.sh          Installer
```

## Customization

- Change the center text in `config/hyprland-blue/scripts/media.py`.
- Replace `config/hyprland-blue/wallpaper/base.png` with your own wallpaper, then run `~/.config/hyprland-blue/scripts/set-wallpaper.sh`.
- Replace the launcher and power-menu character images in `config/hyprland-blue/assets/`.
- Adjust colors in the Waybar, Wofi, Kitty, and Mako configuration files.

## Login recovery

If the login screen does not work, press `Ctrl+Alt+F2`, log in, restore the backup printed by the installer, and restart greetd:

```bash
sudo cp /etc/greetd/config.toml.bak-<date> /etc/greetd/config.toml
sudo systemctl restart greetd
```

# Hyprland Persona Inspired Theme

## Screenshots
### Desktop
![Desktop](screenshots/Dekstop.png)

### Search Apps
![Search Apps](screenshots/Search_Apps.png)

### Login
![Login](screenshots/Login.png)

### Shutdown Menu
![Shutdown Menu](screenshots/Shutdown_Menu.png)

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

Character artwork and other third-party assets are not covered by the MIT License and remain the property of their respective owners.

## References
- https://www.google.com/imgres?q=persona%205%20kali%20linux%20theme%20desktop&imgurl=https%3A%2F%2Fpreview.redd.it%2Fgnome-persona-5-x-nord-theme-v0-2ihc5hunp7ya1.png%3Fauto%3Dwebp%26s%3D48518493f414fd9ae0cb6ea611a6bb4151ffe35c&imgrefurl=https%3A%2F%2Fwww.reddit.com%2Fr%2Funixporn%2Fcomments%2F139o5f9%2Fgnome_persona_5_x_nord_theme%2F&docid=y5azPiIqwGqb6M&tbnid=W_aTR5z8J5ty1M&vet=12ahUKEwjF6aOqqOyYAxV62jgGHQAMKVgQnPAOegQIKhAA..i&w=1416&h=3197&hcb=2&ved=2ahUKEwjF6aOqqOyYAxV62jgGHQAMKVgQnPAOegQIKhAA

## Credits
Character artwork belongs to its respective owners. This is a fan-made theme and is not affiliated with or endorsed by the original creators.
