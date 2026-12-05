"""QC tự động bản VOICE_REVISED_FIX – có kiểm tra riêng cho từng loại lỗi người dùng đã phát hiện ở bản trước:
 (1) HOOK: chỉ được có đúng chữ của mục 2.3; không có năng lượng giọng sau chữ cuối đến khi vào nội dung chính.
 (2) KHỰNG: khoảng lặng > 0,25 s giữa 2 chữ mà DOCX không có dấu câu; khoảng lặng > 0,70 s bất kỳ trong một mục.
 (3) KHUNG HÌNH: ở mỗi chỗ cắt giữa 2 cảnh rộng, phông nền phải trùng (lệch tỉ lệ <= 1,5 %, dịch <= 12 px).
 (4) KẾT: giọng phải kết thúc trước hết video >= 0,5 s, không bị cắt chữ cuối.
 (5) CHỒNG GIỌNG: 2 giọng không phát cùng lúc.
 + đúng chữ DOCX từng mục, lệch khẩu hình, âm lượng, màn đen.
"""
import json, subprocess, numpy as np, difflib, re, unicodedata, sys, cv2
from faster_whisper import WhisperModel
ROOT = '/home/user/nguquynh_tap1'; OUTD = f'{ROOT}/OUTPUT'; P = f'{OUTD}/PROJECT'; SR = 16000
FINAL = f'{OUTD}/FINAL/NGU_QUYNH_PODCAST_VOICE_REVISED_FIX.mp4'
TL = json.load(open(f'{P}/timeline_v7.json')); AL = json.load(open(f'{P}/voice_align_v7.json')); MX = json.load(open(f'{P}/mix_v7.json'))
LINES = json.load(open(f'{ROOT}/work/clone_takes/lines.json')); TEXT = {L['e']: L['text'] for L in LINES}
HL = MX['hook']['hook_len']; H0 = MX['hook']['tl_in']; Hv = MX['hook']['voice_end']
def norm(w): return re.sub(r'[^\w]', '', unicodedata.normalize('NFC', w.lower()))
def dtoks(s):
    out = []
    for raw in s.replace('.000', '000').split():
        if raw in ('–', '-', '—'):
            if out: out[-1] = (out[-1][0], True)
            continue
        t = norm(raw)
        if t: out.append((t, bool(re.search(r'[.!?…,;:]["”»)]*$', raw))))
    return out
def load(p, sr=SR):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
FAIL = []; REP = {}
def flag(kind, msg): FAIL.append(f'[{kind}] {msg}'); print('  ✗', kind, msg)

# ---------- âm thanh: ASR toàn bộ lời thoại
x = load(f'{ROOT}/work/clone_v7/dialogue_full.wav')
m = WhisperModel('large-v3', device='cpu', compute_type='int8')
# v7: nghe TỪNG MỤC riêng (cửa sổ ngắn) – tránh Whisper bỏ sót/bịa chữ khi chạy cả file dài
AL0 = json.load(open(f'{P}/voice_align_v7.json'))['blocks']; HL0 = json.load(open(f'{P}/mix_v7.json'))['hook']['hook_len']
OW = []
def _asr(t0, t1):
    seg = x[int(max(0, t0) * SR):int(t1 * SR)]
    g, _ = m.transcribe(seg, language='vi', word_timestamps=True, beam_size=5, vad_filter=False, condition_on_previous_text=False)
    return [dict(w=norm(w.word), s=t0 + w.start, e=t0 + w.end) for q in g for w in q.words if norm(w.word)]
B23 = next(b for b in AL0 if b['e'] == '2.3')
OW += _asr(0, HL0 - 0.05)                                                     # hook
for B in AL0:
    t0 = B['start'] + HL0 - 0.12; t1 = B['end'] + HL0 + 0.12
    OW += [w for w in _asr(t0, t1) if t0 + 0.05 <= w['s'] < t1 - 0.05]
