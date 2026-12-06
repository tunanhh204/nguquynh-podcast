"""Tinh chỉnh dưới điểm ảnh (cx, cy, r) logo từng khung quanh cụm đã gán (Nelder–Mead, sai số L1 sau khử so với bản sạch),
rồi làm mượt theo thời gian trong mỗi đoạn liên tục. Đầu ra: work/star/geom.npy (n×3, NaN = không có sao)."""
import numpy as np
from scipy.optimize import minimize
from scipy.signal import savgol_filter
W = '/home/user/nguquynh_tap1/work/star'
O = np.load(f'{W}/O_g.npy', mmap_mode='r'); C = np.load(f'{W}/C_g.npy', mmap_mode='r')
_, _, _, p, w, a0, K = np.load(f'{W}/model.npy'); A = np.load(f'{W}/assign.npz'); G, ch = A['G'], A['choice']
n = len(O); geom = np.full((n, 3), np.nan)
def cost(q, o, c, y0, x0):
    cx, cy, r = q; h, wd = o.shape
    yy, xx = np.mgrid[y0:y0 + h, x0:x0 + wd].astype(np.float32)
    d = (np.abs(xx - cx) / r) ** p + (np.abs(yy - cy) / r) ** p; a = a0 * np.clip((1 - d) / w + 0.5, 0, 1)
    return float(np.abs((o - a * K) / (1 - a) - c).mean())
prev = None
for i in range(300, 8684):
    k = ch[i]
    if k < 0: prev = None; continue
    g0 = G[k] if prev is None or np.abs(prev - G[k]).max() > 6 else prev
    R = int(g0[2] * 1.3); y0, x0 = int(max(0, g0[1] - R)), int(max(0, g0[0] - R))
    o = O[i][y0:int(g0[1] + R), x0:int(g0[0] + R)].astype(np.float32); c = C[i][y0:int(g0[1] + R), x0:int(g0[0] + R)].astype(np.float32)
    res = minimize(cost, g0, args=(o, c, y0, x0), method='Nelder-Mead', options=dict(xatol=0.05, fatol=0.01, maxiter=120, initial_simplex=[g0, g0 + [2, 0, 0], g0 + [0, 2, 0], g0 + [0, 0, 2]]))
    geom[i] = res.x if np.abs(res.x - g0).max() < 8 else g0; prev = geom[i]
# làm mượt trong từng đoạn liên tục
ok = ~np.isnan(geom[:, 0]); idx = np.where(ok)[0]
jump = np.zeros(len(idx), bool); jump[1:] = (np.diff(idx) > 1) | (np.abs(np.diff(geom[idx], axis=0)).max(1) > 3)   # cắt đoạn ở chỗ hở và chỗ nhảy cảnh
for run in np.split(idx, np.where(jump)[0]):
    if len(run) < 3: continue
    seg = geom[run]
    if np.ptp(seg[:, 0]) < 1.5 and np.ptp(seg[:, 1]) < 1.5: geom[run] = np.median(seg, 0)          # cảnh tĩnh: hằng số
    else:
        wl = min(len(run) - (1 - len(run) % 2), 15)
        if wl >= 5: geom[run] = savgol_filter(seg, wl, 2, axis=0)
np.save(f'{W}/geom.npy', geom); print('khung có sao', int(ok.sum()))
