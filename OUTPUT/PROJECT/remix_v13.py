"""v12 (giọng căn mượt v12 + hình đã xoá sao v12). Gốc v11: hình 9 clip đã xoá ngôi sao + lời thoại căn lại (tốc độ đều, khớp khẩu hình) + nhạc nền KHỚP NHỊP với intro/outro.
(Giống remix_demo_v10_beat.py; chỉ khác nguồn giọng và hình.)
Dùng: python3 remix_v11.py <bài_nhạc.mp3> <out.mp4> <tag> <voice_track.wav> <video_9clip.mp4>
Nguyên tắc:
  * Intro (0-10 s) và outro (từ 289,466 s) giữ nguyên âm thanh gốc, đúng vị trí hình trong final_demo.
  * Phách 1 đầu bài nhạc vào đúng lưới nhịp nối tiếp của intro: 2 ô nhịp sau cú nhấn kết của intro.
  * Kéo dài bài bằng vòng lặp có độ dài là BỘI SỐ 2 Ô NHỊP (8 phách), nối tại 2 phách giống nhau nhất -> không gãy nhịp.
  * Cú nhấn kết của bài rơi đúng 1 ô nhịp (của bài) trước cú nhấn đầu tiên của outro; phần ngân tắt dần đúng lúc outro vào.
  * Phần lệch còn lại bù bằng đổi tốc độ toàn bài < 1 % (rubberband, giữ cao độ).
  * Lời thoại: bản giọng sạch đã đặt khớp final_demo (remix_demo_v9 -> voice_track.wav).
"""
import json, subprocess, sys, warnings, numpy as np, librosa
warnings.filterwarnings('ignore')
ROOT = '/home/user/nguquynh_tap1'; O = f'{ROOT}/OUTPUT'; SR = 48000; ASR = 22050; HOP = 256
SONG, OUT, TAG, VOICE, VID9 = sys.argv[1:6]
W = f'{O}/ASSETS/processed/v12/mix_{TAG}'; subprocess.run(['mkdir', '-p', W], check=True)
VID = '/mnt/user-data/uploads/ddadd757-4516-47a6-82cd-0a092a5359b9/final_demo.mp4'
INTRO, OUTRO = f'{O}/ASSETS/intro_outro/intro_v2.mp4', f'{O}/ASSETS/intro_outro/outro_v2.mp4'
OUTRO_AT = 289.466                                   # vị trí outro trong final_demo (đo bằng tương quan, ncc 1,00)
BED_DB = -7.5                                        # nhạc giữa: nằm dưới giọng ~8-12 dB, nghe rõ (bản cũ -20,7 dB quá nhỏ, gần như mất)

