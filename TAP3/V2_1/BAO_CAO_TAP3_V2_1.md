# Tập 3 – Báo cáo vòng tinh chỉnh V2.1 (CHỜ DUYỆT)

**Trạng thái:** bản nháp, **chưa sinh prompt Vids, chưa sản xuất clip.** V1 và V2 giữ nguyên để đối chiếu. Nguồn dữ liệu duy nhất của V2.1 là `TAP3/script_tap3_v2_1_DRAFT.json`; CSV và báo cáo này đều xuất ra từ file đó bằng `tools/script_v2.py`.

## Tóm tắt

- **42 câu thoại**, 581 từ. Phần nội dung chính **239,3 giây** (3 phút 59 giây); cộng logo là **242,9 giây**, phù hợp 4–5 phút anh chấp nhận. Em không độn câu.
- Lời thoại viết lại để bớt giọng đọc báo: bỏ năm xuất bản khỏi lời thoại (chuyển lên chú thích), bỏ thán từ ("Ồ", "À", "Trời ơi", "Hay quá" còn 0), bỏ toàn bộ dấu ba chấm, tách bớt cặp hỏi–đáp công thức.
- **Số liệu:** trong 9 mục anh nêu, 4 mục còn ở dạng định lượng nhờ có từ hai nguồn độc lập (mùa vụ theo tháng âm lịch thay cho "hai tháng trước Tết"; "bốn tiếng" và "năm, sáu tiếng" gộp thành hai khoảng; hàng trăm hộ làm đường). 5 mục chuyển định tính hoặc bỏ (150 hộ, 70–80 năm, lọc ba lần, hơn ba mươi năm, tên giống Tân Đại Đường). Chuyện anh Yên giữ có điều kiện. Chi tiết ở file kiểm chứng.
- **Lỗi dữ liệu diễn xuất:** quét lại cả 43 câu của V2 thấy **8 chỗ** lệch (anh nêu 6; em thêm 4.4 và 5.1, và lỗi 3.4 nằm ở chỉ dẫn tốc độ, không phải từ nhấn). Từ nay dữ liệu dẫn xuất tự sinh từ lời thoại và có bộ kiểm tra tự động; 12/12 bài thử lỗi cố ý đều bị bắt.
- **Chưa thể kết luận PASS** các mục nghe và xem (giọng, ngắt nghỉ, khẩu hình, ánh mắt, nối tư thế, hình đúng thực tế) vì chưa có clip. ASR vẫn chưa chạy được.

### Cần anh quyết định (chi tiết ở mục 10)
1. Có xin ngoại lệ cho câu chuyện anh Yên (chỉ một nguồn) hay trình bày bỏ đoạn đó.
2. Ảnh cận Bách: dùng ảnh cũ hay chụp thêm ảnh mới.
3. Nguồn hình nhóm C (giữ lửa, khuấy, vớt bọt, màu mật): kho stock gần như không có, cần quay thật hoặc dùng cảnh AI có chú thích.
4. Màn hình kết thúc 10 giây phủ lên 10 giây cuối (như pipeline hiện tại) hay kéo dài thêm đuôi 10 giây.

---

## 1. Các quyết định sản xuất đã áp dụng

| Quyết định của anh | V2.1 |
|---|---|
| Thời lượng 4–5 phút | 242,9 giây gồm logo; không độn nội dung |
| 12/43 cảnh toàn, khoảng 22% hình toàn cảnh | 12/42 câu toàn (29%), 21.8% thời lượng |
| B-roll khoảng 56% tiền kỳ, hướng 60% khi dựng | 56.0% (134,1 giây) |
| Đoạn kiến thức dài 75–90% | Các chuỗi kiến thức liền ba câu trở lên đều ≥ 75% (công cụ chặn nếu thấp hơn) |
| Tối đa một câu nhìn camera, hook không nhìn | Chỉ câu 6.1 (lời hẹn cuối); công cụ báo lỗi nếu có từ 2 câu hoặc hook nhìn camera |
| Giữ anh Yên có điều kiện | Câu 5.5 và 5.6 đánh dấu `conditional`; bản bỏ hai câu này vẫn qua toàn bộ kiểm tra |
| Ưu tiên tư liệu thật | Mọi cảnh đều ghi loại nguồn cho phép, thứ tự REAL > LICENSED > AI; 13 cảnh nằm trên câu có địa danh hoặc người cụ thể không được dùng AI |
| Đồng bộ ảnh cận Bách | Xem mục 10: ảnh cũ trùng khớp với Bách trong ảnh toàn cảnh mới; chờ anh xác nhận |
| Tạm giữ nhạc nền series cho logo và outro | Giữ, chưa chốt |

## 2. Biên tập lại 11 câu anh nêu

