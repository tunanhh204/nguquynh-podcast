"""Ước lượng lớp phủ logo ngôi sao: O = C·(1−a) + K·a (mỗi điểm ảnh, mỗi kênh màu).
O = final_demo (có sao), C = bản 9 clip đã xử lý (dùng ở vùng ngoài viền sót). Hồi quy từng điểm ảnh qua ~330 khung.
Đầu ra: work/star/alpha.npz (a: HxW, K: HxWx3) cho vùng 160x160 quanh tâm (1785, 926) ở khung 1920x1080."""
import subprocess, glob, os, numpy as np
X, Y, R = 1785, 926, 80
os.makedirs('/home/user/nguquynh_tap1/work/star', exist_ok=True)
def patches(p):
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', p, '-vf', f"select='between(n\\,300\\,8683)*not(mod(n\\,25))',scale=1920:1080,crop={2*R}:{2*R}:{X-R}:{Y-R}",
                           '-vsync', '0', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    b = pr.stdout.read(); return np.frombuffer(b, np.uint8).reshape(-1, 2 * R, 2 * R, 3).astype(np.float32)
O = patches(glob.glob('/mnt/user-data/uploads/*/final_demo.mp4')[0])
C = patches('/home/user/nguquynh_tap1/OUTPUT/ASSETS/processed/v11/video_9clip_1080p.mp4')
n = min(len(O), len(C)); O, C = O[:n], C[:n]; print('khung', n)
# hồi quy O = s·C + b  -> s = 1−a, b = K·a  (gộp 3 kênh chung a)
Cm, Om = C.mean(0), O.mean(0)
cov = ((C - Cm) * (O - Om)).sum((0, 3)); var = ((C - Cm) ** 2).sum((0, 3))
s = cov / (var + 1e-6); a = np.clip(1 - s, 0, 1)
K = np.where(a[..., None] > 0.02, (Om - s[..., None] * Cm) / (a[..., None] + 1e-6), 255)
np.savez('/home/user/nguquynh_tap1/work/star/alpha.npz', a=a, K=K, X=X, Y=Y, R=R)
print('a max', a.max().round(3), 'a>0.05 điểm', int((a > 0.05).sum()), 'K tại a lớn', K[a > 0.2].mean(0).round(1) if (a > 0.2).any() else None)
import cv2; cv2.imwrite('/tmp/claude-0/s/237404319638/scratchpad/x9/alpha.png', cv2.resize((a / max(a.max(), 1e-3) * 255).astype(np.uint8), (480, 480), interpolation=cv2.INTER_NEAREST))
