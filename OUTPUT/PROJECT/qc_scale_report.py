import json, numpy as np, sys
R = json.load(open(sys.argv[1])); T = json.load(open(sys.argv[2])); HL = float(sys.argv[3])
def meas(fs, kind):
    fs = [f for f in fs if f[2] >= 70]
    if kind == 'W':
        fs = sorted(fs, key=lambda f: -f[2])[:2]
        if len(fs) < 2: return None
        a, b = sorted(fs, key=lambda f: f[0]); return dict(d=(b[0] + b[2] / 2) - (a[0] + a[2] / 2), w=(a[2] + b[2]) / 2, cx=((a[0]+a[2]/2)+(b[0]+b[2]/2))/2)
    if kind.startswith('CU'):
        if not fs: return None
        f = max(fs, key=lambda f: f[2]); return dict(d=f[2], w=f[2], cx=f[0] + f[2] / 2)
    return None
rows = []; prev = None
for S in T['segments']:
    k = S['framing']['kind']
    if k == 'BROLL': prev = None; continue
    pts = [(r['t'] - HL - S['tl_in'], meas(r['f'], 'W' if k == 'W' else 'CU')) for r in R if S['tl_in'] + 0.1 <= r['t'] - HL < S['tl_out'] - 0.05]
    pts = [(t, m) for t, m in pts if m]
    if len(pts) < 4: print(S['e'], S['c'], k, 'ít mặt đo được', len(pts)); prev = None; continue
    d = np.array([m['d'] for t, m in pts]); tt = np.array([t for t, m in pts])
    head, tail = np.median(d[:4]), np.median(d[-4:])
    # nhảy trong cảnh: so sánh từng cửa sổ 1 s
    drift = (d.max() - d.min()) / np.median(d)
    jump = None
    if prev and prev[0] == ('W' if k == 'W' else k): jump = head / prev[1] - 1
    print(f"{S['e']:5s} {S['c']:9s} {k:8s} tl {S['tl_in']:7.2f}-{S['tl_out']:7.2f} video {S['tl_in']+HL:7.2f}  cỡ đầu {head:6.0f} cuối {tail:6.0f}  dao động trong cảnh {drift*100:5.1f}%  "
          f"{'NHẢY KHI CẮT %+.1f%%' % (jump*100) if jump is not None else ''}")
    rows.append(dict(e=S['e'], c=S['c'], kind=k, head=float(head), tail=float(tail), drift=float(drift), jump=None if jump is None else float(jump), series=[[round(float(a),2), round(float(b),1)] for a,b in zip(tt,d)]))
    prev = ('W' if k == 'W' else k, tail)
json.dump(rows, open(sys.argv[4], 'w'))