| Câu V2 | Lời thoại V2 | Câu V2.1 | Lời thoại V2.1 | Vì sao sửa |
|---|---|---|---|---|
| 1.1 | Chào các bạn, mình là Bách. Đây là tập ba của Chuyện kể từ vị ngọt quê hương nhé! | 1.1 | Chào các bạn, mình là Bách. Tập ba của Chuyện kể từ vị ngọt quê hương bắt đầu nhé. | Bỏ "Đây là" và "nhé!" kiểu dẫn chương trình, rút còn lời chào một hơi. |
| 1.2 | Mình là Lan! Anh Bách ơi, câu hỏi lúc nãy… em chưa trả lời được đâu. | 1.2 | Mình là Lan. Câu hỏi lúc nãy hay đấy anh, nhưng em chưa trả lời được. | Bỏ "!" và "…" gượng; Lan nói thẳng điều mình đang nghĩ. |
| 1.4 | Hay quá! Thơm mùi khói bếp rồi. | 1.4 | Nghe thôi đã thấy mùi khói bếp rồi. | Bỏ "Hay quá!" (thán từ), chỉ giữ ý khói bếp. |
| 2.1 | Báo năm hai nghìn không trăm hai mươi kể, ở Giang Sơn Đông có chừng một trăm năm mươi hộ nấu mật. | 2.2 | Báo từng ghi ở Giang Sơn Đông, Đô Lương, có cả trăm hộ cùng nấu mật. | Bỏ đọc năm 2020, "có chừng 150 hộ" thành "có cả trăm hộ" vì hai báo ghi số khác nhau; dùng "từng ghi" để nói đây là số cũ. |
| 2.3 | Chừng bảy mươi, tám mươi năm rồi anh ạ. | 2.4 | Có từ mấy chục năm nay anh ạ. | Bỏ "bảy mươi, tám mươi năm" vì chỉ một nguồn; còn "mấy chục năm" có hai nguồn khác nhau. |
| 3.1 | Một bài báo ở Anh Sơn còn bảo khâu ép mía là vất vả nhất. | 3.2 | Một bài báo ở Anh Sơn kể ép mía là khâu vất vả nhất. | Giữ nhận định của bài báo, bỏ "còn bảo"; ngắn hơn, vẫn nêu rõ là nhận định của báo. |
| 4.3 | Đâu có. Họ nhìn màu, nhìn độ sánh. Mật đạt phải đặc mịn, thơm, vàng như màu cánh gián. | 4.3 | Họ nhìn màu và độ sánh. Mật đạt thì đặc mịn, nâu vàng, và phải thơm. | Giữ nội dung, bỏ "Đâu có." đáp công thức; thêm "nâu vàng" cho khớp nhiều nguồn. |
| 4.9 | Báo năm hai nghìn không trăm mười bảy kể ông thợ ở làng Găng làm hơn ba mươi năm. | 4.11 | Báo kể có ông thợ làng Găng làm nghề lâu năm, vẫn dặn phải cẩn thận từ lúc chọn giống đến lúc nấu. | Bỏ đọc năm 2017 và "hơn ba mươi năm" (số liệu một người); thành "làm nghề lâu năm", chú thích nguồn ghi năm. |
| 5.0 | Báo năm hai nghìn không trăm hai mươi lăm kể, xã Nghĩa Hưng làm đường từ nước mía, vẫn hàng trăm hộ theo nghề. | 5.1 | Gần đây báo còn ghi, ở xã Nghĩa Hưng vẫn có hàng trăm hộ làm mật và làm đường. | Bỏ đọc năm 2025 và câu "làm đường từ nước mía" lủng củng; "gần đây báo còn ghi" giữ ý hiện tại mà không biến báo cũ thành hiện trạng. |
| 5.1a | Hàng trăm hộ cơ à? Nghề còn khỏe nhỉ. | 5.2 | Nghề còn sống khỏe thật. | Bỏ "à" và "nhỉ" gượng, bỏ lặp "hàng trăm hộ" vừa nghe. |
| 5.4 | Ừ… nghề còn là nhờ đôi tay ấy. | 5.9 | Nghề còn là nhờ những đôi tay ấy. | Giữ ý, đổi người nói cho cân bằng và đặt sau chuyện nghề nối tiếp. |

Cả 42 câu đều được rà, không chỉ 11 câu này. Loại thay đổi so với V2: giữ nguyên 0, sửa nhẹ 15, viết lại 22, câu mới 5; 4 câu V2 không còn (4.8, 4.10, 4.12b, 5.1). Bảng đối chiếu từng câu ở `so_sanh_v2_sang_v2_1.csv`.

**Vai trò Bách và Lan:** Bách 21 câu, Lan 21 câu. Câu kiến thức: Bách 14, Lan 8. Em không ép cân bằng máy móc: có đoạn Bách nói liền hai câu (4.5–4.6) và Lan mở các đoạn kể chuyện ở 2.2, 3.2, 3.6, 4.7. Cặp hỏi–đáp công thức còn **một** chỗ (4.1–4.2) và ở đó Lan không trả lời mà đoán sai.

## 3. Lỗi dữ liệu diễn xuất và kiểm tra tự động

**Quét lại toàn bộ 43 câu V2:** 8 chỗ lệch giữa chỉ dẫn và lời thoại.

