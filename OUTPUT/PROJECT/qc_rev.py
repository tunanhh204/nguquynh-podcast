"""QC tự động cho FINAL (3 vòng). Ghi OUTPUT/REPORT/qc_data/*.  Dùng: python3 qc.py [file.mp4]"""
import json, os, re, subprocess, sys, unicodedata, difflib
import numpy as np
ROOT = '/home/user/nguquynh_tap1'; OUTD = f'{ROOT}/OUTPUT'
FINAL = sys.argv[1] if len(sys.argv) > 1 else f'{OUTD}/FINAL/NGU_QUYNH_PODCAST_REVISED.mp4'
QD = f'{OUTD}/REPORT/qc_data_rev'; os.makedirs(QD, exist_ok=True)
TL = json.load(open(f'{OUTD}/PROJECT/timeline_revised.json'))
DOCX = {e['id']: e['text'] for e in json.load(open(f'{ROOT}/docs/docx_entries.json'))}
sh = lambda c: subprocess.run(c, capture_output=True, text=True)
R = {}

# ---------------- Vòng 3 (kỹ thuật) – làm trước để biết file hợp lệ
p = json.loads(sh(['ffprobe', '-v', 'error', '-show_format', '-show_streams', '-of', 'json', FINAL]).stdout)
v = next(s for s in p['streams'] if s['codec_type'] == 'video'); a = next(s for s in p['streams'] if s['codec_type'] == 'audio')
nb = int(sh(['ffprobe', '-v', 'error', '-select_streams', 'v', '-count_frames', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', FINAL]).stdout)
dec = sh(['ffmpeg', '-nostdin', '-v', 'error', '-i', FINAL, '-f', 'null', '-']).stderr.strip()
head = open(FINAL, 'rb').read(64); faststart = head.find(b'moov') != -1 or open(FINAL, 'rb').read(4096).find(b'moov') != -1
R['tech'] = dict(duration=float(p['format']['duration']), size_mb=round(int(p['format']['size']) / 1e6, 1), vcodec=v['codec_name'], profile=v.get('profile'),
                 w=v['width'], h=v['height'], fps=v['r_frame_rate'], pix=v['pix_fmt'], frames=nb, acodec=a['codec_name'], ar=a['sample_rate'],
                 ch=a['channels'], abitrate=a.get('bit_rate'), decode_errors=dec or 'none', faststart=faststart,
                 expected_duration=TL['total'], dur_diff=round(float(p['format']['duration']) - TL['total'], 3))

# ---------------- Vòng 1 (hình)
def detect(filt, pat):
    r = sh(['ffmpeg', '-nostdin', '-hide_banner', '-i', FINAL, '-vf', filt, '-an', '-f', 'null', '-']).stderr
    return re.findall(pat, r)
R['black'] = detect('blackdetect=d=0.08:pic_th=0.92', r'black_start:([\d.]+) black_end:([\d.]+)')
R['freeze'] = detect('freezedetect=n=0.002:d=1.2', r'freeze_start: ([\d.]+)|freeze_end: ([\d.]+)')
crop = sh(['ffmpeg', '-nostdin', '-hide_banner', '-i', FINAL, '-vf', 'cropdetect=limit=24:round=2:reset=1', '-an', '-f', 'null', '-']).stderr
cr = re.findall(r't:([\d.]+) crop=(\d+):(\d+):(\d+):(\d+)', crop)
R['letterbox'] = [(float(t), int(w), int(h)) for t, w, h, x, y in cr if int(h) < 1040 or int(w) < 1880]
# ảnh điểm cắt: khung trước/sau mỗi điểm nối
cuts = sorted({round(s['tl_in'], 4) for s in TL['segments']} | {o['tl_in'] for o in TL['overlays']} | {o['tl_out'] for o in TL['overlays']})
pieces_cuts = []
for s in TL['segments']:
    t = s['tl_in']
    for a0, b0 in s['pieces'][:-1]:
        t += b0 - a0; pieces_cuts.append(round(t, 4))
cuts = sorted(set(cuts) | set(pieces_cuts)); R['cut_points'] = cuts
os.makedirs(f'{QD}/cuts', exist_ok=True)
for i, t in enumerate(cuts[1:], 1):
    for tag, tt in (('a', t - 1 / 24), ('b', t)):
        sh(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', f'{tt:.4f}', '-i', FINAL, '-frames:v', '1', '-vf', 'scale=480:-1', f'{QD}/cuts/{i:02d}{tag}.png'])
# trang tổng: 1 khung / 2 giây
sh(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', FINAL, '-vf', 'fps=1/2,scale=320:-1,tile=8x5', f'{QD}/overview_%02d.jpg'])

# ---------------- Vòng 2 (tiếng & lời)
wav = f'{QD}/final16k.wav'
sh(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', FINAL, '-ac', '1', '-ar', '16000', wav])
eb = sh(['ffmpeg', '-nostdin', '-hide_banner', '-i', FINAL, '-af', 'ebur128=peak=true', '-f', 'null', '-']).stderr
R['loudness'] = dict(I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS', eb)[-1]), LRA=float(re.findall(r'LRA:\s+([\d.]+) LU', eb)[-1]),
                     TP=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', eb)[-1]))
sil = sh(['ffmpeg', '-nostdin', '-hide_banner', '-i', wav, '-af', 'silencedetect=n=-45dB:d=1.0', '-f', 'null', '-']).stderr
R['long_silences'] = re.findall(r'silence_start: ([\d.]+)', sil)
x = np.fromfile(wav, dtype=np.int16, offset=44).astype(np.float32) / 32768
R['clipped_samples'] = int((np.abs(x) > 0.999).sum())
# đồng bộ: tương quan chéo tiếng FINAL với tiếng nguồn từng đoạn (độ lệch phải ~0)
def src_audio(c, a0, b0):
    r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{a0:.4f}', '-t', f'{b0 - a0:.4f}', '-i', f'{ROOT}/source_clips/{c}.mp4', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True)
    return np.frombuffer(r.stdout, np.float32)
sync = []
for s in TL['segments']:
    a0, b0 = s['pieces'][0]; dur = min(b0 - a0, 3.0)
    ref = src_audio(s['c'], a0, a0 + dur); i0 = int(s['tl_in'] * 16000)
    pre = min(1600, i0); seg = x[i0 - pre: i0 + len(ref) + 1600]
    if len(ref) < 1000 or len(seg) < len(ref): continue
    cc = np.correlate(seg - seg.mean(), ref - ref.mean(), 'valid'); lag = (int(np.argmax(cc)) - pre) / 16000
    sync.append((s['e'], s['c'], round(lag * 1000, 1)))
R['sync_ms'] = sync
# ASR toàn bài, so với DOCX (các đoạn có trong bản dựng)
from faster_whisper import WhisperModel
m = WhisperModel('large-v3', device='cpu', compute_type='int8')
words = []   # ASR theo từng đoạn (chạy cả bài một lượt làm Whisper bỏ sót đoạn cuối)
for s0 in TL['segments']:
    i0, i1 = int(s0['tl_in'] * 16000), int(s0['tl_out'] * 16000)
    segs, _ = m.transcribe(x[i0:i1], language='vi', word_timestamps=True, beam_size=5, vad_filter=False, condition_on_previous_text=False)
    words += [dict(w=w.word.strip(), s=w.start + s0['tl_in'], e=w.end + s0['tl_in'], p=w.probability) for sg in segs for w in sg.words]
json.dump(words, open(f'{QD}/asr_final_words.json', 'w'), ensure_ascii=False)
EQ = {'phút': 'foods', 'food': 'foods', 'phúc': 'foods', 'fút': 'foods', 'quình': 'quỳnh', 'chăn': 'trăn', 'chở': 'trở', 'ong': 'óng'}
norm = lambda t: [EQ.get(w, w) for w in re.sub(r'[^\w\s]', ' ', unicodedata.normalize('NFC', t.lower())).split()]
EXPECT_OVERRIDE = {'4.2': 'Đúng vậy! Qua thời gian, con người đã phát triển nhiều phương pháp chế biến mía để tạo ra những sản phẩm khác nhau.'}
rows = []; seen = []
for s in TL['segments']:
    if s['e'] in seen: continue
    seen.append(s['e'])
    ss = [q for q in TL['segments'] if q['e'] == s['e']]; t0, t1 = ss[0]['tl_in'], ss[-1]['tl_out']
    hw = [w for w in words if t0 <= (w['s'] + w['e']) / 2 < t1]
    ref = norm(EXPECT_OVERRIDE.get(s['e'], DOCX[s['e']])); hyp = [t for w in hw for t in norm(w['w'])]
    sm = difflib.SequenceMatcher(None, ref, hyp, autojunk=False); ops = []
    for tg, i1, i2, j1, j2 in sm.get_opcodes():
        if tg != 'equal': ops.append(dict(type=tg, docx=' '.join(ref[i1:i2]), heard=' '.join(hyp[j1:j2])))
    rows.append(dict(e=s['e'], tl=[round(t0, 2), round(t1, 2)], score=round(sm.ratio(), 3), ops=ops))
R['asr_vs_docx'] = rows
json.dump(R, open(f'{QD}/qc_result.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps({k: R[k] for k in ('tech', 'black', 'freeze', 'letterbox', 'loudness', 'long_silences', 'clipped_samples')}, ensure_ascii=False, indent=1))
print('SYNC (ms):', [s for s in sync if abs(s[2]) > 21] or 'all within 1 frame')
for r in rows: print(r['e'], r['score'], r['ops'])
