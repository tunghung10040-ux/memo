import atexit, ctypes, io, json, socket, subprocess, sys, threading, time, wave
from pathlib import Path
import memo_pause, numpy as np, requests, sounddevice as sd
from memo_paths import DATA, MODELDIR, command
from faster_whisper.audio import decode_audio
from faster_whisper.vad import VadOptions, get_speech_timestamps

ROOT, SR, PORT = Path(__file__).parent, 16000, 8178
MODELS = ("ggml-large-v3-turbo-q5_0.bin", "ggml-large-v3-turbo.bin")
server, used_model = None, ""

class Recorder:
    """Ghi thẳng ra đĩa: không dồn âm thanh trong RAM."""
    stream, paused, rms, frames = None, False, 0.0, 0
    def start(self):
        (DATA / "recordings").mkdir(exist_ok=True)
        self.path = DATA / "recordings" / f"{time.strftime('memo_%Y%m%d_%H%M%S')}_{time.time_ns() // 1000000 % 1000:03}.wav"
        self.file = wave.open(str(self.path), "wb")
        self.file.setnchannels(1); self.file.setsampwidth(2); self.file.setframerate(SR)
        self.paused, self.frames = False, 0
        self.stream = sd.InputStream(samplerate=SR, channels=1, dtype="int16", callback=self.on_audio)
        self.stream.start()
    def on_audio(self, d, *_):
        if sys.platform == "win32":  # đang ghi thì không cho máy ngủ
            ctypes.windll.kernel32.SetThreadExecutionState(1)
        if self.paused: self.rms = 0.0; return
        self.file.writeframes(d.tobytes()); self.frames += len(d)
        self.rms = float((d.astype("float32") ** 2).mean() ** 0.5 / 32768)
    def stop(self):
        self.stream.stop(); self.stream.close(); self.stream = None
        self.file.close()
        return str(self.path)

def start_server():
    """Chạy whisper-server (Vulkan) một lần, giữ model trong bộ nhớ."""
    global server, used_model
    if server and server.poll() is None: return True
    exe = next((ROOT / "engine").rglob("whisper-server.exe"), None)
    places = [d / m for m in MODELS for d in (MODELDIR, ROOT / "engine", Path.home() / ".cache/openwhispr/whisper-models")]
    model = next((p for p in places if p.exists()), None)
    if not (exe and model): return False
    used_model = model.name
    server = subprocess.Popen([str(exe), "-m", str(model), "--host", "127.0.0.1", "--port", str(PORT)],
                              creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    atexit.register(server.kill)
    for _ in range(240):
        if server.poll() is not None: return False
        try:
            socket.create_connection(("127.0.0.1", PORT), 1).close(); return True
        except OSError: time.sleep(0.5)
    return False

def blocks(audio, limit=28):
    """Gộp các khúc có tiếng nói thành khối tối đa 28 giây, cắt ở chỗ ngừng."""
    out = []
    for c in get_speech_timestamps(audio, VadOptions(min_silence_duration_ms=300, max_speech_duration_s=limit)):
        if out and c["end"] - out[-1][0] <= limit * SR: out[-1][1] = c["end"]
        else: out.append([c["start"], c["end"]])
    return out

def via_server(clip, language, prompt):
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(clip, -1, 1) * 32767).astype("int16").tobytes())
    r = requests.post(f"http://127.0.0.1:{PORT}/inference", files={"file": ("a.wav", buf.getvalue())},
                      data={"language": language, "prompt": prompt, "response_format": "verbose_json"}, timeout=900)
    r.raise_for_status()
    return [(s["start"], s["end"], s["text"]) for s in r.json()["segments"]]

def find_gaps(speech, pieces):
    """Khoảng (bắt đầu, kết thúc) có tiếng nói mà không ra chữ, hoặc quá ít chữ."""
    out = [(a, b) for a, b, t in pieces if b - a > 12 and len(t.split()) / (b - a) < 0.6]
    for a, b in speech:
        a, b = a / SR, b / SR
        pos = a
        for s, e, _ in sorted(pieces):
            if e <= pos or s >= b: continue
            if s - pos > 6: out.append((pos, s))
            pos = e
        if b - pos > 6: out.append((pos, b))
    return sorted(set(out))

def count(found):
    """Số từ; chữ Hán và chữ Thái không có dấu cách nên tính theo ký tự."""
    text = " ".join(t for _, _, t in found)
    wide = sum("\u0e00" <= c <= "\u0e7f" or "\u4e00" <= c <= "\u9fff" for c in text)
    return len(text.split()) + wide / 2

