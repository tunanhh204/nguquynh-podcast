"""Chỉnh phân cảnh Tập 3 theo phản hồi 23/12/2026: V2.1-CHOT -> V2.2.
Cỡ cảnh xen kẽ toàn/cận (mở đầu cỡ toàn), bỏ nhìn ống kính, thêm cử chỉ/phản ứng người nghe, thêm B-roll ruộng mía/thân mía/thu hoạch."""
import json, subprocess, sys, copy
src, out = sys.argv[1], sys.argv[2]
d = json.load(open(src, encoding='utf-8')); L = {l['e']: l for l in d['lines']}

# --- Mở đầu nối liền từ Tập 2 (kết Tập 2: Lan hỏi "người thợ dựa vào đâu để biết một mẻ mật đã đạt độ?", Bách hẹn "Nghề nấu mật và bí quyết xưa")
import copy as _c
base = _c.deepcopy(L['1.3'])
def mk(e, spk, text, stress, why, purpose, gesture=None, hook=False, note=''):
    l = _c.deepcopy(base); l.update(e=e, spk=spk, spk_name='Bách' if spk == 'A' else 'Lan', text=text, stress=stress, why=why, purpose=purpose, gesture=gesture,
                                    hook=hook, note=note, broll=[], cover=0, claim=False, src=[], named=False, caption=None, pace='vừa', v2_id=e)
    l.pop('pause_after', None)
    if not hook: l.pop('hook', None)
    return l
INTRO = [
 mk('0.1', 'A', 'Chào cả nhà, lại là Bách đây ạ.', ['Bách'], 'Bách chào người xem quen, thân mật như gặp lại người nhà.', 'chuyển chủ đề', 'mỉm cười, gật nhẹ khi nói tên mình', True, 'Chỉ giới thiệu bản thân. Toàn cảnh, không B-roll.'),
 mk('1.1', 'B', 'Còn em là Lan. Cả nhà mình dạo này khỏe không ạ?', ['Lan', 'khỏe không'], 'Lan giới thiệu mình rồi hỏi thăm người xem, vui và gần gũi.', 'chuyển chủ đề', 'mỉm cười, gật nhẹ khi nói tên mình', note='Chỉ giới thiệu bản thân, chưa nói chủ đề.'),
 mk('1.2', 'A', 'Ở tập trước, chúng ta đã xem nấu nước mía thành mật rồi, em nhớ không?', ['tập trước', 'nhớ không'], 'Bách quay sang gợi lại Tập 2 với Lan, hỏi thật chứ không đọc tóm tắt.', 'tò mò', note='Nhắc Tập 2 bằng câu hỏi (không số liệu).'),
 mk('1.3', 'B', 'Nhớ chứ anh. Nhưng em vẫn thắc mắc, sao người thợ biết lúc nào thì mật được?', ['Nhớ chứ', 'lúc nào'], 'Lan đáp ngay rồi nói điều còn thắc mắc từ cuối Tập 2.', 'phản ứng', 'gật nhanh, rồi hơi nghiêng đầu khi hỏi', note='Nối sang điều bỏ ngỏ cuối Tập 2.'),
 mk('1.4', 'A', 'Anh để dành đúng câu đấy cho hôm nay. Mình cùng nói chuyện nghề nấu mật xứ Nghệ nhé.', ['đúng câu đấy', 'nghề nấu mật'], 'Bách úp mở một chút rồi rủ Lan vào chủ đề, nhẹ nhàng.', 'chuyển chủ đề', note='Đến đây mới vào chủ đề; toàn cảnh, chưa chen dẫn chứng.'),
 mk('1.5', 'B', 'Vâng, em hóng từ tập trước tới giờ đấy.', ['hóng'], 'Lan hào hứng thật, đùa nhẹ với Bách.', 'phản ứng', 'cười nhẹ', note='Câu đáp ngắn, khép phần mở đầu.'),
]
d['lines'] = INTRO + [l for l in d['lines'] if l['e'] not in ('0.1', '1.1', '1.2', '1.3', '1.4')]
for l in d['lines']: pass
L = {l['e']: l for l in d['lines']}
L['2.1']['broll'] = [b for b in L['2.1']['broll'] if b['shot_id'] == 'A01']
W = set('0.1 1.1 1.2 1.3 1.4 1.5 2.1 2.2 2.3 2.4 2.5 2.6 3.3 3.8 4.1 4.4 4.10 5.7 5.8 6.1'.split())
for e, l in L.items(): l['shot'] = 'wide' if e in W else 'close'
L['6.1']['gaze'] = 'partner'; L['6.1']['gesture'] = 'mỉm cười, vẫy nhẹ tay chào người nghe khi nói "Hẹn gặp lại"' if False else 'mỉm cười, gật nhẹ khi chào kết'
L['6.1']['listener'] = 'mỉm cười, gật đầu nhẹ, miệng vẫn khép'
G = {

 '2.2': 'tay kể nhẹ khi nhắc cả trăm hộ', '2.3': 'ngả người ra sau, gật gù', '2.4': 'nghiêng đầu cười, gật',
 '3.2': 'hơi nhăn mặt thương cảm khi nói khâu cực nhọc', '3.3': 'gật chậm, thở nhẹ', '3.6': 'giơ một ngón tay khi nói "trong ngày"',
 '4.2': 'nhìn lên suy nghĩ rồi nhìn Bách', '4.4': 'chạm nhẹ vào mũi, cười', '4.9': 'nhướn mày như vừa nhớ ra',
 '5.2': 'mỉm cười nhẹ, gật', '5.8': 'đặt tay lên ngực rất nhẹ, nhìn xa nghĩ ngợi'}
