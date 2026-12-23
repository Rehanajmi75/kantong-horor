#!/usr/bin/env python3
"""Lukis peta tinta kuno dari peta_data.npz. lukis(u0,u1,v0,v1,skala,benih) -> gambar float RGB. Pantai dan batas dari data asli; gunung, sungai, hutan, ombak = hiasan gambar tangan."""
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
D=np.load(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'peta_data.npz')); U0,V0,R,UL,VL,RL=D['kotak']; SL,SI,DP,SW=[D[k].astype(np.float32) for k in('sl','si','dp','sw')]
merc=lambda la:np.degrees(np.log(np.tan(np.pi/4+np.radians(la)/2)))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def bik(a,x,y,luar):          # B-spline kubik, halus saat diperbesar; dipisah per sumbu (grid teratur)
    def ax(p,n):
        i=np.floor(p).astype(int); f=(p-i).astype(np.float32); w=np.stack([(1-f)**3,3*f**3-6*f**2+4,-3*f**3+3*f**2+3*f+1,f**3])/6; return np.clip(i[None]+np.arange(-1,3)[:,None],0,n-1),w
    j,wy=ax(y,a.shape[0]); i,wx=ax(x,a.shape[1]); j0,j1=j.min(),j.max()+1; s=a[j0:j1]; s=sum(s[:,i[k]]*wx[k] for k in range(4)); o=sum(s[j[k]-j0]*wy[k][:,None] for k in range(4))
    if luar is not None: o[:, (x<0)|(x>a.shape[1]-1)]=luar; o[(y<0)|(y>a.shape[0]-1)]=luar
    return o
def noise(h,w,sk,seed,okt=5,g=.55):
    r=np.random.default_rng(seed); o=np.zeros((h,w),np.float32); a=1.;t=0.
    for k in range(okt):
        s=sk/2**k; gh,gw=int(h/s)+4,int(w/s)+4; n=r.random((gh,gw)).astype(np.float32); o+=a*bik(n,np.arange(w)/s+1,np.arange(h)/s+1,None); t+=a; a*=g
        if s<3: break
    o/=t; return np.clip((o-.5)*2.6+.5,0,1)
G=lambda *p,w=.35:(p,w)
GUNUNG=[G((95.4,5.3),(96.5,4.6),(97.5,3.8),(98.4,2.9),(98.9,2.2),(99.4,1.3),(100,.5),(100.5,-.4),(101,-1.2),(101.6,-2),(102.2,-2.9),(103,-4),(103.8,-4.9),(104.5,-5.4)),
 G((106.2,-6.75),(106.9,-6.8),(107.6,-7.2),(108.4,-7.05),(109.2,-7.25),(110,-7.4),(110.45,-7.5),(111.2,-7.65),(112.5,-7.8),(113,-8),(114.2,-8.1),w=.2),G((115.2,-8.3),(115.5,-8.35),w=.12),G((116.4,-8.4),(116.5,-8.4),w=.12),G((117.2,-8.6),(118.2,-8.5),w=.13),G((120.2,-8.6),(121.8,-8.7),(122.8,-8.5),w=.13),
 G((111.3,-.9),(112.6,-.75),(113.5,-.3),(113.9,.3)),G((112.2,1.35),(113.2,1.45),(114.2,1.45),(114.8,1.7),(115.1,2.3),(115.4,3),(115.7,3.6),(115.85,4.3),(116.2,5.1),(116.6,6),w=.42),G((114.2,.9),(115.2,1.1),(116.2,1.45),(116.9,1.4),w=.3),G((115.75,-2.0),(115.5,-2.8),(115.25,-3.5),w=.16),
 G((119.9,-3.3),(119.7,-2.6),(120.1,-1.8),(120.1,-.9),(120.05,.3),(120.9,.95),(122,.75),(123.5,.72),(124.6,1),w=.25),G((121.2,-2.6),(121.8,-3.4),(122,-3.9),w=.25),G((121.4,-1.3),(122.4,-1.05),w=.22),G((119.9,-4.4),(119.95,-5.35),w=.18),
 G((127.7,1.3),(127.95,.5),w=.16),G((128.6,-3.1),(129.6,-3.15),(130.2,-3.3),w=.15),G((123.9,-9.8),(124.6,-9.5),(125.6,-8.9),w=.2),G((132.4,-.85),(133.5,-1),(134,-1.3),w=.3),G((135.4,-3.7),(136.8,-4),(138,-4.15),(139.2,-4.4),(140.3,-4.7),(141.5,-5),(143,-5.5),(145,-6.2),(147,-7.5),w=.45),
 G((101.2,5.5),(101.4,4.6),(101.8,3.7),w=.35),G((98.6,16),(98.8,13),(99,10),w=.4),G((104.5,18),(106.5,16),(108,13),w=.5),G((120.8,17.5),(120.9,16),w=.4),G((124.9,8),(125.4,7),w=.35)]
