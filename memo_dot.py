"""Nhãn nổi khi ghi âm: bấm = tạm dừng/tiếp tục, bấm đúp = mở app, giữ và kéo = di chuyển."""
import sys, threading, tkinter as tk
from PIL import Image, ImageDraw, ImageFont

def picture(paused, sec, scale):
    """Vẽ lớn gấp 4 rồi thu nhỏ để viền mịn."""
    w, h, k = int(116 * scale), int(36 * scale), 4 * scale
    im = Image.new("RGBA", (w * 4, h * 4), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * 4 - 1, h * 4 - 1), h * 2, fill=(24, 30, 44, 245))
    color = (245, 165, 36, 255) if paused else (229, 72, 77, 255)
    d.ellipse((7 * k, 7 * k, 29 * k, 29 * k), fill=color)
    for x in ((14, 20) if paused else ()): d.rectangle((x * k, 13 * k, (x + 3) * k, 23 * k), fill="white")
    try: font = ImageFont.truetype("segoeuib.ttf", int(15 * k))
    except OSError: font = ImageFont.load_default(int(15 * k))
    d.text((72 * k, 18 * k), f"{sec // 3600}:{sec % 3600 // 60:02}:{sec % 60:02}", fill="white", font=font, anchor="mm")
    return im.resize((w, h), Image.LANCZOS)

def show(hwnd, im):
    """Đưa ảnh có độ trong suốt từng điểm lên cửa sổ Windows."""
    import ctypes as c
    from ctypes import wintypes as t
    u, g = c.windll.user32, c.windll.gdi32
    u.GetDC.restype = g.CreateCompatibleDC.restype = g.CreateDIBSection.restype = g.SelectObject.restype = t.HANDLE
    g.CreateCompatibleDC.argtypes = [t.HANDLE]; g.SelectObject.argtypes = [t.HANDLE, t.HANDLE]
    g.CreateDIBSection.argtypes = [t.HANDLE, c.c_void_p, t.UINT, c.c_void_p, t.HANDLE, t.DWORD]
    g.DeleteObject.argtypes = g.DeleteDC.argtypes = [t.HANDLE]; u.ReleaseDC.argtypes = [t.HWND, t.HANDLE]
    u.UpdateLayeredWindow.argtypes = [t.HWND, t.HANDLE, c.c_void_p, c.c_void_p, t.HANDLE, c.c_void_p, t.DWORD, c.c_void_p, t.DWORD]
    class Header(c.Structure):
        _fields_ = [("size", t.DWORD), ("w", t.LONG), ("h", t.LONG), ("planes", t.WORD), ("bits", t.WORD), ("rest", t.DWORD * 6)]
    w, h = im.size
    data = im.convert("RGBa").tobytes("raw", "BGRa")
    screen = u.GetDC(None); mem = g.CreateCompatibleDC(screen); bits = c.c_void_p()
    bmp = g.CreateDIBSection(screen, c.byref(Header(40, w, -h, 1, 32)), 0, c.byref(bits), None, 0)
    c.memmove(bits, data, len(data)); old = g.SelectObject(mem, bmp)
    size, zero, blend = t.SIZE(w, h), t.POINT(0, 0), (c.c_ubyte * 4)(0, 0, 255, 1)
    u.UpdateLayeredWindow(hwnd, screen, None, c.byref(size), mem, c.byref(zero), 0, blend, 2)
    g.SelectObject(mem, old); g.DeleteObject(bmp); g.DeleteDC(mem); u.ReleaseDC(None, screen)

def run_dot():
    win, scale = sys.platform == "win32", 1.0
    if win:
        import ctypes
        ctypes.windll.user32.SetProcessDPIAware(); scale = ctypes.windll.user32.GetDpiForSystem() / 96
    r = tk.Tk(); r.overrideredirect(True); r.attributes("-topmost", True)
    w, h = int(116 * scale), int(36 * scale)
    r.geometry(f"{w}x{h}+{r.winfo_screenwidth() - w - 16}+{int(60 * scale)}"); r.config(cursor="hand2")
    r.update_idletasks()
    if win:
        hwnd = int(r.wm_frame(), 16); u = ctypes.windll.user32
        u.SetWindowLongW(hwnd, -20, u.GetWindowLongW(hwnd, -20) | 0x80000 | 0x80)
    def draw(paused=False, sec=0):
        if win: show(hwnd, picture(paused, sec, scale))
    state = {"wait": None, "moved": False, "at": (0, 0)}
    def send(m): print(m, flush=True)
    def press(e): state.update(moved=False, at=(e.x_root - r.winfo_x(), e.y_root - r.winfo_y()), from_=(e.x_root, e.y_root))
    def drag(e):
        if abs(e.x_root - state["from_"][0]) + abs(e.y_root - state["from_"][1]) > 5: state["moved"] = True
        if state["moved"]: r.geometry(f"+{e.x_root - state['at'][0]}+{e.y_root - state['at'][1]}")
    def release(e):
        if state["moved"]: return
        if state["wait"]:
            r.after_cancel(state["wait"]); state["wait"] = None; send("open")
        else:
            state["wait"] = r.after(300, lambda: (state.update(wait=None), send("toggle")))
    r.bind("<ButtonPress-1>", press); r.bind("<B1-Motion>", drag); r.bind("<ButtonRelease-1>", release)
    def listen():
        for line in sys.stdin:
            p, sec = line.split(); r.after(0, draw, p == "1", int(sec))
    threading.Thread(target=listen, daemon=True).start()
    def top(): r.attributes("-topmost", True); r.after(1500, top)
    draw(); top(); r.mainloop()

if __name__ == "__main__": run_dot()
