# BÁO CÁO QC – BẢN SỬA TOÀN DIỆN (REVISED)
Ngư Quỳnh Foods Podcast – Tập 1 "Hành trình nguồn gốc và sự phát triển của cây mía"

Dựng trực tiếp bằng công cụ của Claude (ffmpeg/Python), **không dùng ChatCut**, theo yêu cầu.

## 1. Bàn giao
| File | Nội dung |
|---|---|
| `FINAL/NGU_QUYNH_PODCAST_REVISED.mp4` | Bản sửa. 1920×1080, 24 fps, H.264 High, AAC 48000 Hz stereo. Dài 4:28.75 (6450 khung), 227.0 MB |
| `FINAL/NGU_QUYNH_FOODS_PODCAST_FINAL.mp4` | Bản cũ, **giữ nguyên, không ghi đè** |
| `PROJECT/build_revised.py` | File dự án dựng (danh sách cắt + khung hình từng clip + hòa tan + mix). Chạy lại: `python3 build_revised.py` |
| `PROJECT/timeline_revised.json` | Timeline chi tiết: từng đoạn, mốc vào/ra, cỡ cảnh, hệ số và toạ độ crop |
| `PROJECT/NGU_QUYNH_PODCAST_REVISED.edl` | EDL CMX3600 để mở trong phần mềm dựng (Premiere/Resolve) |
| `REPORT/REVISED_QC_REPORT.md` | Báo cáo này |
| `REPORT/DANH_SACH_CAN_GHI_LAI.md` | Danh sách lời thoại cần ghi lại / tạo lại |
| `REPORT/qc_data_rev/` | Dữ liệu đo: khuôn mặt, điểm cắt, chênh lệch khung, ASR, ảnh xem duyệt |

## 2. Các lỗi đã sửa so với bản cũ
| # | Lỗi ở bản cũ | Đã sửa trong bản REVISED |
|---|---|---|
| 1 | Hai cỡ cảnh rộng khác nhau (rộng xa: vd1–vd4, line_003, line_004, vd10; rộng gần: các clip còn lại) | Crop tĩnh riêng từng clip rộng xa (hệ số 1,17–1,21) theo vị trí & cỡ mặt đo trên chính clip đó → mọi cảnh rộng cùng cỡ, cùng vị trí 2 người |
| 2 | Có trung cảnh (line_013/022/024/026 của Lan, line_025/028/030 của Bách) | Chuyển thành cận cảnh bằng crop tĩnh (Lan 1,79–1,85×, Bách 1,39–1,40×), cỡ mặt bằng cận thật (vd11, vd13, vd19) |
| 3 | Punch-in giả 1,15× (vd2, vd4, line_004, line_006, line_017; sau chỗ cắt trong 3.8 và 5.2) | Bỏ hoàn toàn. Không còn zoom động / zoom giả |
| 4 | Nối cùng góc cùng người nói (vd1→vd2, vd3→vd4, chỗ cắt lặp trong 3.8, 5.2) che bằng punch-in | Hòa tan ngắn 6 khung (0,25 s), chỉ ở 4 chỗ này; mọi chỗ khác cắt thẳng |
| 5 | 2.7 (vd17): 5 khung đầu là lỗi nhảy hình có sẵn trong clip nguồn (nhảy ở 1,158 s) – lộ ngay sau điểm cắt | Điểm vào dời sang 1,167 s (khung 28), trước tiếng nói (1,25 s) nên không mất chữ |
| 6 | 1.6→1.7: cuối line_006 có 0,9 s lặng + tiếng nhiễu/thở trước lượt Bách | Cắt tại 9,125 s (lời Lan hết 8,85 s); 1.7 lùi điểm vào 0,13 s để giữ trọn hơi đầu câu |

## 3. QC vòng 1 – Khung hình (đo trên file xuất)
Nhận diện khuôn mặt tại 3 thời điểm mỗi đoạn trên file REVISED. **27/27 đoạn thoại đúng loại cảnh; không có trung cảnh.**

