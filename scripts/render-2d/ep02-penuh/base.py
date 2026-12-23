import numpy as np
from subprocess import run,PIPE
W,H=1080,1920
def load(p,vf=None,w=W,h=H):
    b=run(['ffmpeg','-v','error','-i',p]+(['-vf',vf] if vf else [])+['-f','rawvideo','-pix_fmt','rgb24','-'],stdout=PIPE,check=True).stdout
    return np.frombuffer(b,'u1').reshape(h,w,3).astype(np.float32)/255
def save(p,a):
    a=(np.clip(a,0,1)*255+.5).astype('u1'); run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{a.shape[1]}x{a.shape[0]}','-i','-','-frames:v','1',p],input=a.tobytes(),check=True)
Y,X=np.mgrid[0:H,0:W].astype(np.float32)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def blur(m,s):
    if m.ndim==3: return np.stack([blur(m[...,k],s) for k in range(m.shape[2])],-1)
    h,w=m.shape;p=int(s*3)+1; q=np.pad(m,p,mode='edge'); fy=np.fft.fftfreq(q.shape[0])[:,None];fx=np.fft.rfftfreq(q.shape[1])[None]
    return np.fft.irfft2(np.fft.rfft2(q)*np.exp(-2*(np.pi*s)**2*(fx**2+fy**2)),s=q.shape)[p:p+h,p:p+w].astype(np.float32)
def ell(cx,cy,rx,ry,soft=.35): return (1-ss(1-soft,1+soft,np.sqrt(((X-cx)/rx)**2+((Y-cy)/ry)**2))).astype(np.float32)
def poly(pts,sm=1.5):
    m=np.zeros((H,W),bool); n=len(pts)
    for i in range(n):
        (x0,y0),(x1,y1)=pts[i],pts[(i+1)%n]
        if y0==y1: continue
        c=((Y>=min(y0,y1))&(Y<max(y0,y1)))&(X<(Y-y0)*(x1-x0)/(y1-y0)+x0); m^=c
    return blur(m.astype(np.float32),sm)
def lum(a): return a@np.array([.3,.59,.11],np.float32)
def crop(a,x,y,w,flip=False):   # potong area w x w*16/9 lalu perbesar ke 1080x1920 (lanczos + penajaman ringan)
    h=round(w*16/9); c=a[y:y+h,x:x+w]
    b=(np.clip(c,0,1)*65535).astype('<u2').tobytes()
    r=run(['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','rgb48le','-s',f'{c.shape[1]}x{c.shape[0]}','-i','-','-vf',f'scale={W}:{H}:flags=lanczos,unsharp=5:5:0.7:3:3:0'+(',hflip' if flip else ''),'-f','rawvideo','-pix_fmt','rgb48le','-'],input=b,stdout=PIPE,check=True).stdout
    o=np.frombuffer(r,'<u2').reshape(H,W,3).astype(np.float32)/65535
    g=np.random.default_rng(5).standard_normal((H,W)).astype(np.float32); g=blur(g,1.1); g/=g.std()   # serat kertas
    return o*(1+.035*g[...,None])
def grade(a,sat=1.,mul=(1,1,1),gam=1.,lift=(0,0,0)):
    l=lum(a)[...,None]; a=np.clip(l+(a-l)*sat,0,1)**gam; return a*np.array(mul,np.float32)*(1-np.array(lift,np.float32))+np.array(lift,np.float32)
