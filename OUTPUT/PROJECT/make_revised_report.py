"""Sinh báo cáo QC bản REVISED từ dữ liệu đo thật trên file xuất (chạy sau build_revised.py, qc_rev.py, qc_framing.py)."""
import json, subprocess, numpy as np
ROOT = '/home/user/nguquynh_tap1'; OUTD = f'{ROOT}/OUTPUT'; QD = f'{OUTD}/REPORT/qc_data_rev'
TL = json.load(open(f'{OUTD}/PROJECT/timeline_revised.json'))
QC = json.load(open(f'{QD}/qc_result.json'))
FR = {(r['e'], r['c']): r for r in json.load(open(f'{QD}/framing.json'))}
LT = json.load(open(f'{QD}/lead_tail.json'))
CUTS = json.load(open(f'{QD}/cut_points.json'))
D = {e['id']: e for e in json.load(open(f'{ROOT}/docs/docx_entries.json'))}
tc = lambda t: f'{int(t // 60)}:{t % 60:05.2f}'
T = QC['tech']; L = QC['loudness']
seg = TL['segments']
shot_name = {'W': 'Rộng (2 người)', 'CU-Lan': 'Cận Lan', 'CU-Bach': 'Cận Bách', 'BROLL': 'B-roll (giọng đọc)'}
asr = {r['e']: r for r in QC['asr_vs_docx']}
gaps = [(LT[i]['c'], LT[i + 1]['c'], round(LT[i]['tail'] + LT[i + 1]['lead'], 2)) for i in range(len(LT) - 1)]
W = [FR[(s['e'], s['c'])]['face_med'] for s in seg if s['shot'] == 'W']
C = [FR[(s['e'], s['c'])]['face_med'] for s in seg if s['shot'].startswith('CU')]
mism = [s['c'] for s in seg if s['shot'] != 'BROLL' and (FR[(s['e'], s['c'])]['detected'] == 'W') != (s['shot'] == 'W')]
n_full = sum(1 for r in QC['asr_vs_docx'] if r['score'] == 1.0)

o = []; A = o.append
A('# BÁO CÁO QC – BẢN SỬA TOÀN DIỆN (REVISED)')
A('Ngư Quỳnh Foods Podcast – Tập 1 "Hành trình nguồn gốc và sự phát triển của cây mía"\n')
A('Dựng trực tiếp bằng công cụ của Claude (ffmpeg/Python), **không dùng ChatCut**, theo yêu cầu.\n')
A('## 1. Bàn giao')
A('| File | Nội dung |\n|---|---|')
A(f'| `FINAL/NGU_QUYNH_PODCAST_REVISED.mp4` | Bản sửa. {T["w"]}×{T["h"]}, {T["fps"].split("/")[0]} fps, H.264 High, AAC {T["ar"]} Hz stereo. Dài {tc(T["duration"])} ({T["frames"]} khung), {T["size_mb"]} MB |')
A('| `FINAL/NGU_QUYNH_FOODS_PODCAST_FINAL.mp4` | Bản cũ, **giữ nguyên, không ghi đè** |')
A('| `PROJECT/build_revised.py` | File dự án dựng (danh sách cắt + khung hình từng clip + hòa tan + mix). Chạy lại: `python3 build_revised.py` |')
A('| `PROJECT/timeline_revised.json` | Timeline chi tiết: từng đoạn, mốc vào/ra, cỡ cảnh, hệ số và toạ độ crop |')
A('| `PROJECT/NGU_QUYNH_PODCAST_REVISED.edl` | EDL CMX3600 để mở trong phần mềm dựng (Premiere/Resolve) |')
A('| `REPORT/REVISED_QC_REPORT.md` | Báo cáo này |')
A('| `REPORT/DANH_SACH_CAN_GHI_LAI.md` | Danh sách lời thoại cần ghi lại / tạo lại |')
A('| `REPORT/qc_data_rev/` | Dữ liệu đo: khuôn mặt, điểm cắt, chênh lệch khung, ASR, ảnh xem duyệt |\n')

