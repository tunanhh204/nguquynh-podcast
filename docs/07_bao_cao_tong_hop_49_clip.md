# BÁO CÁO TỔNG HỢP KIỂM TRA 49/49 CLIP (bản rà soát lần 2)

Trạng thái: **ĐÃ KIỂM TRA ĐỦ 49/49 CLIP.** Chưa dựng, chưa cắt, chưa xuất. Không clip gốc nào bị xóa hoặc sửa. Bản sao làm việc nằm ở `source_clips/`, khớp từng byte với file tải lên (SHA-256 trong `work/sha256_sources.txt`).

## 0. Những điểm đã sửa so với bản trước
| # | Bản trước | Bản này |
|---|---|---|
| 1 | "Chưa nhận video.mp4", hỏi anh/chị có gửi lại không | **vd14.mp4 chính là video.mp4** (anh/chị đã xác nhận). Đã kiểm tra: chỉ có 1 file, không có bản cũ hay bản trùng (mục 1) |
| 2 | Gộp 7 đoạn thiếu, 4.2 và B-roll vào một danh sách "8 clip cần bổ sung" | Tách **Nhóm A** (7 clip thoại) / **Nhóm B** (quay lại 4.2) / **Nhóm C** (B-roll và bản đồ) (mục 9) |
| 3 | 4.5: "ấy" nghe thành "đấy" (cả 2 ASR), đề xuất chấp nhận | **Đã chốt "ấy" = DOCX.** Người dùng đã nghe trực tiếp file WAV và xác nhận. Không sửa âm thanh, không quay lại. Lịch sử ASR và âm học giữ ở mục 3 |
| 4 | 3.8: đề xuất che điểm cắt lặp bằng vd18 | **Rút lại.** vd18 không thể hiện khai thác, ép, lọc, cô đặc. 3.8 chưa có B-roll phù hợp (mục 5) |
| 5 | line_019 PA1: "cắt khung 1920×864" | **Sai, đã sửa:** phải cắt 1536×864 rồi phóng lên 1920×1080 (giữ tỉ lệ 16:9). Có ảnh so sánh trước/sau (mục 6) |
| 6 | Nhiều trạng thái ghép ("DÙNG – CẦN CẮT LẶP"…) | **4 trạng thái chính**, tổng = 49. Vấn đề phụ ghi ở cột ghi chú (mục 8) |
| 7 | 7 đoạn thiếu ước tính 55–65s; timeline áp sẵn phương án cắt lặp và che B-roll | Ước tính lại theo tốc độ nói thực đo: **~45,6s**. Timeline giữ nguyên nguồn, **không áp dụng quyết định nào** chưa duyệt |

## 1. vd14.mp4 = video.mp4
| Kiểm tra | Kết quả |
|---|---|
| Tên file đang lưu | `source_clips/vd14.mp4`. Bản tải lên gốc: `3a18573d-vd14.mp4` (đợt 9) |
| File tên video.mp4 | **Không có**, cả trong thư mục tải lên lẫn source_clips. Chỉ có **một** file duy nhất cho vị trí này nên không thể dùng nhầm bản cũ và bản thay thế |
| SHA-256 | `2461d311315dff5822f7c1b943c236af4ac206011bb9ef9e032e294ce73a4d21`, trùng khớp giữa bản tải lên và bản sao. Không trùng hash với clip nào khác trong 49 clip |
| Kỹ thuật | 1920×1080, 24 fps, H.264, AAC 48 kHz, 10,03s, 8.561.251 byte. Giải mã không lỗi |
| Hình ảnh | B-roll phòng thí nghiệm: tay đeo găng xanh cắt mẫu lá mía vào ống nghiệm, giá ống mẫu. Không có người dẫn |
| Âm thanh | Giọng Bách đọc câu 2 của đoạn 2.3: "Nghiên cứu này phân tích dữ liệu di truyền của 390 mẫu mía… khoảng 8.000 năm trước" (2 ASR khớp 100%, đọc đúng "di truyền") |
| Có phải bản sao của clip khác? | Không. Câu này cũng có trong nửa sau line_011, nhưng đường bao âm thanh tương quan chỉ 0,27 (bản sao sẽ gần 1,0); thời lượng 9,52s so với 8,66s; hình khác hoàn toàn → **hai bản thu khác nhau**. line_011 là bản cũ (LOẠI), vd14 = video.mp4 là bản thay thế (DÙNG) |
| Ghi trong tài liệu | Giữ tên file thật `vd14.mp4`, ghi kèm "(= video.mp4)" ở mọi bảng. Tổng 49 = 30 line + 19 vd |

