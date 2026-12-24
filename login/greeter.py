#!/usr/bin/env python3

import json
import os
import random
import socket
import struct
import subprocess
import sys
import threading
from datetime import datetime
from glob import glob

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GLib, Gtk  # noqa: E402

BASE = os.path.dirname(os.path.abspath(__file__))
BACKGROUND = os.path.join(BASE, "background.png")
SESSION_CMD = ["start-hyprland"]


class Greetd:
    def __init__(self):
        path = os.environ.get("GREETD_SOCK")
        if not path:
            raise RuntimeError("GREETD_SOCK is not set")
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.connect(path)

    def _send(self, payload):
        data = json.dumps(payload).encode("utf-8")
        self.sock.sendall(struct.pack("=I", len(data)) + data)

    def _recv_exact(self, count):
        chunks = []
        while count:
            chunk = self.sock.recv(count)
            if not chunk:
                raise ConnectionError("greetd connection closed")
            chunks.append(chunk)
            count -= len(chunk)
        return b"".join(chunks)

    def _recv(self):
        (length,) = struct.unpack("=I", self._recv_exact(4))
        return json.loads(self._recv_exact(length).decode("utf-8"))

    def request(self, payload):
        self._send(payload)
        return self._recv()

    def login(self, username, password):
        """Return (ok, message). Runs the full PAM conversation."""
        resp = self.request({"type": "create_session", "username": username})
        while True:
            kind = resp.get("type")
            if kind == "success":
                break
            if kind == "auth_message":
                msg_type = resp.get("auth_message_type")
                if msg_type in ("secret", "visible"):
                    resp = self.request(
                        {"type": "post_auth_message_response", "response": password}
                    )
                else:  # info / error: acknowledge without a response
                    resp = self.request({"type": "post_auth_message_response"})
                continue
            if kind == "error":
                description = resp.get("description") or "login failed"
                try:
                    self.request({"type": "cancel_session"})
                except Exception:
                    pass
                return False, description
            return False, f"unknown response: {kind}"
        resp = self.request(
            {"type": "start_session", "cmd": SESSION_CMD, "env": []}
        )
        if resp.get("type") == "success":
            return True, ""
        return False, resp.get("description") or "failed to start session"


def battery_text():
    for path in sorted(glob("/sys/class/power_supply/BAT*/capacity")):
        try:
            with open(path) as fh:
                return f"{int(fh.read().strip())}%"
        except (OSError, ValueError):
            continue
    return "AC"


CSS = """
window {
    background-image: url("BACKGROUND_URL");
    background-size: cover;
    background-position: center;
    font-family: "Cascadia Code", "Fira Code", monospace;
}
label { color: #eaf6ff; }
.title {
    font-size: 44px;
    font-weight: bold;
    font-style: italic;
    color: #ffffff;
    text-shadow: 3px 3px 0 #062a6e;
}
.subtitle {
    font-size: 15px;
    font-style: italic;
    color: #7fe7ff;
    letter-spacing: 4px;
}
.card {
    background-color: rgba(3, 32, 92, 0.72);
    border: 2px solid rgba(127, 231, 255, 0.85);
    border-radius: 18px;
    padding: 34px 40px 30px 40px;
    box-shadow: 0 18px 50px rgba(0, 8, 40, 0.65);
}
.field-label {
    font-size: 14px;
    font-weight: bold;
    font-style: italic;
    color: #7fe7ff;
    letter-spacing: 3px;
}
entry {
    background-color: rgba(234, 246, 255, 0.94);
    color: #04245e;
    border: 2px solid #19b8e6;
    border-radius: 10px;
    padding: 11px 14px;
    font-size: 17px;
    font-weight: bold;
    caret-color: #04245e;
}
entry:focus { border-color: #ffd60a; }
button.login {
    background-image: none;
    background-color: #ffd60a;
    color: #04245e;
    border: none;
    border-radius: 10px;
    padding: 12px;
    font-size: 17px;
    font-weight: bold;
    font-style: italic;
    letter-spacing: 3px;
}
button.login:hover { background-image: none; background-color: #ffe45c; }
button.login label { color: #04245e; }
button.login:disabled { background-color: rgba(255, 214, 10, 0.45); }
.status { font-size: 14px; font-style: italic; color: #ffd60a; }
.bottombar {
    background-color: rgba(2, 24, 72, 0.78);
    border-top: 2px solid rgba(127, 231, 255, 0.55);
    padding: 12px 26px;
}
.battery { font-size: 19px; font-weight: bold; font-style: italic; color: #7fe7ff; }
.clock { font-size: 34px; font-weight: bold; font-style: italic; color: #ffd60a; }
.date { font-size: 19px; font-weight: bold; font-style: italic; color: #ffffff; }
.period { font-size: 15px; font-weight: bold; font-style: italic; color: #19e6c8; }
button.shutdown {
    background-image: none;
    background-color: #ffd60a;
    color: #04245e;
    border: 2px solid rgba(127, 231, 255, 0.85);
    border-radius: 10px;
    padding: 9px 18px;
    font-size: 15px;
    font-weight: bold;
    font-style: italic;
    letter-spacing: 2px;
}
button.shutdown:hover { background-image: none; background-color: #ffe45c; border-color: #ffffff; }
button.shutdown label { color: #04245e; }
"""


