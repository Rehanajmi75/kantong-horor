#!/usr/bin/env python3
"""Susun peta_indonesia.npz dari tangkapan peta simplemaps.com (Mercator). u = bujur, v = -lintang Mercator (derajat)."""
import numpy as np,ctypes as C
from subprocess import run,PIPE
K=C.CDLL('./alat.so'); fp=C.POINTER(C.c_float)
def im(i):
    p=f'mentah/{i:02d}.png'; w,h=map(int,run(['ffprobe','-v','error','-show_entries','stream=width,height','-of','csv=p=0',p],stdout=PIPE).stdout.decode().strip().split(','))
    return np.frombuffer(run(['ffmpeg','-v','error','-i',p,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=PIPE).stdout,'u1').reshape(h,w,3).astype(np.float32)
hijau=lambda a:np.clip((255-a[...,0])/(255-111.),0,1)              # 111,155,120 = darat
merc=lambda la:np.degrees(np.log(np.tan(np.pi/4+np.radians(la)/2)))
ID=np.zeros((1520,3840),np.float32)
for i,(x,y) in {0:(40,0),1:(420,0),2:(800,0),3:(40,190),5:(420,190),4:(800,190)}.items(): a=hijau(im(i)); ID[y*4:y*4+a.shape[0],(x-40)*4:(x-40)*4+a.shape[1]]=a
S=19.738; x2u=lambda x:141-(954.25-x)/S; y2v=lambda y:9.157-(314.25-y)/S      # kalibrasi: batas RI-PNG 141 BT, Merauke -9,118
def samp(a,px,py):
    h,w=a.shape; ok=(px>=0)&(px<w-1.01)&(py>=0)&(py<h-1.01); px=np.clip(px,0,w-1.01);py=np.clip(py,0,h-1.01);i=px.astype(int);j=py.astype(int);f=px-i;g=py-j
    return np.where(ok,(a[j,i]*(1-f)+a[j,i+1]*f)*(1-g)+(a[j+1,i]*(1-f)+a[j+1,i+1]*f)*g,0).astype(np.float32)
def grid(u0,u1,v0,v1,r): return np.meshgrid(np.arange(u0,u1,1/r)+.5/r,np.arange(v0,v1,1/r)+.5/r)
def dari_id(U,V): return samp(ID,((954.25-(141-U)*S)-40)*4-.5,(314.25-(9.157-V)*S)*4-.5)
def cocok(A,s0,u0,v0,skala,U,V): return samp(A,((U-u0)*s0)*skala-.5,((V-v0)*s0)*skala-.5)
MYP=(78.5318,99.4798,-7.68222)
PHP=(41.9,126.6-602/41.9,-merc(7.28)-640/41.9)
_X=np.array([1,.9986,.9954,.99,.9822,.973,.96,.9427,.9216,.8962,.8679,.835,.7986,.7597,.7186,.6732,.6213,.5722,.5322]);_Y=np.array([0,.062,.124,.186,.248,.31,.372,.434,.4958,.5571,.6176,.6769,.7346,.7903,.8435,.8936,.9394,.9761,1.])
def robin(U,V,p):          # p = R, cx, cy, bujur tengah -> css px di world.svg
    la=np.degrees(2*np.arctan(np.exp(np.radians(-V)))-np.pi/2); a=abs(la)/5; q=np.arange(19); return p[1]+p[0]*np.interp(a,q,_X)*np.radians(U-p[3]),p[2]-p[0]*1.3523/.8487*np.sign(la)*np.interp(a,q,_Y)
WD=np.concatenate([im(12),im(11)]); g_=WD.mean(-1); WD=(g_<250).astype(np.float32)          # darat 236, garis hitam
def dunia(U,V,p): x,y=robin(U,V,p); return samp(WD,(x-1480)*3.875,(y-280)*3.875)
