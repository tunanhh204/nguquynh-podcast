"""Sinh prompt Google Vids theo Google Vids Prompt Standard V2 cho MỘT SỐ câu được chọn (prompt thử nghiệm).

    python3 tools/prompt_v2.py TAP3/script_tap3_v2_1_CHOT.json --lines 4.1 4.2 4.3 4.4 --broll C02 C03 C04 --out TAP3/THU_4_1_4_4

Chỉ sinh khi `script_v2.py check` không còn lỗi. Giữ schema của extension (n, scene_id, shot_id, kind, text, spoken, words, seconds, prompt, ...);
dữ liệu diễn xuất (từ nhấn, ngắt nghỉ, ngữ cảnh) nằm TRONG prompt và trong khóa `performance` (extension bỏ qua khóa lạ).
KHÔNG ép tốc độ nói, KHÔNG yêu cầu "xong trong N giây": `seconds` chỉ là độ dài clip nguồn (lời nói ước tính + đệm kỹ thuật).
"""
import argparse, base64, csv, io, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import script_v2 as S2
import build_episode as BE

CFG = BE.CFG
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
    return dict(wide=BE.img(CFG['refs']['wide'], 'toan_canh.png'), closeA=BE.img(CFG['refs']['A'], 'bach_can_canh.png'), closeB=BE.img(CFG['refs']['B'], 'lan_can_canh.png'))

def perf_block(l):
    pur = PURPOSE[l['purpose']]
    st = ', '.join(f'“{s}”' for s in l['stress'])
    def clean(a):
        i = l['text'].find(a)
        return a.split(' ', 1)[1] if i > 0 and l['text'][i - 1] != ' ' and ' ' in a else a
    pz = '; '.join(f"after “{clean(p['after'])}” a natural beat of roughly {p['sec']} s" for p in l['pauses']) or 'no special pauses'
    g = f" Optional body language, only if it comes naturally: {l['gesture']}." if l.get('gesture') else ' No required gesture; stillness is fine.'
    expr = ("EXPRESSION: a living face, not a recital. Natural micro-expressions that follow the meaning (brows, eyes, small smile or frown), small head movements and nods, "
            "natural blinks, shoulders and torso shifting slightly, voice rising and falling with the emotion, softer on asides, a little warmer on key words. Never a flat, monotone, news-reading delivery, never a frozen face or stiff posture.")
    return (f"NATURAL CONVERSATION & EMOTIONAL DELIVERY: this is a real conversation between two colleagues, NOT a recital.\n"
            f"- Communicative purpose: {pur}.\n- Why this line is said: {l['why']}\n"
            f"- Stressed words (lightly, not shouted): {st}.\n- Beats (guides, not a stopwatch; breathe and let them happen naturally): {pz}.\n"
            f"- Pace: {l['pace']}. Speak at whatever speed feels natural for the emotion. Do NOT rush to fit the clip length; the clip is long enough.{g}\n"
            f"- {expr}\n- Start speaking within about half a second of the clip opening and let the voice land naturally at the end; no cut-off, no artificial silence padding.")

def ctx_block(l):
    c = l['context']
    return ("CONVERSATION CONTEXT (for acting only. NEVER speak, show or caption these two lines):\n"
            f"  before: {c['before']}\n  after: {c['after']}")

def lock_blocks(l, sp, other):
    return (f"SCRIPT LOCK: dialogue verbatim from script entry {l['e']}. Speak exactly once, in full, no paraphrase, no omitted, added, repeated or reordered word.\nVERBATIM LINE:\n“{l['text']}”")

def voice(sp):
    return (f"AUDIO / VOICE: exactly ONE adult Vietnamese {sp['gender']} voice ({sp['name']}), natural Northern Vietnamese accent, spontaneous and warm, like talking to a friend, "
            "NOT a news-anchor or narration tone. Quiet studio room tone only. No music, no echo, no other voice, no background speech.")

def listener_line(l, other):
    r = l.get('listener') or 'quiet attentive face, eyes on the speaker'
    return (f"{other['name']} is the LISTENER: lips stay naturally closed and still for the ENTIRE clip including the last second, no mouthing along, no open-mouth laugh; "
            f"{r}.")

