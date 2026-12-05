"""Lập điểm cắt v3 (chỉ cắt thẳng, không hiệu ứng):
 1) Mỗi đoạn thoại bắt đầu ngay trước khi nhân vật mở miệng nói chữ đầu, kết thúc ngay sau chữ cuối
    (mốc chữ từ ASR từng chữ work/src_words + đường năng lượng tiếng) -> bỏ ầm ừ / khoảng trống trước lượt lời.
 2) Ở mỗi mối nối rộng→rộng (cùng bố cục), dò từng cặp khung trong khoảng nghỉ cho phép, chọn cặp có
    dáng người giống nhau nhất (sai khác điểm ảnh nhỏ nhất sau khi đã căn khung) -> chỗ cắt khó thấy nhất.
 3) Chỗ cắt bỏ chữ lặp trong 3.8, 5.2: dò ±3 khung quanh ranh giới, chọn cặp khớp nhất.
Ghi kết quả: PROJECT/cuts_v3.json (build_v3.py đọc file này)."""
import json, subprocess, numpy as np, re
from framing_v3 import framing
ROOT = '/home/user/nguquynh_tap1'; SRC = f'{ROOT}/source_clips'; FPS = 24
src = open(f'{ROOT}/OUTPUT/PROJECT/build_revised.py').read(); OUTD = f'{ROOT}/OUTPUT'
EDIT = eval('[' + src.split('EDIT = [')[1].split('\n]\n')[0] + ']')
LEAD, TAIL = 3, 4                                  # khung trước chữ đầu / sau chữ cuối
F = lambda t: round(t * FPS) / FPS
_frames = {}; _env = {}; _vlen = {}
def frames(c):                                     # toàn bộ khung (đã căn khung v3) xám 192x108
    if c not in _frames:
        f = framing(c); vf = 'scale=192:108,format=gray'
        if f['s'] > 1:
            w = int(round(f['cw'] / 2) * 2); h = int(round(w * 9 / 16 / 2) * 2)
            vf = f"crop={w}:{h}:{int(round(min(f['x0'], 1920 - w)))}:{int(round(min(f['y0'], 1080 - h)))}," + vf
        b = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{SRC}/{c}.mp4', '-vf', vf, '-f', 'rawvideo', '-'], capture_output=True).stdout
        _frames[c] = np.frombuffer(b, np.uint8).reshape(-1, 108, 192).astype(np.float32)
    return _frames[c]
def vlen(c): return len(frames(c)) / FPS
def env(c):                                        # năng lượng 10 ms (dB)
    if c not in _env:
        x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{SRC}/{c}.mp4', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
        _env[c] = 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(400) / 400, 'same')[::160]) + 1e-9)
    return _env[c]
def speech_span(it):
    c = it['c']; W = json.load(open(f'{ROOT}/work/src_words/{c}.json'))['words']
    ws = [w for w in W if w['e'] > it['a_in'] - 0.3 and w['s'] < it['a_out'] + 0.3 and w['w'].strip()]
    on, off = ws[0]['s'], ws[-1]['e']; e = env(c)
    # tinh chỉnh bằng năng lượng: lùi tối đa 0,12 s nếu vẫn còn tiếng (chữ bắt đầu sớm hơn mốc ASR) – không lùi vào tiếng ầm ừ trước đó
    i = int(on * 100)
    if e[i:i + 4].max() < -38:                      # mốc ASR sớm hơn tiếng thật -> tiến tới chỗ tiếng bắt đầu bền (≥3 ô liền) (tối đa 1,2 s)
        w = e[i:i + 120] > -38
        nz = [k for k in range(len(w) - 2) if w[k] and w[k + 1] and w[k + 2]]
        if nz: i += int(nz[0])
    for k in range(12):
        if i - 1 >= 0 and e[i - 1] > -38: i -= 1
        else: break
    on = i / 100
    j = int(off * 100)
    if e[max(0, j - 3):j + 1].max() < -38:          # mốc ASR muộn hơn tiếng thật -> lùi về chỗ tiếng kết thúc (tối đa 0,4 s)
        nz = np.where(e[max(0, j - 40):j + 1] > -38)[0]
        if len(nz): j = max(0, j - 40) + int(nz[-1])
    for k in range(25):
        if j + 1 < len(e) and e[j + 1] > -38: j += 1
        else: break
    off = j / 100
    return on, off, ws
