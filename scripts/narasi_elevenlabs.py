#!/usr/bin/env python3
"""Buat narasi ElevenLabs dari episodes/epXX/epXX_naskah.md.

Mode:
  sampel  potongan pembuka (~5 detik) untuk memilih suara. Tanpa --voice-id,
          dibuat untuk Meraki dan Naya sekaligus.
  penuh   narasi utuh epXX_narasi.wav. Wajib --voice-id dan naskah LOCKED.
          Ikut dibuat epXX_narasi.srt (satu cue per kalimat) dan epXX_jeda.txt
          (detik mulai-selesai tiap kalimat dan panjang jedanya), dari endpoint
          ElevenLabs with-timestamps. Tiap paragraf dibuat terpisah (dengan
          previous_text/next_text), lalu digabung dengan jeda --jeda detik.

Hasil WAV 44,1 kHz mono di folder --out. Kunci API dibaca dari env
ELEVENLABS_API_KEY dan tidak pernah dicetak. Audio tidak di-commit.
"""
import argparse, base64, json, os, re, subprocess, sys, urllib.error, urllib.request, wave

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


def pecah_kalimat(paragraf):
    # Pisah di akhir kalimat yang diikuti huruf besar ("Tok... tok... Pelan"
    # tetap satu potongan sampai "tok...").
    bagian = re.split(r"(?<=[.!?\u2026])\s+(?=[A-Z\"'(])", paragraf.strip())
    return [b for b in bagian if b]


def potong_sampel(paragraf, maks_kata=16):
    kata = paragraf[0].split()
    teks = " ".join(kata[:maks_kata])
    m = re.match(r"^(.+[.!?\u2026])", teks)
    return m.group(1) if m and len(m.group(1).split()) >= 5 else teks


