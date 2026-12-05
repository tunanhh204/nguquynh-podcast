"""Căn giọng Vbee (Lan, Bách) vào hình bản V2 – khớp khẩu hình.
Cách làm:
  1) Mốc chữ của lời gốc trên timeline: ASR từng chữ clip nguồn (work/src_words) + timeline_v3.json (đoạn nguồn -> thời điểm timeline).
  2) Mốc chữ của giọng Vbee: ASR từng chữ (work/vbee/*_words.json).
  3) Dóng hai chuỗi chữ (difflib) theo từng người nói -> các cặp mốc (giây Vbee -> giây timeline).
  4) Cắt giọng Vbee thành các cụm (ranh giới ở chỗ ngắt giữa chữ, năng lượng thấp), co/giãn từng cụm (rubberband,
     giữ cao độ & formant) để chữ đầu mỗi cụm rơi đúng lúc nhân vật mở miệng nói chữ đó. Giới hạn co giãn 0,78–1,30.
  5) Ghi work/vbee/aligned_{lan,bach}.wav (48 kHz mono, dài bằng timeline) + báo cáo lệch khẩu hình.
EXCLUDE: các đoạn trong file Vbee không dùng (chỉ điền khi được phép, ví dụ watermark – xem báo cáo).
HOOK: đoạn mở đầu (câu giật gân) – đặt trước timeline, offset = HOOK['len'].
"""
import json, subprocess, re, unicodedata, difflib, sys, numpy as np
ROOT = '/home/user/nguquynh_tap1'; OUTD = f'{ROOT}/OUTPUT'; VB = f'{ROOT}/work/vbee'; SR = 48000
TL = json.load(open(f'{OUTD}/PROJECT/timeline_v3.json'))
CFG = json.load(open(f'{OUTD}/PROJECT/voice_cfg.json'))          # {"exclude": {"bach": [[s,e],..]}, "hook": {...}}
SPK = {}
for l in open(f'{OUTD}/VOICE/LOI_THOAI_THAM_CHIEU.txt', encoding='utf-8'):
    f = [x.strip() for x in l.split('|')]
    if len(f) >= 4 and f[0].isdigit(): SPK[f[1]] = 'lan' if f[2] == 'Lan' else 'bach'
def norm(w):
    w = unicodedata.normalize('NFC', w.lower()); w = re.sub(r"[^\w]", '', w)
    return w
def load(path):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True).stdout, np.float32).copy()
def env(x):                                                     # dB / 10 ms
    return 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, 'same')[::480]) + 1e-9)

# ---------------------------------------------------------------- 1) mốc chữ gốc trên timeline
def target_words(seglist, offset=0.0):
    out = []
    for S in seglist:
        W = json.load(open(f'{ROOT}/work/src_words/{S["c"]}.json'))['words']; t = S['tl_in'] + offset
        for p0, p1 in S['pieces']:
            for w in W:
                if p0 - 0.05 <= w['s'] < p1 - 0.05 and norm(w['w']):
                    out.append(dict(w=norm(w['w']), s=t + max(0, w['s'] - p0), e=t + min(p1, w['e']) - p0, e_id=S['e']))
            t += p1 - p0
    return out
H = CFG['hook']; HL = H['len'] if H else 0.0
segs = TL['segments']
order = []                                                       # (e, speaker, [segments]) theo thứ tự timeline
for S in segs:
    if order and order[-1][0] == S['e']: order[-1][2].append(S)
    else: order.append((S['e'], SPK[S['e']], [S]))

# ---------------------------------------------------------------- 2) giọng Vbee
X = {}; E = {}; VW = {}
for n in ['lan', 'bach']:
    x = load(f'{VB}/voice_{n}.mp3'); ex = sorted(CFG['exclude'].get(n, []))
    for a, b in reversed(ex): x = np.concatenate([x[:int(a * SR)], x[int(b * SR):]])   # chỉ khi được phép (watermark)
    sh = lambda t: t - sum(min(b, max(a, t)) - a for a, b in ex)
    X[n] = x; E[n] = env(x)
    VW[n] = [dict(w=norm(w['w']), s=sh(w['s']), e=sh(w['e'])) for w in json.load(open(f'{VB}/{n}_words.json'))['words'] if norm(w['w'])
             and not any(a <= w['s'] < b for a, b in ex)]
    if n == 'bach' and CFG.get('hook'): CFG['hook']['v_from'] = sh(CFG['hook']['v_from']); CFG['hook']['v_to'] = sh(CFG['hook']['v_to'])

