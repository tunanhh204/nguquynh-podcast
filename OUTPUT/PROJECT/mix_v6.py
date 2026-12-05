"""Hoàn thiện NGU_QUYNH_PODCAST_VOICE_REVISED.mp4
 1) Giọng nhân bản đã căn (align_clone_v4.py) -> chỉnh EQ theo phổ giọng gốc của từng nhân vật (line_001 / line_002),
    cân 2 giọng bằng nhau, de-esser + nén nhẹ, chút không khí phòng thu.
 2) Hook: nguyên mục 2.3 (Bách cận cảnh vd13 + cảnh dẫn chứng vd14), đủ 2 câu Cell 2025 / 390 mẫu / 8.000 năm,
    hết câu -> Fade to Black ~0,65 s, giữ đen 0,25 s, vào nội dung chính (hiện dần 0,3 s).
 3) Nhạc nền ducking theo giọng, -16 LUFS / -2 dBTP; hình = hook + đen + video_rev.mkv (bản hình V4 có cảnh cuối video1.mp4).
"""
import json, subprocess, numpy as np
ROOT = '/home/user/nguquynh_tap1'; OUTD = f'{ROOT}/OUTPUT'; CV = f'{ROOT}/work/clone_v6'; SR = 48000; FPS = 24
WORK = f'{OUTD}/ASSETS/processed/segments_v6'
TL = json.load(open(f'{OUTD}/PROJECT/timeline_v6.json')); AL = json.load(open(f'{OUTD}/PROJECT/voice_align_v6.json'))
TOTAL = TL['total']
def run(c): r = subprocess.run(c, capture_output=True, text=True); assert r.returncode == 0, r.stderr[-2000:]; return r
def lufs(p):
    r = subprocess.run(['ffmpeg', '-nostdin', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(r[r.rfind('I:'):].split()[1])
def load(p, sr=SR):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                                        capture_output=True).stdout, np.float32)
BANDS = [100, 160, 250, 400, 630, 1000, 1600, 2500, 4000, 6300, 10000, 14000]
def ltas(x):                                                    # phổ trung bình dài hạn (chỉ đoạn có tiếng), dB theo dải 1/3 octave
    n = 4096; fr = [x[i:i + n] * np.hanning(n) for i in range(0, len(x) - n, n // 2)]
    fr = [f for f in fr if np.sqrt(np.mean(f ** 2)) > 0.01]
    P = np.mean([np.abs(np.fft.rfft(f)) ** 2 for f in fr], 0); fq = np.fft.rfftfreq(n, 1 / SR)
    return np.array([10 * np.log10(P[(fq >= b / 1.26) & (fq < b * 1.26)].mean() + 1e-12) for b in BANDS])

# ---------------- 1) giọng
IR = f'{ROOT}/work/vbee/room_ir.wav'
REFS = {'bach': f'{ROOT}/source_clips/line_001.mp4', 'lan': f'{ROOT}/source_clips/line_002.mp4'}
outs = []; eqlog = {}
for spk in ['lan', 'bach']:
    src = f'{CV}/aligned_{spk}.wav'
    d = ltas(load(REFS[spk])) - ltas(load(src)); d -= np.median(d[3:9])
    d = np.clip(np.convolve(np.pad(d, 1, mode='edge'), [0.25, 0.5, 0.25], 'valid'), -5, 5)
    eqlog[spk] = dict(zip(BANDS, [round(float(v), 1) for v in d]))
    fe = 'firequalizer=gain_entry=\'' + ';'.join(f'entry({b},{v:.2f})' for b, v in zip(BANDS, d)) + '\''
    g = -20 - lufs(src)
    chain = (f'volume={g:.2f}dB,highpass=f=70,{fe},deesser=i=0.25:m=0.5:f=0.5,'
             f'acompressor=threshold=-24dB:ratio=2:attack=15:release=200:makeup=1.5:knee=6')
    o = f'{CV}/voice_{spk}_final.wav'
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', src, '-i', IR, '-filter_complex',
         f'[0:a]{chain},asplit=2[d][w0];[w0][1:a]afir=dry=10:wet=10[w];[w]volume=-20dB[wl];[d][wl]amix=inputs=2:normalize=0:duration=first[o]',
         '-map', '[o]', '-c:a', 'pcm_f32le', '-ar', str(SR), o])
    outs.append(o)
# cân lại sau xử lý cho 2 giọng bằng nhau
gl = {o: -20 - lufs(o) for o in outs}
speech_main = f'{CV}/dialogue_main.wav'
run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', outs[0], '-i', outs[1], '-filter_complex',
     f'[0:a]volume={gl[outs[0]]:.2f}dB[a];[1:a]volume={gl[outs[1]]:.2f}dB[b];[a][b]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.89:attack=5:release=60[o]',
     '-map', '[o]', '-t', f'{TOTAL:.4f}', '-c:a', 'pcm_f32le', speech_main])

