"""Xử lý giọng v13 (Lan: mở rộng ngữ điệu 1,15×, treble tối đa +2 dB, nén nhẹ hơn, vang phòng nhỏ hơn 10 dB; Bách giữ nguyên như v12).
Gốc: xử lý giọng v11 (giống chuỗi mix_v7 đã duyệt): EQ theo phổ giọng gốc từng nhân vật, highpass 70 Hz, de-esser, nén nhẹ,
chút không khí phòng thu; cân 2 giọng bằng nhau (-20 LUFS) rồi gộp. Đầu vào/ra đều trên timeline final_demo."""
import json, subprocess, numpy as np
R = '/home/user/nguquynh_tap1'; IN = f'{R}/work/lipsync/v13'; SR = 48000; NS = 9044 * SR // 30
EQ = json.load(open(f'{R}/OUTPUT/PROJECT/mix_v7.json'))['eq']; IR = f'{R}/work/vbee/room_ir.wav'
def run(c): r = subprocess.run(c, capture_output=True, text=True); assert r.returncode == 0, r.stderr[-2000:]; return r
def lufs(p):
    r = subprocess.run(['ffmpeg', '-nostdin', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(r[r.rfind('I:'):].split()[1])
outs = []
def expand_f0(src, dst, k=1.15):
    import parselmouth, soundfile as sf
    from parselmouth.praat import call
    x, sr = sf.read(src, dtype='float64'); x = x if x.ndim == 1 else x.mean(1)
    s = parselmouth.Sound(x, sr); man = call(s, 'To Manipulation', 0.01, 120, 450); pt = call(man, 'Extract pitch tier')
    n = call(pt, 'Get number of points'); ts = [call(pt, 'Get time from index', i) for i in range(1, n + 1)]
    fs = np.array([call(pt, 'Get value at index', i) for i in range(1, n + 1)]); med = float(np.median(fs))
    p2 = call('Create PitchTier', 'p', s.xmin, s.xmax)
    for t, f in zip(ts, fs): call(p2, 'Add point', t, float(med * (f / med) ** k))
    call([man, p2], 'Replace pitch tier'); y = call(man, 'Get resynthesis (overlap-add)').values[0]
    sf.write(dst, y[:len(x)].astype(np.float32), sr, subtype='FLOAT')
for spk in ['lan', 'bach']:
    src = f'{IN}/aligned_{spk}.wav'
    eq = EQ[spk]
    if spk == 'lan':
        expand_f0(src, f'{IN}/aligned_lan_f0.wav'); src = f'{IN}/aligned_lan_f0.wav'
        eq = {b: min(v, 2.0) for b, v in eq.items()}
    fe = 'firequalizer=gain_entry=\'' + ';'.join(f'entry({b},{v:.2f})' for b, v in eq.items()) + '\''
    g = -20 - lufs(src)
    comp = ('acompressor=threshold=-22dB:ratio=1.6:attack=20:release=250:makeup=1.3:knee=8' if spk == 'lan' else
            'acompressor=threshold=-24dB:ratio=2:attack=15:release=200:makeup=1.5:knee=6')
    chain = f'volume={g:.2f}dB,highpass=f=70,{fe},deesser=i=0.25:m=0.5:f=0.5,{comp}'
    wet = -30 if spk == 'lan' else -20
    o = f'{IN}/voice_{spk}_proc.wav'
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', src, '-i', IR, '-filter_complex',
         f'[0:a]{chain},asplit=2[d][w0];[w0][1:a]afir=dry=10:wet=10[w];[w]volume={wet}dB[wl];[d][wl]amix=inputs=2:normalize=0:duration=first[o]',
         '-map', '[o]', '-c:a', 'pcm_f32le', '-ar', str(SR), o]); outs.append(o)
gl = {o: -20 - lufs(o) for o in outs}
out = f'{IN}/voice_track_v13.wav'
run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', outs[0], '-i', outs[1], '-filter_complex',
     f'[0:a]volume={gl[outs[0]]:.2f}dB[a];[1:a]volume={gl[outs[1]]:.2f}dB[b];[a][b]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.89:attack=5:release=60,apad[o]',
     '-map', '[o]', '-t', f'{9044 / 30:.6f}', '-c:a', 'pcm_f32le', out])
print('OK', out, lufs(out))
