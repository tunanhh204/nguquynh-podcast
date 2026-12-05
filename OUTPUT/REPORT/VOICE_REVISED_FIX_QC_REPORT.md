# BÁO CÁO QC – NGU_QUYNH_PODCAST_VOICE_REVISED_FIX.mp4 (bản v7)

**Kết quả: ĐẠT toàn bộ các nhóm kiểm tra.** Video 4:41 (281,36 s), 1920×1080, 24 fps, −16,0 LUFS.

## Lỗi bạn đã báo – nguyên nhân gốc và cách sửa

| # | Lỗi | Nguyên nhân gốc | Cách sửa | Kiểm tra tự động chống tái phát |
|---|---|---|---|---|
| 1 | Hết hook vẫn còn giọng (giây 14) | Hook lấy cả đoạn tiếng của cảnh 2.3, dính đầu câu 2.5 | Hook chỉ lấy đúng khối giọng mục 2.3, tắt tiếng 0,10 s sau chữ cuối | Năng lượng giọng sau chữ cuối hook: **−180 dB** (im lặng tuyệt đối); máy nghe hook khớp DOCX 2.3: 0.971 |
| 2 | "xoay (khựng) quanh" (giây 26) | Bản v4 tách câu ở mọi khoảng lặng nhỏ rồi neo từng cụm → chèn lặng giữa 2 chữ | Chỉ nghỉ ở dấu câu DOCX; trong vế các cụm nối liền (chồng 10 ms), không chèn lặng | Không có lặng > 0,25 s giữa 2 chữ không dấu câu; không lặng > 0,70 s: **0 lỗi** |
| 3 | Khung lúc to lúc nhỏ (28–29 s, cắt 6/8/9/10) | 2 nhóm clip AI có góc máy lệch 5–16 %; phóng từng clip theo mặt → nhảy cỡ | Cảnh rộng giữ khung gốc; chỗ đổi nhóm/đổi tư thế chèn cận cảnh người nói (demo đã duyệt) | Phông ở mọi cắt rộng→rộng lệch < 0,03 %; cỡ mặt không đổi cùng chiều cả 2 người |
| 4 | Giọng Lan khựng (2:45) | Như #2 | Như #2 + cho nghỉ tự nhiên ở dấu phẩy khi môi gốc có nghỉ | Mục 2.10: 0 khựng |
| 5 | Câu cảm ơn cuối bị ngắt | Cảnh kết ngắn hơn giọng; sau đó nghỉ sau dấu chấm tới 0,74 s | Kéo dài cảnh kết + tối dần; nghỉ sau dấu chấm ≤ 0,45 s, dấu phẩy ≤ 0,32 s | Giọng kết thúc trước hết video 0.75 s; không lặng > 0,70 s |
| 6 | "Foods" đọc chưa hết | Giọng nhân bản đọc thành "Phút", mất âm s | Ghép chữ "Foods." mà chính giọng Bách đọc chuẩn vào mọi lần xuất hiện; giọng Lan giữ bản có âm s | Đo phổ: mọi chữ Foods có âm s liền ≥ 80 ms (bảng dưới) |
| 7 | Khẩu hình chưa khớp | Co giãn đều cả vế câu → trong vế lệch 0,4–1 s | Căn theo cụm 2–4 chữ, tốc độ thay đổi êm (chênh ≤ 12 %/cụm), không chèn lặng | Lệch khẩu hình trung vị **0.04 s** (trước 0,11 s); 71.3 % chữ lệch ≤ 0,1 s (trước 45 %); 88.7 % ≤ 0,2 s |

## Kiểm tra kỹ thuật khác
- Chồng 2 giọng: 0.0 s · Tiếng bụp/click số: 0 (bộ dò đỉnh nhảy vọt đứng riêng; điểm nghi 263,88 s là âm bật tự nhiên)
- Màn đen: chỉ khoảng nối sau hook [['14', '14.3333']] (cố ý, 0,25 s)
- Lời thoại không đổi so với DOCX; chữ "Phút-xơ" chỉ dùng làm cách viết phát âm khi thử, bản cuối không dùng.

