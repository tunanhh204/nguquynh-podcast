"""Nhận dạng lời thoại (word-level) và đối chiếu với 36 đoạn DOCX.
Dùng: python3 transcribe_match.py <analysis_dir> [<analysis_dir> ...]
Ghi: transcript.json, match.json trong từng analysis_dir.
"""
import json, re, sys, os, difflib, unicodedata, wave
import numpy as np
from faster_whisper import WhisperModel

DOCX = json.load(open('/home/user/nguquynh_tap1/docs/docx_entries.json'))
MODEL = os.environ.get('WMODEL', 'medium')

def norm(s):
    s = unicodedata.normalize('NFC', s.lower())
    s = re.sub(r'[^\w\s]', ' ', s)
    return s.split()

def best_matches(words):
    """So từng đoạn DOCX với transcript bằng cửa sổ trượt; trả về độ phủ và vị trí."""
    tw = [norm(w['word'])[0] if norm(w['word']) else '' for w in words]
    out = []
    for e in DOCX:
        ref = norm(e['text']); L = len(ref)
        if not tw: break
        best = (0, 0, 0)
        for i in range(0, max(1, len(tw) - L // 2)):
            for span in (L - 3, L, L + 3):
                seg = tw[i:i + max(span, 1)]
                r = difflib.SequenceMatcher(None, ref, seg, autojunk=False).ratio()
                if r > best[0]: best = (r, i, i + len(seg))
        if best[0] >= 0.45:
            i, j = best[1], best[2] - 1
            sm = difflib.SequenceMatcher(None, ref, tw[best[1]:best[2]], autojunk=False)
            miss = [' '.join(ref[a1:a2]) for t, a1, a2, b1, b2 in sm.get_opcodes() if t in ('delete', 'replace')]
            extra = [' '.join(tw[best[1]:best[2]][b1:b2]) for t, a1, a2, b1, b2 in sm.get_opcodes() if t in ('insert', 'replace')]
            out.append(dict(id=e['id'], speaker=e['sp'], score=round(best[0], 3),
                            start=round(words[i]['start'], 2), end=round(words[j]['end'], 2),
                            ref_missing=miss, heard_diff=extra))
    return sorted(out, key=lambda x: -x['score'])

model = WhisperModel(MODEL, device='cpu', compute_type='int8')
for d in sys.argv[1:]:
    wav = os.path.join(d, 'audio16k.wav')
    if not os.path.exists(wav):
        print(d, 'NO AUDIO'); continue
    with wave.open(wav) as wf:
        audio = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    segs, info = model.transcribe(audio, language='vi', word_timestamps=True, vad_filter=False, beam_size=5)
    words, text = [], []
    for s in segs:
        text.append(s.text.strip())
        for w in s.words or []:
            words.append(dict(word=w.word.strip(), start=w.start, end=w.end, p=round(w.probability, 3)))
    json.dump(dict(text=' '.join(text), words=words), open(os.path.join(d, 'transcript.json'), 'w'), ensure_ascii=False, indent=1)
    m = best_matches(words)
    json.dump(m, open(os.path.join(d, 'match.json'), 'w'), ensure_ascii=False, indent=1)
    print('==', os.path.basename(d), '|', ' '.join(text))
    for x in m[:3]:
        print('   match', x['id'], x['speaker'], x['score'], f"{x['start']}-{x['end']}s", 'thiếu:', x['ref_missing'], 'khác:', x['heard_diff'])
    if words: print('   speech span: %.2f - %.2f' % (words[0]['start'], words[-1]['end']))
