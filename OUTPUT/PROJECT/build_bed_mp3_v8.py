"""Âm thanh nền: nhạc INTRO + nhạc series (giữa) + nhạc OUTRO -> MP3 dài đúng 00:05:01:14.
Dùng: python3 build_bed_mp3_v8.py <fps> <out.mp3> [bài_nhạc] [tên] [giây_chồng_outro]   (fps 24 = khung video chính; 30 = khung intro/outro)
  intro   0 s – 10 s (nguyên bản)
  nhạc    vào từ 9,5 s (fade-in 0,5 s, lúc đuôi intro đã tắt), kéo dài bằng vòng lặp theo phách, đoạn kết tự nhiên của bài rơi đúng vào đầu outro
  outro   12 s cuối (nguyên bản), kết thúc đúng tại tổng thời lượng
Mỗi phần chuẩn -16 LUFS / <= -2 dBTP để chuyển đoạn đều tiếng.
"""
import json, subprocess, sys, numpy as np
ROOT = '/home/user/nguquynh_tap1'; O = f'{ROOT}/OUTPUT'; W = f'{O}/ASSETS/processed/bed_v8'; SR = 48000
FPS = int(sys.argv[1]); OUT = sys.argv[2]
subprocess.run(['mkdir', '-p', W], check=True)
INTRO, OUTRO = f'{O}/ASSETS/intro_outro/intro.mp4', f'{O}/ASSETS/intro_outro/outro.mp4'
SONG = sys.argv[3] if len(sys.argv) > 3 else f'{O}/MUSIC/NHAC_NEN_SERIES_The_Color_of_the_Barrel_4m35s.wav'
TAG = sys.argv[4] if len(sys.argv) > 4 else 'series'
TOTAL = 5 * 60 + 1 + 14 / FPS; NS = round(TOTAL * SR)
M_IN, M_OVER = 9.5, (float(sys.argv[5]) if len(sys.argv) > 5 else 5.0)                    # nhạc vào ở 9,5 s; đuôi tắt dần của bài chồng 5 s dưới đầu outro (không hụt tiếng)
O0 = TOTAL - 12.0

def run(c): r = subprocess.run(c, capture_output=True, text=True); assert r.returncode == 0, r.stderr[-2000:]; return r
def load(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()
def loudnorm(src, dst, I=-16, TP=-2.0):
    r = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', src, '-af', f'loudnorm=I={I}:TP={TP}:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = json.loads(r[r.rfind('{'):r.rfind('}') + 1])
    ln = (f"loudnorm=I={I}:TP={TP}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', src, '-af', ln + ',aresample=48000', '-ac', '2', '-c:a', 'pcm_f32le', dst])
    return float(m['input_i'])

mlen = O0 + M_OVER - M_IN
bed_raw = f'{W}/bed_{TAG}_{FPS}.wav'
lp = json.loads(run(['python3', f'{O}/PROJECT/loop_music.py', SONG, bed_raw, f'{mlen:.4f}', '0']).stdout.strip().splitlines()[-1])
ia, oa, ba = f'{W}/intro.wav', f'{W}/outro.wav', f'{W}/bed_{TAG}_{FPS}_ln.wav'
ALIGN = float(sys.argv[6]) if len(sys.argv) > 6 else None      # (tuỳ chọn) chữ cuối/đuôi bài tắt hẳn (-50 dB) tại outro + ALIGN giây
stretch = 1.0
if ALIGN is not None:
    y = load(bed_raw).mean(1); hop = SR // 100
    env = 20 * np.log10(np.sqrt(np.convolve(y ** 2, np.ones(hop) / hop, 'same')[::hop]) + 1e-9)
    t_end = (np.where(env > -50)[0][-1] + 1) / 100                # điểm bài thực sự hết tiếng trong file đã lặp
    want = O0 + ALIGN - M_IN; stretch = want / t_end                # kéo giãn nhẹ, giữ cao độ (rubberband)
    assert abs(stretch - 1) < 0.02, stretch
    st = f'{W}/bed_{TAG}_{FPS}_st.wav'
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', bed_raw, '-af', f'rubberband=tempo={1 / stretch:.6f}:pitch=1:formant=preserved',
         '-c:a', 'pcm_f32le', st]); bed_raw = st
    mlen = max(mlen, want + 0.5)
li = loudnorm(INTRO, ia); lo = loudnorm(OUTRO, oa); lb = loudnorm(bed_raw, ba)

out = np.zeros((NS, 2), np.float32)
def place(x, t0, fin=0.0):
    if fin: k = round(fin * SR); x[:k] *= np.sin(np.linspace(0, np.pi / 2, k))[:, None]
    i = round(t0 * SR); j = min(NS, i + len(x)); out[i:j] += x[:j - i]
intro = load(ia)[:round(10 * SR)]; place(intro, 0)
place(load(ba)[:round(mlen * SR)], M_IN, fin=0.5)   # phần thừa sau outro (nếu có) chỉ là im lặng
outro = load(oa)[:round(12 * SR)]; place(outro, O0, fin=0.03)
pk = float(np.abs(out).max()); assert pk < 0.95, pk
wav = f'{W}/bed_full_{TAG}_{FPS}.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', wav], input=out.tobytes(), check=True)
# MP3 CBR 320k; LAME ghi thẻ độ trễ/đệm (Xing/LAME) nên trình phát đọc đúng độ dài mẫu
run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', wav, '-c:a', 'libmp3lame', '-b:a', '320k', '-ar', str(SR), '-write_xing', '1',
     '-metadata', f'title=Ngu Quynh Foods Podcast Tap 1 - am thanh nen (intro + {TAG} + outro)', OUT])
json.dump(dict(fps=FPS, total_s=round(TOTAL, 6), samples=NS, music_in=M_IN, outro_start=round(O0, 6), loop=lp,
               src_lufs=dict(intro=li, outro=lo, music=lb), stretch=round(stretch, 5), peak=pk), open(f'{O}/PROJECT/bed_v8_{FPS}.json' if TAG == 'series' else f'{O}/PROJECT/bed_v8_{TAG}_{FPS}.json', 'w'), ensure_ascii=False, indent=1)
print('OK', OUT, TOTAL)