## 2. Mức độ chắc chắn của kết luận
| Mức | Nghĩa |
|---|---|
| **Đã kiểm chứng** | 2 lượt ASR độc lập (medium + large-v3) thống nhất, cộng ít nhất 1 bằng chứng khác (mốc thời gian từng từ, năng lượng, cao độ, phổ âm, khung hình) |
| **Phân tích âm học** | Đo đặc trưng vật lý của âm thanh (phổ, rung dây thanh, cao độ) và so với mẫu chuẩn cùng giọng. Đây là bằng chứng khách quan nhưng **không phải nghe bằng tai** |
| **Suy đoán ASR** | Chỉ 1 model thấy, hoặc chỉ dựa trên điểm ASR |
| **Chưa kết luận** | Bằng chứng chưa đủ hoặc trái chiều. Cần anh/chị nghe trực tiếp |

> Tôi không nghe được bằng tai người. Mọi đoạn cần nghe đều được cắt sẵn thành file WAV để anh/chị nghe trực tiếp (đường dẫn ghi ở từng mục).

## 3. Đoạn 4.5: "thơm ngọt **ấy**" (line_026, khoảng 6,4–6,9s) – ĐÃ CHỐT
**KẾT LUẬN CUỐI CÙNG: "…để tạo ra thứ mật sánh đặc, thơm ngọt **ấy**?" – đúng nguyên văn DOCX.** Người dùng đã **nghe trực tiếp** file WAV đối chứng và xác nhận là "ấy" (04/12/2026). Không sửa âm thanh, không quay lại đoạn 4.5. line_026 dùng nguyên trạng.

### Lịch sử kiểm tra (giữ nguyên để tham chiếu)
DOCX: "…để tạo ra thứ mật sánh đặc, thơm ngọt **ấy**?"

| Nguồn bằng chứng | Loại | Kết quả |
|---|---|---|
| ASR medium | Suy đoán ASR | "đấy", **độ tin cậy 0,21** (rất thấp; các từ khác 0,9–1,0) |
| ASR large-v3 | Suy đoán ASR | "đấy", **độ tin cậy 0,68** (thấp; "đấy" ở "thật đấy" cùng clip đạt 0,99) |
| Rung dây thanh trong khoảng khép giữa "ngọt" và từ đích | Phân tích âm học | Từ đích: khép 60 ms, **rung 0%, năng lượng dưới 500 Hz 17%** |
| Mẫu chuẩn "đấy" cùng giọng Lan, cùng ngữ cảnh sau phụ âm "t": "thật đấy" (4.5) | Phân tích âm học | khép 70 ms, rung 67%, năng lượng dưới 500 Hz **90%** |
| Mẫu chuẩn "đấy" cùng giọng Lan, cùng ngữ cảnh sau phụ âm "t": "nhất đấy" (1.4) | Phân tích âm học | khép 55 ms, rung 82%, năng lượng dưới 500 Hz **82%** |
| Mẫu chuẩn "đấy" cùng giọng Lan, cùng ngữ cảnh sau phụ âm "t": "nhất đấy" (vd7) | Phân tích âm học | khép 70 ms, rung 27%, năng lượng dưới 500 Hz **88%** |
| Ảnh phổ (`work/verify/ay_day/so_sanh_pho.png`) | Phân tích âm học | 3/3 mẫu "đấy" có vạch rung dây thanh liên tục qua khoảng khép (đặc trưng của "đ" hữu thanh). Ở từ đích vạch này **đứt hẳn** |
| Diễn giải | | "đ" tiếng Việt là phụ âm tắc hữu thanh, dây thanh rung ngay cả khi khép miệng. Khoảng khép **không rung** ở từ đích giống "t" cuối của "ngọt" nối với một nguyên âm (tức "ấy") hơn là "đ" |
| Giới hạn | | Không có mẫu "ấy" của Lan đứng sau phụ âm tắc để đối chứng trực tiếp. Giọng tổng hợp AI có thể phát âm "đ" không chuẩn. Mốc từ của ASR lệch khoảng ±0,1s |
| **Xác minh bằng tai người dùng** | **Nghe trực tiếp (quyết định cuối)** | **"ấy"**: khớp DOCX. Đây là căn cứ chốt |

**Đánh giá lại các phương pháp:** ASR (2 model) nghe nhầm thành "đấy", đúng với độ tin cậy thấp đã ghi nhận. Phân tích âm học nghiêng về "ấy" và **khớp** với kết quả nghe trực tiếp. Bài học cho các bước sau: với từ chỉ khác phụ âm đầu ở cuối câu, kết quả ASR có độ tin cậy dưới 0,7 không được coi là lỗi lời khi chưa có xác minh khác.

## 4. line_027 (đoạn 4.6): "chương tiếp theo" (đã kiểm chứng)
| Bằng chứng | Loại | Kết quả |
|---|---|---|
| ASR medium | Suy đoán ASR | "trường", độ tin cậy 0,70 |
| ASR large-v3 | Suy đoán ASR | **"chương"** |
| Cao độ âm tiết (Praat) | Phân tích âm học | Phẳng (+0,5 nửa cung) = thanh ngang, đúng "chương". Đối chứng thanh huyền "chờ" cùng giọng: −3,6 nửa cung |
| Đối chứng line_028 | ASR | "chương tiếp theo" (cả 2 model nghe đúng) |
| File nghe | | `work/verify/line_027_3.40-5.00_chuong_truong.wav` |

