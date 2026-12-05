"""Kéo dài bài nhạc lên đúng độ dài: lặp lại 1 đoạn giữa, nối tại 2 phách giống nhau nhất (chroma+MFCC), crossfade equal-power 0,6 s."""
import librosa, numpy as np, sys, soundfile as sf, json
src, out, TARGET = sys.argv[1], sys.argv[2], float(sys.argv[3])
y, sr = librosa.load(src, sr=48000, mono=False); y = np.atleast_2d(y); mono = y.mean(0)
yl = librosa.resample(mono, orig_sr=sr, target_sr=22050)
_, beats = librosa.beat.beat_track(y=yl, sr=22050); bt = librosa.frames_to_time(beats, sr=22050)
C = librosa.feature.chroma_cqt(y=yl, sr=22050); M = librosa.feature.mfcc(y=yl, sr=22050, n_mfcc=13)
F = np.vstack([librosa.util.sync(C, beats), librosa.util.normalize(librosa.util.sync(M, beats), axis=1) * 0.5])
F = F / (np.linalg.norm(F, axis=0) + 1e-9)
dur = len(mono) / sr; need = TARGET - dur                          # thời lượng phải thêm (đoạn lặp)
best = None
for i in range(len(bt)):
    if not (15 < bt[i] < dur - need - 25): continue
    for j in range(i + 1, len(bt)):
        d = bt[j] - bt[i]
        if abs(d - need) > 1.5: continue
        if j + 8 >= F.shape[1] or i < 8: continue
        s = np.mean([F[:, i + k] @ F[:, j + k] for k in range(-8, 8)])      # 16 phách quanh điểm nối
        if best is None or s > best[0]: best = (s, i, j)
s, i, j = best; ti, tj = bt[i], bt[j]
XF = 0.6; n = int(XF * sr); a = int(tj * sr); b = int(ti * sr)
fo = np.cos(np.linspace(0, np.pi / 2, n)); fi = np.sin(np.linspace(0, np.pi / 2, n))
head = y[:, :a]; tail = y[:, b:]
seam = head[:, -n:] * fo + tail[:, :n] * fi
z = np.concatenate([head[:, :-n], seam, tail[:, n:]], axis=1)
N = int(TARGET * sr); z = z[:, :N] if z.shape[1] >= N else np.pad(z, ((0, 0), (0, N - z.shape[1])))
FADE = float(sys.argv[4]) if len(sys.argv) > 4 else 4.0           # tham số 4 (tuỳ chọn): độ dài fade cuối, 0 = giữ đoạn kết tự nhiên
if FADE > 0: f = int(FADE * sr); z[:, -f:] *= np.linspace(1, 0, f) ** 2   # kết mềm, đúng độ dài
sf.write(out, z.T, sr, subtype='PCM_24')
print(json.dumps(dict(src=src, dur=round(dur, 2), loop_from=round(ti, 2), loop_to=round(tj, 2), similarity=round(float(s), 3), out_len=round(z.shape[1] / sr, 2))))
