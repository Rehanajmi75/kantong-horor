#!/usr/bin/env python3
"""Render ep02 dari waktu.json. python3 render.py OUT.mp4 [t0 t1] | python3 render.py cek f1,f2,... (detik)"""
import sys,json,ctypes as C
from subprocess import Popen,PIPE
from base import *
FPS=24; XF=.6
TM=json.load(open('waktu.json')); CS=TM['cs']; END=TM['akhir']       # cs: [[nama, mulai, selesai], ...]
KEY=TM.get('kunci',{})                                                # detik kejadian: goyang, indalau, pohon
f32=lambda a:np.ascontiguousarray(a,np.float32)
def noise(h,w,beta,seed,ar):
    r=np.random.default_rng(seed); f=np.sqrt((np.fft.fftfreq(h)[:,None]*h*ar)**2+(np.fft.rfftfreq(w)[None]*w)**2);f[0,0]=1
    s=np.fft.rfft2(r.standard_normal((h,w)))*f**(-beta); s[0,0]=0
    n=np.fft.irfft2(s,s=(h,w)); lo,hi=np.percentile(n,[2,98]); return f32(np.clip((n-lo)/(hi-lo),0,1))
F1,F2=noise(1024,2160,1.75,1,2.2),noise(1024,2160,1.6,2,2.6)
VIG=f32((1-.40*ss(.55,1.12,np.sqrt(((X-W/2)/W*1.15)**2+((Y-H/2)/H)**2)*1.45))*(1-.20*ss(1350,1700,Y)))
K=C.CDLL('./k.so'); FP=C.POINTER(C.c_float); P=lambda a:a.ctypes.data_as(FP)
class S(C.Structure):
    _fields_=[(n,FP) for n in('im','depth','sky','fm')]+[(n,C.c_float) for n in('cx','cy','z','hx','hy','px','py','t')]+[
     ('ns',C.c_int),('sm',FP*12),('sp',C.c_float*6*12),('nj',C.c_int),('jm',FP*8),('jp',C.c_float*5*8),('nl',C.c_int),('lp',C.c_float*6*8),
     ('nb',C.c_int),('bm',FP*4),('bp',C.c_float*3*4),('sh',FP),('sdx',C.c_float),('sdy',C.c_float),('sa',C.c_float),('occ',FP),
     ('g',C.c_float*3),('fc',C.c_float*3)]+[(n,C.c_float) for n in('fa1','fa2','skya','skyv','v1','v2')]
K.init(W,H,2160,1024,P(F1),P(F2),P(VIG))
Bm=lambda *a,s=25:f32(blur(ell(*a),s)); sn=np.sin
def seg(p,q,w):
    d=np.subtract(q,p);L=np.hypot(*d);t=np.clip(((X-p[0])*d[0]+(Y-p[1])*d[1])/L**2,0,1);return 1-ss(w*.7,w,np.hypot(X-p[0]-t*d[0],Y-p[1]-t*d[1]))
