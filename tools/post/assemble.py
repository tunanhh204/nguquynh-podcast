"""Dựng một tập từ các clip đã tiếp nhận: xóa watermark, cắt theo mốc lời, chèn B-roll, nhạc nền, chuẩn âm lượng, phụ đề.

    python3 tools/post/assemble.py TAP3            # dựng bản đầy đủ
    python3 tools/post/assemble.py TAP3 --allow-missing   # dựng thử khi còn thiếu clip (bỏ qua câu thiếu)

Cần chạy tools/post/intake.py trước. Clip có lỗi vẫn được dựng nhưng được liệt kê trong báo cáo.
Đầu ra trong TAP3/post/render/: NGU_QUYNH_TAPn.mp4, NGU_QUYNH_TAPn.srt, timeline_tapn.json.
"""
import argparse, json, os, re, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, CFG, POST, W, H, FPS, Episode, probe, read_frames, star_score, remove_star, speech_span, toks, norm

ENC = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-r', str(FPS)]
AENC = ['-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2']


def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit('Lỗi ffmpeg:\n' + ' '.join(cmd) + '\n' + r.stderr[-2000:])
    return r


# ---------------------------------------------------------------- 1) xóa watermark từng clip (làm một lần, lưu vào post/clean/)
def calibrate(path):
    """Chọn độ phủ a0 làm ngôi sao biến mất rõ nhất trên clip này; None nếu clip không có sao."""
    frames = list(read_frames(path, vf='fps=2'))
    if np.median(star_score(frames)) < POST['watermark']['detect_threshold']:
        return None
    def cost(a0, dx, dy):
        return abs(np.mean(star_score([remove_star(f, a0, dx, dy) for f in frames], a0, dx, dy)))
    best = min((cost(a0, 0, 0), float(a0), 0.0, 0.0) for a0 in np.arange(0.24, 0.42, 0.02))
    for dx in (-1, -0.5, 0, 0.5, 1):
        for dy in (-1, -0.5, 0, 0.5, 1):
            c = cost(best[1], dx, dy)
            if c < best[0] - 0.01:          # chỉ dời vị trí khi cải thiện rõ
                best = (c, best[1], dx, dy)
    return dict(a0=round(best[1], 3), dx=best[2], dy=best[3])


def clean_clip(src, dst):
    if os.path.exists(dst) and os.path.getmtime(dst) > os.path.getmtime(src):
        return json.load(open(dst + '.json'))
    cal = calibrate(src)
    pr = probe(src)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-i', src, '-map', '0:v', '-map', '1:a?', *ENC[:-2], '-crf', '14', *AENC, '-shortest', dst], stdin=subprocess.PIPE)
    for f in read_frames(src, vf=f'fps={FPS}'):
        enc.stdin.write((remove_star(f, **cal) if cal else f).tobytes())
    enc.stdin.close()
    enc.wait()
    info = dict(star=cal, vdur=pr['vdur'])
    if cal:
        left = np.median(star_score(list(read_frames(dst, vf='fps=1'))))
        info['residual'] = round(float(left), 3)
    json.dump(info, open(dst + '.json', 'w'))
    return info


# ---------------------------------------------------------------- 2) kế hoạch cắt
def trigger_time(words, text, trigger, first, last):
    """Thời điểm (trong clip) bắt đầu cụm chèn B-roll."""
    tt = toks(trigger)
    if words and tt:
        hw = [norm(w['w']) for w in words]
        for i in range(len(hw)):
            if hw[i:i + len(tt)] == tt or (hw[i] == tt[0] and hw[i + 1:i + 2] == tt[1:2]):
                return words[i]['s']
    tk = toks(text)
    k = next((i for i in range(len(tk)) if tk[i:i + len(tt)] == tt), 0)
    return first + (last - first) * k / max(1, len(tk))


