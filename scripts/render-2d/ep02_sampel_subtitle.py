C=[(0.9,2.0,"Di Tarakan,"),(2.0,5.2,"kalau ada anak kecil hilang\\Nsaat magrib,"),(5.2,8.4,"orang tua tidak hanya\\Nmencarinya di jalan."),
(9.1,10.9,"Mereka juga mencarinya"),(10.9,13.3,"di rimbunan pohon berduri."),
(14.4,16.6,"Sore itu, di sebuah kampung"),(16.6,19.4,"di Pulau Tarakan,\\NKalimantan Utara,"),(19.5,22.0,"seorang anak berumur\\Nlima tahun"),(22.0,25.4,"masih bermain di halaman\\Nrumah panggung.")]
f=lambda t:'0:00:%05.2f'%t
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
open('sub.ass','w').write(h+''.join(f"Dialogue: 0,{f(a)},{f(b)},S,,0,0,0,,{{\\fad(120,100)}}{t}\n" for a,b,t in C))
w=' '.join(t.replace('\\N',' ') for *_,t in C)
n=open('/home/user/kantong-horor/episodes/ep02/ep02_naskah.md').read().split('(Siap Baca TTS)\n')[1].split('\n\n')
print(w==' '.join(n[:2]).strip()); 
