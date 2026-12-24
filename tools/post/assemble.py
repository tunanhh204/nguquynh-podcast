"""Dựng một tập từ các clip đã tiếp nhận: xóa watermark, cắt theo mốc lời, chèn B-roll, nhạc nền, chuẩn âm lượng, phụ đề.

    python3 tools/post/assemble.py TAP3            # dựng bản đầy đủ
    python3 tools/post/assemble.py TAP3 --allow-missing   # dựng thử khi còn thiếu clip (bỏ qua câu thiếu)

Cấu trúc: HOOK (câu gây tò mò, 3–5 giây) → thẻ logo → nội dung → 10 giây cuối có khung đề xuất sang tập kế (xem endcard.py).
Cần chạy tools/post/intake.py trước. Clip có lỗi vẫn được dựng nhưng được liệt kê trong báo cáo.
Đầu ra trong TAP3/post/render/: NGU_QUYNH_TAPn.mp4, NGU_QUYNH_TAPn.srt, timeline_tapn.json.
"""
import argparse, json, os, re, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from endcard import intro_clip, apply_outro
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


def best_join(pa, pb, a_said, b_starts, ta, tb, max_pause=1.2):
    """Tìm cặp khung giống nhau nhất: sau lời của câu trước và trước lời của câu này. None nếu không hơn chỗ nối (ta, tb) ít nhất 10%."""
    def gray(p, ss, t):
        r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{ss:.3f}', '-t', f'{t:.3f}', '-i', p, '-vf', f'fps={FPS},scale=320:180', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True)
        return np.frombuffer(r.stdout, np.uint8).reshape(-1, 180, 320).astype(np.int16)
    a0 = max(0, round((a_said + 0.05) * FPS))
    A = gray(pa, a0 / FPS, 0.8)           # khuôn kết: dứt lời là hết cảnh, không lấy cử động phía sau
    B = gray(pb, 0, max(2 / FPS, b_starts - 0.05))
    if not len(A) or not len(B):
        return None
    def diff(x, y):                      # người đứng trên phông tĩnh: chỉ lấy 14 ô khác nhiều nhất của mỗi nửa khung
        c = np.abs(x - y).reshape(18, 10, 32, 10).mean((1, 3))
        return sum(np.sort(h.ravel())[-14:].mean() for h in (c[:, :16], c[:, 16:]))
    i0, j0 = min(max(round(ta * FPS) - a0, 0), len(A) - 1), min(round(tb * FPS), len(B) - 1)
    best = None
    for i in range(len(A)):
        for j in range(len(B)):
            if (a0 + i) / FPS - a_said + b_starts - j / FPS <= max_pause:
                d = diff(A[i], B[j])
                if best is None or d < best[0]:
                    best = (d, i, j)
    if best is None or best[0] > diff(A[i0], B[j0]) * 0.9:
        return None
    return round((a0 + best[1]) / FPS, 3), round(best[2] / FPS, 3)


