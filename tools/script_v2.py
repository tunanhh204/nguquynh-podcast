#!/usr/bin/env python3
"""Công cụ cho kịch bản Tập V2.x (chưa sinh prompt).

  derive  <script.json>   tính lại MỌI dữ liệu dẫn xuất từ lời thoại (từ nhấn không đổi, nhưng số từ, ngắt nghỉ,
                          thời lượng, ngữ cảnh trước/sau, timeline, tổng hợp) và ghi lại vào chính file đó
  check   <script.json>   kiểm tra tự động (từ nhấn, cụm kích hoạt B-roll, ngắt nghỉ, dữ liệu dẫn xuất còn mới không,
                          năm xuất bản trong lời thoại, số liệu cần 2 nguồn độc lập, nhìn camera, địa danh + AI ...)
  export  <script.json> <outdir>   CSV timeline / đối chiếu / danh mục tư liệu

Nguồn dữ liệu duy nhất là file JSON; CSV/Markdown chỉ là bản xuất ra từ nó.
"""
import json, re, sys, os, csv, copy, math

WPS = 2.8   # ƯỚC TÍNH để lập timeline, không phải mệnh lệnh bắt nhân vật nói đúng tốc độ này
# ngắt nghỉ theo mục đích giao tiếp (giây): dấu phẩy, hết câu trong câu thoại, khoảng đáp sau câu
PROFILES = {
    'tò mò':       dict(comma=0.22, end=0.30, gap=0.25),
    'phản ứng':    dict(comma=0.18, end=0.25, gap=0.20),
    'giải thích':  dict(comma=0.28, end=0.40, gap=0.35),
    'kể chuyện':   dict(comma=0.30, end=0.42, gap=0.35),
    'đồng cảm':    dict(comma=0.28, end=0.45, gap=0.45),
    'suy ngẫm':    dict(comma=0.30, end=0.50, gap=0.50),
    'chuyển chủ đề': dict(comma=0.22, end=0.35, gap=0.30),
}
BUF = 0.8       # đệm kỹ thuật clip nguồn thoại (đầu+cuối, sẽ cắt khi dựng)
SHOT_BUF = 1.5  # đệm clip nguồn B-roll
LOGO_SEC = 3.6
ENDSCREEN_SEC = 10.0
W = lambda t: len(t.split())

def internal_pauses(text, prof):
    """ngắt nghỉ nằm trong câu thoại (không tính dấu cuối cùng của câu)"""
    t = text.rstrip()
    out = []
    for m in re.finditer(r'…|,|[.!?]', t[:-1] if t and t[-1] in '.!?…' else t):
        c = m.group(0)
        out.append((m.start(), c, prof['comma'] if c == ',' else (0.55 if c == '…' else prof['end'])))
    return out

def derive(d):
    L = d['lines']
    t = 0.0
    for i, l in enumerate(L):
        p = PROFILES[l['purpose']]
        ip = internal_pauses(l['text'], p)
        special = l.get('pause_after', {}).get('sec', 0.0)
        speech = W(l['text']) / d.get('principles', {}).get('wps_estimate', WPS) + sum(x[2] for x in ip) + special
        last = i == len(L) - 1
        gap = 0.0 if last else p['gap']
        l['words'] = W(l['text'])
        l['pauses'] = [dict(after=l['text'][max(0, pos - 12):pos + 1].strip(), mark=c, sec=round(s, 2)) for pos, c, s in ip]
        if special: l['pauses'].append(dict(after=l['pause_after']['phrase'], mark='đặc biệt', sec=special))
        # làm tròn TRƯỚC khi cộng: mọi tổng khớp đúng (lời thoại + khoảng đáp = timeline), không lệch do làm tròn
        speech = round(speech, 1); gap = round(gap, 1)
        l['speech_sec'] = speech
        l['gap_sec'] = gap
        l['timeline_sec'] = round(speech + gap, 1)
        l['source_clip_sec'] = round(speech + BUF, 1)
        l['start'] = round(t, 1); l['end'] = round(t + speech + gap, 1); t = round(t + speech + gap, 1)
        l['context'] = dict(
            before=(f"{L[i-1]['spk_name']}: {L[i-1]['text']}" if i else '(đầu tập)'),
            after=(f"{L[i+1]['spk_name']}: {L[i+1]['text']}" if not last else '(hết tập)'),
            why=l.get('why', ''), read_aloud=False)
        # B-roll
        br = l.get('broll', [])
        cover = 2.0 / l['timeline_sec'] if l.get('hook') else l.get('cover', 0.9 if br else 0)
        used_total = min(l['timeline_sec'] - (0 if l.get('hook') else 0.3), cover * l['timeline_sec']) if br else 0.0
        if l.get('hook'): used_total = 2.0
        ws = sum(b['w'] for b in br) or 1
        for b in br:
            b['used_sec'] = round(used_total * b['w'] / ws, 1)
            b['source_sec'] = round(b['used_sec'] + SHOT_BUF, 1)
        l['broll_used_sec'] = round(sum(b['used_sec'] for b in br), 1)
        l['studio_sec'] = round(l['timeline_sec'] - l['broll_used_sec'], 1)
    d['derived'] = summary(d)
    return d

