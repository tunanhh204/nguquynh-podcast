# Vids Extension v2.9.2 — báo cáo bàn giao

Nền: v2.9.1. Chỉ sửa giao diện side panel, không đổi kiến trúc.

## 1. File đã thay đổi
| File | Thay đổi |
|---|---|
| sidepanel.js | Cơ chế xác nhận 2 lần chung `confirm2()` thay `armed()`; hàm `askRegen()` cho mọi đường tạo lại câu; `savedVers()`, `nvTxt()`, `candN()` và nhãn trạng thái |
| sidepanel.html | Thêm thanh xác nhận `#cfBar` (`#cfTxt`, `#cfOk`, `#cfNo`); số phiên bản 2.9.2 |
| sidepanel.css | Kiểu cho `.cfbar` (cùng màu đỏ cảnh báo của v2.9.1) |
| manifest.json | version 2.9.2 |
| CHANGELOG.md, docs/REGRESSION_REPORT.md | ghi chú |

Không đổi (so byte với v2.9.1): content.js, vault.js, qc.js, policy.js, background.js, inject.js, validate.js, theme.js, viewer.js.

## 2. Lỗi đã sửa
1. **Tạo lại câu chạy ngay không hỏi** khi gọi từ nút `bRegen`, Ctrl K và vòng lệnh (cả hai đều bấm `bRegen`). Trong toàn bộ sidepanel.js trước đây có 2 điểm gửi lệnh regen: `$("bRegen").onclick = () => run("regen")` và `pkRegen()`. Nay cả hai đều đi qua `askRegen()` → `confirm2()`. Hiện chỉ còn 1 chỗ gửi `send("regen")`, nằm bên trong hành động đã xác nhận.
   - Nút đang hiện trên màn hình (Tạo lại câu này, phím R): nút chuyển đỏ và ghi cảnh báo.
   - Nút bị ẩn (Ctrl K, vòng lệnh): hiện thanh đỏ "Tạo lại câu N? Bản cũ vẫn giữ trong kho" có nút Xác nhận / Hủy. Gọi lại cùng lệnh lần nữa trong 5 giây cũng xác nhận.
2. **Bốn thao tác nguy hiểm dùng chung một cơ chế**: Xóa kho, Phiên mới, Đặt lại mọi câu, Tạo lại câu.
   - Hết 5 giây tự hủy.
   - Bấm thao tác khác sẽ hủy xác nhận cũ.
   - Trong lúc đang gửi lệnh, mọi lần bấm thêm bị bỏ qua.
   - Lỗi thì báo trong Nhật ký và nút trở lại bình thường.
   - Trước đây Phiên mới / Đặt lại dùng `run()`, nuốt lỗi; nay lỗi được báo.
3. **Số bản không thống nhất**:
   - Mọi nhãn chỉ đếm bản có `saved` (thật sự nằm trong kho). Bản lỗi hoặc chưa lưu không được tính.
   - Câu chờ chọn chỉ đếm các ứng viên còn trong kho, khớp với ngăn chọn bản.
   - Câu dưới ngưỡng, chưa kiểm duyệt, đạt có điều kiện và chưa đạt nay đều có số bản.
   - Câu chưa có bản không hiện số.
   - Nút 🎞 chỉ hiện khi có bản trong kho.

## 3. Kiểm tra cú pháp
`node --check` đạt cho cả 11 file JS. manifest.json hợp lệ. Còn đủ 83/83 ID của v2.3.21, và mọi `$("id")` trong sidepanel.js đều có trong HTML (riêng `cmdBar` đã được bỏ từ v2.9.0 và có kiểm tra null).

## 4. Kết quả kiểm thử (Playwright, chrome API giả lập, clip thật của Tập 1 làm kho)
| Mục | Kết quả |
|---|---|
| Ctrl K → Tạo lại câu: lần 1 chỉ cảnh báo, lần 2 gửi đúng 1 lệnh | ĐẠT |
| Vòng lệnh (chuột phải thật, rê, nhả) → Tạo lại câu: như trên | ĐẠT |
| Nút Tạo lại (bRegen) + nút Xác nhận trên thanh đỏ | ĐẠT |
| Bấm Hủy rồi bấm lại: chỉ hỏi lại | ĐẠT |
| Hết 5 giây tự hủy, bấm sau đó chỉ hỏi lại | ĐẠT |
| Bấm 4 lần liền: đúng 1 lệnh regen | ĐẠT |
| Đang gửi lệnh (trễ 400 ms) bấm thêm 3 lần: đúng 1 lệnh | ĐẠT |
| Phím R trong ngăn chọn bản: R lần 1 nút đỏ, R lần 2 gửi select:0 rồi regen, đóng ngăn | ĐẠT |
| Nút "Tạo lại câu này" trong ngăn chọn bản | ĐẠT |
| Tạo lại bị lỗi: báo lỗi, nút trở lại bình thường | ĐẠT |
| Phiên mới: lần 1 đỏ + cảnh báo, lần 2 chạy đúng 1 lần | ĐẠT |
| Đặt lại mọi câu: như trên | ĐẠT |
| Xóa kho: lần 1 ghi "Xóa 12 bản…", lần 2 xóa đúng 1 lần | ĐẠT |
| Xóa kho bị lỗi: nút dùng lại được | ĐẠT |
| Bấm thao tác khác thì hủy xác nhận cũ | ĐẠT |
| Nhãn số bản trên 10 trạng thái (bảng dưới) | ĐẠT |
| Không mất bản cũ khi tạo lại | ĐẠT (kiểm tĩnh): side panel không gọi kho khi tạo lại; lệnh regen trong content.js (không đổi) không động tới `versions` |
| Hồi quy v2.9.0/v2.9.1: trang ★, vòng lệnh 6 mục, menu ⋯ 3 mục, Bắt đầu⇄Dừng, Xem lớn, chip chạy nền, thông báo trống | ĐẠT |
| Lỗi JavaScript trên trang | không có |

Nhãn trạng thái thử được:
| Trạng thái | Nhãn |
|---|---|
| Đã chọn bản 2 trong 5 | Đã chọn · bản 2/5 |
| Đã chọn, có 1 bản lỗi chưa lưu | Đã chọn · bản 2/2 |
| Đạt có điều kiện | Đạt có điều kiện · đã lưu · bản 1/3 |
| Dưới ngưỡng | Đã lưu · DƯỚI NGƯỠNG · 2 bản |
| Chưa kiểm duyệt | Đã lưu · CHƯA kiểm duyệt · 1 bản |
| Đang tạo, đã có bản cũ | Đang tạo · bản 2/5 · 2 bản trong kho |
| Đang tạo, chưa có bản | Đang tạo · bản 0/5 |
| Chờ chọn (4 trong 5 ứng viên còn trong kho) | Chờ bạn chọn · 4 bản |
| Chưa đạt | Chưa đạt · 1 bản thử trong kho |
| Chưa có clip | (không nhãn, không nút) |

## 5. Chưa kiểm tra được trên Google Vids thật (KHÔNG đánh dấu đạt)
- Lệnh regen thật trên trang Vids: tạo bản mới, giữ bản cũ trong kho, ghi đè file khi bấm Dùng.
- Thanh xác nhận khi side panel hẹp trong Chrome thật.
- Số bản trên dữ liệu thật của một tập đang chạy.
- Xóa kho trên IndexedDB thật (test dùng kho giả).