def onset_after(n, t, lim=1.5):                                 # tiếng bắt đầu bền sau t
    e = E[n]; i = int(t * 100)
    for k in range(i, min(len(e) - 3, i + int(lim * 100))):
        if e[k] > -38 and e[k + 1] > -38 and e[k + 2] > -38: return k / 100
    return t
def offset_before(n, t, lim=1.5):
    e = E[n]; i = min(int(t * 100), len(e) - 1)
    for k in range(i, max(2, i - int(lim * 100)), -1):
        if e[k] > -38 and e[k - 1] > -38 and e[k - 2] > -38: return (k + 1) / 100
    return t
def quiet_point(n, t, w=0.06):                                   # điểm năng lượng thấp nhất quanh t
    e = E[n]; i0 = max(0, int((t - w) * 100)); i1 = min(len(e), int((t + w) * 100) + 1)
    return (i0 + int(np.argmin(e[i0:i1]))) / 100

# ---------------------------------------------------------------- 3) dóng chữ theo người nói
PLAN = {'lan': [], 'bach': []}; REPORT = []
def align_block(n, tw, vw_slice, v_start, v_end, label):
    """tw: mốc chữ đích (timeline); vw_slice: chữ Vbee; [v_start, v_end]: khoảng tiếng Vbee của đoạn."""
    sm = difflib.SequenceMatcher(None, [w['w'] for w in vw_slice], [w['w'] for w in tw], autojunk=False)
    pairs = [(vw_slice[b.a + k], tw[b.b + k]) for b in sm.get_matching_blocks() for k in range(b.size)]
    t_start = tw[0]['s']; t_end = tw[-1]['e']
    # tinh chỉnh mốc đầu/cuối đích theo năng lượng tiếng gốc đã có trong kế hoạch cắt (speech_on/off)
    anchors = [(v_start, t_start)]
    for v, t in pairs:
        vq = quiet_point(n, v['s']); dt = vq - v['s']
        if vq - anchors[-1][0] >= 0.55 and t['s'] + dt - anchors[-1][1] >= 0.4 and v_end - vq >= 0.4:
            anchors.append((vq, t['s'] + dt))
    if pairs and pairs[-1][0]['s'] - anchors[-1][0] >= 0.3 and v_end - pairs[-1][0]['s'] >= 0.12:
        vq = quiet_point(n, pairs[-1][0]['s'], 0.04); anchors.append((vq, pairs[-1][1]['s'] + vq - pairs[-1][0]['s']))
    anchors.append((v_end, t_end))
    PLAN[n].append(dict(label=label, anchors=anchors, matched=len(pairs), nv=len(vw_slice), nt=len(tw)))

def vbee_span(n, words_before_end, first_next):
    """Ranh giới đoạn Vbee: khoảng lặng dài nhất giữa chữ cuối đoạn trước và chữ đầu đoạn sau."""
    e = E[n]; i0 = int(words_before_end * 100); i1 = int(first_next * 100)
    if i1 <= i0 + 2: return (words_before_end + first_next) / 2
    q = e[i0:i1] < -40; best = (0, i0, i0); k = i0
    while k < i1:
        if q[k - i0]:
            j = k
            while j < i1 and q[j - i0]: j += 1
            if j - k > best[0]: best = (j - k, k, j)
            k = j
        else: k += 1
    return (best[1] + best[2]) / 200 if best[0] else (words_before_end + first_next) / 2

for n in ['lan', 'bach']:
    blocks = [(e, sl) for e, s, sl in order if s == n]
    tws = [target_words(sl, HL) for e, sl in blocks]
    allv = VW[n]; allt = [w for tw in tws for w in tw]
    sm = difflib.SequenceMatcher(None, [w['w'] for w in allv], [w['w'] for w in allt], autojunk=False)
    vmap = {}                                                    # chỉ số chữ Vbee -> e
    for b in sm.get_matching_blocks():
        for k in range(b.size): vmap[b.a + k] = allt[b.b + k]['e_id']
    # gán chữ chưa khớp theo chữ khớp gần nhất phía trước
    cur = blocks[0][0]; owner = []
    for i in range(len(allv)):
        cur = vmap.get(i, cur); owner.append(cur)
    bounds = {}
    ids = [e for e, _ in blocks]
    for bi, e in enumerate(ids):
        idx = [i for i in sorted(vmap) if vmap[i] == e]          # chỉ chữ đã khớp; ranh giới thật = khoảng lặng dài nhất ở giữa
        bounds[e] = [allv[idx[0]]['s'], allv[idx[-1]]['e']] if idx else None
    # ranh giới thật bằng khoảng lặng
    for bi in range(len(ids) - 1):
        a, b = bounds[ids[bi]], bounds[ids[bi + 1]]
        cut = vbee_span(n, a[1], b[0]); a[1] = cut; b[0] = cut
    bounds[ids[0]][0] = 0.0; bounds[ids[-1]][1] = len(X[n]) / SR
    for (e, sl), tw in zip(blocks, tws):
        b0, b1 = bounds[e]; vs = onset_after(n, b0); ve = offset_before(n, b1)
        vw_slice = [w for w in allv if vs - 0.05 <= w['s'] < ve]
        align_block(n, tw, vw_slice, vs, ve, e)

