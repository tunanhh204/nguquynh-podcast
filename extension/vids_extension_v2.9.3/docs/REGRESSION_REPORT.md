# Regression report v2.8.0 (P3 + K1)

- 83/83 old IDs kept; v2.7 pkYes/pkNo replaced by per-take "Dùng" buttons and pkNext; new #wheel, #wSegs, #wLabel, #wHint.
- Playwright (stubbed Chrome, real Tập 1 clips as vault blobs): all takes play, hover take 3 unmutes only take 3; key 1 + Enter sends `pick`; right-click then drag down-right selects "Bỏ qua" and release sends `skip`; holding Space and moving up selects "Bắt đầu"; no page errors.
- Headless Chromium does not fire a native contextmenu on right mouse down, so the test dispatched it; real Chrome fires it on mouse down (macOS/Linux) or mouse up (Windows: the wheel then stays open until you click a command).
- Not verified inside real Google Vids.

# Regression report v2.7.0 (option A)

- 83/83 old IDs kept; new: bPickQ, pickBadge, cmdBar, pickSheet, pkBg, pkHead, pkClose, pkQ, pkDeck, pkNo, pkYes, pkRegen, palette, palIn, palList (+ dynamic pkTop, pkVid, snack).
- Playwright test with stubbed Chrome APIs and real Tập 1 clips as vault blobs: thumbnails render; badge = 1 for one review item; ← moves to take 2/5; → sends `pick` and closes the sheet when no other line waits; Ctrl K opens palette, "tao lai" (no accents) finds "Tạo lại câu đang chọn", "7" offers "Đi tới câu 7"; no page errors.
- Pick uses the existing `pick` command (same as the versions modal). Regen = `select` + `regen` (existing commands).
- Not verified inside real Google Vids.

# Regression report v2.6.0 (icon rail + clip grid)

- 83/83 old IDs kept, no duplicates, every `$()` id exists; `node --check` passes; manifest 2.6.0.
- Screenshots: grid, list, settings drawer, light theme; no page errors (stubbed Chrome APIs).
- Thumbnails come from IndexedDB vault blobs (`PSVault.blob`), decoded 2 at a time. Not verified with real vault data here: the screenshot used Tập 1 frames injected for demo.
- Row markup gained one `.thumb` div (hidden in list view); click/select/shot/versions handlers unchanged.

# Regression report v2.5.0 (layout: list + bottom dock + drawers)

Same checks re-run on v2.5.0: 83/83 old IDs kept, all `$()` ids exist, HTML tags balanced, `node --check` passes, screenshots of list, ⋯ menu, Settings and Log drawers in dark and light with no page errors. Tab switching changed only to allow closing a drawer by clicking its icon again or pressing Esc.

## v2.4.0 table (still valid)

| Check | How | Result |
|---|---|---|
| All 83 v2.3.21 IDs present, no duplicates | Script: grep ids old vs new | Pass (0 missing, 5 added) |
| Every `$("id")` in sidepanel.js exists in HTML | Script | Pass |
| JS-used selectors (`.top`, `.pr-head .mut`, `.tab[data-t]`, `.pane`) | grep + render in headless Chromium | Pass |
| Syntax of all JS files | `node --check` | Pass |
| manifest.json valid, version 2.4.0 | json parse | Pass |
| Side panel renders, both themes, no page errors | Playwright with stubbed chrome APIs and sample session | Pass (screenshots) |
| Title: page with an input field | Playwright mock page, `title` command | Pass, value set and confirmed |
| Title: page where the title is text that becomes an input on click | Playwright mock page | Pass |
| Title on the real Google Vids page | — | **Not verified here** (no Google sign-in in this environment). Vids' real markup may differ; the log says when the title could not be confirmed |
| Clip creation, download, manifest on real Vids | — | **Not verified here**, logic unchanged from v2.3.21 |


## v2.9.0 (gom menu) — kiểm tra Playwright với chrome API giả

| Mục | Cách kiểm | Kết quả |
|---|---|---|
| 83 ID v2.3.21 + mọi $() id | script grep | đạt |
| node --check mọi JS, manifest JSON | lệnh | đạt |
| ★ Chờ chọn mở trang lọc, ngăn chọn không tự mở | t90.js | đạt |
| Bấm câu chờ chọn mở ngăn "CÂU 05 · 5 BẢN" | t90.js | đạt |
| Vòng lệnh có đúng 6 lệnh | t90b.js | đạt |
| Đang chạy: ẩn Bắt đầu, hiện Dừng | t90b.js | đạt |
| Menu ⋯ có 3 mục | t90b.js | đạt |
| Không lỗi trang | t90/t90b | đạt |
| Chạy trong Google Vids thật | — | chưa kiểm được ở đây |


## v2.9.1 — Playwright với chrome API giả (t91.js, t90.js, t90b.js)

| Mục | Kết quả |
|---|---|
| 83 ID v2.3.21 + mọi $() id, node --check, manifest | đạt |
| Nhãn số bản, nút 🎞 Chọn/Xem, "Chưa có clip", "Đang chọn" | đạt |
| Dòng câu đang chọn có trạng thái | đạt |
| Chip chạy nền khi đang chạy | đạt |
| ⛶ Xem lớn trên 5 bản trong ngăn chọn, cùng mô tả | đạt |
| Tạo lại câu: lần 1 chỉ hỏi, lần 2 mới gửi select+regen | đạt |
| Xóa kho: lần 1 hiện "Xóa 12 bản…", lần 2 mới xóa | đạt |
| Thông báo trống 4 trường hợp | đạt |
| Vòng lệnh 6 mục, menu ⋯ 3 mục, Bắt đầu⇄Dừng, trang ★ | đạt (không đổi) |
| content.js/vault.js/qc.js/policy.js giống hệt v2.9.0 | đạt (diff rỗng) |
| Chạy trong Google Vids thật | chưa kiểm được ở đây |
