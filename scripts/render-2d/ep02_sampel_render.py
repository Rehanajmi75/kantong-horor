import sys,numpy as np
from subprocess import run,Popen,PIPE
W,H,FPS=1080,1920,24
XF0,XF1,END=13.5,14.2,27.5
rng=np.random.default_rng(7)
def img(p):
    b=run(['ffmpeg','-v','error','-i',p,'-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-'],stdout=PIPE).stdout
    return np.frombuffer(b,'u1').reshape(H,W,3).astype(np.float32)/255
Y,X=np.mgrid[0:H,0:W].astype(np.float32)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def blur(m,s):
    fy=np.fft.fftfreq(H)[:,None];fx=np.fft.rfftfreq(W)[None]
    return np.fft.irfft2(np.fft.rfft2(m)*np.exp(-2*(np.pi*s)**2*(fx**2+fy**2)),s=(H,W)).astype(np.float32)
def ell(cx,cy,rx,ry,soft=.35):
    d=np.sqrt(((X-cx)/rx)**2+((Y-cy)/ry)**2); return 1-ss(1-soft,1+soft,d)
def noise(h,w,beta,seed,ar=1.0):
    r=np.random.default_rng(seed); f=np.sqrt((np.fft.fftfreq(h)[:,None]*h*ar)**2+(np.fft.rfftfreq(w)[None]*w)**2);f[0,0]=1
    s=np.fft.rfft2(r.standard_normal((h,w)))*f**(-beta); s[0,0]=0
    n=np.fft.irfft2(s,s=(h,w)); lo,hi=np.percentile(n,[2,98]); return np.clip((n-lo)/(hi-lo),0,1).astype(np.float32)
def samp(src,mx,my):
    mx=np.clip(mx,0,W-1.001);my=np.clip(my,0,H-1.001);x0=mx.astype(np.int32);y0=my.astype(np.int32)
    fx=mx-x0;fy=my-y0;i=y0*W+x0;s=src.reshape(H*W,-1)
    if s.shape[1]>1: fx=fx[...,None];fy=fy[...,None]
    g=lambda k:(s[k] if s.shape[1]>1 else s[k][...,0])
    return (g(i)*(1-fx)+g(i+1)*fx)*(1-fy)+(g(i+W)*(1-fx)+g(i+W+1)*fx)*fy
NW=2160; F1=noise(1024,NW,1.75,1,2.2);F2=noise(1024,NW,1.6,2,2.6)
def fog(sx,sy,t,vx,scale):   # wrap-around lookup of drifting noise
    out=np.zeros_like(sx)
    for n,v,k,w in ((F1,vx,scale,.6),(F2,-vx*.55,scale*1.7,.4)):
        u=(sx*k+v*t*k)%NW; q=(sy*k*1.2+7*np.sin(t*.25)+300)%1024
        x0=u.astype(np.int32);y0=q.astype(np.int32);fx=u-x0;fy=q-y0;x1=(x0+1)%NW;y1=(y0+1)%1024;x0%=NW;y0%=1024
        out+=w*((n[y0,x0]*(1-fx)+n[y0,x1]*fx)*(1-fy)+(n[y1,x0]*(1-fx)+n[y1,x1]*fx)*fy)
    return out
def sway(sx,sy,t,cx,cy,R,amp,sp,ph,mask):
    dx=sx-cx;dy=sy-cy;r=np.sqrt(dx*dx+dy*dy)+1;an=np.arctan2(dy,dx)
    k=mask*np.clip(r/R,0,1.2)**1.6*amp*(np.sin(t*sp+ph+an*1.3)+.45*np.sin(t*sp*1.9+an*3.1+ph*2))
    return -dy/r*k, dx/r*k
