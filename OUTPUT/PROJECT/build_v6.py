"""PROJECT DỰNG BẢN SỬA V2 – Ngư Quỳnh Foods Podcast Tập 1 (theo góp ý lần 2).
Chạy:  python3 plan_cuts_v3.py && python3 build_v3.py      (các bản trước giữ nguyên)
V2: chỉ cắt thẳng (không hòa tan/hiệu ứng, trừ B-roll dẫn chứng); điểm cắt theo khẩu hình + khớp dáng người (cuts_v3.json);
    mỗi nhân vật đứng đúng một vị trí cố định trong mọi cảnh cùng loại (framing_v3.py).
    VOICE_LAN / VOICE_BACH: khi có giọng Vbee, tiếng thoại được thay bằng align_voice_v3.py (bước sau).
Quy tắc khung hình của bản sửa:
  * Chỉ 2 cỡ cảnh: RỘNG (W, 2 người) và CẬN (CU, 1 người). Không trung cảnh, không zoom động, không punch-in.
  * Mỗi clip một khung TĨNH tính riêng từ vị trí/kích thước mặt đo trên chính clip đó
    (work/faces_wide_full.json, work/faces_cu_full.json) để mọi cảnh rộng cùng cỡ, mọi cảnh cận cùng cỡ mặt.
  * Tỷ lệ 16:9 1920x1080 giữ nguyên (crop đúng 16:9 rồi scale lanczos).
  * Hai đoạn nối cùng góc, cùng người nói (vd1→vd2, vd3→vd4, chỗ cắt trong 3.8 và 5.2) dùng hòa tan 6 khung
    thay cho punch-in; mọi chỗ khác cắt thẳng. Tiếng luôn cắt thẳng đúng mốc câu (không kéo giãn, không lặp).
Clip gốc trong source_clips/ chỉ được ĐỌC.
"""
import json, os, subprocess, sys, math, re, statistics as st
ROOT = '/home/user/nguquynh_tap1'; SRC = f'{ROOT}/source_clips'; OUTD = f'{ROOT}/OUTPUT'
WORK = f'{OUTD}/ASSETS/processed/segments_v6'; os.makedirs(WORK, exist_ok=True)
FPS = 24
F = lambda t: round(t * FPS) / FPS
DISS = 6                                      # khung hòa tan ở các mối nối cùng góc

