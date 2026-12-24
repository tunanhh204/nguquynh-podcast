// Podcast Studio - Rà soát chất lượng clip TRƯỚC KHI TẢI (QC) v2.0
// v2.0: thêm đứng hình giữa clip, khung cuối đen, sai thời lượng, khẩu hình người nói không động, rà khẩu hình cả khung 1 người
// Chạy hoàn toàn trong trình duyệt (không gửi dữ liệu đi đâu). Dùng được cả trong Node để kiểm thử.
//
// Rà soát 2 mặt:
//  TIẾNG  : có tiếng nói không · nói đủ/thiếu/thừa so với lời thoại · NÓI LẶP (so khớp MFCC + đếm âm tiết) ·
//           bị cắt cụt cuối clip · vào lời quá sớm · ngập ngừng giữa câu · vỡ tiếng
//  HÌNH   : khung đầu có giống ảnh gốc không · cuối clip có về lại tư thế/khung của ảnh gốc không (để NỐI CLIP KHỚP) ·
//           camera trôi/zoom · hình nhảy cảnh giữa clip · hình đứng yên · miệng có cử động theo tiếng và đúng người nói không
(function (root) {
  "use strict";
  const QC = {};

  // ------------------------------------------------------------------ hằng số
  const SR = 16000, FR = 400, HOP = 320, NFFT = 512, NMEL = 26, NCEP = 12;   // 20 ms/bước => 50 khung/giây
  const HS = HOP / SR;
  const GW = 96, GH = 54;                                                       // kích thước khung hình xám dùng để so sánh
  const TH = {
    wordsPerSecMin: 2.6, wordsPerSecMax: 4.8,     // tốc độ nói tiếng Việt hợp lý (từ/giây)
    repShort: { strong: 0.50, weak: 0.60 },       // cửa sổ 0,5s: khoảng cách DTW / trung vị của chính clip (đo trên video thật: tiếng khác nhau >= 0,64; lặp thật ~0,43)
    repLong: { strong: 0.55, weak: 0.70 },        // cửa sổ 1,0s (tiếng khác nhau >= 0,81; bản lặp kéo giãn 10% ~0,6)
    sylRatioHigh: 1.40, sylRatioLow: 0.60,        // số âm tiết phát hiện / số từ
    headWarn: 10, headFail: 18,                   // độ lệch hình so với ảnh gốc (0-255, trung bình tuyệt đối trên ảnh xám 96x54 đã làm mờ)
    afterMove: 1.0,
    tailWarn: 10, tailFail: 18,
    driftWarn: 0.02, driftFail: 0.045,
    listenWarn: 0.35, listenFail: 0.50, listenSyncWarn: 0.08, listenSyncFail: 0.18,           // v1.9: miệng NGƯỜI NGHE / miệng NGƯỜI NÓI (đo trên clip lỗi thật: nam nhép theo nữ = 0,69)
    f0FemaleFail: 155, f0FemaleWarn: 170,         // giọng nữ kỳ vọng >= ~170Hz (clip thật ~225Hz); giọng nam kỳ vọng <= ~175Hz
    f0MaleFail: 195, f0MaleWarn: 175,            // trôi camera: zoom hoặc dịch (tỉ lệ khung hình)
  };
  QC.TH = TH;

  // ------------------------------------------------------------------ FFT
  const _tw = {};
  function twiddle(n) {
    if (_tw[n]) return _tw[n];
    const cos = new Float32Array(n / 2), sin = new Float32Array(n / 2);
    for (let i = 0; i < n / 2; i++) { cos[i] = Math.cos((2 * Math.PI * i) / n); sin[i] = -Math.sin((2 * Math.PI * i) / n); }
    const rev = new Uint16Array(n); const bits = Math.log2(n);
    for (let i = 0; i < n; i++) { let r = 0; for (let b = 0; b < bits; b++) if (i & (1 << b)) r |= 1 << (bits - 1 - b); rev[i] = r; }
    return (_tw[n] = { cos, sin, rev });
  }
  function fft(re, im) {
    const n = re.length, { cos, sin, rev } = twiddle(n);
    for (let i = 0; i < n; i++) { const j = rev[i]; if (j > i) { let t = re[i]; re[i] = re[j]; re[j] = t; t = im[i]; im[i] = im[j]; im[j] = t; } }
    for (let size = 2; size <= n; size <<= 1) {
      const half = size >> 1, step = n / size;
      for (let i = 0; i < n; i += size) {
        for (let j = 0, k = 0; j < half; j++, k += step) {
          const a = i + j, b = a + half;
          const tr = re[b] * cos[k] - im[b] * sin[k], ti = re[b] * sin[k] + im[b] * cos[k];
          re[b] = re[a] - tr; im[b] = im[a] - ti; re[a] += tr; im[a] += ti;
        }
      }
    }
  }

  // ------------------------------------------------------------------ đặc trưng âm thanh (MFCC + mức to nhỏ)
  let _fb = null, _win = null, _dct = null;
  function init() {
    if (_fb) return;
    _win = new Float32Array(FR); for (let i = 0; i < FR; i++) _win[i] = 0.5 - 0.5 * Math.cos((2 * Math.PI * i) / (FR - 1));
    const mel = (f) => 2595 * Math.log10(1 + f / 700), imel = (m) => 700 * (Math.pow(10, m / 2595) - 1);
    const lo = mel(80), hi = mel(7600), bins = [];
    for (let i = 0; i < NMEL + 2; i++) bins.push(Math.floor(((NFFT + 1) * imel(lo + ((hi - lo) * i) / (NMEL + 1))) / SR));
    _fb = [];
    for (let m = 0; m < NMEL; m++) {
      const l = bins[m], c = bins[m + 1], r = bins[m + 2], ks = [], ws = [];
      for (let k = l; k < c; k++) { ks.push(k); ws.push((k - l) / Math.max(c - l, 1)); }
      for (let k = c; k < r; k++) { ks.push(k); ws.push((r - k) / Math.max(r - c, 1)); }
      _fb.push({ ks: Int32Array.from(ks), ws: Float32Array.from(ws) });
    }
    _dct = [];
    for (let c = 1; c <= NCEP; c++) { const row = new Float32Array(NMEL); for (let m = 0; m < NMEL; m++) row[m] = Math.cos((Math.PI * c * (m + 0.5)) / NMEL) * Math.sqrt(2 / NMEL); _dct.push(row); }
  }

  function features(x) {
    init();
    const n = Math.max(0, Math.floor((x.length - FR) / HOP) + 1);
    const db = new Float32Array(n), cep = new Float32Array(n * NCEP);
    const re = new Float32Array(NFFT), im = new Float32Array(NFFT), mel = new Float32Array(NMEL);
    for (let f = 0; f < n; f++) {
      const s = f * HOP; let e = 0;
      for (let i = 0; i < FR; i++) { const v = x[s + i]; e += v * v; re[i] = v * _win[i]; im[i] = 0; }
      for (let i = FR; i < NFFT; i++) { re[i] = 0; im[i] = 0; }
      db[f] = 20 * Math.log10(Math.sqrt(e / FR) + 1e-6);
      fft(re, im);
      for (let m = 0; m < NMEL; m++) { const { ks, ws } = _fb[m]; let a = 0; for (let q = 0; q < ks.length; q++) { const k = ks[q]; a += (re[k] * re[k] + im[k] * im[k]) * ws[q]; } mel[m] = Math.log(a + 1e-8); }
      for (let c = 0; c < NCEP; c++) { const row = _dct[c]; let a = 0; for (let m = 0; m < NMEL; m++) a += mel[m] * row[m]; cep[f * NCEP + c] = a; }
    }
    return { n, db, cep };
  }
  QC.features = features;

  const smooth = (a, k) => {            // trung bình trượt k điểm (k lẻ)
    const n = a.length, h = k >> 1, o = new Float32Array(n);
    for (let i = 0; i < n; i++) { let s = 0, c = 0; for (let j = Math.max(0, i - h); j <= Math.min(n - 1, i + h); j++) { s += a[j]; c++; } o[i] = s / c; }
    return o;
  };
  const pct = (a, p) => { const s = Float32Array.from(a).sort(); return s[Math.min(s.length - 1, Math.floor(p * s.length))]; };
  const median = (a) => { if (!a.length) return 0; const s = Float32Array.from(a).sort(); return s[s.length >> 1]; };

  // ------------------------------------------------------------------ tìm đoạn có tiếng nói
  function voiced(db) {
    const n = db.length, out = { segs: [], groups: [], floor: 0, peak: 0, thr: 0, sm: null };
    if (n < 10) return out;
    const sm = smooth(db, 3); out.sm = sm;
    const floor = pct(sm, 0.10), peak = pct(sm, 0.95); out.floor = floor; out.peak = peak;
    if (peak - floor < 10) return out;
    const thr = Math.min(Math.max(floor + 8, peak - 28), peak - 10); out.thr = thr;
    const runs = []; let i = 0;
    while (i < n) { if (sm[i] > thr) { let j = i; while (j < n && sm[j] > thr) j++; if (j - i >= 3) runs.push([i, j]); i = j; } else i++; }
    const merge = (gapSec, minSec) => {
      const gap = Math.round(gapSec / HS), m = [];
      for (const [s, e] of runs) { if (m.length && s - m[m.length - 1][1] <= gap) m[m.length - 1][1] = e; else m.push([s, e]); }
      return m.filter(([s, e]) => (e - s) * HS >= minSec).map(([s, e]) => [s * HS, e * HS]);
    };
    out.segs = merge(0.12, 0.10);     // cụm âm (nghỉ >= 0,12s tách riêng)
    out.groups = merge(0.40, 0.15);   // một lượt nói (nghỉ < 0,4s vẫn là một lượt)
    return out;
  }

  // ------------------------------------------------------------------ đếm âm tiết (đỉnh của đường bao năng lượng)
  function countSyllables(db, vo) {
    if (!vo.groups.length) return 0;
    const sm = smooth(db, 3), thr = vo.thr + 1.5, n = sm.length;   // đã hiệu chỉnh trên tiếng Việt thật: ~3,4–5,7 âm tiết/giây
    let cnt = 0, last = -99;
    for (let i = 2; i < n - 2; i++) {
      if (!(sm[i] > sm[i - 1] && sm[i] >= sm[i + 1] && sm[i] > thr)) continue;
      const t = i * HS;
      if (!vo.groups.some(([s, e]) => t >= s && t <= e)) continue;
      let lm = sm[i], rm = sm[i];
      for (let k = Math.max(0, i - 6); k <= i; k++) lm = Math.min(lm, sm[k]);
      for (let k = i; k <= Math.min(n - 1, i + 6); k++) rm = Math.min(rm, sm[k]);
      if (sm[i] - Math.max(lm, rm) < 1.5) continue;
      if (i - last < 3) continue;
      cnt++; last = i;
    }
    return cnt;
  }
  QC.countSyllables = countSyllables;

  // ------------------------------------------------------------------ phát hiện NÓI LẶP: so khớp hai đoạn bằng DTW trên MFCC
  function zwin(cep, s, L) {            // cửa sổ L khung, chuẩn hóa từng cột
    const o = new Float32Array(L * NCEP);
    for (let c = 0; c < NCEP; c++) {
      let m = 0; for (let i = 0; i < L; i++) m += cep[(s + i) * NCEP + c]; m /= L;
      let v = 0; for (let i = 0; i < L; i++) { const d = cep[(s + i) * NCEP + c] - m; v += d * d; } const sd = Math.sqrt(v / L) + 1e-6;
      for (let i = 0; i < L; i++) o[i * NCEP + c] = (cep[(s + i) * NCEP + c] - m) / sd;
    }
    return o;
  }
  function dtw(A, B, L, band) {
    const INF = 1e9, prev = new Float32Array(L + 1).fill(INF), cur = new Float32Array(L + 1).fill(INF);
    prev[0] = 0;
    for (let i = 1; i <= L; i++) {
      cur.fill(INF);
      const j0 = Math.max(1, i - band), j1 = Math.min(L, i + band);
      for (let j = j0; j <= j1; j++) {
        let d = 0; for (let c = 0; c < NCEP; c++) { const q = A[(i - 1) * NCEP + c] - B[(j - 1) * NCEP + c]; d += q * q; }
        const m = Math.min(prev[j], cur[j - 1], prev[j - 1]);
        cur[j] = Math.sqrt(d) + m;
      }
      prev.set(cur);
    }
    return prev[L] / (2 * L);
  }
  // Trả về cặp đoạn giống nhau nhất (không chồng nhau) và tỉ lệ so với mức giống nhau trung bình của chính clip này.
  function repeatScan(feat, vo, L, stepSec) {
    const n = feat.n, step = Math.max(1, Math.round(stepSec / HS));
    const isV = new Uint8Array(n);
    for (const [s, e] of vo.segs) for (let i = Math.floor(s / HS); i < Math.min(n, Math.ceil(e / HS)); i++) isV[i] = 1;
    let starts = [];
    for (let s = 0; s + L <= n; s += step) { let c = 0; for (let i = s; i < s + L; i++) c += isV[i]; if (c / L >= 0.75) starts.push(s); }
    if (starts.length < 4) return null;
    if (starts.length > 160) { const k = Math.ceil(starts.length / 160); starts = starts.filter((_, i) => i % k === 0); }
    const W = starts.map((s) => zwin(feat.cep, s, L)), band = Math.max(3, Math.round(L * 0.3));
    const all = []; let best = null;
    for (let i = 0; i < starts.length; i++) {
      for (let j = i + 1; j < starts.length; j++) {
        if (starts[j] - starts[i] < L + 3) continue;
        const d = dtw(W[i], W[j], L, band); all.push(d);
        if (!best || d < best.d) best = { d, a: starts[i], b: starts[j] };
      }
    }
    if (all.length < 6) return null;
    const med = median(all);
    return { ratio: best.d / (med + 1e-6), d: best.d, med, a0: best.a * HS, a1: (best.a + L) * HS, b0: best.b * HS, b1: (best.b + L) * HS, L: L * HS };
  }
  QC.repeatScan = repeatScan;

  // cao độ giọng nói (Hz) trung vị trên các đoạn có tiếng; null nếu không đủ khung hữu thanh
  function pitchStats(x, vo) {
    const FL = 640, HP = 320, LO = 40, HI = 229, f = [], ac = new Float32Array(HI + 2);
    for (const [s, e] of vo.segs) {
      const a = Math.floor(s * SR), b = Math.min(x.length, Math.floor(e * SR));
      for (let i = a; i + FL < b; i += HP) {
        let m = 0; for (let k = 0; k < FL; k++) m += x[i + k]; m /= FL;
        let e0 = 0; for (let k = 0; k < FL; k++) { const d = x[i + k] - m; e0 += d * d; }
        if (Math.sqrt(e0 / FL) < 0.01) continue;
        let best = 0;
        for (let lag = LO - 1; lag <= HI + 1; lag++) { let sum = 0; for (let k = 0; k < FL - lag; k++) sum += (x[i + k] - m) * (x[i + k + lag] - m); ac[lag] = sum; if (lag >= LO && lag <= HI && sum > best) best = sum; }
        if (best / e0 < 0.5) continue;
        let pick = 0;
        for (let lag = LO; lag <= HI; lag++) if (ac[lag] >= 0.9 * best && ac[lag] >= ac[lag - 1] && ac[lag] >= ac[lag + 1]) { pick = lag; break; }
        if (pick) f.push(SR / pick);
      }
    }
    if (f.length < 12) return null;
    f.sort((p, q) => p - q);
    return { med: f[Math.floor(f.length / 2)], p10: f[Math.floor(f.length * 0.1)], p90: f[Math.floor(f.length * 0.9)], n: f.length };
  }
  QC.pitchStats = pitchStats;

  // ------------------------------------------------------------------ báo cáo TIẾNG
  const lvlRank = { fail: 2, warn: 1, info: 0 };
  function words(text) { return (String(text || "").trim().match(/[^\s]+/g) || []).filter((w) => /[\p{L}\p{N}]/u.test(w)).length; }
  QC.words = words;

  function audioReport(x, ctx) {
    ctx = ctx || {};
    const dur = ctx.dur || x.length / SR, W = ctx.words || words(ctx.text);
    const feat = features(x), vo = voiced(feat.db);
    const issues = [], M = { dur: +dur.toFixed(2) };
    const add = (id, lvl, m, hint) => issues.push({ id, lvl, m, hint: hint || id });
    let peakAbs = 0, clip = 0; for (let i = 0; i < x.length; i++) { const a = Math.abs(x[i]); if (a > peakAbs) peakAbs = a; if (a > 0.98) clip++; }
    M.peakDb = +(20 * Math.log10(peakAbs + 1e-6)).toFixed(1);
    if (!vo.groups.length) {
      add("nospeech", "fail", "Không phát hiện tiếng nói trong clip.", "speak");
      return { issues, M, vo, feat };
    }
    const first = vo.groups[0][0], last = vo.groups[vo.groups.length - 1][1], span = last - first;
    const voicedSum = vo.segs.reduce((a, [s, e]) => a + (e - s), 0);
    Object.assign(M, { first: +first.toFixed(2), last: +last.toFixed(2), span: +span.toFixed(2), voiced: +voicedSum.toFixed(2), tail: +(dur - last).toFixed(2) });
    // --- độ dài lời nói so với lời thoại
    if (W >= 3) {
      const minD = W / TH.wordsPerSecMax, maxD = W / TH.wordsPerSecMin;
      M.words = W; M.expect = [+minD.toFixed(1), +maxD.toFixed(1)];
      M.rate = +(W / Math.max(span, 0.3)).toFixed(2);
      var tooLong = span > maxD * 1.15 + 0.6, tooShort = span < minD * 0.7 - 0.2;
      if (tooLong) add("too_long", "fail", `Lời nói dài ${span.toFixed(1)}s, lời thoại chỉ cần khoảng ${minD.toFixed(1)}–${maxD.toFixed(1)}s (${W} từ): nghi NÓI LẶP hoặc nói thừa.`, "once");
      if (tooShort) add("too_short", "fail", `Lời nói chỉ ${span.toFixed(1)}s, lời thoại cần khoảng ${minD.toFixed(1)}–${maxD.toFixed(1)}s (${W} từ): có thể bỏ sót từ.`, "complete");
      const syl = countSyllables(feat.db, vo); M.syl = syl; M.sylRatio = +(syl / W).toFixed(2);
      if (syl / W > TH.sylRatioHigh && W >= 5) add("syl_excess", tooLong ? "fail" : "warn", `Phát hiện ~${syl} âm tiết cho ${W} từ (tỉ lệ ${(syl / W).toFixed(2)}): nghi lặp từ/âm.`, "once");
      else if (syl / W < TH.sylRatioLow && W >= 6 && !tooShort) add("syl_low", "warn", `Chỉ ~${syl} âm tiết cho ${W} từ: nói quá nhanh/nuốt chữ hoặc thiếu từ.`, "complete");
    }
    // --- nói lặp (so khớp âm thanh trong chính clip)
    let rep = null;
    try {
      const r1 = repeatScan(feat, vo, 25, 0.10), r2 = repeatScan(feat, vo, 50, 0.20);
      const pick = [r1, r2].filter(Boolean);
      rep = pick.sort((a, b) => a.ratio - b.ratio)[0] || null;
      const T = (r) => (r.L > 0.9 ? TH.repLong : TH.repShort);
      const strong = pick.some((r) => r.ratio < T(r).strong), weak = pick.some((r) => r.ratio < T(r).weak);
      if (rep) M.repRatio = +rep.ratio.toFixed(2);
      if (rep && (strong || weak)) {
        const at = `${rep.a0.toFixed(1)}s ≈ ${rep.b0.toFixed(1)}s`;
        if (strong) add("repeat", (tooLong || (M.sylRatio && M.sylRatio > TH.sylRatioHigh)) ? "fail" : "warn", `Hai đoạn tiếng gần như giống hệt nhau (${at}): nghi NÓI LẶP.`, "once");
        else add("repeat_weak", "warn", `Hai đoạn tiếng khá giống nhau (${at}): có thể lặp từ.`, "once");
        M.repAt = [+rep.a0.toFixed(2), +rep.a1.toFixed(2), +rep.b0.toFixed(2), +rep.b1.toFixed(2)];
      }
    } catch (e) { /* bỏ qua */ }
    // --- biên đầu/cuối
    if (last > dur - 0.10) add("cut_end", "fail", "Lời nói bị cắt cụt ở cuối clip (vẫn đang nói khi clip kết thúc).", "finish");
    else if (last > dur - 0.35) add("late_end", "warn", `Nói xong sát cuối clip (còn ${(dur - last).toFixed(2)}s): khó cắt/nối mượt.`, "finish");
    if (first < 0.08) add("early_start", "warn", "Vào lời ngay từ khung đầu: dễ ăn mất phụ âm đầu khi cắt.", "start");
    if (first > 2.2) add("long_head", "warn", `Im lặng ${first.toFixed(1)}s trước khi nói (sẽ bị cắt bỏ khi dựng).`, "start");
    if (dur - last > 3.0) add("long_tail", "warn", `Im lặng ${(dur - last).toFixed(1)}s sau khi nói xong (sẽ bị cắt bỏ khi dựng).`, null);
    // --- ngập ngừng giữa câu
    let maxGap = 0;
    for (let i = 1; i < vo.groups.length; i++) maxGap = Math.max(maxGap, vo.groups[i][0] - vo.groups[i - 1][1]);
    M.maxGap = +maxGap.toFixed(2);
    if (maxGap > 1.3) add("pause_long", "warn", `Ngập ngừng ${maxGap.toFixed(1)}s giữa câu.`, null);
    if (clip / x.length > 0.005) add("clipping", "warn", "Tiếng bị vỡ (méo do quá to).", null);
    if (vo.peak < -48) add("quiet", "warn", "Tiếng quá nhỏ.", "speak");
    // v2.0: thời lượng clip phải khớp thời lượng đã yêu cầu (lệch nhiều = Vids không nhận cài đặt hoặc clip bị cắt)
    if (ctx.seconds > 0 && Math.abs(dur - ctx.seconds) > 1.6) { M.reqSec = +ctx.seconds; add("dur_mismatch", "warn", `Clip dài ${dur.toFixed(1)}s nhưng câu yêu cầu ${ctx.seconds}s.`, "finish"); }
    // --- đối chiếu prompt: giọng nói phải đúng giới tính người nói (nữ/nam)
    if (ctx.gender === "F" || ctx.gender === "M") {
      const P = pitchStats(x, vo);
      if (P) {
        M.f0 = Math.round(P.med); M.f0n = P.n;
        const want = ctx.gender === "F" ? "nữ" : "nam";
        if (ctx.gender === "F") {
          if (P.med < TH.f0FemaleFail) add("voice_gender", "fail", `Giọng trong clip nghe như NAM (cao độ ~${M.f0}Hz) nhưng prompt yêu cầu người nói là ${want}.`, "voice");
          else if (P.med < TH.f0FemaleWarn) add("voice_gender", "warn", `Giọng hơi trầm (~${M.f0}Hz) so với giọng ${want} theo prompt.`, "voice");
        } else {
          if (P.med > TH.f0MaleFail) add("voice_gender", "fail", `Giọng trong clip nghe như NỮ (cao độ ~${M.f0}Hz) nhưng prompt yêu cầu người nói là ${want}.`, "voice");
          else if (P.med > TH.f0MaleWarn) add("voice_gender", "warn", `Giọng hơi cao (~${M.f0}Hz) so với giọng ${want} theo prompt.`, "voice");
        }
      }
    }
    return { issues, M, vo, feat };
  }
  QC.audioReport = audioReport;

  // ------------------------------------------------------------------ hình ảnh: so sánh khung xám nhỏ
  function blur3(a, w, h) {
    const o = new Float32Array(w * h);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      let s = 0, c = 0;
      for (let dy = -1; dy <= 1; dy++) { const yy = y + dy; if (yy < 0 || yy >= h) continue; for (let dx = -1; dx <= 1; dx++) { const xx = x + dx; if (xx < 0 || xx >= w) continue; s += a[yy * w + xx]; c++; } }
      o[y * w + x] = s / c;
    }
    return o;
  }
  function grad(a, w, h) {
    const o = new Float32Array(w * h);
    for (let y = 1; y < h - 1; y++) for (let x = 1; x < w - 1; x++) { const gx = a[y * w + x + 1] - a[y * w + x - 1], gy = a[(y + 1) * w + x] - a[(y - 1) * w + x]; o[y * w + x] = Math.sqrt(gx * gx + gy * gy); }
    return o;
  }
  function mad(a, b) { let s = 0; for (let i = 0; i < a.length; i++) s += Math.abs(a[i] - b[i]); return s / a.length; }
  QC.frameDiff = mad;
  function bgDiff(a, b) {              // trung bình 70% điểm ảnh ít khác nhất: bỏ qua người đang cử động, chỉ bắt thay đổi toàn cảnh
    const d = new Float32Array(a.length); for (let i = 0; i < a.length; i++) d[i] = Math.abs(a[i] - b[i]);
    d.sort(); let s = 0; const k = Math.floor(d.length * 0.7); for (let i = 0; i < k; i++) s += d[i]; return s / k;
  }
  // ước lượng zoom (s) và dịch (tx, ty tính theo điểm ảnh) giữa 2 khung: ảnh cur -> ảnh ref. Cạnh/gradient, chi phí chặn trên để không bị người cử động đánh lừa.
  function estimateWarp(ref, cur, w, h) {
    w = w || GW; h = h || GH;
    const R = grad(blur3(ref, w, h), w, h), C = grad(blur3(cur, w, h), w, h), cx = (w - 1) / 2, cy = (h - 1) / 2;
    const cost = (s, tx, ty) => {
      let sum = 0, cnt = 0;
      for (let y = 0; y < h; y++) {
        const sy = (y - cy - ty) / s + cy; if (sy < 0 || sy > h - 1) continue; const y0 = Math.min(Math.floor(sy), h - 2), fy = sy - y0;
        for (let x = 0; x < w; x++) {
          const sx = (x - cx - tx) / s + cx; if (sx < 0 || sx > w - 1) continue; const x0 = Math.min(Math.floor(sx), w - 2), fx = sx - x0;
          const v = C[y0 * w + x0] * (1 - fx) * (1 - fy) + C[y0 * w + x0 + 1] * fx * (1 - fy) + C[(y0 + 1) * w + x0] * (1 - fx) * fy + C[(y0 + 1) * w + x0 + 1] * fx * fy;
          const d = Math.abs(R[y * w + x] - v); sum += d > 25 ? 25 : d; cnt++;
        }
      }
      return cnt < w * h * 0.6 ? 1e9 : sum / cnt;
    };
    const c0 = cost(1, 0, 0); let best = { c: c0, s: 1, tx: 0, ty: 0 };
    for (let s = 0.92; s <= 1.0801; s += 0.02) for (let tx = -8; tx <= 8; tx += 2) for (let ty = -6; ty <= 6; ty += 2) { const c = cost(s, tx, ty); if (c < best.c) best = { c, s, tx, ty }; }
    let ds = 0.01, dt = 1;
    for (let it = 0; it < 3; it++) {
      let b = best;
      for (const a of [-1, 0, 1]) for (const bb of [-1, 0, 1]) for (const e of [-1, 0, 1]) { const c = cost(best.s + a * ds, best.tx + bb * dt, best.ty + e * dt); if (c < b.c) b = { c, s: best.s + a * ds, tx: best.tx + bb * dt, ty: best.ty + e * dt }; }
      best = b; ds /= 2; dt /= 2;
    }
    return { s: best.s, tx: best.tx / w, ty: best.ty / h, cost: best.c, cost0: c0 };
  }
  QC.estimateWarp = estimateWarp;

  function corr(a, b) {
    const n = Math.min(a.length, b.length); if (n < 4) return 0;
    let ma = 0, mb = 0; for (let i = 0; i < n; i++) { ma += a[i]; mb += b[i]; } ma /= n; mb /= n;
    let sa = 0, sb = 0, sab = 0; for (let i = 0; i < n; i++) { const x = a[i] - ma, y = b[i] - mb; sa += x * x; sb += y * y; sab += x * y; }
    return sa < 1e-9 || sb < 1e-9 ? 0 : sab / Math.sqrt(sa * sb);
  }

  // ------------------------------------------------------------------ báo cáo HÌNH
  // fr: [{t, g(Float32Array GWxGH, đã làm mờ)}], ref: Float32Array hoặc null, au: kết quả audioReport (hoặc null)
  function videoReport(fr, ref, au, ctx) {
    ctx = ctx || {};
    const issues = [], M = {}, add = (id, lvl, m, hint) => issues.push({ id, lvl, m, hint: hint || id });
    if (fr.length < 4) return { issues, M };
    const dur = ctx.dur || fr[fr.length - 1].t;
    const sp = au && au.M && au.M.first != null ? [au.M.first, au.M.last] : null;
    // 1) hình nhảy cảnh / đứng yên
    const jumps = []; let dmax = 0;
    for (let i = 1; i < fr.length; i++) jumps.push(bgDiff(fr[i - 1].g, fr[i].g));
    const jm = median(jumps) + 0.3;
    let jmax = 0, jat = 0; jumps.forEach((v, i) => { if (v > jmax) { jmax = v; jat = fr[i + 1].t; } });
    M.jump = +jmax.toFixed(1);
    if (jmax > Math.max(12, jm * 6)) add("scene_jump", "fail", `Hình bị nhảy/cắt cảnh đột ngột quanh ${jat.toFixed(1)}s.`, "stable");
    for (const f of fr) dmax = Math.max(dmax, mad(fr[0].g, f.g));
    M.motion = +dmax.toFixed(1);
    if (sp && sp[1] - sp[0] > 1.5 && dmax < 0.8) add("frozen", "fail", "Hình gần như đứng yên suốt clip trong khi có tiếng nói.", "alive");
    // v2.0: ĐỨNG HÌNH giữa clip: một chuỗi khung giống hệt nhau dài >= 0,9s trong lúc đang nói (clip vẫn chạy tiếng nhưng hình treo)
    else if (sp) {
      let runS = null, best = 0, at = 0;
      for (let i = 1; i < fr.length; i++) {
        const still = mad(fr[i - 1].g, fr[i].g) < 0.12 && fr[i].t >= sp[0] && fr[i - 1].t <= sp[1];
        if (still) { if (runS == null) runS = fr[i - 1].t; const L = fr[i].t - runS; if (L > best) { best = L; at = runS; } } else runS = null;
      }
      M.freeze = +best.toFixed(2);
      if (best >= 0.9 && dmax >= 0.8) add("freeze_mid", "fail", `Hình bị đứng ${best.toFixed(1)}s quanh ${at.toFixed(1)}s trong lúc đang nói.`, "alive");
    }
    // v2.0: KHUNG CUỐI bị đen / mất hình (sẽ lộ khi nối clip)
    const lum = (g) => { let s = 0; for (let i = 0; i < g.length; i++) s += g[i]; return s / g.length; };
    const L0 = lum(fr[0].g), L1 = lum(fr[fr.length - 1].g); M.lumEnd = +L1.toFixed(1);
    if (L1 < 14 && L0 > 35) add("end_black", "fail", "Khung cuối gần như đen (mất hình ở cuối clip).", "settle");
    // v2.19.14: khuôn kết: dứt lời là mọi người đứng yên. Đo mức cử động lớn nhất từ 0,25 giây sau lời đến hết clip.
    if (sp) {
      const af = fr.filter((f) => f.t >= sp[1] + 0.25);
      if (af.length >= 2) {
        const mv = Math.max(...af.map((f) => mad(f.g, af[0].g))); M.after = +mv.toFixed(2);
        if (mv > TH.afterMove) add("after_move", "warn", `Còn cử động ${(dur - sp[1]).toFixed(1)}s sau khi dứt lời (mức ${mv.toFixed(1)}): đoạn này sẽ bị cắt khi nối và dựng.`, "settle");
      }
    }
    // 2) camera trôi / zoom so với khung đầu
    const idx = [0.25, 0.5, 0.75, 1].map((q) => Math.min(fr.length - 1, Math.round(q * (fr.length - 1))));
    let dz = 0, dsh = 0;
    for (const i of idx) { const e = estimateWarp(fr[0].g, fr[i].g); if (e.cost0 - e.cost > 0.25) { dz = Math.max(dz, Math.abs(e.s - 1)); dsh = Math.max(dsh, Math.abs(e.tx), Math.abs(e.ty)); } }
    M.driftZoom = +(dz * 100).toFixed(1); M.driftShift = +(dsh * 100).toFixed(1);
    const dd = Math.max(dz, dsh);
    if (dd > TH.driftFail) add("drift", "fail", `Camera trôi/zoom ${(dd * 100).toFixed(1)}% so với khung đầu (khung hình bị chệch khi nối).`, "stable");
    else if (dd > TH.driftWarn) add("drift", "warn", `Camera hơi trôi/zoom ${(dd * 100).toFixed(1)}% so với khung đầu.`, "stable");
    // 3) khớp với ảnh gốc: đầu clip và cuối clip (quyết định chỗ nối có mượt không)
    if (ref) {
      const rr = ref, dRef = fr.map((f) => ({ t: f.t, d: mad(f.g, rr) }));
      const headEnd = Math.min(sp ? Math.max(sp[0], 0.3) : 0.6, 1.0);
      const head = dRef.filter((x) => x.t <= headEnd).map((x) => x.d), tail0 = Math.max(sp ? sp[1] + 0.1 : dur - 1.0, dur - 1.5);
      let tail = dRef.filter((x) => x.t >= tail0).map((x) => x.d); if (tail.length < 2) tail = dRef.slice(-3).map((x) => x.d);
      const h = head.length ? Math.min(...head) : null, tl = Math.min(...tail);
      M.tailRef = +tl.toFixed(1);
      if (h != null) {
        M.headRef = +h.toFixed(1);
        if (h > TH.headFail) add("head_ref", "fail", `Khung đầu khác ảnh gốc nhiều (độ lệch ${h.toFixed(1)}): sai bối cảnh/nhân vật.`, "stable");
        else if (h > TH.headWarn) add("head_ref", "warn", `Khung đầu lệch ảnh gốc (${h.toFixed(1)}).`, "stable");
      }
      if (tl > TH.tailFail) add("tail_ref", "fail", `Cuối clip lệch tư thế/khung hình so với ảnh gốc (${tl.toFixed(1)}): khó nối khớp với clip sau.`, "settle");
      else if (tl > TH.tailWarn) add("tail_ref", "warn", `Cuối clip hơi lệch tư thế so với ảnh gốc (${tl.toFixed(1)}): chỗ nối có thể bị nhảy.`, "settle");
    } else {
      // không có ảnh gốc: so khung cuối với khung đầu của chính clip
      const tl = Math.min(...fr.slice(-3).map((f) => mad(f.g, fr[0].g))); M.tailSelf = +tl.toFixed(1);
      if (tl > TH.tailFail + 4) add("tail_ref", "warn", `Cuối clip khác khung đầu nhiều (${tl.toFixed(1)}): chỗ nối có thể bị nhảy.`, "settle");
    }
    // 4) miệng có cử động theo tiếng, đúng người nói? (nửa trái/phải khung hình)
    if (au && au.feat && sp && ctx.speaker && fr.length > 12) {
      const left = ctx.side === "R" ? "B" : "A";                         // người đứng bên trái khung hình
      const spkLeft = ctx.speaker === left;
      const envAt = (t) => { const i = Math.min(au.feat.db.length - 1, Math.max(0, Math.round(t / HS))); return au.feat.db[i]; };
      const mL = [], mR = [], env = [];
      for (let i = 1; i < fr.length; i++) {
        let sl = 0, sr = 0, nl = 0, nr = 0; const a = fr[i - 1].g, b = fr[i].g;
        for (let y = 0; y < GH; y++) for (let x = 0; x < GW; x++) { const d = Math.abs(a[y * GW + x] - b[y * GW + x]); if (x < GW / 2) { sl += d; nl++; } else { sr += d; nr++; } }
        mL.push(sl / nl); mR.push(sr / nr);
        const t0 = fr[i - 1].t, t1 = fr[i].t; let e = 0, c = 0; for (let t = t0; t < t1; t += HS) { e += envAt(t); c++; } env.push(c ? e / c : envAt(t1));
      }
      const ms = spkLeft ? mL : mR, mo = spkLeft ? mR : mL;
      const cs = corr(ms, env), co = corr(mo, env); M.lipSpk = +cs.toFixed(2); M.lipOther = +co.toFixed(2);
      if (co > 0.35 && co > cs + 0.25) add("wrong_speaker", "warn", `Người nghe cử động nhiều hơn người nói (tương quan ${co.toFixed(2)} so với ${cs.toFixed(2)}): có thể sai người nói.`, "lips");
      else if (cs < -0.15 && co < 0.1 && sp[1] - sp[0] > 2.5) add("lips_still", "info", "Miệng người nói ít cử động theo tiếng (chỉ để tham khảo).", null);
    }
    // 5) v1.9: NGƯỜI NGHE phải khép miệng. Đo mức cử động vùng đầu/vai (60% phía trên) của mỗi nửa khung: trung bình các điểm ảnh đổi nhiều nhất (miệng, mắt),
    //    rồi so người nghe / người nói trong khoảng có tiếng. Clip lỗi thật (nam nhép theo lời nữ) cho tỉ lệ 0,69.
    if (au && sp && ctx.speaker && fr.length > 12) {
      const left = ctx.side === "R" ? "B" : "A", spkLeft = ctx.speaker === left;
      const rows = Math.floor(GH * 0.6), k = Math.max(1, Math.floor((GW / 2) * rows * 0.08));
      const sL = [], sR = [];
      for (let i = 1; i < fr.length; i++) {
        const t = fr[i].t; if (t < sp[0] - 0.1 || t > sp[1] + 0.1) continue;
        const dl = [], dr = [], a = fr[i - 1].g, b = fr[i].g;
        for (let y = 0; y < rows; y++) for (let x = 0; x < GW; x++) { const d = Math.abs(a[y * GW + x] - b[y * GW + x]); (x < GW / 2 ? dl : dr).push(d); }
        dl.sort((p, q) => q - p); dr.sort((p, q) => q - p);
        let ml = 0, mr = 0; for (let j = 0; j < k; j++) { ml += dl[j]; mr += dr[j]; }
        sL.push(ml / k); sR.push(mr / k);
      }
      if (sL.length >= 6) {
        const avg = (a) => a.reduce((p, q) => p + q, 0) / a.length;
        const spk = avg(spkLeft ? sL : sR), lis = avg(spkLeft ? sR : sL);
        M.spkMotion = +spk.toFixed(2);
        if (spk < 0.5 && sp[1] - sp[0] > 1.5) add("lipsync", "warn", "Mặt/miệng người nói gần như không cử động trong khi có tiếng: khẩu hình không khớp lời thoại.", "lips");
        if (spk > 1.0) {
          const ratio = lis / spk; M.listenRatio = +ratio.toFixed(2);
          // v2.19.4: cử động nhiều chưa phải nhép miệng (gật đầu, chớp mắt, cười cũng tính). Chỉ là lỗi khi cử động ĐI THEO nhịp tiếng nói.
          // Đo trên 14 clip thật có người nghe khép miệng: người nói 0,25–0,66; người nghe luôn dưới 0.
          const sync = M.lipOther == null ? 1 : M.lipOther, pct = Math.round(ratio * 100);
          if (ratio >= TH.listenFail && sync >= TH.listenSyncFail) add("listener_talks", "fail", `Người NGHE cử động theo đúng nhịp lời nói (mức cử động ${pct}%, khớp nhịp ${sync.toFixed(2)}): nghi nhép miệng theo người kia.`, "lips");
          else if (ratio >= TH.listenWarn && sync >= TH.listenSyncWarn) add("listener_talks", "warn", `Người nghe cử động hơi theo nhịp lời nói (mức cử động ${pct}%, khớp nhịp ${sync.toFixed(2)}): có thể đang mấp máy.`, "lips");
          else if (ratio >= TH.listenFail) add("listener_moves", "info", `Người nghe cử động nhiều (${pct}%) nhưng không theo nhịp lời nói: không tính là nhép miệng.`, null);
        }
      }
    }
    // 6) v2.0: khung 1 người (trung/cận cảnh người nói): mặt phải cử động khi có tiếng (khẩu hình), và cử động theo nhịp tiếng
    if (au && au.feat && sp && ctx.single && fr.length > 12 && sp[1] - sp[0] > 1.5) {
      const rows = Math.floor(GH * 0.7), x0 = Math.floor(GW * 0.2), x1 = Math.ceil(GW * 0.8), k = Math.max(1, Math.floor((x1 - x0) * rows * 0.06));
      const mv = [], env = [], envAt = (t) => au.feat.db[Math.min(au.feat.db.length - 1, Math.max(0, Math.round(t / HS)))];
      for (let i = 1; i < fr.length; i++) {
        const t = fr[i].t; if (t < sp[0] - 0.1 || t > sp[1] + 0.1) continue;
        const d = [], a = fr[i - 1].g, b = fr[i].g;
        for (let y = 0; y < rows; y++) for (let x = x0; x < x1; x++) d.push(Math.abs(a[y * GW + x] - b[y * GW + x]));
        d.sort((p, q) => q - p); let m = 0; for (let j = 0; j < k; j++) m += d[j];
        mv.push(m / k); env.push(envAt(t));
      }
      if (mv.length >= 6) {
        const avg = mv.reduce((p, q) => p + q, 0) / mv.length; M.spkMotion = +avg.toFixed(2); M.lipSpk = +corr(mv, env).toFixed(2);
        if (avg < 0.7) add("lipsync", "warn", "Mặt/miệng người nói gần như không cử động trong khi có tiếng: khẩu hình không khớp lời thoại.", "lips");
      }
    }
    return { issues, M };
  }
  QC.videoReport = videoReport;

  // ------------------------------------------------------------------ tổng hợp
  function summarize(list, M) {
    const fails = list.filter((i) => i.lvl === "fail").length, warns = list.filter((i) => i.lvl === "warn").length;
    const SOFT = new Set(["late_end", "early_start", "long_head", "long_tail", "pause_long", "after_move"]);   // lưu ý chỉ liên quan nhịp cắt/nối
    const soft = list.filter((i) => i.lvl === "warn" && SOFT.has(i.id)).length;
    let score = 100 - 35 * fails - 10 * (warns - soft) - 3 * soft;
    if (M && M.tailRef > TH.tailWarn) score -= Math.min(15, (M.tailRef - TH.tailWarn) * 1.2);
    if (M && M.headRef > TH.headWarn) score -= Math.min(15, (M.headRef - TH.headWarn) * 1.2);
    score = Math.max(0, Math.round(score));
    return { verdict: fails ? "fail" : warns ? "warn" : "ok", score, fails, warns };
  }
  const HINTS = {
    once: "IMPORTANT: The speaker says the line exactly ONCE, from the first word to the last. Never repeat, echo, stutter or restart any word or phrase.",
    complete: "IMPORTANT: The speaker says the COMPLETE line, every single word, clearly and in order. Do not skip or swallow any word.",
    finish: "IMPORTANT: The speaker finishes the last word at least 1 second before the clip ends, then closes the mouth and stays still until the end.",
    start: "IMPORTANT: The speaker starts talking about 0.4 seconds after the clip begins, not on the very first frame.",
    stable: "IMPORTANT: The camera is completely frozen on a locked tripod. Keep the exact framing, the people's positions and the room identical to the first frame for the whole clip. One continuous take, no cuts.",
    settle: "IMPORTANT: The last word is the end of all action: lips close and everyone holds completely still, like a photo, until the final frame.",
    lips: "IMPORTANT: Only the speaker's lips move with the words. The listener keeps the lips completely closed and still for the whole clip, only a gentle closed-mouth smile and slight nods. The listener never mouths, repeats, echoes or lip-syncs any word of the speaker.",
    voice: "IMPORTANT: Only the assigned speaker talks, with that person's own voice (female speaker = female voice, male speaker = male voice). Nobody else speaks, hums or lip-syncs.",
    speak: "IMPORTANT: The speaker clearly says the line aloud in Vietnamese; the audio contains clear speech at normal volume.",
    alive: "IMPORTANT: Both people move naturally (breathing, small gestures, blinking); the video is never frozen.",
  };
  QC.HINTS = HINTS;
  QC.hintsFor = (issues, onlyFail) => {
    const seen = [], out = [];
    for (const i of issues) { if (onlyFail && i.lvl !== "fail") continue; if (i.hint && HINTS[i.hint] && !seen.includes(i.hint)) { seen.push(i.hint); out.push(HINTS[i.hint]); } }
    return out.join(" ");
  };
  QC.combine = (au, vi) => {
    const issues = [...(au ? au.issues : []), ...(vi ? vi.issues : [])].sort((a, b) => lvlRank[b.lvl] - lvlRank[a.lvl]);
    const M = Object.assign({}, au && au.M, vi && vi.M);
    return Object.assign({ issues, M }, summarize(issues, M));
  };

  // ------------------------------------------------------------------ phần chạy trong trình duyệt
  async function decodeAudio(buf) {
    const AC = root.OfflineAudioContext || root.webkitOfflineAudioContext;
    const ac = new AC(1, SR, SR);
    const ab = await ac.decodeAudioData(buf.slice(0));
    const n = ab.length, o = new Float32Array(n), ch = ab.numberOfChannels;
    for (let c = 0; c < ch; c++) { const d = ab.getChannelData(c); for (let i = 0; i < n; i++) o[i] += d[i] / ch; }
    return { x: o, dur: ab.duration, sr: ab.sampleRate };
  }

  function loadVideo(blob) {
    return new Promise((res, rej) => {
      const v = document.createElement("video"); v.muted = true; v.preload = "auto"; v.playsInline = true;
      const url = URL.createObjectURL(blob); v.src = url;
      const to = setTimeout(() => rej(new Error("video không tải được (quá thời gian)")), 15000);
      v.onloadeddata = () => { clearTimeout(to); res({ v, url }); };
      v.onerror = () => { clearTimeout(to); rej(new Error("trình duyệt không mở được video để rà soát hình")); };
    });
  }
  function seek(v, t) {
    return new Promise((res) => {
      let done = false; const fin = () => { if (!done) { done = true; v.removeEventListener("seeked", fin); res(); } };
      v.addEventListener("seeked", fin); setTimeout(fin, 3500);
      v.currentTime = Math.max(0, Math.min(t, (v.duration || t) - 0.03));
    });
  }
  function toGray(src, sw, sh) {          // cắt giữa theo 16:9 rồi thu nhỏ GWxGH, ảnh xám làm mờ nhẹ
    const cv = document.createElement("canvas"); cv.width = GW; cv.height = GH;
    const c = cv.getContext("2d", { willReadFrequently: true });
    const target = GW / GH; let cw = sw, ch = sh, cx = 0, cy = 0;
    if (sw / sh > target) { cw = sh * target; cx = (sw - cw) / 2; } else { ch = sw / target; cy = (sh - ch) / 2; }
    c.drawImage(src, cx, cy, cw, ch, 0, 0, GW, GH);
    const d = c.getImageData(0, 0, GW, GH).data, g = new Float32Array(GW * GH);
    for (let i = 0; i < g.length; i++) g[i] = 0.299 * d[i * 4] + 0.587 * d[i * 4 + 1] + 0.114 * d[i * 4 + 2];
    return blur3(g, GW, GH);
  }
  async function loadRef(url) {
    if (!url) return null;
    return new Promise((res) => { const im = new Image(); im.onload = () => { try { res(toGray(im, im.naturalWidth, im.naturalHeight)); } catch (_) { res(null); } }; im.onerror = () => res(null); im.src = url; });
  }
  async function sampleFrames(blob, dur, stepSec) {
    const { v, url } = await loadVideo(blob);
    try {
      const D = Math.min(dur || v.duration, v.duration || dur), ts = [0, 0.06];
      for (let t = stepSec; t < D - 0.2; t += stepSec) ts.push(+t.toFixed(3));
      ts.push(Math.max(0, D - 0.25), Math.max(0, D - 0.12), Math.max(0, D - 0.04));
      const uniq = [...new Set(ts.map((t) => +t.toFixed(3)))].sort((a, b) => a - b), out = [];
      for (const t of uniq) { await seek(v, t); out.push({ t, g: toGray(v, v.videoWidth, v.videoHeight) }); }
      return out;
    } finally { URL.revokeObjectURL(url); v.removeAttribute("src"); v.load(); }
  }

  // blob -> báo cáo. ctx: {text, words, speaker, side, refUrl, video(true/false)}
  QC.analyzeBlob = async function (blob, ctx, onStage) {
    ctx = ctx || {}; const t0 = Date.now(), stage = onStage || (() => {});
    let au = null, vi = null; const notes = [];
    stage("Đang giải mã âm thanh...");
    try {
      const buf = await blob.arrayBuffer(); const { x, dur } = await decodeAudio(buf);
      ctx.dur = dur; au = audioReport(x, ctx);
    } catch (e) { notes.push("Không rà soát được tiếng: " + e.message); }
    if (ctx.video !== false) {
      stage("Đang rà soát hình ảnh...");
      try {
        const frames = await sampleFrames(blob, ctx.dur, 0.15), ref = await loadRef(ctx.refUrl);
        vi = videoReport(frames, ref, au, ctx);
        if (!ref) notes.push("Chưa có ảnh khung đầu trong panel: bỏ qua so khớp với ảnh gốc.");
      } catch (e) { notes.push("Không rà soát được hình: " + e.message); }
    }
    const r = QC.combine(au, vi); r.notes = notes; r.ms = Date.now() - t0;
    r.audioOk = !!au; r.videoOk = !!vi; r.wantVideo = ctx.video !== false;   // v2.0: đặt TRƯỚC checklist (bản cũ đặt sau nên mục tiếng/hình luôn hiện "?")
    r.checks = QC.checklist(r, ctx);
    return r;
  };

  // Bảng ĐỐI CHIẾU prompt <-> clip thật: mỗi mục = một điều prompt yêu cầu, ok = clip đã đáp ứng chưa (null = không kiểm tra được)
  QC.checklist = function (r, ctx) {
    const has = (...ids) => r.issues.filter((i) => ids.includes(i.id) && i.lvl !== "info");
    const bad = (...ids) => has(...ids).some((i) => i.lvl === "fail");
    const M = r.M || {}, out = [];
    const who = ctx.gender === "F" ? "nữ" : ctx.gender === "M" ? "nam" : "";
    out.push({ k: "Có tiếng nói đúng lời thoại, đủ & không lặp", ok: r.audioOk ? !has("nospeech", "syl_excess", "syl_low", "repeat", "repeat_weak", "too_short", "too_long", "cut_end").length : null });
    if (ctx.seconds) out.push({ k: "Thời lượng clip khớp yêu cầu (" + ctx.seconds + "s)", ok: r.audioOk ? !has("dur_mismatch").length : null, d: M.dur != null ? M.dur + "s" : "" });
    if (who) out.push({ k: "Giọng đúng giới tính người nói (" + who + ")", ok: M.f0 != null ? !has("voice_gender").length : null, d: M.f0 != null ? "~" + M.f0 + "Hz" : "" });
    if (ctx.speaker) out.push({ k: "Chỉ người nói mấp máy, người nghe khép miệng", ok: M.listenRatio != null ? !has("listener_talks", "wrong_speaker").length : null, d: M.listenRatio != null ? "nghe/nói = " + M.listenRatio : "" });
    if (r.videoOk) {
      out.push({ k: "Khung hình/bối cảnh/nhân vật khớp ảnh gốc", ok: M.headRef != null ? !has("head_ref").length : null, d: M.headRef != null ? "lệch " + M.headRef : "" });
      out.push({ k: "Camera cố định, không cắt cảnh, hình có chuyển động", ok: !has("drift", "scene_jump", "frozen").length });
      out.push({ k: "Không đứng hình giữa clip, khung cuối không đen", ok: !has("freeze_mid", "end_black").length, d: M.freeze != null ? "đứng lâu nhất " + M.freeze + "s" : "" });
      out.push({ k: "Người nói có khẩu hình theo tiếng", ok: M.spkMotion != null ? !has("lipsync").length : null, d: M.spkMotion != null ? "cử động " + M.spkMotion : "" });
    }
    return out;
  };

  QC.decodeAudio = decodeAudio;
  QC.GW = GW; QC.GH = GH; QC.HS = HS; QC.SR = SR;
  root.__psQC = QC;
  if (typeof module !== "undefined" && module.exports) module.exports = QC;
})(typeof window !== "undefined" ? window : globalThis);