class Scene:
    def __init__(s,n):
        s.n=n; s.im=img(f'in/{n}.png')
        r,g,b=s.im[...,0],s.im[...,1],s.im[...,2]; ground=ss(1120,1900,Y)
        if n=='CS01':
            s.near=blur(np.maximum.reduce([ell(860,560,420,560),ell(960,1080,230,330),ell(680,960,270,260)*.75]).astype(np.float32),30)
            s.depth=np.clip(blur(np.maximum(np.maximum(s.near*.75,ground),ell(170,1080,260,180)*.35),25),0,1)
            s.sky=blur((ss(.03,.10,b-np.maximum(r,g)*1.0)*(1-ss(820,980,Y))).astype(np.float32),2.5)
            s.sw=[(900,850,620,17,.95,0.,blur((ell(800,520,480,470)*(1-ss(820,980,Y))).astype(np.float32),25)),
                  (668,985,330,9,1.2,1.7,blur((ell(570,900,270,270)*(1-ss(960,1060,Y))).astype(np.float32),18)),
                  (790,1290,150,5,1.4,.6,blur(ell(800,1310,150,100),14)),
                  (118,770,110,5,1.1,2.2,blur(ell(118,770,110,85),10)),(273,865,70,3,1.3,.4,blur(ell(273,865,65,50),8))]
            s.fm=blur((ss(1080,1230,Y)*(1-.55*ss(1500,1800,Y))+.5*ell(330,1170,420,70)).astype(np.float32),35)
            s.fcol=np.array([.47,.54,.62],np.float32)
        else:
            s.near=ground*0
            hs=blur(ell(530,920,440,320,.2),25)
            s.depth=np.clip(blur(np.maximum(np.maximum(hs*.30,ground*1.0),ell(630,1290,130,120)*.42),25),0,1)
            s.sky=blur((ss(-.02,.05,b-g)*(1-ss(600,720,Y))).astype(np.float32),4)
            s.sw=[(238,490,125,8,1.15,.3,blur(ell(238,500,125,120),10)),(885,575,125,8,1.05,2.,blur(ell(885,580,125,125),10)),
                  (62,930,170,6,.9,1.,blur(ell(62,880,150,150),14)),(1015,915,170,6,.95,2.7,blur(ell(1010,890,125,150),14)),
                  (120,1440,130,6,1.3,.9,blur(ell(120,1400,140,100),12)),(1010,1340,120,5,1.2,1.4,blur(ell(1015,1310,90,100),12))]
            s.head=blur(ell(630,1225,42,40,.3),7); s.torso=blur(ell(605,1285,48,55,.3),9)
            s.ball=blur(ell(687,1342,27,27,.25),3); s.arm=blur(ell(665,1310,42,26,.4),8)
            s.fm=blur((.55*ss(1080,1180,Y)*(1-ss(1230,1330,Y))+.25*ss(1500,1700,Y)).astype(np.float32),35)
            s.fcol=np.array([.52,.53,.56],np.float32)
        g=np.random.default_rng(3); k=34
        s.p=np.c_[g.uniform(0,W,k),g.uniform(500,1700,k),g.uniform(4,16,k),g.uniform(-9,4,k),g.uniform(1.3,3.4,k),g.uniform(0,6.3,k),g.uniform(.10,.34,k)]
    def frame(s,t,T):
        e=np.clip(t/T,0,1); e=.5*e+.5*(e*e*(3-2*e))
        hx,hy=2.2*np.sin(t*.7)+1.2*np.sin(t*1.63+1),1.8*np.sin(t*.55+2)+1*np.sin(t*1.41)
        if s.n=='CS01': z=1.03+.27*e; cx,cy=540+175*e,960+15*e; px,py=-38*(e-.4),10*(e-.5)
        else: z=1.05+.19*e; cx,cy=500+75*e,985+85*e; px,py=34*(e-.5),9*(e-.5)
        hw,hh=W/2/z,H/2/z; cx=np.clip(cx,hw+4,W-hw-4);cy=np.clip(cy,hh+4,H-hh-4)
        sx=(X-W/2+hx)/z+cx; sy=(Y-H/2+hy)/z+cy
        d=samp(s.depth[...,None],sx,sy); sx=sx+(d-.35)*px; sy=sy+(d-.35)*py
        ox=np.zeros_like(sx);oy=np.zeros_like(sy); gust=.65+.35*np.sin(t*.43+.5)
        for c in s.sw:
            m=samp(c[6][...,None],sx,sy); a,b=sway(sx,sy,t,c[0],c[1],c[2],c[3]*gust,c[4],c[5],m); ox+=a;oy+=b
        qx,qy=sx+ox,sy+oy
        if s.n=='CS02':
            roll=np.sin(t*1.15)+.3*np.sin(t*2.1+1)
            mb=samp(s.ball[...,None],sx,sy);ma=samp(s.arm[...,None],sx,sy);mh=samp(s.head[...,None],sx,sy);mt=samp(s.torso[...,None],sx,sy)
            th=.16*roll*mb; bx,by=sx-687,sy-1342
            qx+=-th*by-3.2*roll*np.maximum(mb,ma*.8); qy+=th*bx
            nod=np.sin(t*.8+.6); qx+=mh*(1.8*nod); qy+=mh*(1.6*np.sin(t*.8))+mt*1.0*np.sin(t*1.6)
        o=samp(s.im,qx,qy)
        # awan berarak di langit
        sk=samp(s.sky[...,None],qx,qy); c=fog(sx,sy,t,-15 if s.n=='CS01' else -11,.8)
        o*=(1+sk*(c-.52)*(.62 if s.n=='CS01' else .42))[...,None]
        if s.n=='CS01':
            fl=.72+.18*np.sin(t*7.3)*np.sin(t*2.9)+.10*np.sin(t*13.1+1)-.45*float(np.exp(-((t-6.6)/.10)**2)+np.exp(-((t-6.95)/.07)**2))
            r2=(sx-396)**2+(sy-1096)**2; o+=((np.exp(-r2/(2*13**2))*.42+np.exp(-r2/(2*75**2))*.15)*max(fl,.05))[...,None]*np.array([1,.62,.22],np.float32)
            r2=(sx-292)**2+(sy-335)**2; o+=(np.exp(-r2/(2*115**2))*(.05+.035*np.sin(t*.8))*sk)[...,None]*np.array([.85,.9,1],np.float32)
            o*=(1.06-.10*e)
        else:
            k=ss(.15,1,e)   # cahaya sore turun menuju magrib
            o=o*(np.array([1.08,1.05,1.05],np.float32)*(1-k)+np.array([.66,.72,.86],np.float32)*k)
        # kabut bergulir, dua kedalaman
        f=fog(sx*(1+.0*d),sy,t,30,.62); f2=fog(sx+400,sy+200,t,-52,.42)
        m=samp(s.fm[...,None],sx,sy); a=m*(ss(.38,.88,f)*.50+ss(.48,.95,f2)*.34)*(1 if s.n=='CS01' else .8)
        lum=1 if s.n=='CS01' else 1-.3*e
        o=o*(1-a[...,None])+a[...,None]*s.fcol*lum
        # debu halus
        for x,y,vx,vy,r,ph,al in s.p:
            u=((x+vx*t+9*np.sin(t*.6+ph))%(W+40))-20; v=(y+vy*t+6*np.sin(t*.9+ph))%H; R=int(r*3)+2
            xa,xb,ya,yb=max(int(u)-R,0),min(int(u)+R,W),max(int(v)-R,0),min(int(v)+R,H)
            if xb>xa and yb>ya:
                g=np.exp(-((X[ya:yb,xa:xb]-u)**2+(Y[ya:yb,xa:xb]-v)**2)/(2*r*r))*al*(.5+.5*np.sin(t*1.3+ph)); o[ya:yb,xa:xb]+=g[...,None]*np.array([.62,.62,.55],np.float32)
        return o
VIG=(1-.42*ss(.55,1.12,np.sqrt(((X-W/2)/W*1.15)**2+((Y-H/2)/H)**2)*1.45))*(1-.22*ss(1350,1700,Y))
def main(a,b,out):
    s1=Scene('CS01') if a/FPS<XF1 else None; s2=Scene('CS02') if b/FPS>XF0 else None
    p=Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','10','-threads','1','-pix_fmt','yuv420p',out],stdin=PIPE)
    r=np.random.default_rng(a)
    for i in range(a,b):
        t=i/FPS
        if t<XF0:o=s1.frame(t,XF1)
        elif t>=XF1:o=s2.frame(t-XF0,END-XF0)
        else:
            k=float(ss(XF0,XF1,np.float32(t)));o=s1.frame(t,XF1)*(1-k)+s2.frame(t-XF0,END-XF0)*k
        g=float(ss(0,.8,np.float32(t))*(1-ss(END-1.6,END-.05,np.float32(t))))
        o=o*VIG[...,None]*g+r.normal(0,.007,(H,W,1)).astype(np.float32)*g
        p.stdin.write((np.clip(o,0,1)*255+.5).astype('u1').tobytes())
    p.stdin.close();p.wait()
if __name__=='__main__': main(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])
