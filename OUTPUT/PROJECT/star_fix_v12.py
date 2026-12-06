# Repair frames whose rendered output shows over-subtraction (negative residual NCC < -0.09) and their ±2 neighbours.
# Candidates = top peaks of high-pass template matching; pick the one minimising the worst |residual NCC| over all candidate positions.
import numpy as np, cv2
from scipy.optimize import minimize
from multiprocessing import Pool
_,_,_,p,w,a0,K=np.load('work/star/model.npy')
G2=np.load('work/star/geom2.npy'); KE=np.load('work/star/keff.npy')
O=np.load('work/star/O_g.npy',mmap_mode='r'); R=np.load('work/star/V12_g_resid.npy')
yy,xx=np.mgrid[0:440,0:480].astype(np.float32)
def amap(cx,cy,r,X=xx,Y=yy):
    d=(np.abs(X-cx)/abs(r))**p+(np.abs(Y-cy)/abs(r))**p; return (a0*np.clip((1-d)/w+0.5,0,1)).astype(np.float32)
def hp(x): return x-cv2.GaussianBlur(x,(0,0),4)
TPL={r:hp(amap(80,80,r)[0:160,0:160]) for r in range(38,60,2)}
def ncc_at(H,g):
    T=hp(amap(*g)); x0=int(np.clip(g[0]-85,0,310)); y0=int(np.clip(g[1]-85,0,270)); sl=np.s_[y0:y0+170,x0:x0+170]
    T=T[sl]; h=H[sl]; T=T-T.mean(); h=h-h.mean(); return float((T*h).sum()/np.sqrt((T*T).sum()*(h*h).sum()+1e-9))
G0=np.load('work/star/geom.npy'); RT=np.load('work/star/retrack.npy')
BAD=set(np.where(np.nan_to_num(R)<-0.09)[0].tolist())
def work(f):
    o=O[f].astype(np.float32); H=hp(o); k=KE[f]
    cands=[G2[f],G0[f],RT[f,:3]]+[G2[j] for j in range(f-6,f+7) if 0<=j<len(G2) and j not in BAD and j!=f]
    cands=[np.array(c,float) for c in cands if not np.isnan(c[0])]
    uniq=[]
    for c in cands:
        if all(np.hypot(*(c[:2]-u[:2]))>1.0 or abs(c[2]-u[2])>1.0 for u in uniq): uniq.append(c)
    best=None
    for c in uniq:
        a=amap(*c); Hr=hp((o-k*a)/(1-a))
        sc=max(abs(ncc_at(Hr,q)) for q in uniq)
        if best is None or sc<best[0]: best=(sc,c)
    return [*best[1],best[0]]
if __name__=='__main__':
    neg=np.where(np.nan_to_num(R)<-0.09)[0]
    fr=sorted({x for n in neg for x in range(n-2,n+3) if 0<=x<len(G2) and not np.isnan(G2[x,0])})
    with Pool(4) as P: out=np.array(P.map(work,fr,chunksize=2))
    G3=G2.copy(); G3[fr]=out[:,:3]; np.save('work/star/geom3.npy',G3); np.save('work/star/keff3.npy',KE); np.save('work/star/fix_frames.npy',np.array(fr))
    for f,o_ in zip(fr,out): print(f,np.round(G2[f],1),'->',np.round(o_,2))
