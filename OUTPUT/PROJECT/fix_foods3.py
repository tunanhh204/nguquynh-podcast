"""'Foods' đọc trọn (v7c): lấy nguyên chữ 'Foods.' mà CHÍNH giọng Bách đã đọc chuẩn (bản 1.1_1, máy nghe xác nhận 'Foods')
ghép thay chữ 'Phút/Food' ở 1.3, 4.6, 5.1, 5.3. 1.1 & 1.2: dùng các bản máy nghe đã xác nhận 'Foods'.
Ranh giới: đầu chữ = đáy năng lượng dải thấp (hết 'nh' của Quỳnh, vào /f/); cuối = hết âm s (nguồn) / hết đóng 't' (đích)."""
import json, numpy as np, soundfile as sf, scipy.signal as ss, re, unicodedata, shutil, os
R = '/home/user/nguquynh_tap1/work'; TK = f'{R}/clone_takes'; O = f'{R}/clone_takes_v7'; SR = 48000; H = 0.005
def norm(w): return re.sub(r'[^\w]', '', unicodedata.normalize('NFC', w.lower()))
def bands(x):
    hop = int(H * SR); f, t, S = ss.stft(x, SR, nperseg=int(0.02 * SR), noverlap=int(0.02 * SR) - hop); P = np.abs(S) ** 2
    return 10 * np.log10(P[f > 80].sum(0) + 1e-12), 10 * np.log10(P[(f > 80) & (f < 600)].sum(0) + 1e-12), P[(f > 4500) & (f < 11000)].sum(0) / (P[f > 80].sum(0) + 1e-12)
def rms(y): return float(np.sqrt(np.mean(y ** 2) + 1e-12))
def word_span(x, W, i, src):
    tot, low, hf = bands(x); w = W[i]; mx = tot.max()
    a0, a1 = int((w['s'] - 0.05) / H), int((w['s'] + 0.16) / H)
    mn = low[a0:a1].min(); st = a0 + int(np.argmax(low[a0:a1] < mn + 8))     # đầu /f/: lần đầu dải thấp chạm đáy (giờ ASR lệch sớm ~0,1 s)
    v0 = st + int(np.argmax(tot[st:st + 40] > mx - 15))                       # nguyên âm 'u'
    pk = v0 + int(np.argmax(tot[v0:v0 + 25])); ve = pk
    lim = pk + int(0.22 / H)
    while ve < lim and tot[ve] > tot[pk] - 25: ve += 1                        # hết nguyên âm -> đóng 'd/t'
    if ve >= lim: ve = pk + 8 + int(np.argmin(tot[pk + 8:lim]))               # đọc liền chữ sau: đáy năng lượng = điểm đóng
    if src:                                                                 # nguồn: đi tiếp qua âm s đến khi hết xát
        e = ve; seen = False
        while e < ve + 40:
            isS = hf[e] > 0.4 and tot[e] > mx - 45
            if isS: seen = True
            elif seen: break
            e += 1
        en = e * H + 0.01
    else:
        en = ve * H + 0.03
        nx = W[i + 1]['s'] if i + 1 < len(W) else len(x) / SR
        k = int(en / H)
        while k < int(en / H) + 20 and hf[k] > 0.4 and tot[k] > mx - 45: k += 1   # bỏ luôn tiếng xát yếu còn sót (nếu có)
        en = k * H
    return st * H, en, pk
def s_ms(x, W, i):
    """Âm s phải BÁM ngay sau nguyên âm của chữ (bắt đầu trong 0,12 s sau điểm đóng) – không tính s của chữ sau."""
    tot, low, hf = bands(x); mx = tot.max()
    st, en, pk = word_span(x, W, i, False)
    ve = pk; lim = pk + int(0.22 / H)
    while ve < lim and tot[ve] > tot[pk] - 25: ve += 1
    if ve >= lim: ve = pk + 8 + int(np.argmin(tot[pk + 8:lim]))
    isS = lambda k: hf[k] > 0.4 and tot[k] > mx - 45
    k = ve
    while k < min(len(tot), ve + int(0.12 / H)) and not isS(k): k += 1
    if k >= ve + int(0.12 / H): return 0.0
    n = 0
    while k + n < len(tot) and isS(k + n): n += 1
    return n * H * 1000