| Câu V2 | Chỗ lệch |
|---|---|
| 2.2 | từ nhấn "cả một xóm" không có trong lời thoại |
| 2.5 | từ nhấn "đón Tết" không có |
| 3.3 | từ nhấn "sức trâu bò" không có |
| 3.4 | chỉ dẫn tốc độ nhắc "thật trong" không có (lời thoại đã đổi, chỉ dẫn còn cũ) |
| 3.7 | từ nhấn "bay hơi" không có |
| 4.4 | từ nhấn "không còn thơm" không có (lời thoại là "hết thơm luôn") |
| 4.10 | từ nhấn "hai mươi năm", lời thoại là "ba mươi năm" |
| 5.1 | từ nhấn "đáng quý nhất" không có |

Nguyên nhân: V2 sửa lời thoại bằng tay nhưng dữ liệu đi kèm (nhấn, tốc độ, ngắt nghỉ, B-roll, ngữ cảnh) không sinh lại.

**Cách sửa trong V2.1:** `tools/script_v2.py derive` tính lại số từ, ngắt nghỉ, thời lượng, ngữ cảnh trước/sau, giây B-roll và tổng hợp timeline từ lời thoại; `check` từ chối nếu dữ liệu dẫn xuất cũ hơn lời thoại. Các kiểm tra tự động hiện có: từ nhấn, cụm trong chỉ dẫn tốc độ và cử chỉ, cụm kích hoạt B-roll và vị trí ngắt nghỉ phải nằm trong lời thoại; dữ liệu dẫn xuất và ngữ cảnh phải khớp; không đọc năm; số liệu phải khai báo và có từ hai nhóm nguồn độc lập; chỉ một câu camera và là câu outro; cảnh có địa danh hoặc người cụ thể không được dùng AI; mô-típ hình không lặp quá hai lần; không dùng lại cùng một cảnh; tối đa 24 từ; câu ngắn ≥ 25%; thán từ ≤ 3; dấu ba chấm ≤ 2; chuỗi kiến thức ≥ 75% B-roll; bản bỏ đoạn có điều kiện vẫn phải đạt.

**Kết quả hiện tại:** `check` báo 0 lỗi, 0 cảnh báo (cả bản đủ và bản bỏ đoạn anh Yên).

**Bài thử lỗi cố ý** (để chứng minh công cụ không chỉ báo "xanh"):

| Lỗi cố ý | Kết quả |
|---|---|
| Từ nhấn không khớp lời thoại (như lỗi 2.2 cũ) | BẮT ĐƯỢC |
| Cụm kích hoạt B-roll không có trong lời thoại | BẮT ĐƯỢC |
| Ngắt đặc biệt không có trong lời thoại | BẮT ĐƯỢC |
| Sửa lời thoại mà không derive lại (dữ liệu dẫn xuất cũ) | BẮT ĐƯỢC |
| Đọc năm xuất bản trong lời thoại | BẮT ĐƯỢC |
| Số liệu chỉ có một nhóm nguồn | BẮT ĐƯỢC |
| Số liệu trong lời thoại chưa khai báo | BẮT ĐƯỢC |
| Hook nhìn camera | BẮT ĐƯỢC |
| Hai câu nhìn camera | BẮT ĐƯỢC |
| AI trên câu có địa danh | BẮT ĐƯỢC |
| Dùng lại cùng một cảnh | BẮT ĐƯỢC |
| Chỉ dẫn tốc độ nhắc cụm không có trong lời thoại (như lỗi 3.4 cũ) | BẮT ĐƯỢC |

## 4. Thiết kế diễn xuất

**Mục đích giao tiếp:** giải thích 11, kể chuyện 10, suy ngẫm 8, phản ứng 5, chuyển chủ đề 3, đồng cảm 3, tò mò 2. Mỗi mục đích có bộ ngắt nghỉ riêng (giây), không còn một nhịp cho mọi dấu câu:

| Mục đích | Dấu phẩy | Hết câu trong lời | Khoảng đáp sau câu |
|---|---:|---:|---:|
| tò mò | 0,2 | 0,3 | 0,2 |
| phản ứng | 0,2 | 0,2 | 0,2 |
| giải thích | 0,3 | 0,4 | 0,3 |
| kể chuyện | 0,3 | 0,4 | 0,3 |
| đồng cảm | 0,3 | 0,5 | 0,5 |
| suy ngẫm | 0,3 | 0,5 | 0,5 |
| chuyển chủ đề | 0,2 | 0,3 | 0,3 |

Ngoài ra có ngắt suy ngẫm đặc biệt 0,5–0,8 giây ở 4 câu (ví dụ 5.8 sau "sự kiên nhẫn"). Các số này nằm trong khoảng anh đưa; chỉ nghe thử mới biết nhịp có đúng không.

**Tốc độ 2,8 từ/giây** chỉ để ước tính timeline và được ghi trong file là "không phải mệnh lệnh". Dữ liệu ngữ cảnh gồm: câu trước, câu sau, lý do nhân vật nói câu này, và cờ `read_aloud: false` (chỉ phục vụ diễn xuất, tuyệt đối không đọc thành lời; khi sinh prompt sẽ ghi rõ điều đó).

