import json,subprocess,sys,numpy as np
sys.path.insert(0,'/home/user/nguquynh_tap2/PROJECT'); from tap2lib import *
import soundfile as sf
TLJ=json.load(open(f'{R}/work/timeline_tap2.json')); AL=f'{R}/work/aligned'; OUT=f'{R}/work/voice'
subprocess.run(['mkdir','-p',OUT]); N=int((TLJ['total']+1)*SR)
trk={'bach':np.zeros(N,np.float32),'lan':np.zeros(N,np.float32)}
for c in TLJ['clips']:
    x=load(f"{AL}/l{c['n']:02d}.wav"); i=int(round(c['pos']*SR)); trk[c['spk']][i:i+len(x)]+=x[:N-i]
EQ=json.load(open('/home/user/nguquynh_tap1/OUTPUT/PROJECT/mix_v7.json'))['eq']; IR='/home/user/nguquynh_tap1/work/vbee/room_ir.wav'
def run(c): r=subprocess.run(c,capture_output=True,text=True); assert r.returncode==0,r.stderr[-1500:]; return r
def lufs(p):
    r=subprocess.run(['ffmpeg','-nostdin','-i',p,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    return float(r[r.rfind('I:'):].split()[1])
def f0(src,dst,k=1.15):
    import parselmouth
    from parselmouth.praat import call
    x,sr=sf.read(src,dtype='float64'); s=parselmouth.Sound(x,sr); man=call(s,'To Manipulation',0.01,120,450); pt=call(man,'Extract pitch tier')
    n=call(pt,'Get number of points'); ts=[call(pt,'Get time from index',i) for i in range(1,n+1)]; fs=np.array([call(pt,'Get value at index',i) for i in range(1,n+1)]); med=float(np.median(fs))
    p2=call('Create PitchTier','p',s.xmin,s.xmax)
    for t,f in zip(ts,fs): call(p2,'Add point',t,float(med*(f/med)**k))
    call([man,p2],'Replace pitch tier'); y=call(man,'Get resynthesis (overlap-add)').values[0]; sf.write(dst,y[:len(x)].astype(np.float32),sr,subtype='FLOAT')
outs=[]
for spk in ['lan','bach']:
    p=f'{OUT}/raw_{spk}.wav'; save(trk[spk],p); src=p; eq=EQ[spk]
    if spk=='lan': f0(p,f'{OUT}/raw_lan_f0.wav'); src=f'{OUT}/raw_lan_f0.wav'; eq={b:min(v,2.0) for b,v in eq.items()}
    fe="firequalizer=gain_entry='"+';'.join(f'entry({b},{v:.2f})' for b,v in eq.items())+"'"
    g=-20-lufs(src)
    comp='acompressor=threshold=-22dB:ratio=1.6:attack=20:release=250:makeup=1.3:knee=8' if spk=='lan' else 'acompressor=threshold=-24dB:ratio=2:attack=15:release=200:makeup=1.5:knee=6'
    chain=f'volume={g:.2f}dB,highpass=f=70,{fe},deesser=i=0.25:m=0.5:f=0.5,{comp}'; wet=-30 if spk=='lan' else -20; o=f'{OUT}/proc_{spk}.wav'
    run(['ffmpeg','-nostdin','-v','error','-y','-i',src,'-i',IR,'-filter_complex',f'[0:a]{chain},asplit=2[d][w0];[w0][1:a]afir=dry=10:wet=10[w];[w]volume={wet}dB[wl];[d][wl]amix=inputs=2:normalize=0:duration=first[o]','-map','[o]','-c:a','pcm_f32le','-ar',str(SR),o]); outs.append(o)
gl={o:-20-lufs(o) for o in outs}; out=f'{OUT}/voice_track.wav'
run(['ffmpeg','-nostdin','-v','error','-y','-i',outs[0],'-i',outs[1],'-filter_complex',f'[0:a]volume={gl[outs[0]]:.2f}dB[a];[1:a]volume={gl[outs[1]]:.2f}dB[b];[a][b]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.89:attack=5:release=60,apad[o]','-map','[o]','-t',f"{TLJ['total']:.3f}",'-c:a','pcm_f32le',out])
print('OK',out,lufs(out))
