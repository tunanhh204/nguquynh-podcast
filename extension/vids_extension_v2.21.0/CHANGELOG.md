# Podcast Studio · Vids Helper v2.21.0

- Cảnh dẫn chứng dùng được ảnh khung đầu riêng: tạo bằng thẻ "Tạo ảnh động", mở đầu đúng ảnh đó. Nạp ở Cài đặt › Ảnh tham chiếu › Cảnh dẫn chứng, hoặc nhúng sẵn trong JSON (images "ev:<shot_id>").
- JSON có thêm `prompt_image`: prompt riêng khi cảnh có ảnh. Không có ảnh thì cảnh vẫn tạo từ chữ như trước.
- Sửa lỗi: bấm Thử lại mà Vids mở nhóm kết quả mới thì đôi khi không nhận được clip nào.
- Ảnh khóa theo mã cảnh nên không dùng nhầm sang tập khác.

# Podcast Studio · Vids Helper v2.20.2

- Bản bị Vids báo "vi phạm các điều khoản": tự bấm Thử lại đúng ô đó. Không còn đứng mãi ở "Chờ Vids".
- Thử lại vẫn bị từ chối mà câu đã có bản khác: dùng các bản đã nhận và chạy tiếp.
- Mọi bản đều bị từ chối: ghi vào Nhật ký chỗ dễ bị hiểu nhầm, viết gọn prompt (giữ nguyên từng chữ lời thoại) rồi gửi lại, tối đa 2 mức.
- Vẫn không được: báo lỗi riêng câu đó và chuyển sang câu tiếp theo, không dừng cả hàng đợi.

# Podcast Studio · Vids Helper v2.20.1

- Quay đầu giữa cảnh chỉ khoảng 45 độ, luôn thấy cả hai mắt. Bản trước Vids có lúc quay thành mặt nghiêng hẳn, làm mặt và tóc đổi, chỗ nối sang cảnh sau bị nhảy.
- Cảnh cả hai nhìn ống kính: người nghe không quay sang bạn dẫn giữa chừng và khép miệng đến khung cuối.
- Không cần nạp lại file kịch bản. Phân cảnh và lời thoại không đổi.

# Podcast Studio · Vids Helper v2.20.0

- Bộ khung chuẩn: mỗi cảnh thoại mở bằng một ảnh gốc nét đúng tư thế trong kịch bản (nhìn ống kính hoặc nhìn nhau), tạo ở thẻ "Tạo ảnh động". Không còn lấy khung cắt từ clip trước, nên nhòe và sai mặt không dồn qua từng cảnh.
- Thêm ba ô ảnh "nhìn nhau": toàn cảnh, người A, người B. File kịch bản có thể nhúng sẵn. Chưa có ảnh nào thì extension chạy cách cũ; thiếu ảnh của câu nào thì dừng trước khi tạo câu đó.
- Trong các bản đạt, chọn bản có tư thế sau khi dứt lời giống ảnh chuẩn cuối cảnh nhất.
- Vids chưa chuyển sang đúng độ phân giải đã chọn thì dừng, không tạo clip thấp nét.
- Ảnh tham chiếu tới 1920 px được giữ nguyên, không nén lại khi nạp.
- Phân cảnh và lời thoại không đổi.

# Podcast Studio · Vids Helper v2.19.15

- Kịch bản ghi rõ từng câu: lúc nào nhìn ống kính, lúc nào nhìn bạn dẫn, cử chỉ nào ở chữ nào, tư thế khung đầu và khung cuối. Extension giữ nguyên các dòng này khi gửi. Cần nạp file kịch bản mới.
- Khung nối không còn đòi tư thế cuối giống tư thế đầu. Lấy khung tiêu biểu của đoạn đứng yên sau khi dứt lời, tránh khung chớp mắt.
- Sửa prompt khi tạo lại không còn cấm nhìn ống kính ở những câu cần chào khán giả.

# Podcast Studio · Vids Helper v2.19.14

- Thứ tự tải ảnh: ảnh phân cảnh (khung đầu) trước, rồi ảnh nhiều góc của nhân vật. Số ảnh nhắc trong prompt đổi theo, file kịch bản cũ vẫn dùng được.
- Khuôn kết cố định cho mọi cảnh thoại: chữ cuối là hết hành động. Khép miệng, đứng yên đến khung cuối, không gật, không cử chỉ, không thêm tiếng.
- Kiểm duyệt đo cử động sau khi dứt lời và trừ điểm nhẹ. Khi phải tạo lại câu đó, prompt được sửa đúng chỗ này. Riêng lỗi này không làm câu bị tạo lại, vì phần thừa sẽ bị cắt.
- Khung nối lấy ngay sau khi dứt lời (0,12 đến 0,8 giây), không lấy khung cuối file nữa. Cử động thừa phía sau không lọt sang câu sau.

# Podcast Studio · Vids Helper v2.19.13

- Sửa chỗ nối giữa hai cảnh liền nhau: cảnh trước kết và cảnh sau mở ở cùng một tư thế (hai người nhìn nhau). Bản trước lại yêu cầu cuối cảnh quay mặt ra máy quay, nên cảnh sau bị nhảy tư thế.
- Tự chọn bản theo độ khớp với khung cuối của câu trước và tư thế kết cho câu sau. Nhật ký ghi độ lệch đầu và cuối của từng bản.
- Phân cảnh, lời thoại và ảnh gắn không đổi.

# Podcast Studio · Vids Helper v2.19.12

- Sửa lỗi dừng ở "mới gắn được 2/3 ảnh": extension đếm nhầm hai biểu tượng trong nút Hình đại diện là ảnh đã gắn, nên chưa bấm Tải lên lần nào.
- Bảng Thành phần của Vids (Hình đại diện, Drive, Ảnh, Tải lên) nằm ngay trong khung nhập. Extension nhận đúng bảng này và tải từng ảnh qua nút Tải lên.
- Số ảnh báo khi dừng là số ảnh extension đã gắn được thật.
- Kiểm tra lại số ảnh sau khi dán prompt. Mất ảnh thì dừng, không gửi.
- Chẩn đoán ghi thêm cấu trúc khung nhập, không kèm nội dung prompt.

# Podcast Studio · Vids Helper v2.19.11

- Cảnh thoại tạo ở thẻ Tạo › Thành phần với nhiều ảnh. Toàn cảnh: ảnh nhiều góc của A, của B, rồi khung đầu. Cận cảnh: ảnh nhiều góc của người đang quay, rồi khung đầu.
- Khung đầu là khung cuối của cảnh trước khi hai cảnh sát nhau cùng khung hình; còn lại là ảnh gốc.
- Thêm hai ô ảnh "Nhiều góc" trong Cài đặt. File kịch bản có thể nhúng sẵn các ảnh này.
- Giữ lại ảnh nhiều góc giữa các cảnh, chỉ thay ảnh cần đổi. Dùng lại ảnh đã có trong thư viện dự án khi Vids cho biết tên.
- Không gắn đủ ảnh thì dừng trước khi gửi, không tốn hạn mức, và ghi chẩn đoán bảng Thành phần.
- Hai lượt liền Vids không mở đầu đúng khung đã gắn thì dừng để bạn xem, không tự tạo lại mãi.
- Chọn lại cách cũ: Cài đặt › ảnh khung đầu › Gắn lại mỗi câu.