**Kết luận: "chương", khớp DOCX** (2 bằng chứng độc lập cùng chiều: large-v3 và thanh điệu).

## 5. Đoạn 3.8: kiểm tra lại phương án B-roll vd18
| Phần hình vd18 | Thể hiện gì | Khớp lời nào |
|---|---|---|
| 0,0–1,9s | Hai tay bẻ khúc mía (tiếng "rắc" ở 1,05–1,84s) | 2.7 "phát hiện" (đã dùng) |
| 1,9–8,0s | Cận mặt cắt ruột mía trắng, cầm trên tay, nền ruộng mía | 2.7 "phần ruột ngọt hơn" (đã dùng 0–4,30s). Ở 3.8 chỉ khớp được cụm "**tìm ra vị ngọt trong thân mía**" (line_023 nguồn ~3,9–5,0s) |

Cụm kích hoạt của 3.8 theo JSON: "**khai thác, chế biến và lưu giữ vị ngọt tự nhiên ấy**" (line_023 nguồn ~7,1–11,0s). JSON yêu cầu: thu hoạch, ép mía, lọc và cô đặc nước mía, không chỉ một cảnh máy ép. **vd18 không thể hiện công đoạn nào trong số này.**
- **Kết luận: 3.8 CHƯA CÓ B-roll phù hợp** → nhóm C2. Rút lại đề xuất trước đây (dùng vd18 che điểm cắt lặp).
- Có thể (chờ duyệt) dùng 1–1,5s hình ruột mía của vd18 (nguồn 4,30–5,80s) đúng tại "tìm ra vị ngọt trong thân mía". Lưu ý: hình này lặp lại cảnh đã dùng ở 2.7.
- Lỗi lặp "và lưu giữ" (8,42–9,22s) **chưa quyết định**. Nếu muốn cắt mà không lộ jump cut thì cần B-roll nhóm C2 để che.

## 6. line_019: viền đen 0–2,583s, ảnh so sánh trước/sau (chưa áp dụng)
Đo cropdetect: 0–1,92s viền cao 864px (y=108); 1,92–2,58s viền thu dần; từ 2,583s hình đầy 1080px. Lời Bách bắt đầu 0,48s. **Mọi phương án đều giữ nguyên âm thanh từ đầu clip.**

| Phương án | Cách làm | Ảnh xem | Ưu | Nhược |
|---|---|---|---|---|
| Giữ nguyên | Không xử lý | hàng 1 của `line019_so_sanh_3_phuong_an.png` | Nguyên bản | Viền đen 2,6s đầu, mở dần (lộ rõ) |
| **PA1** phóng 1,25 lần | Cắt 1536×864 ở (192,108), phóng lên 1920×1080, áp cho **cả clip** để không có bước nhảy cỡ cảnh | hàng 2; độ nét: `line019_PA1_do_net_100.png` | Liền một shot, đúng nội dung | Mất khoảng 10% mỗi cạnh. **Mềm hơn thấy được** ở mức điểm ảnh. Phong cảnh, không có mặt người nên không méo mặt |
| **PA2** thay hình | Hình 0–2,583s lấy từ line_012 nguồn 2,50–5,08s (đã hết viền), sau đó về line_019 gốc | hàng 3; điểm nối: `line019_PA2_diem_noi.png` | Giữ độ nét gốc | Hình rừng mía mù sương khác hẳn cảnh bãi sông có bông lau, nên có **một nhát cắt đổi cảnh giữa câu** ở 2,583s |
| (Không đề xuất) | Chỉ phóng 0–2,583s rồi về cỡ gốc | – | – | Lộ bước nhảy cỡ cảnh cùng một shot |

Ảnh nằm trong `work/compare/line019/`. **Chưa áp dụng phương án nào**, chờ anh/chị chọn.