def plan(ep, allow_missing):
    segs, notes = [], []
    pod = [it for it in ep.items if it['kind'] == 'PODCAST']
    for it in pod:
        rec = ep.intake(it)
        if not rec:
            if allow_missing:
                notes.append(f"Bỏ qua câu {it['entry']}: chưa có clip {it['filename']}.")
                continue
            raise SystemExit(f"Thiếu clip hoặc chưa tiếp nhận: {it['filename']} (câu {it['entry']}). Dùng --allow-missing để dựng thử.")
        if rec.get('pass') is False:
            notes.append(f"Câu {it['entry']} ({it['filename']}) có lỗi: {'; '.join(rec['issues'])}")
        words = rec.get('words') or []
        first, last = (words[0]['s'], words[-1]['e']) if words else tuple(rec.get('span') or speech_span(ep.clip(it)))
        vdur = rec['probe']['vdur']
        a = max(0.0, first - POST['pad_in'])
        if first - POST['pad_in'] >= POST['head_skip']:
            a = max(a, POST['head_skip'])
        b = min(vdur - 1 / FPS, last + POST['pad_out'])
        seg = dict(item=it, words=words, a=round(a, 3), b=round(b, 3), first=first, last=last, broll=[])
        for ev in ep.items:
            if ev['kind'] == 'EVIDENCE' and ev.get('parent_entry') == it['entry']:
                er = ep.intake(ev)
                if not er:
                    notes.append(f"Thiếu B-roll {ev['filename']} cho câu {it['entry']}: giữ hình phòng thu.")
                    continue
                t0 = max(a, trigger_time(words, it['text'], ev.get('trigger_phrase') or '', first, last))
                d = min(er['probe']['vdur'] - 0.1, b - t0)
                if d >= 1.0:
                    seg['broll'].append(dict(item=ev, t=round(t0 - a, 3), d=round(d, 3)))
        segs.append(seg)
    return segs, notes


# ---------------------------------------------------------------- 3) dựng từng đoạn
def render_seg(ep, k, seg):
    out = os.path.join(ep.work, 'render', f'seg_{k:03d}.mp4')
    src = ep.clean(seg['item'])
    dur = seg['b'] - seg['a']
    inputs = ['-ss', f"{seg['a']:.3f}", '-t', f'{dur:.3f}', '-i', src]
    fc = [f'[0:v]setpts=PTS-STARTPTS,fps={FPS},format=yuv420p[v0]']
    last = 'v0'
    for j, br in enumerate(seg['broll'], 1):
        inputs += ['-t', f"{br['d']:.3f}", '-i', ep.clean(br['item'])]
        fc.append(f"[{j}:v]setpts=PTS-STARTPTS+{br['t']:.3f}/TB,fps={FPS},format=yuv420p[b{j}]")
        fc.append(f"[{last}][b{j}]overlay=enable='between(t,{br['t']:.3f},{br['t'] + br['d']:.3f})':eof_action=pass[v{j}]")
        last = f'v{j}'
    fc.append(f'[0:a]asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={max(0, dur - 0.03):.3f}:d=0.03[a]')
    sh(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(fc), '-map', f'[{last}]', '-map', '[a]',
        *ENC, *AENC, '-t', f'{dur:.3f}', out])
    return out


def norm_extra(path, out):
    """Intro/outro: đưa về cùng định dạng để ghép."""
    sh(['ffmpeg', '-v', 'error', '-y', '-i', path, '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo',
        '-filter_complex', f'[0:v]scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,fps={FPS},format=yuv420p[v]',
        '-map', '[v]', '-map', '0:a?', '-map', '1:a', *ENC, *AENC, '-shortest', out])
    return out


# ---------------------------------------------------------------- 4) âm thanh: nhạc nền + chuẩn âm lượng
def loudness(path, extra_af=''):
    af = (extra_af + ',' if extra_af else '') + 'loudnorm=I=-16:TP=-2:LRA=11:print_format=json'
    r = sh(['ffmpeg', '-v', 'info', '-i', path, '-af', af, '-f', 'null', '-'])
    return json.loads(r.stderr[r.stderr.rindex('{'):r.stderr.rindex('}') + 1])


def mix(ep, video, total, out):
    L = POST['loudness']
    voice_l = float(loudness(video)['input_i'])
    music = os.path.join(ROOT, POST['music']) if POST.get('music') else None
    if music and os.path.exists(music):
        music_l = float(loudness(music)['input_i'])
        gain = (voice_l + POST['music_db']) - music_l          # music_db: nhạc thấp hơn giọng bao nhiêu dB (âm)
        D = POST['duck']
        fc = (f"[1:a]volume={gain:.2f}dB,atrim=0:{total:.3f},afade=t=in:d=1.5,afade=t=out:st={max(0, total - 3):.3f}:d=3[m];"
              f"[0:a]asplit=2[v][key];[m][key]sidechaincompress=threshold={D['threshold']}:ratio={D['ratio']}:attack={D['attack']}:release={D['release']}[md];"
              f"[v][md]amix=inputs=2:duration=first:normalize=0[mx]")
        pre = os.path.join(ep.work, 'render', 'premix.wav')
        sh(['ffmpeg', '-v', 'error', '-y', '-i', video, '-stream_loop', '-1', '-i', music, '-filter_complex', fc, '-map', '[mx]', '-ar', '48000', pre])
    else:
        pre = os.path.join(ep.work, 'render', 'premix.wav')
        sh(['ffmpeg', '-v', 'error', '-y', '-i', video, '-vn', '-ar', '48000', pre])
    m = loudness(pre)
    ln = (f"loudnorm=I={L['I']}:TP={L['TP']}:LRA={L['LRA']}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    sh(['ffmpeg', '-v', 'error', '-y', '-i', video, '-i', pre, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', ln + ',aresample=48000',
        *AENC, '-movflags', '+faststart', out])


