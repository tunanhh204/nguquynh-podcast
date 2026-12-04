# BẢNG 18 CẢNH MÂU THUẪN CỠ CẢNH DOCX ↔ JSON, ĐỐI CHIẾU VỚI CLIP THỰC TẾ (bản rà soát lần 2)
Trạng thái: **ĐÃ ĐỐI CHIẾU VỚI 49/49 CLIP.** Đây là đề xuất để anh/chị chốt, chưa dựng.
Bảng không mặc định DOCX hay JSON luôn đúng. Mỗi cảnh được xét theo clip thực sự có, nhịp với cảnh trước và sau, và chất lượng khẩu hình.

## Cỡ cảnh thực tế có trong 49 clip (đã xem từng clip)
| Cỡ cảnh thực tế | Clip |
|---|---|
| Toàn cảnh 2 người | line_001–004, 007; vd1–7, vd10 |
| Trung cảnh 2 người (cả 2 trong khung) | line_005, 006, 010, 016, 017, 020, 023, 027, 029; vd8, vd9, vd12 |
| Trung cận 1 người (ngang eo, gọi là "cận cảnh" trong JSON) | Lan: line_008, 013, 015, 022, 024, 026 · Bách: line_014, 025, 028, 030 |
| **Cận cảnh thật** 1 người (vai trở lên) | Lan: vd11, vd16, vd19 · Bách: vd13, vd17 |
| B-roll dẫn chứng | line_009, 011, 012, 018, 019, 021; vd14 (= video.mp4), vd15, vd18 |

Hệ quả:
- **Không có** clip "trung cảnh 1 người" nào (JSON yêu cầu "chỉ một người trong khung" cho trung cảnh). Mọi clip trung cảnh đều có cả hai người.
- Nguồn là 1920×1080 (không phải 1280×720 như JSON ghi). Mọi phép cắt khung đều phải giữ tỉ lệ 16:9 (ví dụ cắt 1536×864 rồi phóng 1,25 lần). Về kỹ thuật, có thể cắt khung trung cận thành cận (phóng khoảng 1,3 lần) hoặc cắt trung cảnh 2 người thành 1 người (phóng khoảng 1,6–1,8 lần, hình mềm đi rõ). **Không tự áp dụng.** Chỉ làm nếu anh/chị yêu cầu, và phải ghi chú.
- Không thể tạo cỡ cảnh rộng hơn clip gốc.

## Bảng đánh giá
Ký hiệu cột "Clip thực tế có": ✅ đúng cỡ yêu cầu · ≈ gần đúng · ❌ không có.

