"""Hình v12: lấy final_demo (1080p), khử logo ngôi sao bằng TRỪ NGƯỢC lớp phủ: C = (O − 255·a)/(1 − a),
a = mô hình sao (vị trí geom2: dò lại bằng NCC thông cao + Viterbi; mức phủ keff theo khung để xử lý fade; viền mảnh vá inpaint),
a = mô hình sao 4 cánh (độ đục ~0,29) đặt đúng vị trí/cỡ từng khung (work/star/geom.npy).
Khung không có sao (intro, outro, cảnh dẫn chứng không logo) giữ nguyên. Đầu ra: ASSETS/processed/v12/video_1080p.mp4 (chưa tiếng)."""
import subprocess, glob, os, sys, numpy as np
O_ = '/home/user/nguquynh_tap1/OUTPUT'; WS = '/home/user/nguquynh_tap1/work/star'; OUTD = f'{O_}/ASSETS/processed/v12'; os.makedirs(OUTD, exist_ok=True)
_, _, _, p, w, a0, K = np.load(f'{WS}/model.npy'); geom = np.load(f'{WS}/geom_final.npy'); keff = np.load(f'{WS}/keff_final.npy'); FILL = set(np.load(f'{WS}/fill_frames.npy').tolist()); import cv2
X0, Y0 = 1440, 640; W, H = 1920, 1080
# Nắn êm 3 điểm nối clip bị giật to/nhỏ (2:10, 3:10, 4:10) – kế hoạch từ join_fix_v12.py
import json as _json
JF = _json.load(open('/home/user/nguquynh_tap1/work/joinfix.json')); _C = np.array([W / 2, H / 2])
def _mat(sc, th, tx, ty):
    R = sc * np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]]); return np.hstack([R, (_C - R @ _C + [tx, ty])[:, None]])
def _inv(sc, th, tx, ty):
    Ri = (1 / sc) * np.array([[np.cos(-th), -np.sin(-th)], [np.sin(-th), np.cos(-th)]]); t = -Ri @ np.array([tx, ty]); return [1 / sc, -th, t[0], t[1]]
def joinfix(i):
    for P in JF:
        J, N = P['J'], P['N']
        if P['side'] == 'after' and J <= i < J + N: q, w = _inv(*P['jump']), 0.5 * (1 + np.cos(np.pi * (i - J) / N))
        elif P['side'] == 'before' and J - N <= i < J: q, w = P['jump'], 0.5 * (1 - np.cos(np.pi * (i - (J - N) + 1) / N))
        else: continue
        sc = 1 + (q[0] - 1) * w; th = q[1] * w; tx = q[2] * w; ty = q[3] * w
        while True:   # không để lộ mép: góc khung ra phải lấy từ trong ảnh nguồn
            M = _mat(sc, th, tx, ty); Mi = cv2.invertAffineTransform(M)
            cn = Mi @ np.array([[0, 0, 1], [W, 0, 1], [0, H, 1], [W, H, 1]], float).T
            if cn[0].min() >= 0 and cn[0].max() <= W and cn[1].min() >= 0 and cn[1].max() <= H: return M
            sc *= 1.002
    return None
out = sys.argv[1] if len(sys.argv) > 1 else f'{OUTD}/video_1080p_v13.mp4'
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', glob.glob('/mnt/user-data/uploads/*/final_demo.mp4')[0], '-vf', 'scale=1920:1080:flags=lanczos,format=rgb24',
                        '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                        '-c:v', 'libx264', '-preset', 'slow', '-crf', '24', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-g', '60', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
I_IN, I_OUT = 300, 8684                                   # intro mới: khung 0-299; outro mới: từ khung 8684
def _rd(p):
    d = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', p, '-vf', 'scale=1920:1080:flags=lanczos,format=rgb24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    fr = []
    while True:
        b = d.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        fr.append(b)
    d.wait(); return fr
NEW_IN = _rd(f'{OUTD}/../../intro_outro/intro_v2.mp4'); NEW_OUT = _rd(f'{OUTD}/../../intro_outro/outro_v2.mp4')
print('intro', len(NEW_IN), 'outro', len(NEW_OUT), flush=True)
i = 0
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    if i < I_IN: enc.stdin.write(NEW_IN[min(i, len(NEW_IN) - 1)]); i += 1; continue
    if i >= I_OUT: enc.stdin.write(NEW_OUT[min(i - I_OUT, len(NEW_OUT) - 1)]); i += 1; continue   # outro mới 357 khung: giữ khung cuối 3 khung
    f = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    g = geom[i] if i < len(geom) else [np.nan] * 3
    if not np.isnan(g[0]):
        cx, cy, r = g; R = int(r * 1.15) + 8
        ya, yb, xa, xb = int(Y0 + cy - R), int(Y0 + cy + R), int(X0 + cx - R), int(X0 + cx + R)
        yy, xx = np.mgrid[ya:yb, xa:xb].astype(np.float32)
        d = (np.abs(xx - X0 - cx) / r) ** p + (np.abs(yy - Y0 - cy) / r) ** p
        a = (a0 * np.clip((1 - d) / w + 0.5, 0, 1))[..., None]
        f = f.copy(); patch = f[ya:yb, xa:xb].astype(np.float32)
        if i in FILL:  # khung chuyển cảnh nhoè: vá toàn bộ vùng sao
            m = cv2.dilate((a[..., 0] > 0.01).astype(np.uint8), np.ones((7, 7), np.uint8))
            f[ya:yb, xa:xb] = cv2.inpaint(np.ascontiguousarray(f[ya:yb, xa:xb]), m, 6, cv2.INPAINT_TELEA)
            enc.stdin.write(f.tobytes()); i += 1; continue
        k = keff[i]; rec = np.clip((patch - k * a) / (1 - a), 0, 255).round().astype(np.uint8)
        band = cv2.dilate(((a[..., 0] > 0.005) & (a[..., 0] < a0 - 0.005)).astype(np.uint8), np.ones((5, 5), np.uint8))
        f[ya:yb, xa:xb] = cv2.inpaint(np.ascontiguousarray(rec), band, 3, cv2.INPAINT_TELEA)
    M = joinfix(i)
    if M is not None: f = cv2.warpAffine(np.ascontiguousarray(f), M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    enc.stdin.write(f.tobytes()); i += 1
enc.stdin.close(); enc.wait(); print('OK', i, out)
