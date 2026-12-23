#!/usr/bin/env python3
"""Bahan mentah untuk stok suara latar (ElevenLabs).

Mode:
  stok-cari   tanpa kredit: daftar suara berbahasa Indonesia di Voice Library.
  stok-ambil  tanpa kredit: ambil ulang MP3 dari artifact run lama (RUN_LAMA).
  stok-cek    tanpa kredit: pemakaian nyata dari riwayat akun, kalau kunci mengizinkan.
  stok        buat item di stok-suara/resep.json yang "tahap"-nya sama dengan
              "tahap_aktif". Berhenti sebelum melewati "maks_kredit" (dihitung
              dari "sudah_terpakai" + header biaya ElevenLabs).

Audio tidak di-commit. Hasil dititipkan sebagai blob git lepas (tanpa branch dan
tanpa commit) supaya bisa diambil lewat API GitHub, lalu dicampur dan disimpan
di Drive. Kunci API dibaca dari env dan tidak pernah dicetak.
"""
import base64, io, json, os, subprocess, sys, urllib.error, urllib.request, zipfile

API = "https://api.elevenlabs.io/v1"
REPO = os.environ["GITHUB_REPOSITORY"]


def minta(url, kepala, data=None):
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data else None,
                                 method="POST" if data else "GET",
                                 headers={**kepala, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return r.status, r.read(), {k.lower(): v for k, v in r.headers.items()}
    except urllib.error.HTTPError as e:
        return e.code, e.read()[:500], {}


def gh(jalur, data=None):
    return minta(f"https://api.github.com/repos/{REPO}{jalur}",
                 {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"],
                  "Accept": "application/vnd.github+json"}, data)


def titip(isi):
    kode, b, _ = gh("/git/blobs", {"content": base64.b64encode(isi).decode(), "encoding": "base64"})
    if kode != 201:
        sys.exit(f"Blob ditolak ({kode}): {b!r}")
    return json.loads(b)["sha"]


def cari(xi):
    hasil, galat = {}, []
    for q in ("&sort=usage_character_count_1y", "&age=young&sort=usage_character_count_1y",
              "&gender=female&age=young", "&gender=male&age=young", "&age=old",
              "&gender=female&age=middle_aged", "&use_cases=characters_animation", "&search=child", "&search=anak"):
        kode, b, _ = minta(f"{API}/shared-voices?page_size=60&language=id{q}", xi)
        if kode != 200:
            galat.append([q, kode, b.decode("utf-8", "replace")]); continue
        for v in json.loads(b)["voices"]:
            hasil[v["voice_id"]] = {k: v.get(k) for k in (
                "name", "age", "gender", "accent", "descriptive", "use_case", "description",
                "free_users_allowed", "rate", "category", "usage_character_count_1y")}
    return {"suara": hasil, "galat": galat}


def buat(xi):
    d = json.load(open("stok-suara/resep.json", encoding="utf-8"))
    total, lap = float(d["sudah_terpakai"]), []
    for it in [i for i in d["item"] if i["tahap"] == d["tahap_aktif"]]:
        kira = it["durasi"] * d["kredit_efek_per_detik"] if it["jenis"] == "efek" else len(it["teks"])
        if total + kira > d["maks_kredit"]:
            lap.append({"nama": it["nama"], "dilewati": "batas kredit"}); break
        if it["jenis"] == "efek":
            kode, b, h = minta(f"{API}/sound-generation?output_format=mp3_44100_128", xi, {
                "text": it["teks"], "duration_seconds": it["durasi"], "prompt_influence": it.get("pengaruh", .5),
                "model_id": "eleven_text_to_sound_v3"})
        else:
            kode, b, h = minta(f"{API}/text-to-speech/{it['suara']}?output_format=mp3_44100_128", xi, {
                "text": it["teks"], "model_id": d["model_suara"], "language_code": "id",
                "voice_settings": {"stability": it.get("stabil", 0.0)}})
        r = {"nama": it["nama"], "kode": kode, "kredit": h.get("character-cost"), "kira": kira}
        if kode != 200:
            r["pesan"] = b.decode("utf-8", "replace"); lap.append(r); break
        total += float(r["kredit"] or kira)
        r["blob"] = titip(b); lap.append(r)
    return {"item": lap, "total": total}


def cek(xi):
    """Pemakaian nyata dari riwayat (selisih hitungan akun), tanpa kredit."""
    lap = {}
    for j in ("/history?page_size=12", "/usage/character-stats?start_unix=1797800000000&end_unix=1798100000000&breakdown_type=product_type"):
        kode, b, _ = minta(API + j, xi)
        if kode == 200 and j.startswith("/history"):
            h = json.loads(b)["history"]
            dasar = min((x["character_count_change_from"] for x in h), default=0)
            lap[j] = [[x["date_unix"], x.get("model_id"), x.get("source"),
                       x["character_count_change_from"] - dasar, x["character_count_change_to"] - dasar] for x in h]
        else:
            lap[j] = [kode, b.decode("utf-8", "replace")[:1500]]
    return lap


def ambil():
    kode, b, _ = gh(f"/actions/runs/{os.environ['RUN_LAMA']}/artifacts")
    aid = json.loads(b)["artifacts"][0]["id"]
    # curl: token GitHub tidak ikut terkirim saat dialihkan ke host penyimpanan
    b = subprocess.run(["curl", "-sfL", "-H", "Authorization: Bearer " + os.environ["GITHUB_TOKEN"],
                        f"https://api.github.com/repos/{REPO}/actions/artifacts/{aid}/zip"],
                       stdout=subprocess.PIPE, check=True).stdout
    z = zipfile.ZipFile(io.BytesIO(b))
    return {"file": {n: titip(z.read(n)) for n in z.namelist() if n.endswith(".mp3")}}


mode = sys.argv[1]
xi = {"xi-api-key": os.environ.get("ELEVENLABS_API_KEY", "")}
hasil = {"stok-cari": lambda: cari(xi), "stok": lambda: buat(xi), "stok-ambil": ambil, "stok-cek": lambda: cek(xi)}[mode]()
print("::notice title=Stok suara::laporan " + titip(json.dumps(hasil, ensure_ascii=False).encode()))
