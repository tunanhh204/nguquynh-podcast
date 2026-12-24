"""Sinh trọn bộ tài liệu một tập podcast từ MỘT file kịch bản JSON (nguồn sự thật duy nhất).

    python3 tools/build_episode.py TAP3/script_tap3.json            # kiểm tra + sinh file
    python3 tools/build_episode.py TAP3/script_tap3.json --check    # chỉ kiểm tra
    python3 tools/build_episode.py TAP3/script_tap3.json --draft    # sinh dù còn lỗi (bản nháp, có đánh dấu)

Đầu ra (cùng thư mục với file kịch bản):
    prompts_tapN.json   bộ prompt cho extension Google Vids (định dạng A/B, wide/close, EVIDENCE, <= 10 s)
    kich_ban_tapN.docx  kịch bản + prompt + nguồn, để đọc và duyệt
    theo_doi_tapN.csv   bảng theo dõi: mỗi clip một dòng, cột đã tạo / đã nhận / đạt

Áp dụng bài học Tập 1–2: không quay câu khẳng định chưa có nguồn; mỗi clip <= 30 từ và <= 10 s; chỉ 2 cỡ cảnh;
B-roll là clip riêng, một shot liền, không tiếng; kịch bản DOCX và prompt sinh từ cùng một file.

Góp ý 15/12/2026 (áp dụng từ Tập 3): hook 3–5 giây mở đầu trước logo (`"hook": true`); lời thoại tự nhiên có biểu cảm (`tone`, câu ngắn,
lời đệm); giảm nhìn vào ống kính (`gaze`, mặc định nhìn người đối diện); câu cuối là lời hẹn sang tập sau (`"outro": true`);
đoạn kiến thức dài phải phủ B-roll thực tế dày (nhiều cảnh, `view` đa dạng).
"""
import argparse, base64, csv, io, json, math, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(ROOT, 'series', 'config.json'), encoding='utf-8'))
LIM = CFG['limits']
SHOTS = {'wide': 'Toàn cảnh (2 người)', 'close': 'Cận cảnh'}
STY = CFG['style']
NEXT = lambda n: next((e for e in CFG['series_episodes'] if e['n'] == n + 1), None)


def words(t):
    return len([w for w in t.split() if re.search(r'\w', w)])


def hook_secs(t):
    """Thời lượng nói ước tính của câu hook (nói có biểu cảm, chậm hơn lời thường)."""
    return words(t) / LIM['hook_wps']


def secs(t):
    return max(4, min(LIM['max_seconds_per_clip'], math.ceil(words(t) / LIM['words_per_second'] + 1.2)))


# ---------------------------------------------------------------- kiểm tra
def toks_(t):
    return [w.strip('.,!?…;:"“”').lower() for w in t.split()]


