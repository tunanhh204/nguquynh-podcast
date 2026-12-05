"""Đo khẩu hình v11b: khung 1920x1080, nhận diện cả khung + từng nửa trái/phải (bắt mặt nhỏ ở cảnh rộng).
Dùng: lip_measure_v11b.py <video> <out.npz> <khung_đầu> <khung_cuối>"""
import sys, subprocess, numpy as np, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
VID, OUT, A, B = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
W, H = 1920, 1080
mk = lambda: vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=BaseOptions(model_asset_path='/tmp/claude-0/s/237404319638/scratchpad/models/face_landmarker.task'),
    running_mode=vision.RunningMode.IMAGE, num_faces=2, min_face_detection_confidence=0.3, min_face_presence_confidence=0.3))
lm = mk()
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', VID, '-vf', f'fps=30,trim=start_frame={A}:end_frame={B},scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
def faces(img, x0):
    h, w = img.shape[:2]
    r = lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(img)))
    return [np.array([[q.x * w + x0, q.y * h] for q in f]) for f in r.face_landmarks]
mb, ml, fb, fl = [], [], [], []
while True:
    buf = p.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    img = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    F = faces(img, 0)
    if len(F) < 2:
        for x0 in (0, W // 2):
            for P in faces(img[:, x0:x0 + W // 2], x0):
                if all(np.linalg.norm(P[1] - Q[1]) > 40 for Q in F): F.append(P)
    b = l = np.nan; sb = sl = 0.0
    for P in F:
        fh = np.linalg.norm(P[10] - P[152]) + 1e-6
        op = (np.linalg.norm(P[13] - P[14]) + 0.5 * np.linalg.norm(P[81] - P[178]) + 0.5 * np.linalg.norm(P[311] - P[402])) / 2 / fh
        cx, cy = P[152]; w = abs(P[454][0] - P[234][0])
        y0, y1 = int(min(H - 1, cy + 0.35 * fh)), int(min(H, cy + 0.9 * fh)); x0, x1 = int(max(0, cx - w / 2)), int(min(W, cx + w / 2))
        reg = img[y0:y1, x0:x1].reshape(-1, 3).astype(float)
        red = float(np.mean((reg[:, 0] > 120) & (reg[:, 0] > reg[:, 1] * 1.6) & (reg[:, 0] > reg[:, 2] * 1.6))) if len(reg) else 0
        if red > 0.25:
            if fh > sb: b, sb = op, fh
        elif fh > sl: l, sl = op, fh
    mb.append(b); ml.append(l); fb.append(sb); fl.append(sl)
np.savez(OUT, mouth_b=np.array(mb), mouth_l=np.array(ml), face_b=np.array(fb), face_l=np.array(fl))
print('OK', len(mb))