# Podcast Studio · Vids Helper v2.19.10

- Nối khung cho hai cảnh thoại sát nhau cùng khung hình: cảnh sau bắt đầu đúng từ khung cuối của cảnh trước. Sau cảnh dẫn chứng hoặc khi đổi góc máy thì về ảnh gốc. Không thay đổi phân cảnh.
- Giữ gương mặt khi nối: cảnh trước được yêu cầu kết ở tư thế mặt quay ra, mắt mở, đứng yên nửa giây. Trong các bản đạt, chọn bản có khung cuối khớp ảnh gốc nhất.
- Nếu có khung khớp ảnh gốc hơn trong 0,6 giây cuối (sau khi nói xong) thì lấy khung đó, và ghi chỗ cắt vào _manifest.json để dựng đúng.
- Đổi bản của câu trước sau khi đã nối: có cảnh báo cần tạo lại câu sau.
- Prompt gửi đi không vượt 4000 ký tự.

# Podcast Studio · Vids Helper v2.19.9

- Sửa lỗi gán clip của câu này vào câu khác. Clip chỉ được nhận khi nhóm kết quả trong Vids ghi đúng mã hoặc đúng lời thoại của câu; không còn đoán theo thời lượng hay lấy tạm clip vừa hiện.
- Kiểm tra clip: tự mở "Xem thêm" để đọc lời thoại từng nhóm rồi đưa clip về đúng câu, dùng được cả sau khi mở phiên mới và nạp lại kịch bản.
- Mã trong prompt có thêm đuôi ngẫu nhiên để không trùng với phiên trước.

# Podcast Studio · Vids Helper v2.19.8

- Tab Vids bị che (chuyển tab hoặc mở cửa sổ Chrome khác đè lên): tiện ích tạm chờ thay vì báo lỗi hết 300 giây. Thời gian chờ chỉ tính khi tab đang hiện. Quay lại thì tự thu clip và chạy tiếp.
- Không gửi câu mới khi tab đang bị che, trừ khi đã bật Chạy nền.

# Podcast Studio · Vids Helper v2.19.7

- Sửa lỗi clip đã tạo xong trong Vids nhưng tiện ích báo "Đã nhận 0/4". Mỗi lần gửi có mã riêng ở đầu prompt, và tiện ích nhận clip theo từng nhóm kết quả trong bảng Video AI.
- Lấy lại clip có sẵn: khi bấm Tạo clip hoặc Kiểm tra clip, các câu báo lỗi được dò trong Vids trước, không tạo mới nếu clip còn đó.
- Chỉ chạy song song hai câu sau khi đã nhận đúng clip của câu đầu. Khi hết thời gian chờ, Nhật ký ghi rõ Vids đang có gì.

# Podcast Studio · Vids Helper v2.19.6

- Tự đọc hạn mức Vids: khi nạp kịch bản hoặc bấm Đọc lại từ Vids, tiện ích tự mở bảng Video AI, mở Cài đặt tạo video, đọc số giây còn lại rồi đóng bảng cài đặt. Nếu Vids bỏ qua cú bấm giả lập thì dùng chuột thật.
- Đọc trực tiếp số giây ghi trên nút ⓘ, không cần rê chuột. Khi bạn đang mở sẵn bảng này, số liệu cập nhật ngay.
- Nhận đúng nút "Tạo đoạn video bằng AI" ở thanh bên của Vids.

# Podcast Studio · Vids Helper v2.19.5

- Mặc định mỗi cảnh thoại bắt đầu từ ảnh tham chiếu gốc để giữ đúng gương mặt. Khi nâng cấp, cài đặt nối khung cũ được chuyển sang chế độ này. Vẫn có thể bật lại nối khung trong Cài đặt.
- Gỡ ảnh cũ và gắn lại ảnh gốc ở mỗi cảnh. Nếu Vids chưa xác nhận ảnh thì dừng, không gửi.

# Podcast Studio · Vids Helper v2.19.4

- Tạo lại có sửa prompt: ghi lỗi của từng bản bị loại, rồi sửa prompt gốc đúng chỗ gây lỗi và đặt yêu cầu ưu tiên lên đầu. Từ lần chưa đạt thứ 3, bỏ bớt các đoạn phụ để tập trung vào chỗ sai. Lời thoại, trang phục và cỡ cảnh giữ nguyên. Nội dung đã sửa hiện trong Nhật ký và dưới câu đang tạo.
- Sửa máy chấm loại nhầm: người nghe gật đầu, chớp mắt không còn bị tính là nhép miệng. Chỉ báo lỗi khi cử động đi theo nhịp lời nói.

# Podcast Studio · Vids Helper v2.19.3

- Không bản nào đạt: tự tạo lại cảnh đó, so sánh tiếp tới khi có bản đạt. Có thể đặt giới hạn 3, 5, 10 lần hoặc tắt trong Nối khung. Tự dừng khi hạn mức Vids không đủ, khi không chấm được hình hoặc tiếng, hoặc khi bấm Dừng.
- Chỉ còn 1 bản đạt: tự chọn bản đó. Vids trả thiếu bản thì vẫn chấm các bản đã nhận.
- Mọi cảnh thoại đều được so sánh ngay khi tạo xong, không chỉ cảnh cần nối khung. Cảnh dẫn chứng và lệnh tạo lại từng câu vẫn do bạn chọn.

# Podcast Studio · Vids Helper v2.19.2

- Thay bộ giảm logo ở ảnh nối: xử lý đúng vị trí ngôi sao của Vids. Bản 2.19.1 bỏ sót logo trên nền sáng (cận cảnh Lan) và có thể làm hỏng chi tiết như micro, tay áo. File mới: cleanframe.js.
- Chế độ nối mặc định chỉ nối khi hai cảnh thoại liền nhau cùng khung hình. Đổi toàn cảnh, cận cảnh hoặc đổi người ở cận cảnh thì dùng ảnh tham chiếu.

# Podcast Studio · Vids Helper v2.19.1

- Sửa nút Đổi và Xóa bị tràn mép phải trong Ảnh và nối cảnh. Khi thanh bên hẹp, nhóm nút chuyển xuống dưới tên ảnh.

# Podcast Studio · Vids Helper v2.19.0

- Giảm tối đa hai dấu lấp lánh ở góc dưới bên phải của ảnh nối khung ngang. Giữ nguyên video gốc. Có thể tắt trong mục Nối khung nếu vùng này có chi tiết bị nhận nhầm. Xem kết quả nhận diện trong Nhật ký.

# Podcast Studio · Vids Helper v2.18.0

- Tự so sánh các biến thể cùng lượt khi cảnh sau cần khung cuối. Chỉ chọn bản có hình, tiếng, đối chiếu được ảnh nguồn, không lỗi nặng và đạt ngưỡng (mặc định từ 85 điểm). Ưu tiên ít cảnh báo, điểm cao, ít lệch khung. Kiểm tra khung cuối trước khi lưu.
- Có thể tắt trong phần nối khung. Nếu thiếu bản hoặc không có bản đạt, chờ duyệt tay. Phân tích cục bộ chỉ ước lượng lỗi kỹ thuật, không xác minh nội dung từng từ.

# Podcast Studio · Vids Helper v2.17.0

