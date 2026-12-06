"""Mô hình hoá logo ngôi sao (4 cánh lõm): a(x,y) = a0 · mép_mềm(1 − (|dx/r|^p + |dy/r|^p)), màu phủ K.
Khớp tham số từ đoạn tĩnh 762–2095 (chỉ dùng điểm ảnh có |K−C| đủ lớn)."""
import numpy as np, cv2
from scipy.optimize import least_squares
O = np.load('/home/user/nguquynh_tap1/work/star/O_g.npy', mmap_mode='r'); C = np.load('/home/user/nguquynh_tap1/work/star/C_g.npy', mmap_mode='r')
y0, y1, x0, x1 = 200, 380, 260, 460
fr = range(762, 2095, 4)
Os = np.array([O[i][y0:y1, x0:x1] for i in fr], np.float32); Cs = np.array([C[i][y0:y1, x0:x1] for i in fr], np.float32)
yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
def shape(cx, cy, r, p, w):
    d = (np.abs(xx - cx) / r) ** p + (np.abs(yy - cy) / r) ** p
    return np.clip((1 - d) / w + 0.5, 0, 1)
def resid(q):
    cx, cy, r, p, w, a0, K = q
    a = a0 * shape(cx, cy, r, p, w)
    pred = Cs + a * (K - Cs)
    return ((pred - Os)[:, ::2, ::2]).ravel()
q0 = [358, 287, 40, 0.6, 0.15, 0.25, 230]
sol = least_squares(resid, q0, bounds=([330, 260, 20, 0.3, 0.02, 0.05, 150], [390, 320, 80, 1.2, 0.6, 0.6, 255]), loss='soft_l1', f_scale=6)
print('tham số', np.round(sol.x, 3), 'cost', round(sol.cost, 1))
np.save('/home/user/nguquynh_tap1/work/star/model.npy', sol.x)
cx, cy, r, p, w, a0, K = sol.x
# kiểm tra: phần dư trước/sau
a = a0 * shape(cx, cy, r, p, w); rec = (Os - a * K) / (1 - a)
print('|O-C| TB vùng sao', np.abs(Os - Cs)[:, a > 0.05].mean().round(2), ' |khôi phục-C|', np.abs(rec - Cs)[:, a > 0.05].mean().round(2))