def check(S):
    E, W = [], []
    src_ids = {}
    for s in S.get('sources', []):
        if not s.get('url') and not s.get('doc'):
            E.append(f"Nguồn {s.get('id')}: thiếu url (hoặc 'doc' cho tài liệu nội bộ).")
        if not s.get('supports'):
            W.append(f"Nguồn {s.get('id')}: chưa ghi nguồn này xác nhận điều gì ('supports').")
        src_ids[s.get('id')] = s
    seen, run, prev, brun = set(), 0, None, 0
    L = S['lines']
    hooks = [l for l in L if l.get('hook')]
    # ---- hook: mở đầu 3–5 giây gây tò mò, đứng trước logo
    if not hooks:
        E.append("Thiếu câu hook: câu đầu tiên phải có \"hook\": true (3–5 giây, gây tò mò, đứng trước logo).")
    else:
        if L[:len(hooks)] != hooks:
            E.append("Câu hook phải nằm ở đầu kịch bản, trước mọi câu khác.")
        if len(hooks) > 2:
            E.append("Hook tối đa 2 câu (tổng 3–5 giây).")
        hs = sum(hook_secs(l.get('text', '')) for l in hooks)
        if not LIM['hook_min_sec'] <= hs <= LIM['hook_max_sec']:
            E.append(f"Hook ước tính {hs:.1f} giây; cần {LIM['hook_min_sec']:g}–{LIM['hook_max_sec']:g} giây "
                     f"(khoảng {int(LIM['hook_min_sec'] * LIM['hook_wps'])}–{int(LIM['hook_max_sec'] * LIM['hook_wps'])} từ).")
        if not any(re.search(r'[?!…]', l.get('text', '')) for l in hooks):
            W.append("Hook nên là câu hỏi hoặc câu bỏ lửng gây tò mò (có ?, ! hoặc …), không phải lời chào.")
        if any(re.search(r'xin chào|chào mừng|chào các bạn', l.get('text', ''), re.I) for l in hooks):
            E.append("Hook không được là lời chào. Lời chào để sau logo.")
    # ---- outro: câu cuối hẹn sang tập sau
    if L and not L[-1].get('outro'):
        E.append("Câu cuối phải có \"outro\": true (lời hẹn tập sau / lời cảm ơn, nói ngay trong 10 giây cuối khi khung đề xuất hiện).")
    if sum(1 for l in L if l.get('outro')) > 1:
        E.append("Chỉ một câu được đánh dấu outro, và phải là câu cuối.")
    if L and L[-1].get('outro') and NEXT(S['episode']) and not re.search(r'tập|lần sau|kỳ sau|tiếp', L[-1].get('text', ''), re.I):
        W.append("Câu outro nên nhắc tới tập kế tiếp để người xem bấm sang.")
    # ---- góc máy: giảm nhìn ống kính
    cam = [l for l in L if l.get('gaze') == 'camera']
    if len(cam) > LIM['max_camera_lines']:
        E.append(f"{len(cam)} câu nhìn thẳng ống kính; tối đa {LIM['max_camera_lines']} (chỉ hook và câu outro).")
    for l in cam:
        if not (l.get('hook') or l.get('outro')):
            E.append(f"Câu {l.get('e')}: chỉ hook hoặc câu outro mới được nhìn thẳng ống kính (gaze = camera).")
        if l.get('shot') != 'close':
            E.append(f"Câu {l.get('e')}: nhìn ống kính chỉ dùng với cận cảnh.")
    for l in L:
        if l.get('gaze', 'partner') not in ('partner', 'camera'):
            E.append(f"Câu {l.get('e')}: gaze phải là 'partner' (mặc định) hoặc 'camera'.")
    # ---- lời thoại tự nhiên
    texts = [l.get('text', '') for l in L if not l.get('hook')]
    if texts:
        short = sum(1 for t in texts if words(t) <= LIM['short_line_words']) / len(texts)
        if short < LIM['min_short_line_ratio']:
            W.append(f"Chỉ {short:.0%} câu ngắn (≤ {LIM['short_line_words']} từ); nên có câu đáp ngắn ('Ừ, đúng rồi!', 'Thật hả?') để giống nói chuyện, ≥ {LIM['min_short_line_ratio']:.0%}.")
        avg = sum(words(t) for t in texts) / len(texts)
        if avg > LIM['avg_words_warn']:
            W.append(f"Trung bình {avg:.0f} từ/câu, dài như đọc văn; nên dưới {LIM['avg_words_warn']} từ.")
        part = sum(1 for t in texts if set(toks_(t)) & set(STY['particles'])) / len(texts)
        if part < LIM['min_particle_ratio']:
            W.append(f"Chỉ {part:.0%} câu có lời đệm/ngữ khí (à, nhỉ, nhé, thế, ơi...); nên ≥ {LIM['min_particle_ratio']:.0%} cho tiếng nói tự nhiên.")
    for l in L:
        low = l.get('text', '').lower()
        bad = [b for b in STY['bookish'] if b in low]
        if bad:
            W.append(f"Câu {l.get('e')}: từ văn viết ({', '.join(bad)}); đổi sang cách nói thường ngày.")
    # ---- B-roll thực tế dày ở đoạn giải thích kiến thức dài
    i = 0
    while i < len(L):
        if not L[i].get('claim') or L[i].get('hook'):
            i += 1
            continue
        j = i
        while j < len(L) and L[j].get('claim') and not L[j].get('hook'):
            j += 1
        run_ = L[i:j]
        if len(run_) >= LIM['knowledge_run']:
            tot = sum(secs(l.get('text', '')) for l in run_)
            cov = sum(min(secs(l.get('text', '')), sum(b.get('seconds', 8) for b in l.get('broll', []))) for l in run_) / max(1, tot)
            if cov < LIM['knowledge_broll_cover']:
                E.append(f"Đoạn kiến thức {run_[0].get('e')}–{run_[-1].get('e')} ({len(run_)} câu, ~{tot} giây) mới phủ B-roll {cov:.0%}; cần ≥ {LIM['knowledge_broll_cover']:.0%} "
                         f"bằng hình thực tế (ruộng, cận cảnh, thu hoạch, công đoạn...). Thêm B-roll hoặc thêm cảnh trong câu.")
            views = [b.get('view') for l in run_ for b in l.get('broll', [])]
            if len(set(views)) < min(3, max(1, len(views))):
                W.append(f"Đoạn kiến thức {run_[0].get('e')}–{run_[-1].get('e')}: B-roll chưa đa dạng ('view' nên có wide, closeup, action, detail).")
        i = j
    for l in L:
        if l.get('claim') and words(l.get('text', '')) > LIM['long_claim_words'] and len(l.get('broll', [])) < 2:
            W.append(f"Câu {l.get('e')}: câu kiến thức dài ({words(l['text'])} từ) nên có ≥ 2 cảnh B-roll nối nhau.")
    for l in L:
        e = l.get('e', '?')
        tag = f"Câu {e}"
        if e in seen:
            E.append(f"{tag}: trùng mã câu.")
        seen.add(e)
        if l.get('spk') not in CFG['speakers']:
            E.append(f"{tag}: người nói phải là A (Bách) hoặc B (Lan).")
        if l.get('shot') not in SHOTS:
            E.append(f"{tag}: cỡ cảnh phải là 'wide' hoặc 'close' (không dùng trung cảnh).")
        n = words(l.get('text', ''))
        if not n:
            E.append(f"{tag}: thiếu lời thoại.")
        if n > LIM['max_words_per_clip']:
            E.append(f"{tag}: {n} từ, vượt {LIM['max_words_per_clip']} từ/clip. Tách thành 2 câu ở dấu câu.")
        # dẫn chứng: bắt buộc quyết định rõ câu có khẳng định kiến thức hay không
        if 'claim' not in l:
            E.append(f"{tag}: chưa ghi 'claim' (true nếu câu nêu kiến thức/dữ kiện, false nếu là lời dẫn, câu hỏi, cảm xúc).")
        elif l['claim']:
            if not l.get('src'):
                E.append(f"{tag}: câu khẳng định nhưng CHƯA có nguồn. Thêm nguồn, viết lại cho chung hơn, hoặc bỏ câu.")
            for i in l.get('src', []):
                if i not in src_ids:
                    E.append(f"{tag}: nguồn {i} không có trong danh mục 'sources'.")
            if re.search(r'\d', l.get('text', '')) and len(l.get('src', [])) < 2:
                W.append(f"{tag}: có con số; nên có ít nhất 2 nguồn độc lập.")
        for b in l.get('broll', []):
            if not b.get('subject'):
                E.append(f"{tag}: B-roll thiếu mô tả hình ('subject').")
            if b.get('trigger') and b['trigger'].lower() not in l.get('text', '').lower():
                E.append(f"{tag}: cụm chèn B-roll '{b['trigger']}' không có trong lời thoại.")
        if not l.get('tone') and not l.get('hook'):
            W.append(f"{tag}: chưa có 'tone' (cảm xúc/cách nói, vd 'tò mò, nhấn \"bí quyết\"'); prompt sẽ nói phẳng.")
        if l.get('hook') and not l.get('tone'):
            E.append(f"{tag}: hook bắt buộc có 'tone'.")
        for b in l.get('broll', []):
            if b.get('view') not in STY['broll_views']:
                E.append(f"{tag}: B-roll cần 'view' thuộc {STY['broll_views']}.")
        # nhịp
        run = run + 1 if l.get('spk') == prev else 1
        prev = l.get('spk')
        if run > LIM['max_same_speaker_run']:
            W.append(f"{tag}: một người nói {run} câu liền, nên chen câu đáp của người kia.")
        brun = brun + 1 if (l.get('broll') and not l.get('claim')) else 0
        if brun > LIM['max_broll_run']:
            W.append(f"{tag}: {brun} câu không-kiến-thức liền có B-roll, dễ mất mạch podcast (đoạn kiến thức thì không giới hạn).")
    first_nonhook = next((l for l in S['lines'] if not l.get('hook')), None)
    if first_nonhook and first_nonhook.get('shot') != 'wide':
        W.append("Câu đầu sau logo (lời chào) nên là toàn cảnh để người xem định vị.")
    return E, W