**Cử chỉ và phản ứng người nghe:** chỉ 5/42 câu có cử chỉ, 3/42 câu có chỉ dẫn người nghe; còn lại để trống, tức là không bắt nhân vật gật, cười hay cử động tay. Công cụ báo lỗi nếu hơn 60% câu có cử chỉ.

Ví dụ dữ liệu một câu (4.3):
```
{
 "e": "4.3",
 "spk_name": "Bách",
 "purpose": "giải thích",
 "text": "Họ nhìn màu và độ sánh. Mật đạt thì đặc mịn, nâu vàng, và phải thơm.",
 "stress": [
  "màu",
  "độ sánh",
  "thơm"
 ],
 "pace": "vừa",
 "gesture": null,
 "listener": null,
 "pauses": [
  {
   "after": "u và độ sánh.",
   "mark": ".",
   "sec": 0.4
  },
  {
   "after": "thì đặc mịn,",
   "mark": ",",
   "sec": 0.28
  },
  {
   "after": "ịn, nâu vàng,",
   "mark": ",",
   "sec": 0.28
  }
 ],
 "speech_sec": 6.7,
 "gap_sec": 0.3,
 "timeline_sec": 7.0,
 "source_clip_sec": 7.5,
 "context": {
  "before": "Lan: Em đoán là canh giờ. Nhưng mỗi nơi nấu một kiểu thế thì chắc không phải.",
  "after": "Lan: Vậy là dùng mắt, dùng cả mũi nữa.",
  "why": "Bách trả lời bằng điều nhiều bài báo cùng mô tả.",
  "read_aloud": false
 }
}
```

## 5. B-roll theo trình tự kể chuyện

Trình tự nhóm theo thời gian: C → B → A → D. Nhóm A mở phần mùa vụ, B ở phần ép, lọc, nấu, **C ở phần dấu hiệu và kinh nghiệm (trọng tâm)**, D ở phần giữ nghề. Có một lần quay lại A (câu 4.12, nói về chọn giống) vì nội dung nhắc tới ruộng mía; em để nguyên vì chọn giống là đúng bản chất câu nói.

| Nhóm | Số cảnh | Giây trên timeline |
|---|---:|---:|
| A – ruộng, thân mía, thu hoạch, vận chuyển | 8 | 23,7 |
| B – làng nghề, ép, lọc, chuẩn bị nấu (gồm đồ họa) | 15 | 46,8 |
| C – giữ lửa, khuấy, vớt bọt, màu và độ sánh | 11 | 32,5 |
| D – đôi tay, kinh nghiệm, thành quả | 7 | 31,1 |

Tăng thu hoạch và cận cảnh thân mía: nhóm A có 8 cảnh (chặt mía, tước lá, bó mía, chở mía, cận thân mía, đốt mía, mặt cắt, bàn tay kiểm tra thân mía). V2 chỉ có vài cảnh. Hạn chế lặp hình: mô-típ khói bếp và chảo sôi tối đa 2 lần, không cảnh nào dùng 2 lần; không còn cảnh "người ngồi canh lửa" lặp.

**Phân loại nguồn:** REAL (quay thật), LICENSED (kho có giấy phép), AI_RECONSTRUCTION (tái hiện, bổ sung), GRAPHIC (đồ họa, bản đồ, mốc thời gian). Quy tắc công cụ kiểm tra: cảnh trên câu nêu địa danh hoặc người cụ thể (Giang Sơn Đông, Anh Sơn, Đô Lương, Nghĩa Hưng, làng Găng, anh Yên) **chỉ được REAL, LICENSED có chú thích minh họa, hoặc GRAPHIC**; cảnh có trẻ em không dùng AI. Với địa danh, em dùng bản đồ đồ họa thay cho cảnh AI.

**Thăm dò kho tư liệu có giấy phép (Shutterstock, chỉ xem bản xem trước, chưa mua, chưa kiểm tra giấy phép):**

| Cảnh cần | Ứng viên (mã clip) | Ghi chú |
|---|---|---|
| Chặt mía, thu hoạch (A) | 1104132423, 1046288929, 3877553323 | Nông dân châu Á, 4K; chưa xác nhận quay ở Việt Nam |
| Chuốt vỏ, tước lá (B) | 1018664413, 1095911343 | Gần đúng; chưa đúng dao lưỡi cong |
| Ép mía, nước mía chảy (B) | 4234674857, 3893164965, 1104440855, 3972005111 | Nhiều ứng viên cận cảnh; 19033000 là quầy nước mía ở Việt Nam nhưng là bán lẻ, không phải làng nghề |
| Nấu mật, sôi chảo (C) | 20579389, 14406547, 3962898201 | Ít; 3962898201 quay ở Bangladesh. Chưa đủ cho giữ lửa, khuấy, vớt bọt, màu và độ sánh |

