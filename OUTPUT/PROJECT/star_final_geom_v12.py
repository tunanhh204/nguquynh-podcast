# Merge: geom2 + vetted per-frame fixes (geom3); for over-subtracted frames left on geom2 use fitted overlay level keff_raw
import numpy as np
G2=np.load('work/star/geom2.npy'); G3=np.load('work/star/geom3.npy'); RT=np.load('work/star/retrack.npy')
KE=np.load('work/star/keff.npy'); KR=np.load('work/star/keff_raw.npy'); R=np.load('work/star/V12_g_resid.npy')
fr=np.load('work/star/fix_frames.npy'); G=G2.copy(); K=KE.copy()
bad=set(np.where(np.nan_to_num(R)<-0.09)[0].tolist())
for f in fr:
    d=np.hypot(*(G3[f,:2]-G2[f,:2]))
    isrt=np.allclose(G3[f],RT[f,:3],atol=0.05)
    if 7986<=f<=7989 or (d>15 and isrt and RT[f,3]<0.16): continue   # implausible jump -> keep geom2
    G[f]=G3[f]
# frames where the overlay level cannot be recovered (blurred cross-cut frames): fill the whole star area by inpainting
FILL=[622,642,3248,3249,3444,3873,3878,3950,3951,4112,5780,5781,5930,5957,6099,7988,7989]
np.save('work/star/fill_frames.npy',np.array(FILL))
np.save('work/star/geom_final.npy',G); np.save('work/star/keff_final.npy',K)
print('changed geom',int((np.abs(np.nan_to_num(G-G2))>0.01).any(1).sum()))
