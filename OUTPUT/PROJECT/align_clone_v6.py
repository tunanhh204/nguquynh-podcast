"""Căn giọng nhân bản v5 – ƯU TIÊN MƯỢT TUYỆT ĐỐI, khẩu hình thứ hai.
Sửa gốc rễ các lỗi bản v4 (khựng "xoay… quanh", Lan khựng 2:45, outro ngắt quãng):
  * v4 tách cụm ở MỌI khoảng lặng ngắn (kể cả giữa 2 chữ cùng một vế) rồi neo từng cụm vào khẩu hình -> chèn khoảng lặng giữa câu.
  * v5 chỉ tách ở DẤU CÂU THẬT trong DOCX (, . ! ? : – ;) và chỉ khi giọng mới có ngắt hơi ở đó. Trong một vế: một khối liền,
    co giãn đều, KHÔNG BAO GIỜ chèn thêm lặng.
  * Khoảng nghỉ giữa các vế bị kẹp trong giới hạn tự nhiên: dấu phẩy 0,10–0,38 s, hết câu 0,22–0,60 s.
  * Mỗi mục thoại phải kết thúc trong cảnh của nó (cho phép lấn tối đa 0,30 s sang cảnh sau); mục cuối kết thúc trước hết
    video >= 0,6 s. Quá giới hạn -> rút khoảng nghỉ về mức tối thiểu rồi tăng tốc đều (tối thiểu r = 0,90).
  * Không chồng giọng: mục sau bắt đầu sau mục trước >= 0,06 s.
  * Ghi riêng từng mục ra file (để hook chỉ lấy đúng mục 2.3, không dính câu sau).
Đầu ra: work/clone_v6/aligned_{lan,bach}.wav, work/clone_v5/blocks/<mục>.wav + PROJECT/voice_align_v6.json
"""
import json, subprocess, re, unicodedata, difflib, os, sys, numpy as np
ROOT = '/home/user/nguquynh_tap1'; OUTD = f'{ROOT}/OUTPUT'; TK = f'{ROOT}/work/clone_takes'; OUT = f'{ROOT}/work/clone_v6'
TLF = sys.argv[1] if len(sys.argv) > 1 else f'{OUTD}/PROJECT/timeline_v6.json'
os.makedirs(f'{OUT}/blocks', exist_ok=True); SR = 48000
TL = json.load(open(TLF)); LINES = json.load(open(f'{TK}/lines.json'))
TEXT = {L['e']: L['text'] for L in LINES}; SPK = {L['e']: ('lan' if L['spk'] == 'Lan' else 'bach') for L in LINES}
RMIN, RMAX = 0.90, 1.20
GAP = {',': (0.10, 0.38), '.': (0.22, 0.60)}                     # giới hạn khoảng nghỉ giữa vế
def norm(w): return re.sub(r'[^\w]', '', unicodedata.normalize('NFC', w.lower()))
def docx_tokens(s):
    """[(token_chuẩn, dấu_sau)] ; dấu_sau: ',' (phẩy/hai chấm/gạch/chấm phẩy), '.' (chấm/!/?), '' """
    out = []
    for raw in s.replace('.000', '000').split():
        if raw in ('–', '-', '—'):
            if out: out[-1] = (out[-1][0], out[-1][1] or ','); continue
        t = norm(raw)
        if not t: continue
        p = '.' if re.search(r'[.!?…]["”»)]*$', raw) else (',' if re.search(r'[,;:]["”»)]*$', raw) else '')
        out.append((t, p))
    return out
def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True).stdout, np.float32).copy()
def env(x): return 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, 'same')[::480]) + 1e-9)   # 10 ms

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