# ---------------------------------------------------------------- prompt
def voice(sp, tone=''):
    t = f" Emotion and delivery: {tone}." if tone else ''
    return (f"VOICE: exactly ONE adult Vietnamese {sp['gender']} voice ({sp['name']}) ({sp['gender'].upper()} voice), natural Northern Vietnamese accent, "
            "spontaneous and expressive, like talking to a friend: NOT reading a script, NOT a news-anchor or narration tone. Pitch and pace follow the emotion, "
            "the key word is stressed, natural breaths and short pauses (about 0.3 to 0.5 seconds) at commas, dashes and ellipses." + t +
            " Speak the line below exactly once, in full. "
            "Do not paraphrase, omit, add, repeat or reorder any word. No other voice, narrator, echo, music or background speech.")


def perform(l, sp):
    tone = l.get('tone') or 'natural, warm, curious'
    return (f"PERFORMANCE: {tone}. Visible, believable emotion on the face (eyes and eyebrows engaged, small natural smile changes), "
            "subtle head movement and one or two relaxed hand gestures that match the words; a tiny pause or breath before the key word. Never a stiff, still, recited look.")


def eyeline(l, sp, other):
    if l.get('gaze') == 'camera':
        return (f"EYE LINE: for this line ONLY, {sp['name']} speaks warmly straight to the camera lens, as if to one viewer, with relaxed natural eye contact (no staring, soft blinks). "
                "Face fully frontal.")
    side = 'right' if sp['seat'] == 'left' else 'left'
    if l['shot'] == 'wide':
        return (f"EYE LINE: {sp['name']} looks at {other['name']} while speaking, with brief natural glances down at the table or notes at sentence breaks. "
                f"{other['name']} watches {sp['name']}. NOBODY looks into the camera lens at any time.")
    return (f"EYE LINE: {sp['name']}'s eyes are directed at {other['name']} just off-camera to the {side} of the lens, face turned about 15 to 20 degrees toward the {side}, "
            "so the gaze falls clearly off the lens axis. Brief natural glances down at the table or notes are allowed. NEVER looks into the camera lens.")


