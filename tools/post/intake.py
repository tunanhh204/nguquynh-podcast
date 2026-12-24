"""Tiếp nhận clip: kiểm tra kỹ thuật, đối chiếu lời với kịch bản, dò watermark, cập nhật bảng theo dõi.

    python3 tools/post/intake.py TAP3              # kiểm tra mọi clip mới trong TAP3/clips/
    python3 tools/post/intake.py TAP3 --all        # kiểm tra lại cả clip đã kiểm
    python3 tools/post/intake.py TAP3 --only 5 7   # chỉ clip số 5 và 7

Kết quả từng clip: TAP3/post/intake/line_NNN.mp4.json. Báo cáo đợt: TAP3/post/intake/BAO_CAO.md.
Bảng TAP3/theo_doi_tap3.csv được điền cột "đã nhận", "đạt", "ghi chú lỗi".
"""
import argparse, csv, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CFG, POST, W, H, FPS, Episode, probe, letterbox, black_frames, scene_cuts, read_frames, asr, compare, star_score, speech_span


def try_asr(p):
    try:
        return asr(p), None
    except Exception as e:  # mô hình ASR chưa tải được (mạng) hoặc lỗi giải mã
        return None, f'{type(e).__name__}: {str(e)[:120]}'


def check_clip(ep, it):
    p = ep.clip(it)
    pr = probe(p)
    issues = []
    if (pr['width'], pr['height']) != (W, H):
        issues.append(f"kích thước {pr['width']}×{pr['height']}, cần {W}×{H}")
    if abs(pr['fps'] - FPS) > 0.05:
        issues.append(f"{pr['fps']} fps, cần {FPS}")
    lb = letterbox(p)
    if lb >= 0.25:
        issues.append(f"viền đen {lb:.1f} s")
    bl = [b for b in black_frames(p) if b[1] - b[0] >= 0.08]
    if bl:
        issues.append('khung đen ' + ', '.join(f'{a:.1f}–{b:.1f}s' for a, b in bl))
    # watermark: đo trên 1 khung/giây
    frames = list(read_frames(p, vf='fps=1'))
    ws = star_score(frames)
    has_star = sum(s > POST['watermark']['detect_threshold'] for s in ws) >= max(1, len(ws) // 3)
    rec = dict(file=it['filename'], entry=it['entry'], kind=it['kind'], probe=pr, letterbox_s=lb, black=bl,
               watermark=dict(present=has_star, median_score=round(float(sorted(ws)[len(ws) // 2]), 3) if ws else None))
    if (it['kind'] == 'PODCAST' or it.get('voiceover')):
        words, err = try_asr(p)
        if words is None:
            first, last = speech_span(p)
            rec.update(words=None, span=[first, last], asr_error=err)
            rec['warnings'] = ['CHƯA đối chiếu lời: không chạy được ASR (' + err + ')']
            words, cmp = [], None
        else:
            cmp = compare(it['text'], words)
    if (it['kind'] == 'PODCAST' or it.get('voiceover')) and cmp is not None:
        rec.update(words=words, compare={k: v for k, v in cmp.items() if k != 'pairs'})
        if cmp['score'] < POST['pass_score']:
            issues.append(f"lời khớp {cmp['score']:.0%}")
        if cmp['missing']:
            issues.append('thiếu: ' + ' | '.join(cmp['missing']))
        if cmp['extra']:
            issues.append('thừa/sai: ' + ' | '.join(cmp['extra']))
        if cmp['repeats']:
            issues.append('lặp: ' + ', '.join(cmp['repeats']))
        if words and pr['vdur'] - words[-1]['e'] < 0.12:
            issues.append('câu bị cắt sát cuối clip')
    if (it['kind'] == 'PODCAST' or it.get('voiceover')):
        cuts = [t for t in scene_cuts(p) if 0.3 < t < pr['vdur'] - 0.3]
        if cuts:
            issues.append('có cắt cảnh trong clip ở ' + ', '.join(f'{t:.1f}s' for t in cuts))
    else:
        words = (try_asr(p)[0] or []) if pr['has_audio'] else []
        if len(words) >= 3:
            issues.append('B-roll có người nói: ' + ' '.join(w['w'] for w in words[:8]))
        cuts = [t for t in scene_cuts(p) if 0.3 < t < pr['vdur'] - 0.3]
        if cuts:
            issues.append('B-roll có cắt cảnh ở ' + ', '.join(f'{t:.1f}s' for t in cuts))
        if pr['vdur'] < it['seconds'] - 1.5:
            issues.append(f"B-roll ngắn {pr['vdur']:.1f}s")
    rec['issues'] = issues
    rec['pass'] = (not issues) if not rec.get('warnings') else (False if issues else None)
    return rec


def update_csv(ep, recs):
    path = os.path.join(ep.dir, f'theo_doi_tap{ep.n}.csv')
    if not os.path.exists(path):
        return
    rows = list(csv.reader(open(path, encoding='utf-8-sig')))
    head, body = rows[0], rows[1:]
    ci = {h: i for i, h in enumerate(head)}
    for r in body:
        rec = recs.get(r[ci['file']])
        if rec:
            r[ci['đã nhận']] = 'x'
            r[ci['đạt']] = {True: 'x', False: 'LỖI', None: '?'}[rec['pass']]
            r[ci['ghi chú lỗi']] = '; '.join(rec['issues'] + rec.get('warnings', []))
    with open(path, 'w', newline='', encoding='utf-8-sig') as f:
        csv.writer(f).writerows([head] + body)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('episode')
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--only', type=int, nargs='*')
    a = ap.parse_args()
    ep = Episode(a.episode)
    mpath = os.path.join(ep.clips, '_manifest.json')          # extension v2.3.21+: bản đã chọn, prompt thật đã gửi
    man = {l['n']: l for l in json.load(open(mpath, encoding='utf-8')).get('lines', [])} if os.path.exists(mpath) else {}
    done, todo = {}, []
    for it in ep.items + ep.voices:
        if a.only and it['n'] not in a.only:
            continue
        if not os.path.exists(ep.clip(it)):
            continue
        old = ep.intake(it)
        if old and not a.all and not a.only and old.get('mtime') == os.path.getmtime(ep.clip(it)):
            done[it['filename']] = old
            continue
        todo.append(it)
    for it in todo:
        print(f"→ {it['filename']} ({it['entry']})", flush=True)
        rec = check_clip(ep, it)
        rec['mtime'] = os.path.getmtime(ep.clip(it))
        if it['n'] in man:
            m = man[it['n']]
            rec['take'] = {k: m.get(k) for k in ('version', 'attempt', 'takes', 'variant', 'chain_from', 'chain_cut', 'chain_version', 'seconds', 'prompt_sent')}
            if m.get('text') and m['text'].strip() != it['text'].strip():
                rec['issues'].append('extension đã tạo clip theo lời khác với kịch bản hiện tại (kịch bản đã sửa sau khi tạo?)')
                rec['pass'] = False
        json.dump(rec, open(os.path.join(ep.work, 'intake', it['filename'] + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        done[it['filename']] = rec
        print({True: '   ĐẠT', False: '   LỖI: ', None: '   CHƯA RÕ: '}[rec['pass']] + '; '.join(rec['issues'] + rec.get('warnings', [])), flush=True)
    update_csv(ep, done)
    have = {it['filename'] for it in ep.items if os.path.exists(ep.clip(it))}
    missing = [it for it in ep.items if it['filename'] not in have]
    ok = [r for r in done.values() if r['pass'] is True]
    bad = [r for r in done.values() if r['pass'] is False]
    unk = [r for r in done.values() if r['pass'] is None]
    L = [f"# Tiếp nhận clip Tập {ep.n}", '',
         f"Đã nhận {len(have)}/{len(ep.items)} clip · đạt {len(ok)} · lỗi {len(bad)} · chưa đối chiếu lời {len(unk)} · còn thiếu {len(missing)}", '']
    if bad:
        L += ['## Clip cần tạo lại', '', '| Clip | Câu | Lỗi |', '|---|---|---|']
        L += [f"| {r['file']} | {r['entry']} | {'; '.join(r['issues'])} |" for r in sorted(bad, key=lambda r: r['file'])]
        L.append('')
    if missing:
        L += ['## Clip chưa nhận', '', ', '.join(f"{it['filename']} ({it['entry']})" for it in missing), '']
    wm = [r['file'] for r in done.values() if r['watermark']['present']]
    L.append(f"Watermark ngôi sao phát hiện ở {len(wm)}/{len(done)} clip (sẽ xóa khi dựng).")
    open(os.path.join(ep.work, 'intake', 'BAO_CAO.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