ground=f32(ss(1120,1900,Y)); Z=np.zeros((H,W),np.float32)
def skymask(im,top,thr=(.03,.10)): return f32(blur(ss(*thr,im[...,2]-np.maximum(im[...,0],im[...,1]*.98))*(1-ss(top-120,top+40,Y)),2.5))
def fmask(a,b,k=1.,extra=0): return f32(np.clip(blur(ss(a,a+150,Y)*(1-.55*ss(b,b+300,Y))+extra,35)*k,0,1))
# kamera: (cx,cy,z) awal dan akhir; sway: cx,cy,R,amp,laju,fase,mask
def D(**k): return k
def build(n):
    if n=='peta':
        sys.path.insert(0,'../peta'); from petascene import Peta; return D(n=n,peta=Peta('../peta/peta.json',F1,F2),dust=.5)
    im=f32(load(f'CS{n}.png' if n in('03','05','06','10','11') else f'../in/CS{n}.png')); c=D(im=im,sky=Z,skya=0.,skyv=-13.,fc=(.47,.54,.62),fa=(.5,.34),v=(30.,-52.),par=(-30,8),g=lambda e,t:(1,1,1),jig=lambda t,l:[],lights=lambda t,l:[],beam=lambda t,l:[],amp=lambda t,l,i:1.,shadow=None,dust=1.,sway=[])
    bel=[(900,850,620,17,.95,0.,Bm(800,520,480,470)*(1-ss(820,980,Y))),(668,985,330,9,1.2,1.7,Bm(570,900,270,270,s=18)*(1-ss(960,1060,Y))),(790,1290,150,5,1.4,.6,Bm(800,1310,150,100,s=14)),
         (118,770,110,5,1.1,2.2,Bm(118,770,110,85,s=10)),(273,865,70,3,1.3,.4,Bm(273,865,65,50,s=8))]
    near=blur(np.maximum.reduce([ell(860,560,420,560),ell(960,1080,230,330),ell(680,960,270,260)*.75]),30)
    dep=np.clip(blur(np.maximum(np.maximum(near*.75,ground),ell(170,1080,260,180)*.35),25),0,1)
    lamp=lambda t,l:[(396,1096,13)+tuple(.42*max(.05,.72+.18*sn(t*7.3)*sn(t*2.9)+.1*sn(t*13.1+1))*v for v in(1,.62,.22)),(396,1096,75)+tuple(.14*(.8+.2*sn(t*2.9))*v for v in(1,.62,.22))]
    if n=='01':
        c.update(depth=dep,sky=skymask(im,900),skya=.62,sway=bel,cam=((540,960,1.03),(715,975,1.30)),fm=fmask(1080,1500,1,.5*ell(330,1170,420,70)),lights=lambda t,l:lamp(t,l)+[(292,335,115)+tuple((.05+.03*sn(t*.8))*v for v in(.85,.9,1))],g=lambda e,t:(1.06-.1*e,)*3)
    if n=='02':
        roll=lambda t:sn(t*1.15)+.3*sn(t*2.1+1); hd,to,ba,ar=Bm(630,1225,42,40,.3,s=7),Bm(605,1285,48,55,.3,s=9),Bm(687,1342,27,27,.25,s=3),Bm(665,1310,42,26,.4,s=8)
        c.update(depth=np.clip(blur(np.maximum(np.maximum(blur(ell(530,920,440,320,.2),25)*.30,ground),ell(630,1290,130,120)*.42),25),0,1),sky=f32(blur(ss(-.02,.05,im[...,2]-im[...,1])*(1-ss(600,720,Y)),4)),skya=.42,skyv=-11.,
          sway=[(238,490,125,8,1.15,.3,Bm(238,500,125,120,s=10)),(885,575,125,8,1.05,2.,Bm(885,580,125,125,s=10)),(62,930,170,6,.9,1.,Bm(62,880,150,150,s=14)),(1015,915,170,6,.95,2.7,Bm(1010,890,125,150,s=14)),(120,1440,130,6,1.3,.9,Bm(120,1400,140,100,s=12)),(1010,1340,120,5,1.2,1.4,Bm(1015,1310,90,100,s=12))],
          cam=((500,985,1.05),(575,1070,1.24)),par=(34,9),fm=f32(blur(.55*ss(1080,1180,Y)*(1-ss(1230,1330,Y))+.25*ss(1500,1700,Y),35)),fc=(.52,.53,.56),
          jig=lambda t,l:[(ba,-3.2*roll(t),0,.16*roll(t),687,1342),(ar,-2.5*roll(t),0,0,0,0),(hd,1.8*sn(t*.8+.6),1.6*sn(t*.8),0,0,0),(to,0,sn(t*1.6),0,0,0)],
          g=lambda e,t:tuple(a*(1-ss(.15,1,e))+b*ss(.15,1,e) for a,b in zip((1.08,1.05,1.05),(.70,.75,.88))))
    if n=='03':
        ibu=Bm(338,680,26,60,.3,s=6)
        c.update(depth=np.clip(blur(np.maximum(ell(560,700,560,420,.2)*.35,ss(1050,1900,Y)),25),0,1),sky=f32(blur(ss(-.02,.05,im[...,2]-im[...,1])*(1-ss(330,480,Y))*(1-ell(300,60,260,240,.2)),6)),skya=.45,
          sway=[(300,60,250,11,1.1,.3,Bm(300,90,250,200,s=14)),(110,640,300,8,.95,1.,Bm(90,560,200,240,s=18)),(150,1390,200,7,1.2,.9,Bm(150,1350,190,130,s=14))],
          cam=((560,975,1.04),(485,900,1.27)),par=(26,8),fm=fmask(1060,1500,.75),fc=(.36,.38,.47),jig=lambda t,l:[(ibu,1.3*sn(t*1.1),1.2*sn(t*1.7),.012*sn(t*.9),338,760)],
          lights=lambda t,l:[(345,720,150)+tuple(.10*(.75+.25*sn(t*6.1)*sn(t*2.3))*v for v in(1,.58,.2)),(338,690,55)+tuple(.05*(1+.6*sn(t*7.7)*sn(t*1.9))*v for v in(1,.6,.25))],g=lambda e,t:(1.22-.12*e,1.2-.12*e,1.22-.08*e))
    if n=='04':
        men=[(325,1270,60,110,0.),(255,1240,42,85,1.7),(438,1212,38,62,3.1),(393,1200,30,55,4.4),(478,1190,24,42,5.2)]; ms=[Bm(a,b,rx,ry,.25,s=6) for a,b,rx,ry,_ in men]
        warm=f32(blur(ss(.05,.16,im[...,0]-im[...,2])*ell(440,1270,230,150,.3)*ss(.32,.5,lum(im)),5))
        c.update(depth=dep,sky=skymask(im,900),skya=.62,sway=bel,cam=((470,1010,1.10),(690,985,1.30)),fm=fmask(1080,1500,1,.45*ell(400,1190,420,80)),
          jig=lambda t,l:[(m,1.6*sn(t*2.1+p[4]),-1.5*abs(sn(t*2.1+p[4])),.010*sn(t*2.1+p[4]),p[0],p[1]+p[3]) for m,p in zip(ms,men)],
          beam=lambda t,l:[(warm,)+tuple(v*(.10+.30*sn(t*1.3)*sn(t*.7+1)+.12*sn(t*9)) for v in(1,.9,.6))],
          lights=lambda t,l:lamp(t,l)+[(455+55*sn(t*.75),1330+8*sn(t*1.1),62)+tuple(.10*v for v in(1,.88,.55)),(500+80*sn(t*.6+2),1225+12*sn(t*.9),48)+tuple(.09*v for v in(1,.88,.55)),(650+170*sn(t*.45+1),1150+60*sn(t*.6),85)+tuple(.055*v for v in(1,.9,.6))],g=lambda e,t:(.96,.96,1))
    if n=='05':
        bm=f32(blur(np.exp(-((Y-(1180-.10*(1080-X)))/(210+.12*(1080-X)))**2)*np.exp(-((1080-X)/760)**2),5))
        c.update(depth=np.clip(blur(np.maximum(ss(.25,.6,blur(lum(im),12)),ss(1300,1900,Y)*.6),20),0,1),cam=((560,860,1.05),(640,1010,1.30)),par=(-26,10),fm=f32(np.clip(blur(ss(700,1100,Y)*.6+.25,40),0,1)),fc=(.33,.38,.46),fa=(.34,.22),
          sway=[(420,900,260,2.2,.8,.5,Bm(230,680,190,200,s=20))],beam=lambda t,l:[(bm,)+tuple(v*(.06+.13*sn(t*1.9)*sn(t*.8)+.05*sn(t*11)) for v in(1,.92,.7))])
    if n=='06':
        m1=f32(Bm(420,560,470,500,s=22)*(1-ss(900,1080,Y)*.9)); m2=f32(Bm(620,900,200,170,s=18)*.0+Bm(330,1290,200,110,s=14))
        ramp=lambda t,l:(.10 if not l['k'] else .06+.94*float(ss(0,1.3,np.float32(t-l['k']))))
        c.update(depth=np.clip(blur(np.maximum(ell(330,650,480,700)*.6,ground),25),0,1),sky=skymask(im,1000),skya=.5,cam=((540,930,1.05),(470,860,1.22)),par=(24,8),fm=fmask(1180,1550,.8),fc=(.30,.36,.47),v=(10.,-16.),
          sway=[(265,960,700,34,2.5,.2,m1),(300,1330,190,13,2.9,1.1,m2)],amp=lambda t,l,i:ramp(t,l)*(1+.35*sn(t*.9)),key='goyang',g=lambda e,t:(1.18,1.18,1.14))
    if n=='07':
        occ=f32(np.clip(np.maximum.reduce([seg((180,1330),(560,1000),24),seg((560,1000),(880,680),24),seg((520,1335),(840,1165),22),seg((840,1165),(1080,930),22),seg((200,1190),(560,1400),24),seg((300,860),(600,410),26)]),0,1))
        sh=f32(blur(np.maximum.reduce([ell(600,650,62,78,.3),ell(600,850,120,190,.35),ell(600,1050,140,200,.5)*.8]),13)); fl=f32(blur(ss(.04,.16,im[...,0]-im[...,2])*ell(120,1200,420,420,.5),14))
        def sha(t,l):
            k=l['k'] or .4; a=float(ss(0,2.6,np.float32(t-k))); return (70-105*float(ss(0,l['T'],np.float32(t)))+9*sn(t*.55),6*sn(t*.7),.80*a*(.9+.1*sn(t*.9)))
        c.update(depth=np.clip(blur(np.maximum(occ*.9,np.maximum(ell(130,800,280,700)*.7,ell(960,800,220,700)*.7)),16),0,1),cam=((540,960,1.04),(585,905,1.30)),par=(-30,8),fm=f32(np.clip(blur(ss(850,1150,Y)*.9+.45*ell(590,850,260,380),45),0,1)),fc=(.36,.42,.52),shadow=(sh,occ,sha),key='indalau',
          sway=[(800,260,300,8,.9,.4,Bm(740,400,230,200,s=20)),(600,680,200,7,1.0,2.,Bm(620,740,170,90,s=16)),(330,350,330,6,.8,1.2,Bm(330,330,260,260,s=22)),(420,960,170,7,1.2,.2,Bm(430,930,120,120,s=14)),(870,1080,220,6,1.1,2.6,Bm(770,1060,130,90,s=14))],
          beam=lambda t,l:[(fl,)+tuple(v*(.10+.22*sn(t*2.3)*sn(t*.9)+.08*sn(t*10)) for v in(1,.9,.65))],g=lambda e,t:(1.16,1.16,1.13))
    if n=='08':
        ch=Bm(590,1120,95,52,.3,s=10); hs=Bm(420,1130,70,70,.3,s=10); shaft=f32(blur(ss(.05,.2,im[...,0]-im[...,2])*ell(110,960,330,330,.5),18))
        c.update(depth=np.clip(blur(np.maximum(ss(1250,1900,Y),1-ss(0,650,Y))*.9+.25*ell(560,1150,260,150),25),0,1),cam=((540,965,1.03),(560,1085,1.34)),par=(18,14),fm=f32(np.clip(blur(ss(720,860,Y)*(1-ss(960,1080,Y))+.25*ss(1350,1600,Y),30),0,1)),fc=(.50,.57,.62),fa=(.55,.35),
          sway=[(385,850,110,5,1.,.3,Bm(385,820,95,70,s=10)),(785,800,130,5,.9,1.9,Bm(770,780,120,70,s=10)),(110,1440,150,5,1.2,.8,Bm(130,1400,130,90,s=12))],
          jig=lambda t,l:[(ch,0,2.4*sn(t*1.75),0,0,0),(hs,0,.7*sn(t*1.75-.5),0,0,0)],beam=lambda t,l:[(shaft,)+tuple(v*(.07+.08*sn(t*.8)) for v in(1,.92,.7))])
    if n=='09':
        bd=Bm(150,900,260,240,.4,s=28); lf=Bm(640,575,210,115,.25,s=9); hr=Bm(900,560,120,200,.4,s=24)
        c.update(depth=np.clip(blur(ell(600,800,520,430,.3)*.8,40),0,1),cam=((540,960,1.03),(600,775,1.36)),par=(-16,8),fm=f32(np.clip(blur(.35*(1-ss(250,420,Y))+.5*ss(1350,1600,Y),40),0,1)),fc=(.36,.40,.47),fa=(.45,.3),dust=.7,
          jig=lambda t,l:[(bd,.8*sn(t*1.7),3.0*sn(t*1.7),0,0,0),(lf,0,1.2*sn(t*1.1),.016*sn(t*1.1+.4),430,455)],sway=[(840,560,300,3.5,.9,.7,hr)],g=lambda e,t:(1.0,1.02,1.05))
    if n=='10':
        m1=f32(Bm(800,330,520,430,s=22)*(1-ss(620,820,Y))); m2=Bm(500,620,300,230,s=18)*(1-ss(720,860,Y)); m3=Bm(830,1210,230,120,s=16)
        ramp=lambda t,l:.22+.78*float(ss(-.3,1.6,np.float32(t-(l['k'] or 1e9))))
        hd=Bm(330,1233,36,34,.3,s=6); bl=Bm(391,1340,25,25,.25,s=3); ro=lambda t:sn(t*1.05)+.3*sn(t*2+1)
        c.update(depth=np.clip(blur(np.maximum(ell(880,600,430,620)*.6,ground),25),0,1),sky=skymask(im,560,(.02,.07)),skya=.35,cam=((500,1010,1.06),(570,1040,1.22)),par=(-26,8),fm=fmask(950,1500,.9,.35*ell(700,900,700,160)),fc=(.66,.71,.75),key='pohon',
          sway=[(980,820,700,30,2.1,0.,m1),(640,780,360,16,2.3,1.7,m2),(850,1250,230,11,2.6,.6,m3)],amp=lambda t,l,i:ramp(t,l)*(1+.3*sn(t*.8)),jig=lambda t,l:[(bl,-2.4*ro(t),0,.13*ro(t),391,1340),(hd,1.2*sn(t*.7),1.0*sn(t*.7),0,0,0)])
    if n=='11':
        c.update(depth=dep,sky=skymask(im,900,(.02,.07)),skya=.5,sway=bel,cam=((640,930,1.30),(540,960,1.03)),fm=fmask(1000,1500,1,.5*ell(330,1150,520,90)),fc=(.66,.71,.75),amp=lambda t,l,i:.8,g=lambda e,t:(.98-.10*e,)*3)
    c['depth']=f32(c['depth']); c['sway']=[s[:6]+(f32(s[6]),) for s in c['sway']]; c['n']=n; return c
