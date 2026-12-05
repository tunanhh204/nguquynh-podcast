"""QC bản V2_VBEE: ASR giọng đã căn -> so DOCX từng mục + lệch khẩu hình (đầu chữ giọng mới so với đầu chữ gốc trên hình)."""
import json, subprocess, numpy as np, difflib, re, unicodedata
from faster_whisper import WhisperModel
ROOT='/home/user/nguquynh_tap1'; OUTD=f'{ROOT}/OUTPUT'
exec(open(f'{OUTD}/PROJECT/align_voice_v3.py').read().split('# ---------------------------------------------------------------- 2)')[0])
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{ROOT}/work/vbee/dialogue_v2.wav','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
m=WhisperModel('large-v3',device='cpu',compute_type='int8')
segs_,_=m.transcribe(x,language='vi',word_timestamps=True,beam_size=5,vad_filter=False,condition_on_previous_text=False)
OW=[dict(w=norm(w.word),s=w.start,e=w.end) for sg in segs_ for w in sg.words if norm(w.word)]
DOCX={}
for l in open(f'{OUTD}/VOICE/LOI_THOAI_THAM_CHIEU.txt',encoding='utf-8'):
    f=[q.strip() for q in l.split('|')]
    if len(f)>=4 and f[0].isdigit(): DOCX[f[1]]=f[3]
rows=[]; offs=[]
for e,spk,sl in order:
    tw=target_words(sl,HL); t0=sl[0]['tl_in']+HL; t1=sl[-1]['tl_out']+HL
    ow=[w for w in OW if t0-0.3<=w['s']<t1+0.3]
    ref=[norm(q) for q in DOCX[e].split() if norm(q)]
    sm=difflib.SequenceMatcher(None,ref,[w['w'] for w in ow],autojunk=False)
    diffs=[(' '.join(ref[a:b]),' '.join(w['w'] for w in ow[c:d])) for tag,a,b,c,d in sm.get_opcodes() if tag!='equal']
    sm2=difflib.SequenceMatcher(None,[w['w'] for w in tw],[w['w'] for w in ow],autojunk=False)
    d=[ow[b.b+k]['s']-tw[b.a+k]['s'] for b in sm2.get_matching_blocks() for k in range(b.size)]
    offs+=d
    rows.append(dict(e=e,spk=spk,acc=round(sm.ratio(),3),diffs=diffs,sync_med=round(float(np.median(d)),3) if d else None,
                     sync_p90=round(float(np.percentile(np.abs(d),90)),3) if d else None,n=len(d)))
    print(f"{e:5s} {spk:4s} giống DOCX {sm.ratio():.3f}  lệch khẩu hình TB {rows[-1]['sync_med']}  p90 {rows[-1]['sync_p90']}  {diffs[:4]}")
a=np.abs(offs); print('TỔNG: chữ', len(a), 'lệch |median|', round(float(np.median(a)),3), 'p90', round(float(np.percentile(a,90)),3), '≤0,1s:', round(float((a<=0.1).mean())*100,1),'%')
json.dump(dict(rows=rows,abs_median=float(np.median(a)),p90=float(np.percentile(a,90)),le100ms=float((a<=0.1).mean())),open(f'{OUTD}/REPORT/qc_data_v3/vbee_qc.json','w'),ensure_ascii=False,indent=1)
