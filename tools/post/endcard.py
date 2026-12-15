"""Thẻ logo mở đầu (sau hook) và khung đề xuất ở 10 giây cuối.

Dùng trong assemble.py, hoặc chạy riêng để thêm outro cho video đã dựng xong (vd Tập 1, 2):

    python3 tools/post/endcard.py outro VIDEO.mp4 --episode 1 --out VIDEO_outro.mp4
    python3 tools/post/endcard.py intro --episode 3 --out the_logo.mp4      # chỉ để xem thử thẻ logo

Khung đề xuất chỉ là HÌNH. Nút bấm thật được gắn khi đăng (YouTube: Studio → Màn hình kết thúc → Video, đặt đúng ô `slot`;
tọa độ ghi trong end_screen_tapN.json và HUONG_DAN_DANG_TAPN.md do assemble.py sinh).
"""
import argparse, json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, CFG, POST, W, H, FPS, probe

RED, DARK, GOLD, WHITE = (176, 30, 35), (24, 14, 14), (244, 200, 110), (255, 255, 255)
ENC = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-r', str(FPS)]


def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit('Lỗi ffmpeg:\n' + ' '.join(cmd) + '\n' + r.stderr[-1500:])
    return r


def font(size, bold=False):
    f = subprocess.run(['fc-match', '-f', '%{file}', 'Inter:bold' if bold else 'Inter:medium'], capture_output=True, text=True).stdout
    return ImageFont.truetype(f, size)


def wrap(d, text, fnt, maxw):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=fnt) > maxw and cur:
            lines.append(cur)
            cur = w
        else:
            cur = t
    return lines + ([cur] if cur else [])