def frame(c,t,l,o):
    if c['n']=='peta': return c['peta'].frame(t,o)
    e=float(np.clip(t/l['T'],0,1)); e=.5*e+.5*(e*e*(3-2*e)); s=S(); (x0,y0,z0),(x1,y1,z1)=c['cam']
    s.im,s.depth,s.sky,s.fm=map(P,(c['im'],c['depth'],c['sky'],c['fm'])); z=z0*(z1/z0)**e; s.z=z; s.t=t+l['ph']
    s.hx,s.hy=2.2*sn(t*.7)+1.2*sn(t*1.63+1),1.8*sn(t*.55+2)+sn(t*1.41)
    mx,my=W/2/z+6,H/2/z+6; s.cx=float(np.clip(x0+(x1-x0)*e,mx,W-mx)); s.cy=float(np.clip(y0+(y1-y0)*e,my,H-my)); s.px,s.py=c['par'][0]*(e-.5),c['par'][1]*(e-.5)
    gu=.65+.35*sn(t*.43+.5); s.ns=len(c['sway'])
    for i,w in enumerate(c['sway']): s.sm[i]=P(w[6]); s.sp[i][:]=(w[0],w[1],w[2],w[3]*gu*float(c['amp'](t,l,i)),w[4],w[5])
    J=c['jig'](t,l); s.nj=len(J)
    for i,j in enumerate(J): s.jm[i]=P(j[0]); s.jp[i][:]=[float(v) for v in j[1:]]
    L=c['lights'](t,l); s.nl=len(L)
    for i,j in enumerate(L): s.lp[i][:]=[float(v) for v in j]
    B=c['beam'](t,l); s.nb=len(B)
    for i,j in enumerate(B): s.bm[i]=P(j[0]); s.bp[i][:]=[float(v) for v in j[1:]]
    if c['shadow']: a,b,f=c['shadow']; s.sh,s.occ=P(a),P(b); s.sdx,s.sdy,s.sa=[float(v) for v in f(t,l)]
    s.g[:]=[float(v) for v in c['g'](e,t)]; s.fc[:]=c['fc']; s.fa1,s.fa2=c['fa']; s.skya,s.skyv=c['skya'],c['skyv']; s.v1,s.v2=c['v']
    K.scene(C.byref(s),P(o))
