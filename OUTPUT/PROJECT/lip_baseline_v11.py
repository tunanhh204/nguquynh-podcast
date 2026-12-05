"""Đo độ khớp khẩu hình của giọng hiện tại (v7) trên timeline final_demo: từng câu, lệch môi–giọng (khung) và tương quan."""
import json, sys, numpy as np
sys.path.insert(0, '/home/user/nguquynh_tap1/OUTPUT/PROJECT'); from lipsync_lib import *
R = '/home/user/nguquynh_tap1'; NF = 9044; NS = NF * SR // FPS
def place_v7_track(x, hook_spk_track=None):
    """đặt track giọng (timeline v7) lên timeline final (nội suy mẫu cho đoạn tăng tốc – chỉ dùng để đo)"""
    out = np.zeros(NS, np.float32)
    tf = np.arange(NS) / SR                       # thời gian final
    # nghịch đảo từng mảnh: final -> full
    for a, b, o in [(0, 240.20, 9.9996), (240.20, 240.65, 9.9252), (259.265, 278.20, 8.2329), (278.20, 400, 8.1329)]:
        k = (tf >= a + o) & (tf < b + o); tp = tf[k] - o; tv = tp - HOOK_LEN
        idx = np.round(tv * SR).astype(int); ok = (idx >= 0) & (idx < len(x)); v = np.zeros(k.sum(), np.float32); v[ok] = x[idx[ok]]; out[k] = np.where(tp >= HOOK_LEN, v, out[k])
    a, b, sp, o = FAST; t0 = a + o; t1 = t0 + (b - a) / sp
    k = (tf >= t0) & (tf < t1); tp = a + (tf[k] - t0) * sp; tv = tp - HOOK_LEN
    out[k] = np.interp(tv * SR, np.arange(len(x)), x)
    if hook_spk_track is not None:
        k = (tf >= 9.9996) & (tf < 9.9996 + HOOK_LEN - 0.25); tv = HOOK_H0 + (tf[k] - 9.9996)
        idx = np.round(tv * SR).astype(int); m = (tv <= HOOK_END_V7); out[k] = np.where(m, hook_spk_track[np.clip(idx, 0, len(hook_spk_track) - 1)], 0)
    return out
if __name__ == '__main__':
    vb = sys.argv[1] if len(sys.argv) > 1 else f'{R}/work/clone_v7/aligned_bach.wav'
    vl = sys.argv[2] if len(sys.argv) > 2 else f'{R}/work/clone_v7/aligned_lan.wav'
    al = sys.argv[3] if len(sys.argv) > 3 else f'{R}/OUTPUT/PROJECT/voice_align_v7.json'
    L = np.load(f'{R}/work/lipsync/lips.npz')
    xb, xl = load(vb), load(vl)
    tb = place_v7_track(xb, xb); tl = place_v7_track(xl)
    eb, el = env_fps(tb, NF), env_fps(tl, NF)
    lb, ll = lip_signal(L['mouth_b']), lip_signal(L['mouth_l'])
    AL = json.load(open(al)); rows = []
    for b in AL['blocks']:
        lip, ven = (lb, eb) if b['spk'] == 'bach' else (ll, el)
        lo, hi = int(v7_to_final(b['start']) * FPS), int(v7_to_final(b['end']) * FPS)
        vis = float(np.mean(~np.isnan(lip[lo:hi])))
        L_, c = lag_corr(lip, ven, lo, hi)
        rows.append((b['e'], b['spk'], round(lo / FPS, 2), round(hi / FPS, 2), round(vis, 2), L_, round(c, 3)))
        print(*rows[-1], flush=True)
    json.dump(rows, open(f'{R}/work/lipsync/baseline.json', 'w'))
    np.savez(f'{R}/work/lipsync/voice_env_v7.npz', eb=eb, el=el)
