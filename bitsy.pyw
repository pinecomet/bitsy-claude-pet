"""Bitsy - Claude Pet: a tiny orange pixel critter that walks across your desktop.

Controls:
  - short click (or right-click): command menu
  - drag: pick him up and throw him; falling from high up opens his parachute
  - Ctrl+Alt+P: send him away, or bring him back
  - Ctrl+Alt+S: snip part of the screen and hand it to Claude
  - start this file again while he is running: he comes back
  - notifications: send JSON {"title": ..., "text": ...} to 127.0.0.1:47999
    and he says it in a speech bubble (click the cross to close it)

He walks on top of the taskbar, across all your monitors, and does tricks.
Windows only; Python 3.8+ with tkinter (included with Python).
"""
import ctypes
import json
import math
import os
import queue
import threading
import time
import random
import socket
import sys
import tkinter as tk

from translations import LANGUAGES, tr
from ctypes import wintypes
try:
    import snip                      # Snip to Claude (Ctrl+Alt+S)
except Exception:                    # file missing or not Windows: the feature is simply off
    snip = None

# pythonw has no console: give print output a safe place to go
if sys.stdout is None or sys.stderr is None:
    sys.stdout = sys.stderr = open(os.devnull, "w")

user32 = ctypes.windll.user32
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)  # real pixels on every monitor
except Exception:
    pass

PORT = 47999  # to detect whether the pet is already running
CONFIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")
LEVELS = [("need", "Only when Claude needs me"),
          ("done", "Also when Claude is done"),
          ("all", "All updates (also when Claude starts)")]
RANK = {"need": 0, "done": 1, "progress": 2}


