import cv2, numpy as np, subprocess, sys
O='/home/user/podcast_ghep/NguQuynhFoods_Podcast_Outro.mp4'
OUT='outro_v3_noaudio.mp4'
SH=44                                   # nâng toàn bộ nội dung lên 44px để có thêm chỗ thở ở đáy
BOX={'label':(720,810,1200,855),'icons':(820,868,1100,942),'web':(750,955,1150,1005)}
BG={'label':90,'icons':90,'web':80}
def gray(f): return cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
def shift(f): return cv2.warpAffine(f,np.float32([[1,0,0],[0,1,-SH]]),(1920,1080),borderMode=cv2.BORDER_REFLECT)
def inpaint_box(f,box):
    x0,y0,x1,y1=box; roi=f[y0:y1,x0:x1]; g=gray(roi).astype(np.int16)
    bg=cv2.medianBlur(gray(roi),31).astype(np.int16)
    m=((g-bg)>18).astype(np.uint8)*255; m=cv2.dilate(m,np.ones((5,5),np.uint8))
    f[y0:y1,x0:x1]=cv2.inpaint(roi,m,5,cv2.INPAINT_TELEA)
cap=cv2.VideoCapture(O); frames=[]
while True:
    ok,f=cap.read()
    if not ok: break
    frames.append(f)
N=len(frames); last=frames[-1]
# sprite từ khung cuối
sp={}
li=last.copy()
for k,b in BOX.items(): inpaint_box(li,b)
for k,(x0,y0,x1,y1) in BOX.items():
    a=(gray(last[y0:y1,x0:x1]).astype(np.float32)-gray(li[y0:y1,x0:x1]).astype(np.float32))/np.maximum(1,255-gray(li[y0:y1,x0:x1]).astype(np.float32))
    sp[k]=np.clip(a*1.0,0,1)
# tách biểu tượng: f / youtube / tiktok theo cột
ic=sp['icons']; cols=np.where(ic.max(0)>0.25)[0]
groups=[]; s=cols[0]; p=cols[0]
for c in cols[1:]:
    if c-p>14: groups.append((s,p)); s=c
    p=c
groups.append((s,p)); print('icon groups',groups)
def crop(a):
    ys,xs=np.where(a>0.08); return a[ys.min():ys.max()+1,xs.min():xs.max()+1]
icons=[crop(ic[:,a:b+1]) for a,b in groups]
label=crop(sp['label']); web=crop(sp['web'])
def scaled(a,k): return cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC).clip(0,1)
LAB=scaled(label,1.0); WEB=scaled(web,1.2)
ICS=[scaled(a,min(1.25,44/max(a.shape))) for a in icons]
# lớp tĩnh (đường kẻ + vòng tròn) vẽ siêu mẫu 4x
def layer():
    S=4; big=np.zeros((1080*S//2,1920*S//2),np.float32)  # chỉ dải đáy cho nhẹ: dùng toàn khung nhưng thang 2x
    return None
CY_LAB=800; CY_IC=898; CY_WEB=992; R=41; GAP=118
over_lab=np.zeros((1080,1920),np.float32); over_ic=np.zeros((1080,1920),np.float32)
lw,lh=LAB.shape[1],LAB.shape[0]
for sgn in (-1,1):
    x0=960+sgn*(lw//2+34); x1=960+sgn*(lw//2+34+90)
    cv2.line(over_lab,(x0,CY_LAB),(x1,CY_LAB),0.55,2,cv2.LINE_AA)
cxs=[960-GAP,960,960+GAP]
for cx in cxs: cv2.circle(over_ic,(cx,CY_IC),R,0.9,3,cv2.LINE_AA)
def paste(canvas_alpha,spr,cx,cy):
    h,w=spr.shape; x=int(round(cx-w/2)); y=int(round(cy-h/2))
    canvas_alpha[y:y+h,x:x+w]=np.maximum(canvas_alpha[y:y+h,x:x+w],spr)
A_lab=over_lab.copy(); paste(A_lab,LAB,960,CY_LAB)
A_ic=over_ic.copy()
for spr,cx in zip(ICS,cxs): paste(A_ic,spr,cx,CY_IC)
A_web=np.zeros((1080,1920),np.float32); paste(A_web,WEB,960,CY_WEB)
def opac(f,k):
    x0,y0,x1,y1=BOX[k]; pk=np.percentile(gray(f[y0:y1,x0:x1]),99.5); return float(np.clip((pk-BG[k])/(255-BG[k]),0,1))
proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30','-i','-','-c:v','libx264','-crf','15','-preset','medium','-pix_fmt','yuv420p',OUT],stdin=subprocess.PIPE)
for i,f in enumerate(frames):
    o={k:opac(f,k) for k in BOX}
    g=shift(f)
    for k,b in BOX.items():
        x0,y0,x1,y1=b
        if o[k]>0.02: inpaint_box(g,(x0,y0-SH,x1,y1-SH))
    out=g.astype(np.float32)
    for A,k in ((A_lab,'label'),(A_ic,'icons'),(A_web,'web')):
        a=(A*o[k])[...,None]; out=out*(1-a)+255*a
    proc.stdin.write(np.clip(out+0.5,0,255).astype(np.uint8).tobytes())
proc.stdin.close(); proc.wait(); print('done',N)