# ---------------------------------------------------------------- 5) phụ đề (chữ theo kịch bản, thời gian theo lời)
def chunks(text, n):
    out, cur = [], ''
    for w in text.split():
        if cur and len(cur) + 1 + len(w) > n:
            out.append(cur)
            cur = w
        else:
            cur = (cur + ' ' + w).strip()
        if re.search(r'[.!?…]$', w) and len(cur) > n * 0.45:
            out.append(cur)
            cur = ''
    if cur:
        out.append(cur)
    return out


def ts(t):
    ms = int(round(t * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


def srt(timeline, path):
    cues = []
    for s in timeline:
        if s.get('extra'):
            continue
        t0, t1 = s['start'] + s['first'] - s['a'], s['start'] + s['last'] - s['a']
        parts = chunks(s['text'], POST['subtitle_max_chars'])
        tot = sum(len(p) for p in parts)
        c = t0
        for p in parts:
            d = (t1 - t0) * len(p) / max(1, tot)
            cues.append((c, c + d, p))
            c += d
    with open(path, 'w', encoding='utf-8') as f:
        for i, (a, b, t) in enumerate(cues, 1):
            f.write(f'{i}\n{ts(a)} --> {ts(b)}\n{t}\n\n')


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('episode')
    ap.add_argument('--allow-missing', action='store_true')
    a = ap.parse_args()
    ep = Episode(a.episode)
    segs, notes = plan(ep, a.allow_missing)
    if not segs:
        raise SystemExit('Không có đoạn nào để dựng.')
    print(f'Xóa watermark {sum(1 + len(s["broll"]) for s in segs)} clip...', flush=True)
    wm = {}
    for s in segs:
        for it in [s['item']] + [b['item'] for b in s['broll']]:
            wm[it['filename']] = clean_clip(ep.clip(it), ep.clean(it))
    print('Dựng từng đoạn...', flush=True)
    files, timeline, t = [], [], 0.0
    if POST.get('intro'):
        f = norm_extra(os.path.join(ROOT, POST['intro']), os.path.join(ep.work, 'render', 'intro.mp4'))
        d = probe(f)['vdur']
        files.append(f)
        timeline.append(dict(extra='intro', start=0.0, end=d))
        t = d
    for k, s in enumerate(segs, 1):
        f = render_seg(ep, k, s)
        d = probe(f)['vdur']
        files.append(f)
        timeline.append(dict(entry=s['item']['entry'], file=s['item']['filename'], text=s['item']['text'], a=s['a'], b=s['b'],
                             first=s['first'], last=s['last'], start=round(t, 3), end=round(t + d, 3),
                             broll=[dict(file=b['item']['filename'], at=round(t + b['t'], 3), d=b['d']) for b in s['broll']]))
        t += d
    if POST.get('outro'):
        f = norm_extra(os.path.join(ROOT, POST['outro']), os.path.join(ep.work, 'render', 'outro.mp4'))
        d = probe(f)['vdur']
        files.append(f)
        timeline.append(dict(extra='outro', start=round(t, 3), end=round(t + d, 3)))
        t += d
    lst = os.path.join(ep.work, 'render', 'concat.txt')
    open(lst, 'w').write(''.join(f"file '{f}'\n" for f in files))
    joined = os.path.join(ep.work, 'render', 'joined.mp4')
    sh(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', joined])
    print('Trộn nhạc và chuẩn âm lượng...', flush=True)
    name = f'NGU_QUYNH_TAP{ep.n}'
    final = os.path.join(ep.work, 'render', name + '.mp4')
    mix(ep, joined, t, final)
    srt(timeline, os.path.join(ep.work, 'render', name + '.srt'))
    json.dump(dict(total=round(t, 3), notes=notes, watermark=wm, segments=timeline),
              open(os.path.join(ep.work, 'render', f'timeline_tap{ep.n}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'Xong: {final} ({t:.1f} s, {len(segs)} câu)')
    for n_ in notes:
        print('  LƯU Ý: ' + n_)


if __name__ == '__main__':
    main()
