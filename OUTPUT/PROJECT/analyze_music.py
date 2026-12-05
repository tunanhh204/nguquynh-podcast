import librosa, numpy as np, json, glob, sys
from faster_whisper import WhisperModel
KEYS=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
maj=np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88]); mnr=np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17])
wm=WhisperModel('large-v3',device='cpu',compute_type='int8'); R={}
for f in sorted(glob.glob('*.mp3')):
    y,sr=librosa.load(f,sr=22050,mono=True)
    tempo,beats=librosa.beat.beat_track(y=y,sr=sr); bt=librosa.frames_to_time(beats,sr=sr); ibi=np.diff(bt)
    ch=librosa.feature.chroma_cqt(y=y,sr=sr).mean(1)
    sc=[(np.corrcoef(np.roll(maj,k),ch)[0,1],KEYS[k]+' major') for k in range(12)]+[(np.corrcoef(np.roll(mnr,k),ch)[0,1],KEYS[k]+' minor') for k in range(12)]
    S=np.abs(librosa.stft(y,n_fft=4096))**2; fq=librosa.fft_frequencies(sr=sr,n_fft=4096); tot=S.sum()
    vb=S[(fq>=250)&(fq<3500)].sum()/tot; low=S[fq<250].sum()/tot; hi=S[fq>=3500].sum()/tot
    rms=librosa.feature.rms(y=y,frame_length=2048,hop_length=512)[0]; t=librosa.frames_to_time(np.arange(len(rms)),sr=sr,hop_length=512)
    w=[20*np.log10(rms[(t>=a)&(t<a+5)].mean()+1e-9) for a in np.arange(0,t[-1]-5,5)]
    body=w[2:-2]
    on=librosa.onset.onset_detect(y=y,sr=sr,units='time'); cent=librosa.feature.spectral_centroid(y=y,sr=sr).mean()
    y16=librosa.resample(y,orig_sr=sr,target_sr=16000)
    segs,_=wm.transcribe(y16,language='en',vad_filter=True,beam_size=1)
    words=[(round(s.start,1),s.text.strip(),round(s.no_speech_prob,2)) for s in segs if s.text.strip()]
    R[f]=dict(dur=round(len(y)/sr,1),tempo=round(float(np.atleast_1d(tempo)[0]),1),beat_cv=round(float(ibi.std()/ibi.mean()),3),key=max(sc)[1],
        voice_band=round(float(vb),3),low=round(float(low),3),high=round(float(hi),3),centroid=int(cent),
        energy_body_range_db=round(float(max(body)-min(body)),1),energy_max_jump_db=round(float(np.max(np.abs(np.diff(body)))),1),
        energy_5s=[round(float(v),1) for v in w],onsets_per_s=round(len(on)/(len(y)/sr),2),asr=words[:6])
    print(f, json.dumps({k:v for k,v in R[f].items() if k!='energy_5s'},ensure_ascii=False)); print('   E5s',R[f]['energy_5s'])
json.dump(R,open('analysis.json','w'),indent=1)