LINES_N = {l['e']: l['text'].count('Foods') for l in json.load(open(f'{TK}/lines.json'))}
LOG = {}
# nguồn
xs, _ = sf.read(f'{TK}/1.1_1.wav', dtype='float32'); Ws = json.load(open(f'{TK}/1.1_1.words.json'))
iS = next(i for i, w in enumerate(Ws) if norm(w['w']) == 'foods')
s0, s1, _ = word_span(xs, Ws, iS, True); SRCW = xs[int(s0 * SR):int(s1 * SR)].copy()
g = int(0.025 * SR); SRCW[-g:] *= np.linspace(1, 0, g) ** 1.5
print('nguồn Foods', round(s0, 3), round(s1, 3), round(s1 - s0, 3), 's'); sf.write(f'{O}/_foods_src.wav', SRCW, SR)
LOG['source'] = dict(take='1.1_1', start=s0, end=s1)
import glob
os.makedirs(f'{O}/rejected', exist_ok=True)
for f_ in glob.glob(f'{O}/*_?.wav') + glob.glob(f'{O}/*_?.words.json') + glob.glob(f'{O}/rejected/*'): os.remove(f_)
for e in ['1.1', '1.2', '1.3', '4.6', '5.1', '5.3']:
    for k in range(3):
        x, _ = sf.read(f'{TK}/{e}_{k}.wav', dtype='float32'); W = json.load(open(f'{TK}/{e}_{k}.words.json'))
        occ = [i for i, w in enumerate(W) if norm(w['w']) in ('food', 'foods', 'phút', 'phut')]
        info = []
        for i in reversed(occ):                                               # từ cuối lên: chỉ số phía trước không đổi
            if e == '1.1' and k == 1 and i == iS: info.append(dict(i=i, kept='bản nguồn')); continue
            if e == '1.2' and s_ms(x, W, i) >= 100: info.append(dict(i=i, kept='giọng Lan đã có âm s', s_ms=s_ms(x, W, i))); continue
            a, b, pk = word_span(x, W, i, False)
            vseg = x[int((pk * H - 0.05) * SR):int((pk * H + 0.05) * SR)]
            ref = xs[int((s0 + 0.08) * SR):int((s0 + 0.18) * SR)]
            y = SRCW * (rms(vseg) / rms(ref)); f = int(0.006 * SR)
            A = x[:int(a * SR)].copy(); B = x[int(b * SR):].copy()
            A[-f:] *= np.linspace(1, 0, f); y = y.copy(); y[:f] *= np.linspace(0, 1, f)
            x = np.concatenate([A[:-f], A[-f:] + y[:f], y[f:], B])
            d = (len(y) - f - (int(b * SR) - int(a * SR))) / SR
            W = W[:i] + [dict(w='Foods' + ('.' if W[i]['w'].endswith('.') else ''), s=round(a, 3), e=round(a + len(y) / SR, 3))] + \
                [dict(w=w['w'], s=round(w['s'] + d, 3), e=round(w['e'] + d, 3)) for w in W[i + 1:]]
            info.append(dict(i=i, replaced=(round(a, 3), round(b, 3)), shift=round(d, 3)))
        chk = [round(s_ms(x, W, i)) for i, w in enumerate(W) if norm(w['w']) in ('food', 'foods', 'phút', 'phut')]
        ok = len(chk) == LINES_N[e] and all(c >= 80 for c in chk)
        dst = O if ok else f'{O}/rejected'
        sf.write(f'{dst}/{e}_{k}.wav', x, SR); json.dump(W, open(f'{dst}/{e}_{k}.words.json', 'w'), ensure_ascii=False)
        LOG[f'{e}_{k}'] = dict(ops=info, s_ms_after=chk, ok=ok); print(e, k, 'âm s (ms):', chk, 'ĐẠT' if ok else 'LOẠI', info, flush=True)
json.dump(LOG, open(f'{O}/foods_fix3.json', 'w'), ensure_ascii=False, indent=1)
