# PROMPT TẠO CLIP BỔ SUNG (nhóm A, nhóm B, B-roll C1–C7)

Các clip dưới đây **chưa tạo được trong phiên này** vì hai lý do:
- Công cụ tạo video AI (ManyMotions) yêu cầu kích hoạt gói trả phí. Tôi không tự đăng ký thanh toán thay anh/chị.
- Thao tác tải ảnh tham chiếu lên Canva bị hệ thống quyền chặn.

Prompt viết cho Veo (cùng họ model với clip gốc, đều có biểu tượng Gemini/Veo), chế độ **ảnh → video**. Ảnh đầu vào là khung hình tham chiếu trong `OUTPUT/ASSETS/refs/`.

Quy ước chung cho mọi clip thoại:
- 16:9, 1080p, 24 fps, có tiếng.
- Lời thoại **chép nguyên văn DOCX**, không sửa chữ nào.
- Ảnh đầu vào lấy giữa clip gốc, khi nhân vật đã quay về phía nhau, để clip mới **không có đoạn "nhìn camera rồi quay đầu"**.
- Sau khi tạo, kiểm tra từng clip bằng ASR (2 model) cho tới khi khớp 100% DOCX, rồi chèn vào `PROJECT/build_edit.py` tại dòng `# PENDING …` và chạy lại.

Khối mô tả chung (đặt ở đầu mọi prompt thoại):
> Continue this exact shot: static camera, same framing, same Ngư Quỳnh Foods podcast studio with warm backlit shelves, same wardrobe (man: red polo with logo; woman: white shirt), same lighting. Natural, subtle head and hand movement, gentle blinking, lips perfectly synced. Only the named speaker talks; the other person listens with mouth closed. Audio: clean close-mic studio voice only, no music, no background noise. No subtitles, no on-screen text.

## Nhóm A: 7 đoạn thiếu

Thời lượng tối đa của Veo là 8s/clip. Đoạn dài hơn tách làm 2 clip tại ranh giới câu: phần 1 quay cảnh nói, phần 2 đổi góc máy hoặc làm giọng đọc trên B-roll (đúng cỡ cảnh "Cận → dẫn chứng" trong DOCX).

| Mã | Ảnh tham chiếu | Người nói / cỡ cảnh | Lời (nguyên văn DOCX) | Clip |
|---|---|---|---|---|
| 2.4 | `vd4_t5.png` | Lan, toàn cảnh | Nghe thật thú vị! Vậy nếu quay ngược thời gian về New Guinea hàng nghìn năm trước, cây mía khi ấy trông sẽ như thế nào nhỉ? | 1 × 8s |
| 2.11a | `vd2_t5.png` | Bách, toàn cảnh | Đúng vậy! Và đó cũng chính là một bước ngoặt quan trọng, | 4s |
| 2.11b | `vd13_t3.png` | Bách, cận | đưa cây mía từ môi trường hoang dại trở thành cây trồng gắn bó với đời sống con người. | 6s |
| 3.1 | `line_020_t3.png` | Lan, trung cảnh | Sau khi được thuần hóa ở New Guinea, cây mía đã lan rộng đến những vùng đất khác bằng cách nào vậy? | 8s |
| 3.5 | `line_017_t4.png` | Lan, trung cảnh | Vậy chính sự lai tự nhiên ấy đã giúp cây mía có thêm những đặc tính mới, thích nghi tốt hơn với môi trường sống phải không? | 8s |
| 3.6a | `vd13_t3.png` | Bách, cận | Đúng rồi! Qua quá trình lai tạo và chọn lọc lâu dài, | 4s |
| 3.6b | `vd13_t3.png` | Bách, giọng đọc trên B-roll C6 | cây mía ngày càng đa dạng hơn về đặc điểm sinh trưởng cũng như khả năng tích lũy đường. | 6s (chỉ dùng tiếng) |
| 4.3 | `vd11_t4.png` | Lan, cận | Bạn đang nhắc đến mật mía phải không? | 4s |
| 4.4 | `vd17_t7.png` | Bách, cận, phần sau là giọng đọc trên B-roll C7 | Chính là mật mía! Một nguyên liệu gắn liền với nhiều món ăn truyền thống và nét văn hóa ẩm thực của người Việt. | 8s |

Chỉ dẫn giọng, nối vào sau khối mô tả chung:
- **Lan:** "The young Vietnamese woman (Lan) speaks in natural Northern Vietnamese, bright, curious, friendly, medium pace. She says exactly: "…""
- **Bách:** "The Vietnamese man in the red polo (Bách) speaks in natural Northern Vietnamese, warm, calm, knowledgeable host tone, medium pace. He says exactly: "…""

## Nhóm B: 4.2 (thay câu 2 của line_025)

- Câu 1 của line_025 đúng lời và đang được dùng trong bản dựng.
- Cần tạo **câu 2** bằng ảnh `line_025_t3.png` (Bách, trung cận), 8s: "Trong đó có một nguyên liệu rất đặc biệt, với màu nâu cánh gián óng ánh, vị ngọt đậm đà và hương thơm rất riêng."
- Đặt câu 2 làm giọng đọc trên B-roll C3.
- Khuyến nghị tạo lại **cả** đoạn 4.2 (2 clip × 8s) để giọng đồng nhất.

## B-roll C1–C7 (không tiếng, 16:9, 1080p, 6–8s, phong cách tài liệu chân thực)

Khối chung:
> Realistic documentary footage, natural daylight, handheld-steady camera, true-to-life colours, rural Vietnam / tropical setting, no people looking at camera, no text, no logos, no watermarks.

| Mã | Đoạn | Prompt |
|---|---|---|
| C1 | 2.9 | Farmer's hands selecting healthy sugarcane stalks, cutting them into short setts each with visible buds using a machete, then planting the setts in furrows of moist soil. |
| C2 | 3.8 | Sequence: harvesting ripe sugarcane in a field; feeding stalks into a traditional roller press with juice flowing; filtering the green juice through cloth; juice simmering and thickening in a wide pan. (Tạo 2–3 clip ngắn nếu cần.) |
| C3 | 4.2 | Close-up of thick amber-brown sugarcane molasses slowly pouring from a ladle into a bowl, glossy, viscous, warm light showing its rich caramel colour. |
| C4 | 4.5 | Traditional Vietnamese molasses-making village workshop: large iron pan of boiling cane syrup over a wood fire, worker skimming foam with a long ladle, steam rising. |
| C5 | 3.2 | **Đã làm:** bản đồ động tự dựng (`ASSETS/processed/c5_map.mp4`, dữ liệu Natural Earth). |
| C6 | 3.6 | Rows of different sugarcane varieties (purple, green, yellow stalks) growing tall in a field, slow lateral dolly; close-up of a cut stalk showing juicy fibres. |
| C7 | 4.4 | Vietnamese traditional dishes made with sugarcane molasses: caramel-braised fish in a clay pot, sticky rice cake drizzled with molasses, glossy kho dishes; steam, warm kitchen light. |

## Đoạn chỉ có thể sửa bằng clip mới (đã ghi trong báo cáo QC)

**2.6 (line_013):** thiếu chữ "ấy". Nếu muốn đúng tuyệt đối DOCX, tạo lại bằng ảnh `line_013_t3.png` (Lan, trung cận), 8s: "Thế thì làm sao con người thời đó lại nhận ra trong thân cây ấy có vị ngọt để lựa chọn và trồng trọt nhỉ?"
