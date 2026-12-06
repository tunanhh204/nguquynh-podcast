"""Căn giọng v12 – ƯU TIÊN MƯỢT: mỗi vế câu (giữa 2 dấu câu) là MỘT dải liền, một tốc độ duy nhất, không chèn ngắt giữa vế;
chỉ ngắt hơi ở dấu phẩy/chấm (độ dài tự nhiên). Khẩu hình bám ở đầu mỗi vế + tốc độ vế chọn theo độ dài môi.
(v11 cắt cụm 2–4 chữ, chèn 140 khoảng ngắt 0,03–0,35 s giữa câu -> nghe khựng.)
Gốc: Căn giọng v11 – TỐC ĐỘ NÓI ĐỀU + khớp khẩu hình, đặt thẳng trên timeline final_demo (30 fps, 301,467 s).
Vì sao: v7 co giãn từng cụm 0,85–1,32 lần để đuổi môi -> có chỗ chậm 32 %, nhanh chậm thất thường, nghe không tự nhiên.
v11:
  * Mỗi câu một nhịp chung (âm tiết/giây) trong [T_LO, T_HI] cho TOÀN TẬP (mọi câu nói với nhịp gần như nhau).
  * Trong câu, từng cụm 2–4 chữ chỉ được lệch tối đa ±IN_DEV (8 %) so với r_câu, 2 cụm liền nhau chênh <= DR (4 %) -> tốc độ đổi rất từ từ, không nghe giật nhịp; khi giọng đi trước môi thì ngắt hơi ngắn (<= 0,35 s) đúng chỗ người nói trong hình ngừng.
  * Mốc khẩu hình = chữ của bản thoại gốc mà hình được dựng theo (src_words, qua timeline_v7 và các chỉnh sửa của final_demo,
    gồm cả đoạn tăng tốc 1,1x). Mỗi vế bắt đầu đúng lúc môi bắt đầu; phần thời gian thừa/thiếu dồn vào khoảng nghỉ giữa các vế
    (trong giới hạn tự nhiên), không kéo giãn chữ.
  * Chọn bản đọc (3 bản/câu) có tổng lệch môi + độ lệch tốc độ nhỏ nhất.
  * Hook (đầu video, 10–24 s) = mục 2.3 căn theo hình hook.
Đầu ra: work/lipsync/v11/aligned_{bach,lan}.wav (timeline final) + PROJECT/voice_align_v13.json
"""
import json, os, re, sys, difflib, unicodedata, subprocess, numpy as np
sys.path.insert(0, '/home/user/nguquynh_tap1/OUTPUT/PROJECT'); from lipsync_lib import v7_to_final, SR, load, save
ROOT = '/home/user/nguquynh_tap1'; OUTD = f'{ROOT}/OUTPUT'; TK = f'{ROOT}/work/clone_takes'; TK7 = f'{ROOT}/work/clone_takes_v7'
OUT = f'{ROOT}/work/lipsync/v13'; os.makedirs(f'{OUT}/blocks', exist_ok=True)
TL = json.load(open(f'{OUTD}/PROJECT/timeline_v7.json')); LINES = json.load(open(f'{TK}/lines.json'))
TEXT = {L['e']: L['text'] for L in LINES}; SPK = {L['e']: ('lan' if L['spk'] == 'Lan' else 'bach') for L in LINES}
T_LO, T_HI = float(os.environ.get('T_LO', 4.85)), float(os.environ.get('T_HI', 5.25))   # nhịp chung cả tập (âm tiết/giây)
T_FIT = float(os.environ.get('T_FIT', 5.40))                                                                                # nhanh nhất cho phép khi câu phải gọn trong cảnh
IN_DEV, DR = float(os.environ.get('IN_DEV', 0.12)), float(os.environ.get('DR', 0.10))
MICRO = float(os.environ.get('MICRO', 0.35))                                                  # ngắt hơi rất ngắn được phép giữa 2 cụm trong cùng vế (chỉ khi giọng đang đi trước môi)
GAP = {'b': (0.10, 0.40), ',': (float(os.environ.get('GC', 0.10)), 0.45), '.': (float(os.environ.get('GD', 0.18)), 0.70)}
NF = 9044; TOTAL = NF / 30; N = int(round(TOTAL * SR)); OUTRO_AT = 289.466
def norm(w): return re.sub(r'[^\w]', '', unicodedata.normalize('NFC', w.lower()))
def docx_tokens(s):
    out = []
    for raw in s.replace('.000', '000').split():
        if raw in ('–', '-', '—'):
            if out: out[-1] = (out[-1][0], out[-1][1] or ','); continue
        t = norm(raw)
        if not t: continue
        p = '.' if re.search(r'[.!?…]["”»)]*$', raw) else (',' if re.search(r'[,;:]["”»)]*$', raw) else '')
        out.append((t, p))
    return out