def plan(ep, allow_missing):
    segs, notes = [], []
    pod = [it for it in ep.items if it['kind'] == 'PODCAST' or it.get('voiceover')]
    for it in pod:
        rec = ep.intake(it)
        if not rec:
            if allow_missing:
                notes.append(f"Bỏ qua câu {it['entry']}: chưa có clip {it['filename']}.")
                continue
            raise SystemExit(f"Thiếu clip hoặc chưa tiếp nhận: {it['filename']} (câu {it['entry']}). Dùng --allow-missing để dựng thử.")
        pic = None
        if it.get('voiceover') and ep.voices:
            v = next((x for x in ep.voices if x['voice_for'] == it['n']), None)
            vr = v and ep.intake(v)
            if vr:                       # tiếng lấy từ clip phòng thu cùng câu, hình giữ của cảnh dẫn chứng
                pic, src, rec = rec, v, vr
            else:
                notes.append(f"Câu {it['entry']} ({it['filename']}): chưa có tiếng thu riêng, dùng tạm giọng trong clip dẫn chứng (có thể khác giọng người dẫn).")
        src = src if pic else it
        if rec.get('pass') is False:
            notes.append(f"Câu {it['entry']} ({src['filename']}) có lỗi: {'; '.join(rec['issues'])}")
        words = rec.get('words') or []
        first, last = (words[0]['s'], words[-1]['e']) if words else tuple(rec.get('span') or speech_span(ep.clip(src)))
        vdur = rec['probe']['vdur']
        a = max(0.0, first - POST['pad_in'])
        if first - POST['pad_in'] >= POST['head_skip']:
            a = max(a, POST['head_skip'])
        b = min(vdur - 1 / FPS, last + POST['pad_out'])
        # cảnh nối khung (extension v2.19.10+): cắt câu trước đúng khung đã nối, câu này chạy từ khung kế tiếp
        tk = rec.get('take') or {}
        prev = segs[-1] if segs else None
        if tk.get('chain_from') and tk.get('chain_cut') and prev and prev['item']['n'] == tk['chain_from']:
            pt = (ep.intake(prev['item']).get('take') or {}).get('version')
            if pt == tk.get('chain_version'):
                prev['b'] = round(min(tk['chain_cut'] + 1 / FPS, ep.intake(prev['item'])['probe']['vdur']), 3)
                a = 1 / FPS
                pair = best_join(ep.clip(prev['item']), ep.clip(it), prev['last'], first, prev['b'] - 1 / FPS, a)
                if pair:
                    prev['b'], a = round(pair[0] + 1 / FPS, 3), pair[1]
            else:
                notes.append(f"Câu {it['entry']} nối từ bản cũ của câu {prev['item']['entry']}: khung hình có thể không khớp, nên tạo lại.")
        seg = dict(item=it, words=words, a=round(a, 3), b=round(b, 3), first=first, last=last, broll=[])
        if pic:
            room = pic['probe']['vdur'] - 1 / FPS
            pa = max(0.0, min(POST['head_skip'], room - (b - a)))
            seg.update(voice=src, pic_a=round(pa, 3), stretch=round(max(1.0, min(1.25, (b - a) / (room - pa))), 4))
            if (b - a) / (room - pa) > 1.25:
                notes.append(f"Câu {it['entry']}: tiếng dài hơn hình nhiều, khung cuối cảnh dẫn chứng phải đứng yên một lúc.")
        cand = []
        for ev in ep.items:
            if ev['kind'] == 'EVIDENCE' and ev.get('parent_entry') == it['entry']:
                er = ep.intake(ev)
                if not er:
                    notes.append(f"Thiếu B-roll {ev['filename']} cho câu {it['entry']}: giữ hình phòng thu.")
                    continue
                cand.append((max(a, trigger_time(words, it['text'], ev.get('trigger_phrase') or '', first, last)), ev, er))
        # nhiều cảnh B-roll trong một câu: xếp theo cụm chèn, cảnh sau cắt cảnh trước, không chồng nhau
        cand.sort(key=lambda c: c[0])
        for k, (t0, ev, er) in enumerate(cand):
            nxt = cand[k + 1][0] if k + 1 < len(cand) else b
            d = min(er['probe']['vdur'] - 0.1, nxt - t0)
            if d >= 1.0:
                seg['broll'].append(dict(item=ev, t=round(t0 - a, 3), d=round(d, 3)))
            else:
                notes.append(f"B-roll {ev['filename']} (câu {it['entry']}) chỉ còn {d:.1f} s trước cảnh kế: bỏ, nên dời cụm chèn hoặc rút lời.")
        segs.append(seg)
    return segs, notes


