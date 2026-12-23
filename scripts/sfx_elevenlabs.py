#!/usr/bin/env python3
"""Buat efek suara ElevenLabs dari daftar episodes/epXX/epXX_sfx.json.

Mode:
  efek-cek  tanpa kredit: cek apakah kunci API boleh dipakai dan jenis paketnya.
  efek      buat semua efek di daftar. Durasi tiap efek wajib diisi supaya
            biaya pasti (40 kredit per detik). Berhenti kalau total melewati
            batas "maks_kredit" di daftar. Tidak pernah mengulang otomatis.

Hasil MP3 dan laporan.json di folder --out. Kunci API dibaca dari env
ELEVENLABS_API_KEY dan tidak pernah dicetak. Audio tidak di-commit.
"""
import argparse, json, os, subprocess, sys, urllib.error, urllib.request, wave

API = "https://api.elevenlabs.io/v1"
KREDIT_PER_DETIK = 40


def panggil(jalur, key, data=None):
    req = urllib.request.Request(API + jalur, method="POST" if data else "GET",
                                 data=json.dumps(data).encode() if data else None,
                                 headers={"xi-api-key": key, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, r.read(), dict((k.lower(), v) for k, v in r.headers.items())
    except urllib.error.HTTPError as e:
        return e.code, e.read()[:600], {}


def paket(key):
    kode, isi, _ = panggil("/user/subscription", key)
    if kode != 200:
        return {"kode": kode, "pesan": isi.decode("utf-8", "replace")}
    d = json.loads(isi)
    return {"kode": 200, "paket": d.get("tier"), "status": d.get("status"),
            "terpakai": d.get("character_count"), "batas": d.get("character_limit")}


def catat(teks):
    # Ringkasan teks di halaman run (tanpa kunci dan tanpa saldo akun).
    print("::notice title=Efek suara::" + teks.replace("%", "%25").replace("\n", " "))


def ringkas_paket(d):
    if d["kode"] != 200:
        return f"data paket tidak terbaca (kode {d['kode']}): {d['pesan'][:300]}"
    return ("paket berbayar" if d["paket"] and d["paket"] != "free" else "paket gratis") + \
           (", sisa kuota cukup untuk 240 kredit" if (d["batas"] or 0) - (d["terpakai"] or 0) >= 240 else ", sisa kuota KURANG dari 240 kredit")


def ke_wav(mp3, wav):
    """WAV 44,1 kHz mono puncak -3 dB, lalu ukur nada dasar (Hz) dan bagian bersuara."""
    import numpy as np
    mentah = subprocess.run(["ffmpeg", "-v", "error", "-i", mp3, "-ac", "1", "-ar", "44100", "-f", "f32le", "-"],
                            stdout=subprocess.PIPE, check=True).stdout
    x = np.frombuffer(mentah, "<f4").astype(float)
    puncak = np.abs(x).max() or 1
    x = x / puncak * 10 ** (-3 / 20)
    with wave.open(wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100)
        w.writeframes((x * 32767).astype("<i2").tobytes())
    sr, n, h, nada = 44100, 1764, 882, []
    for i in range(0, len(x) - n, h):
        b = x[i:i + n]
        if np.sqrt((b ** 2).mean()) < .04:
            continue
        b = (b - b.mean()) * np.hanning(n)
        ac = np.fft.irfft(np.abs(np.fft.rfft(b, 4 * n)) ** 2)[:n]; ac /= ac[0]
        lo, hi = sr // 1100, sr // 70
        k = lo + int(ac[lo:hi].argmax())
        c = [j for j in range(lo + 1, hi - 1) if ac[j] > ac[j - 1] and ac[j] >= ac[j + 1] and ac[j] > .85 * ac[k]]
        k = c[0] if c else k
        if ac[k] > .45:
            nada.append((round(i / sr, 2), round(sr / k)))
    f = [v for _, v in nada]
    q = [int(v) for v in np.percentile(f, [10, 50, 90])] if f else []
    return {"durasi": round(len(x) / sr, 2), "puncak_asli_db": round(20 * float(np.log10(puncak)), 1),
            "nada_p10_p50_p90": q, "jejak": " ".join(f"{t}:{v}" for t, v in nada)}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--episode", required=True)
    p.add_argument("--mode", choices=["efek-cek", "efek"], required=True)
    p.add_argument("--out", default="out")
    a = p.parse_args()
    key = os.environ.get("ELEVENLABS_API_KEY") or sys.exit("ELEVENLABS_API_KEY kosong")
    os.makedirs(a.out, exist_ok=True)
    lap = {"mode": a.mode, "sebelum": paket(key), "efek": []}
    gagal = False
    catat(ringkas_paket(lap["sebelum"]))
    if a.mode == "efek":
        d = json.load(open(f"episodes/{a.episode}/{a.episode}_sfx.json", encoding="utf-8"))
        rencana = sum(e["durasi"] * KREDIT_PER_DETIK for e in d["efek"])
        if rencana > d["maks_kredit"]:
            sys.exit(f"Rencana {rencana} kredit melewati batas {d['maks_kredit']}")
        total = 0.0
        for e in d["efek"]:
            if total + e["durasi"] * KREDIT_PER_DETIK > d["maks_kredit"]:
                lap["efek"].append({"nama": e["nama"], "dilewati": "batas kredit"}); continue
            kode, isi, h = panggil("/sound-generation?output_format=mp3_44100_128", key, {
                "text": e["prompt"], "duration_seconds": e["durasi"],
                "prompt_influence": e.get("pengaruh", 0.5), "model_id": d["model"]})
            r = {"nama": e["nama"], "kode": kode, "kredit": h.get("character-cost")}
            if kode == 200:
                open(os.path.join(a.out, e["nama"] + ".mp3"), "wb").write(isi)
                r.update(ke_wav(os.path.join(a.out, e["nama"] + ".mp3"), os.path.join(a.out, e["nama"] + ".wav")))
                total += float(r["kredit"] or e["durasi"] * KREDIT_PER_DETIK)
            else:
                r["pesan"] = isi.decode("utf-8", "replace"); gagal = True
            lap["efek"].append(r)
            catat(json.dumps(r))
            if gagal:
                break
        lap["total_kredit"] = total
        lap["sesudah"] = paket(key)
        catat(f"total kredit menurut header: {total:g}")
        if lap["sebelum"]["kode"] == lap["sesudah"]["kode"] == 200:
            catat(f"selisih kuota akun: {lap['sesudah']['terpakai'] - lap['sebelum']['terpakai']}")
    json.dump(lap, open(os.path.join(a.out, "laporan.json"), "w"), indent=1)
    print("Selesai, rincian ada di laporan.json pada artifact.")


main()
