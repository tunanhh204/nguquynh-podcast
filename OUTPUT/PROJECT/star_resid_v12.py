# Residual star signal in rendered output at the tracked geometry: |NCC(hp(V), hp(alpha))|
import numpy as np, cv2, sys
from multiprocessing import Pool
_,_,_,p,w,a0,K=np.load('work/star/model.npy'); G=np.load(sys.argv[2] if len(sys.argv)>2 else 'work/star/geom2.npy')
V=np.load(sys.argv[1],mmap_mode='r')
yy,xx=np.mgrid[0:440,0:480].astype(np.float32)
def amap(cx,cy,r):
    d=(np.abs(xx-cx)/abs(r))**p+(np.abs(yy-cy)/abs(r))**p; return (a0*np.clip((1-d)/w+0.5,0,1)).astype(np.float32)
def hp(x): return x-cv2.GaussianBlur(x,(0,0),4)
def work(f):
    g=G[f]
    if np.isnan(g[0]): return np.nan
    T=hp(amap(*g)); x0=int(np.clip(g[0]-85,0,310)); y0=int(np.clip(g[1]-85,0,270)); sl=np.s_[y0:y0+170,x0:x0+170]
    T=T[sl]; h=hp(V[f].astype(np.float32))[sl]; T=T-T.mean(); h=h-h.mean()
    return float((T*h).sum()/np.sqrt((T*T).sum()*(h*h).sum()+1e-9))
if __name__=='__main__':
    with Pool(4) as P: R=np.array(P.map(work,range(len(G)),chunksize=50))
    np.save(sys.argv[1].replace('.npy','_resid.npy'),R)
    m=~np.isnan(R); print('pct |r|',np.percentile(np.abs(R[m]),[50,90,95,99,100]))
    bad=np.where(np.abs(np.nan_to_num(R))>0.08)[0]; print(len(bad),bad[:200])
