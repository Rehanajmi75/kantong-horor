#!/usr/bin/env python3
"""Campur bahan mentah stok suara (MP3 ElevenLabs) menjadi latar siap pakai.

python3 scripts/stok_campur.py FOLDER_MENTAH FOLDER_HASIL
Hasil: WAV 44,1 kHz stereo, -23 LUFS, puncak <= -3 dBFS, awal dan akhir
menyambung (bisa diulang). Celetukan anak dinaikkan nadanya supaya lebih muda,
lalu dibuat jauh dengan filter dan gema. Suara orang nyata tidak ditiru.
"""
import subprocess, sys, wave
import numpy as np
SR = 44100
MEN, OUT = sys.argv[1], sys.argv[2]


def ff(path, af="anull", ss=0, to=99):
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-to", str(to), "-i", path, "-af", af,
                        "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], stdout=subprocess.PIPE, check=True).stdout
    return np.frombuffer(b, "<f4").reshape(-1, 2).astype(float)


def lufs(x):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                        "-af", "ebur128", "-f", "null", "-"], input=x.astype("<f4").tobytes(), stderr=subprocess.PIPE).stderr
    return float(r.decode().rsplit("I:", 1)[1].split()[0])


def gain(x, target): return x * 10 ** ((target - lufs(x)) / 20)


def simpan(nama, x):
    x = gain(x, -23.0)
    k = 10 ** (-3 / 20); p = np.abs(x).max()
    if p > k:                                   # batasi puncak saja, latar tidak ikut turun
        import io
        b = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af",
                            f"alimiter=limit={k}:level=0:attack=4:release=80", "-f", "f32le", "-"],
                           input=x.astype("<f4").tobytes(), stdout=subprocess.PIPE).stdout
        x = np.frombuffer(b, "<f4").reshape(-1, 2).astype(float)
    x = np.clip(x, -k, k)
    with wave.open(f"{OUT}/{nama}.wav", "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
    print(nama, f"{len(x)/SR:.2f} dtk", f"{lufs(x):.1f} LUFS", f"puncak {20*np.log10(np.abs(x).max()):.1f} dB")


def tambal(x, a, b, dari, s=.3):                # ganti detik a-b dengan salinan mulai detik 'dari'
    a, b, d, s = (int(v * SR) for v in (a, b, dari, s)); n = b - a
    w = np.ones(n); r = np.linspace(0, np.pi / 2, s); w[:s] = np.sin(r); w[-s:] = np.cos(r)
    k = np.zeros(n); k[:s] = np.cos(r); k[-s:] = np.sin(r); y = x.copy()
    y[a:b] = x[a:b] * k[:, None] + x[d:d + n] * w[:, None]; return y


def putar(x, awal=.35, akhir=1.5, silang=1.2):  # buang pudaran asli, sambung akhir ke awal
    s = int(silang * SR); x = x[int(awal * SR):len(x) - int(akhir * SR)]
    t = np.linspace(0, np.pi / 2, s)[:, None]
    y = x[s:].copy(); y[-s:] = y[-s:] * np.cos(t) + x[:s] * np.sin(t); return y


def celetuk(nama, ss, to, nada, jauh, pan, dasar):
    lp, gema, turun = {"dekat": (5200, "0.9:0.9:45|95:0.16|0.08", -1), "sedang": (3800, "0.85:0.9:70|150:0.24|0.12", -4),
                       "jauh": (2600, "0.8:0.9:110|210|340:0.34|0.2|0.1", -8)}[jauh]
    r = f"asetrate={int(SR*nada)},aresample={SR},atempo={max(.8, 1/nada**.6):.3f}," if nada != 1 else ""
    x = ff(f"{MEN}/{nama}.mp3", f"{r}highpass=f=260,lowpass=f={lp},apad=pad_dur=0.5,aecho={gema}", ss, to)
    n = int(.03 * SR); e = np.ones(len(x)); e[:n] = np.linspace(0, 1, n); e[-n:] = np.linspace(1, 0, n)
    x = gain(x * e[:, None], dasar + 5 + turun)
    return x * np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * 2 ** .5


def rakit(nama, mentah, daftar, hp, saring="", ganti=None):
    x = ff(f"{MEN}/{mentah}.mp3", f"highpass=f={hp}:p=2,lowpass=f=9000{saring}")
    if ganti:
        x = tambal(x, *ganti)
    x = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af",
                        "dynaudnorm=f=500:g=9:m=4:p=0.6", "-f", "f32le", "-"], input=x.astype("<f4").tobytes(),
                       stdout=subprocess.PIPE, check=True).stdout
    d = gain(np.frombuffer(x, "<f4").reshape(-1, 2).astype(float), -24.0)
    simpan(nama + "_tanpa-celetukan", putar(d))
    y = d.copy()
    for t, c, ss, to, nada, jauh, pan in daftar:
        x = celetuk(c, ss, to, nada, jauh, pan, -24.0); i = int(t * SR); x = x[:len(y) - i]; y[i:i + len(x)] += x
        print("   ", f"{t:5.1f}-{t+len(x)/SR:4.1f}", c, jauh)
    simpan(nama, putar(y))


A = "celetuk_anak_"; P = "celetuk_pasar_"
rakit("anak-main-kampung_v1", "mentah_anak-main-kampung_a", [
    (2.0, A + "ceria", 0, 9, 1.1, "sedang", -.5), (7.6, A + "alqis", 0, 1.95, 1.45, "jauh", .6),
    (10.4, A + "cahaya", 0, 1.4, 1.2, "sedang", .2), (13.4, A + "damayanti", 0, 4.1, 1.1, "jauh", -.3)], 140,
      ",equalizer=f=1130:t=h:w=200:g=-15:enable='between(t,5.2,7)'")
rakit("anak-main-kampung_v2", "mentah_anak-main-kampung_b", [
    (2.8, A + "cahaya", 2.15, 6.6, 1.2, "jauh", .4), (9.8, A + "alqis", 2.2, 5.5, 1.45, "sedang", -.6),
    (13.9, A + "ceria", 0, 9, 1.15, "jauh", .1)], 140,
      ganti=(7.6, 9.8, 12.6))   # tutup bel sepeda yang terlalu menonjol
rakit("pasar-tradisional_v1", "mentah_pasar-tradisional", [
    (1.8, P + "penjual-ratih", 0, 9, 1, "sedang", -.5), (7.0, P + "pembeli-ningsih", 0, 5.1, 1, "dekat", .15),
    (9.2, P + "penjual-ratih", 0, 1.85, 1.0, "jauh", -.7), (12.5, P + "penjual-putra", 0, 9, 1, "sedang", .5)], 100)
