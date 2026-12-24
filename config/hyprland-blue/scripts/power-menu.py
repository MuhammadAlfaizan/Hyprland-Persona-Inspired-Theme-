#!/usr/bin/env python3

import math
import os
import random
import subprocess
import sys

import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gdk, GdkPixbuf, GLib, Gtk  # noqa: E402

ASSET = os.path.expanduser("~/.config/hyprland-blue/assets/power-character.png")

CSS = b"""
window { background-color: #04245e; border: 2px solid #ffd60a; }
label.title {
    color: #ffd60a; font-family: "Cascadia Code", monospace;
    font-size: 20px; font-weight: bold; font-style: italic;
}
button {
    background-image: none; background-color: #063a8f; color: #eaf6ff;
    border: 1px solid #19b8e6; border-radius: 12px; padding: 12px 18px;
    font-family: "Cascadia Code", monospace; font-size: 16px; font-weight: bold;
}
button label { color: #eaf6ff; }
button:hover { background-color: #ffd60a; border-color: #ffd60a; }
button:hover label { color: #04245e; }
"""


class PowerMenu(Gtk.Window):
    def __init__(self):
        super().__init__(title="Power")
        self.set_default_size(620, 395)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_decorated(False)
        self.set_resizable(False)
        self.connect("destroy", Gtk.main_quit)
        self.connect("key-press-event", self.on_key)

        provider = Gtk.CssProvider()
        provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )

        root = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=0)
        self.add(root)
        self.set_app_paintable(True)
        self.connect("draw", self.draw_background)
        self.particles = [
            [random.uniform(0, 720), random.uniform(0, 450),
             random.uniform(-0.25, 0.25), random.uniform(-0.55, -0.2),
             random.uniform(1.5, 4.5), random.uniform(0, 6.28)]
            for _ in range(55)
        ]
        GLib.timeout_add(33, self.tick_particles)

        left = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        left.set_valign(Gtk.Align.CENTER)
        left.set_margin_bottom(56)
        left.set_margin_start(28)
        left.set_margin_end(10)
        left.set_size_request(330, -1)
        root.pack_start(left, False, False, 0)

        title = Gtk.Label(label="Power")
        title.get_style_context().add_class("title")
        title.set_xalign(0)
        left.pack_start(title, False, False, 6)

        for label, action in [
            ("Shutdown", self.shutdown),
            ("Cancel", Gtk.main_quit),
            ("Logout", self.logout),
        ]:
            button = Gtk.Button(label=label)
            button.set_can_focus(False)
            button.set_halign(Gtk.Align.FILL)
            button.connect("clicked", lambda _b, a=action: a())
            left.pack_start(button, False, False, 0)

        self.stage = Gtk.Fixed()
        self.stage.set_size_request(230, 395)
        root.pack_start(self.stage, True, True, 0)

        self.character = Gtk.Image()
        if os.path.exists(ASSET):
            pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_scale(ASSET, 320, 385, True)
            self.character.set_from_pixbuf(pixbuf)
        self.base_x, self.base_y = -28, 6
        self.stage.put(self.character, self.base_x, self.base_y)
        self.tick = 0

    def tick_particles(self):
        for pt in self.particles:
            pt[0] += pt[2]
            pt[1] += pt[3]
            pt[5] += 0.08
            if pt[1] < -10:
                pt[1] = 460
                pt[0] = random.uniform(0, 720)
            if pt[0] < -10:
                pt[0] = 730
            if pt[0] > 730:
                pt[0] = -10
        self.queue_draw()
        return True

    def draw_background(self, _widget, cr):
        cr.set_source_rgb(0.016, 0.141, 0.369)
        cr.paint()
        self.draw_particles(cr)
        alloc = self.get_allocation()
        cr.set_source_rgb(1.0, 0.84, 0.04)
        cr.set_line_width(3)
        cr.rectangle(1.5, 1.5, alloc.width - 3, alloc.height - 3)
        cr.stroke()
        return False

    def draw_particles(self, cr):
        import math as _math
        for x, y, _vx, _vy, r, phase in self.particles:
            glow = 0.45 + 0.55 * abs(_math.sin(phase))
            cr.set_source_rgba(0.35, 0.9, 1.0, 0.18 * glow)
            cr.arc(x, y, r * 3.2, 0, 6.2832)
            cr.fill()
            cr.set_source_rgba(0.65, 0.97, 1.0, 0.85 * glow)
            cr.arc(x, y, r, 0, 6.2832)
            cr.fill()
        return False

    def animate(self):
        self.tick += 1
        t = self.tick / 30.0
        x = self.base_x + int(math.sin(t * 1.6) * 6)
        y = self.base_y + int(math.sin(t * 2.4) * 9)
        self.stage.move(self.character, x, y)
        return True

    def on_key(self, _widget, event):
        if event.keyval == Gdk.KEY_Escape:
            Gtk.main_quit()
        return False

    def shutdown(self):
        subprocess.Popen(["systemctl", "poweroff"])
        Gtk.main_quit()

    def logout(self):
        subprocess.Popen(["hyprctl", "dispatch", "hl.dsp.exit()"])
        Gtk.main_quit()


if __name__ == "__main__":
    win = PowerMenu()
    win.show_all()
    Gtk.main()
