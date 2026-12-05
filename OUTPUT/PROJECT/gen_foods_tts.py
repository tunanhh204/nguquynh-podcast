"""Đọc lại các mục có chữ 'Foods' với cách viết phát âm 'Phút-xơ' (chỉ để máy đọc ra âm s cuối; lời DOCX không đổi)."""
import json, os, time, soundfile as sf
from vieneu import Vieneu
ROOT = '/home/user/nguquynh_tap1'; OUT = f'{ROOT}/work/clone_takes_v7'
REF = {'Bách': 'ref/bach.wav', 'Lan': 'ref/lan.wav'}
L = [l for l in json.load(open(f'{ROOT}/work/clone_takes/lines.json')) if 'Foods' in l['text']]
tts = Vieneu()
for l in L:
    text = l['text'].replace('Foods', 'Phút-xơ')
    for k, temp in enumerate([0.7, 0.8, 0.9]):
        p = f"{OUT}/{l['e']}_{k}.wav"
        if os.path.exists(p): continue
        t = time.time(); w = tts.infer(text, ref_audio=REF[l['spk']], temperature=temp); sf.write(p, w, tts.sample_rate)
        print(l['e'], k, round(len(w) / tts.sample_rate, 2), 's', round(time.time() - t, 1), flush=True)
