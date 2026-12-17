# Tập 3 – Kịch bản chốt V2.1-CHOT: báo cáo tiền kỳ

Trạng thái: kịch bản chốt, được phép sinh prompt thử cho 4.1–4.4 + B-roll. CHƯA sinh prompt cả tập. V1, V2, V2.1 nháp giữ nguyên.

## 1. Quyết định đã áp dụng
1. Bỏ chuyện anh Yên (5.5, 5.6), lưu ở `HO_SO_NGHIEN_CUU_LUU.md`. 2. Chi tiết định tính một nguồn: giữ, luôn nói đúng phạm vi ("báo kể", "em đọc thấy", tên địa danh); không đưa số liệu thiếu kiểm chứng lên caption; Tân Đại Đường chỉ ở hồ sơ. 3. Ảnh cận Bách cũ dùng cho cụm thử. 4. Nhóm C ưu tiên quay thật; AI chỉ bổ sung, có chú thích minh họa, không giả danh. 5. Màn kết 10 giây riêng (đuôi nối thêm). 6. Nhạc nền series tạm cho logo và outro. 7–8. Giữ độ dài và tỷ lệ hiện tại.

## 2. Sửa lời thoại (10 câu đổi, 2 câu bỏ): xem `so_sanh_nhap_sang_chot.csv`
- 3.7: bỏ hoàn toàn số giờ; "mỗi nơi một kiểu, không có mốc chung" rồi dẫn sang 4.1–4.3 (nhận biết mật tới độ).
- 5.1: số "hàng trăm hộ" ở Nghĩa Hưng: hai bài 2025 (Đại Đoàn Kết, VnExpress) cùng ghi "hàng trăm hộ, khoảng 150 cơ sở lớn", không chứng minh được độc lập → chuyển thành "vẫn còn nhiều hộ nấu mật, làm đường phên".
- 1.1, 1.4, 3.2, 4.3, 5.2 bớt văn viết. Thán từ và ba chấm không bị cấm; bộ kiểm tra chỉ cảnh báo khi lạm dụng (ngưỡng cũ giữ nguyên, hiện 0 cảnh báo).

## 3. Chênh lệch 0,9 giây: nguyên nhân và cách sửa
Bản nháp: lời thoại 224,6 + khoảng đáp 13,8 = 238,4 s, nhưng timeline ghi 239,3 s. Nguyên nhân: mỗi câu làm tròn 0,1 s rồi mới cộng, 42 câu tích lũy 0,9 s. Đã sửa `script_v2.py`: làm tròn từng câu trước khi cộng, thêm kiểm tra tự động "lời thoại + khoảng đáp = timeline" và "tổng từng câu = tổng timeline". Bản chốt: 206,4 + 13,0 = 219,4 s, khớp tuyệt đối. Thử cài lỗi lệch 0,9 s: bị bắt.

## 4. Số liệu timeline V2.1-CHOT (một định nghĩa)
| Chỉ số | Giá trị |
|---|---|
| Số câu / số từ | 40 câu / 535 từ (ước tính 2,8 từ/giây, chỉ để dự toán) |
| Nội dung chính (hook + thoại + khoảng đáp) | 219,4 s (3:39) |
| + logo 3,6 s | 223,0 s |
| + màn kết riêng 10 s (quyết định 5) | 233,0 s (3:53) |
| Độ phủ B-roll DỰ KIẾN | 56,9% (124,8 s). Đây là kế hoạch phủ trên timeline, chưa phải tỷ lệ tư liệu quay thật; chưa có tư liệu nào được xác nhận |
| Cận / toàn | 22,7% / 20,5% thời lượng; 11/40 câu toàn cảnh |
| Clip nguồn thoại / B-roll (độ dài cần tạo, không phải độ dài dùng) | 238,4 s / 184,8 s |
Thời lượng ngắn hơn "khoảng 4 phút" của anh 6 giây ở bản có logo, không độn thêm. Màn kết riêng làm tổng 3:53.
Lưu ý pipeline: `endcard.apply_outro` hiện PHỦ màn kết lên 10 s cuối. Chọn đuôi riêng nghĩa là phải thêm chế độ "nối đuôi" (chưa làm, chưa cần cho cụm thử).

