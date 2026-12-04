"""Lượt nhận dạng độc lập thứ 2 bằng large-v3 (không prompt), ghi transcript_lv3.json."""
import json, os, sys, wave, numpy as np
from faster_whisper import WhisperModel
model = WhisperModel('large-v3', device='cpu', compute_type='int8', cpu_threads=4)
for d in sys.argv[1:]:
    out = os.path.join(d, 'transcript_lv3.json')
    if os.path.exists(out): continue
    with wave.open(os.path.join(d, 'audio16k.wav')) as wf:
        a = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    segs, _ = model.transcribe(a, language='vi', word_timestamps=True, vad_filter=False, beam_size=5)
    words, text = [], []
    for s in segs:
        text.append(s.text.strip())
        words += [dict(word=w.word.strip(), start=w.start, end=w.end, p=round(w.probability, 3)) for w in (s.words or [])]
    json.dump(dict(text=' '.join(text), words=words), open(out, 'w'), ensure_ascii=False, indent=1)
    print('==', os.path.basename(d), '|', ' '.join(text), flush=True)