- Mặc định nối khung từ bản đã chọn ở cảnh thoại gần nhất. Cảnh dẫn chứng chạy độc lập theo thứ tự JSON, tối đa hai yêu cầu. Đổi số cảnh chạy đồng thời vẫn giữ nối khung.
- Dừng nếu thiếu clip nguồn hoặc không lấy được khung hình. Khi khung cuối quá tối, thử lùi tối đa 0,5 giây.

# Podcast Studio · Vids Helper v2.16.0

- Khi nâng cấp, mặc định hai cảnh song song, mỗi cảnh ×4, dùng ảnh tham chiếu độc lập. Giữ tùy chỉnh số biến thể từng cảnh. Bật nối khung sẽ chuyển về một cảnh.
- Gửi theo thứ tự JSON và hiện cả hai đồng hồ. Khi hai yêu cầu chạy chồng nhau, chỉ thu clip có thể ghép với thẻ kết quả.

# Podcast Studio · Vids Helper v2.15.0

- Gửi theo thứ tự JSON. Chờ duyệt khi cần nối khung hình, dừng khi gặp lỗi hoặc cảnh chưa đạt. Cảnh đã lưu, bỏ qua hoặc đang chờ duyệt không được gửi lại tự động.
- Mặc định một yêu cầu tại một thời điểm khi nâng cấp. Có thể tăng trong phần tốc độ. Số biến thể mỗi cảnh vẫn giữ nguyên.

# Podcast Studio · Vids Helper v2.14.1

- Cảnh dẫn chứng hiển thị giọng nhân vật. Prompt yêu cầu lời đọc ngoài hình, ưu tiên lời đọc trong JSON rồi đến cụm từ chèn.

# Podcast Studio · Vids Helper v2.14.0

- Hiện tên nhân vật, phân cảnh và cỡ cảnh trên từng dòng và thẻ lưới. Ưu tiên tên trong JSON, sau đó dùng lời tự giới thiệu hoặc mã A/B.

# Podcast Studio · Vids Helper v2.13.0

- Bỏ ô nhập hạn mức. Khi đã nạp kịch bản và mở Video AI, tiện ích tự tìm số dư ở biểu tượng ⓘ, thử lại khi chưa đọc được và hỗ trợ nút Đọc lại từ Vids. Trong lúc tạo, số dư là ước tính. Sau khi dừng, tiện ích đọc lại khi bảng tiện ích và tab Vids đang mở.

# Podcast Studio · Vids Helper v2.12.1

- Hiện tổng thời lượng kịch bản dưới thanh tiến độ. Mỗi cảnh JSON tính một lần. Nếu thiếu thời lượng, hiển thị tổng đã biết và số cảnh thiếu.

# Podcast Studio · Vids Helper v2.12.0

- Mặc định ×4 cho cả cảnh dẫn chứng. Giữ lựa chọn đã lưu và tùy chỉnh từng cảnh.
- Mở phần thông tin kịch bản và nhập số giây còn lại từ Vids. Mỗi yêu cầu được Vids xác nhận sẽ trừ thời lượng nhân số biến thể trong bộ đếm cục bộ. Khi chưa xác định được thời lượng, tiện ích tạm tính 10 giây. Cập nhật lại số dư khi có thay đổi ngoài tiện ích, đổi tài khoản, hoàn hạn mức hoặc lỗi. Cảnh báo thiếu giây không chặn tạo.
- Dự báo hàng đợi dựa trên 60 giây/lượt, mức chạy song song và khoảng nghỉ. Chưa tính lượt thử lại, thời gian duyệt hay tải xuống.
- Nhận diện bảng video AI khi cửa sổ hẹp.

# Podcast Studio · Vids Helper v2.11.0

- Chọn ×1, ×2, ×3 hoặc ×4 ngay bên cạnh nút Tạo clip, hoặc trong Cài đặt → Tạo video. Cài đặt ×5 từ bản cũ chuyển thành ×4. Các clip đã lưu trước đây vẫn có trong Lịch sử phiên bản.
- Dùng nút ⋯ ở từng câu để đổi số biến thể riêng. Bấm Mặc định để bỏ lựa chọn riêng. Câu dẫn chứng mặc định dùng ×1.
- Tiện ích kiểm tra số biến thể trong bảng cài đặt video của Google Vids và gửi một yêu cầu cho mỗi câu. Nếu không xác nhận được số biến thể, tiện ích báo lỗi để bạn kiểm tra trước khi gửi.
- Đồng hồ ước tính 60 giây cho mỗi yêu cầu đã gửi. Khi nhiều câu đang chạy, mỗi dòng có thời gian riêng. Thanh dưới theo dõi lượt bắt đầu trước. Sau mốc 60 giây, tiện ích hiển thị thời gian chờ thêm và tiếp tục kiểm tra kết quả tới giới hạn trong Cài đặt → Nâng cao → Tốc độ tạo clip.
- Nếu hết thời gian chờ mà mới nhận được một phần, bạn vẫn có thể duyệt các bản đã lưu. Tiện ích không tự tạo thêm để bù số bản còn thiếu.
- Thanh dưới thay đổi theo công việc đang làm. Bấm vào câu để duyệt clip, bấm ⋯ cạnh câu cho các lệnh riêng, hoặc ⋯ góc trên cho công cụ dự án. Bộ lọc nằm ở tiêu đề danh sách.
- Giữ giao diện sáng, chế độ tối và cách ẩn thanh cuộn. Giữ nguyên các quyền Chrome. Sau khi cập nhật tiện ích, hãy tải lại cả tab Google Vids.

# Podcast Studio · Vids Helper v2.10.0

- Giao diện sáng làm mặc định, vẫn nhớ lựa chọn sáng hoặc tối. Thanh cuộn được ẩn, có thể lăn chuột hoặc vuốt bình thường.
- Bấm bìa dự án để xem tiến độ, ước tính lượt tạo và kết quả kiểm tra. Lỗi và cảnh báo cần xác nhận luôn hiển thị ngay phía trên danh sách.
- Mở một câu có clip để duyệt. Dùng phím 1–5 chọn bản và phím mũi tên trái/phải chuyển câu. Bấm nút ở cuối hàng để mở chi tiết và đổi cỡ cảnh.
- Dùng nút So sánh để xem đồng thời nhiều bản, biểu tượng đồng hồ để xem lịch sử. Bấm Dùng bản để lưu clip. Tự chuyển sang câu tiếp theo có thể tắt được.
- Mở menu ⋯ để chuyển danh sách/lưới, dùng công cụ chạy nền, xuất danh sách hoặc tìm lệnh. Ctrl K và vòng lệnh vẫn hoạt động.
- Giữ nguyên quyền, xử lý nội dung trên Google Vids, vị trí lưu và cấu trúc kho tạm. Font và ảnh bìa đi kèm tiện ích.

# Podcast Studio · Vids Helper — v2.9.4 (★ Chờ chọn là trang duyệt riêng)

- ★ Chờ chọn mở một trang riêng, chỉ gồm các câu đang chờ chọn bản và còn bản trong kho. Không có nạp prompts.json, tổng quan, bộ lọc hay thanh chạy ở trang này.
- Mỗi câu một khối: số câu, người nói, lời thoại; trình phát có tiếng và thanh điều khiển; hàng Bản 1, Bản 2, ... (ảnh nhỏ + điểm) để chuyển bản; nút "✓ Dùng phiên bản này (Bản k)" và "⛶ Xem lớn". Chỉ một video phát tiếng cùng lúc.
- Bấm Dùng: gửi đúng lệnh pick như ngăn chọn bản (không đổi content.js). Câu đã chọn tự rời trang; hết câu thì báo trống.
- Bấm ★ lần nữa, ✕ hoặc Esc để về Tất cả. Danh sách Tất cả không còn bộ lọc "Chờ chọn" cũ.
- Ngăn chọn bản (bấm ô câu trong lưới, vòng lệnh "Chọn bản") giữ nguyên.

