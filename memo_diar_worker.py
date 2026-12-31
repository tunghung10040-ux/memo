"""Phân biệt giọng ở tiến trình riêng, chạy song song với nhận dạng."""
import json, sys
from faster_whisper.audio import decode_audio
import memo_pause
from memo_diarize import diarize, SR

def report(done, total):
    memo_pause.wait()
    print(f"P {done / max(total, 1)}", flush=True)
    return 0
audio = decode_audio(sys.argv[1], sampling_rate=SR)
segs = diarize(audio, int(sys.argv[2]), 0.5, report) if len(audio) > SR else []
print("R " + json.dumps([[s.start, s.end, s.speaker] for s in segs]), flush=True)
