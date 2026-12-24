# Quy trình làm một tập podcast (từ Tập 3)

Áp dụng bài học ở `series/bai_hoc.md`. Đề cương 8 tập ở `series/de_cuong_series.md`.

## Khi anh Tuấn Anh gõ "Tập ?"

Claude tự lấy tập chưa làm kế tiếp trong đề cương, rồi làm 4 việc theo thứ tự:

1. **Phân tích chủ đề.** Đọc mô tả tập và các câu hỏi khai thác trong đề cương; liệt kê ý chính cần nói và những khẳng định cần nguồn.
2. **Tra và chốt nguồn.** Mỗi khẳng định kiến thức có ít nhất một nguồn ghi rõ url, ngày tra và nguồn đó xác nhận điều gì. Câu có con số cần 2 nguồn độc lập. Không tìm được nguồn thì viết lại cho chung hơn hoặc bỏ câu. Nội dung về quy trình của Ngư Quỳnh Foods chỉ dựa trên hồ sơ thương hiệu cung cấp.
3. **Viết kịch bản** vào `TAPn/script_tapn.json` theo mẫu `series/MAU_KICH_BAN.json`: hai nhân vật Bách (A) và Lan (B), 5–8 phút, mỗi câu ≤ 32 từ, chỉ toàn cảnh (`wide`) hoặc cận cảnh (`close`). Năm quy tắc từ góp ý 15/12/2026 (công cụ tự kiểm tra, vi phạm nặng thì không sinh prompt):
   - **Hook 3–5 giây đầu video** (`"hook": true`, 10–16 từ, có `tone`): câu hỏi hoặc câu bỏ lửng gây tò mò, không chào hỏi, đứng **trước logo**. Được nhìn ống kính. Ngay sau hook là thẻ logo ~3,5 giây, cả hai xong trước giây 10.
   - **Lời thoại như nói chuyện**: câu ngắn, ≥ 25% câu ≤ 8 từ (câu đáp kiểu "Ồ, vậy cơ à?"), có lời đệm (à, nhỉ, nhé, thế, ơi), dùng dấu … và dấu phẩy làm chỗ ngắt, không dùng từ văn viết (tuy nhiên, do đó, bên cạnh đó...). **Mọi câu có `tone`** (cảm xúc và cách nói); prompt sinh thêm cử chỉ, nét mặt, ngắt nghỉ và phản ứng của người nghe (khép môi).
   - **Giảm nhìn ống kính**: mặc định `gaze: partner` (nhìn người đối diện; cận cảnh quay mặt hơi nghiêng 15–20° về phía người kia). `gaze: camera` chỉ cho hook và câu outro, cận cảnh, tối đa 2 câu/tập.
   - **Outro**: câu cuối `"outro": true` hẹn sang tập kế. 10 giây cuối khung hình thu nhỏ sang trái, bên phải hiện ô đề xuất "Tập tiếp theo" (xem phần hậu kỳ).
   - **Đoạn kiến thức dài** (≥ 3 câu `claim` liền) phải có B-roll thực tế phủ ≥ 60% thời lượng, nhiều cảnh liền nhau trong một câu (mỗi cảnh có `view`: `wide` ruộng/toàn cảnh, `closeup` cận cảnh thân mía, `action` thu hoạch/công đoạn, `detail` chi tiết). Câu kiến thức dài (> 18 từ) nên có ≥ 2 cảnh.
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

## Sau khi Claude nhận clip (bộ hậu kỳ `tools/post/`)

Clip đặt trong `TAPn/clips/` (không đưa lên git). Ba lệnh, chạy theo thứ tự:

1. `python3 tools/post/intake.py TAPn`: kiểm tra từng clip mới (1920×1080, 24 fps, viền đen, khung đen, cắt cảnh trong clip, watermark), nghe lại lời bằng ASR và so với kịch bản (thiếu chữ, thừa chữ, lặp chữ, câu bị cắt cuối). Điền cột "đã nhận / đạt / ghi chú lỗi" trong `theo_doi_tapn.csv` và viết `TAPn/post/intake/BAO_CAO.md` liệt kê clip cần tạo lại.
2. `python3 tools/post/assemble.py TAPn`: xóa watermark ngôi sao từng clip (tự hiệu chỉnh độ phủ và vị trí), cắt mỗi câu từ 0,10 s trước chữ đầu đến 0,17 s sau chữ cuối (bỏ 0,4 s quay đầu ở đầu clip), chèn B-roll đúng cụm chèn (nhiều cảnh trong một câu thì nối tiếp, cảnh sau cắt cảnh trước), đặt **hook trước, thẻ logo sau hook**, ghép, thêm **khung đề xuất 10 giây cuối** (video thu nhỏ sang trái, ô "Tập tiếp theo" bên phải, nút Đăng ký có con trỏ bấm, mạng xã hội, thanh đếm ngược), trộn nhạc nền thấp hơn giọng 10 dB có né giọng, chuẩn −16 LUFS / −2 dBTP, sinh phụ đề SRT theo chữ kịch bản. Kết quả trong `TAPn/post/render/`.
3. `python3 tools/post/qc.py TAPn --asr`: kiểm tra bản dựng (kích thước, giải mã, khung đen, viền đen, đứng hình, watermark còn sót, độ to, đỉnh, khoảng lặng, khoảng trống giữa hai lượt lời, phụ đề, lời từng câu) và viết `QC_TAPn.md`. Chỉ bàn giao khi kết luận ĐẠT.

