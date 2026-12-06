# Estimate effective overlay level K per frame (handles fades) via signed residual NCC zero crossing
import numpy as np, cv2
from multiprocessing import Pool
_,_,_,p,w,a0,K=np.load('work/star/model.npy'); G=np.load('work/star/geom2.npy')
O=np.load('work/star/O_g.npy',mmap_mode='r')
yy,xx=np.mgrid[0:440,0:480].astype(np.float32)
def amap(cx,cy,r):
    d=(np.abs(xx-cx)/abs(r))**p+(np.abs(yy-cy)/abs(r))**p; return (a0*np.clip((1-d)/w+0.5,0,1)).astype(np.float32)
def hp(x): return x-cv2.GaussianBlur(x,(0,0),4)
def work(f):
    g=G[f]
    if np.isnan(g[0]): return np.nan
    o=O[f].astype(np.float32); a=amap(*g); T=hp(a)
    x0=int(np.clip(g[0]-85,0,310)); y0=int(np.clip(g[1]-85,0,270)); sl=np.s_[y0:y0+170,x0:x0+170]
    T=T[sl]; T=T-T.mean()
    def s(k):
        h=hp((o-k*a)/(1-a))[sl]; h=h-h.mean(); return float((T*h).sum()/np.sqrt((T*T).sum()*(h*h).sum()+1e-9))
    ks=np.arange(0,300,10.0); v=np.array([s(k) for k in ks])
    i=np.where((v[:-1]>0)&(v[1:]<=0))[0]
    if len(i)==0: return 255.0 if v[-1]>0 else 0.0
    i=i[0]; return ks[i]+10*v[i]/(v[i]-v[i+1])
if __name__=='__main__' and len(__import__('sys').argv)==1:
    idx=np.where(~np.isnan(G[:,0]))[0]
    with Pool(4) as P: R=P.map(work,idx,chunksize=20)
    k=np.full(len(G),np.nan); k[idx]=R; np.save('work/star/keff_raw.npy',k)
    print(np.percentile(k[idx],[1,5,25,50,75,95,99]))

def fades():
    """keff = 255·f, f = brightness ratio vs. pre-fade reference; only at run ends that fade (to/from black)."""
    G=np.load('work/star/geom2.npy'); idx=np.where(~np.isnan(G[:,0]))[0]
    mean=np.array([float(O[i].mean()) for i in range(len(G))])
    k=np.full(len(G),np.nan); k[idx]=255.0
    runs=[];s=idx[0];pr=s
    for i in idx[1:]:
        if i!=pr+1: runs.append((s,pr)); s=i
        pr=i
    runs.append((s,pr))
    for a,b in runs:
        if b-a<30: continue
        for kind in ('end','start'):
            if kind=='end': fr=list(range(b,b-20,-1)); ref=np.median(mean[b-28:b-20])
            else: fr=list(range(a,a+20)); ref=np.median(mean[a+20:a+28])
            f=np.clip(mean[fr]/max(ref,1),0,1)
            if f.min()<0.8:
                for x,v in zip(fr,f):
                    if v<0.97: k[x]=255*v
                print('fade',a,b,kind,np.round(f[:6],2))
    np.save('work/star/keff.npy',k)
if __name__=='__main__' and len(__import__('sys').argv)>1: fades()
