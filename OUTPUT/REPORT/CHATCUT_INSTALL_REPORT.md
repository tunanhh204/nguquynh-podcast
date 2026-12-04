# Báo cáo cài đặt ChatCut plugin (Bước 0)
Ngày: 04/12/2026

## 1. Nguồn plugin
- Repo chính thức: https://github.com/ChatCut-Inc/agent-plugin (commit `9100d4b`, 04/12/2026). Marketplace: `chatcut-inc`, chủ sở hữu ChatCut (dev@chatcut.io), giấy phép Apache-2.0.
- Hướng dẫn chính thức cho Claude Code: `docs/claude-code-web-install.md` trong repo, và https://chatcut.io/claude-code-plugin.
- Plugin này **không** có trong Anthropic Directory: tìm trong danh mục plugin của tài khoản không thấy ChatCut. Không nhầm với các công cụ cùng nhóm như ManyMotions, VideoDB, CapCut hay "OpenChatCut" (repo bên thứ ba, không phải của ChatCut-Inc).

## 2. Cách cài và phiên bản
- Môi trường: Claude Code 2.1.336 trên máy chủ Linux trên đám mây.
- **ChatCut Desktop: không cài được.** Bản Desktop chỉ chạy trên macOS/Windows có giao diện đồ họa; tài liệu ghi rõ "a Linux or remote agent can't install Desktop".
- Đã dùng đường **ChatCut Web** theo đúng tài liệu:
  - `claude plugin marketplace add https://github.com/ChatCut-Inc/agent-plugin.git` ✔
  - `claude plugin install chatcut@chatcut-inc` ✔ (phạm vi user)
- Phiên bản: **chatcut 1.11.5**.
- Mạng: proxy của phiên chặn `api.chatcut.io` (403). Đã thêm `api.chatcut.io` và `chatcut.io` vào danh sách máy chủ được phép của môi trường Default (anh/chị đã duyệt). Sau đó máy chủ trả về 401, tức là kết nối được và chỉ còn thiếu đăng nhập.

## 3. Kiểm tra thực tế
| Kiểm tra | Kết quả |
|---|---|
| Claude Code nhận diện plugin | ✔ `claude plugin details`: 19 skill (asset-import, transcription, talking-head-guide, multicam-sync, export, voice, music, video-gen, …) và 1 MCP server `chatcut` |
| MCP server | URL `https://api.chatcut.io/api/external-mcp/mcp`. **Trạng thái: "√ Connected"** (sau khi đăng nhập) |
| Đăng nhập (OAuth) | ✔ Anh/chị đã đăng nhập; kết quả: "Authenticated with plugin:chatcut:chatcut" |
| Gọi công cụ ChatCut (mở dự án, cắt, timeline, âm thanh, xuất) | **Chưa kiểm tra được.** Công cụ không có trong phiên này (ToolSearch "chatcut": không thấy), đúng như tài liệu: plugin mới cài chỉ có trong **phiên mới**. Gọi thẳng máy chủ ChatCut bằng phiên đăng nhập bị hệ thống quyền chặn (đọc thông tin đăng nhập); tôi không tìm cách vượt qua |
| Thử trên bản sao dự án | Chưa làm: phụ thuộc hai mục trên |

## 4. Khả năng chỉnh sửa (theo tài liệu và skill của plugin, CHƯA kiểm chứng)
- Nhập media, chép lời (transcription), dọn lời nói (bỏ ngập ngừng, lặp từ, khoảng lặng)
- Chỉnh timeline, dựng đa góc máy (multicam-sync), thêm B-roll, chuyển cảnh, phụ đề
- Đồ họa chuyển động, tạo video/ảnh/giọng đọc/nhạc bằng AI
- Xuất video và timeline có thể chỉnh sửa

