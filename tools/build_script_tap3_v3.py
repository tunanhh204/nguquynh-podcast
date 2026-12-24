"""Tập 3 V3: chuyển kịch bản anh Tuấn Anh sửa (TAP3/kich_ban_anh_tuan_anh_v3.txt, 41 lượt thoại) thành script JSON.

Lời thoại giữ NGUYÊN VĂN, trừ 3 chỗ trong FIX. Lượt dài hơn một clip 10 giây được tách ở cuối câu thành a/b/c; ghép lại phải trùng khít bản gốc.
    python3 tools/build_script_tap3_v3.py
    python3 tools/script_v2.py derive TAP3/script_tap3_v3.json
    python3 tools/prompt_v2.py TAP3/script_tap3_v3.json --all --voiceover --out TAP3/FULL
"""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = lambda p: os.path.join(ROOT, 'TAP3', p)
turns = [re.match(r'(\d+)\. (\S+): (.*)', x.strip()).groups() for x in open(T('kich_ban_anh_tuan_anh_v3.txt'), encoding='utf-8') if x.strip()]
# Ba chỗ sửa cho đúng nguồn báo (bản gốc của anh vẫn ở file .txt; muốn trả lại nguyên văn thì xóa dòng tương ứng)
FIX = {
 11: ('Ở Anh Sơn, các gia đình', 'Các gia đình'),                       # ép thuê: nguồn [3][10] viết về Đô Lương, không phải Anh Sơn
 12: ('Có người chuyên đi ép', 'Ở Đô Lương có người chuyên đi ép'),
 37: ('Bài báo có kể', 'Có bài báo kể'),                               # nguồn [8] là bài 2016, khác bài "gần đây" ở lượt 35
}
for k, (a, b) in FIX.items():
    n, spk, t = turns[k - 1]; assert int(n) == k and t.count(a) == 1, k
    turns[k - 1] = (n, spk, t.replace(a, b))