---

# Podcast Studio · Vids Helper — v2.9.3

- Chỉ CSS: nới khoảng cách menu dọc (rộng 66px, cách nhau 10px, chữ "Chờ chọn" một dòng) và thanh dưới (các nút cách 10px). Không đổi JS.

---

# Podcast Studio · Vids Helper — v2.9.2 (đồng bộ xác nhận và số bản)

- Tạo lại câu từ mọi nơi (nút, Ctrl K, vòng lệnh, phím R, ngăn chọn bản) đều phải xác nhận 2 lần. Khi lệnh đến từ Ctrl K hoặc vòng lệnh, một thanh đỏ hiện "Tạo lại câu N? Bản cũ vẫn giữ trong kho" với Xác nhận / Hủy.
- Xóa kho, Phiên mới, Đặt lại mọi câu, Tạo lại câu dùng chung một cơ chế: 5 giây tự hủy, không chạy 2 lần, lỗi thì nút trở lại bình thường.
- Nhãn số bản chỉ đếm bản có trong kho; có số bản ở mọi trạng thái.
- Chi tiết: docs/BAN_GIAO_v2.9.2.md

---

# Podcast Studio · Vids Helper — v2.9.1 (chỉnh UX/UI, không đổi logic)

Nhóm 1
- Bỏ nút "Các bản" (bVers) khỏi đầu danh sách: xem và chọn bản chỉ qua nút 🎞 trên từng câu hoặc ★ Chờ chọn. Nút 🎞 ghi "Chọn bản" hoặc "Xem bản"; số bản nằm ở nhãn trạng thái, không lặp hai lần.
- "⛶ Xem lớn" có cùng tên và mô tả ở mọi nơi, và có trên từng bản trong ngăn chọn bản.
- Phần "Rà soát trước khi tải" (đang tắt từ v2.3.14) được thay bằng một thẻ hiện rõ "Rà soát tự động: đang tắt" giải thích bạn tự chọn bản. Các ô cài đặt cũ vẫn giữ nguyên ID, chỉ ẩn.
- Xóa kho tạm, Phiên mới, Đặt lại mọi câu, Tạo lại câu (trong ngăn chọn bản): bấm lần 1 nút chuyển đỏ và ghi rõ hậu quả, bấm lần 2 trong 5 giây mới làm. Hộp confirm() cũ không hiện trong side panel.

Nhóm 2
- Câu đang chọn: dòng đầu panel ghi cả trạng thái ("Câu đang chọn: 5 · Chờ bạn chọn · 5 bản · ..."), ô lưới có nhãn "Đang chọn".
- Nhãn trạng thái ghi số bản và bản đang dùng (vd "Đã chọn · đã lưu · bản 2/5"). Ô chưa có clip ghi "Chưa có clip" hoặc "Đang tạo…".
- Chạy nền: chip ở đầu panel "● Chạy nền" khi bật, "Chạy nền tắt" (vàng) khi đang chạy mà chưa bật.
- Thông báo trống riêng cho từng mục lọc và khi chưa nạp kịch bản, nói rõ bước tiếp theo.

Nhóm 3 (giữ nguyên): content.js, vault.js, qc.js, policy.js, background.js không đổi; phím tắt, vòng lệnh, Ctrl K không đổi.

---

# Podcast Studio · Vids Helper — v2.9.0 (gom menu, mỗi chức năng một chỗ)

- Thanh dọc chỉ còn điều hướng: Tất cả · ★ Chờ chọn · Cài đặt · Nhật ký · sáng/tối. Nút Lưới/Danh sách chuyển lên đầu danh sách câu.
- Bỏ thanh lệnh thứ hai (cmdBar). Bỏ chip lọc "Chờ chọn" (đã có ★ trên thanh dọc).
- Bắt đầu và Dừng là một nút đổi trạng thái.
- Menu ⋯ chỉ còn 3 việc kiểm tra: Đối chiếu clip có sẵn, Kiểm tra clip, Làm lại câu dưới ngưỡng.
- Một giao diện chọn bản duy nhất: nút 🎞 trên từng câu và nút "Các bản" đều mở ngăn chọn bản. Danh sách bản cũ nằm trong ngăn chọn ở nút "Lịch sử bản".
- Vòng lệnh chuột phải chỉ giữ 6 lệnh không có nút trên màn hình: Chọn bản, Tạo lại câu, Thử 1 câu, Lấy clip đang hiện, Đặt tiêu đề, Tìm lệnh. Ctrl K vẫn tìm được mọi lệnh.
- Không đổi logic tạo clip, không đổi ID cũ (83/83 còn đủ).

---

# Podcast Studio · Vids Helper — v2.8.2

- ★ Chọn trên thanh dọc giờ là một trang: lưới chỉ gồm các câu đang chờ chọn bản (không còn tự mở bản của câu đang chọn). Không có câu nào thì báo trống. Bấm vào câu nào mới mở ngăn chọn bản của câu đó. Bấm Lưới hoặc Câu để quay lại toàn bộ danh sách.

---

# Podcast Studio · Vids Helper — v2.8.1 (sửa lỗi từ lần chạy thật đầu tiên)

- Không còn tự ghi clip ra thư mục khi bạn chưa chọn: clip từ "Thử 1 câu", câu dẫn chứng (B-roll) và chế độ 1 bản/câu đều vào hàng "chờ chọn" (★ Chọn). Chỉ khi bấm "Dùng" mới ghi line_NNN.mp4. Muốn kiểu cũ: Cài đặt › Số bản mỗi câu › "Tự ghi ra thư mục khi chỉ có 1 bản".
- Câu đang chờ chọn không bị tạo lại khi bấm Bắt đầu / Tiếp tục. "Thử 1 câu" trên câu đang chờ sẽ thêm 1 bản vào danh sách chọn.
- Sửa chữ "ảnh: Toàn cảnh / Cận cảnh" đè lên lời thoại ở dạng Câu và Lưới (trùng tên class với vòng lệnh v2.8.0).
- Ngăn chọn bản không phình to khi panel rộng: bản lớn tối đa 640px, các bản nhỏ xếp theo chiều rộng.

---

# Podcast Studio · Vids Helper — v2.8.0 (P3 + K1)

## Chọn bản: các bản phát cùng lúc
- Ngăn ★ Chọn hiện tất cả bản của câu dạng lưới, bản điểm cao nhất to nhất, mọi bản tự phát tắt tiếng. Rê chuột (hoặc phím 1–5, ← →) vào bản nào thì bật tiếng bản đó.
- Nút "✓ Dùng" trên từng bản (hoặc Enter cho bản đang nghe). Dùng xong tự sang câu chờ tiếp. R tạo lại câu, N sang câu chờ tiếp, Esc đóng.