## 7. Phân loại 19 clip vd
| Clip | Loại | Nội dung DOCX | Trùng / thay thế cho | Trạng thái chính |
|---|---|---|---|---|
| vd1 | Có người nói (toàn cảnh 2 người) | 1.1 (nửa đầu) | line_001 (phần đầu) | DÙNG |
| vd2 | Có người nói (toàn cảnh 2 người) | 1.1 (nửa sau) | line_001 (phần sau) | DÙNG |
| vd3 | Có người nói (toàn cảnh 2 người) | 1.2 (nửa đầu) | line_002 (phần đầu) | DÙNG |
| vd4 | Có người nói (toàn cảnh 2 người) | 1.2 (nửa sau) | line_002 (phần sau) | DÙNG |
| vd5 | Có người nói (toàn cảnh 2 người) | 1.3 (nửa đầu) | line_003 (phần đầu) | DỰ PHÒNG |
| vd6 | Có người nói (toàn cảnh 2 người) | 1.3 (nửa sau) | line_003 (phần sau) | DỰ PHÒNG |
| vd7 | Có người nói (toàn cảnh 2 người) | 1.4 | line_004 | DỰ PHÒNG |
| vd8 | Có người nói (trung cảnh 2 người) | 1.5 | line_005 | DÙNG |
| vd9 | Có người nói (trung cảnh 2 người) | 1.6 | line_006 | DỰ PHÒNG |
| vd10 | Có người nói (toàn cảnh 2 người) | 1.7 | line_007 | DÙNG |
| vd11 | Cận cảnh Lan | 1.8 | line_008 | DÙNG |
| vd12 | Có người nói (trung cảnh 2 người) | 2.2 | line_010 | DỰ PHÒNG |
| vd13 | Cận cảnh Bách | 2.3 (câu 1) | line_011 (câu 1) | DÙNG |
| vd14 (= video.mp4) | B-roll minh họa (có giọng đọc) | 2.3 (câu 2, giọng đọc) | line_011 (câu 2) | DÙNG |
| vd15 | B-roll minh họa (có giọng đọc) | 2.5 (giọng đọc) | line_012 | DÙNG |
| vd16 | Cận cảnh Lan | 2.6 | line_013 | DỰ PHÒNG |
| vd17 | Cận cảnh Bách | 2.7 | line_014 | DÙNG |
| vd18 | B-roll minh họa | 2.7 (nửa câu sau, giọng đọc) | B-roll bổ sung cho line_014/vd17 | DÙNG |
| vd19 | Cận cảnh Lan | 2.8 | line_015 | DÙNG |

Có người nói 11 clip (vd1–10, vd12) · cận cảnh Lan 3 (vd11, 16, 19) · cận cảnh Bách 2 (vd13, 17) · B-roll 3 (vd14 = video.mp4, vd15, vd18). Cả 19 clip đều trùng nội dung hoặc thay thế cho đoạn 1.1–2.8. **Không clip nào chứa 7 đoạn thiếu.**

## 8. Trạng thái chính của 49 clip
- **DÙNG**: có trong timeline đề xuất.
- **DỰ PHÒNG**: không trong timeline nhưng dùng thay được.
- **LOẠI**: lời thoại lỗi và đã có bản thay tốt hơn.
- **CẦN THAY THẾ**: đang giữ chỗ nhưng lỗi, phải quay lại (nhóm B).

**Tổng: DÙNG 33 + DỰ PHÒNG 12 + LOẠI 3 + CẦN THAY THẾ 1 = 49**

