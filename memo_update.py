"""Kiểm tra và tải bản cập nhật từ GitHub. Mọi việc mạng chạy ở luồng nền."""
import hashlib, json, os, re, subprocess, sys, tempfile, threading, time, urllib.request
from pathlib import Path

VERSION = "1.0"
REPO = "https://github.com/tunghung10040-ux/memo/releases/download/"
FEED = "https://raw.githubusercontent.com/tunghung10040-ux/memo/main/version.json"
CONF = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "Memo" / "update.json"
TEMP = Path(tempfile.gettempdir()) / "Memo_update"
state = {"version": None, "critical": False, "status": "idle", "pct": 0}
_stop, _thread = threading.Event(), None

def load():
    try: return json.loads(CONF.read_text(encoding="utf-8"))
    except (OSError, ValueError): return {}

def save(d):
    CONF.parent.mkdir(parents=True, exist_ok=True)
    CONF.write_text(json.dumps(d), encoding="utf-8")

def newer(v):
    try: return tuple(map(int, v.split("."))) > tuple(map(int, VERSION.split(".")))
    except (ValueError, AttributeError): return False

def check(manual=False):
    conf = load()
    if manual or time.time() - conf.get("last", 0) >= 72 * 3600:
        state["status"] = "checking"
        try:
            with urllib.request.urlopen(FEED, timeout=10) as r: info = json.loads(r.read(65536))
            conf.update(last=time.time(), info=info); save(conf)
        except (OSError, ValueError):  # không có mạng: thử lại lần mở sau
            state["status"] = "error" if manual else "idle"
            if manual: return state
    info = conf.get("info") or {}
    valid = str(info.get("download_url", "")).startswith(REPO) and re.fullmatch("[0-9a-fA-F]{64}", str(info.get("sha256", "")))
    if not (newer(info.get("version")) and valid):
        state.update(version=None, status="latest" if manual else "idle"); return state
    state.update(version=info["version"], critical=bool(info.get("is_critical")), status="idle")
    if ready(): state["status"] = "ready"
    elif state["critical"]: download()
    return state

def ready():
    r = load().get("ready")
    return r if r and newer(r["version"]) and Path(r["path"]).exists() else None

def download():
    global _thread
    if _thread and _thread.is_alive(): return
    _stop.clear(); state.update(status="downloading", pct=0)
    _thread = threading.Thread(target=_fetch, args=(load().get("info") or {},), daemon=True); _thread.start()

def _fetch(info):
    url, want = info.get("download_url", ""), str(info.get("sha256", "")).lower()
    part = TEMP / "setup.part"
    try:
        if not url.startswith(REPO) or len(want) != 64: raise ValueError("link hoặc sha256 không hợp lệ")
        TEMP.mkdir(exist_ok=True)
        digest, done = hashlib.sha256(), 0
        with urllib.request.urlopen(url, timeout=15) as r, open(part, "wb") as f:
            total = int(r.headers.get("Content-Length") or 0)
            while chunk := r.read(262144):
                if _stop.is_set(): raise InterruptedError
                f.write(chunk); digest.update(chunk); done += len(chunk)
                state["pct"] = done * 100 // total if total else 0
        if digest.hexdigest() != want: raise ValueError("sha256 không khớp")
        final = TEMP / f"Memo_Setup_{int(time.time())}.exe"
        part.replace(final)
        conf = load(); conf["ready"] = {"path": str(final), "version": info["version"], "sha256": want}; save(conf)
        state["status"] = "ready"
    except Exception as e:
        print("update:", e, file=sys.stderr); state["status"] = "error"
        part.unlink(missing_ok=True)

def install():
    """Chạy bộ cài im lặng, tách khỏi app. Kiểm tra sha256 lại ngay trước khi chạy."""
    r = ready()
    if not r or sys.platform != "win32": return False
    with open(r["path"], "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != r["sha256"]: return False
    subprocess.Popen([r["path"], "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART"],
                     creationflags=subprocess.DETACHED_PROCESS | 0x01000000)  # CREATE_BREAKAWAY_FROM_JOB
    return True

def on_exit():
    _stop.set()
    if _thread: _thread.join(1.5)
    try: (TEMP / "setup.part").unlink(missing_ok=True)
    except OSError: pass
    install()

def on_start():
    """Dọn file cũ; nếu lần trước app tắt đột ngột thì cài bù (chỉ thử một lần)."""
    conf = load(); r = conf.get("ready")
    if r and not newer(r["version"]):
        Path(r["path"]).unlink(missing_ok=True); conf.pop("ready"); save(conf)
    elif r and not r.get("tried"):
        r["tried"] = True; save(conf)
        if install(): sys.exit(0)
