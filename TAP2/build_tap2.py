"""Dựng kịch bản Tập 2 (DOCX) + bộ prompt tiếng Anh (JSON) theo đúng khuôn Tập 1. Lời thoại lấy từ loi_thoai_tap2.json."""
import json, re, math
from docx import Document
from docx.shared import Pt, Emu, RGBColor
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
L = json.load(open('loi_thoai_tap2.json'))

# ---- visual subject cho cảnh dẫn chứng (B-roll), bám sát đúng mệnh đề đang nói; không bịa chữ/nhãn/số liệu
EV = {
 '2.2': "Real sugarcane harvest in a Vietnamese field: a farmer cutting mature canes at the base with a machete, stripping leaves from the stalk and trimming off the leafy top, cleaned canes stacked in bundles. Shot 1: wide of the cane field and the farmer at work. Shot 2: close detail of the machete stripping leaves from a segmented cane stalk.",
 '2.5': "Traditional village cane press: a water buffalo walking a slow circle turning a wooden-and-iron roller press, a worker feeding bundles of cane between the rollers, pale green cane juice running down a wooden chute into a container. Shot 1: wide of the buffalo and press. Shot 2: close of cane entering the rollers and juice flowing out.",
 '2.8': "Straining and boiling: fresh cane juice being poured through a cloth or sieve that catches fibre and debris, then poured into large flat iron pans set over a wood fire in a rustic open-sided cooking shed. Shot 1: juice being strained. Shot 2: large pans of juice over the fire.",
 '3.2': "Large pans of cane juice simmering and boiling over a wood fire, steam rising and the liquid level gradually reducing and thickening. Shot 1: wide of the row of pans with steam. Shot 2: close of rolling bubbles in the pan.",
 '3.5': "A craftsperson skimming foam from a boiling pan of cane juice with a long-handled ladle or skimmer, discarding the foam into a bucket; the foam changes from dark to pale as skimming continues. Shot 1: medium of the skimming motion. Shot 2: close of the ladle lifting foam from the surface.",
 '4.2': "Close macro documentary shots of cane juice in a pan changing colour as it is heated: pale yellow-green at first, gradually deepening to amber and then dark brown, bubbles getting slower and glossier. Shot 1: pale juice just starting to simmer. Shot 2: thick dark amber-brown syrup with slow glossy bubbles.",
 '4.6': "Several glass jars or small clear cups of cane molasses side by side on a wooden table in daylight, each a slightly different shade of amber-to-dark brown and thickness, a spoon lifting a ribbon of syrup from one of them. Shot 1: the row of jars. Shot 2: close of syrup ribbon falling from a spoon. No labels or readable text on containers.",
 '5.3': "A rustic Vietnamese village kitchen corner: a small clay jar and an old earthenware pot with a lid on a wooden shelf near a wood stove, soft warm morning light, a hand lifting the lid and spooning dark molasses. Shot 1: wide of the kitchen corner. Shot 2: close of the spoon taking molasses from the jar. No readable text or brands.",
 '5.4': "Traditional Vietnamese dishes made with cane molasses: a clay pot of braised fish with a glossy dark caramel-coloured sauce, braised pork, a bowl of sweet soup (chè), and traditional sweets such as peanut-and-ginger candy, on a rustic table. Shot 1: wide table spread. Shot 2: close of glossy sauce in the braised fish pot. No people, no readable text.",
}
SRC_NOTE = {
 '1.1':'Lời dẫn nối tập.','1.2':'Nối tiếp nội dung Tập 1 (hành trình lan tỏa của cây mía).','1.3':'Câu hỏi dẫn vào chủ đề.','1.4':'Giới thiệu chủ đề tập: Khi mật mía ra đời.',
 '2.1':'Câu hỏi mở phần ruộng mía – nước mía.',
 '2.2':'Có nguồn: bỏ lá rồi ép lấy nước (Điện Máy Xanh). “Chặt cây, bỏ ngọn” là thao tác phổ biến nhưng CHƯA có nguồn trực tiếp → cần xác nhận với người trồng/nghệ nhân.',
 '2.3':'CHƯA có nguồn trực tiếp: ý “ép sớm cho tươi” là kinh nghiệm nghề phổ biến → cần xác minh hoặc cắt câu nếu không xác nhận được.',
 '2.4':'Câu hỏi chuyển ý.',
 '2.5':'Có nguồn: một hộ ở Nghệ An/Hà Tĩnh dùng trâu kéo trục gỗ và trụ sắt, nước mía chảy ra (VnExpress, “Dùng trâu ép mía tạo mật”).',
 '2.6':'CHƯA có nguồn trực tiếp: dùng bã mía làm chất đốt là cách làm phổ biến → cần xác minh. Phần “ngày nay dùng máy ép” có nguồn (SGGP: cơ sở cải tiến quy trình).',
 '2.7':'Câu hỏi chuyển ý.',
 '2.8':'Có nguồn: mía ép xong được lọc bỏ bã rồi đổ vào các chảo lớn trên bếp lửa (VietNamNet, làng mật mía Lâm Thành).',
 '3.1':'Câu hỏi mở phần nấu.',
 '3.2':'Kiến thức phổ thông: cô đặc là bay hơi nước. Tài liệu kỹ thuật (nghiên cứu panela/đường không ly tâm) nêu công đoạn cô đặc bằng bay hơi là bước then chốt.',
 '3.3':'Mô tả định tính, không nêu tỷ lệ cụ thể. KHÔNG thêm con số nếu chưa có số liệu của cơ sở sản xuất.',
 '3.4':'Câu hỏi chuyển ý.',
 '3.5':'Có nguồn: vớt bọt liên tục; vớt kỹ thì mật sáng, đẹp (Báo Mới/Điện Máy Xanh/VnExpress).',
 '3.6':'Câu cảm nhận.',
 '3.7':'Có nguồn một phần: người nấu điều chỉnh lửa quyết định màu và chất lượng mật (Điện Máy Xanh). Ý “lửa quá to dễ cháy, quá nhỏ kéo dài” là suy luận phổ biến → cần xác minh với nghệ nhân.',
 '3.8':'Câu nối sang Tập 3.',
 '4.1':'Câu hỏi về màu nâu cánh gián (Bài 03).',
 '4.2':'Có nguồn khoa học: nhiệt làm đường/amino acid biến đổi, nấu càng nóng và lâu màu càng sẫm (Applied Sciences 2023; tổng quan panela).',
 '4.3':'Có nguồn: phản ứng Maillard xảy ra khi gia nhiệt (>50 °C) và caramen hóa ở nhiệt cao hơn (>120 °C) (tổng quan về panela).',
 '4.4':'Câu hỏi chuyển ý.',
 '4.5':'Kiến thức phổ thông, nhất quán với quá trình cô đặc.',
 '4.6':'Có nguồn một phần: nhiệt độ và thời gian nấu ảnh hưởng màu; các yếu tố giống mía/độ chín/cách lọc là yếu tố công nghệ phổ biến → cần xác minh.',
 '4.7':'Câu hỏi chuyển ý.',
 '4.8':'Có nguồn: nấu nhiệt cao hơn thì màu sẫm hơn. “Chỉ nhìn màu/độ sánh chưa đủ kết luận chất lượng” khớp tài liệu định hướng.',
 '4.9':'Không đưa tuyên bố chất lượng tuyệt đối; khớp lưu ý biên tập của tài liệu định hướng.',
 '5.1':'Chia sẻ cá nhân của nhân vật Lan (kể chuyện), không phải dữ kiện.',
 '5.2':'Câu hỏi chuyển ý.',
 '5.3':'CHƯA có nguồn trực tiếp về chum/vại/hũ sành → cần xác minh hoặc đổi sang cách nói chung hơn (“đựng trong hũ, đậy kín”).',
 '5.4':'Khớp danh sách món truyền thống trong kịch bản Tập 1 (mục 4.4: cá kho, bánh mật, chè, kẹo cu đơ). Vẫn nên đối chiếu thêm với nghệ nhân.',
 '5.5':'Câu tổng kết cảm xúc.','5.6':'Câu kết cảm xúc.',
 '6.1':'Tóm tắt tập, không thêm kiến thức mới.','6.2':'Câu gợi mở sang Tập 3.','6.3':'Chuyển tập: Tập 3 – Nghề nấu mật và bí quyết xưa.','6.4':'Lời chào kết, kêu gọi theo dõi (ngắn, không quảng cáo).'}

