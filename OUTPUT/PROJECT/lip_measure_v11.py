"""Đo khẩu hình từng khung (30 fps) của video: độ mở miệng Bách/Lan (MediaPipe Face Landmarker).
Nhận diện người: áo dưới cằm đỏ -> Bách, trắng -> Lan. Đầu ra: work/lipsync/lips.npz (mouth_b, mouth_l, nface)."""
import sys, subprocess, numpy as np, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
VID = sys.argv[1]; OUT = sys.argv[2]
W, H = 960, 540
lm = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=BaseOptions(model_asset_path='/tmp/claude-0/s/237404319638/scratchpad/models/face_landmarker.task'),
    running_mode=vision.RunningMode.VIDEO, num_faces=2, min_face_detection_confidence=0.4, min_tracking_confidence=0.4))
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', VID, '-vf', f'fps=30,scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
mb, ml, nf, xs = [], [], [], []
i = 0
while True:
    buf = p.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    img = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    r = lm.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=img), int(i * 1000 / 30))
    b = l = np.nan
    for f in r.face_landmarks:
        P = np.array([[q.x * W, q.y * H] for q in f])
        fh = np.linalg.norm(P[10] - P[152]) + 1e-6
        op = (np.linalg.norm(P[13] - P[14]) + 0.5 * np.linalg.norm(P[81] - P[178]) + 0.5 * np.linalg.norm(P[311] - P[402])) / 2 / fh
        cx, cy = P[152]; w = abs(P[454][0] - P[234][0])
        y0, y1 = int(min(H - 1, cy + 0.35 * fh)), int(min(H, cy + 0.9 * fh)); x0, x1 = int(max(0, cx - w / 2)), int(min(W, cx + w / 2))
        reg = img[y0:y1, x0:x1].reshape(-1, 3).astype(float) if y1 > y0 and x1 > x0 else np.zeros((1, 3))
        red = np.mean((reg[:, 0] > 120) & (reg[:, 0] > reg[:, 1] * 1.6) & (reg[:, 0] > reg[:, 2] * 1.6)) if len(reg) else 0
        if red > 0.25: b = op
        else: l = op
    mb.append(b); ml.append(l); nf.append(len(r.face_landmarks)); i += 1
    if i % 1000 == 0: print(i, flush=True)
np.savez(OUT, mouth_b=np.array(mb), mouth_l=np.array(ml), nface=np.array(nf))
print('OK', i)
