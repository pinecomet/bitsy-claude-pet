"""Snip to Claude: select part of the screen and hand the picture to Claude.

Everything uses the Python standard library (ctypes + tkinter + zlib):
  - capture()        grabs the whole virtual desktop (all monitors) via GDI
  - Overlay          a full-desktop window where you drag a rectangle
  - to_png()         encodes the crop as PNG (for the saved file)
  - set_clipboard()  puts the image on the clipboard (CF_DIB + "PNG")
  - paste_into_claude()  brings the Claude app to the front and presses Ctrl+V
Windows only.
"""
import ctypes
import os
import struct
import time
import tkinter as tk
import zlib
from ctypes import wintypes

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
kernel32 = ctypes.windll.kernel32

# 64-bit safe signatures
for fn, res, args in (
    (user32.GetDC, wintypes.HDC, [wintypes.HWND]),
    (user32.ReleaseDC, ctypes.c_int, [wintypes.HWND, wintypes.HDC]),
    (gdi32.CreateCompatibleDC, wintypes.HDC, [wintypes.HDC]),
    (gdi32.CreateCompatibleBitmap, wintypes.HBITMAP, [wintypes.HDC, ctypes.c_int, ctypes.c_int]),
    (gdi32.SelectObject, wintypes.HGDIOBJ, [wintypes.HDC, wintypes.HGDIOBJ]),
    (gdi32.BitBlt, wintypes.BOOL, [wintypes.HDC, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                                   wintypes.HDC, ctypes.c_int, ctypes.c_int, wintypes.DWORD]),
    (gdi32.GetDIBits, ctypes.c_int, [wintypes.HDC, wintypes.HBITMAP, wintypes.UINT, wintypes.UINT,
                                     ctypes.c_void_p, ctypes.c_void_p, wintypes.UINT]),
    (gdi32.DeleteObject, wintypes.BOOL, [wintypes.HGDIOBJ]),
    (gdi32.DeleteDC, wintypes.BOOL, [wintypes.HDC]),
    (kernel32.GlobalAlloc, ctypes.c_void_p, [wintypes.UINT, ctypes.c_size_t]),
    (kernel32.GlobalLock, ctypes.c_void_p, [ctypes.c_void_p]),
    (kernel32.GlobalUnlock, wintypes.BOOL, [ctypes.c_void_p]),
    (kernel32.GlobalFree, ctypes.c_void_p, [ctypes.c_void_p]),
    (user32.OpenClipboard, wintypes.BOOL, [wintypes.HWND]),
    (user32.EmptyClipboard, wintypes.BOOL, []),
    (user32.SetClipboardData, ctypes.c_void_p, [wintypes.UINT, ctypes.c_void_p]),
    (user32.CloseClipboard, wintypes.BOOL, []),
    (user32.RegisterClipboardFormatW, wintypes.UINT, [wintypes.LPCWSTR]),
    (user32.FindWindowW, wintypes.HWND, [wintypes.LPCWSTR, wintypes.LPCWSTR]),
):
    fn.restype, fn.argtypes = res, args

SRCCOPY, CAPTUREBLT = 0x00CC0020, 0x40000000
CF_DIB = 8
GMEM_MOVEABLE = 0x0002


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [("biSize", wintypes.DWORD), ("biWidth", ctypes.c_long), ("biHeight", ctypes.c_long),
                ("biPlanes", wintypes.WORD), ("biBitCount", wintypes.WORD),
                ("biCompression", wintypes.DWORD), ("biSizeImage", wintypes.DWORD),
                ("biXPelsPerMeter", ctypes.c_long), ("biYPelsPerMeter", ctypes.c_long),
                ("biClrUsed", wintypes.DWORD), ("biClrImportant", wintypes.DWORD)]