def env(x): return 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, 'same')[::480]) + 1e-9)
def tkdir(e): return TK7 if any(os.path.exists(f'{TK7}/{e}_{k}.words.json') for k in range(3)) else TK

def target_words(seglist, hook=False):
    out = []
    for S in seglist:
        W = json.load(open(f'{ROOT}/work/src_words/{S["c"]}.json'))['words']; t = S['tl_in']
        for p0, p1 in S['pieces']:
            for w in W:
                if p0 - 0.05 <= w['s'] < p1 - 0.05 and norm(w['w']):
                    s = t + max(0, w['s'] - p0); e = t + min(p1, w['e']) - p0
                    out.append(dict(w=norm(w['w']), s=v7_to_final(s, hook), e=v7_to_final(e, hook)))
            t += p1 - p0
    return out

def clauses(e, k):
    x = load(f'{tkdir(e)}/{e}_{k}.wav'); en = env(x); sp = np.where(en > -40)[0]
    W = [dict(w=norm(w['w']), s=w['s'], e=w['e']) for w in json.load(open(f'{tkdir(e)}/{e}_{k}.words.json')) if norm(w['w'])]
    D = docx_tokens(TEXT[e])
    sm = difflib.SequenceMatcher(None, [d[0] for d in D], [w['w'] for w in W], autojunk=False); acc = sm.ratio()
    d2w = {b.a + i: b.b + i for b in sm.get_matching_blocks() for i in range(b.size)}
    on, off = sp[0] / 100, (sp[-1] + 1) / 100
    cuts = []
    for di, (t, p) in enumerate(D[:-1]):
        if not p or di not in d2w: continue
        j = d2w[di]
        if j + 1 >= len(W): continue
        a, b = W[j]['e'] - 0.06, W[j + 1]['s'] + 0.06
        lo, hi = int(max(on, a) * 100), int(min(off, b) * 100)
        if hi - lo < 3: continue
        seg = en[lo:hi]; quiet = seg < -38
        if quiet.sum() < 6: continue        # v12: giọng đọc liền ở dấu câu -> KHÔNG cắt/chèn ngắt (cắt ngang tiếng nghe như bị chặt)
        q = np.where(quiet)[0]; cuts.append(((lo + q[0]) / 100, (lo + q[-1] + 1) / 100, p, 0.035))
    # v12: thêm điểm căn tại những hơi nghỉ SẴN CÓ trong bản đọc (>= 0,12 s lặng giữa 2 chữ), không cần dấu câu
    if os.environ.get('BREATH', '1') == '1':
        done = [(c0, c1) for c0, c1, _, _ in cuts]
        for j in range(len(W) - 1):
            a, b = W[j]['e'] - 0.03, W[j + 1]['s'] + 0.03
            lo, hi = int(max(on, a) * 100), int(min(off, b) * 100)
            if hi - lo < 12: continue
            q = np.where(en[lo:hi] < -38)[0]
            if len(q) < 12: continue
            c0, c1 = (lo + q[0]) / 100, (lo + q[-1] + 1) / 100
            if any(not (c1 < d0 - 0.05 or c0 > d1 + 0.05) for d0, d1 in done): continue
            cuts.append((c0, c1, 'b', 0.035)); done.append((c0, c1))
        cuts.sort()
    C = []; start = on; prev_p = None; pa = 0.035
    for c0, c1, p, pd in cuts + [(off, off, None, 0.035)]:
        C.append(dict(a=start, b=c0, gap_before=prev_p, pa=pa, pb=pd)); start, prev_p, pa = c1, p, pd
    for c in C: c['wi'] = [i for i, w in enumerate(W) if c['a'] - 0.05 <= w['s'] < c['b']]
    return x, W, C, acc, en

