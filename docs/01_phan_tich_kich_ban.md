# GIAI ĐOẠN 1 – PHÂN TÍCH & ĐỐI CHIẾU DOCX ↔ JSON
Dự án: Ngư Quỳnh Foods – Tập 1 "Hành trình nguồn gốc và sự phát triển của cây mía"

## 1. Tài liệu đã đọc
| Tài liệu | Nội dung | Ghi chú |
|---|---|---|
| DOCX `tap1_nguon_goc_cay_mia.docx` | 5 phần, **36 đoạn lời thoại** (1.1–1.8, 2.1–2.11, 3.1–3.8, 4.1–4.6, 5.1–5.3); mỗi đoạn có cột lời thoại, cột cỡ cảnh + ảnh khóa, cột prompt, cột xác thực dẫn chứng; 3 ảnh tham chiếu (background_podcast.jpg, nhan_vat_nam.png, nhan_vat_nu.png); danh mục 5 nguồn dẫn chứng | Đọc toàn bộ các bảng |
| JSON `..._v4.json` | 30 items (line_001–line_030), speaker_map, speaker_rules, quality_control, evidence_scene_guide | Đọc toàn bộ 30 items |
| Skill `video-edit` | Quy trình Whisper → edit plan (duyệt) → B-roll/Remotion/text → audio cleanup → render single-pass FFmpeg → kiểm tra | Xem mục 5 về cách áp dụng |

Nhân vật: **A = Bách** (nam, trái, polo đỏ, Ngư Quỳnh Foods) · **B = Lan** (nữ khách mời, phải, sơ mi trắng, khuyên ngọc trai).

## 2. Lời thoại
- 30/30 items JSON có `text` = `spoken`, và **khớp nguyên văn** một đoạn trong DOCX. Người nói của cả 30 items **đúng** với DOCX.
- Đoạn 3.2 (Bách) được tách thành 2 cảnh: line_018 (câu 1) + line_019 (câu 2) – đúng nguyên văn.
- ⚠️ Ghi chú trong JSON viết "cảnh 17–18 tách đúng hai câu của mục 3.2" là **sai số thứ tự**: thực tế là cảnh **18–19**; cảnh 17 là 2.10 (Lan).

## 3. ⚠️ PHÁT HIỆN QUAN TRỌNG: JSON THIẾU 7 ĐOẠN (không chỉ 3.6 và 4.4)
JSON chỉ ghi nhận thiếu 3.6 và 4.4. Đối chiếu tự động từng câu cho thấy **thiếu 7 đoạn**, làm đứt mạch hỏi–đáp ở nhiều chỗ:

| Đoạn DOCX | Người nói | Cỡ cảnh DOCX | Lời thoại | Vị trí cần chèn | Hậu quả nếu thiếu |
|---|---|---|---|---|---|
| **2.4** | Lan | Toàn cảnh | Nghe thật thú vị! Vậy nếu quay ngược thời gian về New Guinea hàng nghìn năm trước, cây mía khi ấy trông sẽ như thế nào nhỉ? | giữa line_011 và line_012 | line_012 ("Khi ấy, mía…") trả lời một câu hỏi không tồn tại |
| **2.11** | Bách | Toàn cảnh | Đúng vậy! Và đó cũng chính là một bước ngoặt quan trọng, đưa cây mía từ môi trường hoang dại trở thành cây trồng gắn bó với đời sống con người. | giữa line_017 và line_018 | Câu Lan 2.10 bị bỏ lửng |
| **3.1** | Lan | Trung cảnh | Sau khi được thuần hóa ở New Guinea, cây mía đã lan rộng đến những vùng đất khác bằng cách nào vậy? | giữa line_017 và line_018 (sau 2.11) | line_018 trả lời câu hỏi không tồn tại |
| **3.5** | Lan | Trung cảnh | Vậy chính sự lai tự nhiên ấy đã giúp cây mía có thêm những đặc tính mới, thích nghi tốt hơn với môi trường sống phải không? | giữa line_021 và line_022 | — |
| **3.6** | Bách | Cận cảnh (chuyển dẫn chứng) | Đúng rồi! Qua quá trình lai tạo và chọn lọc lâu dài, cây mía ngày càng đa dạng hơn về đặc điểm sinh trưởng cũng như khả năng tích lũy đường. | sau 3.5 | Lan 3.7 "Nghe đến đây mới thấy…" thiếu tiền đề |
| **4.3** | Lan | Cận cảnh | Bạn đang nhắc đến mật mía phải không? | giữa line_025 và line_026 | Tên "mật mía" chưa từng được nói ra |
| **4.4** | Bách | Cận cảnh (chuyển dẫn chứng) | Chính là mật mía! Một nguyên liệu gắn liền với nhiều món ăn truyền thống và nét văn hóa ẩm thực của người Việt. | sau 4.3 | Lan 4.5 "Nghe hấp dẫn thật đấy!" thiếu tiền đề |