OW.sort(key=lambda w: w['s'])
json.dump(OW, open(f'{OUTD}/REPORT/qc_data_v4/asr_words_fix_v7.json', 'w'), ensure_ascii=False)
EN = 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(160) / 160, 'same')[::160]) + 1e-9)   # 10 ms

# (1) HOOK
print('(1) HOOK')
hw = [w for w in OW if w['s'] < HL - 0.25 + 0.0]          # hook thật kết thúc trước màn đen 0,25 s
_j = []
for w in hw:                                                 # ASR tách '8.000' thành '8' '000' -> ghép lại như DOCX
    if _j and w['w'].isdigit() and len(w['w']) == 3 and _j[-1]['w'].isdigit(): _j[-1] = dict(_j[-1], w=_j[-1]['w'] + w['w'])
    else: _j.append(w)
hw = _j
ref = [t for t, _ in dtoks(TEXT['2.3'])]
sm = difflib.SequenceMatcher(None, ref, [w['w'] for w in hw], autojunk=False)
extra = [' '.join(w['w'] for w in hw[c:d]) for tag, a, b, c, d in sm.get_opcodes() if tag in ('insert', 'replace') and d - c > b - a]
REP['hook'] = dict(acc=round(sm.ratio(), 3), words=len(hw), extra=extra)
print(f'  giống DOCX 2.3: {sm.ratio():.3f}; từ thừa: {extra}')
e1 = int((Hv - H0 + 0.15) * 100); e2 = int((HL + 0.05) * 100)
tail_db = float(EN[e1:e2].max()); REP['hook']['max_db_after_last_word'] = round(tail_db, 1)
print(f'  năng lượng giọng sau chữ cuối hook đến khi vào nội dung: max {tail_db:.1f} dB')
if tail_db > -50: flag('HOOK', f'còn tiếng giọng ({tail_db:.1f} dB) sau chữ cuối của hook')
if any(len(e.split()) >= 1 for e in extra): flag('HOOK', f'hook có từ không thuộc mục 2.3: {extra}')

# (2) KHỰNG + đúng chữ + khẩu hình
print('(2) KHỰNG / ĐÚNG CHỮ / KHẨU HÌNH')
exec(open(f'{P}/align_clone_v7.py').read().split('def clauses(')[0].replace("TLF = sys.argv[1] if len(sys.argv) > 1 else", "TLF ="))
rows = []; offs = []
for (e, sl), B in zip(order, AL['blocks']):
    t0, t1 = B['start'] + HL - 0.25, B['end'] + HL + 0.25
    ow = [w for w in OW if t0 <= w['s'] < t1]
    D = dtoks(TEXT[e]); ref = [t for t, _ in D]
    sm = difflib.SequenceMatcher(None, ref, [w['w'] for w in ow], autojunk=False)
    d2o = {b.a + i: b.b + i for b in sm.get_matching_blocks() for i in range(b.size)}
    stut = []
    for i in range(len(D) - 1):
        if i in d2o and i + 1 in d2o and d2o[i + 1] == d2o[i] + 1:
            g = ow[d2o[i + 1]]['s'] - ow[d2o[i]]['e']
            if (not D[i][1] and g > 0.25) or g > 0.70: stut.append((D[i][0], D[i + 1][0], round(g, 2), round(ow[d2o[i]]['e'], 2)))
    # khoảng lặng theo năng lượng giữa các vế (độc lập ASR)
    gaps = B['gaps']; big = [g for g in gaps if g > 0.70]
    tw = target_words(sl)
    sm2 = difflib.SequenceMatcher(None, [w['w'] for w in tw], [w['w'] for w in ow], autojunk=False)
    d = [ow[b.b + k]['s'] - HL - tw[b.a + k]['s'] for b in sm2.get_matching_blocks() for k in range(b.size)]
    offs += d
    r = dict(e=e, spk=B['spk'], acc=round(sm.ratio(), 3), stutter=stut, gaps=gaps, r=B['r'],
             sync_med=round(float(np.median(d)), 3) if d else None, sync_p90=round(float(np.percentile(np.abs(d), 90)), 3) if d else None,
             diffs=[(' '.join(ref[a:b]), ' '.join(w['w'] for w in ow[c:dd])) for tag, a, b, c, dd in sm.get_opcodes() if tag != 'equal'][:4])
    rows.append(r)
    print(f"  {e:5s} {B['spk']:4s} DOCX {r['acc']:.3f} nghỉ {gaps} khựng {stut} lệch TB {r['sync_med']} p90 {r['sync_p90']}")
    for s_ in stut: flag('KHỰNG', f"mục {e}: '{s_[0]} … {s_[1]}' lặng {s_[2]} s tại video {s_[3]:.2f} s")
    for g in big: flag('KHỰNG', f'mục {e}: khoảng nghỉ {g} s > 0,7 s')
