"""Sinh prompt Google Vids theo Google Vids Prompt Standard V2 cho MỘT SỐ câu được chọn (prompt thử nghiệm).

    python3 tools/prompt_v2.py TAP3/script_tap3_v2_1_CHOT.json --lines 4.1 4.2 4.3 4.4 --broll C02 C03 C04 --out TAP3/THU_4_1_4_4

Chỉ sinh khi `script_v2.py check` không còn lỗi. Giữ schema của extension (n, scene_id, shot_id, kind, text, spoken, words, seconds, prompt, ...);
dữ liệu diễn xuất (từ nhấn, ngắt nghỉ, ngữ cảnh) nằm TRONG prompt và trong khóa `performance` (extension bỏ qua khóa lạ).
KHÔNG ép tốc độ nói, KHÔNG yêu cầu "xong trong N giây": `seconds` chỉ là độ dài clip nguồn (lời nói ước tính + đệm kỹ thuật).
"""
import argparse, base64, csv, io, json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import script_v2 as S2
import build_episode as BE

CFG = BE.CFG
OPEN = {'wide': "OPENING: both turn gently toward each other in the first half second, then the line begins.",
        'close': "OPENING: from the pose of Image 1 the eyes move to the partner within the first half second, then the line begins."}
# Tư thế đầu/cuối cảnh (dien_xuat_tapN.json): 'face' = nhìn nhau, 'lens' = nhìn ống kính. Cảnh nối khung: end câu trước = start câu sau.
ACT = {}
def pose(k, l, sp, other):
    if l['shot'] == 'wide':
        eyes = 'both hosts face EACH OTHER, heads turned 45 degrees to the partner, eyes on the partner' if k == 'face' else 'both hosts face the LENS, eyes on the lens'
        return eyes + ', lips closed, soft smile, hands folded on the table'
    where = f"{other['name']}, off-camera {'right' if sp['seat'] == 'left' else 'left'} of the lens" if k == 'face' else 'the LENS'
    return f"head and eyes on {where}, lips closed, soft smile"

def acting(l, sp, other):
    """Nhìn ai, lúc nào, cử chỉ gì: gắn với đúng cụm từ trong lời."""
    a = ACT[l['e']]; f = lambda t: t.format(s=sp['name'], o=other['name'])
    ges = f(a['gesture'])
    t = f"EYE LINE of {sp['name']} (follow exactly): {f(a['eyes'])}. Head and eyes turn together, smoothly.\n"
    t += "GESTURE: " + ("none; body calm" if ges.startswith('none') else ges) + ". Nothing else; never touch the microphone.\n"
    if l['shot'] == 'wide': t += f"{other['name'].upper()}: {f(a['listener'])}.\n"
    return t

def opening(l, sp, other):
    a = ACT[l['e']]
    return (f"OPENING: START POSE from the very first frame: {pose(a['start'], l, sp, other)}." + (" Head direction follows this line, not Image 1." if a['start'] == 'face' else '') +
            " No blink and no head turn before the first word; the line begins within 0.5 second.\n"
            f"ENDING (fixed rule): by the last words: {'the START POSE again' if a['start'] == a['end'] else pose(a['end'], l, sp, other).replace(', hands folded on the table', '')}. The last word is the end of all action: lips close and everyone holds completely still, like a photo, to the final frame. No nod, gesture, blink, sound or extra word.")

PURPOSE = {
 'tò mò': 'genuinely curious: asks a real question and truly wants the partner\'s answer; slight natural rise at the end of the question; eyebrows lightly raised',
 'phản ứng': 'a spontaneous, light reaction: thinking aloud, voice a little lower in energy and softer than an explanation, not a performed "wow"',
 'giải thích': 'calm, clear and friendly, explaining to a friend across the table rather than lecturing; the key words are gently stressed, the rest relaxed',
 'kể chuyện': 'telling something they read or heard: relaxed storytelling rhythm, gentle emphasis on the surprising detail',
 'đồng cảm': 'warm and sympathetic, slightly slower and softer, eyes soft',
 'suy ngẫm': 'thoughtful and reflective, unhurried, a slightly lower voice, a short natural beat before the final idea',
 'chuyển chủ đề': 'a clear friendly pivot to a new topic, lifted energy, brighter voice',
}