SUNGAI=[[(109.15,-.1),(109.9,-.15),(110.5,.05),(111.5,.05),(112.4,.65),(113.2,.85),(113.8,1)],[(117.45,-.65),(116.9,-.5),(116.3,-.25),(115.7,.25),(115.2,.7),(114.6,1.05)],[(114.5,-3.4),(114.75,-2.4),(114.9,-1.7),(114.9,-.8),(114.3,-.1)],[(114,-3.2),(114.1,-2.3),(113.7,-1.5),(113.5,-.7)],[(113,-3),(112.9,-2),(112.6,-1.2)],[(110.1,-2.9),(111.2,-2),(111.6,-1.2)],
 [(117.55,2.85),(117.1,2.8),(116.6,2.75),(116.2,2.5),(115.8,2.25),(115.5,1.9),(115.1,1.75)],[(116.2,2.5),(115.9,2.8),(115.7,3.1)],[(117.35,3.5),(116.9,3.55),(116.5,3.35),(116.15,3.3),(115.9,3.5)],[(116.5,3.35),(116.3,3.05)],[(117.3,3.85),(116.9,3.85),(116.5,4),(116.15,4.1)],[(117.65,2.15),(117.3,2.1),(116.9,1.95),(116.6,1.65)],[(118,1.05),(117.5,1),(117.1,1.1)],[(118.2,5.6),(117.5,5.4),(117,5.2)],
 [(111.3,2.4),(111.9,2.1),(112.8,2),(113.6,2.1),(114.2,2.2)],[(114,4.5),(114.1,4),(114.4,3.5),(114.9,3.1)],[(112.2,2.8),(112.9,2.7)],[(110.6,1.5),(110.9,1.15)],
 [(104.9,-2.4),(104.75,-3),(104.2,-3.2),(103.4,-3.5)],[(104.2,-1.1),(103.6,-1.6),(102.8,-1.6),(102.1,-1.5)],[(103.6,-.4),(102.6,-.4),(101.8,-.3)],[(102.9,.5),(102,.3),(101,.3)],[(102.1,1.1),(101.6,.7),(100.9,.8)],[(100.9,2.2),(100.6,1.5),(100.3,1)],[(105.8,-4.5),(105,-4.6)],[(97.9,2.4),(98,3.1)],
 [(138,-1.5),(138.1,-2.3),(137.2,-3),(136.5,-3.2)],[(138.1,-2.3),(139,-2.9),(140,-3.4)],[(139.1,-7.1),(140,-6.5),(140.6,-5.8)],[(138.4,-5.6),(138.7,-4.9)],[(112.6,-7),(111.9,-7.1),(111,-7.4)],[(120.1,-4.1),(120.1,-3.6)]]
def rapat(p,n=40):
    p=np.array(p,float); L=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; t=np.linspace(0,L[-1],max(2,int(L[-1]*n))); q=np.stack([np.interp(t,L,p[:,k]) for k in(0,1)],1)
    for _ in range(3): q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4
    return q