def active(d, drop_conditional=False):
    return [l for l in d['lines'] if not (drop_conditional and l.get('conditional'))]

def summary(d):
    L = d['lines']
    tot = sum(l['timeline_sec'] for l in L)
    br = sum(l['broll_used_sec'] for l in L)
    cl = sum(l['studio_sec'] for l in L if l['shot'] == 'close')
    wd = sum(l['studio_sec'] for l in L if l['shot'] == 'wide')
    speech = sum(l['speech_sec'] for l in L)
    return dict(
        scope="Phần nội dung chính = hook + toàn bộ lời thoại + khoảng đáp giữa các câu. KHÔNG gồm logo 3,6 giây và màn hình kết thúc. B-roll chèn lên đúng lúc lời thoại đang chạy nên KHÔNG cộng thêm thời gian.",
        wps_estimate=WPS, lines=len(L), words=sum(l['words'] for l in L),
        speech_sec=round(speech, 1), gap_sec=round(sum(l['gap_sec'] for l in L), 1), main_timeline_sec=round(tot, 1),
        broll_sec=round(br, 1), close_sec=round(cl, 1), wide_sec=round(wd, 1),
        pct=dict(broll=round(100 * br / tot, 1), close=round(100 * cl / tot, 1), wide=round(100 * wd / tot, 1)),
        wide_lines=sum(l['shot'] == 'wide' for l in L), close_lines=sum(l['shot'] == 'close' for l in L),
        source_clip_sec_dialogue=round(sum(l['source_clip_sec'] for l in L), 1),
        source_clip_sec_broll=round(sum(b['source_sec'] for l in L for b in l.get('broll', [])), 1),
        total_with_logo_sec=round(tot + LOGO_SEC, 1),
        total_if_endscreen_overlays_last_10s=round(tot + LOGO_SEC, 1),
        total_if_endscreen_is_extra_tail=round(tot + LOGO_SEC + ENDSCREEN_SEC, 1),
        note_endscreen="Pipeline hiện tại: màn hình kết thúc 10 giây PHỦ LÊN 10 giây cuối của video (video thu nhỏ sang trái), không kéo dài thêm. Nếu muốn 10 giây đuôi độc lập thì tổng là số 'extra_tail'.")

NUMW = r'(?:một|hai|ba|bốn|năm|sáu|bảy|tám|chín|mười|trăm|chục)'
NUMRE = re.compile(r'\b(?:mấy\s+chục|hàng\s+trăm|cả\s+trăm|' + NUMW + r'(?:[ ,]+' + NUMW + r')*)\s+(?:tiếng|giờ|hộ|năm|tháng|lần|chảo|tấn|ký|lít|phút|ngày|lớp|xóm|nồi)\b', re.I)
YEARRE = re.compile(r'\b(?:19|20)\d\d\b|hai nghìn|một nghìn chín')
INTERJ = re.compile(r'^(Ôi|Ồ|À|Ơ|Trời ơi|Hay quá|Ừm|Ra là vậy|Chà|Ôi chao)\b')