# số câu nằm trong từng clip của lượt thoại phải tách
SPLIT = {1: [1, 1], 2: [2, 2], 3: [1, 1], 7: [1, 2], 9: [1, 1], 10: [1, 1], 17: [2, 1], 18: [1, 1], 31: [1, 1], 34: [2, 1], 39: [2, 1], 40: [2, 1], 41: [1, 1, 2]}
HOI, PU, GT, KE, DC, SN, CD = 'tò mò', 'phản ứng', 'giải thích', 'kể chuyện', 'đồng cảm', 'suy ngẫm', 'chuyển chủ đề'
# mã: (cỡ cảnh, mục đích, từ nhấn, vì sao nói câu này, nguồn, nêu địa danh/người cụ thể, cử chỉ)
M = {
 '1a': ('wide', CD, ['quay trở lại'], 'Bách chào người xem quen, ấm áp', [], 0, 'gật nhẹ khi chào'),
 '1b': ('wide', CD, ['Bách', 'Lan'], 'Bách giới thiệu mình rồi quay sang Lan, vui thật', [], 0, 'quay sang Lan, mỉm cười'),
 '2a': ('wide', CD, ['ở tập trước', 'càng sánh'], 'Lan chào lại rồi nhắc điều đã biết ở Tập 2', [], 0, 'mỉm cười chào'),
 '2b': ('wide', HOI, ['thắc mắc', 'vừa tới'], 'Lan nêu điều còn thắc mắc từ cuối Tập 2', [], 0, 'hơi nghiêng đầu khi hỏi'),
 '3a': ('wide', CD, ['xứ Nghệ', 'canh lửa'], 'Bách nhận câu hỏi và rủ Lan đi tìm câu trả lời', [], 0, None),
 '3b': ('wide', CD, ['Nghề nấu mật và bí quyết xưa'], 'Bách giới thiệu tên tập', [], 0, None),
 '4': ('wide', HOI, ['mùa nào'], 'Lan muốn biết nên về Nghệ An lúc nào', [], 0, None),
 '5': ('wide', GT, ['giáp Tết', 'giữa tháng Chạp'], 'Bách kể lịch mùa mật', [2, 9, 10], 0, None),
 '6': ('wide', KE, ['cả trăm hộ'], 'Lan kể điều vừa đọc, còn ngạc nhiên', [3, 10], 1, None),
 '7a': ('close', KE, ['mấy chục năm'], 'Bách nói tiếp về tuổi nghề', [3], 1, None),
 '7b': ('close', KE, ['rất phổ biến', 'giữ nghề'], 'Bách đặt nghề vào bối cảnh miền Trung', [6, 7, 9], 0, None),
 '8': ('close', PU, ['mùi mật mía'], 'Lan tưởng tượng không khí làng ngày giáp Tết', [], 0, 'mắt sáng lên, hơi mỉm cười'),
 '9a': ('wide', DC, ['khá vất vả'], 'Bách kéo câu chuyện về công sức trước khi lên bếp', [1], 0, None),
 '9b': ('close', GT, ['rửa sạch', 'chuốt vỏ'], 'Bách kể các bước trước khi ép', [1], 0, None),
 '10a': ('wide', PU, ['cực nhất'], 'Lan thú nhận mình từng nghĩ sai', [], 0, None),
 '10b': ('close', KE, ['ép mía', 'vất vả nhất'], 'Lan kể điều bất ngờ đọc được', [1], 1, None),
 '11': ('wide', HOI, ['tự ép', 'thuê người ép'], 'Bách hỏi vì muốn nghe Lan kể tiếp', [], 0, None),
 '12': ('close', KE, ['ép mía thuê', 'từng nồi nước mía'], 'Lan kể chi tiết thú vị về nghề ép thuê', [3, 10], 1, None),
 '13': ('close', GT, ['bã vụn', 'nhiều lớp'], 'Bách giải thích vì sao phải lọc', [2, 8, 10], 0, None),
 '14': ('close', HOI, ['hôm sau'], 'Lan hỏi đúng điều người xem cũng thắc mắc', [], 0, None),
 '15': ('wide', GT, ['lên men', 'ngay ngày ấy'], 'Bách trả lời thẳng câu hỏi của Lan', [10], 0, None),
 '16': ('wide', HOI, ['bao lâu'], 'Lan hỏi tiếp về thời gian nấu', [], 0, None),
 '17a': ('close', GT, ['nhiều giờ', 'khó nói'], 'Bách trả lời thật, không đưa con số chung', [1, 3, 9, 10], 0, None),
 '17b': ('close', GT, ['một cách nấu', 'khác nhau'], 'Bách giải thích vì sao không có mốc chung', [1, 3, 8, 9, 10], 0, None),
 '18a': ('wide', KE, ['chưa chắc'], 'Lan nhắc lại điều Bách nói ở Tập 2', [], 0, None),
 '18b': ('close', HOI, ['dựa vào đâu', 'đạt độ'], 'Lan hỏi câu trung tâm của cả tập', [], 0, 'hơi nghiêng người về phía Bách'),
 '19': ('close', GT, ['màu mật', 'ngửi', 'đặc mịn'], 'Bách nói ra bí quyết: nhìn, xem độ sánh, ngửi', [2, 3, 8, 9], 0, None),
 '20': ('close', HOI, ['lửa to'], 'Lan suy luận rồi hỏi thử một cách làm nhanh', [], 0, None),
 '21': ('close', GT, ['rất dễ cháy', 'màu đen'], 'Bách cho Lan thấy vì sao không làm nhanh được', [1, 2, 4, 7], 0, None),
 '22': ('wide', HOI, ['lửa nhỏ'], 'Lan thử hướng ngược lại', [], 0, None),
 '23': ('close', GT, ['thêm lửa', 'cần bớt'], 'Bách nói về cái khó của việc canh lửa', [1, 2, 3], 0, None),
 '24': ('close', KE, ['đặc hơn', 'loãng hơn'], 'Lan góp thêm điều mình đọc được', [10], 0, None),
 '25': ('wide', GT, ['liên tục vớt bọt'], 'Bách đồng ý và mở sang việc vớt bọt', [1, 3], 0, 'gật nhẹ'),
 '26': ('close', HOI, ['dùng gì'], 'Lan tò mò về dụng cụ', [], 0, None),
 '27': ('wide', GT, ['vải màn', 'càng trong'], 'Bách tả chiếc vợt của người Đô Lương', [3, 10], 1, 'tay tả nhẹ chiếc vợt'),
 '28': ('close', HOI, ['vẫn còn bọt'], 'Lan thấy chỗ chưa hợp lý nên hỏi lại', [], 0, 'hơi nhíu mày thắc mắc'),
 '29': ('close', GT, ['tạp chất nhỏ', 'nổi lên'], 'Bách gỡ đúng chỗ Lan thắc mắc', [10], 0, None),
 '30': ('close', PU, ['thảo nào', 'rửa mía'], 'Lan vỡ lẽ, tự nối các chi tiết lại', [10], 0, 'gật gù'),
 '31a': ('wide', PU, ['sớm hơn'], 'Bách đẩy câu chuyện về trước cả khâu rửa mía', [], 0, None),
 '31b': ('close', KE, ['làng Găng', 'thật cẩn thận'], 'Bách kể lời dặn của bác thợ, giọng trân trọng', [2], 1, None),
 '32': ('wide', HOI, ['giống mía'], 'Lan hỏi tiếp về giống mía', [], 0, None),
 '33': ('close', GT, ['thân cứng', 'ít bị đổ'], 'Bách lấy ví dụ cụ thể', [3], 1, None),
 '34a': ('close', SN, ['ruộng mía'], 'Lan thích thú nhận ra câu chuyện quay về ruộng mía', [], 0, None),
 '34b': ('close', HOI, ['còn nhiều gia đình'], 'Lan hỏi về người giữ nghề hôm nay', [], 0, None),
 '35': ('wide', KE, ['Vẫn còn', 'nhiều hộ'], 'Bách báo tin vui: nghề vẫn còn', [7, 11], 1, None),
 '36': ('close', HOI, ['bạn nhỏ'], 'Lan quan tâm đến lớp trẻ ở làng nghề', [], 0, 'mỉm cười'),
 '37': ('wide', KE, ['Có đấy', 'nghỉ học'], 'Bách kể một hình ảnh dễ thương', [8], 1, None),
 '38': ('close', SN, ['truyền lại'], 'Lan nghĩ về cách nghề được trao tay', [], 0, None),
 '39a': ('wide', SN, ['đáng quý', 'cả một xóm'], 'Bách nói điều mình quý nhất', [3, 9], 0, None),
 '39b': ('close', KE, ['chiếc hũ sành nhỏ'], 'Bách nhớ lại chuyện Lan kể ở Tập 2', [], 0, 'mỉm cười, hơi nghiêng về phía Lan'),
 '40a': ('close', KE, ['góc bếp', 'kho cá'], 'Lan nhớ bà, giọng mềm lại', [], 0, None),
 '40b': ('close', SN, ['kiên nhẫn'], 'Lan nói điều mình thấm thía sau cả tập', [], 0, None),
 '41a': ('wide', HOI, ['những món ăn gì'], 'Bách mở câu hỏi dẫn sang Tập 4', [], 0, None),
 '41b': ('wide', CD, ['vào bếp', 'tập tiếp theo'], 'Bách mời khán giả sang Tập 4', [], 0, None),
 '41c': ('wide', CD, ['đăng ký kênh', 'hẹn gặp lại'], 'Bách cảm ơn và chào tạm biệt, thân tình', [], 0, 'gật chào khi nói hẹn gặp lại'),
}
# cảnh dẫn chứng đi kèm giọng nhân vật; không dùng cho câu nêu địa danh/người cụ thể
VO = {
 '5': 'One farmer harvests one ripe sugarcane stalk, low three-quarter back view, face hidden by a conical hat; both hands, the blade and the foot of the stalk stay clearly in frame. Action in this order: (1) bending low, the left hand grips the stalk at knee height; the right hand holds a short, heavy, razor-sharp cane knife with a straight broad blade, not a sickle. (2) ONE fast decisive chop, slightly slanted, right at the foot of the stalk just above the soil: the blade passes fully through, leaving a clean slanted cut and a very low stump; no second hit, no sawing, no bent or torn cane. (3) The farmer straightens and turns the cut stalk end for end: the left hand holds it by the bare lower part, and the leafy top now points down and forward, away from the body, on the knife side. Only then, with the left hand far from the cut, at least one arm length away, one clean downward chop removes the leafy top exactly where the hard purple joints turn into soft pale-green ones. (4) The bare purple stalk is laid on the pile of clean stalks; the green top drops aside. The blade always moves away from the hands and body.',
 '7b': 'Wide view over a ripe sugarcane field in soft morning light, tall cane leaves swaying in the breeze; the camera pans slowly along the rows.',
 '9b': 'Close-up of weathered hands scraping the skin of a freshly washed sugarcane stalk with a curved knife; thin peelings fall away, water drops glisten on the stalk, a stack of cane behind.',
 '13': 'Close-up of fresh pale-green cane juice poured through layers of white cloth stretched over a large pot; fibre and foam stay on the cloth, clearer juice drips below.',
 '15': 'Freshly pressed cane juice being poured from a bucket into a very wide cast-iron pan on a brick wood-fired stove, flames starting underneath, first wisps of steam.',
 '17b': 'Several wide cast-iron pans of cane juice simmering side by side on a long brick wood-fired stove, each at a different stage from pale to deep amber, thick steam drifting.',
 '19': 'Macro close-up of a wooden ladle lifted from thick cane syrup: the smooth golden-brown syrup clings to the ladle and falls in a slow, thick, glossy ribbon, faint steam.',
 '21': 'Close-up of the edge of a cast-iron pan of cane syrup over a fire that is too strong: the syrup at the rim burns black, bubbles violently, thin dark smoke rises.',
 '23': 'At the mouth of a brick wood-fired stove, the hands of a craftsman, face not visible, push in and pull back firewood to control the flames under a wide pan of simmering syrup.',
 '24': 'One craftsman beside one wide cast-iron pan of cane syrup on a brick wood-fired stove, seen from the side, face out of frame. The camera starts on the stove mouth, where a low steady wood fire glows under the pan, then tilts up slowly to the syrup. There, ONE right hand holding ONE long-handled wooden ladle dips into the amber syrup, lifts it once, and tilts it so the syrup runs back into the pan in a single smooth glossy ribbon, checking how thick it has become. Only one hand, one arm and one ladle in the whole shot; no second ladle, no hand entering from the other side. Gentle small bubbles, light steam.',
 '29': 'Close-up of cane juice coming to a boil in a wide pan: bubbles rise and dark thick foam with tiny plant residue gathers on the surface, steam drifting.',
 '34a': 'Close-up gliding slowly up a ripe sugarcane stalk in the field: firm purple joints with natural white powdery bloom, then sunlit leaves and rows of cane behind.',
 '38': 'Beside a wide steaming pan of cane syrup, an elderly pair of hands gently guides a younger pair of hands holding a long wooden ladle, stirring slowly together; no faces visible.',
 '40a': 'A small old brown earthenware jar of cane syrup in the corner of a rustic Vietnamese countryside kitchen; elderly hands, face not visible, scoop a little dark syrup toward a clay pot of braised fish on a wood fire.',
}
# prompt "Tạo ảnh động" khi cảnh dẫn chứng có ảnh khung đầu riêng (extension v2.21+; ảnh ở TAP3/refs/<shot_id>.png)
VO_ANH = {
 '5': """The attached image is the exact first frame. One continuous shot, locked camera, no cut. Same farmer, clothes, knife, light and field throughout. Everything stays sharp.

ONLY THREE ACTIONS, in this order:
0 to 2 s: CUT THE ROOT END. One fast, strong, slightly slanted chop at the foot of the sugarcane stalk, close to the soil. The stalk comes free in one hit.
2 to 6 s: FLIP THE STALK. He lifts the stalk and turns it upside down, 180 degrees, in one smooth movement. The cut root end is now up in his left hand. The leafy top now points down toward the ground, far from his hand. The knife waits still at his right side.
6 to 8 s: CUT THE LEAFY TOP. One fast, strong downward chop near the lower end removes the leafy top, where the hard purple cane turns pale green. The leafy top drops to the ground.
8 to 10 s: he holds the clean purple stalk and stays still.

The stalk stays one solid, straight, rigid cane with the same length and thickness while it turns. The left hand holds only the root end and is always far from the blade. One person, two hands, one knife, one stalk. His face stays hidden by the hat and he does not speak.""",
}
NUM = {'6': [dict(value='cả trăm hộ', sources=[3, 10])], '39a': [dict(value='mấy chục năm', sources=[3, 9])],
       '7a': [dict(value='mấy chục năm', sources=[3], exception_requested=True)]}
