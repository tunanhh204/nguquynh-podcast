"""So độ khớp môi–giọng trên hình thật (khẩu hình đo bằng MediaPipe), từng câu: tương quan tại lệch 0 và lệch tốt nhất."""
import json, sys, numpy as np
sys.path.insert(0, '/home/user/nguquynh_tap1/OUTPUT/PROJECT'); from lipsync_lib import *
from lip_baseline_v11 import place_v7_track
R = '/home/user/nguquynh_tap1'; NF = 9044
P = {a: np.load(f'{R}/work/lipsync/lipsb_{a}.npz') for a in (0, 3015, 6030)}   # mỗi phần chỉ đúng trong [a, b) (trước a là khung lặp)
B = {0: 3015, 3015: 6030, 6030: 9044}
mb = np.concatenate([P[a]['mouth_b'][a:B[a]] for a in P]); ml = np.concatenate([P[a]['mouth_l'][a:B[a]] for a in P])
assert len(mb) == NF, len(mb)
np.savez(f'{R}/work/lipsync/lips_hi.npz', mouth_b=mb, mouth_l=ml)
print('nhận mặt: Bách', round(float(np.mean(~np.isnan(mb))), 2), 'Lan', round(float(np.mean(~np.isnan(ml))), 2))
def sm(x, k=3):
    y = x.copy(); ok = ~np.isnan(x); y[ok] = np.convolve(np.nan_to_num(x), np.ones(k) / k, 'same')[ok]; return y
lips = {'bach': sm(lip_signal(mb)), 'lan': sm(lip_signal(ml))}
def venv(x):
    e = env_fps(x, NF); return np.clip((e + 50) / 30, 0, 1)
V7 = {s: venv(place_v7_track(load(f'{R}/work/clone_v7/aligned_{s}.wav'), load(f'{R}/work/clone_v7/aligned_{s}.wav') if s == 'bach' else None)) for s in ('bach', 'lan')}
V11 = {s: venv(load(f'{R}/work/lipsync/v11/aligned_{s}.wav')) for s in ('bach', 'lan')}
AL = json.load(open(f'{R}/OUTPUT/PROJECT/voice_align_v11.json'))['blocks']
def c0(lip, v, lo, hi):
    a, b = lip[lo:hi], v[lo:hi]; ok = ~np.isnan(a)
    return float(np.corrcoef(a[ok], b[ok])[0, 1]) if ok.sum() > 30 and np.std(b[ok]) > 0 and np.std(a[ok]) > 0 else np.nan
rows = []
for b in AL:
    s = b['spk']; lo, hi = int((b['start'] - 0.3) * FPS), int((b['end'] + 0.3) * FPS)
    vis = float(np.mean(~np.isnan(lips[s][lo:hi])))
    r7, r11 = c0(lips[s], V7[s], lo, hi), c0(lips[s], V11[s], lo, hi)
    l7, l11 = lag_corr(lips[s], V7[s], lo, hi, 12), lag_corr(lips[s], V11[s], lo, hi, 12)
    rows.append(dict(e=b['e'], spk=s, vis=round(vis, 2), r7=r7, r11=r11, lag7=l7[0], lag11=l11[0]))
    print(f"{b['e']:5s} {s:4s} thấy mặt {vis:.2f}  tương quan v7 {r7:6.3f}  v11 {r11:6.3f}   lệch tốt nhất v7 {l7[0]:+3d} khung  v11 {l11[0]:+3d} khung")
ok = [r for r in rows if r['vis'] > 0.5 and not np.isnan(r['r7'])]
print('TB (câu thấy mặt >50%):', len(ok), 'câu  v7', round(np.mean([r['r7'] for r in ok]), 3), ' v11', round(np.mean([r['r11'] for r in ok]), 3),
      ' |lệch| v7', round(np.mean([abs(r['lag7']) for r in ok]), 2), ' v11', round(np.mean([abs(r['lag11']) for r in ok]), 2), 'khung')
json.dump(rows, open(f'{R}/work/lipsync/eval_v11.json', 'w'), default=float, indent=0)
