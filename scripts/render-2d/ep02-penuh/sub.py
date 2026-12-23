#!/usr/bin/env python3
"""sub.ass dari waktu.json (dan ucap.json bila ada). Potongan pendek, maksimal 2 baris, batas potongan ditarik ke jeda ucapan terdekat."""
import json,re,os,textwrap
T=json.load(open('waktu.json')); U=json.load(open('ucap.json')) if os.path.exists('ucap.json') else []
suku=lambda s:max(1,len(re.findall(r'(?:ai|au|oi)(?![a-z])|[aiueo]',s.lower()))); L=25
muat=lambda s:len(textwrap.wrap(s,L))<=2
def pecah(s):
    o=[]
    for kl in re.split(r'(?<=,)\s+|(?<=\.\.\.)\s+(?=[a-z])',s):
        w=kl.split()
        if muat(kl): o.append(kl); continue
        n=-(-len(kl)//42); q=[];tgt=len(kl)/n
        for x in w:
            if q and (len(' '.join(q[-1]+[x]))>tgt+4 and len(q)<n or not muat(' '.join(q[-1]+[x]))): q.append([x])
            elif q: q[-1].append(x)
            else: q=[[x]]
        # jangan putus sesudah kata sambung
        for i in range(len(q)-1):
            while len(q[i])>2 and q[i][-1].lower() in ('di','ke','dari','yang','dan','tidak','sampai','ada','sebuah','seorang','tepi'): q[i+1].insert(0,q[i].pop())
        o+=[' '.join(x) for x in q]
    g=[]                                   # gabung potongan pendek
    for x in o:
        if g and muat(g[-1]+' '+x) and (len(x)<14 or len(g[-1])<14) and not g[-1].endswith('...'): g[-1]+=' '+x
        else: g.append(x)
    return g
def baris(s):
    if len(s)<=L: return s
    w=s.split(); b=min(range(1,len(w)),key=lambda i:(abs(len(' '.join(w[:i]))-len(' '.join(w[i:])))+(6 if w[i-1].lower() in ('di','ke','dari','yang','sampai','tidak') else 0)-(4 if w[i-1].endswith(',') else 0)))
    return ' '.join(w[:b])+'\\N'+' '.join(w[b:])
TETAP=['Warga Tarakan menyebutnya|Indalau.','Di kampungmu, anak-anak|juga dilarang main|saat magrib?','Sore itu, di sebuah kampung|di Pulau Tarakan,|Kalimantan Utara,|seorang anak|berumur lima tahun|masih bermain di halaman rumah panggung.','Sosok yang konon suka|menyembunyikan anak kecil|di dalam rimbunan belungis.','Tapi di rambutnya|terselip sehelai daun belungis yang berduri.','Tempat yang sudah diperiksa|berkali-kali semalam.']
TETAP={x.replace('|',' '):x.split('|') for x in TETAP}
C=[]
for n,(a,b,p,s) in enumerate(T['kalimat']):
    c=TETAP.get(s) or pecah(s); assert ' '.join(c)==s; W=[suku(x) for x in c]; seg=[x for x in U if x[0]<b and x[1]>a] or [[a,b]]; tot=sum(y-x for x,y in seg)
    def pos(f):
        q=f*tot
        for x,y in seg:
            if q<=y-x: return x+q
            q-=y-x
        return seg[-1][1]
    gaps=[(seg[i][1],seg[i+1][0]) for i in range(len(seg)-1)]; t=[a]; ac=0
    for i in range(len(c)-1):
        ac+=W[i]; z=pos(ac/sum(W)); h=[g for g in gaps if abs((g[0]+g[1])/2-z)<(.9 if re.search(r'[,.]$',c[i]) or c[i+1]=='Indalau.' else .35) and g[0]>t[-1]+.4]
        t.append(max(h,key=lambda g:g[1]-g[0])[1]-.05 if h else z)
    nx=T['kalimat'][n+1][0] if n+1<len(T['kalimat']) else T['akhir']-.3
    t.append(min(b+.35,nx-.08)); C+=[(t[i],t[i+1],c[i]) for i in range(len(c))]
assert ' '.join(x[2] for x in C)==' '.join(k[3] for k in T['kalimat'])
f=lambda t:'%d:%02d:%05.2f'%(t//3600,t%3600//60,t%60)
h="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: S,Inter,60,&H00F2F5F7,&H00F2F5F7,&H00101010,&H70000000,1,0,0,0,100,100,0,0,4,2,22,2,90,90,390,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
open('sub.ass','w').write(h+''.join(f"Dialogue: 0,{f(a)},{f(b)},S,,0,0,0,,{{\\fad(120,100)}}{baris(t)}\n" for a,b,t in C))
for a,b,t in C: print(f'{a:6.2f} {b:6.2f} {b-a:4.1f}  {baris(t)}'+('  <<cepat' if len(t)/(b-a)>20 else ''))
