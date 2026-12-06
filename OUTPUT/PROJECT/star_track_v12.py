"""Dò vị trí/cỡ logo ngôi sao từng khung (vùng góc phải dưới 480x440 tại (1440,640) khung 1080p).
A_ước = (O − C)/(255 − C) rồi so mẫu với hình sao mô hình ở nhiều cỡ; làm mượt theo thời gian trong từng cảnh."""
import numpy as np, cv2
W = '/home/user/nguquynh_tap1/work/star'
O = np.load(f'{W}/O_g.npy', mmap_mode='r'); C = np.load(f'{W}/C_g.npy', mmap_mode='r'); n = len(O)
cx0, cy0, r0, p, w, a0, K = np.load(f'{W}/model.npy')
def tmpl(r, ds=2):
    R = int(np.ceil(r * 1.1)); yy, xx = np.mgrid[-R:R + 1, -R:R + 1].astype(np.float32)
    d = (np.abs(xx) / r) ** p + (np.abs(yy) / r) ** p; t = np.clip((1 - d) / w + 0.5, 0, 1)
    t = cv2.resize(t, None, fx=1 / ds, fy=1 / ds, interpolation=cv2.INTER_AREA); return (t - t.mean()).astype(np.float32), R
RS = np.arange(24, 96, 1.5); T = [tmpl(r) for r in RS]
out = np.full((n, 4), np.nan)
for i in range(300, 8684):
    o = O[i].astype(np.float32); c = C[i].astype(np.float32); den = 255 - c
    A = np.where(den > 30, (o - c) / np.maximum(den, 1), 0).astype(np.float32)
    A = cv2.resize(A, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
    best = (-1, 0, 0, 0)
    for r, (t, R) in zip(RS, T):
        if t.shape[0] >= A.shape[0] or t.shape[1] >= A.shape[1]: continue
        m = cv2.matchTemplate(A, t, cv2.TM_CCOEFF_NORMED); _, v, _, loc = cv2.minMaxLoc(m)
        if v > best[0]: best = (v, loc[0] * 2 + R, loc[1] * 2 + R, r)
    out[i] = [best[1], best[2], best[3], best[0]]
np.save(f'{W}/track_raw.npy', out); print('xong')