class LoginWindow(Gtk.Window):
    def __init__(self):
        super().__init__(title="Desktop Login")
        self.set_decorated(False)
        self.fullscreen()

        css = CSS.replace("BACKGROUND_URL", "file://" + BACKGROUND)
        provider = Gtk.CssProvider()
        provider.load_from_data(css.encode("utf-8"))
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(),
            provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.add(root)
        self.set_app_paintable(True)
        self.connect("draw", self.draw_bubbles_layer)
        self.bubbles = [
            [random.uniform(0, 1920), random.uniform(0, 1080),
             random.uniform(-0.3, 0.3), random.uniform(-1.4, -0.5),
             random.uniform(3, 16), random.uniform(0, 6.28)]
            for _ in range(70)
        ]
        GLib.timeout_add(33, self.tick_bubbles)

        center = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        center.set_valign(Gtk.Align.CENTER)
        center.set_halign(Gtk.Align.CENTER)
        root.pack_start(center, True, True, 0)

        title = Gtk.Label(label="WELCOME")
        title.get_style_context().add_class("title")
        center.pack_start(title, False, False, 0)

        subtitle = Gtk.Label(label="W E L C O M E")
        subtitle.get_style_context().add_class("subtitle")
        center.pack_start(subtitle, False, False, 18)

        card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        card.get_style_context().add_class("card")
        card.set_size_request(430, -1)
        center.pack_start(card, False, False, 0)

        user_label = Gtk.Label(label="USER", xalign=0)
        user_label.get_style_context().add_class("field-label")
        card.pack_start(user_label, False, False, 0)

        self.user_entry = Gtk.Entry()
        self.user_entry.set_text("")
        self.user_entry.connect("activate", lambda *_: self.pass_entry.grab_focus())
        card.pack_start(self.user_entry, False, False, 4)

        pass_label = Gtk.Label(label="PASSWORD", xalign=0)
        pass_label.get_style_context().add_class("field-label")
        card.pack_start(pass_label, False, False, 0)

        self.pass_entry = Gtk.Entry()
        self.pass_entry.set_visibility(False)
        self.pass_entry.set_invisible_char("●")
        self.pass_entry.connect("activate", self.on_login)
        card.pack_start(self.pass_entry, False, False, 6)

        self.login_button = Gtk.Button(label="LOGIN")
        self.login_button.get_style_context().add_class("login")
        self.login_button.connect("clicked", self.on_login)
        card.pack_start(self.login_button, False, False, 2)

        self.status = Gtk.Label(label="")
        self.status.get_style_context().add_class("status")
        self.status.set_line_wrap(True)
        card.pack_start(self.status, False, False, 2)

        bottom = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        bottom.get_style_context().add_class("bottombar")
        root.pack_end(bottom, False, False, 0)

        self.battery = Gtk.Label(label="")
        self.battery.get_style_context().add_class("battery")
        self.battery.set_valign(Gtk.Align.CENTER)
        bottom.pack_start(self.battery, False, False, 0)

        clock_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=16)
        clock_box.set_halign(Gtk.Align.CENTER)
        clock_box.set_valign(Gtk.Align.CENTER)
        bottom.pack_start(clock_box, True, True, 0)

        self.date_label = Gtk.Label(label="")
        self.date_label.get_style_context().add_class("date")
        clock_box.pack_start(self.date_label, False, False, 0)

        self.period_label = Gtk.Label(label="")
        self.period_label.get_style_context().add_class("period")
        clock_box.pack_start(self.period_label, False, False, 0)

        self.clock_label = Gtk.Label(label="")
        self.clock_label.get_style_context().add_class("clock")
        clock_box.pack_start(self.clock_label, False, False, 0)

        shutdown = Gtk.Button(label="⏻ SHUTDOWN")
        shutdown.get_style_context().add_class("shutdown")
        shutdown.set_valign(Gtk.Align.CENTER)
        shutdown.connect("clicked", self.on_shutdown)
        bottom.pack_end(shutdown, False, False, 0)

        self.connect("realize", self.on_realize)
        self.update_clock()
        GLib.timeout_add_seconds(1, self.update_clock)
        self.pass_entry.grab_focus()

    def on_realize(self, *_):
        window = self.get_window()
        if window is not None:
            cursor = Gdk.Cursor.new_for_display(
                Gdk.Display.get_default(), Gdk.CursorType.LEFT_PTR
            )
            window.set_cursor(cursor)

    def tick_bubbles(self):
        alloc = self.get_allocation()
        for b in self.bubbles:
            b[0] += b[2] + 0.25 * __import__("math").sin(b[5])
            b[1] += b[3]
            b[5] += 0.03
            if b[1] < -30:
                b[1] = alloc.height + 30
                b[0] = random.uniform(0, max(alloc.width, 1))
        self.queue_draw()
        return True

    def draw_bubbles_layer(self, _widget, cr):
        alloc = self.get_allocation()
        try:
            from gi.repository import GdkPixbuf
            pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_scale(
                BACKGROUND, alloc.width, alloc.height, False
            )
            Gdk.cairo_set_source_pixbuf(cr, pixbuf, 0, 0)
            cr.paint()
        except Exception:
            cr.set_source_rgb(0.01, 0.1, 0.35)
            cr.paint()
        self.draw_bubbles(cr)
        return False

    def draw_bubbles(self, cr):
        for x, y, _vx, _vy, r, _phase in self.bubbles:
            cr.set_source_rgba(0.75, 0.95, 1.0, 0.10)
            cr.arc(x, y, r, 0, 6.2832)
            cr.fill()
            cr.set_source_rgba(0.85, 0.98, 1.0, 0.55)
            cr.set_line_width(1.4)
            cr.arc(x, y, r, 0, 6.2832)
            cr.stroke()
            cr.set_source_rgba(1.0, 1.0, 1.0, 0.8)
            cr.arc(x - r * 0.35, y - r * 0.35, max(r * 0.18, 1), 0, 6.2832)
            cr.fill()
        return False

    def update_clock(self):
        now = datetime.now()
        hour = now.hour
        if hour < 5:
            period = "Late Night"
        elif hour < 12:
            period = "Morning"
        elif hour < 17:
            period = "Afternoon"
        elif hour < 21:
            period = "Evening"
        else:
            period = "Night"
        self.date_label.set_text(now.strftime("%m/%d %a"))
        self.period_label.set_text(period)
        self.clock_label.set_text(now.strftime("%H:%M"))
        self.battery.set_text(f"▰ {battery_text()}")
        return True

    def set_busy(self, busy, message=""):
        self.login_button.set_sensitive(not busy)
        self.user_entry.set_sensitive(not busy)
        self.pass_entry.set_sensitive(not busy)
        self.status.set_text(message)

    def on_login(self, *_):
        username = self.user_entry.get_text().strip()
        password = self.pass_entry.get_text()
        if not username:
            self.status.set_text("Enter a username first.")
            return
        self.set_busy(True, "Masuk...")

        def work():
            try:
                ok, message = Greetd().login(username, password)
            except Exception as exc:  # socket/PAM failure: show, never hang
                ok, message = False, str(exc)
            GLib.idle_add(self.login_done, ok, message)

        threading.Thread(target=work, daemon=True).start()

    def login_done(self, ok, message):
        if ok:
            Gtk.main_quit()
            return False
        self.pass_entry.set_text("")
        self.set_busy(False, message or "Incorrect username or password.")
        self.pass_entry.grab_focus()
        return False

    def on_shutdown(self, *_):
        self.status.set_text("Shutting down...")
        for cmd in (["systemctl", "poweroff"], ["loginctl", "poweroff"]):
            try:
                result = subprocess.run(cmd, capture_output=True, timeout=10)
            except (OSError, subprocess.TimeoutExpired):
                continue
            if result.returncode == 0:
                return
        self.status.set_text("Shutdown was refused by the system.")


def main():
    if "--check" in sys.argv:
        print("greeter.py ok, background:", BACKGROUND, os.path.exists(BACKGROUND))
        return 0
    window = LoginWindow()
    window.connect("destroy", Gtk.main_quit)
    window.show_all()
    Gtk.main()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