def listener(l, other):
    r = l.get('listener') or STY['listener_reactions'][sum(map(ord, l.get('e', ''))) % len(STY['listener_reactions'])]
    return f"LISTENER REACTION ({other['name']}): {r}."


def line_block(e, t):
    return (f"SCRIPT SOURCE LOCK: dialogue verbatim from script entry {e}.\nVERBATIM LINE:\n“{t}”\n"
            f"Leave about 0.5 seconds of silence before the first word and after the last word. Finish the whole sentence naturally within {secs(t)} seconds; do not clip the ending.")


def opening(single=False, cam=False):
    if cam:
        return ("OPENING: the clip starts with the speaker already in speaking posture, relaxed, about to speak to the camera. "
                "No head turning at the start, no waiting stare into the lens before the first word.")
    who = 'the host already seated in speaking posture, looking slightly toward the other host just off-camera' if single \
        else 'both hosts already seated in conversation posture, looking at each other'
    return (f"OPENING: the clip starts with {who}, NOT at the camera. "
            "No turning of heads at the start, no glance into the lens at any time.")


def podcast_prompt(l):
    sp = CFG['speakers'][l['spk']]
    other = CFG['speakers']['B' if l['spk'] == 'A' else 'A']
    V = CFG['video']
    neg = CFG['negative_podcast_cam'] if l.get('gaze') == 'camera' else CFG['negative_podcast']
    op = opening(single=l['shot'] != 'wide', cam=l.get('gaze') == 'camera')
    if l['shot'] == 'wide':
        return (f"GENERATE ONE PODCAST CLIP, landscape 16:9, {V['width']}×{V['height']}, {V['fps']} fps, one continuous take.\n\n"
                f"{line_block(l['e'], l['text'])}\n\n"
                f"COMPOSITION: Static eye-level WIDE STUDIO TWO-SHOT locked exactly to toan_canh.png (same framing, same distance, same angle). {CFG['studio']}\n"
                f"LEFT: {CFG['speakers']['A']['identity']}\nRIGHT: {CFG['speakers']['B']['identity']}\n{op}\n{eyeline(l, sp, other)}\n{perform(l, sp)}\n"
                f"SPEAKER LOCK: {sp['name']} is the ONLY person who speaks. {other['name']} is the LISTENER: lips stay fully closed and completely still for the ENTIRE clip including the last second, "
                f"no lip movement, no mouthing along, no open-mouth laugh; only a soft closed-mouth smile, slow blinking and a small nod. "
                f"{listener(l, other)} Animate speech only on {sp['name']}'s mouth, accurate Vietnamese lip-sync. Camera locked on tripod.\n\n{voice(sp, l.get('tone', ''))}\n\n{neg}")
    return (f"GENERATE ONE CONTINUOUS ONE-PERSON PODCAST CLIP. Landscape 16:9, {V['width']}×{V['height']}, {V['fps']} fps, full-bleed, one continuous take.\n\n"
            f"{line_block(l['e'], l['text'])}\n\n"
            f"IDENTITY LOCK — HIGHEST PRIORITY: the only visible person and only speaker is {sp['identity']} Use {sp['ref']} as the sole identity reference and match its framing. "
            "Never exchange identities, faces, hairstyles, seats or clothing.\n\n"
            f"COMPOSITION: TIGHT CLOSE-UP, head and shoulders, face dominant, matching {sp['ref']}. Seated in the original seat at the glossy white table, showing only the speaker's own black desktop microphone. "
            f"{CFG['studio']} The other host is completely absent from every frame, including reflections. Camera locked on tripod; no zoom, pan, dolly or reframing.\n"
            f"{op}\n{eyeline(l, sp, other)}\n{perform(l, sp)}\n\n{voice(sp, l.get('tone', ''))}\n\n"
            f"Lip-sync only the visible speaker's mouth. {neg}")


