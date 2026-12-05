"""Quét cỡ nhân vật theo thời gian trên video đã xuất (YuNet, 6 khung/giây): cảnh rộng = khoảng cách 2 mặt, cảnh cận = cỡ mặt.
Báo: (a) nhảy cỡ ở chỗ cắt giữa 2 cảnh cùng loại, (b) cỡ thay đổi trong một cảnh (camera AI tự zoom)."""
import cv2, json, sys, numpy as np, subprocess
V, TL, HL, OUT = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
T = json.load(open(TL)); fc = cv2.FaceDetectorYN.create('/home/user/models/face_detection_yunet_2023mar.onnx', '', (960, 540), 0.75, 0.3, 50)
cap = cv2.VideoCapture(V); fps = cap.get(cv2.CAP_PROP_FPS); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); step = 4
res = []
fi = 0
while True:
    if fi % step:
        if not cap.grab(): break
        fi += 1; continue
    ok, im = cap.read()
    if not ok: break
    _, F = fc.detect(cv2.resize(im, (960, 540))); F = [] if F is None else [f[:4] for f in F]
    res.append(dict(t=fi / fps, f=[[int(v * 2) for v in b] for b in F])); fi += 1
json.dump(res, open(OUT, 'w'))
print('frames', len(res))