STUDIO = ("Fixed Ngư Quỳnh Foods podcast studio from toan_canh.png: glossy white podcast table, two black desktop microphones on round stands, "
          "three-bay warm-LED white shelving with the central red-and-white 'Ngư Quỳnh FOODS' wall logo, white-and-green floral centerpiece, two gold trophies, product boxes/bottles, green bonsai on the left. "
          "Do not add, remove, or alter any prop, outfit or facial feature.")
BACH = "Bách (bach_can_canh.png): adult Vietnamese man, short neat side-parted black hair, red uniform polo with white trim and 'Ngư Quỳnh Foods' chest logo, seated on the left."
LAN = "Lan (lan_can_canh.png): adult Vietnamese woman, half-up long dark hair, pearl drop earrings, light sky-blue pussy-bow blouse with a soft bow at the collar and puffed sleeves (NOT white), seated on the right."
NEG = "NEGATIVE: wrong speaker, speaker swap, wrong gender voice, lip-sync on listener, extra people, extra dialogue, repeated words, subtitles, captions, generated text, watermark, music, face distortion, altered set, altered clothing, camera shake, flicker, frozen-person effect."

def secs(t): return int(math.ceil(len(re.findall(r'\w+', t)) / 4.2)) + 1
def spkinfo(s): return (BACH, 'male', 'left', 'Bách', 'bach_can_canh.png') if s == 'Bách' else (LAN, 'female', 'right', 'Lan', 'lan_can_canh.png')

