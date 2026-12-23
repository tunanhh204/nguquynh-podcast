// Podcast Studio - RÀ SOÁT prompts.json TRƯỚC KHI TẠO VIDEO v2.0 (dùng chung: content script + kiểm thử Node)
// Kiểm tra: số thứ tự, lời thoại, nhân vật (A/B + giới tính giọng), loại cảnh, thời lượng so với số từ, prompt (có lời thoại, có giới tính,
// cụm SINGLE-SPEAKER sai cỡ cảnh), cỡ cảnh, cường độ, prompt trùng, liên kết giữa các cảnh.
// review(items) -> { ok, errors, warnings, info, fixable }   ·   autofix(items) -> { items, applied }
(function (root) {
  "use strict";
  const V = {};
  const P = root.__psPolicy || (typeof require !== "undefined" ? require("./policy.js") : null);
  const genderOf = P ? P.genderOf : () => "";
  const SHOTS = ["wide", "mcu", "cu", "close", "auto", ""];   // v2.0.1: bỏ trung cảnh; "mcu" (JSON cũ) được đổi thành cận cảnh
  const KINDS = ["PODCAST", "EVIDENCE"];
  const RATE_MAX = 4.8, RATE_MIN = 2.6, SEC_MAX = 10, SEC_MIN = 2;
  const words = (t) => (String(t || "").trim().match(/[^\s]+/g) || []).filter((w) => /[\p{L}\p{N}]/u.test(w)).length;
  V.words = words;
  const normW = (t) => String(t || "").normalize("NFC").toLowerCase().replace(/[^\p{L}\p{N}\s]/gu, " ").split(/\s+/).filter(Boolean);
  const isObj = (x) => x && typeof x === "object" && !Array.isArray(x);

  function castOf(items) {
    const tally = {};
    items.forEach((x) => {
      if (!isObj(x) || (x.kind || "PODCAST") !== "PODCAST") return;
      const s = String(x.speaker || "").trim().toUpperCase(), g = genderOf(x.prompt);
      if (!s || !g) return;
      tally[s] = tally[s] || { F: 0, M: 0 }; tally[s][g]++;
    });
    const cast = {};
    for (const s in tally) { const t = tally[s]; if (t.F !== t.M) cast[s] = t.F > t.M ? "F" : "M"; }
    return { cast, tally };
  }
  V.castOf = castOf;
  const estSec = (w) => Math.max(4, Math.min(SEC_MAX, Math.ceil(w / 3.4 + 1.4)));

  V.review = function (items) {
    const errors = [], warnings = [], add = (arr, n, code, m, fix) => arr.push({ n, code, m, fix: !!fix });
    const E = (n, c, m, f) => add(errors, n, c, m, f), W = (n, c, m, f) => add(warnings, n, c, m, f);
    if (!Array.isArray(items) || !items.length) {
      E(null, "empty", "File không có danh sách câu (cần mảng câu hoặc { items: [...] }).");
      return { ok: false, errors, warnings, info: { count: 0 }, fixable: 0, ts: Date.now() };
    }
    const { cast, tally } = castOf(items);
    const seenN = new Map(), seenPrompt = new Map();
    let totalSec = 0, nEv = 0, prevSpk = "", run = 0;
    items.forEach((x, i) => {
      const tag = isObj(x) && x.n != null ? x.n : "#" + (i + 1);
      if (!isObj(x)) { E(tag, "item", "Câu thứ " + (i + 1) + " không phải đối tượng JSON."); return; }
      // số thứ tự
      if (!Number.isInteger(+x.n) || +x.n <= 0 || x.n === "" || x.n == null) E(tag, "n", "Thiếu hoặc sai số thứ tự 'n'.", true);
      else if (seenN.has(+x.n)) E(tag, "n_dup", "Trùng số thứ tự với câu thứ " + (seenN.get(+x.n) + 1) + ".", true);
      else seenN.set(+x.n, i);
      const kind = String(x.kind || "PODCAST").toUpperCase();
      if (!KINDS.includes(kind)) W(tag, "kind", "Loại cảnh '" + x.kind + "' không rõ, sẽ coi là PODCAST.", true);
      const ev = kind === "EVIDENCE"; if (ev) nEv++;
      // lời thoại
      const text = String(x.text || "").trim(), spoken = String(x.spoken || "").trim();
      if (!text) (ev ? W : E)(tag, "text", ev ? "Câu dẫn chứng không có lời đọc (text)." : "Thiếu lời thoại 'text'.");
      const W0 = words(spoken || text);
      if (x.words != null && Math.abs(+x.words - W0) > 2) W(tag, "words", "Số từ khai báo (" + x.words + ") khác số từ thật của lời thoại (" + W0 + ").", true);
      // prompt
      const prompt = String(x.prompt || "");
      if (!prompt.trim()) E(tag, "prompt", "Thiếu prompt.");
      else {
        if (prompt.trim().length < 40) W(tag, "prompt_short", "Prompt quá ngắn (" + prompt.trim().length + " ký tự), Veo dễ tạo sai cảnh.");
        if (prompt.length > 4000) W(tag, "prompt_long", "Prompt rất dài (" + prompt.length + " ký tự), có thể bị Vids cắt bớt.");
        const pk = prompt.replace(/\s+/g, " ").trim().toLowerCase();
        if (seenPrompt.has(pk)) W(tag, "prompt_dup", "Prompt trùng hệt câu " + seenPrompt.get(pk) + ".");
        else seenPrompt.set(pk, tag);
        if (!ev && W0 >= 3) {     // lời thoại phải nằm trong prompt, nếu không Veo sẽ nói câu khác
          const pw = new Set(normW(prompt)), lw = normW(spoken || text);
          const hit = lw.filter((w) => pw.has(w)).length / Math.max(1, lw.length);
          if (hit < 0.6) W(tag, "dialog", "Prompt chỉ chứa " + Math.round(hit * 100) + "% lời thoại: Veo có thể nói sai lời.");
        }
      }
      // nhân vật
      if (!ev) {
        const s = String(x.speaker || "").trim().toUpperCase(), g = genderOf(prompt);
        if (!s) {
          const inf = g && Object.keys(cast).filter((k) => cast[k] === g);
          E(tag, "speaker", "Thiếu nhân vật nói 'speaker' (A/B)." + (inf && inf.length === 1 ? " Có thể suy ra: " + inf[0] + "." : ""), !!(inf && inf.length === 1));
        } else if (!["A", "B"].includes(s)) E(tag, "speaker_bad", "Nhân vật '" + x.speaker + "' không hợp lệ: extension chỉ hỗ trợ A/B.", false);
        else if (s !== x.speaker) W(tag, "speaker_case", "Nhân vật viết '" + x.speaker + "', sẽ chuẩn hoá thành '" + s + "'.", true);
        if (!g) W(tag, "gender", "Prompt không ghi rõ giọng nam/nữ (vd. '(FEMALE voice)'): bỏ qua kiểm tra đúng giọng người nói.");
        else if (s && cast[s] && cast[s] !== g) E(tag, "gender_mismatch", "Người nói " + s + " ở các câu khác là " + (cast[s] === "F" ? "NỮ" : "NAM") + " nhưng prompt câu này ghi giọng " + (g === "F" ? "nữ" : "nam") + ".", /\(\s*(female|male)\s+voice\s*\)/i.test(prompt));
        if (s === prevSpk) { run++; if (run === 4) W(tag, "same_run", "Người nói " + s + " nói 4 câu liền: nên có câu đáp/phản ứng của người kia để cảnh liền mạch."); } else { prevSpk = s; run = 1; }
        // cụm SINGLE-SPEAKER trong cảnh 2 người
        const shot = String(x.shot || "").toLowerCase();
        if (/SINGLE[\s_-]?SPEAKER/i.test(prompt) && ["wide"].includes(shot)) W(tag, "single_in_two", "Prompt có 'SINGLE-SPEAKER' nhưng cỡ cảnh là cảnh 2 người: khi tạo sẽ tự thay bằng phần NGƯỜI NÓI / NGƯỜI NGHE.");
      } else { prevSpk = ""; run = 0; }
      // thời lượng
      const sec = x.seconds;
      if (sec == null || sec === "") W(tag, "sec_missing", "Thiếu thời lượng 'seconds': sẽ đặt ~" + estSec(W0) + "s theo số từ.", true);
      else if (!isFinite(+sec) || +sec <= 0) E(tag, "sec_bad", "Thời lượng '" + sec + "' không hợp lệ.", true);
      else {
        totalSec += +sec;
        if (+sec > SEC_MAX) W(tag, "sec_max", "Thời lượng " + sec + "s vượt mức tối đa Veo (" + SEC_MAX + "s): sẽ hạ còn " + SEC_MAX + "s.", true);
        if (+sec < SEC_MIN) W(tag, "sec_min", "Thời lượng " + sec + "s quá ngắn.", true);
        if (!ev && W0 >= 3) {
          const need = W0 / RATE_MAX + 0.8;
          if (+sec < need) {
            const fixTo = estSec(W0);
            if (W0 / RATE_MAX + 0.8 > SEC_MAX) E(tag, "sec_overflow", W0 + " từ không thể nói hết trong " + SEC_MAX + "s: cần tách câu này thành 2 câu.");
            else E(tag, "sec_short", W0 + " từ cần ít nhất ~" + need.toFixed(1) + "s nhưng chỉ có " + sec + "s: Veo sẽ nói vội hoặc bị cắt.", fixTo <= SEC_MAX);
          } else if (+sec - W0 / RATE_MIN > 4) W(tag, "sec_long", "Thời lượng " + sec + "s dư nhiều so với " + W0 + " từ (im lặng dài, dễ nói lặp).", true);
        }
      }
      // cỡ cảnh, cường độ, take
      if (!ev) { const sh = String(x.shot == null ? "" : x.shot).toLowerCase(); if (!["wide", "close", "mcu", "cu"].includes(sh)) E(tag, "shot", "Thiếu hoặc sai cỡ cảnh 'shot' ('" + (x.shot == null ? "" : x.shot) + "'): phải ghi rõ wide (toàn cảnh) hoặc close (cận cảnh).", false); }
      if (x.intensity != null && (!isFinite(+x.intensity) || +x.intensity < 1 || +x.intensity > 5)) W(tag, "intensity", "Cường độ '" + x.intensity + "' ngoài khoảng 1–5.", true);
      if (x.take_target != null && +x.take_target > 4) W(tag, "take", "Số take " + x.take_target + " > 4, sẽ giới hạn 4 (tốn credit).", true);
    });
    // liên kết giữa các cảnh
    const ns = [...seenN.keys()].sort((a, b) => a - b);
    for (let k = 1; k < ns.length; k++) if (ns[k] !== ns[k - 1] + 1) W(ns[k], "gap", "Số thứ tự nhảy từ " + ns[k - 1] + " lên " + ns[k] + " (thiếu câu?).");
    if (isObj(items[0]) && String(items[0].kind || "").toUpperCase() === "EVIDENCE") W(items[0].n, "open_ev", "Câu mở đầu là cảnh dẫn chứng: nên mở bằng cảnh studio để người xem định vị.");
    for (let i = 1; i < items.length; i++) if (isObj(items[i]) && isObj(items[i - 1]) && String(items[i].kind || "").toUpperCase() === "EVIDENCE" && String(items[i - 1].kind || "").toUpperCase() === "EVIDENCE" && i > 1 && isObj(items[i - 2]) && String(items[i - 2].kind || "").toUpperCase() === "EVIDENCE") W(items[i].n, "ev_run", "3 cảnh dẫn chứng liền nhau: mất mạch podcast.");
    for (const s in tally) if (tally[s].F && tally[s].M) W(null, "cast_mix", "Người nói " + s + " có câu ghi giọng nữ (" + tally[s].F + ") và câu ghi giọng nam (" + tally[s].M + ").");
    const spks = new Set(items.filter((x) => isObj(x) && String(x.kind || "PODCAST").toUpperCase() === "PODCAST").map((x) => String(x.speaker || "").toUpperCase()).filter(Boolean));
    if (spks.size === 1 && items.length > 3) W(null, "one_speaker", "Chỉ có 1 người nói trong cả kịch bản.");
    const fixable = [...errors, ...warnings].filter((x) => x.fix).length;
    return { ok: errors.length === 0, errors, warnings, fixable, ts: Date.now(),
      info: { count: items.length, totalSec: Math.round(totalSec), evidence: nEv, cast, speakers: [...spks] } };
  };

  // sửa các lỗi an toàn (không đụng nội dung sáng tạo): đánh lại số thứ tự, chuẩn hoá speaker, suy ra speaker từ giọng, tính lại số từ,
  // đặt/chỉnh thời lượng theo số từ, bỏ cỡ cảnh/cường độ sai, giới hạn take, sửa tag giọng sai so với nhân vật.
  V.autofix = function (items) {
    const applied = [];
    if (!Array.isArray(items)) return { items, applied };
    const { cast } = castOf(items);
    const out = items.map((x) => (isObj(x) ? { ...x } : x));
    // số thứ tự: nếu thiếu/trùng -> đánh lại toàn bộ theo thứ tự trong file
    const ns = out.map((x) => (isObj(x) ? +x.n : NaN));
    if (ns.some((n) => !Number.isInteger(n) || n <= 0) || new Set(ns).size !== ns.length) { out.forEach((x, i) => { if (isObj(x)) x.n = i + 1; }); applied.push("Đánh lại số thứ tự 1.." + out.length + "."); }
    out.forEach((x) => {
      if (!isObj(x)) return;
      const tag = "Câu " + x.n + ": ";
      const kind = String(x.kind || "PODCAST").toUpperCase();
      if (!KINDS.includes(kind)) { x.kind = "PODCAST"; applied.push(tag + "loại cảnh → PODCAST."); } else if (x.kind && x.kind !== kind) x.kind = kind;
      const ev = (x.kind || "PODCAST") === "EVIDENCE";
      const W0 = words(x.spoken || x.text);
      if (x.words == null || Math.abs(+x.words - W0) > 2) { if (x.words != null) applied.push(tag + "số từ " + x.words + " → " + W0 + "."); x.words = W0; }
      if (!ev) {
        const s = String(x.speaker || "").trim().toUpperCase(), g = genderOf(x.prompt);
        if (!s && g) { const inf = Object.keys(cast).filter((k) => cast[k] === g); if (inf.length === 1) { x.speaker = inf[0]; applied.push(tag + "suy ra người nói " + inf[0] + " từ giọng trong prompt."); } }
        else if (s && s !== x.speaker && ["A", "B"].includes(s)) { x.speaker = s; applied.push(tag + "chuẩn hoá người nói → " + s + "."); }
        const sp = String(x.speaker || "").toUpperCase();
        if (sp && cast[sp] && g && cast[sp] !== g && /\(\s*(female|male)\s+voice\s*\)/i.test(x.prompt)) {
          x.prompt = x.prompt.replace(/\(\s*(female|male)\s+voice\s*\)/gi, "(" + (cast[sp] === "F" ? "FEMALE" : "MALE") + " voice)");
          applied.push(tag + "sửa tag giọng theo nhân vật " + sp + " → " + (cast[sp] === "F" ? "FEMALE" : "MALE") + ".");
        }
      }
      let sec = x.seconds;
      if (sec == null || sec === "" || !isFinite(+sec) || +sec <= 0) { x.seconds = estSec(W0); applied.push(tag + "đặt thời lượng " + x.seconds + "s theo " + W0 + " từ."); }
      else {
        sec = +sec;
        if (sec > SEC_MAX) { x.seconds = SEC_MAX; applied.push(tag + "thời lượng " + sec + "s → " + SEC_MAX + "s."); sec = SEC_MAX; }
        if (sec < SEC_MIN) { x.seconds = Math.max(SEC_MIN, estSec(W0)); applied.push(tag + "thời lượng " + sec + "s → " + x.seconds + "s."); sec = x.seconds; }
        if (!ev && W0 >= 3) {
          if (sec < W0 / RATE_MAX + 0.8 && estSec(W0) <= SEC_MAX && W0 / RATE_MAX + 0.8 <= SEC_MAX) { x.seconds = estSec(W0); applied.push(tag + "thời lượng " + sec + "s → " + x.seconds + "s cho đủ " + W0 + " từ."); }
          else if (sec - W0 / RATE_MIN > 4) { x.seconds = estSec(W0); applied.push(tag + "thời lượng " + sec + "s → " + x.seconds + "s (bớt im lặng)."); }
        }
      }
      if (x.shot != null && !SHOTS.includes(String(x.shot).toLowerCase())) { applied.push(tag + "bỏ cỡ cảnh '" + x.shot + "' → Tự động."); delete x.shot; }
      if (x.intensity != null && (!isFinite(+x.intensity) || +x.intensity < 1 || +x.intensity > 5)) { const v = Math.max(1, Math.min(5, Math.round(+x.intensity) || 3)); applied.push(tag + "cường độ " + x.intensity + " → " + v + "."); x.intensity = v; }
      if (x.take_target != null && +x.take_target > 4) { x.take_target = 4; applied.push(tag + "số take → 4."); }
    });
    return { items: out, applied };
  };

  root.__psValidate = V;
  if (typeof module !== "undefined" && module.exports) module.exports = V;
})(typeof window !== "undefined" ? window : globalThis);