def transcribe(path, speakers, progress, language="auto", prompt=""):
    mixed = language == "mix"  # đổi tiếng liên tục: cắt khúc ngắn
    language = "auto" if mixed else language
    audio = decode_audio(path, sampling_rate=SR)
    began, done = time.time(), {"diar": 0.0, "asr": 0.0}
    found, engine, took, idle = {}, "...", {}, [0.0]
    def report():
        spent = time.time() - began - idle[0]
        # Thời gian còn lại = phần việc chậm hơn trong hai việc chạy song song
        left = [spent * (1 - f) / f for f in done.values() if 0 < f < 1]
        ready = spent > 15 and all(f > 0.02 for f in done.values())
        progress({"engine": engine, "diar": done["diar"], "asr": done["asr"], "spent": spent,
                  "eta": max(left, default=0) if ready else None})
    diar = subprocess.Popen(command("diar", path, str(speakers)),
                            stdout=subprocess.PIPE, text=True,
                            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    def watch():
        for line in diar.stdout:
            if line.startswith("P "): done["diar"] = min(float(line[2:]), 0.99)
            elif line.startswith("R "): found["segs"] = json.loads(line[2:]); done["diar"] = 1.0; took["diar"] = time.time() - began - idle[0]
    watcher = threading.Thread(target=watch, daemon=True); watcher.start()
    report()
    ready_server = start_server()
    model_name = used_model if ready_server else "medium (CPU)"
    if ready_server:
        engine, run = "Vulkan", lambda clip: via_server(clip, language, prompt)
    else:
        from faster_whisper import WhisperModel
        cpu = WhisperModel("medium", device="cpu", compute_type="int8")
        engine = "CPU"
        run = lambda clip: [(s.start, s.end, s.text) for s in cpu.transcribe(
            clip, beam_size=1, initial_prompt=prompt or None, language=None if language == "auto" else language)[0]]
    # Auto: khối ngắn để mỗi câu được nhận ngôn ngữ riêng (chậm hơn)
    parts = blocks(audio, 8 if mixed else 28)
    speech = [(c["start"], c["end"]) for c in get_speech_timestamps(audio, VadOptions(min_silence_duration_ms=500))]
    retried = []
    total, so_far, pieces = sum(b - a for a, b in parts) or 1, 0, []
    for a, b in parts:
        idle[0] += memo_pause.wait()  # tạm dừng giữa hai khối, giữ nguyên kết quả
        report()
        def take(x, y):
            return [(s + x / SR, e + x / SR, t.strip()) for s, e, t in run(audio[x:y]) if t.strip()]
        got = take(a, b)
        talk = sum(max(0, min(b, y) - max(a, x)) for x, y in speech) / SR
        if talk > 8 and count(got) / talk < 2.5:  # ít chữ bất thường: chia nhỏ rồi chạy lại
            again = [p for x, y in blocks(audio[a:b], 12) for p in take(a + x, a + y)]
            retried.append(round(a / SR))
            if count(again) > count(got): got = again
        pieces += [(s, e, t) for s, e, t in got if not ("subscribe cho kênh" in t.lower() and "bỏ lỡ" in t.lower())]
        so_far += b - a
        done["asr"] = so_far / total
    # Chạy lại những chỗ bị sót, chỉ giữ kết quả mới nếu nhiều chữ hơn
    for g0, g1 in find_gaps(speech, pieces):
        report()
        new = [(s + g0, e + g0, t.strip()) for s, e, t in run(audio[int(g0 * SR):int(g1 * SR)]) if t.strip()]
        old = [p for p in pieces if g0 <= (p[0] + p[1]) / 2 <= g1]
        if sum(len(p[2].split()) for p in new) > sum(len(p[2].split()) for p in old):
            pieces = sorted([p for p in pieces if p not in old] + new)
    done["asr"] = 1.0; took["asr"] = time.time() - began - idle[0]
    while watcher.is_alive():
        report(); watcher.join(2)
    if "segs" not in found: raise RuntimeError("Phân biệt giọng bị lỗi. Xem memo.log.")
    rows = []
    for start, end, text in pieces:
        score = {}
        for s0, s1, who in found["segs"]:
            o = min(end, s1) - max(start, s0)
            if o > 0: score[who] = score.get(who, 0) + o
        spk = max(score, key=score.get) + 1 if score else (rows[-1]["spk"] if rows else 1)
        last = rows[-1] if rows else None
        # ngắt đoạn: quá 30 giây thì dừng ở cuối câu, quá 45 giây thì ngắt luôn
        full = last and (end - last["start"] > 45 or (end - last["start"] > 30 and last["text"].endswith((".", "?", "!", "。", "？", "！"))))
        if last and last["spk"] == spk and start - last["end"] < 1.5 and not full:
            last["text"] += " " + text; last["end"] = end
            last["parts"].append([start, end, text])
        else:
            rows.append({"start": start, "end": end, "spk": spk, "text": text, "parts": [[start, end, text]]})
    times = f"nhận dạng {took['asr'] / 60:.1f}', giọng {took.get('diar', 0) / 60:.1f}'"
    print(times, "chạy lại khối tại giây:", retried, file=sys.stderr)
    times += f", chạy lại {len(retried)} khối"
    return {"rows": rows, "engine": f"{engine}; {times}", "gaps": sorted({int(a) for a, _ in find_gaps(speech, pieces)}), "model": model_name, "idle": idle[0]}
