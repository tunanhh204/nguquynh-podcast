"""Dùng: python3 remix_demo_v9.py [nhạc.mp3] [out.mp4] [_tag]
final_demo.mp4 (bản dựng của bạn) -> bỏ toàn bộ nhạc nền cũ, giữ lời thoại, chèn nhac_nen1.mp3.
Lời thoại lấy từ bản giọng SẠCH (work/clone_v7/dialogue_full.wav, chưa trộn nhạc) và đặt lại đúng theo các chỉnh sửa
đã đo trong final_demo bằng tương quan chéo (khớp 0,99-1,00):
  thoại  0      -> 240.20 : lệch +9.9996 s (sau intro 10 s)
  thoại 240.20  -> 240.65 : lệch +9.9252 s (cắt 0,074 s khoảng lặng ~240,2)
  thoại 240.65  -> 259.265: tăng tốc 1,1x (giữ cao độ)       -> lệch trôi từ 9.9252 về 8.2329
  thoại 259.265 -> 278.20 : lệch +8.2329 s
  thoại 278.20  -> hết    : lệch +8.1329 s (cắt 0,1 s khoảng lặng ~278,2)
Nhạc: nhac_nen1 (intro + nhạc series + outro). Intro/outro để nguyên mức; phần giữa hạ về mức nền như bản trước
(-36,7 LUFS) + ducking theo giọng. Toàn bài -16 LUFS / <= -2 dBTP. Hình giữ nguyên (copy luồng, không nén lại).
"""
import json, subprocess, sys, numpy as np
ROOT = '/home/user/nguquynh_tap1'; O = f'{ROOT}/OUTPUT'; W = f'{O}/ASSETS/processed/demo_v9'; SR = 48000
subprocess.run(['mkdir', '-p', W], check=True)
VID = '/mnt/user-data/uploads/3b6e04cd-bba6-48cb-b473-cc949702f39b/final_demo.mp4'
MUS = sys.argv[1] if len(sys.argv) > 1 else '/root/.claude/uploads/64b47952-3088-56ea-8ac1-2e48c8c761a8/52b8ef13-nhac_nen1.mp3'
DLG = f'{ROOT}/work/clone_v7/dialogue_full.wav'
OUT = sys.argv[2] if len(sys.argv) > 2 else f'{O}/FINAL/final_demo_NHAC_NEN1.mp4'
TAG = sys.argv[3] if len(sys.argv) > 3 else ''
SPEED = 1.1; S, E = 240.65, 259.265
PIECES = [(0.0, 240.20, 9.9996), (240.20, S, 9.9252), (E, 278.20, 8.2329), (278.20, None, 8.1329)]
OUTRO_START = 301.466667 - 12.0                     # outro trong nhac_nen1 (bản 30 fps)

def run(c): r = subprocess.run(c, capture_output=True, text=True); assert r.returncode == 0, r.stderr[-2000:]; return r
def load(p, ch):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, ch).copy()
def save(x, p): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(x.shape[1]), '-i', '-', '-c:a', 'pcm_f32le', p], input=x.astype(np.float32).tobytes(), check=True)
def lufs(p):
    r = subprocess.run(['ffmpeg', '-nostdin', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(r[r.rfind('I:'):].split()[1])

vdur = float(run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=duration', '-of', 'csv=p=0', VID]).stdout)
NS = round(vdur * SR)
d = load(DLG, 1)[:, 0]
voice = np.zeros(NS, np.float32)
XF = round(0.008 * SR)
def put(x, t0):
    x = x.copy(); r = np.linspace(0, 1, XF); x[:XF] *= r; x[-XF:] *= r[::-1]
    i = round(t0 * SR); j = min(NS, i + len(x)); voice[i:j] += x[:j - i]
for a, b, o in PIECES:
    put(d[round(a * SR):(round(b * SR) if b else len(d))], a + o)
# đoạn tăng tốc 1,1x (rubberband, giữ cao độ & formant)
save(d[round(S * SR):round(E * SR), None], f'{W}/fast_in.wav')
run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', f'{W}/fast_in.wav', '-af', f'rubberband=tempo={SPEED}:pitch=1:formant=preserved:transients=crisp',
     '-c:a', 'pcm_f32le', f'{W}/fast_out.wav'])
fast = load(f'{W}/fast_out.wav', 1)[:, 0]
want = round((E - S) / SPEED * SR); fast = fast[:want] if len(fast) >= want else np.pad(fast, (0, want - len(fast)))
put(fast, S + 9.9252)
save(voice[:, None], f'{W}/voice_track.wav')

# nhạc: 0 dB ở intro/outro, -20,7 dB phần giữa (bài -16 LUFS -> -36,7 LUFS như mức nền bản trước), chuyển mượt 0,6 s
mus = load(MUS, 2); mus = mus[:NS] if len(mus) >= NS else np.pad(mus, ((0, NS - len(mus)), (0, 0)))
t = np.arange(NS) / SR; MID = 10 ** (-20.7 / 20)
g = np.ones(NS, np.float32)
g = np.where(t < 9.4, 1.0, np.where(t < 10.0, 1 + (MID - 1) * (t - 9.4) / 0.6, g))
g = np.where((t >= 10.0) & (t < OUTRO_START - 0.6), MID, g)
k = (t >= OUTRO_START - 0.6) & (t < OUTRO_START); g[k] = MID + (1 - MID) * (t[k] - (OUTRO_START - 0.6)) / 0.6
mus *= g[:, None].astype(np.float32); save(mus, f'{W}/music_track.wav')

mixfc = ('[0:a]aformat=channel_layouts=stereo,asplit=2[s][key];'
         '[1:a][key]sidechaincompress=threshold=0.02:ratio=6:attack=40:release=600:makeup=1[md];'
         '[s][md]amix=inputs=2:duration=first:normalize=0[mx]')
premix = f'{W}/premix.wav'
run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', f'{W}/voice_track.wav', '-i', f'{W}/music_track.wav', '-filter_complex', mixfc,
     '-map', '[mx]', '-c:a', 'pcm_f32le', premix])
r = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', premix, '-af', 'loudnorm=I=-16:TP=-2.0:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
m = json.loads(r[r.rfind('{'):r.rfind('}') + 1])
ln = (f"loudnorm=I=-16:TP=-2.0:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
      f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
final_a = f'{W}/audio_final.wav'
run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', premix, '-af', ln + ',aresample=48000', '-c:a', 'pcm_s24le', final_a])
run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', VID, '-i', final_a, '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-tag:v', 'hvc1',
     '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-t', f'{vdur:.6f}', OUT])
json.dump(dict(video_dur=vdur, pieces=PIECES, speed=dict(start=S, end=E, ratio=SPEED), outro_start=OUTRO_START,
               voice_lufs=lufs(f'{W}/voice_track.wav'), loudnorm_in=m['input_i']), open(f'{O}/PROJECT/remix_demo_v9{TAG}.json', 'w'), indent=1)
print('OK', OUT)
