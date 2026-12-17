# Ngư Quỳnh Foods Podcast, Tập 1: "Hành trình nguồn gốc và sự phát triển của cây mía"

| Thư mục | Nội dung |
|---|---|
| `input/` | Kịch bản DOCX và JSON prompt gốc |
| `source_clips/` | 49 clip nguồn: line_001–030, vd1–vd19 (vd14 = video.mp4). **Không sửa** |
| `docs/` | Phân tích, đối chiếu và đề xuất timeline (01–07) |
| `OUTPUT/FINAL/` | Video bàn giao hiện tại |
| `OUTPUT/PROJECT/` | Script dựng (`build_edit.py`), EDL, timeline, QC (`qc.py`) |
| `OUTPUT/ASSETS/` | Bản đồ C5, nhạc nền, ảnh tham chiếu |
| `OUTPUT/REPORT/` | Báo cáo QC, prompt clip bổ sung, báo cáo cài ChatCut |
| `work/` | Dữ liệu phân tích trung gian |

Dựng lại: `cd OUTPUT/PROJECT && python3 build_edit.py && python3 qc.py`.

**Video cuối** được chia thành nhiều phần (GitHub giới hạn 100 MB mỗi file). Ghép lại:
```bash
cd OUTPUT/FINAL && cat parts/NGU_QUYNH_FOODS_PODCAST_FINAL.mp4.part* > NGU_QUYNH_FOODS_PODCAST_FINAL.mp4 && sha256sum -c parts/SHA256.txt
```

## Quy trình chung cho các tập tiếp theo
| Thư mục | Nội dung |
|---|---|
| `series/` | Đề cương 8 tập, bài học Tập 1–2, quy trình "Tập ?", mẫu kịch bản, cấu hình nhân vật và ảnh tham chiếu dùng chung |
| `tools/build_episode.py` | Sinh prompt Google Vids, kịch bản DOCX và bảng theo dõi từ một file `TAPn/script_tapn.json` |