for e, g in G.items(): L[e]['gesture'] = g
LS = {'listener': 'nghe chăm chú, gật đầu nhẹ một lần, khóe môi hơi cười, miệng KHÉP'}
for e, l in L.items():
    if not l.get('listener'): l['listener'] = LS['listener'] if l['purpose'] in ('kể chuyện', 'đồng cảm', 'tò mò', 'giải thích') else 'quay nhẹ nhìn người nói, khóe môi hơi cười, miệng KHÉP'
AI = 'Chỉ dùng khi không có REAL/LICENSED phù hợp; phải có chú thích \'Hình ảnh minh họa\'; không dùng gương mặt người.'
def nb(sid, trig, view, move, subj, used, src_sec, motif):
    return dict(shot_id=sid, group='A', trigger=trig, view=view, move=move, subject=subj, classes=['REAL', 'LICENSED', 'AI_RECONSTRUCTION'], w=1, motif=motif,
        sourcing='REAL ruộng mía; stock/AI chỉ minh họa chung, không địa danh', status='CHƯA TÌM', rights='Chưa xác định', priority='REAL > LICENSED > AI_RECONSTRUCTION', ai_note=AI, used_sec=used, source_sec=src_sec)
ADD = {'2.3': nb('A10', 'chắc lâu đời lắm', 'wide', 'tĩnh', 'Ruộng mía bát ngát buổi sớm, sương mỏng, hàng mía thẳng tắp', 3.0, 4.5, 'hàng mía'),
       '4.13': nb('A12', 'Mía tốt', 'action', 'máy cầm tay', 'Người nông dân chặt gốc mía, từng cây ngả xuống ruộng (không thấy mặt)', 2.2, 3.8, 'thu hoạch'),
       '5.4': nb('A13', 'những việc nhỏ', 'closeup', 'tĩnh', 'Bó mía vừa thu hoạch xếp cạnh ruộng, tay người buộc dây rơm (không thấy mặt)', 2.3, 3.8, 'thu hoạch')}
for e, b in ADD.items():
    L[e]['broll'].append(b); L[e]['cover'] = 0.6 if not L[e].get('cover') else max(L[e]['cover'], 0.6)