def check(d, verbose=True):
    E, Wn = [], []
    L = d['lines']; src = {s['id']: s for s in d['sources']}
    def e(i, m): E.append(f"[{i}] {m}")
    def w(i, m): Wn.append(f"[{i}] {m}")
    # dữ liệu dẫn xuất còn mới?
    fresh = derive(copy.deepcopy(d))
    for a, b in zip(L, fresh['lines']):
        for k in ('words', 'speech_sec', 'gap_sec', 'timeline_sec', 'source_clip_sec', 'start', 'end', 'broll_used_sec', 'studio_sec', 'context', 'pauses'):
            if a.get(k) != b.get(k): e(a['e'], f"dữ liệu dẫn xuất '{k}' CŨ so với lời thoại (chạy derive): {a.get(k)} ≠ {b.get(k)}")
        for x, y in zip(a.get('broll', []), b.get('broll', [])):
            if x.get('used_sec') != y.get('used_sec') or x.get('source_sec') != y.get('source_sec'): e(a['e'], f"B-roll '{x['trigger']}' giây dùng/giây nguồn cũ")
    if d.get('derived') != fresh['derived']: e('*', "mục 'derived' (tổng hợp timeline) cũ so với dữ liệu từng câu")
    D = d.get('derived', {})
    if abs(D.get('speech_sec', 0) + D.get('gap_sec', 0) - D.get('main_timeline_sec', 0)) > 0.05: e('*', "lời thoại + khoảng đáp ≠ timeline nội dung chính")
    if abs(sum(l['timeline_sec'] for l in L) - D.get('main_timeline_sec', 0)) > 0.05: e('*', "tổng timeline từng câu ≠ timeline nội dung chính")
    cam = [l['e'] for l in L if l.get('gaze') == 'camera']
    if len(cam) > 1: e('*', f"{len(cam)} câu nhìn camera ({cam}); tối đa 1")
    for l in L:
        i = l['e']; T = l['text'].lower()
        if l.get('gaze') == 'camera' and not l.get('outro'): e(i, "nhìn camera nhưng không phải câu outro")
        if l.get('hook') and l.get('gaze') == 'camera': e(i, "hook không được nhìn camera")
        for s in l.get('stress', []):
            if s.lower() not in T: e(i, f"từ nhấn '{s}' không có trong lời thoại")
        if not l.get('stress'): w(i, "chưa có từ nhấn")
        for fld in ('pace', 'gesture'):
            for q in re.findall(r"'([^']+)'", l.get(fld) or ''):
                if q.lower() not in T: e(i, f"chỉ dẫn '{fld}' nhắc cụm '{q}' không có trong lời thoại")
        pa = l.get('pause_after')
        if pa and pa['phrase'].lower() not in T: e(i, f"vị trí ngắt đặc biệt '{pa['phrase']}' không có trong lời thoại")
        if pa and not (0.5 <= pa['sec'] <= 0.8): e(i, "ngắt suy ngẫm đặc biệt phải 0,5–0,8 giây")
        for b in l.get('broll', []):
            if b['trigger'].lower() not in T: e(i, f"cụm kích hoạt B-roll '{b['trigger']}' không có trong lời thoại")
        if l['purpose'] not in PROFILES: e(i, f"mục đích '{l['purpose']}' không có trong bảng ngắt nghỉ")
        if YEARRE.search(l['text']): e(i, "lời thoại đọc năm xuất bản; chuyển lên chú thích (caption)")
        if l['words'] > 24: e(i, f"{l['words']} từ > 24")
        if l['words'] > 32 and not l.get('proven_clip'): e(i, "vượt 32 từ")
        # số liệu
        found = [f for f in NUMRE.findall(l['text']) if f.lower() != 'một chảo']   # 'một chảo nước mía' là đơn vị, không phải số liệu
        nums = l.get('numbers', [])
        if found and not nums: e(i, f"có cụm số liệu {found} nhưng chưa khai báo trong 'numbers' kèm nguồn")
        for n in nums:
            if n['value'].lower() not in T: e(i, f"số liệu '{n['value']}' không có trong lời thoại")
            groups = {src[s]['group'] for s in n['sources']}
            if len(groups) < 2:
                (w if n.get('exception_requested') else e)(i, f"số liệu '{n['value']}' chỉ có {len(groups)} nhóm nguồn độc lập {sorted(groups)}" + (" (đã xin ngoại lệ, chờ anh duyệt)" if n.get('exception_requested') else ''))
        if l.get('claim') and not l.get('src'): e(i, "câu kiến thức chưa có nguồn")
        # địa danh/người cụ thể
        if l.get('named'):
            for b in l.get('broll', []):
                cls = set(b['classes'])
                if cls - {'REAL', 'LICENSED', 'GRAPHIC'}: e(i, f"B-roll '{b['trigger']}' trên câu có địa danh/người cụ thể không được cho phép {sorted(cls - {'REAL','LICENSED','GRAPHIC'})}")
        for b in l.get('broll', []):
            if 'AI_RECONSTRUCTION' in b['classes'] and not b.get('ai_note'): e(i, f"B-roll '{b['trigger']}' cho phép AI nhưng thiếu ghi chú AI")
        # coverage
        if l.get('claim') and l.get('broll') and l['broll_used_sec'] / l['timeline_sec'] < 0.75 and not l.get('cutaway'): w(i, "độ phủ B-roll câu kiến thức < 75%")
    # chuỗi kiến thức liền ≥3
    run = []
    for l in L + [dict(claim=False, e='end')]:
        if l.get('claim') and not l.get('hook'): run.append(l)
        else:
            if len(run) >= 3:
                cov = sum(x['timeline_sec'] if x.get('voiceover') else x['broll_used_sec'] for x in run) / sum(x['timeline_sec'] for x in run)
                if cov < 0.75: e(run[0]['e'], f"chuỗi kiến thức {[x['e'] for x in run]} phủ {cov:.0%} < 75%")
            run = []
    sh = [l for l in L if l['words'] <= 8]
    if len(sh) / len(L) < 0.25: e('*', f"câu ≤ 8 từ chỉ {len(sh)}/{len(L)}")
    if sum(bool(INTERJ.match(l['text'])) for l in L) > 3: e('*', "quá 3 câu mở bằng thán từ")
    if sum(l['text'].count('…') for l in L) > 2: e('*', "quá 2 dấu ba chấm")
    if sum(1 for l in L if l.get('gesture')) / len(L) > 0.6: e('*', "cử chỉ tay/gật/cười có ở quá 60% câu (không ép cử chỉ mọi clip)")
    if len({l['purpose'] for l in L}) < 6: w('*', "ít hơn 6 mục đích giao tiếp khác nhau")
    hook = [l for l in L if l.get('hook')]
    if not hook: e('*', "thiếu hook")
    else:
        hs = hook[0]['speech_sec']
        if not (3.0 <= hs <= 5.0): e(hook[0]['e'], f"hook ước {hs}s ngoài 3–5s")
    if not L[-1].get('outro'): e(L[-1]['e'], "câu cuối phải là outro")
    # B-roll lặp mô-típ
    from collections import Counter
    mc = Counter(b.get('motif') for l in L for b in l.get('broll', []) if b.get('motif'))
    for m, c in mc.items():
        if c > 2: e('*', f"mô-típ hình '{m}' lặp {c} lần (tối đa 2)")
    ids = Counter(b['shot_id'] for l in L for b in l.get('broll', []))
    for k, c in ids.items():
        if c > 1: e('*', f"cảnh {k} dùng {c} lần")
    # bản không có đoạn có điều kiện vẫn phải đạt
    if any(l.get('conditional') for l in L) and verbose:
        v = copy.deepcopy(d); v['lines'] = [l for l in v['lines'] if not l.get('conditional')]
        v = derive(v)
        sub = check(v, verbose=False)
        for x in sub[0]: E.append("(bản bỏ đoạn có điều kiện) " + x)
    # kịch bản do người dùng viết, giữ nguyên văn: các quy tắc văn phong chỉ để cảnh báo; nguồn, số liệu, dữ liệu dẫn xuất vẫn là lỗi
    if d.get('user_verbatim'):
        style = re.compile(r'từ > 24|câu ≤ 8 từ chỉ|quá 3 câu mở bằng thán từ|thiếu hook|chuỗi kiến thức')
        for x in [x for x in E if style.search(x)]: E.remove(x); Wn.append('(văn phong) ' + x)
    if verbose:
        for x in E: print('LỖI    ', x)
        for x in Wn: print('CẢNH BÁO', x)
        print(f"{len(L)} câu · {len(E)} lỗi · {len(Wn)} cảnh báo")
    return E, Wn

