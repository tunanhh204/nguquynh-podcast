import parselmouth, numpy as np, sys
snd = parselmouth.Sound(sys.argv[1])
pitch = snd.to_pitch(time_step=0.005, pitch_floor=70, pitch_ceiling=350)
def contour(a,b):
    t = pitch.xs(); f = pitch.selected_array['frequency']
    m = (t>=a)&(t<=b)&(f>0); return t[m], f[m]
def st(f, ref): return 12*np.log2(f/ref)
segs = [(s.split(':')[0], float(s.split(':')[1]), float(s.split(':')[2])) for s in sys.argv[2:]]
allf = np.concatenate([contour(a,b)[1] for _,a,b in segs]); ref = np.median(allf)
for name,a,b in segs:
    t,f = contour(a,b)
    if len(f)<5: print(name,'too few voiced frames'); continue
    s = st(f,ref); n=len(s); k=max(1,n//4)
    slope = np.polyfit(t-t[0], s, 1)[0]
    print(f"{name:14s} {a:.2f}-{b:.2f}  voiced={n:3d}  start={s[:k].mean():+5.1f}st  end={s[-k:].mean():+5.1f}st  Δ={s[-k:].mean()-s[:k].mean():+5.1f}st  slope={slope:+6.1f}st/s")
