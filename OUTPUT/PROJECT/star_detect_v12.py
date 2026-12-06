# Detector: max high-pass NCC with star template (r 38..58) over the crop. Usage: star_detect_v12.py <npy crops or 'O'> <out.npy>
import numpy as np, cv2, sys
from multiprocessing import Pool
_,_,_,p,w,a0,K=np.load('work/star/model.npy')
src=sys.argv[1]; A=np.load(src,mmap_mode='r')
yy,xx=np.mgrid[0:160,0:160].astype(np.float32)
def hp(x): return x-cv2.GaussianBlur(x,(0,0),4)
def tpl(r):
    d=(np.abs(xx-80)/r)**p+(np.abs(yy-80)/r)**p; return hp((a0*np.clip((1-d)/w+0.5,0,1)).astype(np.float32))
T=[tpl(r) for r in range(38,60,4)]
def work(f):
    H=hp(A[f].astype(np.float32)); best=(0,0,0)
    for t in T:
        res=cv2.matchTemplate(H,t,cv2.TM_CCOEFF_NORMED); _,mx,_,loc=cv2.minMaxLoc(res)
        if mx>best[0]: best=(mx,loc[0]+80,loc[1]+80)
    return best
if __name__=='__main__':
    with Pool(3) as P: R=np.array(P.map(work,range(len(A)),chunksize=50))
    np.save(sys.argv[2],R); print('ok',R.shape)
