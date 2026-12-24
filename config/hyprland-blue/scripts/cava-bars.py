#!/usr/bin/env python3

import json
import os
import shutil
import signal
import subprocess
import sys
import time

BLOCKS = "▁▂▃▄▅▆▇█"  # indeks 0..7 sesuai ascii_max_range
HOME = os.path.expanduser("~")
TEMPLATE = f"{HOME}/.config/hyprland-blue/cava.conf"
GENERATED = f"{HOME}/.cache/hyprland-blue/cava.conf"

FALLBACK_CONFIG = """[general]
bars = __BARS__
framerate = 45
autosens = 1
sensitivity = 100
lower_cutoff_freq = 50
upper_cutoff_freq = 10000
[input]
method = pulse
source = auto
[output]
method = raw
raw_target = /dev/stdout
data_format = ascii
ascii_max_range = 7
bar_delimiter = 59
frame_delimiter = 10
channels = mono
[smoothing]
monstercat = 1
waves = 0
noise_reduction = 0.77
"""


def monitor_width():
    try:
        out = subprocess.run(
            ["hyprctl", "monitors", "-j"], capture_output=True, text=True, timeout=2
        )
        monitors = json.loads(out.stdout)
        focused = next((m for m in monitors if m.get("focused")), monitors[0])
        return focused["width"] / focused.get("scale", 1)
    except Exception:
        return 1920


def bar_count():
    env = os.environ.get("THEME_CAVA_BARS")
    if env and env.isdigit():
        return max(24, min(220, int(env)))
    return max(48, min(180, int(monitor_width() // 19)))


def color_for(value):
    return "#eaf6ff"


def render(values):
    if max(values, default=0) < 3:
        return ""
    parts, current, buf = [], None, []
    for value in values:
        value = max(0, min(7, value))
        color = color_for(value)
        if color != current and buf:
            parts.append(f'<span foreground="{current}">{"".join(buf)}</span>')
            buf = []
        current = color
        buf.append(BLOCKS[value] if value >= 3 else "\u00a0")
    if buf:
        parts.append(f'<span foreground="{current}">{"".join(buf)}</span>')
    return "".join(parts)


def main():
    if not shutil.which("cava"):
        print(json.dumps({"text": ""}), flush=True)
        while True:
            time.sleep(3600)

    try:
        with open(TEMPLATE) as f:
            config = f.read()
    except OSError:
        config = FALLBACK_CONFIG
    os.makedirs(os.path.dirname(GENERATED), exist_ok=True)
    with open(GENERATED, "w") as f:
        f.write(config.replace("__BARS__", str(bar_count())))

    proc = subprocess.Popen(
        ["cava", "-p", GENERATED],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
    )

    def stop(*_):
        proc.terminate()
        sys.exit(0)

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)

    for line in proc.stdout:
        values = []
        for chunk in line.strip().strip(";").split(";"):
            chunk = chunk.strip()
            if chunk.lstrip("-").isdigit():
                values.append(int(chunk))
        if values:
            print(json.dumps({"text": render(values)}), flush=True)


if __name__ == "__main__":
    main()
