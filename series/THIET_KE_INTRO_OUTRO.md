# Phân tích và thiết kế lại intro + outro podcast Ngư Quỳnh Foods

Nguồn: hai file anh Tuấn Anh gửi ngày 15/12/2026 (`NguQuynhFoods_Podcast_Intro.mp4`, `NguQuynhFoods_Podcast_Outro.mp4`).
Claude **không nghe được âm thanh**. Mọi nhận xét về hình dựa trên các khung hình tách từ video, nhận xét về tiếng chỉ dựa trên số đo độ to (LUFS, đỉnh) và vị trí các đoạn to nhỏ theo thời gian, không biết nhạc hay giọng đọc gì.

## 1. Intro cũ: đo được gì

| Hạng mục | Intro cũ |
|---|---|
| Thông số | 10,0 s, 1920×1080, 30 fps, AAC 48 kHz stereo |
| Diễn biến hình | 0–1 s mic hiện, 1–3 s sóng âm hai bên mic, ~3–4,2 s chữ PODCAST trượt vào (mic là chữ O), **logo Ngư Quỳnh Foods chỉ hiện ở ~4,2–4,5 s**, 4,5–9,5 s giữ tĩnh (logo + PODCAST + đường sóng chấm), 9,5–10 s mờ về đen |
| Âm thanh (chỉ số đo) | −12,4 LUFS, đỉnh **+1,4 dBFS (bị vỡ)**, có một cú to nhất ~4,3 s trùng lúc logo hiện, kết thúc nhỏ dần |
| Khung đen | 0–0,13 s và 9,83–9,97 s |
| Chữ | Không có tên tập, chỉ có "PODCAST" và logo |

Điểm mạnh: nhận diện rất rõ (nền đỏ có tâm sáng, chữ trắng đậm, mic làm chữ O, sóng âm), cú to khớp đúng nhịp logo hiện.
Điểm yếu:
1. Logo, thứ quan trọng nhất của thương hiệu, hiện ở **42% thời lượng**; nửa sau (~5 s) là hình tĩnh, dễ bị lướt qua.
2. Không có hook trước intro, 10 giây đầu video không cho người xem lý do ở lại.
3. Mọi tập giống hệt nhau, không có tên tập, người xem không biết mình đang xem tập nào.
4. Âm thanh vỡ đỉnh (+1,4 dBFS) và to hơn mức chuẩn series (−16 LUFS) khoảng 3,5 dB, to hơn outro khoảng 5 dB.
5. 30 fps trong khi bộ hậu kỳ và các clip dùng 24 fps (ghép sẽ giật nhẹ hoặc phải đổi tốc độ).
6. Mờ về đen cuối clip tạo khung đen, QC tự động sẽ báo.

## 2. Outro cũ: đo được gì

| Hạng mục | Outro cũ |
|---|---|
| Thông số | 12,0 s, 1920×1080, 30 fps |
| Diễn biến hình | ~1 s logo + "CẢM ƠN BẠN ĐÃ LẮNG NGHE", ~2 s nút ĐĂNG KÝ hiện, ~4–5 s con trỏ bấm nút, nút thành "ĐÃ ĐĂNG KÝ", ~5 s biểu tượng Facebook, YouTube, TikTok và nguquynh.com.vn; **từ ~6 s tới hết 12 s không đổi gì** |
| Âm thanh (chỉ số đo) | −17,5 LUFS, đỉnh −5,2 dBFS, có hai cú to ~0,8 s và ~7,3 s |
| Nội dung dẫn tiếp | Không có gợi ý xem tập khác, không có gì để bấm |

Điểm mạnh: lời cảm ơn rõ, nút đăng ký có con trỏ bấm rất đúng thói quen người xem, có kênh mạng xã hội và website.
Điểm yếu:
1. Không dẫn người xem sang tập kế, đây là chỗ giữ người xem lại kênh quan trọng nhất ở cuối video.
2. Nửa sau (~6 s) hình tĩnh.
3. Dài 12 s, màn hình kết thúc của YouTube chỉ cho 5–20 s và nên đặt yếu tố tại đúng khung cố định.
4. Chữ "THEO DÕI CHÚNG TÔI TẠI" và địa chỉ website nhỏ, khó đọc trên điện thoại.
5. Nền đen đầu clip (0–0,2 s).

## 3. Thiết kế mới (giữ nhận diện, bỏ phần thừa)

Nguyên tắc: **giữ** nền đỏ, chữ trắng đậm, mic làm chữ O, sóng âm, con trỏ bấm Đăng ký; **bỏ** thời gian chết; **thêm** hook, tên tập, ô bấm sang tập kế.