class Shot:
    """A screenshot: top-down BGRA bytes with its position on the virtual desktop."""
    def __init__(self, x, y, w, h, bgra):
        self.x, self.y, self.w, self.h, self.bgra = x, y, w, h, bgra

    def crop(self, l, t, r, b):
        """Crop in desktop coordinates (clamped). Returns a new Shot."""
        l, r = max(l, self.x), min(r, self.x + self.w)
        t, b = max(t, self.y), min(b, self.y + self.h)
        w, h = max(0, r - l), max(0, b - t)
        stride, x0 = self.w * 4, (l - self.x) * 4
        rows = [self.bgra[(t - self.y + k) * stride + x0:(t - self.y + k) * stride + x0 + w * 4]
                for k in range(h)]
        return Shot(l, t, w, h, b"".join(rows))

    def rgb(self):
        """Top-down RGB bytes (fast: slicing runs in C)."""
        n = self.w * self.h
        out = bytearray(n * 3)
        out[0::3] = self.bgra[2::4]
        out[1::3] = self.bgra[1::4]
        out[2::3] = self.bgra[0::4]
        return bytes(out)

    def ppm(self, dim=1.0):
        """PPM data that tk.PhotoImage can show directly (dim < 1 darkens it)."""
        rgb = self.rgb()
        if dim < 1.0:
            rgb = rgb.translate(bytes(int(v * dim) for v in range(256)))
        return b"P6 %d %d 255\n" % (self.w, self.h) + rgb


def virtual_desktop():
    """(x, y, w, h) of all monitors together, in physical pixels."""
    return (user32.GetSystemMetrics(76), user32.GetSystemMetrics(77),
            user32.GetSystemMetrics(78), user32.GetSystemMetrics(79))


def capture(rect=None):
    """Grabs the screen (default: every monitor) as a Shot."""
    x, y, w, h = rect or virtual_desktop()
    sdc = user32.GetDC(None)
    mdc = gdi32.CreateCompatibleDC(sdc)
    bmp = gdi32.CreateCompatibleBitmap(sdc, w, h)
    old = gdi32.SelectObject(mdc, bmp)
    try:
        gdi32.BitBlt(mdc, 0, 0, w, h, sdc, x, y, SRCCOPY | CAPTUREBLT)
        bi = BITMAPINFOHEADER()
        bi.biSize, bi.biWidth, bi.biHeight = ctypes.sizeof(bi), w, -h   # negative = top-down
        bi.biPlanes, bi.biBitCount, bi.biCompression = 1, 32, 0
        buf = ctypes.create_string_buffer(w * h * 4)
        gdi32.GetDIBits(mdc, bmp, 0, h, buf, ctypes.byref(bi), 0)
        return Shot(x, y, w, h, buf.raw)
    finally:
        gdi32.SelectObject(mdc, old)
        gdi32.DeleteObject(bmp)
        gdi32.DeleteDC(mdc)
        user32.ReleaseDC(None, sdc)


def to_png(shot, level=6):
    """PNG file bytes (RGB, 8 bit) using only zlib."""
    rgb, stride = shot.rgb(), shot.w * 3
    raw = b"".join(b"\x00" + rgb[k * stride:(k + 1) * stride] for k in range(shot.h))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", shot.w, shot.h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, level)) + chunk(b"IEND", b""))


def to_dib(shot):
    """CF_DIB clipboard data: BITMAPINFOHEADER + bottom-up 32-bit rows."""
    bi = BITMAPINFOHEADER()
    bi.biSize, bi.biWidth, bi.biHeight = ctypes.sizeof(bi), shot.w, shot.h
    bi.biPlanes, bi.biBitCount, bi.biCompression = 1, 32, 0
    bi.biSizeImage = shot.w * shot.h * 4
    stride = shot.w * 4
    rows = [shot.bgra[k * stride:(k + 1) * stride] for k in range(shot.h - 1, -1, -1)]
    return bytes(bi) + b"".join(rows)


def _global(data):
    h = kernel32.GlobalAlloc(GMEM_MOVEABLE, len(data))
    if not h:
        raise OSError("GlobalAlloc failed")
    p = kernel32.GlobalLock(h)
    ctypes.memmove(p, data, len(data))
    kernel32.GlobalUnlock(h)
    return h