- Cảnh rộng (16 đoạn): cỡ mặt 190–218 px (chênh 15%), cả 2 người, bàn, 2 micro và phông nền đều trong khung.
- Cảnh cận (11 đoạn): cỡ mặt 447–510 px. Cao nhất là vd17 (cận gốc, không thể thu nhỏ mà không làm méo/viền đen); các cận còn lại 447–476 px.
- Tỷ lệ 16:9 giữ nguyên; crop đúng 16:9 rồi phóng lanczos; không viền đen (cropdetect: 0 đoạn).
- Crop sâu (≥1,3×) có làm nét rất nhẹ (unsharp 0,45) để gần với độ nét cận thật; không tăng nét các clip khác.

| Thời điểm | DOCX | Người nói | Clip | Cảnh | Hệ số crop | Cỡ mặt đo |
|---|---|---|---|---|---|---|
| 0:00.00 | 1.1 | Bách | vd1 | Rộng (2 người) | 1.20 | 199 |
| 0:06.38 | 1.1 | Bách | vd2 | Rộng (2 người) | 1.20 | 190 |
| 0:15.54 | 1.2 | Lan | vd3 | Rộng (2 người) | 1.21 | 200 |
| 0:22.12 | 1.2 | Lan | vd4 | Rộng (2 người) | 1.20 | 200 |
| 0:31.58 | 1.3 | Bách | line_003 | Rộng (2 người) | 1.20 | 195 |
| 0:46.08 | 1.4 | Lan | line_004 | Rộng (2 người) | 1.20 | 204 |
| 0:53.96 | 1.5 | Bách | vd8 | Rộng (2 người) | 1.00 | 208 |
| 1:03.79 | 1.6 | Lan | line_006 | Rộng (2 người) | 1.00 | 212 |
| 1:11.88 | 1.7 | Bách | vd10 | Rộng (2 người) | 1.17 | 194 |
| 1:21.62 | 1.8 | Lan | vd11 | Cận Lan | 1.03 | 455 |
| 1:27.75 | 2.1 | Bách | line_009 | B-roll (giọng đọc) | 1.00 | – |
| 1:36.67 | 2.2 | Lan | line_010 | Rộng (2 người) | 1.00 | 206 |
| 1:40.71 | 2.3 | Bách | vd13 | Cận Bách | 1.05 | 447 |
| 1:45.21 | 2.3 | Bách | vd14 | B-roll (giọng đọc) | 1.00 | – |
| 1:55.04 | 2.5 | Bách | vd15 | B-roll (giọng đọc) | 1.00 | – |
| 2:05.04 | 2.6 | Lan | line_013 | Cận Lan | 1.81 | 460 |
| 2:11.50 | 2.7 | Bách | vd17 | Cận Bách | 1.00 | 510 |
| 2:20.21 | 2.8 | Lan | vd19 | Cận Lan | 1.05 | 457 |
| 2:25.33 | 2.9 | Bách | line_016 | Rộng (2 người) | 1.00 | 213 |
| 2:34.38 | 2.10 | Lan | line_017 | Rộng (2 người) | 1.00 | 212 |
| 2:42.71 | 3.2 | Bách | line_018 | B-roll (giọng đọc) | 1.00 | – |
| 2:48.42 | 3.2 | Bách | line_019 | B-roll (giọng đọc) | 1.00 | – |
| 2:54.12 | 3.3 | Lan | line_020 | Rộng (2 người) | 1.00 | 218 |
| 2:59.42 | 3.4 | Bách | line_021 | B-roll (giọng đọc) | 1.00 | – |
| 3:12.62 | 3.7 | Lan | line_022 | Cận Lan | 1.85 | 462 |
| 3:23.67 | 3.8 | Bách | line_023 | Rộng (2 người) | 1.00 | 205 |
| 3:34.04 | 4.1 | Lan | line_024 | Cận Lan | 1.79 | 460 |
| 3:41.12 | 4.2 | Bách | line_025 | Cận Bách | 1.40 | 458 |
| 3:47.00 | 4.5 | Lan | line_026 | Cận Lan | 1.82 | 457 |
| 3:59.54 | 4.6 | Bách | line_027 | Rộng (2 người) | 1.00 | 208 |
| 4:04.96 | 5.1 | Bách | line_028 | Cận Bách | 1.39 | 456 |
| 4:10.88 | 5.2 | Bách | line_029 | Rộng (2 người) | 1.00 | 214 |
| 4:22.75 | 5.3 | Bách | line_030 | Cận Bách | 1.39 | 458 |