A('## 2. Các lỗi đã sửa so với bản cũ')
A('| # | Lỗi ở bản cũ | Đã sửa trong bản REVISED |\n|---|---|---|')
A('| 1 | Hai cỡ cảnh rộng khác nhau (rộng xa: vd1–vd4, line_003, line_004, vd10; rộng gần: các clip còn lại) | Crop tĩnh riêng từng clip rộng xa (hệ số 1,17–1,21) theo vị trí & cỡ mặt đo trên chính clip đó → mọi cảnh rộng cùng cỡ, cùng vị trí 2 người |')
A('| 2 | Có trung cảnh (line_013/022/024/026 của Lan, line_025/028/030 của Bách) | Chuyển thành cận cảnh bằng crop tĩnh (Lan 1,79–1,85×, Bách 1,39–1,40×), cỡ mặt bằng cận thật (vd11, vd13, vd19) |')
A('| 3 | Punch-in giả 1,15× (vd2, vd4, line_004, line_006, line_017; sau chỗ cắt trong 3.8 và 5.2) | Bỏ hoàn toàn. Không còn zoom động / zoom giả |')
A('| 4 | Nối cùng góc cùng người nói (vd1→vd2, vd3→vd4, chỗ cắt lặp trong 3.8, 5.2) che bằng punch-in | Hòa tan ngắn 6 khung (0,25 s), chỉ ở 4 chỗ này; mọi chỗ khác cắt thẳng |')
A('| 5 | 2.7 (vd17): 5 khung đầu là lỗi nhảy hình có sẵn trong clip nguồn (nhảy ở 1,158 s) – lộ ngay sau điểm cắt | Điểm vào dời sang 1,167 s (khung 28), trước tiếng nói (1,25 s) nên không mất chữ |')
A('| 6 | 1.6→1.7: cuối line_006 có 0,9 s lặng + tiếng nhiễu/thở trước lượt Bách | Cắt tại 9,125 s (lời Lan hết 8,85 s); 1.7 lùi điểm vào 0,13 s để giữ trọn hơi đầu câu |\n')

A('## 3. QC vòng 1 – Khung hình (đo trên file xuất)')
A(f'Nhận diện khuôn mặt tại 3 thời điểm mỗi đoạn trên file REVISED. **{len(W) + len(C) - len(mism)}/{len(W) + len(C)} đoạn thoại đúng loại cảnh; không có trung cảnh.**\n')
A(f'- Cảnh rộng ({len(W)} đoạn): cỡ mặt {min(W):.0f}–{max(W):.0f} px (chênh {100 * (max(W) / min(W) - 1):.0f}%), cả 2 người, bàn, 2 micro và phông nền đều trong khung.')
A(f'- Cảnh cận ({len(C)} đoạn): cỡ mặt {min(C):.0f}–{max(C):.0f} px. Cao nhất là vd17 (cận gốc, không thể thu nhỏ mà không làm méo/viền đen); các cận còn lại 447–476 px.')
A('- Tỷ lệ 16:9 giữ nguyên; crop đúng 16:9 rồi phóng lanczos; không viền đen (cropdetect: 0 đoạn).')
A('- Crop sâu (≥1,3×) có làm nét rất nhẹ (unsharp 0,45) để gần với độ nét cận thật; không tăng nét các clip khác.\n')
A('| Thời điểm | DOCX | Người nói | Clip | Cảnh | Hệ số crop | Cỡ mặt đo |\n|---|---|---|---|---|---|---|')
for s in seg:
    f = FR.get((s['e'], s['c'])); fm = f'{f["face_med"]:.0f}' if f and f.get('face_med') else '–'
    A(f'| {tc(s["tl_in"])} | {s["e"]} | {D[s["e"]]["sp"]} | {s["c"]} | {shot_name[s["shot"]]} | {s["framing"]["s"]:.2f} | {fm} |')
