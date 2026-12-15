# Bài học rút ra từ Tập 1 và Tập 2

Nguồn tổng hợp: báo cáo QC Tập 1 (`OUTPUT/REPORT/`), tài liệu đối chiếu (`docs/02–07`), kịch bản và hậu kỳ Tập 2 (`TAP2/`), và 50 lần sửa trong lịch sử repo (05–10/12/2026).

## A. Khâu kịch bản và dẫn chứng

| # | Lỗi đã gặp | Hậu quả | Cách tránh từ Tập 3 |
|---|---|---|---|
| A1 | Tập 1: DOCX và JSON prompt ghi cỡ cảnh khác nhau ở 18 cảnh | Phải viết cả một bảng đối chiếu, nhiều cảnh không dựng đúng ý | Chỉ một nguồn sự thật: kịch bản và prompt sinh từ cùng một file JSON |
| A2 | Tập 2: 4 câu (2.2, 2.3, 2.6, 5.3) ghi "CHƯA có nguồn trực tiếp" nhưng vẫn đưa đi quay | Có câu khẳng định chưa kiểm chứng trong video đã đăng | Câu nào chưa có nguồn thì viết lại cho chung hơn hoặc bỏ, **trước khi** viết prompt. Không quay câu chưa xác minh |
| A3 | Tập 1: bảng đối chiếu ghi nhầm "dần dần" là lời gốc, nên bỏ sót lỗi lặp chữ | Lỗi lọt qua vòng kiểm tra đầu | Lời thoại chốt ở một file duy nhất, mọi bước đối chiếu đọc từ file đó |
| A4 | Bản đồ dẫn chứng tô nhầm Borneo là "châu Á lục địa" | Sai kiến thức địa lý trên hình | Mọi hình dẫn chứng (bản đồ, số liệu) có một dòng nguồn và được soát riêng |

## B. Khâu viết prompt Google Vids

| # | Lỗi đã gặp | Hậu quả | Cách tránh |
|---|---|---|---|
| B1 | Câu thoại dài hơn 10 giây | AI nói mất chữ, lặp chữ (line_001, 002, 025, 023, 029), phải quay lại 8 câu | Mỗi clip ≤ 10 giây, tối đa khoảng 30 từ; câu dài tách thành 2 clip có điểm tách ở dấu câu |
| B2 | Người nghe mấp máy môi hoặc cười mở miệng cuối clip (vd12, line_027) | Phải cắt bớt hoặc bỏ clip | Giữ "SPEAKER LOCK" của Tập 2 (người nghe khép môi suốt clip) và cắt 0,5 giây cuối khi dựng |
| B3 | Clip mở đầu bằng 0,4 giây hai người nhìn camera rồi quay đầu | Mọi điểm vào phải dời sau động tác này | Dặn trong prompt: vào thẳng tư thế nói, có 0,5 giây lặng đầu và cuối |
| B4 | Cỡ cảnh lệch: "trung cảnh 1 người" không bao giờ ra đúng; hai nhóm clip toàn cảnh lệch góc máy 5–16% | Khung hình to nhỏ khi nối cảnh, phải crop từng clip | Chỉ dùng 2 cỡ: toàn cảnh khóa theo `toan_canh.png` và cận cảnh khóa theo ảnh từng người (đã áp dụng ở Tập 2) |
| B5 | Trang phục Lan đổi nhiều lần (trắng → xanh bạc hà → xanh trời) | Phải làm lại ảnh tham chiếu và prompt giữa chừng | Chốt bộ 3 ảnh tham chiếu cho cả series; không đổi trang phục giữa các tập trừ khi bạn muốn |
| B6 | B-roll AI có viền đen (line_012, 019), chồng mờ 2 lớp (line_011), cắt cảnh giữa clip | Phải thay bằng hình khác | Prompt B-roll: 1 shot liền, không chuyển cảnh, không letterbox; B-roll tách riêng, không lồng trong clip thoại |
| B7 | Prompt ghi 1280×720 trong khi Google Vids xuất 1920×1080 | Tính khung crop sai lúc đầu | Ghi đúng 1920×1080, 16:9, 24 fps |
| B8 | Thiếu 7 câu thoại và 6 cảnh dẫn chứng ở Tập 1 vì clip không được tạo | Bản đầu tiên không đủ kịch bản | Kèm bảng theo dõi: mỗi câu một dòng, có cột "đã tạo / đã nhận / đạt" |

## C. Khâu tạo và gửi clip (extension Google Vids)

| # | Lỗi đã gặp | Cách tránh |
|---|---|---|
| C1 | Tên file lộn xộn (hậu tố "(1)", tên "PodcastStudio_", lưu ngoài thư mục) | Tên file cố định `tapN_line_NNN.mp4`, một thư mục cho mỗi tập |
| C2 | Gửi lại prompt giống hệt khi tạo lại, ra lỗi y như cũ | Mỗi lần tạo lại phải có biến thể prompt; giữ nhiều bản (take) cho mỗi câu để chọn |
| C3 | Tự đổi cỡ cảnh khi tạo lại | Cỡ cảnh khóa theo JSON, không tự đổi |