VIEW_HINT = {'wide': 'wide establishing shot of the whole scene (field, landscape, workshop).', 'closeup': 'close-up on the subject itself (stalk, leaf, hands, liquid), shallow depth of field.',
             'action': 'people performing the activity (harvesting, carrying, stirring, pouring), medium shot showing the motion.', 'detail': 'extreme detail / macro of texture, drops, steam, cut surface.'}


def broll_prompt(b):
    V = CFG['video']
    return (f"CREATE ONE PHOTOREALISTIC DOCUMENTARY B-ROLL CLIP. Landscape 16:9, {V['width']}×{V['height']}, {V['fps']} fps, full-bleed. "
            f"Exactly {b.get('seconds', 8)} seconds, ONE continuous shot with no cuts.\n\n"
            f"VISUAL SUBJECT — MUST MATCH THE SPOKEN FACT:\n{b['subject']}\n"
            f"FRAMING: {VIEW_HINT.get(b.get('view'), '')}\nLook: real documentary footage of a real place and real people at work (natural daylight, real textures, handheld-free smooth movement), not an illustration or CGI.\n\n"
            "CAMERA: one slow, smooth, restrained camera move (gentle push-in, slide or tilt). Natural real-world motion in the scene (steam, flame flicker, liquid flow, breeze). Not a still image.\n"
            "AUDIO: natural ambient sound only, quiet. Nobody speaks.\n\n"
            "FACTUAL RESTRAINT: do not invent identities, artifacts, maps, labels, dates, statistics or readable text. Do not show the podcast hosts, the studio, microphones or branded products.\n\n"
            f"{CFG['negative_broll']}")


