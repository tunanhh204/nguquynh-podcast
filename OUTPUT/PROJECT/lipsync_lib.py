"""Hàm chung v11: ánh xạ thời gian giọng (timeline_v7) -> thời gian final_demo, đọc khẩu hình, đo lệch."""
import subprocess, numpy as np
SR = 48000; FPS = 30
HOOK_H0, HOOK_LEN, HOOK_END_V7 = 96.6667, 14.275, 110.04166666666667 + 0.65
PIECES = [(0.0, 240.20, 9.9996), (240.20, 240.65, 9.9252), (259.265, 278.20, 8.2329), (278.20, 1e9, 8.1329)]
FAST = (240.65, 259.265, 1.1, 9.9252)
def full_to_final(tp):
    """thời gian trong dialogue_full -> final_demo"""
    if FAST[0] <= tp < FAST[1]: return FAST[0] + FAST[3] + (tp - FAST[0]) / FAST[2]
    for a, b, o in PIECES:
        if a <= tp < b: return tp + o
    return tp + PIECES[-1][2]
def v7_to_final(t, hook=False):
    return full_to_final(t - HOOK_H0) if hook else full_to_final(t + HOOK_LEN)
def load(p, ch=1):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, ch)[:, 0].copy() if ch == 1 else np.frombuffer(r.stdout, np.float32).reshape(-1, ch).copy()
def save(x, p):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_f32le', p], input=np.asarray(x, np.float32).tobytes(), check=True)
def env_fps(x, n_frames):
    """năng lượng giọng (dB) theo khung 30 fps"""
    hop = SR // FPS; x = np.pad(x, (0, max(0, n_frames * hop - len(x))))[:n_frames * hop]
    return 20 * np.log10(np.sqrt(np.mean(x.reshape(n_frames, hop) ** 2, 1)) + 1e-6)
def lip_signal(m):
    """độ mở miệng -> tín hiệu nói (chuẩn hoá theo từng cảnh, NaN giữ nguyên)"""
    m = np.asarray(m, float).copy(); ok = ~np.isnan(m)
    if ok.sum() < 10: return m
    base = np.nanpercentile(m, 10); top = np.nanpercentile(m, 95)
    return (m - base) / (top - base + 1e-6)
def lag_corr(lip, ven, lo, hi, maxlag=15):
    """lệch tốt nhất (khung, dương = giọng trễ hơn môi) giữa môi và năng lượng giọng trong [lo,hi)"""
    best = (0, -2.0)
    for L in range(-maxlag, maxlag + 1):
        a = lip[lo:hi]; b = ven[lo + L:hi + L] if lo + L >= 0 and hi + L <= len(ven) else None
        if b is None: continue
        ok = ~np.isnan(a)
        if ok.sum() < 20 or np.std(a[ok]) < 1e-6 or np.std(b[ok]) < 1e-6: continue
        c = np.corrcoef(a[ok], b[ok])[0, 1]
        if c > best[1]: best = (L, c)
    return best