a = np.abs(offs); REP['sync'] = dict(words=len(a), abs_median=round(float(np.median(a)), 3), p90=round(float(np.percentile(a, 90)), 3),
                                     le100=round(float((a <= 0.1).mean()) * 100, 1), le200=round(float((a <= 0.2).mean()) * 100, 1))
REP['rows'] = rows; print('  khẩu hình:', REP['sync'])

# (4) KẾT + (5) CHỒNG GIỌNG
print('(4) KẾT / (5) CHỒNG GIỌNG')
FULL = MX['full']; sp = np.where(EN > -45)[0]; last = (sp[-1] + 1) / 100
REP['end'] = dict(voice_last=round(last, 2), video_end=FULL, margin=round(FULL - last, 2))
print(f'  giọng kết thúc {last:.2f} s, video dài {FULL:.2f} s, còn {FULL - last:.2f} s')
if FULL - last < 0.5: flag('KẾT', f'giọng kết thúc quá sát cuối video ({FULL - last:.2f} s)')
la = load(f'{ROOT}/work/clone_v7/aligned_lan.wav'); lb = load(f'{ROOT}/work/clone_v7/aligned_bach.wav')
def act(y): return 20 * np.log10(np.sqrt(np.convolve(y ** 2, np.ones(160) / 160, 'same')[::160]) + 1e-9) > -42
A1, A2 = act(la), act(lb); n = min(len(A1), len(A2)); ov = np.where(A1[:n] & A2[:n])[0]
REP['overlap_s'] = round(len(ov) / 100, 2); print(f'  thời gian 2 giọng chồng nhau: {len(ov) / 100:.2f} s')
if len(ov) > 5: flag('CHỒNG GIỌNG', f'{len(ov) / 100:.2f} s, bắt đầu tại timeline {ov[0] / 100:.2f}')

# (3) KHUNG HÌNH ở chỗ cắt
print('(3) KHUNG HÌNH')
orb = cv2.ORB_create(5000); bf = cv2.BFMatcher(cv2.NORM_HAMMING)
def fr(t):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', FINAL, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True)
    return np.frombuffer(p.stdout, np.uint8).reshape(1080, 1920)
mask = np.full((1080, 1920), 255, np.uint8); mask[330:, 120:1800] = 0          # bỏ vùng người/bàn, chỉ đo phông phía trên
def simt(a, b):
    ka, da = orb.detectAndCompute(a, mask); kb, db = orb.detectAndCompute(b, mask)
    mt = [m_ for m_, n_ in bf.knnMatch(da, db, k=2) if m_.distance < 0.75 * n_.distance]
    pa = np.float32([ka[q.queryIdx].pt for q in mt]); pb = np.float32([kb[q.trainIdx].pt for q in mt])
    M, inl = cv2.estimateAffinePartial2D(pa, pb, method=cv2.RANSAC, ransacReprojThreshold=3)
    return float(np.hypot(M[0, 0], M[1, 0])), float(M[0, 2]), float(M[1, 2]), int(inl.sum())
