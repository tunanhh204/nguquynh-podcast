"""QC lời thoại v13: nhận dạng giọng nói trên track giọng đã căn, so với kịch bản (DOCX) từng câu."""
import json, re, unicodedata, difflib, subprocess, numpy as np
from faster_whisper import WhisperModel
R = '/home/user/nguquynh_tap1'
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{R}/work/lipsync/v13/voice_track_v13.wav', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
m = WhisperModel('large-v3', device='cpu', compute_type='int8', cpu_threads=4)
segs, _ = m.transcribe(x, language='vi', word_timestamps=True, beam_size=5, vad_filter=True, condition_on_previous_text=False)
W = [dict(w=w.word.strip(), s=round(w.start, 3), e=round(w.end, 3)) for sg in segs for w in sg.words]
json.dump(W, open(f'{R}/work/lipsync/v13/asr_words.json', 'w'), ensure_ascii=False)
norm = lambda w: re.sub(r'[^\w]', '', unicodedata.normalize('NFC', w.lower()))
AL = json.load(open(f'{R}/OUTPUT/PROJECT/voice_align_v13.json'))['blocks']
TEXT = {L['e']: L['text'] for L in json.load(open(f'{R}/work/clone_takes/lines.json'))}
tot = []
for b in AL:
    hyp = [norm(w['w']) for w in W if b['start'] - 0.3 <= w['s'] < b['end'] + 0.2 and norm(w['w'])]
    ref = [norm(t) for t in TEXT[b['e'].rstrip('h')].replace('.000', '000').split() if norm(t)]
    r = difflib.SequenceMatcher(None, ref, hyp, autojunk=False).ratio(); tot.append(r)
    miss = [ref[i] for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ref, hyp, autojunk=False).get_opcodes() if op in ('delete', 'replace') for i in range(i1, i2)]
    print(f"{b['e']:5s} khớp {r:.3f}  thiếu/khác: {' '.join(miss[:12])}", flush=True)
print('TB', round(float(np.mean(tot)), 3))
# Khoảng lặng giữa 2 chữ liên tiếp trong một câu (>0,25 s) – liệt kê kèm chữ đứng trước để đối chiếu dấu câu
print('--- khoảng ngắt > 0,25 s trong câu ---')
for b in AL:
    ws = [w for w in W if b['start'] - 0.3 <= w['s'] < b['end'] + 0.2]
    for p, q in zip(ws, ws[1:]):
        if q['s'] - p['e'] > 0.25: print(f"{b['e']:5s} {p['e']:7.2f}s  '{p['w']}' … '{q['w']}'  ngắt {q['s'] - p['e']:.2f}s")