def set_clipboard(shot, png=None, owner=None):
    """Puts the picture on the clipboard as CF_DIB and as "PNG" (what browsers/Electron prefer)."""
    for _ in range(10):                       # another app may hold the clipboard for a moment
        if user32.OpenClipboard(owner):
            break
        time.sleep(0.05)
    else:
        return False
    try:
        user32.EmptyClipboard()
        for fmt, data in ((CF_DIB, to_dib(shot)),
                          (user32.RegisterClipboardFormatW("PNG"), png or to_png(shot))):
            h = _global(data)
            if not user32.SetClipboardData(fmt, h):
                kernel32.GlobalFree(h)
        return True
    finally:
        user32.CloseClipboard()


def set_clipboard_text(text, owner=None):
    """Puts plain text (CF_UNICODETEXT) on the clipboard."""
    for _ in range(10):
        if user32.OpenClipboard(owner):
            break
        time.sleep(0.05)
    else:
        return False
    try:
        user32.EmptyClipboard()
        h = _global((text + "\0").encode("utf-16-le"))
        if not user32.SetClipboardData(13, h):        # CF_UNICODETEXT
            kernel32.GlobalFree(h)
            return False
        return True
    finally:
        user32.CloseClipboard()


def press(*vks):
    """Presses a key combination, e.g. press(0x11, 0x56) = Ctrl+V; press(0x0D) = Enter."""
    for vk in vks:
        user32.keybd_event(vk, 0, 0, 0)
    for vk in reversed(vks):
        user32.keybd_event(vk, 0, 2, 0)


def claude_in_front():
    hwnd = claude_window()
    return bool(hwnd) and user32.GetForegroundWindow() == hwnd


class AskBox:
    """Small box after snipping: type a question for Claude.
    Enter = done(text), Esc = done(None)."""
    BORDER, INK, SUB = "#D97757", "#1B1B1B", "#8A8A8A"

    def __init__(self, root, x, y, title, hint, done):
        self.done = done
        self.w = tk.Toplevel(root)
        self.w.overrideredirect(True)
        self.w.attributes("-topmost", True)
        f = tk.Frame(self.w, bg="white", highlightthickness=2, highlightbackground=self.BORDER,
                     highlightcolor=self.BORDER, padx=10, pady=8)
        f.pack()
        tk.Label(f, text=title, bg="white", fg=self.BORDER, font=("Segoe UI", 9, "bold"),
                 anchor="w").pack(fill="x")
        self.e = tk.Entry(f, width=46, font=("Segoe UI", 11), relief="flat", bg="#F5F3EF",
                          fg=self.INK, insertbackground=self.INK)
        self.e.pack(fill="x", pady=(4, 4), ipady=5)
        tk.Label(f, text=hint, bg="white", fg=self.SUB, font=("Segoe UI", 8),
                 anchor="w").pack(fill="x")
        self.e.bind("<Return>", lambda e: self.finish(self.e.get().strip()))
        self.e.bind("<Escape>", lambda e: self.finish(None))
        self.w.update_idletasks()
        ww, wh = self.w.winfo_reqwidth(), self.w.winfo_reqheight()
        ml, mt, mr, mb = monitor_rect_at(int(x), int(y))
        x = max(ml + 8, min(int(x) - ww // 2, mr - ww - 8))
        y = max(mt + 8, min(int(y), mb - wh - 60))
        self.w.geometry("+%d+%d" % (x, y))
        self.w.after(30, self.grab_focus)

    def grab_focus(self):
        hwnd = user32.GetAncestor(self.w.winfo_id(), 2)
        user32.keybd_event(0x12, 0, 0, 0)               # tap Alt: Windows then allows the switch
        user32.SetForegroundWindow(hwnd)
        user32.keybd_event(0x12, 0, 2, 0)
        self.w.focus_force()
        self.e.focus_set()

    def finish(self, text):
        try:
            self.w.destroy()
        except tk.TclError:
            pass
        self.done(text)


def is_claude_title(title):
    """The Claude app's window is called 'Claude' or '<chat title> - Claude'."""
    t = (title or "").strip()
    return t == "Claude" or any(t.endswith(sep + "Claude") for sep in (" - ", " – ", " — "))


def _exe_name(pid):
    h = kernel32.OpenProcess(0x1000, False, pid)          # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return ""
    try:
        buf = ctypes.create_unicode_buffer(520)
        n = wintypes.DWORD(520)
        if kernel32.QueryFullProcessImageNameW(h, 0, buf, ctypes.byref(n)):
            return os.path.basename(buf.value).lower()
        return ""
    finally:
        kernel32.CloseHandle(h)


kernel32.OpenProcess.restype = wintypes.HANDLE
kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
kernel32.QueryFullProcessImageNameW.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR,
                                                ctypes.POINTER(wintypes.DWORD)]
kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
_EnumProc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)