rg=np.random.default_rng(3); k=30; DU=np.c_[rg.uniform(0,W,k),rg.uniform(400,1700,k),rg.uniform(4,16,k),rg.uniform(-9,4,k),rg.uniform(1.3,3.4,k),rg.uniform(0,6.3,k),rg.uniform(.10,.34,k)]
cache={}
def get(i):
    if i not in cache:
        for j in [j for j in cache if j<i-1]: del cache[j]
        cache[i]=build(CS[i][0])
    return cache[i]
A,Bf=np.zeros((H,W,3),np.float32),np.zeros((H,W,3),np.float32); out=np.zeros((H,W,3),'u1')
def info(i): 
    n,a,b=CS[i]; a-=XF/2 if i else 0; b+=XF/2; c=get(i); kk=KEY.get(c.get('key',''),None); return D(T=b-a,a=a,k=(kk-a) if kk else None,ph=(int(n)-1)*17. if n!='peta' else 0.)
def shot(t,fr):
    i=max(j for j in range(len(CS)) if t>=CS[j][1]-(XF/2 if j else 0)); mix=0.
    if i and t<CS[i][1]+XF/2: p=i-1; mix=float(ss(-XF/2,XF/2,np.float32(t-CS[i][1]))); l=info(p); frame(get(p),t-l['a'],l,A); l=info(i); frame(get(i),t-l['a'],l,Bf); b=P(Bf)
    else: l=info(i); frame(get(i),t-l['a'],l,A); b=None
    d=f32(np.array([[((x+vx*t+9*sn(t*.6+ph))%(W+40))-20,(y+vy*t+6*sn(t*.9+ph))%H,r,al*(.5+.5*sn(t*1.3+ph))*get(i)['dust']] for x,y,vx,vy,r,ph,al in DU]))
    fade=float(ss(0,.8,np.float32(t))*(1-ss(END-1.9,END-.06,np.float32(t))))
    K.finish(P(A),b,C.c_float(mix),C.c_float(fade),C.c_uint(fr+1),P(d),len(d),out.ctypes.data_as(C.POINTER(C.c_ubyte)))
if __name__=='__main__':
    if sys.argv[1]=='cek':
        for t in sys.argv[2].split(','):
            shot(float(t),1); run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-i','-','-vf','scale=360:-1','-frames:v','1',f'cek_{float(t):06.2f}.png'],input=out.tobytes())
    else:
        a,b=(float(sys.argv[2]),float(sys.argv[3])) if len(sys.argv)>3 else (0,END); fa,fb=round(a*FPS),round(b*FPS)
        p=Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','ultrafast','-crf','12','-pix_fmt','yuv420p',sys.argv[1]],stdin=PIPE)
        for f in range(fa,fb): shot(f/FPS,f); p.stdin.write(out.tobytes())
        p.stdin.close(); p.wait()
