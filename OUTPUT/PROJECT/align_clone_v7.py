"""Căn giọng nhân bản v7 – khẩu hình theo CỤM 2–4 CHỮ, vẫn liền mạch (bản v5/v6 co giãn đều cả vế -> lệch môi 0,4–1 s trong vế)."""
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
ROOT = '/home/user/nguquynh_tap1'; OUTD = f'{ROOT}/OUTPUT'; TK = f'{ROOT}/work/clone_takes'; OUT = f'{ROOT}/work/clone_v7'; TK7 = f'{ROOT}/work/clone_takes_v7'
TLF = sys.argv[1] if len(sys.argv) > 1 else f'{OUTD}/PROJECT/timeline_v7.json'
os.makedirs(f'{OUT}/blocks', exist_ok=True); SR = 48000
TL = json.load(open(TLF)); LINES = json.load(open(f'{TK}/lines.json'))
TEXT = {L['e']: L['text'] for L in LINES}; SPK = {L['e']: ('lan' if L['spk'] == 'Lan' else 'bach') for L in LINES}
RMIN, RMAX = 0.85, 1.32          # v7: biên co giãn từng cụm
DR = 0.12                          # chênh tốc độ tối đa giữa 2 cụm liền nhau (tránh nghe giật nhịp)
GAP = {',': (0.10, 0.32), '.': (0.20, 0.45)}                     # giới hạn khoảng nghỉ giữa vế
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

def tkdir(e): return TK7 if any(os.path.exists(f'{TK7}/{e}_{k}.words.json') for k in range(3)) else TK

def clauses(e, k):
    """Chia bản đọc thành các vế theo dấu câu DOCX; chỉ cắt khi giọng có ngắt hơi thật (đáy năng lượng < -38 dB, >= 60 ms)."""
    x = load(f'{tkdir(e)}/{e}_{k}.wav'); en = env(x); sp = np.where(en > -40)[0]
    W = [dict(w=norm(w['w']), s=w['s'], e=w['e']) for w in json.load(open(f'{tkdir(e)}/{e}_{k}.words.json')) if norm(w['w'])]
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
        if quiet.sum() < 6:                                            # v7: giọng đọc liền qua dấu câu -> vẫn cho phép tách tại đáy năng lượng
            t = (lo + int(np.argmin(seg))) / 100; cuts.append((t, t, p, j, 0.005)); continue
        q = np.where(quiet)[0]; c0, c1 = (lo + q[0]) / 100, (lo + q[-1] + 1) / 100
        cuts.append((c0, c1, p, j, 0.035))
    C = []; start = on; prev_p = None; pa = 0.035
    for c0, c1, p, j, pd in cuts + [(off, off, None, len(W) - 1, 0.035)]:
        C.append(dict(a=start, b=c0, gap_before=prev_p, pa=pa, pb=pd)); start, prev_p, pa = c1, p, pd
    for c in C:
        c['wi'] = [i for i, w in enumerate(W) if c['a'] - 0.05 <= w['s'] < c['b']]
    return x, W, C, acc


def chunks(c, W, x_en, match):
    """Chia một vế thành cụm >= 2 chữ & >= 0,35 s, cắt tại đáy năng lượng giữa 2 chữ; mỗi cụm có mốc đích (khẩu hình gốc)."""
    wi = c['wi']
    if not wi: return [dict(a=c['a'], b=c['b'], ts=None)]
    bnds = [c['a']]; last = c['a']; nw = 0
    for n, i in enumerate(wi[:-1]):
        nw += 1; j = wi[n + 1]
        if nw >= 2 and W[i]['e'] - last >= 0.35 and j in match and c['b'] - W[j]['s'] >= 0.30:
            lo, hi = int((W[i]['e'] - 0.03) * 100), int((W[j]['s'] + 0.03) * 100)
            t = (lo + int(np.argmin(x_en[lo:max(hi, lo + 1)]))) / 100 if hi > lo else (W[i]['e'] + W[j]['s']) / 2
            t = min(max(t, W[i]['e'] - 0.02), W[j]['s'] + 0.02)
            bnds.append(t); last = t; nw = 0
    bnds.append(c['b'])
    K = []
    for a, b in zip(bnds[:-1], bnds[1:]):
        ii = [i for i in wi if a - 0.05 <= W[i]['s'] < b]; mi = [i for i in ii if i in match]
        ts = (match[mi[0]]['s'] - (W[mi[0]]['s'] - a)) if mi else None
        te = (match[mi[-1]]['e'] + (b - W[mi[-1]]['e'])) if mi else None
        K.append(dict(a=a, b=b, ts=ts, te=te, wi=ii))
    return K

