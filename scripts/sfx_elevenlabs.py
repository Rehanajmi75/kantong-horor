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
import argparse, json, os, sys, urllib.error, urllib.request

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
                total += float(r["kredit"] or e["durasi"] * KREDIT_PER_DETIK)
            else:
                r["pesan"] = isi.decode("utf-8", "replace"); gagal = True
            lap["efek"].append(r)
            if gagal:
                break
        lap["total_kredit"] = total
        lap["sesudah"] = paket(key)
    json.dump(lap, open(os.path.join(a.out, "laporan.json"), "w"), indent=1)
    print("Selesai, rincian ada di laporan.json pada artifact.")


main()