# --- Lời thoại viết lại theo giọng nói chuyện (23/12/2026). Thông tin và nguồn giữ nguyên. e: (lời, từ nhấn, {mã B-roll: cụm kích hoạt mới})
TALK = {
 '2.1': ('Em biết không, ngày trước mật mía phổ biến khắp miền Trung đấy. Nghệ An giờ vẫn còn nơi giữ nghề.', ['khắp miền Trung', 'giữ nghề'], {}),
 '2.2': ('Em có đọc báo, thấy bảo ở Giang Sơn Đông, Đô Lương, có lúc cả trăm hộ cùng nấu mật.', ['cả trăm hộ', 'Giang Sơn Đông'], {}),
 '2.3': ('Nhiều thế cơ à? Chắc nghề này lâu đời lắm.', ['Nhiều thế', 'lâu đời'], {'A10': 'nghề này lâu đời'}),
 '2.4': ('Cũng phải mấy chục năm rồi anh ạ.', ['mấy chục năm'], {}),
 '2.5': ('Mà họ nấu theo mùa. Tầm tháng mười một âm lịch vào vụ, rộ nhất là giữa tháng chạp, sát Tết.', ['theo mùa', 'giữa tháng chạp'], {}),
 '2.6': ('Thế là Tết đến nơi vẫn còn bận.', ['Tết đến nơi', 'bận'], {}),
 '3.1': ('Mía chặt về đâu đã ép ngay được. Phải rửa sạch, chuốt vỏ xong mới đem ép.', ['rửa sạch', 'chuốt vỏ'], {}),
 '3.2': ('Em đọc một bài về Anh Sơn, họ bảo ép mía mới là khâu cực nhất đấy anh.', ['cực nhất'], {}),
 '3.3': ('Ừ, nghe thôi đã thấy nặng nhọc.', ['nặng nhọc'], {}),
 '3.4': ('Có người còn chuyên đi ép mía thuê cho cả xóm, tính tiền theo từng nồi nước mía.', ['ép mía thuê', 'từng nồi'], {}),
 '3.5': ('Hay nhỉ. Ép xong lại phải lọc kỹ nữa, có nơi lọc qua nhiều lớp rồi mới nấu.', ['lọc kỹ', 'nhiều lớp'], {'B08': 'nhiều lớp'}),
 '3.6': ('Mà phải nấu ngay trong ngày anh ạ, chứ để sang hôm sau là nước mía lên men mất.', ['ngay trong ngày', 'lên men'], {}),
 '3.7': ('Còn nấu bao lâu thì chịu, mỗi nơi một kiểu, chẳng có mốc chung nào cả.', ['mỗi nơi một kiểu', 'chẳng có mốc chung'], {}),
 '3.8': ('Vâng, mỗi mẻ lại một khác.', ['một khác'], {}),
 '4.1': ('Quay lại câu em hỏi lúc nãy nhé. Theo em, người thợ nhìn vào đâu mà biết mật tới độ?', ['nhìn vào đâu', 'tới độ'], {}),
 '4.2': ('Em đoán là canh giờ. Nhưng anh vừa bảo mỗi nơi một kiểu, thế chắc không phải rồi.', ['canh giờ', 'không phải'], {}),
 '4.3': ('Ừ, họ nhìn màu, nhìn độ sánh. Mật được là phải đặc mịn, nâu vàng, mà còn thơm nữa.', ['màu', 'độ sánh', 'thơm'], {}),
 '4.4': ('Thế là dùng mắt, dùng cả mũi nữa.', ['mắt', 'mũi'], {}),
 '4.5': ('Lửa mà to quá là mật cháy, đen, hết thơm luôn.', ['cháy', 'hết thơm'], {}),
 '4.6': ('Còn lửa nhỏ thì nấu mãi không xong. Thế nên cứ phải canh lửa suốt.', ['nấu mãi', 'canh lửa suốt'], {}),
 '4.7': ('Có nơi người ta còn chỉnh lửa để mật đặc hay loãng theo ý mình nữa anh ạ.', ['chỉnh lửa', 'đặc hay loãng'], {}),
 '4.8': ('Vớt bọt thì tập trước mình nói rồi. Nhưng ở Đô Lương, họ vớt bằng vợt lưới vải màn, hay lắm.', ['lưới vải màn', 'Đô Lương'], {}),
 '4.9': ('Em đọc thấy mía bẩn là nhiều bọt.', ['bẩn', 'nhiều bọt'], {'C12': 'nhiều bọt'}),
 '4.10': ('Đấy, toàn nhờ mắt với nhờ tay cả.', ['nhờ mắt', 'nhờ tay'], {}),
 '4.11': ('Báo kể có bác thợ làng Găng, làm nghề lâu năm mà vẫn dặn phải cẩn thận từ lúc chọn giống đến lúc nấu.', ['lâu năm', 'chọn giống'], {}),
 '4.12': ('Như ở Giang Sơn Đông, họ chọn giống mía cây cứng, ít đổ, lại nhiều nước ngọt.', ['cây cứng', 'nhiều nước ngọt'], {}),
 '4.13': ('Mía tốt, lửa đều, tay quen. Nghe thì dễ, mà chắc phải làm mãi mới được anh nhỉ.', ['lửa đều', 'làm mãi mới được'], {}),
 '5.1': ('Mừng là nghề vẫn còn. Báo mới đây có nói, ở xã Nghĩa Hưng vẫn nhiều hộ nấu mật, làm đường phên.', ['vẫn còn', 'nhiều hộ'], {}),
 '5.2': ('Vậy là vẫn có người theo nghề.', ['vẫn có người'], {}),
 '5.3': ('Báo còn kể có em học sinh, cứ nghỉ học là ở nhà phụ nấu mật.', ['học sinh', 'phụ nấu mật'], {'D07': 'phụ nấu mật'}),
 '5.4': ('Giữ nghề từ những việc nhỏ anh nhỉ.', ['việc nhỏ'], {}),
 '5.7': ('Nói thật, anh quý nhất là chuyện cả một xóm cùng giữ nghề mấy chục năm trời.', ['quý nhất', 'cả một xóm'], {}),
 '5.8': ('Em thì phục sự kiên nhẫn. Cứ từ từ, không để cháy, mới có được mẻ mật đẹp.', ['sự kiên nhẫn', 'không để cháy'], {}),
 '5.9': ('Nghề còn là nhờ những đôi tay ấy.', ['những đôi tay'], {}),
 '6.1': ('Tập sau, mình vào bếp xem người Việt dùng mật mía nấu món gì nhé. Hẹn gặp lại cả nhà!', ['vào bếp', 'hẹn gặp lại'], {}),
}
for e, (t, st, tr) in TALK.items():
    L[e]['text'] = t; L[e]['stress'] = st
    for b in L[e]['broll']:
        if b['shot_id'] in tr: b['trigger'] = tr[b['shot_id']]