MOVE = {'tĩnh': 'locked-off static frame', 'dolly vào chậm': 'gentle push-in', 'pan chậm': 'slow smooth pan', 'tilt xuống': 'slow tilt down', 'máy cầm tay': 'very gentle, stable handheld feel'}

def imgs():
    # Khung chuẩn "nhìn nhau" (extension v2.20): nhúng khi ảnh đã có trong series/refs
    face = {k: BE.img(CFG['refs'][k], os.path.basename(CFG['refs'][k])) for k in ('wideF', 'closeAF', 'closeBF') if os.path.exists(os.path.join(BE.ROOT, CFG['refs'].get(k, '-')))}
    return dict(face, wide=BE.img(CFG['refs']['wide'], 'toan_canh.png'), closeA=BE.img(CFG['refs']['A'], 'bach_can_canh.png'), closeB=BE.img(CFG['refs']['B'], 'lan_can_canh.png'),
                sheetA=BE.img(CFG['refs']['sheetA'], 'bach_nhieu_goc.png'), sheetB=BE.img(CFG['refs']['sheetB'], 'lan_nhieu_goc.png'))

def ev_imgs(items, folder):
    """Ảnh khung đầu riêng của cảnh dẫn chứng: TAPn/refs/<shot_id>.png|jpg -> images["ev:<shot_id>"]."""
    out = {}
    for it in items:
        for ext in ('png', 'jpg', 'jpeg'):
            p = os.path.join(folder, f"{it['shot_id']}.{ext}")
            if it['kind'] == 'EVIDENCE' and os.path.exists(p):
                out['ev:' + it['shot_id']] = BE.img(os.path.relpath(os.path.abspath(p), BE.ROOT), os.path.basename(p)); break
    return out

def perf_block(l):
    pur = PURPOSE[l['purpose']]
    st = ', '.join(f'“{s}”' for s in l['stress'])
    def clean(a):
        i = l['text'].find(a)
        return a.split(' ', 1)[1] if i > 0 and l['text'][i - 1] != ' ' and ' ' in a else a
    pz = '; '.join(f"after “{clean(p['after'])}” a natural beat of roughly {p['sec']} s" for p in l['pauses']) or 'no special pauses'
    g = '' if ACT else f" Optional body language, only if it comes naturally: {l['gesture']}." if l.get('gesture') else ' No required gesture; stillness is fine.'
    expr = ("EXPRESSION: a living face, not a recital: small nods, natural blinks, slight body shifts, voice rising and falling with the meaning. Never flat, news-reading or frozen.")
    if ACT:                                    # prompt có khối diễn xuất riêng: phần này viết gọn để không quá 4.000 ký tự
        return ("NATURAL CONVERSATION & EMOTIONAL DELIVERY: a real conversation, not a recital.\n"
                f"- Communicative purpose: {pur}.\n- Stressed words (lightly): {st}.\n" + (f"- Beats: {pz}.\n" if l['pauses'] else '') +
                "- EXPRESSION: a living face while speaking, natural blinks, natural speed, voice rising and falling with the meaning. Never flat or news-reading.")
    return (f"NATURAL CONVERSATION & EMOTIONAL DELIVERY: a real conversation between colleagues, NOT a recital.\n"
            f"- Communicative purpose: {pur}.\n"
            f"- Stressed words (lightly, not shouted): {st}.\n- Beats (guides, breathe naturally): {pz}.\n"
            f"- Pace: {l['pace']}. Natural speed for the emotion; do not rush.{g}\n"
            f"- {expr}\n- Start speaking within ~0.5 s; end naturally, no cut-off, no silence padding.")

def brief(t, tail=False, n=16):
    """rút ngắn câu ngữ cảnh để prompt dưới 4.000 ký tự"""
    who, _, x = t.partition(': '); w = x.split()
    return t if len(w) <= n else f"{who}: " + ('… ' + ' '.join(w[-n:]) if tail else ' '.join(w[:n]) + ' …')