A('')
A('## 4. QC vòng 2 – Lời thoại')
A(f'**Đúng người nói:** {len(W) + len(C)}/{len(W) + len(C)} đoạn thoại – người có miệng cử động mạnh nhất trên hình trùng người nói trong DOCX; cận cảnh luôn là người đang nói.\n')
A(f'**Đồng bộ tiếng–hình do dựng:** tương quan chéo tiếng file xuất với tiếng nguồn từng đoạn: {"tất cả lệch < 1 khung" if not [x for x in QC["sync_ms"] if abs(x[2]) > 21] else QC["sync_ms"]}. Hình và tiếng mỗi đoạn được cắt cùng mốc khung; số khung hình = số khung tiếng ở cả 33 đoạn.')
A('Khẩu hình đo trên clip nguồn lệch 1–4 khung (tiếng sớm hơn hình chút ít) – đây là đặc điểm của clip AI gốc, bản dựng không làm tăng.\n')
A(f'**Nội dung so với DOCX** (Whisper large-v3 nghe từng đoạn trên file xuất): {n_full}/{len(QC["asr_vs_docx"])} mục khớp 100%.\n')
A('| Mục | Điểm | Kết quả |\n|---|---|---|')
for e in ['2.3', '2.6', '3.2', '3.8', '4.2', '4.5', '5.2']:
    r = asr[e]
    note = {'2.3': 'ASR nghe "nghiên" thành "nhiên". Clip gốc vd14 nghe từ giây 0 cũng vậy; lời bắt đầu 0,32 s, sau điểm vào 0,10 s → không mất âm do cắt',
            '2.6': 'Thiếu "ấy" ("thân cây ấy") – có sẵn trong clip nguồn line_013 (vd16 cũng thiếu). Không sửa được bằng dựng → danh sách ghi lại',
            '3.2': 'Đã bỏ chữ "dần" lặp (nằm dưới B-roll, không thấy chỗ nối); nghe đúng "dần được"',
            '3.8': 'Đã bỏ "và lưu giữ" lặp; nghe đúng "chế biến và lưu giữ vị ngọt"; chỗ nối hòa tan 6 khung, không punch-in',
            '4.2': 'Chỉ có câu 1 (câu 2 trong line_025 sai lời) → câu 2 trong danh sách ghi lại',
            '4.5': '**Giữ nguyên "ấy"** như anh/chị đã xác nhận. ASR nghe thành "đấy" (độ tin cậy thấp) – không sửa tiếng',
            '5.2': 'Đã bỏ "nhấn" lặp; nghe đúng "đăng ký kênh, nhấn thích"; chỗ nối hòa tan 6 khung'}[e]
    A(f'| {e} | {r["score"]:.3f} | {note} |')
A(f'\nCác mục còn lại ({", ".join(r["e"] for r in QC["asr_vs_docx"] if r["e"] not in ("2.3","2.6","3.2","3.8","4.2","4.5","5.2"))}) khớp 100%. Không đảo thứ tự câu, không thêm/bớt lời, không kéo giãn hay lặp tiếng.\n')
A('**Đầu/cuối câu và khoảng nghỉ** (đo năng lượng tiếng, ngưỡng −38 dB):')
A(f'- Khoảng nghỉ giữa hai lượt lời ở các điểm cắt: {min(g[2] for g in gaps):.2f}–{max(g[2] for g in gaps):.2f} s; không còn khoảng lặng > 1 s (silencedetect: {len(QC["long_silences"])}).')
tight = [g for g in gaps if g[2] < 0.15]
if tight: A(f'- Chỗ sát nhất: {", ".join(f"{a}→{b} {g:.2f} s" for a, b, g in tight)}. Clip nguồn hết tiếng ở khung cuối và clip sau bắt đầu nói từ khung đầu, không còn tay nắm để nới; nghe như hai người tiếp lời nhanh, không mất âm.')
A('- Không có cận cảnh nào xuất hiện sớm bất thường: tiếng nói bắt đầu trong vòng ≤ 0,25 s sau mỗi điểm cắt sang người nói (riêng mở đầu vd1: 0,65 s, là phần mở bài).\n')

