"""Đề xuất timeline (CHỈ ĐỀ XUẤT – không cắt, không render, không áp dụng quyết định nào chưa duyệt).
Ghi work/timeline_proposal.json, work/timeline_rows.md, work/timeline_totals.json."""
import json, re
R = '/home/user/nguquynh_tap1'
ON = json.load(open(f'{R}/work/speech_onsets.json'))
D = {e['id']: e for e in json.load(open(f'{R}/docs/docx_entries.json'))}
BROLL = {'line_009', 'line_011', 'line_012', 'line_018', 'line_019', 'line_021', 'vd14', 'vd15', 'vd18'}
END = {'line_025': 11.55, 'line_026': 12.25, 'line_018': 5.95}
CAP = {'line_027': 6.10, 'vd12': 4.48}
NAME = {'vd14': 'vd14 (= video.mp4)'}
CLIPNOTE = {'vd14': 'vd14 chính là video.mp4 (1 file duy nhất)', 'line_019': 'Viền đen 0–2,583s, CHƯA xử lý (chờ chọn giữ nguyên/PA1/PA2)'}
RATE = {'Bách': 3.94, 'Lan': 4.17}            # chữ/giây, trung vị đo trên các clip đã có
RATE_RNG = {'Bách': (3.45, 4.57), 'Lan': (3.54, 4.74)}
f2 = lambda x: f'{x:.2f}'.replace('.', ',')
f1 = lambda x: f'{x:.1f}'.replace('.', ',')

def est(eid):
    n = len(re.findall(r'\w+', D[eid]['text'])); sp = D[eid]['sp']
    return round(n / RATE[sp] + 0.5, 1), round(n / RATE_RNG[sp][1] + 0.5, 1), round(n / RATE_RNG[sp][0] + 0.5, 1), n

def inout(c):
    on = ON[c]['onset']; off = END.get(c, ON[c]['offset']); dur = ON[c]['dur']; note = []
    if c in BROLL: i = max(0.0, on - 0.20)
    else:
        if on - 0.20 >= 0.42: i = on - 0.20
        elif on >= 0.50: i = 0.42
        else: i = max(0.0, on - 0.10); note.append(f'lời bắt đầu {f2(on)}s, trùng lúc quay đầu (0–0,4s)')
    o = min(off + 0.30, dur - 0.042)
    if c in CAP and o > CAP[c]: o = CAP[c]
    return round(i, 2), round(o, 2), note

PLAN = [
 ('1.1', ['vd1', 'vd2'], 'Toàn cảnh 2 người', 'Nối vd1→vd2 cùng khung (cần duyệt điểm nối).'),
 ('1.2', ['vd3', 'vd4'], 'Toàn cảnh 2 người', 'Nối vd3→vd4 cùng khung (cần duyệt điểm nối).'),
 ('1.3', ['line_003'], 'Toàn cảnh 2 người', ''),
 ('1.4', ['line_004'], 'Toàn cảnh 2 người', ''),
 ('1.5', ['vd8'], 'Trung cảnh 2 người', ''),
 ('1.6', ['line_006'], 'Trung cảnh 2 người', ''),
 ('1.7', ['vd10'], 'Toàn cảnh 2 người', ''),
 ('1.8', ['vd11'], 'Cận cảnh Lan', ''),
 ('2.1', ['line_009'], 'B-roll + giọng Bách', ''),
 ('2.2', ['line_010'], 'Trung cảnh 2 người', ''),
 ('2.3', ['vd13', 'vd14'], 'Cận Bách → B-roll lab', ''),
 ('2.4', 'NEW', 'Toàn cảnh 2 người (DOCX)', ''),
 ('2.5', ['vd15'], 'B-roll + giọng Bách', ''),
 ('2.6', ['line_013'], 'Trung cận Lan', 'Thiếu chữ "ấy" ("thân cây ấy") @3,9s theo 2 ASR, ý câu không đổi; vd16 cũng thiếu. GIỮ NGUYÊN trong bảng (chưa quyết định).'),
 ('2.7', ['vd17', 'vd18*'], 'Cận Bách → B-roll ruột mía', 'Đè hình vd18 (chờ duyệt).'),
 ('2.8', ['vd19'], 'Cận cảnh Lan', ''),
 ('2.9', ['line_016'], 'Trung cảnh 2 người', 'Thiếu B-roll (nhóm C1): để podcast thuần cho tới khi có B-roll.'),
 ('2.10', ['line_017'], 'Trung cảnh 2 người', ''),
 ('2.11', 'NEW', 'Toàn cảnh 2 người (DOCX)', ''),
 ('3.1', 'NEW', 'Trung cảnh (DOCX)', ''),
 ('3.2', ['line_018', 'line_019'], 'B-roll + giọng Bách', 'Thiếu bản đồ (nhóm C5).'),
 ('3.3', ['line_020'], 'Trung cảnh 2 người', ''),
 ('3.4', ['line_021'], 'B-roll + giọng Bách', ''),
 ('3.5', 'NEW', 'Trung cảnh (DOCX)', ''),
 ('3.6', 'NEW', 'Cận → dẫn chứng (DOCX)', 'Cần thêm B-roll (nhóm C6).'),
 ('3.7', ['line_022'], 'Trung cận Lan', ''),
 ('3.8', ['line_023'], 'Trung cảnh 2 người', 'Lặp "và lưu giữ" 8,42–9,22s: GIỮ NGUYÊN trong bảng (chưa quyết định cắt). Thiếu B-roll (nhóm C2).'),
 ('4.1', ['line_024'], 'Trung cận Lan', ''),
 ('4.2', ('REPLACE', 'line_025'), 'Cận → dẫn chứng (DOCX)', 'Thiếu B-roll mật mía (nhóm C3).'),
 ('4.3', 'NEW', 'Cận cảnh (DOCX)', ''),
 ('4.4', 'NEW', 'Cận → dẫn chứng (DOCX)', 'Cần thêm B-roll (nhóm C7).'),
 ('4.5', ['line_026'], 'Trung cận Lan', 'Lời đúng DOCX ("thơm ngọt ấy", đã xác minh bằng tai người dùng). Thiếu B-roll (nhóm C4).'),
 ('4.6', ['line_027'], 'Trung cảnh 2 người', 'OUT ≤ 6,10s.'),
 ('5.1', ['line_028'], 'Trung cận Bách', ''),
 ('5.2', ['line_029'], 'Trung cảnh 2 người', 'Lặp "nhấn, nhấn": GIỮ NGUYÊN trong bảng (chưa quyết định).'),
 ('5.3', ['line_030'], 'Trung cận Bách', ''),
]

