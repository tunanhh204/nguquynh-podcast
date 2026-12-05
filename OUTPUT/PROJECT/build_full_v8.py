"""Bản đầy đủ: INTRO + video chính (nhạc nền series The Color of the Barrel) + OUTRO, tổng đúng 00:05:01:14 @24 fps.
Khung thời gian (khung hình 24 fps):
  intro   0 – 230   (bỏ 10 khung cuối: im lặng, đang tối dần)      | hoà hình intro→chính 14 khung (0,583 s)
  chính 216 – 6968  (6752 khung, giữ nguyên toàn bộ lời thoại)     | hoà main(đen)→outro(đen) 18 khung (0,75 s), sau chữ cuối
  outro 6950 – 7238 (288 khung, đủ 12 s)
Âm thanh: intro/outro giữ nhạc gốc của mình, chuẩn về −16 LUFS; giữa là giọng + nhạc series (kéo dài bằng vòng lặp
theo phách, ducking theo giọng), toàn bài −16 LUFS / ≤ −2 dBTP.
"""
import json, subprocess, numpy as np
ROOT = '/home/user/nguquynh_tap1'; O = f'{ROOT}/OUTPUT'; W = f'{O}/ASSETS/processed/full_v8'; SR = 48000; FPS = 24
subprocess.run(['mkdir', '-p', W])
INTRO, OUTRO = f'{O}/ASSETS/intro_outro/intro.mp4', f'{O}/ASSETS/intro_outro/outro.mp4'
MAIN = f'{O}/FINAL/NGU_QUYNH_PODCAST_VOICE_REVISED_FIX.mp4'
SPEECH = f'{ROOT}/work/clone_v7/dialogue_full.wav'
SONG = f'{O}/MUSIC/NHAC_NEN_SERIES_The_Color_of_the_Barrel_4m35s.wav'
TOTAL_F = 5 * 60 * FPS + 1 * FPS + 14                    # 00:05:01:14 -> 7238 khung
I_KEEP, X1, X2 = 230, 14, 18
MAIN_F, OUT_F = 6752, 288
M0 = I_KEEP - X1; O0 = M0 + MAIN_F - X2
assert O0 + OUT_F == TOTAL_F, (O0 + OUT_F, TOTAL_F)
T = lambda f: f / FPS
TOTAL = T(TOTAL_F); NS = round(TOTAL * SR)

