"""Tests for Bitsy, without a real mouse or Claude window.

Run: python tests/test_bitsy.py  (Windows, Python 3.8+)"""
import importlib.util, json, math, os, queue, socket, subprocess, sys, threading, time, types
import tkinter as tk

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BITSY = os.path.join(ROOT, "bitsy.pyw")
sys.path.insert(0, ROOT)
results = []


def check(name, ok, info=""):
    results.append((name, bool(ok), info))


# ---------- fake uiautomation (Claude window) ----------
class FakeAuto(types.ModuleType):
    script = []           # lists of button names per scan

    def __init__(self):
        super().__init__("uiautomation")
        self.i = 0

    class UIAutomationInitializerInThread:
        def __enter__(self): return self
        def __exit__(self, *a): return False

    def WindowControl(self, **kw):
        class W:
            NativeWindowHandle = 0
            def Exists(s, *a): return True
        return W()

    def ControlFromHandle(self, h):
        return self.WindowControl()

    def WalkControl(self, w, maxDepth=0):
        names = FakeAuto.script[min(self.i, len(FakeAuto.script) - 1)]
        self.i += 1

        class C:
            def __init__(s, n): s.Name, s.ControlTypeName = n, "ButtonControl"
        for n in names:
            yield C(n), 1


fake = FakeAuto()
sys.modules["uiautomation"] = fake
USAGE = "Usage: 27% of 5-hour limit, Resets at 5:40 PM"
idle = ["Send", "Model: Opus 5.5 Max", USAGE]
busy = ["Stop response", "Model: Opus 5.5 Max", USAGE]
FakeAuto.script = [idle] * 3 + [busy] * 4 + [idle] * 50


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def server():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); s.listen(8); s.setblocking(False)
    return s


def pump(app, secs, until=None):
    t0 = time.time()
    while time.time() - t0 < secs:
        app.root.update(); time.sleep(0.01)
        if until and until():
            return True
    return False


# make test windows (and speech bubbles) invisible
_top_init = tk.Toplevel.__init__
def _hidden_top(self, *a, **kw):
    _top_init(self, *a, **kw)
    self.attributes("-alpha", 0.0)
tk.Toplevel.__init__ = _hidden_top

# ================= BITSY =================
bm = load(BITSY, "bitsy_t")
bm.load_config = lambda: {"level": "done", "chats": True}
bm.claude_hwnd = lambda: 1                     # pretend the Claude window is open
bm.save_config = lambda **kw: None
mouse = {"down": False, "pos": (0, 0)}
real_key_down = bm.key_down
bm.key_down = lambda vk: mouse["down"] if vk == 0x01 else real_key_down(vk)
bm.cursor_pos = lambda: mouse["pos"]
APP = []
_sm_update = bm.Snowman.update
def _sm_hidden(self):
    r = _sm_update(self)
    if self.win is not None:
        self.win.attributes("-alpha", 0.0)
    return r
bm.Snowman.update = _sm_hidden
_fw_update = bm.Fireworks.update
def _fw_hidden(self):
    r = _fw_update(self)
    if self.win is not None:
        self.win.attributes("-alpha", 0.0)
    return r
bm.Fireworks.update = _fw_hidden


LOG = []


