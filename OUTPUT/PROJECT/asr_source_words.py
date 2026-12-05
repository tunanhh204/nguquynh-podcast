"""ASR từng chữ (có mốc thời gian) trên clip nguồn đang dùng – để đặt điểm cắt theo khẩu hình và căn giọng Vbee."""
import json, os, subprocess, numpy as np
from faster_whisper import WhisperModel
ROOT = '/home/user/nguquynh_tap1'; OUT = f'{ROOT}/work/src_words'
exec(open(f'{ROOT}/OUTPUT/PROJECT/build_revised.py').read().split('# Hòa tan')[0].split('EDIT = [')[0])
src = open(f'{ROOT}/OUTPUT/PROJECT/build_revised.py').read(); OUTD = f'{ROOT}/OUTPUT'
EDIT = eval('[' + src.split('EDIT = [')[1].split('\n]\n')[0] + ']')
m = WhisperModel('large-v3', device='cpu', compute_type='int8')
for it in EDIT:
    c = it['c']; f = f'{OUT}/{c}.json'
    if os.path.exists(f): continue
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{ROOT}/source_clips/{c}.mp4', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True)
    x = np.frombuffer(r.stdout, np.float32)
    segs, _ = m.transcribe(x, language='vi', word_timestamps=True, beam_size=5, vad_filter=False, condition_on_previous_text=False)
    w = [dict(w=w.word.strip(), s=round(w.start, 3), e=round(w.end, 3), p=round(w.probability, 3)) for sg in segs for w in sg.words]
    json.dump(dict(clip=c, dur=len(x) / 16000, words=w), open(f, 'w'), ensure_ascii=False)
    print(c, ' '.join(q['w'] for q in w), flush=True)
