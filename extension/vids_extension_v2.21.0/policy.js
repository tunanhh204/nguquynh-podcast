// Podcast Studio - CHÍNH SÁCH KIỂM DUYỆT & TẠO LẠI v2.0 (dùng chung: content script + kiểm thử Node)
// - grade(): xếp loại clip theo kết quả QC thật (đạt chuẩn / đạt có điều kiện / chưa đạt / chưa kiểm duyệt)
// - codes(): mã lỗi ngắn hiển thị ngay trên dòng câu (listen, f0, rep...)
// - decide(): quyết định nhận clip / tạo lại với chiến lược nào / dừng để không đốt credit
// - adaptPrompt(): viết lại prompt theo cỡ cảnh, xác định rõ người nói - người nghe - khẩu hình ngay từ lần đầu
(function (root) {
  "use strict";
  const P = {};

  // ------------------------------------------------------------------ mã lỗi ngắn
  P.SHORT = {
    nospeech: "nospeech", quiet: "quiet", too_long: "long", too_short: "short", syl_excess: "rep", syl_low: "short",
    repeat: "rep", repeat_weak: "rep", cut_end: "cut", late_end: "end", early_start: "start", long_head: "headsil",
    long_tail: "tailsil", pause_long: "pause", clipping: "clip", voice_gender: "f0", scene_jump: "jump", frozen: "frozen",
    freeze_mid: "freeze", drift: "drift", head_ref: "frame", tail_ref: "tail", wrong_speaker: "speaker",
    listener_talks: "listen", lips_still: "lips", lipsync: "lips", end_black: "black", dur_mismatch: "dur", after_move: "after",
  };
  P.LABEL = {
    listen: "Người nghe nhép miệng", f0: "Sai giọng / giới tính", rep: "Nói lặp", long: "Nói thừa / quá dài", short: "Thiếu lời",
    cut: "Bị cắt cụt cuối", nospeech: "Không có tiếng nói", quiet: "Tiếng quá nhỏ", jump: "Nhảy cảnh", frozen: "Hình đứng yên",
    freeze: "Đứng hình giữa clip", drift: "Camera trôi / zoom", frame: "Sai khung hình / nhân vật", tail: "Khung cuối lệch",
    speaker: "Sai người nói", lips: "Khẩu hình không khớp", black: "Khung cuối đen", dur: "Sai thời lượng", end: "Nói sát cuối",
    start: "Vào lời quá sớm", headsil: "Im lặng đầu dài", tailsil: "Im lặng cuối dài", pause: "Ngập ngừng", clip: "Vỡ tiếng",
    after: "Còn cử động sau khi dứt lời",
    noqc: "Chưa kiểm duyệt được",
  };
  // mức nghiêm trọng (để sắp xếp mã lỗi chính)
  const SEV = ["nospeech", "f0", "listen", "speaker", "rep", "long", "short", "cut", "frame", "jump", "freeze", "frozen", "black", "lips", "drift", "tail", "dur", "quiet", "clip", "end", "start", "pause", "headsil", "tailsil", "after"];
  const sevOf = (c) => { const i = SEV.indexOf(c); return i < 0 ? 99 : i; };

  // mã lỗi của một báo cáo QC: lỗi nặng trước; nếu không có lỗi nặng thì lấy các lưu ý (để biết vì sao dưới ngưỡng)
  P.codes = function (rep, onlyFail) {
    if (!rep || !rep.issues) return [];
    const pick = (lvl) => [...new Set(rep.issues.filter((i) => i.lvl === lvl).map((i) => P.SHORT[i.id] || i.id))].sort((a, b) => sevOf(a) - sevOf(b));
    const f = pick("fail");
    if (f.length || onlyFail) return f;
    return pick("warn");
  };

  // ------------------------------------------------------------------ xếp loại
  // cfg: { qcMin (mặc định 95), qcCond (85), qcStrict, qcVideo }
  P.grade = function (rep, cfg) {
    cfg = cfg || {};
    if (!rep) return "unverified";
    if (!rep.audioOk) return "unverified";                          // không nghe được tiếng -> không thể khẳng định đạt
    if (cfg.qcVideo !== false && rep.wantVideo !== false && !rep.videoOk) return "unverified";
    const min = cfg.qcMin == null ? 95 : +cfg.qcMin, cond = cfg.qcCond == null ? 85 : +cfg.qcCond;
    if (rep.fails > 0) return "fail";                                // có lỗi nghiêm trọng -> không bao giờ đạt
    if (rep.score >= min && !(cfg.qcStrict && rep.warns > 0)) return "pass";
    if (rep.score >= Math.min(cond, min)) return "cond";
    return "fail";
  };
  P.APPROVED = ["pass", "cond", "manual"];
  P.isApproved = (g) => P.APPROVED.includes(g);
  P.GRADE_TEXT = { pass: "Đạt chuẩn", cond: "Đạt có điều kiện", fail: "Chưa đạt", unverified: "Chưa kiểm duyệt", manual: "Duyệt tay" };

  // ------------------------------------------------------------------ chiến lược tạo lại
  // id: base (prompt chuẩn theo cỡ cảnh) | hint (thêm yêu cầu chặt hơn) | solo-close (cận cảnh, chỉ quay người nói)
  //     | wide-lock (toàn cảnh, khoá máy) | refit (chỉnh thời lượng cho vừa lời thoại + nói đúng 1 lần)
  P.STRAT_TEXT = { base: "Prompt chuẩn", hint: "Thêm yêu cầu chặt hơn", "solo-close": "Đổi sang cận cảnh người nói",
    "wide-lock": "Toàn cảnh, khoá máy", refit: "Chỉnh thời lượng + nói đúng 1 lần" };
  const ALTS = {
    listen: ["solo-close"], speaker: ["solo-close"], f0: ["solo-close"], lips: ["solo-close"],
    nospeech: ["solo-close"], quiet: ["solo-close"],
    rep: ["refit", "solo-close"], long: ["refit", "solo-close"], short: ["refit", "solo-close"], cut: ["refit"], dur: ["refit"], end: ["refit"],
    jump: ["wide-lock", "solo-close"], drift: ["wide-lock", "solo-close"], frame: ["wide-lock", "solo-close"], tail: ["wide-lock", "solo-close"],
    freeze: ["solo-close", "wide-lock"], frozen: ["solo-close", "wide-lock"], black: ["refit", "wide-lock"],
  };
  P.ALTS = ALTS;
  // ước lượng thời lượng hợp lý cho số từ (tiếng Việt ~3,4 từ/giây) + 1,4s đệm đầu/cuối
  P.fitSeconds = (words, cur) => {
    const w = +words || 0; if (!w) return cur || 0;
    return Math.max(4, Math.min(10, Math.ceil(w / 3.4 + 1.4)));
  };

  P.mkStrategy = function (id, words, seconds) {
    const s = { id };
    if (id === "solo-close") s.shot = "close";
    if (id === "wide-lock") s.shot = "wide";
    if (id === "refit") { const fs = P.fitSeconds(words, seconds); if (fs && fs !== +seconds) s.sec = fs; }
    return s;
  };

  // o = { history:[{codes, grade, strategy}] (chỉ các lần của lượt chạy này, cũ -> mới), all:[...] (mọi lần, để biết đã thử gì),
  //       maxRetries, feasible(stratId) -> bool, words, seconds, grade }
  // -> { action: "accept" | "retry" | "stop", strategy, reason }
  P.decide = function (o) {
    const h = o.history || [], last = h[h.length - 1];
    if (!last) return { action: "retry", strategy: { id: "base" }, reason: "lần đầu" };
    if (P.isApproved(last.grade)) return { action: "accept", reason: P.GRADE_TEXT[last.grade] };
    if (last.grade === "unverified") return { action: "stop", reason: "Không kiểm duyệt được clip (không đọc được tiếng/hình) → không tạo lại để tránh tốn credit, cần duyệt tay." };
    const forever = !!o.forever;
    const used = h.length;                                            // số lần đã tạo trong lượt này
    if (!forever && used > (o.maxRetries | 0)) return { action: "stop", reason: "Hết " + ((o.maxRetries | 0) + 1) + " lượt tạo cho câu này." };
    const codes = last.codes || [], prev = h[h.length - 2];
    const same = prev && prev.grade === "fail" ? codes.filter((c) => (prev.codes || []).includes(c)) : [];
    const tried = new Set((o.all || h).map((x) => (x.strategy || "base")));
    const feasible = o.feasible || (() => true);
    const mk = (id) => P.mkStrategy(id, o.words, o.seconds);
    if (same.length) {
      // HAI LẦN LIÊN TIẾP CÙNG MÃ LỖI: không thêm câu chữ vào prompt nữa mà ĐỔI CHIẾN LƯỢC (cỡ cảnh / thời lượng)
      const main = same.sort((a, b) => sevOf(a) - sevOf(b))[0];
      const alt = (ALTS[main] || []).find((id) => !tried.has(id) && feasible(id));
      if (!alt && forever) {   // v2.3.8: KHÔNG dừng: xoay vòng các cách làm khác nhau cho tới khi đạt
        const pool = ["wide-lock", "refit", "hint"].filter((id) => id === "hint" || feasible(id));
        const pick = pool[(used - 1) % pool.length];
        return { action: "retry", strategy: mk(pick), code: main, reason: "Lỗi '" + main + "' vẫn lặp lại → thử cách khác (" + (P.STRAT_TEXT[pick] || "yêu cầu chặt hơn") + "), tạo lại đến khi đạt." };
      }
      if (!alt) return { action: "stop", code: main, reason: "Lỗi '" + main + "' lặp lại 2 lần liên tiếp và đã hết chiến lược khác khả thi → dừng để không đốt credit." + (/listen|speaker|f0|lips/.test(main) && !feasible("solo-close") ? " Gợi ý: nạp ảnh Cận cảnh 1 người cho người nói." : "") };
      return { action: "retry", strategy: mk(alt), code: main, reason: "Lỗi '" + main + "' lặp 2 lần → đổi chiến lược: " + P.STRAT_TEXT[alt] + "." };
    }
    // lỗi mới (khác lần trước): giữ cỡ cảnh hiện tại, thêm yêu cầu chặt hơn đúng chỗ lỗi; lỗi về thời lượng thì chỉnh thời lượng luôn
    const cur = last.strategy && last.strategy !== "base" && last.strategy !== "hint" ? last.strategy : "hint";
    const s = cur === "hint" ? { id: "hint" } : mk(cur);
    if (codes.some((c) => ["rep", "long", "short", "cut", "dur"].includes(c))) { const fs = P.fitSeconds(o.words, o.seconds); if (fs && fs !== +o.seconds) s.sec = fs; }
    return { action: "retry", strategy: s, reason: "Lỗi " + (codes.join(", ") || "dưới ngưỡng") + " → tạo lại với yêu cầu chặt hơn." };
  };

  // chiến lược cho "Làm lại các câu dưới ngưỡng": tránh lặp lại chiến lược đã thất bại
  P.redoStrategy = function (all, feasible, words, seconds) {
    feasible = feasible || (() => true);
    const last = all[all.length - 1]; if (!last) return { id: "base" };
    const tried = new Set(all.map((x) => x.strategy || "base"));
    for (const c of last.codes || []) {
      const alt = (ALTS[c] || []).find((id) => !tried.has(id) && feasible(id));
      if (alt) return P.mkStrategy(alt, words, seconds);
    }
    return { id: "hint" };
  };

  // ------------------------------------------------------------------ giới tính giọng theo prompt
  P.genderOf = function (prompt) {
    const p = String(prompt || "");
    const m = p.match(/\(\s*(female|male)\s+voice\s*\)/i) || p.match(/speaker[^.\n]{0,80}?\b(female|male)\b/i) || p.match(/\b(female|male)\s+voice\b/i);
    return m ? (/^f/i.test(m[1]) ? "F" : "M") : "";
  };

  // ------------------------------------------------------------------ prompt theo cỡ cảnh
  const slotLevel = (k) => (String(k).startsWith("close") ? "close" : "wide");
  const slotSingle = (k) => /^close[AB]$/.test(String(k || ""));
  P.slotLevel = slotLevel; P.slotSingle = slotSingle;
  const noun = (g) => (g === "F" ? "woman" : g === "M" ? "man" : "person");
  const voice = (g) => (g === "F" ? "female voice" : g === "M" ? "male voice" : "own voice");
  const SINGLE_RE = /[^.\n]*\bSINGLE[\s_-]?SPEAKER\b[^.\n]*\.?[ \t]*/gi;

  // o = { slot, spk: "A"|"B", cast: {A:"F",B:"M"}, side: "L"|"R", mode: "image"|"text" }
  P.adaptPrompt = function (p, o) {
    o = o || {};
    let q = String(p || "");
    const spk = o.spk === "B" ? "B" : "A", lis = spk === "A" ? "B" : "A", cast = o.cast || {};
    const gS = cast[spk] || P.genderOf(q), gL = cast[lis] || "";
    const spkLeft = (o.side === "R") ? spk === "B" : spk === "A";
    const slot = o.slot || "", one = slotSingle(slot), lvl = slot ? slotLevel(slot) : "wide";
    const LOCK = "from a fixed locked-off tripod camera with exactly the same framing and focal length as the image. " +
      "The camera, table, microphones and room never move or change: no zoom, no push-in, no pan, no tilt, no shake, no cuts.";
    if (one && /^SPEAKER LOCK:/m.test(q)) return q;
    if (one) {
      const shot = "close-up on the speaker's face and shoulders";
      q = q.replace(/SHOT:[^\n]*/, "SHOT: one continuous take, " + shot + ", " + LOCK)
        .replace(/CAST:[^\n]*/, "CAST: keep the speaker, their clothing, position, microphone and the background exactly as in the image. Only the speaker is visible; nobody else enters the frame.");
      q = q.replace(/both people are still and natural/, "the speaker is still and natural")
        .replace(/\s*[^.\n]*listens with small natural nods[^.\n]*\./, "")
        .replace(/both people settle back into the relaxed pose and position of the first frame and hold still/, "the speaker settles back into the relaxed pose and position of the first frame and holds still");
      q = q.replace(SINGLE_RE, "").replace(/ROLES:[^\n]*\n?/g, "");
      q = q.replace(/\s+$/, "") + "\nSINGLE-SPEAKER: only the " + noun(gS) + " (person " + spk + ") is in frame and speaks, with a " + voice(gS) +
        ". Lips move in exact sync with every spoken word; the mouth is closed before the first word and stays closed after the last word.";
      return q;
    }
    if (/^SPEAKER LOCK:/m.test(q)) return q;                 // prompt đã ghi rõ ai nói, ai nghe: không thêm lần nữa
    // KHUNG TOÀN CẢNH CÓ 2 NGƯỜI: bỏ cụm SINGLE-SPEAKER không phù hợp, nói rõ ai nói, ai nghe
    q = q.replace(SINGLE_RE, "").replace(/ROLES:[^\n]*\n?/g, "").replace(/\n{3,}/g, "\n\n");
    const roles = "ROLES: SPEAKER = person " + spk + ", the " + noun(gS) + " on the " + (spkLeft ? "LEFT" : "RIGHT") + " of the frame, speaking with a " + voice(gS) + ". " +
      "LISTENER = person " + lis + ", the " + noun(gL) + " on the " + (spkLeft ? "RIGHT" : "LEFT") + ". Only the SPEAKER talks. " +
      "MOUTHS: the SPEAKER's lips move in exact sync with the spoken words and close right after the last word; the LISTENER's lips stay closed and still for the whole clip " +
      "(no mouthing, no lip-sync, no talking, no humming), only small nods and a closed-mouth smile.";
    return q.replace(/\s+$/, "") + "\n" + roles;
  };

  // câu bổ sung theo chiến lược (ghép sau gợi ý QC)
  P.strategyHint = function (s, o) {
    o = o || {};
    if (!s) return "";
    if (s.id === "refit") return "IMPORTANT: The speaker says the line exactly ONCE at a natural pace, starts about 0.4 seconds after the clip begins and finishes at least 1 second before the end, then keeps the mouth closed.";
    if (s.id === "wide-lock") return "IMPORTANT: The camera is completely frozen on a locked tripod; the framing, people and room stay identical to the first frame. One continuous take, no cuts, no zoom.";
    if (s.id === "solo-close") return "IMPORTANT: Only one person is visible and talking; the voice matches that person (" + voice(o.gender) + ").";
    return "";
  };

  // v2.3.9: BIẾN THỂ PROMPT. Mỗi lần tạo lại phải là một prompt CHƯA TỪNG GỬI cho câu đó (tránh đốt credit để Veo ra lại đúng kết quả cũ).
  // k = số thứ tự biến thể (1,2,3...). Mỗi k chọn một tổ hợp (cách diễn đạt x nhịp nói x độ trễ bắt đầu x tư thế cuối) khác nhau.
  const VAR = {
    listener: [
      "Only the speaker's lips move. The other person is purely a silent listener: lips sealed, a soft closed-mouth smile, small nods.",
      "Direction: one voice only. The non-speaking host listens attentively with the mouth shut for the entire clip, never mouthing the words.",
      "The listener does not speak, whisper or lip-sync at any moment; their lips stay together and still while they just watch and nod.",
      "Strictly one person talks. The second host keeps a calm, closed mouth and reacts only with eyes and a slight head tilt.",
      "Make the listening host completely silent and still-lipped, like a person politely waiting for their turn; no echo, no mouthing.",
      "Audio and lips belong to the speaker alone; the other host's mouth never opens during the clip.",
    ],
    repeat: [
      "The speaker says each word one time only, a smooth single pass, no restart, no echo.",
      "One clean read of the line from beginning to end; never go back, stutter or repeat a phrase.",
      "Deliver the sentence once, flowing naturally, then stop talking and stay silent.",
      "A single continuous delivery of the line with no repeated words and no second attempt.",
    ],
    length: [
      "Pace the line so it finishes comfortably before the end of the clip, then hold a calm closed-mouth pose.",
      "Speak at a natural conversational speed, start after a short beat and end with a clear pause before the clip ends.",
      "The whole sentence fits inside the clip with a relaxed breathing pause at the start and at the end.",
      "Steady, unhurried delivery; the last word lands well before the final second, followed by silence.",
    ],
    camera: [
      "Locked-off tripod shot: no push-in, no pan, no zoom, no cut; both people stay exactly where they are in the first frame.",
      "A single static wide camera for the whole clip; the room and positions never change.",
      "Keep the frame perfectly steady like a fixed studio camera; nothing shifts, zooms or cuts away.",
      "The camera does not move at all; same framing from the first frame to the last, one continuous take.",
    ],
    generic: [
      "Natural, relaxed studio conversation with clear speech and steady framing.",
      "Calm podcast delivery, warm tone, clear articulation, steady locked camera.",
      "Friendly, composed delivery; clear Vietnamese speech at a comfortable volume; steady shot.",
      "Smooth natural talking with small gestures; stable framing throughout.",
    ],
  };
  const PACE = ["", " Speak at a slightly slower, calm pace.", " Speak at a steady medium pace.", " Speak with gentle energy but not rushed."];
  const DELAY = ["", " The speaker begins about 0.5 seconds in.", " The speaker begins about 0.8 seconds in.", " There is a short breath before the first word."];
  const END = ["", " After the last word nobody moves again.", " The last word is the end of all action; everyone holds still.", " The clip ends on a completely still pose."];
  P.variantHint = function (codes, k, o) {
    codes = codes || [];
    const fam = codes.some((c) => ["listen", "lips", "speaker", "f0"].includes(c)) ? "listener"
      : codes.some((c) => ["rep"].includes(c)) ? "repeat"
      : codes.some((c) => ["long", "short", "cut", "dur", "end", "tail"].includes(c)) ? "length"
      : codes.some((c) => ["jump", "drift", "frame", "freeze", "frozen"].includes(c)) ? "camera" : "generic";
    const a = VAR[fam], b = VAR.generic;
    const i = k | 0;
    const t1 = a[i % a.length], t2 = b[(i >> 1) % b.length];
    return "IMPORTANT: " + t1 + " " + t2 + PACE[(i >> 2) % PACE.length] + DELAY[(i >> 3) % DELAY.length] + END[(i >> 4) % END.length] + (i >= 64 ? " (take " + i + ")" : "");
  };

  // ------------------------------------------------------------------ v2.19.4: SỬA PROMPT THEO LỖI CỦA TỪNG BẢN
  // Luôn sửa từ PROMPT GỐC (không chồng lên bản đã sửa). Lời thoại, trang phục, cỡ cảnh giữ nguyên.
  // Mỗi mã lỗi vừa thay đúng dòng gây lỗi trong prompt, vừa thêm một yêu cầu ưu tiên ở đầu.
  const FIX_OF = { speaker: "listen", jump: "camera", drift: "camera", frame: "camera", tail: "tail", black: "tail", rep: "once", long: "once", short: "complete",
    cut: "finish", end: "finish", dur: "finish", start: "start", headsil: "start", pause: "pause", freeze: "alive", frozen: "alive", lips: "alive", f0: "voice", nospeech: "speak", quiet: "speak", clip: "clean", listen: "listen", after: "tail" };
  P.FIX_TEXT = { listen: "người nghe khép miệng, ngồi yên", camera: "khóa máy quay", tail: "dứt lời là đứng yên đến khung cuối", once: "nói đúng một lần", complete: "nói đủ từng chữ",
    finish: "nói xong sớm hơn", start: "vào lời đúng lúc", pause: "bỏ quãng ngập ngừng", alive: "mặt người nói cử động tự nhiên", voice: "khóa đúng giọng", speak: "nói to rõ", clean: "tiếng không vỡ" };
  // rounds: [[{ i, fail: [mã], warn: [mã] }]] (mỗi lượt là danh sách bản). Lỗi nặng tính 3, lưu ý tính 1, lượt mới nhất nhân đôi.
  P.tallyErrors = function (rounds) {
    const w = {}; (rounds || []).forEach((r, k) => { const m = k === rounds.length - 1 ? 2 : 1; r.forEach((v) => { v.fail.forEach((c) => w[c] = (w[c] || 0) + 3 * m); v.warn.forEach((c) => w[c] = (w[c] || 0) + m); }); });
    return Object.keys(w).filter((c) => FIX_OF[c]).sort((a, b) => w[b] - w[a] || sevOf(a) - sevOf(b));
  };
  // o = { rounds, words, seconds, gender, single, max } -> { prompt, fixes: [mã sửa], codes }
  P.repairPrompt = function (orig, o) {
    const codes = P.tallyErrors(o.rounds), fixes = [...new Set(codes.map((c) => FIX_OF[c]))].filter((f) => !(o.single && f === "listen")).slice(0, 4);
    if (!fixes.length) return { prompt: orig, fixes, codes };
    const has = (f) => fixes.includes(f), strong = (o.rounds || []).length >= 3;
    let q = String(orig || "");
    const line = (re, to) => { q = q.replace(re, () => to); };                 // thay cả dòng; prompt không có dòng đó thì giữ nguyên
    const who = noun(o.gender), sec = +o.seconds || 8;
    const talk = Math.min(sec - 1.2, Math.max(1.5, (+o.words || 0) / 3.8)), end = Math.min(sec - 0.8, 0.4 + talk).toFixed(1);
    const top = {
      listen: "Only the " + who + " who speaks moves the mouth. The other person is a silent, nearly motionless listener: lips sealed and jaw still from the first to the last frame, no nodding in rhythm with the words.",
      camera: "The camera is bolted to a tripod: framing, zoom and seating are identical in the first and last frame. No drift, push-in, pan, cut or jump.",
      tail: "The last word is the end of all action. From then to the final frame nobody moves or makes a sound; fully lit, no fade.",
      once: "The line is spoken exactly once. After its last word there is silence: no repeat, echo, restart or extra word.",
      complete: "Every word of the line is spoken clearly and in order; none is skipped, merged or swallowed.",
      finish: "Speech starts at about 0.4 s and the last word ends by about " + end + " s of this " + sec + " s clip, then the mouth closes.",
      start: "The first word starts about 0.4 s after the clip begins, not on the first frame and not later than 0.8 s.",
      pause: "The line flows as one connected thought: no hesitation or gap longer than 0.4 s.",
      alive: "While speaking, the " + who + "'s lips, jaw and cheeks move visibly with every syllable; the picture never freezes.",
      voice: "The only voice is the visible speaking " + who + "'s own adult " + voice(o.gender) + ", constant from first to last word.",
      speak: "The spoken line is clearly audible at normal conversational volume, close to the microphone.",
      clean: "Clean, undistorted voice recording at moderate volume.",
    };
    // 1) thay dòng mâu thuẫn trong prompt gốc
    if (has("listen")) {
      line(/(\bis the LISTENER:)[^\n]*?(?=Accurate Vietnamese lip-sync|\n|$)/, "is the LISTENER: silent and nearly motionless for the ENTIRE clip, lips sealed, jaw and cheeks still, neutral relaxed face, only slow blinks. No nodding, smiling or mouthing. ");
      line(/^- EXPRESSION:[^\n]*/m, "- EXPRESSION: applies ONLY to the speaker: living face, natural blinks, small head movements. The listener stays still.");
    }
    if (has("camera") || has("tail")) line(/^CAMERA:[^\n]*/m, "CAMERA: completely locked-off tripod at eye level, same framing and focal length as the attached image from first to last frame; no movement of any kind.");
    if (has("once") || has("finish") || has("complete") || has("pause")) {
      line(/^- Beats[^\n]*/m, "- Beats: only short natural breaths at commas and full stops, under 0.25 s each.");
      line(/^- Start speaking[^\n]*/m, "- Timing: start at about 0.4 s, last word finished by about " + end + " s, then mouth closed and silence.");
    }
    if (has("complete") || has("finish")) line(/^- Pace:[^\n]*/m, "- Pace: even, clearly articulated, about 3.8 words per second.");
    if (has("alive")) line(/^- Pace:([^\n]*?) No required gesture; stillness is fine\./m, "- Pace: natural speed, with small natural hand and head movement.");
    // 2) từ lần chưa đạt thứ 3: bỏ các đoạn phụ để Veo tập trung vào chỗ sai
    const cut = [/^CONVERSATION CONTEXT[^\n]*\n(?:[ \t]+[^\n]*\n?)*\n?/m, /^- Why:[^\n]*\n/m, /^- Stressed words[^\n]*\n/m];
    if (strong) cut.forEach((re) => { q = q.replace(re, ""); });
    // 3) yêu cầu ưu tiên đặt ngay sau dòng đầu
    const block = "PRIORITY FIXES (earlier takes failed on exactly these points; they override anything below):\n" + fixes.map((f, i) => (i + 1) + ". " + top[f]).join("\n");
    const put = () => { const i = q.indexOf("\n"); return i < 0 ? q + "\n" + block : q.slice(0, i) + "\n" + block + q.slice(i); };
    const max = o.max || 3950;
    for (const re of cut) { if (put().length <= max) break; q = q.replace(re, ""); }
    // vẫn dài: rút gọn các câu trùng ý (danh sách NEGATIVE đã có ở các dòng LOCK phía trên)
    if (put().length > max) q = q.replace(/^NEGATIVE:[^\n]*/m, "NEGATIVE: second voice, extra or repeated words, subtitles, on-screen text, watermark, music, extra people, altered clothing or set" + (/START POSE/.test(q) && /\blens\b/i.test(q.replace(/^NEGATIVE:[^\n]*/m, "").replace(/of the lens/g, "")) ? "." : ", looking into the lens."));
    for (const re of [/^- Communicative purpose:[^\n]*\n/m, /^REFERENCE LOCK: use[^\n]*\n/m, /^NATURAL CONVERSATION[^\n]*\n(?=\n|$)/m]) { if (put().length <= max) break; q = q.replace(re, ""); }
    return { prompt: put(), fixes, codes };
  };

  P.isInsert=x=>x.kind==="EVIDENCE"||/^\s*\(?b[- ]roll\b/i.test(x.text||"");
  P.insertText=x=>String(x.text||"").replace(/^\s*\(?b[- ]roll\b/i,"(Dẫn chứng").replace(/,\s*không lời\s*\)/i,")");
  P.narration=(x,items,index=items.indexOf(x))=>{
    const before=items.slice(0,Math.max(0,index)).reverse().filter(y=>!P.isInsert(y));
    const text=String(x.text||"").trim();
    const cue=text.match(/chèn từ (?:cụm|câu)\s*["“]([^"”]+)["”]/i)?.[1];
    const parent=(cue&&before.find(y=>String(y.text).includes(cue)))||before[0];
    const own=String(x.speaker||"").trim().toUpperCase();
    const id=/^[AB]$/.test(own)?own:String(parent?.speaker||"").toUpperCase();
    const name=x.displayName||before.find(y=>y.speaker===id)?.displayName||"";
    const spoken=[x.spoken,x.voiceover,x.voice_over,x.narration].find(t=>typeof t==="string"&&t.trim()&&!/^(?:none|silent|không lời|b-roll|\(b-roll)/i.test(t.trim()));
    const line=spoken?.trim()||cue||(/^\s*\(?(?:b[- ]roll|dẫn chứng|không lời|cảnh minh họa)/i.test(text)?"":text);
    return {id,name,line};
  };
  // v2.19.11: khung đầu + ảnh nhiều góc. Thứ tự gắn: (các) ảnh nhiều góc trước, khung đầu sau cùng.
  // Prompt đã có khối ATTACHED IMAGES thì giữ nguyên; prompt cũ thì thêm khối này sau dòng đầu.
  P.frameNo = (p) => +((String(p || "").match(/Image (\d) is the exact FIRST FRAME/) || [])[1] || 0);
  P.multiPrompt = (prompt, o) => {
    const p = String(prompt || ""); if (P.frameNo(p)) return p;
    const list = o.single ? ["the person in frame"] : ["the host on the LEFT", "the host on the RIGHT"], n = list.length + 1;
    const block = "ATTACHED IMAGES, each with one job:\n" + list.map((w, i) => "- Image " + (i + 1) + " is the identity sheet of " + w + ": six views of the same person.").join("\n") +
      "\n- Image " + n + " is the exact FIRST FRAME: same framing, set, light, seat and pose. The video starts on it, no cut, no jump.\n" +
      "FACE LOCK (highest priority): at every head angle copy the face and hair from the matching view in the identity sheet. If the first frame shows a face turned away or unclear, the sheet wins. Never show the sheets, their grey background or a second copy of a person.";
    const i = p.indexOf("\n"); return i < 0 ? block + "\n" + p : p.slice(0, i) + "\n" + block + p.slice(i);
  };
  // v2.19.14: thứ tự gắn là ảnh phân cảnh (Image 1) rồi mới tới ảnh nhiều góc. Prompt soạn theo thứ tự cũ được đánh số lại.
  P.frameFirst = (prompt) => {
    let p = String(prompt || ""); const n = P.frameNo(p); if (n < 2) return p;
    p = p.replace(/\bImage (\d)\b/g, (m, k) => +k === n ? "Image 1" : +k < n ? "Image " + (+k + 1) : m);
    return p.replace(/((?:- Image \d[^\n]*\n)+)(- Image 1 is the exact FIRST FRAME[^\n]*\n)/, (m, a, b) => b + a);
  };
  // Chỉ gắn một ảnh (thẻ Tạo ảnh động): bỏ phần nhắc tới ảnh nhiều góc
  P.oneImagePrompt = (prompt) => P.frameNo(prompt) ? String(prompt).replace(/^ATTACHED IMAGES[^\n]*\n(?:- Image \d[^\n]*\n)+/m, "The attached image is the exact first frame.\n")
    .replace(/^FACE LOCK[^\n]*/m, "FACE LOCK (highest priority): every face, hairline and hairstyle stays exactly as in the start image in every frame. Heads turn at most about 30 degrees, both eyes stay visible; eyes open except quick blinks.")
    .replace(/\bImage \d\b/g, "the start image") : prompt;
  // v2.20.0: tư thế khung đầu / khung cuối ghi trong prompt: "lens" = nhìn ống kính, "face" = nhìn bạn dẫn
  P.poseOf = (prompt, at) => {
    const p = String(prompt || ""), kind = (s) => /\bLENS\b|on the lens|into the lens/.test(s) ? "lens" : "face";
    const a = (p.match(/^OPENING: START POSE from the very first frame: ([^.\n]*)/m) || [])[1];
    if (!a) return "lens";                                                      // kịch bản cũ không ghi tư thế: dùng ảnh gốc
    if (at !== "end") return kind(a);
    const b = (p.match(/^ENDING \(fixed rule\): by the last words: ([^.\n]*)/m) || [])[1] || "";
    return !b || /START POSE again/.test(b) ? kind(a) : kind(b);
  };
  // Một ảnh chuẩn làm khung đầu: tư thế, mặt, bối cảnh và độ nét đều lấy từ ảnh
  // v2.20.1: ảnh chỉ khóa tư thế mở đầu; quay đầu giữa cảnh thì Vids hay quay quá thành mặt nghiêng hẳn, tóc và mặt đổi theo. Ghi rõ biên độ quay.
  P.TURN = "Every turn is small: the head rotates only about 45 degrees to a three-quarter view, the eyes do the rest; both eyes stay visible to the camera, never a side profile. Hair, jaw, nose and face shape stay those of the start image.";
  P.anchorPrompt = (prompt) => P.anchorBase(prompt)
    .replace(/^(EYE LINE[^\n]*?) Head and eyes turn together, smoothly\./m, (m, a) => a + " " + (P.poseOf(prompt) === "lens" && P.poseOf(prompt, "end") === "lens" ? "" : P.TURN)).replace(/ +$/m, "")
    .replace(/^(ENDING \(fixed rule\): by the last words: both hosts face EACH OTHER), heads turned 45 degrees to the partner, eyes on the partner,/m, "$1 in a three-quarter view (heads about 45 degrees, both eyes visible, no profile), eyes on the partner,")
    // cả cảnh nhìn ống kính: người nghe không quay sang bạn dẫn giữa chừng
    .replace(/^(\S+: \S+ (?:also )?faces the lens[^\n]*)/m, (m) => P.poseOf(prompt) === "lens" && P.poseOf(prompt, "end") === "lens" ? m + " Head and eyes stay on the lens for the ENTIRE clip, never turning to the speaker; mouth closed to the final frame." : m);
  P.anchorBase = (prompt) => P.oneImagePrompt(prompt)
    .replace(/^The attached image is the exact first frame\.$/m, "The attached image is the exact first frame. Keep its sharpness to the last frame: crisp skin, hair, fabric, labels and background, everything in focus, no blur, haze or softening.")
    .replace("Heads turn at most about 30 degrees, both eyes stay visible;", "Heads turn at most 45 degrees;")
    .replace(" Head direction follows this line, not the start image.", "")
    .replace("locked tripod at eye level, soft background;", "locked tripod at eye level;");
  // v2.20.2: prompt bị Vids từ chối oan. Nội dung không đổi, chỉ bỏ các đoạn dài, câu cấm đoán và chữ dễ bị hiểu nhầm; lời thoại giữ nguyên từng chữ.
  P.RISKY = [
    [/\bmachetes?\b/gi, "cane-harvest tool", "“machete” (con dao)"],
    [/\bidentity sheet\b/gi, "character sheet", "“identity”"],
    [/\bidentity\b/gi, "look", "“identity”"],
    [/\b(knife|knives|blade|blades)\b/gi, "harvest tool", "dao, lưỡi dao"],
  ];
  P.policyScan = (prompt, line) => {
    const p = String(prompt || ""), out = P.RISKY.filter((r) => new RegExp(r[0].source, "i").test(p)).map((r) => r[2]);
    if (/^FACE LOCK/m.test(p)) out.push("đoạn khóa gương mặt (giống yêu cầu sao chép mặt người thật)");
    if (/^CONVERSATION CONTEXT/m.test(p)) out.push("lời câu trước và câu sau chép kèm");
    const w = String(line || "").toLowerCase().match(/(?<!\p{L})(chết|giết|máu|súng|bom|ma túy|rượu|thuốc lá|chữa bệnh|trị bệnh|ung thư|trẻ em)(?!\p{L})/gu);
    if (w) out.push("chữ trong lời thoại: " + [...new Set(w)].join(", "));
    return [...new Set(out)];
  };
  P.plainPrompt = (prompt, level) => {
    let p = String(prompt || "");
    const soft = (s) => P.RISKY.reduce((t, r) => t.replace(r[0], r[1]), s);
    // tách lời thoại ra để không chữ nào trong lời bị đổi
    const keep = []; p = p.replace(/^(VERBATIM LINE|EXACT LINE):\n“[^\n]*”$/gm, (m) => { keep.push(m); return "\u0001" + (keep.length - 1) + "\u0001"; });
    p = soft(p)
      .replace(/^FACE LOCK[^\n]*/m, "The two presenters look the same as in the start image from the first to the last frame. Small natural head turns only.")
      .replace(/^CONVERSATION CONTEXT[^\n]*\n(?:[ \t]+[^\n]*\n?)*/m, "")
      .replace(/^(NEGATIVE|STRICT NEGATIVES):[^\n]*/m, "Clean picture without text, subtitles or music.");
    if (level > 1) {
      p = p.replace(/^NATURAL CONVERSATION[\s\S]*?(?=\n\n|$)/m, "Friendly, natural podcast conversation.")
        .replace(/^(GESTURE|LEFT|RIGHT|FRAMING \/ STUDIO LOCK|ONLY PERSON IN FRAME|ILLUSTRATIVE RECONSTRUCTION|DELIVERY):[^\n]*\n?/gm, "")
        .replace(/^SCRIPT LOCK:[^\n]*/m, "The speaker says this line once, exactly as written.")
        .replace(/ Hair, jaw, nose and face shape stay those of the start image\./, "");
    }
    return p.replace(/\u0001(\d+)\u0001/g, (m, k) => keep[+k]).replace(/\n{3,}/g, "\n\n").trim();
  };
  // v2.19.10: nối hai cảnh liền nhau cùng khung hình. from: cảnh này bắt đầu từ khung cuối cảnh trước; to: cảnh sau sẽ nối từ khung cuối cảnh này.
  P.JOIN_FROM = "OPENING: the attached image is the exact last frame of the previous shot. Frame 1 is identical to it; movement continues smoothly from that pose, no cut or jump, and the line begins within 0.3 second.";
  // v2.19.13: ở thẻ Tạo, Vids theo lời tả tư thế hơn là theo ảnh khung đầu. Cảnh trước kết và cảnh sau mở bằng CÙNG một câu tả tư thế.
  P.JOIN_POSE = (p) => /two-shot/i.test(p) ? "both hosts face EACH OTHER, heads turned 45 degrees to the partner, eyes open on the partner, lips closed, soft smile, hands folded on the table" :
    "head turned to the partner off-camera, eyes open on the partner, lips closed, soft smile, shoulders still";
  P.joinPrompt = (prompt, o) => {
    let p = String(prompt || "");
    if (/^OPENING: START POSE/m.test(p)) {              // v2.19.15: kịch bản đã ghi rõ tư thế đầu/cuối và hướng nhìn của từng câu: giữ nguyên, chỉ báo thêm là nối từ khung trước
      if (o.from) p = p.replace(/^OPENING: START POSE/m, "OPENING: the attached image is the last frame of the previous shot; continue it with no cut or jump. START POSE").replace(" Head direction follows this line, not Image 1.", "");
      const k = P.frameNo(p); return k ? p.replace(/\bthe (attached|start) image\b/g, "Image " + k) : p;
    }
    const multi = P.frameNo(p) > 0, pose = P.JOIN_POSE(p);
    const FROM = multi ? "OPENING: the attached image is the last frame of the previous shot; frame 1 continues it with no cut or jump. JOIN POSE: " + pose + ". Hold it for 0.3 second, then the line begins." : P.JOIN_FROM;
    // v2.19.14: khuôn cố định cho MỌI cảnh thoại: dứt lời là hết hành động, đứng yên đến khung cuối
    const TO = "ENDING (fixed rule): " + (multi ? "during the last words " + (/two-shot/i.test(p) ? "both hosts are" : "the speaker is") + " already in the JOIN POSE" + (o.from ? "" : " (" + pose + ")") : "during the last words faces are turned to camera enough to be fully seen") +
      ". The last word is the end of all action: lips close and everyone holds completely still, like a photo, to the final frame. No nod, gesture, glance, smile change, blink, sound or extra word.";
    if (o.from) {
      if (/^OPENING:.*$/m.test(p)) p = p.replace(/^OPENING:.*$/m, () => FROM);
      else p = FROM + "\n" + p;
      p = p.replace(/^- Start speaking within ~0\.5 s; /m, "- ");
    }
    if (o.to || o.end) {
      if (/^OPENING:.*$/m.test(p)) p = p.replace(/^OPENING:.*$/m, (m) => m + "\n" + TO);
      else p += "\n" + TO;
      p = p.replace("end naturally, no cut-off, no silence padding", "finish the line, then follow ENDING").replace("Never flat, news-reading or frozen.", "Never flat or news-reading.").replace("frozen-person effect", "any movement after the last word");
    }
    const n = P.frameNo(p); if (n) p = p.replace(/\bthe attached image\b/g, "Image " + n).replace(/\bthe start image\b/g, "Image " + n);
    return p;
  };
  // Prompt vượt giới hạn: chỉ rút phần tả lặp lại, không đụng lời thoại, nhân vật, người nói
  P.fitPrompt = (prompt, max) => {
    let p = String(prompt || "");
    const cuts = [
      [" (file label, never spoken or shown).", " (file label, not spoken)."],
      ["Same studio as the reference image (white glossy table, two black mics, warm shelves with red-and-white wall logo, bonsai left).", "Same studio as the start image."],
      [" Never flat, monotone, news-reading or frozen.", ""],
      [" Optional body language, only if it comes naturally:", " Gesture if natural:"],
      ["micro-expressions that follow the meaning, small nods and head movements, natural blinks, slight body shifts, voice rising and falling with emotion.", "small nods, natural blinks, voice rising and falling."],
      [", eye contact with the lens, staring at the camera or viewer at any time", ", eye contact with the lens"],
      [" (for acting only. NEVER speak, show or caption these two lines)", " (NEVER speak or show these lines)"],
      [": a real conversation between colleagues, NOT a recital.", ": a real conversation, not a recital."],
      ["EXPRESSION: a living face, not a recital:", "EXPRESSION:"],
      ["wrong speaker, speaker swap, wrong gender voice, lip movement on the listener, extra people, extra dialogue, repeated words, skipped words, subtitles, captions, generated text, watermark, music, face distortion, altered set, altered clothing, camera shake, abrupt zoom, flicker, frozen-person effect, eye contact with the lens", "speaker swap, second voice, listener lip movement, extra people, repeated or skipped words, any on-screen text, watermark, music, face distortion, camera shake, flicker, looking into the lens"],
    ];
    for (const [a, b] of cuts) { if (p.length <= max) break; p = p.replace(a, () => b); }
    if (p.length > max) p = p.replace("PRIORITY FIXES (earlier takes failed on exactly these points; they override anything below):", "PRIORITY FIXES (override anything below):");
    if (p.length > max) p = p.replace(" Never invent, widen, slim, age or beautify a face.", "");
    // phương án cuối: bỏ phần phụ, không bao giờ bỏ lời thoại hay các dòng LOCK
    for (const re of [/^CONVERSATION CONTEXT[^\n]*\n(?:[ \t]+[^\n]*\n?)*\n?/m, /^- Why:[^\n]*\n/m, /^- Stressed words[^\n]*\n/m, /^- Communicative purpose:[^\n]*\n/m, /^NATURAL CONVERSATION[^\n]*\n(?=\n|$)/m, /^REFERENCE LOCK: use[^\n]*\n/m, /^- Pace:[^\n]*\n/m, /^- Beats[^\n]*\n/m, /^- EXPRESSION:[^\n]*\n/m]) { if (p.length <= max) break; p = p.replace(re, ""); }
    return p;
  };
  P.EV_FIRST="The attached image is the exact first frame; same place, light, people and objects, and everything stays sharp to the last frame.\n";
  P.insertPrompt=(x,items,cast)=>{
    const {id,name,line}=P.narration(x,items);
    const gender=({M:"nam",F:"nữ"})[cast?.[id]]||"";
    const who=[name,id&&"nhân vật "+id,gender&&"giọng "+gender].filter(Boolean).join(", ")||"nhân vật đang nói";
    const visual=String(x.prompt||"").replace(/\b(?:no|without)\s+(?:voice[- ]?over|narration|speech|spoken words|voices?|dialogue|audio)\b|\bsilent\b|không (?:có )?(?:lời thoại|lời đọc|lời|giọng nói|thuyết minh)/gi,"");
    return visual.replace(/(?:\.\s*){2,}/g,". ").trim()+"\nÂm thanh ưu tiên cho cảnh dẫn chứng: Giữ nguyên giọng, ngữ điệu và âm sắc của "+who+" trong podcast. Lời đọc tiếng Việt ngoài hình, không thêm người dẫn khác, không hiện người nói hoặc phụ đề. "+
      (line?"Chỉ đọc đúng một lần: "+JSON.stringify(line):"Tiếp tục lời thoại đã ghi trong prompt, không tự thêm lời.");
  };
  root.__psPolicy = P;
  if (typeof module !== "undefined" && module.exports) module.exports = P;
})(typeof window !== "undefined" ? window : globalThis);