def bitsy_tests(self):
    pet = APP[0]
    pet.root.attributes("-alpha", 0.0)          # test window invisible
    orig_notify = pet.notify
    def logged(msg):
        LOG.append(msg.get("kind")); orig_notify(msg)
    pet.notify = logged
    # 1. landing by parachute, parachute gone after landing
    ok = pump(pet, 30, lambda: not pet.airborne() and not pet.chute)
    check("Bitsy lands after start and the parachute goes away", ok and not pet.chute)
    check("Bitsy stands on the taskbar", abs(pet.y - pet.floor(pet.nearest_mon(pet.cx))) < 1)

    # 2. notification levels
    def shown(msg, level, chats=True):
        pet.cfg = {"level": level, "chats": chats}
        pet.messages.clear()
        if pet.bubble is not None:
            pet.bubble.destroy(); pet.bubble = None
        pet.notify(msg)
        return pet.bubble is not None or bool(pet.messages)
    need = {"kind": "need", "title": "t", "text": "x"}
    done = {"kind": "done", "title": "t", "text": "x"}
    prog = {"kind": "progress", "title": "t", "text": "x"}
    chat = {"kind": "done", "source": "chat", "title": "t", "text": "x"}
    check("Level 'needs you': shows 'needs you'", shown(need, "need"))
    check("Level 'needs you': hides 'done'", not shown(done, "need"))
    check("Level 'done': shows 'done'", shown(done, "done"))
    check("Level 'done': hides 'started'", not shown(prog, "done"))
    check("Level 'all': shows 'started'", shown(prog, "all"))
    check("Chats off: chat notification hidden", not shown(chat, "all", chats=False))
    check("Chats on: chat notification shown", shown(chat, "done", chats=True))
    check("Old-style notification without a kind is shown", shown({"title": "a", "text": "b"}, "need"))
    # through the real socket + notify.py
    pet.cfg = {"level": "all", "chats": False}
    pet.messages.clear()
    if pet.bubble is not None:
        pet.bubble.destroy(); pet.bubble = None
    port = pet.server.getsockname()[1]
    notify = os.path.join(os.path.dirname(BITSY), "notify.py")
    src = open(notify, encoding="utf-8").read().replace("47999", str(port))
    tmp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_notify_test.py")
    open(tmp, "w", encoding="utf-8").write(src)
    for kind, payload in (("prompt", {"cwd": "C:/x/demo", "prompt": "make something nice"}),
                          ("notification", {"cwd": "C:/x/demo", "message": "permission needed"}),
                          ("stop", {"cwd": "C:/x/demo", "last_assistant_message": "done!"})):
        subprocess.run([sys.executable, tmp, kind], input=json.dumps(payload).encode(), timeout=10)
    pump(pet, 1.5)
    pet.notify = lambda msg: None                # chat watcher quiet while counting
    titles = [m[0] for m in pet.messages] + ([pet.bubble_title] if getattr(pet, "bubble_title", None) else [])
    n = sum(1 for m in pet.messages if not m[0].startswith("Chat")) + (1 if pet.bubble is not None else 0)
    pet.notify = logged
    print("DEBUG berichten:", [m[0] for m in pet.messages], "ballon:", pet.bubble is not None, "log:", LOG)
    check("notify.py: 3 notifications (started, needs you, done) arrive", n == 3, f"{n} received")

    # 3. chat watcher (fake Claude window: busy -> done)
    got = []
    # reset the watcher first: with chats off it forgets an earlier 'busy' state
    pet.cfg = {"level": "all", "chats": False, "usage_warn": False}
    pump(pet, 3)
    pet.notify = lambda msg: got.append(msg) if msg.get("source") == "chat" else None
    fake.i = 0
    pet.cfg = {"level": "all", "chats": True}
    pump(pet, 20, lambda: len(got) >= 2)
    pet.notify = logged
    kinds = [g.get("kind") for g in got]
    check("Chat watcher reports 'chat started' and 'chat done'", kinds == ["progress", "done"], str(kinds))

    # 4. dizzy: spinning three circles
    pet.spin_prev = pet.spin_ang = None; pet.spin_turn = 0.0; pet.dizzy_until = 0
    for i in range(3 * 36 + 5):
        a = i * 2 * math.pi / 36
        pet.track_spin(800 + 120 * math.cos(a), 500 + 120 * math.sin(a))
    check("Spinning three circles makes him dizzy", pet.dizzy_until > time.time())
    pet.spin_prev = pet.spin_ang = None; pet.spin_turn = 0.0; pet.dizzy_until = 0
    for i in range(200):
        pet.track_spin(300 + i * 5, 500 + (i % 2))
    check("Dragging in a straight line does not make him dizzy", pet.dizzy_until == 0)
    pet.dizzy_until = time.time() + 2
    try:
        pump(pet, 1)
        check("Dizzy animation draws without errors", True)
    except Exception as e:
        check("Dizzy animation draws without errors", False, repr(e))
    pet.dizzy_until = 0

    # 5. landing on a selection box
    m = pet.nearest_mon(pet.cx)
    pet.x = float((m.l + m.r) / 2 - bm.WT / 2)
    pet.y = float(m.t - bm.HT + 10); pet.vy = 0.0; pet.chute = False
    box_top = m.t + (m.b - m.t) // 2
    mouse["down"] = False; pump(pet, 0.1)
    mouse["pos"] = (int(pet.cx) - 200, box_top); mouse["down"] = True; pump(pet, 0.1)
    mouse["pos"] = (int(pet.cx) + 200, box_top + 150)
    seen = {"chute": False}
    def until():
        seen["chute"] |= pet.chute
        return pet.on_sel and not pet.airborne()
    ok = pump(pet, 20, until)
    check("Lands on top of the selection box", ok and abs((pet.y + bm.HT) - box_top) < 2,
          f"feet at {pet.y + bm.HT:.0f}, box at {box_top}")
    check("Parachute opened during the fall", seen["chute"])
    mouse["down"] = False
    ok = pump(pet, 30, lambda: not pet.on_sel and not pet.airborne())
    check("Falls further when the box is released, and lands on the taskbar",
          ok and abs(pet.y - pet.floor(pet.nearest_mon(pet.cx))) < 1)

    # 6. commands
    pet.cmd_home_screen(pet.mons[0])
    try:
        orig = tk.Menu.tk_popup; tk.Menu.tk_popup = lambda *a: None
        pet.show_commands(10, 10)
        tk.Menu.tk_popup = orig
        check("Command menu (with Notifications) builds without errors", True)
    except Exception as e:
        check("Command menu (with Notifications) builds without errors", False, repr(e))
    if len(pet.mons) > 1:
        pet.cmd_home_screen(pet.mons[1])
        ok = pump(pet, 60, lambda: pet.target_x is None and not pet.airborne())
        check("'Stay on screen 2': walks there", ok and pet.nearest_mon(pet.cx).l == pet.mons[1].l)
        left = False
        t0 = time.time()
        while time.time() - t0 < 12:
            pet.root.update(); time.sleep(0.01)
            if not pet.airborne() and pet.nearest_mon(pet.cx).l != pet.mons[1].l:
                left = True
        check("'Stay on screen 2': stays there", not left)
    pet.cmd_stay(True); x0 = pet.x; pump(pet, 5)
    check("'Stay here': does not move", abs(pet.x - x0) < 1)
    # 7. Christmas
    pet.cmd_stay(False)
    pet.cfg = {"chats": False, "xmas": "on"}
    pet.state, pet.timer = "idle", 9999
    check("Christmas on: hat in the pose", any(c[2] == bm.HAT_RED for c in bm.body_cells({"hat": True}, -1)))
    pet.cfg["xmas"] = "off"
    check("Christmas off: no Christmas tricks", not pet.is_xmas())
    pet.cfg["xmas"] = "on"
    try:
        orig = tk.Menu.tk_popup; tk.Menu.tk_popup = lambda *a: None
        pet.show_commands(10, 10); tk.Menu.tk_popup = orig
        check("Menu with Christmas and Christmas tricks builds without errors", True)
    except Exception as e:
        check("Menu with Christmas and Christmas tricks builds without errors", False, repr(e))
    pet.start_action("catch_snow")
    seen = {"flakes": 0}
    def flakes_seen():
        seen["flakes"] = max(seen["flakes"], len(pet.flakes))
        return pet.state != "action"
    pump(pet, 12, flakes_seen)
    check("Catching snowflakes: flakes fall and the trick ends", seen["flakes"] > 3 and pet.state != "action",
          f"max {seen['flakes']} flakes")
    # snowman 1: just stays (not alive)
    pet.snow_builds = 0
    pet.start_action("build_snowman")
    ok = pump(pet, 15, lambda: pet.snowman is not None and pet.snowman.phase == "idle")
    check("Snowman 1 is built and just stays", ok and not pet.snowman.alive)
    if pet.snowman: pet.snowman.destroy(); pet.snowman = None
    # snowman 3: comes alive, Bitsy watches, it melts and disappears
    pet.snow_builds = 2
    pet.start_action("build_snowman")
    phases, watch = [], {"seen": False}
    def life():
        if pet.snowman and (not phases or phases[-1] != pet.snowman.phase):
            phases.append(pet.snowman.phase)
        if pet.action == "watch_snowman" and pet.state == "action":
            watch["seen"] = True
        return pet.snowman is None and len(phases) > 1
    ok = pump(pet, 40, life)
    check("Every third snowman: build > magic > alive > melt > gone",
          ok and phases == ["build", "magic", "alive", "melt"], str(phases))
    check("Bitsy watches while the snowman is alive", watch["seen"])
    # interrupting: picking Bitsy up while building makes it melt
    pet.start_action("build_snowman")
    pump(pet, 2)
    pet.state = "walk"
    ok = pump(pet, 15, lambda: pet.snowman is None)
    check("Interrupted build: the half snowman melts away", ok)
    # 9. celebration and fireworks
    pet.cfg = {"chats": False, "level": "done", "celebrate": True, "xmas": "off", "newyear": "off"}
    pet.state, pet.timer = "idle", 9999
    pump(pet, 30, lambda: not pet.airborne())
    pet.notify({"kind": "done", "source": "code", "project": "demo", "text": "", "prompt": ""})
    seen = {"max": 0}
    def conf():
        seen["max"] = max(seen["max"], len(pet.confetti))
        return pet.state != "action"
    started = pet.state == "action" and pet.action == "celebrate"
    pump(pet, 10, conf)
    check("Confetti celebration when Claude is done", started and seen["max"] > 20, f"max {seen['max']} confetti")
    pet.cfg["celebrate"] = False
    pet.state, pet.timer = "idle", 9999
    pet.notify({"kind": "done", "source": "code", "project": "demo", "text": "", "prompt": ""})
    check("No celebration when that setting is off", not (pet.state == "action" and pet.action == "celebrate"))
    pet.cfg["newyear"] = "on"
    check("New Year on", pet.is_newyear())
    pet.state = "idle"
    pet.start_action("fireworks")
    st = {"launched": 0, "burst": 0}
    def fw():
        if pet.fireworks:
            st["launched"] = max(st["launched"], len(pet.fireworks.rockets))
            st["burst"] = max(st["burst"], sum(r["burst"] for r in pet.fireworks.rockets))
        return pet.fireworks is None and st["launched"] > 0
    ok = pump(pet, 20, fw)
    check("Fireworks: 3 rockets, burst and disappear", ok and st["launched"] == 3 and st["burst"] == 3, str(st))
    pet.cfg["newyear"] = "off"
    check("A random trick never picks the celebration by itself",
          all((pet.start_action(), pet.action != "celebrate")[1] for _ in range(60)))
    pet.state = "idle"

    # 10. sent away: only back when Claude needs you
    pet.cfg = {"chats": False, "level": "all"}
    pet.hidden = True; pet.root.withdraw()
    pet.notify({"kind": "progress", "source": "code", "project": "demo", "text": "", "prompt": "x"})
    pet.notify({"kind": "done", "source": "code", "project": "demo", "text": "", "prompt": ""})
    check("Sent away: stays away on 'started' and 'done'", pet.hidden)
    pet.notify({"kind": "need", "source": "code", "project": "demo", "text": "", "prompt": ""})
    check("Sent away: comes back when Claude needs you", not pet.hidden)
    pet.cfg = {"chats": False, "level": "onzin"}
    try:
        pet.notify({"kind": "done", "source": "code", "project": "demo", "text": "", "prompt": ""}); ok = True
    except Exception as e:
        ok = repr(e)
    check("Broken settings file does not break notifications", ok is True, "" if ok is True else ok)
    pump(pet, 30, lambda: not pet.airborne())
    # no redraw when nothing changes
    calls = {"n": 0}
    orig_delete = pet.c.delete
    pet.c.delete = lambda *a: (calls.__setitem__("n", calls["n"] + 1), orig_delete(*a))
    pet.home_l = None; pet.target_x = None; pet.follow = False; pet.stay = True
    pump(pet, 30, lambda: not pet.airborne())
    pet.state, pet.timer, pet.blink, pet.land_t = "idle", 9999, 0, 0
    pet.cfg = {"chats": False}
    import random as _r; _r.seed(1)
    sigs = []
    orig_draw = pet.draw
    def spy(pose):
        sig = repr(sorted(pose.items(), key=lambda kv: kv[0]))
        if not sigs or sigs[-1] != sig: sigs.append(sig)
        orig_draw(pose)
    pet.draw = spy
    pump(pet, 2)
    pet.draw = orig_draw
    check("Bitsy does not redraw while standing still", calls["n"] <= 3, f"redrawn {calls['n']} times in 2 s")
    pet.c.delete = orig_delete

    # 8. languages
    import translations as tmod
    for code, name in tmod.LANGUAGES:
        pet.cfg = {"chats": False, "xmas": "on", "lang": code}
        try:
            orig = tk.Menu.tk_popup; tk.Menu.tk_popup = lambda *a: None
            pet.show_commands(10, 10); tk.Menu.tk_popup = orig
            ok = True
        except Exception as e:
            ok = repr(e)
        check(f"Bitsy menu in {name}", ok is True, "" if ok is True else ok)
    pet.cfg = {"chats": False, "lang": "nl", "level": "all"}
    pet.messages.clear()
    if pet.bubble is not None:
        pet.bubble.destroy(); pet.bubble = None
    orig_say = pet.say; said = []
    pet.say = lambda t, x: said.append((t, x))
    pet.notify({"kind": "done", "source": "code", "project": "demo", "text": "", "prompt": ""})
    pet.notify({"kind": "progress", "source": "code", "project": "demo", "text": "", "prompt": "make something"})
    pet.cfg["lang"] = "zh"
    pet.notify({"kind": "need", "source": "code", "project": "demo", "text": "", "prompt": ""})
    pet.say = orig_say
    check("Notification in Dutch", said[:2] == [("Klaar · demo", "Ik ben klaar."), ("Bezig · demo", "Ik ga aan de slag: “make something”")], str(said[:2]))
    check("Notification in Chinese", said[2] == ("Claude · demo", "Claude 需要你。"), str(said[2]))
    check("Every language has every text", all(len(v) == 10 for v in tmod._T.values()))
    missing = [k for k, v in tmod._T.items() for i, t in enumerate(v) if k.count("{") != t.count("{")]
    check("Translations keep the {0} placeholders", not missing, str(missing[:3]))

    # ----- snip to Claude (no real screen, clipboard or Claude window touched) -----
    import snip, zlib, struct, tempfile
    shot = snip.Shot(10, 20, 4, 3, bytes(range(48)))
    part = shot.crop(11, 21, 13, 23)
    check("Snip: crop uses desktop coordinates", (part.x, part.y, part.w, part.h) == (11, 21, 2, 2)
          and part.bgra[:4] == shot.bgra[20:24], str((part.x, part.y, part.w, part.h)))
    check("Snip: crop is clamped to the screen", shot.crop(0, 0, 999, 999).w == 4)
    png = snip.to_png(shot)
    ln = struct.unpack(">I", png[33:37])[0]
    raw = zlib.decompress(png[41:41 + ln])
    check("Snip: PNG is valid", png[:8] == b"\x89PNG\r\n\x1a\n" and len(raw) == 3 * (1 + 4 * 3)
          and raw[1:4] == bytes([2, 1, 0]))                       # BGRA -> RGB
    dib = snip.to_dib(shot)
    check("Snip: clipboard bitmap is bottom-up", len(dib) == 40 + 48 and dib[40:56] == shot.bgra[32:48])
    check("Snip: dimmed preview is darker", shot.ppm(0.5).split(b"\n", 1)[1][2] == shot.rgb()[2] // 2)
    pet.cfg.update(snip_paste=False, snip_save=True, lang="en")
    said.clear()
    pet.say = lambda t, x: said.append((t, x))
    real = (snip.set_clipboard, snip.save_png)
    saved = []
    snip.set_clipboard = lambda s, p=None, owner=None: True
    snip.save_png = lambda p, folder=None: saved.append(len(p)) or os.path.join(tempfile.gettempdir(), "x.png")
    pet.snipping = True
    pet._snip_done(shot, (11, 21, 13, 23))
    check("Snip: copied, saved and Bitsy tells you", not pet.snipping and saved and said
          and said[-1][1].startswith("Copied."), str(said[-1:]))
    said.clear()
    pet._snip_done(shot, None)
    check("Snip: Esc cancels quietly", not said)
    snip.set_clipboard, snip.save_png = real

    # ----- v1.5: question after snipping (no real keys or clipboard) -----
    calls = []
    real2 = (snip.paste_into_claude, snip.claude_in_front, snip.set_clipboard_text, snip.press, snip.set_clipboard)
    snip.paste_into_claude = lambda: calls.append("img") or True
    snip.claude_in_front = lambda: True
    snip.set_clipboard_text = lambda t, owner=None: calls.append("text:" + t) or True
    snip.press = lambda *k: calls.append(k)
    snip.set_clipboard = lambda s, p=None, owner=None: calls.append("img-back") or True
    said.clear()
    pet.cfg["snip_send"] = True
    pet._snip_paste(part, png, "What is wrong here?")
    t_end = time.time() + 3
    while time.time() < t_end and "img-back" not in calls:
        pet.root.update(); time.sleep(0.02)
    check("Snip + question: picture, then question, then Enter",
          calls == ["img", "text:What is wrong here?", (0x11, 0x56), (0x0D,), "img-back"], str(calls))
    check("Snip + question: Bitsy says it was sent", said and said[-1][1] == "Sent to Claude.", str(said[-1:]))
    calls.clear(); said.clear()
    pet._snip_paste(part, png, None)
    check("Snip without question: only the picture", calls == ["img"] and "Type your question" in said[-1][1])
    boxed = []
    box = snip.AskBox(pet.root, 400, 300, "Q", "hint", boxed.append)
    keys = set(box.e.bind())
    box.e.insert(0, "  hello  ")
    box.finish(box.e.get().strip())
    box = snip.AskBox(pet.root, 400, 300, "Q", "hint", boxed.append)
    box.finish(None)
    check("Question box: Enter and Esc are bound", {"<Key-Return>", "<Key-Escape>"} <= keys, str(keys))
    check("Question box: gives the text, or None for picture only", boxed == ["hello", None], str(boxed))
    (snip.paste_into_claude, snip.claude_in_front, snip.set_clipboard_text, snip.press, snip.set_clipboard) = real2

    check("Claude window: title follows the chat", snip.is_claude_title("Pixhawk drone motor control \u2013 Claude")
          and snip.is_claude_title("Claude") and not snip.is_claude_title("ClaudePulse - File Explorer")
          and not snip.is_claude_title("Claude docs - Google Chrome"))

    # ----- v1.5: usage limit warning -----
    said.clear()
    pet.hidden = False
    pet.usage_warned = set()
    pet.cfg["usage_warn"] = True
    pet.check_usage("Usage: 27% of 5-hour limit, Resets at 5:40 PM")
    n0 = len(said)
    pet.check_usage("Usage: 83% of 5-hour limit, Resets at 5:40 PM")
    pet.check_usage("Usage: 85% of 5-hour limit, Resets at 5:40 PM")
    pet.check_usage("Usage: 96% of 5-hour limit, Resets at 5:40 PM")
    pet.check_usage("Usage: 97% of 5-hour limit, Resets at 5:40 PM")
    pet.check_usage("Usage: 81% of 5-hour limit, Resets at 10:40 PM")     # next period
    check("Usage: no warning below 80%", n0 == 0)
    check("Usage: warns once at 80%, once at 95%, again next period",
          [x[1] for x in said] == ["You've used 83% of your limit. It resets at 5:40 PM.",
                                   "You've used 96% of your limit. It resets at 5:40 PM.",
                                   "You've used 81% of your limit. It resets at 10:40 PM."], str(said))

    # ----- v1.5: while you were away -----
    import tempfile as _tf
    log = os.path.join(_tf.mkdtemp(), "events.jsonl")
    now = time.time()
    with open(log, "w", encoding="utf-8") as f:
        for t, k, p in ((now - 9000, "done", "old"), (now - 3000, "done", "bitsy"), (now - 2500, "done", "bitsy"),
                        (now - 2000, "done", "pulse"), (now - 1000, "need", "lipo")):
            f.write(json.dumps({"t": t, "kind": k, "project": p}) + "\n")
    bm.EVENTS = log
    said.clear()
    pet.cfg["away_summary"] = True
    pet.away_summary(now - 4000)
    check("Away: summary of what Claude did", said and said[-1] == ("While you were away",
          "Claude finished 3 task(s): bitsy ×2, pulse. Waiting for you: lipo."), str(said[-1:]))
    said.clear()
    pet.away_summary(now - 10)
    check("Away: nothing new = no bubble", not said)
    said.clear()
    pet.away = True
    pet.notify({"kind": "done", "source": "code", "project": "x", "text": ""})
    check("Away: 'done' waits for the summary", not said)
    pet.notify({"kind": "need", "source": "code", "project": "x", "text": ""})
    check("Away: 'needs you' still shows right away", len(said) == 1)
    pet.away = False
    # notify.py writes the log without prompts or Claude's text
    nlog = os.path.join(_tf.mkdtemp(), "notify.py")
    import shutil
    shutil.copy(os.path.join(ROOT, "notify.py"), nlog)
    subprocess.run([sys.executable, nlog, "stop"], input=json.dumps(
        {"cwd": "C:\\proj\\demo", "last_assistant_message": "secret text"}).encode(), timeout=20)
    lines = open(os.path.join(os.path.dirname(nlog), "events.jsonl"), encoding="utf-8").read().splitlines()
    rec = json.loads(lines[-1])
    check("notify.py logs only time, kind and project", set(rec) == {"t", "kind", "project"}
          and rec["kind"] == "done" and rec["project"] == "demo" and "secret" not in lines[-1], str(rec))
    pet.say = orig_say
    pet.cfg = {"chats": False}          # stop Bitsy's chat watcher
    pet.root.destroy()


class TB(bm.Pet):
    def __init__(self, srv):
        APP.append(self); super().__init__(srv)


tk.Tk.mainloop = lambda self: bitsy_tests(self)
try:
    TB(server())
except tk.TclError:
    pass


ok = sum(1 for r in results if r[1])
for name, good, info in results:
    print(("OK   " if good else "FAIL ") + name + (f"  ({info})" if info else ""))
print(f"\n{ok}/{len(results)} passed")
sys.exit(0 if ok == len(results) else 1)
