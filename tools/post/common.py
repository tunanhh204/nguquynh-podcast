"""Hàm dùng chung cho bộ hậu kỳ: cấu hình, đọc tập, ffprobe, ASR, so lời, mô hình watermark."""
import difflib, json, os, re, subprocess, unicodedata
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CFG = json.load(open(os.path.join(ROOT, 'series', 'config.json'), encoding='utf-8'))
POST = CFG['post']
W, H, FPS = CFG['video']['width'], CFG['video']['height'], CFG['video']['fps']


# ---------------------------------------------------------------- tập
class Episode:
    """Một tập: thư mục TAPn chứa script_tapn.json, prompts_tapn.json, theo_doi_tapn.csv và clip line_NNN.mp4 trong clips/."""
    def __init__(self, folder):
        self.dir = os.path.abspath(folder)
        js = [f for f in os.listdir(self.dir) if re.match(r'prompts_tap\d+\.json$', f)]
        if not js:
            raise SystemExit(f'Không thấy prompts_tapN.json trong {self.dir}. Chạy tools/build_episode.py trước.')
        self.prompts_path = os.path.join(self.dir, js[0])
        self.n = int(re.search(r'\d+', js[0]).group())
        self.meta = json.load(open(self.prompts_path, encoding='utf-8'))
        self.items = self.meta['items']
        # tiếng thu riêng ở phòng thu cho cảnh dẫn chứng (prompt_v2.py sinh giong_dan_chung_tapN.json)
        vp = os.path.join(self.dir, f'giong_dan_chung_tap{self.n}.json')
        self.voices = json.load(open(vp, encoding='utf-8'))['items'] if os.path.exists(vp) else []
        self.clips = os.path.join(self.dir, 'clips')
        self.work = os.path.join(self.dir, 'post')
        for d in ('intake', 'clean', 'render'):
            os.makedirs(os.path.join(self.work, d), exist_ok=True)

    def clip(self, it):
        return os.path.join(self.clips, it['filename'])

    def intake(self, it):
        p = os.path.join(self.work, 'intake', it['filename'] + '.json')
        return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None

    def clean(self, it):
        return os.path.join(self.work, 'clean', it['filename'])


# ---------------------------------------------------------------- media
def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def probe(path):
    r = run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height,r_frame_rate,duration:format=duration', '-of', 'json', path])
    j = json.loads(r.stdout or '{}')
    v = next((s for s in j.get('streams', []) if s['codec_type'] == 'video'), {})
    a = next((s for s in j.get('streams', []) if s['codec_type'] == 'audio'), None)
    num, den = (v.get('r_frame_rate') or '0/1').split('/')
    return dict(width=v.get('width'), height=v.get('height'), fps=round(int(num) / max(1, int(den)), 3),
                vdur=float(v.get('duration') or j.get('format', {}).get('duration') or 0), has_audio=a is not None)


def letterbox(path):
    """Số giây có viền đen trên/dưới (cropdetect)."""
    r = run(['ffmpeg', '-v', 'info', '-i', path, '-vf', 'fps=4,cropdetect=limit=24:round=2:reset=1', '-f', 'null', '-'])
    bad = 0
    for m in re.finditer(r'crop=(\d+):(\d+):(\d+):(\d+)', r.stderr):
        w, h = int(m.group(1)), int(m.group(2))
        if h < H - 16 or w < W - 16:
            bad += 1
    return bad / 4


def black_frames(path):
    r = run(['ffmpeg', '-v', 'info', '-i', path, '-vf', 'blackdetect=d=0.08:pix_th=0.10', '-an', '-f', 'null', '-'])
    return [(float(a), float(b)) for a, b in re.findall(r'black_start:([\d.]+) black_end:([\d.]+)', r.stderr)]


def scene_cuts(path, thr=10):
    r = run(['ffmpeg', '-v', 'info', '-i', path, '-vf', f'scdet=threshold={thr}', '-an', '-f', 'null', '-'])
    return [float(t) for t in re.findall(r'lavfi\.scd\.time: ([\d.]+)', r.stderr)]


def read_frames(path, vf=None):
    """Trả về generator khung RGB uint8 (H, W, 3)."""
    flt = f'scale={W}:{H}:flags=lanczos,format=rgb24' + (',' + vf if vf else '')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, '-vf', flt, '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    n = W * H * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    p.wait()


# ---------------------------------------------------------------- lời thoại
def norm(w):
    return re.sub(r'[^\w]', '', unicodedata.normalize('NFC', w.lower()))


def toks(text):
    return [t for t in (norm(w) for w in text.split()) if t]


_MODEL = None


def speech_span(path, db=-35, min_sil=0.25):
    """Mốc bắt đầu/kết thúc tiếng nói theo năng lượng (dự phòng khi không có ASR)."""
    r = run(['ffmpeg', '-v', 'info', '-i', path, '-af', f'silencedetect=n={db}dB:d={min_sil}', '-f', 'null', '-'])
    dur = probe(path)['vdur']
    st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', r.stderr)]
    en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', r.stderr)]
    first = en[0] if st and st[0] < 0.05 and en else 0.0
    last = st[-1] if st and (len(en) < len(st) or en[-1] >= dur - 0.05) else dur
    return first, last


