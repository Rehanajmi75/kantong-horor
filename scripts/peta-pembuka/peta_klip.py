#!/usr/bin/env python3
"""Klip pembuka peta mandiri. python3 peta_klip.py peta-epXX.json KELUAR.mp4   |   python3 peta_klip.py peta-epXX.json cek.png 0.5,2.5,5.5
Butuh: numpy, pillow, ffmpeg, gcc (sekali: lihat README). Tanpa suara dan tanpa subtitle, 1080x1920, 24 fps."""
import sys,json,numpy as np
from subprocess import Popen,PIPE
from petascene import Peta,W,H
from PIL import Image
def noise(h,w,beta,seed,ar):          # derau yang menyambung di tepinya
    r=np.random.default_rng(seed); f=np.sqrt((np.fft.fftfreq(h)[:,None]*h*ar)**2+(np.fft.rfftfreq(w)[None]*w)**2);f[0,0]=1
    s=np.fft.rfft2(r.standard_normal((h,w)))*f**(-beta); s[0,0]=0; n=np.fft.irfft2(s,s=(h,w)); lo,hi=np.percentile(n,[2,98]); return np.ascontiguousarray(np.clip((n-lo)/(hi-lo),0,1),np.float32)
Y,X=np.mgrid[0:H,0:W].astype(np.float32); s_=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
VIG=((1-.40*s_(.55,1.12,np.sqrt(((X-W/2)/W*1.15)**2+((Y-H/2)/H)**2)*1.45))*(1-.20*s_(1350,1700,Y)))[...,None]
p=Peta(sys.argv[1],noise(1024,2160,1.75,1,2.2),noise(1024,2160,1.6,2,2.6)); o=np.zeros((H,W,3),np.float32); rg=np.random.default_rng(1); G=[rg.normal(0,.007,(H,W,1)).astype(np.float32) for _ in range(6)]
def gambar(t,n): p.frame(t,o); return (np.clip((o*VIG+G[n%6])*s_(0,.8,t),0,1)*255+.5).astype('u1')
if len(sys.argv)>3: Image.fromarray(np.concatenate([gambar(float(t),i)[::2,::2] for i,t in enumerate(sys.argv[3].split(','))],1)).save(sys.argv[2])
else:
    q=Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',sys.argv[2]],stdin=PIPE)
    for f in range(round(p.T*24)): q.stdin.write(gambar(f/24,f).tobytes())
    q.stdin.close(); q.wait()