# HOOK: chữ Vbee [s,e] -> mốc chữ đích của clip hook (B-roll)
if H:
    S = dict(c=H['c'], tl_in=0.0, pieces=[[H['src_in'], H['src_in'] + H['len']]], e='HOOK')
    tw = [w for w in target_words([S]) if w['s'] >= H['tgt_from'] - H['src_in'] - 0.05]
    n = H['spk']; vs = onset_after(n, H['v_from'] - 0.05); ve = offset_before(n, H['v_to'] + 0.05)
    align_block(n, tw, [w for w in VW[n] if vs - 0.05 <= w['s'] < ve], vs, ve, 'HOOK')

# ---------------------------------------------------------------- 4) co/giãn & đặt cụm
TOTAL = TL['total'] + HL; N = int(round(TOTAL * SR))
def stretch(x, r):                                               # r = độ dài mới / độ dài cũ
    if abs(r - 1) < 0.01: return x
    p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-',
                        '-af', f'rubberband=tempo={1 / r:.5f}:pitchq=quality:formant=preserved:transients=smooth:detector=soft:window=standard',
                        '-f', 'f32le', '-'], input=x.astype(np.float32).tobytes(), capture_output=True)
    y = np.frombuffer(p.stdout, np.float32); L = int(round(len(x) * r))
    return np.pad(y, (0, max(0, L - len(y))))[:L]
FADE = int(0.008 * SR)
for n in ['lan', 'bach']:
    out = np.zeros(N, np.float32); last_end = 0.0
    for P in sorted(PLAN[n], key=lambda P: P['anchors'][0][1]):
        A = P['anchors']; lag = []; place0 = None
        for k in range(len(A) - 1):
            (v0, t0), (v1, t1) = A[k], A[k + 1]
            vl = v1 - v0
            if vl <= 0.02: continue
            start = max(t0, last_end)
            lo, hi = (0.92, 1.10) if k == len(A) - 2 else (0.78, 1.30)    # chữ cuối: giữ tự nhiên
            r = min(hi, max(lo, (t1 - start) / vl))
            seg = X[n][int(v0 * SR):int(v1 * SR)]
            y = stretch(seg, r).copy()
            f = min(FADE, len(y) // 4); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f)
            i = int(round(start * SR)); j = min(N, i + len(y)); out[i:j] += y[:j - i]
            lag.append(start - t0); last_end = start + len(y) / SR
            if place0 is None: place0 = start
        P.update(t_place=round(place0, 3), t_end_place=round(last_end, 3), t_end_target=round(A[-1][1], 3),
                 lag_max=round(max(lag), 3) if lag else 0, lag_mean=round(float(np.mean(lag)), 3) if lag else 0, n_chunks=len(A) - 1)
        REPORT.append(dict(spk=n, **{k: v for k, v in P.items() if k != 'anchors'}))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_f32le',
                    f'{VB}/aligned_{n}.wav'], input=out.tobytes())
json.dump(dict(total=TOTAL, hook_len=HL, blocks=REPORT, plan={n: [dict(label=P['label'], anchors=P['anchors']) for P in PLAN[n]] for n in PLAN}),
          open(f'{OUTD}/PROJECT/voice_align_v3.json', 'w'), ensure_ascii=False, indent=1)
for R in sorted(REPORT, key=lambda r: r['t_place']):
    print(f"{R['label']:5s} {R['spk']:4s} khớp {R['matched']:3d}/{R['nv']:3d}chữ  cụm {R['n_chunks']:2d}  đặt {R['t_place']:7.2f}  "
          f"hết {R['t_end_place']:7.2f} (đích {R['t_end_target']:7.2f})  trễ TB {R['lag_mean']:.2f} max {R['lag_max']:.2f}")