# ---------------- 2) hook (mục 2.3) + đen
B23 = next(b for b in AL['blocks'] if b['e'] == '2.3'); S23 = [s for s in TL['segments'] if s['e'] == '2.3']
H0 = S23[0]['tl_in']; Hv = B23['end']
assert next(b for b in AL['blocks'] if b['e'] == '2.5')['start'] > Hv + 0.15
FADE, HOLD, FIN = 0.65, 0.25, 0.30
H1 = round((Hv + 0.12) * FPS) / FPS; HE = H1 + FADE              # bắt đầu tối dần ngay sau chữ cuối
HP = min(HE, S23[-1]['tl_out'])                                  # hình hook dừng ở cuối cảnh 2.3; phần tối dần còn lại giữ khung cuối
HL = HE - H0 + HOLD                                              # hook + màn đen
FULL = HL + TOTAL
x = load(speech_main)
# HOOK = CHỈ giọng mục 2.3: mặt nạ từ lúc 2.3 bắt đầu đến 0,10 s sau chữ cuối của 2.3; ngoài khoảng đó im lặng tuyệt đối
# (bản v4 cắt theo khung thời gian 96,67–110,65 nên dính 0,3 s đầu câu 2.5 vào lúc tối dần).
seg = x[int(H0 * SR):int(HE * SR)].copy(); m = np.zeros(len(seg), np.float32)
s0 = int(round((B23['start'] - 0.06 - H0) * SR)); e1 = int(round((Hv + 0.10 - H0) * SR)); m[max(0, s0):e1] = 1
f = int(0.03 * SR); m[e1 - f:e1] = np.linspace(1, 0, f)
hook = seg * m
f = int(0.02 * SR); hook[:f] *= np.linspace(0, 1, f)
full = np.concatenate([hook, np.zeros(int(round(HOLD * SR)), np.float32), x])[:int(round(FULL * SR))]
speech = f'{CV}/dialogue_full.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', speech], input=full.tobytes())

# ---------------- 3) nhạc + chuẩn âm lượng
music = f'{WORK}/music_bed_v6.wav'; run(['python3', f'{OUTD}/PROJECT/make_music.py', f'{FULL:.4f}', music])
mixfc = ('[1:a]volume=-22dB[m];[0:a]asplit=2[s][key];'
         '[m][key]sidechaincompress=threshold=0.02:ratio=6:attack=40:release=600:makeup=1[md];'
         '[s][md]amix=inputs=2:duration=first:normalize=0[mx]')
premix = f'{WORK}/premix_v6.wav'
run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', speech, '-i', music, '-filter_complex', mixfc, '-map', '[mx]', '-c:a', 'pcm_s24le', premix])
r = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', premix, '-af', 'loudnorm=I=-16:TP=-2.0:LRA=11:print_format=json', '-f', 'null', '-'],
                   capture_output=True, text=True)
m = json.loads(r.stderr[r.stderr.rfind('{'):r.stderr.rfind('}') + 1])
ln = (f"loudnorm=I=-16:TP=-2.0:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
      f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
audio_final = f'{WORK}/audio_final_v6.wav'
run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', premix, '-af', ln + f',aresample=48000,afade=t=out:st={FULL - 0.8:.4f}:d=0.8', '-c:a', 'pcm_s24le', audio_final])

# ---------------- 4) hình: hook (tối dần) + đen + nội dung chính (hiện dần)
V = f'{WORK}/video_rev.mkv'; final = f'{OUTD}/FINAL/NGU_QUYNH_PODCAST_VOICE_REVISED_FIX.mp4'
fc = (f"[0:v]setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={HE - HP + 0.001:.5f},trim=duration={HE - H0:.5f},"
      f"fade=t=out:st={H1 - H0:.5f}:d={FADE},format=yuv420p,setsar=1[h];"
      f"color=c=black:s=1920x1080:r={FPS}:d={HOLD},format=yuv420p,setsar=1[k];"
      f"[1:v]setpts=PTS-STARTPTS,fade=t=in:st=0:d={FIN},fade=t=out:st={TOTAL - 0.8:.4f}:d=0.8,format=yuv420p,setsar=1[b];[h][k][b]concat=n=3:v=1:a=0[v]")
run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', f'{H0:.5f}', '-t', f'{HP - H0:.5f}', '-i', V, '-i', V, '-i', audio_final, '-filter_complex', fc, '-map', '[v]', '-map', '2:a',
     '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-r', str(FPS),
     '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-shortest', final])
json.dump(dict(hook=dict(tl_in=H0, voice_end=Hv, fade_start=H1, fade=FADE, black_hold=HOLD, fade_in_main=FIN, hook_len=round(HL, 4)),
               full=round(FULL, 4), eq=eqlog), open(f'{OUTD}/PROJECT/mix_v6.json', 'w'), ensure_ascii=False, indent=1)
print('hook', round(HE - H0, 2), 's + đen', HOLD, '-> tổng', round(FULL, 2), 's ->', final)
