#!/usr/bin/env python3
"""Cari waktu tiap kalimat naskah di narasi.wav dari jedanya (tanpa pengenal suara).
python3 selaras.py narasi.wav naskah.md kalimat.json   -> [[mulai,selesai],...] + tanda kalimat yang meragukan"""
import sys,re,json,subprocess as sp,numpy as np
def naskah(p):
    T=open(p).read().split('(Siap Baca TTS)\n')[1].split('\n## ')[0].strip().split('\n\n')
    return [(i+1,s) for i,x in enumerate(T) for s in re.split(r'(?<=[.!?])\s+(?=[A-Z])',x.strip())]
suku=lambda s:len(re.findall(r'(?:ai|au|oi)(?![a-z])|[aiueo]',s.lower()))
def ucap(p,H=.01):
    x=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','16000','-af','highpass=f=90','-f','f32le','-'],stdout=sp.PIPE,check=True).stdout,'<f4')
    n=int(16000*H); e=x[:len(x)//n*n].reshape(-1,n); e=20*np.log10(np.sqrt((e**2).mean(1))+1e-7)
    e=np.convolve(e,np.ones(3)/3,'same'); lo,hi=np.percentile(e,5),np.percentile(e,90); th=max(lo+8,hi-32); on=e>th
    d=np.flatnonzero(np.diff(np.r_[0,on.astype(int),0])); S=[[a*H,b*H] for a,b in d.reshape(-1,2) if (b-a)*H>=.05]
    o=[]
    for a,b in S:
        if o and a-o[-1][1]<.12: o[-1][1]=b
        else: o.append([a,b])
    return [s for s in o if s[1]-s[0]>=.08],(lo,hi,th)
def selaras(S,K):
    m,n=len(S),len(K); w=np.array([suku(s) for _,s in K],float); kom=np.array([len(re.findall(r',|\.\.\. ',s)) for _,s in K])
    P=np.r_[0,np.cumsum([b-a for a,b in S])]; laju=P[-1]/w.sum()       # detik bicara per suku kata
    gap=np.array([S[i+1][0]-S[i][1] for i in range(m-1)]+[9]); INF=1e9
    D=np.full((n+1,m+1),INF); B=np.zeros((n+1,m+1),int); D[0,0]=0
    for k in range(1,n+1):
        for j in range(k,m+1):
            for i in range(k-1,j):
                if D[k-1,i]>=INF: continue
                d=P[j]-P[i]; c=8*np.log(d/(laju*w[k-1]))**2*min(1.5,(w[k-1]/12)**.5)
                g=np.sort(gap[i:j-1])[::-1]; c+=sum(max(0,x-.3)*(1.2 if q<kom[k-1] else 5) for q,x in enumerate(g))
                if k<n: want=.75 if K[k][0]!=K[k-1][0] else .4; c+=3*max(0,want-gap[j-1])/want
                if D[k-1,i]+c<D[k,j]: D[k,j]=D[k-1,i]+c; B[k,j]=i
    j=m;R=[]
    for k in range(n,0,-1): i=B[k,j]; R.append([round(max(0,S[i][0]-.04),2),round(S[j-1][1]+.06,2),(P[j]-P[i])/(laju*w[k-1])]); j=i
    return R[::-1],laju
if __name__=='__main__':
    K=naskah(sys.argv[2]); S,lv=ucap(sys.argv[1]); R,l=selaras(S,K); print(len(S),'potongan',np.round(lv,1),'laju %.3f dtk/suku'%l)
    for i,((a,b,r),(p,s)) in enumerate(zip(R,K)): print(f"{i+1:2d} P{p:<2d} {a:6.2f} {b:6.2f} jeda {(R[i+1][0]-b) if i+1<len(R) else 0:4.2f} rasio {r:.2f}{' <<' if not .72<r<1.4 else '   '} {s[:60]}")
    json.dump([r[:2] for r in R],open(sys.argv[3],'w')); json.dump(S,open('ucap.json','w'))