| Clip | Đợt | Kỹ thuật | Hình ảnh | Đoạn DOCX | Khẩu hình | **Trạng thái chính** | Source IN–OUT đề xuất | Ghi chú (vấn đề phụ) |
|---|---|---|---|---|---|---|---|---|
| line_001 | 1 | ✅ 15,04s | Toàn cảnh 2 người; Bách nói (tay chỉ về Lan khi giới thiệu). Lan nghe, ngậm miệng mỉm cười. | 1.1 | r=0,41; người nghe không mấp máy | **LOẠI** | – | Thiếu cụm "một vị khách mời đã kết nối" (đã kiểm chứng). Thay bằng vd1+vd2 |
| line_002 | 1 | ✅ 15,04s | Toàn cảnh 2 người; Lan nói, cử chỉ tay. Bách nghe, không mấp máy. | 1.2 | r=0,56; người nghe không mấp máy | **LOẠI** | – | Thiếu cụm "quê hương, mình luôn" (đã kiểm chứng). Thay bằng vd3+vd4 |
| line_003 | 1 | ✅ 15,04s | Toàn cảnh 2 người; Bách nói. | 1.3 | r=0,37; người nghe không mấp máy | **DÙNG** | 0,00–14,49 |  |
| line_004 | 1 | ✅ 13,03s | Toàn cảnh 2 người; Lan nói. | 1.4 | r=0,62; người nghe không mấp máy | **DÙNG** | 1,03–8,91 |  |
| line_005 | 1 | ✅ 14,04s | Trung cảnh 2 người (cả 2 trong khung); Bách nói. KHÔNG phải trung cảnh 1 người như JSON, cũng không phải toàn cảnh như DOCX. | 1.5 | r=0,38; người nghe không mấp máy | **DỰ PHÒNG** | – | vd8 khẩu hình tốt hơn (0,45 so với 0,38) |
| line_006 | 2 | ✅ 10,03s | Trung cảnh 2 người; Lan nói. Bách ở trong khung (JSON yêu cầu chỉ 1 người). | 1.6 | r=0,32; người nghe không mấp máy | **DÙNG** | 1,04–9,99 |  |
| line_007 | 2 | ✅ 13,03s | Toàn cảnh 2 người; Bách nói. | 1.7 | r=0,45; người nghe không mấp máy | **DỰ PHÒNG** | – | vd10 khẩu hình tốt hơn; nếu dùng thì OUT ≤ 9,75s (tiếng không lời 10,5–10,9s) |
| line_008 | 2 | ✅ 9,02s | Trung cận Lan 1 người (ngang eo, không phải cận mặt). | 1.8 | r=0,64 | **DỰ PHÒNG** | – | vd11 là cận thật, khẩu hình tốt hơn |
| line_009 | 2 | ✅ 10,03s | B-roll mía hoang trong rừng nhiệt đới sương mù, 2 shot (cắt cảnh ~5s). Không người dẫn. Đúng nội dung Saccharum robustum (hình minh họa AI). | 2.1 | B-roll | **DÙNG** | 0,88–9,78 |  |
| line_010 | 2 | ✅ 5,03s | Trung cảnh 2 người; Lan nói. | 2.2 | r=0,49; người nghe không mấp máy | **DÙNG** | 0,65–4,70 |  |
| line_011 | 3 | ✅ 14,04s | B-roll flycam rừng + sông (New Guinea); 6,5–10s chồng mờ (dissolve) cảnh phòng thí nghiệm tay đeo găng xanh với lá mía & ống mẫu. Có bóng mờ 2 lớp kéo dài ~3s. | 2.3 | B-roll | **LOẠI** | – | Chồng mờ 6,5–10s; nghi đọc "di chuyển" thay "di truyền"; thừa "mía". Thay bằng vd13+vd14 (= video.mp4). Phần hình flycam sạch (0–6,5s; 10–14s) còn dùng được làm hình phụ nếu cần |
| line_012 | 3 | ✅ 13,03s | B-roll mía hoang; 0–2,33s có VIỀN ĐEN trên/dưới (letterbox mở dần); 6–8s cận mặt cắt thân mía. DOCX dặn tránh khẳng định mặt cắt. | 2.5 | B-roll | **DỰ PHÒNG** | – | Viền đen 0–2,375s; đã có vd15 cùng lời. Hình sạch từ 2,50s dùng cho phương án PA2 của line_019 (nếu được chọn) |
| line_013 | 3 | ✅ 8,04s | Trung cận Lan 1 người. | 2.6 | r=0,39 | **DÙNG** | 0,48–6,97 | Thiếu chữ "ấy" ("thân cây ấy"), cả bản vd16 cũng thiếu |
| line_014 | 3 | ✅ 12,03s | Trung cận Bách 1 người. Không có B-roll bên trong (JSON = chuyển dẫn chứng → cần chèn B-roll hậu kỳ). | 2.7 | r=0,65 | **DỰ PHÒNG** | – | vd17 (cận thật) + vd18 dựng được cảnh chuyển dẫn chứng |
| line_015 | 3 | ✅ 6,04s | Trung cận Lan 1 người. | 2.8 | r=0,24 | **DỰ PHÒNG** | – | vd19 khẩu hình tốt hơn (0,56 so với 0,24) |
| line_016 | 4 | ✅ 11,03s | Trung cảnh 2 người; Bách nói. Không có B-roll bên trong. | 2.9 | r=0,49; người nghe không mấp máy | **DÙNG** | 0,46–9,51 | Thiếu B-roll (C1) |
| line_017 | 4 | ✅ 10,03s | Trung cảnh 2 người; Lan nói. | 2.10 | r=0,49; người nghe không mấp máy | **DÙNG** | 0,42–8,77 |  |
| line_018 | 4 | ✅ 7,04s | B-roll flycam đảo nhiệt đới Thái Bình Dương → cụm mía trên đồi nhìn ra biển. Đúng nội dung. | 3.2 (câu 1) | B-roll | **DÙNG** | 0,30–6,25 |  |
| line_019 | 4 | ✅ 7,04s | B-roll đồng cỏ mía hoang có bông trắng gần suối; 0–2,54s có VIỀN ĐEN (letterbox). Không có bản đồ. | 3.2 (câu 2) | B-roll | **DÙNG** | 0,28–5,99 | Viền đen 0–2,583s, lời từ 0,48s: CHƯA xử lý, chờ chọn PA1/PA2/giữ nguyên |
| line_020 | 4 | ✅ 6,04s | Trung cảnh 2 người; Lan nói. | 3.3 | r=0,47; người nghe không mấp máy | **DÙNG** | 0,52–5,80 |  |
| line_021 | 5 | ✅ 14,04s | B-roll ruộng mía nhiều giống (tím, vàng, đỏ) – minh họa đa dạng giống. Đúng nội dung. | 3.4 | B-roll | **DÙNG** | 0,22–13,41 |  |
| line_022 | 5 | ✅ 14,04s | Trung cận Lan 1 người. | 3.7 | r=0,54 | **DÙNG** | 1,02–12,03 |  |
| line_023 | 5 | ✅ 13,03s | Trung cảnh 2 người; Bách nói. Không có B-roll bên trong. | 3.8 | r=0,49; người nghe không mấp máy | **DÙNG** | 0,34–11,47 | Lặp "và lưu giữ" 8,42–9,22s: chưa quyết định cắt. Thiếu B-roll (C2) |
| line_024 | 5 | ✅ 9,02s | Trung cận Lan 1 người. | 4.1 | r=0,19 | **DÙNG** | 0,76–7,83 |  |
| line_025 | 5 | ✅ 14,04s | Trung cận Bách 1 người. Không có B-roll bên trong. | 4.2 | r=0,60 | **CẦN THAY THẾ** | 0,30–11,85 (giữ chỗ) | Nhóm B. Mất "liệu rất đặc biệt, với màu nâu", lặp "đậm" (đã kiểm chứng). Nguồn duy nhất của 4.2, chỉ giữ chỗ tạm |
| line_026 | 6 | ✅ 14,04s | Trung cận Lan 1 người. Không có B-roll bên trong. | 4.5 | r=0,47 | **DÙNG** | 0,01–12,55 | Lời đúng DOCX: "thơm ngọt ấy" (đã xác minh bằng tai người dùng; ASR từng nghe nhầm "đấy"). Thiếu B-roll (C4) |
| line_027 | 6 | ✅ 7,04s | Trung cảnh 2 người; Bách nói. Lan cười mở miệng ở 6,5s (cuối clip). | 4.6 | r=0,54; người nghe không mấp máy | **DÙNG** | 0,67–6,10 | OUT ≤ 6,10s (Lan cười mở miệng ~6,5s) |
| line_028 | 6 | ✅ 8,04s | Trung cận Bách 1 người. | 5.1 | r=0,63 | **DÙNG** | 0,42–6,34 |  |
| line_029 | 6 | ✅ 14,04s | Trung cảnh 2 người; Bách nói. | 5.2 | r=0,39; người nghe không mấp máy | **DÙNG** | 0,98–13,39 | Lặp "nhấn, nhấn" 8,26–8,80s: chưa quyết định |
| line_030 | 6 | ✅ 7,04s | Trung cận Bách 1 người. | 5.3 | r=0,66 | **DÙNG** | 0,98–6,75 |  |
| vd1 | 7 | ✅ 7,04s | Toàn cảnh 2 người; Bách nói (7s). | 1.1 (nửa đầu) | r=0,45; người nghe không mấp máy | **DÙNG** | 0,90–6,84 | Nối với vd2 (cần duyệt điểm nối) |
| vd2 | 7 | ✅ 10,03s | Toàn cảnh 2 người; Bách nói (10s). | 1.1 (nửa sau) | r=0,33; người nghe không mấp máy | **DÙNG** | 0,48–9,66 |  |
| vd3 | 7 | ✅ 7,04s | Toàn cảnh 2 người; Lan nói (7s). | 1.2 (nửa đầu) | r=0,21; người nghe không mấp máy | **DÙNG** | 0,39–7,00 | Nối với vd4 (cần duyệt điểm nối) |
| vd4 | 7 | ✅ 10,03s | Toàn cảnh 2 người; Lan nói (10s). | 1.2 (nửa sau) | r=0,38; người nghe không mấp máy | **DÙNG** | 0,53–9,99 |  |
| vd5 | 7 | ✅ 6,04s | Toàn cảnh 2 người; Bách nói (6s). | 1.3 (nửa đầu) | r=0,37; người nghe không mấp máy | **DỰ PHÒNG** | – | line_003 đủ lời trong 1 clip |
| vd6 | 8 | ✅ 10,03s | Toàn cảnh 2 người; Bách nói (10s). | 1.3 (nửa sau) | r=0,51; người nghe không mấp máy | **DỰ PHÒNG** | – | line_003 đủ lời trong 1 clip |
| vd7 | 8 | ✅ 10,03s | Toàn cảnh 2 người; Lan nói (10s). | 1.4 | r=0,42; người nghe không mấp máy | **DỰ PHÒNG** | – | line_004 khẩu hình tốt hơn |
| vd8 | 8 | ✅ 10,03s | Trung cảnh 2 người; Bách nói (10s). | 1.5 | r=0,45; người nghe không mấp máy | **DÙNG** | 0,17–9,99 |  |
| vd9 | 8 | ✅ 10,03s | Trung cảnh 2 người; Lan nói (10s). | 1.6 | r=0,17; người nghe không mấp máy | **DỰ PHÒNG** | – | Khẩu hình yếu hơn line_006 |
| vd10 | 8 | ✅ 10,03s | Toàn cảnh 2 người; Bách nói (10s). | 1.7 | r=0,52; người nghe không mấp máy | **DÙNG** | 0,38–9,99 |  |
| vd11 | 9 | ✅ 9,02s | CẬN CẢNH THẬT Lan (vai trở lên), góc chéo khác. 9s. | 1.8 | r=0,71 | **DÙNG** | 0,93–7,04 |  |
| vd12 | 9 | ✅ 5,03s | Trung cảnh 2 người; Lan nói (5s). Bách mở miệng ở ~4,5s (cuối clip) → phải cắt trước. | 2.2 | r=0,41; người nghe không mấp máy | **DỰ PHÒNG** | – | Bách mở miệng ~4,5s → nếu dùng OUT ≤ 4,48s |
| vd13 | 9 | ✅ 5,03s | CẬN CẢNH THẬT Bách. 5s. | 2.3 (câu 1) | r=0,50 | **DÙNG** | 0,49–4,99 |  |
| vd14 (= video.mp4) | 9 | ✅ 10,03s | B-roll phòng thí nghiệm: tay găng xanh cắt mẫu lá mía vào ống nghiệm. Minh họa nghiên cứu di truyền. | 2.3 (câu 2, giọng đọc) | B-roll | **DÙNG** | 0,10–9,92 | Chính là video.mp4 (1 file duy nhất) |
| vd15 | 9 | ✅ 10,03s | B-roll mía hoang trong rừng, máy lia từ gốc lên ngọn. | 2.5 (giọng đọc) | B-roll | **DÙNG** | 0,00–9,99 |  |
| vd16 | 10 | ✅ 8,04s | CẬN CẢNH Lan, máy di chuyển vòng nhẹ (khung đầu khác hẳn khung 1s). | 2.6 | r=0,20 | **DỰ PHÒNG** | – | Máy lia vòng; khẩu hình yếu hơn line_013; cũng thiếu "ấy" |
| vd17 | 10 | ✅ 10,03s | CẬN CẢNH Bách, máy đẩy vào. | 2.7 | r=0,49 | **DÙNG** | 0,97–9,86 |  |
| vd18 | 10 | ✅ 8,04s | B-roll tay bẻ/tước thân mía, cận phần ruột trắng – minh họa 'phần ruột ngọt hơn'. | 2.7 (nửa câu sau, giọng đọc) | B-roll | **DÙNG** | 0,00–4,30 (chỉ hình) | Chỉ dùng HÌNH (0–4,30s) đè lên vd17 ở 2.7, chờ duyệt. Không dùng cho 3.8 (không thể hiện ép, lọc, cô đặc) |
| vd19 | 10 | ✅ 6,04s | CẬN CẢNH Lan. 6s. | 2.8 | r=0,56 | **DÙNG** | 0,00–5,14 |  |

