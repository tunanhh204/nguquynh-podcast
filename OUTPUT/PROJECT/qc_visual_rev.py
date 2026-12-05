"""QC hình bản REVISED (vòng 1, 3, 4): phân loại cảnh, điểm cắt, quét từng khung, khoảng nghỉ lời, ảnh duyệt toàn bài."""
import json, subprocess, numpy as np
from PIL import Image, ImageDraw
ROOT = '/home/user/nguquynh_tap1'; OUTD = f'{ROOT}/OUTPUT'; QD = f'{OUTD}/REPORT/qc_data_rev'
V = f'{OUTD}/FINAL/NGU_QUYNH_PODCAST_REVISED.mp4'; TL = json.load(open(f'{OUTD}/PROJECT/timeline_revised.json'))
subprocess.run(['python3', f'{OUTD}/PROJECT/qc_framing.py'], check=True, capture_output=True)
R = json.load(open(f'{QD}/framing.json')); bad = []
for r in R:
    if r['shot'] == 'BROLL': continue
    res = [[f for f in fr if f[1] < 650 and not (r['shot'] != 'W' and f[2] < 380)] for fr in r['faces']]
    n = int(np.median([len(x) for x in res])); s = [f[2] for x in res for f in x]
    r['detected'] = 'W' if n == 2 else ('CU' if n == 1 else '?'); r['face_med'] = float(np.median(s))
    if (r['detected'] == 'W') != (r['shot'] == 'W') or r['detected'] == '?': bad.append(r['c'])
json.dump(R, open(f'{QD}/framing.json', 'w'), ensure_ascii=False, indent=1); print('framing mismatch', bad)
pts = []
for i, S in enumerate(TL['segments'][1:], 1): pts.append((S['tl_in'], f"{TL['segments'][i - 1]['c']}>{S['c']}"))
for S in TL['segments']:
    t = S['tl_in']
    for a, b in S['pieces'][:-1]: t += b - a; pts.append((t, f"{S['c']} cut"))
for o in TL['overlays']: pts += [(o['tl_in'], 'vd18 in'), (o['tl_out'], 'vd18 out')]
pts.sort(); json.dump(pts, open(f'{QD}/cut_points.json', 'w'))
p = subprocess.run(['ffmpeg', '-v', 'error', '-i', V, '-vf', 'scale=160:90,format=gray', '-f', 'rawvideo', '-'], capture_output=True)
f = np.frombuffer(p.stdout, np.uint8).reshape(-1, 90, 160).astype(np.float32)
d = np.abs(np.diff(f, axis=0)).mean((1, 2)); planned = {round(t * 24) for t, _ in pts}
big = [i + 1 for i in range(len(d)) if d[i] > max(12, 8 * np.median(d))]
unpl = [(b, round(b / 24, 2)) for b in big if not any(abs(b - q) <= 1 for q in planned)]
flash = [i for i in range(1, len(d)) if d[i - 1] > 10 and d[i] > 10 and np.abs(f[i + 1] - f[i - 1]).mean() < 0.4 * min(d[i - 1], d[i])]
json.dump(dict(diff=d.round(2).tolist(), unplanned=unpl, flash=flash), open(f'{QD}/framediff.json', 'w'))
print('frames', len(f), 'cuts', len(pts), 'unplanned', unpl, 'flash', flash)
# bảng điểm cắt (trước|sau)
W_, H_ = 320, 180; sheet = Image.new('RGB', (3 * 2 * W_, ((len(pts) + 2) // 3) * (H_ + 16)), 'black'); dr = ImageDraw.Draw(sheet)
for k, (t, lab) in enumerate(pts):
    fr = round(t * 24); x0 = (k % 3) * 2 * W_; y0 = (k // 3) * (H_ + 16)
    for j, ff in enumerate((fr - 1, fr)):
        im = Image.fromarray(np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{ff / 24:.4f}', '-i', V, '-frames:v', '1', '-vf', f'scale={W_}:{H_}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout, np.uint8).reshape(H_, W_, 3))
        sheet.paste(im, (x0 + j * W_, y0 + 16))
    dr.text((x0 + 3, y0 + 2), f'{k + 1} {lab} f{fr}', fill='yellow')
sheet.save(f'{QD}/cuts_sheet.jpg', quality=85)
# hòa tan
rows = []
for t, lab in [p for p in pts if p[1] in ('vd1>vd2', 'vd3>vd4', 'line_023 cut', 'line_029 cut')]:
    c = round(t * 24); f0 = c - (7 if lab == 'vd3>vd4' else 4); row = Image.new('RGB', (1920, 150), 'black'); dr2 = ImageDraw.Draw(row)
    for j in range(8):
        im = Image.fromarray(np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{(f0 + j) / 24:.4f}', '-i', V, '-frames:v', '1', '-vf', 'crop=960:540:0:120,scale=240:135', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout, np.uint8).reshape(135, 240, 3))
        row.paste(im, (j * 240, 15)); dr2.text((j * 240 + 3, 1), f'f{f0 + j}{" CUT" if f0 + j == c else ""}', fill='yellow')
    dr2.text((1700, 1), lab, fill='cyan'); rows.append(row)
out = Image.new('RGB', (1920, 150 * len(rows))); [out.paste(r, (0, 150 * i)) for i, r in enumerate(rows)]; out.save(f'{QD}/dissolves.jpg', quality=85)
# khoảng nghỉ lời
r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{OUTD}/ASSETS/processed/segments_rev/speech.wav', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True)
x = np.frombuffer(r.stdout, np.float32); e = 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(400) / 400, 'same')[::160]) + 1e-9)
LT = []
for S in TL['segments']:
    seg = e[int(S['tl_in'] * 100):int(S['tl_out'] * 100)]; on = np.where(seg > -38)[0]
    LT.append(dict(e=S['e'], c=S['c'], lead=round(on[0] / 100, 2), tail=round((len(seg) - on[-1]) / 100, 2)))
json.dump(LT, open(f'{QD}/lead_tail.json', 'w'), ensure_ascii=False, indent=1)
g = [(LT[i]['c'], LT[i + 1]['c'], round(LT[i]['tail'] + LT[i + 1]['lead'], 2)) for i in range(len(LT) - 1)]
print('gaps min', sorted(g, key=lambda t: t[2])[:3], 'max', sorted(g, key=lambda t: -t[2])[:3])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', V, '-vf', "fps=1,scale=213:120,drawtext=text='%{pts\\:hms}':x=2:y=2:fontsize=12:fontcolor=yellow:box=1:boxcolor=black,tile=9x8", f'{QD}/watch_%d.jpg'], check=True)
