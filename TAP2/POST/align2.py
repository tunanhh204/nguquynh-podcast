"""Tập 2: chọn bản đọc, căn giọng theo khẩu hình từng clip, cắt gọn, xếp timeline."""
import sys,os,json,difflib,numpy as np
sys.path.insert(0,'/home/user/nguquynh_tap2/PROJECT'); from tap2lib import *
CL=f'{R}/work/clone'; AL=f'{R}/work/aligned'; os.makedirs(AL,exist_ok=True)
PAD0,PAD1=0.20,0.35; LO,HI=0.90,1.12
from faster_whisper import WhisperModel
asr=WhisperModel('large-v3',device='cpu',compute_type='int8')
def words(x16):
    segs,_=asr.transcribe(x16,language='vi',word_timestamps=True,beam_size=5,vad_filter=False,condition_on_previous_text=False)
    return [dict(w=norm(w.word),s=w.start,e=w.end) for sg in segs for w in sg.words if norm(w.word)]
def srcwords(n): return [dict(w=norm(w['w']),s=w['s'],e=w['e']) for w in json.load(open(f'{R}/work/asr/line_{n:03d}.json')) if norm(w['w'])]
REP={}; TL=[]; pos=10.0
for n in range(1,41):
    T=srcwords(n); s0,e0=T[0]['s'],T[-1]['e']; spk=SPK[n]; D=tokens(TEXT[n])
    cand=[]
    for k in range(3):
        p=f'{CL}/l{n:02d}_{k}.wav'
        if not os.path.exists(p): continue
        x=load(p); a,b=speech_span(x); cand.append((abs(np.log((b-a)/(e0-s0))),k,x))
    cand.sort(key=lambda c:c[0]); best=None
    for _,k,x in cand:
        x16=load(f'{CL}/l{n:02d}_{k}.wav',16000); W=words(x16)
        sm=difflib.SequenceMatcher(None,[d[0] for d in D],[w['w'] for w in W],autojunk=False); acc=sm.ratio()
        if best is None or acc>best[0]+0.03: best=(acc,k,x,W,sm)
        if acc>=0.93: best=(acc,k,x,W,sm); break
    acc,k,x,W,sm=best
    d2w={b.a+i:b.b+i for b in sm.get_matching_blocks() for i in range(b.size)}
    sm2=difflib.SequenceMatcher(None,[w['w'] for w in W],[t['w'] for t in T],autojunk=False)
    match={b.a+i:T[b.b+i] for b in sm2.get_matching_blocks() for i in range(b.size)}
    starts=[0]+[d2w[di]+1 for di,(t,p) in enumerate(D[:-1]) if p and di in d2w and d2w[di]+1<len(W)]
    starts=sorted(set(starts))
    anc=[(j,(match[j]['s'] if j in match else None)) for j in starts]
    anc[0]=(0,s0)
    anc=[(j,t) for j,t in anc if t is not None]
    # đoạn: ranh giới ở giữa khoảng lặng trước từ đầu mỗi vế
    cb=[max(0,(W[j]['s']+(W[j-1]['e'] if j>0 else W[j]['s']-0.1))/2) if j>0 else max(0,W[0]['s']-0.08) for j,_ in anc]+[min(len(x)/SR,W[-1]['e']+0.12)]
    span=[]
    for q,(j,t) in enumerate(anc):
        nxt=anc[q+1] if q+1<len(anc) else None
        if nxt: r=(nxt[1]-t)/(W[nxt[0]]['s']-W[j]['s'])
        else: r=(e0-t)/(W[-1]['e']-W[j]['s'])
        span.append(min(HI,max(LO,r)))
    N=int((max(e0,s0)+3)*SR)+len(x); out=np.zeros(N,np.float32); XF=int(0.010*SR); tend=0.0; cuts=[]
    for q,(j,t) in enumerate(anc):
        a,b=cb[q],cb[q+1]; r=span[q]
        start=t-(W[j]['s']-a)*r; start=max(start,tend-0.02 if q else 0.0)
        y=stretch(x,a,b,r,spk); f=int(0.008*SR) if q==0 else XF; g=int(0.008*SR) if q==len(anc)-1 else XF
        y[:f]*=np.linspace(0,1,f); y[-g:]*=np.linspace(1,0,g)
        i=int(round(start*SR)); out[i:i+len(y)]+=y; tend=start+len(y)/SR; cuts.append(dict(a=round(a,3),b=round(b,3),s=round(start,3),r=round(r,3)))
    vend=tend
    dur=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'{R}/source_clips/line_{n:03d}.mp4'],capture_output=True,text=True).stdout)
    vs=max(0.0,s0-PAD0); ve=min(dur,vend+PAD1); 
    seg=out[int(vs*SR):int(ve*SR)]; save(seg,f'{AL}/l{n:02d}.wav')
    # thời gian từng chữ (trong clip đã cắt) để làm phụ đề
    wt=[]
    for j,w in enumerate(W):
        q=max(i for i,(jj,_) in enumerate(anc) if jj<=j); c=cuts[q]
        ts=c['s']+(w['s']-c['a'])*c['r']-vs; te=c['s']+(min(w['e'],c['b'])-c['a'])*c['r']-vs
        wt.append(dict(w=w['w'],s=round(ts,3),e=round(te,3)))
    TL.append(dict(n=n,spk=spk,t='e' if S[n-1]['kind']=='EVIDENCE' else ('c' if S[n-1]['shot']=='close' and n!=39 else 'w'),take=k,acc=round(acc,3),
        vs=round(vs,3),ve=round(ve,3),d=round(ve-vs,3),pos=round(pos,3),words=wt,cuts=cuts,src_speech=[round(s0,2),round(e0,2)]))
    print(n,spk,'bản',k,'acc',round(acc,2),'r',min(span).__round__(2),max(span).__round__(2),'cắt',round(vs,2),'→',round(ve,2),flush=True)
    pos+=ve-vs
json.dump(dict(clips=TL,intro=10.0,outro_at=round(pos,3),outro=12.0,total=round(pos+12,3)),open(f'{R}/work/timeline_tap2.json','w'),ensure_ascii=False,indent=1)
print('OK tổng',round(pos+12,2))