def diff(a, b): return float(np.abs(a - b).mean())

plan = []
for k, it in enumerate(EDIT):
    c = it['c']; P = dict(e=it['e'], c=c, a_in=it['a_in'], a_out=it['a_out'], cuts=it.get('cuts', []), why=[])
    if it.get('vo_only') or 'video' in it or framing(c)['kind'] == 'BROLL':
        P['why'].append('B-roll/giọng đọc: giữ nguyên mốc'); plan.append(P); continue
    if c == 'line_025': it = dict(it, a_out=11.6)   # giọng Vbee nói đúng -> lấy lại câu 2 của 4.2 (hình gốc có đủ 2 câu)
    on, off, ws = speech_span(it)
    P['speech_on'], P['speech_off'] = on, off
    P['first_word'], P['last_word'] = ws[0]['w'], ws[-1]['w']
    lead = 9 if k == 0 else LEAD                   # mở đầu video giữ ~0,4 s
    P['a_in'] = max(0.0, F(on) - lead / FPS); P['a_out'] = min(vlen(c), F(off) + TAIL / FPS)
    plan.append(P)

# ---- mối nối: rộng→rộng chọn cặp khung khớp nhất
for k in range(len(plan) - 1):
    A, B = plan[k], plan[k + 1]
    if 'speech_on' not in A or 'speech_on' not in B: continue
    if framing(A['c'])['kind'] != 'W' or framing(B['c'])['kind'] != 'W': continue
    fa, fb = frames(A['c']), frames(B['c'])
    oa = round(A['speech_off'] * FPS); ob = round(B['speech_on'] * FPS)
    best = None
    for da in range(2, 9):                          # ra sau chữ cuối 2–8 khung
        ia = min(oa + da, len(fa))
        for db in range(1, 9):                      # vào trước chữ đầu 1–8 khung
            ib = max(ob - db, 0)
            score = diff(fa[ia - 1], fb[ib]) + 0.15 * (abs(da - TAIL) + abs(db - LEAD))
            if best is None or score < best[0]: best = (score, ia, ib, diff(fa[ia - 1], fb[ib]))
    base = diff(fa[min(len(fa), round(A['a_out'] * FPS)) - 1], fb[round(B['a_in'] * FPS)])
    A['a_out'] = best[1] / FPS; B['a_in'] = best[2] / FPS
    A['why'].append(f'nối {A["c"]}→{B["c"]}: chọn khung khớp dáng (sai khác {best[3]:.1f}, mặc định {base:.1f})')
    B.setdefault('match_in', best[3])

# ---- chỗ cắt bỏ chữ lặp: chọn cặp khớp nhất ±3 khung
for P in plan:
    if not P['cuts'] or 'speech_on' not in P: continue
    fr = frames(P['c']); new = []
    for x, y in P['cuts']:
        ix, iy = round(x * FPS), round(y * FPS); best = None
        for dx in range(-3, 3):
            for dy in range(-2, 4):
                s = diff(fr[ix + dx - 1], fr[iy + dy]) + 0.3 * (abs(dx) + abs(dy))
                if best is None or s < best[0]: best = (s, ix + dx, iy + dy, diff(fr[ix + dx - 1], fr[iy + dy]))
        new.append((best[1] / FPS, best[2] / FPS))
        P['why'].append(f'cắt chữ lặp {x:.3f}-{y:.3f} -> {best[1]/FPS:.3f}-{best[2]/FPS:.3f} (sai khác {best[3]:.1f}, cũ {diff(fr[ix-1], fr[iy]):.1f})')
    P['cuts'] = new
json.dump(plan, open(f'{OUTD}/PROJECT/cuts_v3.json', 'w'), ensure_ascii=False, indent=1)
for P in plan:
    print(f"{P['e']:5s} {P['c']:9s} {P['a_in']:6.3f}-{P['a_out']:6.3f}  chữ đầu '{P.get('first_word','')}' {P.get('speech_on','')}  chữ cuối '{P.get('last_word','')}' {P.get('speech_off','')}  {' | '.join(P['why'])}")