rows, js = [], []
t_full = 0.0; t_now = 0.0; seen = False
for eid, clips, role, note in PLAN:
    e = D[eid]
    if clips == 'NEW' or isinstance(clips, tuple):
        m, lo, hi, n = est(eid); seen = True
        if clips == 'NEW':
            rows.append(f"| ~{f2(t_full)} | **{eid}** | {e['sp']} | ⛔ **NHÓM A, chưa có nguồn** | – | – | **~{f1(m)}** ({f1(lo)}–{f1(hi)}) | {role} | **ƯỚC TÍNH**: {n} chữ ÷ tốc độ nói của {e['sp']}.{(' ' + note) if note else ''} |")
            js.append(dict(entry=eid, group='A', missing=True, est_dur=m, est_range=[lo, hi], rec_in_est=round(t_full, 2)))
            t_full += m
        else:
            c = clips[1]; i, o, nn = inout(c); d = o - i
            rows.append(f"| ~{f2(t_full)} | **{eid}** | {e['sp']} | ⛔ **NHÓM B, chờ quay lại** (giữ chỗ tạm: {c} {f2(i)}–{f2(o)}, {f2(d)}s, lỗi lời) | – | – | **~{f1(m)}** ({f1(lo)}–{f1(hi)}) | {role} | **ƯỚC TÍNH** cho clip mới. {note} |")
            js.append(dict(entry=eid, group='B', placeholder_clip=c, placeholder_in=i, placeholder_out=o, est_dur=m, est_range=[lo, hi], rec_in_est=round(t_full, 2)))
            t_full += m; t_now += d
        continue
    for c in clips:
        if c.endswith('*'):
            rows.append(f"| (đè hình) | {eid} | – | {c[:-1]} | 0,00 | 4,30 | (4,30) | B-roll đè lên vd17 từ nguồn vd17 5,55s | Chỉ lấy HÌNH; hình khớp \"phát hiện… phần ruột ngọt hơn\". Chờ duyệt |")
            js.append(dict(entry=eid, clip=c[:-1], src_in=0.0, src_out=4.30, overlay_on='vd17', overlay_from_src=5.55, video_only=True, pending_approval=True)); continue
        i, o, nn = inout(c); d = o - i
        allnote = '; '.join(x.rstrip('.') for x in [note, CLIPNOTE.get(c, '')] + nn if x)
        rows.append(f"| {'~' if seen else ''}{f2(t_full)} | {eid} | {e['sp']} | {NAME.get(c, c)} | {f2(i)} | {f2(o)} | {f2(d)} | {role} | {allnote} |")
        js.append(dict(entry=eid, clip=c, src_in=i, src_out=o, dur=round(d, 2), rec_in=round(t_full, 2), role=role, note=allnote))
        t_full += d; t_now += d; note = ''
json.dump(js, open(f'{R}/work/timeline_proposal.json', 'w'), ensure_ascii=False, indent=1)
A = [x for x in js if x.get('group') == 'A']; B = [x for x in js if x.get('group') == 'B'][0]
summ = dict(now_sources=round(t_now, 2), full_est=round(t_full, 2),
            full_lo=round(t_full - sum(x['est_dur'] - x['est_range'][0] for x in A) - (B['est_dur'] - B['est_range'][0]), 1),
            full_hi=round(t_full + sum(x['est_range'][1] - x['est_dur'] for x in A) + (B['est_range'][1] - B['est_dur']), 1),
            groupA=round(sum(x['est_dur'] for x in A), 1), groupB=B['est_dur'], placeholder_4_2=round(B['placeholder_out'] - B['placeholder_in'], 2))
json.dump(summ, open(f'{R}/work/timeline_totals.json', 'w'), indent=1)
open(f'{R}/work/timeline_rows.md', 'w').write('\n'.join(rows) + '\n')
print('\n'.join(rows)); print(summ)