Lưu ý:
- ChatCut Web làm việc trên dự án lưu trên máy chủ ChatCut, **không phải file trong máy này**, nên video sẽ phải tải lên ChatCut.
- Theo tài liệu, trình chỉnh sửa trực quan mở trong khung trình duyệt của Claude Code; phiên đám mây này không có khung đó.
- Chi phí và hạn mức tài khoản ChatCut chưa được kiểm chứng.

## 5. Trạng thái: DỪNG ở bước kiểm tra
Theo yêu cầu, chưa chỉnh sửa video và không dùng công cụ khác thay thế. Để tiếp tục:
1. Mở link đăng nhập, đăng nhập chatcut.io, bấm đồng ý.
2. Trình duyệt sẽ chuyển tới `http://localhost:55854/callback?code=…` và báo lỗi không mở được trang. Việc này là bình thường. Chép **toàn bộ URL** trên thanh địa chỉ gửi lại cho tôi.
3. Tôi dán URL đó vào tiến trình đăng nhập, rồi kiểm tra trạng thái "Connected".
4. Mở phiên Claude Code mới (cùng môi trường) để có công cụ ChatCut, chạy thử trên bản sao dự án, rồi mới chỉnh sửa.

---

## 6. Cập nhật 04/12/2026 (phiên 2): ĐÃ KIỂM CHỨNG ChatCut hoạt động
- Container mới nên đã cài lại plugin (chatcut 1.11.5) và đăng nhập lại bằng `claude mcp login --no-browser plugin:chatcut:chatcut`. Trạng thái: **√ Connected**.
- Công cụ ChatCut không có trong phiên chính, nhưng có đủ trong phiên Claude Code chạy nền (`claude -p`) trong cùng container. Mọi bước thử chạy theo cách này.
- Tài khoản: **gói Free, 3 credit**. Sau khi thử vẫn còn 3.

### Thử trên bản sao (dự án `TEST_COPY_NguQuynh_Tap1_ChatCutProbe`, id `4ac6bbf0-33f6-4781-936c-002d3f85bd0b`)
Dùng bản sao của line_010 và vd12. Không đụng tới video gốc.
| Bước | Kết quả |
|---|---|
| Tạo dự án 1920×1080, 24 fps | ✔ |
| Tải clip lên (script `upload-media.mjs`) | ✔ Tối đa 4 file mỗi lượt, mỗi lượt hiệu lực 30 phút |
| Xếp clip, cắt (split) | ✔ Chính xác tới từng khung |
| Hòa tan (cross dissolve) 0,5 s | ⚠ Cần phần hình dư ở cả hai đầu điểm cắt. ChatCut tự rút ngắn xuống mức hình dư cho phép (12 → 10 khung) và không tạo khung đứng hình |
| Phóng 1,15× | ⚠ Không có trường scale. Làm được bằng cách đặt kích thước và vị trí (2208×1242 tại −144,−81). Chỉ phóng cố định, không có keyframe |
| Xem trước, xuất ngay trên trình duyệt | ✘ `LOCAL_EXPORT_UNAVAILABLE`: phải có tab trình chỉnh sửa ChatCut đang mở |
| Xuất trên máy chủ ChatCut (cloud) | ✔ 0 credit (dùng 9,58 s trong phần miễn phí), 1080p, H.264 24 fps, 230 khung. Ảnh kiểm tra: `qc_data/chatcut_probe_frames.jpg` |

### Giới hạn quan trọng
- **Giao diện ChatCut không nhúng được vào phiên đám mây.** Chỉ mở được trong khung Browser pane của ứng dụng Claude Desktop (Windows/macOS).
- Độ dài clip được làm tròn theo khung (5,0347 s → 121 khung, trong khi luồng hình có 120 khung). Tiếng của file xuất dài hơn hình khoảng 0,04 s. Cần QC lại sau khi xuất.
- Phần thời lượng miễn phí khi xuất trên máy chủ ChatCut chưa rõ là bao nhiêu. Video dài khoảng 4,5 phút có thể bị tính credit.
