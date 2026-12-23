import json,subprocess as sp,numpy as np
SR=44100
rd=lambda p:np.frombuffer(sp.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','44100','-af','highpass=f=250,lowpass=f=5000','-f','f32le','-'],stdout=sp.PIPE).stdout,'<f4')
m,b=rd('mix.wav'),rd('latar.wav'); T=json.load(open('waktu.json')); r=lambda x,a,z:20*np.log10(np.sqrt((x[int(a*SR):int(z*SR)]**2).mean())+1e-9)
d=[r(m,a,z)-r(b,a,z) for a,z,_,_ in T['kalimat']]; print('narasi di atas latar (dB):',np.round(d,1).tolist(),'min',round(min(d),1))
for n,a,z in [('tawa',101.8,102.5),('gesekan',60,60.6),('S6 sunyi',64.35,64.75),('azan',28.2,29.0)]: print(n,'latar',round(r(b,a,z),1),'campuran',round(r(m,a,z),1))