def claude_window():
    """Handle of the Claude desktop app's main window, or 0. Its title changes with the open
    chat, so we look for a Chrome_WidgetWin_1 window titled '... - Claude' owned by claude.exe."""
    found = []

    def cb(h, _):
        if not user32.IsWindowVisible(h):
            return True
        cls = ctypes.create_unicode_buffer(64)
        user32.GetClassNameW(h, cls, 64)
        if cls.value != "Chrome_WidgetWin_1":
            return True
        title = ctypes.create_unicode_buffer(512)
        user32.GetWindowTextW(h, title, 512)
        if is_claude_title(title.value):
            pid = wintypes.DWORD()
            user32.GetWindowThreadProcessId(h, ctypes.byref(pid))
            if _exe_name(pid.value) == "claude.exe":
                found.append(h)
        return True
    user32.EnumWindows(_EnumProc(cb), 0)
    return found[0] if found else 0


def focus_composer(hwnd):
    """Puts the cursor in Claude's message box ('Write your prompt to Claude'), so the paste
    lands there and not somewhere else in the window. Needs the optional uiautomation package;
    without it we rely on the box already having focus. Returns True if it was focused."""
    try:
        import uiautomation as auto
    except Exception:
        return False
    try:
        with auto.UIAutomationInitializerInThread():
            w = auto.ControlFromHandle(hwnd)
            ui = auto.uiautomation._AutomationClient.instance().IUIAutomation
            found = w.Element.FindAll(4, ui.CreatePropertyCondition(30003, 50004))   # edit controls
            best = None
            for i in range(found.Length):
                el = found.GetElement(i)
                r = el.CurrentBoundingRectangle
                if "ProseMirror" in (el.CurrentClassName or "") and r.right > r.left:
                    if best is None or r.bottom > best[1]:
                        best = (el, r.bottom)            # the lowest one is the message box
            if best is None:
                return False
            best[0].SetFocus()
            return True
    except Exception:
        return False


def paste_into_claude():
    """Brings the Claude desktop app forward, puts the cursor in its message box and presses
    Ctrl+V. False if Claude isn't open or would not come to the front."""
    hwnd = claude_window()
    if not hwnd:
        return False
    if user32.IsIconic(hwnd):
        user32.ShowWindow(hwnd, 9)            # SW_RESTORE
    user32.keybd_event(0x12, 0, 0, 0)         # tap Alt: Windows then allows the switch
    user32.SetForegroundWindow(hwnd)
    user32.keybd_event(0x12, 0, 2, 0)
    time.sleep(0.25)
    if user32.GetForegroundWindow() != hwnd:
        return False
    focus_composer(hwnd)
    time.sleep(0.1)
    press(0x11, 0x56)                         # Ctrl+V
    return True


def save_png(png, folder=None):
    folder = folder or os.path.join(os.path.expanduser("~"), "Pictures", "Bitsy snips")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, time.strftime("snip-%Y-%m-%d-%H%M%S.png"))
    with open(path, "wb") as f:
        f.write(png)
    return path


def monitor_rect_at(x, y):
    """(l, t, r, b) of the monitor under a point."""
    class MONITORINFO(ctypes.Structure):
        _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", wintypes.RECT),
                    ("rcWork", wintypes.RECT), ("dwFlags", wintypes.DWORD)]
    user32.MonitorFromPoint.restype = wintypes.HMONITOR
    user32.MonitorFromPoint.argtypes = [wintypes.POINT, wintypes.DWORD]
    h = user32.MonitorFromPoint(wintypes.POINT(x, y), 2)
    mi = MONITORINFO()
    mi.cbSize = ctypes.sizeof(mi)
    user32.GetMonitorInfoW(h, ctypes.byref(mi))
    r = mi.rcMonitor
    return r.left, r.top, r.right, r.bottom