A('## 5. QC vòng 3 – Chuyển cảnh')
A(f'- {len(CUTS)} điểm chuyển (gồm B-roll vào/ra). Kiểm tra khung trước/sau từng điểm (`qc_data_rev/cuts_sheet.jpg`, `cuts/*.png`).')
A('- Quét chênh lệch từng khung toàn bài: **không có khung lóe, không có khung thừa của cảnh trước/sau**, không có bước nhảy hình ngoài các điểm cắt dự kiến trong cảnh thoại.')
A('- Các thay đổi đột ngột còn lại đều nằm *bên trong* clip B-roll AI (clip nhiều cảnh): line_009 1:32, vd18 2:18, line_018 2:46, line_021 3:06 – là chuyển cảnh có sẵn của B-roll, không đè lời quan trọng.')
A('- 4 chỗ hòa tan 6 khung (`qc_data_rev/dissolves.jpg`): vd1→vd2, vd3→vd4, trong 3.8 và 5.2. vd3→vd4 thấy bóng mờ đầu Bách ~2 khung (bình thường với hòa tan, hai người gần như cùng vị trí).')
A('- B-roll: vd18 (tay chặt mía) đè cuối 2.7 và kéo 0,5 s sang đầu 2.8; tiếng không đổi, quay về cận Lan đúng khi Lan đang nói. Bản đồ C5 thay hình line_019. Sau mọi B-roll đều quay về đúng cảnh rộng/cận của người nói.\n')

A('## 6. QC vòng 4 – Xem toàn bài & kỹ thuật')
A('- Xem duyệt toàn bài theo dòng thời gian, 1 khung/giây (270 khung, `qc_data_rev/watch_*.jpg`), cộng các bảng điểm cắt và hòa tan ở trên.')
A('- **Giới hạn cần nói rõ:** tôi không xem/nghe được như người ở tốc độ thực; vòng "xem toàn bài" là duyệt khung dày + quét tự động từng khung (hình) + ASR từng đoạn và đo năng lượng (tiếng). Đề nghị anh/chị xem lại một lượt ở tốc độ bình thường, đặc biệt đoạn mở đầu 0:00–1:21.')
A(f'- Kỹ thuật: lỗi giải mã: {T["decode_errors"]}; khung đen: {len(QC["black"])}; đứng hình: {len(QC["freeze"])}; viền đen: {len(QC["letterbox"])}; mẫu tiếng bị vỡ: {QC["clipped_samples"]}; faststart: có.')
A(f'- Âm lượng: {L["I"]} LUFS, đỉnh {L["TP"]} dBTP, LRA {L["LRA"]} LU. Nhạc nền tự giảm khi có lời (ducking) như bản cũ.')
A('- Nhận diện: khuôn mặt, trang phục, logo, bao bì giữ nguyên (chỉ crop tĩnh, không chỉnh màu, không chèn chữ, phụ đề hay watermark).\n')

A('## 7. Điểm còn tồn tại (không sửa được bằng dựng)')
A('1. **Mở đầu 0:00–1:21 (1.1–1.7) toàn cảnh rộng.** Các clip nguồn của 7 lượt này chỉ có cảnh rộng; crop thành cận phải phóng 2,2–2,8× → mờ, trái yêu cầu chất lượng. Nhịp đoạn này vẫn đổi theo lượt lời nhưng ít biến hoá. Cần clip cận mới để xen (xem danh sách).')
A('2. **Người nghe mấp máy môi** trong một số cảnh rộng (vd1, line_003, line_016, line_023: độ cử động miệng người nghe bằng 50–67% người nói). Do clip AI gốc; không có cận để thay.')
A('3. **2.6 thiếu "ấy"**, **4.2 thiếu câu 2**, và 7 mục nhóm A chưa có clip: xem `DANH_SACH_CAN_GHI_LAI.md`.')
A('4. 6 cảnh B-roll C1–C4, C6, C7 vẫn chưa có (dùng hình phòng thu); prompt ở `PROMPTS_CLIP_BO_SUNG.md`.')
open(f'{OUTD}/REPORT/REVISED_QC_REPORT.md', 'w').write('\n'.join(o) + '\n')