Cắt đầu và cắt cuối: mọi clip DÙNG đều được cắt IN/OUT theo điểm tiếng (bỏ đoạn quay đầu ở đầu clip và khoảng lặng ở cuối). Những clip có giới hạn OUT bắt buộc: line_027 (≤ 6,10s), line_026 (≤ 12,55s), line_025 (giữ chỗ ≤ 11,85s). Dự phòng vd12 (≤ 4,48s), line_007 (≤ 9,75s).

## 9. Hạng mục cần bổ sung, tách 3 nhóm
### Nhóm A: 7 clip thoại cho 7 đoạn thiếu (không có trong 49 clip)
| # | Đoạn | Người nói | Cỡ cảnh DOCX | Ước tính | Nguyên văn |
|---|---|---|---|---|---|
| A1 | 2.4 | Lan | Toàn cảnh | ~7,0s | Nghe thật thú vị! Vậy nếu quay ngược thời gian về New Guinea hàng nghìn năm trước, cây mía khi ấy trông sẽ như thế nào nhỉ? |
| A2 | 2.11 | Bách | Toàn cảnh | ~8,4s | Đúng vậy! Và đó cũng chính là một bước ngoặt quan trọng, đưa cây mía từ môi trường hoang dại trở thành cây trồng gắn bó với đời sống con người. |
| A3 | 3.1 | Lan | Trung cảnh | ~5,8s | Sau khi được thuần hóa ở New Guinea, cây mía đã lan rộng đến những vùng đất khác bằng cách nào vậy? |
| A4 | 3.5 | Lan | Trung cảnh | ~7,0s | Vậy chính sự lai tự nhiên ấy đã giúp cây mía có thêm những đặc tính mới, thích nghi tốt hơn với môi trường sống phải không? |
| A5 | 3.6 | Bách | Cận cảnh (Chuyển cảnh dẫn chứng) | ~8,4s | Đúng rồi! Qua quá trình lai tạo và chọn lọc lâu dài, cây mía ngày càng đa dạng hơn về đặc điểm sinh trưởng cũng như khả năng tích lũy đường. |
| A6 | 4.3 | Lan | Cận cảnh | ~2,4s | Bạn đang nhắc đến mật mía phải không? |
| A7 | 4.4 | Bách | Cận cảnh (Chuyển cảnh dẫn chứng) | ~6,6s | Chính là mật mía! Một nguyên liệu gắn liền với nhiều món ăn truyền thống và nét văn hóa ẩm thực của người Việt. |

