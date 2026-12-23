"""Adegan peta: P=Peta(cfg,F1,F2); P.frame(t,buf). cfg = peta.json. Kamera zoom in terus dari Indonesia ke titik."""
import json,os,ctypes as C,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
H0=os.path.dirname(os.path.abspath(__file__)); W,H=1080,1920; FP=C.POINTER(C.c_float); P_=lambda a:a.ctypes.data_as(FP)
merc=lambda la:np.degrees(np.log(np.tan(np.pi/4+np.radians(la)/2)))
def ss(a,b,x): t=min(1.,max(0.,(x-a)/(b-a))); return t*t*(3-2*t)
class L(C.Structure): _fields_=[('a',FP),('w',C.c_int),('h',C.c_int),('u0',C.c_float),('v0',C.c_float),('s',C.c_float)]
class Peta:
    def __init__(s,cfg,F1,F2):
        s.c=c=json.load(open(cfg)); s.F=(F1,F2); s.T=c['durasi']; s.tu,s.tv=c['titik'][0],-merc(c['titik'][1]); s.K=C.CDLL(os.path.join(H0,'peta.so'))
        s.S0,s.S1=W/c['lebar_awal'],W/c['lebar_akhir']; s.uv0=(c['pusat_awal'][0],-merc(c['pusat_awal'][1])); s.uv1=(s.tu+c.get('geser_akhir',[0,0])[0]/s.S1,s.tv+c.get('geser_akhir',[0,-150])[1]/-s.S1)
        ln=np.log(s.S1/s.S0); br=[s.S0*np.exp(ln*k) for k in(0,.36,.70,1)]; s.lv=[]; s.br=br
        for i in range(3):
            a,b=br[i]*(.86 if i else 1),br[i+1]; q=[s.kam_S(S) for S in np.geomspace(a,b,9)]; m=1.04
            u0=min(u-W/2/S*m for u,v,S in q);u1=max(u+W/2/S*m for u,v,S in q);v0=min(v-H/2/S*m for u,v,S in q);v1=max(v+H/2/S*m for u,v,S in q); sk=b*(1.0 if i<2 else 1.0)
            f=os.path.join(H0,f"cache_{c['nama']}_{i}.npy")
            if not os.path.exists(f):
                from lukis import lukis; g=lukis(u0,u1,v0,v1,sk,seed=11+i*7,unit=(1.0,1.0,1.15)[i]); np.save(f,g.astype(np.float16))
            g=np.ascontiguousarray(np.load(f),np.float32); s.lv.append((L(P_(g),g.shape[1],g.shape[0],u0,v0,sk),g))
        s.kotak=s.label(c['label']); s.nama=s.tulis(c['nama_titik'],c.get('huruf_titik',46))
    def kam_S(s,S):           # titik bergerak lurus menuju tujuan di layar selama zoom
        k=(1/S-1/s.S1)/(1/s.S0-1/s.S1); return s.uv1[0]+(s.uv0[0]-s.uv1[0])*k,s.uv1[1]+(s.uv0[1]-s.uv1[1])*k,S
    def kam(s,t):             # laju zoom tidak pernah nol: 30% rata + 70% halus
        e=min(1.,max(0.,t/s.T)); a,b=s.c.get('tahan',[.06,.94]); m=ss(a,b,e); e=.30*e+.70*m; return s.kam_S(s.S0*(s.S1/s.S0)**e)
    def label(s,tx):
        f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s.c.get('huruf_label',37)); x0,y0,x1,y1=f.getbbox(tx); w,h=x1-x0,y1-y0; bw,bh=w+88,104; k=3
        im=Image.new('RGBA',(bw*k,bh*k),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle([3,3,bw*k-4,bh*k-4],radius=20*k,fill=(9,12,18,205),outline=(156,52,46,255),width=round(2.2*k)); im=im.resize((bw,bh),Image.LANCZOS)
        ImageDraw.Draw(im).text((bw/2,bh/2),tx,font=f,fill=(244,222,184,255),anchor='mm'); return np.asarray(im,np.float32)/255
    def tulis(s,tx,sz):
        f=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf',sz); x0,y0,x1,y1=f.getbbox(tx); w,h=x1-x0+60,y1-y0+60; a=Image.new('L',(w,h),0); ImageDraw.Draw(a).text((30-x0,30-y0),tx,font=f,fill=255); b=Image.new('L',(w,h),0); ImageDraw.Draw(b).text((30-x0,30-y0),tx,font=f,fill=255,stroke_width=4,stroke_fill=255); b=b.filter(ImageFilter.GaussianBlur(5))
        a,b=[np.asarray(q,np.float32)/255 for q in(a,b)]; al=np.maximum(a,np.minimum(1,b*1.15)*.86); return np.dstack([np.stack([.957*a+.02*(1-a),.871*a+.02*(1-a),.722*a+.025*(1-a)],-1),al])
    def tempel(s,o,im,x,y,al):
        x,y=int(round(x)),int(round(y)); h,w=im.shape[:2]; X0,Y0,X1,Y1=max(0,x),max(0,y),min(W,x+w),min(H,y+h)
        if X1<=X0 or Y1<=Y0 or al<=0: return
        q=im[Y0-y:Y1-y,X0-x:X1-x]; a=q[...,3:]*al; o[Y0:Y1,X0:X1]=o[Y0:Y1,X0:X1]*(1-a)+q[...,:3]*a
    def frame(s,t,o):
        u,v,S=s.kam(t); i=0
        while i<2 and S>s.br[i+1]: i+=1
        mix=0.; A=B=s.lv[i][0]
        if i<2: mix=ss(np.log(s.br[i+1]*.86),np.log(s.br[i+1]),np.log(S)); B=s.lv[i+1][0]
        rot=np.radians(1.1)*np.sin(t*.45); den=.5+.5*np.sin(t*4.4-1.2); mun=ss(.25,1.3,t); f=C.c_float; F1,F2=s.F
        gr=np.interp(np.log(S),[np.log(s.S0),np.log(s.S1)],[70,255]); s.K.peta(C.byref(A),C.byref(B),f(mix),2 if S<A.s*.8 else 1,f(u),f(v),f(S),f(rot),f(s.tu),f(s.tv),f(mun*(.40+.13*den)),f(gr),f(.42),f(t),P_(F1),P_(F2),F1.shape[1],F1.shape[0],W,H,P_(o))
        dx,dy=(s.tu-u)*S,(s.tv-v)*S; c_,s_=np.cos(rot),np.sin(rot); px,py=W/2+dx*c_+dy*s_,H/2-dx*s_+dy*c_
        R=130; x0,y0=int(px)-R,int(py)-R; X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(W,x0+2*R),min(H,y0+2*R)
        if X1>X0 and Y1>Y0:
            yy,xx=np.mgrid[Y0:Y1,X0:X1].astype(np.float32); r=np.hypot(xx+.5-px,yy+.5-py); q=o[Y0:Y1,X0:X1]; z=1+.35*ss(.3,1,t/s.T)
            for ph in(0,.5):
                p=(t*.8+ph)%1; a=np.exp(-((r-(12+p*78)*z)/2.0)**2)*.85*(1-p)*mun; q[:]=q*(1-a[...,None])+np.array([.93,.20,.16],np.float32)*a[...,None]
            a=np.clip(13*z+1-r,0,1)*mun; q[:]=q*(1-a[...,None])+np.array([.05,.02,.02],np.float32)*a[...,None]; a=np.clip(10*z-r+.5,0,1)*mun; q[:]=q*(1-a[...,None])+np.array([.88,.15,.12],np.float32)*a[...,None]; a=np.clip(5.2*z-r+.5,0,1)*mun; q[:]=q*(1-a[...,None])+np.array([1.,.90,.74],np.float32)*a[...,None]
        a,b=s.c.get('nama_muncul',[.52,.66]); h_,w_=s.nama.shape[:2]; s.tempel(o,s.nama,px+s.c.get('nama_geser',[14,-34])[0],py+s.c.get('nama_geser',[14,-34])[1]-h_/2,ss(a,b,t/s.T))
        a=s.c.get('label_muncul',.5); h_,w_=s.kotak.shape[:2]; s.tempel(o,s.kotak,(W-w_)/2,s.c.get('label_y',1574)-h_/2,ss(a,a+.5,t))