def podcast(l):
    sp = CFG['speakers'][l['spk']]; other = CFG['speakers']['B' if l['spk'] == 'A' else 'A']; V = CFG['video']
    cam = l.get('gaze') == 'camera'
    neg = CFG['negative_podcast_cam'] if cam else CFG['negative_podcast']
    out = (f"OUTPUT CONTRACT: ONE continuous take, landscape 16:9, {V['width']}×{V['height']}, {V['fps']} fps, full-bleed, no cut, no title, no subtitle.\n\n")
    if l['shot'] == 'wide':
        out += ("REFERENCE LOCK: use toan_canh.png as the only framing reference: same static eye-level two-shot, same distance and angle.\n"
                f"STUDIO / WARDROBE LOCK: {CFG['studio']}\nLEFT: {CFG['speakers']['A']['identity']}\nRIGHT: {CFG['speakers']['B']['identity']}\n"
                f"SPEAKER LOCK: {sp['name']} is the ONLY person who speaks. {listener_line(l, other)} Accurate Vietnamese lip-sync on {sp['name']}'s mouth only.\n"
                f"EYE LINE: {sp['name']} looks at {other['name']}, with brief natural glances down at sentence breaks; {other['name']} looks at {sp['name']}. Nobody looks into the lens.\n")
    else:
        side = 'right' if sp['seat'] == 'left' else 'left'
        out += (f"REFERENCE LOCK / IDENTITY LOCK (highest priority): the only visible person and only speaker is {sp['identity']} Use {sp['ref']} as the sole identity and framing reference. Never exchange identities, faces, hairstyles, seats or clothing.\n"
                f"STUDIO / WARDROBE LOCK: tight close-up, head and shoulders, matching {sp['ref']}, seated at the glossy white table with only {sp['name']}'s own black desktop microphone. {CFG['studio']} The other host is completely absent from every frame, including reflections.\n"
                f"SPEAKER LOCK: {sp['name']} is the only speaker; accurate Vietnamese lip-sync. (The off-screen listener {other['name']} keeps lips closed, so there is no second voice.)\n"
                + (f"EYE LINE: for this line ONLY, {sp['name']} speaks warmly to the camera lens, as to one viewer; relaxed, soft blinks, no stare.\n" if cam else
                   f"EYE LINE: {sp['name']}'s eyes are on {other['name']} just off-camera to the {side} of the lens, face turned about 15 to 20 degrees toward the {side}; brief glances down are fine. NEVER into the lens.\n"))
    cam_txt = ("CAMERA: natural documentary two-shot at eye level on a stable tripod, with a barely perceptible slow drift; the hosts sit relaxed at a slight angle toward each other, not stiffly facing the lens; no shake, no pan, no reframing."
               if l['shot'] == 'wide' else
               "CAMERA: intimate but natural interview-style close-up at eye level, slightly off-axis 3/4 angle (as filmed from beside the partner's seat), shallow depth of field, soft background, a barely perceptible slow push-in of a few percent; shoulders turned a little, not a passport-style front-on pose; no shake or reframing.")
    out += (cam_txt + "\n"
            "OPENING: the clip starts with the speaker already seated in conversation posture, relaxed, not turning toward the lens.\n\n"
            + lock_blocks(l, sp, other) + "\n\n" + ctx_block(l) + "\n\n" + perf_block(l) + "\n\n" + voice(sp) + "\n\n" + neg)
    return out