def run(c): r = subprocess.run(c, capture_output=True, text=True); assert r.returncode == 0, r.stderr[-2000:]; return r
def load(p, ch=2, sr=SR):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', str(ch), '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, ch).copy()
def save(x, p): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(x.shape[1]), '-i', '-', '-c:a', 'pcm_f32le', p], input=x.astype(np.float32).tobytes(), check=True)
def loudnorm(src, dst, I=-16, TP=-2.0):
    r = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', src, '-af', f'loudnorm=I={I}:TP={TP}:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = json.loads(r[r.rfind('{'):r.rfind('}') + 1])
    ln = (f"loudnorm=I={I}:TP={TP}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', src, '-af', ln + ',aresample=48000', '-ac', '2', '-c:a', 'pcm_f32le', dst])
def onset(y): return librosa.onset.onset_strength(y=y, sr=ASR, hop_length=HOP)
def last_strong(o, t_a, t_b, frac=0.85):            # cú nhấn mạnh SAU CÙNG trong [t_a, t_b] (>= frac x mạnh nhất)
    ia, ib = int(t_a * ASR / HOP), int(t_b * ASR / HOP); w = o[ia:ib]
    pk = [k for k in range(1, len(w) - 1) if w[k] >= w[k - 1] and w[k] >= w[k + 1] and w[k] >= frac * w.max()]
    return (ia + pk[-1]) * HOP / ASR
ft = lambda i: i * HOP / ASR

# ---------- 1) lưới nhịp intro / outro
yi = load(INTRO, 1, ASR)[:, 0]; oi = onset(yi)
_, bi = librosa.beat.beat_track(onset_envelope=oi, sr=ASR, hop_length=HOP, tightness=400)
P_in = float(np.median(np.diff(ft(bi))))
hit_in = last_strong(oi, 0, 8)                                       # cú nhấn kết intro (~6,34 s)
X_START = hit_in + 2 * 4 * P_in                                      # phách 1 của nhạc nền: 2 ô nhịp sau
yo = load(OUTRO, 1, ASR)[:, 0]; oo = onset(yo)
hit_out = OUTRO_AT + ft(int(np.argmax(oo[:int(2 * ASR / HOP)])))    # cú nhấn đầu outro (~0,44 s sau khi outro bắt đầu)

# ---------- 2) phân tích bài nhạc: phách, phách 1 đầu bài, cú nhấn kết
ys = load(SONG, 1, ASR)[:, 0]; os_ = onset(ys)
_, bs = librosa.beat.beat_track(onset_envelope=os_, sr=ASR, hop_length=HOP, tightness=400)
bt = ft(bs)
head = [b for b in bs if ft(b) < 4.0]
d_start = ft(max(head, key=lambda b: os_[max(0, b - 3):b + 4].max()))              # phách mạnh nhất đầu bài
last = bt[-1]
d_end = last_strong(os_, last - 12, last + 0.6)                                     # cú nhấn kết bài
P_end = float(np.median(np.diff(bt[(bt > d_end - 15) & (bt < d_end)])))
X_END = hit_out - 4 * P_end                                                         # cú nhấn kết bài: 1 ô nhịp trước outro

# ---------- 3) vòng lặp bội số 8 phách, chọn nơi nối giống nhất
C = librosa.feature.chroma_cqt(y=ys, sr=ASR, hop_length=HOP); M = librosa.feature.mfcc(y=ys, sr=ASR, hop_length=HOP, n_mfcc=13)
F = np.vstack([librosa.util.sync(C, bs), librosa.util.normalize(librosa.util.sync(M, bs), axis=1) * 0.5]); F /= np.linalg.norm(F, axis=0) + 1e-9
need = (X_END - X_START) - (d_end - d_start)                                       # giây cần thêm (âm = cần bớt)
cands = []
for nb in range(-64, 65, 8):
    if nb == 0: continue
    for i in range(16, len(bt) - 24):
        j = i + abs(nb)
        if j >= len(bt) - 16 or not (d_start + 10 < bt[i] and bt[j] < d_end - 20): continue
        L = bt[j] - bt[i]; add = L if nb > 0 else -L
        stretch = (X_END - X_START) / (d_end - d_start + add)
        if abs(stretch - 1) > 0.01: continue
        sim = np.mean([F[:, i + k] @ F[:, j + k] for k in range(-8, 8)])
        cands.append((sim - 3 * abs(stretch - 1), sim, nb, i, j, stretch))
assert cands, 'không tìm được vòng lặp hợp lệ'
_, sim, nb, i, j, stretch = max(cands)
y2 = load(SONG, 2)
a, b = round(bt[i] * SR), round(bt[j] * SR); XF = round(0.08 * SR)
fo = np.cos(np.linspace(0, np.pi / 2, XF))[:, None]; fi = np.sin(np.linspace(0, np.pi / 2, XF))[:, None]
if nb > 0:   # lặp lại đoạn [i, j): ... đến j, quay về i, chạy tiếp
    seg1, seg2 = y2[:b], y2[a:]
else:        # bỏ đoạn [i, j): ... đến i, nhảy tới j
    seg1, seg2 = y2[:a], y2[b:]
z = np.concatenate([seg1[:-XF], seg1[-XF:] * fo + seg2[:XF] * fi, seg2[XF:]])
shift = (bt[j] - bt[i]) if nb > 0 else -(bt[j] - bt[i])
d_end2 = d_end + shift - XF / SR                                                      # cú nhấn kết trong bản đã lặp (trừ đoạn đan chéo 0,08 s)
save(z, f'{W}/song_looped.wav')
# rubberband có độ trễ + sai số tỉ lệ nhỏ -> đo vị trí THỰC của 2 mốc trong bản đã đổi tốc độ và hiệu chỉnh lặp
EH = 64; ER = 22050                                  # đo mốc bằng đường bao tiếng đánh (ổn định với nhạc êm, tiếng ngân liền)
def envo(x): return librosa.onset.onset_strength(y=x, sr=ER, hop_length=EH)
def locate(snip, x, t_guess, rng=0.6):
    es = envo(snip); lo = max(0, int((t_guess - rng) * ER)); em = envo(x[lo:lo + int(2 * rng * ER) + len(snip)])
    best = max(range(0, len(em) - len(es)), key=lambda l: np.corrcoef(es, em[l:l + len(es)])[0, 1])
    return lo / ER + best * EH / ER
zl = load(f'{W}/song_looped.wav', 1, ER)[:, 0]
sn0 = zl[round(d_start * ER):round((d_start + 4.0) * ER)]; sn1 = zl[round((d_end2 - 4.0) * ER):round((d_end2 + 0.4) * ER)]
tempo = 1 / stretch; target = X_END - X_START
for it in range(4):
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', f'{W}/song_looped.wav', '-af', f'rubberband=tempo={tempo:.7f}:pitch=1:formant=preserved',
         '-c:a', 'pcm_f32le', f'{W}/song_fit.wav'])
    zf = load(f'{W}/song_fit.wav', 1, ER)[:, 0]
    s0 = locate(sn0, zf, d_start / tempo); s1 = locate(sn1, zf, (d_end2 - 4.0) / tempo) + 4.0 / tempo
    err = (s1 - s0) - target
    print(f'  hiệu chỉnh lần {it + 1}: tempo {tempo:.6f}, khoảng 2 mốc lệch {err * 1000:+.1f} ms', file=sys.stderr)
    if abs(err) < 0.004: break
    tempo *= (s1 - s0) / target
