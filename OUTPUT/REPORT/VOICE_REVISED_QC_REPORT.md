# BÁO CÁO QC – NGU_QUYNH_PODCAST_VOICE_REVISED.mp4

## Tóm tắt
| Hạng mục | Kết quả |
|---|---|
| File | FINAL/NGU_QUYNH_PODCAST_VOICE_REVISED.mp4, 1920×1080, 24 fps, H.264 + AAC 48 kHz, dài 280,13 s |
| Âm lượng | −16,0 LUFS tích hợp, LRA 2,3 LU, trần −2 dBTP |
| Màn đen | Chỉ 1 đoạn: 13,96–14,29 s (0,33 s), là Fade to Black có chủ đích sau hook. Không có đoạn đen hay đứng hình nào khác |
| Giọng | 100% lời thoại đọc lại bằng giọng nhân bản Bách/Lan; không còn giọng Vbee; không dùng tiếng gốc (nên không có chuyện hai giọng chồng nhau, kể cả ở cảnh video1) |
| Đúng chữ DOCX (ASR) | 0,91–0,98 mỗi mục. Phần chênh còn lại phần lớn do cửa sổ đo lấn sang chữ đầu của câu kế tiếp, hoặc ASR nghe nhầm từ đồng âm (loài/loại, giống/dống, 390/391). Đã kiểm từng bản chọn: đúng chữ ≥ 0,9 |
| Khẩu hình | 1000 chữ được đo: lệch tuyệt đối trung vị 0.062 s; 66.3% chữ ≤ 0,1 s; 81.4% chữ ≤ 0,2 s; p90 0.318 s |
| Co giãn | Mỗi cụm câu giãn đều, chỉ trong khoảng 0,90–1,18 (giữ cao độ và formant), không cắt vụn giữa các chữ |

## 1. Nhân bản giọng
- **ChatCut:** tài khoản Free, nên tính năng đọc bằng giọng nhân bản bị khóa (cần gói Pro). **Không thanh toán.**
- **Cách làm:** theo lựa chọn của anh/chị, nhân bản trên máy chủ bằng mô hình mã nguồn mở **VieNeu-TTS v3 Turbo** (Apache-2.0), dạng zero-shot.
  - Mẫu giọng Bách: line_001 (0,2–13 s). Mẫu giọng Lan: line_002 (0,2–13 s).
  - line_001/002 chỉ dùng làm mẫu giọng, không đưa hình vào bản dựng.
- **Thử nghiệm trước khi làm cả video:** câu 1.3 (Bách) và 1.4 (Lan).
  - Cao độ: Bách gốc 147 Hz, nhân bản 148 Hz. Lan gốc 235 Hz, nhân bản 236 Hz.
  - Độ giống âm sắc (MFCC): 0,98 so với chính người đó, 0,93–0,94 so với người kia.
  - File đối chiếu: VOICE_CLONE/test/.
- **Tạo giọng:** đọc lại 29 mục thoại theo DOCX, mỗi mục 3 bản; chọn bản đúng chữ nhất, ít phải co giãn nhất, không có khoảng lặng bất thường.
- **Hậu kỳ giọng:**
  - EQ khớp phổ giọng gốc của từng người (±5 dB).
  - Cân hai giọng bằng nhau, de-esser, nén nhẹ 2:1, không khí phòng thu nhẹ.
- **Watermark ẩn** mặc định của mô hình được giữ nguyên.
- **Giới hạn trung thực:**
  - Đây là giọng tổng hợp. Âm sắc rất gần giọng gốc nhưng chưa thể giống tuyệt đối 100%.
  - Đôi chỗ ngữ điệu hơi đều hơn người thật.
  - Khẩu hình ở cảnh 4.2 vốn không khớp ngay từ hình gốc. Ở đó độ trễ một cụm tối đa khoảng 1,1 s.

## 2. Hook
- Dùng nguyên mục 2.3 (Bách cận cảnh + cảnh phòng thí nghiệm), đủ hai câu: Cell 2025 / 390 mẫu mía / New Guinea / 8.000 năm. Không cắt chữ nào.
- Hết chữ cuối 0,12 s thì bắt đầu Fade to Black 0.65 s, giữ đen 0.25 s, rồi nội dung chính hiện dần 0.3 s.
  - Đo được màn đen thực tế 0,33 s, không kéo dài.
  - Âm thanh: giọng hết trước khi tối dần; nhạc ducking chuyển mượt.
- Hook dài 14.2333 s, kể cả màn đen.

## 3. Cảnh cuối: video1.mp4
- Mục 5.3 thay bằng video1.mp4 (cảnh rộng cố định).
  - Phóng 1,126× và cân vị trí để khớp với cảnh rộng trước đó.
  - Hai nhân vật nằm trọn trong khung.
- **Tiếng gốc của video1 bị tắt hoàn toàn.** Chỉ còn giọng Bách nhân bản, khớp khẩu hình (lệch trung vị −0,2 s).
- Cắt thẳng (hard cut) từ cảnh rộng 5.2 sang video1. Vị trí hai nhân vật gần như trùng nhau, nên cú cắt tự nhiên.

