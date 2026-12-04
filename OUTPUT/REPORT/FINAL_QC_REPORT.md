# BÁO CÁO QC CUỐI: Ngư Quỳnh Foods Podcast, Tập 1
**"Hành trình nguồn gốc và sự phát triển của cây mía"**
Ngày: 04/12/2026 · File: `OUTPUT/FINAL/NGU_QUYNH_FOODS_PODCAST_FINAL.mp4`

---

## 0. Kết luận ngắn

| Hạng mục | Kết quả |
|---|---|
| Kỹ thuật (định dạng, giải mã, độ dài) | **ĐẠT**, có số liệu ở mục 4 |
| Hình (đen, đứng hình, viền đen, điểm cắt) | **ĐẠT** |
| Tiếng (độ to, đỉnh, méo, khoảng lặng, đồng bộ) | **ĐẠT** |
| Lời thoại so với DOCX (29 đoạn có trong bản dựng) | **ĐẠT**: 26 đoạn khớp 100%; 3 chỗ lệch giải thích ở mục 4.3, không do khâu dựng |
| **Đủ kịch bản 36 đoạn** | **CHƯA ĐẠT**: thiếu 7 đoạn nhóm A, câu 2 của 4.2 (nhóm B) và 6 cảnh B-roll (C1–C4, C6, C7). Lý do ở mục 6 |

Video là một file liền mạch, xem được từ đầu đến cuối, nhưng **chưa phải bản hoàn chỉnh theo kịch bản**. Khi có 8 clip thoại và 6 B-roll còn thiếu, chỉ cần chèn vào dự án và chạy lại một lệnh (mục 7).

---

## 1. Thông số file cuối

| Thông số | Giá trị |
|---|---|
| Độ dài | 269,708 s (4:29,7) = 6.473 khung |
| Hình | H.264 High, 1920×1080, 24 fps, yuv420p, CRF 16 |
| Tiếng | AAC 48 kHz stereo, ~197 kb/s |
| Dung lượng | ~216 MB |
| Phát trực tuyến | +faststart (moov ở đầu file) |

---

## 2. Phân loại 49 clip nguồn (vd14.mp4 = video.mp4, tính là **1** file)

**DÙNG (32 clip):**
- vd1, vd2, vd3, vd4, vd8, vd10, vd11, vd13, vd14, vd15, vd17, vd18 (chỉ dùng hình, chồng lên vd17/vd19), vd19
- line_003, line_004, line_006, line_009, line_010, line_013, line_016–line_030

**DỰ PHÒNG (14 clip)**, theo `docs/06` mục B, có bản tốt hơn cùng lời:
- vd5, vd6, vd7, vd9, vd12, vd16
- line_005, line_007, line_008, line_012, line_014, line_015

**LOẠI (3 clip, không dùng lại):** line_001, line_002, line_011

**CẦN THAY THẾ (dùng có điều kiện):**
- line_025 (4.2): chỉ dùng câu 1, câu 2 sai lời.
- line_019 (3.2): chỉ dùng tiếng, hình thay bằng bản đồ C5.
- line_018 (3.2): chỉ dùng tiếng, đã cắt chữ "dần" lặp.

---

## 3. Các lỗi đã xử lý

