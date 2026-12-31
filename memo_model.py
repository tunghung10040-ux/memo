"""Tải model ở lần mở đầu, hoặc nhận file người dùng đã có."""
import shutil, threading, urllib.request
from pathlib import Path
from memo_paths import MODELDIR, ROOT
from memo_core import MODELS

URL = "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/" + MODELS[0]
state = {"status": "idle", "pct": 0}

def present():
    dirs = (MODELDIR, ROOT / "engine", Path.home() / ".cache/openwhispr/whisper-models")
    return any((d / m).exists() for d in dirs for m in MODELS)

def _run(source):
    MODELDIR.mkdir(parents=True, exist_ok=True)
    part = MODELDIR / "model.part"
    try:
        if source:
            shutil.copyfile(source, part); name = Path(source).name
        else:
            name, done = MODELS[0], 0
            with urllib.request.urlopen(URL, timeout=30) as r, open(part, "wb") as f:
                total = int(r.headers["Content-Length"])
                while chunk := r.read(1 << 20):
                    f.write(chunk); done += len(chunk); state["pct"] = done * 100 // total
            if done != total: raise OSError("tải chưa đủ")
        if part.stat().st_size < 100_000_000: raise OSError("file quá nhỏ, không phải model")
        part.replace(MODELDIR / name); state["status"] = "done"
    except Exception as e:
        part.unlink(missing_ok=True); state.update(status="error", error=str(e))

def start(source=None):
    if state["status"] == "busy": return
    state.update(status="busy", pct=0)
    threading.Thread(target=_run, args=(source,), daemon=True).start()