**Giả thuyết cần kiểm chứng:** 18 clip `vd` + `video.mp4` có thể chứa đúng 7 đoạn này. Sẽ xác minh bằng âm thanh thực tế khi nhận clip, **không** dựa vào tên file.
**Đề xuất:** timeline chuẩn = 36 đoạn theo DOCX (37 cảnh vì 3.2 tách đôi). Nếu đoạn nào không có clip nguồn → báo anh/chị để tạo lại bằng Google Vids. Tôi không tự sửa lời thoại.

## 4. Khác biệt cỡ cảnh / loại cảnh DOCX ↔ JSON
| JSON | DOCX | Cỡ cảnh JSON | Cỡ cảnh DOCX | Khác biệt |
|---|---|---|---|---|
| 05 | 1.5 | Trung cảnh | Toàn cảnh | khác |
| 08 | 1.8 | Cận cảnh | Toàn cảnh | khác |
| 09 | 2.1 | Dẫn chứng thuần B-roll | Cận cảnh Bách → chuyển dẫn chứng | JSON bỏ phần mở bằng Bách |
| 11 | 2.3 | Dẫn chứng thuần | Cận cảnh → chuyển dẫn chứng | như trên |
| 12 | 2.5 | Dẫn chứng thuần | Cận cảnh → chuyển dẫn chứng | như trên |
| 13 | 2.6 | Cận cảnh | Trung cảnh | khác |
| 15 | 2.8 | Cận cảnh | Trung cảnh | khác |
| 16 | 2.9 | Trung cảnh | Cận cảnh → dẫn chứng | khác |
| 18–19 | 3.2 | Dẫn chứng thuần | Cận cảnh → dẫn chứng | như trên |
| 20 | 3.3 | Trung cảnh | Toàn cảnh | khác |
| 21 | 3.4 | Dẫn chứng thuần | Cận cảnh → dẫn chứng | như trên |
| 22 | 3.7 | Cận cảnh | Toàn cảnh | khác |
| 23 | 3.8 | Trung cảnh | Cận cảnh → dẫn chứng | khác |
| 24 | 4.1 | Cận cảnh | Trung cảnh | khác |
| 27 | 4.6 | Trung cảnh | Toàn cảnh | khác |
| 28 | 5.1 | Cận cảnh | Trung cảnh | khác |
| 29 | 5.2 | Trung cảnh | Cận cảnh | khác |
| 30 | 5.3 | Cận cảnh | Toàn cảnh | khác |

Mâu thuẫn quy tắc: JSON `speaker_rules.podcast_visual` yêu cầu **chỉ một người trong khung**, nhưng DOCX yêu cầu **Toàn cảnh hai người** cho 1.1–1.5, 1.7, 1.8, 2.4, 2.11, 3.3, 3.7, 4.6, 5.3.
**Đề xuất:** khi dựng, chọn cỡ cảnh theo **clip thực tế đạt chất lượng**: ưu tiên DOCX (bản gốc của đạo diễn) nếu có clip đúng; nếu không có thì dùng clip cỡ cảnh khác nhưng đúng người nói và ghi chú. Anh/chị chốt nguyên tắc này khi duyệt timeline.

## 5. Phân loại cảnh (theo JSON evidence_scene_guide, đã kiểm)
- Podcast trực tiếp (19): 1–8, 10, 13, 15, 17, 20, 22, 24, 27–30
- Chuyển podcast → dẫn chứng (5): 14, 16, 23, 25, 26
- Dẫn chứng B-roll + voice-over Bách (6): 9, 11, 12, 18, 19, 21
- Đoạn thiếu: 2.4, 2.11, 3.1, 3.5, 4.3 = podcast; 3.6, 4.4 = chuyển dẫn chứng

## 6. Áp dụng skill `video-edit` cho dự án này
Skill được viết cho **một video talking-head quay thật**. Dự án này là **ghép nhiều clip AI**, nên áp dụng có chọn lọc:
- Áp dụng: Whisper word-level để đối chiếu lời & tìm Source IN/OUT; cắt khoảng lặng/đầu-cuối thừa; FPS khớp nguồn; audio cleanup + loudnorm; render single-pass FFmpeg; edit plan phải được duyệt; kiểm tra sau render.
- **Không áp dụng mặc định** (trái với yêu cầu của anh/chị ở mục 10: không tự thêm chữ/logo/hiệu ứng): text overlay vàng, phụ đề, Remotion, zoom 1.3x xen kẽ, AI B-roll Gemini. Chỉ làm nếu anh/chị yêu cầu.
- Tạo ảnh Gemini qua Chrome không khả dụng trong môi trường này.