def export(d, out):
    os.makedirs(out, exist_ok=True)
    L = d['lines']; D = d['derived']
    with open(os.path.join(out, 'timeline_tap3_v2_1.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['Mã', 'Bắt đầu (s)', 'Kết thúc (s)', 'Lời thoại ước tính (s)', 'Khoảng đáp (s)', 'Thời lượng timeline (s)', 'Clip thoại nguồn (s)', 'B-roll dùng (s)', 'Studio (s)', 'Góc studio', 'Nhân vật', 'Hướng nhìn', 'Mục đích', 'Có điều kiện'])
        for l in L:
            w.writerow([l['e'], l['start'], l['end'], l['speech_sec'], l['gap_sec'], l['timeline_sec'], l['source_clip_sec'], l['broll_used_sec'], l['studio_sec'], 'Toàn' if l['shot'] == 'wide' else 'Cận', l['spk_name'], l['gaze'], l['purpose'], 'x' if l.get('conditional') else ''])
        w.writerow([])
        w.writerow(['TỔNG (phạm vi: ' + D['scope'] + ')'])
        w.writerow(['Timeline nội dung chính (s)', D['main_timeline_sec']]); w.writerow(['  trong đó lời thoại ước tính (s)', D['speech_sec']]); w.writerow(['  khoảng đáp (s)', D['gap_sec']])
        w.writerow(['B-roll trên timeline (s) / %', D['broll_sec'], D['pct']['broll']]); w.writerow(['Cận cảnh studio (s) / %', D['close_sec'], D['pct']['close']]); w.writerow(['Toàn cảnh studio (s) / %', D['wide_sec'], D['pct']['wide']])
        w.writerow(['Tổng + logo 3,6s (màn hình kết thúc phủ 10s cuối) (s)', D['total_with_logo_sec']]); w.writerow(['Tổng + logo + 10s đuôi độc lập (s)', D['total_if_endscreen_is_extra_tail']])
        w.writerow(['Tổng clip thoại nguồn (s)', D['source_clip_sec_dialogue']]); w.writerow(['Tổng clip B-roll nguồn (s)', D['source_clip_sec_broll']])
    cat = {}
    for l in L:
        for b in l.get('broll', []):
            cat[b['shot_id']] = (b, l)
    with open(os.path.join(out, 'danh_muc_tu_lieu_tap3_v2_1.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['Mã cảnh', 'Nhóm', 'Mô tả cảnh', 'Cỡ cảnh', 'Chuyển động', 'Dùng ở câu', 'Cụm kích hoạt', 'Giây dùng', 'Giây nguồn', 'Loại nguồn được phép', 'Ưu tiên', 'Nơi tìm / ghi chú nguồn', 'Quyền sử dụng', 'Trạng thái xác minh', 'Chú thích hình (caption)'])
        for sid in sorted(cat):
            b, l = cat[sid]
            w.writerow([sid, b['group'], b['subject'], b['view'], b['move'], l['e'], b['trigger'], b['used_sec'], b['source_sec'], ' / '.join(b['classes']), b.get('priority', 'REAL > LICENSED > AI_RECONSTRUCTION'), b.get('sourcing', ''), b.get('rights', 'Chưa xác định'), b.get('status', 'CHƯA TÌM'), b.get('caption', '')])

if __name__ == '__main__':
    cmd, p = sys.argv[1], sys.argv[2]
    d = json.load(open(p, encoding='utf-8'))
    if cmd == 'derive':
        derive(d); json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('derived OK', d['derived']['main_timeline_sec'], 's')
    elif cmd == 'check':
        E, Wn = check(d); sys.exit(1 if E else 0)
    elif cmd == 'export':
        export(d, sys.argv[3]); print('exported')