## Vòng lệnh
- Bấm chuột phải ở bất kỳ đâu trong panel (trừ ô nhập chữ) hoặc giữ phím Space: vòng 8 lệnh hiện ngay tại con trỏ.
- Rê theo hướng rồi thả (hoặc bấm) để chạy: Bắt đầu · Chọn bản · Tạo lại · Bỏ qua · Dừng · Hậu kỳ · Tiêu đề · Tìm lệnh. Lệnh đang khoá hiện mờ, không chạy. Esc để đóng.
- Bảng lệnh tìm kiếm (Ctrl K) vẫn còn, mở từ ô "Tìm lệnh" trong vòng.

---

# Podcast Studio · Vids Helper — v2.7.0 (phương án A)

## Lưới ảnh + ngăn vuốt chọn bản + bảng lệnh
- Thanh dọc có thêm mục ★ Chọn, kèm số câu đang chờ bạn chọn bản.
- Bấm ★ Chọn (hoặc bấm ô đang "chờ chọn" trong lưới) thì một ngăn trượt lên, hiện các bản của câu dạng chồng thẻ, video tự phát: → hoặc kéo thẻ sang phải để dùng bản này (ghi ra thư mục như nút "Chọn bản này" cũ), ← hoặc kéo sang trái để xem bản khác, R để tạo lại câu, Esc để đóng. Dùng xong một câu thì tự chuyển sang câu chờ tiếp theo.
- Bảng lệnh: Ctrl K, phím / hoặc ô "Gõ lệnh hoặc số câu…" trên đầu danh sách. Gõ không dấu cũng được (vd. "tao lai"), gõ số câu để nhảy tới câu đó. Lệnh nào đang bị khoá thì hiện mờ.
- Thông báo thành công hiện dạng thanh nhỏ, không còn tự mở Nhật ký.

---

# Podcast Studio · Vids Helper — v2.6.0

## Thanh biểu tượng dọc + lưới ảnh clip
- Cột biểu tượng cố định bên trái: Lưới · Câu · Cài đặt · Nhật ký, nút sáng/tối ở dưới cùng. Mục đang mở có vạch teal.
- Lưới ảnh clip (mặc định): mỗi câu là một ô có ảnh khung hình cắt từ bản đã chọn (hoặc bản mới nhất) trong kho tạm, số câu, người nói, thời lượng và dấu trạng thái. Câu B-roll chưa có ảnh hiện nền sọc.
- Câu: danh sách chi tiết như bản trước. Kiểu xem được nhớ lại (localStorage `ps_view`).
- Bộ lọc gọn một dòng, khung rà soát JSON thu nhỏ khi đã đạt, để lưới có nhiều chỗ hơn.
- Giữ nguyên thanh nút dưới, ngăn kéo Cài đặt/Nhật ký, đặt tiêu đề dự án của v2.5.0.

---

# Podcast Studio · Vids Helper — v2.5.0

## Bố cục mới: danh sách câu + thanh nút dưới
- Danh sách câu luôn hiện và chiếm gần hết panel; không còn 3 tab.
- Thanh nút cố định ở đáy: Bắt đầu · Dừng · ⋯ (Công cụ khác bật lên phía trên), hàng dưới Tiếp tục / Thử lại · Bỏ qua · Bật chạy nền.
- Cài đặt và Nhật ký mở bằng biểu tượng ⚙ và >_ trên đầu panel, trượt lên như ngăn kéo; đóng bằng ✕, bấm lại biểu tượng hoặc phím Esc.
- Panel hẹp: trạng thái kết nối chỉ hiện chấm màu (rê chuột để xem chữ).
- Giữ nguyên mọi tính năng của v2.4.0 (đặt tiêu đề dự án, màu teal sáng/tối), 83 ID cũ và các lệnh gửi sang Vids.

---

# Podcast Studio · Vids Helper — v2.4.0

## Đặt tiêu đề dự án Google Vids
- Khi nạp prompts.json, extension tự đổi "Video không có tiêu đề" (góc trên trái trang Vids) thành tiêu đề của tập, lấy từ `project_title` trong file (bộ sinh prompt `tools/build_episode.py` nay ghi sẵn trường này, ví dụ "Ngư Quỳnh Foods – Tập 3: …"). File cũ chỉ có `title` thì dùng `title`, bỏ đuôi "– bộ cảnh Google Vids".
- Cài đặt › Dự án: ô sửa tiêu đề, công tắc "Tự đặt tiêu đề khi nạp prompts.json", nút "Đặt tiêu đề ngay". Tiêu đề hiện ngay dưới tên Podcast Studio ở đầu panel.
- Nhật ký ghi "🏷 Đã đặt tiêu đề dự án" hoặc cảnh báo nếu không xác nhận được. Đặt tiêu đề lỗi không chặn việc nạp file.

## Giao diện mới (gói đầy đủ)
- Bảng màu trung tính + điểm nhấn teal, có thiết kế riêng cho sáng và tối; teal chỉ dùng cho nút chính, mục đang chọn, thanh tiến độ, viền focus.
- Đầu panel gọn: logo nhỏ, số phiên bản, tiêu đề dự án, trạng thái kết nối, nút sáng/tối.
- Thẻ tiến độ và khối nút điều khiển (Bắt đầu / Dừng / Tiếp tục / Bỏ qua / Công cụ khác) thành hai khối rõ ràng.
- Cài đặt chia thành các nhóm gập kèm mô tả ngắn: Dự án · Khổ & thời lượng · Số bản mỗi câu · Ảnh khung đầu & nối cảnh · Chờ & chạy song song · Phiên làm việc · Kho lưu trữ tạm · Công cụ chẩn đoán. Hai nhóm hay dùng mở sẵn.
- Không đổi logic: giữ nguyên 83 ID cũ, các lệnh gửi sang trang Vids và khoá lưu trữ (xem docs/REGRESSION_REPORT.md).

---

# Podcast Studio · Vids Helper — v2.3.21

## Gọn giao diện, nối với bộ hậu kỳ
- Mặc định khổ ngang 16:9, 1080p (bản cũ "giữ nguyên trên Vids"; cài đặt cũ được chuyển một lần).
- Tab Điều khiển: các nút phụ (đối chiếu, tạo lại câu này, thử 1 câu, lấy clip đang hiện, kiểm tra clip, làm lại câu chưa xong) gom vào mục gập "Công cụ khác".
- Bỏ chữ còn sót từ thời chấm điểm: "câu đạt kiểm duyệt" → "câu đã có clip"; bộ lọc còn Tất cả / Chờ chọn / Đã có clip / Đang tạo / Chưa xong / Lỗi.
- Dòng ước tính credit dưới thanh tiến độ: số câu còn lại × số bản mỗi câu (+ câu dẫn chứng).
- Ghi `_manifest.json` vào thư mục của tập mỗi lần bạn chọn bản (và khi bấm "Ghi danh sách cho hậu kỳ"): bản đã chọn, prompt thật đã gửi (sau biến thể, nối khung), thời lượng, câu nguồn nối khung. Bước tiếp nhận hậu kỳ đọc file này.
- Cài đặt: "Khổ, độ phân giải & thời lượng" lên đầu; "Kho lưu trữ tạm" và "Công cụ chẩn đoán" gập lại.
- Không đổi cách bấm nút, dán prompt, tải clip trên Google Vids.

---

# Podcast Studio · Vids Helper — v2.3.20