class Overlay:
    """Full-desktop window over a frozen screenshot. Drag to select; click = whole monitor;
    Esc or right-click = cancel. Calls done(rect) with (l, t, r, b) or None."""
    ACCENT = "#D97757"

    def __init__(self, root, shot, done, hint=""):
        self.shot, self.done = shot, done
        self.w = tk.Toplevel(root)
        self.w.overrideredirect(True)
        self.w.attributes("-topmost", True)
        self.w.geometry("%dx%d%+d%+d" % (shot.w, shot.h, shot.x, shot.y))
        self.c = tk.Canvas(self.w, width=shot.w, height=shot.h, highlightthickness=0, bd=0,
                           cursor="crosshair", bg="black")
        self.c.pack()
        # dimmed screen as background; the selection shows the bright original on top
        self.img = tk.PhotoImage(data=shot.ppm(), format="ppm")
        self.dim = tk.PhotoImage(data=shot.ppm(0.45), format="ppm")
        self.c.create_image(0, 0, image=self.dim, anchor="nw")
        self.sel_img = tk.PhotoImage(width=1, height=1)
        self.sel_item = self.c.create_image(0, 0, image=self.sel_img, anchor="nw", state="hidden")
        self.box = self.c.create_rectangle(0, 0, 0, 0, outline=self.ACCENT, width=2)
        self.label = self.c.create_text(0, 0, text="", fill="white", anchor="sw",
                                        font=("Segoe UI", 10, "bold"))
        self.hint = self.c.create_text(0, 0, text=hint, fill="white", font=("Segoe UI", 12))
        self.start = None
        self.set_sel(None)
        mx, my = self.w.winfo_pointerxy()
        ml, mt, mr, mb = monitor_rect_at(mx, my)
        self.c.coords(self.hint, (ml + mr) / 2 - shot.x, mt - shot.y + 60)
        self.c.bind("<ButtonPress-1>", self.on_down)
        self.c.bind("<B1-Motion>", self.on_move)
        self.c.bind("<ButtonRelease-1>", self.on_up)
        self.c.bind("<Button-3>", lambda e: self.finish(None))
        self.w.bind("<Escape>", lambda e: self.finish(None))
        self.w.bind("<Return>", lambda e: self.finish(monitor_rect_at(*self.w.winfo_pointerxy())))
        self.w.focus_force()
        self.c.focus_set()

    def set_sel(self, rect):
        if rect is None:
            l = t = r = b = 0
            self.c.itemconfigure(self.sel_item, state="hidden")
        else:
            l, t, r, b = (int(round(v)) for v in rect)
            if r > l and b > t:
                self.sel_img.configure(width=r - l, height=b - t)
                self.sel_img.tk.call(self.sel_img, "copy", self.img, "-from", l, t, r, b, "-to", 0, 0)
                self.c.coords(self.sel_item, l, t)
                self.c.itemconfigure(self.sel_item, state="normal")
        self.c.coords(self.box, l, t, r, b)
        self.c.itemconfigure(self.box, state="normal" if rect else "hidden")
        self.c.itemconfigure(self.label, text="%d × %d" % (r - l, b - t) if rect else "")
        self.c.coords(self.label, l + 2, t - 4 if t > 20 else b + 18)

    def on_down(self, e):
        self.start = (e.x, e.y)
        self.c.itemconfigure(self.hint, state="hidden")

    def on_move(self, e):
        if self.start:
            x0, y0 = self.start
            self.set_sel((min(x0, e.x), min(y0, e.y), max(x0, e.x), max(y0, e.y)))

    def on_up(self, e):
        if not self.start:
            return
        x0, y0 = self.start
        l, t, r, b = min(x0, e.x), min(y0, e.y), max(x0, e.x), max(y0, e.y)
        ox, oy = self.shot.x, self.shot.y
        if r - l < 6 and b - t < 6:              # a click: the whole monitor under the cursor
            self.finish(monitor_rect_at(e.x + ox, e.y + oy))
        else:
            self.finish((l + ox, t + oy, r + ox, b + oy))

    def finish(self, rect):
        try:
            self.w.destroy()
        except tk.TclError:
            pass
        self.done(rect)