Tổng ước tính nhóm A: **~45,6s**.

### Nhóm B: 1 clip quay lại đoạn 4.2 (thay line_025)
| Đoạn | Người nói | Cỡ cảnh DOCX | Lỗi bản hiện có | Ước tính | Nguyên văn |
|---|---|---|---|---|---|
| 4.2 | Bách | Cận cảnh (Chuyển cảnh dẫn chứng) | line_025: mất "liệu rất đặc biệt, với màu nâu", lặp "đậm" | ~12,9s | Đúng vậy! Qua thời gian, con người đã phát triển nhiều phương pháp chế biến mía để tạo ra những sản phẩm khác nhau. Trong đó có một nguyên liệu rất đặc biệt, với màu nâu cánh gián óng ánh, vị ngọt đậm đà và hương thơm rất riêng. |

### Nhóm C: B-roll và bản đồ minh họa còn thiếu
| # | Đoạn | Cụm kích hoạt (JSON) | Hình JSON yêu cầu | Nguồn hiện có | Đánh giá | **Kết luận** |
|---|---|---|---|---|---|---|
| C1 | 2.9 (line_016) | "khả năng tích lũy đường; dần được giữ lại và nhân giống" | Chọn cây, cắt hom có mắt mầm, trồng hom | line_009, vd15, line_012 (mía hoang trong rừng) | Không có cảnh chọn cây hay hom giống | **Phải tìm/tạo mới.** Tạm thời để podcast thuần |
| C2 | 3.8 (line_023) | "khai thác, chế biến và lưu giữ vị ngọt tự nhiên ấy" | Thu hoạch, ép mía, lọc, cô đặc nước mía (không chỉ một cảnh máy ép) | vd18 (bẻ mía, ruột mía) | Không thể hiện công đoạn nào. Chỉ khớp được cụm phụ "tìm ra vị ngọt trong thân mía" | **Phải tìm/tạo mới** (4 công đoạn) |
| C3 | 4.2 (nhóm B) | "màu nâu cánh gián óng ánh, vị ngọt đậm đà và hương thơm" | Cận cảnh mật mía thật đang chảy, độ sánh, màu tự nhiên | Không có | – | **Phải tìm/tạo mới** |
| C4 | 4.5 (line_026) | "làm cách nào để tạo ra thứ mật sánh đặc…; bí quyết… lưu giữ qua bao thế hệ" | Làng nghề, lò nấu thủ công, chảo mật sôi, vớt bọt | Không có | – | **Phải tìm/tạo mới** |
| C5 | 3.2 (line_018, line_019) | "mang đến nhiều hòn đảo ở khu vực Thái Bình Dương"; "đưa đến… châu Á lục địa" | Bản đồ tuyến lan tỏa, liền mạch giữa 2 cảnh | line_018 (flycam đảo nhiệt đới, mía trên đồi nhìn ra biển), line_019 (đồng mía hoang ven sông) | Minh họa được địa điểm, **không có bản đồ** | **Bản đồ phải tạo mới.** Đây là đồ họa có chữ và đường, nên chỉ làm khi anh/chị duyệt. Nếu không làm bản đồ, line_018 và line_019 vẫn dùng được |
| C6 | 3.6 (nhóm A) | (đoạn mới) "đa dạng hơn về đặc điểm sinh trưởng… tích lũy đường" | Dẫn chứng sau cận Bách | line_021 (ruộng mía nhiều giống) | Khớp một phần, nhưng line_021 đã dùng ở 3.4 ngay trước | Phụ thuộc clip nhóm A. Có thể tìm thêm |
| C7 | 4.4 (nhóm A) | (đoạn mới) "nguyên liệu gắn liền với nhiều món ăn truyền thống… văn hóa ẩm thực" | Mật mía, món ăn truyền thống | Không có | – | **Phải tìm/tạo mới** |

