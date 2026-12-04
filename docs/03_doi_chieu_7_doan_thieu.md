# ĐỐI CHIẾU 7 ĐOẠN THOẠI THIẾU TRONG JSON, KẾT LUẬN SAU KHI KIỂM TRA ĐỦ 49 CLIP (bản rà soát lần 2)
Trạng thái: **ĐÃ KẾT LUẬN.** JSON và DOCX được giữ nguyên, không thêm cảnh.

## Phương pháp
Không kết luận chỉ vì không thấy đoạn thoại trong 30 clip line. Cả **49 clip** (line_001–030, vd1–vd19; **vd14.mp4 = video.mp4**, 1 file duy nhất) được kiểm tra bằng 4 cách độc lập:
1. **ASR lượt 1** (faster-whisper medium) trên toàn bộ âm thanh từng clip, không gợi ý tên riêng.
2. **ASR lượt 2** (faster-whisper large-v3) trên toàn bộ âm thanh từng clip, chạy độc lập.
3. **So khớp nguyên văn bằng cửa sổ trượt**: mỗi đoạn trong 7 đoạn được so với transcript của 49 clip × 2 lượt. Ngoài ra dò thêm **từ khóa đặc trưng** của từng đoạn, ví dụ "mật mía", "bước ngoặt", "lan rộng", "thích nghi", "quay ngược thời gian", "văn hóa ẩm thực".
4. **Kiểm tra độ phủ lời**: mọi vùng có tiếng trong 49 clip (đo bằng năng lượng âm thanh) đều đã được giải thích bằng một đoạn DOCX khác, với điểm khớp từ 0,89 trở lên. Không còn vùng lời nào chưa xác định. Các tiếng ngắn sau câu là tiếng không lời: cả 2 lượt ASR không ghi nhận từ nào.

## Kết quả: KHÔNG có đoạn nào trong 7 đoạn xuất hiện trong 49 clip
Điểm khớp cao nhất là 0,39. Mọi kết quả dò từ khóa đều là từ dùng chung, nằm trong clip đã được xác định là đoạn DOCX khác (điểm khớp khoảng 1,0).

| Mã | Người nói | Cỡ cảnh DOCX | Nguyên văn DOCX | Vị trí cần chèn | Điểm khớp cao nhất trên 49 clip (và lý do) | Có trong video bổ sung? | File / Timecode | **Kết luận** |
|---|---|---|---|---|---|---|---|---|
| **2.4** | Lan | Toàn cảnh | Nghe thật thú vị! Vậy nếu quay ngược thời gian về New Guinea hàng nghìn năm trước, cây mía khi ấy trông sẽ như thế nào nhỉ? | sau 2.3 (vd13→vd14 = video.mp4), trước 2.5 (vd15) | 0,35: vd11 (là đoạn 1.8, chung cụm "như thế nào") | Không | – | **NHÓM A: cần quay bổ sung** |
| **2.11** | Bách | Toàn cảnh | Đúng vậy! Và đó cũng chính là một bước ngoặt quan trọng, đưa cây mía từ môi trường hoang dại trở thành cây trồng gắn bó với đời sống con người. | sau 2.10 (line_017) | 0,29: line_022 (là đoạn 3.7, chung "hoang dại") | Không | – | **NHÓM A: cần quay bổ sung** |
| **3.1** | Lan | Trung cảnh | Sau khi được thuần hóa ở New Guinea, cây mía đã lan rộng đến những vùng đất khác bằng cách nào vậy? | sau 2.11, trước 3.2 (line_018) | 0,38: line_019 (là đoạn 3.2, chung "những vùng đất khác") | Không | – | **NHÓM A: cần quay bổ sung** |
| **3.5** | Lan | Trung cảnh | Vậy chính sự lai tự nhiên ấy đã giúp cây mía có thêm những đặc tính mới, thích nghi tốt hơn với môi trường sống phải không? | sau 3.4 (line_021) | 0,12: line_022 (chung "thích nghi") | Không | – | **NHÓM A: cần quay bổ sung** |
| **3.6** | Bách | Cận → dẫn chứng | Đúng rồi! Qua quá trình lai tạo và chọn lọc lâu dài, cây mía ngày càng đa dạng hơn về đặc điểm sinh trưởng cũng như khả năng tích lũy đường. | sau 3.5, trước 3.7 (line_022) | 0,39: line_016 (là đoạn 2.9, chung "tích lũy đường") | Không | – | **NHÓM A: cần quay bổ sung** (kèm B-roll, nhóm C) |
| **4.3** | Lan | Cận cảnh | Bạn đang nhắc đến mật mía phải không? | sau 4.2 (line_025) | 0,38: line_005 / vd8 (là đoạn 1.5, chung "nhắc đến") | Không | – | **NHÓM A: cần quay bổ sung** |
| **4.4** | Bách | Cận → dẫn chứng | Chính là mật mía! Một nguyên liệu gắn liền với nhiều món ăn truyền thống và nét văn hóa ẩm thực của người Việt. | sau 4.3, trước 4.5 (line_026) | Không có kết quả nào. Cụm "mật mía" không xuất hiện trong clip nào | Không | – | **NHÓM A: cần quay bổ sung** (kèm B-roll, nhóm C) |

