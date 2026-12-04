"""PROJECT DỰNG – Ngư Quỳnh Foods Podcast Tập 1.
Nguồn sự thật của bản dựng là EDIT (bên dưới). Chạy:  python3 build_edit.py
Bước: 1) cắt từng đoạn (khớp khung 24fps, tiếng & hình cùng mốc) 2) nối 3) chồng hình (vd18, bản đồ)
      4) mix nhạc nền (ducking) + chuẩn hóa -16 LUFS 5) xuất FINAL.
Clip gốc trong source_clips/ chỉ được ĐỌC, không bao giờ ghi.
Muốn chèn clip mới (nhóm A/B) sau này: thêm phần tử vào EDIT ở đúng vị trí (xem PENDING) rồi chạy lại.
"""
import json, os, subprocess, sys, math, re
ROOT = '/home/user/nguquynh_tap1'; SRC = f'{ROOT}/source_clips'; OUTD = f'{ROOT}/OUTPUT'
WORK = f'{OUTD}/ASSETS/processed/segments'; os.makedirs(WORK, exist_ok=True)
FPS = 24
F = lambda t: round(t * FPS) / FPS            # khớp mốc vào lưới khung hình
P = 1.15                                      # hệ số punch-in (đổi góc giả lập)

# ---------------------------------------------------------------- EDIT DECISION LIST
# a_in/a_out: đoạn dùng trong clip nguồn (giây). cuts: các khoảng bị BỎ (cả hình & tiếng trừ khi vo_only).
# zoom: hệ số cho cả đoạn; zoom_after_cut: hệ số cho phần SAU điểm cắt đầu tiên (che jump-cut).
# video: thay hình bằng file khác (tiếng vẫn của clip). vo_only: cắt chỉ áp vào tiếng (B-roll có giọng đọc).
EDIT = [
 dict(e='1.1', c='vd1', a_in=0.45, a_out=6.84),
 dict(e='1.1', c='vd2', a_in=0.48, a_out=9.66, zoom=P),
 dict(e='1.2', c='vd3', a_in=0.42, a_out=7.00),
 dict(e='1.2', c='vd4', a_in=0.53, a_out=10.03, zoom=P),
 dict(e='1.3', c='line_003', a_in=0.00, a_out=14.49),
 dict(e='1.4', c='line_004', a_in=1.03, a_out=8.91, zoom=P),
 dict(e='1.5', c='vd8', a_in=0.17, a_out=9.99),
 dict(e='1.6', c='line_006', a_in=1.04, a_out=10.00, zoom=P),
 dict(e='1.7', c='vd10', a_in=0.38, a_out=9.99),
 dict(e='1.8', c='vd11', a_in=0.93, a_out=7.04),
 dict(e='2.1', c='line_009', a_in=0.88, a_out=9.78),
 dict(e='2.2', c='line_010', a_in=0.65, a_out=4.70),
 dict(e='2.3', c='vd13', a_in=0.49, a_out=4.99),
 dict(e='2.3', c='vd14', a_in=0.10, a_out=9.92),          # vd14.mp4 = video.mp4
 # PENDING 2.4 (nhóm A) – chèn tại đây
 dict(e='2.5', c='vd15', a_in=0.00, a_out=9.99),
 dict(e='2.6', c='line_013', a_in=0.48, a_out=6.97),
 dict(e='2.7', c='vd17', a_in=0.97, a_out=9.86),
 dict(e='2.8', c='vd19', a_in=0.00, a_out=5.14),
 dict(e='2.9', c='line_016', a_in=0.46, a_out=9.51),
 dict(e='2.10', c='line_017', a_in=0.42, a_out=8.77, zoom=P),
 # PENDING 2.11, 3.1 (nhóm A)
 dict(e='3.2', c='line_018', a_in=0.30, a_out=6.25, cuts=[(2.75, 3.00)], vo_only=True),   # bỏ chữ "dần" lặp
 dict(e='3.2', c='line_019', a_in=0.28, a_out=6.00, video=f'{OUTD}/ASSETS/processed/c5_map.mp4'),  # bản đồ C5 (che viền đen)
 dict(e='3.3', c='line_020', a_in=0.52, a_out=5.80),
 dict(e='3.4', c='line_021', a_in=0.22, a_out=13.41),
 # PENDING 3.5, 3.6 (nhóm A)
 dict(e='3.7', c='line_022', a_in=1.02, a_out=12.03),
 dict(e='3.8', c='line_023', a_in=0.34, a_out=11.47, cuts=[(8.5417, 9.2917)], zoom_after_cut=P),  # bỏ "và lưu giữ" lặp
 dict(e='4.1', c='line_024', a_in=0.76, a_out=7.83),
 dict(e='4.2', c='line_025', a_in=0.30, a_out=6.17),       # chỉ câu 1 (câu 2 của line_025 lỗi lời) – PENDING nhóm B
 # PENDING 4.3, 4.4 (nhóm A)
 dict(e='4.5', c='line_026', a_in=0.01, a_out=12.55),      # "…thơm ngọt ấy?" – nguyên trạng, đã xác minh
 dict(e='4.6', c='line_027', a_in=0.67, a_out=6.10),
 dict(e='5.1', c='line_028', a_in=0.42, a_out=6.34),
 dict(e='5.2', c='line_029', a_in=0.98, a_out=13.39, cuts=[(8.50, 9.00)], zoom_after_cut=P),       # bỏ "nhấn" lặp
 dict(e='5.3', c='line_030', a_in=0.98, a_out=7.00),
]
# Hình chồng (chỉ hình): vd18 lên vd17 từ nguồn vd17 5,60s; kéo dài 0,50s sang đầu vd19 (J-cut che đoạn quay đầu)
OVERLAYS = [dict(c='vd18', src_in=0.0, on='vd17', on_src_t=5.60, extend_into_next=0.50)]
PENDING = {'2.4': 'A', '2.11': 'A', '3.1': 'A', '3.5': 'A', '3.6': 'A', '4.3': 'A', '4.4': 'A', '4.2(câu 2)': 'B'}

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print(' '.join(cmd)); print(r.stderr[-3000:]); sys.exit(1)
    return r

