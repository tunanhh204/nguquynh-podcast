"""'Foods' đọc trọn (v7b): giữ nguyên bản đọc gốc (ngữ điệu tự nhiên, 'Phút' rõ), chèn âm /s/ thật của CHÍNH giọng nhân bản
ngay sau phụ âm 't' -> 'Phút-s'. Âm /s/ lấy từ bản máy đọc 'Phút-xơ' (work/clone_takes_v7/raw), giữ đúng tỉ lệ âm lượng s/nguyên âm.
Ra: work/clone_takes_v7/<mục>_<k>.wav + .words.json (thay cho bản gốc khi căn giọng) + foods_fix2.json"""
import json, numpy as np, soundfile as sf, scipy.signal as ss, re, unicodedata
R = '/home/user/nguquynh_tap1/work'; TK = f'{R}/clone_takes'; O = f'{R}/clone_takes_v7'; SR = 48000; H = 0.005
def norm(w): return re.sub(r'[^\w]', '', unicodedata.normalize('NFC', w.lower()))
def frames(x):
    hop = int(H * SR); f, t, S = ss.stft(x, SR, nperseg=int(0.02 * SR), noverlap=int(0.02 * SR) - hop); P = np.abs(S) ** 2
    tot = P[f > 80].sum(0) + 1e-12; return 10 * np.log10(tot), P[(f > 4500) & (f < 11000)].sum(0) / tot
def rms_db(y): return 10 * np.log10(np.mean(y ** 2) + 1e-12)
# kho âm /s/: (bản raw, s_start, s_end) đã đo bằng tỉ lệ năng lượng cao tần
BANK = {'bach': ('5.1_0', 0.80, 0.895), 'lan': ('1.2_0', 12.655, 12.765)}
HISS = {}
for spk, (n, a, b) in BANK.items():
    x, _ = sf.read(f'{O}/raw/{n}.wav', dtype='float32'); s = x[int(a * SR):int(b * SR)].copy()
    v = x[int((a - 0.16) * SR):int((a - 0.04) * SR)]                       # nguyên âm 'u' ngay trước s
    f = int(0.008 * SR); g = int(0.035 * SR); s[:f] *= np.linspace(0, 1, f); s[-g:] *= np.linspace(1, 0, g) ** 1.5
    HISS[spk] = (s, rms_db(x[int(a * SR):int(b * SR)]) - rms_db(v))
    print(spk, 'âm s', round(len(s) / SR, 3), 's, thấp hơn nguyên âm', round(HISS[spk][1], 1), 'dB')
LINES = {l['e']: l for l in json.load(open(f'{TK}/lines.json'))}
LOG = {}
for e in ['1.1', '1.2', '1.3', '4.6', '5.1', '5.3']:
    spk = 'lan' if LINES[e]['spk'] == 'Lan' else 'bach'; hiss, rel = HISS[spk]
    for k in range(3):
        x, _ = sf.read(f'{TK}/{e}_{k}.wav', dtype='float32'); W = json.load(open(f'{TK}/{e}_{k}.words.json'))
        db, hf = frames(x); ins = []
        for i, w in enumerate(W):
            if norm(w['w']) not in ('food', 'foods', 'phút', 'phut'): continue
            nx = W[i + 1]['s'] if i + 1 < len(W) else len(x) / SR
            k0 = int((w['s'] + 0.05) / H); k1 = int(min(len(db) - 1, min(w['e'] + 0.25, nx + 0.04) / H))
            pk = k0 + int(np.argmax(db[k0:max(k0 + 1, int((w['e'] - 0.02) / H))])); ve = pk
            while ve < k1 and db[ve] > db[pk] - 28: ve += 1                    # hết nguyên âm 'u' (bắt đầu đóng 't')
            if ve >= k1:                                                      # đọc liền chữ sau: điểm đóng 't' = đáy năng lượng giữa 2 chữ
                ve = pk + 4 + int(np.argmin(db[pk + 4:k1])) if k1 > pk + 5 else pk
            lim = min(ve + 30, int((nx - 0.02) / H))
            fric = int(((hf[ve:lim] > 0.45) & (db[ve:lim] > db[pk] - 45)).sum()) * H if lim > ve else 0
            if fric >= 0.05: ins.append(dict(at=round(ve * H, 3), skipped='đã có âm s', fric=fric)); continue
            ip = min(ve * H + 0.035, nx - 0.01)                                                # giữ 35 ms đóng 't' rồi mới bật s
            nxt = W[i + 1]['s'] if i + 1 < len(W) else len(x) / SR
            gain = 10 ** ((rms_db(x[int((ve * H - 0.12) * SR):int((ve * H - 0.02) * SR)]) + rel - rms_db(hiss[int(0.01*SR):-int(0.035*SR)])) / 20)
            ins.append(dict(at=round(ip, 3), word=w['w'], next=W[i + 1]['w'] if i + 1 < len(W) else '', gap_after=round(nxt - ip, 3), gain=round(float(gain), 3)))
        y = x.copy(); shift = []
        for c in sorted([c for c in ins if 'skipped' not in c], key=lambda c: -c['at']):   # từ cuối lên để chỉ số không lệch
            a = int(c['at'] * SR); h = hiss * c['gain']
            if c['gap_after'] > len(h) / SR + 0.12:                           # sau đó là chỗ nghỉ (dấu câu): đặt vào khoảng lặng
                y[a:a + len(h)] += h; c['mode'] = 'chồng vào khoảng nghỉ'
            else:                                                             # đọc liền chữ sau: chèn, đẩy phần sau lùi lại
                y = np.concatenate([y[:a], h, y[a:]]); shift.append((c['at'], len(h) / SR)); c['mode'] = 'chèn'
        W2 = []
        for w in W:
            d = sum(L for t, L in shift if w['s'] >= t)
            w2 = dict(w=w['w'], s=round(w['s'] + d, 3), e=round(w['e'] + d, 3))
            if norm(w['w']) in ('food', 'foods', 'phút', 'phut'): w2['w'] = 'Foods' + ('.' if w['w'].endswith('.') else ''); w2['e'] = round(w2['e'] + 0.09, 3)
            W2.append(w2)
        sf.write(f'{O}/{e}_{k}.wav', y, SR); json.dump(W2, open(f'{O}/{e}_{k}.words.json', 'w'), ensure_ascii=False)
        LOG[f'{e}_{k}'] = ins; print(e, k, ins, flush=True)
json.dump(LOG, open(f'{O}/foods_fix2.json', 'w'), ensure_ascii=False, indent=1)
