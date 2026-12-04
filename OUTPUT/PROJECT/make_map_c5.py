"""C5 – bản đồ động lan tỏa cây mía (đoạn 3.2, câu 2 / line_019).
Dữ liệu: Natural Earth 1:110m (public domain, đi kèm geopandas<1.0).
Xuất chuỗi PNG 1920x1080 @24fps rồi ghép thành ASSETS/processed/c5_map.mp4 (không tiếng).
Mốc thời gian khớp lời line_019 (tính từ source IN 0,28s):
  'Sau đó, cây mía tiếp tục được đưa đến những vùng đất khác' 0,00–3,22s  → mũi tên ra các đảo TBD + Đông Nam Á hải đảo
  'trong đó có châu Á lục địa' 3,36–5,40s                                → mũi tên vào lục địa, tô sáng châu Á lục địa
"""
import sys, os, subprocess, numpy as np, geopandas as gpd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.affinity import translate
from matplotlib.patches import FancyArrowPatch
from matplotlib.path import Path
import matplotlib.patheffects as pe

DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 5.71
OUT = sys.argv[2] if len(sys.argv) > 2 else '/home/user/nguquynh_tap1/OUTPUT/ASSETS/processed/c5_map.mp4'
FPS = 24; N = int(round(DUR * FPS))
TMP = '/tmp/claude-0/s/237404319638/scratchpad/c5frames'; os.makedirs(TMP, exist_ok=True)

w = gpd.read_file(gpd.datasets.get_path('naturalearth_lowres'))
w['geometry'] = w.geometry.apply(lambda g: translate(g, 360, 0) if g.bounds[2] < -20 else g)
MAINLAND = {'China', 'Vietnam', 'Laos', 'Thailand', 'Cambodia', 'Myanmar', 'India', 'Bangladesh', 'Nepal', 'Bhutan'}
OCEAN, LAND, EDGE, RED, INK = '#e7eff0', '#f1e2c4', '#c9b48e', '#c8102e', '#4a3423'
NG = (145.5, -6.0)
PAC = [(160.0, -9.0), (167.0, -15.8), (178.0, -17.8), (185.5, -13.8)]          # Solomon, Vanuatu, Fiji, Samoa
ISL = [(124.0, 10.5), (113.0, 0.5)]                                           # Philippines, Borneo
MAIN = [(104.5, 15.5), (110.0, 24.0), (79.0, 22.0)]                          # Đông Dương, Hoa Nam, Ấn Độ

def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)

def curve(p, q, bend=0.18):
    p, q = np.array(p), np.array(q); m = (p + q) / 2; d = q - p
    c = m + np.array([-d[1], d[0]]) * bend
    t = np.linspace(0, 1, 60)[:, None]
    return (1 - t) ** 2 * p + 2 * (1 - t) * t * c + t ** 2 * q

def draw_arrow(ax, p, q, prog, bend=0.18, lw=4.5):
    if prog <= 0: return
    pts = curve(p, q, bend); k = max(2, int(len(pts) * prog))
    seg = pts[:k]
    ax.plot(seg[:, 0], seg[:, 1], color=RED, lw=lw, solid_capstyle='round', zorder=5,
            path_effects=[pe.Stroke(linewidth=lw + 3, foreground='white', alpha=0.8), pe.Normal()])
    if prog > 0.15:
        a = FancyArrowPatch(seg[-2], seg[-1], arrowstyle='-|>', mutation_scale=26, color=RED, lw=0, zorder=6)
        ax.add_patch(a)

def dot(ax, xy, r, a=1.0, z=7):
    ax.scatter([xy[0]], [xy[1]], s=r, color=RED, alpha=a, zorder=z, edgecolors='white', linewidths=1.5)

for i in range(N):
    t = i / FPS
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100, facecolor=OCEAN); ax = fig.add_axes([0, 0, 1, 1]); ax.set_facecolor(OCEAN)
    z = 1.0 + 0.06 * (t / DUR)                                                # Ken Burns nhẹ
    cx, cy = 133 - 2 * (t / DUR), 7
    hw, hh = 66 / z, 37.1 / z
    ax.set_xlim(cx - hw, cx + hw); ax.set_ylim(cy - hh, cy + hh); ax.set_axis_off()
    asia_on = ease((t - 3.30) / 0.6)
    c0 = np.array(matplotlib.colors.to_rgb(LAND)); c1 = np.array(matplotlib.colors.to_rgb('#efb9a4'))
    cols = [tuple(c0 + (c1 - c0) * asia_on) if nm in MAINLAND else tuple(c0) for nm in w['name']]
    w.plot(ax=ax, color=cols, edgecolor=EDGE, linewidth=0.8, zorder=2)
    # New Guinea (cả đảo: PNG + Tây Papua của Indonesia)
    ax.add_patch(plt.Circle(NG, 2.2 + 0.5 * np.sin(t * 5), color=RED, alpha=0.18, zorder=4))
    dot(ax, NG, 160)
    # 1) ra các đảo Thái Bình Dương + Đông Nam Á hải đảo
    chain = [NG] + PAC
    for j in range(len(PAC)):
        pr = ease((t - 0.25 - j * 0.45) / 0.55); draw_arrow(ax, chain[j], chain[j + 1], pr, bend=0.22)
        if pr >= 1: dot(ax, chain[j + 1], 70)
    pr = ease((t - 0.6) / 0.7); draw_arrow(ax, NG, ISL[0], pr, bend=-0.15)
    if pr >= 1: dot(ax, ISL[0], 70)
    pr = ease((t - 1.0) / 0.7); draw_arrow(ax, NG, ISL[1], pr, bend=0.12)
    if pr >= 1: dot(ax, ISL[1], 70)
    # 2) vào châu Á lục địa
    for j, (src, dst) in enumerate([(ISL[0], MAIN[0]), (ISL[0], MAIN[1]), (MAIN[0], MAIN[2])]):
        pr = ease((t - 3.40 - j * 0.45) / 0.7); draw_arrow(ax, src, dst, pr, bend=0.15 if j != 2 else -0.12)
        if pr >= 1: dot(ax, dst, 80)
    st = dict(color=INK, fontfamily='DejaVu Sans', zorder=9,
              path_effects=[pe.withStroke(linewidth=6, foreground='white', alpha=0.85)])
    ax.text(NG[0] + 1.2, NG[1] - 4.2, 'New Guinea', fontsize=30, fontweight='bold', **st)
    a1 = ease((t - 1.2) / 0.5)
    if a1 > 0: ax.text(160, 6.0, 'Thái Bình Dương', fontsize=28, fontstyle='italic', alpha=a1, **st)
    if asia_on > 0: ax.text(92, 30, 'Châu Á lục địa', fontsize=32, fontweight='bold', alpha=asia_on, **st)
    fig.savefig(f'{TMP}/f{i:04d}.png', dpi=100); plt.close(fig)

subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{TMP}/f%04d.png',
                '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-pix_fmt', 'yuv420p', '-r', str(FPS), OUT], check=True)
print('OK', OUT, N, 'frames')
