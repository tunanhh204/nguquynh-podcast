"""Xử lý giọng v11 (giống chuỗi mix_v7 đã duyệt): EQ theo phổ giọng gốc từng nhân vật, highpass 70 Hz, de-esser, nén nhẹ,
chút không khí phòng thu; cân 2 giọng bằng nhau (-20 LUFS) rồi gộp. Đầu vào/ra đều trên timeline final_demo."""
import json, subprocess, numpy as np
R = '/home/user/nguquynh_tap1'; IN = f'{R}/work/lipsync/v11'; SR = 48000; NS = 9044 * SR // 30
EQ = json.load(open(f'{R}/OUTPUT/PROJECT/mix_v7.json'))['eq']; IR = f'{R}/work/vbee/room_ir.wav'
def run(c): r = subprocess.run(c, capture_output=True, text=True); assert r.returncode == 0, r.stderr[-2000:]; return r
def lufs(p):
    r = subprocess.run(['ffmpeg', '-nostdin', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(r[r.rfind('I:'):].split()[1])
outs = []
for spk in ['lan', 'bach']:
    src = f'{IN}/aligned_{spk}.wav'
    fe = 'firequalizer=gain_entry=\'' + ';'.join(f'entry({b},{v:.2f})' for b, v in EQ[spk].items()) + '\''
    g = -20 - lufs(src)
    chain = (f'volume={g:.2f}dB,highpass=f=70,{fe},deesser=i=0.25:m=0.5:f=0.5,'
             f'acompressor=threshold=-24dB:ratio=2:attack=15:release=200:makeup=1.5:knee=6')
    o = f'{IN}/voice_{spk}_proc.wav'
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', src, '-i', IR, '-filter_complex',
         f'[0:a]{chain},asplit=2[d][w0];[w0][1:a]afir=dry=10:wet=10[w];[w]volume=-20dB[wl];[d][wl]amix=inputs=2:normalize=0:duration=first[o]',
         '-map', '[o]', '-c:a', 'pcm_f32le', '-ar', str(SR), o]); outs.append(o)
gl = {o: -20 - lufs(o) for o in outs}
out = f'{IN}/voice_track_v11.wav'
run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', outs[0], '-i', outs[1], '-filter_complex',
     f'[0:a]volume={gl[outs[0]]:.2f}dB[a];[1:a]volume={gl[outs[1]]:.2f}dB[b];[a][b]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.89:attack=5:release=60,apad[o]',
     '-map', '[o]', '-t', f'{9044 / 30:.6f}', '-c:a', 'pcm_f32le', out])
print('OK', out, lufs(out))
