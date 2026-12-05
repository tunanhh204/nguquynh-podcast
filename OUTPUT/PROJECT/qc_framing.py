"""QC vòng 1 (khung hình) trên file xuất: đo mặt ở 3 thời điểm mỗi đoạn, phân loại W/CU."""
import cv2, json, numpy as np
ROOT='/home/user/nguquynh_tap1'; OUTD=f'{ROOT}/OUTPUT'
V=f'{OUTD}/FINAL/NGU_QUYNH_PODCAST_REVISED.mp4'; TL=json.load(open(f'{OUTD}/PROJECT/timeline_revised.json'))
cc=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml')
pc=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_profileface.xml')
cap=cv2.VideoCapture(V); rows=[]
ov=[(o['tl_in'],o['tl_out']) for o in TL['overlays']]
for S in TL['segments']:
    if S['shot']=='BROLL': rows.append(dict(e=S['e'],c=S['c'],shot='BROLL')); continue
    res=[]
    for fr in (0.2,0.5,0.8):
        t=S['tl_in']+fr*S['dur']
        if any(a<=t<b for a,b in ov): continue
        cap.set(cv2.CAP_PROP_POS_FRAMES,round(t*24)); ok,im=cap.read(); g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
        fs=list(cc.detectMultiScale(g,1.05,5,minSize=(110,110)))+list(pc.detectMultiScale(g,1.05,5,minSize=(110,110)))+[(1920-x-w,y,w,h) for x,y,w,h in pc.detectMultiScale(cv2.flip(g,1),1.05,5,minSize=(110,110))]
        fs=[f for f in fs if f[1]<750]
        # gộp các box chồng nhau
        keep=[]
        for f in sorted(fs,key=lambda f:-f[2]):
            if all(abs((f[0]+f[2]/2)-(k[0]+k[2]/2))>k[2]*0.6 for k in keep): keep.append(f)
        res.append([(int(x+w/2),int(y+h/2),int(w)) for x,y,w,h in keep])
    n=int(np.median([len(r) for r in res])); sizes=[f[2] for r in res for f in r]
    cls='W' if n==2 else ('CU' if n==1 and np.median(sizes)>380 else f'?{n}')
    rows.append(dict(e=S['e'],c=S['c'],shot=S['shot'],detected=cls,faces=res,face_med=float(np.median(sizes)) if sizes else None))
    print(f"{S['e']:5s} {S['c']:9s} plan={S['shot']:8s} detected={cls:3s} face_med={rows[-1]['face_med']} {res[1] if len(res)>1 else res}",flush=True)
json.dump(rows,open(f'{OUTD}/REPORT/qc_data_rev/framing.json','w'),ensure_ascii=False,indent=1)
