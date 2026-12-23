// Podcast Studio - v2.19.2: LÀM SẠCH FRAME CUỐI trước khi nối khung.
// Clip của Google Vids có sẵn ngôi sao mờ ở góc phải dưới. Nếu để nguyên, Veo vẽ lại ngôi sao cũ rồi Vids đóng thêm ngôi sao mới -> chồng logo.
// Chỉ sửa ẢNH KHUNG ĐẦU gửi cho Veo; clip bạn tải về không bị đụng tới.
// Mô hình (đo trên clip thật 1920x1080, cùng số liệu với bộ hậu kỳ series/config.json): O = (1 - a)*C + a*255.
(function (root) {
  "use strict";
  const M = { cx: 1740, cy: 899.5, r: 42, p: 0.6, w: 0.08, a0: 0.33, W: 1920, first: 0.06, min: 0.15 };
  function box(w, h, dx, dy) {
    const k = w / M.W, cx = (M.cx + dx) * k, cy = (M.cy + dy) * k, r = M.r * k, R = Math.ceil(r * 1.3 + 4 * k);
    const x0 = Math.floor(cx) - R, y0 = Math.floor(cy) - R, n = 2 * R;
    return x0 < 1 || y0 < 1 || x0 + n >= w || y0 + n >= h ? null : { cx, cy, r, x0, y0, n };
  }
  function shape(b) {                                   // hình ngôi sao 4 cánh, 0..1
    const s = new Float32Array(b.n * b.n);
    for (let y = 0; y < b.n; y++) for (let x = 0; x < b.n; x++) {
      const d = Math.pow(Math.abs(b.x0 + x - b.cx) / b.r, M.p) + Math.pow(Math.abs(b.y0 + y - b.cy) / b.r, M.p);
      s[y * b.n + x] = Math.max(0, Math.min(1, (1 - d) / M.w + 0.5));
    }
    return s;
  }
  function blur(a, n, sig) {
    const R = Math.ceil(sig * 3), k = []; let t = 0; for (let i = -R; i <= R; i++) { const v = Math.exp(-i * i / (2 * sig * sig)); k.push(v); t += v; }
    const pass = (src, hor) => { const o = new Float32Array(n * n);
      for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { let v = 0;
        for (let i = -R; i <= R; i++) { const q = Math.max(0, Math.min(n - 1, (hor ? x : y) + i)); v += k[i + R] * src[hor ? y * n + q : q * n + x]; } o[y * n + x] = v / t; }
      return o; };
    return pass(pass(a, true), false);
  }
  const high = (a, n, sig) => { const b = blur(a, n, sig), o = new Float32Array(a.length); let m = 0; for (let i = 0; i < a.length; i++) { o[i] = a[i] - b[i]; m += o[i]; } m /= a.length; for (let i = 0; i < o.length; i++) o[i] -= m; return o; };
  function corr(a, b) { let s = 0, p = 0, q = 0; for (let i = 0; i < a.length; i++) { s += a[i] * b[i]; p += a[i] * a[i]; q += b[i] * b[i]; } return s / (Math.sqrt(p * q) + 1e-9); }
  const gray = (d, w, b) => { const g = new Float32Array(b.n * b.n); for (let y = 0; y < b.n; y++) for (let x = 0; x < b.n; x++) { const i = ((b.y0 + y) * w + b.x0 + x) * 4; g[y * b.n + x] = (d[i] + d[i + 1] + d[i + 2]) / 3; } return g; };
  function find(d, w, h) {                               // dò lệch vài điểm ảnh
    let best = null; const sig = Math.max(1, 3 * w / M.W);
    for (let dy = -4; dy <= 4; dy += 2) for (let dx = -4; dx <= 4; dx += 2) {
      const b = box(w, h, dx, dy); if (!b) continue;
      const s = shape(b), sc = corr(high(gray(d, w, b), b.n, sig), high(s, b.n, sig));
      if (!best || sc > best.sc) best = { sc, b, s };
    }
    return best;
  }
  // img = { data, width, height } (RGBA). Sửa tại chỗ. Trả về { found, passes, before, after }
  function clean(img) {
    const d = img.data, w = img.width, h = img.height, sig = Math.max(1, 3 * w / M.W);
    let f = find(d, w, h); if (!f) return { found: false, passes: 0, before: 0, after: 0 };
    const before = f.sc; let passes = 0;
    while (f.sc > (passes ? M.min : M.first) && passes < 3) {                 // có thể đã chồng 2-3 lớp từ các lần nối trước
      const { b, s } = f, hs = high(s, b.n, sig), g = gray(d, w, b); let A = M.a0, bv = Infinity;
      for (let a = 0.10; a <= 0.60; a += 0.02) {
        const r = new Float32Array(g.length); for (let i = 0; i < g.length; i++) r[i] = (g[i] - 255 * a * s[i]) / (1 - a * s[i]);
        const v = Math.abs(corr(high(r, b.n, sig), hs)); if (v < bv) { bv = v; A = a; }
      }
      const n = b.n, out = [0, 1, 2].map(() => new Float32Array(n * n)), band = new Float32Array(n * n);
      for (let i = 0; i < n * n; i++) { const a = A * s[i], q = ((b.y0 + (i / n | 0)) * w + b.x0 + i % n) * 4; band[i] = s[i] > 0.03 && s[i] < 0.97 ? 1 : 0;
        for (let c = 0; c < 3; c++) out[c][i] = Math.max(0, Math.min(255, (d[q + c] - 255 * a) / (1 - a))); }
      const m = blur(band, n, 0.8), sm = out.map((o) => blur(o, n, 1.5));   // làm mềm viền mảnh còn sót
      for (let i = 0; i < n * n; i++) { const q = ((b.y0 + (i / n | 0)) * w + b.x0 + i % n) * 4, k = Math.min(1, m[i] * 1.5); for (let c = 0; c < 3; c++) d[q + c] = Math.round(out[c][i] * (1 - k) + sm[c][i] * k); }
      passes++; f = find(d, w, h);
    }
    return { found: passes > 0, passes, before, after: f.sc };
  }
  const C = { clean, MODEL: M };
  root.__psClean = C;
  if (typeof module !== "undefined" && module.exports) module.exports = C;
})(typeof window !== "undefined" ? window : globalThis);
