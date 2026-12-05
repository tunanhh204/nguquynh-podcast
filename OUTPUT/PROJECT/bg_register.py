"""Đo hình học PHÔNG (kệ, logo, bàn) của mọi clip cảnh rộng/cận bằng điểm đặc trưng ORB + RANSAC (biến đổi đồng dạng):
  (1) so với clip tham chiếu -> hệ số phóng/dịch để mọi cảnh rộng có phông TRÙNG NHAU khi cắt;
  (2) trong từng clip theo thời gian -> phát hiện camera AI tự zoom/trôi giữa cảnh.
Mặt người bị che khỏi phép đo (chỉ dùng phông)."""
import cv2, json, numpy as np, subprocess, sys
ROOT = '/home/user/nguquynh_tap1'; T = json.load(open(sys.argv[1])); OUT = sys.argv[2]
FW = json.load(open(f'{ROOT}/work/faces_wide_full.json')); FW['video1'] = json.load(open(f'{ROOT}/work/v4_inputs/video1_faces.json'))
def src(c): return f'{ROOT}/work/v4_inputs/video1.mp4' if c == 'video1' else f'{ROOT}/source_clips/{c}.mp4'
def frame(c, t):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', src(c), '-frames:v', '1', '-vf', 'scale=1920:1080', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True)
    return np.frombuffer(p.stdout, np.uint8).reshape(1080, 1920)
orb = cv2.ORB_create(6000); bf = cv2.BFMatcher(cv2.NORM_HAMMING)
def mask_for(c):
    m = np.full((1080, 1920), 255, np.uint8)
    if c in FW:
        for k in ('L', 'R'):
            x, y, w, h = FW[c][k]; cv2.rectangle(m, (int(x - 1.6 * w), int(y - 0.8 * h)), (int(x + 2.6 * w), 1080), 0, -1)   # người + thân
    return m
def sim(a, ma, b, mb):
    ka, da = orb.detectAndCompute(a, ma); kb, db = orb.detectAndCompute(b, mb)
    if da is None or db is None: return None
    mt = [m for m, n in bf.knnMatch(da, db, k=2) if m.distance < 0.75 * n.distance]
    if len(mt) < 30: return None
    pa = np.float32([ka[m.queryIdx].pt for m in mt]); pb = np.float32([kb[m.trainIdx].pt for m in mt])
    M, inl = cv2.estimateAffinePartial2D(pa, pb, method=cv2.RANSAC, ransacReprojThreshold=3)
    if M is None: return None
    s = float(np.hypot(M[0, 0], M[1, 0])); return dict(s=s, tx=float(M[0, 2]), ty=float(M[1, 2]), inl=int(inl.sum()))
segs = [S for S in T['segments'] if S['framing']['kind'] != 'BROLL']
REF = 'vd8'; refim = frame(REF, 3.0); refm = mask_for(REF)
res = {}
for S in segs:
    c = S['c']; a0, a1 = S['pieces'][0][0], S['pieces'][-1][1]
    mid = frame(c, (a0 + a1) / 2); mm = mask_for(c)
    toref = sim(mid, mm, refim, refm) if S['framing']['kind'] == 'W' else None
    first = frame(c, a0 + 0.05); drift = []
    for t in np.arange(a0 + 0.5, a1, 0.5):
        r = sim(frame(c, t), mm, first, mm); drift.append([round(float(t), 2)] + ([round(r['s'], 4), round(r['tx'], 1), round(r['ty'], 1)] if r else [None, None, None]))
    sv = [d[1] for d in drift if d[1]]
    res[f"{S['e']}|{c}"] = dict(c=c, kind=S['framing']['kind'], toref=toref, drift=drift,
                               zoom_range=round(max(sv) / min(sv) - 1, 4) if sv else None)
    print(S['e'], c, S['framing']['kind'], 'so với vd8:', None if not toref else {k: round(v, 3) for k, v in toref.items()},
          ' zoom trong cảnh %.1f%%' % (100 * res[f"{S['e']}|{c}"]['zoom_range']) if sv else '', flush=True)
json.dump(res, open(OUT, 'w'), indent=1)
