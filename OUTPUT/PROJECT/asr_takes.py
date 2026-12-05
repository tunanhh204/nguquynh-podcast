"""ASR từng chữ cho các bản đọc giọng nhân bản (work/clone_takes/*.wav) – chạy lặp tới khi đủ."""
import glob, json, os, subprocess, time, numpy as np
from faster_whisper import WhisperModel
TK = '/home/user/nguquynh_tap1/work/clone_takes'
m = WhisperModel('large-v3', device='cpu', compute_type='int8', cpu_threads=2)
while True:
    todo = [p for p in sorted(glob.glob(f'{TK}/*_[0-9].wav')) if not os.path.exists(p[:-4] + '.words.json')]
    if not todo:
        if os.path.exists(f'{TK}/lines.json'): break
        time.sleep(20); continue
    for p in todo:
        x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
        segs, _ = m.transcribe(x, language='vi', word_timestamps=True, beam_size=5, vad_filter=False, condition_on_previous_text=False)
        W = [dict(w=w.word.strip(), s=round(w.start, 3), e=round(w.end, 3)) for sg in segs for w in sg.words]
        json.dump(W, open(p[:-4] + '.words.json', 'w'), ensure_ascii=False); print(os.path.basename(p), ' '.join(w['w'] for w in W)[:150], flush=True)
