"""'Foods' đọc trọn: máy đọc 'Phút-xơ' (có âm s thật) -> cắt bỏ nguyên âm 'ơ' thừa sau âm s, giữ 'Phút-s' liền mạch.
Vào: work/clone_takes_v7/raw/<mục>_<k>.wav   Ra: work/clone_takes_v7/<mục>_<k>.wav + .words.json + foods_fix.json"""
import json, glob, os, re, numpy as np, soundfile as sf, scipy.signal as ss, unicodedata
from faster_whisper import WhisperModel
D = '/home/user/nguquynh_tap1/work/clone_takes_v7'; m = WhisperModel('large-v3', device='cpu', compute_type='int8')
def norm(w): return re.sub(r'[^\w]', '', unicodedata.normalize('NFC', w.lower()))
def words(x, sr):
    sg, _ = m.transcribe(ss.resample_poly(x, 16000, sr).astype(np.float32), language='vi', word_timestamps=True, beam_size=5, condition_on_previous_text=False)
    return [dict(w=w.word.strip(), s=round(w.start, 3), e=round(w.end, 3)) for s in sg for w in s.words]
LOG = {}
for p in sorted(glob.glob(f'{D}/raw/*.wav')):
    name = os.path.basename(p)[:-4]; x, sr = sf.read(p, dtype='float32'); W = words(x, sr)
    hop = int(0.005 * sr); f, t, S = ss.stft(x, sr, nperseg=int(0.02 * sr), noverlap=int(0.02 * sr) - hop); P = np.abs(S) ** 2
    hf = P[(f > 4500) & (f < 11000)].sum(0); tot = P[f > 80].sum(0) + 1e-12; low = P[(f > 100) & (f < 1500)].sum(0)
    r = hf / tot; edb = 10 * np.log10(tot); ldb = 10 * np.log10(low + 1e-12); emax = edb.max()
    fr = (r > 0.45) & (edb > emax - 42)
    cuts = []
    for i, w in enumerate(W):
        if norm(w['w']) not in ('phút', 'phut', 'food', 'foods', 'fút'): continue
        k0 = int((w['s'] + 0.12) / 0.005); k1 = int(min(len(fr) - 1, ((W[i + 2]['s'] if i + 2 < len(W) else w['e'] + 0.8)) / 0.005))
        run = None; k = k0
        while k < k1:                                       # đoạn xát >= 40 ms đầu tiên sau nguyên âm 'u'
            if fr[k]:
                j = k
                while j < k1 and fr[j]: j += 1
                if (j - k) * 0.005 >= 0.04: run = (k, j); break
                k = j
            k += 1
        if not run: continue
        fs, fe = run; fe = min(fe, fs + int(0.13 / 0.005))  # âm s dài tối đa 130 ms
        # nguyên âm 'ơ' sau s: năng lượng dải thấp cao; kết thúc khi tụt 25 dB dưới đỉnh của nó hoặc gặp chữ kế
        nxt = next((W[q]['s'] for q in range(i + 1, len(W)) if norm(W[q]['w']) not in ('xơ', 'sơ', 'xờ', 'sờ', 's', 'x', 'xo', 'so')), None)
        v1 = int(min(k1, (nxt if nxt else w['e'] + 0.6) / 0.005)); seg = ldb[run[1]:v1]
        if len(seg) < 4: continue
        pk = run[1] + int(np.argmax(seg[:int(0.25 / 0.005)])) if len(seg) > 2 else run[1]
        ve = pk
        while ve < v1 and ldb[ve] > ldb[pk] - 25: ve += 1
        a, b = fe * hop, ve * hop
        cuts.append(dict(word=w['w'], s_start=round(fs * 0.005, 3), s_end=round(fe * 0.005, 3), cut_to=round(ve * 0.005, 3), next_word=nxt))
    y = x.copy(); segs = []; last = 0
    for c in cuts:
        a, b = int(c['s_end'] * sr), int(c['cut_to'] * sr)
        part = y[last:a].copy(); fd = int(0.03 * sr); part[-fd:] *= np.linspace(1, 0, fd) ** 1.5   # âm s nhỏ dần tự nhiên
        segs.append(part)
        if c['next_word'] is not None and c['next_word'] - c['cut_to'] < 0.12:                # chữ kế đọc liền (không dấu câu)
            segs.append(np.zeros(int(0.04 * sr), np.float32))
        last = b
        q = y[last:last + int(0.01 * sr)]; y[last:last + len(q)] *= np.linspace(0, 1, len(q))
    segs.append(y[last:]); z = np.concatenate(segs)
    sf.write(f'{D}/{name}.wav', z, sr); W2 = words(z, sr); json.dump(W2, open(f'{D}/{name}.words.json', 'w'), ensure_ascii=False)
    LOG[name] = dict(cuts=cuts, text=' '.join(w['w'] for w in W2))
    print(name, [(c['word'], c['s_start'], c['s_end'], c['cut_to']) for c in cuts], '|', LOG[name]['text'], flush=True)
json.dump(LOG, open(f'{D}/foods_fix.json', 'w'), ensure_ascii=False, indent=1)