def tts(teks, voice_id, model, key, mp3_path, sebelum="", sesudah=""):
    """Endpoint with-timestamps: audio + waktu per karakter.

    previous_text/next_text menjaga intonasi tetap nyambung antar paragraf.
    """
    data = {"text": teks, "model_id": model,
            "voice_settings": {"stability": 0.5, "similarity_boost": 0.8,
                               "style": 0.2, "use_speaker_boost": True}}
    if sebelum:
        data["previous_text"] = sebelum
    if sesudah:
        data["next_text"] = sesudah
    url = (f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
           "/with-timestamps?output_format=mp3_44100_128")
    req = urllib.request.Request(url, data=json.dumps(data).encode(),
                                 method="POST", headers={
        "xi-api-key": key, "Content-Type": "application/json",
        "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            hasil = json.loads(r.read())
    except urllib.error.HTTPError as e:
        sys.exit(f"ElevenLabs menolak ({e.code}): {e.read()[:300]!r}")
    audio = base64.b64decode(hasil.get("audio_base64") or "")
    if len(audio) < 1000:
        sys.exit("Audio dari ElevenLabs kosong atau terlalu kecil")
    open(mp3_path, "wb").write(audio)
    return hasil.get("alignment") or hasil.get("normalized_alignment") or {}


def waktu_kalimat(teks, alignment, durasi):
    """Detik mulai-selesai tiap kalimat dalam satu paragraf."""
    kalimat = pecah_kalimat(teks)
    huruf = alignment.get("characters") or []
    mulai = alignment.get("character_start_times_seconds") or []
    selesai = alignment.get("character_end_times_seconds") or []
    gabung = "".join(huruf)
    if not huruf or len(huruf) != len(mulai) or len(huruf) != len(selesai):
        gabung = ""
    hasil, pos = [], 0
    total = max(len(teks), 1)
    for k in kalimat:
        i = gabung.find(k, pos) if gabung else -1
        if i >= 0:
            j = i + len(k) - 1
            a, b = mulai[i], selesai[j]
            pos = j + 1
        else:
            # Cadangan: bagi waktu sebanding panjang teks.
            i = teks.find(k, pos)
            i = pos if i < 0 else i
            j = i + len(k)
            a, b = durasi * i / total, durasi * j / total
            pos = j
        hasil.append((k, float(a), float(b)))
    return hasil


def gabung_wav(bagian, jeda, out_path):
    with wave.open(bagian[0], "rb") as w:
        param = w.getparams()
    diam = b"\x00" * int(param.framerate * jeda) * param.sampwidth * param.nchannels
    with wave.open(out_path, "wb") as o:
        o.setparams(param)
        for n, p in enumerate(bagian):
            with wave.open(p, "rb") as w:
                o.writeframes(w.readframes(w.getnframes()))
            if n < len(bagian) - 1:
                o.writeframes(diam)
    for p in bagian:
        os.remove(p)


def jam(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def tulis_timestamp(episode, cue, out_dir):
    """cue: list (paragraf_ke, kalimat, mulai, selesai) dengan detik absolut."""
    srt = os.path.join(out_dir, f"{episode}_narasi.srt")
    with open(srt, "w", encoding="utf-8") as f:
        for n, (_, k, a, b) in enumerate(cue, 1):
            f.write(f"{n}\n{jam(a)} --> {jam(b)}\n{k}\n\n")
    jtxt = os.path.join(out_dir, f"{episode}_jeda.txt")
    with open(jtxt, "w", encoding="utf-8") as f:
        f.write(f"# {episode}_narasi.wav: detik mulai dan selesai tiap kalimat\n"
                "# jeda = diam setelah kalimat sampai kalimat berikutnya mulai\n"
                "# paragraf baru = baris kosong di naskah (pergantian adegan)\n"
                "# no | paragraf | mulai | selesai | jeda | kalimat\n")
        for n, (par, k, a, b) in enumerate(cue, 1):
            jd = cue[n][2] - b if n < len(cue) else 0.0
            f.write(f"{n:02d} | P{par:02d} | {a:7.2f} | {b:7.2f} | {jd:5.2f} | {k}\n")
    return srt, jtxt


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
    ap.add_argument("--jeda", type=float, default=1.0,
                    help="detik diam di setiap baris kosong naskah")
    ap.add_argument("--out", default="out")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    if not re.fullmatch(r"ep\d{2,3}", a.episode):
        sys.exit("Episode harus seperti ep02")
    if a.voice_id and not re.fullmatch(r"[A-Za-z0-9]{10,40}", a.voice_id):
        sys.exit("voice_id tidak valid")
    if not 0 <= a.jeda <= 3:
        sys.exit("--jeda harus 0 sampai 3 detik")
    status, paragraf = baca_naskah(a.episode)

    if a.mode == "penuh":
        if not a.voice_id:
            sys.exit("Mode penuh butuh voice_id suara yang sudah dipilih")
        if status != "LOCKED":
            sys.exit(f"Naskah berstatus {status}, bukan LOCKED")
        pilihan = {"narasi": a.voice_id}
    else:
        pilihan = {"pilihan": a.voice_id} if a.voice_id else SUARA

    if a.dry_run:
        if a.mode == "sampel":
            print(f"Sampel: {potong_sampel(paragraf)}\n")
        for n, p in enumerate(paragraf, 1):
            for k in pecah_kalimat(p):
                print(f"P{n:02d} | {k}")
        return

    key = os.environ.get("ELEVENLABS_API_KEY", "")
    if not key:
        sys.exit("Secret ELEVENLABS_API_KEY belum diisi di repo ini")
    os.makedirs(a.out, exist_ok=True)
    ringkas = []
    for nama, vid in pilihan.items():
        if a.mode == "sampel":
            teks = potong_sampel(paragraf)
            dasar = os.path.join(a.out, f"{a.episode}_sampel_{nama}")
            tts(teks, vid, a.model, key, dasar + ".mp3")
            dur = ke_wav(dasar + ".mp3", dasar + ".wav")
            ringkas.append(f"| `{os.path.basename(dasar)}.wav` | `{vid}` | {dur:.1f} dtk | {len(teks.split())} kata |")
            print(f"{dasar}.wav: {dur:.1f} dtk")
            continue
        bagian, cue, offset = [], [], 0.0
        for n, p in enumerate(paragraf):
            dasar = os.path.join(a.out, f"_p{n + 1:02d}")
            sebelum = " ".join(paragraf[max(0, n - 2):n])
            sesudah = " ".join(paragraf[n + 1:n + 2])
            ali = tts(p, vid, a.model, key, dasar + ".mp3", sebelum, sesudah)
            dur = ke_wav(dasar + ".mp3", dasar + ".wav")
            for k, m, s in waktu_kalimat(p, ali, dur):
                cue.append((n + 1, k, offset + m, offset + min(s, dur)))
            bagian.append(dasar + ".wav")
            offset += dur + a.jeda
        wav = os.path.join(a.out, f"{a.episode}_narasi.wav")
        gabung_wav(bagian, a.jeda, wav)
        with wave.open(wav, "rb") as w:
            total = w.getnframes() / w.getframerate()
        srt, jtxt = tulis_timestamp(a.episode, cue, a.out)
        kata = sum(len(p.split()) for p in paragraf)
        ringkas.append(f"| `{os.path.basename(wav)}` | `{vid}` | {total:.1f} dtk | {kata} kata, {len(cue)} kalimat |")
        print(f"{wav}: {total:.1f} dtk, {len(cue)} kalimat")
        print(f"{srt}\n{jtxt}")
    ringkasan = os.environ.get("GITHUB_STEP_SUMMARY")
    if ringkasan:
        with open(ringkasan, "a", encoding="utf-8") as f:
            f.write(f"### Narasi {a.episode} ({a.mode}, {a.model})\n\n"
                    "| File | Suara | Durasi | Panjang |\n|---|---|---|---|\n")
            f.write("\n".join(ringkas) + "\n")


if __name__ == "__main__":
    main()