def ctx_block(l):
    c = l['context']
    return ("CONVERSATION CONTEXT (" + ("NEVER speak or show these lines" if ACT else "for acting only. NEVER speak, show or caption these two lines") + "):\n"
            f"  before: {brief(c['before'], tail=True)}\n  after: {brief(c['after'])}")

def lock_blocks(l, sp, other):
    return (f"SCRIPT LOCK: dialogue verbatim from script entry {l['e']}. Speak exactly once, in full, no paraphrase, no omitted, added, repeated or reordered word.\nVERBATIM LINE:\n“{l['text']}”")

def voice(sp):
    return (f"AUDIO / VOICE: exactly ONE adult Vietnamese {sp['gender']} voice ({sp['name']}), natural Northern Vietnamese accent, spontaneous and warm, NOT a news-anchor tone. "
            "Quiet room tone only. No music, echo or other voice.")

def listener_line(l, other):
    if ACT: return f"{other['name']} is the LISTENER: lips closed and still for the ENTIRE clip, no mouthing along."
    r = l.get('listener') or 'quiet attentive face, eyes on the speaker'
    return (f"{other['name']} is the LISTENER: lips stay naturally closed and still for the ENTIRE clip including the last second, no mouthing along, no open-mouth laugh"
            + ("." if ACT else f"; {r}."))

def images_block(l, sp):
    """Ảnh gắn trong Vids (Tạo › Thành phần, tối đa 3): khung đầu trước, rồi ảnh nhiều góc (toàn cảnh: hai người; cận cảnh: người đang quay)."""
    A, B = CFG['speakers']['A'], CFG['speakers']['B']
    first = "- Image 1 is the exact FIRST FRAME: same framing, set, light, seat and pose. The video starts on it, no cut, no jump.\n"
    t = "ATTACHED IMAGES, each with one job:\n" + first
    if l['shot'] == 'wide':
        who = "that person's sheet"
        t += (f"- Image 2 is the identity sheet of {A['name']} (left): six views of the same man.\n"
              f"- Image 3 is the identity sheet of {B['name']} (right): six views of the same woman.\n")
    else:
        who = "the sheet"
        t += f"- Image 2 is the identity sheet of {sp['name']}: six views of the same person.\n"
    return t + (f"FACE LOCK (highest priority): at every head angle copy face shape, jaw, cheeks, eyes, nose, mouth, hairline and hairstyle from the matching view in {who}. "
                f"If Image 1 shows a face turned away, unclear or different, the sheet wins. Never invent, widen, slim, age or beautify a face. "
                "Heads turn at most 45 degrees; eyes open except quick blinks. Sheets are for identity only: never show their panels, grey background or a second copy of a person.\n\n")

def ident(sp):
    return re.sub(r' \([^)]*\.png\)', '', sp['identity'])

def short_ident(sp):
    """Toàn cảnh đã có ảnh nhiều góc của từng người nên chỉ nhắc đặc điểm chính."""
    head, _, desc = ident(sp).partition(': ')
    return f"{head}: " + ', '.join(desc.split(', ')[:4]) + '.'