def chunks(c, W, en, match):
    wi = c['wi']
    if not wi: return [dict(a=c['a'], b=c['b'], ts=None, te=None, wi=[])]
    bnds = [c['a']]; last = c['a']; nw = 0
    for n, i in enumerate(wi[:-1]):
        nw += 1; j = wi[n + 1]
        if False and nw >= 2 and W[i]['e'] - last >= 0.35 and j in match and c['b'] - W[j]['s'] >= 0.30:
            lo, hi = int((W[i]['e'] - 0.03) * 100), int((W[j]['s'] + 0.03) * 100)
            t = (lo + int(np.argmin(en[lo:max(hi, lo + 1)]))) / 100 if hi > lo else (W[i]['e'] + W[j]['s']) / 2
            t = min(max(t, W[i]['e'] - 0.02), W[j]['s'] + 0.02); bnds.append(t); last = t; nw = 0
    bnds.append(c['b']); K = []
    for a, b in zip(bnds[:-1], bnds[1:]):
        ii = [i for i in wi if a - 0.05 <= W[i]['s'] < b]; mi = [i for i in ii if i in match]
        K.append(dict(a=a, b=b, wi=ii, ts=(match[mi[0]]['s'] - (W[mi[0]]['s'] - a)) if mi else None,
                      te=(match[mi[-1]]['e'] + (b - W[mi[-1]]['e'])) if mi else None))
    return K

