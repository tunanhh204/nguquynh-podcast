"""Căn giọng nhân bản (VieNeu, 3 bản/mục) vào hình bản VOICE_REVISED – ưu tiên MƯỢT, rồi mới đến khớp khẩu hình.
Khác bản Vbee (cắt nhiều cụm nhỏ giữa các chữ -> khựng):
  * Chỉ tách câu thoại ở CHỖ NGHỈ TỰ NHIÊN trong giọng mới (khoảng lặng >= 0,12 s, thường là dấu phẩy/chấm).
  * Mỗi cụm giữ nguyên một khối liền, co/giãn ĐỀU cả cụm trong giới hạn nhẹ 0,90–1,12 (giữ cao độ, formant).
  * Đầu mỗi cụm đặt đúng lúc nhân vật bắt đầu nói chữ đó trên hình; chênh lệch còn lại nằm trong khoảng nghỉ.
  * Chọn bản đọc tốt nhất trong 3 bản: đúng chữ theo DOCX, ít phải co giãn nhất, không có khoảng lặng bất thường.
Đầu ra: work/clone_v4/aligned_{lan,bach}.wav (48 kHz, dài bằng timeline_v4), PROJECT/voice_align_v4.json
"""
import json, subprocess, re, unicodedata, difflib, os, numpy as np
ROOT = '/home/user/nguquynh_tap1'; OUTD = f'{ROOT}/OUTPUT'; TK = f'{ROOT}/work/clone_takes'; OUT = f'{ROOT}/work/clone_v4'
os.makedirs(OUT, exist_ok=True); SR = 48000
TL = json.load(open(f'{OUTD}/PROJECT/timeline_v4.json')); LINES = json.load(open(f'{TK}/lines.json'))
TEXT = {L['e']: L['text'] for L in LINES}; SPK = {L['e']: ('lan' if L['spk'] == 'Lan' else 'bach') for L in LINES}
RMIN, RMAX = 0.90, 1.18
def norm(w): return re.sub(r'[^\w]', '', unicodedata.normalize('NFC', w.lower()))
def toks(s): return [t for t in (norm(x) for x in s.replace('.000', '000').split()) if t]
def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True).stdout, np.float32).copy()
def env(x): return 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, 'same')[::480]) + 1e-9)

def target_words(seglist):
    out = []
    for S in seglist:
        W = json.load(open(f'{ROOT}/work/src_words/{S["c"]}.json'))['words']; t = S['tl_in']
        for p0, p1 in S['pieces']:
            for w in W:
                if p0 - 0.05 <= w['s'] < p1 - 0.05 and norm(w['w']):
                    out.append(dict(w=norm(w['w']), s=t + max(0, w['s'] - p0), e=t + min(p1, w['e']) - p0))
            t += p1 - p0
    return out
order = []
for S in TL['segments']:
    if order and order[-1][0] == S['e']: order[-1][1].append(S)
    else: order.append((S['e'], [S]))

def phrases(x, e):
    """Cụm = tiếng liền giữa các chỗ ngắt: khoảng lặng >= 0,12 s (ngắt câu/phẩy) hoặc chỗ ngắt ngắn >= 0,05 s
    giữa hai chữ (chỉ dùng để chia cụm dài, gộp lại nếu cụm con < 0,8 s). Mỗi cụm có cờ 'micro' nếu ranh giới trước nó là ngắt ngắn."""
    sp = e > -40; idx = np.where(sp)[0]
    if not len(idx): return []
    raw = []; s0 = idx[0]; prev = idx[0]
    for i in idx[1:]:
        if i - prev > 5: raw.append([s0, prev + 1, (i - prev) <= 12]); s0 = i
        prev = i
    raw.append([s0, prev + 1, False])
    # raw[k][2] = ranh giới SAU cụm k là ngắt ngắn
    out = [[raw[0][0], raw[0][1], False]]
    for k in range(1, len(raw)):
        micro = raw[k - 1][2]
        if micro and (raw[k][1] - raw[k][0] < 80 or out[-1][1] - out[-1][0] < 80): out[-1][1] = raw[k][1]   # gộp cụm con ngắn
        else: out.append([raw[k][0], raw[k][1], micro])
    return [(a / 100, b / 100, m) for a, b, m in out if b - a >= 8]