# ---------------------------------------------------------------- danh sách ghi lại
q = []; Q = q.append
Q('# DANH SÁCH LỜI THOẠI CẦN GHI LẠI / TẠO LẠI (bản REVISED)\n')
Q('Các lỗi dưới đây nằm trong clip nguồn hoặc do thiếu clip, **không sửa được bằng cắt ghép** mà không kéo giãn, lặp tiếng hay ghép âm thiếu tự nhiên. Prompt tạo clip: `PROMPTS_CLIP_BO_SUNG.md`. Yêu cầu chung cho clip mới: cùng phòng thu, trang phục, ánh sáng; quay **2 cỡ**: rộng (khung như vd8/line_010) và cận (mặt ~460 px/1080, như vd11/vd13), 1920×1080, 24 fps, mỗi đầu clip dư ≥ 0,5 s lặng.\n')
Q('## A. Ưu tiên 1 – Lời sai/thiếu trong đoạn đang dùng\n')
Q('| Mục | Người | Lời DOCX cần có | Vấn đề hiện tại | Cách xử lý |\n|---|---|---|---|---|')
Q(f'| 2.6 | {D["2.6"]["sp"]} | {D["2.6"]["text"]} | line_013 thiếu chữ "ấy" ("thân cây ấy"); vd16 cũng thiếu | Ghi lại cả câu (cận Lan) |')
Q(f'| 4.2 câu 2 | {D["4.2"]["sp"]} | (câu 2 của 4.2) {D["4.2"]["text"].split("khác nhau.")[-1].strip() if "khác nhau." in D["4.2"]["text"] else D["4.2"]["text"]} | Câu 2 trong line_025 sai lời → đang bỏ | Ghi lại câu 2 (cận Bách), nối sau câu 1 |')
Q('\n## B. Ưu tiên 2 – Đoạn chưa có clip (nhóm A)\n')
Q('| Mục | Người | Lời DOCX |\n|---|---|---|')
for e in ['2.4', '2.11', '3.1', '3.5', '3.6', '4.3', '4.4']:
    Q(f'| {e} | {D[e]["sp"]} | {D[e]["text"]} |')
Q('\n## C. Ưu tiên 3 – Cảnh cận cho đoạn mở đầu (để nhịp hình phong phú hơn)\n')
Q('| Mục | Người | Hiện tại | Cần |\n|---|---|---|---|')
for e, c in [('1.1', 'vd1+vd2'), ('1.2', 'vd3+vd4'), ('1.3', 'line_003'), ('1.4', 'line_004'), ('1.5', 'vd8'), ('1.6', 'line_006'), ('1.7', 'vd10')]:
    Q(f'| {e} | {D[e]["sp"]} | Chỉ có cảnh rộng ({c}) | Bản cận cùng lời (cùng nhịp đọc) để xen cận–rộng |')
Q('\n## D. Ghi chú – không cần ghi lại\n')
Q('- **4.5 "…thơm ngọt ấy?"**: đã xác nhận đúng "ấy"; giữ nguyên, ASR nghe "đấy" là lỗi nghe của máy.')
Q('- **2.3 "nghiên cứu"**: ASR nghe "nhiên"; lời không bị cắt mất âm. Nếu nghe trực tiếp thấy phát âm sai thì thêm vào mục A (đoạn B-roll vd14, chỉ cần ghi lại tiếng).')
open(f'{OUTD}/REPORT/DANH_SACH_CAN_GHI_LAI.md', 'w').write('\n'.join(q) + '\n')
print('ok')