# ---------------------------------------------------------------- 3) dựng từng đoạn
def render_seg(ep, k, seg):
    out = os.path.join(ep.work, 'render', f'seg_{k:03d}.mp4')
    src = ep.clean(seg['item'])
    dur = seg['b'] - seg['a']
    inputs = ['-ss', f"{seg['a']:.3f}", '-t', f'{dur:.3f}', '-i', src]
    fc = [f'[0:v]setpts=PTS-STARTPTS,fps={FPS},format=yuv420p[v0]']
    aud = 0
    if seg.get('voice'):                 # hình dẫn chứng (chậm lại chút nếu ngắn hơn lời) + tiếng phòng thu
        inputs = ['-ss', f"{seg['pic_a']:.3f}", '-i', src]
        fc = [f"[0:v]setpts=(PTS-STARTPTS)*{seg['stretch']},fps={FPS},tpad=stop_mode=clone:stop_duration={dur:.3f},trim=0:{dur:.3f},format=yuv420p[v0]"]
        aud = 1 + len(seg['broll'])
    last = 'v0'
    for j, br in enumerate(seg['broll'], 1):
        inputs += ['-t', f"{br['d']:.3f}", '-i', ep.clean(br['item'])]
        fc.append(f"[{j}:v]setpts=PTS-STARTPTS+{br['t']:.3f}/TB,fps={FPS},format=yuv420p[b{j}]")
        fc.append(f"[{last}][b{j}]overlay=enable='between(t,{br['t']:.3f},{br['t'] + br['d']:.3f})':eof_action=pass[v{j}]")
        last = f'v{j}'
    if aud:
        inputs += ['-ss', f"{seg['a']:.3f}", '-t', f'{dur:.3f}', '-i', ep.clip(seg['voice'])]
    fc.append(f'[{aud}:a]asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={max(0, dur - 0.03):.3f}:d=0.03[a]')
    sh(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(fc), '-map', f'[{last}]', '-map', '[a]',
        *ENC, *AENC, '-t', f'{dur:.3f}', out])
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


