"""Nhạc nền tổng hợp thủ tục (không dùng mẫu/nhạc có bản quyền) – ấm, nhẹ, kiểu acoustic-ambient cho podcast.
Pad hợp âm + pluck (Karplus-Strong) + bass mềm + reverb. 72 BPM, vòng Dmaj7–Bm7–Gmaj7–A6sus.
Dùng: python3 make_music.py <số_giây> <out.wav>
"""
import sys, numpy as np, wave
SR = 48000
DUR = float(sys.argv[1]); OUT = sys.argv[2]
rng = np.random.default_rng(7)
n = int(SR * (DUR + 4))
L = np.zeros(n); R = np.zeros(n)
bpm = 72; beat = 60 / bpm; bar = 4 * beat
mid = lambda m: 440 * 2 ** ((m - 69) / 12)
CH = [[50, 57, 61, 64, 66], [47, 54, 57, 62, 66], [43, 50, 54, 59, 62], [45, 52, 57, 59, 64]]  # Dmaj7, Bm7, Gmaj7, A(add9)

def env(len_s, a, r):
    k = int(len_s * SR); e = np.ones(k); ka = int(a * SR); kr = int(r * SR)
    e[:ka] = np.linspace(0, 1, ka) ** 2; e[-kr:] *= np.linspace(1, 0, kr) ** 2; return e

def lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.zeros_like(x); s = 0.0
    for i in range(len(x)): s = (1 - a) * x[i] + a * s; y[i] = s
    return y

def add(buf, x, t0, gain=1.0):
    i = int(t0 * SR); j = min(len(buf), i + len(x))
    if j <= i: return                      # nốt bắt đầu sau khi bài đã hết
    buf[i:j] += gain * x[:j - i]

t_bar = 0.0; k = 0
while t_bar < DUR + 2:
    ch = CH[k % 4]; ln = bar * 2 + 1.5
    tt = np.arange(int(ln * SR)) / SR
    pad_l = np.zeros_like(tt); pad_r = np.zeros_like(tt)
    for m in ch[1:]:
        f = mid(m + 12 if m < 52 else m)
        for det, side in ((-0.06, 0), (0.06, 1)):
            ff = f * 2 ** (det / 12)
            v = np.sin(2 * np.pi * ff * tt) + 0.25 * np.sin(4 * np.pi * ff * tt) + 0.08 * np.sin(6 * np.pi * ff * tt)
            v *= 1 + 0.15 * np.sin(2 * np.pi * 0.23 * tt + m)
            (pad_l if side == 0 else pad_r)[:] += v
    e = env(ln, 1.6, 1.6)
    add(L, pad_l * e, t_bar, 0.018); add(R, pad_r * e, t_bar, 0.018)
    # bass mềm
    fb = mid(ch[0] - 12); tb = np.arange(int(bar * 2 * SR)) / SR
    b = (np.sin(2 * np.pi * fb * tb) + 0.3 * np.sin(4 * np.pi * fb * tb)) * env(bar * 2, 0.05, 1.2) * np.exp(-tb * 0.5)
    add(L, b, t_bar, 0.05); add(R, b, t_bar, 0.05)
    # pluck arpeggio thưa (Karplus-Strong)
    pattern = [0, 2, 3, 4, 3, 2, 1, 3]
    for s in range(16):
        if rng.random() < 0.35: continue
        m = ch[1 + pattern[s % 8] % 4] + 12
        f = mid(m); N = int(SR / f); buf = rng.uniform(-1, 1, N); out = np.zeros(int(SR * 1.8))
        for i in range(len(out)):
            out[i] = buf[i % N]; buf[i % N] = 0.996 * 0.5 * (buf[i % N] + buf[(i + 1) % N])
        out = lp(out, 3200); pan = rng.uniform(0.3, 0.7); ts = t_bar + s * beat / 2
        add(L, out * (1 - pan), ts, 0.07); add(R, out * pan, ts, 0.07)
    t_bar += bar * 2; k += 1

# reverb: IR nhiễu suy giảm mũ
irl = int(SR * 2.4); tir = np.arange(irl) / SR
def rev(x, seed):
    ir = np.random.default_rng(seed).normal(0, 1, irl) * np.exp(-tir * 2.6); ir[0] = 0
    F = 1 << int(np.ceil(np.log2(len(x) + irl)))
    return np.fft.irfft(np.fft.rfft(x, F) * np.fft.rfft(ir, F), F)[:len(x)] * 0.02
L = 0.75 * L + rev(L, 1); R = 0.75 * R + rev(R, 2)
y = np.stack([L, R], 1)[:int(SR * DUR)]
fi, fo = int(SR * 2.0), int(SR * 3.0)
y[:fi] *= np.linspace(0, 1, fi)[:, None]; y[-fo:] *= np.linspace(1, 0, fo)[:, None]
y = y / (np.abs(y).max() + 1e-9) * 0.7
with wave.open(OUT, 'wb') as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
    wf.writeframes((y * 32767).astype('<i2').tobytes())
print('OK', OUT, DUR)
