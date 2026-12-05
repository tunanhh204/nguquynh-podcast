"""QC bản VOICE_REVISED: ASR giọng nhân bản (dialogue_full) -> so DOCX từng mục, đúng người nói, lệch khẩu hình."""
import json, subprocess, numpy as np, difflib, re, unicodedata
from faster_whisper import WhisperModel
ROOT='/home/user/nguquynh_tap1'; OUTD=f'{ROOT}/OUTPUT'
src=open(f'{OUTD}/PROJECT/align_clone_v4.py').read()
exec(src.split('def phrases(')[0])            # norm, toks, target_words, order, TL, SPK, TEXT
MX=json.load(open(f'{OUTD}/PROJECT/mix_v4.json')); HL=MX['hook']['hook_len']
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{ROOT}/work/clone_v4/dialogue_full.wav','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
m=WhisperModel('large-v3',device='cpu',compute_type='int8')
segs_,_=m.transcribe(x,language='vi',word_timestamps=True,beam_size=5,vad_filter=False,condition_on_previous_text=False)
OW=[dict(w=norm(w.word),s=w.start,e=w.end) for sg in segs_ for w in sg.words if norm(w.word)]
json.dump(OW,open(f'{OUTD}/REPORT/qc_data_v4/asr_words.json','w'),ensure_ascii=False)
AL={b['e']:b for b in json.load(open(f'{OUTD}/PROJECT/voice_align_v4.json'))['blocks']}
def check(e,sl,shift,label):
    tw=target_words(sl); t0=sl[0]['tl_in']+shift; t1=sl[-1]['tl_out']+shift
    ow=[w for w in OW if t0-0.3<=w['s']<t1+0.3]
    ref=toks(TEXT[e]); sm=difflib.SequenceMatcher(None,ref,[w['w'] for w in ow],autojunk=False)
    diffs=[(' '.join(ref[a:b]),' '.join(w['w'] for w in ow[c:d])) for tag,a,b,c,d in sm.get_opcodes() if tag!='equal']
    sm2=difflib.SequenceMatcher(None,[w['w'] for w in tw],[w['w'] for w in ow],autojunk=False)
    d=[ow[b.b+k]['s']-shift-tw[b.a+k]['s'] for b in sm2.get_matching_blocks() for k in range(b.size)]
    r=dict(e=e,where=label,spk=SPK[e],acc=round(sm.ratio(),3),diffs=diffs,n_sync=len(d),
           sync_med=round(float(np.median(d)),3) if d else None,sync_p90=round(float(np.percentile(np.abs(d),90)),3) if d else None)
    print(f"{label:4s} {e:5s} {SPK[e]:4s} giống DOCX {r['acc']:.3f} lệch TB {r['sync_med']} p90 {r['sync_p90']} {diffs[:3]}"); return r,d
rows=[]; offs=[]
hk=[s for s in TL['segments'] if s['e']=='2.3']
r,d=check('2.3',hk,-hk[0]['tl_in'],'HOOK'); rows.append(r)
for e,sl in order:
    r,d=check(e,sl,HL,'MAIN'); rows.append(r); offs+=d
a=np.abs(offs)
S=dict(words=len(a),abs_median=round(float(np.median(a)),3),p90=round(float(np.percentile(a,90)),3),le100=round(float((a<=0.1).mean())*100,1),le200=round(float((a<=0.2).mean())*100,1))
print('TỔNG',S)
json.dump(dict(summary=S,rows=rows),open(f'{OUTD}/REPORT/qc_data_v4/voice_qc.json','w'),ensure_ascii=False,indent=1)