def clauses(e, k):
    """Chia bản đọc thành các vế theo dấu câu DOCX; chỉ cắt khi giọng có ngắt hơi thật (đáy năng lượng < -38 dB, >= 60 ms)."""
    x = load(f'{TK}/{e}_{k}.wav'); en = env(x); sp = np.where(en > -40)[0]
    W = [dict(w=norm(w['w']), s=w['s'], e=w['e']) for w in json.load(open(f'{TK}/{e}_{k}.words.json')) if norm(w['w'])]
    D = docx_tokens(TEXT[e])
    acc = difflib.SequenceMatcher(None, [d[0] for d in D], [w['w'] for w in W], autojunk=False).ratio()
    sm = difflib.SequenceMatcher(None, [d[0] for d in D], [w['w'] for w in W], autojunk=False)
    d2w = {b.a + i: b.b + i for b in sm.get_matching_blocks() for i in range(b.size)}
    on, off = sp[0] / 100, (sp[-1] + 1) / 100
    cuts = []                                                          # (thời điểm cắt, loại dấu)
    for di, (t, p) in enumerate(D[:-1]):
        if not p or di not in d2w: continue
        j = d2w[di]
        if j + 1 >= len(W): continue
        a, b = W[j]['e'] - 0.06, W[j + 1]['s'] + 0.06
        lo, hi = int(max(on, a) * 100), int(min(off, b) * 100)
        if hi - lo < 3: continue
        seg = en[lo:hi]; quiet = seg < -38
        if quiet.sum() < 6: continue                                   # không có ngắt hơi thật -> không cắt
        q = np.where(quiet)[0]; c0, c1 = (lo + q[0]) / 100, (lo + q[-1] + 1) / 100
        cuts.append((c0, c1, p, j))
    C = []; start = on; prev_p = None
    for c0, c1, p, j in cuts + [(off, off, None, len(W) - 1)]:
        C.append(dict(a=start, b=c0, gap_before=prev_p)); start, prev_p = c1, p
    for c in C:
        c['wi'] = [i for i, w in enumerate(W) if c['a'] - 0.05 <= w['s'] < c['b']]
    return x, W, C, acc

def plan(e, k, tw, start_min, end_max):
    x, W, C, acc = clauses(e, k)
    sm = difflib.SequenceMatcher(None, [w['w'] for w in W], [w['w'] for w in tw], autojunk=False)
    match = {b.a + i: tw[b.b + i] for b in sm.get_matching_blocks() for i in range(b.size)}
    for c in C:
        mi = [i for i in c['wi'] if i in match]
        if len(mi) >= 2:
            f, l = mi[0], mi[-1]
            c['ts'] = match[f]['s'] - (W[f]['s'] - c['a']); c['te'] = match[l]['e'] + (c['b'] - W[l]['e'])
        else: c['ts'] = c['te'] = None
    def place(rscale=1.0, gapmode='lip'):
        P = []; t = None
        for j, c in enumerate(C):
            dur = c['b'] - c['a']
            r = 1.0 if c['ts'] is None or c['te'] - c['ts'] < 0.2 else min(RMAX, max(RMIN, (c['te'] - c['ts']) / dur))
            r = max(RMIN, r * rscale)
            if j == 0:
                s = max(start_min, c['ts'] if c['ts'] is not None else start_min)
            else:
                lo, hi = GAP[c['gap_before']]
                want = (c['ts'] - t) if (c['ts'] is not None and gapmode == 'lip') else (C[j]['a'] - C[j - 1]['b'])
                if gapmode == 'min': want = lo
                s = t + min(hi, max(lo, want))
            P.append(dict(s=s, r=r, dur=dur)); t = s + dur * r
        return P, t
    P, end = place()
    mode = 'lip'
    if end > end_max:
        P, end = place(gapmode='min'); mode = 'gap-min'
        sc = 1.0
        while end > end_max and sc > 0.80:
            sc -= 0.01; P, end = place(rscale=sc, gapmode='min'); mode = f'gap-min r×{sc:.2f}'
    lags = [abs(p['s'] - c['ts']) for p, c in zip(P, C) if c['ts'] is not None]
    cost = (np.mean(lags) if lags else 0) + 3 * (1 - acc) + sum(abs(np.log(p['r'])) for p in P) / len(P) + 5 * max(0, end - end_max)
    return dict(k=k, acc=acc, cost=cost, P=P, C=C, x=x, end=end, mode=mode, lag_mean=float(np.mean(lags)) if lags else None,
                lag_max=float(max(lags)) if lags else None)