| # | Vị trí (timeline) | Lỗi | Cách xử lý | Kiểm tra lại |
|---|---|---|---|---|
| 1 | 0:06,4 vd1→vd2; 0:22,1 vd3→vd4 | Nhảy hình: hai clip cùng góc máy nối nhau | vd2 và vd4 phóng 1,15× (punch-in, giữ đầu và logo trong khung); các cặp cùng góc máy khác cũng xen kẽ 1×/1,15× | Ảnh cắt 01–04: đổi cỡ cảnh rõ, không nhảy |
| 2 | 2:49,4–2:55,1 line_019 | Viền đen (letterbox) 0–2,58 s | Hình thay bằng **C5: bản đồ động** New Guinea → đảo Thái Bình Dương, Đông Nam Á hải đảo → châu Á lục địa, khớp mốc lời. Tiếng giữ nguyên | cropdetect: 0 khung có viền đen trên cả bài |
| 3 | Bản đồ C5 | Borneo (Malaysia) bị tô là "Châu Á lục địa" (sai địa lý) | Bỏ Malaysia khỏi vùng tô; dựng lại bản đồ | Đã xem khung cuối của bản đồ |
| 4 | 3:24,6 line_023 (3.8) | Lặp "và lưu giữ" | Cắt 8,54–9,29 s nguồn (đúng ranh giới âm /v/ theo đường bao năng lượng 10 ms), phần sau phóng 1,15× để che chỗ nối | ASR: "chế biến và lưu giữ vị ngọt", 3.8 khớp 100% |
| 5 | 4:11,8 line_029 (5.2) | Lặp "nhấn" | Cắt 8,50–9,00 s nguồn, phần sau phóng 1,15× | ASR: "đăng ký kênh, nhấn thích", khớp 100% |
| 6 | 2:43,7 line_018 (3.2) | **Mới phát hiện**: lặp "dần" ("mía dần dần được"). Bảng đối chiếu cũ ghi nhầm "dần dần" là lời DOCX nên bỏ sót. DOCX: "dần được" | Cắt chữ "dần" thứ nhất (2,75–3,00 s nguồn). Đoạn này nằm dưới hình phòng thu chạy liền nên không thấy chỗ nối | ASR: 3.2 khớp 100% |
| 7 | 3:42,1 line_025 (4.2) | Câu 2 sai lời so với DOCX | Chỉ dùng câu 1 (OUT 6,17 s, trong khoảng lặng 6,02–6,20 s). Câu 2 chờ clip mới (nhóm B) | ASR: câu 1 khớp 100% |
| 8 | 2:16,9–2:21,6 vd17/vd18/vd19 | vd18 cần làm cảnh dẫn chứng, không chiếu riêng | vd18 chồng lên phần cuối vd17 và kéo sang đầu vd19 (J-cut 0,458 s), che đoạn "quay đầu" đầu clip vd19 | Hình liền, không chớp. Thực tế J-cut ngắn hơn kế hoạch (0,5 s) 1 khung; không thấy lỗi |
| 9 | Mọi điểm nối | Clip Veo mở đầu bằng cảnh hai người nhìn camera rồi quay đầu (0–0,4 s) | IN đặt sau động tác quay đầu ở mọi clip mà lời cho phép (xem cột a_in trong `PROJECT/build_edit.py`). Không cắt vào lời | Đã xem 37 cặp ảnh trước/sau điểm cắt |
| 10 | Sau 0:31,6 | **Phát hiện trong QC vòng 1**: tiếng vd4 dài hơn hình 1 khung, làm toàn bộ phần sau lệch 1 khung so với timeline | Giới hạn OUT không vượt độ dài hình nguồn (áp dụng cho mọi clip) | Điểm cắt dò được khớp timeline 0 khung ở cả 32 điểm nối |
| 11 | Toàn bài | Đỉnh tiếng (True Peak) −1,4 dBTP sau khi nén AAC, vượt mục tiêu −1,5 | Hạ trần loudnorm xuống −2,0 dBTP | Đo lại: −1,7 dBTP |
| 12 | Cỡ cảnh 08/11/12/13/15 | Cỡ cảnh khác JSON/DOCX (`docs/04`) | Chọn clip có cỡ cảnh đúng nhất trong 49 clip (vd11 cận thật cho 1.8; vd13 cận Bách cho 2.3; …). Đoạn nào không có cận thật thì dùng punch-in 1,15× | Ảnh tổng quan `qc_data/overview_*.jpg` |

### Giữ nguyên có chủ đích

- **4.5 line_026: "…thơm ngọt ấy?"** Anh/chị đã nghe trực tiếp và xác nhận là "ấy". Giữ nguyên, không sửa tiếng. ASR vẫn nghe thành "đấy" (độ tin cậy thấp, như đã ghi trong `docs/07`).
- **2.6 line_013 thiếu "ấy" ("thân cây ấy").** Không có clip nào khác đúng lời (vd16 cũng thiếu). Ý câu không đổi. Chỉ sửa được bằng clip mới; prompt ở `PROMPTS_CLIP_BO_SUNG.md`.
- **Biểu tượng Gemini/Veo ở góc hình.** Không xóa. Đây là dấu hiệu cho biết nội dung do AI tạo, và yêu cầu ban đầu ghi rõ "Không tự xóa watermark". Thương hiệu Ngư Quỳnh Foods không bị chạm tới.
- **Không thêm lời dẫn, quảng cáo hay chữ trên màn hình.** Nhạc nền là nhạc tự tổng hợp (không dùng mẫu có bản quyền), mức −21 dB, tự giảm khi có giọng nói (sidechain).