def center(d, y, text, fnt, fill, cx=W // 2):
    d.text((cx - d.textlength(text, font=fnt) / 2, y), text, font=fnt, fill=fill)


def next_ep(n):
    return next((e for e in CFG['series_episodes'] if e['n'] == n + 1), None)


def gradient_bg(c1, c2):
    im = Image.new('RGB', (W, H), c1)
    g = Image.radial_gradient('L').resize((W, H))
    return Image.composite(Image.new('RGB', (W, H), c1), Image.new('RGB', (W, H), c2), g)   # tâm sáng (c2), rìa tối (c1)


# ---------------------------------------------------------------- thẻ logo sau hook
def intro_png(n, title, path):
    im = gradient_bg((120, 18, 22), (176, 30, 35))
    d = ImageDraw.Draw(im)
    logo = os.path.join(ROOT, (POST.get('intro') or {}).get('logo') or '')
    y = 330
    if os.path.isfile(logo):
        lg = Image.open(logo).convert('RGBA')
        lg.thumbnail((720, 300))
        im.paste(lg, ((W - lg.width) // 2, y - 20), lg)
        y += lg.height + 20
    else:
        center(d, y, CFG['brand'].upper(), font(112, True), WHITE)
        y += 150
    d.rectangle([W // 2 - 90, y, W // 2 + 90, y + 4], fill=GOLD)
    center(d, y + 36, CFG['series'], font(44), (255, 235, 200))
    center(d, y + 120, f'TẬP {n}', font(34, True), GOLD)
    fnt = font(58, True)
    for i, t in enumerate(wrap(d, title, fnt, 1500)):
        center(d, y + 170 + i * 72, t, fnt, WHITE)
    im.save(path)


def intro_clip(n, title, out, sec=None):
    sec = sec or (POST.get('intro') or {}).get('sting_sec', 3.5)
    png = out + '.png'
    intro_png(n, title, png)
    frames = int(round(sec * FPS))
    sh(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', png, '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo',
        '-vf', f"zoompan=z='1+0.035*on/{frames}':d={frames}:s={W}x{H}:fps={FPS},fade=t=in:st=0:d=0.25,fade=t=out:st={sec - 0.3:.2f}:d=0.3,format=yuv420p",
        '-t', f'{sec:.3f}', *ENC, '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', '-shortest', out])
    os.remove(png)
    return out


# ---------------------------------------------------------------- khung đề xuất 10 giây cuối
def outro_png(n, path):
    O = POST['outro']
    S, B = O['slot'], O['video_box']
    nx = next_ep(n)
    im = gradient_bg((16, 10, 10), (58, 22, 24))
    d = ImageDraw.Draw(im)
    d.text((72, 56), CFG['brand'].upper(), font=font(34, True), fill=GOLD)
    d.text((72 + d.textlength(CFG['brand'].upper() + '   ', font=font(34, True)), 62), CFG['series'], font=font(28), fill=(220, 205, 190))
    # viền khung video chính
    d.rounded_rectangle([B['x'] - 4, B['y'] - 4, B['x'] + B['w'] + 4, B['y'] + B['h'] + 4], 10, outline=(255, 255, 255, 60), width=2)
    # nhãn + ô đề xuất
    lab = 'TẬP TIẾP THEO' if nx else 'XEM LẠI TỪ ĐẦU'
    d.text((S['x'], S['y'] - 52), lab, font=font(30, True), fill=GOLD)
    d.rounded_rectangle([S['x'], S['y'], S['x'] + S['w'], S['y'] + S['h']], 18, fill=(36, 20, 21), outline=GOLD, width=4)
    cx = S['x'] + S['w'] // 2
    tgt = nx or CFG['series_episodes'][0]
    center(d, S['y'] + 40, f"TẬP {tgt['n']}", font(54, True), GOLD, cx)
    f2 = font(34, True)
    for i, t in enumerate(wrap(d, tgt['title'], f2, S['w'] - 80)[:3]):
        center(d, S['y'] + 120 + i * 46, t, f2, WHITE, cx)
    pc = (cx, S['y'] + S['h'] - 62)
    d.ellipse([pc[0] - 30, pc[1] - 30, pc[0] + 30, pc[1] + 30], fill=RED)
    d.polygon([(pc[0] - 9, pc[1] - 15), (pc[0] - 9, pc[1] + 15), (pc[0] + 17, pc[1])], fill=WHITE)
    cap = 'Bấm vào khung này để xem tiếp' if nx else 'Bấm vào khung này để xem lại cả series'
    d.text((S['x'], S['y'] + S['h'] + 22), cap, font=font(30, True), fill=WHITE)
    d.text((S['x'], S['y'] + S['h'] + 70), 'Đăng ký kênh để không lỡ tập mới', font=font(26), fill=(220, 205, 190))
    d.text((B['x'], B['y'] + B['h'] + 28), f"Tập {n} đang kết thúc…", font=font(26), fill=(200, 185, 170))
    im.save(path)
    return dict(slot=S, slot_pct=dict(x=round(S['x'] / W * 100, 1), y=round(S['y'] / H * 100, 1), w=round(S['w'] / W * 100, 1), h=round(S['h'] / H * 100, 1)),
                target=tgt, is_next=bool(nx))


def apply_outro(video, out, n, work):
    """Ghép khung đề xuất vào đúng `sec` giây cuối: video thu nhỏ sang trái, ô đề xuất bên phải; chuyển cảnh mờ chéo, giữ nguyên âm thanh."""
    O = POST['outro']
    sec, fade, B = O['sec'], O['fade'], O['video_box']
    pr = probe(video)
    total = pr['vdur']
    if total < sec + 5:
        raise SystemExit(f'Video chỉ dài {total:.1f} s, quá ngắn để thêm outro {sec} s.')
    T = total - sec
    png = os.path.join(work, 'outro.png')
    info = outro_png(n, png)
    bar_y = B['y'] + B['h'] + 90
    bw = B['w']
    flt = (f"[0:v]split=2[h][t];[h]trim=0:{T:.3f},setpts=PTS-STARTPTS,fps={FPS},settb=1/{FPS}[h2];"
           f"[t]trim=start={T - fade:.3f},setpts=PTS-STARTPTS,scale={B['w']}:{B['h']}:flags=lanczos[s];"
           f"color=c=0x3A2A2A:s={bw}x6:r={FPS}:d={sec + fade:.3f},format=yuv420p[track];"
           f"color=c=0xF4C86E:s={bw}x6:r={FPS}:d={sec + fade:.3f},format=yuv420p[gold];"
           f"[track][gold]overlay=x='-{bw}+{bw}*min(1,max(0,(t-{fade})/{sec}))':y=0:shortest=1[bar];"
           f"[1:v]format=yuv420p[bg];[bg][s]overlay={B['x']}:{B['y']}:shortest=1[c];[c][bar]overlay={B['x']}:{bar_y}:shortest=1,fps={FPS},settb=1/{FPS}[t2];"
           f"[h2][t2]xfade=transition=fade:duration={fade}:offset={T - fade:.3f},fps={FPS},format=yuv420p[v]")
    sh(['ffmpeg', '-v', 'error', '-y', '-i', video, '-loop', '1', '-framerate', str(FPS), '-t', f'{sec + fade:.3f}', '-i', png,
        '-filter_complex', flt, '-map', '[v]', '-map', '0:a?', *ENC, '-c:a', 'copy', '-t', f'{total:.3f}', '-movflags', '+faststart', out])
    info.update(start=round(T, 3), end=round(total, 3), sec=sec)
    return info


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