def prompt(l):
    ident, g, seat, nm, ref = spkinfo(l['spk']); t = l['text']; sec = secs(t); sh = l['shot']
    voice = (f"VOICE: exactly ONE adult Vietnamese {g} voice ({nm}), natural Northern Vietnamese accent, warm unhurried conversational podcast delivery, small natural breaths between phrases and natural intonation "
             f"(not a news-reader tone). Speak the line below exactly once, in full. Do not paraphrase, omit, add, repeat or reorder any word. No other voice, narrator, echo, overlap, music or background speech.")
    line = f"VERBATIM LINE:\n“{t}”\nFinish the whole sentence naturally within {sec} seconds; do not clip the ending."
    if sh == 'ev':
        return (f"CREATE ONE PHOTOREALISTIC DOCUMENTARY B-ROLL CLIP. Landscape 16:9, 1280×720, full-bleed. Evidence scene, NOT a podcast shot. No host visible.\n\n"
                f"VOICE-OVER — ABSOLUTE LOCK: Narrator is Bách only: one adult Vietnamese male voice, natural Northern Vietnamese accent, warm and unhurried. Read the exact line once, continuously and clearly. No female voice, no second narrator, no echo, no music, no background speech.\nEXACT VOICE-OVER:\n“{t}”\nFinish the complete sentence within {sec} seconds.\n\n"
                f"VISUAL SUBJECT — MUST MATCH THE SPOKEN FACT:\n{EV[l['e']]}\nReal documentary footage with natural motion (steam, flame flicker, liquid flow, gentle breeze) and one restrained smooth camera move per shot. No still image.\n\n"
                f"EDITING: EXACTLY TWO distinct shots joined by ONE clean hard cut, each one continuous take. Start on visible footage and end on a clean visible frame.\n\n"
                f"FACTUAL RESTRAINT: do not invent people's identities, artifacts, maps, labels, dates, statistics or readable text. Do not show podcast hosts, studio, microphones or branded products.\n\n"
                f"STRICT NEGATIVES: no black bars, no fade, no dissolve, no split-screen, no title card, no subtitles, no captions, no random text, no logos, no watermark, no flicker, no warping, no morphing.")
    if sh == 'cu_ev':
        return (f"CREATE ONE CLIP: single-speaker podcast close-up that cuts to documentary B-roll. Landscape 16:9, 1280×720, full-bleed.\n\n"
                f"PART A (first clause, about the first 40% of the line): TIGHT CLOSE-UP of {ident} Only {nm} is visible; the other host is completely absent, including reflections. Use {ref} as the sole identity reference. Camera locked on tripod. {STUDIO}\n"
                f"PART B (from the trigger phrase “{l['trigger']}” to the end): ONE clean hard cut to documentary B-roll while {nm}'s voice continues as voice-over (no host visible):\n{EV[l['e']]}\n\n"
                f"{voice}\nLip-sync only during Part A.\n{line}\n\n"
                f"RESTRAINT: B-roll must not invent text, labels, statistics or identifiable people. {NEG}")
    if sh == 'wide':
        who = (f"{nm} is the ONLY person who speaks. The other host is the LISTENER: lips stay fully closed and completely still for the entire clip, "
               f"no lip movement, no mouthing along, no speech sounds, no laughing aloud; only a soft closed-mouth smile, slow blinking and a small nod.")
        return (f"GENERATE ONE PODCAST CLIP, landscape 16:9, 1280×720.\n\nSCRIPT SOURCE LOCK: dialogue verbatim from script entry {l['e']}.\n{line}\n\n"
                f"COMPOSITION: Static eye-level WIDE STUDIO TWO-SHOT locked to toan_canh.png. {STUDIO}\nLEFT: {BACH}\nRIGHT: {LAN}\n"
                f"SPEAKER LOCK: {who} Animate speech only on {nm}'s mouth, accurate Vietnamese lip-sync. Natural restrained blinking, breathing and small hand gestures; a polite nod on cue.\n\n{voice}\n\n{NEG}")
    size = 'TIGHT CLOSE-UP, head and shoulders, face dominant' if sh == 'cu' else 'MEDIUM CLOSE-UP / waist-up, face clearly readable'
    return (f"GENERATE ONE CONTINUOUS SINGLE-SPEAKER PODCAST CLIP. Landscape 16:9, 1280×720, full-bleed.\n\n"
            f"IDENTITY LOCK — HIGHEST PRIORITY: The only visible person and only speaker is {ident} Use {ref} as the sole identity reference. Never exchange identities, faces, hairstyles, seats or clothing.\n\n"
            f"COMPOSITION: {size}. Seated in the correct original seat at the glossy white table, showing only the speaker's own black desktop microphone. {STUDIO} The other host is completely absent from every frame, including reflections and shadows. Camera locked on tripod; no zoom, pan, dolly or reframing.\n\n"
            f"PERFORMANCE: {nm} glances slightly toward the other host just off-camera; restrained natural conversational gestures, natural blinking and breathing, subtle head movement.\n\n"
            f"{voice}\n{line}\n\nLip-sync only the visible speaker's mouth. {NEG}")

