# Re-track star geometry on final_demo crops with high-pass NCC (robust during pans)
import numpy as np, cv2
from scipy.optimize import minimize
from multiprocessing import Pool
_,_,_,p,w,a0,K=np.load('work/star/model.npy'); geom=np.load('work/star/geom.npy')
O=np.load('work/star/O_g.npy',mmap_mode='r')
yy,xx=np.mgrid[0:440,0:480].astype(np.float32)
def amap(cx,cy,r,X=xx,Y=yy):
    d=(np.abs(X-cx)/abs(r))**p+(np.abs(Y-cy)/abs(r))**p; return (a0*np.clip((1-d)/w+0.5,0,1)).astype(np.float32)
def hp(x): return x-cv2.GaussianBlur(x,(0,0),4)
TPL={r:hp(amap(80,80,r)[0:160,0:160]) for r in range(38,60,2)}
def ncc(q,H,y0,x0):
    cx,cy,r=q
    ys,xs=np.mgrid[y0:y0+170,x0:x0+170].astype(np.float32)
    T=amap(cx,cy,r,xs,ys); T=T-cv2.GaussianBlur(T,(0,0),4)
    h=H[y0:y0+170,x0:x0+170]; T=T-T.mean(); h=h-h.mean()
    return -float((T*h).sum()/np.sqrt((T*T).sum()*(h*h).sum()+1e-9))
def work(f):
    g=geom[f]
    if np.isnan(g[0]): return [np.nan]*4
    H=hp(O[f].astype(np.float32))
    X0=int(max(0,g[0]-130)); Y0=int(max(0,g[1]-130)); X1=int(min(480,g[0]+130)); Y1=int(min(440,g[1]+130))
    roi=H[Y0:Y1,X0:X1]; best=(-9,)
    for r,T in TPL.items():
        if roi.shape[0]<160 or roi.shape[1]<160: break
        res=cv2.matchTemplate(roi,T,cv2.TM_CCOEFF_NORMED); _,mx,_,loc=cv2.minMaxLoc(res)
        if mx>best[0]: best=(mx,X0+loc[0]+80,Y0+loc[1]+80,r)
    if best[0]<-1: return [g[0],g[1],g[2],0]
    q0=np.array(best[1:],float)
    x0=int(np.clip(q0[0]-85,0,480-170)); y0=int(np.clip(q0[1]-85,0,440-170))
    rr=minimize(ncc,q0,args=(H,y0,x0),method='Nelder-Mead',options=dict(xatol=0.05,fatol=1e-4,maxiter=200,initial_simplex=[q0,q0+[1.5,0,0],q0+[0,1.5,0],q0+[0,0,1.5]]))
    return list(rr.x)+[-rr.fun]
if __name__=='__main__':
    idx=np.where(~np.isnan(geom[:,0]))[0]
    with Pool(4) as P: R=P.map(work,idx,chunksize=20)
    out=np.full((len(geom),4),np.nan); out[idx]=np.array(R)
    np.save('work/star/retrack.npy',out); print('done',len(idx))
