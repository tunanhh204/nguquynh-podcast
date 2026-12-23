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
 mk('0.1', 'A', 'Chào các bạn, mình là Bách, rất vui được gặp lại.', ['Bách', 'gặp lại'], 'Bách mở tập bằng lời chào và tự giới thiệu, giọng ấm như gặp lại bạn cũ.', 'chuyển chủ đề', 'mỉm cười, gật nhẹ khi nói tên mình', True, 'Mở tập: nhân vật tự giới thiệu trước. Toàn cảnh, không B-roll.'),
 mk('1.1', 'B', 'Còn mình là Lan. Hôm nay tụi mình nói về nghề nấu mật và những bí quyết xưa của người thợ.', ['Lan', 'bí quyết xưa'], 'Lan tự giới thiệu rồi nói thẳng chủ đề tập, tự nhiên như kể cho bạn nghe.', 'chuyển chủ đề', 'mỉm cười, gật nhẹ khi nói tên mình', note='Giới thiệu nhân vật thứ hai và chủ đề Tập 3 (Nghề nấu mật và bí quyết xưa).'),
 mk('1.2', 'A', 'Ở tập trước, mình và Lan đã đi từ cây mía đến chảo nước mía, xem nó biến thành mật thế nào.', ['tập trước', 'biến thành mật'], 'Bách nhắc lại nội dung Tập 2 để nối mạch, kể thong thả.', 'kể chuyện', None, note='Tóm Tập 2: cây mía, nấu nước mía thành mật (không số liệu).'),
 mk('1.3', 'B', 'Em còn nhớ màu nâu cánh gián, nhưng người thợ nhìn gì để biết mật tới độ thì em chưa biết.', ['màu nâu cánh gián', 'chưa biết'], 'Lan nhớ chi tiết Tập 2 rồi nói điều mình còn chưa biết, hơi bối rối vui.', 'phản ứng', 'mỉm cười, lắc đầu nhẹ khi nói chưa biết', note='Nối sang câu hỏi bỏ ngỏ cuối Tập 2.'),
 mk('1.4', 'A', 'Thì mình đi tìm thôi. Tập này mình kể chuyện những người nấu mật xứ Nghệ.', ['đi tìm', 'những người nấu mật'], 'Bách định hướng cả tập: con người và kinh nghiệm nghề nấu mật, không lặp quy trình Tập 2.', 'chuyển chủ đề', note='Giới thiệu chủ đề, toàn cảnh, chưa chen dẫn chứng.'),
]
old14 = L['1.4']; old14['e'] = old14['v2_id'] = '1.5'
d['lines'] = INTRO + [l for l in d['lines'] if l['e'] not in ('0.1', '1.1', '1.2', '1.3')]
for l in d['lines']: pass
L = {l['e']: l for l in d['lines']}
L['2.1']['broll'] = [b for b in L['2.1']['broll'] if b['shot_id'] == 'A01']
W = set('0.1 1.1 1.2 1.3 1.4 1.5 2.1 2.2 2.3 2.4 2.5 2.6 3.3 3.8 4.1 4.4 4.10 5.7 5.8 6.1'.split())
for e, l in L.items(): l['shot'] = 'wide' if e in W else 'close'
L['6.1']['gaze'] = 'partner'; L['6.1']['gesture'] = 'mỉm cười, vẫy nhẹ tay chào người nghe khi nói "Hẹn gặp lại"' if False else 'mỉm cười, gật nhẹ khi chào kết'
L['6.1']['listener'] = 'mỉm cười, gật đầu nhẹ, miệng vẫn khép'
G = {'0.1': 'hơi nghiêng người về phía Bách, lông mày nhướn nhẹ',
 '1.2': 'mỉm cười, lắc đầu nhẹ khi nói chưa trả lời được', '1.4': 'hít nhẹ như ngửi khói bếp, mắt sáng lên',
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
d['version'] = 'V2.2-PHAN-CANH'; d['status'] = 'Chỉnh phân cảnh theo phản hồi 23/12/2026; kịch bản lời thoại KHÔNG đổi'
json.dump(d, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
