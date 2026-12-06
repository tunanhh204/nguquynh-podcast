"""Quét logo ngôi sao Gemini (góc phải dưới) ở MỌI khung.
Mẫu ngôi sao = trung bình (final_demo − bản sạch) quanh tâm (1785, 926) -> lọc thông cao; điểm mỗi khung = tương quan với mẫu.
Đối chứng dương: final_demo (có ngôi sao). Dùng: star_scan.py <video_kiểm> [<video_có_sao>]"""
import subprocess, sys, glob, numpy as np, cv2
X, Y, R = 1785, 926, 60
def crops(p):
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', p, '-vf', f'scale=1920:1080,crop={2*R}:{2*R}:{X-R}:{Y-R},format=gray', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    out = []
    while True:
        b = pr.stdout.read(4 * R * R)
        if len(b) < 4 * R * R: break
        out.append(np.frombuffer(b, np.uint8).reshape(2 * R, 2 * R).astype(np.float32))
    return np.array(out)
hp = lambda c: c - cv2.GaussianBlur(c, (0, 0), 5)
T = crops(sys.argv[1]); Dm = crops(sys.argv[2] if len(sys.argv) > 2 else glob.glob('/mnt/user-data/uploads/*/final_demo.mp4')[0])
n = min(len(T), len(Dm)); diff = Dm[:n] - T[:n]
mask = np.zeros(n, bool); mask[300:8684] = True                                   # phần 9 clip (intro/outro không có sao)
tpl = hp(np.median(diff[mask], 0)); tpl -= tpl.mean(); tpl /= np.linalg.norm(tpl) + 1e-9
cv2.imwrite('/tmp/claude-0/s/237404319638/scratchpad/x9/star_tpl.png', np.clip(128 + 8 * tpl / np.abs(tpl).max() * 16, 0, 255).astype(np.uint8))
def score(C):
    h = np.array([hp(c) for c in C]); h -= h.mean((1, 2), keepdims=True)
    return (h * tpl).sum((1, 2)) / (np.linalg.norm(h, axis=(1, 2)) + 1e-9)
st, sd = score(T), score(Dm)
print('đối chứng có sao (final_demo, phần clip): p10 %.3f p50 %.3f' % (np.percentile(sd[mask], 10), np.median(sd[mask])))
print('video kiểm tra: p50 %.3f p99 %.3f max %.3f' % (np.median(st), np.percentile(st, 99), st.max()))
thr = 0.5 * np.percentile(sd[mask], 10)
bad = np.where(st > thr)[0]; print('ngưỡng', round(thr, 3), '-> khung nghi còn sao:', len(bad))
if len(bad):
    runs = np.split(bad, np.where(np.diff(bad) > 1)[0] + 1)
    for r in runs[:40]: print(f'  {r[0]/30:7.2f}s – {r[-1]/30:7.2f}s  ({len(r)} khung) max {st[r].max():.3f}')
np.save('/tmp/claude-0/s/237404319638/scratchpad/x9/star_scores.npy', np.stack([st[:n], sd[:n]]))