def stretch(x, r):
    if abs(r - 1) < 0.005: return x
    p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af',
                        f'rubberband=tempo={1 / r:.5f}:pitchq=quality:formant=preserved:transients=smooth:detector=soft',
                        '-f', 'f32le', '-'], input=x.astype(np.float32).tobytes(), capture_output=True)
    y = np.frombuffer(p.stdout, np.float32); n = int(round(len(x) * r)); return np.pad(y, (0, max(0, n - len(y))))[:n]

TOTAL = TL['total']; N = int(round(TOTAL * SR)); OUTW = {'lan': np.zeros(N, np.float32), 'bach': np.zeros(N, np.float32)}
REPORT = []; last_end = 0.0; PAD = 0.035
for bi, (e, sl) in enumerate(order):
    tw = target_words(sl); spk = SPK[e]
    start_min = max(last_end + 0.06, sl[0]['tl_in'] - 0.10)
    end_max = (TOTAL - 0.6) if bi == len(order) - 1 else sl[-1]['tl_out'] + 0.30
    takes = [plan(e, k, tw, start_min, end_max) for k in range(3) if os.path.exists(f'{TK}/{e}_{k}.words.json')]
    ok = [t for t in takes if t['acc'] >= 0.9] or takes
    T = min(ok, key=lambda t: t['cost']); x = T['x']
    blk = np.zeros(int((T['end'] - T['P'][0]['s'] + 1.0) * SR), np.float32); b0 = T['P'][0]['s']
    for c, p in zip(T['C'], T['P']):
        a0 = max(0, int((c['a'] - PAD) * SR)); a1 = min(len(x), int((c['b'] + PAD) * SR))
        y = stretch(x[a0:a1], p['r']).copy(); f = int(0.008 * SR); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f)
        i = int(round((p['s'] - PAD * p['r']) * SR)); jx = min(N, i + len(y)); OUTW[spk][max(0, i):jx] += y[max(0, -i):jx - i]
        ib = i - int(round((b0 - PAD) * SR)); e_ = min(len(blk), ib + len(y)); blk[max(0, ib):e_] += y[max(0, -ib):e_ - ib]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_f32le',
                    f'{OUT}/blocks/{e}.wav'], input=blk.tobytes())
    last_end = T['end']
    gaps = [round(T['P'][j]['s'] - (T['P'][j - 1]['s'] + T['P'][j - 1]['dur'] * T['P'][j - 1]['r']), 3) for j in range(1, len(T['P']))]
    REPORT.append(dict(e=e, spk=spk, take=T['k'], acc=round(T['acc'], 3), mode=T['mode'], start=round(T['P'][0]['s'], 3), end=round(T['end'], 3),
                       block_offset=round(b0 - PAD, 4), seg_in=round(sl[0]['tl_in'], 3), seg_end=round(sl[-1]['tl_out'], 3), end_max=round(end_max, 3),
                       n_clause=len(T['C']), gaps=gaps, gap_types=[c['gap_before'] for c in T['C'][1:]],
                       r=[round(p['r'], 3) for p in T['P']], lag_mean=None if T['lag_mean'] is None else round(T['lag_mean'], 3),
                       lag_max=None if T['lag_max'] is None else round(T['lag_max'], 3),
                       clauses=[dict(s=round(p['s'], 3), e=round(p['s'] + p['dur'] * p['r'], 3), ts=None if c['ts'] is None else round(c['ts'], 3))
                                for c, p in zip(T['C'], T['P'])]))
    R = REPORT[-1]
    print(f"{e:5s} {spk:4s} bản {R['take']} đúng {R['acc']:.3f} {R['n_clause']:2d} vế  {R['start']:7.2f}→{R['end']:7.2f} (giới hạn {R['end_max']:7.2f}) "
          f"nghỉ {R['gaps']} r {min(R['r']):.2f}–{max(R['r']):.2f} lệch TB {R['lag_mean']} max {R['lag_max']} {R['mode']}", flush=True)
for spk in OUTW:
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_f32le',
                    f'{OUT}/aligned_{spk}.wav'], input=OUTW[spk].tobytes())
json.dump(dict(total=TOTAL, blocks=REPORT), open(f'{OUTD}/PROJECT/voice_align_v6.json', 'w'), ensure_ascii=False, indent=1)