def podcast(l):
    sp = CFG['speakers'][l['spk']]; other = CFG['speakers']['B' if l['spk'] == 'A' else 'A']; V = CFG['video']
    act = ACT.get(l['e']); cam = l.get('gaze') == 'camera' or bool(act and ('lens' in act['eyes'] or 'lens' in (act['start'], act['end'])))
    neg = CFG['negative_podcast_cam'] if cam else CFG['negative_podcast']
    if act: neg = 'NEGATIVE: speaker swap, second voice, listener lip movement, extra people, extra, repeated or skipped words, any on-screen text, watermark, music, face distortion, camera shake, zoom, flicker, movement after the last word' + ('.' if cam else ', looking into the lens.')
    out = (f"OUTPUT CONTRACT: ONE continuous take, landscape 16:9, {V['width']}×{V['height']}, {V['fps']} fps, full-bleed, no cut, no title, no subtitle.\n" + images_block(l, sp))
    if l['shot'] == 'wide':
        out += ("FRAMING / STUDIO LOCK: the static eye-level two-shot of Image 1, same distance and angle from first to last frame. Change no prop, light or outfit.\n"
                f"LEFT: {short_ident(CFG['speakers']['A'])}\nRIGHT: {short_ident(CFG['speakers']['B'])}\n"
                f"SPEAKER LOCK: {sp['name']} is the ONLY person who speaks. {listener_line(l, other)} Accurate Vietnamese lip-sync on {sp['name']}'s mouth only.\n"
                + (acting(l, sp, other) if act else f"EYE LINE: {sp['name']} looks at {other['name']}, brief natural glances down at sentence breaks; {other['name']} looks at {sp['name']}. Nobody looks into the lens.\n") +
                "CAMERA: locked tripod at eye level; no shake, pan, zoom or reframing.\n")
    else:
        side = 'right' if sp['seat'] == 'left' else 'left'
        out += ("FRAMING / STUDIO LOCK: the close-up of Image 1, head and shoulders, same distance and background from first to last frame. Change no prop, light or outfit.\n"
                f"ONLY PERSON IN FRAME: {ident(sp)} {other['name']} is never visible, not even in reflections.\n"
                f"SPEAKER LOCK: {sp['name']} is the only speaker; accurate Vietnamese lip-sync; no second voice.\n"
                + (acting(l, sp, other) if act else f"EYE LINE: for this line ONLY, {sp['name']} speaks warmly to the camera lens, as to one viewer; relaxed, soft blinks, no stare.\n" if cam else
                   f"EYE LINE: {sp['name']}'s eyes are on {other['name']}, just off-camera to the {side} of the lens, face turned about 15 to 20 degrees to the {side}; brief glances down are fine. NEVER into the lens.\n")
                + "CAMERA: natural interview close-up on a locked tripod at eye level, soft background; no shake, zoom or reframing.\n")
    return (out + (opening(l, sp, other) if act else OPEN[l['shot']]) + "\n\n" + lock_blocks(l, sp, other) + "\n\n" + ctx_block(l) + "\n\n" + perf_block(l) + "\n\n" + voice(sp) + "\n\n" + neg)

def broll(b, l):
    V = CFG['video']
    ai = 'AI_RECONSTRUCTION' in b['classes'] and not any(c in b['classes'] for c in ('REAL', 'LICENSED'))
    return (f"CREATE ONE PHOTOREALISTIC B-ROLL CLIP. Landscape 16:9, {V['width']}×{V['height']}, {V['fps']} fps, full-bleed, ONE continuous shot with no cuts, about {max(4, math.ceil(b['source_sec']))} seconds.\n\n"
            f"VISUAL SUBJECT (must match the spoken moment “{b['trigger']}”):\n{b.get('subject_en', b['subject'])}\n"
            f"CAMERA: one slow, restrained move ({MOVE.get(b.get('move'), 'gentle push-in')}); natural real-world motion in the scene. Not a still image.\n"
            "AUDIO: quiet natural ambient sound only. Nobody speaks.\n"
            "ILLUSTRATIVE RECONSTRUCTION: generic scene, not a specific real place, workshop, artisan or person; no recognizable face; no readable text.\n\n"
            f"{CFG['negative_broll']}")

NEG_VO = ("STRICT NEGATIVES: no visible person speaking, no second voice, no repeated or skipped words, no music, no black bars, no letterbox, no fade, no dissolve, no cut, no split-screen, "
          "no title card, no subtitles, no captions, no readable text, no logos, no watermark, no flicker, no warping, no morphing.")

def vo_lock(sp):
    """Giọng đọc cảnh dẫn chứng: cùng một người với cảnh đối thoại, tả giọng cố định theo số đo clip thật (series/config.json › speakers › voice)."""
    return (f"VOICE-OVER LOCK: exactly ONE adult Vietnamese {sp['gender']} voice: {sp['name']}, the podcast host, off-screen. It is the SAME voice as when {sp['name']} talks with the co-host in the studio scenes: "
            f"{sp['voice']}. Natural Northern Vietnamese accent, spontaneous and warm, NOT a narrator, documentary or news-anchor voice.")

