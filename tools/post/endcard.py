"""Thẻ logo mở đầu (sau hook) và khung kết thúc 10 giây (đề xuất tập kế, đăng ký, mạng xã hội). Cả hai là hoạt ảnh vẽ bằng code,
giữ bản sắc intro/outro cũ của Ngư Quỳnh Foods (nền đỏ, chữ trắng đậm, mic thành chữ O của PODCAST, sóng âm, nút Đăng ký có con trỏ bấm).

Dùng trong assemble.py, hoặc chạy riêng:

    python3 tools/post/endcard.py intro --episode 3 --out the_logo.mp4                 # thẻ logo ~3,6 giây (video, im lặng)
    python3 tools/post/endcard.py outro VIDEO.mp4 --episode 1 --out VIDEO_outro.mp4    # thêm khung 10 giây cuối vào video đã dựng

Khung kết thúc chỉ là HÌNH. Nút bấm thật được gắn khi đăng (YouTube: Màn hình kết thúc → Video, đặt đúng ô `slot`);
tọa độ ghi trong end_screen_tapN.json và HUONG_DAN_DANG_TAPN.md do assemble.py sinh.
Logo: series/refs/logo.png (bản trắng, nền trong suốt, tách từ intro gốc; chỉ dùng trên nền đỏ).
"""
import argparse, json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, CFG, POST, W, H, FPS, probe

S = 2                                   # siêu lấy mẫu để nét vẽ mịn
WHITE, PINK = (255, 255, 255), (255, 214, 217)
ENC = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-r', str(FPS)]


def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit('Lỗi ffmpeg:\n' + ' '.join(cmd) + '\n' + r.stderr[-1500:])
    return r


_F = {}


def font(size, weight='bold'):
    key = (size, weight)
    if key not in _F:
        pats = {'black': ['Inter Display:style=Black', 'Inter:style=Black', 'Inter:bold'], 'bold': ['Inter:bold'], 'medium': ['Inter:medium']}[weight]
        for pat in pats:
            f = subprocess.run(['fc-match', '-f', '%{file}', pat], capture_output=True, text=True).stdout
            if f:
                _F[key] = ImageFont.truetype(f, int(size * S))
                break
    return _F[key]


def ease(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


def seg(t, a, b):
    return ease((t - a) / (b - a))


def lerp(a, b, k):
    return a + (b - a) * k


# ---------------------------------------------------------------- nền thương hiệu
_BG = None


def brand_bg():
    """Nền đỏ có tâm sáng, rìa tối (lấy mẫu từ intro gốc: tâm ~(212,46,53), góc ~(63,5,9))."""
    global _BG
    if _BG is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.78)) ** 2)
        k = np.clip(1 - d, 0, 1) ** 0.9
        c0, c1 = np.array([63, 5, 9], np.float32), np.array([214, 48, 55], np.float32)
        img = c0 + (c1 - c0) * k[..., None]
        rng = np.random.default_rng(7)                              # bụi sáng nhỏ như intro gốc
        for _ in range(90):
            x, y, r = rng.integers(0, W), rng.integers(0, H), rng.integers(1, 3)
            img[max(0, y - r):y + r, max(0, x - r):x + r] += 22
        _BG = np.clip(img, 0, 255).astype(np.uint8)
    return _BG