def asr(path, prompt_text=None):
    """Nhận dạng tiếng Việt, trả về danh sách từ {w, s, e, p}."""
    global _MODEL
    from faster_whisper import WhisperModel
    if isinstance(_MODEL, Exception):
        raise _MODEL
    if _MODEL is None:
        try:
            _MODEL = WhisperModel(POST['asr_model'], device='cpu', compute_type='int8', cpu_threads=os.cpu_count())
        except Exception as e:
            _MODEL = RuntimeError(f"không tải được mô hình ASR '{POST['asr_model']}': {type(e).__name__}")
            raise _MODEL
    segs, _ = _MODEL.transcribe(path, language='vi', word_timestamps=True, vad_filter=False, beam_size=5,
                                initial_prompt=None, condition_on_previous_text=False)
    out = []
    for s in segs:
        for w in s.words or []:
            if norm(w.word):
                out.append(dict(w=w.word.strip(), s=round(w.start, 3), e=round(w.end, 3), p=round(w.probability, 3)))
    return out


def compare(script_text, words):
    """So lời nghe được với kịch bản. Trả về điểm khớp, từ thiếu, từ thừa, từ lặp, và mốc từ khớp đầu/cuối."""
    ref = toks(script_text)
    hyp = [norm(w['w']) for w in words]
    sm = difflib.SequenceMatcher(a=ref, b=hyp, autojunk=False)
    missing, extra, pairs = [], [], []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal':
            pairs += list(zip(range(i1, i2), range(j1, j2)))
        if op in ('delete', 'replace'):
            missing.append(' '.join(ref[i1:i2]))
        if op in ('insert', 'replace'):
            extra.append(' '.join(hyp[j1:j2]))
    repeats = [hyp[j] for j in range(1, len(hyp)) if hyp[j] == hyp[j - 1] and len(hyp[j]) > 1]
    score = 2 * sum(b.size for b in sm.get_matching_blocks()) / max(1, len(ref) + len(hyp))
    return dict(score=round(score, 3), missing=missing, extra=extra, repeats=repeats, pairs=pairs,
                first=words[0]['s'] if words else None, last=words[-1]['e'] if words else None)


# ---------------------------------------------------------------- watermark (ngôi sao Gemini/Veo, góc phải dưới)
def star_alpha(a0=None, dx=0.0, dy=0.0):
    """Mô hình độ phủ của ngôi sao trên khung 1920×1080: O = (1 − a)·C + a·255. Trả về (a, vùng y, vùng x)."""
    m = POST['watermark']
    cx, cy, r, p, w = m['cx'] + dx, m['cy'] + dy, m['r'], m['p'], m['w']
    a0 = m['a0'] if a0 is None else a0
    R = int(r * 1.3) + 4
    y0, y1, x0, x1 = int(cy) - R, int(cy) + R, int(cx) - R, int(cx) + R
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    d = (np.abs(xx - cx) / r) ** p + (np.abs(yy - cy) / r) ** p
    return (a0 * np.clip((1 - d) / w + 0.5, 0, 1)).astype(np.float32), slice(y0, y1), slice(x0, x1)


def star_score(frames, a0=None, dx=0.0, dy=0.0):
    """Tương quan giữa vùng góc và hình ngôi sao (≈0 là sạch, > ~0.15 là còn sao). frames: list khung RGB."""
    import cv2
    a, sy, sx = star_alpha(a0 if a0 is not None else POST['watermark']['a0'], dx, dy)
    hp = lambda g: g - cv2.GaussianBlur(g, (0, 0), 3)
    t = hp(a)
    t -= t.mean()
    t /= np.linalg.norm(t) + 1e-9
    s = []
    for f in frames:
        h = hp(f[sy, sx].astype(np.float32).mean(2))
        h -= h.mean()
        s.append(float((h * t).sum() / (np.linalg.norm(h) + 1e-9)))
    return s


def remove_star(f, a0=None, dx=0.0, dy=0.0):
    a, sy, sx = star_alpha(a0, dx, dy)
    a3 = a[..., None]
    g = f.copy()
    patch = g[sy, sx].astype(np.float32)
    rec = np.clip((patch - 255 * a3) / (1 - a3), 0, 255)
    # viền ngôi sao: mô hình không khớp tuyệt đối từng điểm ảnh, làm mềm dải viền mảnh để không còn nét mảnh
    import cv2
    a0 = float(a.max())
    band = ((a > 0.01) & (a < a0 - 0.01)).astype(np.float32)
    m = np.clip(cv2.GaussianBlur(band, (0, 0), 0.8) * 1.5, 0, 1)[..., None]
    rec = rec * (1 - m) + cv2.GaussianBlur(rec, (0, 0), 1.5) * m
    g[sy, sx] = rec.round().astype(np.uint8)
    return g
