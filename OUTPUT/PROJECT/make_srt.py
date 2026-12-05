"""Phụ đề SRT cho NGU_QUYNH_PODCAST_VOICE_REVISED_FIX.mp4: chữ lấy NGUYÊN VĂN DOCX, thời gian lấy từ máy nghe từng chữ trên bản cuối.
Quy tắc: mỗi phụ đề <= 2 dòng x 42 ký tự, 1–6,5 s; ngắt ở dấu câu; không chồng thời gian."""
import json, re, unicodedata, difflib, numpy as np, warnings
warnings.filterwarnings("ignore")
from pyvi import ViTokenizer
P = '/home/user/nguquynh_tap1/OUTPUT'
OW = json.load(open(f'{P}/REPORT/qc_data_v4/asr_words_fix_v7.json'))
AL = json.load(open(f'{P}/PROJECT/voice_align_v7.json'))['blocks']; MX = json.load(open(f'{P}/PROJECT/mix_v7.json'))
HL = MX['hook']['hook_len']; FULL = MX['full']
TEXT = {l['e']: (l['text'], l['spk']) for l in json.load(open('/home/user/nguquynh_tap1/work/clone_takes/lines.json'))}
def norm(w): return re.sub(r'[^\w]', '', unicodedata.normalize('NFC', w.lower()))
def timed(e, t0, t1):
    raw = []
    for w in TEXT[e][0].split():
        if w in ('–', '-', '—') and raw: raw[-1] = raw[-1] + ' –'
        else: raw.append(w)
    ow = [w for w in OW if t0 <= w['s'] < t1]
    # ghép số ASR tách '8' '000' cho khớp '8.000'
    j = []
    for w in ow:
        if j and w['w'].isdigit() and len(w['w']) == 3 and j[-1]['w'].isdigit(): j[-1] = dict(j[-1], w=j[-1]['w'] + w['w'], e=w['e'])
        else: j.append(dict(w))
    ow = j
    sm = difflib.SequenceMatcher(None, [norm(r) for r in raw], [w['w'] for w in ow], autojunk=False)
    m = {b.a + i: ow[b.b + i] for b in sm.get_matching_blocks() for i in range(b.size)}
    S = [m[i]['s'] if i in m else None for i in range(len(raw))]; E = [m[i]['e'] if i in m else None for i in range(len(raw))]
    idx = [i for i in range(len(raw)) if i in m]
    for i in range(len(raw)):                                                  # nội suy chữ máy nghe sót
        if S[i] is None:
            a = max([k for k in idx if k < i], default=None); b = min([k for k in idx if k > i], default=None)
            ta = E[a] if a is not None else t0 + 0.1; tb = S[b] if b is not None else t1 - 0.1
            na = a if a is not None else -1; nb = b if b is not None else len(raw)
            S[i] = ta + (tb - ta) * (i - na - 0.5) / (nb - na); E[i] = ta + (tb - ta) * (i - na + 0.5) / (nb - na)
    # từ ghép tiếng Việt (pyvi): âm tiết nối '_' với âm tiết sau -> không được ngắt dòng/ngắt phụ đề ở đó
    syl = [x for x in ViTokenizer.tokenize(' '.join(raw)).split() if re.search(r'\w', x)]
    glue_seq = []
    for x in syl: n = len(x.split('_')); glue_seq += [True] * (n - 1) + [False]
    G = []; q = 0
    for r in raw:
        n = len([t for t in r.split() if re.search(r'\w', t)]) or 1
        G.append(glue_seq[q + n - 1] if q + n - 1 < len(glue_seq) else False); q += n
    return [dict(t=r, s=s, e=e, g=g and not re.search(r'[,;:.!?–]$', r)) for r, s, e, g in zip(raw, S, E, G)]
FW = {'và', 'để', 'những', 'của', 'với', 'trong', 'khi', 'nên', 'là', 'mà', 'các', 'cho', 'từ', 'đến', 'hay', 'hoặc', 'nhưng', 'thì', 'vì', 'như', 'một', 'đã', 'sẽ', 'rồi', 'cũng', 'qua', 'tại', 'ở', 'theo'}
def jt(ws): return ' '.join(w['t'] for w in ws)
def split_score(ws, i):                                                    # tách giữa ws[i-1] | ws[i]
    L, R = jt(ws[:i]), jt(ws[i:]); sc = abs(len(L) - len(R))
    if re.search(r'[,;:–]$', ws[i - 1]['t']): sc -= 40
    if norm(ws[i]['t']) in FW: sc -= 14
    if len(L) < 12 or len(R) < 12: sc += 200
    if ws[i - 1]['g']: sc += 1000
    return sc
