"""Dò 7 đoạn thiếu trên transcript của cả 49 clip (2 lượt ASR): khớp cả đoạn + từ khóa đặc trưng."""
import json, glob, os, re, unicodedata, difflib, sys
sys.path.insert(0, os.path.dirname(__file__))
R='/home/user/nguquynh_tap1'
D={e['id']:e for e in json.load(open(f'{R}/docs/docx_entries.json'))}
KW={'2.4':['quay ngược','thời gian','trông','như thế nào','thú vị'],
    '2.11':['bước ngoặt','gắn bó','đời sống','hoang dại'],
    '3.1':['lan rộng','bằng cách nào','thuần hóa ở'],
    '3.5':['đặc tính mới','thích nghi','sự lai'],
    '3.6':['đa dạng','lai tạo','sinh trưởng','tích lũy đường'],
    '4.3':['mật mía','nhắc đến'],
    '4.4':['mật mía','văn hóa ẩm thực','món ăn truyền thống','người việt']}
def norm(s): s=unicodedata.normalize('NFC',s.lower()); return ' '.join(re.sub(r'[^\w\s]',' ',s).split())
res={}
for eid,kws in KW.items():
    ref=norm(D[eid]['text']).split(); hits=[]
    for d in sorted(glob.glob(f'{R}/work/analysis/*/')):
        c=os.path.basename(d.rstrip('/'))
        for kind,fn in (('ASR1','transcript.json'),('ASR2','transcript_lv3.json')):
            p=d+fn
            if not os.path.exists(p): continue
            t=norm(json.load(open(p))['text']); tw=t.split()
            best=0
            for i in range(max(1,len(tw)-len(ref)//2)):
                best=max(best,difflib.SequenceMatcher(None,ref,tw[i:i+len(ref)],autojunk=False).ratio())
            k=[x for x in kws if x in t]
            if best>=0.35 or k: hits.append(f'{c}/{kind}: khớp đoạn {best:.2f}, từ khóa {k}')
    res[eid]=hits
    print(eid, D[eid]['sp'], '→', hits or 'KHÔNG CÓ kết quả nào')
json.dump(res,open(f'{R}/work/search_missing.json','w'),ensure_ascii=False,indent=1)