# ---------------------------------------------------------------- dựng danh sách clip
def build_items(S):
    items, n, N = [], 0, S['episode']
    for l in S['lines']:
        n += 1
        sp = CFG['speakers'][l['spk']]
        items.append(dict(n=n, scene_id=f'T{N}_SCENE_{n:02d}', shot_id=f"t{N}_{l['e']}", entry=l['e'], kind='PODCAST', shot=l['shot'], speaker=l['spk'], speaker_name=sp['name'],
                          speaker_gender=sp['gender'], text=l['text'], spoken=l['text'], words=words(l['text']), seconds=secs(l['text']),
                          claim=bool(l.get('claim')), src=l.get('src', []), verification_note=l.get('note', ''), hook=bool(l.get('hook')), outro=bool(l.get('outro')),
                          tone=l.get('tone', ''), gaze=l.get('gaze', 'partner'),
                          filename=f"line_{n:03d}.mp4", prompt=podcast_prompt(l)))
        for k, b in enumerate(l.get('broll', []), 1):
            n += 1
            items.append(dict(n=n, scene_id=f'T{N}_SCENE_{n:02d}', shot_id=f"t{N}_{l['e']}-B{k}", entry=f"{l['e']}-B{k}", kind='EVIDENCE', shot='', speaker='', speaker_name='',
                              text=(t := f"(B-roll, không lời) chèn từ cụm “{b.get('trigger', '')}” của câu {l['e']}"), spoken='', words=words(t),
                              seconds=b.get('seconds', 8), trigger_phrase=b.get('trigger'), parent_entry=l['e'], evidence_subject=b['subject'],
                              src=l.get('src', []), view=b.get('view', ''), broll_k=k, filename=f"line_{n:03d}.mp4", prompt=broll_prompt(b)))
    return items


