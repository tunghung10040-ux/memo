import os, sys
from pathlib import Path

ROOT = Path(__file__).parent  # file đi kèm app
LOCAL = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "Memo"
MODELDIR = LOCAL / "models"  # giữ nguyên khi cập nhật app

def documents():
    if sys.platform == "win32":
        import ctypes
        buf = ctypes.create_unicode_buffer(260)
        ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buf)
        if buf.value: return Path(buf.value)
    return Path.home() / "Documents"

DATA = documents() / "Memo"  # bản ghi, biên bản, log
DATA.mkdir(parents=True, exist_ok=True)

def command(name, *args):
    """Lệnh chạy tiến trình phụ, dùng được cả khi chạy .py lẫn khi đã đóng gói."""
    if getattr(sys, "frozen", False):
        return [str(Path(sys.executable).with_name("MemoWorker.exe")), "--" + name, *args]
    script = {"diar": "memo_diar_worker"}.get(name, "memo_" + name)
    return [sys.executable, str(ROOT / f"{script}.py"), *args]