# ---------------------------------------------------------------- hướng dẫn gắn nút bấm khi đăng
def write_publish_guide(ep, timeline, outro, total):
    R = os.path.join(ep.work, 'render')
    json.dump(dict(episode=ep.n, video_seconds=round(total, 3), end_screen_start=outro['start'], end_screen_end=outro['end'],
                   slot_px=outro['slot'], slot_percent=outro['slot_pct'], link_to=outro['target'], is_next_episode=outro['is_next']),
              open(os.path.join(R, f'end_screen_tap{ep.n}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    tg = outro['target']
    dest = f"Tập {tg['n']}: {tg['title']}" if outro['is_next'] else 'playlist cả series (hoặc Tập 1)'
    hook_end = max([s_['end'] for s_ in timeline if s_.get('hook')] or [0])
    logo_end = next((s_['end'] for s_ in timeline if s_.get('extra') == 'intro'), hook_end)
    P = outro['slot_pct']
    md = '\n'.join([
        f"# Hướng dẫn đăng Tập {ep.n}: gắn nút bấm sang {dest}", '',
        f"Khung đề xuất trong video (từ giây {outro['start']:.1f} đến {outro['end']:.1f}) chỉ là hình. Nút bấm thật gắn khi đăng:", '',
        '**YouTube** (Studio → Nội dung → chọn video → Trình chỉnh sửa → Màn hình kết thúc):',
        f"1. Thêm yếu tố **Video** → *Chọn video cụ thể* → {dest}.",
        f"2. Cho yếu tố bắt đầu từ giây **{outro['start']:.0f}** (YouTube cho 5 đến 20 giây cuối).",
        f"3. Kéo yếu tố trùng ô viền vàng bên phải: góc trên trái ở {P['x']}% ngang, {P['y']}% dọc; rộng {P['w']}%, cao {P['h']}% khung hình "
        f"(= {outro['slot']['x']},{outro['slot']['y']} px, {outro['slot']['w']}×{outro['slot']['h']} px trên khung 1920×1080).",
        '4. Thêm yếu tố **Đăng ký** dưới ô đó nếu muốn.', '',
        '**Facebook, TikTok và nơi không có màn hình kết thúc**: ghim bình luận đầu tiên có đường dẫn tới ' + ('Tập ' + str(tg['n']) if outro['is_next'] else 'series') + ' và nhắc "bấm link ghim" trong mô tả.', '',
        f"Mốc thời gian: hook kết thúc giây {hook_end:.1f}; thẻ logo đến giây {logo_end:.1f}.", ''])
    open(os.path.join(R, f'HUONG_DAN_DANG_TAP{ep.n}.md'), 'w', encoding='utf-8').write(md)


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('episode')
    ap.add_argument('--allow-missing', action='store_true')
    ap.add_argument('--no-outro', action='store_true', help='bỏ khung đề xuất 10 giây cuối (chỉ để xem thử)')
    ap.add_argument('--no-intro', action='store_true', help='bỏ thẻ logo (hook vẫn đứng đầu)')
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
    nh = sum(1 for sg in segs if sg['item'].get('hook'))
    if any(not sg['item'].get('hook') for sg in segs[:nh]):
        raise SystemExit('Câu hook phải đứng đầu kịch bản.')
    intro_cfg = POST.get('intro') or {}
    for k, s_ in enumerate(segs, 1):
        f = render_seg(ep, k, s_)
        d = probe(f)['vdur']
        files.append(f)
        timeline.append(dict(entry=s_['item']['entry'], file=s_['item']['filename'], text=s_['item']['text'], voice=(s_.get('voice') or {}).get('filename'), a=s_['a'], b=s_['b'],
                             first=s_['first'], last=s_['last'], start=round(t, 3), end=round(t + d, 3), hook=bool(s_['item'].get('hook')),
                             broll=[dict(file=b_['item']['filename'], at=round(t + b_['t'], 3), d=b_['d'], view=b_['item'].get('view')) for b_ in s_['broll']]))
        t += d
        if k == nh and intro_cfg.get('mode') and not a.no_intro:      # thẻ logo ngay sau hook
            f = intro_clip(ep.n, ep.meta.get('episode_title') or '', os.path.join(ep.work, 'render', 'intro.mp4'), intro_cfg.get('sting_sec'))
            d = probe(f)['vdur']
            files.append(f)
            timeline.append(dict(extra='intro', start=round(t, 3), end=round(t + d, 3)))
            t += d
    lst = os.path.join(ep.work, 'render', 'concat.txt')
    open(lst, 'w').write(''.join(f"file '{f}'\n" for f in files))
    joined = os.path.join(ep.work, 'render', 'joined.mp4')
    sh(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', joined])
    outro = None
    if POST.get('outro') and not a.no_outro:
        print('Ghép khung đề xuất 10 giây cuối...', flush=True)
        j2 = os.path.join(ep.work, 'render', 'joined_outro.mp4')
        outro = apply_outro(joined, j2, ep.n, os.path.join(ep.work, 'render'))
        joined = j2
        timeline.append(dict(extra='outro', start=outro['start'], end=round(t, 3)))
    print('Trộn nhạc và chuẩn âm lượng...', flush=True)
    name = f'NGU_QUYNH_TAP{ep.n}'
    final = os.path.join(ep.work, 'render', name + '.mp4')
    mix(ep, joined, t, final)
    srt(timeline, os.path.join(ep.work, 'render', name + '.srt'))
    if outro:
        write_publish_guide(ep, timeline, outro, t)
    json.dump(dict(total=round(t, 3), notes=notes, watermark=wm, segments=timeline, outro=outro),
              open(os.path.join(ep.work, 'render', f'timeline_tap{ep.n}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'Xong: {final} ({t:.1f} s, {len(segs)} câu)')
    for n_ in notes:
        print('  LƯU Ý: ' + n_)


if __name__ == '__main__':
    main()