cuts = []; S = TL['segments']; prevW = None
for i, s in enumerate(S):
    if s['framing']['kind'] != 'W': prevW = None; continue
    if prevW is not None:
        tc = s['tl_in'] + HL
        sc, tx, ty, ni = simt(fr(tc - 0.08), fr(tc + 0.08))
        ok = abs(sc - 1) <= 0.015 and abs(tx) <= 12 and abs(ty) <= 12
        cuts.append(dict(at=round(tc, 2), frm=prevW, to=s['c'], scale=round(sc, 4), dx=round(tx, 1), dy=round(ty, 1), inliers=ni, ok=ok))
        print(f"  {tc:7.2f} s  {prevW:9s} → {s['c']:9s} tỉ lệ {sc:.4f} dịch ({tx:+.1f},{ty:+.1f}) px {'OK' if ok else 'LỆCH'}")
        if not ok: flag('KHUNG', f"cắt {prevW}→{s['c']} tại {tc:.2f} s: phông lệch tỉ lệ {100 * (sc - 1):+.1f}% dịch ({tx:+.0f},{ty:+.0f}) px")
    prevW = s['c']
    pf = s.get('piece_framing')
    if pf and pf[-1]['kind'] != 'W': prevW = None          # phần cuối là cận cảnh chèn -> không phải cắt rộng→rộng
REP['cuts_wide'] = cuts

# (3b) KÍCH THƯỚC NHÂN VẬT ở MỌI chỗ cắt rộng↔rộng (kể cả cắt trong clip): mặt to/nhỏ 6–25 % = lỗi "nhảy cỡ"
yn = cv2.FaceDetectorYN.create('/home/user/models/face_detection_yunet_2023mar.onnx', '', (1920, 1080), 0.7)
def frc(t):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', FINAL, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True)
    return np.frombuffer(p.stdout, np.uint8).reshape(1080, 1920, 3).copy()
def faces(t):
    _, f = yn.detect(frc(t)); f = sorted(f.tolist(), key=lambda r: r[0]) if f is not None else []
    return [r[3] for r in f] if len(f) == 2 else None          # chiều cao mặt (ít phụ thuộc quay đầu) – [Bách, Lan]
def med_faces(ts):
    v = [q for q in (faces(t) for t in ts) if q]; return np.median(np.array(v), 0) if v else None
bounds = []; Tn = 0
for i, s in enumerate(S):
    kinds = [q['kind'] for q in (s.get('piece_framing') or [s['framing']] * len(s['pieces']))]
    t = s['tl_in']
    for j, (a, b) in enumerate(s['pieces']):
        if j > 0: bounds.append((t, kinds[j - 1], kinds[j], f"{s['c']} (cắt trong clip)"))
        t += b - a
    if i + 1 < len(S):
        nk = (S[i + 1].get('piece_framing') or [S[i + 1]['framing']])[0]['kind']
        bounds.append((s['tl_out'], kinds[-1], nk, f"{s['c']}→{S[i + 1]['c']}"))
sz = []
for t, k1, k2, lab in bounds:
    if not (k1 == 'W' and k2 == 'W'): continue
    tc = t + HL; f1 = med_faces([tc - d for d in (0.08, 0.3, 0.5)]); f2 = med_faces([tc + d for d in (0.08, 0.3, 0.5)])
    if f1 is None or f2 is None: continue
    r_ = f2 / f1                                            # zoom = cả 2 người cùng to/nhỏ một chiều; 1 người nhích dáng = tự nhiên
    zoom = (min(r_) > 1.05 or max(r_) < 0.95) and max(abs(r_ - 1)) < 0.25
    ok = not zoom
    sz.append(dict(at=round(tc, 2), cut=lab, ratio_bach=round(float(r_[0]), 3), ratio_lan=round(float(r_[1]), 3), ok=ok))
    print(f"  {tc:7.2f} s {lab:28s} cỡ mặt Bách x{r_[0]:.3f} Lan x{r_[1]:.3f} {'OK' if ok else 'NHẢY CỠ'}")
    if not ok: flag('KHUNG', f'{lab} tại {tc:.2f} s: cả 2 nhân vật đổi cỡ cùng chiều (nhìn như zoom lỗi)')
