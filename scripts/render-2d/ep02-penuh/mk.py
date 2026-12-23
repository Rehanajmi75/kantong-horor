from base import *
c1,c2,c4,c7=[load(f'../in/CS0{i}.png') for i in (1,2,4,7)]
M=lambda m:m[...,None]
# ---- plat kosong halaman: anak dan bola dihapus dengan tambalan tanah
boy=poly([(552,1300),(590,1240),(592,1196),(625,1186),(668,1200),(668,1250),(655,1290),(690,1296),(722,1322),(722,1362),(690,1376),(640,1384),(520,1392),(500,1372),(550,1350)],3)
patch=np.roll(c2,(-205,-14),(0,1))         # tanah dari bawah
mb=blur(np.clip(blur(boy,7)*2.4,0,1),4)
lo=blur(c2*M(1-mb),40)/M(blur(1-mb,40)+1e-4); plo=blur(patch,40)
yard=c2*(1-M(mb))+M(mb)*np.clip(patch-plo+lo,0,1)
# bola utuh: separuh bawah dicerminkan ke atas
R=23; bx,by=686,1341; ball=c2[by-R:by+R+1,bx-R:bx+R+1].copy(); ball[:R]=ball[:R:-1,::-1]; ball*=np.linspace(1.55,1.15,2*R+1)[:,None,None]*np.array([1,.97,.9],np.float32)
ball[R-3:R+4]=blur(ball,1.4)[R-3:R+4]
yy,xx=np.mgrid[-R:R+1,-R:R+1]; bm=(1-ss(R-1.6,R+.4,np.sqrt(xx**2+yy**2).astype(np.float32)))[...,None]
def putball(a,x,y,s=1.):
    a=a.copy(); a*=1-M(ell(x-20*s,y+R*.92*s,44*s,8*s,.7))*.55
    r=int(R*s); yi=(np.arange(-r,r+1)/s+R).round().astype(int).clip(0,2*R); q=ball[yi][:,yi]; k=bm[yi][:,yi]
    v=a[y-r:y+r+1,x-r:x+r+1]; v[:]=v*(1-k)+q*k; return a
# ---- CS03: magrib, ibu di jendela, halaman kosong tinggal bola
a=putball(yard,585,1352)
a=crop(a,30,470,720); k=1.5; ox,oy=30,470
P=lambda x,y:((x-ox)*k,(y-oy)*k)
sky=ss(-.02,.05,blur(a[...,2]-a[...,1],3))
a=grade(a,.82,(.60,.66,.86),1.06)
# bukaan jendela (daun kanan dibuka), cahaya hangat, siluet ibu
x0,y0=P(243.5,905); x1,y1=P(281,996); 
op=poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],1.)
gl=np.array([.86,.56,.27],np.float32)*M(.55+.45*np.exp(-(((X-(x0+x1)/2-6)/34)**2+((Y-y0-46)/60)**2)))
paper=1+.05*(lambda n:n/n.std())(blur(np.random.default_rng(2).standard_normal((H,W)).astype(np.float32),2.5))
a=a*(1-M(op))+M(op)*gl*M(paper)
cx=(x0+x1)/2-1; hy=y0+44
S=lambda pts:[(cx+u,hy+v) for u,v in pts]
hair=np.maximum(ell(cx,hy,13.5,16,.08),ell(cx+12,hy+7,7,7.5,.1))
body=poly(S([(-9,12),(7,12),(8,20),(22,29),(27,48),(27,95),(-27,95),(-26,50),(-20,29),(-9,21)]),.8)
arm=np.maximum(poly(S([(-26,50),(-19,40),(-9,20),(-14,8),(-20,9),(-23,18),(-31,40)]),.8),ell(cx-16,hy+7,5.5,8,.1))
face=ell(cx-3.5,hy+2.5,9,11.5,.1)
clip=poly([(x0,y0),(x1,y0),(x1,y1+2),(x0,y1+2)],.8)
def lay(a,m,c): m=M(m*clip); return a*(1-m)+np.array(c,np.float32)*M(paper)*m
a=lay(a,blur(np.maximum(hair,body),1.6),(.05,.035,.03)); a=lay(a,body,(.15,.105,.10)); a=lay(a,hair,(.06,.045,.045)); a=lay(a,face,(.27,.16,.115))
a=lay(a,np.clip(blur(arm,1.4)*1.3,0,1),(.05,.035,.03)); a=lay(a,arm,(.25,.15,.11))
def line(a,p,q,w,c=(.05,.045,.05)):
    d=np.array(q)-np.array(p);L=np.hypot(*d);t=np.clip(((X-p[0])*d[0]+(Y-p[1])*d[1])/L**2,0,1);r=np.hypot(X-p[0]-t*d[0],Y-p[1]-t*d[1]);m=M(1-ss(w-.7,w+.7,r));return a*(1-m)+np.array(c,np.float32)*m