def place_clause(K, s, rscale, rprev=None):
    """Đặt các cụm LIỀN NHAU (không chèn lặng). Tốc độ cụm k để cụm k+1 bắt đầu đúng mốc khẩu hình; kẹp biên + làm mượt."""
    P = []; t = s; rp = rprev
    for k, q in enumerate(K):
        d = q['b'] - q['a']
        if k + 1 < len(K) and K[k + 1]['ts'] is not None: want = (K[k + 1]['ts'] - t) / d
        elif k + 1 == len(K) and q['te'] is not None: want = (q['te'] - t) / d
        else: want = 1.0
        r = min(RMAX, max(RMIN, want * rscale))
        if rp is not None: r = min(rp + DR, max(rp - DR, r))
        r = max(0.80, r)
        P.append(dict(a=q['a'], b=q['b'], s=t, r=r, dur=d)); t += d * r; rp = r
    return P, t

def plan(e, k, tw, start_min, end_max):
    x, W, C, acc = clauses(e, k); en = env(x)
    sm = difflib.SequenceMatcher(None, [w['w'] for w in W], [w['w'] for w in tw], autojunk=False)
    match = {b.a + i: tw[b.b + i] for b in sm.get_matching_blocks() for i in range(b.size)}
    KC = [chunks(c, W, en, match) for c in C]
    def place(rscale=1.0, gapmode='lip'):
        PP = []; t = None; rp = None
        for j, (c, K) in enumerate(zip(C, KC)):
            ts = K[0]['ts']
            if j == 0: s = max(start_min, ts if ts is not None else start_min)
            else:
                lo, hi = GAP[c['gap_before']]
                want = (ts - t) if (ts is not None and gapmode == 'lip') else (c['a'] - C[j - 1]['b'])
                if gapmode == 'min': want = lo
                s = t + min(hi, max(lo, want))
            P, t = place_clause(K, s, rscale, rp); rp = P[-1]['r']; PP.append(P)
        return PP, t
    PP, end = place(); mode = 'lip'
    if end > end_max:
        sc = 1.0
        while end > end_max and sc > 0.80:
            sc -= 0.01; PP, end = place(rscale=sc); mode = f'lip r×{sc:.2f}'
        if end > end_max:
            sc = 1.0; PP, end = place(gapmode='min'); mode = 'gap-min'
            while end > end_max and sc > 0.80:
                sc -= 0.01; PP, end = place(rscale=sc, gapmode='min'); mode = f'gap-min r×{sc:.2f}'
    # độ lệch khẩu hình dự đoán: từng chữ khớp
    lags = []
    for P, K in zip(PP, KC):
        for p, q in zip(P, K):
            for i in q['wi']:
                if i in match: lags.append((p['s'] + (W[i]['s'] - p['a']) * p['r']) - match[i]['s'])
    al = np.abs(lags) if lags else np.array([0.0])
    flat = [p for P in PP for p in P]
    cost = float(np.mean(al)) + 3 * (1 - acc) + 0.5 * np.mean([abs(np.log(p['r'])) for p in flat]) + 5 * max(0, end - end_max)
    return dict(k=k, acc=acc, cost=cost, PP=PP, C=C, x=x, end=end, mode=mode, lag_med=float(np.median(al)), lag_p90=float(np.percentile(al, 90)))

def stretch_ctx(x, a, b, r, ctx=0.10):
    """Co giãn đoạn [a,b] kèm 0,1 s ngữ cảnh 2 bên rồi cắt lấy đúng phần giữa (không có lỗi khởi động rubberband ở mép)."""
    a0 = max(0, int((a - ctx) * SR)); b0 = min(len(x), int((b + ctx) * SR)); seg = x[a0:b0]
    if abs(r - 1) < 0.005: y = seg
    else:
        p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af',
                            f'rubberband=tempo={1 / r:.5f}:pitchq=quality:formant=preserved:transients=smooth:detector=soft:window=standard',
                            '-f', 'f32le', '-'], input=seg.astype(np.float32).tobytes(), capture_output=True)
        y = np.frombuffer(p.stdout, np.float32)
    i0 = int(round((a * SR - a0) * r)); n = int(round((b - a) * SR * r))
    y = np.pad(y, (0, max(0, i0 + n - len(y))))
    return y[i0:i0 + n].copy()