def run(c): r = subprocess.run(c, capture_output=True, text=True); assert r.returncode == 0, r.stderr[-2000:]; return r
def load(p, ch=2):
    return np.frombuffer(run_b(['ffmpeg', '-v', 'error', '-i', p, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-']), np.float32).reshape(-1, ch).copy()
def run_b(c): r = subprocess.run(c, capture_output=True); assert r.returncode == 0, r.stderr[-2000:]; return r.stdout
def save(x, p): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(x.shape[1]), '-i', '-', '-c:a', 'pcm_f32le', p], input=x.astype(np.float32).tobytes(), check=True)
def loudnorm(src, dst, I=-16, TP=-2.0, extra=''):
    r = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', src, '-af', f'loudnorm=I={I}:TP={TP}:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = json.loads(r[r.rfind('{'):r.rfind('}') + 1])
    ln = (f"loudnorm=I={I}:TP={TP}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', src, '-af', ln + ',aresample=48000' + extra, '-c:a', 'pcm_f32le', dst])
    return m

# ---------- 1) nhạc series kéo dài đúng độ dài phần chính
main_len = float(run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', SPEECH]).stdout)
bed = f'{W}/bed_series.wav'
lp = json.loads(run(['python3', f'{O}/PROJECT/loop_music.py', SONG, bed, f'{main_len:.4f}']).stdout.strip().splitlines()[-1])

# ---------- 2) giọng + nhạc series (ducking), chuẩn −16 LUFS
# mức nhạc = đúng mức nhạc nền bản trước (−14,7 LUFS −22 dB = −36,7 LUFS); bài series đo −13,2 LUFS -> −23,5 dB
mixfc = ('[1:a]volume=-23.5dB,afade=t=in:st=0:d=0.4[m];[0:a]aformat=channel_layouts=stereo,asplit=2[s][key];'
         '[m][key]sidechaincompress=threshold=0.02:ratio=6:attack=40:release=600:makeup=1[md];'
         '[s][md]amix=inputs=2:duration=first:normalize=0[mx]')
premix = f'{W}/premix_main.wav'
run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', SPEECH, '-i', bed, '-filter_complex', mixfc, '-map', '[mx]', '-c:a', 'pcm_f32le', premix])
main_a = f'{W}/main_audio.wav'
loudnorm(premix, main_a, extra=f',afade=t=out:st={main_len - 0.8:.4f}:d=0.8')

# ---------- 3) intro / outro: giữ nhạc gốc, chuẩn −16 LUFS
ia, oa = f'{W}/intro_a.wav', f'{W}/outro_a.wav'
mi = loudnorm(INTRO, ia); mo = loudnorm(OUTRO, oa)

# ---------- 4) ghép âm thanh mẫu-chính-xác
out = np.zeros((NS, 2), np.float32)
def place(x, t0, fin=0.0, fout=0.0, keep=None):
    x = x[:round(keep * SR)] if keep else x.copy()
    if fin: k = round(fin * SR); x[:k] *= np.sin(np.linspace(0, np.pi / 2, k))[:, None]
    if fout: k = round(fout * SR); x[-k:] *= np.cos(np.linspace(0, np.pi / 2, k))[:, None]
    i = round(t0 * SR); j = min(NS, i + len(x)); out[i:j] += x[:j - i]
place(load(ia), 0, fout=T(X1), keep=T(I_KEEP))            # đuôi nhạc intro tắt dần trong lúc hoà hình
place(load(main_a), T(M0), keep=T(MAIN_F))                 # giọng bắt đầu nguyên vẹn
place(load(oa), T(O0), fin=0.30)                           # outro vào sau chữ cuối (chồng lên phần đen)
pk = float(np.abs(out).max()); assert pk < 0.9, pk
full_a = f'{W}/full_audio.wav'; save(out, full_a)

# ---------- 5) hình: intro(24p) ⨯ chính ⨯ outro(24p)
final = f'{O}/FINAL/NGU_QUYNH_PODCAST_TAP1_FULL_INTRO_OUTRO.mp4'
norm = 'fps=24,scale=1920:1080:flags=lanczos,setsar=1,format=yuv420p,settb=1/24'
fc = (f'[0:v]{norm},trim=end_frame={I_KEEP},setpts=N/24/TB[i];'
      f'[1:v]{norm},setpts=N/24/TB[m];'
      f'[2:v]{norm},trim=end_frame={OUT_F},setpts=N/24/TB[o];'
      f'[i][m]xfade=transition=fade:duration={T(X1):.6f}:offset={T(M0):.6f}[im];'
      f'[im][o]xfade=transition=fade:duration={T(X2):.6f}:offset={T(O0):.6f},trim=end_frame={TOTAL_F}[v]')
run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', INTRO, '-i', MAIN, '-i', OUTRO, '-i', full_a, '-filter_complex', fc,
     '-map', '[v]', '-map', '3:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
     '-r', '24', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', final])
json.dump(dict(total_frames=TOTAL_F, total_s=round(TOTAL, 6), intro_keep_f=I_KEEP, xfade_intro_f=X1, main_start_f=M0, main_f=MAIN_F,
               xfade_outro_f=X2, outro_start_f=O0, outro_f=OUT_F, loop=lp, intro_ln=mi['input_i'], outro_ln=mo['input_i'], peak=pk),
          open(f'{O}/PROJECT/full_v8.json', 'w'), ensure_ascii=False, indent=1)
print('OK', final)