stretch = 1 / tempo
loudnorm(f'{W}/song_fit.wav', f'{W}/song_fit_ln.wav')
song = load(f'{W}/song_fit_ln.wav')

# ---------- 4) dựng track nhạc
vdur = float(run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=duration', '-of', 'csv=p=0', VID]).stdout)
NS = round(vdur * SR); mus = np.zeros((NS, 2), np.float32)
def place(x, t0):
    i0 = round(t0 * SR); j0 = min(NS, i0 + len(x)); mus[i0:j0] += x[:j0 - i0]
loudnorm(INTRO, f'{W}/intro.wav'); loudnorm(OUTRO, f'{W}/outro.wav')
place(load(f'{W}/intro.wav')[:round(10 * SR)], 0.0)
PRE = 0.05                                                                            # vào trước phách 1 50 ms (giữ trọn tiếng đánh)
part = song[round((s0 - PRE) * SR):].copy()
k = round(PRE * SR); part[:k] *= np.linspace(0, 1, k)[:, None]
end_rel = (hit_out - X_START) + PRE                                                   # nhạc nền tắt hẳn ngay cú nhấn đầu outro
part = part[:round(end_rel * SR)]
ring = round((hit_out - X_END) * SR); r0 = len(part) - ring                           # phần ngân sau cú nhấn kết: tắt dần mượt
part[r0:] *= (np.cos(np.linspace(0, np.pi / 2, len(part) - r0)) ** 1.5)[:, None]
part *= 10 ** (BED_DB / 20)
place(part, X_START - PRE)
place(load(f'{W}/outro.wav')[:round(12 * SR)], OUTRO_AT)
save(mus, f'{W}/music_track.wav')

# ---------- 5) trộn với giọng (ducking), chuẩn -16 LUFS, ghép vào hình (copy, không nén lại)
mixfc = ('[0:a]aformat=channel_layouts=stereo,asplit=2[s][key];'
         '[1:a][key]sidechaincompress=threshold=0.03:ratio=2.5:attack=60:release=700:makeup=1[md];'   # né giọng nhẹ ~3-4 dB
         '[s][md]amix=inputs=2:duration=first:normalize=0[mx]')
run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', VOICE, '-i', f'{W}/music_track.wav', '-filter_complex', mixfc, '-map', '[mx]', '-c:a', 'pcm_f32le', f'{W}/premix.wav'])
loudnorm(f'{W}/premix.wav', f'{W}/audio_final.wav')
run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', VID9, '-i', f'{W}/audio_final.wav', '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy',
     '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-t', f'{vdur:.6f}', OUT])
info = dict(song=SONG, intro_hit=round(hit_in, 3), intro_beat=round(P_in, 4), music_downbeat_at=round(X_START, 3), outro_hit_at=round(hit_out, 3),
            song_downbeat_src=round(d_start, 3), song_final_hit_src=round(d_end, 3), song_final_hit_at=round(X_END, 3), song_beat_end=round(P_end, 4),
            loop=dict(beats=nb, from_s=round(bt[i], 3), to_s=round(bt[j], 3), similarity=round(float(sim), 3)), stretch=round(stretch, 5))
json.dump(info, open(f'{O}/PROJECT/remix_v13_{TAG}.json', 'w'), indent=1)
print(json.dumps(info, ensure_ascii=False))