**Cảnh dẫn chứng đã đủ nguồn hiện tại:** 2.1 (line_009), 2.3 (vd13 + vd14 = video.mp4; lab thay cho "đồ họa nghiên cứu": khớp một phần), 2.5 (vd15), 2.7 (vd17 + vd18), 3.4 (line_021: các giống mía; không có hình hoa/phấn hoa).

## 10. Còn chưa xác định
1. Bản chất các tiếng ngắn không lời sau câu (line_001 13,1s; line_007 10,5s; line_026 13,0s; line_025 13,75s): nằm ngoài OUT nên không ảnh hưởng.
2. Thời lượng nhóm A và B: chỉ là ước tính.
3. Hai điểm nối vd1→vd2, vd3→vd4: chưa kiểm tra bằng bản dựng thử (không được dựng).

## 11. Cần anh/chị quyết định
1. Nhóm A, B, C: duyệt danh sách và cách tạo bổ sung.
2. line_019: giữ nguyên / PA1 / PA2.
3. 3.8 lặp "và lưu giữ", 5.2 lặp "nhấn, nhấn": giữ nguyên / cắt / quay lại.
4. 2.7: duyệt đè hình vd18.
5. Logo lấp lánh góc dưới phải: giữ nguyên (mặc định) / xử lý.
6. Cỡ cảnh 5 cảnh có lựa chọn (file 04).
7. 2.6 line_013 thiếu chữ "ấy" ("thân cây ấy", 2 ASR; vd16 cũng thiếu): giữ nguyên / quay lại. Mặc định trong bảng: giữ nguyên, chưa quyết định.

_Đã chốt (không còn chờ): 4.5 = "ấy" (người dùng xác minh bằng tai); vd14 = video.mp4._