class Layer:
    """Lớp vẽ RGBA ở độ phân giải S× rồi thu nhỏ để dán lên nền."""
    def __init__(self):
        self.im = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def col(self, c, a=1.0):
        return (*c, int(255 * max(0, min(1, a))))

    def rect(self, x0, y0, x1, y1, fill=None, outline=None, r=0, w=0, a=1.0):
        self.d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], r * S, fill=self.col(fill, a) if fill else None,
                                 outline=self.col(outline, a) if outline else None, width=int(w * S))

    def circle(self, cx, cy, r, fill, a=1.0, outline=None, w=0):
        self.d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=self.col(fill, a) if fill else None,
                       outline=self.col(outline, a) if outline else None, width=int(w * S))

    def poly(self, pts, fill, a=1.0, outline=None, w=0):
        self.d.polygon([(x * S, y * S) for x, y in pts], fill=self.col(fill, a), outline=self.col(outline, a) if outline else None)

    def line(self, pts, fill, w, a=1.0):
        self.d.line([(x * S, y * S) for x, y in pts], fill=self.col(fill, a), width=int(w * S), joint='curve')

    def text(self, x, y, t, f, fill=WHITE, a=1.0, anchor='l', sp=0.0):
        """Chữ có giãn chữ; x,y là mép trái/giữa/phải và đỉnh dòng (toạ độ logic)."""
        w = sum(f.getlength(ch) for ch in t) / S + sp * (len(t) - 1) if sp else f.getlength(t) / S
        x0 = x - (w / 2 if anchor == 'm' else w if anchor == 'r' else 0)
        if sp:
            cx = x0
            for ch in t:
                self.d.text((cx * S, y * S), ch, font=f, fill=self.col(fill, a))
                cx += f.getlength(ch) / S + sp
        else:
            self.d.text((x0 * S, y * S), t, font=f, fill=self.col(fill, a))
        return w

    def paste(self, im, x, y, a=1.0):
        im = im.resize((int(im.width * S), int(im.height * S)), Image.LANCZOS)
        if a < 1:
            al = im.getchannel('A').point(lambda v: int(v * a))
            im.putalpha(al)
        self.im.alpha_composite(im, (int(x * S), int(y * S)))

    def over(self, base):
        small = self.im.resize((W, H), Image.LANCZOS)
        out = Image.fromarray(base).convert('RGBA')
        out.alpha_composite(small)
        return out.convert('RGB')


def mic(L, cx, cy, h, body=WHITE, grill=(196, 30, 40), a=1.0):
    bw, bh = 0.34 * h, 0.56 * h
    top = cy - 0.5 * h
    L.rect(cx - bw / 2, top, cx + bw / 2, top + bh, fill=body, r=bw / 2, a=a)
    for f in (0.32, 0.5, 0.68):
        y = top + bh * f
        L.line([(cx - bw * 0.3, y), (cx + bw * 0.3, y)], grill, max(1.5, h * 0.022), a)
    L.d.arc([(cx - 0.30 * h) * S, (top + bh * 0.42) * S, (cx + 0.30 * h) * S, (top + bh + 0.2 * h) * S], 0, 180, fill=L.col(body, a), width=int(max(2, h * 0.05) * S))
    L.line([(cx, top + bh + 0.2 * h), (cx, cy + 0.44 * h)], body, max(2, h * 0.05), a)
    L.line([(cx - 0.17 * h, cy + 0.45 * h), (cx + 0.17 * h, cy + 0.45 * h)], body, max(2, h * 0.055), a)


def bars(L, cx, y, n, gap, bw, maxh, t, speed, env, a=1.0, side=1, start=0):
    for i in range(n):
        fall = 1 - i / (n + 4)
        v = (0.3 + 0.7 * abs(math.sin(t * speed + i * 0.85 + side))) * fall * env
        h = max(bw, maxh * v)
        x = cx + side * (start + i * gap)
        L.rect(x - bw / 2, y - h / 2, x + bw / 2, y + h / 2, fill=WHITE, r=bw / 2, a=a * (0.35 + 0.65 * fall))


def logo(w=None):
    p = os.path.join(ROOT, (POST.get('intro') or {}).get('logo') or '')
    if not os.path.isfile(p):
        return None
    im = Image.open(p).convert('RGBA')
    if w:
        im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    return im