# --- Cảnh dẫn chứng đi kèm giọng nhân vật (một câu = một cảnh, như Tập 2). Không dùng cho câu nêu địa danh/người cụ thể.
VO = {
 '2.1': ('A01', 'Wide view over a ripe sugarcane field in soft morning light, tall cane leaves swaying in the breeze; the camera pans slowly along the rows.'),
 '2.5': ('A03', 'Harvest in a sugarcane field: a farmer seen from behind, face not visible, cuts ripe purple-green cane stalks at the base with a machete; stalks tip over one by one onto a growing pile.'),
 '3.1': ('B03', 'Close-up of weathered hands scraping the skin of a freshly washed sugarcane stalk with a curved knife; thin peelings fall away, water drops glisten on the stalk, a stack of cane behind.'),
 '3.5': ('B07', 'Close-up of fresh pale-green cane juice poured through layers of white cloth stretched over a large pot; foam and fibre stay on the cloth, clearer juice drips below.'),
 '3.6': ('B14', 'Freshly pressed cane juice being poured from a bucket into a very wide cast-iron pan on a brick wood-fired stove, flames starting underneath, first wisps of steam.'),
 '4.3': ('C03', 'Macro close-up of a wooden ladle lifted from thick cane syrup: the smooth golden-brown syrup clings to the ladle and falls in a slow, thick, glossy ribbon, faint steam.'),
 '4.5': ('C05', 'Close-up of the edge of a cast-iron pan of cane syrup over a fire that is too strong: the syrup at the rim burns black, bubbles violently, thin dark smoke rises.'),
 '4.6': ('C06', 'At the mouth of a brick wood-fired stove, the hands of a craftsman, face not visible, push in and pull back firewood to control the flames under a wide pan of simmering syrup.'),
 '4.9': ('C12', 'Close-up of dark thick foam rising on the surface of boiling cane juice in a wide pan, bits of plant residue gathering in the foam, steam drifting.'),
 '4.13': ('A02', 'Close-up tilting slowly down a ripe sugarcane stalk in the field: firm purple joints, natural white powdery bloom on the skin, sunlight between the leaves.'),
 '5.4': ('A13', 'Close-up of hands, face not visible, tying a bundle of freshly cut sugarcane with straw at the edge of a field, late afternoon light.'),
 '5.9': ('D04', 'Close-up of a craftsman\'s weathered hands holding a worn wooden ladle, slowly pouring finished amber cane syrup into a glass jar, warm light, face not visible.'),
}
for e, (sid, subj) in VO.items():
    assert not L[e]['named'], e
    L[e]['voiceover'] = dict(shot_id=sid, subject_en=subj)
d['version'] = 'V2.2-PHAN-CANH'; d['status'] = 'Chỉnh phân cảnh theo phản hồi 23/12/2026; lời thoại viết lại theo giọng nói chuyện, thông tin và nguồn giữ nguyên'
json.dump(d, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