EDIT = [
 dict(e='1.1', c='vd1', a_in=0.45, a_out=6.84),
 dict(e='1.1', c='vd2', a_in=0.48, a_out=9.66),
 dict(e='1.2', c='vd3', a_in=0.42, a_out=7.00),
 dict(e='1.2', c='vd4', a_in=0.53, a_out=10.03),
 dict(e='1.3', c='line_003', a_in=0.00, a_out=14.49),
 dict(e='1.4', c='line_004', a_in=1.03, a_out=8.91),
 dict(e='1.5', c='vd8', a_in=0.17, a_out=9.99),
 dict(e='1.6', c='line_006', a_in=1.04, a_out=9.125),   # REVISED: lời hết 8,85s; bỏ 0,9s lặng + tiếng nhiễu cuối clip (khoảng nghỉ đổi lượt còn ~0,45s)
 dict(e='1.7', c='vd10', a_in=0.25, a_out=9.99),      # REVISED: lùi điểm vào 0,13s – giữ trọn hơi đầu câu
 dict(e='1.8', c='vd11', a_in=0.93, a_out=7.04),
 dict(e='2.1', c='line_009', a_in=0.88, a_out=9.78),
 dict(e='2.2', c='line_010', a_in=0.65, a_out=4.70),
 dict(e='2.3', c='vd13', a_in=0.49, a_out=4.99),
 dict(e='2.3', c='vd14', a_in=0.10, a_out=9.92),          # vd14.mp4 = video.mp4
 # PENDING 2.4 (nhóm A) – chèn tại đây
 dict(e='2.5', c='vd15', a_in=0.00, a_out=9.99),
 dict(e='2.6', c='line_013', a_in=0.48, a_out=6.97),
 dict(e='2.7', c='vd17', a_in=1.1667, a_out=9.86),    # REVISED: bỏ 5 khung đầu – nguồn vd17 nhảy khung ở 1,158s (trước tiếng nói 1,25s)
 dict(e='2.8', c='vd19', a_in=0.00, a_out=5.14),
 dict(e='2.9', c='line_016', a_in=0.46, a_out=9.51),
 dict(e='2.10', c='line_017', a_in=0.42, a_out=8.77),
 # PENDING 2.11, 3.1 (nhóm A)
 dict(e='3.2', c='line_018', a_in=0.30, a_out=6.25, cuts=[(2.75, 3.00)], vo_only=True),   # bỏ chữ "dần" lặp
 dict(e='3.2', c='line_019', a_in=0.28, a_out=6.00, video=f'{OUTD}/ASSETS/processed/c5_map.mp4'),  # bản đồ C5 (che viền đen)
 dict(e='3.3', c='line_020', a_in=0.52, a_out=5.80),
 dict(e='3.4', c='line_021', a_in=0.22, a_out=13.41),
 # PENDING 3.5, 3.6 (nhóm A)
 dict(e='3.7', c='line_022', a_in=1.02, a_out=12.03),
 dict(e='3.8', c='line_023', a_in=0.34, a_out=11.47, cuts=[(8.5417, 9.2917)]),  # bỏ "và lưu giữ" lặp
 dict(e='4.1', c='line_024', a_in=0.76, a_out=7.83),
 dict(e='4.2', c='line_025', a_in=0.30, a_out=6.17),       # chỉ câu 1 (câu 2 của line_025 lỗi lời) – PENDING nhóm B
 # PENDING 4.3, 4.4 (nhóm A)
 dict(e='4.5', c='line_026', a_in=0.01, a_out=12.55),      # "…thơm ngọt ấy?" – nguyên trạng, đã xác minh
 dict(e='4.6', c='line_027', a_in=0.67, a_out=6.10),
 dict(e='5.1', c='line_028', a_in=0.42, a_out=6.34),
 dict(e='5.2', c='line_029', a_in=0.98, a_out=13.39, cuts=[(8.50, 9.00)]),       # bỏ "nhấn" lặp
 dict(e='5.3', c='line_030', a_in=0.98, a_out=7.00),
]

def SRCP(c): return f'{ROOT}/work/v4_inputs/video1.mp4' if c == 'video1' else f'{SRC}/{c}.mp4'
_PL = {(p['e'], p['c']): p for p in json.load(open(f'{OUTD}/PROJECT/cuts_v3.json'))}
_PL[('5.3', 'video1')] = dict(a_in=0.70, a_out=6.95, cuts=[])   # v5: kéo dài thêm ~1 s để câu cảm ơn không bị cắt, rồi tối dần            # cảnh cuối mới: video1.mp4 (toàn cảnh)
for _it in EDIT:
    if _it['e'] == '5.3': _it['c'] = 'video1'
for _it in EDIT:
    _p = _PL[(_it['e'], _it['c'])]; _it['a_in'], _it['a_out'] = _p['a_in'], _p['a_out']
    if _it.get('cuts') and not _it.get('vo_only'): _it['cuts'] = [tuple(x) for x in _p['cuts']]
    _ov = json.load(open(f'{OUTD}/PROJECT/v4_overrides.json')).get(f"{_it['e']}|{_it['c']}", {}) if os.path.exists(f'{OUTD}/PROJECT/v4_overrides.json') else {}
    _it.update(_ov)
    if _it['c'] == 'vd17': _it['a_in'] = max(_it['a_in'], 1.1667)   # nguồn vd17 nhảy khung trước 1,17 s