Kết luận: nhóm A và B có thể bổ sung bằng tư liệu có giấy phép (chỉ cho câu không nêu địa danh). **Nhóm C gần như không có sẵn; cần quay thật hoặc dùng cảnh AI có chú thích.** Pexels và Pixabay em chưa kiểm tra.

Toàn bộ 41 cảnh, loại nguồn, nơi tìm, quyền sử dụng và trạng thái xác minh ở `danh_muc_tu_lieu_tap3_v2_1.csv`. Trạng thái hiện tại của mọi cảnh: **CHƯA TÌM**.

**Chú thích hình (caption):** thông tin nguồn (tên báo, tháng, năm, nơi) nằm ở trường `caption` của câu và cảnh, đi cùng hình khi dựng, không đọc thành lời. Cảnh AI luôn kèm "Hình ảnh minh họa".

## 6. Kiểm chứng kiến thức

Báo cáo riêng: `KIEM_CHUNG_NGUON_TAP3_V2_1.md`. Tóm tắt:

| Mục | Kết luận | V2.1 nói |
|---|---|---|
| 150 hộ | ĐỊNH TÍNH | "cả trăm hộ" + "Báo từng ghi" + chú thích báo 01/2020 |
| 70–80 năm | BỎ SỐ, ĐỊNH TÍNH | "có từ mấy chục năm nay" (không nêu địa điểm) |
| Hai tháng trước Tết | ĐẠT (đổi cách nói) | "từ khoảng tháng mười một âm lịch là vào vụ, rộ nhất giữa tháng chạp" |
| Lọc ba lần | ĐỊNH TÍNH | "lọc kỹ", "có nơi cho qua nhiều lớp lọc" |
| Bốn tiếng | BỎ SỐ CỤ THỂ | "mỗi nơi một kiểu"; khoảng giá trị "một, hai tiếng" và "bốn tiếng trở lên" |
| Năm, sáu tiếng | BỎ (gộp vào "bốn tiếng trở lên") | không đọc riêng |
| Hơn ba mươi năm | ĐỊNH TÍNH | "làm nghề lâu năm", chú thích Báo Nghệ An 01/2017 |
| Giống Tân Đại Đường | BỎ TÊN GIỐNG; ĐỂ ĐẶC ĐIỂM, GẮN NƠI | "Ở Giang Sơn Đông người ta chọn giống mía cây cứng, ít đổ, nhiều nước ngọt" + chú thích. Tên giống chỉ đưa vào chú thích nếu anh duyệt ngoại lệ. |
| Hàng trăm hộ làm đường | ĐẠT (có lưu ý) | "Gần đây báo còn ghi, ở xã Nghĩa Hưng vẫn có hàng trăm hộ làm mật và làm đường" |
| Câu chuyện anh Yên (bài Đại Đoàn Kết 2025) | CÓ ĐIỀU KIỆN (một nguồn) | Không nêu tên. "bỏ nghề thầu xây dựng, cùng vợ về nấu mật làm đường phên". Đoạn đánh dấu conditional; bỏ đi thì kịch bản vẫn liền mạch. |
| Phân biệt đường phên và mật | ĐÃ PHÂN BIỆT | Câu 5.1 nói "làm mật và làm đường"; câu 5.5 nói "nấu mật làm đường phên"; chú thích ghi sản phẩm là đường phên. |
| Ép mía thuê | ĐẠT | "Có người chuyên ép mía thuê cho cả xóm, tính tiền theo từng nồi nước mía" (không nêu giá) |

## 7. Timeline: một cách tính, một phạm vi

**Phạm vi:** Phần nội dung chính = hook + toàn bộ lời thoại + khoảng đáp giữa các câu. KHÔNG gồm logo 3,6 giây và màn hình kết thúc. B-roll chèn lên đúng lúc lời thoại đang chạy nên KHÔNG cộng thêm thời gian.

Bốn loại thời lượng được tách riêng:

| Loại | Ý nghĩa | V2.1 |
|---|---|---:|
| Lời thoại ước tính | số từ ÷ 2,8 cộng ngắt nghỉ trong câu | 224,6 s |
| Khoảng đáp | nhịp nghỉ giữa hai lượt, theo mục đích giao tiếp | 13,8 s |
| **Thời lượng trên timeline** | lời thoại + khoảng đáp (B-roll nằm lên trên, không cộng thêm) | **239,3 s** |
| Clip nguồn | thoại: lời + 0,8 giây đệm kỹ thuật để cắt; B-roll: giây dùng + 1,5 giây | thoại 258,2 s; B-roll 195,6 s |

Trong 239,3 giây timeline: B-roll 134,1 s (56,0%), cận cảnh studio 53,1 s (22,2%), toàn cảnh studio 52,1 s (21,8%). Ba phần cộng đúng bằng tổng, không cộng trùng B-roll với thoại.

**Màn hình kết thúc:** pipeline hiện tại phủ khung 10 giây lên 10 giây cuối của video, không kéo dài thêm. Nên tổng là **242,9 s** (nội dung + logo). Nếu muốn đuôi 10 giây độc lập như cách tính của anh thì tổng là **252,9 s**. Cả hai con số nằm trong JSON và CSV.

