# Đo biến đổi khung (similarity) tại 3 điểm nối clip bị giật to/nhỏ, lập kế hoạch "nắn êm" ±N khung -> work/joinfix.json
import subprocess, numpy as np, cv2, json, glob
SRC = glob.glob('/mnt/user-data/uploads/*/final_demo.mp4')[0]; W, H = 1920, 1080; N = 36
def frame(n):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', SRC, '-vf', f'select=eq(n\\,{n}),scale={W}:{H},format=gray', '-frames:v', '1', '-f', 'rawvideo', '-'], capture_output=True)
    return np.frombuffer(r.stdout, np.uint8).reshape(H, W)
orb = cv2.ORB_create(4000); bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
def sim(a, b):
    k1, d1 = orb.detectAndCompute(a, None); k2, d2 = orb.detectAndCompute(b, None); m = bf.match(d1, d2)
    p = np.float32([k1[x.queryIdx].pt for x in m]); q = np.float32([k2[x.trainIdx].pt for x in m])
    M, inl = cv2.estimateAffinePartial2D(p, q, method=cv2.RANSAC, ransacReprojThreshold=1.5); return M, int(inl.sum())
def params(M):  # scale, angle, translation of centre
    s = np.hypot(M[0, 0], M[1, 0]); th = np.arctan2(M[1, 0], M[0, 0]); c = np.array([W / 2, H / 2]); t = M @ np.r_[c, 1] - c
    return [float(s), float(th), float(t[0]), float(t[1])]
plan = []
for J in [3900, 5700, 7500]:
    f0, f1, fm = frame(J - 2), frame(J - 1), frame(J)
    Mj, nj = sim(f1, fm); Mn, nn = sim(f0, f1)          # bước nối và bước tự nhiên ngay trước
    pj, pn = params(Mj), params(Mn)
    # bước "thừa" do nối = bước nối trừ bước tự nhiên (pan/zoom liên tục của cảnh)
    jump = [pj[0] / pn[0], pj[1] - pn[1], pj[2] - pn[2], pj[3] - pn[3]]
    side = 'after' if jump[0] < 1 else 'before'
    plan.append(dict(J=J, jump=jump, side=side, N=N, inl=[nj, nn]))
    print(J, 'nối', np.round(pj, 4), 'tự nhiên', np.round(pn, 4), '-> giật', np.round(jump, 4), side)
json.dump(plan, open('/home/user/nguquynh_tap1/work/joinfix.json', 'w'), indent=1)
