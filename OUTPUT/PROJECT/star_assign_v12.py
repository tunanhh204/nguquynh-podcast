"""Gán hình học logo cho từng khung: chọn trong các cụm vị trí/cỡ đáng tin (điểm khớp > 0,8, r > 35) cái nào khử sao tốt nhất
(|khôi phục − C| giảm nhiều nhất so với |O − C|); không cụm nào giảm rõ -> khung không có sao. Làm mượt bằng trung vị trượt."""
import numpy as np
W = '/home/user/nguquynh_tap1/work/star'
O = np.load(f'{W}/O_g.npy', mmap_mode='r'); C = np.load(f'{W}/C_g.npy', mmap_mode='r')
t = np.load(f'{W}/track_raw.npy'); cx0, cy0, r0, p, w, a0, K = np.load(f'{W}/model.npy')
good = t[(t[:, 3] > 0.8) & (t[:, 2] > 35)]
G = []
for g in good[:, :3]:
    if not any(np.abs(g[0] - h[0]) < 4 and np.abs(g[1] - h[1]) < 4 and abs(g[2] - h[2]) < 3 for h in G): G.append(g)
# gộp cụm gần nhau thành trung vị
G = np.array(G); print('số cụm thô', len(G))
yy, xx = np.mgrid[0:440, 0:480].astype(np.float32)
def amap(cx, cy, r):
    d = (np.abs(xx - cx) / r) ** p + (np.abs(yy - cy) / r) ** p; return a0 * np.clip((1 - d) / w + 0.5, 0, 1)
AM = [amap(*g) for g in G]
n = len(O); choice = np.full(n, -1); gain = np.zeros(n)
for i in range(300, 8684):
    o = O[i].astype(np.float32); c = C[i].astype(np.float32)
    best, bg = -1, 0.0
    for k, a in enumerate(AM):
        m = a > 0.02
        e0 = np.abs(o - c)[m].mean(); e1 = np.abs((o - a * K) / (1 - a) - c)[m].mean()
        g = (e0 - e1) / (e0 + 1e-3)
        if g > bg: best, bg = k, g
    choice[i] = best if bg > 0.25 else -1; gain[i] = bg
# trung vị trượt 9 khung trên nhãn (mode)
sm = choice.copy()
for i in range(300, 8684):
    win = choice[max(300, i - 4):min(8684, i + 5)]; v, c = np.unique(win, return_counts=True); sm[i] = v[np.argmax(c)]
np.savez(f'{W}/assign.npz', G=G, choice=sm, gain=gain)
runs = np.split(np.arange(300, 8684), np.where(np.diff(sm[300:8684]) != 0)[0] + 1)
print('đoạn:', len(runs))
for r in runs: print(f'{r[0]:5d}-{r[-1]:5d} ({len(r):4d}) cụm {sm[r[0]]:3d} {np.round(G[sm[r[0]]],1) if sm[r[0]]>=0 else "không sao"} gain TB {gain[r].mean():.2f}')