## 4. QC vòng 2 – Lời thoại
**Đúng người nói:** 27/27 đoạn thoại – người có miệng cử động mạnh nhất trên hình trùng người nói trong DOCX; cận cảnh luôn là người đang nói.

**Đồng bộ tiếng–hình do dựng:** tương quan chéo tiếng file xuất với tiếng nguồn từng đoạn: tất cả lệch < 1 khung. Hình và tiếng mỗi đoạn được cắt cùng mốc khung; số khung hình = số khung tiếng ở cả 33 đoạn.
Khẩu hình đo trên clip nguồn lệch 1–4 khung (tiếng sớm hơn hình chút ít) – đây là đặc điểm của clip AI gốc, bản dựng không làm tăng.

**Nội dung so với DOCX** (Whisper large-v3 nghe từng đoạn trên file xuất): 26/29 mục khớp 100%.

| Mục | Điểm | Kết quả |
|---|---|---|
| 2.3 | 0.981 | ASR nghe "nghiên" thành "nhiên". Clip gốc vd14 nghe từ giây 0 cũng vậy; lời bắt đầu 0,32 s, sau điểm vào 0,10 s → không mất âm do cắt |
| 2.6 | 0.980 | Thiếu "ấy" ("thân cây ấy") – có sẵn trong clip nguồn line_013 (vd16 cũng thiếu). Không sửa được bằng dựng → danh sách ghi lại |
| 3.2 | 1.000 | Đã bỏ chữ "dần" lặp (nằm dưới B-roll, không thấy chỗ nối); nghe đúng "dần được" |
| 3.8 | 1.000 | Đã bỏ "và lưu giữ" lặp; nghe đúng "chế biến và lưu giữ vị ngọt"; chỗ nối hòa tan 6 khung, không punch-in |
| 4.2 | 1.000 | Chỉ có câu 1 (câu 2 trong line_025 sai lời) → câu 2 trong danh sách ghi lại |
| 4.5 | 0.978 | **Giữ nguyên "ấy"** như anh/chị đã xác nhận. ASR nghe thành "đấy" (độ tin cậy thấp) – không sửa tiếng |
| 5.2 | 1.000 | Đã bỏ "nhấn" lặp; nghe đúng "đăng ký kênh, nhấn thích"; chỗ nối hòa tan 6 khung |

Các mục còn lại (1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 2.1, 2.2, 2.5, 2.7, 2.8, 2.9, 2.10, 3.3, 3.4, 3.7, 4.1, 4.6, 5.1, 5.3) khớp 100%. Không đảo thứ tự câu, không thêm/bớt lời, không kéo giãn hay lặp tiếng.

**Đầu/cuối câu và khoảng nghỉ** (đo năng lượng tiếng, ngưỡng −38 dB):
- Khoảng nghỉ giữa hai lượt lời ở các điểm cắt: 0.08–0.68 s; không còn khoảng lặng > 1 s (silencedetect: 0).
- Chỗ sát nhất: vd4→line_003 0.08 s. Clip nguồn hết tiếng ở khung cuối và clip sau bắt đầu nói từ khung đầu, không còn tay nắm để nới; nghe như hai người tiếp lời nhanh, không mất âm.
- Không có cận cảnh nào xuất hiện sớm bất thường: tiếng nói bắt đầu trong vòng ≤ 0,25 s sau mỗi điểm cắt sang người nói (riêng mở đầu vd1: 0,65 s, là phần mở bài).