**Đối chiếu số anh tính từ CSV V2:** 239,9 s, B-roll 135,1 s, cận 51,8 s, toàn 53 s, và 253,5 s cả logo và đuôi 10 giây. V2.1 tính lại bằng cùng cách, với dữ liệu mới nên các số khác (tổng hợp ở trên).

Nếu bỏ đoạn anh Yên: 225,5 s, B-roll 56.6%, toàn 20.1%.

| Đoạn | Từ giây | Đến giây |
|---|---:|---:|
| Hook | 0,0 | 4,4 |
| Mở đầu | 4,4 | 28,2 |
| Làng nghề và mùa mật | 28,2 | 59,6 |
| Người nông dân, người thợ (ép, lọc, nấu) | 59,6 | 106,7 |
| Dấu hiệu và kinh nghiệm | 106,7 | 181,4 |
| Giữ nghề | 181,4 | 231,2 |
| Kết | 231,2 | 239,3 |

## 8. Storyboard (từng câu)

| Câu | Giây | Người nói, góc | Mục đích | B-roll (nhóm, mã cảnh, giây dùng) | Âm thanh môi trường |
|---|---|---|---|---|---|
| 0.1 | 0,0–4,4 | Lan, cận | tò mò | C-C01 (2,0) | củi cháy, mật sôi lăn tăn, khuấy chảo, vớt bọt |
| 1.1 | 4,4–12,1 | Bách, toàn | chuyển chủ đề | — | — |
| 1.2 | 12,1–18,4 | Lan, toàn | phản ứng | — | — |
| 1.3 | 18,4–25,1 | Bách, toàn | chuyển chủ đề | B-B01 (3,4) | tiếng máy ép, nước mía chảy, nước chảy qua vải lọc |
| 1.4 | 25,1–28,2 | Lan, cận | phản ứng | — | — |
| 2.1 | 28,2–34,7 | Bách, cận | kể chuyện | A-A01 (5,2) | gió qua ruộng mía, lá mía xào xạc, tiếng chặt mía |
| 2.2 | 34,7–41,3 | Lan, cận | giải thích | B-B11 (2,4); B-B16 (3,6) | tiếng máy ép, nước mía chảy, nước chảy qua vải lọc |
| 2.3 | 41,3–44,9 | Bách, cận | suy ngẫm | — | — |
| 2.4 | 44,9–48,1 | Lan, cận | giải thích | — | — |
| 2.5 | 48,1–57,0 | Bách, cận | kể chuyện | A-A02 (2,3); A-A03 (3,4); A-A05 (2,3) | gió qua ruộng mía, lá mía xào xạc, tiếng chặt mía |
| 2.6 | 57,0–59,6 | Lan, toàn | đồng cảm | — | — |
| 3.1 | 59,6–64,5 | Bách, cận | kể chuyện | A-A04 (1,3); B-B02 (1,3); B-B03 (1,9) | gió qua ruộng mía, lá mía xào xạc, tiếng chặt mía, tiếng máy ép, nước mía chảy, nước chảy qua vải lọc |
| 3.2 | 64,5–69,9 | Lan, cận | kể chuyện | B-B12 (1,9); B-B04 (2,9) | tiếng máy ép, nước mía chảy, nước chảy qua vải lọc |
| 3.3 | 69,9–73,0 | Bách, toàn | đồng cảm | — | — |
| 3.4 | 73,0–79,3 | Lan, cận | giải thích | B-B06 (2,3); B-B05 (3,4) | tiếng máy ép, nước mía chảy, nước chảy qua vải lọc |
| 3.5 | 79,3–86,5 | Bách, cận | giải thích | B-B07 (3,2); B-B08 (3,2) | tiếng máy ép, nước mía chảy, nước chảy qua vải lọc |
| 3.6 | 86,5–93,2 | Lan, cận | giải thích | B-B14 (3,9); B-B09 (2,1) | tiếng máy ép, nước mía chảy, nước chảy qua vải lọc |
| 3.7 | 93,2–102,7 | Bách, cận | giải thích | B-G01 (8,6) | tiếng máy ép, nước mía chảy, nước chảy qua vải lọc |
| 3.8 | 102,7–106,7 | Lan, cận | suy ngẫm | — | — |
| 4.1 | 106,7–112,2 | Bách, toàn | tò mò | — | — |
| 4.2 | 112,2–118,3 | Lan, cận | phản ứng | — | — |
| 4.3 | 118,3–125,4 | Bách, cận | giải thích | C-C02 (2,1); C-C03 (2,1); C-C04 (2,1) | củi cháy, mật sôi lăn tăn, khuấy chảo, vớt bọt |
| 4.4 | 125,4–128,6 | Lan, toàn | phản ứng | — | — |
| 4.5 | 128,6–132,4 | Bách, cận | giải thích | C-C05 (3,4) | củi cháy, mật sôi lăn tăn, khuấy chảo, vớt bọt |
| 4.6 | 132,4–138,0 | Bách, cận | giải thích | C-C06 (3,0); C-C07 (2,0) | củi cháy, mật sôi lăn tăn, khuấy chảo, vớt bọt |
| 4.7 | 138,0–143,3 | Lan, cận | kể chuyện | C-C11 (4,8) | củi cháy, mật sôi lăn tăn, khuấy chảo, vớt bọt |
| 4.8 | 143,3–151,6 | Bách, cận | kể chuyện | C-C09 (3,0); C-C10 (4,5) | củi cháy, mật sôi lăn tăn, khuấy chảo, vớt bọt |
| 4.9 | 151,6–155,5 | Lan, cận | giải thích | C-C12 (3,5) | củi cháy, mật sôi lăn tăn, khuấy chảo, vớt bọt |
| 4.10 | 155,5–158,8 | Bách, toàn | suy ngẫm | — | — |
| 4.11 | 158,8–167,7 | Lan, cận | kể chuyện | D-D01 (4,8); A-A07 (3,2) | tiếng lò nền nhẹ, tiếng rót mật, gió qua ruộng mía, lá mía xào xạc, tiếng chặt mía |
| 4.12 | 167,7–174,3 | Bách, cận | giải thích | A-A08 (2,4); A-A06 (3,6) | gió qua ruộng mía, lá mía xào xạc, tiếng chặt mía |
| 4.13 | 174,3–181,4 | Lan, cận | suy ngẫm | D-D06 (4,3) | tiếng lò nền nhẹ, tiếng rót mật |
| 5.1 | 181,4–188,9 | Bách, cận | kể chuyện | B-B13 (2,7); D-D05 (4,0) | tiếng máy ép, nước mía chảy, nước chảy qua vải lọc, tiếng lò nền nhẹ, tiếng rót mật |
| 5.2 | 188,9–190,8 | Lan, cận | phản ứng | — | — |
| 5.3 | 190,8–196,2 | Bách, cận | kể chuyện | D-D07 (4,8) | tiếng lò nền nhẹ, tiếng rót mật |
| 5.4 | 196,2–200,3 | Lan, cận | suy ngẫm | — | — |
| 5.5 (có điều kiện) | 200,3–207,3 | Bách, cận | kể chuyện | D-D02 (6,4) | tiếng lò nền nhẹ, tiếng rót mật |
| 5.6 (có điều kiện) | 207,3–214,0 | Lan, toàn | đồng cảm | — | — |
| 5.7 | 214,0–219,8 | Bách, toàn | suy ngẫm | — | — |
| 5.8 | 219,8–227,8 | Lan, toàn | suy ngẫm | D-D03 (4,8) | tiếng lò nền nhẹ, tiếng rót mật |
| 5.9 | 227,8–231,2 | Bách, toàn | suy ngẫm | D-D04 (2,0) | tiếng lò nền nhẹ, tiếng rót mật |
| 6.1 | 231,2–239,3 | Lan, cận | chuyển chủ đề | — | — |

