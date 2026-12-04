#!/bin/bash
# Kiểm tra kỹ thuật 1 clip: thông số, đen/đứng hình/khoảng lặng, khung hình mỗi 1s + contact sheet.
# Dùng: probe_clip.sh <clip.mp4> <out_dir>
set -u
IN="$1"; OUT="$2"; mkdir -p "$OUT/frames"
ffprobe -v error -show_entries format=duration,size,bit_rate:stream=index,codec_type,codec_name,width,height,display_aspect_ratio,r_frame_rate,avg_frame_rate,nb_frames,pix_fmt,sample_rate,channels,duration -of json "$IN" > "$OUT/probe.json"
# Giải mã toàn bộ để phát hiện lỗi stream
ffmpeg -v error -nostdin -i "$IN" -f null - 2> "$OUT/decode_errors.txt"
# Đen / đứng hình / khoảng lặng / âm lượng
ffmpeg -nostdin -hide_banner -i "$IN" -vf "blackdetect=d=0.2:pix_th=0.10,freezedetect=n=-60dB:d=0.8" \
  -af "silencedetect=n=-35dB:d=0.4,volumedetect" -f null - 2> "$OUT/detect.txt"
grep -E "black_start|freeze_start|freeze_duration|silence_start|silence_end|mean_volume|max_volume" "$OUT/detect.txt" > "$OUT/detect_summary.txt"
# Khung hình mỗi 1 giây (toàn clip) + điểm chuyển cảnh
ffmpeg -v error -nostdin -i "$IN" -vf "fps=1,scale=640:-2" "$OUT/frames/t%03d.jpg"
ffmpeg -v error -nostdin -i "$IN" -vf "select='gt(scene,0.25)',showinfo,scale=640:-2" -vsync vfr "$OUT/frames/scene_%02d.jpg" 2> "$OUT/scenes.txt"
grep -o "pts_time:[0-9.]*" "$OUT/scenes.txt" > "$OUT/scene_times.txt"
# Contact sheet 4 cột, nhãn thời gian
ffmpeg -v error -nostdin -i "$IN" -vf "fps=1,scale=480:-2,drawtext=text='%{pts\:hms}':x=8:y=8:fontsize=22:fontcolor=yellow:borderw=2,tile=4x4" -frames:v 4 "$OUT/sheet_%d.jpg"
# Audio WAV 16k cho nhận dạng giọng nói
ffmpeg -v error -nostdin -y -i "$IN" -vn -ac 1 -ar 16000 "$OUT/audio16k.wav" 2>/dev/null || echo "NO_AUDIO" > "$OUT/no_audio.txt"
echo "DONE $IN"
