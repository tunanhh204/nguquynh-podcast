"""Phụ đề SRT cho bản cuối v13: chữ lấy đúng theo kịch bản DOCX, thời gian lấy từ nhận dạng giọng nói (từng chữ) trên track giọng v13."""
import json, re, unicodedata, difflib, numpy as np
R = '/home/user/nguquynh_tap1'
W = json.load(open(f'{R}/work/lipsync/v13/asr_words.json'))
AL = json.load(open(f'{R}/OUTPUT/PROJECT/voice_align_v13.json'))['blocks']
TEXT = {L['e']: L['text'] for L in json.load(open(f'{R}/work/clone_takes/lines.json'))}
norm = lambda w: re.sub(r'[^\w]', '', unicodedata.normalize('NFC', w.lower()))
MAXC, MAXD = 84, 6.0
CONJ = {'và', 'nhưng', 'để', 'khi', 'mà', 'thì', 'với', 'là', 'hay', 'hoặc', 'vì', 'của', 'cho', 'từ', 'tại', 'vào', 'trong', 'như', 'đã', 'được', 'rằng', 'nhờ', 'qua', 'sau', 'trước', 'bằng', 'cũng', 'những', 'các', 'một'}
LB = {'và', 'nhưng', 'để', 'khi', 'mà', 'thì', 'với', 'là', 'hay', 'hoặc', 'vì', 'của', 'cho', 'từ', 'tại', 'vào', 'trong', 'như', 'rằng', 'nhờ', 'qua', 'bằng', 'những', 'các'}
LB2 = {'đang', 'đã', 'được', 'cũng', 'sẽ', 'một', 'đến', 'ở', 'về', 'có', 'không', 'thì', 'lại'}
def best_break(ws, maxlen, mid=30):
    # điểm = lệch khỏi giữa + phạt nếu ngắt giữa cụm từ; ưu tiên sau dấu câu, rồi trước liên từ/giới từ
    L = len(' '.join(ws)); sc = []
    for k in range(1, len(ws)):
        a, b = len(' '.join(ws[:k])), len(' '.join(ws[k:]))
        pen = 0 if re.search(r'[,;:.!?–]$', ws[k - 1]) else 5 if ws[k].lower() in LB else 12 if ws[k].lower() in LB2 else mid
        pen += 6 * max(0, max(a, b) - maxlen) + (25 if min(a, b) < 12 else 0) + (50 if min(a, b) < 8 else 0)
        if ws[k].lower() == 'nên' and ws[k - 1].lower() in ('tạo', 'làm'): pen += 60
        sc.append((abs(a - L / 2) + pen, k))
    return min(sc)[1]
cues = []
for b in AL:
    toks = TEXT[b['e'].rstrip('h')].split()
    ws = [w for w in W if b['start'] - 0.5 <= w['s'] < b['end'] + 0.2 and norm(w['w'])]
    ref = [norm(t).replace('000', '') if False else norm(t) for t in toks]
    hyp = [norm(w['w']) for w in ws]
    S = [np.nan] * len(toks); E = [np.nan] * len(toks)
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ref, hyp, autojunk=False).get_opcodes():
        if op == 'equal':
            for k in range(i2 - i1): S[i1 + k], E[i1 + k] = ws[j1 + k]['s'], ws[j1 + k]['e']
        elif op == 'replace' and j2 > j1:   # chia đều thời gian đoạn khác chữ
            t0, t1 = ws[j1]['s'], ws[j2 - 1]['e']; n = i2 - i1
            for k in range(n): S[i1 + k], E[i1 + k] = t0 + (t1 - t0) * k / n, t0 + (t1 - t0) * (k + 1) / n
    ok = [i for i in range(len(toks)) if not np.isnan(S[i])]
    if b['e'].endswith('h'): toks, S, E = toks[ok[0]:ok[-1] + 1], S[ok[0]:ok[-1] + 1], E[ok[0]:ok[-1] + 1]   # hook: chỉ phần được đọc
    idx = np.arange(len(toks)); good = ~np.isnan(S)
    S = np.interp(idx, idx[good], np.array(S)[good]); E = np.interp(idx, idx[good], np.array(E)[good])
    # tách câu theo dấu câu, rồi chia nhỏ nếu quá dài
    sents, cur = [], []
    for i, t in enumerate(toks):
        cur.append(i)
        if re.search(r'[.!?…]["”]?$', t): sents.append(cur); cur = []
    if cur: sents.append(cur)
    def bpen(i):   # phạt khi ngắt phụ đề ngay trước chữ toks[i]
        return 0 if re.search(r'[,;:.!?–]$', toks[i - 1]) else 8 if toks[i].lower() in LB else 20 if toks[i].lower() in LB2 else 80
    def split(g):   # quy hoạch động: mỗi phụ đề ≤ MAXC ký tự, ≤ MAXD giây, ngắt ở chỗ tự nhiên nhất
        n = len(g); best = {0: (0.0, None)}
        for j in range(1, n + 1):
            for i in range(j - 1, -1, -1):
                if i not in best: continue
                txt = ' '.join(toks[k] for k in g[i:j]); dur = E[g[j - 1]] - S[g[i]]
                if len(txt) > MAXC or dur > MAXD:
                    if j - i > 1: break
                c = best[i][0] + (bpen(g[i]) if i > 0 else 0) + 0.02 * (len(txt) - 60) ** 2 / 10
                if j not in best or c < best[j][0]: best[j] = (c, i)
        out, j = [], n
        while j > 0: i = best[j][1]; out.append(g[i:j]); j = i
        return out[::-1]
    for g in sents:
        for h in split(g):
            if toks[h[0]] in ('–', '-') and len(h) > 1: h = h[1:]
            txt = ' '.join(toks[i] for i in h).strip(' –-')
            cues.append([float(S[h[0]]), float(E[h[-1]]), txt])
cues.sort()
m = []
for c in cues:   # gộp câu cảm thán quá ngắn ("Đúng vậy!") vào câu liền sau
    if m and m[-1][1] - m[-1][0] < 1.2 and c[0] - m[-1][1] < 0.6 and len(m[-1][2]) + len(c[2]) < 90:
        m[-1] = [m[-1][0], c[1], m[-1][2] + ' ' + c[2]]
    else: m.append(list(c))
cues = m
for i, c in enumerate(cues):
    nxt = cues[i + 1][0] if i + 1 < len(cues) else c[1] + 2
    c[1] = min(max(c[1] + 0.2, c[0] + 1.0), nxt - 0.04)
def wrap(t):
    if len(t) <= 48: return t
    ws = t.split(); best = best_break(ws, 46, 80)
    return ' '.join(ws[:best]) + '\n' + ' '.join(ws[best:])
ts = lambda x: '%02d:%02d:%02d,%03d' % (x // 3600, x % 3600 // 60, x % 60, round(x % 1 * 1000) % 1000)
out = f'{R}/OUTPUT/FINAL/NGU_QUYNH_TAP1_HOAN_CHINH.srt'
with open(out, 'w', encoding='utf-8') as f:
    for i, (a, b_, t) in enumerate(cues, 1): f.write(f'{i}\n{ts(a)} --> {ts(b_)}\n{wrap(t)}\n\n')
print(len(cues), 'cues ->', out)
