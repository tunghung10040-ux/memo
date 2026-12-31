import runpy, sys
if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] in ("--worker", "--diar", "--dot"):
    # tiến trình phụ của bản đóng gói
    name = {"--worker": "memo_worker", "--diar": "memo_diar_worker", "--dot": "memo_dot"}[sys.argv.pop(1)]
    runpy.run_module(name, run_name="__main__")
    sys.exit()
import json, os, shutil, subprocess, sys, threading, time
from webview.dom import DOMEventHandler
from pathlib import Path
import av, webview
import memo_pause, memo_update, memo_feedback, memo_model
from memo_paths import DATA, command
from docx import Document
import memo_core as core

class Api:
    def __init__(self): self._rec, self._win, self._draft = core.Recorder(), None, ""; self._job, self._dot, self._cancelled = None, None, False; self._images = {"bug": [], "feature": []}
    def rec_start(self): self._rec.start()
    def level(self):
        r = self._rec
        return [r.rms, r.paused, r.frames / core.SR]
    def rec_pause(self):
        self._rec.paused = not self._rec.paused
        self._paint()
        return self._rec.paused
    def _paint(self):
        dot = self._dot
        if dot and dot.poll() is None:
            try: dot.stdin.write(f"{int(self._rec.paused)} {self._rec.frames // core.SR}\n"); dot.stdin.flush()
            except OSError: pass
    def _tick(self, dot):
        while self._dot is dot and dot.poll() is None:
            self._paint(); time.sleep(0.5)
    def _close_dot(self):
        if self._dot: self._dot.kill(); self._dot = None
    def _minimized(self):
        if not self._rec.stream: return  # không ghi âm thì thu nhỏ như thường
        self._win.hide()
        cmd = command("dot")
        self._dot = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
                                     creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        threading.Thread(target=self._tick, args=(self._dot,), daemon=True).start()
        threading.Thread(target=self._listen, args=(self._dot,), daemon=True).start()
    def _listen(self, dot):
        for line in dot.stdout:
            if line.strip() == "toggle": self.rec_pause()
            else: break
        self._close_dot(); self._win.show(); self._win.restore()
    def job_pause(self, on):
        memo_pause.FLAG.touch() if on else memo_pause.FLAG.unlink(missing_ok=True)
    def model_present(self): return memo_model.present()
    def model_state(self): return memo_model.state
    def model_download(self): memo_model.start()
    def model_pick(self):
        r = self._win.create_file_dialog(webview.OPEN_DIALOG, file_types=("Whisper model (*.bin)",))
        if not r: return False
        if Path(r[0]).name not in core.MODELS:
            memo_model.state.update(status="error", error="Cần file " + " hoặc ".join(core.MODELS)); return True
        memo_model.start(r[0]); return True
    def terms_load(self):
        try: return json.loads((DATA / "terms.json").read_text(encoding="utf-8"))
        except (OSError, ValueError): return {}
    def terms_save(self, terms): (DATA / "terms.json").write_text(json.dumps(terms, ensure_ascii=False), encoding="utf-8")
    def app_version(self): return memo_update.VERSION
    def update_state(self): return memo_update.state
    def update_check(self): return memo_update.check(manual=True)
    def update_download(self):
        memo_update.download(); return memo_update.state
    def pick_images(self, kind):
        r = self._win.create_file_dialog(webview.OPEN_DIALOG, allow_multiple=True, file_types=("Images (*.png;*.jpg;*.jpeg;*.webp;*.bmp)",))
        self._images[kind] = list(r or [])[:3]
        return [Path(p).name for p in self._images[kind]]
    def drop_images(self): self._images = {"bug": [], "feature": []}
    def feedback(self, form):
        r = memo_feedback.send(form, self._images["bug"], self._images["feature"])
        if r["ok"]: self.drop_images()
        return r
    def job_cancel(self):
        p = self._job
        if p and p.poll() is None:
            self._cancelled = True
            if sys.platform == "win32":  # tắt cả cây: xử lý, phân biệt giọng, whisper-server
                subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], creationflags=subprocess.CREATE_NO_WINDOW)
            else: p.kill()
            p.wait()
        memo_pause.FLAG.unlink(missing_ok=True)
    def draft(self, text): self._draft = text
    def audio(self, path):
        (core.ROOT / "_play").mkdir(exist_ok=True)
        name = f"a{time.time_ns()}{Path(path).suffix}"
        for old in (core.ROOT / "_play").iterdir():
            try: old.unlink()
            except OSError: pass
        shutil.copy(path, core.ROOT / "_play" / name)
        return "_play/" + name
    def rec_stop(self):
        self._close_dot()
        return self._rec.stop()
    def pick(self):
        r = self._win.create_file_dialog(webview.OPEN_DIALOG, file_types=("Audio (*.wav;*.mp3;*.m4a;*.mp4;*.ogg;*.flac)",))
        return r[0] if r else None
    def info(self, path):
        p = Path(path); st = p.stat(); length = "—"
        try:
            with av.open(str(p)) as c:
                if c.duration:
                    t = int(c.duration / 1_000_000); length = f"{t // 60:02}:{t % 60:02}"
        except Exception: pass
        return {"path": str(p), "name": p.name, "date": time.strftime("%d/%m/%Y %H:%M", time.localtime(st.st_mtime)),
                "size": f"{st.st_size / 1048576:.1f} MB", "length": length}
    def recordings(self):
        return [self.info(p) for p in sorted((DATA / "recordings").glob("*.wav"), reverse=True)[:20]]
    def open_minutes(self):
        (DATA / "bien_ban").mkdir(exist_ok=True); os.startfile(DATA / "bien_ban")
    def open_folder(self):
        (DATA / "recordings").mkdir(exist_ok=True); os.startfile(DATA / "recordings")
    def run(self, path, speakers, language, vocab):
        memo_pause.FLAG.unlink(missing_ok=True); self._cancelled = False
        with open(DATA / "memo.log", "w", encoding="utf-8") as log:
            p = subprocess.Popen(command("worker", path, str(speakers or -1), language, vocab),
                                 stdout=subprocess.PIPE, stderr=log, encoding="utf-8",
                                 env={**os.environ, "PYTHONIOENCODING": "utf-8"},
                                 creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            self._job = p
            for line in p.stdout:
                if not line.startswith("@@"): continue
                d = json.loads(line[2:])
                if "result" in d:
                    p.wait()
                    r = d["result"]
                    if r.get("rows"):  # tự lưu ngay, phòng khi máy tắt
                        out = DATA / "bien_ban"; out.mkdir(exist_ok=True)
                        (out / f"{Path(path).stem}_{time.strftime('%H%M%S')}.txt").write_text("\n".join(
                            f"[{time.strftime('%H:%M:%S', time.gmtime(x['start']))}] Người {x['spk']}: {x['text']}"
                            for x in r["rows"]), encoding="utf-8-sig")
                        (out / "lan_chay.log").open("a", encoding="utf-8").write(
                            f"{time.strftime('%d/%m %H:%M')} | {Path(path).name} | model={r['model']} | ngôn ngữ={language} | số người={speakers or 'tự đoán'} | từ vựng={vocab or 'trống'} | {r['engine']} | tổng {r['minutes']} phút\n")
                    return r
                self._win.evaluate_js(f"progress({json.dumps(d['info'])})")
        return {"error": "Đã hủy." if self._cancelled else "Xử lý bị dừng. Xem file memo.log."}
    def export(self, text, kind, summary, source):
        out = DATA / "bien_ban"; out.mkdir(exist_ok=True)
        stem = f"{Path(source).stem}_{'tom_tat' if summary else 'bien_ban'}"
        path, n = out / f"{stem}.{kind}", 2
        while path.exists(): path, n = out / f"{stem}_{n}.{kind}", n + 1
        if kind == "docx":
            d = Document()
            for line in text.split("\n"): d.add_paragraph(line)
            d.save(path)
        else: path.write_text(text, encoding="utf-8-sig")
        self._draft = ""
        return path.name

def tie_children():
    """Windows Job Object: app tắt (kể cả bị crash) thì mọi tiến trình con tắt theo."""
    if sys.platform != "win32": return None
    import ctypes, struct
    from ctypes import wintypes
    k = ctypes.windll.kernel32
    k.CreateJobObjectW.restype = k.GetCurrentProcess.restype = wintypes.HANDLE
    k.SetInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
    k.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
    job = k.CreateJobObjectW(None, None)
    info = ctypes.create_string_buffer(144)
    struct.pack_into("I", info, 16, 0x2800)  # KILL_ON_JOB_CLOSE | BREAKAWAY_OK (cho bộ cài tách ra)
    k.SetInformationJobObject(job, 9, info, 144)
    k.AssignProcessToJobObject(job, k.GetCurrentProcess())
    return job

def closing():
    memo_update.on_exit()
    shutil.rmtree(core.ROOT / "_play", ignore_errors=True)
    api.job_cancel(); api._close_dot()
    if api._rec.stream: api._rec.stop()
    if api._draft:
        (DATA / "bien_ban").mkdir(exist_ok=True)
        (DATA / "bien_ban" / time.strftime("tu_luu_%Y%m%d_%H%M%S.txt")).write_text(api._draft, encoding="utf-8-sig")

def dropped(e):
    files = e["dataTransfer"]["files"]
    path = files[0].get("pywebviewFullPath") if files else None
    if path: api._win.evaluate_js(f"setFile({json.dumps(path)})")

def set_icon():
    """Đổi icon cửa sổ và thanh tác vụ (Windows)."""
    if sys.platform != "win32": return
    import ctypes
    from ctypes import wintypes
    u = ctypes.windll.user32
    u.FindWindowW.restype, u.LoadImageW.restype = wintypes.HWND, wintypes.HANDLE
    u.SendMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.HANDLE]
    hwnd = u.FindWindowW(None, "Memo")
    for kind, size in ((0, 16), (1, 48)):
        icon = u.LoadImageW(None, str(core.ROOT / "memo.ico"), 1, size, size, 0x10)
        if hwnd and icon: u.SendMessageW(hwnd, 0x80, kind, icon)

def ready():
    threading.Thread(target=memo_update.check, daemon=True).start()
    api._win.events.shown.wait(10)
    set_icon()
    api._win.dom.document.events.drop += DOMEventHandler(dropped, True, True)

if sys.platform == "win32":
    import ctypes
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Kaisa.Memo")
memo_update.on_start()
_job = tie_children()
api = Api()
api._win = webview.create_window("Memo", str(core.ROOT / "ui_v32.html"), js_api=api, width=1100, height=720, min_size=(820, 560))
api._win.events.closing += closing
api._win.events.minimized += api._minimized
webview.start(ready, private_mode=False, http_server=True)
