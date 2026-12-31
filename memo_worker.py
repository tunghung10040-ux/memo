"""Chạy nhận dạng ở tiến trình riêng để cửa sổ không bị treo."""
import ctypes, json, sys, time
import memo_core as core

def send(**d): print("@@" + json.dumps(d), flush=True)
if sys.platform == "win32":  # không cho máy ngủ khi đang xử lý (màn hình vẫn tắt được)
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
start = time.time()
try:
    r = core.transcribe(sys.argv[1], int(sys.argv[2]), lambda info: send(info=info), sys.argv[3], sys.argv[4])
    send(result={**r, "minutes": round((time.time() - start - r.get("idle", 0)) / 60, 1)})
except Exception as e:
    send(result={"error": str(e)})