def voice_items(d, first=100):
    """Cảnh thu giọng: mỗi câu dẫn chứng nói lại ở phòng thu (cận cảnh đúng người dẫn). Khi dựng chỉ lấy TIẾNG, hình vẫn là cảnh dẫn chứng.
    Đánh số từ 101 (line_101.mp4...) nên không đè lên clip của tập; `voice_for` là số cảnh dẫn chứng tương ứng.
    Xếp xen kẽ hai người dẫn để extension không cảnh báo một người nói quá nhiều câu liền."""
    out, N = [], d['episode']
    todo, order = [(n, l) for n, l in enumerate(d['lines'], 1) if l.get('voiceover')], []
    while todo:
        run = {l['spk'] for _, l in order[-2:]} if len(order) > 1 else set()
        nxt = next((x for x in todo if run != {x[1]['spk']}), todo[0])
        order.append(nxt); todo.remove(nxt)
    for k, (n, l) in enumerate(order, first + 1):
        sp = CFG['speakers'][l['spk']]; l = dict(l, shot='close')
        ACT[l['e']] = dict(start='face', end='face', eyes='to {o} for the whole line', gesture='none', listener='')
        out.append(dict(n=k, scene_id=f'T{N}_SCENE_{k}', shot_id=f"t{N}_{l['e']}_voice", entry=l['e'], voice_for=n, kind='PODCAST', shot='close', shot_label=f"THU GIỌNG {sp['name']} cho cảnh {n}",
                        speaker=l['spk'], speaker_name=sp['name'], speaker_gender=sp['gender'], text=l['text'], spoken=l['text'], words=l['words'], seconds=min(10, max(4, math.ceil(l['source_clip_sec']))),
                        filename=f'line_{k:03d}.mp4', prompt=podcast(l)))
    return out