TOTAL = TL['total']; N = int(round(TOTAL * SR)); OUTW = {'lan': np.zeros(N, np.float32), 'bach': np.zeros(N, np.float32)}
REPORT = []; last_end = 0.0; XF = int(0.010 * SR)
for bi, (e, sl) in enumerate(order):
    tw = target_words(sl); spk = SPK[e]
    start_min = max(last_end + 0.06, sl[0]['tl_in'] - 0.10)
    end_max = (TOTAL - 0.6) if bi == len(order) - 1 else sl[-1]['tl_out'] + 0.30
    takes = [plan(e, k, tw, start_min, end_max) for k in range(3) if os.path.exists(f'{tkdir(e)}/{e}_{k}.words.json')]
    ok = [t for t in takes if t['acc'] >= 0.9] or takes
    T = min(ok, key=lambda t: t['cost']); x = T['x']
    b0 = T['PP'][0][0]['s']; blk = np.zeros(int((T['end'] - b0 + 1.0) * SR), np.float32)
    for P, cl in zip(T['PP'], T['C']):
        for n, p in enumerate(P):
            first, lastc = n == 0, n == len(P) - 1
            ea = cl['pa'] if first else XF / SR / 2; eb = cl['pb'] if lastc else XF / SR / 2      # mép vế: đệm 35 ms; mép cụm: chồng 10 ms
            y = stretch_ctx(x, p['a'] - ea, p['b'] + eb, p['r'])
            f = int(0.008 * SR) if first else XF; g = int(0.008 * SR) if lastc else XF
            y[:f] *= np.linspace(0, 1, f); y[-g:] *= np.linspace(1, 0, g)                  # chồng 10 ms tuyến tính = nối không lặng, không bụp
            i = int(round((p['s'] - ea * p['r']) * SR)); jx = min(N, i + len(y)); OUTW[spk][max(0, i):jx] += y[max(0, -i):jx - i]
            ib = i - int(round((b0 - 0.035) * SR)); e_ = min(len(blk), ib + len(y)); blk[max(0, ib):e_] += y[max(0, -ib):e_ - ib]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_f32le',
                    f'{OUT}/blocks/{e}.wav'], input=blk.tobytes())
    last_end = T['end']
    ends = [P[-1]['s'] + P[-1]['dur'] * P[-1]['r'] for P in T['PP']]
    gaps = [round(T['PP'][j][0]['s'] - ends[j - 1], 3) for j in range(1, len(T['PP']))]
    rr = [round(p['r'], 3) for P in T['PP'] for p in P]
    REPORT.append(dict(e=e, spk=spk, take=T['k'], takes_dir=os.path.basename(tkdir(e)), acc=round(T['acc'], 3), mode=T['mode'],
                       start=round(b0, 3), end=round(T['end'], 3), block_offset=round(b0 - 0.035, 4), seg_in=round(sl[0]['tl_in'], 3),
                       seg_end=round(sl[-1]['tl_out'], 3), end_max=round(end_max, 3), n_clause=len(T['C']), n_chunk=len(rr), gaps=gaps,
                       gap_types=[c['gap_before'] for c in T['C'][1:]], r=rr, lag_med=round(T['lag_med'], 3), lag_p90=round(T['lag_p90'], 3)))
    R = REPORT[-1]
    print(f"{e:5s} {spk:4s} bản {R['take']} đúng {R['acc']:.3f} {R['n_clause']} vế/{R['n_chunk']:2d} cụm {R['start']:7.2f}→{R['end']:7.2f} (≤{R['end_max']:7.2f}) "
          f"nghỉ {R['gaps']} r {min(rr):.2f}–{max(rr):.2f} lệch TV {R['lag_med']} p90 {R['lag_p90']} {R['mode']}", flush=True)
for spk in OUTW:
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_f32le',
                    f'{OUT}/aligned_{spk}.wav'], input=OUTW[spk].tobytes())
json.dump(dict(total=TOTAL, blocks=REPORT), open(f'{OUTD}/PROJECT/voice_align_v7.json', 'w'), ensure_ascii=False, indent=1)
