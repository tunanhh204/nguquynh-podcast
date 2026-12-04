"""So sánh từng từ DOCX ↔ 2 lượt ASR cho mọi ứng viên trong mapping.json.
Một sai khác chỉ tính là 'ĐÃ KIỂM CHỨNG' khi CẢ HAI model cùng cho thấy (cùng loại, cùng cụm từ).
Bỏ qua sai khác do nghe nhầm tên riêng / phương ngữ (Foods/Phút/Food/Phúc, Quỳnh/quình, trăn trở/chăn chở...).
Ghi work/word_diff.json
"""
import json, re, unicodedata, difflib, os
R = '/home/user/nguquynh_tap1'
D = {e['id']: e for e in json.load(open(f'{R}/docs/docx_entries.json'))}
MAP = json.load(open(f'{R}/work/scripts/mapping.json'))['entries']
EQUIV = {'phút': 'foods', 'food': 'foods', 'phúc': 'foods', 'fút': 'foods', 'quình': 'quỳnh', 'chăn': 'trăn', 'chở': 'trở',
         'phut': 'foods', 'ong': 'óng', 'ư': 'ư'}
def norm(s):
    s = unicodedata.normalize('NFC', s.lower()); s = re.sub(r'[^\w\s]', ' ', s)
    return [EQUIV.get(w, w) for w in s.split()]

def diff(ref_text, words):
    ref = norm(ref_text)
    hw = []; ht = []
    for w in words:
        for t in norm(w['word']): hw.append(t); ht.append(w['start'])
    # căn vùng tốt nhất
    L = len(ref); best = (0, 0, len(hw))
    for i in range(0, max(1, len(hw) - L // 2)):
        for span in (L - 3, L, L + 3):
            r = difflib.SequenceMatcher(None, ref, hw[i:i + span], autojunk=False).ratio()
            if r > best[0]: best = (r, i, min(len(hw), i + span))
    i0, i1 = best[1], best[2]
    sm = difflib.SequenceMatcher(None, ref, hw[i0:i1], autojunk=False); ops = []
    for t, a, b, c, d in sm.get_opcodes():
        if t == 'equal': continue
        tc = ht[i0 + c] if c < (i1 - i0) else (ht[i0 + c - 1] if c > 0 else None)
        ops.append(dict(type={'delete': 'THIẾU', 'insert': 'THỪA', 'replace': 'KHÁC'}[t],
                        docx=' '.join(ref[a:b]), heard=' '.join(hw[i0 + c:i0 + d]), t=round(tc, 2) if tc is not None else None))
    return round(best[0], 3), ops

out = {}
for eid, m in MAP.items():
    for c in m.get('candidates', []):
        ref = c.get('part_text') or D[eid]['text']; res = {}
        for kind, fn in (('ASR1', 'transcript.json'), ('ASR2', 'transcript_lv3.json')):
            p = f'{R}/work/analysis/{c["clip"]}/{fn}'
            if os.path.exists(p): res[kind] = dict(zip(('score', 'ops'), diff(ref, json.load(open(p))['words'])))
        # sai khác được cả 2 model xác nhận
        conf = []
        if 'ASR1' in res and 'ASR2' in res:
            k2 = {(o['type'], o['docx'], o['heard']) for o in res['ASR2']['ops']}
            k2b = {(o['type'], o['docx']) for o in res['ASR2']['ops']}
            for o in res['ASR1']['ops']:
                if (o['type'], o['docx'], o['heard']) in k2 or (o['type'] == 'THIẾU' and (o['type'], o['docx']) in k2b):
                    conf.append(o)
        res['confirmed'] = conf
        out[f'{eid}|{c["clip"]}'] = res
json.dump(out, open(f'{R}/work/word_diff.json', 'w'), ensure_ascii=False, indent=1)
for k, v in out.items():
    s1 = v.get('ASR1', {}).get('score'); s2 = v.get('ASR2', {}).get('score')
    flag = ' | '.join(f"{o['type']} '{o['docx']}'→'{o['heard']}' @{o['t']}s" for o in v['confirmed'])
    other = [o for o in (v.get('ASR1', {}).get('ops', []) + v.get('ASR2', {}).get('ops', [])) if o not in v['confirmed']]
    print(f"{k:16s} ASR1={s1} ASR2={s2}  XÁC NHẬN 2 model: {flag or '—'}" + (f"  | chỉ 1 model: {len(other)} chỗ" if other else ''))
