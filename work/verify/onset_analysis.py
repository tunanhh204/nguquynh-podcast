"""Phân tích âm học phụ âm đầu: 'đấy' (tắc hữu thanh [ɗ] → rung dây thanh trong khoảng khép + tiếng bật) vs 'ấy' (mở bằng tắc thanh hầu, không bật).
Đo trong cửa sổ [đầu từ trước, cuối từ đích]: tìm khoảng khép (năng lượng thấp nhất) giữa 2 nguyên âm,
rồi đo: độ dài khép, tỉ lệ khung có rung dây thanh trong khoảng khép, năng lượng dải thấp (<500 Hz, 'voice bar'),
và độ đột biến phổ dải cao (2–7 kHz) ngay tại điểm mở (tiếng bật).
"""
import parselmouth, numpy as np, json, sys
from parselmouth.praat import call
R = '/home/user/nguquynh_tap1/work/analysis'
TOK = [  # (nhãn, clip, bắt đầu từ trước, kết thúc từ đích)  — mốc từ theo large-v3
 ('ĐÍCH 4.5 "ngọt ?ấy"', 'line_026', 6.42, 6.80),
 ('chuẩn "thật đấy" (4.5)', 'line_026', 0.98, 1.30),
 ('chuẩn "nhất đấy" (1.4)', 'line_004', 2.38, 2.66),
 ('chuẩn "nhất đấy" (vd7)', 'vd7', 1.82, 2.10),
 ('chuẩn "liệu ấy" (1.2)', 'line_002', 7.48, 7.78),
 ('chuẩn "liệu ấy" (vd4)', 'vd4', 3.94, 4.32),
]
out = []
for name, clip, a, b in TOK:
    snd = parselmouth.Sound(f'{R}/{clip}/audio16k.wav').extract_part(a - 0.05, b + 0.12, preserve_times=True)
    inten = snd.to_intensity(time_step=0.005, minimum_pitch=100)
    t = inten.xs(); I = inten.values[0]
    pitch = snd.to_pitch_ac(time_step=0.005, pitch_floor=120, pitch_ceiling=450, voicing_threshold=0.40)
    # khoảng khép: vùng liên tục dưới (max-12 dB) quanh điểm cực tiểu nằm giữa cửa sổ
    mid = (t > a + 0.04) & (t < b - 0.02)
    i0 = np.where(mid)[0]; imin = i0[np.argmin(I[i0])]; thr = I.max() - 12
    l = imin
    while l > 0 and I[l - 1] < thr: l -= 1
    r = imin
    while r < len(I) - 1 and I[r + 1] < thr: r += 1
    cs, ce = t[l], t[r]; dur = ce - cs
    ts = np.arange(cs, ce, 0.005)
    f0 = np.array([pitch.get_value_at_time(x) for x in ts]); voiced = np.mean(~np.isnan(f0)) if len(ts) else 0
    # voice bar: tỉ lệ năng lượng <500 Hz trong khoảng khép
    spec = snd.to_spectrogram(window_length=0.008, maximum_frequency=8000, time_step=0.002)
    S = spec.values; ft = np.array([spec.get_time_from_frame_number(k + 1) for k in range(S.shape[1])]); ff = np.linspace(0, 8000, S.shape[0])
    m = (ft >= cs) & (ft <= ce)
    lowfrac = float(S[ff < 500][:, m].sum() / (S[:, m].sum() + 1e-12)) if m.any() else float('nan')
    # tiếng bật: tăng đột ngột năng lượng 2–7 kHz trong 25 ms quanh điểm mở so với giữa khoảng khép
    hi = S[(ff > 2000) & (ff < 7000)].sum(0) + 1e-12
    rel = (ft > ce - 0.010) & (ft < ce + 0.015); clo = (ft > cs + dur * 0.25) & (ft < ce - dur * 0.25)
    burst_db = float(10 * np.log10(hi[rel].max() / np.median(hi[clo]))) if rel.any() and clo.any() else float('nan')
    out.append(dict(name=name, clip=clip, closure=[round(cs, 3), round(ce, 3)], closure_ms=round(dur * 1000), voiced_frac=round(float(voiced), 2),
                    lowband_frac=round(lowfrac, 2), burst_rise_db=round(burst_db, 1)))
    print(f"{name:26s} khép {cs:.3f}–{ce:.3f}s ({dur*1000:4.0f} ms)  rung dây thanh trong khép={voiced:.0%}  năng lượng <500Hz={lowfrac:.0%}  bật 2–7kHz=+{burst_db:.1f} dB")
json.dump(out, open('/home/user/nguquynh_tap1/work/verify/onset_analysis.json', 'w'), ensure_ascii=False, indent=1)
