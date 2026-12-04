"""Sinh docs/07_bao_cao_tong_hop_49_clip.md, docs/02_theo_doi_tiep_nhan_49_video.md, docs/inventory.json (bản rà soát lần 2)."""
import json
R = '/home/user/nguquynh_tap1'
ON = json.load(open(f'{R}/work/speech_onsets.json'))
VN = json.load(open(f'{R}/work/visual_notes.json'))
LS = json.load(open(f'{R}/work/lipsync.json'))
TL = json.load(open(f'{R}/work/timeline_proposal.json'))
TOT = json.load(open(f'{R}/work/timeline_totals.json'))
OA = {x['name']: x for x in json.load(open(f'{R}/work/verify/onset_analysis.json'))}
SHA = dict(reversed(l.split()) for l in open(f'{R}/work/sha256_sources.txt'))
used = {t['clip']: t for t in TL if t.get('clip')}
f2 = lambda x: f'{x:.2f}'.replace('.', ',')
DISP = lambda c: 'vd14 (= video.mp4)' if c == 'vd14' else c

BATCH = {f'line_{n:03d}': (n - 1) // 5 + 1 for n in range(1, 31)}
BATCH.update({f'vd{n}': 7 for n in range(1, 6)}); BATCH.update({f'vd{n}': 8 for n in range(6, 11)})
BATCH.update({f'vd{n}': 9 for n in range(11, 16)}); BATCH.update({f'vd{n}': 10 for n in range(16, 20)})
ENTRY = {'line_001': '1.1', 'line_002': '1.2', 'line_003': '1.3', 'line_004': '1.4', 'line_005': '1.5', 'line_006': '1.6', 'line_007': '1.7',
         'line_008': '1.8', 'line_009': '2.1', 'line_010': '2.2', 'line_011': '2.3', 'line_012': '2.5', 'line_013': '2.6', 'line_014': '2.7',
         'line_015': '2.8', 'line_016': '2.9', 'line_017': '2.10', 'line_018': '3.2 (câu 1)', 'line_019': '3.2 (câu 2)', 'line_020': '3.3',
         'line_021': '3.4', 'line_022': '3.7', 'line_023': '3.8', 'line_024': '4.1', 'line_025': '4.2', 'line_026': '4.5', 'line_027': '4.6',
         'line_028': '5.1', 'line_029': '5.2', 'line_030': '5.3',
         'vd1': '1.1 (nửa đầu)', 'vd2': '1.1 (nửa sau)', 'vd3': '1.2 (nửa đầu)', 'vd4': '1.2 (nửa sau)', 'vd5': '1.3 (nửa đầu)', 'vd6': '1.3 (nửa sau)',
         'vd7': '1.4', 'vd8': '1.5', 'vd9': '1.6', 'vd10': '1.7', 'vd11': '1.8', 'vd12': '2.2', 'vd13': '2.3 (câu 1)', 'vd14': '2.3 (câu 2, giọng đọc)',
         'vd15': '2.5 (giọng đọc)', 'vd16': '2.6', 'vd17': '2.7', 'vd18': '2.7 (nửa câu sau, giọng đọc)', 'vd19': '2.8'}
# MỘT trạng thái chính / clip:  DÙNG = có trong timeline đề xuất · DỰ PHÒNG = không trong timeline, dùng thay được
# LOẠI = lời thoại lỗi và đã có bản thay tốt hơn · CẦN THAY THẾ = đang giữ chỗ trong timeline nhưng lỗi, phải quay lại (nhóm B)
ST = {
 'line_001': ('LOẠI', 'Thiếu cụm "một vị khách mời đã kết nối" (đã kiểm chứng). Thay bằng vd1+vd2'),
 'line_002': ('LOẠI', 'Thiếu cụm "quê hương, mình luôn" (đã kiểm chứng). Thay bằng vd3+vd4'),
 'line_011': ('LOẠI', 'Chồng mờ 6,5–10s; nghi đọc "di chuyển" thay "di truyền"; thừa "mía". Thay bằng vd13+vd14 (= video.mp4). Phần hình flycam sạch (0–6,5s; 10–14s) còn dùng được làm hình phụ nếu cần'),
 'line_025': ('CẦN THAY THẾ', 'Nhóm B. Mất "liệu rất đặc biệt, với màu nâu", lặp "đậm" (đã kiểm chứng). Nguồn duy nhất của 4.2, chỉ giữ chỗ tạm'),
 'line_005': ('DỰ PHÒNG', 'vd8 khẩu hình tốt hơn (0,45 so với 0,38)'),
 'line_007': ('DỰ PHÒNG', 'vd10 khẩu hình tốt hơn; nếu dùng thì OUT ≤ 9,75s (tiếng không lời 10,5–10,9s)'),
 'line_008': ('DỰ PHÒNG', 'vd11 là cận thật, khẩu hình tốt hơn'),
 'line_012': ('DỰ PHÒNG', 'Viền đen 0–2,375s; đã có vd15 cùng lời. Hình sạch từ 2,50s dùng cho phương án PA2 của line_019 (nếu được chọn)'),
 'line_014': ('DỰ PHÒNG', 'vd17 (cận thật) + vd18 dựng được cảnh chuyển dẫn chứng'),
 'line_015': ('DỰ PHÒNG', 'vd19 khẩu hình tốt hơn (0,56 so với 0,24)'),
 'vd5': ('DỰ PHÒNG', 'line_003 đủ lời trong 1 clip'), 'vd6': ('DỰ PHÒNG', 'line_003 đủ lời trong 1 clip'),
 'vd7': ('DỰ PHÒNG', 'line_004 khẩu hình tốt hơn'), 'vd9': ('DỰ PHÒNG', 'Khẩu hình yếu hơn line_006'),
 'vd12': ('DỰ PHÒNG', 'Bách mở miệng ~4,5s → nếu dùng OUT ≤ 4,48s'), 'vd16': ('DỰ PHÒNG', 'Máy lia vòng; khẩu hình yếu hơn line_013; cũng thiếu "ấy"'),
}
NOTE_USE = {
 'line_019': 'Viền đen 0–2,583s, lời từ 0,48s: CHƯA xử lý, chờ chọn PA1/PA2/giữ nguyên',
 'line_023': 'Lặp "và lưu giữ" 8,42–9,22s: chưa quyết định cắt. Thiếu B-roll (C2)',
 'line_026': 'Lời đúng DOCX: "thơm ngọt ấy" (đã xác minh bằng tai người dùng; ASR từng nghe nhầm "đấy"). Thiếu B-roll (C4)',
 'line_027': 'OUT ≤ 6,10s (Lan cười mở miệng ~6,5s)',
 'line_029': 'Lặp "nhấn, nhấn" 8,26–8,80s: chưa quyết định',
 'line_013': 'Thiếu chữ "ấy" ("thân cây ấy"), cả bản vd16 cũng thiếu',
 'line_016': 'Thiếu B-roll (C1)',
 'vd18': 'Chỉ dùng HÌNH (0–4,30s) đè lên vd17 ở 2.7, chờ duyệt. Không dùng cho 3.8 (không thể hiện ép, lọc, cô đặc)',
 'vd14': 'Chính là video.mp4 (1 file duy nhất)',
 'vd1': 'Nối với vd2 (cần duyệt điểm nối)', 'vd3': 'Nối với vd4 (cần duyệt điểm nối)',
}
CAT = {**{f'vd{n}': 'Có người nói (toàn cảnh 2 người)' for n in (1, 2, 3, 4, 5, 6, 7, 10)},
       **{f'vd{n}': 'Có người nói (trung cảnh 2 người)' for n in (8, 9, 12)},
       'vd11': 'Cận cảnh Lan', 'vd16': 'Cận cảnh Lan', 'vd19': 'Cận cảnh Lan', 'vd13': 'Cận cảnh Bách', 'vd17': 'Cận cảnh Bách',
       'vd14': 'B-roll minh họa (có giọng đọc)', 'vd15': 'B-roll minh họa (có giọng đọc)', 'vd18': 'B-roll minh họa'}
REPL = {'vd1': 'line_001 (phần đầu)', 'vd2': 'line_001 (phần sau)', 'vd3': 'line_002 (phần đầu)', 'vd4': 'line_002 (phần sau)',
        'vd5': 'line_003 (phần đầu)', 'vd6': 'line_003 (phần sau)', 'vd7': 'line_004', 'vd8': 'line_005', 'vd9': 'line_006', 'vd10': 'line_007',
        'vd11': 'line_008', 'vd12': 'line_010', 'vd13': 'line_011 (câu 1)', 'vd14': 'line_011 (câu 2)', 'vd15': 'line_012',
        'vd16': 'line_013', 'vd17': 'line_014', 'vd18': 'B-roll bổ sung cho line_014/vd17', 'vd19': 'line_015'}
clips = [f'line_{n:03d}' for n in range(1, 31)] + [f'vd{n}' for n in range(1, 20)]
def status(c):
    if c in ST: return ST[c]
    assert c in used, c
    return ('DÙNG', NOTE_USE.get(c, ''))
cnt = {}
for c in clips: cnt[status(c)[0]] = cnt.get(status(c)[0], 0) + 1
assert sum(cnt.values()) == 49
def lip(c):
    v = LS.get(c)
    if not v: return 'B-roll'
    s = v['speaker']; l = v.get('listener')
    t = f"r={s['r_best']:.2f}".replace('.', ',')
    if isinstance(l, dict): t += f"; người nghe không mấp máy"
    return t

L = ['# BÁO CÁO TỔNG HỢP KIỂM TRA 49/49 CLIP (bản rà soát lần 2)\n',
     'Trạng thái: **ĐÃ KIỂM TRA ĐỦ 49/49 CLIP.** Chưa dựng, chưa cắt, chưa xuất. Không clip gốc nào bị xóa hoặc sửa. Bản sao làm việc nằm ở `source_clips/`, khớp từng byte với file tải lên (SHA-256 trong `work/sha256_sources.txt`).\n',
     '## 0. Những điểm đã sửa so với bản trước',
     '| # | Bản trước | Bản này |', '|---|---|---|',
     '| 1 | "Chưa nhận video.mp4", hỏi anh/chị có gửi lại không | **vd14.mp4 chính là video.mp4** (anh/chị đã xác nhận). Đã kiểm tra: chỉ có 1 file, không có bản cũ hay bản trùng (mục 1) |',
     '| 2 | Gộp 7 đoạn thiếu, 4.2 và B-roll vào một danh sách "8 clip cần bổ sung" | Tách **Nhóm A** (7 clip thoại) / **Nhóm B** (quay lại 4.2) / **Nhóm C** (B-roll và bản đồ) (mục 9) |',
     '| 3 | 4.5: "ấy" nghe thành "đấy" (cả 2 ASR), đề xuất chấp nhận | **Đã chốt "ấy" = DOCX.** Người dùng đã nghe trực tiếp file WAV và xác nhận. Không sửa âm thanh, không quay lại. Lịch sử ASR và âm học giữ ở mục 3 |',
     '| 4 | 3.8: đề xuất che điểm cắt lặp bằng vd18 | **Rút lại.** vd18 không thể hiện khai thác, ép, lọc, cô đặc. 3.8 chưa có B-roll phù hợp (mục 5) |',
     '| 5 | line_019 PA1: "cắt khung 1920×864" | **Sai, đã sửa:** phải cắt 1536×864 rồi phóng lên 1920×1080 (giữ tỉ lệ 16:9). Có ảnh so sánh trước/sau (mục 6) |',
     '| 6 | Nhiều trạng thái ghép ("DÙNG – CẦN CẮT LẶP"…) | **4 trạng thái chính**, tổng = 49. Vấn đề phụ ghi ở cột ghi chú (mục 8) |',
     '| 7 | 7 đoạn thiếu ước tính 55–65s; timeline áp sẵn phương án cắt lặp và che B-roll | Ước tính lại theo tốc độ nói thực đo: **~45,6s**. Timeline giữ nguyên nguồn, **không áp dụng quyết định nào** chưa duyệt |\n',
     '## 1. vd14.mp4 = video.mp4',
     '| Kiểm tra | Kết quả |', '|---|---|',
     '| Tên file đang lưu | `source_clips/vd14.mp4`. Bản tải lên gốc: `3a18573d-vd14.mp4` (đợt 9) |',
     '| File tên video.mp4 | **Không có**, cả trong thư mục tải lên lẫn source_clips. Chỉ có **một** file duy nhất cho vị trí này nên không thể dùng nhầm bản cũ và bản thay thế |',
     f"| SHA-256 | `{SHA['vd14.mp4']}`, trùng khớp giữa bản tải lên và bản sao. Không trùng hash với clip nào khác trong 49 clip |",
     '| Kỹ thuật | 1920×1080, 24 fps, H.264, AAC 48 kHz, 10,03s, 8.561.251 byte. Giải mã không lỗi |',
     '| Hình ảnh | B-roll phòng thí nghiệm: tay đeo găng xanh cắt mẫu lá mía vào ống nghiệm, giá ống mẫu. Không có người dẫn |',
     '| Âm thanh | Giọng Bách đọc câu 2 của đoạn 2.3: "Nghiên cứu này phân tích dữ liệu di truyền của 390 mẫu mía… khoảng 8.000 năm trước" (2 ASR khớp 100%, đọc đúng "di truyền") |',
     '| Có phải bản sao của clip khác? | Không. Câu này cũng có trong nửa sau line_011, nhưng đường bao âm thanh tương quan chỉ 0,27 (bản sao sẽ gần 1,0); thời lượng 9,52s so với 8,66s; hình khác hoàn toàn → **hai bản thu khác nhau**. line_011 là bản cũ (LOẠI), vd14 = video.mp4 là bản thay thế (DÙNG) |',
     '| Ghi trong tài liệu | Giữ tên file thật `vd14.mp4`, ghi kèm "(= video.mp4)" ở mọi bảng. Tổng 49 = 30 line + 19 vd |\n',
     '## 2. Mức độ chắc chắn của kết luận',
     '| Mức | Nghĩa |', '|---|---|',
     '| **Đã kiểm chứng** | 2 lượt ASR độc lập (medium + large-v3) thống nhất, cộng ít nhất 1 bằng chứng khác (mốc thời gian từng từ, năng lượng, cao độ, phổ âm, khung hình) |',
     '| **Phân tích âm học** | Đo đặc trưng vật lý của âm thanh (phổ, rung dây thanh, cao độ) và so với mẫu chuẩn cùng giọng. Đây là bằng chứng khách quan nhưng **không phải nghe bằng tai** |',
     '| **Suy đoán ASR** | Chỉ 1 model thấy, hoặc chỉ dựa trên điểm ASR |',
     '| **Chưa kết luận** | Bằng chứng chưa đủ hoặc trái chiều. Cần anh/chị nghe trực tiếp |',
     '\n> Tôi không nghe được bằng tai người. Mọi đoạn cần nghe đều được cắt sẵn thành file WAV để anh/chị nghe trực tiếp (đường dẫn ghi ở từng mục).\n',
     '## 3. Đoạn 4.5: "thơm ngọt **ấy**" (line_026, khoảng 6,4–6,9s) – ĐÃ CHỐT',
     '**KẾT LUẬN CUỐI CÙNG: "…để tạo ra thứ mật sánh đặc, thơm ngọt **ấy**?" – đúng nguyên văn DOCX.** Người dùng đã **nghe trực tiếp** file WAV đối chứng và xác nhận là "ấy" (04/12/2026). Không sửa âm thanh, không quay lại đoạn 4.5. line_026 dùng nguyên trạng.\n',
     '### Lịch sử kiểm tra (giữ nguyên để tham chiếu)',
     'DOCX: "…để tạo ra thứ mật sánh đặc, thơm ngọt **ấy**?"\n',
     '| Nguồn bằng chứng | Loại | Kết quả |', '|---|---|---|',
     '| ASR medium | Suy đoán ASR | "đấy", **độ tin cậy 0,21** (rất thấp; các từ khác 0,9–1,0) |',
     '| ASR large-v3 | Suy đoán ASR | "đấy", **độ tin cậy 0,68** (thấp; "đấy" ở "thật đấy" cùng clip đạt 0,99) |']
tg = OA['ĐÍCH 4.5 "ngọt ?ấy"']
L.append(f"| Rung dây thanh trong khoảng khép giữa \"ngọt\" và từ đích | Phân tích âm học | Từ đích: khép {tg['closure_ms']} ms, **rung {tg['voiced_frac']:.0%}, năng lượng dưới 500 Hz {tg['lowband_frac']:.0%}** |")
for k in ['chuẩn "thật đấy" (4.5)', 'chuẩn "nhất đấy" (1.4)', 'chuẩn "nhất đấy" (vd7)']:
    x = OA[k]; L.append(f"| Mẫu chuẩn \"đấy\" cùng giọng Lan, cùng ngữ cảnh sau phụ âm \"t\": {k.split(' ', 1)[1]} | Phân tích âm học | khép {x['closure_ms']} ms, rung {x['voiced_frac']:.0%}, năng lượng dưới 500 Hz **{x['lowband_frac']:.0%}** |")
L += ['| Ảnh phổ (`work/verify/ay_day/so_sanh_pho.png`) | Phân tích âm học | 3/3 mẫu "đấy" có vạch rung dây thanh liên tục qua khoảng khép (đặc trưng của "đ" hữu thanh). Ở từ đích vạch này **đứt hẳn** |',
      '| Diễn giải | | "đ" tiếng Việt là phụ âm tắc hữu thanh, dây thanh rung ngay cả khi khép miệng. Khoảng khép **không rung** ở từ đích giống "t" cuối của "ngọt" nối với một nguyên âm (tức "ấy") hơn là "đ" |',
      '| Giới hạn | | Không có mẫu "ấy" của Lan đứng sau phụ âm tắc để đối chứng trực tiếp. Giọng tổng hợp AI có thể phát âm "đ" không chuẩn. Mốc từ của ASR lệch khoảng ±0,1s |',
      '| **Xác minh bằng tai người dùng** | **Nghe trực tiếp (quyết định cuối)** | **"ấy"**: khớp DOCX. Đây là căn cứ chốt |',
      '\n**Đánh giá lại các phương pháp:** ASR (2 model) nghe nhầm thành "đấy", đúng với độ tin cậy thấp đã ghi nhận. Phân tích âm học nghiêng về "ấy" và **khớp** với kết quả nghe trực tiếp. Bài học cho các bước sau: với từ chỉ khác phụ âm đầu ở cuối câu, kết quả ASR có độ tin cậy dưới 0,7 không được coi là lỗi lời khi chưa có xác minh khác.\n',
      '## 4. line_027 (đoạn 4.6): "chương tiếp theo" (đã kiểm chứng)',
      '| Bằng chứng | Loại | Kết quả |', '|---|---|---|',
      '| ASR medium | Suy đoán ASR | "trường", độ tin cậy 0,70 |', '| ASR large-v3 | Suy đoán ASR | **"chương"** |',
      '| Cao độ âm tiết (Praat) | Phân tích âm học | Phẳng (+0,5 nửa cung) = thanh ngang, đúng "chương". Đối chứng thanh huyền "chờ" cùng giọng: −3,6 nửa cung |',
      '| Đối chứng line_028 | ASR | "chương tiếp theo" (cả 2 model nghe đúng) |',
      '| File nghe | | `work/verify/line_027_3.40-5.00_chuong_truong.wav` |',
      '\n**Kết luận: "chương", khớp DOCX** (2 bằng chứng độc lập cùng chiều: large-v3 và thanh điệu).\n',
      '## 5. Đoạn 3.8: kiểm tra lại phương án B-roll vd18',
      '| Phần hình vd18 | Thể hiện gì | Khớp lời nào |', '|---|---|---|',
      '| 0,0–1,9s | Hai tay bẻ khúc mía (tiếng "rắc" ở 1,05–1,84s) | 2.7 "phát hiện" (đã dùng) |',
      '| 1,9–8,0s | Cận mặt cắt ruột mía trắng, cầm trên tay, nền ruộng mía | 2.7 "phần ruột ngọt hơn" (đã dùng 0–4,30s). Ở 3.8 chỉ khớp được cụm "**tìm ra vị ngọt trong thân mía**" (line_023 nguồn ~3,9–5,0s) |',
      '\nCụm kích hoạt của 3.8 theo JSON: "**khai thác, chế biến và lưu giữ vị ngọt tự nhiên ấy**" (line_023 nguồn ~7,1–11,0s). JSON yêu cầu: thu hoạch, ép mía, lọc và cô đặc nước mía, không chỉ một cảnh máy ép. **vd18 không thể hiện công đoạn nào trong số này.**',
      '- **Kết luận: 3.8 CHƯA CÓ B-roll phù hợp** → nhóm C2. Rút lại đề xuất trước đây (dùng vd18 che điểm cắt lặp).',
      '- Có thể (chờ duyệt) dùng 1–1,5s hình ruột mía của vd18 (nguồn 4,30–5,80s) đúng tại "tìm ra vị ngọt trong thân mía". Lưu ý: hình này lặp lại cảnh đã dùng ở 2.7.',
      '- Lỗi lặp "và lưu giữ" (8,42–9,22s) **chưa quyết định**. Nếu muốn cắt mà không lộ jump cut thì cần B-roll nhóm C2 để che.\n',
      '## 6. line_019: viền đen 0–2,583s, ảnh so sánh trước/sau (chưa áp dụng)',
      'Đo cropdetect: 0–1,92s viền cao 864px (y=108); 1,92–2,58s viền thu dần; từ 2,583s hình đầy 1080px. Lời Bách bắt đầu 0,48s. **Mọi phương án đều giữ nguyên âm thanh từ đầu clip.**\n',
      '| Phương án | Cách làm | Ảnh xem | Ưu | Nhược |', '|---|---|---|---|---|',
      '| Giữ nguyên | Không xử lý | hàng 1 của `line019_so_sanh_3_phuong_an.png` | Nguyên bản | Viền đen 2,6s đầu, mở dần (lộ rõ) |',
      '| **PA1** phóng 1,25 lần | Cắt 1536×864 ở (192,108), phóng lên 1920×1080, áp cho **cả clip** để không có bước nhảy cỡ cảnh | hàng 2; độ nét: `line019_PA1_do_net_100.png` | Liền một shot, đúng nội dung | Mất khoảng 10% mỗi cạnh. **Mềm hơn thấy được** ở mức điểm ảnh. Phong cảnh, không có mặt người nên không méo mặt |',
      '| **PA2** thay hình | Hình 0–2,583s lấy từ line_012 nguồn 2,50–5,08s (đã hết viền), sau đó về line_019 gốc | hàng 3; điểm nối: `line019_PA2_diem_noi.png` | Giữ độ nét gốc | Hình rừng mía mù sương khác hẳn cảnh bãi sông có bông lau, nên có **một nhát cắt đổi cảnh giữa câu** ở 2,583s |',
      '| (Không đề xuất) | Chỉ phóng 0–2,583s rồi về cỡ gốc | – | – | Lộ bước nhảy cỡ cảnh cùng một shot |',
      '\nẢnh nằm trong `work/compare/line019/`. **Chưa áp dụng phương án nào**, chờ anh/chị chọn.\n',
      '## 7. Phân loại 19 clip vd', '| Clip | Loại | Nội dung DOCX | Trùng / thay thế cho | Trạng thái chính |', '|---|---|---|---|---|']
for c in [f'vd{n}' for n in range(1, 20)]:
    L.append(f'| {DISP(c)} | {CAT[c]} | {ENTRY[c]} | {REPL[c]} | {status(c)[0]} |')
L += ['\nCó người nói 11 clip (vd1–10, vd12) · cận cảnh Lan 3 (vd11, 16, 19) · cận cảnh Bách 2 (vd13, 17) · B-roll 3 (vd14 = video.mp4, vd15, vd18). Cả 19 clip đều trùng nội dung hoặc thay thế cho đoạn 1.1–2.8. **Không clip nào chứa 7 đoạn thiếu.**\n',
      '## 8. Trạng thái chính của 49 clip',
      '- **DÙNG**: có trong timeline đề xuất.',
      '- **DỰ PHÒNG**: không trong timeline nhưng dùng thay được.',
      '- **LOẠI**: lời thoại lỗi và đã có bản thay tốt hơn.',
      '- **CẦN THAY THẾ**: đang giữ chỗ nhưng lỗi, phải quay lại (nhóm B).\n',
      '**Tổng: ' + ' + '.join(f'{k} {cnt.get(k, 0)}' for k in ['DÙNG', 'DỰ PHÒNG', 'LOẠI', 'CẦN THAY THẾ']) + f' = {sum(cnt.values())}**\n',
      '| Clip | Đợt | Kỹ thuật | Hình ảnh | Đoạn DOCX | Khẩu hình | **Trạng thái chính** | Source IN–OUT đề xuất | Ghi chú (vấn đề phụ) |', '|---|---|---|---|---|---|---|---|---|']
for c in clips:
    st, note = status(c); u = used.get(c)
    io = f"{f2(u['src_in'])}–{f2(u['src_out'])}" if u else '–'
    if c == 'vd18': io = '0,00–4,30 (chỉ hình)'
    if c == 'line_025': io = '0,30–11,85 (giữ chỗ)'
    L.append(f"| {DISP(c)} | {BATCH[c]} | ✅ {f2(ON[c]['dur'])}s | {VN[c]} | {ENTRY[c]} | {lip(c)} | **{st}** | {io} | {note} |")
L += ['\nCắt đầu và cắt cuối: mọi clip DÙNG đều được cắt IN/OUT theo điểm tiếng (bỏ đoạn quay đầu ở đầu clip và khoảng lặng ở cuối). Những clip có giới hạn OUT bắt buộc: line_027 (≤ 6,10s), line_026 (≤ 12,55s), line_025 (giữ chỗ ≤ 11,85s). Dự phòng vd12 (≤ 4,48s), line_007 (≤ 9,75s).\n',
      '## 9. Hạng mục cần bổ sung, tách 3 nhóm',
      '### Nhóm A: 7 clip thoại cho 7 đoạn thiếu (không có trong 49 clip)',
      '| # | Đoạn | Người nói | Cỡ cảnh DOCX | Ước tính | Nguyên văn |', '|---|---|---|---|---|---|']
D = {e['id']: e for e in json.load(open(f'{R}/docs/docx_entries.json'))}
for i, t in enumerate([t for t in TL if t.get('group') == 'A'], 1):
    e = D[t['entry']]; L.append(f"| A{i} | {t['entry']} | {e['sp']} | {e['scale']} | ~" + f"{t['est_dur']:.1f}s".replace('.', ',') + f" | {e['text']} |")
L.append(f"\nTổng ước tính nhóm A: **~{TOT['groupA']:.1f}s**.".replace('.', ',', 1))
B = [t for t in TL if t.get('group') == 'B'][0]
L += ['\n### Nhóm B: 1 clip quay lại đoạn 4.2 (thay line_025)',
      '| Đoạn | Người nói | Cỡ cảnh DOCX | Lỗi bản hiện có | Ước tính | Nguyên văn |', '|---|---|---|---|---|---|',
      f"| 4.2 | Bách | {D['4.2']['scale']} | line_025: mất \"liệu rất đặc biệt, với màu nâu\", lặp \"đậm\" | ~" + f"{B['est_dur']:.1f}s".replace('.', ',') + f" | {D['4.2']['text']} |",
      '\n### Nhóm C: B-roll và bản đồ minh họa còn thiếu',
      '| # | Đoạn | Cụm kích hoạt (JSON) | Hình JSON yêu cầu | Nguồn hiện có | Đánh giá | **Kết luận** |', '|---|---|---|---|---|---|---|',
      '| C1 | 2.9 (line_016) | "khả năng tích lũy đường; dần được giữ lại và nhân giống" | Chọn cây, cắt hom có mắt mầm, trồng hom | line_009, vd15, line_012 (mía hoang trong rừng) | Không có cảnh chọn cây hay hom giống | **Phải tìm/tạo mới.** Tạm thời để podcast thuần |',
      '| C2 | 3.8 (line_023) | "khai thác, chế biến và lưu giữ vị ngọt tự nhiên ấy" | Thu hoạch, ép mía, lọc, cô đặc nước mía (không chỉ một cảnh máy ép) | vd18 (bẻ mía, ruột mía) | Không thể hiện công đoạn nào. Chỉ khớp được cụm phụ "tìm ra vị ngọt trong thân mía" | **Phải tìm/tạo mới** (4 công đoạn) |',
      '| C3 | 4.2 (nhóm B) | "màu nâu cánh gián óng ánh, vị ngọt đậm đà và hương thơm" | Cận cảnh mật mía thật đang chảy, độ sánh, màu tự nhiên | Không có | – | **Phải tìm/tạo mới** |',
      '| C4 | 4.5 (line_026) | "làm cách nào để tạo ra thứ mật sánh đặc…; bí quyết… lưu giữ qua bao thế hệ" | Làng nghề, lò nấu thủ công, chảo mật sôi, vớt bọt | Không có | – | **Phải tìm/tạo mới** |',
      '| C5 | 3.2 (line_018, line_019) | "mang đến nhiều hòn đảo ở khu vực Thái Bình Dương"; "đưa đến… châu Á lục địa" | Bản đồ tuyến lan tỏa, liền mạch giữa 2 cảnh | line_018 (flycam đảo nhiệt đới, mía trên đồi nhìn ra biển), line_019 (đồng mía hoang ven sông) | Minh họa được địa điểm, **không có bản đồ** | **Bản đồ phải tạo mới.** Đây là đồ họa có chữ và đường, nên chỉ làm khi anh/chị duyệt. Nếu không làm bản đồ, line_018 và line_019 vẫn dùng được |',
      '| C6 | 3.6 (nhóm A) | (đoạn mới) "đa dạng hơn về đặc điểm sinh trưởng… tích lũy đường" | Dẫn chứng sau cận Bách | line_021 (ruộng mía nhiều giống) | Khớp một phần, nhưng line_021 đã dùng ở 3.4 ngay trước | Phụ thuộc clip nhóm A. Có thể tìm thêm |',
      '| C7 | 4.4 (nhóm A) | (đoạn mới) "nguyên liệu gắn liền với nhiều món ăn truyền thống… văn hóa ẩm thực" | Mật mía, món ăn truyền thống | Không có | – | **Phải tìm/tạo mới** |',
      '\n**Cảnh dẫn chứng đã đủ nguồn hiện tại:** 2.1 (line_009), 2.3 (vd13 + vd14 = video.mp4; lab thay cho "đồ họa nghiên cứu": khớp một phần), 2.5 (vd15), 2.7 (vd17 + vd18), 3.4 (line_021: các giống mía; không có hình hoa/phấn hoa).\n',
      '## 10. Còn chưa xác định',
      '1. Bản chất các tiếng ngắn không lời sau câu (line_001 13,1s; line_007 10,5s; line_026 13,0s; line_025 13,75s): nằm ngoài OUT nên không ảnh hưởng.',
      '2. Thời lượng nhóm A và B: chỉ là ước tính.',
      '3. Hai điểm nối vd1→vd2, vd3→vd4: chưa kiểm tra bằng bản dựng thử (không được dựng).\n',
      '## 11. Cần anh/chị quyết định', '1. Nhóm A, B, C: duyệt danh sách và cách tạo bổ sung.', '2. line_019: giữ nguyên / PA1 / PA2.', '3. 3.8 lặp "và lưu giữ", 5.2 lặp "nhấn, nhấn": giữ nguyên / cắt / quay lại.',
      '4. 2.7: duyệt đè hình vd18.', '5. Logo lấp lánh góc dưới phải: giữ nguyên (mặc định) / xử lý.', '6. Cỡ cảnh 5 cảnh có lựa chọn (file 04).',
      '7. 2.6 line_013 thiếu chữ "ấy" ("thân cây ấy", 2 ASR; vd16 cũng thiếu): giữ nguyên / quay lại. Mặc định trong bảng: giữ nguyên, chưa quyết định.',
      '\n_Đã chốt (không còn chờ): 4.5 = "ấy" (người dùng xác minh bằng tai); vd14 = video.mp4._']
open(f'{R}/docs/07_bao_cao_tong_hop_49_clip.md', 'w').write('\n'.join(L) + '\n')

# ---- inventory.json
inv = json.load(open(f'{R}/docs/inventory.json'))
inv = [x for x in inv if x['file'] != 'video.mp4']
byf = {x['file']: x for x in inv}
for c in clips:
    f = f'{c}.mp4'; x = byf.get(f)
    if x is None: x = dict(file=f, json_scene=None, expected=''); inv.append(x); byf[f] = x
    st, note = status(c); u = used.get(c)
    x.update(status='DA_NHAN_DA_KIEM_TRA', batch=BATCH[c], ok=True, sha256=SHA[f], duration=ON[c]['dur'], resolution='1920x1080', fps=24,
             audio='AAC 48kHz', content=VN[c], docx_entry=ENTRY[c], category=CAT.get(c, ''), main_status=st, notes=note,
             speech_onset=ON[c]['onset'], speech_offset=ON[c]['offset'],
             proposed_in=u['src_in'] if u else None, proposed_out=u['src_out'] if u else None)
    x.pop('use', None)
byf['vd14.mp4'].update(alias='video.mp4', expected='video.mp4 theo brief = vd14.mp4 (1 file duy nhất)',
                       upload_name='3a18573d-vd14.mp4')
json.dump(inv, open(f'{R}/docs/inventory.json', 'w'), ensure_ascii=False, indent=1)
assert len(inv) == 49

# ---- 02
T = ['# BẢNG THEO DÕI TIẾP NHẬN VIDEO NGUỒN',
     'Quy định: tối đa 5 clip/đợt · không nén ZIP · không yêu cầu tải lại clip đã nhận thành công.',
     'Clip gốc được sao chép nguyên vẹn vào `source_clips/`. Dữ liệu chi tiết: `inventory.json`. Đánh giá đầy đủ: `07_bao_cao_tong_hop_49_clip.md`.\n',
     '**Tiến độ: 49/49 clip đã nhận và đã kiểm tra** = 30 line + 19 vd. **vd14.mp4 chính là video.mp4** (1 file duy nhất), không còn file nào thiếu.\n',
     '**Trạng thái chính: ' + ' · '.join(f'{k} {cnt.get(k, 0)}' for k in ['DÙNG', 'DỰ PHÒNG', 'LOẠI', 'CẦN THAY THẾ']) + ' = 49**\n',
     '| Clip | Đợt | Kỹ thuật | Nội dung thực tế | Khớp đoạn DOCX | Trạng thái chính |', '|---|---|---|---|---|---|']
for c in clips:
    T.append(f"| {DISP(c)} | {BATCH[c]} | ✅ 1080p24, {f2(ON[c]['dur'])}s | {VN[c]} | {ENTRY[c]} | {status(c)[0]} |")
T += ['\n## Nhật ký các đợt', '| Đợt | Clip nhận | Đạt kỹ thuật | Lỗi phát hiện | Lũy kế |', '|---|---|---|---|---|']
LOG = {1: ('line_001–005', 'line_001, 002 thiếu chữ'), 2: ('line_006–010', '–'), 3: ('line_011–015', 'line_011 chồng mờ, nghi phát âm sai; line_012 viền đen'),
       4: ('line_016–020', 'line_019 viền đen'), 5: ('line_021–025', 'line_023 lặp cụm; line_025 mất chữ'), 6: ('line_026–030', 'line_029 lặp chữ (line_026 "ấy": đã xác minh đúng DOCX)'),
       7: ('vd1–vd5', '–'), 8: ('vd6–vd10', '–'), 9: ('vd11–vd15 (vd14 = video.mp4)', 'vd12 người nghe mở miệng cuối clip'), 10: ('vd16–vd19', '–')}
acc = 0
for b in range(1, 11):
    n = sum(1 for c in clips if BATCH[c] == b); acc += n
    T.append(f'| {b} | {LOG[b][0]} | {n}/{n} | {LOG[b][1]} | {acc}/49 |')
open(f'{R}/docs/02_theo_doi_tiep_nhan_49_video.md', 'w').write('\n'.join(T) + '\n')
print(cnt)