## 5. QC vòng 3 – Chuyển cảnh
- 37 điểm chuyển (gồm B-roll vào/ra). Kiểm tra khung trước/sau từng điểm (`qc_data_rev/cuts_sheet.jpg`, `cuts/*.png`).
- Quét chênh lệch từng khung toàn bài: **không có khung lóe, không có khung thừa của cảnh trước/sau**, không có bước nhảy hình ngoài các điểm cắt dự kiến trong cảnh thoại.
- Các thay đổi đột ngột còn lại đều nằm *bên trong* clip B-roll AI (clip nhiều cảnh): line_009 1:32, vd18 2:18, line_018 2:46, line_021 3:06 – là chuyển cảnh có sẵn của B-roll, không đè lời quan trọng.
- 4 chỗ hòa tan 6 khung (`qc_data_rev/dissolves.jpg`): vd1→vd2, vd3→vd4, trong 3.8 và 5.2. vd3→vd4 thấy bóng mờ đầu Bách ~2 khung (bình thường với hòa tan, hai người gần như cùng vị trí).
- B-roll: vd18 (tay chặt mía) đè cuối 2.7 và kéo 0,5 s sang đầu 2.8; tiếng không đổi, quay về cận Lan đúng khi Lan đang nói. Bản đồ C5 thay hình line_019. Sau mọi B-roll đều quay về đúng cảnh rộng/cận của người nói.

## 6. QC vòng 4 – Xem toàn bài & kỹ thuật
- Xem duyệt toàn bài theo dòng thời gian, 1 khung/giây (270 khung, `qc_data_rev/watch_*.jpg`), cộng các bảng điểm cắt và hòa tan ở trên.
- **Giới hạn cần nói rõ:** tôi không xem/nghe được như người ở tốc độ thực; vòng "xem toàn bài" là duyệt khung dày + quét tự động từng khung (hình) + ASR từng đoạn và đo năng lượng (tiếng). Đề nghị anh/chị xem lại một lượt ở tốc độ bình thường, đặc biệt đoạn mở đầu 0:00–1:21.
- Kỹ thuật: lỗi giải mã: none; khung đen: 0; đứng hình: 0; viền đen: 0; mẫu tiếng bị vỡ: 0; faststart: có.
- Âm lượng: -16.0 LUFS, đỉnh -1.8 dBTP, LRA 2.4 LU. Nhạc nền tự giảm khi có lời (ducking) như bản cũ.
- Nhận diện: khuôn mặt, trang phục, logo, bao bì giữ nguyên (chỉ crop tĩnh, không chỉnh màu, không chèn chữ, phụ đề hay watermark).

## 7. Điểm còn tồn tại (không sửa được bằng dựng)
1. **Mở đầu 0:00–1:21 (1.1–1.7) toàn cảnh rộng.** Các clip nguồn của 7 lượt này chỉ có cảnh rộng; crop thành cận phải phóng 2,2–2,8× → mờ, trái yêu cầu chất lượng. Nhịp đoạn này vẫn đổi theo lượt lời nhưng ít biến hoá. Cần clip cận mới để xen (xem danh sách).
2. **Người nghe mấp máy môi** trong một số cảnh rộng (vd1, line_003, line_016, line_023: độ cử động miệng người nghe bằng 50–67% người nói). Do clip AI gốc; không có cận để thay.
3. **2.6 thiếu "ấy"**, **4.2 thiếu câu 2**, và 7 mục nhóm A chưa có clip: xem `DANH_SACH_CAN_GHI_LAI.md`.
4. 6 cảnh B-roll C1–C4, C6, C7 vẫn chưa có (dùng hình phòng thu); prompt ở `PROMPTS_CLIP_BO_SUNG.md`.