Mọi thông số (mức nhạc, độ to, ngưỡng khớp lời, vị trí watermark, thẻ logo, khung 10 giây cuối) nằm trong mục `post` và `limits` của `series/config.json`. Danh sách tập (để biết "tập tiếp theo" là gì) ở `series_episodes`.

### Nút bấm sang tập kế

Khung 10 giây cuối chỉ là hình. Sau khi dựng, `post/render/HUONG_DAN_DANG_TAPn.md` ghi từng bước gắn nút thật khi đăng (YouTube: Màn hình kết thúc → yếu tố Video, đúng giây bắt đầu và đúng vị trí ô vàng; Facebook, TikTok: ghim bình luận có link), kèm `end_screen_tapn.json` có tọa độ ô theo pixel và phần trăm.

### Logo và thiết kế intro/outro

Logo nằm ở `series/refs/logo.png` (bản trắng nền trong suốt, tách từ intro gốc của anh, chỉ dùng trên nền đỏ). Thiết kế thẻ logo và khung 10 giây cuối, kèm phân tích intro/outro cũ, ở `series/THIET_KE_INTRO_OUTRO.md`.

### Thêm khung đề xuất vào video đã dựng (Tập 1, 2)

`python3 tools/post/endcard.py outro VIDEO.mp4 --episode 1 --out VIDEO_moi.mp4` thêm đúng khung 10 giây cuối (kéo dài kết thúc bằng cách thu nhỏ hình, không cắt nội dung) mà không cần clip gốc.

Khi tập hoàn thành, bổ sung lỗi mới vào `series/bai_hoc.md` và đánh dấu tập là đã làm.

## Hướng nhìn, cử chỉ và khuôn kết (Tuấn Anh, 24/12/2026)

- Nói với khán giả (chào, mời xem, cảm ơn, câu gợi mở) thì nhìn ống kính. Nói với bạn dẫn (gọi tên, hỏi, trả lời, cảm ơn bạn dẫn) thì nhìn bạn dẫn. Một câu có cả hai phần thì chuyển hướng nhìn đúng ở cụm từ đó.
- Cử chỉ phải có lý do và gắn với một cụm từ: gật khi chào hoặc đồng ý, mở bàn tay khi mời, liếc xuống khi nhớ lại. Câu hỏi ngắn thì không cần cử chỉ. Mỗi câu một, hai cử chỉ là đủ.
- Dứt lời là đứng yên đến khung cuối.
- Khung đầu đã ở đúng tư thế, không quay đầu hay chớp mắt trước khi nói. Hai câu nối khung: tư thế cuối câu trước = tư thế đầu câu sau.
- Ghi từng câu trong `TAPn/dien_xuat_tapN.json`; `tools/prompt_v2.py` tự đọc file này, thiếu câu nào thì dừng.
- Quy tắc này thay cho quy tắc "không nhìn ống kính" trước đây.

## Bộ khung chuẩn (extension từ v2.20.0)
- Cảnh thoại tạo ở "Tạo ảnh động", mỗi cảnh mở bằng một ảnh gốc nét đúng tư thế: nhìn ống kính (`wide/A/B`) hoặc nhìn nhau (`wideF/closeAF/closeBF` trong `series/config.json`). Không cắt khung từ clip trước, vì clip nối sau mất nét dần.
- Tư thế đầu/cuối lấy từ `dien_xuat_tapN.json`; khung cuối cảnh trước phải cùng tư thế với ảnh mở cảnh sau.

## Giọng cảnh dẫn chứng phải là giọng Bách/Lan (user, 24/12/2026)
- Vids tự chọn giọng cho mỗi lần tạo, nên prompt chỉ làm giọng gần hơn, không bảo đảm giống hẳn. Tả giọng cố định của từng người nằm ở `series/config.json` › `speakers` › `voice` (theo số đo clip đối thoại thật); `prompt_v2.py` tự đưa vào mọi cảnh dẫn chứng.
- Cách chắc hơn: `prompt_v2.py --all --voiceover` sinh thêm `giong_dan_chung_tapN.json`: cùng những câu đó, nói ở phòng thu, cận cảnh đúng người dẫn, lưu thành `line_101.mp4` trở đi. Chỉ lấy tiếng, không đổi phân cảnh.
- Khi dựng: đặt `giong_dan_chung_tapN.json` cạnh `prompts_tapN.json` trong `TAPn/`, chép `line_1NN.mp4` vào `TAPn/clips/`, chạy `intake.py` rồi `assemble.py`. Cảnh nào có tiếng thu riêng thì dùng tiếng đó trên hình dẫn chứng; cảnh nào thiếu thì giữ giọng cũ và ghi lưu ý.