Âm thanh môi trường chỉ là lớp nền khi chuyển sang B-roll, nhỏ hơn thoại, vào nhẹ trước khi đổi hình; nhạc nền hạ 8–12 dB khi có thoại (theo chỉ thị).

## 9. Kế hoạch cụm thử và QC tiền kỳ

### Cụm thử sau khi V2.1 được duyệt
Các câu 4.1, 4.2, 4.3, 4.4 (tương ứng 4.1, 4.2, 4.3, 4.3b của V2) và cảnh B-roll C02, C03, C04 trong câu 4.3, dựng thành đoạn khoảng 21,9 giây trên timeline (mục tiêu 20–25 giây). Đánh giá **cả đoạn**, không chỉ từng clip: giọng tự nhiên, biểu cảm, ngắt nghỉ, nhịp phản hồi giữa hai người, hướng nhìn, khẩu hình, đồng nhất nhân vật, chuyển cảnh, B-roll, âm thanh môi trường. Sau cụm đạt mới kiểm riêng hook và outro. Chỉ sản xuất hàng loạt khi anh duyệt. Nếu ASR chưa chạy được, em kiểm lời thoại thủ công (nghe và đối chiếu từng câu) và ghi rõ đây là kiểm tra thủ công, không đánh PASS tự động.

### QC tiền kỳ