## Không còn dính phiên cũ sang ngày sau
- Mở lại Vids: nếu phiên đã lưu quá 8 giờ (chỉnh được: 8/3/1 giờ/không bao giờ) hoặc đã xong hết quá 1 giờ thì tự bắt đầu phiên mới, danh sách trống.
- Nút "Phiên mới" ở Cài đặt để làm mới ngay. Ảnh tham chiếu và cài đặt được giữ; clip trong Downloads và kho tạm không bị xoá.

---

# Podcast Studio · Vids Helper — v2.3.19

## Mỗi tập một thư mục con
- Clip lưu vào Downloads/PodcastVideo/TAP3/line_NNN.mp4 (tập khác tương tự), không còn trùng/đè clip tập cũ. Tên tập tự nhận từ scene_id của kịch bản (T3_… → TAP3), có thể gõ tay ở Cài đặt → "Thư mục của tập". Đối chiếu clip có sẵn cũng chỉ nhìn trong thư mục của tập.

---

# Podcast Studio · Vids Helper — v2.3.18

## Tập mới không bị "đã xong" vì clip tập cũ
- Thư mục cố định PodcastVideo nên line_001… của tập cũ trùng số câu với tập mới, khiến extension coi câu mới là "Duyệt tay · đã lưu" và Bắt đầu chỉ báo "Tất cả câu đã ĐẠT".
- Cài đặt → "Clip có sẵn": chọn "Bỏ qua clip có sẵn" để tạo mới tất cả. Nút "Đặt lại mọi câu về chưa tạo" (không xoá file).

---

# Podcast Studio · Vids Helper — v2.3.17

## Nối khung: cảnh sau lấy frame cuối của cảnh trước
- Cài đặt → "Nối khung giữa các cảnh": mặc định lấy frame cuối của clip ĐÃ CHỌN gần nhất cùng ô ảnh (cùng cỡ cảnh + cùng người) làm ảnh khung đầu của cảnh sau; có chế độ "câu liền trước" và "không nối".
- Cảnh đầu tiên (hoặc cảnh chưa có cảnh cùng loại trước đó) vẫn bám ảnh tham chiếu. Cảnh dẫn chứng không nối.
- Câu cần nối sẽ chờ bạn chọn bản của cảnh nguồn rồi mới gửi; các câu khác vẫn chạy song song.
- Frame cuối được lấy từ kho tạm, bỏ qua khung đen ở đuôi (lùi dần 0,05 → 0,5 s), gắn như ảnh khung đầu, prompt thêm câu CONTINUATION.

---

# Podcast Studio · Vids Helper — v2.3.16

## Xem clip toàn màn hình
- Side Panel của Chrome không cho video chuyển sang toàn màn hình. Mỗi bản trong danh sách chọn có nút "⛶ Xem lớn": mở clip trong tab riêng (viewer.html), bấm F hoặc nút để toàn màn hình, phím cách để phát/dừng.

---

# Podcast Studio · Vids Helper — v2.3.15

## Chọn bản ngay khi câu tạo xong, kể cả khi đang chạy
- Nút "Chọn bản này" trước đây bị khoá khi extension còn đang chạy (và lệnh chọn cũng bị chặn). Nay chọn được bất cứ lúc nào, không cần Dừng.
- Câu tạo đủ N bản là chuyển ngay sang "Chờ bạn chọn" (trước đó phải chờ hết lượt của mọi câu).

---

# Podcast Studio · Vids Helper — v2.3.14

## Bỏ kiểm tra nội dung video; chỉ đối chiếu với kịch bản
- Tắt hẳn việc phân tích tiếng/hình của clip (kiểm duyệt, chấm điểm, rà soát file). Ẩn mục "Rà soát trước khi tải" khỏi Cài đặt. Bạn tự duyệt nội dung clip.
- Việc extension vẫn làm: đối chiếu cảnh đã có với KỊCH BẢN (JSON): loại cảnh (toàn/cận/dẫn chứng), người nói (nam/nữ), lời thoại. Câu đã tạo đúng kịch bản thì giữ; câu có file nhưng kịch bản đã đổi (cỡ cảnh, người nói, lời thoại) thì báo rõ khác chỗ nào và tạo lại, bản mới ghi đè.
- File có sẵn mà extension chưa từng ghi nhận: tạm coi là đã có (duyệt tay) và liệt kê để bạn tự xem; câu nào sai thì "Tạo lại câu này".
- Nút "Đối chiếu clip có sẵn với kịch bản" thay cho nút rà soát cũ (không phân tích video).

---

# Podcast Studio · Vids Helper — v2.3.13

## Bỏ lọc theo điểm, bạn tự chọn
- Tạo đủ N bản mỗi câu thì hiện TẤT CẢ các bản (sắp theo điểm cao xuống thấp, kèm lỗi) để bạn tự chọn; không còn lọc theo ngưỡng điểm. Bỏ ô "điểm tối thiểu" và "số vòng" khỏi Cài đặt.

---

# Podcast Studio · Vids Helper — v2.3.12

## Cách duyệt mới: 5 bản mỗi câu, bạn chọn
- Mỗi câu tạo cùng lúc N bản (mặc định 5, mỗi bản một prompt khác nhau) thay vì 5 câu mỗi câu 1 lượt. Tạo xong cả N bản, extension chấm điểm từng bản và lọc các bản đạt từ điểm tối thiểu (mặc định 80) trở lên. Câu hiện trạng thái "Chờ bạn chọn"; bấm nút để xem video, điểm, lỗi và chọn bản dùng. Chỉ bản bạn chọn mới ghi ra Downloads/PodcastVideo/line_NNN.mp4.
- Nếu một vòng chưa có bản nào đạt thì tự tạo vòng mới (tối đa 3 vòng, chỉnh được).
- Cài đặt → Chất lượng → "Cách duyệt": số bản mỗi câu (1 = kiểu cũ tự lọc), điểm tối thiểu, số vòng tối đa.
- Câu dẫn chứng vẫn tạo 1 bản như cũ.

---

# Podcast Studio · Vids Helper — v2.3.11

## Luôn đặt tên line_NNN, trùng thì ghi đè
- Bộ đổi tên nhận mọi biến thể tên PodcastStudio_line_NNN (kể cả có "(1)"), luôn lưu thành Downloads/PodcastVideo/line_NNN.mp4 và ghi đè file cũ nếu trùng.

---

# Podcast Studio · Vids Helper — v2.3.10

## Sửa clip bị lưu ngoài thư mục với tên PodcastStudio_line_NNN
- Nguyên nhân khả dĩ: khi Downloads đã có file trùng tên, Chrome đặt tên thành "PodcastStudio_line_006 (1).mp4"; bộ đổi tên cũ chỉ nhận đúng "PodcastStudio_line_006.mp4" nên bỏ qua, file nằm lại ngoài thư mục.
- Sửa: nhận cả tên có " (n)". Nếu file vẫn rơi ra ngoài, bước xác nhận tải lại ngay vào Downloads/PodcastVideo/line_NNN.mp4 (ghi đè); không được thì báo rõ đường dẫn thay vì chờ hết giờ.

---

# Podcast Studio · Vids Helper — v2.3.9