## 4. Nhạc
- Nhạc nền −22 dB, tự hạ thêm mỗi khi có giọng (sidechain 6:1). Nhạc luôn nằm dưới giọng.
- Toàn bài chuẩn hóa −16 LUFS / −2 dBTP.

## 5. Chi tiết từng mục
| Vị trí | Mục | Người nói | Đúng DOCX | Lệch khẩu hình TB (s) | p90 (s) | Chênh lệch ASR (đa số do lấn câu kế/đồng âm) |
|---|---|---|---|---|---|---|
| HOOK | 2.3 | Bách | 0.926 | 0.041 | 0.362 | truyền→chuyển; 390→391; 8000→8 000 |
| MAIN | 1.1 | Bách | 0.968 | -0.018 | 0.268 | xoay→xoạch; —→lan xin |
| MAIN | 1.2 | Lan | 0.984 | 0.023 | 0.197 | —→bách và |
| MAIN | 1.3 | Bách | 0.966 | -0.003 | 0.123 | trăn→trang; —→đúng điều |
| MAIN | 1.4 | Lan | 0.944 | -0.013 | 0.112 | từ→gì; —→một loại |
| MAIN | 1.5 | Bách | 0.978 | 0.022 | 0.115 | —→đúng vậy |
| MAIN | 1.6 | Lan | 0.969 | -0.123 | 0.435 | —→thế nhưng |
| MAIN | 1.7 | Bách | 0.959 | -0.018 | 0.238 | thế→—; —→hàng nghìn |
| MAIN | 1.8 | Lan | 0.963 | 0.027 | 0.119 | —→theo các |
| MAIN | 2.1 | Bách | 0.915 | -0.065 | 0.415 | loài→loại; loài→loại; —→vậy |
| MAIN | 2.2 | Lan | 0.909 | -0.027 | 0.137 | —→có một nghiên |
| MAIN | 2.3 | Bách | 0.935 | 0.038 | 0.342 | có→—; 390→391; 8000→8 000 |
| MAIN | 2.5 | Bách | 0.925 | -0.118 | 0.366 | —→lực; đường→—; giống→dống |
| MAIN | 2.6 | Lan | 0.943 | -0.055 | 0.133 | —→có lẽ mọi |
| MAIN | 2.7 | Bách | 0.947 | 0.018 | 0.09 | bụi→mụi; —→và họ |
| MAIN | 2.8 | Lan | 0.950 | -0.29 | 0.438 | —→chính xác |
| MAIN | 2.9 | Bách | 0.971 | 0.012 | 0.15 | —→như vậy |
| MAIN | 2.10 | Lan | 0.933 | -0.165 | 0.305 | giống→dòng; —→theo những |
| MAIN | 3.2 | Bách | 0.952 | -0.148 | 0.311 | theo→—; hòn→hoàn; —→nhưng |
| MAIN | 3.3 | Lan | 0.923 | -0.082 | 0.102 | ban→bản; —→không |
| MAIN | 3.4 | Bách | 0.941 | -0.02 | 0.544 | truyền→chuyển; giống→dống; —→nghe đến |
| MAIN | 3.7 | Lan | 0.957 | 0.048 | 0.105 | thích→thiết; —→chính xác |
| MAIN | 3.8 | Bách | 0.964 | -0.005 | 0.205 | chính→—; —→ý bạn |
| MAIN | 4.1 | Lan | 0.947 | -0.045 | 0.085 | ý→—; —→đúng vậy |
| MAIN | 4.2 | Bách | 0.970 | -0.022 | 0.401 | gián→ràn; —→nghe |
| MAIN | 4.5 | Lan | 0.978 | -0.028 | 0.65 | —→đó cũng |
| MAIN | 4.6 | Bách | 0.955 | 0.092 | 0.172 | —→hãy cùng |
| MAIN | 5.1 | Bách | 0.936 | -0.01 | 0.13 | hãy→—; —→nếu yêu |
| MAIN | 5.2 | Bách | 0.978 | -0.115 | 0.571 | —→cảm ơn |
| MAIN | 5.3 | Bách | 0.950 | -0.198 | 0.346 | foods→food |

## 6. Bàn giao
- `FINAL/NGU_QUYNH_PODCAST_VOICE_REVISED.mp4`. Trên GitHub: `FINAL/parts_voice_revised/`, chia phần 90 MB, kèm SHA256 và hướng dẫn ghép.
- `VOICE_CLONE/profiles/`: mẫu giọng tham chiếu, `voice_profiles.json` (mô hình, thông số, bản chọn từng câu, EQ).
- `VOICE_CLONE/final/`: giọng Bách, giọng Lan đã căn, lời thoại đầy đủ không nhạc.
- `VOICE_CLONE/per_line/`: bản chọn từng mục.
- `PROJECT/`: build_v4.py, align_clone_v4.py, mix_v4.py, qc_v4.py, timeline_v4.json, voice_align_v4.json, mix_v4.json, NGU_QUYNH_PODCAST_VOICE_REVISED.edl.
- Các bản cũ (FINAL, REVISED v1, REVISED_V2, V2_VBEE) giữ nguyên. Nguồn source_clips không bị sửa.
