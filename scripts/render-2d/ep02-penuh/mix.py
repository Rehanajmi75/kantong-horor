#!/usr/bin/env python3
"""Campuran ep02: python3 mix.py [narasi.wav]. Level latar dan efek = dB di bawah narasi (ep02_suara.md)."""
import json,sys,wave,subprocess as sp,numpy as np
SR=44100; T=json.load(open('waktu.json')); END=T['akhir']; N=int(END*SR); K=T['kalimat']; CS={n:(a,b) for n,a,b in T['cs']}
ix=lambda w:next(k for k in K if w in k[3])
def ff(p,af='anull',ss=0,to=999): return np.frombuffer(sp.run(['ffmpeg','-v','error','-ss',str(ss),'-to',str(to),'-i',p,'-af',af,'-ac','2','-ar',str(SR),'-f','f32le','-'],stdout=sp.PIPE,check=True).stdout,'<f4').reshape(-1,2).astype(float)
def lufs(x):
    x=np.pad(x,((0,max(0,SR-len(x))),(0,0))); r=sp.run(['ffmpeg','-hide_banner','-nostats','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','ebur128','-f','null','-'],input=x.astype('<f4').tobytes(),stderr=sp.PIPE).stderr.decode(); return float(r.rsplit('I:',1)[1].split()[0])
REF=-15.5
def lev(x,below): return x*10**((REF-below-lufs(x))/20)
def loop(x,n,s=1.2):
    s=int(s*SR); f=np.linspace(0,np.pi/2,s)[:,None]; o=x.copy()
    while len(o)<n: o=np.concatenate([o[:-s],o[-s:]*np.cos(f)+x[:s]*np.sin(f),x[s:]])
    return o[:n]
t=np.arange(N)/SR
def env(*p): return np.interp(t,[a for a,_ in p],[b for _,b in p])[:,None]
db=lambda d:10**(d/20)
bus=np.zeros((N,2)); solo=np.zeros((N,2))
def put(x,at,fi=.05,fo=.3,pan=0.,dst=None):
    dst=bus if dst is None else dst; x=x.copy(); a,b=int(fi*SR),int(fo*SR); x[:a]*=np.linspace(0,1,a)[:,None]; x[-b:]*=np.linspace(1,0,b)[:,None]
    x=x*[1-max(0,pan),1+min(0,pan)]; i=max(0,int(at*SR)); x=x[:N-i]; dst[i:i+len(x)]+=x
c=lambda n:CS[n][0]
# A1 drone, ditambah harmonik supaya terdengar di HP
d=ff('../in/A1.wav'); h=ff('../in/A1.wav','volume=14dB,asoftclip=type=tanh:threshold=0.5,highpass=f=110,lowpass=f=900,tremolo=f=0.13:d=0.45'); m=min(len(d),len(h)); a1=lev(loop(lev(d[:m],3)*.5+lev(h[:m],0),N),19)
x=.6; bus+=a1*env((0,0),(1,1),(c('02')-x,1),(c('02')+x,.12),(c('05'),.2),(c('06'),.55),(c('06')+2,1.0),(c('08')-x,1.05),(c('08')+x,.25),(c('10')-x,.25),(c('10')+1,.8),(END-2,.8),(END,0))
# A2 anak main (pilihan Raihan), A3 malam, A5 subuh
put(loop(lev(ff('../stok/out/anak-main-kampung_v1.wav'),19),int((c('03')-c('02')+1.0)*SR)),c('02')-.5,.9,1.6)
n3=int((c('08')-c('03')+1.0)*SR); put(loop(lev(ff('../in/A3.wav'),19.5),n3)*np.interp(np.arange(n3)/SR+c('03')-.4,[c('03')+1,c('04'),c('06'),c('06')+2,c('08')],[.55,1,1,.4,.4])[:,None],c('03')-.4,2.0,1.4)
n5=int((c('10')-c('08')+1.6)*SR); put(loop(lev(ff('../in/A5.wav'),20),n5),c('08')-.6,1.4,2.2)
# S6: latar putus 1 detik sesudah "Padahal tidak ada angin."
q=ix('Padahal')[1]; bus*=env((0,1),(q+.05,1),(q+.25,0.03),(q+1.05,0.03),(q+1.6,1),(END,1))
s=lambda f,b,ss=0,to=999,af='anull':lev(ff(f'../in/{f}.wav',af,ss,to),b)
put(s('S1',22),c('03')-.2,.8,.5,-.2)
put(s('S2',18),ix('memanggil dari')[1]-.15,.02,.3,-.3)
put(s('S3',20,2.25,5),ix('sudah kosong')[1]-.1,.05,.6,.3)
put(s('S4',20),ix('Warga keluar')[0]+.2,.4,1.8,-.15)
g=ff('../in/S5.wav','highpass=f=450:p=2'); g1,g2=g[int(1.0*SR):int(2.45*SR)],g[int(3.35*SR):]; k=int(.2*SR); r=np.linspace(0,1,k)[:,None]; g=np.concatenate([g1[:-k],g1[-k:]*(1-r)+g2[:k]*r,g2[k:]])
y=T['kunci']['goyang']; put(loop(lev(g,18),int((q+1.7-y)*SR),.25),y,.35,.7,-.15)
put(s('S7',21),ix('kolong rumahnya')[1]-.2,.6,1.5)
tw=lev(ff('../stok/out/tawa-anak-samar_v2.wav','lowpass=f=3600,aecho=0.8:0.85:120|230:0.3|0.16'),19); put(tw,T['kunci'].get('tawa',T['kunci']['pohon']-1.1),.02,.4,.45)
bus*=env((0,1),(END-2,1),(END-.05,0))
if len(sys.argv)>1:
    v=ff(sys.argv[1],'highpass=f=70'); v=v[:N]; v=np.pad(v,((0,N-len(v)),(0,0))); v=lev(v,0)
    e=np.abs(v).max(1); w=int(.05*SR); e=np.convolve(e,np.ones(w)/w,'same')>.01; w=int(.35*SR); e=np.convolve(e.astype(float),np.ones(w)/w,'same')[:,None]   # latar turun sedikit saat narasi
    o=v+bus*(1.12-.27*np.clip(e*1.5,0,1))
else: o=bus*db(5)
p=sp.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','alimiter=limit=0.84:level=0:attack=3:release=60','-f','f32le','-'],input=o.astype('<f4').tobytes(),stdout=sp.PIPE).stdout
o=np.frombuffer(p,'<f4').reshape(-1,2); w=wave.open('mix.wav','wb'); w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(o,-1,1)*32767).astype('<i2').tobytes());w.close()
w=wave.open('latar.wav','wb'); w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(bus,-1,1)*32767).astype('<i2').tobytes());w.close()
print('campuran',lufs(o),'LUFS; latar',lufs(bus),'puncak',round(20*np.log10(np.abs(o).max()),1)); m=bus.mean(1); print([int(round(20*np.log10(np.sqrt((m[i:i+2*SR]**2).mean())+1e-9))) for i in range(0,N-SR,2*SR)])