## Không gửi lại prompt cũ khi tạo lại
- Extension nhớ mọi prompt (kèm thời lượng + cỡ cảnh) đã gửi cho từng câu. Trước khi gửi, nếu prompt trùng một prompt đã gửi thì TỰ thêm biến thể mới theo đúng loại lỗi (người nghe mấp máy, nói lặp, lệch thời lượng, camera trôi...): đổi cách diễn đạt, nhịp nói, độ trễ bắt đầu, tư thế cuối. Mỗi lần tạo lại là một prompt chưa từng gửi, nhật ký ghi "biến thể N". Ít nhất 60 biến thể khác nhau cho mỗi nhóm lỗi.
- Nội dung lời thoại và cỡ cảnh không bị đổi, chỉ phần chỉ dẫn diễn xuất/máy quay.

---

# Podcast Studio · Vids Helper — v2.3.8

## Tạo lại đến khi ĐẠT
- Mới: công tắc "Tạo lại đến khi ĐẠT, không giới hạn số lần" (mặc định BẬT, trong Cài đặt → Rà soát chất lượng). Khi bật, câu chưa đạt (vd lỗi listen lặp lại) KHÔNG còn bị dừng vì "sợ tốn credit": extension tiếp tục tạo lại, xoay vòng các cách khác nhau (khoá máy toàn cảnh, chỉnh thời lượng, yêu cầu chặt hơn) cho tới khi đạt. Cỡ cảnh vẫn giữ đúng như JSON, không tự đổi. Bấm Dừng để thôi.
- Vẫn dừng nếu clip không thể kiểm duyệt (không đọc được tiếng/hình), vì tạo lại cũng không biết đạt hay chưa.

---

# Podcast Studio · Vids Helper — v2.3.7

## Rà soát clip có sẵn TRƯỚC khi tạo
- Bấm Bắt đầu: trước hết extension đọc từng file line_NNN trong Downloads/PodcastVideo và chạy bộ kiểm duyệt (cỡ cảnh so với ảnh khung đầu của câu, lời thoại, giọng, khẩu hình, thời lượng). Đạt thì GIỮ; sai thì đưa về chờ tạo, bản mới GHI ĐÈ file cũ. Rà soát xong mới tạo các câu còn lại.
- Nút mới "Rà soát clip có sẵn" (tab Điều khiển) để chỉ rà soát, chưa tạo.
- Cần bật Chi tiết tiện ích → "Cho phép truy cập URL tệp" để đọc file; nếu chưa bật, extension báo và KHÔNG tạo gì.
- Bỏ bước "dừng 1 lần" của v2.3.6.

---

# Podcast Studio · Vids Helper — v2.3.6

## Không tin file có sẵn nếu chưa biết đúng cỡ cảnh; tạo lại thì ghi đè
- File line_NNN chưa có ghi nhận (extension không biết đúng cỡ cảnh/lời chưa) KHÔNG còn bị tự coi là đạt. Trước lần chạy đầu tiên extension dừng 1 lần để chọn: bấm "Kiểm tra clip" để giữ các file có sẵn, hoặc Bắt đầu lần nữa để tạo lại và ghi đè.
- Nút mới "Tạo lại câu này" (tab Điều khiển): tạo lại đúng câu đang chọn dù đã có file, ví dụ câu 4 đang là cận cảnh nhưng kịch bản là toàn cảnh.
- Clip tải về nay GHI ĐÈ file cùng tên (trước đây tạo thêm line_004 (1).mp4).

---

# Podcast Studio · Vids Helper — v2.3.5

## Kiểm tra clip có sẵn TRƯỚC khi tạo
- Lỗi cũ: chỉ dùng lại câu nếu có ghi nhận "đã đạt" trong bộ nhớ extension; clip có sẵn nhưng chưa ghi nhận (làm từ bản cũ, nạp extension từ thư mục khác) vẫn bị tạo lại.
- Nay: khi nạp JSON VÀ ngay trước khi bấm Bắt đầu, extension quét Downloads/PodcastVideo. Câu nào đã có file line_NNN đúng số câu thì coi là đã tạo (đánh dấu duyệt tay), không tạo lại. Nhật ký ghi rõ câu nào được dùng lại.

---

# Podcast Studio · Vids Helper — v2.3.4

## Cài đặt trở lại một trang cuộn dài
- Bỏ thanh nút chuyển nhóm; mọi mục hiện liền nhau theo thứ tự đã sắp (hình ảnh → video → tốc độ → chất lượng → lưu trữ → chẩn đoán).

---

# Podcast Studio · Vids Helper — v2.3.3

## Cài đặt chia thành thanh menu nhóm
- Cài đặt có thanh nút: Hình ảnh · Video · Tốc độ · Chất lượng · Lưu trữ · Chẩn đoán. Bấm nhóm nào chỉ hiện đúng các mục của nhóm đó.

---

# Podcast Studio · Vids Helper — v2.3.2

## Sắp xếp lại mục Cài đặt theo nhóm
1. Hình ảnh & cỡ cảnh (cách gắn ảnh, 3 ô ảnh, vị trí nhân vật A, quy tắc cỡ cảnh)
2. Video đầu ra (khổ video, độ phân giải, thời lượng clip)
3. Tốc độ chạy (chờ tối đa, nghỉ giữa câu, số prompt chạy cùng lúc)
4. Rà soát chất lượng (công tắc, ngưỡng điểm, rà soát clip đang hiện)
5. Lưu trữ (thư mục lưu clip, kho lưu trữ tạm)
6. Chẩn đoán
- "Nhân vật A đứng bên" chuyển khỏi nhóm Rà soát sang Hình ảnh. Xoá phần HTML thừa cũ ở "Cỡ cảnh từng câu".

---

# Podcast Studio · Vids Helper — v2.3.1

## Gom phần rà soát chất lượng vào Cài đặt
- Nút "Rà soát clip đang hiện" và khung kết quả kiểm duyệt clip chuyển từ tab Điều khiển sang mục Cài đặt, ngay dưới phần "Rà soát chất lượng trước khi tải". Tab Điều khiển chỉ còn điều khiển + danh sách câu + khung rà soát prompts.json.

---

# Podcast Studio · Vids Helper — v2.3.0

## Không tạo lại câu đã đạt
- Extension ghi nhớ mọi câu đã đạt (khoá theo nội dung: loại + người nói + cỡ cảnh + lời thoại, không theo số thứ tự). Nạp lại JSON (kể cả đã đánh lại số, sửa prompt) thì câu nào đã đạt và file còn trong Downloads/PodcastVideo được **dùng lại**, đánh dấu đã xong, KHÔNG tạo lại.
- Câu đổi lời thoại / người nói / cỡ cảnh thì tự coi là câu mới và tạo lại.
- Sửa: tên thư mục luôn là PodcastVideo kể cả khi mở phiên cũ.
- Lưu ý: sổ ghi nhớ nằm trong bộ nhớ extension; cập nhật phiên bản bằng cách thay file trong CÙNG thư mục rồi bấm Tải lại ở chrome://extensions (nạp từ thư mục khác sẽ mất sổ).

---

# Podcast Studio · Vids Helper — v2.2.4

## Bỏ tính năng tự chia cỡ cảnh
- Không còn "Tự chia cỡ cảnh", ngưỡng cường độ, "cứ N câu quay lại toàn cảnh", lựa chọn "Tự động".
- Mỗi câu trong prompts.json bắt buộc ghi `shot` = `wide` hoặc `close` (câu EVIDENCE không cần); thiếu/sai thì rà soát báo LỖI và không cho tạo.

---

# Podcast Studio · Vids Helper — v2.2.3