## 5. Công cụ
- `tools/script_v2.py` (derive/check/export): thêm 2 kiểm tra tổng. Bản chốt: 40 câu, 0 lỗi, 0 cảnh báo.
- Thử lỗi cố ý đợt này (5 trường hợp, đều bị bắt): sửa lời không derive; tổng lệch 0,9 s; số chưa khai báo; từ nhấn không có trong lời; nhìn camera ngoài outro. (12 trường hợp đợt trước vẫn áp dụng.)
- `tools/prompt_v2.py` (mới): sinh prompt Standard V2 cho câu được chọn; từ chối chạy nếu check còn lỗi; từ chối câu nhìn camera không phải outro.
- `series/config.json`: `max_camera_lines` 2 → 1.
- Prompt V2: OUTPUT CONTRACT, REFERENCE/IDENTITY LOCK, STUDIO/WARDROBE LOCK, SPEAKER LOCK (người nghe khép môi), EYE LINE, CAMERA LOCK, SCRIPT LOCK (nguyên văn), ngữ cảnh trước/sau (ghi rõ KHÔNG đọc), NATURAL CONVERSATION & EMOTIONAL DELIVERY (mục đích, từ nhấn, nhịp ngắt gợi ý), AUDIO, NEGATIVE. Không có câu "xong trong N giây", không có "0,5 s im lặng", không ép tốc độ; cử chỉ chỉ khi có dữ liệu.
- Schema extension giữ nguyên các khóa cũ; thêm khóa `performance`, `rights_class` (extension bỏ qua khóa lạ, theo đọc code). CHƯA thử trong Google Vids thật.

## 6. Prompt thử (`TAP3/THU_4_1_4_4/`)
6 clip: 4.1 (toàn, Bách, 6 s) · 4.2 (cận Lan, 7 s) · 4.3 (cận Bách, 9 s) · 4.4 (toàn, Lan, 4 s) · 2 B-roll C02 (màu mật chảy), C03 (độ sánh trên muôi) cho trigger "màu", "độ sánh" của 4.3. C04 ("thơm") bỏ khỏi cụm thử vì extension cảnh báo 3 cảnh dẫn chứng liền nhau làm mất mạch podcast; prompt C04 vẫn sinh được khi cần. Cụm thoại ≈ 23,1 s trên timeline.
- Các B-roll này là AI_RECONSTRUCTION, minh họa chung, không địa điểm hay người thật. Anh ưu tiên quay thật nhóm C: anh có thể bỏ 3 clip này và thay bằng tư liệu thật ở bước dựng, hoặc dùng để thử khớp nhịp.
- Ảnh tham chiếu: toan_canh.png, bach_can_canh.png (cũ), lan_can_canh.png.

## 7. Kế hoạch dựng thử (sau khi có clip)
A: chỉ hội thoại studio, không B-roll. B: có B-roll, âm môi trường, nhạc nền series. Cùng bộ clip. Đánh giá cả cụm: giọng, biểu cảm, nhịp đáp, ánh nhìn, khớp môi, nhất quán nhân vật, chuyển cảnh.

## 8. Kết quả kiểm tra tiền kỳ
| Hạng mục | Kết quả |
|---|---|
| Kiểm tra tự động kịch bản | PASS (0 lỗi, 0 cảnh báo; chỉ xác nhận cấu trúc dữ liệu) |
| Dữ liệu dẫn xuất sinh lại sau khi bỏ 5.5–5.6 | PASS (derive + check) |
| Tổng timeline khớp | PASS |
| Prompt không chứa "xong trong N giây" / "im lặng 0,5 s" | PASS (quét chuỗi) |
| Nghe và xem clip, khớp môi, ánh nhìn, nhất quán nhân vật | NOT TESTED (chưa có clip) |
| ASR đối chiếu lời thoại | NOT TESTED (huggingface.co bị chặn). Sẽ đối chiếu thủ công riêng, ghi rõ là thủ công |
| Nhập prompt vào extension / Google Vids thật | NOT TESTED |
| Quyền sử dụng và nội dung stock nhóm C | NOT TESTED (chưa chọn clip) |
| Ảnh cận Bách cũ khớp toàn cảnh mới | Đã so mắt thường ảnh cắt, cùng người, tóc, áo; ảnh cắt quá mờ để đối chiếu chi tiết. Khóa chính thức sau khi xem clip thử |

## 9. Việc anh cần làm tiếp
Tạo 6 clip theo `prompts_tap3_thu.json` (hoặc chỉ 4 clip thoại), bấm "Dùng" từng clip, gửi lại. Em sẽ intake, dựng hai bản A/B, làm bảng đối chiếu lời thoại thủ công và báo lỗi.
