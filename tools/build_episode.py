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
"""
import argparse, base64, csv, io, json, math, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(ROOT, 'series', 'config.json'), encoding='utf-8'))
LIM = CFG['limits']
SHOTS = {'wide': 'Toàn cảnh (2 người)', 'close': 'Cận cảnh'}


def words(t):
    return len([w for w in t.split() if re.search(r'\w', w)])


def secs(t):
    return max(4, min(LIM['max_seconds_per_clip'], math.ceil(words(t) / LIM['words_per_second'] + 1.2)))


# ---------------------------------------------------------------- kiểm tra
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
    for l in S['lines']:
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
        # nhịp
        run = run + 1 if l.get('spk') == prev else 1
        prev = l.get('spk')
        if run > LIM['max_same_speaker_run']:
            W.append(f"{tag}: một người nói {run} câu liền, nên chen câu đáp của người kia.")
        brun = brun + 1 if l.get('broll') else 0
        if brun > LIM['max_broll_run']:
            W.append(f"{tag}: {brun} câu liền có B-roll, dễ mất mạch podcast.")
    if S['lines'] and S['lines'][0].get('shot') != 'wide':
        W.append("Câu mở đầu nên là toàn cảnh để người xem định vị.")
    return E, W


# ---------------------------------------------------------------- prompt
def voice(sp):
    return (f"VOICE: exactly ONE adult Vietnamese {sp['gender']} voice ({sp['name']}) ({sp['gender'].upper()} voice), natural Northern Vietnamese accent, "
            "warm unhurried conversational podcast delivery, small natural breaths at punctuation only. Speak the line below exactly once, in full. "
            "Do not paraphrase, omit, add, repeat or reorder any word. No other voice, narrator, echo, music or background speech.")


def line_block(e, t):
    return (f"SCRIPT SOURCE LOCK: dialogue verbatim from script entry {e}.\nVERBATIM LINE:\n“{t}”\n"
            f"Leave about 0.5 seconds of silence before the first word and after the last word. Finish the whole sentence naturally within {secs(t)} seconds; do not clip the ending.")


def opening(single=False):
    who = 'the host already seated in speaking posture, looking slightly toward the other host just off-camera' if single \
        else 'both hosts already seated in conversation posture, looking at each other'
    return (f"OPENING: the clip starts with {who}, NOT at the camera. "
            "No turning of heads at the start, no glance into the lens at any time.")


def podcast_prompt(l):
    sp = CFG['speakers'][l['spk']]
    other = CFG['speakers']['B' if l['spk'] == 'A' else 'A']
    V = CFG['video']
    if l['shot'] == 'wide':
        return (f"GENERATE ONE PODCAST CLIP, landscape 16:9, {V['width']}×{V['height']}, {V['fps']} fps, one continuous take.\n\n"
                f"{line_block(l['e'], l['text'])}\n\n"
                f"COMPOSITION: Static eye-level WIDE STUDIO TWO-SHOT locked exactly to toan_canh.png (same framing, same distance, same angle). {CFG['studio']}\n"
                f"LEFT: {CFG['speakers']['A']['identity']}\nRIGHT: {CFG['speakers']['B']['identity']}\n{opening()}\n"
                f"SPEAKER LOCK: {sp['name']} is the ONLY person who speaks. {other['name']} is the LISTENER: lips stay fully closed and completely still for the ENTIRE clip including the last second, "
                f"no lip movement, no mouthing along, no open-mouth laugh; only a soft closed-mouth smile, slow blinking and a small nod. "
                f"Animate speech only on {sp['name']}'s mouth, accurate Vietnamese lip-sync. Camera locked on tripod.\n\n{voice(sp)}\n\n{CFG['negative_podcast']}")
    return (f"GENERATE ONE CONTINUOUS ONE-PERSON PODCAST CLIP. Landscape 16:9, {V['width']}×{V['height']}, {V['fps']} fps, full-bleed, one continuous take.\n\n"
            f"{line_block(l['e'], l['text'])}\n\n"
            f"IDENTITY LOCK — HIGHEST PRIORITY: the only visible person and only speaker is {sp['identity']} Use {sp['ref']} as the sole identity reference and match its framing. "
            "Never exchange identities, faces, hairstyles, seats or clothing.\n\n"
            f"COMPOSITION: TIGHT CLOSE-UP, head and shoulders, face dominant, matching {sp['ref']}. Seated in the original seat at the glossy white table, showing only the speaker's own black desktop microphone. "
            f"{CFG['studio']} The other host is completely absent from every frame, including reflections. Camera locked on tripod; no zoom, pan, dolly or reframing.\n"
            f"{opening(single=True)}\n\n"
            f"PERFORMANCE: restrained natural conversational gestures, natural blinking and breathing, subtle head movement.\n\n{voice(sp)}\n\n"
            f"Lip-sync only the visible speaker's mouth. {CFG['negative_podcast']}")


def broll_prompt(b):
    V = CFG['video']
    return (f"CREATE ONE PHOTOREALISTIC DOCUMENTARY B-ROLL CLIP. Landscape 16:9, {V['width']}×{V['height']}, {V['fps']} fps, full-bleed. "
            f"Exactly {b.get('seconds', 8)} seconds, ONE continuous shot with no cuts.\n\n"
            f"VISUAL SUBJECT — MUST MATCH THE SPOKEN FACT:\n{b['subject']}\n\n"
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
                          claim=bool(l.get('claim')), src=l.get('src', []), verification_note=l.get('note', ''),
                          filename=f"line_{n:03d}.mp4", prompt=podcast_prompt(l)))
        for k, b in enumerate(l.get('broll', []), 1):
            n += 1
            items.append(dict(n=n, scene_id=f'T{N}_SCENE_{n:02d}', shot_id=f"t{N}_{l['e']}-B{k}", entry=f"{l['e']}-B{k}", kind='EVIDENCE', shot='', speaker='', speaker_name='',
                              text=(t := f"(B-roll, không lời) chèn từ cụm “{b.get('trigger', '')}” của câu {l['e']}"), spoken='', words=words(t),
                              seconds=b.get('seconds', 8), trigger_phrase=b.get('trigger'), parent_entry=l['e'], evidence_subject=b['subject'],
                              src=l.get('src', []), filename=f"line_{n:03d}.mp4", prompt=broll_prompt(b)))
    return items


def img(path, name):
    from PIL import Image
    im = Image.open(os.path.join(ROOT, path)).convert('RGB')
    im.thumbnail((1280, 1280))
    b = io.BytesIO()
    im.save(b, 'JPEG', quality=88)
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
            row[0].text = f"{it['filename']}\n{it['entry']} – {it['speaker_name']}: {it['text']}"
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
                project_title=f"{CFG['brand']} – Tập {N}: {S['title']}",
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
