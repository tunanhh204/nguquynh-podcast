"""QC tự động bản dựng trước khi xuất.

    python3 tools/post/qc.py TAP3            # kiểm tra TAP3/post/render/NGU_QUYNH_TAP3.mp4
    python3 tools/post/qc.py TAP3 --asr      # thêm đối chiếu lời từng câu bằng ASR (chậm hơn)

Kết quả: TAP3/post/render/QC_TAP3.md. Mã thoát 1 nếu có hạng mục KHÔNG ĐẠT.
"""
import argparse, json, os, re, subprocess, sys, tempfile
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CFG, POST, W, H, FPS, Episode, probe, letterbox, black_frames, read_frames, star_score, asr, compare, run


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('episode')
    ap.add_argument('--asr', action='store_true')
    a = ap.parse_args()
    ep = Episode(a.episode)
    R = os.path.join(ep.work, 'render')
    name = f'NGU_QUYNH_TAP{ep.n}'
    video = os.path.join(R, name + '.mp4')
    tl = json.load(open(os.path.join(R, f'timeline_tap{ep.n}.json'), encoding='utf-8'))
    rows = []

    def row(item, ok, value, target):
        rows.append((item, 'ĐẠT' if ok else 'KHÔNG ĐẠT', value, target))

    pr = probe(video)
    row('Kích thước, khung hình', (pr['width'], pr['height']) == (W, H) and abs(pr['fps'] - FPS) < 0.05,
        f"{pr['width']}×{pr['height']}, {pr['fps']} fps", f'{W}×{H}, {FPS} fps')
    row('Độ dài khớp timeline', abs(pr['vdur'] - tl['total']) < 2 / FPS, f"{pr['vdur']:.2f} s", f"{tl['total']:.2f} s")
    dec = run(['ffmpeg', '-v', 'error', '-i', video, '-f', 'null', '-'])
    row('Giải mã toàn bộ file', not dec.stderr.strip(), 'lỗi: ' + dec.stderr.strip()[:80] if dec.stderr.strip() else 'không lỗi', 'không lỗi')
    bl = black_frames(video)
    row('Khung đen', not bl, ', '.join(f'{x:.1f}–{y:.1f}s' for x, y in bl) or '0', '0')
    lb = letterbox(video)
    row('Viền đen', lb < 0.25, f'{lb:.2f} s', '0 s')
    fz = run(['ffmpeg', '-v', 'info', '-i', video, '-vf', 'freezedetect=n=0.001:d=1.5', '-an', '-f', 'null', '-'])
    fzs = re.findall(r'freeze_start: ([\d.]+)', fz.stderr)
    row('Đứng hình > 1,5 s', not fzs, ', '.join(f'{float(x):.1f}s' for x in fzs) or '0', '0')
    frames = list(read_frames(video, vf='fps=1'))
    ws = np.array(star_score(frames))
    bad = np.where(ws > POST['watermark']['detect_threshold'])[0]
    row('Watermark ngôi sao còn sót', len(bad) == 0, (f"{len(bad)} giây, ví dụ {', '.join(str(int(x)) + 's' for x in bad[:6])}" if len(bad) else '0'), '0')
    lr = run(['ffmpeg', '-v', 'info', '-i', video, '-af', 'ebur128=peak=true', '-f', 'null', '-'])
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', lr.stderr)[-1])
    TP = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', lr.stderr)[-1])
    LRA = float(re.findall(r'LRA:\s+(-?[\d.]+) LU', lr.stderr)[-1])
    L = POST['loudness']
    row('Độ to tích hợp', abs(I - L['I']) <= 1, f'{I:.1f} LUFS', f"{L['I']} ± 1 LUFS")
    row('Đỉnh thật (True Peak)', TP <= L['TP'] + 0.5, f'{TP:.1f} dBTP', f"≤ {L['TP'] + 0.5} dBTP")
    row('Biên độ to nhỏ (LRA)', LRA <= L['LRA'], f'{LRA:.1f} LU', f"≤ {L['LRA']} LU")
    sl = run(['ffmpeg', '-v', 'info', '-i', video, '-af', 'silencedetect=n=-45dB:d=1.0', '-f', 'null', '-'])
    sls = re.findall(r'silence_start: ([\d.]+)', sl.stderr)
    row('Khoảng lặng > 1 s', not sls, ', '.join(f'{float(x):.1f}s' for x in sls) or '0', '0')
    gaps = [(s['entry'], round(s['start'] + s['first'] - s['a'] - (p['start'] + p['last'] - p['a']), 2))
            for p, s in zip(tl['segments'], tl['segments'][1:]) if 'entry' in p and 'entry' in s]
    long = [g for g in gaps if g[1] > 0.9]
    row('Khoảng trống giữa hai lượt lời', not long, ', '.join(f'{e}: {g}s' for e, g in long) or f'tối đa {max([g for _, g in gaps] or [0]):.2f} s', '≤ 0,9 s')
    srt = os.path.join(R, name + '.srt')
    row('Phụ đề', os.path.exists(srt) and os.path.getsize(srt) > 0, 'có' if os.path.exists(srt) else 'thiếu', 'có')
    # ---- cấu trúc mở đầu / kết thúc / B-roll (góp ý 15/12/2026)
    segs = tl['segments']
    hk = [x for x in segs if x.get('hook')]
    LIM = CFG['limits']
    if hk:
        hd = hk[-1]['end'] - hk[0]['start']
        row('Hook mở đầu 3–5 giây (trước logo)', hk[0]['start'] == 0 and LIM['hook_min_sec'] - 0.2 <= hd <= LIM['hook_max_sec'] + 0.4,
            f'{hd:.1f} s, bắt đầu giây {hk[0]["start"]:.1f}', f"{LIM['hook_min_sec']:g}–{LIM['hook_max_sec']:g} s ở giây 0")
        st = next((x for x in segs if x.get('extra') == 'intro'), None)
        if (POST.get('intro') or {}).get('mode'):
            row('Thẻ logo ngay sau hook', bool(st) and abs(st['start'] - hk[-1]['end']) < 0.1 and st['end'] <= 10.5,
                f"{st['start']:.1f}–{st['end']:.1f} s" if st else 'thiếu', 'sau hook, xong trước giây 10')
    else:
        row('Hook mở đầu 3–5 giây (trước logo)', False, 'không có câu hook', 'có')
    if POST.get('outro'):
        o = tl.get('outro')
        ok_o = bool(o) and abs((o['end'] - o['start']) - POST['outro']['sec']) < 0.15 and abs(o['end'] - tl['total']) < 0.15
        okpix = False
        if ok_o:
            sl = o['slot']
            png = os.path.join(R, '_qc_outro.png')
            run(['ffmpeg', '-v', 'error', '-y', '-ss', f"{o['start'] + 4:.2f}", '-i', video, '-frames:v', '1', png])
            from PIL import Image
            im = Image.open(png).convert('RGB')
            px = [im.getpixel((sl['x'] + dx, sl['y'] + sl['h'] // 2)) for dx in (0, 1, 2)]
            okpix = any(min(p_) > 200 for p_ in px)                    # viền trắng của ô đề xuất
            os.remove(png)
        row('Khung đề xuất ở 10 giây cuối', ok_o and okpix, f"{o['start']:.1f}–{o['end']:.1f} s, ô đề xuất {'thấy' if okpix else 'KHÔNG thấy'}" if o else 'thiếu', f"{POST['outro']['sec']} s cuối, ô viền trắng")
    # B-roll phủ đoạn kiến thức dài
    byfile = {x['filename']: x for x in ep.items}
    prev_claims = []
    runs, cur = [], []
    for sg in segs:
        it = next((x for x in ep.items if (x['kind'] == 'PODCAST' or x.get('voiceover')) and x['entry'] == sg.get('entry')), None)
        if it and it.get('claim') and not it.get('hook'):
            cur.append(sg)
        else:
            if len(cur) >= LIM['knowledge_run']:
                runs.append(cur)
            cur = []
    if len(cur) >= LIM['knowledge_run']:
        runs.append(cur)
    for rn in runs:
        dur = sum(x['end'] - x['start'] for x in rn)
        vo = {x_['entry'] for x_ in ep.items if x_.get('voiceover')}
        cov = sum((x['end'] - x['start']) if x.get('entry') in vo else sum(min(b_['d'], x['end'] - x['start']) for b_ in x['broll']) for x in rn) / max(0.1, dur)
        row(f"B-roll thực tế phủ đoạn kiến thức {rn[0]['entry']}–{rn[-1]['entry']}", cov >= LIM['knowledge_broll_cover'] - 0.05,
            f'{cov:.0%} của {dur:.0f} s', f"≥ {LIM['knowledge_broll_cover']:.0%}")
    words_rows = []
    if a.asr:
        with tempfile.TemporaryDirectory() as td:
            low = []
            for s in tl['segments']:
                if 'entry' not in s:
                    continue
                wav = os.path.join(td, 'x.wav')
                run(['ffmpeg', '-v', 'error', '-y', '-ss', str(s['start']), '-to', str(s['end']), '-i', video, '-ac', '1', '-ar', '16000', wav])
                c = compare(s['text'], asr(wav))
                words_rows.append((s['entry'], c['score'], '; '.join(c['missing'] + c['extra'])))
                if c['score'] < POST['pass_score']:
                    low.append(s['entry'])
            row('Lời thoại so với kịch bản', not low, f"{len(words_rows) - len(low)}/{len(words_rows)} câu khớp", f"≥ {POST['pass_score']:.0%} mỗi câu")
    fail = [r for r in rows if r[1] != 'ĐẠT']
    md = [f'# QC bản dựng Tập {ep.n}', '', f"File: `{os.path.basename(video)}` · {pr['vdur']:.1f} s · {len(tl['segments'])} đoạn",
          '', f"**Kết luận: {'ĐẠT' if not fail else 'CHƯA ĐẠT (' + str(len(fail)) + ' hạng mục)'}**", '',
          '| Hạng mục | Kết quả | Đo được | Mục tiêu |', '|---|---|---|---|'] + [f'| {a_} | {b} | {c} | {d} |' for a_, b, c, d in rows]
    if words_rows:
        md += ['', '## Lời thoại từng câu', '', '| Câu | Khớp | Lệch |', '|---|---|---|'] + [f'| {e} | {s:.0%} | {d} |' for e, s, d in words_rows]
    if tl.get('notes'):
        md += ['', '## Lưu ý khi dựng', ''] + ['- ' + n for n in tl['notes']]
    if not a.asr:
        md += ['', '_Chưa đối chiếu lời bằng ASR trên bản dựng: chạy lại với `--asr`._']
    out = os.path.join(R, f'QC_TAP{ep.n}.md')
    open(out, 'w', encoding='utf-8').write('\n'.join(md) + '\n')
    print('\n'.join(md))
    sys.exit(1 if fail else 0)


if __name__ == '__main__':
    main()
