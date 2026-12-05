"""Khung hình v3: mỗi nhân vật đứng ĐÚNG MỘT VỊ TRÍ trên màn hình trong mọi cảnh cùng loại.
Rộng: khớp vị trí CẢ HAI người theo vd8 (hệ số = khoảng cách 2 mặt mục tiêu / khoảng cách 2 mặt của clip).
Cận: mặt Lan luôn ở (LAN_X, LAN_Y) cỡ LAN_F; mặt Bách luôn ở (BACH_X, BACH_Y) cỡ BACH_F.
Toạ độ mặt đo bằng nhận diện khuôn mặt (trung vị 12 khung) trên chính clip: work/faces_*_full.json."""
import json, math
ROOT = '/home/user/nguquynh_tap1'
FW = json.load(open(f'{ROOT}/work/faces_wide_full.json')); FC = json.load(open(f'{ROOT}/work/faces_cu_full.json'))
WIDE = ['vd1', 'vd2', 'vd3', 'vd4', 'line_003', 'line_004', 'vd8', 'line_006', 'vd10', 'line_010', 'line_016',
        'line_017', 'line_020', 'line_023', 'line_027', 'line_029']
CU = {'vd11': 'L', 'vd19': 'L', 'line_013': 'L', 'line_022': 'L', 'line_024': 'L', 'line_026': 'L',
      'vd13': 'B', 'vd17': 'B', 'line_025': 'B', 'line_028': 'B', 'line_030': 'B'}
def _w(c):
    L, R = FW[c]['L'], FW[c]['R']; return (L[0] + L[2] / 2, L[1] + L[3] / 2, L[2]), (R[0] + R[2] / 2, R[1] + R[3] / 2, R[2])
(_bx, _by, _), (_lx, _ly, _) = _w('vd8')
REF = max(_w(c)[1][0] - _w(c)[0][0] for c in WIDE)                    # khoảng cách lớn nhất -> mọi clip s >= 1
W_B = (_bx, _by); W_L = (_lx, _ly)                                   # vị trí đích (theo vd8, phóng về REF)
_s8 = REF / (_lx - _bx); _mx8 = (_bx + _lx) / 2; _cy8 = (_by + _ly) / 2
W_MX, W_CY = 960 + (_mx8 - 960) * 1.0, _cy8                           # giữ bố cục vd8
CU_T = {'L': dict(x=870.0, y=470.0, f=510.0), 'B': dict(x=995.0, y=430.0, f=530.0)}
def _clamp(v, lo, hi): return min(max(v, lo), hi)
def framing(c):
    if c in WIDE:
        (bx, by, _), (lx, ly, _) = _w(c); s = REF / (lx - bx)
        mx, cy = (bx + lx) / 2, (by + ly) / 2; tx, ty = W_MX, W_CY; kind = 'W'
    elif c in CU:
        b = FC[c]['L']; mx, cy = b[0] + b[2] / 2, b[1] + b[3] / 2; t = CU_T[CU[c]]
        s = t['f'] / b[2]; tx, ty = t['x'], t['y']; kind = 'CU-' + ('Lan' if CU[c] == 'L' else 'Bach')
    else:
        return dict(kind='BROLL', s=1.0, x0=0, y0=0, cw=1920, ch=1080)
    s = max(1.0, s); cw, ch = 1920 / s, 1080 / s
    x0 = _clamp(mx - tx / s, 0, 1920 - cw); y0 = _clamp(cy - ty / s, 0, 1080 - ch)
    return dict(kind=kind, s=round(s, 4), x0=round(x0, 1), y0=round(y0, 1), cw=round(cw, 1), ch=round(ch, 1))
def project(c, pt):
    f = framing(c); return ((pt[0] - f['x0']) * f['s'], (pt[1] - f['y0']) * f['s'])
if __name__ == '__main__':
    for c in WIDE:
        (bx, by, bw), (lx, ly, lw) = _w(c); f = framing(c)
        print(f"{c:9s} W  s={f['s']:.3f} Bách->({project(c,(bx,by))[0]:.0f},{project(c,(bx,by))[1]:.0f}) Lan->({project(c,(lx,ly))[0]:.0f},{project(c,(lx,ly))[1]:.0f}) mặt {bw*f['s']:.0f}/{lw*f['s']:.0f}")
    for c in CU:
        b = FC[c]['L']; f = framing(c); p = project(c, (b[0] + b[2] / 2, b[1] + b[3] / 2))
        print(f"{c:9s} {f['kind']:7s} s={f['s']:.3f} mặt->({p[0]:.0f},{p[1]:.0f}) cỡ {b[2]*f['s']:.0f}")
