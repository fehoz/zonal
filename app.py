#!/usr/bin/env python3
"""zonal - a world clock for a handful of chosen time zones."""
import datetime as dt
import json
import os
import sys
import tkinter as tk
from tkinter import messagebox

NAME = "zonal"

try:
    from zoneinfo import ZoneInfo, available_timezones
except ImportError:  # Python 3.8 or no zoneinfo at all
    ZoneInfo = None
    available_timezones = None

# Fixed-offset fallback (standard time only, no DST) used when tzdata is missing.
FALLBACK = {
    "UTC": 0, "Europe/London": 0, "Europe/Paris": 1, "Europe/Berlin": 1,
    "Europe/Moscow": 3, "Asia/Dubai": 4, "Asia/Kolkata": 5.5, "Asia/Bangkok": 7,
    "Asia/Shanghai": 8, "Asia/Singapore": 8, "Asia/Tokyo": 9, "Australia/Sydney": 10,
    "Pacific/Auckland": 12, "America/Sao_Paulo": -3, "America/New_York": -5,
    "America/Chicago": -6, "America/Denver": -7, "America/Los_Angeles": -8,
    "Pacific/Honolulu": -10,
}
DEFAULT_ZONES = ["UTC", "America/New_York", "Europe/London", "Asia/Tokyo"]


def config_dir():
    if sys.platform.startswith("win"):
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
    else:
        base = os.path.join(os.path.expanduser("~"), ".config")
    path = os.path.join(base, NAME)
    os.makedirs(path, exist_ok=True)
    return path


def get_tz(name):
    """Return a tzinfo for name, or None if it cannot be resolved."""
    if ZoneInfo is not None:
        try:
            return ZoneInfo(name)
        except Exception:
            pass
    if name == "UTC":
        return dt.timezone.utc
    if name in FALLBACK:
        return dt.timezone(dt.timedelta(hours=FALLBACK[name]), name)
    return None


def known_names():
    names = set(FALLBACK)
    if available_timezones is not None:
        try:
            names |= set(available_timezones())
        except Exception:
            pass
    return sorted(names)


class Zonal:
    def __init__(self, root):
        self.root = root
        root.title("zonal")
        root.minsize(420, 360)
        root.protocol("WM_DELETE_WINDOW", self.quit)
        self.zones = self.load()
        self.use24 = tk.BooleanVar(value=True)

        top = tk.Frame(root)
        top.pack(fill="x", padx=10, pady=8)
        tk.Label(top, text="Add zone:").pack(side="left")
        self.entry = tk.Entry(top, width=26)
        self.entry.pack(side="left", padx=4)
        self.entry.bind("<Return>", lambda e: self.add())
        tk.Button(top, text="Add", command=self.add).pack(side="left")
        tk.Checkbutton(top, text="24h", variable=self.use24).pack(side="right")

        self.listbox = tk.Listbox(root, font=("Courier", 13), activestyle="none")
        self.listbox.pack(fill="both", expand=True, padx=10)
        self.msg = tk.StringVar()
        tk.Label(root, textvariable=self.msg, fg="#a33", anchor="w").pack(fill="x", padx=10)
        row = tk.Frame(root)
        row.pack(fill="x", padx=10, pady=8)
        tk.Button(row, text="Remove (Delete)", command=self.remove).pack(side="left")
        tk.Button(row, text="Move up (Ctrl+Up)", command=lambda: self.move(-1)).pack(side="left", padx=4)
        tk.Button(row, text="Move down (Ctrl+Down)", command=lambda: self.move(1)).pack(side="left")

        root.bind("<Delete>", lambda e: self.remove())
        root.bind("<Control-Up>", lambda e: self.move(-1))
        root.bind("<Control-Down>", lambda e: self.move(1))
        root.bind("<Control-l>", lambda e: (self.entry.focus_set(), self.entry.select_range(0, "end")))
        root.bind("<Control-q>", lambda e: self.quit())
        if ZoneInfo is None or not self.have_tzdata():
            self.msg.set("tzdata not found: using fixed offsets (no daylight saving).")
        self.tick()

    @staticmethod
    def have_tzdata():
        try:
            ZoneInfo("Asia/Tokyo")
            return True
        except Exception:
            return False

    def resolve(self, text):
        text = text.strip().replace(" ", "_")
        if not text:
            return None
        for n in known_names():
            if n.lower() == text.lower():
                return n
        matches = [n for n in known_names() if text.lower() in n.lower()]
        return matches[0] if len(matches) >= 1 and len(text) >= 3 else None

    def add(self):
        name = self.resolve(self.entry.get())
        if not name or get_tz(name) is None:
            self.msg.set("Unknown zone. Try e.g. Europe/Paris, Tokyo or Kolkata.")
            return
        if name in self.zones:
            self.msg.set("%s is already listed." % name)
            return
        self.zones.append(name)
        self.entry.delete(0, "end")
        self.msg.set("")
        self.save()
        self.draw()

    def remove(self):
        sel = self.listbox.curselection()
        if sel:
            del self.zones[sel[0]]
            self.save()
            self.draw()

    def move(self, d):
        sel = self.listbox.curselection()
        if not sel:
            return
        i, j = sel[0], sel[0] + d
        if 0 <= j < len(self.zones):
            self.zones[i], self.zones[j] = self.zones[j], self.zones[i]
            self.save()
            self.draw()
            self.listbox.selection_set(j)

    def draw(self):
        sel = self.listbox.curselection()
        self.listbox.delete(0, "end")
        now = dt.datetime.now(dt.timezone.utc)
        pattern = "%a %H:%M:%S" if self.use24.get() else "%a %I:%M:%S %p"
        for name in self.zones:
            tz = get_tz(name)
            if tz is None:
                self.listbox.insert("end", "%-22s (unavailable)" % name)
                continue
            local = now.astimezone(tz)
            off = local.utcoffset() or dt.timedelta(0)
            mins = int(off.total_seconds() // 60)
            sign = "+" if mins >= 0 else "-"
            tag = "UTC%s%02d:%02d" % (sign, abs(mins) // 60, abs(mins) % 60)
            self.listbox.insert("end", "%-20s %s  %s" % (name[:20], local.strftime(pattern), tag))
        if sel and sel[0] < len(self.zones):
            self.listbox.selection_set(sel[0])

    def tick(self):
        self.draw()
        self.root.after(1000, self.tick)

    def path(self):
        return os.path.join(config_dir(), "zones.json")

    def load(self):
        try:
            with open(self.path(), "r", encoding="utf-8") as fh:
                data = json.load(fh)
            zones = [z for z in data.get("zones", []) if isinstance(z, str)]
            return zones or list(DEFAULT_ZONES)
        except (OSError, ValueError, AttributeError):
            return list(DEFAULT_ZONES)

    def save(self):
        try:
            with open(self.path(), "w", encoding="utf-8") as fh:
                json.dump({"zones": self.zones}, fh, indent=2)
        except OSError:
            pass

    def quit(self):
        self.save()
        self.root.destroy()


def main(_autoclose_ms=None):
    root = tk.Tk()
    Zonal(root)
    if _autoclose_ms:
        root.after(_autoclose_ms, root.destroy)
    root.mainloop()


if __name__ == "__main__":
    main()
