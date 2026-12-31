import os
from PyInstaller.utils.hooks import collect_all
datas, binaries, hidden = [], [], ["memo_worker", "memo_diar_worker", "memo_dot", "PIL.ImageTk"]
for pkg in ("sherpa_onnx", "sherpa_onnx_core", "faster_whisper", "ctranslate2", "onnxruntime", "av", "webview", "docx", "sounddevice", "_sounddevice_data"):
    d, b, h = collect_all(pkg); datas += d; binaries += b; hidden += h
datas += [(f, ".") for f in ("ui_v32.html", "extra3.js", "cfg.js", "model.js", "memo.png", "memo.ico", "logo kaisa.png") if os.path.exists(f)]
for root, _, files in os.walk("models"):
    datas += [(os.path.join(root, f), root) for f in files if f.endswith(".onnx")]
for root, _, files in os.walk("engine"):
    binaries += [(os.path.join(root, f), "engine") for f in files if f.lower().endswith((".exe", ".dll")) or f == "LICENSE"]
a = Analysis(["memo.py"], datas=datas, binaries=binaries, hiddenimports=hidden,
             excludes=["torch", "tensorflow", "transformers", "scipy", "pandas", "matplotlib", "IPython", "pytest"])
pyz = PYZ(a.pure)
app = EXE(pyz, a.scripts, exclude_binaries=True, name="Memo", console=False, icon="memo.ico")
worker = EXE(pyz, a.scripts, exclude_binaries=True, name="MemoWorker", console=True, icon="memo.ico")
COLLECT(app, worker, a.binaries, a.datas, name="Memo")
