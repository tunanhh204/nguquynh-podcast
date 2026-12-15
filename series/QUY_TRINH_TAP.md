# Quy trình làm một tập podcast (từ Tập 3)

Áp dụng bài học ở `series/bai_hoc.md`. Đề cương 8 tập ở `series/de_cuong_series.md`.

## Khi anh Tuấn Anh gõ "Tập ?"

Claude tự lấy tập chưa làm kế tiếp trong đề cương, rồi làm 4 việc theo thứ tự:

1. **Phân tích chủ đề.** Đọc mô tả tập và các câu hỏi khai thác trong đề cương; liệt kê ý chính cần nói và những khẳng định cần nguồn.
2. **Tra và chốt nguồn.** Mỗi khẳng định kiến thức có ít nhất một nguồn ghi rõ url, ngày tra và nguồn đó xác nhận điều gì. Câu có con số cần 2 nguồn độc lập. Không tìm được nguồn thì viết lại cho chung hơn hoặc bỏ câu. Nội dung về quy trình của Ngư Quỳnh Foods chỉ dựa trên hồ sơ thương hiệu cung cấp.
3. **Viết kịch bản** vào `TAPn/script_tapn.json` theo mẫu `series/MAU_KICH_BAN.json`: hai nhân vật Bách (A) và Lan (B), 5–8 phút, mỗi câu ≤ 32 từ, chỉ toàn cảnh (`wide`) hoặc cận cảnh (`close`), B-roll gắn vào câu cần dẫn chứng.
4. **Sinh prompt**: `python3 tools/build_episode.py TAPn/script_tapn.json`. Công cụ từ chối sinh nếu còn lỗi (câu khẳng định thiếu nguồn, câu quá dài, cỡ cảnh sai, cụm chèn B-roll không có trong lời). Kết quả:
   - `prompts_tapn.json`: nạp vào extension Google Vids.
   - `kich_ban_tapn.docx`: để anh đọc và duyệt.
   - `theo_doi_tapn.csv`: bảng theo dõi từng clip.

Anh duyệt kịch bản trước khi tạo clip. Mọi chỉnh sửa lời thoại đều sửa trong file JSON rồi sinh lại, không sửa trực tiếp trong DOCX.

## Checklist anh tự kiểm tra trước khi gửi clip

- [ ] Tên file đúng `line_NNN.mp4` theo bảng theo dõi, tất cả trong thư mục `TAPn`.
- [ ] Clip thoại: nói đủ và đúng từng chữ, không lặp, không mất chữ ở cuối câu.
- [ ] Người nghe khép môi suốt clip, kể cả giây cuối.
- [ ] Đúng cỡ cảnh (toàn cảnh 2 người hoặc cận 1 người), đúng trang phục, không ai nhìn thẳng vào ống kính lúc đầu clip.
- [ ] B-roll: một shot liền, không viền đen, không chồng mờ, không chữ, không người nói.
- [ ] Clip lỗi thì tạo lại bằng biến thể prompt khác, không gửi lại prompt y hệt.
- [ ] Đánh dấu cột "đã tạo" trong bảng theo dõi; gửi mỗi đợt tối đa 5 clip, không nén ZIP.

## Sau khi Claude nhận clip

Đối chiếu từng clip với kịch bản (ASR), đánh dấu cột "đã nhận / đạt" và ghi lỗi vào bảng theo dõi, rồi dựng theo bộ công cụ hậu kỳ dùng chung (bước 3 của kế hoạch). Khi tập hoàn thành, bổ sung lỗi mới vào `series/bai_hoc.md` và đánh dấu tập là đã làm.
