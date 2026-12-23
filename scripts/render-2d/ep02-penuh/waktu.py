#!/usr/bin/env python3
"""waktu.json + srt + jeda dari kalimat naskah. Tanpa argumen: perkiraan. Dengan kalimat.json ([[mulai,selesai],...]): waktu asli."""
import json,re,sys,os
T=open(os.environ.get('NASKAH','ep02_naskah.md')).read().split('(Siap Baca TTS)\n')[1].split('\n## ')[0].strip().split('\n\n')
K=[(p+1,s) for p,x in enumerate(T) for s in re.split(r'(?<=[.!?])\s+(?=[A-Z])',x.strip())]
if len(sys.argv)>1: R=json.load(open(sys.argv[1])); assert len(R)==len(K)
else:
    t=.8;R=[]
    for i,(p,s) in enumerate(K):
        d=len(s.split())/2.05+.25+(.9 if '...' in s else 0); R.append([round(t,2),round(t+d,2)]); t+=d+(1.05 if i+1<len(K) and K[i+1][0]!=p else .45)
f=lambda t:'%02d:%02d:%06.3f'%(t//3600,t%3600//60,t%60)
open('ep02_narasi.srt','w').write('\n'.join(f"{i+1}\n{f(a).replace('.',',')} --> {f(b).replace('.',',')}\n{s}\n" for i,((a,b),(p,s)) in enumerate(zip(R,K))))
open('ep02_jeda.txt','w').write('no | paragraf | mulai | selesai | jeda | kalimat\n'+''.join(f"{i+1} | {p} | {a:.2f} | {b:.2f} | {(R[i+1][0]-b) if i+1<len(R) else 0:.2f} | {s}\n" for i,((a,b),(p,s)) in enumerate(zip(R,K))))
ix=lambda w:next(i for i,(p,s) in enumerate(K) if w in s)
first=lambda p:next(i for i,k in enumerate(K) if k[0]==p)
cut=lambda i:round((R[i-1][1]+R[i][0])/2,3) if i else 0
st=[first(1),first(2),first(3),first(4),first(5),ix('Malam itu'),first(6),first(7),first(8),first(9),first(10)]; end=round(R[-1][1]+2.2,3)
c=[cut(i) for i in st]+[end]; g=lambda i,fr:round(R[i][0]+(R[i][1]-R[i][0])*fr,2)
json.dump(dict(cs=[['%02d'%(i+1),c[i],c[i+1]] for i in range(11)],akhir=end,kunci={**dict(goyang=g(ix('Malam itu'),.35),indalau=g(ix('Indalau'),.6),pohon=g(ix('Tadi ada'),.62)),**(json.load(open('kunci.json')) if os.path.exists('kunci.json') else {})},kalimat=[[a,b,p,s] for (a,b),(p,s) in zip(R,K)]),open('waktu.json','w'),ensure_ascii=False,indent=0)
print(len(K),'kalimat, akhir',end,[(i+1,round(c[i+1]-c[i],1)) for i in range(11)])