def loud(c, a, b):
    r = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-ss', str(a), '-t', str(b - a), '-i', f'{SRC}/{c}.mp4',
                        '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True)
    m = re.findall(r'I:\s+(-?[\d.]+) LUFS', r.stderr); return float(m[-1])

def vdur(c):   # độ dài hình nguồn (khung nguyên) – không cho tiếng dài hơn hình, tránh lệch nối 1 khung
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-count_frames', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', f'{SRC}/{c}.mp4'], capture_output=True, text=True)
    return int(r.stdout.strip()) / FPS

def zoomf(z):
    if not z or z == 1: return ''
    return (f",crop=iw/{z}:ih/{z}:(iw-iw/{z})/2:(ih-ih/{z})*0.42,scale=1920:1080:flags=lanczos")

# ---------------------------------------------------------------- 1) cắt đoạn
segs = []; T = 0.0; layout = []
for k, it in enumerate(EDIT):
    a0, a1 = F(it['a_in']), min(F(it['a_out']), vdur(it['c'])); cuts = [(F(x) if not it.get('vo_only') else x, F(y) if not it.get('vo_only') else y) for x, y in it.get('cuts', [])]
    pieces = []; s = a0
    for x, y in cuts: pieces.append((s, x)); s = y
    pieces.append((s, a1))
    gain = -20.0 - loud(it['c'], a0, a1)
    alen = sum(b - a for a, b in pieces)
    out = f'{WORK}/{k:02d}_{it["e"]}_{it["c"]}.mkv'
    vsrc = it.get('video', f'{SRC}/{it["c"]}.mp4')
    fc = []; vl = []; al = []
    for j, (a, b) in enumerate(pieces):
        fa = f'atrim=start={a:.5f}:end={b:.5f},asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.008,afade=t=out:st={b - a - 0.008:.5f}:d=0.008'
        fc.append(f'[0:a]{fa}[a{j}]'); al.append(f'[a{j}]')
        if not it.get('vo_only') and 'video' not in it:
            z = it.get('zoom') or (it.get('zoom_after_cut') if j > 0 else None)
            fc.append(f'[0:v]trim=start={a:.5f}:end={b:.5f},setpts=PTS-STARTPTS{zoomf(z)},fps={FPS},format=yuv420p[v{j}]'); vl.append(f'[v{j}]')
    if it.get('vo_only') or 'video' in it:     # hình liền mạch, dài đúng bằng tiếng
        nfr = round(alen * FPS); vs = 0.0 if 'video' in it else a0
        fc.append(f'[1:v]trim=start={vs:.5f},setpts=PTS-STARTPTS{zoomf(it.get("zoom"))},fps={FPS},trim=end_frame={nfr},format=yuv420p[v0]'); vl = ['[v0]']
    fc.append(f'{"".join(vl)}concat=n={len(vl)}:v=1:a=0[vv]')
    fc.append(f'{"".join(al)}concat=n={len(al)}:v=0:a=1,volume={gain:.2f}dB,aformat=channel_layouts=stereo[aa]')
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', f'{SRC}/{it["c"]}.mp4']
    if it.get('vo_only') or 'video' in it: cmd += ['-i', vsrc]
    cmd += ['-filter_complex', ';'.join(fc), '-map', '[vv]', '-map', '[aa]', '-c:v', 'libx264', '-crf', '10', '-preset', 'fast',
            '-g', '24', '-r', str(FPS), '-c:a', 'pcm_s16le', '-ar', '48000', out]
    sig = json.dumps(cmd[1:], sort_keys=True); sigf = out + '.sig'
    if not (os.path.exists(out) and os.path.exists(sigf) and open(sigf).read() == sig):
        run(cmd); open(sigf, 'w').write(sig)
    d = float(run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-count_frames', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', out]).stdout.strip()) / FPS
    layout.append(dict(e=it['e'], c=it['c'], tl_in=round(T, 4), tl_out=round(T + d, 4), dur=round(d, 4), a_in=a0, a_out=a1,
                       pieces=pieces, gain_db=round(gain, 2), zoom=it.get('zoom'), zoom_after_cut=it.get('zoom_after_cut'),
                       video=os.path.basename(it['video']) if 'video' in it else None, vo_only=bool(it.get('vo_only'))))
    segs.append(out); T += d
    print(f"{it['e']:5s} {it['c']:9s} tl {layout[-1]['tl_in']:7.2f}-{layout[-1]['tl_out']:7.2f}  gain {gain:+.1f} dB  audio {alen:.3f}s video {d:.3f}s")