def pipe_frames(fn, dur, out, extra_audio=True):
    n = int(round(dur * FPS))
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    if extra_audio:
        cmd += ['-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', '-shortest']
    cmd += [*ENC, out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    for k in range(n):
        p.stdin.write(np.asarray(fn(k / FPS)).tobytes())
    p.stdin.close()
    err = p.stderr.read().decode()
    if p.wait():
        raise SystemExit('Lỗi ffmpeg:\n' + err[-1500:])


# ---------------------------------------------------------------- thẻ logo sau hook (3,6 giây)
def intro_frame_fn(n, title):
    lg = logo(412)
    fb, fs, ft = font(170, 'black'), font(32, 'bold'), font(54, 'bold')
    letters = ['P', 'O', 'D', 'C', 'A', 'S', 'T']
    SP = 10
    widths = [fb.getlength(c) / S for c in letters]
    cap = fb.getbbox('P')[3] / S - fb.getbbox('P')[1] / S                # chiều cao chữ hoa thật
    widths[1] = cap + 8                                              # chữ O = vòng tròn chứa mic
    total = sum(widths) + SP * 6
    x0 = W / 2 - total / 2
    xs, x = [], x0
    for wd in widths:
        xs.append(x)
        x += wd + SP
    base_y = 676                                                     # đường chân chữ PODCAST
    ymid = base_y - cap / 2
    ocx = xs[1] + widths[1] / 2

    def frame(t):
        L = Layer()
        glow = seg(t, 0, 0.5)
        # pha A: mic + sóng âm ở giữa
        mA = ease((t - 0.05) / 0.4) * (1 - seg(t, 1.25, 1.6))
        if mA > 0:
            sc = lerp(0.7, 1.0, ease((t - 0.05) / 0.4))
            mx = lerp(W / 2, ocx, seg(t, 1.2, 1.6)); my = lerp(470, ymid, seg(t, 1.2, 1.6)); h = lerp(190 * sc, 70, seg(t, 1.2, 1.6))
            mic(L, mx, my, h, a=mA)
        env = seg(t, 0.15, 0.7) * (1 - seg(t, 1.15, 1.5))
        if env > 0.01:
            for sd in (-1, 1):
                bars(L, W / 2, 470, 26, 17, 7, 130, t, 16, env, side=sd, start=105)
        # pha B: PODCAST, chữ O là vòng tròn có mic
        for k, ch in enumerate(letters):
            a = seg(t, 1.35 + 0.06 * k, 1.75 + 0.06 * k)
            if a <= 0:
                continue
            dy = (1 - a) * 46
            if k == 1:
                r = (cap + 4) / 2
                L.circle(xs[1] + widths[1] / 2, ymid + dy, r * a, WHITE, a=a)
                if t > 1.5:
                    mic(L, xs[1] + widths[1] / 2, ymid + dy, 74, body=(196, 30, 40), grill=WHITE, a=seg(t, 1.5, 1.8))
            else:
                L.d.text((xs[k] * S, (base_y + dy) * S), ch, font=fb, fill=L.col(WHITE, a), anchor='ls')
        # logo thương hiệu phía trên
        if lg is not None:
            a = seg(t, 2.0, 2.5)
            L.paste(lg, W / 2 - lg.width / 2, 300 + (1 - a) * 26, a)
        # đường sóng chấm bên dưới PODCAST
        a = seg(t, 2.2, 2.7)
        if a > 0:
            for i in range(48):
                x = W / 2 - 165 + i * 7
                v = 0.25 + 0.75 * abs(math.sin(t * 9 + i * 0.5)) * (1 - abs(i - 24) / 30)
                L.rect(x - 1.5, 728 - 14 * v, x + 1.5, 728 + 14 * v, fill=WHITE, r=1.5, a=a * 0.8)
        # tên tập
        a = seg(t, 2.5, 3.0)
        if a > 0:
            L.text(W / 2, 790 + (1 - a) * 18, f'TẬP {n}', fs, PINK, a, 'm', sp=6)
            words, lines, cur = title.split(), [], ''
            for w in words:
                tt = (cur + ' ' + w).strip()
                if ft.getlength(tt) / S > 1400 and cur:
                    lines.append(cur); cur = w
                else:
                    cur = tt
            lines.append(cur)
            for i, ln in enumerate(lines[:2]):
                L.text(W / 2, 840 + i * 66 + (1 - a) * 18, ln, ft, WHITE, a, 'm')
        base = brand_bg()
        if glow < 1:
            base = (base.astype(np.float32) * (0.35 + 0.65 * glow)).astype(np.uint8)
        return L.over(base)
    return frame


def intro_clip(n, title, out, sec=None):
    sec = sec or (POST.get('intro') or {}).get('sting_sec', 3.6)
    pipe_frames(intro_frame_fn(n, title), sec, out)
    return out


# ---------------------------------------------------------------- khung kết thúc 10 giây
def next_ep(n):
    return next((e for e in CFG['series_episodes'] if e['n'] == n + 1), None)


def icon_social(L, kind, cx, cy, r, a):
    L.circle(cx, cy, r, WHITE, a=a * 0.95)
    red = (196, 30, 40)
    if kind == 'fb':
        L.text(cx + 3, cy - r * 0.95, 'f', font(int(r * 2.0), 'black'), red, a, 'm')
    elif kind == 'yt':
        L.rect(cx - r * 0.55, cy - r * 0.38, cx + r * 0.55, cy + r * 0.38, fill=red, r=r * 0.16, a=a)
        L.poly([(cx - r * 0.12, cy - r * 0.2), (cx - r * 0.12, cy + r * 0.2), (cx + r * 0.24, cy)], WHITE, a)
    else:
        L.line([(cx + r * 0.12, cy - r * 0.5), (cx + r * 0.12, cy + r * 0.28)], red, r * 0.2, a)
        L.circle(cx - r * 0.06, cy + r * 0.34, r * 0.24, red, a)
        L.line([(cx + r * 0.12, cy - r * 0.5), (cx + r * 0.4, cy - r * 0.26)], red, r * 0.2, a)


def bell(L, cx, cy, r, color, a, filled=True):
    L.d.pieslice([(cx - r) * S, (cy - r * 1.1) * S, (cx + r) * S, (cy + r * 0.9) * S], 180, 360, fill=L.col(color, a) if filled else None, outline=L.col(color, a), width=int(2.2 * S))
    L.rect(cx - r, cy - r * 0.1, cx + r, cy + r * 0.62, fill=color if filled else None, outline=None if filled else color, w=0 if filled else 2.2, r=2, a=a)
    L.circle(cx, cy + r * 0.95, r * 0.28, color, a)


def outro_frame_fn(n):
    O = POST['outro']
    Sl, B = O['slot'], O['video_box']
    nx = next_ep(n)
    tgt = nx or CFG['series_episodes'][0]
    lg = logo(250)
    cx = Sl['x'] + Sl['w'] / 2
    by = Sl['y'] + Sl['h'] + 96                                       # tâm nút Đăng ký
    bx = cx
    fL, fH, fC, fT, fN, fSm = font(30, 'black'), font(44, 'black'), font(32, 'bold'), font(36, 'bold'), font(70, 'black'), font(22, 'bold')
    fBtn = font(27, 'black')

    def frame(t):
        L = Layer()
        # logo + tên series
        a = seg(t, 0.5, 0.95)
        if lg is not None:
            L.paste(lg, B['x'], 44 + (1 - a) * -12, a)
        L.text(B['x'] + 290, 92, CFG['series'], font(30, 'medium'), PINK, a)
        # khung quanh video chính
        L.rect(B['x'] - 3, B['y'] - 3, B['x'] + B['w'] + 3, B['y'] + B['h'] + 3, outline=WHITE, w=2, r=6, a=0.55 * seg(t, 0.2, 0.6))
        # lời cảm ơn
        a = seg(t, 0.8, 1.4)
        L.text(B['x'], B['y'] + B['h'] + 34 + (1 - a) * 16, 'CẢM ƠN BẠN ĐÃ LẮNG NGHE', fH, WHITE, a)
        # thanh đếm ngược
        bw = B['w']
        L.rect(B['x'], B['y'] + B['h'] + 112, B['x'] + bw, B['y'] + B['h'] + 118, fill=WHITE, r=3, a=0.22)
        p = min(1, max(0, (t - 0.5) / O['sec']))
        if p > 0:
            L.rect(B['x'], B['y'] + B['h'] + 112, B['x'] + max(6, bw * p), B['y'] + B['h'] + 118, fill=WHITE, r=3)
        # nhãn + ô đề xuất (phải), nhịp sáng nhẹ để gây chú ý
        a = seg(t, 0.6, 1.2)
        off = (1 - a) * 50
        L.text(Sl['x'] + off, Sl['y'] - 56, 'TẬP TIẾP THEO' if nx else 'XEM LẠI TỪ ĐẦU', fL, PINK, a, sp=5)
        pulse = 0.5 + 0.5 * math.sin((t - 1.2) * 2 * math.pi / 1.6) if t > 1.2 else 0
        for g in range(3):
            L.rect(Sl['x'] - g * 5 + off, Sl['y'] - g * 5, Sl['x'] + Sl['w'] + g * 5 + off, Sl['y'] + Sl['h'] + g * 5, outline=WHITE, w=2, r=20 + g * 5, a=a * 0.18 * pulse * (3 - g) / 3)
        L.rect(Sl['x'] + off, Sl['y'], Sl['x'] + Sl['w'] + off, Sl['y'] + Sl['h'], fill=(120, 10, 20), outline=WHITE, w=3, r=20, a=a)
        L.text(cx + off, Sl['y'] + 34, f"TẬP {tgt['n']}", fN, WHITE, a, 'm')
        words, lines, cur = tgt['title'].split(), [], ''
        for w in words:
            tt = (cur + ' ' + w).strip()
            if fT.getlength(tt) / S > Sl['w'] - 80 and cur:
                lines.append(cur); cur = w
            else:
                cur = tt
        lines.append(cur)
        for i, ln in enumerate(lines[:3]):
            L.text(cx + off, Sl['y'] + 122 + i * 46, ln, fT, WHITE, a, 'm')
        py = Sl['y'] + Sl['h'] - 58
        L.circle(cx + off, py, 32, WHITE, a=a)
        L.poly([(cx + off - 10, py - 16), (cx + off - 10, py + 16), (cx + off + 18, py)], (196, 30, 40), a)
        L.text(Sl['x'] + off, Sl['y'] + Sl['h'] + 18, 'Bấm vào khung này để xem tiếp' if nx else 'Bấm vào khung này để xem lại series', fC, WHITE, a)
        # nút Đăng ký + con trỏ bấm
        a = seg(t, 1.6, 2.1)
        click = 3.5
        sq = 1 - 0.07 * math.exp(-((t - click) / 0.09) ** 2)
        done = t >= click + 0.05
        bwid, bhei = 330 * sq, 66 * sq
        if a > 0:
            x0, y0 = bx - bwid / 2, by - bhei / 2 + (1 - a) * 20
            if not done:
                L.rect(x0, y0, x0 + bwid, y0 + bhei, fill=WHITE, r=bhei / 2, a=a)
                bell(L, x0 + 50, y0 + bhei / 2 + 2, 11, (196, 30, 40), a)
                L.text(x0 + 82, y0 + 17, 'ĐĂNG KÝ', fBtn, (196, 30, 40), a)
            else:
                L.rect(x0, y0, x0 + bwid, y0 + bhei, outline=WHITE, w=3, r=bhei / 2, a=a)
                bell(L, x0 + 44, y0 + bhei / 2 + 2, 11, WHITE, a)
                L.text(x0 + 76, y0 + 17, 'ĐÃ ĐĂNG KÝ', fBtn, WHITE, a)
        # con trỏ: bay tới nút, bấm, rồi mờ dần
        if 2.4 <= t <= 4.6:
            k = seg(t, 2.4, 3.4)
            px, py2 = lerp(bx + 260, bx + 30, k), lerp(by + 210, by + 10, k)
            fa = 1 - seg(t, 4.1, 4.6)
            L.poly([(px, py2), (px, py2 + 34), (px + 9, py2 + 26), (px + 17, py2 + 40), (px + 23, py2 + 37), (px + 15, py2 + 23), (px + 27, py2 + 23)], WHITE, fa, outline=(0, 0, 0))
        # mạng xã hội + website
        a = seg(t, 3.2, 3.9)
        if a > 0:
            L.text(cx, by + 62 + (1 - a) * 14, 'THEO DÕI CHÚNG TÔI TẠI', fSm, PINK, a, 'm', sp=3)
            for i, kd in enumerate(('fb', 'yt', 'tt')):
                icon_social(L, kd, cx - 82 + i * 82, by + 130, 28, a)
            L.text(cx, by + 176, CFG.get('website', 'nguquynh.com.vn'), font(26, 'bold'), WHITE, a, 'm')
        return L.over(brand_bg())
    return frame


def outro_png_preview(n, t, path):
    outro_frame_fn(n)(t).save(path)


def apply_outro(video, out, n, work):
    """Ghép khung kết thúc vào đúng `sec` giây cuối: video thu nhỏ sang trái, hoạt ảnh đề xuất bên phải; chuyển cảnh mờ chéo, giữ nguyên âm thanh."""
    O = POST['outro']
    sec, fade, B, Sl = O['sec'], O['fade'], O['video_box'], O['slot']
    pr = probe(video)
    total = pr['vdur']
    if total < sec + 5:
        raise SystemExit(f'Video chỉ dài {total:.1f} s, quá ngắn để thêm khung kết thúc {sec} s.')
    T = total - sec
    bgv = os.path.join(work, 'outro_bg.mp4')
    pipe_frames(outro_frame_fn(n), sec + fade, bgv, extra_audio=False)
    flt = (f"[0:v]split=2[h][t];[h]trim=0:{T:.3f},setpts=PTS-STARTPTS,fps={FPS},settb=1/{FPS}[h2];"
           f"[t]trim=start={T - fade:.3f},setpts=PTS-STARTPTS,scale={B['w']}:{B['h']}:flags=lanczos[s];"
           f"[1:v]format=yuv420p[bg];[bg][s]overlay={B['x']}:{B['y']}:shortest=1,fps={FPS},settb=1/{FPS}[t2];"
           f"[h2][t2]xfade=transition=fade:duration={fade}:offset={T - fade:.3f},fps={FPS},format=yuv420p[v]")
    sh(['ffmpeg', '-v', 'error', '-y', '-i', video, '-i', bgv, '-filter_complex', flt, '-map', '[v]', '-map', '0:a?', *ENC,
        '-c:a', 'copy', '-t', f'{total:.3f}', '-movflags', '+faststart', out])
    os.remove(bgv)
    nx = next_ep(n)
    tgt = nx or CFG['series_episodes'][0]
    return dict(slot=Sl, slot_pct=dict(x=round(Sl['x'] / W * 100, 1), y=round(Sl['y'] / H * 100, 1), w=round(Sl['w'] / W * 100, 1), h=round(Sl['h'] / H * 100, 1)),
                target=tgt, is_next=bool(nx), start=round(T, 3), end=round(total, 3), sec=sec)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('what', choices=['outro', 'intro'])
    ap.add_argument('video', nargs='?')
    ap.add_argument('--episode', type=int, required=True)
    ap.add_argument('--title')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    work = os.path.dirname(os.path.abspath(a.out))
    if a.what == 'outro':
        if not a.video:
            sys.exit('Cần đường dẫn video đã dựng.')
        print(json.dumps(apply_outro(a.video, a.out, a.episode, work), ensure_ascii=False, indent=1))
    else:
        t = a.title or next(e['title'] for e in CFG['series_episodes'] if e['n'] == a.episode)
        intro_clip(a.episode, t, a.out)
    print('Xong:', a.out)


if __name__ == '__main__':
    main()