## Tên thư mục lưu clip cố định = PodcastVideo
- Clip lưu vào Downloads/PodcastVideo; ô tên thư mục bị khoá, không sửa được (kể cả phiên đã lưu từ bản cũ).

---

# Podcast Studio · Vids Helper — v2.2.2

## Bỏ hẳn tính năng tự đổi cỡ cảnh khi tạo lại
- Trước đây câu Toàn cảnh lỗi lặp 2 lần sẽ bị tự chuyển sang Cận cảnh người nói (và dùng ảnh Cận cảnh). Đã bỏ hoàn toàn: cỡ cảnh luôn đúng như kịch bản/JSON hoặc bạn chọn.
- Lỗi lặp thì extension dừng và báo lý do (không đốt credit), bạn tạo lại thủ công.

---

# Podcast Studio · Vids Helper — v2.2.0

## Ảnh khung đầu nhúng trong prompts.json
- Khi nạp prompts.json có khóa `images` (`wide`, `closeA`, `closeB`; mỗi ô `{ "name": ..., "url": "data:image/...;base64,..." }`), extension tự điền ba ô ảnh trong Cài đặt → Ảnh khung đầu theo cỡ cảnh, không cần chọn ảnh tay. JSON không có `images` thì hoạt động như cũ.

---

# Podcast Studio · Vids Helper — v2.1.0

## Thiết kế lại giao diện side panel (theo skill gemini-frontend-design)
- Hướng thiết kế: **mực đêm + xanh cobalt** (cùng màu icon), có giao diện sáng/tối. Mở thẳng vào nội dung, không hero.
- Chữ: **Be Vietnam Pro** (đóng gói sẵn trong `fonts/`, giấy phép OFL, chạy offline), chỉ 1 họ font; 3 cỡ chữ thân 13 / 14 / 16 px, không còn chữ nhỏ hơn 13 px. Nhật ký giữ chữ đơn cách.
- Con số tiến trình lớn làm tâm điểm; tên thương hiệu nổi hơn menu; header đổ viền khi cuộn.
- Bỏ khung lồng khung: mục Cài đặt thành các phần phẳng ngăn bằng đường kẻ; nút phụ không viền; bộ lọc câu thành thanh chọn liền.
- Bỏ nhãn "Vids" trang trí; điểm kiểm duyệt và xếp loại là chữ màu thay vì thẻ viền.
- Chuyển động 140 đến 240 ms ease-out, chỉ đổi thuộc tính cụ thể, tôn trọng `prefers-reduced-motion`.
- Không đổi logic: mọi ID và class mà `sidepanel.js` dùng giữ nguyên.

---

# Podcast Studio · Vids Helper — v2.0.1

## Bỏ trung cảnh — chỉ còn Toàn cảnh + Cận cảnh từng nhân vật
- Ô ảnh khung đầu còn 3 ô: **Toàn cảnh (cả 2 nhân vật)**, **Cận cảnh · người A**, **Cận cảnh · người B**.
  Đã bỏ: Trung cảnh (A / B / cả 2 người) và Cận cảnh nhiều người.
- Tự chia cỡ cảnh: câu mở đầu / sau dẫn chứng / mỗi `wideEvery` câu → Toàn cảnh; còn lại → Cận cảnh người đang nói
  (beat đỉnh và cảm xúc ≥ ngưỡng luôn giữ Cận). Cùng người nói liên tiếp (câu thường) thì xen Cận / Toàn.
- Thiếu ảnh Cận → lùi về Toàn cảnh. Chiến lược tạo lại `solo-mid` đã bỏ, các mã lỗi dùng `solo-close` hoặc `wide-lock`.
- Tương thích ngược: cỡ cảnh cũ `mid`/`mcu`/`cu` → Cận; `mid2`/`close2` → Toàn (trong phiên đã lưu và trong prompts.json).

---

# Podcast Studio · Vids Helper — v2.0.0

## Quy trình mới
1. **Nạp JSON → rà soát toàn bộ** (`validate.js`): số thứ tự, lời thoại, nhân vật A/B + giới tính giọng (suy ra từ prompt, phát hiện mâu thuẫn),
   loại cảnh, thời lượng so với số từ, prompt có chứa lời thoại, prompt trùng, cụm SINGLE-SPEAKER sai cỡ cảnh, cỡ cảnh/cường độ/take, liên kết cảnh.
   Còn **lỗi** → không cho tạo (nút + lệnh trong content script đều chặn). Có **cảnh báo** → phải bấm "Đã xem cảnh báo". Nút **"Tự sửa lỗi an toàn"**.
2. Tạo clip trên Google Vids (giữ nguyên cơ chế cũ).
3. **Mọi clip vào kho tạm** (`vault.js`, IndexedDB của extension) ngay khi lấy được, trước khi kiểm duyệt — kể cả bản thử, bản bị loại.
4. **Kiểm duyệt thật** (`qc.js`) → xếp loại (`policy.js`): Đạt chuẩn / Đạt có điều kiện (≥85, không lỗi nặng) / Chưa đạt / Chưa kiểm duyệt.
   Có lỗi nghiêm trọng thì không bao giờ đạt. Không kiểm duyệt được → không coi là đạt, không tạo lại (cần duyệt tay).
5. Chỉ bản **được duyệt** mới ghi ra `Downloads/<thư mục>/line_NNN.mp4`. "Chốt danh sách tổng hợp" (`_final_manifest.json`) chỉ mở khi mọi câu đã đạt.

## Tạo lại thông minh
- Lỗi mới → tạo lại với yêu cầu chặt hơn đúng chỗ lỗi.
- **Cùng mã lỗi 2 lần liền** → không thêm chữ nữa mà **đổi chiến lược**: cận/trung cảnh người nói (listen, f0, speaker, lips),
  chỉnh thời lượng + nói đúng 1 lần (rep, long, short, cut), toàn cảnh khoá máy (jump, drift, frame, tail).
- Đã hết chiến lược khả thi (vd. không có ảnh 1 người) → **dừng**, không đốt credit.
- Prompt theo cỡ cảnh: cảnh 2 người bỏ SINGLE-SPEAKER, thêm `ROLES:` (người nói trái/phải + giọng, người nghe khép miệng) **ngay lần đầu**;
  cảnh 1 người dùng `SINGLE-SPEAKER:`.

## Kiểm duyệt bổ sung
đứng hình giữa clip (`freeze`), khung cuối đen (`black`), sai thời lượng (`dur`), người nói không có khẩu hình (`lips`),
rà khẩu hình khung 1 người. Sửa lỗi cũ: bảng "Đối chiếu prompt ↔ clip" luôn hiện "?" do tính trước khi có kết quả tiếng/hình.

## Giao diện
Khung rà soát JSON · mã lỗi ngắn trên từng dòng (vd. `listen×2`) · màu: xanh đạt chuẩn, vàng đạt có điều kiện, cam chưa đạt/đã lưu dưới ngưỡng, đỏ lỗi ·
bộ lọc Đạt chuẩn / Đạt có điều kiện / Chưa đạt / Đang tạo / Lỗi · "Làm lại câu dưới ngưỡng" (chỉ chạy các câu đó, tránh chiến lược đã thất bại) ·
"Xem 5 bản đã tạo" (video từ kho, điểm, lỗi, đối chiếu, lịch sử prompt, "Chọn bản này") · thẻ Kho lưu trữ tạm trong Cài đặt.
