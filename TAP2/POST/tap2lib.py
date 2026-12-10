import json, re, unicodedata, subprocess, difflib, numpy as np
R='/home/user/nguquynh_tap2'; SR=48000
S=json.load(open('/home/user/nguquynh_tap1/TAP2/prompts_tap2_khi_mat_mia_ra_doi.json'))['items']
SPK={it['n']:('lan' if it['speaker']=='B' else 'bach') for it in S}; TEXT={it['n']:it['text'] for it in S}
def norm(w): return re.sub(r'[^\w]','',unicodedata.normalize('NFC',w.lower()))
def tokens(s):
    out=[]
    for raw in s.split():
        if raw in ('–','-','—'):
            if out: out[-1]=(out[-1][0],out[-1][1] or ','); continue
        t=norm(raw)
        if not t: continue
        p='.' if re.search(r'[.!?…]["”»)]*$',raw) else (',' if re.search(r'[,;:]["”»)]*$',raw) else '')
        out.append((t,p))
    return out
def load(p,sr=SR):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True,check=True)
    return np.frombuffer(r.stdout,np.float32).copy()
def save(x,p,sr=SR): subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(sr),'-ac','1','-i','-','-c:a','pcm_f32le',p],input=x.astype(np.float32).tobytes(),check=True)
def env(x,sr=SR): 
    h=sr//100; n=len(x)//h*h; return 20*np.log10(np.sqrt((x[:n].reshape(-1,h)**2).mean(1))+1e-9)
def speech_span(x):
    e=env(x); i=np.where(e>-40)[0]; return (i[0]/100,(i[-1]+1)/100) if len(i) else (0,len(x)/SR)
def stretch(x,a,b,r,spk,ctx=0.10):
    a0=max(0,int((a-ctx)*SR)); b0=min(len(x),int((b+ctx)*SR)); seg=x[a0:b0]
    if abs(r-1)<0.005: y=seg
    elif spk=='lan':
        import parselmouth
        y=parselmouth.praat.call(parselmouth.Sound(seg.astype(np.float64),SR),'Lengthen (overlap-add)',75,600,r).values[0].astype(np.float32)
    else:
        p=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f'rubberband=tempo={1/r:.5f}:pitchq=quality:formant=preserved:transients=smooth:detector=soft:window=standard','-f','f32le','-'],input=seg.astype(np.float32).tobytes(),capture_output=True)
        y=np.frombuffer(p.stdout,np.float32)
    i0=int(round((a*SR-a0)*r)); n=int(round((b-a)*SR*r)); y=np.pad(y,(0,max(0,i0+n-len(y)))); return y[i0:i0+n].copy()