lines = []
for n, spk, text in turns:
    n = int(n); ss = re.split(r'(?<=[.!?])\s+', text); cut = SPLIT.get(n, [len(ss)]); assert sum(cut) == len(ss), (n, len(ss))
    parts = []; k = 0
    for c in cut: parts.append(' '.join(ss[k:k + c])); k += c
    assert ' '.join(parts) == text, n                                   # nguyên văn
    for j, t in enumerate(parts):
        e = f"{n}{'abc'[j]}" if len(parts) > 1 else str(n)
        shot, pur, st, why, src, named, ges = M.pop(e)
        l = dict(e=e, turn=n, part=[j + 1, len(parts)], spk='A' if spk == 'Bách' else 'B', spk_name=spk, shot=shot, gaze='partner', purpose=pur, text=t, stress=st, why=why + '.',
                 claim=bool(src), src=src, numbers=NUM.get(e, []), named=bool(named), pace='vừa', gesture=ges, caption=None, conditional=False, broll=[], cover=0,
                 listener='nghe chăm chú, thỉnh thoảng gật nhẹ, khóe môi hơi cười, miệng KHÉP')
        if e in VO: assert not named, e; l['voiceover'] = dict(shot_id='V' + e, subject_en=VO[e])
        if e in VO_ANH: l['voiceover']['image_en'] = VO_ANH[e]
        lines.append(l)
assert not M, M
lines[-1]['outro'] = True
lines[-1]['proven_clip'] = 'Tập 2 clip 40: đúng câu này, 33 từ, tạo được trong 9 giây'
old = json.load(open(T('script_tap3_v2_1_CHOT.json'), encoding='utf-8'))
d = dict(episode=3, version='V3-KICH-BAN-ANH-SUA', status='Kịch bản anh Tuấn Anh sửa 23/12/2026, giữ nguyên văn 41 lượt thoại, trừ 3 chỗ sửa theo nguồn (lượt 11, 12, 37)', title=old['title'], next_episode=4, summary=old['summary'],
         user_verbatim=True, principles=dict(old['principles'], wps_estimate=3.4, note='3,4 từ/giây: nhịp clip Tập 2 (31–35 từ trong 9–10 giây); chỉ để ước tính.'),
         sources=old['sources'], verification=old['verification'], lines=lines)
json.dump(d, open(T('script_tap3_v3.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(turns), 'lượt thoại →', len(lines), 'clip,', len(VO), 'cảnh dẫn chứng')
