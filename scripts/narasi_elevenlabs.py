#!/usr/bin/env python3
"""Buat narasi ElevenLabs dari episodes/epXX/epXX_naskah.md.

Mode:
  sampel  potongan pembuka (~5 detik) untuk memilih suara. Tanpa --voice-id,
          dibuat untuk Meraki dan Naya sekaligus.
  penuh   narasi utuh epXX_narasi.wav. Wajib --voice-id dan naskah LOCKED.

Hasil WAV 44,1 kHz mono di folder --out. Kunci API dibaca dari env
ELEVENLABS_API_KEY dan tidak pernah dicetak. Audio tidak di-commit.
"""
import argparse, json, os, re, subprocess, sys, urllib.error, urllib.request

SUARA = {"meraki": "OKanSStS6li6xyU1WdXa", "naya": "zd0hd2egR1Q6EzSLTzCp"}
JUDUL_NARASI = "## Naskah Narasi Lengkap"


def baca_naskah(episode):
    path = os.path.join("episodes", episode, f"{episode}_naskah.md")
    if not os.path.isfile(path):
        sys.exit(f"Naskah tidak ditemukan: {path}")
    teks = open(path, encoding="utf-8").read()
    status = re.search(r"^- Status:\s*([A-Z]+)", teks, re.M)
    status = status.group(1) if status else "?"
    if JUDUL_NARASI not in teks:
        sys.exit(f"Bagian '{JUDUL_NARASI}' tidak ada di {path}")
    bagian = teks.split(JUDUL_NARASI, 1)[1].split("\n", 1)[1]
    bagian = re.split(r"^## ", bagian, maxsplit=1, flags=re.M)[0]
    bagian = re.sub(r"<!--.*?-->", "", bagian, flags=re.S)
    paragraf = [" ".join(p.split()) for p in re.split(r"\n\s*\n", bagian)]
    paragraf = [p for p in paragraf if p]
    if not paragraf:
        sys.exit("Bagian narasi kosong")
    return status, paragraf


def susun_teks(paragraf, model):
    # Baris kosong naskah = jeda pergantian adegan (~1 detik).
    if model.startswith("eleven_v3"):
        return "\n\n... ".join(paragraf)
    return ' <break time="1.0s" /> '.join(paragraf)


def potong_sampel(paragraf, maks_kata=14):
    kata = paragraf[0].split()
    teks = " ".join(kata[:maks_kata])
    m = re.match(r"^(.+[.!?…])", teks)
    return m.group(1) if m and len(m.group(1).split()) >= 5 else teks


def tts(teks, voice_id, model, key, mp3_path):
    body = json.dumps({
        "text": teks,
        "model_id": model,
        "voice_settings": {"stability": 0.5, "similarity_boost": 0.8,
                           "style": 0.2, "use_speaker_boost": True},
    }).encode()
    url = (f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
           "?output_format=mp3_44100_128")
    req = urllib.request.Request(url, data=body, method="POST", headers={
        "xi-api-key": key, "Content-Type": "application/json",
        "Accept": "audio/mpeg"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            data = r.read()
    except urllib.error.HTTPError as e:
        sys.exit(f"ElevenLabs menolak ({e.code}): {e.read()[:300]!r}")
    if len(data) < 1000:
        sys.exit("Audio dari ElevenLabs kosong atau terlalu kecil")
    open(mp3_path, "wb").write(data)


def ke_wav(mp3_path, wav_path):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3_path,
                    "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", wav_path],
                   check=True)
    os.remove(mp3_path)
    dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                          "format=duration", "-of", "csv=p=0", wav_path],
                         capture_output=True, text=True, check=True).stdout
    return float(dur)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", required=True)
    ap.add_argument("--mode", choices=["sampel", "penuh"], required=True)
    ap.add_argument("--voice-id", default="")
    ap.add_argument("--model", default="eleven_multilingual_v2")
    ap.add_argument("--out", default="out")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    if not re.fullmatch(r"ep\d{2,3}", a.episode):
        sys.exit("Episode harus seperti ep02")
    if a.voice_id and not re.fullmatch(r"[A-Za-z0-9]{10,40}", a.voice_id):
        sys.exit("voice_id tidak valid")
    status, paragraf = baca_naskah(a.episode)

    if a.mode == "penuh":
        if not a.voice_id:
            sys.exit("Mode penuh butuh voice_id suara yang sudah dipilih")
        if status != "LOCKED":
            sys.exit(f"Naskah berstatus {status}, bukan LOCKED")
        kerja = [(f"{a.episode}_narasi", a.voice_id, susun_teks(paragraf, a.model))]
    else:
        teks = potong_sampel(paragraf)
        pilihan = {"pilihan": a.voice_id} if a.voice_id else SUARA
        kerja = [(f"{a.episode}_sampel_{nama}", vid, teks)
                 for nama, vid in pilihan.items()]

    if a.dry_run:
        for nama, vid, teks in kerja:
            print(f"[{nama}] voice={vid}\n{teks}\n")
        return

    key = os.environ.get("ELEVENLABS_API_KEY", "")
    if not key:
        sys.exit("Secret ELEVENLABS_API_KEY belum diisi di repo ini")
    os.makedirs(a.out, exist_ok=True)
    ringkas = []
    for nama, vid, teks in kerja:
        mp3 = os.path.join(a.out, nama + ".mp3")
        wav = os.path.join(a.out, nama + ".wav")
        tts(teks, vid, a.model, key, mp3)
        dur = ke_wav(mp3, wav)
        ringkas.append(f"| `{nama}.wav` | `{vid}` | {dur:.1f} dtk | {len(teks.split())} kata |")
        print(f"{wav}: {dur:.1f} dtk")
    ringkasan = os.environ.get("GITHUB_STEP_SUMMARY")
    if ringkasan:
        with open(ringkasan, "a", encoding="utf-8") as f:
            f.write(f"### Narasi {a.episode} ({a.mode}, {a.model})\n\n"
                    "| File | Suara | Durasi | Panjang |\n|---|---|---|---|\n")
            f.write("\n".join(ringkas) + "\n")


if __name__ == "__main__":
    main()