### 3.1 Cấu trúc video

`HOOK 3–5 s` → `thẻ logo 3,6 s` → nội dung → `khung kết thúc 10 s`. Hook cộng thẻ logo ≤ 9 s, chưa tới giây 10.

### 3.2 Thẻ logo (3,6 s, 24 fps), phát ngay sau hook

| Thời điểm | Hình |
|---|---|
| 0,0–0,5 s | Nền đỏ sáng dần (không đen), mic nảy lên giữa khung |
| 0,15–1,2 s | Sóng âm tỏa hai bên mic |
| 1,2–1,6 s | Sóng gom lại, mic thu nhỏ bay vào làm chữ O |
| 1,35–2,2 s | P-O-D-C-A-S-T trượt lên lần lượt |
| 2,0–2,5 s | **Logo Ngư Quỳnh Foods hiện ở 2,0 s** (cũ: 4,2 s) |
| 2,2–2,7 s | Đường sóng chấm dưới chữ PODCAST |
| 2,5–3,6 s | "TẬP N" và **tên tập**, giữ tới hết, cắt thẳng sang nội dung (không mờ về đen) |

### 3.3 Khung kết thúc (10 s, chồng lên 10 giây cuối của video)

Video đang chạy thu nhỏ sang trái, bên phải:
- Nhãn "TẬP TIẾP THEO" và **ô đề xuất** (số tập, tên tập, nút phát), viền sáng nhấp nháy để gây chú ý, dưới có dòng "Bấm vào khung này để xem tiếp". Tập cuối series thì thành "XEM LẠI TỪ ĐẦU".
- Nút **ĐĂNG KÝ** hiện ở 1,6 s, con trỏ bay tới, bấm ở 3,5 s, đổi thành "ĐÃ ĐĂNG KÝ" (giữ ý tưởng cũ nhưng sớm hơn ~1 s).
- "THEO DÕI CHÚNG TÔI TẠI", ba biểu tượng mạng xã hội, website nguquynh.com.vn (hiện từ 3,2 s).
- Góc trên trái: logo + tên series. Dưới video: "CẢM ƠN BẠN ĐÃ LẮNG NGHE" và thanh đếm ngược 10 s.
- Vị trí ô đề xuất cố định (1208, 230, rộng 640 cao 360 trên khung 1920×1080) để gắn yếu tố Video của YouTube đúng chỗ (xem `HUONG_DAN_DANG_TAPn.md` do `assemble.py` sinh).

### 3.4 Âm thanh (chưa làm được, cần anh quyết định)

Claude không nghe được nên chưa chọn nhạc cho phần này. Hai hướng:
- **A (khuyến nghị)**: dùng lại âm thanh intro/outro cũ của anh. Cần anh gửi file âm thanh riêng, rồi Claude cắt đúng 3,6 s (cú to khớp lúc logo hiện ở 2,0 s) và chuẩn về −16 LUFS, đỉnh ≤ −2 dBTP.
- **B**: dùng nhạc nền series `NHAC_NEN_SERIES_The_Color_of_the_Barrel_4m35s.mp3` đã cấu hình, bản dựng hiện để thẻ logo im lặng và nhạc nền chạy xuyên suốt.

Thẻ logo và khung kết thúc xuất ra khung 24 fps, đã khớp bộ hậu kỳ.

## 4. Cách tạo ra

- `series/refs/logo.png`: logo bản trắng nền trong suốt, **tách tự động từ khung hình intro gốc** của anh (414×155 px). Chỉ dùng trên nền đỏ (chữ FOODS trong vệt trắng là phần trong suốt, hiện màu nền đỏ). Nếu anh có file logo gốc (vector hoặc PNG lớn) thì thay vào cùng đường dẫn để hình nét hơn.
- `tools/post/endcard.py`: vẽ hoạt ảnh bằng code, `assemble.py` tự gọi. Chạy riêng: `python3 tools/post/endcard.py intro --episode 3 --out the_logo.mp4`, hoặc thêm khung kết thúc vào video đã dựng: `python3 tools/post/endcard.py outro VIDEO.mp4 --episode 1 --out VIDEO_moi.mp4`.
- Tên tập, tập tiếp theo, website lấy từ `series/config.json` (`series_episodes`, `website`).

## 5. Chưa làm / chưa kiểm được

- Chưa nghe được âm thanh gốc và chưa chọn âm thanh cho thẻ logo (mục 3.4).
- Biểu tượng Facebook, YouTube, TikTok và nút chuông vẽ đơn giản bằng code, chưa phải biểu tượng chính thức.
- Nút bấm thật phải gắn khi đăng; thử trên YouTube thật chưa làm được ở đây.
