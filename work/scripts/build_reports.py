"""Sinh các bảng báo cáo từ dữ liệu phân tích (không đụng file gốc).
Đầu vào: docs/docx_entries.json, work/analysis/*/{match.json,transcript.json,transcript_lv3.json,probe.json},
         work/speech_onsets.json, work/visual_notes.json, work/scripts/mapping.json
Đầu ra:  docs/05_bang_doi_chieu_36_doan.md, work/lv3_scores.json
"""
import json, os, re, difflib, unicodedata
R = '/home/user/nguquynh_tap1'
A = f'{R}/work/analysis'
DOCX = json.load(open(f'{R}/docs/docx_entries.json'))
D = {e['id']: e for e in DOCX}
ON = json.load(open(f'{R}/work/speech_onsets.json'))
MAP = json.load(open(f'{R}/work/scripts/mapping.json'))

def norm(s):
    s = unicodedata.normalize('NFC', s.lower()); s = re.sub(r'[^\w\s]', ' ', s); return s.split()

def score(ref_text, words):
    """Khớp nguyên văn đoạn DOCX (hoặc một phần) với transcript: trả về ratio + cụm thiếu."""
    ref = norm(ref_text); tw = [(norm(w['word']) or [''])[0] for w in words]
    if not tw: return 0, [], None, None
    L = len(ref); best = (0, 0, 0)
    for i in range(0, max(1, len(tw) - L // 2)):
        for span in (L - 3, L, L + 3):
            seg = tw[i:i + max(span, 1)]
            r = difflib.SequenceMatcher(None, ref, seg, autojunk=False).ratio()
            if r > best[0]: best = (r, i, i + len(seg))
    sm = difflib.SequenceMatcher(None, ref, tw[best[1]:best[2]], autojunk=False)
    miss = [' '.join(ref[a:b]) for t, a, b, c, d in sm.get_opcodes() if t in ('delete', 'replace')]
    return round(best[0], 3), miss, words[best[1]]['start'], words[best[2] - 1]['end']

def tr(clip, kind):
    p = f'{A}/{clip}/{"transcript.json" if kind == "med" else "transcript_lv3.json"}'
    return json.load(open(p)) if os.path.exists(p) else None

# Điểm khớp của từng ứng viên với phần DOCX mà clip đó chứa (cả đoạn hoặc 1 phần)
scores = {}
for eid, m in MAP['entries'].items():
    for c in m.get('candidates', []):
        ref = c.get('part_text') or D[eid]['text']
        out = {}
        for kind in ('med', 'lv3'):
            t = tr(c['clip'], kind)
            if t: out[kind] = dict(zip(('score', 'missing', 'start', 'end'), score(ref, t['words'])))
        scores[f"{eid}|{c['clip']}"] = out
WD = json.load(open(f'{R}/work/word_diff.json'))
json.dump(scores, open(f'{R}/work/lv3_scores.json', 'w'), ensure_ascii=False, indent=1)

def fmt(x): return f'{x:.2f}' if isinstance(x, (int, float)) else '–'

rows = []
for e in DOCX:
    eid = e['id']; m = MAP['entries'].get(eid, {})
    cands = m.get('candidates', [])
    if not cands:
        rows.append(f"| **{eid}** | {e['sp']} | {e['text']} | **KHÔNG CÓ** trong 49 clip | – | Không tìm thấy (2 lượt ASR + dò từ khóa trên cả 49 clip) | – | **NHÓM A: cần quay bổ sung** ({e['scale']}) |")
        continue
    cl, tc, mt, im = [], [], [], []
    for c in cands:
        s = WD.get(f"{eid}|{c['clip']}", {})
        on = ON[c['clip']]
        part = f" ({c['part']})" if c.get('part') else ''
        cl.append(f"{'vd14 (= video.mp4)' if c['clip'] == 'vd14' else c['clip']}{part}")
        tc.append(f"{c['clip']}: lời {fmt(on['onset'])}–{fmt(c.get('speech_end', on['offset']))}s".replace('.', ','))
        med = s.get('ASR1', {}); lv = s.get('ASR2', {})
        txt = f"{c['clip']}: ASR1 {med.get('score', '–')} / ASR2 {lv.get('score', '–')}"
        if c.get('verdict'): txt += f" → **{c['verdict']}**"
        ck = {(o['type'], o['docx']) for o in s.get('confirmed', [])}
        only1 = [o for o in med.get('ops', []) + lv.get('ops', []) if (o['type'], o['docx']) not in ck]
        if only1: txt += ' · chỉ 1 model (suy đoán ASR, chưa xác nhận): ' + '; '.join(sorted({f"{o['type'].lower()} '{o['docx']}'→'{o['heard']}'" for o in only1}))
        mt.append(txt)
        im.append(f"{c['clip']}: {c['visual']}")
    rows.append(f"| **{eid}** | {e['sp']} | {e['text']} | {'<br>'.join(cl)} | {'<br>'.join(tc)} | {'<br>'.join(mt)} | {'<br>'.join(im)} | {m.get('recommend', '')} |")

hdr = """# BẢNG ĐỐI CHIẾU 36 ĐOẠN THOẠI DOCX ↔ 49 CLIP THỰC TẾ
Trạng thái: **ĐÃ KIỂM TRA ĐỦ 49/49 CLIP** (line_001–030, vd1–vd19; **vd14.mp4 chính là video.mp4**, 1 file duy nhất). Chưa dựng, chưa cắt, chưa sửa file gốc.
Hạng mục cần bổ sung tách 3 nhóm (xem file 07 mục 9): **A** 7 clip thoại thiếu · **B** 1 clip quay lại 4.2 · **C** B-roll / bản đồ.

**Cách đọc cột "Kết quả khớp lời":**
- ASR1 = faster-whisper *medium*, ASR2 = faster-whisper *large-v3*. Hai lượt chạy độc lập, không gợi ý tên riêng hay thuật ngữ. Điểm từ 0 đến 1 (1 = khớp nguyên văn với phần DOCX mà clip chứa).
- **"Đã kiểm chứng"** = hai lượt ASR thống nhất **và** mốc thời gian từng từ cho thấy không có chỗ trống để chứa phần bị thiếu.
- **"Suy đoán ASR"** = chỉ có điểm ASR, chưa có bằng chứng thứ hai.
- Sai khác chỉ do ASR nghe nhầm tên riêng (ví dụ "Ngư Quỳnh Phút", "chăn chở") **không** tính là lỗi lời.
- Timecode = điểm tiếng nói bắt đầu và kết thúc, đo bằng năng lượng âm thanh (ngưỡng −38 dB, bước 10 ms), tính trong file gốc.

| Mã | Người nói | Nội dung DOCX | Clip | Timecode lời (nguồn) | Kết quả khớp lời | Tình trạng hình ảnh | Đề xuất sử dụng |
|---|---|---|---|---|---|---|---|
"""
open(f'{R}/docs/05_bang_doi_chieu_36_doan.md', 'w').write(hdr + '\n'.join(rows) + '\n')
print('written', len(rows))