SRC_NOTE['1.5'] = SRC_NOTE['1.4']
SHOTLBL = {'wide':'Toàn cảnh (2 người)','cu':'Cận cảnh','cu_ev':'Cận cảnh → chuyển cảnh dẫn chứng','ev':'DẪN CHỨNG (B-roll + giọng đọc Bách)'}
items = []
for i, l in enumerate(L, 1):
    ident, g, seat, nm, ref = spkinfo(l['spk']); sh = l['shot']
    kind = {'ev':'EVIDENCE','cu_ev':'PODCAST_TO_EVIDENCE'}.get(sh,'PODCAST')
    items.append(dict(n=i, scene_id=f'T2_SCENE_{i:02d}', shot_id=f"t2_{l['e']}", entry=l['e'], kind=kind, shot=sh, shot_label=SHOTLBL[sh], speaker=l['spk'],
                      speaker_gender=g, speaker_seat=seat, text=l['text'], spoken=l['text'], words=len(re.findall(r'\w+', l['text'])), seconds=secs(l['text']),
                      trigger_phrase=l.get('trigger'), evidence_subject=EV.get(l['e']), verification_note=SRC_NOTE[l['e']], prompt=prompt(l)))

# ---- tương thích extension Podcast Studio v2.2: người nói A/B, kind PODCAST/EVIDENCE, cỡ cảnh wide/close, <=10s; ảnh khung đầu nhúng sẵn
import base64
AB = {'Bách': 'A', 'Lan': 'B'}
for it in items:
    it['speaker_name'] = it['speaker']; it['orig_kind'] = it['kind']; it['orig_shot'] = it['shot']
    it['speaker'] = AB[it['speaker']]
    ev = it['shot'] == 'ev'
    it['kind'] = 'EVIDENCE' if ev else 'PODCAST'
    it['shot'] = '' if ev else ('wide' if it['shot'] == 'wide' else 'close')
    it['seconds'] = min(10, it['seconds'])