# Hòa tan (chỉ hình) giữa hai phần tử liên tiếp cùng góc máy & cùng người nói; chỗ cắt trong clip (cuts) -> hòa tan nội bộ.
DISSOLVE_AFTER = set()                      # V2: không hòa tan
OVERLAYS = [dict(c='vd18', src_in=0.0, on='vd17', on_src_t=5.60, extend_into_next=0.50)]
PENDING = {'2.4': 'A', '2.11': 'A', '3.1': 'A', '3.5': 'A', '3.6': 'A', '4.3': 'A', '4.4': 'A', '4.2(câu 2)': 'B'}

# ---------------------------------------------------------------- KHUNG HÌNH (v3: vị trí nhân vật cố định)
import sys as _sys; _sys.path.insert(0, f'{OUTD}/PROJECT')
import framing_v3 as _F
_F.FW['video1'] = {k: v for k, v in json.load(open(f'{ROOT}/work/v4_inputs/video1_faces.json')).items()}; _F.WIDE.append('video1')
from framing_v3 import framing, WIDE, CU, CU_T, REF
# ---- v5: CẢNH RỘNG CĂN THEO PHÔNG NỀN (không theo mặt) ----
# Đo ORB+RANSAC (bg_register.py): các clip rộng thuộc 2 nhóm góc máy; trong mỗi nhóm phông nguồn trùng nhau.
# Bản v4 phóng mỗi clip một mức theo khoảng cách 2 mặt -> phông nhảy 3–15% mỗi lần cắt (giây 29: +4,6%).
# v5: mọi cảnh rộng được đưa về đúng hình học phông của vd8 -> kệ/logo/bàn trùng khít khi cắt, chỉ người thay đổi.
_BG = json.load(open(f'{ROOT}/work/framescan/bg_v4.json'))
_BGT = {v['c']: v['toref'] for v in _BG.values() if v.get('toref')}
_framing_face = framing
# ---- v6 (đã duyệt demo): mọi cảnh RỘNG giữ khung gốc (s=1, không phóng) – trong cùng nhóm góc máy phông trùng khít.
# Chỗ cắt giữa 2 nhóm góc máy (A<->B) hoặc nhân vật đổi tư thế: chèn CẬN CẢNH người nói (punch-in số, s<=2.15)
# để không có 2 cảnh rộng lệch cỡ 5–16% đứng cạnh nhau.
def framing(c):
    fr = _framing_face(c)
    if fr['kind'] == 'W' or c in _BGT: return dict(kind='W', s=1.0, x0=0, y0=0, cw=1920, ch=1080)
    return fr
_FWJ = json.load(open(f'{ROOT}/work/faces_wide_full.json'))
_CUP = {'L': dict(x=870.0, y=470.0, f=510.0), 'B': dict(x=995.0, y=430.0, f=530.0)}
def punch(c, who, cap=2.15):
    b = _FWJ[c]['L' if who == 'B' else 'R']; mx, cy = b[0] + b[2] / 2, b[1] + b[3] / 2; t = _CUP[who]
    s = min(cap, t['f'] / b[2]); cw, ch = 1920 / s, 1080 / s
    x0 = min(max(mx - t['x'] / s, 0), 1920 - cw); y0 = min(max(cy - t['y'] / s, 0), 1080 - ch)
    return dict(kind='PUNCH_' + who, s=round(s, 4), x0=round(x0, 1), y0=round(y0, 1), cw=round(cw, 1), ch=round(ch, 1))
# punch theo từng phần (piece) của phần tử: None = khung mặc định
PUNCH = {('1.5', 'vd8'): ['B'], ('1.7', 'vd10'): ['B'], ('2.10', 'line_017'): ['L'], ('5.2', 'line_029'): [None, 'B']}

