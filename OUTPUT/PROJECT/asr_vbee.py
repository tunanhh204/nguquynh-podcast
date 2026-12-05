"""ASR từng chữ trên 2 file giọng Vbee (Lan, Bách) -> work/vbee/{name}_words.json"""
import json, subprocess, numpy as np
from faster_whisper import WhisperModel
ROOT = '/home/user/nguquynh_tap1'
m = WhisperModel('large-v3', device='cpu', compute_type='int8')
for n in ['lan', 'bach']:
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{ROOT}/work/vbee/voice_{n}.mp3', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
    segs, _ = m.transcribe(x, language='vi', word_timestamps=True, beam_size=5, vad_filter=False, condition_on_previous_text=False)
    w = [dict(w=w.word.strip(), s=round(w.start, 3), e=round(w.end, 3), p=round(w.probability, 3)) for sg in segs for w in sg.words]
    json.dump(dict(name=n, dur=len(x) / 16000, words=w), open(f'{ROOT}/work/vbee/{n}_words.json', 'w'), ensure_ascii=False)
    print(n, ' '.join(q['w'] for q in w), flush=True)