for p,q in(((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x0,y1),(x1,y1)),((x0,y0),(x0,y1))): a=line(a,p,q,2.2)
# daun jendela kanan terbuka ke luar
sx0,sx1=x1+3,x1+31; src=c2[905:997,220:241]; 
sh=np.repeat(np.repeat(src,2,0),2,1); hh=int(y1-y0); yi=np.linspace(0,sh.shape[0]-1,hh).astype(int); xi=np.linspace(sh.shape[1]-1,0,28).astype(int)
sq=grade(sh[yi][:,xi],.8,(.72,.66,.72)); a[int(y0):int(y0)+hh,int(sx0):int(sx0)+28]=sq
for p,q in(((sx0,y0),(sx1,y0)),((sx1,y0),(sx1,y1)),((sx0,y1),(sx1,y1))): a=line(a,p,q,1.8)
out=1-op*.9
a+=M(np.exp(-(((X-cx)/120)**2+((Y-(y0+y1)/2)/150)**2))*.12*out)*np.array([1,.58,.2],np.float32)
save('CS03.png',a)
# ---- CS05: duri dari dekat, senter dari kanan
a=crop(c7,0,470,650,True); beam=np.exp(-((Y-(1180-.10*(1080-X)))/(210+.12*(1080-X)))**2)*np.exp(-((1080-X)/760)**2)
a=grade(a,.95,(.92,.93,1.0),1.02); a*=1+M(beam)*np.array([.85,.70,.42],np.float32); a*=1-M(ss(1250,1650,Y))*.45
save('CS05.png',a)
# ---- CS06: rimbunan belungis malam, dari bawah
pp=np.maximum(ell(330,1250,250,150,.3),ell(480,1210,110,90,.3)); a=crop(c4*(1-M(pp))+c1*M(pp),330,40,750,True); a=grade(a,.85,(.70,.78,.98),1.08); a*=1-M(ss(1350,1750,Y))*.35; save('CS06.png',a)
# ---- plat pagi: langit tanpa bulan (CS04) + jalan tanpa orang (CS01), lampu padam
ppl=np.maximum(ell(330,1250,250,150,.3),ell(480,1210,110,90,.3)); e=c4*(1-M(ppl))+c1*M(ppl)
lamp=poly([(389.5,1085),(402.5,1085),(402.5,1107),(389.5,1107)],.8); e=e*(1-M(lamp))+np.array([.10,.11,.12],np.float32)*M(lamp)
halo=ell(396,1096,45,45,.9); e=e*(1-M(halo)*.6)+M(lum(e))*M(halo)*.6
def pagi(a,q=1.): 
    a=grade(a,.55,(1.18,1.24,1.30),.86); f=np.exp(-((Y-1120)/300)**2)*.42*q+.10; f=f*(1-.55*ss(.16,.02,lum(a))); return a*(1-M(f))+np.array([.60,.655,.70],np.float32)*M(f)
save('CS11.png',pagi(e))
# ---- CS10: anak kembali bermain di depan belungis, subuh
s=.66; tx,ty=470,1440
Q=lambda pts:[((215+(250+u/2.56)*790/1080-tx)/s+640,(440+(1180+(v-640)/2.56)*790/1080-ty)/s+1372) for u,v in pts]
bm2=poly(Q([(215,711),(250,713),(286,738),(299,775),(297,800),(281,815),(276,845),(256,863),(249,864),(263,890),(276,915),(289,937),(320,957),(345,974),(376,980),(391,1000),(406,1015),(415,1045),(409,1075),(386,1098),(355,1099),(325,1089),(307,1066),(303,1035),(314,1009),(328,1003),(300,986),(284,975),(287,992),(281,1020),(256,1060),(241,1085),(263,1100),(263,1112),(215,1115),(192,1109),(195,1086),(150,1090),(130,1101),(100,1093),(98,1081),(71,1051),(62,1010),(65,980),(84,930),(99,880),(124,847),(165,834),(180,832),(163,800),(159,760),(180,728)]),.7)*(1-poly(Q([(217,966),(232,938),(244,962),(228,970)]),.5))
g=pagi(e,.8); 
U=(X-tx)/s+640; V=(Y-ty)/s+1372
xi=np.clip(U.round().astype(int),0,W-1); yi=np.clip(V.round().astype(int),0,H-1)
def bil(a,U,V):
    U=np.clip(U,0,W-1.01);V=np.clip(V,0,H-1.01);u=U.astype(int);v=V.astype(int);f=U-u;h=V-v
    if a.ndim==3:f=f[...,None];h=h[...,None]
    return (a[v,u]*(1-f)+a[v,u+1]*f)*(1-h)+(a[v+1,u]*(1-f)+a[v+1,u+1]*f)*h
bb=bil(blur(c2,.6),U,V); bk=bil(bm2,U,V); 
g*=1-M(ell(tx-20,ty-2,72,13,.8))*.5
bb=grade(bb,.62,(.98,1.06,1.16),.92); g=g*(1-M(bk))+bb*M(bk)
a=crop(g,215,440,790); save('CS10.png',a)