REP['face_size_cuts'] = sz

# (6) FOODS: mỗi chữ 'Foods' phải có âm s (xát cao tần >= 60 ms) ngay sau nguyên âm
import scipy.signal as ss2
print('(6) FOODS')
xf = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{ROOT}/work/clone_v7/dialogue_full.wav', '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32); fds = []
for B in AL0:
    if 'Foods' not in TEXT[B['e']]: continue
    wins = [w for w in OW if B['start'] + HL - 0.2 <= w['s'] <= B['end'] + HL + 0.2]
    ix = [i for i, w in enumerate(wins) if w['w'] == 'quỳnh']
    for i in ix:
        t0 = wins[i]['e']; seg = xf[int(t0 * 48000):int((t0 + 0.55) * 48000)]   # âm s phải nằm trong 0,55 s sau 'Quỳnh'
        f, t, S = ss2.stft(seg, 48000, nperseg=960, noverlap=720); Pp = np.abs(S) ** 2
        tot = Pp[f > 80].sum(0) + 1e-12; r = Pp[(f > 4500) & (f < 11000)].sum(0) / tot; db = 10 * np.log10(tot)
        isS = (r > 0.4) & (db > 10 * np.log10(np.max(tot)) - 45); run = best = 0
        for v in isS: run = run + 1 if v else 0; best = max(best, run)
        ms = best * 5.0
        heard = wins[i + 1]['w'] if i + 1 < len(wins) else ''
        fds.append(dict(e=B['e'], at=round(t0, 2), s_ms=ms, heard=heard)); print(f"  mục {B['e']} tại {t0:.2f}s: âm s liền {ms:.0f} ms, máy nghe '{heard}'")
        if ms < 80: flag('FOODS', f"mục {B['e']} tại {t0:.2f}s: thiếu âm s cuối ({ms:.0f} ms)")
REP['foods'] = fds
# (7) TIẾNG BỤP/CLICK: đột biến mẫu cao tần ở giọng (cụm nối 10 ms phải êm)
print('(7) CLICK')
hp = ss2.sosfilt(ss2.butter(4, 3000, 'hp', fs=48000, output='sos'), xf)
d = np.abs(np.diff(hp)); loc = ss2.medfilt(np.convolve(d, np.ones(480) / 480, 'same')[::48], 21)
n_ = len(d) // 48; loc = loc[:n_]; dd = d[:n_ * 48].reshape(n_, 48).max(1); spk = np.where(dd > 12 * (loc + 1e-4))[0]
REP['clicks'] = [round(i / 1000, 3) for i in spk[:50]]; print(f'  số điểm nghi bụp: {len(spk)}', REP['clicks'][:10])
if len(spk) > 0: flag('CLICK', f'{len(spk)} điểm nghi tiếng bụp tại {REP["clicks"][:8]}')

# kỹ thuật
r = subprocess.run(['ffmpeg', '-nostdin', '-i', FINAL, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
REP['lufs'] = float(r[r.rfind('I:'):].split()[1])
bd = subprocess.run(['ffmpeg', '-nostdin', '-i', FINAL, '-vf', 'blackdetect=d=0.1:pix_th=0.08', '-an', '-f', 'null', '-'], capture_output=True, text=True).stderr
REP['black'] = re.findall(r'black_start:([\d.]+) black_end:([\d.]+)', bd)
print('  LUFS', REP['lufs'], 'màn đen', REP['black'])
REP['fail'] = FAIL
json.dump(REP, open(f'{OUTD}/REPORT/qc_data_v4/qc_fix_v7.json', 'w'), ensure_ascii=False, indent=1)
print('\nKẾT QUẢ:', 'ĐẠT – không còn lỗi nào thuộc 5 nhóm' if not FAIL else f'{len(FAIL)} LỖI'); [print(' ', f) for f in FAIL]