def voiceover(l):
    """Cảnh dẫn chứng: hình thực tế + giọng nhân vật đọc trọn câu (một câu = một cảnh)."""
    sp = CFG['speakers'][l['spk']]; V = CFG['video']; st = ', '.join(f'“{s}”' for s in l['stress'])
    return (f"CREATE ONE PHOTOREALISTIC DOCUMENTARY CLIP WITH VOICE-OVER. Landscape 16:9, {V['width']}×{V['height']}, {V['fps']} fps, full-bleed, ONE continuous shot, no cuts. No podcast host, studio or microphone visible.\n\n"
            f"{vo_lock(sp)} Start within ~0.5 s. Speak the line exactly once, in full; no added, omitted, repeated or reordered word.\n"
            f"EXACT LINE:\n“{l['text']}”\n\n"
            f"DELIVERY: a real conversation with a colleague across the table, warm and spontaneous, NOT a narrator or news-reader. Purpose: {PURPOSE[l['purpose']]}. Lightly stressed: {st}. Natural pauses at commas and full stops, voice rising and falling with the meaning; do not rush.\n\n"
            f"VISUAL (must match the spoken line):\n{l['voiceover']['subject_en']}\nNatural real-world motion; one slow, restrained camera move. Not a still image.\n\n"
            "AUDIO: the voice is close to the microphone, clear and in front, recorded in the same quiet podcast studio; never outdoors or distant. Very quiet natural ambience under it. No music, no echo.\n"
            "ILLUSTRATIVE RECONSTRUCTION: generic scene, not a specific real place, workshop or person; no recognizable face.\n\n" + NEG_VO)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('script'); ap.add_argument('--lines', nargs='+'); ap.add_argument('--all', action='store_true', help='cả tập: mọi câu + mọi B-roll cho phép AI_RECONSTRUCTION; B-roll chỉ REAL/GRAPHIC ghi ở CSV, không sinh prompt')
    ap.add_argument('--broll', nargs='*', default=[]); ap.add_argument('--out', required=True); ap.add_argument('--voiceover', action='store_true', help='gộp cảnh dẫn chứng với giọng nhân vật: mỗi câu đúng một cảnh, không sinh B-roll câm riêng'); a = ap.parse_args()
    d = json.load(open(a.script, encoding='utf-8'))
    E, W = S2.check(d, verbose=False)
    if E: sys.exit('Dừng: script_v2.py check còn lỗi.')
    os.makedirs(a.out, exist_ok=True)
    ap_ = os.path.join(os.path.dirname(a.script), f"dien_xuat_tap{d['episode']}.json")
    if os.path.exists(ap_):
        ACT.update(json.load(open(ap_, encoding='utf-8'))['lines'])
        miss = [l['e'] for l in d['lines'] if l['e'] not in ACT and not (a.voiceover and l.get('voiceover'))]
        if miss: sys.exit('Thiếu hướng nhìn/cử chỉ cho câu: ' + ', '.join(miss))
    if a.all:
        a.lines = [l['e'] for l in d['lines']]
        # tối đa 2 B-roll AI liền nhau mỗi câu (extension cảnh báo 3 cảnh dẫn chứng liền nhau); cảnh thứ 3 để quay/tìm thật
        a.broll = [b['shot_id'] for l in d['lines'] for b in [x for x in l.get('broll', []) if 'AI_RECONSTRUCTION' in x['classes']][:2]]
    if a.voiceover: a.broll = []
    if not a.lines: sys.exit('Cần --lines hoặc --all')
    L = {l['e']: l for l in d['lines']}; items = []; n = 0; N = d['episode']
    for e in a.lines:
        l = L[e]; sp = CFG['speakers'][l['spk']]; n += 1
        assert l.get('gaze') != 'camera' or l.get('outro'), 'camera chỉ ở outro'
        items.append(dict(n=n, scene_id=f'T{N}_SCENE_{n:02d}', shot_id=f't{N}_{e}', entry=e, kind='PODCAST', shot=l['shot'], speaker=l['spk'], speaker_name=sp['name'],
                          speaker_gender=sp['gender'], text=l['text'], spoken=l['text'], words=l['words'], seconds=min(10, max(4, math.ceil(l['source_clip_sec']))),
                          claim=bool(l.get('claim')), src=l.get('src', []), hook=bool(l.get('hook')), outro=bool(l.get('outro')), gaze=l.get('gaze', 'partner'),
                          performance=dict(purpose=l['purpose'], stress=l['stress'], pauses=l['pauses'], speech_sec_est=l['speech_sec'], source_clip_sec=l['source_clip_sec'], context=l['context']),
                          filename=f'line_{n:03d}.mp4', prompt=podcast(l)))
        if a.voiceover and l.get('voiceover'):
            items[-1].update(kind='EVIDENCE', shot='', shot_label=f"DẪN CHỨNG + giọng {sp['name']}", voiceover=True, evidence_subject=l['voiceover']['subject_en'], caption='Hình ảnh minh họa', prompt=voiceover(l))
            if l['voiceover'].get('image_en'):
                items[-1]['prompt_image'] = (l['voiceover']['image_en'] + f"\n\n{vo_lock(sp)} Start within 0.5 s. Speak the line exactly once, word for word.\n"
                                             f"EXACT LINE:\n“{l['text']}”\n\nAUDIO: the voice is clear and in front; very quiet natural ambience and action sounds. No music, no subtitles, no text, no logo.")
        for k, b in enumerate(l.get('broll', []), 1):
            if b['shot_id'] not in a.broll: continue
            n += 1
            items.append(dict(n=n, scene_id=f'T{N}_SCENE_{n:02d}', shot_id=f't{N}_{e}-B{k}', entry=f'{e}-B{k}', kind='EVIDENCE', shot='', speaker='', speaker_name='',
                              text=(t_ := f"(B-roll {b['shot_id']}, không lời) chèn từ cụm “{b['trigger']}” của câu {e}"), spoken='', words=len([w for w in t_.split() if any(c.isalnum() for c in w)]), seconds=min(10, max(4, math.ceil(b['source_sec']))),
                              trigger_phrase=b['trigger'], parent_entry=e, evidence_subject=b.get('subject_en', b['subject']), src=l.get('src', []), view=b.get('view', ''), broll_k=k,
                              rights_class=b['classes'], caption='Hình ảnh minh họa', real_first=True, sourcing=b.get('sourcing', ''), filename=f'line_{n:03d}.mp4', prompt=broll(b, l)))
    meta = dict(schema_version='1.0', title=f"Ngư Quỳnh Foods – Tập {N} – {'FULL' if a.all else 'PROMPT THỬ NGHIỆM ' + '/'.join(a.lines)}", project_title=(f"Ngư Quỳnh Foods – Tập {N}: {d['title']}" if a.all else f"Ngư Quỳnh Foods – Tập {N}: THỬ cụm {a.lines[0]}–{a.lines[-1]}"),
                episode=N, episode_title=d['title'], next_episode=None, note=(f"Prompt cả tập Standard V2 từ {os.path.basename(a.script)} ({d['version']}). Màn kết 10 s riêng và logo/nhạc series làm ở hậu kỳ, không phải clip Vids." if a.all else f"Prompt thử nghiệm Standard V2 từ {os.path.basename(a.script)} ({d['version']}). KHÔNG sản xuất cả tập."),
                speaker_map={k: v['identity'] for k, v in CFG['speakers'].items()}, images=dict(imgs(), **ev_imgs(items, os.path.join(os.path.dirname(a.script), 'refs'))), items=items)
    json.dump(meta, open(os.path.join(a.out, f'prompts_tap{N}_thu.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    vi = voice_items(d) if a.all and a.voiceover else []
    if vi:
        V = dict(meta, title=f"Ngư Quỳnh Foods – Tập {N} – THU GIỌNG CẢNH DẪN CHỨNG", project_title=f"Ngư Quỳnh Foods – Tập {N}: thu giọng cảnh dẫn chứng", images=imgs(), items=vi,
                 note='Chỉ để lấy tiếng của Bách và Lan cho các cảnh dẫn chứng; hình không dùng trong video. assemble.py tự ghép theo voice_for.')
        json.dump(V, open(os.path.join(a.out, f'giong_dan_chung_tap{N}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    with open(os.path.join(a.out, f'prompts_tap{N}_thu.md'), 'w', encoding='utf-8') as f:
        f.write(f"# {'Prompt cả tập' if a.all else 'Prompt thử nghiệm'} Tập {N}: {', '.join(a.lines)}\n\nPhiên bản kịch bản: {d['version']}. Mỗi clip chờ anh bấm “Dùng”.\n\n")
        for it in items: f.write(f"## Clip {it['n']} · {it['entry']} · {it['kind']} · {it['seconds']} s\n\n```\n{it['prompt']}\n```\n\n")
    with open(os.path.join(a.out, f'theo_doi_tap{N}_thu.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(['clip', 'file', 'câu', 'loại', 'người nói', 'cỡ cảnh', 'số từ', 'giây nguồn', 'đã tạo', 'đã nhận', 'đạt (nghe/xem)', 'ghi chú'])
        for it in items: w.writerow([it['n'], it['filename'], it['entry'], 'Thoại' if it['kind'] == 'PODCAST' else ('Dẫn chứng + giọng' if it.get('voiceover') else 'B-roll'), it['speaker_name'], it['shot'] or ('dẫn chứng' if it.get('voiceover') else 'B-roll'), it['words'], it['seconds'], '', '', 'NOT TESTED', f"Chú thích khi dựng: {it['caption']}" if it.get('caption') else ''])
        if a.all:
            w.writerow([]); w.writerow(['TƯ LIỆU CÓ THỂ CHÈN THÊM KHI DỰNG (không bắt buộc, không sinh prompt)' if a.voiceover else 'B-ROLL KHÔNG SINH PROMPT AI (quay/tìm thật hoặc đồ họa)', 'mã', 'câu', 'nhóm', 'loại nguồn', 'giây nguồn', 'ghi chú'])
            for l in d['lines']:
                for b in l.get('broll', []):
                    if b['shot_id'] not in a.broll and b['shot_id'] != (l.get('voiceover') or {}).get('shot_id' if a.voiceover else ''): w.writerow(['', b['shot_id'], l['e'], b['group'], '/'.join(b['classes']), b['source_sec'], b['subject']])
    print(f'Đã sinh {len(items)} prompt vào {a.out}')

if __name__ == '__main__':
    main()