def plan(e, k, tw, start_min, end_max):
    x, W, C, acc, en = clauses(e, k)
    sm = difflib.SequenceMatcher(None, [w['w'] for w in W], [w['w'] for w in tw], autojunk=False)
    match = {b.a + i: tw[b.b + i] for b in sm.get_matching_blocks() for i in range(b.size)}
    KC = [chunks(c, W, en, match) for c in C]
    # tốc độ câu: tỉ lệ thời lượng môi / thời lượng đọc tự nhiên của các vế có mốc đủ 2 đầu
    num = sum(K[-1]['te'] - K[0]['ts'] for K in KC if K[0]['ts'] is not None and K[-1]['te'] is not None)
    den = sum(K[-1]['b'] - K[0]['a'] for K in KC if K[0]['ts'] is not None and K[-1]['te'] is not None)
    r_want = num / den if den > 0 else 1.0
    nat = len(W) / sum(c['b'] - c['a'] for c in C)                # âm tiết/giây khi đọc tự nhiên
    tgt = min(T_HI, max(T_LO, nat / r_want))
    def place(r_line):
        PP, t, rp = [], None, None
        lo_r, hi_r = r_line * (1 - IN_DEV), r_line * (1 + IN_DEV)
        for j, K in enumerate(KC):
            ts = K[0]['ts']
            if j == 0: s = max(start_min, ts if ts is not None else start_min)
            else:
                glo, ghi = GAP[C[j]['gap_before']]
                want = (ts - t) if ts is not None else (C[j]['a'] - C[j - 1]['b'])
                s = t + min(ghi, max(glo, want))
            P = []; tt = s
            for n, q in enumerate(K):
                d = q['b'] - q['a']
                if n + 1 < len(K) and K[n + 1]['ts'] is not None: w = (K[n + 1]['ts'] - tt) / d
                elif n + 1 == len(K) and q['te'] is not None: w = (q['te'] - tt) / d
                else: w = r_line
                r = min(hi_r, max(lo_r, w))
                if rp is not None: r = min(rp + DR, max(rp - DR, r))
                P.append(dict(a=q['a'], b=q['b'], s=tt, r=r, dur=d)); tt += d * r; rp = r
                if n + 1 < len(K) and K[n + 1]['ts'] is not None and K[n + 1]['ts'] > tt:
                    tt += min(MICRO, K[n + 1]['ts'] - tt)                # giọng đi trước môi -> chờ một nhịp ngắn
            PP.append(P); t = tt
        return PP, t
    r_line = nat / tgt; PP, end = place(r_line); mode = 'lip'
    # nhanh hơn theo yêu cầu, nhưng không để giọng chạy trước môi quá 0,2 s (trung vị): hạ dần nhịp tới mức sàn T_SAFE
    def lagmed(PP):
        lg = [abs((p['s'] + (W[i]['s'] - p['a']) * p['r']) - match[i]['s']) for P, K in zip(PP, KC) for p, q in zip(P, K) for i in q['wi'] if i in match]
        return float(np.median(lg)) if lg else 0.0
    T_SAFE = float(os.environ.get('T_SAFE', 4.40)); t2 = tgt
    while lagmed(PP) > 0.20 and t2 > T_SAFE:
        t2 = max(T_SAFE, t2 - 0.05); r_line = nat / t2; PP, end = place(r_line); mode = 'lip-slow'
    while end > end_max and nat / r_line < T_FIT:                 # quá cảnh -> nói nhanh hơn chút (đều cả câu)
        r_line -= 0.005; PP, end = place(r_line); mode = 'fit'
    lags = []
    for P, K in zip(PP, KC):
        for p, q in zip(P, K):
            for i in q['wi']:
                if i in match: lags.append((p['s'] + (W[i]['s'] - p['a']) * p['r']) - match[i]['s'])
    al = np.abs(lags) if lags else np.array([0.0])
    if os.environ.get('DEBUG') == e: print('  take', k, 'r_line', round(r_line, 3), 'lags', [round(v, 2) for v in lags])
    cost = float(np.mean(al)) + 3 * (1 - acc) + 1.0 * abs(np.log(r_line)) + 5 * max(0, end - end_max)
    return dict(syl=nat / r_line, k=k, acc=acc, cost=cost, PP=PP, C=C, x=x, end=end, mode=mode, r_line=r_line, r_want=r_want,
                lag_med=float(np.median(al)), lag_p90=float(np.percentile(al, 90)))

def stretch_ctx(x, a, b, r, ctx=0.10, spk='bach'):
    a0 = max(0, int((a - ctx) * SR)); b0 = min(len(x), int((b + ctx) * SR)); seg = x[a0:b0]
    if abs(r - 1) < 0.005: y = seg
    elif spk == 'lan':   # v13: PSOLA (Praat overlap-add) giữ độ trong của giọng nữ, không khàn như phase-vocoder
        import parselmouth
        y = parselmouth.praat.call(parselmouth.Sound(seg.astype(np.float64), SR), 'Lengthen (overlap-add)', 75, 600, r).values[0].astype(np.float32)
    else:
        p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af',
                            f'rubberband=tempo={1 / r:.5f}:pitchq=quality:formant=preserved:transients=smooth:detector=soft:window=standard',
                            '-f', 'f32le', '-'], input=seg.astype(np.float32).tobytes(), capture_output=True)
        y = np.frombuffer(p.stdout, np.float32)
    i0 = int(round((a * SR - a0) * r)); n = int(round((b - a) * SR * r))
    y = np.pad(y, (0, max(0, i0 + n - len(y)))); return y[i0:i0 + n].copy()

order = []
for S in TL['segments']:
    if order and order[-1][0] == S['e']: order[-1][1].append(S)
    else: order.append((S['e'], [S]))