# ---------------------------------------------------------------- 2) nối
lst = f'{WORK}/concat.txt'; open(lst, 'w').write(''.join(f"file '{s}'\n" for s in segs))
joined = f'{WORK}/joined.mkv'
run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', joined])
TOTAL = T

# ---------------------------------------------------------------- 3) chồng hình
ov_args = []; fcv = '[0:v]null[b0]'; last = 'b0'; ovinfo = []
for n, ov in enumerate(OVERLAYS, 1):
    host = next(i for i, L in enumerate(layout) if L['c'] == ov['on'])
    Lh = layout[host]; t0 = Lh['tl_in'] + (F(ov['on_src_t']) - Lh['a_in']); t1 = Lh['tl_out'] + ov.get('extend_into_next', 0)
    t0, t1 = F(t0), F(t1); dur = t1 - t0
    ov_args += ['-i', f'{SRC}/{ov["c"]}.mp4']
    fcv += f';[{n}:v]trim=start={ov["src_in"]}:duration={dur:.5f},setpts=PTS-STARTPTS+{t0:.5f}/TB,fps={FPS},format=yuv420p[o{n}]'
    fcv += f";[{last}][o{n}]overlay=enable='between(t,{t0:.5f},{t1 - 0.001:.5f})':eof_action=pass[b{n}]"; last = f'b{n}'
    ovinfo.append(dict(c=ov['c'], tl_in=round(t0, 4), tl_out=round(t1, 4), src_in=ov['src_in'], src_out=round(ov['src_in'] + dur, 4)))
