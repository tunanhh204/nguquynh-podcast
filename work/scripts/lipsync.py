"""Đo đồng bộ khẩu hình: tương quan chuyển động vùng miệng (người nói & người nghe) với đường bao âm thanh.
Dùng: python3 lipsync.py clip:speaker[:layout] ...   (speaker = B|L ; layout = two|solo)
Ghi work/lipsync.json. Không sửa file gốc.
"""
import cv2, numpy as np, wave, json, sys, os
R = '/home/user/nguquynh_tap1'
fc = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
out = json.load(open(f'{R}/work/lipsync.json')) if os.path.exists(f'{R}/work/lipsync.json') else {}

def faces_of(frames):
    boxes = []
    for f in frames:
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        for (x, y, w, h) in fc.detectMultiScale(g, 1.1, 5, minSize=(40, 40)):
            boxes.append((x, y, w, h))
    return boxes

def cluster(boxes, W):
    left = [b for b in boxes if b[0] + b[2] / 2 < W / 2]; right = [b for b in boxes if b[0] + b[2] / 2 >= W / 2]
    med = lambda bs: tuple(int(np.median([b[i] for b in bs])) for i in range(4)) if len(bs) >= 3 else None
    return med(left), med(right)

def mouth_roi(b):
    x, y, w, h = b
    return (x + int(0.2 * w), y + int(0.62 * h), int(0.6 * w), int(0.38 * h))

for arg in sys.argv[1:]:
    clip, spk, *lay = arg.split(':'); lay = lay[0] if lay else 'two'
    cap = cv2.VideoCapture(f'{R}/source_clips/{clip}.mp4'); frames = []
    while True:
        ok, f = cap.read()
        if not ok: break
        frames.append(cv2.resize(f, (960, 540)))
    W = 960; n = len(frames)
    boxes = faces_of(frames[::6])
    L, Rt = cluster(boxes, W)
    if lay == 'solo':
        allb = boxes
        big = tuple(int(np.median([b[i] for b in allb])) for i in range(4)) if len(allb) >= 3 else None
        rois = {'speaker': big}
    else:
        rois = {'speaker': L if spk == 'B' else Rt, 'listener': Rt if spk == 'B' else L}
    with wave.open(f'{R}/work/analysis/{clip}/audio16k.wav') as wf:
        a = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(float) / 32768
    hop = 16000 / 24
    env = np.array([np.sqrt(np.mean(a[int(i * hop):int((i + 1) * hop)] ** 2) + 1e-12) for i in range(n)])
    env = np.log10(env + 1e-4)
    res = {'frames': n, 'layout': lay, 'speaker': spk}
    for who, b in rois.items():
        if b is None: res[who] = 'không dò được mặt'; continue
        x, y, w, h = mouth_roi(b)
        m = [0.0]
        prev = cv2.cvtColor(frames[0][y:y + h, x:x + w], cv2.COLOR_BGR2GRAY).astype(float)
        for f in frames[1:]:
            g = cv2.cvtColor(f[y:y + h, x:x + w], cv2.COLOR_BGR2GRAY).astype(float)
            m.append(np.mean(np.abs(g - prev))); prev = g
        m = np.array(m)
        def corr(lag):
            if lag >= 0: u, v = m[lag:], env[:n - lag]
            else: u, v = m[:n + lag], env[-lag:]
            return float(np.corrcoef(u, v)[0, 1])
        lags = {lag: corr(lag) for lag in range(-8, 9)}
        best = max(lags, key=lags.get)
        res[who] = dict(face_box=[int(v) for v in b], best_lag_frames=best, r_best=round(lags[best], 3),
                        r_zero=round(lags[0], 3), mouth_motion_mean=round(float(m.mean()), 2))
    out[clip] = res
    print(clip, json.dumps(res, ensure_ascii=False))
json.dump(out, open(f'{R}/work/lipsync.json', 'w'), ensure_ascii=False, indent=1)
