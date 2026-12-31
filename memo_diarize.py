"""Thu nghiem bien ban hop: phan biet nguoi noi + nhan dang Trung/Viet/Anh.
Cach chay:  python bien_ban_test.py hop.m4a --speakers 3
"""
import argparse, tarfile, time, urllib.request
from pathlib import Path

import sherpa_onnx
from faster_whisper import WhisperModel
from faster_whisper.audio import decode_audio

SR = 16000
LANGS = ("vi", "zh", "en")
DIR = Path(__file__).parent / "models"
BASE = "https://github.com/k2-fsa/sherpa-onnx/releases/download/"
SEG_URL = BASE + "speaker-segmentation-models/sherpa-onnx-pyannote-segmentation-3-0.tar.bz2"
EMB_NAME = "3dspeaker_speech_campplus_sv_zh_en_16k-common_advanced.onnx"
EMB_URL = BASE + "speaker-recongition-models/" + EMB_NAME  # "recongition" la ten that tren GitHub


def download(url, dest):
    if not dest.exists():
        print("Dang tai", dest.name, "...")
        tmp = dest.with_name(dest.name + ".part")
        urllib.request.urlretrieve(url, tmp)
        tmp.rename(dest)


def diarize(audio, speakers, threshold, callback=None):
    DIR.mkdir(exist_ok=True)
    seg = DIR / "sherpa-onnx-pyannote-segmentation-3-0" / "model.onnx"
    if not seg.exists():
        archive = DIR / "segmentation.tar.bz2"
        download(SEG_URL, archive)
        with tarfile.open(archive) as t:
            t.extractall(DIR)
    emb = DIR / EMB_NAME
    download(EMB_URL, emb)
    config = sherpa_onnx.OfflineSpeakerDiarizationConfig(
        segmentation=sherpa_onnx.OfflineSpeakerSegmentationModelConfig(
            pyannote=sherpa_onnx.OfflineSpeakerSegmentationPyannoteModelConfig(model=str(seg)),
            num_threads=4),
        embedding=sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=str(emb), num_threads=4),
        clustering=sherpa_onnx.FastClusteringConfig(
            num_clusters=speakers, threshold=threshold),
        min_duration_on=0.3, min_duration_off=0.5)
    sd = sherpa_onnx.OfflineSpeakerDiarization(config)
    return (sd.process(audio, callback=callback) if callback else sd.process(audio)).sort_by_start_time()


def merge(segments):
    """Gop cac doan lien nhau cua cung mot nguoi (toi da 28 giay)."""
    turns = []
    for s in segments:
        last = turns[-1] if turns else None
        if last and last[2] == s.speaker and s.start - last[1] < 1.0 and s.end - last[0] <= 28:
            last[1] = s.end
        else:
            turns.append([s.start, s.end, s.speaker])
    return turns


def clock(t):
    return f"{int(t // 3600):02}:{int(t % 3600 // 60):02}:{int(t % 60):02}"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("file")
    p.add_argument("--speakers", type=int, default=-1, help="so nguoi hop (nen dien neu biet)")
    p.add_argument("--threshold", type=float, default=0.5, help="dung khi khong biet so nguoi")
    p.add_argument("--model", default="large-v3-turbo", help="large-v3-turbo | medium | small")
    a = p.parse_args()

    audio = decode_audio(a.file, sampling_rate=SR)
    duration = len(audio) / SR

    start = time.time()
    turns = merge(diarize(audio, a.speakers, a.threshold))
    t_diar = time.time() - start
    print(f"Phan biet nguoi noi xong: {len(turns)} doan")

    model = WhisperModel(a.model, device="cpu", compute_type="int8")
    start = time.time()
    lines, last_lang = [], {}
    for begin, end, spk in turns:
        clip = audio[int(begin * SR):int(end * SR)]
        # Doan qua ngan de doan sai ngon ngu -> dung lai ngon ngu truoc do cua nguoi nay
        if end - begin < 2 and spk in last_lang:
            lang = last_lang[spk]
        else:
            probs = dict(model.detect_language(clip)[2])
            lang = max(LANGS, key=lambda x: probs.get(x, 0))
            last_lang[spk] = lang
        parts, _ = model.transcribe(clip, language=lang, beam_size=5,
                                    condition_on_previous_text=False)
        text = " ".join(s.text.strip() for s in parts).strip()
        if text:
            line = f"[{clock(begin)}] Nguoi {spk + 1} ({lang}): {text}"
            print(line)
            lines.append(line)
    t_asr = time.time() - start

    out = Path(a.file).with_suffix(".bienban.txt")
    out.write_text("\n".join(lines), encoding="utf-8-sig")
    print(f"\nDa luu: {out}")
    print(f"Am thanh {duration / 60:.1f} phut | nguoi noi {t_diar / 60:.1f} phut"
          f" | nhan dang {t_asr / 60:.1f} phut")


if __name__ == "__main__":
    main()
