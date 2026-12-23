#!/usr/bin/env python3
"""peta_data.npz: jarak bertanda (derajat) ke garis pantai, batas negara, dan peta provinsi (komponen darat)."""
from data import *
R=100; U0,U1,V0,V1=92.,145.5,-10.,15.; U,V=grid(U0,U1,V0,V1,R); h,w=U.shape
B,T=np.load('bn.npy'),np.load('tl.npy'); f=lambda i,p,U,V,c=None:samp(hijau(im(i))[:,:c],(U-p[1])*p[0],(V-p[2])*p[0])
def edt(src): a=np.where(src,0,1e10).astype(np.float32,order='C'); K.edt(a.ctypes.data_as(fp),*a.shape); return np.sqrt(a)
def sdf(al):       # jarak bertanda subpiksel dari alpha halus; + di dalam
    m=al>.5; d=np.where(m,edt(~m)-.5,-(edt(m)-.5)); n=abs(d)<1.2; d[n]=np.clip((al[n]-.5)*1.4,-1.2,1.2)*.5+d[n]*.5; return d.astype(np.float32)
I=dari_id(U,V); m=I>.5
lab=np.zeros((h,w),np.int32,order='C'); er=I>.75; n=K.label(np.ascontiguousarray(er,np.uint8).ctypes.data,h,w,lab.ctypes.data_as(C.POINTER(C.c_int)))
ar=np.bincount(lab.ravel(),minlength=n+1); ar[0]=0; print(n,'komponen; besar:',(ar>900).sum())
# isi garis batas provinsi: piksel putih yang diapit dua provinsi besar berbeda
big=np.where(ar[lab]>900,lab,0); L=big.copy()
for _ in range(4):
    for ax,s in((0,1),(0,-1),(1,1),(1,-1)): q=np.roll(L,s,ax); L=np.where(L==0,q,L)
dif=np.zeros((h,w),bool)
for ax in(0,1): q=np.roll(L,1,ax); e=(L!=q)&(L>0)&(q>0); dif|=e|np.roll(e,-1,ax)
gar=dif&~m
for _ in range(3): gar|=(np.roll(gar,1,0)|np.roll(gar,-1,0)|np.roll(gar,1,1)|np.roll(gar,-1,1))&~m&(L>0)
IF=np.where(gar,1,I).astype(np.float32)
MY=np.maximum(f(6,MYP,U,V),f(7,B,U,V))>.4
for _ in range(3): MY|=np.roll(MY,1,0)|np.roll(MY,-1,0)|np.roll(MY,1,1)|np.roll(MY,-1,1)
for _ in range(3): MY&=np.roll(MY,1,0)&np.roll(MY,-1,0)&np.roll(MY,1,1)&np.roll(MY,-1,1)
MY=np.where(MY&(IF<.3),np.maximum(f(6,MYP,U,V),np.where(edt(~MY)>1.6,1,0)),f(6,MYP,U,V))
A=np.maximum.reduce([IF,MY,f(7,B,U,V),f(9,T,U,V),f(8,PHP,U,V,700)]); W=dunia(U,V,np.load('robin.npy'))
jauh=edt(A>.5)>.45*R; boleh=((U>141.02)|(V<-6.0)&(U<112)|(V>10.8)); jauh|=(U<103)&(V<-5.6)&(edt(A>.5)>.02*R); P=W*(boleh&((U>141.0)|jauh)); PG=(W>.5)&(U>140.6)&(V>1.5)
al=np.maximum(A,P); al=np.where((U>=140.9)&(U<=141.4)&(np.roll(IF,int(.45*R),1)>.5),1,al)      # sambung ke PNG
# tutup celah tipis di batas darat Malaysia-Indonesia
c=al>.5; g=c.copy()
for _ in range(2): g|=np.roll(g,1,0)|np.roll(g,-1,0)|np.roll(g,1,1)|np.roll(g,-1,1)
for _ in range(2): g&=np.roll(g,1,0)&np.roll(g,-1,0)&np.roll(g,1,1)&np.roll(g,-1,1)
asing=np.maximum(al-IF,0)>.5; dk=edt(asing)<4; di=edt(IF>.5)<4; al=np.where(g&dk&di,1,al).astype(np.float32)
def tambal(x):      # hapus lubang air kecil (bekas batas/danau mungil) di dalam daratan
    m=np.ascontiguousarray(x<=.5,np.uint8); l=np.zeros((h,w),np.int32,order='C'); n=K.label(m.ctypes.data,h,w,l.ctypes.data_as(C.POINTER(C.c_int))); a=np.bincount(l.ravel(),minlength=n+1); a[0]=10**9; return np.where(a[l]<160,1,x).astype(np.float32)
al=tambal(al); IF=np.where((al>.99)&(IF<=.5)&(edt(IF>.5)<9)&~asing,1,IF).astype(np.float32); IF=tambal(IF)
sl=sdf(al)/R; si=sdf(IF)/R; dp=np.minimum(edt(dif&(U<130.5)),255)/R
lab2=np.where(ar[lab]>0,lab,0)
r2=16; Ul,Vl=grid(60.,172.,-46.,46.,r2); sw=sdf(dunia(Ul,Vl,np.load('robin.npy')))/r2
np.savez_compressed('peta_data.npz',sl=sl.astype(np.float16),si=si.astype(np.float16),dp=dp.astype(np.float16),lab=lab2.astype(np.int16),sw=sw.astype(np.float16),kotak=np.array([U0,V0,R,60.,-46.,r2]))
o=np.stack([np.clip(sl*8+.5,0,1),np.clip(si*8+.5,0,1),np.clip(1-dp*60,0,1)],-1)[::3,::3]; o=(o*255).astype('u1'); run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{o.shape[1]}x{o.shape[0]}','-i','-','cek3.png'],input=o.tobytes())