| # | Cảnh JSON | Đoạn DOCX | Yêu cầu JSON | Yêu cầu DOCX | Clip thực tế có | JSON đạt? | DOCX đạt? | Đánh giá theo clip thực tế | **Đề xuất** |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 05 | 1.5 Bách | Trung cảnh 1 người | Toàn cảnh | line_005, vd8: trung cảnh **2 người** | ≈ (đúng cỡ, sai số người) | ❌ | Không có toàn cảnh nào cho câu này. Trung cảnh 2 người là lựa chọn duy nhất, đồng thời đổi nhịp sau khoảng 50s toàn cảnh. | **Trung cảnh 2 người** (vd8, khẩu hình r=0,45 so với line_005 r=0,38) |
| 2 | 08 | 1.8 Lan | Cận cảnh | Toàn cảnh | line_008 trung cận, **vd11 cận thật** | ✅ (vd11) | ❌ | Không có toàn cảnh. vd11 nhấn biểu cảm ngạc nhiên, khẩu hình tốt nhất (r=0,71). | **JSON: vd11** |
| 3 | 09 | 2.1 Bách | Dẫn chứng thuần | Cận Bách → dẫn chứng | Chỉ line_009 (B-roll). Không có clip Bách nói câu này | ✅ | ❌ | Không dựng được phần mở bằng mặt Bách. | **JSON: line_009** |
| 4 | 11 | 2.3 Bách | Dẫn chứng thuần | Cận Bách → dẫn chứng | line_011 (B-roll thuần, lỗi chồng mờ 6,5–10s) · **vd13 (cận Bách câu 1) + vd14 = video.mp4 (B-roll lab, câu 2)** | ✅ (line_011) | ✅ (vd13+vd14) | Cả hai phương án đều có nguồn. Bản DOCX tránh được lỗi chồng mờ, có mặt người nói, và hình lab khớp "dữ liệu di truyền 390 mẫu". | **DOCX: vd13 → vd14 (= video.mp4)** |
| 5 | 12 | 2.5 Bách | Dẫn chứng thuần | Cận Bách → dẫn chứng | line_012, vd15: đều B-roll thuần. Không có clip Bách nói câu này | ✅ | ❌ | | **JSON: vd15** (không viền đen) |
| 6 | 13 | 2.6 Lan | Cận cảnh | Trung cảnh | line_013 trung cận · vd16 cận thật (máy lia vòng) | ✅ (vd16) | ≈ (line_013 trung cận) | Câu tiếp theo 2.7 đề xuất dùng vd17 (cận Bách). Nếu dùng line_013 thì đối nhịp trung cận–cận. line_013 có khẩu hình rõ hơn (r=0,39 so với vd16 r=0,20, vd16 nhiễu do máy di chuyển). | **DOCX ≈: line_013** |
| 7 | 15 | 2.8 Lan | Cận cảnh | Trung cảnh | line_015 trung cận (r=0,24) · vd19 cận thật (r=0,56) | ✅ (vd19) | ≈ (line_015) | vd19 khẩu hình tốt hơn hẳn. Đặt sau B-roll vd18 nên không bị trùng cỡ với vd17. Cả hai clip đều bắt đầu nói trong lúc quay đầu. | **JSON: vd19** (đổi so với xu hướng sơ bộ, vì chất lượng khẩu hình) |
| 8 | 16 | 2.9 Bách | Trung cảnh → dẫn chứng | Cận cảnh → dẫn chứng | Chỉ line_016: trung cảnh 2 người, không có B-roll bên trong | ≈ (thiếu phần dẫn chứng) | ❌ | Không có cận Bách cho câu này. B-roll "chọn cây, cắt hom" không có trong 49 clip (nhóm C1). | **JSON: line_016**. Phần dẫn chứng chờ B-roll C1 |
| 9 | 18–19 | 3.2 Bách | 2 cảnh dẫn chứng thuần | Cận Bách → dẫn chứng | Chỉ line_018, line_019 (B-roll). Không có bản đồ | ✅ | ❌ | | **JSON: line_018 → line_019** |
| 10 | 20 | 3.3 Lan | Trung cảnh | Toàn cảnh | Chỉ line_020: trung cảnh 2 người | ✅ | ❌ | | **JSON: line_020** |
| 11 | 21 | 3.4 Bách | Dẫn chứng thuần | Cận Bách → dẫn chứng | Chỉ line_021 (B-roll) | ✅ | ❌ | | **JSON: line_021** |
| 12 | 22 | 3.7 Lan | Cận cảnh | Toàn cảnh | Chỉ line_022: trung cận Lan | ≈ | ❌ | | **line_022** (gần JSON) |
| 13 | 23 | 3.8 Bách | Trung cảnh → dẫn chứng | Cận cảnh → dẫn chứng | Chỉ line_023: trung cảnh 2 người, không có B-roll bên trong. Lặp cụm "và lưu giữ" (chưa quyết định) | ≈ (thiếu phần dẫn chứng) | ❌ | B-roll khai thác, ép, lọc, cô đặc **không có** (vd18 không thể hiện các công đoạn này) → nhóm C2. | **JSON: line_023**. Phần dẫn chứng chờ B-roll C2 |
| 14 | 24 | 4.1 Lan | Cận cảnh | Trung cảnh | Chỉ line_024: trung cận | ≈ | ≈ | Cỡ trung cận nằm giữa hai yêu cầu. | **line_024** |
| 15 | 27 | 4.6 Bách | Trung cảnh | Toàn cảnh | Chỉ line_027: trung cảnh 2 người | ✅ | ❌ | | **JSON: line_027** |
| 16 | 28 | 5.1 Bách | Cận cảnh | Trung cảnh | Chỉ line_028: trung cận | ≈ | ≈ | | **line_028** |
| 17 | 29 | 5.2 Bách | Trung cảnh | Cận cảnh | Chỉ line_029: trung cảnh 2 người | ✅ | ❌ | | **JSON: line_029** |
| 18 | 30 | 5.3 Bách | Cận cảnh | Toàn cảnh | Chỉ line_030: trung cận | ≈ | ❌ | Không có toàn cảnh chào kết. | **line_030** (gần JSON) |

## Tóm tắt
- **Chỉ có 5 cảnh có lựa chọn thật sự** giữa hai tài liệu: #2 (08), #4 (11), #5 (12), #6 (13), #7 (15). 13 cảnh còn lại chỉ có một nguồn, nên cỡ cảnh bị quyết định bởi clip hiện có. Thường clip đó gần với JSON hơn, vì các clip line được tạo theo JSON. Các cảnh chuyển dẫn chứng 16 (2.9) và 23 (3.8) đúng cỡ cảnh JSON ở phần podcast, nhưng **chưa có phần dẫn chứng** (thiếu B-roll, nhóm C).
- Khác với xu hướng sơ bộ:
  - #4 chuyển sang DOCX nhờ vd13 + vd14 (= video.mp4).
  - #6 nghiêng DOCX (line_013).
  - #7 chuyển sang JSON (vd19) vì khẩu hình tốt hơn.
  - Các cảnh trước đây nghiêng DOCX (20, 27, 29, 30, toàn cảnh hoặc cận) **không thực hiện được** vì không có clip đúng cỡ. Nếu anh/chị muốn đúng DOCX ở những cảnh này thì cần tạo thêm clip.
- Chỉ số khẩu hình r: tương quan giữa chuyển động vùng miệng và đường bao âm thanh. Chỉ dùng để **so sánh tương đối** giữa hai bản cùng câu, không phải thang tuyệt đối.