def lukis(u0,u1,v0,v1,s,seed=1,unit=1.,gun=1.):
    """unit = ukuran tanda gambar (gunung, garis) dalam piksel relatif"""
    w,h=int((u1-u0)*s),int((v1-v0)*s); u=u0+(np.arange(w)+.5)/s; v=v0+(np.arange(h)+.5)/s; rg=np.random.default_rng(seed)
    sl=bik(SL,(u-U0)*R-.5,(v-V0)*R-.5,np.nan); lo=bik(SW,(u-UL)*RL-.5,(v-VL)*RL-.5,-9); q=np.isnan(sl); sl[q]=lo[q]; si=bik(SI,(u-U0)*R-.5,(v-V0)*R-.5,-9); dp=bik(DP,(u-U0)*R-.5,(v-V0)*R-.5,9)
    n1,n2,n3,n4=noise(h,w,260*unit,seed),noise(h,w,90*unit,seed+1),noise(h,w,620*unit,seed+2),noise(h,w,14*unit,seed+3,3)
    d=sl*s/unit+(n4-.5)*1.8                                   # jarak pantai dalam piksel, sedikit bergetar spt tangan
    # laut
    c=lambda *a:np.array(a,np.float32); mx=lambda a,b,t:a+(b-a)*t[...,None]
    sea=mx(c(.070,.088,.120),c(.150,.178,.225),np.clip(n1*.7+n3*.45,0,1)); kab=ss(.52,.95,n3*.55+n2*.45); sea=mx(sea,c(.33,.37,.42),kab*.55)
    dekat=np.exp(np.minimum(d,0)/(58))*(.55+.6*n2); sea=mx(sea,c(.40,.44,.47),np.clip(dekat*.8,0,1))
    for r0,lb,al in((-9,1.3,.55),(-17,1.1,.42),(-27,.9,.25)): sea*=1-(np.exp(-((d-r0-(n2-.5)*5)/lb)**2)*al*ss(.36,.5,n1*.4+n4*.6))[...,None]
    sea+=(np.exp(-((d+4.6)/1.7)**2)*.13)[...,None]
    # darat
    ind=ss(-.8,.8,si*s/unit); tn=mx(c(.36,.285,.205),c(.255,.255,.175),ss(.3,.75,n1*.6+n2*.5)); tn=mx(tn,c(.45,.36,.25),ss(.62,.95,n2)*.45); as_=mx(c(.17,.165,.155),c(.215,.205,.185),n2)
    land=as_+(tn-as_)*ind[...,None]; land*=(1-.38*np.exp(-np.maximum(d,0)/16))[...,None]*(.86+.28*n4)[...,None]
    img=sea+(land-sea)*ss(-.7,.7,d)[...,None]
    vv=v[:,None]; tepi=np.maximum(ss(17,27,vv),ss(-17,-29,vv))[...,None]*.93; 
    # lapisan gambar tangan
    P=2 if w*h<6e6 else 1; ink=Image.new('L',(w*P,h*P),0); lit=Image.new('L',(w*P,h*P),0); hij=Image.new('L',(w*P,h*P),0); di,dl,dh=map(ImageDraw.Draw,(ink,lit,hij)); k=unit*P
    XY=lambda lon,la:((np.asarray(lon)-u0)*s*P,(-merc(np.asarray(la,float))-v0)*s*P)
    at=lambda a,x,y:a[min(h-1,max(0,int(y/P))),min(w-1,max(0,int(x/P)))]
    def garis(dr,x,y,lb,f=255): dr.line([(float(a),float(b)) for a,b in zip(x,y)],fill=int(f),width=max(1,round(lb)),joint='curve')
    sung=np.zeros((h,w),bool)
    for r_ in SUNGAI:
        q=rapat(r_,60); x,y=XY(q[:,0],q[:,1]); n=len(x); t=np.arange(n)/60*s/(38*unit); a=np.minimum(1,np.minimum(np.arange(n),n-1-np.arange(n))/12)*5*k; pa=seed*3+len(r_)+r_[0][0]*7
        x=x+a*(np.sin(t*1.7+pa)+.6*np.sin(t*3.9+pa*2)); y=y+a*(np.cos(t*2.1+pa)+.6*np.sin(t*4.7+pa)); B=max(2,n//6)
        for b in range(0,n-1,B):
            e=slice(b,min(n,b+B+1)); 
            if any(at(sl,X,Y)>-.02 for X,Y in zip(x[e][::3],y[e][::3])): garis(di,x[e],y[e],k*(3.0-1.7*b/n),215)
        for X,Y in zip(x[::2],y[::2]):
            i,j=int(X/P),int(Y/P); z=int(5*unit)
            if 0<=i<w and 0<=j<h: sung[max(0,j-z):j+z,max(0,i-z):i+z]=True
    # medan gunung
    rid=[(np.stack(XY(*rapat(p,12).T),1),lb*s*P) for p,lb in GUNUNG]
    def med(x,y): return max(float(np.exp(-(((q-(x,y))**2).sum(1).min())/lb**2)) if len(q) else 0 for q,lb in rid if (abs(q-(x,y)).max(1).min()<3*lb)) if any(abs(q-(x,y)).max(1).min()<3*lb for q,lb in rid) else 0.
    st=37*k/gun; pts=[]
    for gy in np.arange(-st,h*P+st,st*.62):
        for gx in np.arange(-st,w*P+st,st):
            x=gx+rg.uniform(-.5,.5)*st; y=gy+rg.uniform(-.45,.45)*st
            if not(0<=x<w*P and 0<=y<h*P): continue
            if at(sl,x,y)*s/unit<9 or at(sl,x,y-16*k)*s/unit<5: continue
            m=med(x,y); pts.append((y,x,m,rg.random(),at(n2,x,y),at(sung,x,y),at(ind,x,y)))
    def gunung(x,y,H_,f):
        B_=H_*rg.uniform(.75,1.0); px=x+rg.uniform(-.12,.12)*H_; n=7
        L=[(x-B_,y)]+[(x-B_+(px-x+B_)*(i/n)+rg.uniform(-1,1)*H_*.05,y-H_*(i/n)**1.18+rg.uniform(-1,1)*H_*.05) for i in range(1,n)]+[(px,y-H_)]
        Rr=[(px,y-H_)]+[(px+(x+B_-px)*(i/n)+rg.uniform(-1,1)*H_*.05,y-H_*(1-(i/n)**.85)+rg.uniform(-1,1)*H_*.05) for i in range(1,n)]+[(x+B_,y)]
        di.polygon(L+Rr,fill=0); dl.polygon(L+Rr,fill=0); dh.polygon(L+Rr,fill=0); mid=[(px,y-H_),(px+H_*.10,y-H_*.62),(px-H_*.04,y-H_*.34),(px+H_*.13,y)]
        dl.polygon(L+mid,fill=int(95*f)); di.polygon(mid+Rr[::-1],fill=int(105*f))
        for i in range(1,8):
            a=i/8; X=px+(x+B_-px)*a; Y0=y-H_*(1-a**.85); l=H_*rg.uniform(.22,.5)*(1-.35*a); garis(di,[X,X-l*.42],[Y0,min(y+2,Y0+l)],1.25*k,235*f)
        for i in range(1,4): a=i/4.5; X=px-(px-x+B_)*a; Y0=y-H_*(1-a)**1.18; l=H_*rg.uniform(.1,.22); garis(di,[X,X+l*.3],[Y0+2*k,Y0+l+2*k],.9*k,150*f)
        garis(di,*zip(*L),1.9*k,250*f); garis(di,*zip(*Rr),2.3*k,250*f)
    def hutan(x,y,z,f):
        n=rg.integers(4,8); dh.ellipse([x-z*1.3,y-z*.75,x+z*1.3,y+z*.6],fill=int(150*f))
        for i in range(n):
            a=x+rg.uniform(-1,1)*z; b=y+rg.uniform(-.5,.35)*z; t=z*rg.uniform(.28,.42); di.arc([a-t*.6,b-t,a+t*.6,b+t*.4],180,360,fill=int(190*f),width=max(1,round(1.1*k)))
            garis(di,[a-t*.6,a-t*.5],[b-t*.2,b+t*.55],.9*k,140*f); garis(di,[a+t*.6,a+t*.5],[b-t*.2,b+t*.6],1.1*k,190*f); garis(di,[a+t*.15,a+t*.15],[b-t*.1,b+t*.6],.8*k,130*f)
    for y,x,m,p,nn,sg,idn in sorted(pts):
        f=.62+.38*idn
        if m>.22 and p<m*.95: gunung(x,y+8*k,(13+27*m*rg.uniform(.55,1.25))*k,f)
        elif sg: continue
        elif nn>.52 and p<.62: hutan(x,y,15*k*rg.uniform(.8,1.25),f)
        elif p>.9: [garis(di,[x+i*5*k,x+i*5*k+rg.uniform(-2,2)*k],[y,y-rg.uniform(3,7)*k],.9*k,120*f) for i in range(3)]
        elif p>.84: l=rg.uniform(10,24)*k; garis(di,[x,x+l*.5,x+l],[y,y-2.5*k,y+1*k],.9*k,95*f)
    # ombak laut
    st=120*k
    for gy in np.arange(0,h*P,st*.8):
        for gx in np.arange(0,w*P,st):
            x=gx+rg.uniform(-.5,.5)*st; y=gy+rg.uniform(-.4,.4)*st
            if not(0<=x<w*P and 0<=y<h*P) or at(sl,x,y)*s/unit>-55 or rg.random()>.62: continue
            z=rg.uniform(.7,1.3)*k
            if rg.random()<.22:                                 # gulungan ombak
                t=np.linspace(0,1,34); th=-2.7+t*5.6; r0=(24-17*t)*z; X=x+r0*np.cos(th); Y=y+r0*np.sin(th)*.9; tx=np.linspace(-78*z,0,16); X0=X[0]+tx; Y0=Y[0]+(tx/78/z)**2*30*z
                for of,al in((0,1),(5*z,.6),(10*z,.4)): garis(dl,X0,Y0+of,1.5*k,105*al); garis(di,X0,Y0+of+2*k,1.3*k,170*al)
                garis(dl,X,Y,1.6*k,115); garis(di,X+1.5*k,Y+2*k,1.3*k,180)
            else:
                for j in range(rg.integers(1,4)):
                    l=rg.uniform(34,85)*z; t=np.linspace(0,1,24); X=x+rg.uniform(-20,20)*z+t*l; Y=y+j*8*z-abs(np.sin(t*np.pi*rg.integers(2,4)))*6*z; garis(dl,X,Y,1.2*k,72); garis(di,X,Y+2*k,1.1*k,135)
    f_=lambda a:np.asarray(a.resize((w,h),Image.BOX) if P>1 else a,np.float32)/255
    ik,lt,hj=f_(ink),f_(lit),f_(hij.filter(ImageFilter.GaussianBlur(5*k))); img=img*(1-hj[...,None]*np.array([.42,.24,.38],np.float32)); img=img+lt[...,None]*np.array([.17,.15,.115],np.float32)
    # batas provinsi: garis tinta putus-putus; batas negara lebih tegas
    pr=np.exp(-(np.maximum(dp*s/unit-1,0)/1.2)**2)*(.55+.45*ss(.3,.5,n4))*.85*ss(1,5,d); ng=np.exp(-((si*s/unit)/1.5)**2)*.75*ss(1.5,5,d); ik=np.maximum(np.maximum(ik*.9,pr),ng)
    ga=np.exp(-(np.abs(d)/2.15)**2.4); ik=np.maximum(ik,ga); img=img*(1-ik[...,None])+np.array([.035,.034,.036],np.float32)*ik[...,None]
    img=img*(1-tepi)+np.array([.052,.066,.092],np.float32)*tepi; ker=noise(h,w,5,seed+9,2)*.5+noise(h,w,40*unit,seed+8,4)*.5; return np.clip(img*(.86+.28*ker[...,None]),0,1).astype(np.float32)
def simpan(p,a): Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1')).save(p)
if __name__=='__main__':
    import sys,time; t=time.time(); a=lukis(114.6,119.0,-6.9,-1.0,230,3); simpan('c.png',a); print(a.shape,time.time()-t)