def broll(b, l):
    V = CFG['video']
    ai = 'AI_RECONSTRUCTION' in b['classes'] and not any(c in b['classes'] for c in ('REAL', 'LICENSED'))
    return (f"CREATE ONE PHOTOREALISTIC B-ROLL CLIP. Landscape 16:9, {V['width']}×{V['height']}, {V['fps']} fps, full-bleed, ONE continuous shot with no cuts, about {max(4, math.ceil(b['source_sec']))} seconds.\n\n"
            f"VISUAL SUBJECT (must match the spoken moment “{b['trigger']}”):\n{b.get('subject_en', b['subject'])}\n"
            f"CAMERA: one slow, restrained move ({MOVE.get(b.get('move'), 'gentle push-in')}); natural real-world motion in the scene. Not a still image.\n"
            "AUDIO: quiet natural ambient sound only. Nobody speaks.\n"
            "ILLUSTRATIVE RECONSTRUCTION: generic scene, not a specific real place, workshop, artisan or person; no recognizable face; no readable text.\n\n"
            f"{CFG['negative_broll']}")

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('script'); ap.add_argument('--lines', nargs='+'); ap.add_argument('--all', action='store_true', help='cả tập: mọi câu + mọi B-roll cho phép AI_RECONSTRUCTION; B-roll chỉ REAL/GRAPHIC ghi ở CSV, không sinh prompt')
    ap.add_argument('--broll', nargs='*', default=[]); ap.add_argument('--out', required=True); a = ap.parse_args()
    d = json.load(open(a.script, encoding='utf-8'))
    E, W = S2.check(d, verbose=False)
    if E: sys.exit('Dừng: script_v2.py check còn lỗi.')
    os.makedirs(a.out, exist_ok=True)
    if a.all:
        a.lines = [l['e'] for l in d['lines']]
        a.broll = [b['shot_id'] for l in d['lines'] for b in l.get('broll', []) if 'AI_RECONSTRUCTION' in b['classes']]
    elif not a.lines: sys.exit('Cần --lines hoặc --all')
    L = {l['e']: l for l in d['lines']}; items = []; n = 0; N = d['episode']
    for e in a.lines:
        l = L[e]; sp = CFG['speakers'][l['spk']]; n += 1
        assert l.get('gaze') != 'camera' or l.get('outro'), 'camera chỉ ở outro'
        items.append(dict(n=n, scene_id=f'T{N}_SCENE_{n:02d}', shot_id=f't{N}_{e}', entry=e, kind='PODCAST', shot=l['shot'], speaker=l['spk'], speaker_name=sp['name'],
                          speaker_gender=sp['gender'], text=l['text'], spoken=l['text'], words=l['words'], seconds=min(10, math.ceil(l['source_clip_sec'])),
                          claim=bool(l.get('claim')), src=l.get('src', []), hook=bool(l.get('hook')), outro=bool(l.get('outro')), gaze=l.get('gaze', 'partner'),
                          performance=dict(purpose=l['purpose'], stress=l['stress'], pauses=l['pauses'], speech_sec_est=l['speech_sec'], source_clip_sec=l['source_clip_sec'], context=l['context']),
                          filename=f'line_{n:03d}.mp4', prompt=podcast(l)))
        for k, b in enumerate(l.get('broll', []), 1):
            if b['shot_id'] not in a.broll: continue
            n += 1
            items.append(dict(n=n, scene_id=f'T{N}_SCENE_{n:02d}', shot_id=f't{N}_{e}-B{k}', entry=f'{e}-B{k}', kind='EVIDENCE', shot='', speaker='', speaker_name='',
                              text=(t_ := f"(B-roll {b['shot_id']}, không lời) chèn từ cụm “{b['trigger']}” của câu {e}"), spoken='', words=len([w for w in t_.split() if any(c.isalnum() for c in w)]), seconds=min(10, max(4, math.ceil(b['source_sec']))),
                              trigger_phrase=b['trigger'], parent_entry=e, evidence_subject=b.get('subject_en', b['subject']), src=l.get('src', []), view=b.get('view', ''), broll_k=k,
                              rights_class=b['classes'], caption=('Hình ảnh minh họa' if 'AI_RECONSTRUCTION' in b['classes'] and not any(c in b['classes'] for c in ('REAL','LICENSED')) else b.get('caption', '')), real_first=True, sourcing=b.get('sourcing', ''), filename=f'line_{n:03d}.mp4', prompt=broll(b, l)))
    meta = dict(schema_version='1.0', title=f"Ngư Quỳnh Foods – Tập {N} – {'FULL' if a.all else 'PROMPT THỬ NGHIỆM ' + '/'.join(a.lines)}", project_title=(f"Ngư Quỳnh Foods – Tập {N}: {d['title']}" if a.all else f"Ngư Quỳnh Foods – Tập {N}: THỬ cụm {a.lines[0]}–{a.lines[-1]}"),
                episode=N, episode_title=d['title'], next_episode=None, note=(f"Prompt cả tập Standard V2 từ {os.path.basename(a.script)} ({d['version']}). Màn kết 10 s riêng và logo/nhạc series làm ở hậu kỳ, không phải clip Vids." if a.all else f"Prompt thử nghiệm Standard V2 từ {os.path.basename(a.script)} ({d['version']}). KHÔNG sản xuất cả tập."),
                speaker_map={k: v['identity'] for k, v in CFG['speakers'].items()}, images=imgs(), items=items)
    json.dump(meta, open(os.path.join(a.out, f'prompts_tap{N}_thu.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    with open(os.path.join(a.out, f'prompts_tap{N}_thu.md'), 'w', encoding='utf-8') as f:
        f.write(f"# Prompt thử nghiệm Tập {N}: {', '.join(a.lines)}\n\nPhiên bản kịch bản: {d['version']}. Mỗi clip chờ anh bấm “Dùng”.\n\n")
        for it in items: f.write(f"## Clip {it['n']} · {it['entry']} · {it['kind']} · {it['seconds']} s\n\n```\n{it['prompt']}\n```\n\n")
    with open(os.path.join(a.out, f'theo_doi_tap{N}_thu.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(['clip', 'file', 'câu', 'loại', 'người nói', 'cỡ cảnh', 'số từ', 'giây nguồn', 'đã tạo', 'đã nhận', 'đạt (nghe/xem)', 'ghi chú'])
        for it in items: w.writerow([it['n'], it['filename'], it['entry'], 'Thoại' if it['kind'] == 'PODCAST' else 'B-roll', it['speaker_name'], it['shot'] or 'B-roll', it['words'], it['seconds'], '', '', 'NOT TESTED', ''])
        if a.all:
            w.writerow([]); w.writerow(['B-ROLL KHÔNG SINH PROMPT AI (quay/tìm thật hoặc đồ họa)', 'mã', 'câu', 'nhóm', 'loại nguồn', 'giây nguồn', 'ghi chú'])
            for l in d['lines']:
                for b in l.get('broll', []):
                    if b['shot_id'] not in a.broll: w.writerow(['', b['shot_id'], l['e'], b['group'], '/'.join(b['classes']), b['source_sec'], b['subject']])
    print(f'Đã sinh {len(items)} prompt vào {a.out}')

if __name__ == '__main__':
    main()
