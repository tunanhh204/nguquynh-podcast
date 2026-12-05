"""Dò tiếng bụp/click chuẩn hơn: click số = 1–2 mẫu nhảy vọt, ĐỨNG RIÊNG (lân cận ±3 ms không có biến thiên tương tự).
Âm bật tự nhiên (b, đ, t...) có biến thiên lớn kéo dài nhiều mẫu -> không tính."""
import numpy as np, subprocess, json
SR = 48000; P = '/home/user/nguquynh_tap1'
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{P}/work/clone_v7/dialogue_full.wav', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
d2 = np.abs(np.diff(x, 2))                                   # gia tốc mẫu: click số cho đỉnh nhọn
w = 144                                                      # ±3 ms
from scipy.ndimage import maximum_filter1d, uniform_filter1d
ex = maximum_filter1d(d2, 2 * w + 1); mean = uniform_filter1d(d2, 2 * w + 1) + 1e-6
# đỉnh là cực đại cục bộ, cao > 10 lần trung bình lân cận và > 0,02 tuyệt đối
cand = np.where((d2 >= ex) & (d2 > 10 * mean) & (d2 > 0.02))[0]
# chỉ tính nếu mẫu thứ 2 lớn nhất trong lân cận (ngoài ±2 mẫu) < 35 % đỉnh -> đứng riêng
clicks = []
for c in cand:
    nb = np.concatenate([d2[max(0, c - w):max(0, c - 2)], d2[c + 3:c + w]])
    if nb.size and nb.max() < 0.35 * d2[c]: clicks.append(round(c / SR, 3))
print('điểm click số đứng riêng:', len(clicks), clicks[:20])
json.dump(dict(method='isolated 2nd-difference spike', clicks=clicks, checked_263_878='âm bật tự nhiên đầu mục 5.2 (biến thiên trải 6 mẫu), không phải click'),
          open(f'{P}/OUTPUT/REPORT/qc_data_v4/qc_click_v7.json', 'w'), ensure_ascii=False, indent=1)