def _img(f, name):
    from PIL import Image; import io
    im = Image.open('refs/' + f).convert('RGB'); im.thumbnail((1280, 1280)); b = io.BytesIO(); im.save(b, 'JPEG', quality=88)
    return dict(name=name, url='data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode())
images = dict(wide=_img('toan_canh.png', 'toan_canh.png'), closeA=_img('bach_can_canh.png', 'bach_can_canh.png'), closeB=_img('lan_can_canh.png', 'lan_can_canh.png'))
meta = dict(schema_version='1.0', title='Ngư Quỳnh Foods – Tập 2: Khi mật mía ra đời – bộ cảnh Google Vids',
            note='Lời thoại do Claude soạn theo đề cương series và các nguồn đã tra; KHÔNG sửa chữ khi tạo clip. Cảnh có verification_note bắt đầu bằng “CHƯA có nguồn” cần xác minh trước khi quay/dựng.',
            speaker_map=dict(A=BACH, B=LAN), images=images, items=items)
json.dump(meta, open('prompts_tap2_khi_mat_mia_ra_doi.json', 'w'), ensure_ascii=False, indent=1)

# ---------------- DOCX
d = Document(); s = d.sections[0]; s.orientation = WD_ORIENT.LANDSCAPE; s.page_width, s.page_height = Emu(10058400), Emu(7772400)
for m in ('left_margin','right_margin','top_margin','bottom_margin'): setattr(s, m, Emu(540000))
st = d.styles['Normal']; st.font.name = 'Arial'; st.font.size = Pt(10); st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Arial')
def P(t, b=False, sz=None, col=None):
    p = d.add_paragraph(); r = p.add_run(t); r.bold = b
    if sz: r.font.size = Pt(sz)
    if col: r.font.color.rgb = RGBColor(*col)
    return p
def shade(c, hexc):
    tcPr = c._tc.get_or_add_tcPr(); sh = OxmlElement('w:shd'); sh.set(qn('w:val'),'clear'); sh.set(qn('w:fill'),hexc); tcPr.append(sh)
P('KỊCH BẢN & BỘ PROMPT TIẾNG ANH TẠO VIDEO AI – NGƯ QUỲNH FOODS', True, 15, (0xB0,0x1E,0x23))
P('Chủ đề: Khi mật mía ra đời (Tập 2) – nối tiếp Tập 1: Nguồn gốc cây mía', True, 12)
P('Ảnh tham chiếu (chỉ 3 ảnh, in ngay bên dưới): Ref 1 toan_canh.png = bối cảnh & toàn cảnh cả hai người; Ref 2 bach_can_canh.png = Bách (polo đỏ, ngồi bên trái) cận cảnh; Ref 3 lan_can_canh.png = Lan (áo blouse xanh da trời nhạt có nơ cổ, ngồi bên phải) cận cảnh. Cảnh toàn cảnh dùng Ref 1; cận cảnh Bách dùng Ref 2; cận cảnh Lan dùng Ref 3.')
P('Quy ước: mỗi cảnh tạo thành một clip riêng (16:9, 1280×720, dưới 15 giây), chỉ một người nói mỗi cảnh. Cảnh dẫn chứng chỉ có hình tư liệu và giọng đọc của Bách. Không chữ, phụ đề, logo hay nhạc trong clip. Lời thoại giữ nguyên văn khi tạo clip.')
P('LƯU Ý XÁC MINH: cột 4 ghi rõ câu nào đã có nguồn, câu nào CHƯA có nguồn trực tiếp. Các câu chưa có nguồn là kiến thức nghề phổ biến, cần đối chiếu với nghệ nhân hoặc hồ sơ sản xuất của Ngư Quỳnh Foods trước khi dùng chính thức. Không đưa số liệu cụ thể (tỷ lệ, nhiệt độ, thời gian) khi chưa có tài liệu.', True, 10, (0xB0,0x1E,0x23))
S='/tmp/claude-0/s/237404319638/scratchpad/'
rt = d.add_table(rows=2, cols=3); rt.style='Table Grid'
for c, h in zip(rt.rows[0].cells, ['Ref 1 – Bối cảnh & Toàn cảnh (toan_canh.png)','Ref 2 – Nhân viên Ngư Quỳnh: Bách, cận cảnh (bach_can_canh.png)','Ref 3 – Khách mời: Lan, ÁO MỚI, cận cảnh (lan_can_canh.png)']):
    c.text=''; r=c.paragraphs[0].add_run(h); r.bold=True; r.font.size=Pt(8); r.font.color.rgb=RGBColor(255,255,255); shade(c,'B01E23')
for c, f in zip(rt.rows[1].cells, ['_tc.jpg','_nam.jpg','_nu.jpg']):
    c.text=''; c.paragraphs[0].add_run().add_picture(S+f, width=Emu(2100000))
P('')
cur = None; tbl = None
def newtbl():
    t = d.add_table(rows=1, cols=4); t.style = 'Table Grid'; t.autofit = False
    for col, w in zip(t.columns, [1500000, 1100000, 4700000, 1600000]): col.width = Emu(w)
    for c, h in zip(t.rows[0].cells, ['Lời thoại kịch bản (giữ nguyên văn)', 'Cỡ cảnh & ảnh khóa', 'AI Video Prompt (English – copy & paste)', 'Dẫn chứng xác thực & nguồn']):
        c.text = ''; r = c.paragraphs[0].add_run(h); r.bold = True; r.font.color.rgb = RGBColor(255,255,255); shade(c, 'B01E23')
    for r_, w in zip(t.rows[0].cells, [1500000, 1100000, 4700000, 1600000]): r_.width = Emu(w)
    return t
for l, it in zip(L, items):
    if 'part' in l:
        h = P(l['part'], True, 12, (0xB0,0x1E,0x23)); tbl = newtbl()
    row = tbl.add_row().cells
    row[0].text = f"{l['e']} – {l['spk']}: {l['text']}"
    refs = {'wide':'toan_canh.png'}.get(l['shot'], 'bach_can_canh.png' if l['spk']=='Bách' else 'lan_can_canh.png')
    if l['shot'] == 'ev': refs = '(không có nhân vật)'
    row[1].text = SHOTLBL[l['shot']] + '\n' + refs + f"\n≈ {it['seconds']} giây"
    row[2].text = it['prompt']; row[3].text = it['verification_note']
    if it['verification_note'].startswith('CHƯA'): shade(row[3], 'FDE9D9')
    for c, w in zip(row, [1500000, 1100000, 4700000, 1600000]):
        c.width = Emu(w)
        for p in c.paragraphs:
            for r in p.runs: r.font.size = Pt(8 if c is row[2] else 9)
P('')
P('DANH MỤC NGUỒN ĐÃ TRA CỨU (cho Tập 2)', True, 12, (0xB0,0x1E,0x23))
for i, t in enumerate([
 'VnExpress – “Dùng trâu ép mía tạo mật”: https://vnexpress.net/dung-trau-ep-mia-tao-mat-4215587.html (trâu kéo trục ép gỗ/sắt, nước mía chảy ra).',
 'VNExpress – “Vị ngọt đậm đà từ mật mía”: https://vnexpress.net/thoi-su/vi-ngot-dam-da-tu-mat-mia-3544063.html (nấu nhiều giai đoạn, thợ vớt bọt liên tục).',
 'VietNamNet – “Giáp Tết, làng mật mía xứ Thanh đỏ lửa”: https://vietnamnet.vn/giap-tet-lang-mat-mia-xu-thanh-do-lua-thu-tram-trieu-moi-lo-2484354.html (lọc bỏ bã, đổ vào chảo lớn trên bếp lửa).',
 'Báo Mới – “Nông dân Nghệ An thức đêm nấu mật mía Tết”: https://baomoi.com/nong-dan-nghe-an-thuc-dem-nau-mat-mia-tet-c51141099.epi (vớt bọt kỹ thì mật sáng, đẹp).',
 'Điện Máy Xanh – “Mật mía là gì”: https://www.dienmayxanh.com/vao-bep/mat-mia-la-gi-mat-mia-dung-de-lam-gi-mua-o-dau-de-duoc-bao-09442 (bỏ lá rồi ép; điều chỉnh lửa quyết định màu, chất lượng; lóng mật).',
 'SGGP – “Cô gái Quảng Ngãi giữ nghề làm mía đường truyền thống”: https://www.sggp.org.vn/co-gai-quang-ngai-giu-nghe-lam-mia-duong-truyen-thong-post769199.html (cách làm xưa lọc cặn ít lần; cơ sở cải tiến quy trình).',
 'Applied Sciences (05/2023) – nghiên cứu về nhiệt độ cô đặc cuối đối với màu và hợp chất Maillard của đường mía không ly tâm: https://doaj.org/article/cc348dd63b314ce4b937872039fdd0d3 (nhiệt cao hơn → màu sẫm hơn).',
 'Tổng quan về panela (PMC): https://pmc.ncbi.nlm.nih.gov/articles/PMC8303542 (Maillard khi gia nhiệt, caramen hóa ở nhiệt cao hơn; cô đặc bằng bay hơi là bước then chốt).'], 1):
    d.add_paragraph(t, style='List Number')
P('Ghi chú: các nguồn trên là báo chí, trang tiêu dùng và tóm tắt nghiên cứu, không phải quy trình kỹ thuật chính thức của Ngư Quỳnh Foods. Thông số cụ thể về quy trình của thương hiệu phải đối chiếu hồ sơ sản xuất.', False, 9)
d.save('tap2_khi_mat_mia_ra_doi.docx'); print('OK', len(items), 'cảnh')