## D. Khâu hậu kỳ

| # | Lỗi đã gặp | Cách tránh |
|---|---|---|
| D1 | Giọng nhân bản đọc "Foods" thành "Phút"; giọng Vbee chèn quảng cáo vbee.vn vào file | Kiểm tra từ khóa thương hiệu và quét quảng cáo trong mọi file giọng trước khi dựng |
| D2 | Giọng bị khựng giữa câu do tách ở mọi khoảng lặng nhỏ | Chỉ nghỉ ở dấu câu; nghỉ sau dấu chấm ≤ 0,45 s, dấu phẩy ≤ 0,32 s |
| D3 | Khẩu hình lệch 0,4–1 giây khi co giãn cả câu | Căn theo cụm 2–4 chữ (đạt lệch trung vị 0,04 s ở Tập 1) |
| D4 | Nhạc nền phần giữa quá nhỏ (−20,7 dB), gần như mất | Nhạc nằm dưới giọng 8–12 dB, có né giọng nhẹ |
| D5 | Lúc đầu để nguyên watermark AI, sau đó phải xóa ngôi sao góc phải dưới | Chốt từ đầu: xóa watermark, chạy script quét watermark còn sót trước khi xuất |
| D6 | Punch-in giả 1,15× và hiệu ứng hòa tan bị góp ý | Cắt thẳng; hiệu ứng chỉ ở cảnh dẫn chứng |
| D7 | Khoảng trống giữa hai lượt lời tới 2,5 giây | Mỗi lượt vào trước chữ đầu ~0,1 s, ra sau chữ cuối ~0,17 s |
| D8 | Tiếng dài hơn hình 1 khung làm lệch cả phần sau | Giới hạn điểm ra không vượt độ dài hình nguồn |
| D9 | Mỗi tập viết script dựng riêng (Tập 1 `build_edit.py`, Tập 2 `TAP2/POST/*.py`), đường dẫn cứng | Gộp thành một bộ công cụ dùng chung, chỉ đổi file cấu hình theo tập |

## E. Năm quy tắc quan trọng nhất cho Tập 3

1. Mỗi câu khẳng định có nguồn ghi rõ, hoặc được viết lại cho chung, trước khi viết prompt.
2. Một file JSON duy nhất sinh ra cả kịch bản DOCX và prompt.
3. Mỗi clip ≤ 10 giây, chỉ 2 cỡ cảnh, ảnh tham chiếu và trang phục khóa cho cả series.
4. B-roll là clip riêng, 1 shot liền, không viền đen; bảng theo dõi đủ mọi câu và cảnh.
5. Hậu kỳ dùng chung một bộ công cụ, kèm QC tự động: đủ lời, khẩu hình, watermark, độ to −16 LUFS, xuất 1920×1080.

## F. Góp ý sau khi xem Tập 1–2 (15/12/2026), áp dụng từ Tập 3

| # | Góp ý | Cách công cụ xử lý |
|---|---|---|
| F1 | Intro 10 giây đầu dễ bị lướt qua | Hook 3–5 giây gây tò mò đứng trước, rồi thẻ logo ~3,5 giây (`hook: true`, bị chặn nếu thiếu hoặc không 3–5 giây hoặc là lời chào; QC đo lại trên bản dựng) |
| F2 | Lời thoại như đọc kịch bản, thiếu biểu cảm và ngắt nghỉ | `tone` bắt buộc mỗi câu; prompt thêm cách nói, nét mặt, cử chỉ, ngắt nghỉ ở dấu phẩy và …, phản ứng người nghe; cảnh báo khi câu dài, ít câu đáp ngắn, ít lời đệm, có từ văn viết |
| F3 | Góc máy không tự nhiên, nhìn ống kính nhiều | Mặc định nhìn người đối diện, cận cảnh nghiêng mặt 15–20°, phủ định "nhìn ống kính" trong prompt; chỉ hook và outro được nhìn ống kính (tối đa 2 câu). Chưa có công cụ tự đo hướng nhìn: anh kiểm bằng mắt khi nhận clip |
| F4 | 10 giây cuối chưa dẫn sang tập sau | Khung đề xuất tự ghép vào 10 giây cuối, có hướng dẫn gắn nút bấm khi đăng; câu cuối bắt buộc là lời hẹn tập sau |
| F5 | Đoạn giải thích kiến thức dài cần nhiều hình thực tế | Đoạn ≥ 3 câu kiến thức phải phủ B-roll ≥ 60%, nhiều cảnh nối nhau trong một câu, đa dạng `view` (ruộng, cận thân mía, thu hoạch, chi tiết); QC đo độ phủ |

**Dựng lại Tập 1, 2**: khung đề xuất thêm được ngay bằng `tools/post/endcard.py outro`. Hook và thẻ logo cần clip mới hoặc chọn một câu hay có sẵn trong tập làm hook, nên chỉ làm khi anh muốn dựng lại bản đầy đủ.