def cues(words, maxc=80, maxd=6.0):
    sents = []; cur = []
    for w in words:
        cur.append(w)
        if re.search(r'[.!?…]["”]?$', w['t']): sents.append(cur); cur = []
    if cur: sents.append(cur)
    out = []
    def rec(ws):
        if len(ws) <= 2 or (len(jt(ws)) <= maxc and ws[-1]['e'] - ws[0]['s'] <= maxd): out.append(ws); return
        i = min(range(1, len(ws)), key=lambda i: split_score(ws, i)); rec(ws[:i]); rec(ws[i:])
    for st in sents: rec(st)
    # câu cảm thán ngắn (<1,2 s) gộp với phụ đề kế tiếp của cùng người nếu vừa 2 dòng
    k = 0
    while k < len(out) - 1:
        a, b = out[k], out[k + 1]
        if a[-1]['e'] - a[0]['s'] < 1.2 and len(jt(a + b)) <= maxc and b[-1]['e'] - a[0]['s'] <= 7.0 and len(jt(a)) <= 42:
            out[k] = a + b; del out[k + 1]
        elif a[-1]['e'] - a[0]['s'] < 1.2 and len(jt(a)) <= 42 and len(b) > 2:   # quá dài: chuyển bớt chữ đầu của b sang (tại ranh giới từ)
            for j in range(len(b) - 1, 0, -1):
                if not b[j - 1]['g'] and len(jt(a + b[:j])) <= maxc and len(jt(b[j:])) >= 12:
                    out[k] = a + b[:j]; out[k + 1] = b[j:]; break
            k += 1
        else: k += 1
    return out
def two_lines(ws, lim=42):
    t = jt(ws)
    if len(t) <= lim: return t
    best = None
    for i in range(1, len(ws)):
        L, R = jt(ws[:i]), jt(ws[i:]); sc = max(len(L), len(R)) * 2 + abs(len(L) - len(R)) * 0.3
        if re.search(r'[,;:–]$', ws[i - 1]['t']): sc -= 25
        if re.search(r'[.!?…]$', ws[i - 1]['t']): sc -= 60
        if norm(ws[i]['t']) in FW: sc -= 8
        if ws[i - 1]['g']: sc += 400
        if max(len(L), len(R)) > lim: sc += 500
        if best is None or sc < best[0]: best = (sc, L + '\n' + R)
    return best[1]
def tc(t):
    ms = int(round(max(0, t) * 1000)); return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'
ALL = []
ALL += [(c, '2.3') for c in cues(timed('2.3', 0, HL - 0.05))]                      # hook
for B in AL:
    ALL += [(c, B['e']) for c in cues(timed(B['e'], B['start'] + HL - 0.12, B['end'] + HL + 0.12))]
ALL.sort(key=lambda x: x[0][0]['s'])
srt = []; rows = []
for n, (c, e) in enumerate(ALL):
    s = c[0]['s'] - 0.05; en = c[-1]['e'] + 0.20
    if n + 1 < len(ALL): en = min(en, ALL[n + 1][0][0]['s'] - 0.06)
    en = max(en, s + 1.2); en = min(en, FULL - 0.05)
    if n + 1 < len(ALL): en = min(en, ALL[n + 1][0][0]['s'] - 0.06)
    txt = two_lines(c)
    srt.append(f'{n + 1}\n{tc(s)} --> {tc(en)}\n{txt}\n'); rows.append(dict(i=n + 1, e=e, s=round(s, 3), e_=round(en, 3), text=txt))
open(f'{P}/FINAL/NGU_QUYNH_PODCAST_VOICE_REVISED_FIX.srt', 'w', encoding='utf-8').write('\n'.join(srt))
# kiểm tra: đủ chữ DOCX, không chồng, độ dài dòng, thời lượng
docx_words = sum(len(TEXT[B['e']][0].split()) for B in AL) + len(TEXT['2.3'][0].split())
srt_words = sum(len(r['text'].split()) for r in rows)
ov = [r['i'] for a, r in zip(rows, rows[1:]) if r['s'] < a['e_']]
longl = [r['i'] for r in rows if max(len(l) for l in r['text'].split('\n')) > 42 or r['text'].count('\n') > 1]
dur = [round(r['e_'] - r['s'], 2) for r in rows]
print(f'{len(rows)} phụ đề | chữ DOCX {docx_words} = chữ SRT {srt_words} | chồng: {ov} | dòng >42: {longl} | thời lượng {min(dur)}–{max(dur)} s')