def img(path, name):
    from PIL import Image
    im = Image.open(os.path.join(ROOT, path)).convert('RGB')
    im.thumbnail((1920, 1920))
    b = io.BytesIO()
    im.save(b, 'JPEG', quality=95, subsampling=0)
    return dict(name=name, url='data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode())


# ---------------------------------------------------------------- DOCX
def write_docx(S, items, path, draft, errors):
    from docx import Document
    from docx.shared import Pt, Emu, RGBColor
    from docx.enum.section import WD_ORIENT
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
    RED = (0xB0, 0x1E, 0x23)
    d = Document()
    s = d.sections[0]
    s.orientation = WD_ORIENT.LANDSCAPE
    s.page_width, s.page_height = Emu(10058400), Emu(7772400)
    for m in ('left_margin', 'right_margin', 'top_margin', 'bottom_margin'):
        setattr(s, m, Emu(540000))
    st = d.styles['Normal']
    st.font.name = 'Arial'
    st.font.size = Pt(10)
    st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Arial')

    def P(t, b=False, sz=None, col=None):
        p = d.add_paragraph()
        r = p.add_run(t)
        r.bold = b
        if sz:
            r.font.size = Pt(sz)
        if col:
            r.font.color.rgb = RGBColor(*col)
        return p

    def shade(c, hexc):
        tcPr = c._tc.get_or_add_tcPr()
        sh = OxmlElement('w:shd')
        sh.set(qn('w:val'), 'clear')
        sh.set(qn('w:fill'), hexc)
        tcPr.append(sh)

    def head(t, cols, widths):
        t.style = 'Table Grid'
        t.autofit = False
        for c, h, w in zip(t.rows[0].cells, cols, widths):
            c.text = ''
            c.width = Emu(w)
            r = c.paragraphs[0].add_run(h)
            r.bold = True
            r.font.size = Pt(8)
            r.font.color.rgb = RGBColor(255, 255, 255)
            shade(c, 'B01E23')

    if draft:
        P('BẢN NHÁP: còn lỗi chưa xử lý, KHÔNG dùng để tạo clip.', True, 13, RED)
        for e in errors:
            P('• ' + e, False, 9, RED)
    P(f"KỊCH BẢN & PROMPT GOOGLE VIDS – {CFG['brand'].upper()}", True, 15, RED)
    P(f"Series: {CFG['series']} · Tập {S['episode']}: {S['title']}", True, 12)
    if S.get('summary'):
        P(S['summary'])
    nclip = sum(1 for i in items if i['kind'] == 'PODCAST')
    nb = len(items) - nclip
    P(f"{nclip} clip thoại + {nb} clip B-roll = {len(items)} clip · ước tính {sum(i['seconds'] for i in items if i['kind'] == 'PODCAST')} giây lời thoại. "
      f"Mỗi clip 16:9, {CFG['video']['width']}×{CFG['video']['height']}, ≤ {LIM['max_seconds_per_clip']} giây. Tên file: line_NNN.mp4 trong thư mục TAP{S['episode']}.")
    nx = NEXT(S['episode'])
    P('Cấu trúc video: HOOK 3–5 giây (câu gây tò mò) → logo ~3,5 giây → nội dung → OUTRO 10 giây cuối (khung đề xuất bấm sang ' + (f"Tập {nx['n']}: {nx['title']}" if nx else 'xem lại cả series') + '). '
      'Đoạn kiến thức dài phủ B-roll thực tế ≥ 60%. Nhân vật nhìn nhau, không nhìn ống kính (trừ hook/outro nếu ghi).', True)
    P('Ảnh tham chiếu: toàn cảnh dùng toan_canh.png; cận Bách dùng bach_can_canh.png; cận Lan dùng lan_can_canh.png. B-roll không có nhân vật và không có lời: lời của câu đó nằm ở clip thoại, B-roll được chèn lên khi dựng từ cụm chèn.')
    rt = d.add_table(rows=2, cols=3)
    head(rt, ['Toàn cảnh – toan_canh.png', 'Cận Bách – bach_can_canh.png', 'Cận Lan – lan_can_canh.png'], [2900000] * 3)
    for c, k in zip(rt.rows[1].cells, ['wide', 'A', 'B']):
        c.text = ''
        c.paragraphs[0].add_run().add_picture(os.path.join(ROOT, CFG['refs'][k]), width=Emu(2600000))
    P('')
    W4 = [1700000, 1100000, 4500000, 1600000]
    tbl = None
    parts = {l['e']: l.get('part') for l in S['lines']}
    for it in items:
        if it['kind'] == 'PODCAST' and parts.get(it['entry']):
            P(parts[it['entry']], True, 12, RED)
            tbl = d.add_table(rows=1, cols=4)
            head(tbl, ['Clip · lời thoại (giữ nguyên văn)', 'Cỡ cảnh · ảnh · thời lượng', 'Prompt (English – copy & paste)', 'Nguồn & xác minh'], W4)
        if tbl is None:
            tbl = d.add_table(rows=1, cols=4)
            head(tbl, ['Clip · lời thoại (giữ nguyên văn)', 'Cỡ cảnh · ảnh · thời lượng', 'Prompt (English – copy & paste)', 'Nguồn & xác minh'], W4)
        row = tbl.add_row().cells
        if it['kind'] == 'PODCAST':
            tags = ('  [HOOK – trước logo]' if it.get('hook') else '') + ('  [OUTRO – 10 giây cuối]' if it.get('outro') else '') + ('  [nhìn ống kính]' if it.get('gaze') == 'camera' else '')
            row[0].text = f"{it['filename']}{tags}\n{it['entry']} – {it['speaker_name']}: {it['text']}\nCách nói: {it['tone'] or '(chưa ghi)'}"
            ref = 'toan_canh.png' if it['shot'] == 'wide' else CFG['speakers'][it['speaker']]['ref']
            row[1].text = f"{SHOTS[it['shot']]}\n{ref}\n≈ {it['seconds']} giây · {it['words']} từ"
        else:
            row[0].text = f"{it['filename']}\nB-ROLL cho câu {it['parent_entry']}, chèn từ “{it.get('trigger_phrase') or ''}”"
            row[1].text = f"B-roll, không người, không lời\n≈ {it['seconds']} giây"
            shade(row[0], 'F2F2F2')
        src = ', '.join(f"[{i}]" for i in it['src'])
        row[2].text = it['prompt']
        if it['kind'] == 'PODCAST':
            row[3].text = (f"Nguồn {src}. " if src else ('CHƯA CÓ NGUỒN. ' if it['claim'] else 'Không chứa khẳng định kiến thức. ')) + it['verification_note']
            if it['claim'] and not it['src']:
                shade(row[3], 'FDE9D9')
        else:
            row[3].text = f"Hình minh họa cho nguồn {src}." if src else ''
        for c, w in zip(row, W4):
            c.width = Emu(w)
            for p in c.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(7.5 if c is row[2] else 9)
    P('')
    P('DANH MỤC NGUỒN', True, 12, RED)
    for s_ in S.get('sources', []):
        loc = s_.get('url') or s_.get('doc')
        P(f"[{s_['id']}] {s_.get('publisher', '')} – {s_.get('title', '')}: {loc} (tra {s_.get('accessed', '')}). Xác nhận: {s_.get('supports', '')}", False, 9)
    d.save(path)


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('script')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--draft', action='store_true')
    a = ap.parse_args()
    S = json.load(open(a.script, encoding='utf-8'))
    E, W = check(S)
    for w in W:
        print('CẢNH BÁO  ' + w)
    for e in E:
        print('LỖI       ' + e)
    print(f"{len(S['lines'])} câu · {len(E)} lỗi · {len(W)} cảnh báo")
    if a.check:
        sys.exit(1 if E else 0)
    if E and not a.draft:
        sys.exit('Dừng: sửa lỗi ở trên trước khi sinh prompt (hoặc chạy --draft để xem bản nháp).')
    out = os.path.dirname(os.path.abspath(a.script))
    N = S['episode']
    items = build_items(S)
    meta = dict(schema_version='1.0', title=f"{CFG['brand']} – Tập {N}: {S['title']} – bộ cảnh Google Vids",
                project_title=f"{CFG['brand']} – Tập {N}: {S['title']}", episode=N, episode_title=S['title'], next_episode=NEXT(N),
                note='Sinh tự động từ ' + os.path.basename(a.script) + '. KHÔNG sửa chữ khi tạo clip.' + (' BẢN NHÁP, còn lỗi.' if E else ''),
                speaker_map={k: v['identity'] for k, v in CFG['speakers'].items()},
                images=dict(wide=img(CFG['refs']['wide'], 'toan_canh.png'), closeA=img(CFG['refs']['A'], 'bach_can_canh.png'),
                            closeB=img(CFG['refs']['B'], 'lan_can_canh.png')),
                items=items)
    json.dump(meta, open(os.path.join(out, f'prompts_tap{N}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    write_docx(S, items, os.path.join(out, f'kich_ban_tap{N}.docx'), bool(E), E)
    with open(os.path.join(out, f'theo_doi_tap{N}.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['clip', 'file', 'câu', 'loại', 'người nói', 'cỡ cảnh', 'số từ', 'giây', 'đã tạo', 'đã nhận', 'đạt', 'ghi chú lỗi'])
        for it in items:
            w.writerow([it['n'], it['filename'], it['entry'], 'Thoại' if it['kind'] == 'PODCAST' else 'B-roll', it['speaker_name'],
                        SHOTS.get(it['shot'], 'B-roll'), it['words'], it['seconds'], '', '', '', ''])
    print(f"Đã sinh {len(items)} clip vào {out}: prompts_tap{N}.json, kich_ban_tap{N}.docx, theo_doi_tap{N}.csv")


if __name__ == '__main__':
    main()
