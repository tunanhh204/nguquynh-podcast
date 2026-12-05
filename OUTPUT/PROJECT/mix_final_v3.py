"""Hoàn thiện bản V2 + giọng Vbee:
 1) Xử lý giọng kiểu podcast cho từng người (sau align_voice_v3.py): cân âm lượng 2 giọng bằng nhau, lọc ù, bớt đục,
    ấm nhẹ (low-shelf), bớt chói/xì (EQ + de-esser), nén nhẹ cho giọng đều – mềm, phòng thu nhỏ rất nhẹ (IR tổng hợp).
 2) Nhạc nền (ducking theo giọng) + chuẩn -16 LUFS / -2 dBTP.
 3) Hình: hook (vd14 – câu 2.3 giật gân) + video_rev.mkv (bản hình V2) -> FINAL/NGU_QUYNH_PODCAST_V2_VBEE.mp4
"""
import json, subprocess, numpy as np
ROOT = '/home/user/nguquynh_tap1'; OUTD = f'{ROOT}/OUTPUT'; VB = f'{ROOT}/work/vbee'; SR = 48000; FPS = 24
WORK = f'{OUTD}/ASSETS/processed/segments_v3'
AL = json.load(open(f'{OUTD}/PROJECT/voice_align_v3.json')); CFG = json.load(open(f'{OUTD}/PROJECT/voice_cfg.json'))
TOTAL = AL['total']; H = CFG['hook']
def run(c): r = subprocess.run(c, capture_output=True, text=True); assert r.returncode == 0, r.stderr[-2000:]; return r
def lufs(p):
    r = subprocess.run(['ffmpeg', '-nostdin', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(r[r.rfind('I:'):].split()[1])

# phòng thu nhỏ: IR tổng hợp (phản xạ sớm + đuôi tắt dần ~0,28 s, cắt bớt cao)
rng = np.random.default_rng(7); n = int(0.35 * SR); t = np.arange(n) / SR
ir = rng.standard_normal(n) * np.exp(-t / 0.045) * 0.6
for d, g in [(0.007, 0.5), (0.013, 0.35), (0.021, 0.25)]: ir[int(d * SR)] += g
ir = np.convolve(ir, np.ones(12) / 12, 'same'); ir[0] = 0; ir /= np.abs(ir).sum() / 2
p = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_f32le', f'{VB}/room_ir.wav'],
                   input=ir.astype(np.float32).tobytes()); assert p.returncode == 0

FX = {  # (ấm low-shelf dB, bớt đục 250 Hz dB)
    'lan': (1.5, -2.0),
    'bach': (2.5, -2.5),
}
outs = []
for spk, (warm, mud) in FX.items():
    src = f'{VB}/aligned_{spk}.wav'; g = -20 - lufs(src)
    chain = (f'volume={g:.2f}dB,highpass=f=75,lowshelf=f=140:g={warm},equalizer=f=250:t=q:w=1.2:g={mud},'
             f'equalizer=f=3200:t=q:w=1.0:g=1.0,equalizer=f=6500:t=q:w=1.4:g=-2.0,highshelf=f=11000:g=-1.5,'
             f'deesser=i=0.35:m=0.5:f=0.5,acompressor=threshold=-24dB:ratio=2.5:attack=12:release=180:makeup=2:knee=6')
    o = f'{VB}/voice_{spk}_podcast.wav'
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', src, '-i', f'{VB}/room_ir.wav', '-filter_complex',
         f'[0:a]{chain},asplit=2[d][w0];[w0][1:a]afir=dry=10:wet=10[w];[w]volume=-17dB[wl];[d][wl]amix=inputs=2:normalize=0:duration=first[o]',
         '-map', '[o]', '-c:a', 'pcm_f32le', '-ar', str(SR), o])
    outs.append(o); print(spk, f'gain {g:+.1f} dB ->', round(lufs(o), 1), 'LUFS')
speech = f'{VB}/dialogue_v2.wav'
run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', outs[0], '-i', outs[1], '-filter_complex',
     '[0:a][1:a]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.89:attack=5:release=60[o]', '-map', '[o]',
     '-t', f'{TOTAL:.4f}', '-c:a', 'pcm_s24le', speech])

music = f'{WORK}/music_bed_vbee.wav'; run(['python3', f'{OUTD}/PROJECT/make_music.py', f'{TOTAL:.4f}', music])
mixfc = ('[1:a]volume=-21dB[m];[0:a]asplit=2[s][key];'
         '[m][key]sidechaincompress=threshold=0.02:ratio=6:attack=40:release=600:makeup=1[md];'
         '[s][md]amix=inputs=2:duration=first:normalize=0[mx]')
premix = f'{WORK}/premix_vbee.wav'
run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', speech, '-i', music, '-filter_complex', mixfc, '-map', '[mx]', '-c:a', 'pcm_s24le', premix])
r = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', premix, '-af', 'loudnorm=I=-16:TP=-2.0:LRA=11:print_format=json', '-f', 'null', '-'],
                   capture_output=True, text=True)
m = json.loads(r.stderr[r.stderr.rfind('{'):r.stderr.rfind('}') + 1])
ln = (f"loudnorm=I=-16:TP=-2.0:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
      f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
audio_final = f'{WORK}/audio_final_vbee.wav'
run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', premix, '-af', ln + ',aresample=48000', '-c:a', 'pcm_s24le', audio_final])

final = f'{OUTD}/FINAL/NGU_QUYNH_PODCAST_V2_VBEE.mp4'
run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', f"{H['src_in']}", '-t', f"{H['len']}", '-i', f"{ROOT}/source_clips/{H['c']}.mp4",
     '-i', f'{WORK}/video_rev.mkv', '-i', audio_final, '-filter_complex',
     f"[0:v]setpts=PTS-STARTPTS,fps={FPS},scale=1920:1080,format=yuv420p,setsar=1[h];[1:v]setpts=PTS-STARTPTS,format=yuv420p,setsar=1[b];[h][b]concat=n=2:v=1:a=0[v]",
     '-map', '[v]', '-map', '2:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-r', str(FPS),
     '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-shortest', final])
print('->', final)