def plan_take(e, k, tw):
    x = load(f'{TK}/{e}_{k}.wav'); en = env(x)
    W = [dict(w=norm(w['w']), s=w['s'], e=w['e']) for w in json.load(open(f'{TK}/{e}_{k}.words.json')) if norm(w['w'])]
    acc = difflib.SequenceMatcher(None, toks(TEXT[e]), [w['w'] for w in W], autojunk=False).ratio()
    sm = difflib.SequenceMatcher(None, [w['w'] for w in W], [w['w'] for w in tw], autojunk=False)
    match = {b.a + i: tw[b.b + i] for b in sm.get_matching_blocks() for i in range(b.size)}
    P = []
    for a, b, micro in phrases(x, en):
        wi = [i for i, w in enumerate(W) if a - 0.08 <= w['s'] < b]
        mi = [i for i in wi if i in match]
        if mi:
            f, l = mi[0], mi[-1]
            ts = match[f]['s'] - (W[f]['s'] - a)                 # lúc cụm phải bắt đầu để chữ khớp khẩu hình
            te = match[l]['e'] + (b - W[l]['e'])
        else: ts = te = None
        P.append(dict(a=a, b=b, ts=ts, te=te, nw=len(wi), nm=len(mi), micro=micro))
    # chi phí: co giãn cần thiết (theo thời lượng), khoảng lặng dài bất thường, sai chữ
    cost = 0.0; L = 0.0
    for p in P:
        if p['ts'] is not None and p['te'] - p['ts'] > 0.1:
            r = (p['te'] - p['ts']) / (p['b'] - p['a']); cost += abs(np.log(r)) * (p['b'] - p['a']); L += p['b'] - p['a']
    gaps = [P[i + 1]['a'] - P[i]['b'] for i in range(len(P) - 1)]
    longgap = sum(max(0, g - 0.6) for g in gaps)
    return dict(e=e, k=k, acc=round(acc, 3), cost=round(cost / max(L, 0.1) + 3 * (1 - acc) + longgap, 4), phrases=P, x=x)

def stretch(x, r):
    if abs(r - 1) < 0.005: return x
    p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af',
                        f'rubberband=tempo={1 / r:.5f}:pitchq=quality:formant=preserved:transients=smooth:detector=soft',
                        '-f', 'f32le', '-'], input=x.astype(np.float32).tobytes(), capture_output=True)
    y = np.frombuffer(p.stdout, np.float32); n = int(round(len(x) * r)); return np.pad(y, (0, max(0, n - len(y))))[:n]

TOTAL = TL['total']; N = int(round(TOTAL * SR)); OUTW = {'lan': np.zeros(N, np.float32), 'bach': np.zeros(N, np.float32)}
REPORT = []; last_end = 0.0; PAD = 0.03
for bi, (e, sl) in enumerate(order):
    tw = target_words(sl); spk = SPK[e]
    takes = [plan_take(e, k, tw) for k in range(3) if os.path.exists(f'{TK}/{e}_{k}.words.json')]
    ok = [t for t in takes if t['acc'] >= 0.9] or takes
    T = min(ok, key=lambda t: t['cost']); x = T['x']
    seg_end = sl[-1]['tl_out']; nxt = order[bi + 1][1][0] if bi + 1 < len(order) else None
    ov = 0.25 if bi and SPK[order[bi - 1][0]] != spk else -0.08             # khác người: cho gối nhẹ 0,25 s; cùng người: cách ≥ 0,08 s
    placed = []; prev_end = max(last_end - ov, sl[0]['tl_in'] - 0.15)
    for j, p in enumerate(T['phrases']):
        dur = p['b'] - p['a']
        if p['ts'] is None:                                          # cụm không có chữ khớp: giữ khoảng nghỉ tự nhiên
            start = prev_end + (p['a'] - T['phrases'][j - 1]['b'] if j else 0.0); r = 1.0
        else:
            start = max(p['ts'], prev_end + (0.06 if j and not p['micro'] else 0.0))
            if j and p['micro']: start = min(start, prev_end + (p['a'] - T['phrases'][j - 1]['b']) + 0.15)   # trong câu: không chèn nghỉ > 0,15 s
            r = min(RMAX, max(RMIN, (p['te'] - start) / dur))
        a0 = max(0, int((p['a'] - PAD) * SR)); a1 = min(len(x), int((p['b'] + PAD) * SR))
        y = stretch(x[a0:a1], r).copy(); f = int(0.006 * SR); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f)
        i = int(round((start - PAD * r) * SR)); jx = min(N, i + len(y)); OUTW[spk][max(0, i):jx] += y[max(0, -i):jx - i]
        prev_end = start + dur * r
        placed.append(dict(start=round(start, 3), end=round(prev_end, 3), r=round(r, 3), lag=round(start - p['ts'], 3) if p['ts'] is not None else None,
                           over=round(prev_end - p['te'], 3) if p['te'] is not None else None))
    last_end = prev_end
    REPORT.append(dict(e=e, spk=spk, take=T['k'], acc=T['acc'], cost=T['cost'], n_phr=len(placed), start=placed[0]['start'], end=round(prev_end, 3),
                       seg_end=round(seg_end, 3), next_start=round(nxt['tl_in'], 3) if nxt else None,
                       r_min=min(q['r'] for q in placed), r_max=max(q['r'] for q in placed),
                       lag_max=max([q['lag'] for q in placed if q['lag'] is not None] or [0]),
                       takes=[(t['k'], t['acc'], t['cost']) for t in takes], phrases=placed))
for spk in OUTW:
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_f32le',
                    f'{OUT}/aligned_{spk}.wav'], input=OUTW[spk].tobytes())
json.dump(dict(total=TOTAL, blocks=REPORT), open(f'{OUTD}/PROJECT/voice_align_v4.json', 'w'), ensure_ascii=False, indent=1)
for R in REPORT:
    print(f"{R['e']:5s} {R['spk']:4s} bản {R['take']} đúng {R['acc']:.3f}  {R['n_phr']:2d} cụm  r {R['r_min']:.2f}–{R['r_max']:.2f}  "
          f"trễ max {R['lag_max']:.2f}  {R['start']:7.2f}→{R['end']:7.2f} (hết cảnh {R['seg_end']:7.2f})")