video_final = f'{WORK}/video_overlaid.mkv'
run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', joined] + ov_args + ['-filter_complex', fcv, '-map', f'[{last}]',
     '-c:v', 'libx264', '-crf', '10', '-preset', 'fast', '-r', str(FPS), video_final])

# ---------------------------------------------------------------- 4) âm thanh: nhạc + ducking + loudnorm
speech = f'{WORK}/speech.wav'; music = f'{OUTD}/ASSETS/music/music_bed.wav'
run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', joined, '-map', '0:a', '-c:a', 'pcm_s16le', speech])
if not os.path.exists(music) or abs(float(run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', music]).stdout) - TOTAL) > 0.05:
    run(['python3', f'{OUTD}/PROJECT/make_music.py', f'{TOTAL:.4f}', music])
mixfc = ('[1:a]volume=-21dB[m];[0:a]asplit=2[s][key];'
         '[m][key]sidechaincompress=threshold=0.02:ratio=6:attack=40:release=600:makeup=1[md];'
         '[s][md]amix=inputs=2:duration=first:normalize=0[mx]')
premix = f'{WORK}/premix.wav'
run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', speech, '-i', music, '-filter_complex', mixfc, '-map', '[mx]', '-c:a', 'pcm_s24le', premix])
r = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', premix, '-af', 'loudnorm=I=-16:TP=-2.0:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True)
m = json.loads(r.stderr[r.stderr.rfind('{'):r.stderr.rfind('}') + 1])
ln = (f"loudnorm=I=-16:TP=-2.0:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
      f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
audio_final = f'{WORK}/audio_final.wav'
run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', premix, '-af', ln + ',aresample=48000', '-c:a', 'pcm_s24le', audio_final])

# ---------------------------------------------------------------- 5) xuất
final = f'{OUTD}/FINAL/NGU_QUYNH_FOODS_PODCAST_FINAL.mp4'
run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', video_final, '-i', audio_final, '-map', '0:v', '-map', '1:a',
     '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-r', str(FPS),
     '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-shortest', final])
json.dump(dict(fps=FPS, total=round(TOTAL, 4), segments=layout, overlays=ovinfo, pending=PENDING),
          open(f'{OUTD}/PROJECT/timeline_render.json', 'w'), ensure_ascii=False, indent=1)
# EDL CMX3600 (V+A1) để mở trong NLE
def tc(t):
    fr = round(t * FPS); return f'{fr // (3600 * FPS):02d}:{fr // (60 * FPS) % 60:02d}:{fr // FPS % 60:02d}:{fr % FPS:02d}'
L = ['TITLE: NGU_QUYNH_FOODS_PODCAST_TAP1', 'FCM: NON-DROP FRAME', '']; ev = 1
for S in layout:
    t = S['tl_in']
    for a, b in S['pieces']:
        reel = (S['video'] or S['c'])[:8].upper()
        L.append(f'{ev:03d}  {reel:8s} AA/V  C        {tc(a)} {tc(b)} {tc(t)} {tc(t + b - a)}')
        L.append(f'* FROM CLIP NAME: {S["c"]}.mp4  (DOCX {S["e"]})'); ev += 1; t += b - a
for O in ovinfo:
    L.append(f'{ev:03d}  {O["c"].upper():8s} V     C        {tc(O["src_in"])} {tc(O["src_out"])} {tc(O["tl_in"])} {tc(O["tl_out"])}')
    L.append(f'* FROM CLIP NAME: {O["c"]}.mp4  (OVERLAY V2)'); ev += 1
open(f'{OUTD}/PROJECT/NGU_QUYNH_TAP1.edl', 'w').write('\n'.join(L) + '\n')
print('TOTAL', round(TOTAL, 3), 's  ->', final)