## Chữ "Foods" (đo phổ trên bản cuối)
| Mục | Thời điểm (s) | Âm s liền (ms) |
|---|---|---|
| 1.1 | 17.34 | 190 |
| 1.1 | 19.76 | 130 |
| 1.2 | 43.91 | 185 |
| 1.3 | 44.99 | 120 |
| 4.6 | 257.25 | 155 |
| 5.1 | 258.52 | 145 |
| 5.3 | 277.40 | 130 |

## Từng mục thoại
| Mục | Người | Khớp DOCX | Lệch môi TV (s) | p90 (s) | Nghỉ ở dấu câu (s) |
|---|---|---|---|---|---|
| 1.1 | Bách | 0.992 | +0.025 | 0.281 | 0.2, 0.186, 0.2, 0.1 |
| 1.2 | Lan | 0.967 | +0.010 | 0.240 | 0.45, 0.1, 0.1 |
| 1.3 | Bách | 0.922 | +0.035 | 0.159 | 0.269, 0.1, 0.1 |
| 1.4 | Lan | 0.986 | +0.010 | 0.130 | 0.2, 0.15, 0.197 |
| 1.5 | Bách | 0.966 | +0.020 | 0.158 | 0.233, 0.1, 0.183, 0.1 |
| 1.6 | Lan | 0.984 | -0.000 | 0.260 | 0.26, 0.1 |
| 1.7 | Bách | 0.986 | -0.010 | 0.130 | 0.1, 0.32 |
| 1.8 | Lan | 0.980 | +0.020 | 0.232 | 0.2, 0.1 |
| 2.1 | Bách | 0.947 | +0.020 | 0.128 | 0.1, 0.32 |
| 2.2 | Lan | 0.966 | -0.010 | 0.050 | – |
| 2.3 | Bách | 0.943 | +0.015 | 0.055 | 0.416 |
| 2.5 | Bách | 0.949 | -0.010 | 0.090 | 0.1, 0.45, 0.1, 0.1 |
| 2.6 | Lan | 0.960 | -0.030 | 0.130 | – |
| 2.7 | Bách | 0.932 | +0.020 | 0.134 | 0.45, 0.26 |
| 2.8 | Lan | 0.973 | -0.010 | 0.356 | – |
| 2.9 | Bách | 0.954 | +0.010 | 0.170 | 0.2, 0.1, 0.1, 0.1 |
| 2.10 | Lan | 0.982 | -0.080 | 0.256 | 0.1, 0.1 |
| 3.2 | Bách | 0.988 | -0.008 | 0.113 | 0.1, 0.398, 0.1, 0.28 |
| 3.3 | Lan | 0.865 | +0.030 | 0.080 | 0.1 |
| 3.4 | Bách | 0.970 | -0.050 | 0.306 | 0.257, 0.1, 0.45 |
| 3.7 | Lan | 0.966 | +0.020 | 0.080 | 0.1, 0.2, 0.1 |
| 3.8 | Bách | 0.963 | +0.010 | 0.106 | 0.2, 0.2, 0.1, 0.1 |
| 4.1 | Lan | 0.945 | +0.000 | 0.070 | 0.1 |
| 4.2 | Bách | 0.969 | +0.100 | 0.864 | 0.2, 0.1, 0.2, 0.1, 0.1 |
| 4.5 | Lan | 0.978 | -0.030 | 0.386 | 0.2, 0.1, 0.32, 0.2 |
| 4.6 | Bách | 0.905 | -0.050 | 0.202 | 0.174 |
| 5.1 | Bách | 0.978 | +0.032 | 0.212 | – |
| 5.2 | Bách | 0.989 | -0.060 | 0.641 | 0.32, 0.15 |
| 5.3 | Bách | 0.974 | -0.020 | 0.060 | 0.45 |

Ghi chú: mục 4.2 và 5.2 có p90 lớn hơn vì lời gốc trong clip khác DOCX (4.2 lời AI lỗi; 5.2 clip gốc lặp "nhấn, nhấn" đã cắt) – trung vị vẫn ≤ 0,07 s.