def load_config():
    try:
        with open(CONFIG, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save_config(**kw):
    data = load_config()
    data.update(kw)
    try:
        with open(CONFIG, "w", encoding="utf-8") as f:
            json.dump(data, f)
    except OSError:
        pass
G = 1.6       # gravity (higher = falls faster)

# ---------- appearance ----------
S = 5                # size of one pixel
BODY = "#D97757"
DARK = "#B85F42"
EYE = "#1B1B1B"
CLOTH = "#F3EEE3"
STRIPE = "#D97757"
LINE = "#8A8A8A"
KEY = "#FF00FE"      # this colour is transparent (and click-through)

COLS = 20            # window width in pet pixels
BX = 3               # body starts at column 3
BASE = [
    "##########",
    "##e####e##",
    "##e####e##",
    "##############",
    "##############",
    "##########",
    "ssssssssss",
]
OFFS = [2, 2, 2, 0, 0, 2, 2]  # indent per row
LEGS = {
    "stand": ["..#.#....#.#..", "..#.#....#.#.."],
    "walk1": [".#..#....#..#.", ".#..#....#..#."],
    "walk2": ["...#.#..#.#...", "...#.#..#.#..."],
    "sit":   ["..............", ".............."],
}
CANOPY = [
    ".......wwrrww.......",
    "....wwwwrrrrwwww....",
    "..wwwwwrrrrrrwwwww..",
    ".wwwwwwrrrrrrwwwwww.",
    "wwwwwwwrrrrrrwwwwwww",
    "w.ww.www.rr.www.ww.w",
]
CANOPY_ROWS = 6
STRING_ROWS = 4
PAD = CANOPY_ROWS + STRING_ROWS            # rows above the body
BODY_ROWS = len(BASE) + 2
WT = COLS * S
HT = (PAD + BODY_ROWS) * S


SHADE = "#C2654A"   # back side (shadow)
STICK = "#9A9A9A"
STRAW = "#E2B24E"
DUST = "#BDBDBD"


def body_cells(pose, face):
    """Returns (column, row, colour) in body coordinates (column 0..13, row 0..8).
    face = -1 (looking left) or 1 (looking right)."""
    cells = []
    crouch = pose.get("crouch", 0)          # 0..2: bends his knees
    stretch = pose.get("stretch", 0)        # 0..1: stretches
    shift = crouch - stretch

    def back(col):  # back side slightly darker, for depth
        return (face < 0 and col >= 10) or (face > 0 and col <= 3)

    arms = {-1: pose.get("arm_front", 0), 1: pose.get("arm_back", 0)}
    if face > 0:
        arms = {1: pose.get("arm_front", 0), -1: pose.get("arm_back", 0)}
    # head/body
    for r in range(7):
        rr = r + shift
        if r in (3, 4):
            cols = range(2, 12)
        else:
            cols = range(2, 12)
        for c in cols:
            if r == 6:
                color = DARK
            else:
                color = SHADE if back(c) else BODY
            cells.append((c, rr, color))
    # arms (left = column 0-1, right = column 12-13); value = how many rows up
    ARM = {0: [(0, 3), (1, 3), (0, 4), (1, 4)],          # rest
           1: [(0, 3), (1, 3), (-1, 2), (0, 2)],          # half up
           2: [(1, 3), (0, 2), (-1, 1), (-2, 0)],         # diagonally up
           3: [(1, 3), (0, 2), (0, 1), (0, 0)]}           # straight up
    for side in (-1, 1):
        for c, r in ARM[arms[side]]:
            if side > 0:
                c = 13 - c
            cells.append((c, r + shift, SHADE if back(c) else BODY))
    # eyes
    ex = pose.get("eye_dx", face)
    ey = pose.get("eye_dy", 0)
    if pose.get("sleep"):
        eye_rows = []
    elif pose.get("blink"):
        eye_rows = [2]
    else:
        eye_rows = [1, 2]
    for c in (4, 9):
        for r in eye_rows:
            cells.append((c + ex, r + ey + shift, EYE))
    if pose.get("sleep"):
        for c in (4, 9):
            cells.append((c + ex, 2 + shift, DARK))
    # legs (the bottom stays on the ground)
    legs = LEGS[pose.get("legs", "stand")]
    n = 2 - crouch + stretch
    leg_rows = ([legs[0]] * max(0, n - 2) + legs)[-n:] if n > 0 else []
    for k, row in enumerate(leg_rows):
        r = 9 - len(leg_rows) + k
        for c, ch in enumerate(row):
            if ch == "#":
                cells.append((c, r, SHADE if back(c) else BODY))
    # Santa hat (for face = -1; the tip hangs backwards)
    if pose.get("hat"):
        for c, r, color in SANTA_HAT:
            cells.append((c if face < 0 else 13 - c, r + shift, color))
    # props (broom, dust clouds, ...) in body coordinates for face = -1
    for c, r, color in pose.get("props", []):
        cells.append((c if face < 0 else 13 - c, r, color))
    hop = pose.get("hop", 0)
    return [(c, r - hop, color) for c, r, color in cells]


# ---------- Christmas ----------
HAT_RED, HAT_DARK, FUR = "#C8312F", "#9E2422", "#F4F1EA"
SANTA_HAT = ([(c, -1, FUR) for c in range(1, 13)] +
             [(c, -2, HAT_RED if c < 9 else HAT_DARK) for c in range(3, 11)] +
             [(c, -3, HAT_RED if c < 9 else HAT_DARK) for c in range(5, 11)] +
             [(c, -4, HAT_RED if c < 10 else HAT_DARK) for c in range(7, 12)] +
             [(c, -5, HAT_DARK) for c in range(10, 13)] +
             [(13, -5, FUR), (14, -5, FUR), (13, -6, FUR), (14, -6, FUR)])
SNOW, SNOW_SHADE, COAL, CARROT, TWIG = "#F4F7FB", "#C9D6E3", "#222222", "#E8743B", "#7A5230"
GOLD, GOLD_LIGHT, PUDDLE = "#F2C94C", "#FFF1B8", "#BFD7EA"


CONFETTI = ["#F2C94C", "#6CC08B", "#5DADE2", "#E8743B", "#C39BD3", "#F4F7FB"]
FIREWORK = [("#F2C94C", "#FFF1B8"), ("#E8743B", "#F8C9A9"), ("#5DADE2", "#D6EAF8"),
            ("#6CC08B", "#D5F5E3"), ("#C39BD3", "#F4ECF7"), ("#E05A4F", "#F5B7B1")]


def is_newyear_season():
    t = time.localtime()
    return (t.tm_mon == 12 and t.tm_mday == 31) or (t.tm_mon == 1 and t.tm_mday == 1)


def is_xmas_season():
    t = time.localtime()
    return t.tm_mon == 12 or (t.tm_mon == 1 and t.tm_mday <= 6)


def broom(frame):
    """Broom for the pet (on the left; mirrored when he looks right)."""
    if frame == 0:
        stick = [(-1, 4), (-1, 5), (-2, 6), (-2, 7)]
        straw = [(-3, 8), (-2, 8), (-1, 8)]
    else:
        stick = [(-1, 4), (-2, 5), (-2, 6), (-3, 7)]
        straw = [(-3, 8), (-2, 8)]
    return [(c, r, STICK) for c, r in stick] + [(c, r, STRAW) for c, r in straw]


# animations: function(t, pet) -> pose dict, or None when finished
def act_sweep(t, pet):
    if t > 180:
        return None
    f = (t // 8) % 2
    props = broom(f)
    if t % 16 < 6:   # dust cloud
        props += [(-4 - (t % 16) // 3, 8 - (t % 16) // 3, DUST)]
    if not pet.stay:
        pet.x += 0.4 * pet.dir
    return {"legs": "walk1" if f else "walk2", "arm_front": 0, "props": props}


def act_wave(t, pet):
    if t > 70:
        return None
    return {"arm_front": 3 if (t // 6) % 2 else 2, "blink": t % 30 > 26}


def act_look(t, pet):
    if t > 110:
        return None
    if t < 30:
        return {"eye_dx": -1}
    if t < 60:
        return {"eye_dx": 1}
    if t < 90:
        return {"eye_dx": 0, "eye_dy": -1, "text": (15, -2, "?")}
    return {"eye_dx": 0}


def act_dance(t, pet):
    if t > 140:
        return None
    beat = (t // 8) % 4
    if t % 16 == 0:
        pet.dir *= -1
    return {"hop": 1 if beat in (1, 3) else 0,
            "legs": "walk1" if beat % 2 else "walk2",
            "arm_front": 3 if beat < 2 else 0, "arm_back": 0 if beat < 2 else 3,
            "text": (15 if beat < 2 else -2, -2 - beat % 2, "\u266a")}


def act_stretch(t, pet):
    if t > 90:
        return None
    if t < 20:
        return {"crouch": 1}
    if t < 60:
        return {"stretch": 1, "arm_front": 3, "arm_back": 3, "blink": True}
    return {}


def act_jumpjacks(t, pet):
    if t > 96:
        return None
    up = (t // 12) % 2
    return {"hop": 2 if up else 0, "arm_front": 3 if up else 0,
            "arm_back": 3 if up else 0, "legs": "walk1" if up else "stand"}


def act_sneeze(t, pet):
    if t > 60:
        return None
    if t < 30:
        return {"crouch": 1, "blink": t > 12, "eye_dy": 0}
    if t < 38:
        return {"stretch": 1, "text": (-3, 3, "!"),
                "props": [(-2, 3, DUST), (-3, 2, DUST), (-3, 4, DUST)]}
    return {}


def act_catch_snow(t, pet):
    """Snowflakes drift around him; he looks up and snaps them away."""
    if t > 240:
        pet.flakes = []
        return None
    if t == 0:
        pet.flakes = []
    if t < 200 and t % 7 == 0:
        pet.flakes.append([random.uniform(1, COLS - 2), PAD - 6.0, random.uniform(-0.04, 0.04)])
    for f in pet.flakes:
        f[1] += 0.12
        f[0] += f[2] + math.sin((t + f[1] * 10) / 9) * 0.03
    pet.flakes = [f for f in pet.flakes if f[1] < PAD + 8]
    jump = (t // 45) % 2 == 1 and t % 45 < 12
    if jump and t % 45 == 0:
        near = [f for f in pet.flakes if f[1] > PAD - 4]
        if near:
            pet.flakes.remove(near[0])           # caught!
    return {"eye_dx": 0, "eye_dy": -1, "hop": 1 if jump else 0,
            "arm_front": 2 if jump else 1, "arm_back": 1,
            "flakes": [(f[0], f[1]) for f in pet.flakes]}


def act_build_snowman(t, pet):
    """Rolls up a snowman next to him; every third one comes alive."""
    BUILD = 270
    if t == 0:
        if pet.snowman is not None:
            return None
        pet.snowman = Snowman(pet)
        if pet.snowman.win is None:
            pet.snowman = None
            return None
    sm = pet.snowman
    if sm is None:
        return None
    if t <= BUILD:
        sm.progress = t / BUILD
        if t % 9 == 0 and random.random() < 0.5:
            pet.flakes = []
        f = (t // 10) % 2
        return {"eye_dx": pet.dir, "crouch": 1 if f else 0,
                "arm_front": 1 if f else 0, "arm_back": 0, "legs": "stand"}
    sm.finish()
    if sm.alive:
        pet.action, pet.act_t = "watch_snowman", 0
        return {"eye_dx": pet.dir, "arm_front": 3}
    return None


def act_watch_snowman(t, pet):
    """Watches while the snowman lives (happy) and melts (sad)."""
    sm = pet.snowman
    if sm is None or sm.phase not in ("magic", "alive", "melt"):
        return None
    if sm.phase == "magic":
        return {"eye_dx": pet.dir, "eye_dy": -1, "arm_front": 2, "arm_back": 2}
    if sm.phase == "alive":
        up = (t // 10) % 2
        return {"eye_dx": pet.dir, "hop": up, "arm_front": 3 if up else 2,
                "legs": "walk1" if up else "stand"}
    return {"eye_dx": pet.dir, "crouch": 1, "blink": True}


def act_celebrate(t, pet):
    """A happy jump with confetti, e.g. when Claude has finished a task."""
    if t > 110:
        pet.confetti = []
        return None
    if t == 0:
        pet.confetti = []
        for _ in range(34):
            pet.confetti.append([COLS / 2 + random.uniform(-2, 2), PAD + 1.0,
                                 random.uniform(-0.35, 0.35), random.uniform(-0.9, -0.35),
                                 random.choice(CONFETTI)])
    for c in pet.confetti:
        c[0] += c[2]
        c[1] += c[3]
        c[3] = min(c[3] + 0.025, 0.25)          # slowly drifting down
        c[2] *= 0.985
    pet.confetti = [c for c in pet.confetti if c[1] < PAD + BODY_ROWS]
    up = (t // 9) % 2 == 0 and t < 60
    return {"hop": 2 if up else 0, "arm_front": 3, "arm_back": 3 if up else 2,
            "legs": "walk1" if up else "stand", "eye_dx": 0,
            "confetti": [(c[0], c[1], c[4]) for c in pet.confetti]}


def act_fireworks(t, pet):
    """New Year: launches a few fireworks and watches them burst."""
    if t == 0:
        if pet.fireworks is not None:
            return None
        pet.fireworks = Fireworks(pet)
        if pet.fireworks.win is None:
            pet.fireworks = None
            return None
    fw = pet.fireworks
    if fw is None or fw.done:
        return None
    launching = t % 45 < 8 and t < 135
    cheer = any(r["burst"] and r["age"] < 20 for r in fw.rockets)
    return {"eye_dx": 0, "eye_dy": -1, "arm_front": 3 if launching or cheer else 1,
            "arm_back": 3 if cheer else 0, "hop": 1 if cheer and (t // 6) % 2 else 0}


class Fireworks:
    """Fireworks in their own transparent window above Bitsy."""
    COLS_, ROWS_ = 44, 46

    def __init__(self, pet):
        self.pet = pet
        self.t = 0
        self.done = False
        w, h = self.COLS_ * S, self.ROWS_ * S
        m = pet.nearest_mon(pet.cx)
        sx = int(max(m.l, min(pet.cx - w / 2, m.r - w)))
        sy = int(pet.y + PAD * S - h)
        if sy < m.t:
            self.win = None
            return
        self.ox = (pet.cx - sx) / S                 # where Bitsy stands, in cells
        self.win = tk.Toplevel(pet.root)
        self.win.overrideredirect(True)
        self.win.attributes("-topmost", True)
        self.win.config(bg=KEY)
        self.win.attributes("-transparentcolor", KEY)
        self.c = tk.Canvas(self.win, width=w, height=h, bg=KEY, highlightthickness=0, bd=0)
        self.c.pack()
        self.win.geometry(f"{w}x{h}+{sx}+{sy}")
        self.rockets = []

    def launch(self):
        col = random.choice(FIREWORK)
        self.rockets.append({"x": self.ox + random.uniform(-6, 6), "y": float(self.ROWS_ - 1),
                             "vy": -random.uniform(0.85, 1.05), "burst": False, "age": 0,
                             "col": col, "parts": []})

    def update(self):
        if self.win is None or self.done:
            return False
        if self.t in (0, 45, 90):
            self.launch()
        self.t += 1
        for r in self.rockets:
            if not r["burst"]:
                r["y"] += r["vy"]
                r["vy"] += 0.012
                if r["vy"] > -0.35 or r["y"] < 9:
                    r["burst"] = True
                    for k in range(26):
                        a = k * 2 * math.pi / 26 + random.uniform(-0.1, 0.1)
                        sp = random.uniform(0.35, 0.6)
                        r["parts"].append([r["x"], r["y"], math.cos(a) * sp, math.sin(a) * sp])
            else:
                r["age"] += 1
                for p in r["parts"]:
                    p[0] += p[2]; p[1] += p[3]
                    p[2] *= 0.96; p[3] = p[3] * 0.96 + 0.02
        if self.t > 175:
            self.destroy()
            return False
        self.draw()
        if self.t % 20 == 0:
            self.win.attributes("-topmost", True)
        return True

    def draw(self):
        c = self.c
        c.delete("all")
        for r in self.rockets:
            if not r["burst"]:
                for k in range(3):                  # rocket with a little trail
                    x, y = r["x"] * S, (r["y"] + k) * S
                    col = r["col"][0] if k == 0 else "#B0A090"
                    c.create_rectangle(x, y, x + S - 1, y + S - 1, fill=col, outline=col)
            elif r["age"] < 45:
                col = r["col"][1] if r["age"] < 8 else r["col"][0]
                if r["age"] > 32 and r["age"] % 2:
                    continue                        # twinkle before fading out
                for p in r["parts"]:
                    x, y = p[0] * S, p[1] * S
                    c.create_rectangle(x, y, x + S - 1, y + S - 1, fill=col, outline=col)

    def destroy(self):
        self.done = True
        if self.win is not None:
            self.win.destroy()
            self.win = None


class Snowman:
    """A snowman in its own transparent window next to Bitsy."""
    COLS_, ROWS_ = 18, 28

    def __init__(self, pet):
        self.pet = pet
        self.progress = 0.0
        self.phase = "build"
        self.t = 0
        self.alive = False
        w, h = self.COLS_ * S, self.ROWS_ * S
        feet = pet.y + HT
        body_l = pet.x + BX * S
        if pet.dir < 0:
            sx = body_l - w - S
        else:
            sx = body_l + 14 * S + S
        m = pet.nearest_mon(pet.cx)
        if sx < m.l or sx + w > m.r:             # no room: other side
            pet.dir *= -1
            sx = body_l - w - S if pet.dir < 0 else body_l + 14 * S + S
        if sx < m.l or sx + w > m.r:
            self.win = None
            return
        self.face = -pet.dir                     # looks at Bitsy
        self.win = tk.Toplevel(pet.root)
        self.win.overrideredirect(True)
        self.win.attributes("-topmost", True)
        self.win.config(bg=KEY)
        self.win.attributes("-transparentcolor", KEY)
        self.c = tk.Canvas(self.win, width=w, height=h, bg=KEY, highlightthickness=0, bd=0)
        self.c.pack()
        self.win.geometry(f"{w}x{h}+{int(sx)}+{int(feet - h)}")
        self.alpha = 1.0

    def finish(self):
        if self.phase != "build":
            return
        self.progress = 1.0
        self.pet.snow_builds += 1
        self.alive = self.pet.snow_builds % 3 == 0      # every third one comes alive
        self.phase = "magic" if self.alive else "idle"
        self.t = 0

    def start_melt(self):
        if self.phase not in ("melt", "gone"):
            self.phase, self.t = "melt", 0

    def destroy(self):
        self.phase = "gone"
        if self.win is not None:
            self.win.destroy()
            self.win = None

    # ----- drawing -----
    def disc(self, cx, cy, r):
        out = []
        for j in range(int(cy - r) - 1, int(cy + r) + 2):
            for i in range(int(cx - r) - 1, int(cx + r) + 2):
                dx, dy = i + 0.5 - cx, j + 0.5 - cy
                if dx * dx + dy * dy <= r * r:
                    shade = dx * 0.6 + dy > r * 0.45
                    out.append((i, j, SNOW_SHADE if shade else SNOW))
        return out

    def cells(self):
        p, f = self.progress, self.face
        cx = 9.0
        cells = []

        def grow(a, b):
            return max(0.0, min(1.0, (p - a) / (b - a)))
        rb, rm, rh = 5.2 * grow(0.0, 0.40), 4.2 * grow(0.40, 0.65), 3.2 * grow(0.65, 0.82)
        if rb > 0.6:
            cells += self.disc(cx, 22.3, max(rb, 1))
        if rm > 0.6:
            cells += self.disc(cx, 14.6, max(rm, 1))
        if rh > 0.6:
            cells += self.disc(cx, 8.0, max(rh, 1))
        if p >= 0.86:                             # eyes, mouth, buttons
            blink = self.phase == "alive" and self.t % 50 > 45
            if not blink:
                cells += [(7, 7, COAL), (10, 7, COAL)]
            if self.phase in ("alive", "magic"):
                cells += [(7, 10, COAL), (8, 11, COAL), (9, 11, COAL), (10, 10, COAL)]
            else:
                cells += [(8, 10, COAL), (9, 10, COAL)]
            cells += [(9, 13, COAL), (9, 15, COAL), (9, 17, COAL)]
        if p >= 0.92:                             # carrot nose, pointing at Bitsy
            for k in range(3):
                cells.append((9 + (k + 1) * f if f > 0 else 8 - k, 8, CARROT))
        if p >= 0.97:                             # top hat
            cells += [(c, 4, COAL) for c in range(5, 13)]
            cells += [(c, 3, HAT_RED) for c in range(6, 12)]
            cells += [(c, 2, COAL) for c in range(6, 12)]
            cells += [(c, 1, "#55555E") for c in range(6, 12)]     # lighter edge: visible on dark backgrounds
        if self.phase in ("alive",) or (self.phase == "magic" and self.t > 40):
            wave = (self.t // 8) % 2 if self.phase == "alive" else 0
            for side in (-1, 1):
                pts = [(4, 14), (3, 13), (2, 12 - wave), (1, 11 - 2 * wave)]
                for c, r in pts:
                    cells.append((c if side < 0 else 17 - c, r, TWIG))
        return cells

    def draw(self):
        c = self.c
        c.delete("all")
        cells = self.cells()
        hop = 0
        if self.phase == "alive":
            hop = 1 if (self.t // 10) % 3 == 1 else 0
        melt = 0.0
        if self.phase == "melt":
            melt = min(1.0, self.t / 150)
        bottom = self.ROWS_ - 1
        if melt:
            # everything slumps and disappears into a puddle
            drop = melt * 22
            cells = [(i, j + drop, col) for i, j, col in cells]
            cells = [(i, j, col) for i, j, col in cells if j <= bottom - 0.5]
            half = 2 + 6 * melt
            cells += [(i, bottom, PUDDLE) for i in range(int(9 - half), int(9 + half))]
        gold = self.phase == "magic" and 70 < self.t < 90
        for i, j, col in cells:
            if gold and col in (SNOW, SNOW_SHADE):
                col = GOLD_LIGHT
            x0, y0 = i * S, (j - hop) * S
            c.create_rectangle(x0, y0, x0 + S, y0 + S, fill=col, outline=col)
        if self.phase == "magic":                 # golden sparks circling the snowman
            for k in range(12):
                a = self.t / 7 + k * math.pi / 6
                rad = (9 - self.t / 12) if self.t < 90 else 2
                rad = max(1.5, rad)
                px = 9 * S + math.cos(a) * rad * S
                py = (15 - (self.t / 10) % 12 + k % 4) * S + math.sin(a) * rad * S * 0.5
                col = GOLD if k % 2 else GOLD_LIGHT
                c.create_rectangle(px, py, px + S - 1, py + S - 1, fill=col, outline=col)

    def update(self):
        if self.win is None:
            return False
        self.t += 1
        if self.phase == "magic" and self.t > 100:
            self.phase, self.t = "alive", 0
        elif self.phase == "alive" and self.t > 160:
            self.start_melt()
        elif self.phase == "idle" and self.t > 30 * 40:     # melts about 40 s later
            self.start_melt()
        elif self.phase == "melt" and self.t > 150:
            self.alpha -= 0.05
            if self.alpha <= 0:
                self.destroy()
                return False
            self.win.attributes("-alpha", self.alpha)
        self.draw()
        if self.t % 20 == 0:
            self.win.attributes("-topmost", True)
        return True


ACTION_NAMES = {"celebrate": "Celebrate", "sweep": "Sweep", "wave": "Wave", "look": "Look around",
                "dance": "Dance", "stretch": "Stretch",
                "jumpjacks": "Jumping jacks", "sneeze": "Sneeze"}

XMAS_ACTIONS = {"catch_snow": "Catch snowflakes", "build_snowman": "Build a snowman"}
NEWYEAR_ACTIONS = {"fireworks": "Fireworks"}

ACTIONS = {"sweep": act_sweep, "wave": act_wave, "look": act_look,
           "dance": act_dance, "stretch": act_stretch,
           "jumpjacks": act_jumpjacks, "sneeze": act_sneeze,
           "catch_snow": act_catch_snow, "build_snowman": act_build_snowman,
           "watch_snowman": act_watch_snowman,
           "celebrate": act_celebrate, "fireworks": act_fireworks}


# ---------- monitors ----------
class Mon:
    def __init__(self, l, t, r, b):
        self.l, self.t, self.r, self.b = l, t, r, b


def monitors():
    res = []
    proc = ctypes.WINFUNCTYPE(ctypes.c_int, wintypes.HMONITOR, wintypes.HDC,
                              ctypes.POINTER(wintypes.RECT), wintypes.LPARAM)

    class MONITORINFO(ctypes.Structure):
        _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", wintypes.RECT),
                    ("rcWork", wintypes.RECT), ("dwFlags", wintypes.DWORD)]

    def cb(h, dc, rect, lp):
        r = rect.contents
        mi = MONITORINFO()
        mi.cbSize = ctypes.sizeof(MONITORINFO)
        bottom = r.bottom
        if user32.GetMonitorInfoW(h, ctypes.byref(mi)):
            bottom = mi.rcWork.bottom   # top of the taskbar
        res.append(Mon(r.left, r.top, r.right, bottom))
        return 1
    user32.EnumDisplayMonitors(None, None, proc(cb), 0)
    if not res:
        res.append(Mon(0, 0, user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)))
    return sorted(res, key=lambda m: m.l)


def cursor_pos():
    p = wintypes.POINT()
    user32.GetCursorPos(ctypes.byref(p))
    return p.x, p.y


def key_down(vk):
    return bool(user32.GetAsyncKeyState(vk) & 0x8000)


# ---------- usage limit and "while you were away" ----------
EVENTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "events.jsonl")  # written by notify.py
AWAY_AFTER = 10 * 60      # seconds without mouse or keyboard = you are away


def parse_usage(text):
    """'Usage: 83% of 5-hour limit, Resets at 5:40 PM' -> (83, '5:40 PM'); None if no percentage."""
    import re
    m = re.search(r"(\d{1,3})\s*%", text or "")
    if not m:
        return None
    r = re.search(r"[Rr]esets?\s+(?:at\s+|in\s+)?(.+?)\s*$", text)
    return int(m.group(1)), (r.group(1) if r else "")


def idle_seconds():
    """Seconds since the last mouse or keyboard input."""
    class LASTINPUTINFO(ctypes.Structure):
        _fields_ = [("cbSize", wintypes.UINT), ("dwTime", wintypes.DWORD)]
    li = LASTINPUTINFO()
    li.cbSize = ctypes.sizeof(li)
    if not user32.GetLastInputInfo(ctypes.byref(li)):
        return 0.0
    return ((ctypes.windll.kernel32.GetTickCount() - li.dwTime) & 0xFFFFFFFF) / 1000.0


def read_events(path):
    out = []
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    out.append(json.loads(line))
                except ValueError:
                    pass
    except OSError:
        pass
    return out


def summarize_events(events, since):
    """-> ([(project, tasks done), ...] most first, [projects still waiting for you])"""
    done, last = {}, {}
    for e in events:
        if e.get("t", 0) < since:
            continue
        p = e.get("project") or "Claude"
        if e.get("kind") == "done":
            done[p] = done.get(p, 0) + 1
        last[p] = e.get("kind")
    order = sorted(done.items(), key=lambda kv: -kv[1])
    return order, [p for p, k in last.items() if k == "need"]


def claude_hwnd():
    """The Claude desktop window (its title follows the open chat: '<chat> - Claude')."""
    if snip is not None:
        return snip.claude_window()
    return user32.FindWindowW("Chrome_WidgetWin_1", "Claude")


# ---------- following regular chats (optional) ----------
def chat_watch_available():
    try:
        import uiautomation  # noqa: F401
        return True
    except Exception:
        return False


def claude_button_names(auto, w):
    """Names of all buttons in the Claude window. Lets UI Automation search for
    the buttons itself (about 10x faster than walking every element)."""
    try:
        ui = auto.uiautomation._AutomationClient.instance().IUIAutomation
        found = w.Element.FindAll(4, ui.CreatePropertyCondition(30003, 50000))  # descendants, buttons
        return {n for n in (found.GetElement(i).CurrentName for i in range(found.Length)) if n}
    except Exception:
        return {c.Name for c, _ in auto.WalkControl(w, maxDepth=60)
                if c.ControlTypeName == "ButtonControl" and c.Name}


def chat_watcher(pet):
    """Checks the Claude window to see whether a regular chat is answering.
    Only reads button names (such as 'Stop'), never the chat text."""
    if not chat_watch_available():
        return
    import uiautomation as auto
    with auto.UIAutomationInitializerInThread():
        busy_since = None
        last_usage = 0.0
        while True:
            chats = pet.cfg.get("chats", False)
            usage_due = pet.cfg.get("usage_warn", True) and time.time() - last_usage > 30
            if not chats:
                busy_since = None
                if not usage_due:
                    time.sleep(2)
                    continue
            try:
                hwnd = claude_hwnd()            # its title is '<chat> - Claude', so not a fixed name
                if not hwnd or user32.IsIconic(hwnd):
                    time.sleep(3)
                    continue
                w = auto.ControlFromHandle(hwnd)
                names = claude_button_names(auto, w)
                if usage_due:
                    last_usage = time.time()
                    usage = next((n for n in names if n.startswith("Usage:")), None)
                    if usage:
                        pet.chat_q.put({"kind": "_usage", "text": usage})
                if not chats:
                    time.sleep(2.0)
                    continue
                # regular chat: button 'Stop response'; Code session: button 'Stop'
                busy = "Stop response" in names
                composer = any(n.startswith("Model: ") for n in names)
                if busy and busy_since is None:
                    busy_since = time.time()
                    pet.chat_q.put({"kind": "progress", "source": "chat",
                                    "key": ("Chat", "Claude is answering...")})
                elif not busy and busy_since is not None and composer:
                    secs = int(time.time() - busy_since)
                    busy_since = None
                    pet.chat_q.put({"kind": "done", "source": "chat",
                                    "key": ("Chat done", "Claude has finished answering ({0} s)."),
                                    "args": [secs]})
            except Exception:
                pass
            time.sleep(2.0)


# ---------- the pet ----------
class Pet:
    def __init__(self, server):
        self.server = server
        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.config(bg=KEY)
        self.root.attributes("-transparentcolor", KEY)
        self.c = tk.Canvas(self.root, width=WT, height=HT, bg=KEY,
                           highlightthickness=0, bd=0)
        self.c.pack()
        self.root.update_idletasks()
        self.hwnd = user32.GetAncestor(self.root.winfo_id(), 2)

        self.mons = monitors()
        m = self.mons[0]
        self.x = float(random.randint(m.l + 50, m.r - WT - 50))
        self.y = float(m.t - HT)          # he arrives by parachute
        self.vx = self.vy = 0.0
        self.chute = False
        self.dir = random.choice([-1, 1])
        self.state = "walk"
        self.timer = random.randint(60, 200)
        self.tick = 0
        self.blink = 0
        self.dragging = False
        self.asleep = False
        self.leaving = False
        self.hidden = False
        self.hotkey_was = False
        self.snip_key_was = False
        self.snipping = False
        self.last_drag = None
        self.action = None
        self.act_t = 0
        self.pressed = None
        self.target_x = None
        self.follow = False
        self.stay = False
        self.home_l = None
        self.sel = None
        self.sel_start = None
        self.lb_down = False
        self.on_sel = False
        self.dizzy_until = 0
        self.snowman = None
        self.snow_builds = 0
        self.flakes = []
        self.confetti = []
        self.fireworks = None
        self.messages = []
        self.cfg = load_config()
        self.usage_warned = set()
        self.away, self.away_since = False, 0.0
        seen = self.cfg.get("last_seen", 0)
        if seen and time.time() - seen > AWAY_AFTER:   # Bitsy was off: tell what happened meanwhile
            self.root.after(6000, lambda: self.away_summary(seen))
        self.chat_q = queue.Queue()
        threading.Thread(target=chat_watcher, args=(self,), daemon=True).start()
        self.bubble = None

        self.c.bind("<ButtonPress-1>", self.press)
        self.c.bind("<B1-Motion>", self.drag)
        self.c.bind("<ButtonRelease-1>", self.release)
        self.c.bind("<Button-3>", lambda e: self.show_commands(e.x_root, e.y_root))

        self.loop()
        self.root.mainloop()

    # ----- screen helpers -----
    def mon_at(self, cx):
        for m in self.mons:
            if m.l <= cx < m.r:
                return m
        return None

    def nearest_mon(self, cx):
        return self.mon_at(cx) or min(
            self.mons, key=lambda m: min(abs(cx - m.l), abs(cx - m.r)))

    def floor(self, m):
        return m.b - HT

    @property
    def cx(self):
        return self.x + WT / 2

    # ----- mouse -----
    def press(self, e):
        if self.hidden:
            return
        self.pressed = (e.x_root, e.y_root)
        self.grab = (e.x_root - self.x, e.y_root - self.y)

    def drag(self, e):
        if self.pressed is None:
            return
        if not self.dragging:
            px, py = self.pressed
            if abs(e.x_root - px) + abs(e.y_root - py) < 6:
                return                      # still a click, not a drag
            self.dragging = True
            self.asleep = False
            self.chute = False
            self.target_x = None
            self.last_drag = (self.x, self.y)
            self.vx = self.vy = 0.0
        self.x = e.x_root - self.grab[0]
        self.y = e.y_root - self.grab[1]
        self.track_spin(e.x_root, e.y_root)

    def track_spin(self, x, y):
        """Counts how many circles you spin him in (sum of the turning angles)."""
        prev = getattr(self, "spin_prev", None)
        self.spin_prev = (x, y)
        if prev is None:
            return
        dx, dy = x - prev[0], y - prev[1]
        if dx * dx + dy * dy < 9:
            return
        ang = math.atan2(dy, dx)
        last = getattr(self, "spin_ang", None)
        self.spin_ang = ang
        if last is None:
            return
        d = (ang - last + math.pi) % (2 * math.pi) - math.pi
        self.spin_turn = getattr(self, "spin_turn", 0.0) * 0.998 + d
        if abs(self.spin_turn) > 2.5 * 2 * math.pi:        # two and a half circles
            self.dizzy_until = time.time() + 5

    def release(self, e):
        if self.pressed is None:
            return
        self.pressed = None
        self.spin_prev = self.spin_ang = None
        self.spin_turn = 0.0
        if not self.dragging:               # short click: command menu
            self.show_commands(e.x_root, e.y_root)
            return
        self.dragging = False
        self.vx = max(-25, min(25, self.vx))
        self.vy = max(-25, min(25, self.vy))
        self.state = "walk"

    # ----- command menu -----
    def show_commands(self, x, y):
        T = self.T
        m = tk.Menu(self.root, tearoff=0, font=("Segoe UI", 10))
        here = self.nearest_mon(self.cx)
        if snip is not None:
            m.add_command(label=T("Snip to Claude  (Ctrl+Alt+S)"),
                          command=lambda: self.root.after(150, self.start_snip))  # let the menu close first
            m.add_separator()
        m.add_command(label=T("Come to me"), command=self.cmd_come)
        self.v_follow = tk.BooleanVar(value=self.follow)
        m.add_checkbutton(label=T("Follow my mouse"), variable=self.v_follow,
                          command=lambda: self.cmd_follow(self.v_follow.get()))
        m.add_command(label=T("Jump"), command=lambda: self.jump(17))
        m.add_separator()

        sm = tk.Menu(m, tearoff=0, font=("Segoe UI", 10))
        n = len(self.mons)
        names = []
        for k, mon in enumerate(self.mons):
            where = T("left") if k == 0 else (T("right") if k == n - 1 else T("middle"))
            names.append(T("screen {0} ({1})", k + 1, where) if n > 1 else T("screen 1"))
        cur = next((k for k, mon in enumerate(self.mons) if mon.l == self.home_l), -1)
        self.v_home = tk.IntVar(value=cur)
        sm.add_radiobutton(label=T("Walk across all screens"), variable=self.v_home, value=-1,
                           command=lambda: self.cmd_home_screen(None))
        for k, mon in enumerate(self.mons):
            sm.add_radiobutton(label=T("Stay on {0}", names[k]), variable=self.v_home, value=k,
                               command=lambda mm=mon: self.cmd_home_screen(mm))
        if n > 1:
            sm.add_separator()
            for k, mon in enumerate(self.mons):
                is_here = mon.l == here.l
                sm.add_command(label=T("Visit {0}", names[k]) + (T("  (I am here)") if is_here else ""),
                               command=lambda mm=mon: self.cmd_goto_screen(mm),
                               state="disabled" if is_here else "normal")
        m.add_cascade(label=T("Screens"), menu=sm)

        self.v_stay = tk.BooleanVar(value=self.stay)
        m.add_checkbutton(label=T("Stay here"), variable=self.v_stay,
                          command=lambda: self.cmd_stay(self.v_stay.get()))
        m.add_command(label=T("Sit down"), command=self.cmd_sit)
        m.add_command(label=T("Wake up") if self.asleep else T("Go to sleep"),
                      command=self.toggle_sleep)

        am = tk.Menu(m, tearoff=0, font=("Segoe UI", 10))
        am.add_command(label=T("Surprise me!"), command=lambda: self.start_action())
        for key, label in ACTION_NAMES.items():
            am.add_command(label=T(label), command=lambda k=key: self.start_action(k))
        if self.is_xmas():
            am.add_separator()
            for key, label in XMAS_ACTIONS.items():
                am.add_command(label=T(label), command=lambda k=key: self.start_action(k),
                               state="disabled" if (key == "build_snowman" and self.snowman) else "normal")
        if self.is_newyear():
            am.add_separator()
            for key, label in NEWYEAR_ACTIONS.items():
                am.add_command(label=T(label), command=lambda k=key: self.start_action(k),
                               state="disabled" if self.fireworks else "normal")
        m.add_cascade(label=T("Do a trick"), menu=am)
        m.add_separator()
        if self.bubble is not None or self.messages:
            m.add_command(label=T("Close all notifications"), command=self.clear_messages)
        nm = tk.Menu(m, tearoff=0, font=("Segoe UI", 10))
        self.v_level = tk.StringVar(value=self.cfg.get("level", "done"))
        for key, label in LEVELS:
            nm.add_radiobutton(label=T(label), variable=self.v_level, value=key,
                               command=lambda kk=key: self.set_cfg(level=kk))
        nm.add_separator()
        self.v_chats = tk.BooleanVar(value=self.cfg.get("chats", False))
        nm.add_checkbutton(label=T("Regular chats too (not only Code)") +
                           ("" if chat_watch_available() else T("  - not available")),
                           variable=self.v_chats,
                           state="normal" if chat_watch_available() else "disabled",
                           command=lambda: self.set_cfg(chats=self.v_chats.get()))
        self.v_celebrate = tk.BooleanVar(value=self.cfg.get("celebrate", True))
        nm.add_checkbutton(label=T("Celebrate when Claude is done"), variable=self.v_celebrate,
                           command=lambda: self.set_cfg(celebrate=self.v_celebrate.get()))
        nm.add_separator()
        self.v_usage_warn = tk.BooleanVar(value=self.cfg.get("usage_warn", True))
        nm.add_checkbutton(label=T("Warn me near my usage limit") +
                           ("" if chat_watch_available() else T("  - not available")),
                           variable=self.v_usage_warn,
                           state="normal" if chat_watch_available() else "disabled",
                           command=lambda: self.set_cfg(usage_warn=self.v_usage_warn.get()))
        self.v_away = tk.BooleanVar(value=self.cfg.get("away_summary", True))
        nm.add_checkbutton(label=T("Summary when I come back"), variable=self.v_away,
                           command=lambda: self.set_cfg(away_summary=self.v_away.get()))
        m.add_cascade(label=T("Notifications"), menu=nm)
        if snip is not None:
            pm = tk.Menu(m, tearoff=0, font=("Segoe UI", 10))
            self.v_snip_paste = tk.BooleanVar(value=self.cfg.get("snip_paste", True))
            pm.add_checkbutton(label=T("Paste straight into the Claude app"), variable=self.v_snip_paste,
                               command=lambda: self.set_cfg(snip_paste=self.v_snip_paste.get()))
            self.v_snip_save = tk.BooleanVar(value=self.cfg.get("snip_save", True))
            pm.add_checkbutton(label=T("Keep a copy in Pictures\\Bitsy snips"), variable=self.v_snip_save,
                               command=lambda: self.set_cfg(snip_save=self.v_snip_save.get()))
            self.v_snip_ask = tk.BooleanVar(value=self.cfg.get("snip_ask", True))
            pm.add_checkbutton(label=T("Ask a question after snipping"), variable=self.v_snip_ask,
                               command=lambda: self.set_cfg(snip_ask=self.v_snip_ask.get()))
            self.v_snip_send = tk.BooleanVar(value=self.cfg.get("snip_send", True))
            pm.add_checkbutton(label=T("Send it right away"), variable=self.v_snip_send,
                               command=lambda: self.set_cfg(snip_send=self.v_snip_send.get()))
            pm.add_separator()
            pm.add_command(label=T("Open snips folder"), command=self.open_snips)
            m.add_cascade(label=T("Snip settings"), menu=pm)
        km = tk.Menu(m, tearoff=0, font=("Segoe UI", 10))
        self.v_xmas = tk.StringVar(value=self.cfg.get("xmas", "auto"))
        for key, label in (("auto", "Automatic (December to 6 January)"),
                           ("on", "Always on"), ("off", "Off")):
            km.add_radiobutton(label=T(label), variable=self.v_xmas, value=key,
                               command=lambda kk=key: self.set_cfg(xmas=kk))
        m.add_cascade(label=T("Christmas"), menu=km)
        ym = tk.Menu(m, tearoff=0, font=("Segoe UI", 10))
        self.v_newyear = tk.StringVar(value=self.cfg.get("newyear", "auto"))
        for key, label in (("auto", "Automatic (31 December and 1 January)"),
                           ("on", "Always on"), ("off", "Off")):
            ym.add_radiobutton(label=T(label), variable=self.v_newyear, value=key,
                               command=lambda kk=key: self.set_cfg(newyear=kk))
        m.add_cascade(label=T("New Year"), menu=ym)
        lm = tk.Menu(m, tearoff=0, font=("Segoe UI", 10))
        self.v_lang = tk.StringVar(value=self.cfg.get("lang", "en"))
        for code, name in LANGUAGES:
            lm.add_radiobutton(label=name, variable=self.v_lang, value=code,
                               command=lambda cc=code: self.set_cfg(lang=cc))
        m.add_cascade(label=T("Language") + "  (Language)" if self.cfg.get("lang", "en") != "en" else "Language", menu=lm)
        m.add_command(label=T("Go away  (Ctrl+Alt+P)"), command=self.leave)
        m.add_command(label=T("Quit"), command=self.quit)
        m.tk_popup(x, y)

    def T(self, text, *args):
        """Text in the chosen language."""
        return tr(text, self.cfg.get("lang", "en"), *args)

    def set_cfg(self, **kw):
        self.cfg.update(kw)
        save_config(**kw)

    def cmd_come(self):
        mx, _ = cursor_pos()
        self.follow = False
        self.goto(mx)

    def cmd_follow(self, on):
        self.follow = on
        if not on:
            self.target_x = None

    def cmd_home_screen(self, mon):
        """Stay on this screen (mon), or walk everywhere (None)."""
        self.home_l = mon.l if mon else None
        if mon and self.nearest_mon(self.cx).l != mon.l:
            self.follow = False
            self.goto((mon.l + mon.r) / 2)

    def cmd_goto_screen(self, mon):
        """Visit another screen; 'stay on' is turned off."""
        self.follow = False
        self.home_l = None
        self.goto((mon.l + mon.r) / 2)

    def cmd_stay(self, on):
        self.stay = on
        if on:
            self.target_x = None
            self.follow = False
            self.state, self.timer = "idle", 120

    def cmd_sit(self):
        self.asleep = False
        self.target_x = None
        self.state, self.timer = "sit", 600

    def goto(self, x):
        self.asleep = False
        lo = self.mons[0].l + WT / 2
        hi = max(m.r for m in self.mons) - WT / 2
        self.target_x = max(lo, min(x, hi))
        self.state = "goto"

    # ----- actions -----
    def jump(self, power):
        if not self.airborne():
            self.vy = -power
            self.asleep = False
            self.state = "walk"

    def toggle_sleep(self):
        self.asleep = not self.asleep
        self.state = "sleep" if self.asleep else "walk"

    def leave(self):
        if self.hidden or self.leaving:
            return
        self.leaving = True
        self.asleep = False
        left_edge = self.mons[0].l
        right_edge = max(m.r for m in self.mons)
        self.dir = -1 if self.cx - left_edge < right_edge - self.cx else 1

    def come_back(self):
        if not self.hidden:
            if self.leaving:
                self.leaving = False
            return
        self.mons = monitors()
        mx, my = cursor_pos()
        m = self.nearest_mon(mx)
        self.x = float(max(m.l, min(mx - WT / 2, m.r - WT)))
        self.y = float(m.t - HT)
        self.vx, self.vy = 0.0, 0.0
        self.chute = False
        self.hidden = False
        self.leaving = False
        self.state = "walk"
        self.root.deiconify()
        self.root.attributes("-topmost", True)

    def quit(self):
        try:
            self.server.close()
        except Exception:
            pass
        self.root.destroy()

    def ground_y(self):
        """What he is standing on: the selection box or the taskbar."""
        if self.on_sel and self.sel and self.sel[0] <= self.cx <= self.sel[2]:
            return float(self.sel[1] - HT)
        return float(self.floor(self.nearest_mon(self.cx)))

    def airborne(self):
        return self.y < self.ground_y() - 0.5 or self.vy < 0

    def track_selection(self):
        """A selection box (mouse held down and dragging, not on the pet)."""
        down = key_down(0x01)
        if down and not self.lb_down:
            self.sel_start = None if (self.pressed or self.dragging) else cursor_pos()
        if down and self.sel_start:
            (x0, y0), (x1, y1) = self.sel_start, cursor_pos()
            l, r, t, b = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1)
            self.sel = (l, t, r, b) if (r - l > 40 and b - t > 20) else None
        if not down:
            self.sel_start = None
            self.sel = None
        self.lb_down = down
        if self.on_sel and not (self.sel and self.sel[0] <= self.cx <= self.sel[2]):
            self.on_sel = False                 # box gone or walked off it: fall

    # ----- signals from outside -----
    def check_signals(self):
        down = key_down(0x11) and key_down(0x12) and key_down(0x50)  # Ctrl+Alt+P
        if down and not self.hotkey_was:
            if self.hidden:
                self.come_back()
            else:
                self.leave()
        self.hotkey_was = down
        down = key_down(0x11) and key_down(0x12) and key_down(0x53)  # Ctrl+Alt+S
        if down and not self.snip_key_was:
            self.start_snip()
        self.snip_key_was = down
        while True:
            try:
                conn, _ = self.server.accept()
            except (BlockingIOError, OSError):
                break
            data = b""
            try:
                conn.setblocking(True)
                conn.settimeout(0.5)
                while len(data) < 65536:
                    chunk = conn.recv(4096)
                    if not chunk:
                        break
                    data += chunk
            except OSError:
                pass
            finally:
                conn.close()
            if not data.strip():
                self.come_back()            # file started again
                continue
            try:
                msg = json.loads(data.decode("utf-8", "replace"))
            except ValueError:
                msg = {"text": data.decode("utf-8", "replace")}
            self.notify(msg)
        # notifications from the chat watcher
        while True:
            try:
                msg = self.chat_q.get_nowait()
            except queue.Empty:
                break
            if msg.get("kind") == "_usage":
                self.check_usage(msg["text"])
            else:
                self.notify(msg)

    # ----- usage limit warning -----
    def check_usage(self, text):
        """Warns once at 80% and once at 95% of the usage limit, per reset period."""
        if not self.cfg.get("usage_warn", True):
            return
        found = parse_usage(text)
        if not found:
            return
        pct, resets = found
        for th in (95, 80):
            if pct >= th:
                key = (resets, th)
                if key in self.usage_warned:
                    return
                self.usage_warned.update({(resets, 80), (resets, th)})
                body = (self.T("You've used {0}% of your limit. It resets at {1}.", pct, resets) if resets
                        else self.T("You've used {0}% of your limit.", pct))
                if self.hidden:
                    self.come_back()
                self.say(self.T("Usage limit"), body)
                return

    # ----- while you were away -----
    def watch_away(self):
        """Called about once a second: notices when you leave and come back."""
        idle = idle_seconds()
        now = time.time()
        if not self.away and idle >= AWAY_AFTER:
            self.away, self.away_since = True, now - idle
        elif self.away and idle < 3:
            self.away = False
            self.away_summary(self.away_since)
        if not self.away and now - self.cfg.get("last_seen", 0) > 60:
            self.set_cfg(last_seen=round(now))

    def away_summary(self, since):
        if not self.cfg.get("away_summary", True):
            return
        done, waiting = summarize_events(read_events(EVENTS), since)
        if not done and not waiting:
            return
        parts = []
        if done:
            parts.append(self.T("Claude finished {0} task(s): {1}.", sum(n for _, n in done),
                                ", ".join(p if n == 1 else "%s ×%d" % (p, n) for p, n in done)))
        if waiting:
            parts.append(self.T("Waiting for you: {0}.", ", ".join(waiting)))
        if self.hidden:
            self.come_back()
        self.say(self.T("While you were away"), " ".join(parts))

    def notify(self, msg):
        """Shows a notification if it matches the chosen setting."""
        kind = msg.get("kind", "need")
        level = self.cfg.get("level", "done")
        allowed = {"need": 0, "done": 1, "all": 2}.get(level, 1)
        if RANK.get(kind, 0) > allowed:
            return
        if msg.get("source") == "chat" and not self.cfg.get("chats", False):
            return
        if (self.hidden or self.leaving) and kind != "need":
            return                                # sent away: only come back when Claude needs you
        if self.away and kind == "done" and msg.get("source") == "code" and self.cfg.get("away_summary", True):
            return                                # you are away: it goes into the summary instead
        self.come_back()
        title, text = msg.get("title", ""), msg.get("text", "")
        T = self.T
        if "project" in msg:                      # from notify.py: compose in the chosen language
            proj = msg["project"]
            if kind == "done":
                title, text = T("Done · {0}", proj), text or T("I'm done.")
            elif kind == "progress":
                p = msg.get("prompt", "")
                title, text = T("Working · {0}", proj), (T("On it: “{0}”", p[:90]) if p else T("On it."))
            else:
                title, text = T("Claude · {0}", proj), text or T("Claude needs you.")
        elif "key" in msg:                        # from the chat watcher
            title = T(msg["key"][0])
            text = T(msg["key"][1], *msg.get("args", []))
        self.say(title, text)
        if kind == "done" and self.cfg.get("celebrate", True) and not self.dragging \
                and not self.airborne() and not (self.state == "action" and self.action in
                                                 ("build_snowman", "watch_snowman", "fireworks")):
            self.start_action("celebrate")

    # ----- speech bubble -----
    def say(self, title, text):
        text = " ".join(str(text).split())
        if len(text) > 140:
            text = text[:137] + "..."
        self.messages.append((str(title), text))
        if not self.dragging and not self.asleep and not self.airborne():
            self.start_action("wave")
        if self.bubble is None:
            self.next_message()

    def next_message(self):
        if self.bubble is not None:
            self.bubble.destroy()
            self.bubble = None
        if not self.messages:
            return
        title, text = self.messages.pop(0)
        self.asleep = False
        b = tk.Toplevel(self.root)
        b.overrideredirect(True)
        b.attributes("-topmost", True)
        b.config(bg=KEY)
        b.attributes("-transparentcolor", KEY)
        cv = tk.Canvas(b, bg=KEY, highlightthickness=0, bd=0)
        cv.pack()
        pad, tail = 8, 9
        items = []
        y = pad
        if title:
            t = cv.create_text(pad, y, text=title, anchor="nw", width=210,
                               fill=BODY, font=("Segoe UI", 8, "bold"))
            items.append(t)
            y = cv.bbox(t)[3] + 2
        t = cv.create_text(pad, y, text=text or "...", anchor="nw", width=210,
                           fill="#1B1B1B", font=("Segoe UI", 9))
        items.append(t)
        x1 = max(cv.bbox(i)[2] for i in items) + pad
        y1 = cv.bbox(t)[3] + pad
        w, h = max(x1, 70) + 14, y1 + tail
        r = 10
        box = [r, 0, w - r, 0, w, 0, w, r, w, y1 - r, w, y1, w - r, y1,
               w // 2 + 10, y1, w // 2, y1 + tail, w // 2 - 6, y1,
               r, y1, 0, y1, 0, y1 - r, 0, r, 0, 0]
        cv.create_polygon(box, smooth=True, fill="#FFFFFF", outline=BODY, width=2)
        for i in items:
            cv.tag_raise(i)
        x = cv.create_text(w - 9, 8, text="\u2715", fill="#8A8A8A",
                           font=("Segoe UI", 7, "bold"))
        cv.tag_bind(x, "<Enter>", lambda e: cv.itemconfig(x, fill=BODY))
        cv.tag_bind(x, "<Leave>", lambda e: cv.itemconfig(x, fill="#8A8A8A"))
        cv.config(width=w + 2, height=h + 2, cursor="hand2")
        cv.bind("<Button-1>", lambda e: self.next_message())   # click = close
        cv.bind("<Button-3>", lambda e: self.clear_messages())
        self.bubble = b
        self.bubble_size = (w + 2, h + 2)
        self.bubble_until = self.tick + max(240, 8 * len(text))  # ~8 s or longer
        hwnd = user32.GetAncestor(b.winfo_id(), 2)
        self.bubble_hwnd = hwnd

    def clear_messages(self):
        self.messages.clear()
        self.next_message()

    # ----- snip to Claude -----
    def set_visible(self, on):
        """Hides Bitsy and his bubble (without stopping him) so they are not in the snip."""
        for w in (self.root, self.bubble):
            if w is not None:
                try:
                    w.attributes("-alpha", 1.0 if on else 0.0)
                except tk.TclError:
                    pass

    def start_snip(self):
        if snip is None or self.snipping:
            return
        self.snipping = True
        self.set_visible(False)
        self.root.update_idletasks()
        self.root.after(90, self._snip_capture)        # give Windows a moment to repaint

    def _snip_capture(self):
        try:
            shot = snip.capture()
            snip.Overlay(self.root, shot, lambda rect: self._snip_done(shot, rect),
                         hint=self.T("Drag to snip  ·  click = whole screen  ·  Esc = cancel"))
        except Exception:
            self.snipping = False
            self.set_visible(True)
            self.say(self.T("Snip"), self.T("Could not take the snip."))

    def _snip_done(self, shot, rect):
        self.snipping = False
        self.set_visible(True)
        if rect is None:
            return
        part = shot.crop(*rect)
        if part.w < 2 or part.h < 2:
            return
        try:
            png = snip.to_png(part)
            if self.cfg.get("snip_save", True):
                try:
                    snip.save_png(png)
                except OSError:
                    pass
            copied = snip.set_clipboard(part, png)
        except Exception:
            copied = False
        if not copied:
            self.say(self.T("Snip"), self.T("Could not take the snip."))
            return
        if self.cfg.get("snip_paste", True) and snip.claude_window():
            if self.cfg.get("snip_ask", True):
                l, t, r, b = rect
                snip.AskBox(self.root, (l + r) / 2, b + 12, self.T("Your question for Claude"),
                            self.T("Enter = send  ·  Esc = picture only"),
                            lambda text: self.root.after(60, lambda: self._snip_paste(part, png, text)))
            else:
                self.root.after(120, lambda: self._snip_paste(part, png, None))
        else:
            self.say(self.T("Snip"), self.T("Copied. Press Ctrl+V in Claude (in a terminal: Alt+V)."))

    def _snip_paste(self, part, png, question=None):
        """Pastes the picture into Claude, then (optionally) the question, and sends it."""
        if not snip.paste_into_claude():
            self.say(self.T("Snip"), self.T("Copied. Press Ctrl+V in Claude (in a terminal: Alt+V)."))
            return
        if not question:
            self.say(self.T("Snip"), self.T("Pasted into Claude. Type your question and send it."))
            return

        def type_question():                      # after the picture is attached
            if not snip.claude_in_front() or not snip.set_clipboard_text(question):
                self.say(self.T("Snip"), self.T("Pasted into Claude. Type your question and send it."))
                return
            snip.press(0x11, 0x56)                # Ctrl+V
            send = self.cfg.get("snip_send", True)
            self.root.after(250, lambda: finish(send))

        def finish(send):
            if send and snip.claude_in_front():
                snip.press(0x0D)                  # Enter
                self.say(self.T("Snip"), self.T("Sent to Claude."))
            else:
                self.say(self.T("Snip"), self.T("Pasted into Claude. Type your question and send it."))
            self.root.after(400, lambda: snip.set_clipboard(part, png))   # picture back on the clipboard
        self.root.after(800, type_question)

    def open_snips(self):
        folder = os.path.join(os.path.expanduser("~"), "Pictures", "Bitsy snips")
        os.makedirs(folder, exist_ok=True)
        os.startfile(folder)

    def place_bubble(self, px, py):
        if self.bubble is None:
            return
        if self.tick >= self.bubble_until:
            self.next_message()
            if self.bubble is None:
                return
        w, h = self.bubble_size
        m = self.nearest_mon(self.cx)
        bx = int(max(m.l, min(px + WT // 2 - w // 2, m.r - w)))
        by = int(py + (PAD - 1) * S - h)
        if self.chute:
            by = int(py - h + S)
        by = max(m.t, by)
        self.bubble.geometry(f"+{bx}+{by}")
        if self.tick % 10 == 0:
            user32.SetWindowPos(self.bubble_hwnd, -1, 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0010)

    # ----- drawing -----
    def draw(self, pose):
        # only redraw when the picture changes (moving the window is cheap)
        sig = (repr(sorted(pose.items(), key=lambda kv: kv[0])), self.chute, self.dir,
               (self.tick // 15) if pose.get("sleep") else 0)
        if sig == getattr(self, "last_sig", None):
            return
        self.last_sig = sig
        c = self.c
        c.delete("all")

        def px(col, row, color):
            x0, y0 = col * S, row * S
            c.create_rectangle(x0, y0, x0 + S, y0 + S, fill=color, outline=color)

        if self.chute:
            for j, row in enumerate(CANOPY):
                for i, ch in enumerate(row):
                    if ch != ".":
                        px(i, j, CLOTH if ch == "w" else STRIPE)
            top = CANOPY_ROWS * S
            arm_y = (PAD + 1) * S + S // 2
            for cx_, bx in ((S // 2, BX * S + S // 2), (6 * S, (BX + 3) * S),
                            (14 * S, (BX + 11) * S), (WT - S // 2, (BX + 13) * S + S // 2)):
                c.create_line(cx_, top, bx, arm_y, fill=LINE, width=2)

        for col, row, color in body_cells(pose, self.dir):
            if -BX <= col < COLS - BX:
                px(BX + col, PAD + row, color)

        if "text" in pose:
            col, row, txt = pose["text"]
            c.create_text((BX + col) * S, (PAD + row) * S, text=txt, fill=BODY,
                          font=("Segoe UI Symbol", 12, "bold"))

        for fx, fy, col in pose.get("confetti", []):   # confetti
            x0, y0 = fx * S, fy * S
            c.create_rectangle(x0, y0, x0 + S - 2, y0 + S - 3, fill=col, outline=col)

        for fx, fy in pose.get("flakes", []):     # snowflakes
            x0, y0 = fx * S, fy * S
            c.create_rectangle(x0, y0, x0 + S - 2, y0 + S - 2, fill="#F4F7FB", outline="#DDE6EF")

        if "stars" in pose:                     # little stars around his head
            for i in range(3):
                a = pose["stars"] / 6 + i * 2 * math.pi / 3
                sx = (BX + 7) * S + math.cos(a) * 7 * S
                sy = (PAD - 1) * S + math.sin(a) * 1.5 * S
                c.create_text(sx, sy, text="\u2726", fill="#F2C94C",
                              font=("Segoe UI Symbol", 9, "bold"))

        if pose.get("sleep"):
            k = (self.tick // 15) % 3
            for n in range(k + 1):
                c.create_text((BX + 11) * S + n * S, (PAD - n) * S,
                              text="z", fill=BODY, font=("Consolas", 9 + n * 3, "bold"))

    def is_newyear(self):
        mode = self.cfg.get("newyear", "auto")
        return mode == "on" or (mode == "auto" and is_newyear_season())

    def is_xmas(self):
        mode = self.cfg.get("xmas", "auto")
        return mode == "on" or (mode == "auto" and is_xmas_season())

    def start_action(self, name=None):
        self.asleep = False
        if not name:
            pool = list(ACTION_NAMES)
            if self.is_xmas():
                pool += list(XMAS_ACTIONS) * 2               # more often at Christmas time
                if self.snowman is not None:
                    pool.remove("build_snowman"); pool.remove("build_snowman")
            if self.is_newyear() and self.fireworks is None:
                pool += list(NEWYEAR_ACTIONS) * 3           # New Year: lots of fireworks
            pool.remove("celebrate")                        # only when Claude is done or on request
            name = random.choice(pool)
        self.action = name
        self.act_t = 0
        self.state = "action"

    # ----- main loop -----
    def loop(self):
        self.tick += 1
        self.check_signals()
        if self.tick % 150 == 0:
            self.mons = monitors()
        if self.tick % 30 == 0:
            self.watch_away()

        if self.hidden:
            self.root.after(50, self.loop)
            return

        self.track_selection()
        legs = "stand"
        extra = {}
        sway = 0.0
        cx_before = self.cx
        m = self.nearest_mon(self.cx)
        fl = self.floor(m)

        if self.dragging:
            lx, ly = self.last_drag
            self.vx = 0.6 * self.vx + 0.4 * (self.x - lx)
            self.vy = 0.6 * self.vy + 0.4 * (self.y - ly)
            self.last_drag = (self.x, self.y)
            flap = (self.tick // 4) % 2
            legs = "walk1" if flap else "walk2"   # wriggle
            extra = {"arm_front": 3 if flap else 1, "arm_back": 1 if flap else 3}
            self.action = None
        elif self.airborne():
            self.vy += G
            if self.vy > 22 and not self.chute and fl - self.y > 180:  # free fall first
                self.chute = True
            if self.chute:
                self.vy = min(self.vy, 5.0)
                self.vx *= 0.85
                sway = math.sin(self.tick / 12) * 8
            else:
                self.vx *= 0.94
                self.vy = min(self.vy, 40)
            prev_y = self.y
            self.x += self.vx
            self.y += self.vy
            if (self.sel and self.vy > 0 and self.sel[0] <= self.cx <= self.sel[2]
                    and prev_y <= self.sel[1] - HT <= self.y):
                self.on_sel = True                  # lands on the selection box
            # do not fly off the screens
            lo, hi = self.mons[0].l, max(mm.r for mm in self.mons) - WT
            if self.x < lo or self.x > hi:
                self.x = max(lo, min(self.x, hi))
                self.vx = -self.vx * 0.5
            m = self.nearest_mon(self.cx)
            if self.y < m.t - PAD * S:
                self.y = float(m.t - PAD * S)
                self.vy = 0.0
            fl = self.ground_y()
            if self.y >= fl - 0.5:
                if self.chute or self.vy > 10:
                    self.land_t = 8
                self.y = float(fl)
                self.vx = self.vy = 0.0
                self.chute = False
            legs = "stand" if self.chute else ("walk1" if self.vy < 0 else "stand")
            if self.chute:
                extra = {"arm_front": 2, "arm_back": 2}
            elif self.vy > 8:
                extra = {"arm_front": 3, "arm_back": 3}
        elif self.leaving:
            legs = self.walk(3.0, leaving=True)
        elif not self.asleep and (self.follow or self.target_x is not None):
            if self.follow:
                mx, _ = cursor_pos()
                lo = self.mons[0].l + WT / 2
                hi = max(m.r for m in self.mons) - WT / 2
                self.target_x = max(lo, min(mx, hi))
            d = self.target_x - self.cx
            if abs(d) < 4 or (self.follow and abs(d) < 30):
                if not self.follow:
                    self.target_x = None
                    self.state, self.timer = "idle", random.randint(90, 200)
                self.dir = 1 if d > 0 else -1 if d < 0 else self.dir
            else:
                self.dir = 1 if d > 0 else -1
                legs = self.walk(min(3.0, max(1.5, abs(d) / 20)), goto=True)
        elif not self.asleep:
            here = self.nearest_mon(self.cx)
            if self.home_l is not None and here.l != self.home_l and not self.stay:
                home = next((mm for mm in self.mons if mm.l == self.home_l), None)
                if home is None:
                    self.home_l = None
                else:
                    self.goto((home.l + home.r) / 2)   # back to his own screen
            self.timer -= 1
            if self.timer <= 0:
                kinds, weights = ["walk", "idle", "sit", "action"], [5, 2, 2, 3]
                if self.stay:
                    kinds, weights = ["idle", "sit", "action"], [3, 2, 3]
                self.state = random.choices(kinds, weights)[0]
                self.timer = random.randint(60, 240)
                if self.state == "action":
                    self.start_action()
                if self.state == "walk" and random.random() < 0.4:
                    self.dir *= -1
                if random.random() < 0.08:
                    self.jump(17)
            if self.state == "walk":
                legs = self.walk(1.5)
            elif self.state == "sit":
                extra = {"crouch": 2}
            elif self.state == "action":
                self.timer = max(self.timer, 2)
                pose = ACTIONS[self.action](self.act_t, self)
                self.act_t += 1
                if pose is None:
                    self.state, self.timer = "walk", random.randint(60, 200)
                else:
                    legs = pose.pop("legs", legs)
                    extra = pose

        if self.hidden:
            self.root.after(50, self.loop)
            return

        # never accidentally leave his own screen (while sweeping, dancing, ...)
        if (self.home_l is not None and self.target_x is None and not self.dragging
                and not self.leaving):
            home = next((mm for mm in self.mons if mm.l == self.home_l), None)
            if home and home.l <= cx_before < home.r and not (home.l <= self.cx < home.r):
                self.x = float(max(home.l, min(self.x, home.r - WT)))
                self.dir *= -1

        # landed? then the parachute goes away and he bends his knees for a moment
        if self.chute and not self.dragging and not self.airborne():
            self.chute = False
            self.vx = self.vy = 0.0
            self.y = self.ground_y()
            self.land_t = 8
        if time.time() < self.dizzy_until:
            k = (self.tick // 4) % 4
            ex, ey = [(-1, 0), (0, -1), (1, 0), (0, 1)][k]
            extra = dict(extra, eye_dx=ex, eye_dy=ey, stars=self.tick)
            if not self.dragging and not self.airborne():
                sway = math.sin(self.tick / 4) * 5          # wobble
                if self.state == "action":
                    self.state = "idle"
        if getattr(self, "land_t", 0) > 0:
            self.land_t -= 1
            extra = dict(extra, crouch=1)

        if self.blink > 0:
            self.blink -= 1
        elif random.random() < 0.01:
            self.blink = 6

        xmas = self.is_xmas()
        if self.asleep:
            self.draw({"crouch": 2, "sleep": True, "hat": xmas})
        else:
            pose = {"legs": legs, "blink": self.blink > 0, "hat": xmas}
            pose.update(extra)
            self.draw(pose)

        # update the fireworks
        if self.fireworks is not None and not self.fireworks.update():
            self.fireworks = None

        # update the snowman
        if self.snowman is not None:
            if self.snowman.phase == "build" and not (
                    self.state == "action" and self.action == "build_snowman"):
                self.snowman.start_melt()              # interrupted: it melts
            if not self.snowman.update():
                self.snowman = None
        dy = 0
        self.root.geometry(f"{WT}x{HT}+{int(self.x + sway)}+{int(self.y) + dy}")
        self.place_bubble(self.x + sway, self.y + dy)
        if self.tick % 10 == 0:
            # keep above everything, also above the taskbar, without taking focus
            user32.SetWindowPos(self.hwnd, -1, 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0010)
        self.root.after(33, self.loop)

    def walk(self, speed, leaving=False, goto=False):
        nx = self.x + speed * self.dir
        ncx = nx + WT / 2
        here = self.nearest_mon(self.cx)
        there = self.mon_at(ncx)
        if leaving:
            if ncx < self.mons[0].l - WT or ncx > max(m.r for m in self.mons) + WT:
                self.hidden = True
                self.leaving = False
                if self.snowman is not None:
                    self.snowman.destroy()
                    self.snowman = None
                if self.fireworks is not None:
                    self.fireworks.destroy()
                    self.fireworks = None
                if self.bubble is not None:
                    self.bubble.destroy()
                    self.bubble = None
                self.root.withdraw()
                return "stand"
            if there is None or there is here or self.floor(there) >= self.y:
                self.x = nx
                return "walk1" if (self.tick // 4) % 2 else "walk2"
        if there is None:
            if goto:
                return "stand"
            self.dir *= -1                      # edge of all screens: turn around
            return "stand"
        if (not goto and self.home_l is not None and there.l != self.home_l
                and here.l == self.home_l):
            self.dir *= -1                      # stay on your own screen
            return "stand"
        if there is not here:
            new_floor = self.floor(there)
            if new_floor < self.y - 1:          # next screen is higher: jump
                rise = self.y - new_floor + 30
                self.vy = -math.sqrt(2 * G * rise)
                self.vx = 3.0 * self.dir
                return "walk1"
        self.x = nx                             # lower screen: he simply falls off
        return "walk1" if (self.tick // (4 if leaving else 6)) % 2 else "walk2"


def main():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        srv.bind(("127.0.0.1", PORT))
    except OSError:
        # already running: ask it to come back
        try:
            socket.create_connection(("127.0.0.1", PORT), timeout=2).close()
        except OSError:
            pass
        sys.exit(0)
    srv.listen(5)
    srv.setblocking(False)
    Pet(srv)


if __name__ == "__main__":
    main()