## 19 clip vd thực chất là gì
Các clip vd1–vd19 (vd14 = video.mp4) **không** chứa đoạn thiếu. Chúng là **bản quay thay thế hoặc bản tách** cho các đoạn đã có (1.1–2.8). Chi tiết ở `05_bang_doi_chieu_36_doan.md` và `07_bao_cao_tong_hop_49_clip.md`.

## Tách riêng 3 nhóm hạng mục cần bổ sung
Không gộp chung thành một danh sách.

### Nhóm A: 7 clip thoại cho 7 đoạn thiếu
Chính là 7 dòng ở bảng trên: A1 = 2.4, A2 = 2.11, A3 = 3.1, A4 = 3.5, A5 = 3.6, A6 = 4.3, A7 = 4.4. Tổng thời lượng ước tính khoảng 45,6s (chi tiết ở file 06 và file 07 mục 9).

### Nhóm B: 1 clip quay lại đoạn 4.2 (thay line_025)
| Đoạn | Clip hiện có | Lỗi (đã kiểm chứng bằng 2 ASR và mốc thời gian từng từ) | Clip thay thế trong 49 clip? | Đề xuất |
|---|---|---|---|---|
| 4.2 | line_025 (nguồn duy nhất, trạng thái CẦN THAY THẾ) | Mất cụm "liệu rất đặc biệt, với màu nâu" (7,24–7,42s, khoảng trống 0,18s không đủ chứa 7 chữ), lặp "đậm" (~9,1s) | Không | Quay lại đúng nguyên văn DOCX 4.2. line_025 chỉ giữ chỗ tạm |

### Nhóm C: B-roll và bản đồ
Xem bảng C1–C7 ở `07_bao_cao_tong_hop_49_clip.md` mục 9: 2.9, 3.8, 4.2, 4.5, bản đồ 3.2, và B-roll cho 3.6, 4.4 (phụ thuộc clip nhóm A).

### Không thuộc nhóm nào (đã có bản thay thế trong 49 clip)
| Đoạn | Clip lỗi (LOẠI) | Lỗi | Thay bằng |
|---|---|---|---|
| 1.1 | line_001 | Mất "một vị khách mời đã kết nối" | vd1 + vd2 (đủ lời) |
| 1.2 | line_002 | Mất "quê hương, mình luôn" | vd3 + vd4 (đủ lời) |
| 2.3 | line_011 | Chồng mờ; nghi đọc "di chuyển" thay "di truyền"; thừa "mía" | vd13 + vd14 (= video.mp4) |

Tôi không tự sửa lời, không tự thêm cảnh và không tự tạo hình.
