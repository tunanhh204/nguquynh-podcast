# Per frame choose geom vs retrack by residual star signal after reverse blend; then smooth
import numpy as np, cv2
from multiprocessing import Pool
from scipy.signal import savgol_filter
_,_,_,p,w,a0,K=np.load('work/star/model.npy'); geom=np.load('work/star/geom.npy'); rt=np.load('work/star/retrack.npy')
O=np.load('work/star/O_g.npy',mmap_mode='r')
yy,xx=np.mgrid[0:440,0:480].astype(np.float32)
def amap(cx,cy,r):
    d=(np.abs(xx-cx)/abs(r))**p+(np.abs(yy-cy)/abs(r))**p; return (a0*np.clip((1-d)/w+0.5,0,1)).astype(np.float32)
def hp(x): return x-cv2.GaussianBlur(x,(0,0),4)
def ncc_at(H,g):
    T=hp(amap(*g)); x0=int(np.clip(g[0]-85,0,310)); y0=int(np.clip(g[1]-85,0,270))
    T=T[y0:y0+170,x0:x0+170]; h=H[y0:y0+170,x0:x0+170]; T=T-T.mean(); h=h-h.mean()
    return float((T*h).sum()/np.sqrt((T*T).sum()*(h*h).sum()+1e-9))
def work(f):
    g=geom[f]; q=rt[f,:3]
    if np.isnan(g[0]): return [np.nan]*4
    o=O[f].astype(np.float32); sc=[]
    for c in (g,q):
        a=amap(*c); H=hp(np.clip((o-K*a)/(1-a),0,255))
        sc.append(abs(ncc_at(H,g))+abs(ncc_at(H,q)))
    return sc
if __name__=='__main__':
    idx=np.where(~np.isnan(geom[:,0]))[0]
    with Pool(4) as P: S=np.array(P.map(work,idx,chunksize=20))
    # Viterbi over states {geom, retrack} with emission=residual, transition=jump cost
    cand=np.stack([geom[idx],rt[idx,:3]],1)  # n,2,3
    n=len(idx); D=np.zeros((n,2)); B=np.zeros((n,2),int); D[0]=S[0]
    def jc(a,b,cont):
        if not cont: return 0.0
        d=np.hypot(*(a[:2]-b[:2]))+abs(a[2]-b[2])
        return 0.08*max(0,d-2.5)
    for i in range(1,n):
        cont=idx[i]==idx[i-1]+1
        for k in range(2):
            c=[D[i-1,j]+jc(cand[i-1,j],cand[i,k],cont) for j in range(2)]
            B[i,k]=int(np.argmin(c)); D[i,k]=min(c)+S[i,k]
    st=np.zeros(n,int); st[-1]=int(np.argmin(D[-1]))
    for i in range(n-1,0,-1): st[i-1]=B[i,st[i]]
    sel=np.full((len(geom),4),np.nan); sel[idx,:3]=cand[np.arange(n),st]; sel[idx,3]=st
    print('chose retrack',int(np.nansum(sel[:,3])),'of',len(idx))
    # smoothing within continuous runs, split on jumps
    out=sel[:,:3].copy(); f=idx[0]; segs=[]; s=idx[0]; pr=s
    for i in idx[1:]:
        if i!=pr+1 or np.hypot(*(sel[i,:2]-sel[pr,:2]))>6 or abs(sel[i,2]-sel[pr,2])>4: segs.append((s,pr)); s=i
        pr=i
    segs.append((s,pr))
    for a,b in segs:
        n=b-a+1
        if n>=7:
            from scipy.ndimage import median_filter
            for k in range(3):
                v=median_filter(sel[a:b+1,k],size=5,mode='nearest')
                out[a:b+1,k]=savgol_filter(v,min(9,n if n%2 else n-1),2)
    np.save('work/star/geom2.npy',out); print('segments',len(segs))