| Tiêu chí | Trạng thái | Ghi chú |
|---|---|---|
| Đúng trọng tâm (con người, nghề, kinh nghiệm, giữ nghề) | PASS | Tự đánh giá |
| Không lặp Tập 1–2 | PASS / WARNING | Tập 1: không trùng (24 câu thoại, chưa đọc DOCX). Tập 2: còn nhắc ngắn việc vớt bọt có chủ ý (câu 4.8) |
| Lời thoại tự nhiên | NOT TESTED | Mới đo chỉ số (11/42 câu ≤ 8 từ, 0 thán từ mở câu, 0 dấu ba chấm, 0 câu đọc năm); chưa nghe |
| Cân bằng Bách và Lan | PASS | 21/21 câu, kiến thức 14/8 |
| Hook 3–5 giây | WARNING | Ước 4,1 s (11 từ); chưa nghe, cần đo trên clip thật |
| Outro dẫn đúng Tập 4, không nhắc Tập 7 | PASS | |
| Một câu nhìn camera | PASS | Chỉ 6.1 |
| Kiến thức xác minh | WARNING | 5/9 mục chuyển định tính hoặc bỏ, 4/9 giữ định lượng có hai nguồn; còn các chi tiết một nguồn đã ghi rõ ở chú thích; chuyện anh Yên có điều kiện |
| Dữ liệu diễn xuất khớp lời thoại | PASS | Công cụ tự kiểm; 12/12 bài thử lỗi bị bắt |
| Timeline thống nhất giữa JSON, CSV, Markdown | PASS | Cùng sinh từ JSON |
| Độ phủ B-roll | WARNING | 56.0% (mục tiêu 60% khi dựng); chuỗi kiến thức ≥ 75% |
| Tư liệu thật cho cảnh nêu địa danh | FAIL | Chưa có REAL nào; hiện dùng bản đồ đồ họa và cảnh chung |
| Tư liệu nhóm C (trọng tâm) | FAIL | Kho có giấy phép gần như không có; cần quay thật |
| Hình đúng thực tế (dao lưỡi cong, vợt lưới vải màn, chảo gang) | NOT TESTED | Chưa có hình |
| Prompt không mâu thuẫn | NOT TESTED | Chưa sinh prompt |
| Giọng, ngắt nghỉ, khẩu hình, ánh mắt, nối tư thế, âm thanh | NOT TESTED | Cần clip thật |
| ASR dò mất/lặp chữ | NOT TESTED | huggingface.co vẫn bị chặn; môi trường hiện tại không cho em sửa mạng (môi trường mặc định không chỉnh được) |
| Cụm thử, hook, outro, hậu kỳ | NOT TESTED | Chưa có clip |

## 10. Những điều còn cần anh quyết định

1. **Anh Yên:** nguồn duy nhất là Đại Đoàn Kết 11/2025, bài nói về đường phên. Em đề xuất giữ làm đoạn kết cảm xúc **nếu** anh duyệt ngoại lệ một nguồn hoặc em xác minh thêm được (liên hệ báo hoặc xưởng). Nếu không, bỏ hai câu 5.5–5.6, kịch bản vẫn liền mạch.
2. **Ngoại lệ chi tiết một nguồn:** các chi tiết như nước mía phải nấu trong ngày, chỉnh lửa tùy ý, mía bẩn nhiều bọt, em học sinh phụ nhà, mật từng phổ biến miền Trung chỉ có một nguồn nhưng không có số liệu. Em để lại, có chú thích. Anh muốn bỏ chỗ nào?
3. **Tên giống Tân Đại Đường:** chỉ một nguồn, em không đọc trong lời thoại. Có đưa vào chú thích không?
4. **Ảnh cận Bách:** ảnh toàn cảnh mới chỉ có Bách ở góc nhỏ (cắt ra bị mờ, không dùng làm ảnh cận được). So bằng mắt, Bách trong ảnh cận cũ trùng với Bách trong ảnh toàn cảnh mới (tóc, áo polo đỏ, kệ phía sau). Em đề xuất tạm dùng ảnh cũ (1280×720, nhỏ hơn ảnh Lan 1672×941). Anh xác nhận, hoặc gửi ảnh cận Bách mới cùng bộ.
5. **Nguồn hình nhóm C:** quay thật tại một lò mật (ưu tiên), mua cảnh stock gần đúng cho câu không nêu địa danh, hay dùng cảnh AI có chú thích?
6. **Màn hình kết thúc:** phủ lên 10 giây cuối (tổng 242,9 s) hay thêm đuôi (tổng 252,9 s).
7. **Công cụ:** sau khi anh duyệt, em đổi giới hạn câu camera trong `build_episode.py` từ 2 xuống 1, đổi ước tính tốc độ và bỏ câu ép thời gian trong prompt, rồi thêm các khối prompt còn thiếu. Chưa làm.

## 11. Danh sách bàn giao

- `TAP3/script_tap3_v2_1_DRAFT.json`: kịch bản V2.1 (nguồn dữ liệu duy nhất).
- `so_sanh_v2_sang_v2_1.csv`: đối chiếu từng câu V2 và V2.1.
- `timeline_tap3_v2_1.csv`: timeline từng câu và tổng hợp.
- `danh_muc_tu_lieu_tap3_v2_1.csv`: danh mục cảnh cần tìm.
- `KIEM_CHUNG_NGUON_TAP3_V2_1.md`: báo cáo kiểm chứng nguồn.
- `tools/script_v2.py`: công cụ sinh dữ liệu dẫn xuất và kiểm tra.
- Mục 8 của báo cáo này là storyboard; mục 9 là QC tiền kỳ; mục 10 là danh sách quyết định.
- V1 (`script_tap3.json`) và V2 (`script_tap3_v2_DRAFT.json`) giữ nguyên.