---

## 4. Kết quả QC theo vòng

Công cụ: `PROJECT/qc.py`. Dữ liệu thô ở `REPORT/qc_data/qc_result.json`, `asr_final_words.json`, `cuts/`, `overview_*.jpg`.

### Vòng 1: bản dựng đầu, phát hiện lỗi

- Đã xem 37 cặp ảnh điểm cắt và 4 trang tổng quan (1 khung/2 s).
- **Lỗi tìm được:**
  - Bản đồ tô nhầm Borneo (mục 3 #3).
  - Lệch 1 khung sau vd4 (mục 3 #10). Phát hiện khi so điểm dò cảnh với timeline.
- Đã sửa cả hai và dựng lại.

### Vòng 2: bản dựng thứ 2

| Kiểm tra | Kết quả |
|---|---|
| Kỹ thuật | 1920×1080, 24/1, 6.473 khung; lỗi giải mã: không; độ dài lệch kế hoạch 0,000 s |
| Khung đen / đứng hình / viền đen | 0 / 0 / 0 |
| Độ to | −16,0 LUFS, LRA 2,4; **TP −1,4 dBTP (vượt −1,5)** |
| Khoảng lặng > 1 s, méo | 0, 0 mẫu |
| Đồng bộ | 1 giá trị báo −99 ms ở vd1. Do phép đo sai ở t = 0 (cửa sổ tương quan không lùi được trước 0); đã sửa cách đo |
| ASR | Whisper chạy cả bài **bỏ sót** 4.6 cuối, 5.1, 5.2. Nghe lại từng cửa sổ: lời có đủ và đúng. Đã sửa QC sang chạy ASR từng đoạn |

Sửa: TP (mục 3 #11), cách đo đồng bộ, cách chạy ASR. Dựng lại.

### Vòng 3: bản cuối (file bàn giao)

**Kỹ thuật:**
- H.264 High 1920×1080, 24 fps, yuv420p, 6.473 khung, 269,708 s.
- Lỗi giải mã khi đọc lại toàn bộ file: **không**.
- faststart: có. Độ dài khớp timeline: 0,000 s.

**Hình:**
- blackdetect (≥ 0,08 s): **0**. freezedetect (≥ 1,2 s): **0**. cropdetect viền đen: **0**.
- 32 điểm nối dò được khớp timeline ±0,01 khung. 1 điểm không dò được vì cùng góc máy (đúng như mong đợi).
- 37 cặp ảnh trước/sau đã xem: không khung đen, không màn hình chia đôi ngoài ý muốn, không nhảy hình cùng cỡ cảnh.
- Bản đồ C5 hiển thị đúng.

**Tiếng:**

| Đo | Kết quả | Mục tiêu |
|---|---|---|
| Độ to tích hợp | **−16,0 LUFS** | −16 |
| True Peak | **−1,7 dBTP** | ≤ −1,5 |
| LRA | 2,4 LU | ≤ 11 |
| Khoảng lặng > 1 s (−45 dB) | 0 | 0 |
| Mẫu bị méo | 0 | 0 |
| Đồng bộ tiếng–nguồn (29 đoạn) | **tất cả trong 1 khung (±21 ms)** | ±1 khung |

**Lời thoại** (ASR Whisper large-v3 theo từng đoạn, so với DOCX; 4.2 so với câu 1):

| Kết quả | Đoạn |
|---|---|
| Khớp 100% (26) | 1.1–1.8, 2.1, 2.2, 2.5, 2.7–2.10, 3.2, 3.3, 3.4, 3.7, 3.8, 4.1, 4.2 (câu 1), 4.6, 5.1, 5.2, 5.3 |
| 2.3 (0,981) | "nghiên" → ASR nghe "nhiên". Clip gốc vd14 chạy từ giây 0 cũng nghe "nhiên"; lời bắt đầu ở 0,32 s, sau điểm IN 0,10 s, nên bản dựng **không làm mất âm**. Đây là cách phát âm trong clip nguồn hoặc lỗi nghe của ASR |
| 2.6 (0,980) | Thiếu "ấy" có sẵn trong clip nguồn (giữ nguyên, xem mục 3) |
| 4.5 (0,978) | "ấy" → ASR nghe "đấy"; anh/chị đã xác nhận là "ấy" |

Không có đoạn nào bị mất âm tiết do cắt ghép. Các chỗ cắt lặp (3.2, 3.8, 5.2) đều nghe đúng lời DOCX.

---

## 5. Cấu trúc bàn giao

```
OUTPUT/
├─ FINAL/NGU_QUYNH_FOODS_PODCAST_FINAL.mp4      video cuối
├─ PROJECT/
│  ├─ build_edit.py          danh sách dựng (EDL dạng code): IN/OUT, punch-in, cắt lặp, chồng hình, nhạc, loudnorm, xuất
│  ├─ NGU_QUYNH_TAP1.edl     EDL CMX3600 để mở trong NLE (Premiere/Resolve)
│  ├─ timeline_render.json   timeline thực tế: vị trí từng đoạn, gain, phần cắt
│  ├─ make_map_c5.py         dựng bản đồ C5
│  ├─ make_music.py          tổng hợp nhạc nền
│  ├─ qc.py                  QC tự động
│  └─ build.log, qc1–3.log   nhật ký
├─ ASSETS/
│  ├─ processed/c5_map.mp4, processed/segments/   bản đồ và các đoạn đã cắt (trung gian)
│  ├─ music/music_bed.wav    nhạc nền
│  ├─ refs/                  ảnh tham chiếu để tạo clip bổ sung
│  └─ gen_dialogue/, gen_broll/   (trống, chờ clip bổ sung)
└─ REPORT/
   ├─ FINAL_QC_REPORT.md     báo cáo này
   ├─ PROMPTS_CLIP_BO_SUNG.md   prompt tạo 8 clip thoại và 6 B-roll còn thiếu
   └─ qc_data/               số liệu và ảnh QC
```

File gốc (`source_clips/`, file tải lên) **không bị sửa hay xóa**.

---

## 6. Giới hạn: phần chưa làm được và lý do

| Thiếu | Chi tiết | Ảnh hưởng khi xem |
|---|---|---|
| Nhóm A (7 đoạn) | 2.4, 2.11, 3.1, 3.5, 3.6, 4.3, 4.4: không có clip nào trong 49 clip | Hụt ý ở các chỗ: 2.3→2.5 (thiếu câu hỏi 2.4), 2.10→3.2 (thiếu 2.11 và 3.1), 3.4→3.7 (thiếu 3.5, 3.6), 4.2→4.5 (thiếu 4.3, 4.4) |
| Nhóm B | Câu 2 của 4.2 ("Trong đó có một nguyên liệu rất đặc biệt…") | 4.2 dừng sau câu 1 |
| B-roll | C1 (2.9), C2 (3.8), C3 (4.2), C4 (4.5), C6 (3.6), C7 (4.4). C5 đã làm | Các đoạn này hiện dùng hình phòng thu |

**Lý do:**
1. **Công cụ tạo video AI ManyMotions** trả về `billing_required`: phải kích hoạt gói trả phí (thử $1 hoặc $29/tháng). Tôi **không tự đăng ký thanh toán** thay anh/chị.
2. **Canva:** lệnh tải ảnh tham chiếu lên bị hệ thống quyền của phiên chặn. Tôi không tìm cách vượt qua.
3. **Pexels/Pixabay:** bị proxy mạng của phiên chặn (403). Tôi không thêm quyền truy cập các trang này.

---

## 7. Cách hoàn thiện khi có clip bổ sung

1. Tạo clip theo `REPORT/PROMPTS_CLIP_BO_SUNG.md` (Veo, ảnh → video, dùng ảnh trong `ASSETS/refs/`). Hoặc tải B-roll từ Pexels/Pixabay theo mô tả C1–C7.
2. Đặt clip vào `source_clips/` (ví dụ `gen_2_4.mp4`), kiểm tra lời khớp DOCX.
3. Trong `PROJECT/build_edit.py`, thay mỗi dòng `# PENDING …` bằng một dòng `dict(e='2.4', c='gen_2_4', a_in=…, a_out=…)`. Với B-roll chỉ dùng hình, thêm vào `OVERLAYS`.
4. Chạy `python3 build_edit.py`, rồi `python3 qc.py`. Hai lệnh này xuất lại video và chạy lại toàn bộ QC.