F = lambda t: v7_to_final(t)
jobs = [('2.3', [s for s in TL['segments'] if s['e'] == '2.3'], True)] + [(e, sl, False) for e, sl in order]
OUTW = {'lan': np.zeros(N, np.float32), 'bach': np.zeros(N, np.float32)}
REPORT = []; last_end = 9.9996; XF = int(0.010 * SR)
for bi, (e, sl, hook) in enumerate(jobs):
    tw = target_words(sl, hook); spk = SPK[e]
    if hook:
        start_min, end_max = 10.0, 9.9996 + (110.0417 - 96.6667) + 0.10
    else:
        start_min = max(last_end + 0.06, F(sl[0]['tl_in']) - 0.10)
        end_max = (OUTRO_AT - 0.6) if bi == len(jobs) - 1 else F(sl[-1]['tl_out']) + 0.30
    takes = [plan(e, k, tw, start_min, end_max) for k in range(3) if os.path.exists(f'{tkdir(e)}/{e}_{k}.words.json')]
    ok = [t for t in takes if t['acc'] >= 0.9] or takes
    T = min(ok, key=lambda t: t['cost']); x = T['x']
    for P, cl in zip(T['PP'], T['C']):
        for n, p in enumerate(P):
            first, lastc = n == 0, n == len(P) - 1
            ea = cl['pa'] if first else XF / SR / 2; eb = cl['pb'] if lastc else XF / SR / 2
            y = stretch_ctx(x, p['a'] - ea, p['b'] + eb, p['r'], spk=spk)
            f = int(0.008 * SR) if first else XF; g = int(0.008 * SR) if lastc else XF
            y[:f] *= np.linspace(0, 1, f); y[-g:] *= np.linspace(1, 0, g)
            i = int(round((p['s'] - ea * p['r']) * SR)); jx = min(N, i + len(y)); OUTW[spk][max(0, i):jx] += y[max(0, -i):jx - i]
    if not hook: last_end = T['end']
    rr = [p['r'] for P in T['PP'] for p in P]
    ends = [P[-1]['s'] + P[-1]['dur'] * P[-1]['r'] for P in T['PP']]
    gaps = [round(T['PP'][j][0]['s'] - ends[j - 1], 3) for j in range(1, len(T['PP']))]
    R = dict(e=e + ('h' if hook else ''), spk=spk, take=T['k'], acc=round(T['acc'], 3), start=round(T['PP'][0][0]['s'], 3), end=round(T['end'], 3),
             end_max=round(end_max, 3), syl=round(T['syl'], 2), r_line=round(T['r_line'], 3), r_want=round(T['r_want'], 3), r_min=round(min(rr), 3), r_max=round(max(rr), 3),
             gaps=gaps, lag_med=round(T['lag_med'], 3), lag_p90=round(T['lag_p90'], 3), mode=T['mode'],
             chunks=[dict(a=round(p['a'], 3), b=round(p['b'], 3), s=round(p['s'], 3), r=round(p['r'], 4)) for P in T['PP'] for p in P])
    REPORT.append(R)
    print(f"{R['e']:5s} {spk:4s} bản {R['take']} {R['start']:7.2f}→{R['end']:7.2f} (≤{R['end_max']:7.2f}) nhịp {R['syl']:.2f} âm/s r_câu {R['r_line']:.3f} (muốn {R['r_want']:.3f}) "
          f"cụm {R['r_min']:.3f}–{R['r_max']:.3f} nghỉ {gaps} lệch TV {R['lag_med']} p90 {R['lag_p90']} {R['mode']}", flush=True)
for spk in OUTW: save(OUTW[spk], f'{OUT}/aligned_{spk}.wav')
json.dump(dict(total=TOTAL, T_LO=T_LO, T_HI=T_HI, blocks=REPORT), open(f'{OUTD}/PROJECT/voice_align_v13.json', 'w'), ensure_ascii=False, indent=1)
print('OK')