def vf_frame(fr):
    if fr['s'] == 1.0: return ''
    w = int(round(fr['cw'] / 2) * 2); h = int(round(w * 9 / 16 / 2) * 2)
    x = int(round(min(fr['x0'], 1920 - w))); y = int(round(min(fr['y0'], 1080 - h)))
    sh = ',unsharp=5:5:0.45:5:5:0' if fr['s'] >= 1.3 else ''      # bù nhẹ độ nét cho crop sâu (không làm nét giả)
    return f',crop={w}:{h}:{x}:{y},scale=1920:1080:flags=lanczos{sh}'

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print(' '.join(cmd)[:3000]); print(r.stderr[-3000:]); sys.exit(1)
    return r
def loud(c, a, b):
    r = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-ss', str(a), '-t', str(b - a), '-i', SRCP(c),
                        '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True)
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r.stderr)[-1])
def nframes(path):
    return int(run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-count_frames', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', path]).stdout.strip())

if __name__ == '__main__':
  # ------------------------------------------------------------ 1) cắt đoạn (+ tay nắm hình cho hòa tan)
  segs = []; T = 0.0; layout = []; seams = []
  H1, H2 = 0, 0                                # V2: không tay nắm hòa tan
  for k, it in enumerate(EDIT):
    c = it['c']; vlen = nframes(SRCP(c)) / FPS
    a0, a1 = F(it['a_in']), min(F(it['a_out']), vlen)
    cuts = [(x, y) if it.get('vo_only') else (F(x), F(y)) for x, y in it.get('cuts', [])]
    pieces = []; s = a0
    for x, y in cuts: pieces.append((s, x)); s = y
    pieces.append((s, a1))
    head = tail = 0
    if k > 0 and EDIT[k - 1]['c'] in DISSOLVE_AFTER: head = seams[-1]['kh']
    if c in DISSOLVE_AFTER:
        kt = min(H1, int(round((vlen - a1) * FPS))); kh = DISS - kt
        assert round(F(EDIT[k + 1]['a_in']) * FPS) >= kh, 'thiếu tay nắm đầu'
        tail = kt; seams.append(dict(after=k, kt=kt, kh=kh))
    gain = -20.0 - loud(c, a0, a1)
    alen = sum(b - a for a, b in pieces)
    fr = framing(c); vfx = vf_frame(fr)
    out = f'{WORK}/{k:02d}_{it["e"]}_{c}.mkv'
    vsrc = it.get('video', SRCP(c))
    fc = []; al = []
    for j, (a, b) in enumerate(pieces):
        fa = f'atrim=start={a:.5f}:end={b:.5f},asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.008,afade=t=out:st={b - a - 0.008:.5f}:d=0.008'
        fc.append(f'[0:a]{fa}[a{j}]'); al.append(f'[a{j}]')
    if it.get('vo_only') or 'video' in it:            # B-roll có giọng đọc: hình liền mạch, dài đúng bằng tiếng
        nfr = round(alen * FPS); vs = 0.0 if 'video' in it else a0
        fc.append(f'[1:v]trim=start={vs:.5f},setpts=PTS-STARTPTS{vfx},fps={FPS},trim=end_frame={nfr},format=yuv420p[vv]')
    else:
        np_ = len(pieces); plens = []
        for j, (a, b) in enumerate(pieces):
            va = a - (head / FPS if j == 0 else H2 / FPS); vb = b + (tail / FPS if j == np_ - 1 else H1 / FPS)
            plens.append(round((vb - va) * FPS))
            pp = PUNCH.get((it['e'], c), [None] * np_); pw = pp[j] if j < len(pp) else None
            pfx = vf_frame(punch(c, pw)) if pw else vfx
            fc.append(f'[0:v]trim=start={va:.5f}:end={vb:.5f},setpts=PTS-STARTPTS{pfx},fps={FPS},format=yuv420p,settb=1/{FPS}[p{j}]')
        fc.append(f'{"".join(f"[p{j}]" for j in range(np_))}concat=n={np_}:v=1:a=0[vv]')   # V2: cắt thẳng
    fc.append(f'{"".join(al)}concat=n={len(al)}:v=0:a=1,volume={gain:.2f}dB,aformat=channel_layouts=stereo[aa]')
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', SRCP(c)]
    if it.get('vo_only') or 'video' in it: cmd += ['-i', vsrc]
    cmd += ['-filter_complex', ';'.join(fc), '-map', '[vv]', '-map', '[aa]', '-c:v', 'libx264', '-crf', '10', '-preset', 'fast',
            '-g', '24', '-r', str(FPS), '-c:a', 'pcm_s16le', '-ar', '48000', out]
    sig = json.dumps(cmd[1:], sort_keys=True); sigf = out + '.sig'
    if not (os.path.exists(out) and os.path.exists(sigf) and open(sigf).read() == sig):
        run(cmd); open(sigf, 'w').write(sig)
    nf = nframes(out); core = nf - head - tail; exp = round(alen * FPS)
    if core != exp: print(f'  !! {c}: hình {core} khung, tiếng {exp} khung')
    d = core / FPS
    _pp = PUNCH.get((it['e'], c)); pf = [punch(c, w) if w else fr for w in _pp] if _pp else None
    if _pp and len(_pp) == 1: fr = pf[0]
    layout.append(dict(e=it['e'], c=c, shot=fr['kind'], framing=fr, piece_framing=pf, tl_in=round(T, 4), tl_out=round(T + d, 4), dur=round(d, 4),
                       a_in=a0, a_out=a1, pieces=pieces, gain_db=round(gain, 2), dissolve_head=head, dissolve_tail=tail,
                       internal_hard_cuts=len(pieces) - 1 if not (it.get('vo_only') or 'video' in it) else 0,
                       video=os.path.basename(it['video']) if 'video' in it else None, vo_only=bool(it.get('vo_only'))))
    segs.append(dict(path=out, nf=nf, head=head, tail=tail)); T += d
    print(f"{it['e']:5s} {c:9s} {fr['kind']:8s} s={fr['s']:.3f} tl {layout[-1]['tl_in']:7.2f}-{layout[-1]['tl_out']:7.2f}  audio {alen:.3f}s hình {d:.3f}s h{head} t{tail}", flush=True)
  TOTAL = T

  # ------------------------------------------------------------ 2) nối hình (cắt thẳng / hòa tan) + chồng B-roll, 1 lượt
  ins = []; fcv = []
  for i, S in enumerate(segs): ins += ['-i', S['path']]; fcv.append(f'[{i}:v]settb=1/{FPS},setpts=PTS-STARTPTS[s{i}]')
  blocks = []; i = 0
  while i < len(segs):
    cur = f's{i}'; curlen = segs[i]['nf']
    while i < len(segs) - 1 and segs[i]['tail'] + segs[i + 1]['head'] > 0:
        fcv.append(f'[{cur}][s{i + 1}]xfade=transition=fade:duration={DISS / FPS:.5f}:offset={(curlen - DISS) / FPS:.5f}[j{i}]')
        curlen = curlen - DISS + segs[i + 1]['nf']; cur = f'j{i}'; i += 1
    blocks.append(cur); i += 1
  fcv.append(f'{"".join(f"[{b}]" for b in blocks)}concat=n={len(blocks)}:v=1:a=0[base]')
  last = 'base'; ovinfo = []; n0 = len(segs)
  for n, ov in enumerate(OVERLAYS):
    Lh = next(L for L in layout if L['c'] == ov['on'])
    t0 = F(Lh['tl_in'] + (F(ov['on_src_t']) - Lh['a_in'])); t1 = F(Lh['tl_out'] + ov.get('extend_into_next', 0)); dur = t1 - t0
    ins += ['-i', f'{SRC}/{ov["c"]}.mp4']
    fcv.append(f'[{n0 + n}:v]trim=start={ov["src_in"]}:duration={dur:.5f},setpts=PTS-STARTPTS+{t0:.5f}/TB,fps={FPS},format=yuv420p[o{n}]')
    fcv.append(f"[{last}][o{n}]overlay=enable='between(t,{t0:.5f},{t1 - 0.001:.5f})':eof_action=pass[b{n}]"); last = f'b{n}'
    ovinfo.append(dict(c=ov['c'], tl_in=round(t0, 4), tl_out=round(t1, 4), src_in=ov['src_in'], src_out=round(ov['src_in'] + dur, 4)))
  video_final = f'{WORK}/video_rev.mkv'
  run(['ffmpeg', '-nostdin', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fcv), '-map', f'[{last}]',
       '-c:v', 'libx264', '-crf', '10', '-preset', 'fast', '-r', str(FPS), video_final])
  vnf = nframes(video_final); print('video frames', vnf, 'expected', round(TOTAL * FPS))

  # ------------------------------------------------------------ 3) âm thanh (thoại cắt thẳng, nhạc ducking, -16 LUFS)
  lst = f'{WORK}/concat_audio.txt'; open(lst, 'w').write(''.join(f"file '{S['path']}'\n" for S in segs))
  speech = f'{WORK}/speech.wav'
  run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-map', '0:a', '-c:a', 'pcm_s16le', speech])
  music = f'{OUTD}/ASSETS/music/music_bed.wav'
  if abs(float(run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', music]).stdout) - TOTAL) > 0.05:
    music = f'{WORK}/music_bed_rev.wav'; run(['python3', f'{OUTD}/PROJECT/make_music.py', f'{TOTAL:.4f}', music])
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

  # ------------------------------------------------------------ 4) xuất + file dự án
  final = f'{WORK}/picture_v6_origaudio.mp4'   # bản xem hình (tiếng gốc) – không bàn giao
  run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', video_final, '-i', audio_final, '-map', '0:v', '-map', '1:a',
       '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-r', str(FPS),
       '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-shortest', final])
  json.dump(dict(fps=FPS, total=round(TOTAL, 4), dissolve_frames=DISS, segments=layout, overlays=ovinfo, pending=PENDING,
                 wide_ref_spacing=REF, cu_target=CU_T),
            open(f'{OUTD}/PROJECT/timeline_v6.json', 'w'), ensure_ascii=False, indent=1)
  def tc(t):
    fr = round(t * FPS); return f'{fr // (3600 * FPS):02d}:{fr // (60 * FPS) % 60:02d}:{fr // FPS % 60:02d}:{fr % FPS:02d}'
  L = ['TITLE: NGU_QUYNH_PODCAST_VOICE_REVISED', 'FCM: NON-DROP FRAME', '']; ev = 1
  for S in layout:
    t = S['tl_in']
    for a, b in S['pieces']:
        reel = (S['video'] or S['c'])[:8].upper(); fr = S['framing']
        L.append(f'{ev:03d}  {reel:8s} AA/V  C        {tc(a)} {tc(b)} {tc(t)} {tc(t + b - a)}')
        L.append(f'* FROM CLIP NAME: {S["c"]}.mp4  (DOCX {S["e"]})  SHOT {S["shot"]}  SCALE {fr["s"]}  CROP X{fr["x0"]} Y{fr["y0"]}'); ev += 1; t += b - a
  for O in ovinfo:
    L.append(f'{ev:03d}  {O["c"].upper():8s} V     C        {tc(O["src_in"])} {tc(O["src_out"])} {tc(O["tl_in"])} {tc(O["tl_out"])}')
    L.append(f'* FROM CLIP NAME: {O["c"]}.mp4  (OVERLAY V2, B-ROLL)'); ev += 1
  open(f'{OUTD}/PROJECT/NGU_QUYNH_PODCAST_VOICE_REVISED_V6.edl', 'w').write('\n'.join(L) + '\n')
  print('TOTAL', round(TOTAL, 3), 's  ->', final)
