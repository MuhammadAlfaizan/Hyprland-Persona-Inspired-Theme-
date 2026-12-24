#!/usr/bin/env python3

import json
import subprocess
import sys


def playerctl(*args):
    try:
        out = subprocess.run(
            ["playerctl", *args], capture_output=True, text=True, timeout=2
        )
        return out.stdout.strip()
    except Exception:
        return ""


def truncate(text, limit):
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    status = playerctl("status")  # Playing / Paused / (empty)
    artist = playerctl("metadata", "artist")
    title = playerctl("metadata", "title")

    if mode == "--toggle":
        print(json.dumps({"text": "❚❚" if status == "Playing" else "▶"}))
        return

    if not title:
        text = "No music" if mode != "--center" else "Desktop"
        print(json.dumps({"text": text, "class": "idle", "tooltip": "No music"}))
        return

    full = f"{artist} - {title}" if artist else title
    if mode == "--center":
        text = truncate(title, 46)
    else:
        text = truncate(full, 26)
    print(json.dumps({"text": text, "class": status.lower(), "tooltip": full}))


if __name__ == "__main__":
    main()
