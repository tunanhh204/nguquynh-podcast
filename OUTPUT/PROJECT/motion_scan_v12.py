# Đo chuyển động toàn khung giữa 2 khung liên tiếp (tỉ lệ zoom, dịch, xoay) bằng ORB + similarity RANSAC trên 640x360.
import subprocess, numpy as np, cv2, sys
src = sys.argv[1]; out = sys.argv[2]; W, H = 640, 360
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'scale={W}:{H},format=gray', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
orb = cv2.ORB_create(1500); bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
prev = None; R = []; mad = []
while True:
    b = p.stdout.read(W * H)
    if len(b) < W * H: break
    f = np.frombuffer(b, np.uint8).reshape(H, W)
    if prev is None: R.append([1, 0, 0, 0, 0]); mad.append(0)
    else:
        mad.append(float(np.mean(cv2.absdiff(f, prev))))
        k1, d1 = orb.detectAndCompute(prev, None); k2, d2 = orb.detectAndCompute(f, None)
        res = [np.nan] * 5
        if d1 is not None and d2 is not None and len(k1) > 30 and len(k2) > 30:
            m = bf.match(d1, d2)
            if len(m) > 30:
                a = np.float32([k1[x.queryIdx].pt for x in m]); c = np.float32([k2[x.trainIdx].pt for x in m])
                M, inl = cv2.estimateAffinePartial2D(a, c, method=cv2.RANSAC, ransacReprojThreshold=2.0)
                if M is not None and inl.sum() > 25:
                    s = np.hypot(M[0, 0], M[1, 0]); res = [s, M[0, 2], M[1, 2], np.degrees(np.arctan2(M[1, 0], M[0, 0])), int(inl.sum())]
        R.append(res)
    prev = f
R = np.array(R, float); np.savez(out, R=R, mad=np.array(mad)); print('ok', R.shape)
