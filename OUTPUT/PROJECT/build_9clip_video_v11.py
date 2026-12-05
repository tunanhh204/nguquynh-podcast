"""Hình hoàn chỉnh (chưa tiếng): intro final_demo (khung 0–298) + 9 clip đã xoá ngôi sao 1→9 + outro final_demo (8684–9043).
Vị trí từng clip đo bằng tương quan âm thanh (0,97–1,00) và kiểm tra theo khung (lệch 0 khung). 3 chỗ hở 2/1/3 khung
sau clip 3/5/7 giữ khung cuối của clip trước. Xuất từng đoạn rồi nối (concat demuxer, không nén lại) -> ít bộ nhớ.
Đầu ra: ASSETS/processed/v11/video_9clip_1080p.mp4 (9044 khung @30 fps, H.264 1080p)."""
import glob, os, subprocess
O = '/home/user/nguquynh_tap1/OUTPUT'; W = f'{O}/ASSETS/processed/v11'; os.makedirs(W, exist_ok=True)
VID = glob.glob('/mnt/user-data/uploads/*/final_demo.mp4')[0]
CL = [f'{O}/XOA_NGOI_SAO/1205_4-{i}_khong_ngoi_sao.mp4' for i in range(1, 10)]
STARTS = [299, 1196, 2095, 2996, 3898, 4796, 5695, 6593, 7496]; OUTRO_F, TOTAL_F = 8684, 9044
ENC = ['-c:v', 'libx264', '-preset', 'slow', '-crf', '24', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-r', '30', '-g', '60', '-an']
NORM = 'fps=30,scale=1920:1080:flags=lanczos,setsar=1,format=yuv420p'
def run(c): r = subprocess.run(c, capture_output=True, text=True); assert r.returncode == 0, r.stderr[-1500:]; return r
def nf(p): return int(run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', p]).stdout)
ends = STARTS[1:] + [OUTRO_F]; segs = []
run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', VID, '-vf', f'{NORM},trim=end_frame={STARTS[0]},setpts=PTS-STARTPTS', *ENC, f'{W}/s00.mp4']); segs.append(f'{W}/s00.mp4')
for i, c in enumerate(CL):
    n = nf(c); pad = ends[i] - STARTS[i] - n; assert 0 <= pad <= 3, (i, pad)
    tp = f',tpad=stop_mode=clone:stop={pad}' if pad else ''
    o = f'{W}/s{i + 1:02d}.mp4'
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', c, '-vf', f'setpts=PTS-STARTPTS,{NORM}{tp}', '-frames:v', str(n + pad), *ENC, o]); segs.append(o)
    print('clip', i + 1, 'frames', n, 'pad', pad, flush=True)
run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', VID, '-vf', f'{NORM},trim=start_frame={OUTRO_F}:end_frame={TOTAL_F},setpts=PTS-STARTPTS', *ENC, f'{W}/s10.mp4']); segs.append(f'{W}/s10.mp4')
open(f'{W}/list.txt', 'w').write(''.join(f"file '{s}'\n" for s in segs))
out = f'{W}/video_9clip_1080p.mp4'
run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{W}/list.txt', '-c', 'copy', '-movflags', '+faststart', out])
print('OK', out, nf(out), 'frames')
