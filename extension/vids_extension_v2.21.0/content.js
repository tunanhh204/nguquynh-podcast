// Podcast Studio - Vids Helper v2.0.0 (content script chạy trong tab Google Vids)
// v2.0: JSON phải qua RÀ SOÁT (validate.js) trước khi tạo · mọi clip vào KHO TẠM (vault) kể cả bản bị loại ·
//       kiểm duyệt thật (qc.js) quyết định đạt / đạt có điều kiện / chưa đạt · lỗi lặp 2 lần -> đổi chiến lược hoặc dừng (policy.js) ·
//       chỉ clip được duyệt mới ghi ra thư mục Downloads (Podcast Studio dùng để dựng).
// Mỗi câu: mở panel Veo -> chọn chế độ ảnh động -> gắn ảnh -> chỉnh thời lượng -> dán prompt -> Tạo
//          -> xác nhận Veo ĐÃ bắt đầu tạo -> chờ clip mới thật sự xuất hiện -> tải về Downloads/<thư mục>/line_NNN.mp4
//          -> xác nhận file đã nằm trên đĩa -> mới tích ✔.
(() => {
  if (window.__psvids_loaded) return;
  window.__psvids_loaded = true;

  // ------------------------------------------------------------------ nhãn nút (EN + VI)
  const L = {
    veo: [/^video ai$/i, /^tạo (đoạn )?video bằng ai$/i, /^(create|generate) (an )?ai video( clip)?s?$/i, /^veo/i, /generate video/i, /^tạo video$/i],
    modeImage: [/^tạo ảnh động$/i, /^animate (an )?image$/i, /ảnh động/i],
    modeText: [/^tạo$/i, /^create$/i, /create from scratch/i, /tạo từ đầu/i],
    addImage: [/thêm hình ảnh/i, /thêm ảnh/i, /add (an )?(image|photo|picture)/i, /(tải|upload).*(ảnh|hình|image|photo)/i,
               /^(tải lên|upload)$/i, /khung hình đầu|first frame|start(ing)? frame/i, /chọn (ảnh|hình)|choose (an )?image/i,
               /^(\+|add|thêm|attach|đính kèm)$/i],
    uploadItem: [/tải.*lên|upload/i, /từ (máy tính|thiết bị)|from (your )?(computer|device)/i, /máy tính|computer|device/i],
    generate: [/^(tạo|generate|create|submit|send|gửi)( (video|ảnh động|animation|clip))?$/i, /^(tạo|generate|create).*(video|ảnh động|animation)$/i],
    error: /couldn.t generate|can.t generate|something went wrong|try again|prohibited|không thể tạo|đã xảy ra lỗi|vi phạm|điều khoản|terms|policy|chính sách/i,
    busy: /đang tạo|generating|creating|đang xử lý|processing|đang chuẩn bị|in progress/i,
  };
  const CLICKABLE = "button,[role=button],[role=tab],[role=menuitem],[role=option],[role=combobox],[role=listitem],[role=radio],a";
  const DEF = { imageMode: "anchor", chain: "link", adopt: true, episode: "", sessionHours: 8, durMode: "auto", timeoutSec: 300, gapMs: 2000, folder: "PodcastVideo", concurrency: 2, orderedV: 7, autoRetryMax: 0, orient: "landscape", res: "1080p", fmtV: 3, projTitle: "", autoTitle: true, autoSaveSingle: false,
    qc: false, qcRetries: 3, qcForever: true, takes: 4, qcMin: 95, qcCond: 85, qcStrict: false, qcKeep: false, qcVideo: false, aSide: "L",
    };   // shot*: tự chia cỡ cảnh (toàn / trung / cận) cho từng câu   // qc*: rà soát chất lượng clip trước khi tải   // Google Vids: chạy tối đa 2 prompt cùng lúc

  const S = {
    items: [], i: 0, running: false, stop: false, cfg: { ...DEF },
    imageDataUrl: "", imageName: "", imageDone: false, imgs: {}, imgKey: "", modeDone: false, lastErrCode: "", savedSrc: {}, rejected: {}, sessCount: 0,   // sessCount chỉ nằm trong bộ nhớ: tải lại trang / mở Vids mới = phiên mới
    review: null, reviewAck: false, raw: null, proj: "", cast: {},   // v2.0: kết quả rà soát JSON, đã xác nhận cảnh báo chưa, JSON gốc, mã dự án (kho), giới tính A/B
  };
  const PL = window.__psPolicy, PV = window.__psValidate;
  window.__psvids_api = S;

  // ------------------------------------------------------------------ tiện ích
  // ------------------------------------------------------------------ cầu nối với Side Panel
  let logs = [], pushT = 0;
  function pushLive() {
    clearTimeout(pushT);
    pushT = setTimeout(() => {
      try {
        chrome.storage.local.set({ ps_live: {
          waitForScene:S.waitForScene||null, quota, parallel: S.running ? S.effConc : null, running: S.running, i: S.i, cfg: S.cfg, imageName: S.imageName, logs, ts: Date.now(),
          review: S.review, reviewAck: S.reviewAck, proj: S.proj, cast: S.cast,
          items: S.items.map((x) => ({ n: x.n, text: x.text, plannedSec: x.secOverride || x.seconds, seconds: x.seconds, compareNote:x.compareNote||"", status:S.comparing===x?"qc":x.status || "pending", err: x.err || "", file: x.file || "",
          attempt: x.attempt || 0, runTries: x.runTries || 0, qc: x.qc || null, grade: x.grade || "", codes: x.codes || [], strategy: x.strategy || null,
          versions: (x.versions || []).map((v) => ({ id: v.id, a: v.a, ts: v.ts, fails:v.fails,warnings:v.warnings,s: v.s, g: v.g, c: v.c, st: v.st, shot: v.shot, slot: v.slot, saved: v.saved, disk: v.disk })),
          pickedVid: x.pickedVid || "", stopReason: x.stopReason || "", cands: x.cands || [], takeInfo: x.takeInfo || null, variants: x.variants==null?null:takeCount(x.variants),
          submittedAt: S.running && !S.stop && x.status==="running" ? x.submittedAt||0 : 0,
          spoken:x.spoken, displayName:x.displayName, sceneTitle:x.sceneTitle, hasImgPrompt:!!x.promptImage, scene_id:x.scene_id, shot_id:x.shot_id, speaker: x.speaker || "", kind: x.kind || "PODCAST", shotSel: x.shotSel || "", plan: x.plan || null })),
        } });
      } catch (_) {}
    }, 120);
  }
  const render = pushLive;
  function log(m) {
    logs.push({ t: new Date().toLocaleTimeString("vi-VN"), m });
    if (logs.length > 300) logs = logs.slice(-300);
    console.log("[PS]", m);
    pushLive();
  }
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const stopCheck = () => { if (S.stop) throw new Error("STOP"); };
  const err = (msg, code) => Object.assign(new Error(msg), { code: code || "" });

  const visible = (el) => {
    if (!el || !el.getBoundingClientRect) return false;
    const r = el.getBoundingClientRect();
    if (r.width < 4 || r.height < 4) return false;
    const cs = getComputedStyle(el);
    return cs.visibility !== "hidden" && cs.display !== "none";
  };
  const isOurs = () => false;   // giao diện nằm trong Side Panel, không còn chèn vào trang
  // v1.2.1: Side Panel của extension làm trang Vids bị thu hẹp (~1000px) nên panel Veo nằm ở ~36% chiều rộng,
  // ngưỡng cũ 45% loại nhầm ô prompt, nút ảnh, thumbnail và nút thời lượng. Nay dùng vị trí thật của panel Veo.
  const rawRight = (el) => el.getBoundingClientRect().left > innerWidth * 0.30;
  let _pr = null, _prT = 0;
  function panelRect() {
    if (_pr && Date.now() - _prT < 400) return _pr;
    const p = veoPanel();
    _pr = p ? p.getBoundingClientRect() : null; _prT = Date.now();
    return _pr;
  }
  const onRight = (el) => { const pr = panelRect(); return el.getBoundingClientRect().left >= (pr ? pr.left - 8 : innerWidth * 0.30); };
  const notSide = (el) => { const pr = panelRect(); return el.getBoundingClientRect().left < (pr ? pr.right - 4 : innerWidth * 0.90); };   // loại thanh biểu tượng bên phải (Video AI, Ảnh/video...)
  const labelsOf = (el) => {
    const a = ((el.getAttribute && el.getAttribute("aria-label")) || "").normalize("NFC").replace(/\s+/g, " ").trim();
    const t = (el.innerText || el.textContent || "").normalize("NFC").replace(/\s+/g, " ").trim();
    return [a, t].filter((x, i, arr) => x && arr.indexOf(x) === i);
  };
  const labelOf = (el) => labelsOf(el).join(" | ");
  const matches = (el, pats) => labelsOf(el).some((l) => l.length <= 70 && pats.some((p) => p.test(l)));
  const disabled = (b) => b.disabled || b.getAttribute("aria-disabled") === "true";

  function find(patterns, selector, opts = {}) {
    const els = [...document.querySelectorAll(selector || CLICKABLE + ",[aria-label]")]
      .filter((e) => visible(e) && !isOurs(e) && (!opts.right || (opts.raw ? rawRight(e) : onRight(e))));
    for (const p of patterns) {
      const el = els.find((e) => labelsOf(e).some((l) => l.length <= 70 && p.test(l)));
      if (el) return el;
    }
    return null;
  }

  function findAbove(patterns, box) {
    const top = box.getBoundingClientRect().top;
    const c = [...document.querySelectorAll(CLICKABLE + ",[aria-label]")]
      .filter((e) => visible(e) && !isOurs(e) && matches(e, patterns) && e.getBoundingClientRect().bottom <= top + 4);
    c.sort((a, b) => b.getBoundingClientRect().bottom - a.getBoundingClientRect().bottom);
    return c[0] || null;
  }

  function click(el) {
    const t = el.closest(CLICKABLE) || el;
    t.scrollIntoView({ block: "center" });
    for (const type of ["pointerdown", "mousedown", "pointerup", "mouseup", "click"]) {
      const Ctor = type.startsWith("pointer") && window.PointerEvent ? PointerEvent : MouseEvent;
      t.dispatchEvent(new Ctor(type, { bubbles: true, cancelable: true, view: window }));
    }
  }
  const pressKey = (el, key) => ["keydown", "keyup"].forEach((t) =>
    el.dispatchEvent(new KeyboardEvent(t, { key, code: key, bubbles: true, cancelable: true })));

  async function waitFor(fn, ms, what, code) {
    const t0 = Date.now();
    for (;;) {
      stopCheck();
      const v = fn();
      if (v) return v;
      if (Date.now() - t0 > ms) throw err("Hết thời gian chờ: " + what, code);
      await sleep(400);
    }
  }

  // ô được chọn có thể chỉ là khung bọc (role=textbox); ô gõ thật là contenteditable/textarea bên trong
  function editableOf(box) {
    if (box.tagName === "TEXTAREA" || box.tagName === "INPUT" || box.isContentEditable) return box;
    return box.querySelector("textarea,[contenteditable='true'],[contenteditable='plaintext-only']") || box;
  }
  function selectAllIn(ed) {   // chỉ chọn nội dung TRONG ô (execCommand('selectAll') đơn thuần có thể chọn cả trang)
    const sel = getSelection(), rg = document.createRange();
    rg.selectNodeContents(ed); sel.removeAllRanges(); sel.addRange(rg);
  }
  function setText(box, text) {
    const ed = editableOf(box);
    ed.focus();
    if (ed.tagName === "TEXTAREA" || ed.tagName === "INPUT") {
      const proto = ed.tagName === "TEXTAREA" ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
      Object.getOwnPropertyDescriptor(proto, "value").set.call(ed, text);
      ed.dispatchEvent(new Event("input", { bubbles: true }));
      ed.dispatchEvent(new Event("change", { bubbles: true }));
    } else {
      selectAllIn(ed);
      document.execCommand("insertText", false, text);
    }
  }
  const boxText = (b) => {
    const e = editableOf(b);
    const t = (e.value != null && e.tagName !== "DIV" ? e.value : e.innerText || e.textContent || "").trim();
    const ph = ((b.getAttribute("placeholder") || "") + "|" + (b.getAttribute("aria-label") || "") + "|" + (e.getAttribute("placeholder") || "") + "|" + (e.getAttribute("aria-label") || "")).split("|");
    return ph.includes(t) ? "" : t;    // chữ gợi ý (placeholder) không tính là đã dán
  };

  // ------------------------------------------------------------------ tìm phần tử trong panel Veo
  // Khung chứa các tab chế độ (Tạo | Chỉnh sửa | Tạo ảnh động | Mở rộng), ô prompt và nút cài đặt
  let recentPanel=null, panelCheck=0;
  function veoPanel() {
    if(recentPanel?.isConnected && visible(recentPanel))return recentPanel;
    if(Date.now()-panelCheck>600){
    panelCheck=Date.now();
    // In narrow layouts the AI panel can extend to the left edge.
    const title = [...document.querySelectorAll('h1,h2,h3,[role=heading],span,div')]
      .find(e => e.childElementCount===0 && /^(đoạn video do ai tạo|ai video clips?|ai-generated video clips?)$/i.test(e.textContent.trim()) && visible(e));
    for(let el=title?.parentElement; el && el!==document.body; el=el.parentElement){
      if(el.querySelector('textarea,[role=textbox],[contenteditable=true]') &&
         /720p|1080p|480p|Omni|Veo/i.test(el.textContent)) return recentPanel=el;
    }
    }
    const tab = find(L.modeImage, null, { right: true, raw: true }) || find(L.modeText, null, { right: true, raw: true });
    if (!tab) return null;
    for (let n = tab.parentElement; n; n = n.parentElement) {
      const r = n.getBoundingClientRect();
      if (r.width >= 300 && r.height >= 160) return n;
    }
    return null;
  }
  const NOT_PROMPT = /tìm kiếm|search|tên|title/i;
  function findPromptBox() {
    const panel = veoPanel();
    const cands = [...document.querySelectorAll("textarea,[contenteditable='true'],[role=textbox],input[type=text]")]
      .filter((e) => visible(e) && !isOurs(e) && notSide(e) && !NOT_PROMPT.test((e.getAttribute("placeholder") || "") + " " + (e.getAttribute("aria-label") || "")) &&
                     (!panel || panel.contains(e)));
    if (!cands.length) return null;
    const hint = /prompt|describe|mô tả|nhập|video/i;
    const hinted = cands.filter((c) => hint.test((c.getAttribute("placeholder") || "") + " " + (c.getAttribute("aria-label") || "")));
    const pool = hinted.length ? hinted : cands.filter(onRight);
    if (!pool.length) return null;
    pool.sort((a, b) => b.getBoundingClientRect().width * b.getBoundingClientRect().height -
                        a.getBoundingClientRect().width * a.getBoundingClientRect().height);
    return pool[0];
  }

  function findGenerate(box) {
    const br = box.getBoundingClientRect();
    let n = box;
    for (let up = 0; up < 10 && n; up++, n = n.parentElement) {
      const c = [...n.querySelectorAll(CLICKABLE)].filter((b) => {
        if (!visible(b) || disabled(b) || isOurs(b)) return false;
        if (b.getAttribute("role") === "tab") return false;
        if (b.getBoundingClientRect().bottom <= br.top + 4) return false;
        return matches(b, L.generate);
      });
      c.sort((a, b2) => Math.abs(a.getBoundingClientRect().top - br.bottom) - Math.abs(b2.getBoundingClientRect().top - br.bottom));
      if (c[0]) return c[0];
    }
    return null;
  }

  async function openVeoPanel() {
    if (findPromptBox()) return;
    const el = find(L.veo);
    if (!el) throw err("Không tìm thấy nút Veo / Tạo video. Hãy mở panel Veo thủ công rồi bấm Tiếp tục.", "PANEL");
    click(el);
    await sleep(1500);
  }

  // Panel Veo có 2 trạng thái: thu gọn (chỉ tab + ô prompt, nút "Mở rộng") và mở rộng (có vùng thêm ảnh, nút "Cài đặt tạo video", nút "Thu gọn").
  // Các nút cần thiết chỉ tồn tại khi đã mở rộng.
  const expandBtn = () => [...document.querySelectorAll("button,[role=button]")].find((e) => visible(e) && !isOurs(e) && e.getAttribute("role") !== "tab" &&
    /^(mở rộng|expand)$/i.test(((e.getAttribute("aria-label") || e.innerText || "")).trim()) && onRight(e) && notSide(e));
  const collapseBtn = () => [...document.querySelectorAll("button,[role=button]")].find((e) => visible(e) && !isOurs(e) && e.getAttribute("role") !== "tab" &&
    /^(thu gọn|collapse)$/i.test(((e.getAttribute("aria-label") || e.innerText || "")).trim()));
  // v1.8.0: bấm giả lập thường không mở rộng được panel Veo -> kiểm tra kết quả, không được thì bấm chuột thật (chrome.debugger)
  async function ensureExpanded() {
    let did = false;
    for (let k = 0; k < 3; k++) {
      const b = expandBtn();
      if (!b) return did || !!collapseBtn();
      did = true;
      if (k === 0) click(b); else { const r = await realClick(b); if (!r.ok) log("⚠ Bấm chuột thật (Mở rộng) không được: " + r.err); }
      await sleep(1100);
    }
    return did && !expandBtn();
  }
  async function selectMode(kind) {
    const pats = kind === "image" ? L.modeImage : L.modeText;
    const tab0 = [...document.querySelectorAll("[role=tab]")].filter((e) => visible(e) && !isOurs(e) && matches(e, pats))[0];
    if (tab0) {
      if (tab0.getAttribute("aria-selected") === "true") return true;
      click(tab0); S.imageDone = false; S.imgKey = ""; await sleep(1000); return true;      // đổi chế độ thì ảnh cũ không còn
    }
    const bx = findPromptBox();
    let el = (bx && findAbove(pats, bx)) || (kind === "image" ? find(pats) : null);
    if (!el && kind === "text") return true;
    if (!el) {
      const dds = [...document.querySelectorAll("[role=combobox],[aria-haspopup=listbox],[aria-haspopup=menu]")].filter((e) => visible(e) && !isOurs(e));
      for (const dd of dds) { click(dd); await sleep(500); el = find(pats); if (el) break; }
    }
    if (el) { click(el); await sleep(900); return true; }
    return false;
  }

  // ------------------------------------------------------------------ CỠ CẢNH -> ẢNH KHUNG ĐẦU (toàn cảnh 2 nhân vật / cận cảnh từng nhân vật)
  // <<SHOTS
  // Ô ảnh: wide | closeA closeB   (A/B = người nói)
  // Cỡ cảnh của câu: wide (cả 2 nhân vật) | close (cận cảnh người đang nói)
  // v2.0.1: đã bỏ trung cảnh (midA/midB/midAB) và cận cảnh nhiều người (closeAB). Thiếu ảnh cận thì lùi về toàn cảnh.
  const SLOT_NAME = { wide: "Toàn cảnh", closeA: "Cận cảnh · người A", closeB: "Cận cảnh · người B", sheetA: "Nhiều góc · người A", sheetB: "Nhiều góc · người B",
    wideF: "Toàn cảnh · nhìn nhau", closeAF: "Cận cảnh người A · nhìn bạn dẫn", closeBF: "Cận cảnh người B · nhìn bạn dẫn" };
  const SHOT_CHAIN = (spk) => ({
    wide: ["wide"],
    close: ["close" + spk, "wide"],
  });
  // cỡ cảnh cũ (đã lưu trong phiên / file JSON cũ) -> cỡ cảnh còn dùng: trung -> cận người nói; cảnh nhiều người -> toàn cảnh
  const LEGACY_SHOT = { mid: "close", mcu: "close", cu: "close", mid2: "wide", close2: "wide" };
  const normShot = (v) => LEGACY_SHOT[v] || v;
  const hasImg = (k) => !!(S.imgs[k] && S.imgs[k].url);
  const spkOf = (it) => (String(it.speaker || "A").toUpperCase() === "B" ? "B" : "A");
  const slotLevel = (k) => (k.startsWith("close") ? "close" : "wide");
  const slotSingle = (k) => /^close[AB]$/.test(k);                // ảnh chỉ có 1 người
  function slotFor(it) {
    const chain = SHOT_CHAIN(spkOf(it))[(it.plan && it.plan.shot) || "wide"] || ["wide"];
    return { want: chain[0], slot: chain.find(hasImg) || "" };
  }
  // v2.20.0: BỘ KHUNG CHUẨN. Mỗi cảnh mở bằng một ảnh gốc nét đúng tư thế ghi trong kịch bản (nhìn ống kính / nhìn nhau),
  // không cắt khung từ clip trước nữa nên độ nhòe và sai mặt không cộng dồn. Chưa nạp ảnh "nhìn nhau" nào thì chạy cách cũ (khung nối + ảnh nhiều góc).
  const anchorOn = () => S.cfg.imageMode === "anchor" && ["wideF", "closeAF", "closeBF"].some(hasImg);
  const multiOn = () => S.cfg.imageMode === "multi" || (S.cfg.imageMode === "anchor" && !anchorOn());
  // ảnh thật sự dùng cho tư thế at ("start" | "end") của câu; slot vẫn là khung hình (toàn / cận A / cận B)
  function frameKey(it, slot, at) {
    if (!slot || !anchorOn()) return slot;
    return PL.poseOf(it.prompt, at || "start") === "face" ? slot + "F" : slot;
  }
  // v2.21.0: ảnh khung đầu riêng của một cảnh dẫn chứng, khóa theo mã cảnh (vd. "ev:t3_5") nên không lẫn sang tập khác
  const evImage = (it) => (it.kind === "EVIDENCE" && it.shot_id && S.imgs["ev:" + it.shot_id]) || null;
  const slotName = (k) => SLOT_NAME[k] || (/^ev:/.test(k) ? "Dẫn chứng · câu " + ((S.items.find((x) => "ev:" + x.shot_id === k) || {}).n || k.slice(3)) : k);
  function planShots() {
    // v2.2.4: KHÔNG tự chia cỡ cảnh. Cỡ cảnh của mỗi câu lấy đúng từ prompts.json ("shot": "wide" | "close"), hoặc do bạn chọn tay trong danh sách.
    S.items.forEach((it) => {
      if (it.shotSel) it.shotSel = normShot(it.shotSel);
      if (it.kind === "EVIDENCE") { it.plan = { shot: "", why: evImage(it) ? "Câu dẫn chứng: tạo ảnh động từ ảnh riêng" : "Câu dẫn chứng: tạo từ chữ, không dùng ảnh", slot: "", want: "" }; return; }
      const shot = it.shotSel === "wide" || it.shotSel === "close" ? it.shotSel : "";
      it.plan = { shot, why: shot ? "cỡ cảnh ghi trong prompts.json / bạn chọn" : "THIẾU cỡ cảnh: prompts.json phải ghi 'shot' là wide hoặc close" };
      if (shot) { const r = slotFor(it); it.plan.slot = r.slot; it.plan.want = r.want; } else { it.plan.slot = ""; it.plan.want = ""; }
    });
  }
  // v2.0: prompt theo cỡ cảnh (policy.js): khung 1 người -> SINGLE-SPEAKER; khung 2 người -> bỏ SINGLE-SPEAKER, ghi rõ NGƯỜI NÓI / NGƯỜI NGHE / khẩu hình
  function adaptPrompt(p, slot, it) {
    return PL.adaptPrompt(p, { slot, spk: spkOf(it || {}), cast: S.cast, side: S.cfg.aSide });
  }
  // SHOTS>>

  // ------------------------------------------------------------------ gắn ảnh khung đầu (nhiều cách, có kiểm tra)
  function dataUrlToFile(url, name) {
    const [head, b64] = url.split(",");
    const mime = (head.match(/:(.*?);/) || [])[1] || "image/png";
    const bin = atob(b64);
    const u8 = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
    return new File([u8], name || "frame.png", { type: mime });
  }
  const fileInputs = () => [...document.querySelectorAll("input[type=file]")].filter((i) => !isOurs(i));
  const imgOk = (i) => !i.accept || /image|png|jpe?g|webp|\*/i.test(i.accept);
  // "thumbnail" nhỏ ở nửa phải = dấu hiệu ảnh đã được gắn
  const thumbCount = () => [...document.querySelectorAll("img,canvas,[style*='background-image']")]
    .filter((e) => { if (!visible(e) || isOurs(e) || !onRight(e)) return false; const r = e.getBoundingClientRect(); return r.width <= 260 && r.height <= 260 && r.width >= 24; }).length;
  const nameShown = () => S.imageName && [...document.querySelectorAll("*")].some((e) => !isOurs(e) && e.children.length === 0 && visible(e) && (e.textContent || "").includes(S.imageName));

  // v1.8.1: khi đã có ảnh trong panel thì nút "Thêm hình ảnh" biến mất (thay bằng "Xoá hình ảnh"),
  // nên đổi sang ảnh khác (vd. trung cảnh -> cận cảnh) phải xoá ảnh cũ trước.
  const RM_IMG = /^(xoá|xóa|remove|delete)\s+(hình ảnh|hình|ảnh|image|photo|picture)/i;
  const removeImgBtn = () => [...document.querySelectorAll("button,[role=button]")].find((e) => visible(e) && !isOurs(e) && onRight(e) && matches(e, [RM_IMG]));
  async function clearAttachedImage() {
    let n = 0;
    for (let k = 0; k < 4; k++) {
      const b = removeImgBtn();
      if (!b) { if (n) log("Ảnh: đã xoá ảnh cũ trong panel."); return true; }
      n++;
      if (k === 0) click(b); else { const r = await realClick(b); if (!r.ok) log("⚠ Bấm chuột thật (Xoá hình ảnh) không được: " + r.err); }
      const t0 = Date.now();
      while (Date.now() - t0 < 1800 && removeImgBtn()) await sleep(250);
    }
    return !removeImgBtn();
  }

  async function attachImage(strict=false) {
    if (!S.imageDataUrl) throw err("Chưa nạp ảnh khung đầu trong panel (mục Cài đặt).", "IMAGE");
    const file = dataUrlToFile(S.imageDataUrl, S.imageName);
    await ensureExpanded();
    if (!(await clearAttachedImage()) && strict)throw err("Chưa gỡ được ảnh cũ trong Vids. Đã dừng để không tạo nhầm gương mặt.","CHAIN");
    if (!strict && removeImgBtn()) log("⚠ Chưa xoá được ảnh cũ trong panel, vẫn thử gắn ảnh mới.");
    await sleep(400);
    const box = findPromptBox();
    const base = thumbCount();
    const seen = new Set(fileInputs());
    const attached = async (ms) => {
      const t0 = Date.now();
      while (Date.now() - t0 < ms) { if (removeImgBtn() || thumbCount() > base || nameShown()) return true; await sleep(400); }
      if(strict && ms>=6000)throw err("Vids chưa xác nhận ảnh khung đầu. Đã dừng trước khi gửi.","CHAIN");
      return false;
    };
    const inject = (inp) => {
      const dt = new DataTransfer(); dt.items.add(file);
      inp.files = dt.files;
      inp.dispatchEvent(new Event("input", { bubbles: true }));
      inp.dispatchEvent(new Event("change", { bubbles: true }));
    };
    const tryInputs = async (label) => {
      const inp = fileInputs().find((i) => !seen.has(i) && imgOk(i)) || fileInputs().find(imgOk);
      if (!inp) return false;
      inject(inp); seen.add(inp);
      const ok = await attached(6000);
      log("Ảnh: " + label + (ok ? " ✔ đã thấy ảnh gắn." : " (đã đưa file vào, chưa thấy hiện thumbnail)"));
      return true;      // đã đưa file vào ô chọn file thật: chấp nhận
    };

    // lên đạn cho inject.js: mọi lần trang mở hộp thoại chọn file sẽ nhận ảnh của mình
    S._delivered = false;
    window.postMessage({ __ps: "arm", url: S.imageDataUrl, name: S.imageName, ms: 40000 }, "*");
    const disarm = () => window.postMessage({ __ps: "disarm" }, "*");
    try {
    // Cách 1: ô chọn file đã có sẵn
    if (await tryInputs("ô chọn file có sẵn")) return;

    // Cách 2: bấm nút thêm ảnh (và mục "Tải lên" nếu mở menu)
    const near = (el) => !box || Math.abs(el.getBoundingClientRect().top - box.getBoundingClientRect().top) < 520;
    await ensureExpanded();
    const addBtns = [];
    const SKIP_ICON = /đề xuất|tắt tiếng|thao tác|tạo lại|chèn|kéo dài|chỉnh sửa|tăng độ|cài đặt|mở rộng|thu gọn|xóa|delete|close|đóng|phát|chia sẻ|nhận xét|hoàn tác|làm lại|thu phóng|phóng to|thu nhỏ/i;
    for (const p of L.addImage) {
      for (const e of document.querySelectorAll(CLICKABLE + ",[aria-label]")) {
        if (visible(e) && !isOurs(e) && onRight(e) && near(e) && matches(e, [p]) && !addBtns.includes(e) && !matches(e, L.generate) && e !== box && !(box && (box.contains(e) || e.contains(box))) && !e.matches("textarea,[contenteditable],[role=textbox]")) addBtns.push(e);
      }
    }
    // nút chỉ có biểu tượng (+, ảnh) nằm sát phía trên/bên trái ô prompt (không có nhãn chữ)
    if (box && panelRect()) {
      const br0 = box.getBoundingClientRect();
      const icons = [...document.querySelectorAll("button,[role=button]")].filter((e) => visible(e) && !isOurs(e) && onRight(e) && notSide(e) &&
        e.getAttribute("role") !== "tab" && !addBtns.includes(e) && !(box.contains(e) || e.contains(box)) && !matches(e, L.generate) &&
        !(e.innerText || "").trim() && !SKIP_ICON.test(labelOf(e)) && e.getBoundingClientRect().width <= 96 && e.getBoundingClientRect().height <= 96 &&
        e.getBoundingClientRect().bottom <= br0.bottom + 6 && e.getBoundingClientRect().top >= br0.top - 220);
      icons.sort((a, b) => Math.abs(a.getBoundingClientRect().top - br0.top) - Math.abs(b.getBoundingClientRect().top - br0.top));
      addBtns.push(...icons.slice(0, 3));
    }
    // 2a) thả file thẳng lên vùng "Thêm hình ảnh"
    for (const b of addBtns.slice(0, 3)) {
      let n = b;
      for (let k = 0; k < 3 && n; k++, n = n.parentElement) {
        const dt = new DataTransfer(); dt.items.add(file);
        for (const type of ["dragenter", "dragover", "drop"]) n.dispatchEvent(new DragEvent(type, { bubbles: true, cancelable: true, dataTransfer: dt }));
        if (await attached(1200)) { log("Ảnh: thả file vào '" + labelOf(b).slice(0, 30) + "' ✔"); return; }
      }
    }
    for (const b of addBtns.slice(0, 4)) {
      click(b); await sleep(800);
      if (S._delivered) { await attached(6000); log("Ảnh: bắt hộp thoại chọn file ✔ (sau khi bấm '" + labelOf(b).slice(0, 30) + "')"); return; }
      if (await tryInputs("sau khi bấm '" + labelOf(b).slice(0, 30) + "'")) return;
      if (!popupDump() && !find(L.uploadItem, null, { right: false })) {          // bấm giả lập không có tác dụng -> bấm chuột thật
        const rr = await realClick(b); await sleep(1000);
        if (!rr.ok) log("⚠ Bấm chuột thật không được: " + rr.err);
        if (S._delivered) { await attached(6000); log("Ảnh: bắt hộp thoại chọn file ✔ (bấm thật '" + labelOf(b).slice(0, 30) + "')"); return; }
        if (await tryInputs("sau khi bấm thật '" + labelOf(b).slice(0, 30) + "'")) return;
      }
      const up = find(L.uploadItem, null, { right: false });
      if (up && up !== b) {
        log("Ảnh: menu có mục '" + labelOf(up).slice(0, 40) + "', bấm vào.");
        click(up); await sleep(900);
        if (S._delivered) { await attached(6000); log("Ảnh: bắt hộp thoại chọn file ✔"); return; }
        if (await tryInputs("mục Tải lên")) return;
        await realClick(up); await sleep(1000);
        if (S._delivered) { await attached(6000); log("Ảnh: bắt hộp thoại chọn file ✔ (bấm thật mục Tải lên)"); return; }
        if (await tryInputs("mục Tải lên (bấm thật)")) return;
      } else log("Ảnh: bấm '" + labelOf(b).slice(0, 30) + "' nhưng chưa thấy mục tải lên. Menu: " + (popupDump() || "(trống)"));
      pressKey(document.body, "Escape"); await sleep(300);
    }

    // Cách 3: kéo-thả file vào vùng panel
    if (box) {
      const targets = []; let n = box;
      for (let k = 0; k < 7 && n; k++, n = n.parentElement) targets.push(n);
      for (const t of targets) {
        const dt = new DataTransfer(); dt.items.add(file);
        for (const type of ["dragenter", "dragover", "drop"]) t.dispatchEvent(new DragEvent(type, { bubbles: true, cancelable: true, dataTransfer: dt }));
        if (await attached(1200)) { log("Ảnh: gắn bằng kéo-thả ✔"); return; }
      }
      // Cách 4: dán ảnh vào ô prompt
      box.focus();
      const dt2 = new DataTransfer(); dt2.items.add(file);
      box.dispatchEvent(new ClipboardEvent("paste", { bubbles: true, cancelable: true, clipboardData: dt2 }));
      if (await attached(2500)) { log("Ảnh: gắn bằng dán ✔"); return; }
    }
    log("Ảnh (chẩn đoán tự động): panel " + (collapseBtn() ? "đã mở rộng" : expandBtn() ? "VẪN THU GỌN" : "không rõ") + "; ảnh cũ " + (removeImgBtn() ? "VẪN CÒN" : "không còn") + "; nút thêm ảnh thấy " + addBtns.length + "; ô file " + fileInputs().length + "; menu: " + (popupDump() || "(trống)"));
    throw err("Không gắn được ảnh tự động. Hãy bấm 'Chẩn đoán' (copy kết quả gửi lại) hoặc gắn ảnh thủ công rồi bấm Tiếp tục.", "IMAGE");
    } finally { disarm(); }
  }
  window.addEventListener("message", (e) => { if (e.source === window && e.data && e.data.__ps === "delivered") S._delivered = true; });

  // ------------------------------------------------------------------ v2.19.11: gắn nhiều ảnh ở thẻ Tạo › Thành phần (Vids cho tối đa 3 ảnh)
  // Câu này cần gắn những ảnh nào. Toàn cảnh: nhiều góc A + nhiều góc B + khung đầu. Cận cảnh: nhiều góc của người đang quay + khung đầu.
  function sheetsFor(it, slot) {
    if (!multiOn() || it.kind === "EVIDENCE") return null;
    if (!hasImg("sheetA") && !hasImg("sheetB")) return null;            // dự án chưa có ảnh nhiều góc: dùng 1 ảnh như trước
    const keys = slotSingle(slot) ? ["sheet" + slot.slice(-1)] : S.cfg.aSide === "R" ? ["sheetB", "sheetA"] : ["sheetA", "sheetB"];
    const miss = keys.filter((k) => !hasImg(k));
    if (miss.length) throw err("Câu " + it.n + " thiếu ảnh " + miss.map((k) => SLOT_NAME[k]).join(", ") + ". Nạp ảnh ở Cài đặt.", "IMAGE");
    return keys.map((k) => ({ url: S.imgs[k].url, name: S.imgs[k].name || k + ".png" }));
  }
  // khung nhập: khối nhỏ nhất chứa cả ô prompt và nút cài đặt
  function composer() {
    const box = findPromptBox(), chip = durChip(); if (!box) return null;
    let n = box.parentElement;
    while (n && n !== document.body && !(chip && n.contains(chip))) n = n.parentElement;
    return n && n !== document.body ? n : box.parentElement;
  }
  const DLG = "[role=dialog],[role=menu],[role=listbox],[aria-modal=true]";
  const inDialog = (e) => !!e.closest(DLG);
  // v2.19.12: bảng chọn nguồn ảnh (Hình đại diện · Drive · Ảnh · Tải lên) nằm ngay trong khung nhập, không phải hộp thoại.
  const TRAY = [/^(hình đại diện|avatars?)$/i, /^(google )?drive$/i, /^(ảnh|photos?|google photos)$/i, /^(tải lên|upload)$/i];
  function ingTray() {
    const c = composer(); if (!c) return null;
    const btn = [...c.querySelectorAll("button,[role=button],[role=menuitem]")].filter((e) => visible(e) && !inDialog(e));
    const hit = TRAY.map((p) => btn.find((e) => labelsOf(e).some((l) => p.test(l.trim()))));
    const up = hit[3], tiles = hit.filter(Boolean); if (!up || tiles.length < 2) return null;
    let n = up.parentElement; while (n && n !== c && !tiles.every((t) => n.contains(t))) n = n.parentElement;
    return { up, tiles, root: n && n !== c && !n.contains(findPromptBox()) ? n : null };
  }
  const inTray = (e, t) => !!t && (t.tiles.some((b) => b.contains(e)) || !!(t.root && t.root.contains(e) && !e.closest("[contenteditable]")));
  // ô file của riêng nút Tải lên: ô có tổ tiên chung gần nhất với nút, cùng mức thì lấy ô đứng ngay trước nút
  function trayInput(t) {
    const c = composer(), all = fileInputs().filter((i) => imgOk(i) && c && c.contains(i));
    for (let n = t.up; n && c.contains(n); n = n.parentElement) {
      const near = all.filter((i) => n.contains(i)); if (!near.length) continue;
      const pre = near.filter((i) => i.compareDocumentPosition(t.up) & Node.DOCUMENT_POSITION_FOLLOWING);
      return pre.length ? pre[pre.length - 1] : near[0];
    }
    return null;
  }
  async function closeTray() {
    if (!ingTray()) return true;
    pressKey(document.activeElement || document.body, "Escape"); await sleep(400);
    if (ingTray()) { const b = ingButton(); if (b) { click(b); await sleep(500); } }
    if (ingTray()) { const b = findPromptBox(); if (b) { click(b); await sleep(400); } }
    return !ingTray();
  }
  const hasBg = (e) => { const b = e.getBoundingClientRect(); return b.width >= 20 && b.width <= 220 && b.height >= 20 && b.height <= 220 && /url\(/.test(getComputedStyle(e).backgroundImage); };
  function ingThumbs() {                                  // ảnh nhỏ đang nằm trong khung nhập, không tính biểu tượng trong bảng chọn nguồn
    const c = composer(); if (!c) return [];
    const out = [], tray = ingTray(), chip = durChip();
    const els = [...c.querySelectorAll("*")].filter((e) => e.matches("img,canvas") || (!e.closest("svg") && hasBg(e)));
    for (const e of els) {
      if (inDialog(e) || !visible(e) || inTray(e, tray) || (chip && chip.contains(e))) continue;
      const b = e.getBoundingClientRect(); if (b.width < 20 || b.height < 20 || b.width > 220 || b.height > 220) continue;
      const x = b.left + b.width / 2, y = b.top + b.height / 2;
      if (!out.some((o) => Math.hypot(o.x - x, o.y - y) < 12)) out.push({ e, x, y });
    }
    return out;
  }
  const RM_ING = /^(xoá|xóa|gỡ|bỏ|remove|delete)(\s|$)/i;
  const ingRemovers = () => { const c = composer(); return c ? [...c.querySelectorAll("button,[role=button]")].filter((e) => !inDialog(e) && !inTray(e, ingTray()) && labelsOf(e).some((l) => l.length <= 80 && RM_ING.test(l) && !/tất cả|câu lệnh|văn bản|\ball\b|prompt|text/i.test(l))) : []; };
  const ingCount = () => Math.max(ingThumbs().length, ingRemovers().length);
  // nút × không có nhãn nằm trên góc một ảnh nhỏ
  function cornerX(t) {
    const c = composer(), r0 = t.e.getBoundingClientRect(), tray = ingTray();
    return [...c.querySelectorAll("button,[role=button]")].find((b) => { const r = b.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2; return visible(b) && !inTray(b, tray) && !b.contains(t.e) && r.width <= 36 && r.height <= 36 && x >= r0.left - 14 && x <= r0.right + 14 && y >= r0.top - 14 && y <= r0.bottom + 14 && /^$|^(close|cancel|clear|đóng)$/i.test(labelOf(b).trim()); }) || null;
  }
  const hover = (e) => { for (let n = e, k = 0; n && k < 3; n = n.parentElement, k++) for (const t of ["pointerover", "pointerenter", "mouseover", "mouseenter", "mousemove"]) n.dispatchEvent(new MouseEvent(t, { bubbles: true, view: window })); };
  async function dropIng(b) {                             // bấm một nút gỡ, chờ số ảnh giảm
    const n = ingCount();
    for (const real of [false, true]) {
      if (real) await realClick(b); else click(b);
      for (let k = 0; k < 8; k++) { await sleep(200); if (ingCount() < n) return true; }
      if (!b.isConnected) break;
    }
    return ingCount() < n;
  }
  async function clearIng() {
    await closeTray();
    for (let k = 0; k < 6; k++) {
      const t = ingThumbs(); if (!ingCount()) break;
      let b = ingRemovers()[0];
      if (!b && t.length) { hover(t[0].e); await sleep(400); b = ingRemovers()[0] || cornerX(t[0]); }
      if (!b || !(await dropIng(b))) break;
    }
    if (ingCount()) { await selectMode("image"); await sleep(500); await selectMode("text"); await ensureExpanded(); await sleep(500); }
    const left = ingCount();
    if (left && (ingRemovers().length || S.ingUsed)) throw err("Chưa gỡ được ảnh cũ ở mục Thành phần. Đã dừng, chưa gửi. Hãy tự gỡ các ảnh đó rồi thử lại.", "IMAGE");
    S.ing = []; S.ingTotal = left;
  }
  const openDialogs = (before) => [...document.querySelectorAll(DLG)].filter((e) => visible(e) && !(before && before.has(e)) && !e.contains(findPromptBox()));
  function ingButton() {
    const c = composer(), tray = ingTray(); if (!c) return null;
    const els = [...c.querySelectorAll(CLICKABLE + ",[aria-label]")].filter((e) => visible(e) && !inDialog(e) && !inTray(e, tray) && e.getAttribute("role") !== "tab" && !e.matches("textarea,[contenteditable],[role=textbox]"));
    for (const p of [/thành phần|ingredient/i, ...L.addImage]) { const e = els.find((x) => !RM_ING.test(labelOf(x)) && labelsOf(x).some((l) => l.length <= 90 && p.test(l))); if (e) return e; }
    return null;
  }
  function dumpIng(dl) {
    const show = (root) => [...root.querySelectorAll("button,[role=button],[role=tab],[role=menuitem],[role=option],input,iframe,img")].filter((e) => e.matches("input[type=file]") || visible(e)).slice(0, 40)
      .map((e) => { const b = e.getBoundingClientRect(); return [(e.getAttribute("role") || e.tagName).toLowerCase(), labelOf(e).slice(0, 60) || e.alt || e.type || "", Math.round(b.left) + "," + Math.round(b.top) + " " + Math.round(b.width) + "x" + Math.round(b.height)].join("|"); });
    const c = composer();
    const lean = () => {                                  // khung nhập rút gọn, không kèm nội dung prompt và dữ liệu ảnh
      const k = c.cloneNode(true); k.querySelectorAll("svg,path,style,script").forEach((e) => e.remove());
      k.querySelectorAll("[contenteditable]").forEach((e) => { [...e.querySelectorAll("*")].forEach((x) => { if (!x.children.length && !x.matches("img")) x.textContent = ""; }); [...e.childNodes].forEach((x) => { if (x.nodeType === 3) x.remove(); }); });
      return k.outerHTML.replace(/\s(jsaction|jslog|jsname|jscontroller|jsmodel|jsshadow|ssk|d)="[^"]*"/g, "").replace(/(src|href)="([^"]{0,40})[^"]*"/g, '$1="$2"').replace(/url\([^)]{40,}\)/g, "url(…)").slice(0, 7000);
    };
    return { tray: !!ingTray(), removers: ingRemovers().map((e) => labelOf(e).slice(0, 60)), html: c ? lean() : "", dialogs: dl.map((d) => ({ role: d.getAttribute("role"), text: (d.innerText || "").replace(/\s+/g, " ").slice(0, 300), els: show(d) })), composer: c ? show(c) : [], thumbs: ingThumbs().length, iframes: [...document.querySelectorAll("iframe")].filter(visible).map((f) => (f.src || "").slice(0, 80)) };
  }
  async function addIng(im) {
    const n0 = ingCount(), got = () => ingCount() > n0;
    const file = dataUrlToFile(im.url, im.name), base = im.name.replace(/\.\w+$/, "").toLowerCase();
    const before = new Set([...document.querySelectorAll(DLG)].filter(visible)), oldInputs = new Set(fileInputs()), used = new Set();
    S._delivered = false; let sent = 0, opened = 0, lastAct = 0, tiles = null, tilePicked = false;
    const srcImg = (e) => e.currentSrc || e.src || "", nameIn = (e) => [e.alt, e.title, e.getAttribute("aria-label")].some((t) => t && t.toLowerCase().includes(base));
    const arm = () => window.postMessage({ __ps: "arm", url: im.url, name: im.name, ms: 60000 }, "*");
    arm(); await sleep(50);
    const act = async (e, real) => { used.add(e); lastAct = Date.now(); if (real) await realClick(e); else click(e); await sleep(700); };
    const pick = (roots, pats) => { for (const p of pats) for (const d of roots) { const e = [...d.querySelectorAll(CLICKABLE + ",[aria-label],label")].find((x) => visible(x) && !used.has(x) && !disabled(x) && labelsOf(x).some((l) => l.length <= 60 && p.test(l))); if (e) return e; } return null; };
    try {
      const t0 = Date.now();
      while (Date.now() - t0 < 45000) {
        stopCheck();
        if (S._delivered && !sent) sent = Date.now();
        const dl = openDialogs(before), tray = ingTray();
        if (got() && sent && !dl.length) {                // ảnh đã hiện trong khung nhập: chờ số ảnh đứng yên rồi đóng bảng chọn nguồn
          await closeTray(); let c0 = ingCount();
          for (let k = 0; k < 3; k++) { await sleep(300); const c1 = ingCount(); if (c1 !== c0) { c0 = c1; k = -1; if (Date.now() - t0 > 45000) break; } }
          if (got()) return true;
        }
        if (tray && !sent) {                              // bấm Tải lên trong bảng; nếu trang không mở ô chọn file thì đưa thẳng ảnh vào ô file của nút đó
          log("Ảnh " + im.name + ": bấm '" + labelOf(tray.up).slice(0, 30) + "' trong bảng Thành phần.");
          click(tray.up); for (let k = 0; k < 8 && !S._delivered; k++) await sleep(200);
          if (!S._delivered) {
            window.postMessage({ __ps: "disarm" }, "*"); await sleep(100);
            const inp = S._delivered ? null : trayInput(ingTray() || tray);
            if (inp) { const dt = new DataTransfer(); dt.items.add(file); inp.files = dt.files; inp.dispatchEvent(new Event("input", { bubbles: true })); inp.dispatchEvent(new Event("change", { bubbles: true })); log("Ảnh " + im.name + ": đưa thẳng vào ô file của nút Tải lên."); }
            else if (!S._delivered) break;
          }
          sent = lastAct = Date.now(); continue;
        }
        if (got() && dl.length) {                         // đã thấy ảnh trong khung nhập: đóng bảng còn mở
          if (dl.length) { const done = pick(dl, [/^(xong|done|đóng|close)$/i]); if (done) await act(done); if (openDialogs(before).length) { pressKey(document.activeElement || document.body, "Escape"); await sleep(400); } }
          await sleep(300); if (got()) return true;
        }
        if (!dl.length && !sent) {
          if (opened >= 4) break;
          if (Date.now() - lastAct > 1200) { const b = ingButton(); if (!b) break; await act(b, opened % 2 === 1); used.delete(b); opened++; }
        } else if (!sent) {
          const same = [...dl.flatMap((d) => [...d.querySelectorAll("img,[aria-label],[title]")])].find((e) => visible(e) && !used.has(e) && nameIn(e));
          const inp = fileInputs().find((i) => imgOk(i) && !used.has(i) && (!oldInputs.has(i) || dl.some((d) => d.contains(i))));
          if (same) { await act(same); tilePicked = true; sent = Date.now(); }     // ảnh đã có trong thư viện dự án: dùng lại, không tải lên lần nữa
          else if (inp) {
            used.add(inp); const dt = new DataTransfer(); dt.items.add(file); inp.files = dt.files;
            inp.dispatchEvent(new Event("input", { bubbles: true })); inp.dispatchEvent(new Event("change", { bubbles: true })); sent = Date.now();
          } else {
            tiles = new Set(dl.flatMap((d) => [...d.querySelectorAll("img")].map(srcImg)));
            const up = pick(dl, [/chọn tệp|duyệt|browse|select (a )?file/i, /từ (máy tính|thiết bị)|from (your )?(computer|device)/i, /tải.*lên|upload/i, /^(hình ảnh|ảnh|images?|photos?)$/i, /thêm (hình )?ảnh|add (an )?image/i]);
            if (up) { await act(up); if (!S._delivered && !openDialogs(before).length && !got()) { await act(up, true); } }
            else if (Date.now() - lastAct > 5000) break;
          }
        } else if (dl.length && Date.now() - sent > 1500 && Date.now() - lastAct > 1500) {   // ảnh đã đưa vào, bảng còn mở: xác nhận
          const ok = pick(dl, [/^(thêm|chèn|xong|chọn|áp dụng|sử dụng|dùng|insert|add|done|select|apply|use)( (vào|ảnh|hình ảnh|to|image|thành phần|ingredients?).*)?$/i]);
          // bảng là thư viện: chỉ bấm đúng ảnh vừa tải lên (đúng tên, hoặc là ảnh mới duy nhất); không chắc thì thôi
          const all = tiles ? dl.flatMap((d) => [...d.querySelectorAll("img")]).filter((e) => visible(e) && e.getBoundingClientRect().width >= 40) : [];
          const named = all.filter((e) => nameIn(e)), fresh = all.filter((e) => !tiles.has(srcImg(e)));
          const tile = named.length ? named[0] : new Set(fresh.map(srcImg)).size === 1 ? fresh[0] : null;
          if (tile && !used.has(tile) && !tilePicked) { tilePicked = true; await act(tile); }
          else if (ok) await act(ok);
        }
        await sleep(300);
      }
      const dl = openDialogs(before);
      S.ingDiag = { image: im.name, sent: !!sent, opened, ...dumpIng(dl) };
      if (dl.length) { pressKey(document.activeElement || document.body, "Escape"); await sleep(500); }
      if (!sent) {                                       // không mở được bảng: thử thả, rồi dán ảnh vào ô prompt
        const box = findPromptBox();
        for (const type of ["drop", "paste"]) {
          const dt = new DataTransfer(); dt.items.add(file);
          if (type === "drop") for (const t of ["dragenter", "dragover", "drop"]) box.dispatchEvent(new DragEvent(t, { bubbles: true, cancelable: true, dataTransfer: dt }));
          else { box.focus(); box.dispatchEvent(new ClipboardEvent("paste", { bubbles: true, cancelable: true, clipboardData: dt })); }
          for (let k = 0; k < 10; k++) { await sleep(300); if (got()) return true; }
        }
      }
      return got();
    } finally { window.postMessage({ __ps: "disarm" }, "*"); }
  }
  // tên riêng theo nội dung ảnh: chọn lại đúng ảnh trong thư viện Vids, không lẫn ảnh cũ trùng tên
  const uniq = (im) => {
    let h = 5381; const st = Math.max(1, Math.floor(im.url.length / 4000)); for (let i = 0; i < im.url.length; i += st) h = ((h << 5) + h + im.url.charCodeAt(i)) >>> 0;
    const m = im.name.match(/^(.*?)(\.\w+)?$/); return { ...im, name: m[1] + "_" + h.toString(36) + (/^data:image\/jpe/.test(im.url) ? ".jpg" : ".png") };
  };
  async function attachMany(list0, n) {
    S.ingDiag = null;
    const list = list0.map(uniq);
    S.ing = S.ing || null;
    if (!S.ing || ingCount() !== S.ingTotal) await clearIng();
    let keep = 0; while (keep < S.ing.length && keep < list.length && S.ing[keep] === list[keep].name) keep++;
    while (S.ing.length > keep) {                         // gỡ từ ảnh cuối, giữ lại ảnh nhiều góc dùng chung với cảnh trước
      const rm = ingRemovers();
      if (rm.length === S.ing.length && (await dropIng(rm[rm.length - 1]))) { S.ing.pop(); await sleep(300); S.ingTotal = ingCount(); }
      else { await clearIng(); keep = 0; }
    }
    for (const im of list.slice(S.ing.length)) {
      S.ingUsed = true;
      const n0 = ingCount();
      if (n0 < S.ingTotal || !(await addIng(im)) || ingCount() <= n0) {
        const have = S.ing.length; S.ing = null;
        S.ingDiag = S.ingDiag || { image: im.name, ...dumpIng([]) };
        log("Chẩn đoán Thành phần: " + JSON.stringify(S.ingDiag).slice(0, 1500));
        throw err("Câu " + n + ": mới gắn được " + Math.max(0, have) + "/" + list.length + " ảnh ở mục Thành phần. Đã dừng, chưa gửi nên không tốn hạn mức. Bấm Chẩn đoán và gửi lại kết quả.", "IMAGE");
      }
      S.ing.push(im.name); S.ingTotal = ingCount();
    }
    log("Câu " + n + ": đã gắn " + list.length + " ảnh: " + list.map((x) => x.name).join(", ") + ".");
  }

  // ------------------------------------------------------------------ chỉnh thời lượng clip
  // Tìm các mốc thời lượng thật có trong panel (nút/tùy chọn "5s", "8 giây"...) hoặc <select>
  const DURRE = /^\s*(\d{1,2})\s*(s|sec|secs|second|seconds|giây)\s*$/i;
  function durOptions() {
    const out = [];
    for (const e of document.querySelectorAll(CLICKABLE + ",[aria-label],[role=option],[role=radio],[role=menuitemradio]")) {
      if (!visible(e) || isOurs(e) || !onRight(e) || !notSide(e)) continue;
      for (const l of labelsOf(e)) { const m = l.match(DURRE); if (m) { out.push({ el: e, v: +m[1] }); break; } }
    }
    return out.filter((o, i, a) => a.findIndex((x) => x.el === o.el) === i);
  }
  function durSelects() {
    return [...document.querySelectorAll("select")].filter((e) => !isOurs(e) && visible(e) && onRight(e) &&
      [...e.options].some((o) => DURRE.test(o.text.trim())));
  }
  const nearest = (list, sec) => {
    const up = list.filter((o) => o.v >= sec).sort((a, b) => a.v - b.v)[0];
    return up || list.slice().sort((a, b) => Math.abs(a.v - sec) - Math.abs(b.v - sec))[0];
  };
  // các nút nằm cùng hàng với các tab chế độ (Tạo | Chỉnh sửa | Tạo ảnh động | Mở rộng | ^), từ phải sang trái
  function tabRowButtons() {
    const tab = find(L.modeImage, null, { right: true, raw: true }) || find(L.modeText, null, { right: true, raw: true });
    const panel = veoPanel();
    if (!tab || !panel) return [];
    const r = tab.getBoundingClientRect(), cy = r.top + r.height / 2;
    return [...panel.querySelectorAll(CLICKABLE + ",[aria-label],[aria-expanded]")]
      .filter((e) => { if (!visible(e) || isOurs(e) || !onRight(e) || !notSide(e) || e.getAttribute("role") === "tab" || /ảnh\/video|video ai|hình|âm nhạc|lồng tiếng|tài sản|phụ đề|văn bản|mẫu|chuyển cảnh|nền|tạo đoạn|mở rộng|thu gọn|expand|collapse/i.test(labelOf(e))) return false;
        if (!(e.hasAttribute("aria-expanded") || e.hasAttribute("aria-haspopup") || /cài đặt|setting|thời lượng|duration/i.test(labelOf(e)))) return false;
        const q = e.getBoundingClientRect(); return Math.abs(q.top + q.height / 2 - cy) < 28 && q.width < 140; })
      .sort((x, y) => y.getBoundingClientRect().left - x.getBoundingClientRect().left);
  }
  async function applyDur(sec) {
    const sels = durSelects();
    if (sels.length) {
      const sl = sels[0], opts = [...sl.options].map((o) => ({ o, v: +(o.text.match(/\d+/) || [0])[0] })).filter((x) => x.v);
      const pick = nearest(opts.map((x) => ({ el: x.o, v: x.v })), sec);
      if (pick) { sl.value = pick.el.value; sl.dispatchEvent(new Event("input", { bubbles: true })); sl.dispatchEvent(new Event("change", { bubbles: true })); await sleep(400); return pick.v; }
    }
    const opts = durOptions();
    if (opts.length) {
      const pick = nearest(opts, sec);
      const sel = pick.el.getAttribute("aria-checked") === "true" || pick.el.getAttribute("aria-selected") === "true";
      if (!sel) click(pick.el);
      await sleep(500);
      return pick.v;
    }
    return 0;
  }

  // Nút gộp cài đặt dưới ô prompt, vd "Omni • 720p • ▭ • 10s ▾"
  function durChip() {
    const byAria = [...document.querySelectorAll("button,[role=button]")].find((e) => visible(e) && !isOurs(e) && /cài đặt tạo video|video (generation )?settings/i.test(e.getAttribute("aria-label") || ""));
    if (byAria) return byAria;
    const panel = veoPanel();
    const c = [...(panel || document).querySelectorAll(CLICKABLE + ",[aria-label],[aria-haspopup],div,span")]
      .filter((e) => visible(e) && !isOurs(e) && onRight(e) && notSide(e) &&
        labelsOf(e).some((l) => l.length <= 90 && /(^|[^\d:])\d{1,2}\s*(s|giây|sec)\b/i.test(l) && /[•·]|720p|1080p|480p|omni|veo|fast|quality/i.test(l)));
    c.sort((a, b) => { const A = a.getBoundingClientRect(), B = b.getBoundingClientRect(); return A.width * A.height - B.width * B.height; });
    return c[0] || null;
  }
  const chipSec = (chip) => { const m = labelOf(chip).match(/(?:^|[^\d:])(\d{1,2})\s*(?:s|giây|sec)\b/i); return m ? +m[1] : 0; };

  // Bấm chuột thật qua chrome.debugger (Input.dispatchMouseEvent) khi bấm giả lập không mở được menu
  async function realClick(el) {
    const t = el.closest(CLICKABLE) || el;
    t.scrollIntoView({ block: "center" }); await sleep(150);
    const r = t.getBoundingClientRect();
    return bg({ type: "click", x: Math.round(r.left + r.width / 2), y: Math.round(r.top + r.height / 2) });
  }
  const snapVisible = () => new Set([...document.querySelectorAll("*")].filter((e) => visible(e)));
  function newStuff(before) {
    return [...document.querySelectorAll("*")].filter((e) => visible(e) && !before.has(e) && e.children.length <= 2 && (e.innerText || "").trim() && (e.innerText || "").length < 50)
      .map((e) => e.tagName.toLowerCase() + (e.getAttribute("role") ? "[" + e.getAttribute("role") + "]" : "") + ": " + (e.innerText || "").replace(/\s+/g, " ").trim()).slice(0, 40);
  }
  async function openChip(chip) {
    const before = snapVisible();
    click(chip); await sleep(800);
    if (chip.getAttribute("aria-expanded") !== "true" && !durOptions().length && !durSlider() && !variantButtons().size) {
      const r = await realClick(chip); await sleep(900);
      if (!r.ok) log("⚠ Bấm chuột thật không được: " + r.err);
    }
    return before;
  }
  function popupDump() {
    return [...document.querySelectorAll("[role=menu],[role=listbox],[role=dialog],[role=radiogroup],[role=group],[aria-modal=true]")]
      .filter((e) => visible(e) && !isOurs(e) && onRight(e) && (e.innerText || "").trim().length && (e.innerText || "").length < 400)
      .map((e) => (e.getAttribute("role") || e.tagName) + ": " + (e.innerText || "").replace(/\s+/g, " ").trim().slice(0, 160)).slice(0, 6).join(" || ");
  }
  // ---- Khổ video (ngang/dọc) và độ phân giải: đọc từ nhãn nút "Cài đặt tạo video: Omni, 720p, Khổ ngang, 10 giây"
  const chipState = () => {
    const c = durChip(); const a = c ? (c.getAttribute("aria-label") || "").normalize("NFC") : "";
    return { chip: c, o: /dọc|portrait/i.test(a) ? "portrait" : /ngang|landscape/i.test(a) ? "landscape" : "", r: (a.match(/(\d{3,4})p/i) || [])[1] || "" };
  };
  const ORI = { landscape: [/^\s*(khổ )?ngang\b/i, /landscape/i, /16\s*:\s*9/], portrait: [/^\s*(khổ )?dọc\b/i, /portrait/i, /9\s*:\s*16/] };
  async function pickOption(pats, chip) {
    const cands = () => [...document.querySelectorAll(CLICKABLE + ",[aria-label],label,span,div")]
      .filter((e) => visible(e) && !isOurs(e) && onRight(e) && notSide(e) && e !== chip && !(chip && (chip.contains(e) || e.contains(chip))) &&
        e.getAttribute("role") !== "tab" && e.children.length <= 3 && labelsOf(e).some((l) => l.length <= 40 && pats.some((p) => p.test(l))))
      .sort((a, b) => { const A = a.getBoundingClientRect(), B = b.getBoundingClientRect(); return A.width * A.height - B.width * B.height; });
    let el = cands()[0];
    if (!el && chip && chip.getAttribute("aria-expanded") !== "true") { await openChip(chip); el = cands()[0]; }
    return el || null;
  }
  // Menu cài đặt (đã xác nhận qua chẩn đoán): dropdown "Omni", dropdown "720p" (aria-haspopup=menu), radiogroup "Tỷ lệ khung hình" (Khổ ngang/Khổ dọc),
  // và <input type=range aria-label="Thời lượng video">.
  async function setResolution(want) {
    const wn = String(want).replace(/p$/i, "");
    const dd = [...document.querySelectorAll("button[aria-haspopup],[role=button][aria-haspopup]")].find((b) => visible(b) && !isOurs(b) && /^\s*\d{3,4}\s*p\s*$/i.test(b.innerText || ""));
    if (!dd) return false;
    const before = snapVisible();
    await realClick(dd); await sleep(800);
    const re = new RegExp("^\\s*" + wn + "\\s*p?\\b", "i");
    const opts = [...document.querySelectorAll("*")].filter((e) => visible(e) && !isOurs(e) && e !== dd && !dd.contains(e) && !before.has(e) &&
      e.children.length <= 3 && (e.innerText || "").length < 40 && re.test(e.innerText || ""))
      .sort((a, b) => { const A = a.getBoundingClientRect(), B = b.getBoundingClientRect(); return A.width * A.height - B.width * B.height; });
    if (!opts[0]) { log("⚠ Menu độ phân giải: " + (newStuff(before).join(" | ") || "(trống)")); pressKey(document.body, "Escape"); return false; }
    await realClick(opts[0]); await sleep(900);
    return chipState().r === wn;
  }
  const durSlider = () => {
    const all = [...document.querySelectorAll("input[type=range],[role=slider]")].filter((e) => visible(e) && !isOurs(e));
    const byLabel = all.find((e) => /thời\s*lượng|duration/i.test((e.getAttribute("aria-label") || "").normalize("NFC")));
    return byLabel || (all.length === 1 ? all[0] : null);
  };
  const slNum = (e, a, b, d) => { const v = e.getAttribute(a) != null ? e.getAttribute(a) : e.getAttribute(b); return v != null && v !== "" && isFinite(+v) ? +v : d; };
  async function setDurSlider(sec) {
    let sl = durSlider();
    if (!sl) { const c = durChip(); if (c && c.getAttribute("aria-expanded") !== "true") await openChip(c); sl = durSlider(); }
    if (!sl) return 0;
    const min = slNum(sl, "min", "aria-valuemin", 1), max = slNum(sl, "max", "aria-valuemax", 10), step = slNum(sl, "step", "aria-valuestep", 1) || 1;
    const target = Math.min(max, Math.max(min, Math.round((sec - min) / step) * step + min));
    const cur = () => { const c = durChip(); return (c && chipSec(c)) || +(sl.value || sl.getAttribute("aria-valuenow")) || 0; };
    if (cur() !== target) {                          // phím mũi tên thật (qua debugger) để trình soạn thảo ghi nhận giá trị
      sl.focus();
      const diff = Math.round((target - cur()) / step);
      if (diff) { const r = await bg({ type: "keys", key: diff > 0 ? "ArrowRight" : "ArrowLeft", times: Math.abs(diff) }); if (!r.ok) log("⚠ Gửi phím không được: " + r.err); }
      await sleep(600);
    }
    if (cur() !== target && sl.tagName === "INPUT") {   // dự phòng: gán giá trị trực tiếp
      Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value").set.call(sl, String(target));
      sl.dispatchEvent(new Event("input", { bubbles: true })); sl.dispatchEvent(new Event("change", { bubbles: true }));
      await sleep(600);
    }
    log("Thanh thời lượng (" + min + "–" + max + "s, bước " + step + "): cần " + target + "s, nút cài đặt hiện " + cur() + "s.");
    return cur();
  }
  // One native Vids request per line, independent of the number of concurrent lines.
  const takeCount = v => Math.max(1, Math.min(4, Number.isFinite(+v) ? Math.floor(+v) : 4));
  const lineCount = it => takeCount(it.variants ?? S.cfg.takes);
  function chipVariants(chip) {
    if (!chip) return 0;
    const a = labelOf(chip);
    const m = a.match(/(?:^|[^\da-z])[x×✕]\s*(\d+)(?!\d)/i)
           || a.match(/(?:^|[^\d])(\d+)\s*(?:[x×✕](?!\s*\d)|biến thể|variants?|variations?|outputs?|videos?\b)/i)
           || a.match(/(?:biến thể|variants?|variations?|outputs?)\s*:?\s*(\d+)/i);
    return m ? +m[1] : 0;
  }
  function variantButtons() {
    const controls = [...document.querySelectorAll("button,[role=radio],[role=button],[role=option],[role=tab],label,[role=menuitemradio]")];
    const entries = [];
    for (const el of controls) {
      const m = labelsOf(el).map(s=>s.match(/^(?:[x×✕]\s*([1-4])|([1-4])\s*(?:[x×✕]|biến thể|variants?|variations?|outputs?)|([1-4]))$/i)).find(Boolean);
      if (m && visible(el)) entries.push([el, +(m[1]||m[2]||m[3])]);
    }
    // Other parts of the page can have × buttons too. Only use a local variant group.
    for (const [el] of entries) {
      for(let group=el.parentElement; group && group!==document.body;group=group.parentElement) {
        if ((group.textContent||"").length>850) break;
        const opts = new Map(entries.filter(([b])=>group.contains(b)).map(([b,n])=>[n,b]));
        if (!opts.size) continue;
        const title = (group.getAttribute("aria-label")||"")+" "+(group.innerText||"");
        if (/số lượng biến thể|biến thể|variations?|variants?|outputs? per prompt|number of (?:videos?|results?)/i.test(title) ||
            (opts.size===4 && [...opts.values()].every(b=>/^\s*[x×✕]\s*[1-4]\s*$/i.test(b.innerText||"")))) return opts;
      }
    }
    return new Map();
  }
  const variantSelected = b => !!b && (b.matches('[aria-checked="true"],[aria-pressed="true"],[aria-selected="true"],[data-state="checked"],[data-state="on"]') || !!b.querySelector('input:checked'));
  async function chooseVariants(want) {
    const chip=durChip();
    const unable=()=>err("Chưa xác nhận được ×"+want+" trong Số lượng biến thể trên Google Vids. Hãy kiểm tra cài đặt video rồi thử lại. Chưa gửi yêu cầu.", "VARIANTS");
    if (!chip) throw unable();
    let verified = chipVariants(chip) === want;
    if (!verified) {
      let opts = variantButtons();
      if (!opts.size && chip.getAttribute("aria-expanded")!=="true") {
        await openChip(chip);
        opts = variantButtons();
      }
      const b=opts.get(want);
      if (b && !disabled(b)) {
        if (!variantSelected(b)) { click(b); await sleep(450); }
        const confirmed=()=>{
          const n=chipVariants(durChip());
          return n ? n===want : variantSelected(variantButtons().get(want));
        };
        if (!confirmed() && b.isConnected && visible(b)) {
          await realClick(b); await sleep(550);
        }
        verified=confirmed();
      }
    }
    const current=durChip();
    if (current && (current.getAttribute("aria-expanded")==="true" || variantButtons().size)) {
      pressKey(document.activeElement||document.body,"Escape"); await sleep(280);
      const c=durChip();
      if(c && c.getAttribute("aria-expanded")==="true") {click(c);await sleep(280);}
    }
    const final=chipVariants(durChip());
    if (!verified || (final && final!==want)) throw unable();
  }

  async function applyFormat(n) {
    const want = { o: S.cfg.orient || "keep", r: S.cfg.res || "keep" };
    let st = chipState();
    if (!st.chip) { log("⚠ Câu " + n + ": không thấy nút cài đặt video (Khổ/độ phân giải)."); return; }
    const jobs = [];
    if (want.o !== "keep" && st.o && st.o !== want.o) jobs.push({ name: "khổ " + (want.o === "portrait" ? "dọc" : "ngang"), pats: ORI[want.o], ok: () => chipState().o === want.o });
    if (want.r !== "keep" && st.r && st.r !== want.r.replace(/p$/i, "")) jobs.push({ name: want.r, custom: () => setResolution(want.r), ok: () => chipState().r === want.r.replace(/p$/i, "") });
    for (const j of jobs) {
      if (j.custom) {
        const c0 = chipState().chip; if (c0 && c0.getAttribute("aria-expanded") !== "true") await openChip(c0);
        await j.custom();
        log(j.ok() ? "Câu " + n + ": đã đặt " + j.name + "." : "⚠ Câu " + n + ": chưa đặt được " + j.name + " (nút hiện: " + ((chipState().chip || { getAttribute: () => "?" }).getAttribute("aria-label")) + ").");
        continue;
      }
      const before = snapVisible();
      let el = await pickOption(j.pats, chipState().chip);
      if (!el) { log("⚠ Câu " + n + ": không thấy mục '" + j.name + "'. Menu: " + (newStuff(before).join(" | ") || "(trống)")); continue; }
      click(el); await sleep(700);
      if (!j.ok()) { await realClick(el); await sleep(800); }
      if (!j.ok()) {   // menu có thể đóng sau mỗi lần chọn: mở lại rồi thử lần nữa
        const c = chipState().chip; if (c && c.getAttribute("aria-expanded") !== "true") await openChip(c);
        const el2 = await pickOption(j.pats, chipState().chip);
        if (el2) { await realClick(el2); await sleep(800); }
      }
      log(j.ok() ? "Câu " + n + ": đã đặt " + j.name + "." : "⚠ Câu " + n + ": chưa đặt được " + j.name + " (nút hiện: " + ((chipState().chip || { getAttribute: () => "?" }).getAttribute("aria-label")) + ").");
      const c3 = chipState().chip; if (c3 && c3.getAttribute("aria-expanded") === "true") { pressKey(document.body, "Escape"); await sleep(300); }
    }
  }
  async function setDuration(sec) {
    if (!sec) return 0;
    const sv = await setDurSlider(sec);
    if (sv) return sv;
    let v = await applyDur(sec);
    if (v) return v;
    // 0) mở nút cài đặt gộp (Omni • 720p • 10s) rồi chọn mốc trong menu
    const chip = durChip();
    if (chip) {
      const before = await openChip(chip);
      v = await applyDur(sec);
      if (v) {
        await sleep(500);
        const c2 = durChip();
        if (c2 && c2.getAttribute("aria-expanded") === "true") { pressKey(document.body, "Escape"); await sleep(300); }
        const now = c2 ? chipSec(c2) : 0;
        if (now && now !== v) log("⚠ Đã chọn " + v + "s nhưng nút cài đặt đang hiện " + now + "s.");
        return v;
      }
      log("Menu cài đặt video mở ra: " + (newStuff(before).join(" | ") || popupDump() || "(không đọc được nội dung)"));
      const cur = chipSec(chip);                         // menu không có mốc dạng "5s": giữ mốc hiện tại nếu có
      pressKey(document.body, "Escape"); await sleep(300);
      if (cur) return cur;
    }
    // 1) mở các nút cùng hàng với tab (mũi tên ^ ở cuối hàng), thử từng nút
    for (const b of tabRowButtons().slice(0, 4)) {
      if (matches(b, L.modeImage) || matches(b, L.modeText) || /chỉnh sửa|edit|mở rộng|extend/i.test(labelOf(b))) continue;
      click(b); await sleep(800);
      v = await applyDur(sec);
      if (v) return v;
    }
    // 2) menu thả xuống có nhãn thời lượng
    const durHint = /(thời lượng|độ dài|duration|length)/i;
    for (const dd of [...document.querySelectorAll(CLICKABLE + ",[aria-haspopup]")]
      .filter((e) => visible(e) && !isOurs(e) && onRight(e) && labelsOf(e).some((l) => l.length <= 60 && durHint.test(l))).slice(0, 4)) {
      click(dd); await sleep(700);
      v = await applyDur(sec);
      if (v) return v;
      pressKey(document.body, "Escape"); await sleep(200);
    }
    return 0;
  }

  // ---- Tự kiểm tra: thử đổi thanh trượt / khổ / độ phân giải bằng từng cách, ghi kết quả, rồi trả lại như cũ
  async function selfTest() {
    const rep = { phienBan: (chrome.runtime.getManifest() || {}).version, buoc: [] };
    const L0 = logs.length;
    const step = (name, data) => rep.buoc.push({ name, ...data });
    const chipLabel = () => { const c = durChip(); return c ? (c.getAttribute("aria-label") || "").normalize("NFC") : "(không thấy nút cài đặt)"; };
    try {
      await openVeoPanel();
      await selectMode("image"); await ensureExpanded();
      const c0 = durChip();
      if (!c0) { rep.loi = "Không thấy nút Cài đặt tạo video. Hãy mở tab 'Tạo ảnh động' rồi thử lại."; return JSON.stringify(rep, null, 1); }
      if (c0.getAttribute("aria-expanded") !== "true") await openChip(c0);
      rep.nutCaiDatBanDau = chipLabel();

      // 1) thanh trượt thời lượng
      let sl = durSlider();
      if (!sl) { step("thanh trượt", { ketQua: "KHÔNG TÌM THẤY", ungVien: [...document.querySelectorAll("input,[role=slider]")].filter(visible).slice(0, 8).map((e) => e.outerHTML.slice(0, 250)) }); }
      else {
        const info = { tag: sl.tagName, type: sl.type, min: sl.min || sl.getAttribute("aria-valuemin"), max: sl.max || sl.getAttribute("aria-valuemax"), step: sl.step || sl.getAttribute("aria-valuestep"),
                       value: sl.value || sl.getAttribute("aria-valuenow"), disabled: !!sl.disabled, html: sl.outerHTML.slice(0, 300) };
        const min = +info.min || 1, max = +info.max || 10, st = +info.step || 1;
        const orig = chipSec(durChip());
        const target = orig <= min + st ? Math.min(max, min + 2 * st) : Math.max(min, orig - 2 * st);
        const read = () => ({ nut: chipSec(durChip()), thanh: +(sl.value || sl.getAttribute("aria-valuenow")) || 0 });
        step("thanh trượt: thông tin", info);
        step("thanh trượt: giá trị ban đầu / mục tiêu", { banDau: read(), mucTieu: target });
        // cách A: phím mũi tên thật
        sl.focus();
        const diff = Math.round((target - read().nut) / st);
        const rk = await bg({ type: "keys", key: diff > 0 ? "ArrowRight" : "ArrowLeft", times: Math.abs(diff) });
        await sleep(700);
        const a = read(); step("cách A (phím mũi tên thật)", { guiPhim: rk, ketQua: a, DAT: a.nut === target });
        let worked = a.nut === target ? "A" : "";
        if (!worked) {   // cách B: gán giá trị + sự kiện
          Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value").set.call(sl, String(target));
          sl.dispatchEvent(new Event("input", { bubbles: true })); sl.dispatchEvent(new Event("change", { bubbles: true }));
          await sleep(700);
          const b = read(); step("cách B (gán giá trị trực tiếp)", { ketQua: b, DAT: b.nut === target });
          if (b.nut === target) worked = "B";
        }
        if (!worked) {   // cách C: bấm chuột thật lên thanh theo tỉ lệ
          const r = sl.getBoundingClientRect(), frac = (target - min) / Math.max(1, max - min);
          const rc = await bg({ type: "click", x: Math.round(r.left + 8 + (r.width - 16) * frac), y: Math.round(r.top + r.height / 2) });
          await sleep(700);
          const c = read(); step("cách C (bấm chuột thật lên thanh)", { guiClick: rc, rect: { x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height) }, ketQua: c, DAT: c.nut === target });
          if (c.nut === target) worked = "C";
        }
        rep.camThoiLuongDungCach = worked || "KHÔNG CÁCH NÀO ĐƯỢC";
        // trả lại giá trị cũ
        if (worked === "A") { sl.focus(); const d = Math.round((orig - read().nut) / st); if (d) await bg({ type: "keys", key: d > 0 ? "ArrowRight" : "ArrowLeft", times: Math.abs(d) }); }
        else if (worked === "B") { Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value").set.call(sl, String(orig)); sl.dispatchEvent(new Event("input", { bubbles: true })); sl.dispatchEvent(new Event("change", { bubbles: true })); }
        await sleep(600);
        step("đã trả thời lượng về", { nut: read().nut, banDau: orig });
      }

      // 2) khổ video và độ phân giải: đổi sang giá trị khác rồi trả lại
      const keepCfg = { o: S.cfg.orient, r: S.cfg.res };
      const st0 = chipState();
      try {
        S.cfg.orient = st0.o === "portrait" ? "landscape" : "portrait"; S.cfg.res = st0.r === "1080" ? "720p" : "1080p";
        await applyFormat(0);
        const st1 = chipState();
        step("đổi khổ + độ phân giải", { truoc: { khoVideo: st0.o, phanGiai: st0.r }, sau: { khoVideo: st1.o, phanGiai: st1.r }, DATKho: st1.o === S.cfg.orient, DATPhanGiai: st1.r === S.cfg.res.replace(/p$/i, "") });
        S.cfg.orient = st0.o || keepCfg.o; S.cfg.res = (st0.r ? st0.r + "p" : keepCfg.r);
        await applyFormat(0);
        const st2 = chipState(); step("đã trả khổ + độ phân giải về", { khoVideo: st2.o, phanGiai: st2.r });
      } finally { S.cfg.orient = keepCfg.o; S.cfg.res = keepCfg.r; persist(); }
      rep.nutCaiDatCuoi = chipLabel();
    } catch (e) { rep.loi = e.message; }
    rep.nhatKy = logs.slice(L0).map((x) => x.m);
    log("Đã tự kiểm tra cài đặt (xem kết quả trong ô chẩn đoán).");
    return JSON.stringify(rep, null, 1);
  }

  // Chẩn đoán riêng cho thời lượng: mở thử phần cài đặt rồi liệt kê mọi nút bên phải
  async function diagDuration() {
    await ensureExpanded();
    const before = durOptions().map((o) => o.v);
    let opened = [];
    const chip = durChip();
    let snap = null;
    if (chip && !before.length) { opened.push("chip: " + labelOf(chip)); snap = await openChip(chip); opened.push("aria-expanded sau khi bấm: " + chip.getAttribute("aria-expanded")); }
    if (!before.length && !durOptions().length) for (const b of tabRowButtons().slice(0, 4)) {
      if (matches(b, L.modeImage) || matches(b, L.modeText)) continue;
      opened.push(labelOf(b) || b.tagName); click(b); await sleep(900);
      if (durOptions().length) break;
    }
    const all = [...document.querySelectorAll("*")].filter((e) => visible(e) && !isOurs(e) && onRight(e) && e.getBoundingClientRect().top > innerHeight * 0.3 &&
      (e.matches(CLICKABLE + ",select,[aria-label],[aria-haspopup],[aria-expanded]") || (e.children.length === 0 && /\d/.test(e.textContent || "") && (e.textContent || "").length < 25)))
      .map((e) => ({ tag: e.tagName.toLowerCase(), role: e.getAttribute("role"), t: labelOf(e).slice(0, 50), aria: e.getAttribute("aria-label"), exp: e.getAttribute("aria-expanded"),
                     y: Math.round(e.getBoundingClientRect().top), x: Math.round(e.getBoundingClientRect().left) })).slice(0, 150);
    const _sl = durSlider();
    const sliderInfo = _sl ? { tag: _sl.tagName, min: _sl.min || _sl.getAttribute("aria-valuemin"), max: _sl.max || _sl.getAttribute("aria-valuemax"), step: _sl.step || _sl.getAttribute("aria-valuestep"), value: _sl.value || _sl.getAttribute("aria-valuenow"), chip: (durChip() || { getAttribute: () => "" }).getAttribute("aria-label") } : null;
    const out = { thanhThoiLuong: sliderInfo, phanTuMoiXuatHien: snap ? newStuff(snap) : [], menuSauKhiMo: popupDump(), moThu: opened, mocThoiLuongTruoc: before, mocThoiLuongSau: durOptions().map((o) => o.v), selects: durSelects().length, items: all };
    log("Chẩn đoán thời lượng: thấy mốc " + (out.mocThoiLuongSau.join(", ") || "không có") + ".");
    return JSON.stringify(out, null, 1);
  }

  // ------------------------------------------------------------------ nhận clip mới & tải về
  const srcOf = (v) => v.currentSrc || v.src || "";
  const videoSet = () => new Set([...document.querySelectorAll("video")].filter((v) => !isOurs(v)).map(srcOf));
  const cardCount = () => [...document.querySelectorAll("*")].filter((e) => !isOurs(e) && e.children.length === 0 && visible(e) &&
    /^\d{3,4}p\s*[·•.]\s*\d+:\d{2}$/.test((e.textContent || "").trim())).length;

  function anchorDownload(blob, name) {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = name;
    document.body.appendChild(a);
    a.click();
    setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 15000);
  }

  async function recordVideo(video, name) {
    const stream = video.captureStream ? video.captureStream() : null;
    if (!stream || typeof MediaRecorder === "undefined") throw err("Không ghi được clip (trình duyệt không hỗ trợ).", "SAVE");
    const mime = ["video/webm;codecs=vp9,opus", "video/webm;codecs=vp8,opus", "video/webm"].find((m) => MediaRecorder.isTypeSupported(m));
    const rec = new MediaRecorder(stream, { mimeType: mime, videoBitsPerSecond: 8e6 });
    const chunks = [];
    rec.ondataavailable = (e) => e.data && e.data.size && chunks.push(e.data);
    const stopped = new Promise((r) => (rec.onstop = r));
    video.loop = false; video.muted = true; video.currentTime = 0;
    const ended = new Promise((r) => (video.onended = r));
    await video.play();
    rec.start(500);
    await Promise.race([ended, sleep(((video.duration || 8) + 6) * 1000)]);
    rec.stop();
    await stopped;
    return new Blob(chunks, { type: "video/webm" });
  }

  const bg = (msg) => new Promise((res) => { try { chrome.runtime.sendMessage(msg, (r) => res(r || { ok: false, err: (chrome.runtime.lastError || {}).message || "không có phản hồi" })); } catch (e) { res({ ok: false, err: e.message }); } });

  // Lấy dữ liệu clip về bộ nhớ (chưa lưu ra đĩa) để còn rà soát trước khi tải.
  async function fetchClip(video) {
    const src = srcOf(video);
    try {
      const r = await fetch(src, { credentials: "include" });
      if (!r.ok) throw new Error("http " + r.status);
      const b = await r.blob();
      if (b.size < 20000) throw new Error("file quá nhỏ");
      return { how: "fetch", blob: b, ext: "mp4", src };
    } catch (_) { /* thử cách khác */ }
    if (/^https?:/.test(src)) {                  // v2.0: tab không fetch được -> service worker tải hộ rồi trả dữ liệu về để VẪN rà soát được
      const g = await bg({ type: "grab", url: src });
      if (g.ok) {
        try { const blob = await readChunks(g.key); bg({ type: "tmp:drop", key: g.key }); return { how: "bg-fetch", blob, ext: "mp4", src }; }
        catch (e) { log("⚠ Không đọc lại được clip tải hộ: " + e.message); }
      } else log("⚠ Service worker không tải hộ được clip: " + g.err);
      return { how: "bg", blob: null, ext: "mp4", src };
    }
    const blob = await recordVideo(video);
    return { how: "record", blob, ext: "webm", src };
  }

  // Ghi clip ra đĩa và CHỈ trả về khi Chrome báo file đã nằm trên đĩa.
  // v2.3.21: danh sách clip đã chọn cho bước hậu kỳ: bản nào, prompt thật đã gửi, biến thể, nối khung từ câu nào
  async function writeManifest() {
    const lines = S.items.map((x) => {
      const v = (x.versions || []).find((q) => q.id === x.pickedVid) || null;
      return { n: x.n, entry: x.entry || "", scene_id: x.scene_id || "", kind: x.kind, speaker: x.speaker || "", shot: x.kind === "EVIDENCE" ? "" : (x.shotSel || (x.plan && x.plan.shot) || ""),
        status: x.status || "pending", file: x.file ? String(x.file).split(/[\\/]/).pop() : "", version: x.pickedVid || "", attempt: v ? v.a : 0,
        takes: (x.versions || []).length, variant: v ? v.vn || 0 : 0, chain_from: v ? v.ch || 0 : 0, chain_cut: v ? v.cut || 0 : 0, chain_version: v ? v.sv || "" : "", slot: v ? v.slot : "", seconds: v ? v.sec : (x.secUsed || x.seconds || 0),
        prompt_sent: v ? v.p || "" : "", text: x.text };
    });
    for(const x of S.items){                             // đổi bản câu trước sau khi đã nối: chỗ nối không còn khớp
      const v=(x.versions||[]).find(q=>q.id===x.pickedVid), p=v&&v.sv&&S.items.find(q=>q.n===v.ch);
      if(p&&p.pickedVid&&p.pickedVid!==v.sv&&x.joinWarn!==p.pickedVid){x.joinWarn=p.pickedVid;log("⚠ Câu "+x.n+" được nối từ bản cũ của câu "+p.n+". Hãy tạo lại câu "+x.n+" để khung hình khớp.");}
    }
    const man = { ver: "2.3.21", proj: S.proj, episode: S.cfg.episode || "", at: new Date().toISOString(), cfg: { orient: S.cfg.orient, res: S.cfg.res, takes: S.cfg.takes, chain: S.cfg.chain }, lines };
    const r = await bg({ type: "note", base: "_manifest", overwrite: true, text: JSON.stringify(man, null, 1) });
    if (!r.ok) throw new Error(r.err);
    return { have: lines.filter((l) => l.file).length, total: lines.length };
  }
  async function commitClip(got, n) {
    const base = "line_" + String(n).padStart(3, "0");
    const since = new Date(Date.now() - 1500).toISOString();
    let how = got.how;
    if (got.blob) anchorDownload(got.blob, "PodcastStudio_" + base + "." + got.ext);
    else { const res = await bg({ type: "dl", url: got.src, base }); if (!res.ok) throw err("Không tải được clip: " + res.err, "SAVE"); }
    const v = await bg({ type: "verify", base, since, timeoutMs: how === "record" ? 120000 : 90000 });
    if (!v.ok) throw err("Chưa xác nhận được file đã tải về: " + v.err, "SAVE");
    S.savedSrc[got.src] = n;
    return { how, path: v.path, size: v.size };
  }

  async function saveVideo(video, n) { return commitClip(await fetchClip(video), n); }

  // ---- v2.0: KHO LƯU TRỮ TẠM (background + IndexedDB của extension). Truyền theo mảnh 2 MB base64.
  const CHUNK = 2 * 1024 * 1024;
  const blobToB64 = (b) => new Promise((res, rej) => { const r = new FileReader(); r.onload = () => res(String(r.result).split(",")[1] || ""); r.onerror = () => rej(r.error); r.readAsDataURL(b); });
  async function vaultPut(blob, meta) {
    const count = Math.max(1, Math.ceil(blob.size / CHUNK));
    let r = await bg({ type: "vault:begin", id: meta.id, meta, mime: blob.type || "video/mp4" });
    if (!r.ok) throw new Error(r.err);
    for (let i = 0; i < count; i++) {
      r = await bg({ type: "vault:chunk", id: meta.id, i, b64: await blobToB64(blob.slice(i * CHUNK, (i + 1) * CHUNK)) });
      if (!r.ok) throw new Error(r.err);
    }
    r = await bg({ type: "vault:end", id: meta.id, count });
    if (!r.ok) throw new Error(r.err);
    return r;
  }
  const vaultPatch = (id, patch) => bg({ type: "vault:patch", id, patch });
  async function readChunks(id) {              // đọc lại clip (trong kho hoặc tạm) thành Blob trong trang
    const parts = []; let count = 1, mime = "video/mp4";
    for (let i = 0; i < count; i++) {
      const r = await bg({ type: "vault:read", id, i });
      if (!r.ok) throw new Error(r.err);
      count = r.count; mime = r.mime || mime;
      const bin = atob(r.b64), u8 = new Uint8Array(bin.length); for (let k = 0; k < bin.length; k++) u8[k] = bin.charCodeAt(k);
      parts.push(u8);
    }
    return new Blob(parts, { type: mime });
  }
  // tạo bản ghi phiên bản + lưu clip vào kho NGAY khi lấy được (trước cả khi rà soát) để không bao giờ mất bản nào
  async function archive(it, got, extra) {
    { const P0 = it._parent || it; P0.attempt = (P0.attempt || 0) + 1; it.attempt = P0.attempt; }
    const ts = Date.now(), id = (S.proj || "p") + "_" + String(it.n).padStart(3, "0") + "_" + it.attempt + "_" + ts.toString(36);
    const st = (it.strategy && it.strategy.id) || "base";
    const v = { id, a: it.attempt, ts, st, shot: it.sentShot || (it.plan && it.plan.shot) || "", slot: it.sentSlot || it.imgSlot || "", saved: false, disk: false, g: "qc", s: null, c: [],
      p: it.sent || "", vn: it.varN || 0, ch: it.chainFrom || 0, cut: it.chainCut || 0, sv: it.sourceVid || "", sec: it.secUsed || it.seconds || 0 };   // v2.3.21: prompt thật đã gửi, biến thể, nối khung (cho manifest)
    (it.versions = it.versions || []).push(v);
    if (got && got.blob) {
      const meta = Object.assign({ id, proj: S.proj, n: it.n, attempt: it.attempt, ts, prompt: it.sent || "", hint: it.hint || "", strategy: st, shot: v.shot, slot: v.slot,
        sec: it.secUsed || it.seconds || 0, src: (got.src || "").slice(0, 300), how: got.how, grade: "qc" }, extra || {});
      try { await vaultPut(got.blob, meta); v.saved = true; log("Câu " + it.n + ": đã lưu bản #" + it.attempt + " vào kho tạm (" + Math.round(got.blob.size / 1024) + " KB)."); }
      catch (e) { log("⚠ Câu " + it.n + ": không lưu được vào kho tạm (" + e.message + ")."); }
    } else log("⚠ Câu " + it.n + ": bản #" + it.attempt + " không lấy được dữ liệu clip nên không lưu vào kho / không rà soát được.");
    persist(); render();
    return v;
  }
  function gradeVersion(it, v, rep, compare=false) {
    const g = compare ? PL.grade(rep,{...S.cfg,qcVideo:true}) : S.cfg.qc === false ? "unverified" : PL.grade(rep, S.cfg);
    v.g = g; v.s = rep ? rep.score : null; v.c = rep ? PL.codes(rep) : ["noqc"];
    if (v.saved) vaultPatch(v.id, { grade: g, score: v.s, codes: v.c, verdict: rep && rep.verdict, issues: rep ? rep.issues.filter((i) => i.lvl !== "info").map((i) => ({ l: i.lvl, id: i.id, m: i.m })) : [],
      checks: rep ? rep.checks : [], M: rep ? rep.M : {}, notes: rep ? rep.notes : [] });
    return g;
  }

  // ---- RÀ SOÁT CHẤT LƯỢNG trước khi tải
  async function runQC(it, blob, frameRef) {
    if (!window.__psQC) throw new Error("chưa nạp qc.js");
    // câu Dẫn chứng = cảnh thực tế + giọng đọc: không có người nói/ảnh khung đầu nên chỉ rà soát tiếng
    // ảnh gốc để so khớp = đúng ảnh khung đầu của cỡ cảnh câu này; khung 1 người thì không xét "đúng người nói" theo nửa trái/phải
    const sl = it.imgSlot || (it.plan && it.plan.slot) || "wide", fk = frameKey(it, sl), ref = (S.imgs[fk] && S.imgs[fk].url) || (S.imgs.wide && S.imgs.wide.url) || S.imageDataUrl;
    const ctx = { gender: genderOf(it), text: it.text, words: it.words || 0, speaker: slotSingle(sl) || it.kind === "EVIDENCE" ? "" : spkOf(it), side: S.cfg.aSide, refUrl: frameRef||ref,
      video: (!!frameRef || S.cfg.qcVideo !== false) && it.kind !== "EVIDENCE", seconds: +(it.secUsed || it.seconds) || 0, single: slotSingle(sl) && it.kind !== "EVIDENCE" };
    return window.__psQC.analyzeBlob(blob, ctx, (m) => log("Câu " + it.n + ": " + m));
  }
  const qcMinScore = () => Math.max(0, Math.min(100, +S.cfg.qcMin || 0));
  // v1.8: clip chỉ đạt khi KHÔNG có lỗi nặng và điểm >= ngưỡng (mặc định 95/100)
  // Giới tính người nói theo CHÍNH PROMPT của câu: "(FEMALE voice)", "the female speaker", "male voice"... ("" = prompt không nói rõ -> không kiểm tra)
  function genderOf(it) { return PL.genderOf(it.prompt) || (it.kind !== "EVIDENCE" && S.cast[spkOf(it)]) || ""; }
  const qcBad = (r) => !PL.isApproved(PL.grade(r, S.cfg));
  const qcBrief = (r) => ({ v: r.verdict, s: r.score, a: r.attempts || 1, ms: r.ms, notes: r.notes || [], g: PL.grade(r, S.cfg), codes: PL.codes(r),
    issues: r.issues.filter((i) => i.lvl !== "info").map((i) => ({ l: i.lvl, m: i.m })), M: r.M, checks: r.checks || [] });
  function qcLog(it, r) {
    const g = PL.grade(r, S.cfg), cs = PL.codes(r);
    log((g === "pass" ? "✔" : g === "cond" ? "⚠" : "✖") + " Câu " + it.n + " kiểm duyệt: " + r.score + "/100 → " + PL.GRADE_TEXT[g] + (cs.length ? " [" + cs.join(", ") + "]" : "") + " (" + r.fails + " lỗi nặng, " + r.warns + " lưu ý, " + Math.round(r.ms / 100) / 10 + "s)");
    r.issues.filter((i) => i.lvl !== "info").forEach((i) => log("   " + (i.lvl === "fail" ? "✖ " : "⚠ ") + i.m));
    if ((r.checks || []).length) log("   Đối chiếu prompt ↔ clip: " + r.checks.map((c) => (c.ok === true ? "✔ " : c.ok === false ? "✖ " : "? ") + c.k + (c.d ? " (" + c.d + ")" : "")).join(" · "));
    (r.notes || []).forEach((n) => log("   ℹ " + n));
  }

  // ------------------------------------------------------------------ xử lý một câu
  function busyNodes(){
    return [...document.querySelectorAll("[role=progressbar],[aria-busy=true],[aria-live],[role=status]")].filter(e=>
      visible(e)&&!isOurs(e)&&onRight(e)&&(e.matches("[role=progressbar],[aria-busy=true]")||L.busy.test(e.innerText||"")));
  }
  async function startedEvidence(box, gen, baseCards, alreadyBusy) {
    const t0 = Date.now();
    while (Date.now() - t0 < 25000) {
      stopCheck();
      if (boxText(box).trim().length < 15) return true;                           // ô prompt đã được làm trống
      if (gen && (!document.contains(gen) || disabled(gen))) return true;          // nút Tạo chuyển sang vô hiệu
      if (cardCount() > baseCards) return true;                                    // xuất hiện thẻ clip mới
      if(busyNodes().some(el=>!alreadyBusy.has(el)))return true;
      await sleep(500);
    }
    return false;
  }


  // ------------------------------------------------------------------ v2.3.17: NỐI KHUNG — cảnh sau lấy FRAME CUỐI của cảnh trước làm ảnh khung đầu
  // chain: "off" (luôn dùng ảnh tham chiếu) | "same" (frame cuối của clip đã chọn gần nhất CÙNG ô ảnh: cùng cỡ cảnh + cùng người) | "prev" (frame cuối của câu liền trước, nếu là cảnh người)
  // Cảnh nào chưa có nguồn nối (cảnh đầu tiên, hoặc chưa từng có cảnh cùng loại trước đó) thì dùng ảnh tham chiếu như cũ.
  S.chainCache = {};
  const slotKey=x=>(x.plan&&x.plan.slot)||"";
  // câu ngay sau có lấy khung cuối của câu này không
  function linkedNext(it){
    const n=S.items.slice(S.items.indexOf(it._parent||it)+1).find(x=>x.status!=="skipped");
    return n && chainSource(n)===(it._parent||it) ? n : null;
  }
  // v2.19.10: chọn khung nối ở cuối clip. Ưu tiên đúng khung cuối; chỉ lùi lại (tối đa 0,6 giây, sau khi nói xong)
  // khi khung đó khớp ảnh gốc hơn rõ rệt: mặt quay ra đủ thấy, mắt mở. Nhờ vậy mặt không sai dần qua từng cảnh.
  const JW=480,JH=270;
  async function grayOf(src){                             // ảnh/clip -> ảnh xám nhỏ để so
    const c=document.createElement("canvas");c.width=JW;c.height=JH;
    const g=c.getContext("2d",{willReadFrequently:true});g.imageSmoothingQuality="high";g.drawImage(src,0,0,JW,JH);
    const p=g.getImageData(0,0,JW,JH).data,o=new Float32Array(JW*JH);let m=0;
    for(let i=0;i<o.length;i++){o[i]=p[i*4]*.299+p[i*4+1]*.587+p[i*4+2]*.114;m+=o[i];}
    o.mean=m/o.length;return o;
  }
  const refGray={};
  async function originalGray(it,at){
    const k=frameKey(it,slotKey(it),at), url=S.imgs[k]?.url;if(!url)return null;
    const key=k+url.length+url.slice(-40);
    if(!refGray[key]){const im=new Image();im.src=url;await im.decode();refGray[key]=await grayOf(im);}
    return refGray[key];
  }
  // độ lệch của nửa trái và nửa phải (mỗi người một nửa), dồn vào vùng khác nhiều nhất vì phông nền đứng yên
  function poseDiff(a,b){
    const B=15,h=JH/B,half=JW/B/2,out=[];
    for(const x0 of [0,half]){
      const cell=[];
      for(let y=0;y<h;y++)for(let x=x0;x<x0+half;x++){
        let t=0;for(let j=0;j<B;j++)for(let i=0;i<B;i++){const k=(y*B+j)*JW+x*B+i;t+=Math.abs(a[k]-b[k]);}
        cell.push(t/(B*B));
      }
      cell.sort((p,q)=>q-p);out.push(cell.slice(0,14).reduce((p,q)=>p+q,0)/14);
    }
    return out;
  }
  async function speechEnd(blob){
    try{
      const ac=new OfflineAudioContext(1,16000,16000),b=await ac.decodeAudioData(await blob.arrayBuffer()),d=b.getChannelData(0),n=Math.round(b.sampleRate*.02),e=[];
      for(let i=0;i+n<=d.length;i+=n){let t=0;for(let k=0;k<n;k++)t+=d[i+k]*d[i+k];e.push(Math.sqrt(t/n));}
      const th=Math.max(...e)*.06;let k=e.length-1;while(k>=0&&e[k]<th)k--;
      return (k+1)*.02;
    }catch(_){return 0;}
  }
  async function joinTime(blob,it,from0){
    const anchor=!it.sheets&&anchorOn();let ref=it.sheets?null:await originalGray(it,anchor?"end":"start");if(!ref&&!it.sheets)return null;
    const said=await speechEnd(blob), url=URL.createObjectURL(blob), v=document.createElement("video");
    v.muted=true;v.preload="auto";v.playsInline=true;v.src=url;
    const ev=(n)=>new Promise((ok,no)=>{const t=setTimeout(()=>no(Error("không đọc được cuối clip")),8000);v.addEventListener(n,()=>{clearTimeout(t);ok();},{once:true});});
    try{
      await ev("loadeddata");
      const d=v.duration;if(!isFinite(d)||d<1)return null;
      // v2.19.13: cảnh có ảnh nhiều góc: so khung mở của clip với khung cuối câu trước
      let head=0;
      if(it.sheets){
        const sk=ev("seeked");v.currentTime=.02;await sk;ref=await grayOf(v);
        if(from0){const im=new Image();im.src=from0;await im.decode();const p=poseDiff(ref,await grayOf(im));head=p[0]+p[1];}
      }
      // v2.19.14: dứt lời là hết cảnh. Lấy khung nối ngay sau lời (0,12 đến 0,8 giây), bỏ mọi cử động phía sau; không đo được lời thì lấy cuối clip như trước
      const cut=said>.5&&said<d-.2, lo=cut?said+.12:Math.max(0,d-.6,Math.min(said+.08,d-.03)), hi=cut?Math.min(d-.021,said+.8):d-.021, rows=[];
      for(let t=hi;t>=lo-1e-6;t-=1/12){
        const sk=ev("seeked");v.currentTime=t;await sk;
        const g=await grayOf(v);if(g.mean<12)continue;
        const p=poseDiff(g,ref);rows.push({t,p,g,d:p[0]+p[1]});
      }
      if(!rows.length)return null;
      if(cut&&it.sheets){                                // càng gần lúc dứt lời càng tốt, chỉ lấy khung muộn hơn khi tư thế khớp hơn rõ
        // v2.19.15: tư thế kết có thể khác tư thế mở (vd. chào ống kính rồi quay sang bạn dẫn), nên lấy khung tiêu biểu nhất của đoạn đứng yên: loại khung chớp mắt, khung đang cử động
        for(const r of rows){const o=rows.filter(x=>x!==r).map(x=>{const p=poseDiff(r.g,x.g);return p[0]+p[1];});r.d=o.length?o.reduce((a,b)=>a+b,0)/o.length:0;}
        const cost=r=>(r.d+4)*(1+.25*(r.t-lo)), use=rows.reduce((a,b)=>cost(b)<cost(a)?b:a);
        return {t:use.t,d:use.d,head,last:rows[0].d,back:+(d-use.t).toFixed(2)};
      }
      if(cut&&anchor){                                   // v2.20.0: khung giống ảnh chuẩn cuối cảnh nhất, ưu tiên sát lúc dứt lời
        const cost=r=>(r.d+4)*(1+.25*(r.t-lo)), use=rows.reduce((a,b)=>cost(b)<cost(a)?b:a);
        return {t:use.t,d:use.d,head,last:rows[0].d,back:+(d-use.t).toFixed(2)};
      }
      // chỉ lùi khi một người khớp hơn từ 8% (thường là khung cuối đang nhắm mắt) mà người kia không kém đi
      const last=rows[0],better=x=>[0,1].some(i=>x.p[i]<last.p[i]*.92)&&[0,1].every(i=>x.p[i]<=last.p[i]*1.03);
      const use=rows.filter(better).reduce((a,b)=>!a||b.d<a.d*.97?b:a,null)||last;
      return {t:use.t,d:use.d,head,last:last.d,back:d-use.t>.05?+(d-use.t).toFixed(2):0};
    }finally{v.removeAttribute("src");URL.revokeObjectURL(url);}
  }
  function chainSource(it) {
    const P = it._parent || it, mode = S.cfg.chain || "off";
    if (mode === "off" || anchorOn() || P.kind === "EVIDENCE") return null;
    const idx = S.items.indexOf(P); if (idx <= 0) return null;
    if (mode === "link") {                              // v2.19.10: chỉ nối khi câu NGAY TRƯỚC cùng khung hình; sau dẫn chứng hoặc đổi góc thì về ảnh gốc
      let k=idx-1; while(k>=0&&S.items[k].status==="skipped")k--;
      const c=S.items[k];
      return c && c.kind!=="EVIDENCE" && slotKey(c) && slotKey(c)===slotKey(P) ? c : null;
    }
    if (mode === "prev") {
      for(let k=idx-1;k>=0;k--){
        const c=S.items[k];
        if(c.kind==="EVIDENCE" || c.status==="skipped")continue;
        // v2.19.2: đổi khung hình (toàn <-> cận, hoặc cận người khác) thì cắt cảnh, dùng ảnh tham chiếu.
        // Nối khung toàn vào cảnh cận sẽ ép Veo giữ sai khung hình.
        return (c.plan&&c.plan.slot||"")===(P.plan&&P.plan.slot||"") ? c : null;
      }
      return null;
    }
    const slot = P.plan && P.plan.slot; if (!slot) return null;
    for (let k = idx - 1; k >= 0; k--) { const c = S.items[k]; if (c.status!=="skipped" && c.kind !== "EVIDENCE" && c.plan && c.plan.slot === slot) return c; }
    return null;
  }
  // true = phải chờ vì cảnh nguồn chưa được chọn xong (đang tạo / chờ bạn chọn bản)
  function chainBlocked(it) {
    const src = chainSource(it); if (!src) return false;
    if (src.status === "skipped" || src.status === "fail" || src.status === "error") return false;   // nguồn bỏ/lỗi: dùng ảnh tham chiếu
    return !(src.status === "done");
  }
  // v2.19.2: chỉ xử lý đúng vị trí ngôi sao của Vids (cleanframe.js), không dò cả góc ảnh
  // nên không nhầm micro, tay áo thành logo. Chỉ sửa ảnh nối, không sửa video.
  function cleanJoinCorner(canvas){
    const W=canvas.width,H=canvas.height;
    if(W<H || H<240)return 0;
    const g=canvas.getContext("2d"),im=g.getImageData(0,0,W,H),r=window.__psClean.clean(im);
    if(r.found)g.putImageData(im,0,0);
    return r.passes;
  }
  async function lastFrameOf(blob,clean=false,at=0) {
    const url = URL.createObjectURL(blob), v = document.createElement("video");
    v.muted = true; v.preload = "auto"; v.playsInline = true; v.src = url;
    const wait = (ev, ms, what) => new Promise((res, rej) => { const t = setTimeout(() => rej(new Error("hết thời gian " + what)), ms); v.addEventListener(ev, () => { clearTimeout(t); res(); }, { once: true }); v.addEventListener("error", () => { clearTimeout(t); rej(new Error("không mở được clip (" + what + ")")); }, { once: true }); });
    try {
      await wait("loadedmetadata", 20000, "mở clip");
      if (!isFinite(v.duration)) { v.currentTime = 1e9; await sleep(500); }      // webm ghi bằng MediaRecorder chưa có độ dài
      const d = v.duration; if (!isFinite(d) || d <= 0) throw new Error("clip không có độ dài");
      const c = document.createElement("canvas"); let dataUrl = "", tried = [];
      for (const back of [...(at>0?[d-at]:[]), 0.001, 0.05, 0.12, 0.25, 0.5]) {           // lùi dần nếu frame cuối đen / chưa giải mã
        const t = Math.max(0, d - back), sk = wait("seeked", 8000, "tua tới frame cuối"); v.currentTime = t; await sk; await sleep(150);
        c.width = v.videoWidth; c.height = v.videoHeight; const g = c.getContext("2d"); g.drawImage(v, 0, 0, c.width, c.height);
        const px = g.getImageData(0, 0, c.width, c.height).data; let sum = 0, n = 0; for (let i = 0; i < px.length; i += 4 * 97) { sum += px[i] + px[i + 1] + px[i + 2]; n += 3; }
        tried.push(t.toFixed(2)+"s:"+Math.round(sum/n));
        if(sum/n>12){
          const corrected=clean?cleanJoinCorner(c):0;
          return {url:c.toDataURL("image/png"),t,w:c.width,h:c.height,corrected};
        }
      }
      throw new Error("frame cuối đen (" + tried.join(", ") + ")");
    } finally { URL.revokeObjectURL(url); }
  }
  async function chainFrame(it) {
    const src = chainSource(it); if (!src) return null;
    const id=src.pickedVid;
    if(src.status!=="done" || !id)throw err("Cần chọn bản đã lưu trong kho cho câu "+src.n+" để nối khung.","CHAIN");
    const clean=S.cfg.cleanCorner!==false, key=id+"-"+clean;
    let f = S.chainCache[key];
    if (!f) {
      const blob = await readChunks(id);
      let j=null;try{j=await joinTime(blob,src);}catch(e){log("Câu "+src.n+": dùng khung cuối. "+e.message);}
      f = await lastFrameOf(blob,clean,j?.t||0); f.back=j?.back||0; S.chainCache[key] = f;
      const ks = Object.keys(S.chainCache); if (ks.length > 8) delete S.chainCache[ks[0]];
    }
    if(clean)log("Nối khung câu "+it.n+" · "+(f.corrected?"🧼 Đã xóa logo Vids trên ảnh nối.":"Không nhận diện được dấu lấp lánh, giữ nguyên ảnh nối."));
    return {src,f,id};

  }

  // A comparison belongs to one generation only. Never mix earlier retries.
  const frameRefs=new WeakMap();
  function rankCandidates(rows){
    return rows.filter(x=>x.rep?.audioOk && x.rep.videoOk && !x.rep.fails &&
      PL.isApproved(x.grade) && !x.rep.issues.some(i=>i.id==="end_black"&&i.lvl!=="info"))
      .sort((a,b)=>a.rep.warns-b.rep.warns || b.rep.score-a.rep.score ||
        (a.rep.M.headRef??Infinity)-(b.rep.M.headRef??Infinity) ||
        (a.rep.M.tailRef??Infinity)-(b.rep.M.tailRef??Infinity) || a.v.a-b.v.a);
  }
  async function selectForChain(it){
    const ids=it.cands||[], batch=ids.map(id=>it.versions.find(v=>v.id===id&&v.saved));
    const info=it.takeInfo;
    // v2.19.3: Vids trả thiếu bản thì vẫn chấm các bản đã nhận, kể cả khi chỉ còn 1 bản.
    if(!info||!batch.length||new Set(ids).size!==ids.length||batch.some(v=>!v)){
      it.compareNote="Không đọc được bản trong kho. Hãy chọn thủ công.";return "manual";
    }
    const rows=[]; let outcome="manual", readFail=false;
    S.comparing=it; S.i=S.items.indexOf(it);
    try{
      let ref=frameRefs.get(it);
      if(!ref&&it.chainFrom){
        const source=S.items.find(x=>x.n===it.chainFrom);
        if(!it.sourceVid||source?.pickedVid!==it.sourceVid)throw Error("Không xác định được khung nguồn ban đầu.");
        ref=(await lastFrameOf(await readChunks(it.sourceVid),it.cleanUsed===true)).url;
      }
      if(!ref&&it.sentSlot)ref=S.imgs[frameKey(it,it.sentSlot)]?.url;
      if(!ref)throw Error("Thiếu ảnh khung đầu để đối chiếu.");
      for(const [j,v] of batch.entries()){
        stopCheck();
        it.compareNote="Đang so sánh bản "+(j+1)+"/"+batch.length;
        render();
        try{
          const rep=await runQC(it,await readChunks(v.id),ref);
          if(!rep.audioOk||!rep.videoOk||!Number.isFinite(rep.M.headRef)){
            gradeVersion(it,v,null);
            v.warnings=v.fails=null;
            log("Câu "+it.n+" · Bản "+(j+1)+" thiếu dữ liệu chấm hình hoặc tiếng.");
            continue;
          }
          const grade=gradeVersion(it,v,rep,true);
          v.warnings=rep.warns; v.fails=rep.fails;
          rows.push({v,rep,grade,index:j+1});
          log("Câu "+it.n+" · Bản "+(j+1)+" · "+rep.score+"/100 · "+rep.fails+" lỗi nặng · "+rep.warns+" cảnh báo.");
        }catch(e){log("Không chấm được bản "+(j+1)+": "+e.message);}
      }
      stopCheck();
      const ranked=rankCandidates(rows);
      const next=linkedNext(it)||anchorOn(), from0=it.sheets&&it.chainFrom?ref:"";
      if(ranked.length && (next||from0)){                 // trong các bản đạt, ưu tiên bản mở đầu khớp câu trước và kết đúng tư thế nối cho câu sau
        for(const x of ranked){try{x.join=await joinTime(await readChunks(x.v.id),it,from0);x.off=(next?x.join.d:0)+x.join.head;}catch(_){}}
        ranked.sort((a,b)=>(a.off??1e9)-(b.off??1e9));
        log("Câu "+it.n+" · Độ lệch khung nối: "+ranked.map(x=>"bản "+x.index+" = "+(x.off!=null?(from0?"đầu "+x.join.head.toFixed(0)+(next?", ":""):"")+(next?"cuối "+x.join.d.toFixed(0):""):"?")).join("; ")+".");
      }
      for(const best of ranked){
        const {v,rep,grade,index}=best;
        let blob;
        try{blob=await readChunks(v.id);await lastFrameOf(blob);}
        catch(e){if(!/frame cuối đen/.test(e.message))readFail=true;log("Bản "+index+" không dùng được khung cuối. "+e.message);continue;}
        stopCheck();
        if(it.status!=="review"||!S.items.includes(it))return outcome;
        const saved=await commitClip({how:"vault",blob,ext:/webm/.test(blob.type)?"webm":"mp4",src:"vault:"+v.id},it.n);
        v.disk=true;
        Object.assign(it,{pickedVid:v.id,file:saved.path,size:saved.size,how:"vault",status:"done",grade,
          codes:v.c,qc:{...qcBrief(rep),g:grade},err:"",stopReason:"",
          compareNote:(ranked.length===1&&batch.length>1?"Chỉ có 1 bản đạt, tự chọn bản ":"Tự chọn bản ")+index+"/"+batch.length+" · "+rep.score+"/100 · "+rep.warns+" cảnh báo"});
        vaultPatch(v.id,{picked:true,disk:true,path:saved.path});
        writeManifest().catch(e=>log(e.message));
        it.autoTry=0;
        return outcome="picked";
      }
      if(rows.length && !readFail){                      // đã chấm được mà không bản nào đạt: đáng tạo lại
        const of=(r,lvl)=>[...new Set(r.rep.issues.filter(i=>i.lvl===lvl).map(i=>PL.SHORT[i.id]||i.id))];
        const round=rows.map(r=>({i:r.index,fail:of(r,"fail"),warn:of(r,"warn")}));
        it.failLog=[...(it.failLog||[]),round].slice(-6);
        it.codes=PL.tallyErrors([round]);
        const name=c=>PL.LABEL[c]||c;
        round.forEach(v=>log("Câu "+it.n+" · Bản "+v.i+" bị loại: "+([...v.fail,...v.warn].map(name).join(", ")||"điểm thấp")+"."));
        it.compareNote="Không có bản đạt"+(it.codes.length?" ("+it.codes.slice(0,3).map(name).join(", ")+")":"")+".";
        return outcome="none";
      }
      it.compareNote="Không chấm được hình hoặc tiếng của các bản. Hãy chọn thủ công.";
    }catch(e){
      it.compareNote=e.message==="STOP"?"Đã dừng so sánh.":"Cần chọn thủ công. "+e.message;
      if(outcome!=="picked")outcome="manual";
    }finally{
      S.comparing=null;
      log("Câu "+it.n+" · "+it.compareNote);
      persist();render();
    }
    return outcome;
  }
  // v2.19.3: không bản nào đạt -> có được tạo lại không? Trả về lý do dừng, hoặc "" nếu được.
  function retryBlock(it){
    const max=Number(S.cfg.autoRetryMax)||0, tries=it.autoTry||0;
    // v2.19.11: hai lượt liền mà bản nào cũng mở đầu khác khung đầu: tạo thêm chỉ tốn hạn mức
    const last=(it.failLog||[]).slice(-2);
    if(it.sheets && last.length===2 && last.every(r=>r.length&&r.every(v=>v.fail.includes("frame"))))return "Hai lượt liền Vids không mở đầu đúng khung đã gắn.";
    if(max<0)return "Tự tạo lại đang tắt.";
    if(max>0&&tries>=max)return "Đã tạo lại "+tries+" lần theo giới hạn trong Cài đặt.";
    const need=(+(it.secUsed||it.seconds)||10)*lineCount(it);
    if(Number.isFinite(quota.seconds)&&quota.seconds<need)return "Hạn mức Vids còn "+Math.round(quota.seconds)+" giây, không đủ "+need+" giây để tạo lại.";
    return "";
  }
  // So sánh các bản của một câu; không bản nào đạt thì đưa câu trở lại đầu hàng đợi.
  async function judgeScene(it,queue){
    const r=await selectForChain(it);
    stopCheck();
    if(r!=="none")return r;
    const why=retryBlock(it);
    if(why){
      it.compareNote+=" "+why+" Hãy chọn thủ công.";
      log("Câu "+it.n+" · "+it.compareNote); persist();render();
      return "manual";
    }
    it.autoTry=(it.autoTry||0)+1; it.status="pending"; it.err="";
    if(!queue.includes(it))queue.unshift(it);
    log("↻ Câu "+it.n+" · Tự tạo lại lần "+it.autoTry+" với prompt sửa theo lỗi. Các bản cũ vẫn còn trong kho.");
    persist();render();
    return "retry";
  }
  async function submitItem(it) {
    it.compareNote=it.autoTry?"Đang tự tạo lại lần "+it.autoTry+" vì chưa có bản đạt.":""; it.qc=null;
    const count=lineCount(it);
    it.overlapped=false;
    it.waited=0; it.awaiting="";
    it.submittedAt=0; it.takeInfo={total:count,done:0}; it.stopReason=""; it.rej=null; it.skipOn=false;
    it.status = "running"; it.err = ""; render();
    await openVeoPanel();
    const source=chainSource(it);
    const imgMode = it.kind === "EVIDENCE" ? "off" : source || multiOn() || anchorOn() ? "each" : S.cfg.imageMode;       // câu Dẫn chứng: tạo từ chữ, không dùng ảnh khung đầu
    if (it.kind !== "EVIDENCE" && !(it.plan && it.plan.shot)) throw err("Câu " + it.n + " thiếu cỡ cảnh: prompts.json phải ghi \"shot\": \"wide\" hoặc \"close\".", "SHOT");
    let slot = "";
    if (imgMode !== "off") {                                                   // chọn ảnh theo cỡ cảnh của câu (toàn cảnh / cận cảnh người nói)
      const r = slotFor(it); slot = r.slot; it.imgSlot = slot;
      if (!slot && !source) throw err("Câu " + it.n + " cần ảnh " + SLOT_NAME[r.want] + " nhưng chưa nạp ảnh nào dùng được. Nạp ảnh ở Cài đặt, hoặc đổi cỡ cảnh của câu này bằng nút ⋯.", "IMAGE");
      if (anchorOn()) {                                                        // thiếu ảnh chuẩn thì dừng trước khi tạo, không dùng tạm ảnh sai tư thế
        if (slot !== r.want) throw err("Câu " + it.n + " cần ảnh " + SLOT_NAME[r.want] + ". Nạp ảnh ở Cài đặt rồi bấm Tiếp tục.", "IMAGE");
        const k = frameKey(it, slot);
        if (!hasImg(k)) throw err("Câu " + it.n + " mở đầu ở tư thế nhìn bạn dẫn nhưng chưa có ảnh " + SLOT_NAME[k] + ". Nạp ảnh ở Cài đặt rồi bấm Tiếp tục.", "IMAGE");
      }
      if (!source && slot !== r.want) log("⚠ Câu " + it.n + ": chưa có ảnh " + SLOT_NAME[r.want] + ", dùng tạm ảnh " + SLOT_NAME[slot] + ".");
    }
    const evImg = evImage(it);
    const sheets = imgMode !== "off" ? sheetsFor(it, slot) : null, fk = frameKey(it, slot);
    if (!(await selectMode((imgMode === "off" && !evImg) || sheets ? "text" : "image"))) log("⚠ Câu " + it.n + ": không thấy tab chế độ (Tạo / Tạo ảnh động).");
    if (await ensureExpanded()) log("Câu " + it.n + ": đã mở rộng panel Veo.");
    // v2.19.5: cảnh dẫn chứng tạo từ chữ, không được dính lại ảnh phòng thu của cảnh trước
    if (imgMode === "off" && !evImg && removeImgBtn()) { if (!(await clearAttachedImage())) throw err("Chưa gỡ được ảnh phòng thu khỏi cảnh dẫn chứng câu " + it.n + ".", "IMAGE"); S.imageDone = false; S.imgKey = ""; }
    if (imgMode === "off" && S.ingUsed && ingCount()) await clearIng();      // gỡ cả ảnh ở mục Thành phần
    let chain = null;
    if (imgMode !== "off") {
      try { chain = await chainFrame(it); }
      catch (e) { throw err("Không thể nối khung câu "+it.n+". "+e.message,"CHAIN"); }
    }
    frameRefs.set(it,chain?.f.url||S.imgs[fk]?.url||"");
    it.cleanUsed=!!chain && S.cfg.cleanCorner!==false;
    it.sourceVid=chain?.id||""; it.sheets=!!sheets;
    it.chainFrom = chain ? chain.src.n : 0;
    it.chainCut = chain ? +chain.f.t.toFixed(3) : 0;                        // khi dựng: cắt câu trước đúng chỗ này
    const chainNote = chain ? "Câu " + it.n + ": ✔ Nối khung từ câu " + chain.src.n + (chain.f.back ? ", lấy tại " + chain.f.t.toFixed(2) + " giây vì khung này khớp ảnh gốc hơn khung cuối. Khi dựng, cắt câu " + chain.src.n + " tại đây." : ", đúng khung cuối.") : "";
    if (sheets) {
      const f = chain ? { url: chain.f.url, name: "noi_khung_tu_cau_" + String(chain.src.n).padStart(3, "0") + ".png" } : S.imgs[slot];
      await attachMany([{ url: f.url, name: f.name || slot + ".png" }, ...sheets], it.n);     // v2.19.14: ảnh phân cảnh trước, ảnh nhiều góc sau
      S.imageDone = false; S.imgKey = "";
      if (chain) log(chainNote);
    } else if (chain) {
      S.imageDataUrl = chain.f.url; S.imageName = "noi_khung_tu_cau_" + String(chain.src.n).padStart(3, "0") + ".png";
      await attachImage(true); S.imageDone = true; S.imgKey = "chain:" + it.n;
      log(chainNote);
    } else if (imgMode !== "off" && (imgMode === "each" || !S.imageDone || S.imgKey !== fk || !removeImgBtn())) {
      S.imageDataUrl = S.imgs[fk].url; S.imageName = S.imgs[fk].name;
      await attachImage(true); S.imageDone = true; S.imgKey = fk;   // phải chắc chắn là ảnh gốc, không còn ảnh cũ
      log("Câu " + it.n + ": đã gắn ảnh khung đầu · " + SLOT_NAME[fk] + " (" + S.imgs[fk].name + ").");
    }

    if (evImg) {
      S.imageDataUrl = evImg.url; S.imageName = evImg.name;
      await attachImage(true); S.imageDone = true; S.imgKey = "ev:" + it.shot_id;
      log("Câu " + it.n + ": đã gắn ảnh khung đầu của cảnh dẫn chứng (" + evImg.name + ").");
    } else if (it.promptImage) log("ℹ Câu " + it.n + ": có prompt tạo ảnh động nhưng chưa có ảnh, nên tạo từ chữ. Nạp ảnh ở Cài đặt › Ảnh tham chiếu.");

    await applyFormat(it.n);
    {   // v2.20.0: nút cài đặt vẫn ghi độ phân giải khác thì thử lại một lần, không được thì dừng, không tạo clip thấp nét
      const want = String(S.cfg.res || "").replace(/\D/g, "");
      if (want && chipState().r && chipState().r !== want) {
        await sleep(900); await applyFormat(it.n);
        if (chipState().r && chipState().r !== want) throw err("Vids chưa chuyển sang " + want + "p (đang là " + chipState().r + "p). Chưa tạo gì. Chọn " + want + "p trên Vids rồi bấm Tiếp tục, hoặc đổi độ phân giải trong Cài đặt.", "FORMAT");
      }
    }

    const wantSec = +(it.secOverride || it.seconds) || 0;                      // v2.0: chiến lược 'refit' có thể chỉnh thời lượng
    it.secUsed = wantSec;
    if (S.cfg.durMode !== "off" && wantSec) {
      const got = await setDuration(wantSec);
      if (got) it.secUsed = got;
      log(got ? "Câu " + it.n + ": đã chọn thời lượng " + got + "s (câu cần ~" + wantSec + "s" + (it.secOverride ? ", đã chỉnh theo chiến lược" : "") + ")." : "⚠ Câu " + it.n + ": không thấy ô chọn thời lượng. Bấm 'Chẩn đoán thời lượng' rồi gửi kết quả.");
    }

    await chooseVariants(count);
    stopCheck();
    const box = await waitFor(findPromptBox, 15000, "ô nhập prompt", "PANEL");
    // v2.19.4: câu đã có lượt không đạt -> sửa prompt GỐC theo lỗi thật của từng bản, không đoán
    const base0=sheets?PL.frameFirst(PL.multiPrompt(it.prompt,{single:slotSingle(slot)})):anchorOn()?PL.anchorPrompt(it.prompt):PL.oneImagePrompt(it.prompt);
    let source0=base0, listenerStill=false;
    if(!PL.isInsert(it) && it.failLog?.length){
      const fx=PL.repairPrompt(sheets?PL.fitPrompt(base0,3500):base0,{rounds:it.failLog,words:it.words||String(it.text||"").trim().split(/\s+/).length,seconds:it.secUsed||it.seconds,
        gender:genderOf(it),single:slotSingle(slot||textSlot(it)),max:(sheets?3330:3700)-Math.max(0,adaptPrompt(it.prompt,slot||textSlot(it),it).length-String(it.prompt||"").length)});
      if(fx.fixes.length){
        source0=fx.prompt;
        listenerStill=fx.fixes.includes("listen");
        const what=fx.fixes.map(f=>PL.FIX_TEXT[f]).join("; ");
        it.compareNote="Tạo lại lần "+(it.autoTry||1)+" · Đã sửa prompt: "+what+".";
        log("✎ Câu "+it.n+" · Đã sửa prompt gốc theo lỗi của "+it.failLog.length+" lượt trước: "+what+".");
      }
    }
    let prompt = (PL.isInsert(it) ? PL.insertPrompt(evImg?{...it,prompt:it.promptImage||PL.EV_FIRST+it.prompt}:it,S.items,S.cast) : adaptPrompt(source0, imgMode === "off" ? textSlot(it) : slot, it)) + (it.hint ? "\n" + it.hint : "");
    if (listenerStill) prompt = prompt.replace(", only small nods and a closed-mouth smile", ", face relaxed and almost motionless");
    if (imgMode === "off") prompt = prompt.replace(/^Use the attached image as the first frame\.\s*/i, "");
    const next=linkedNext(it);
    prompt = PL.joinPrompt(prompt, { from: !!chain, to: !!next, end: !PL.isInsert(it) });
    if (it.policyLv) prompt = PL.plainPrompt(prompt, it.policyLv);      // v2.20.2: lượt trước bị Vids từ chối toàn bộ
    {   // v2.3.9: KHÔNG gửi lại đúng prompt đã gửi cho câu này (tốn credit mà kết quả giống cũ) -> thêm biến thể khác
      const hk = (s) => { let h = 5381; for (let i = 0; i < s.length; i++) h = ((h << 5) + h + s.charCodeAt(i)) >>> 0; return h.toString(36); };
      it.usedKeys = it.usedKeys || [];
      const keyOf = (p) => hk(p + "|" + (it.secOverride || it.secUsed || it.seconds || "") + "|" + (slot || ""));
      let key = keyOf(prompt), k0 = it.varN || 0, base = prompt, added = 0;
      while (it.usedKeys.includes(key) && added < 300) {
        it.varN = (it.varN || 0) + 1; added++;
        prompt = base + "\n" + PL.variantHint(it.codes || [], it.varN, { gender: genderOf(it) });
        key = keyOf(prompt);
      }
      it.usedKeys.push(key); if (it.usedKeys.length > 400) it.usedKeys.shift();
      if (added) log("✎ Câu " + it.n + ": prompt này đã gửi trước đó nên đổi cách diễn đạt (biến thể " + it.varN + ") để Veo không ra lại kết quả cũ.");
    }
    // v2.19.7: mã riêng ở đầu prompt để nhận đúng clip khi hai câu tạo cùng lúc (các prompt mở đầu giống nhau và Vids cắt ngắn phần hiển thị)
    it.subN = (it.subN || 0) + 1; it.tag = "REF-" + String(it.n).padStart(3, "0") + "-" + it.subN + Math.random().toString(36).slice(2, 5).toUpperCase();   // v2.19.9: đuôi ngẫu nhiên, không trùng mã của phiên trước
    prompt = PL.fitPrompt(it.tag + " (file label, never spoken or shown).\n" + prompt, 4000);
    setText(box, prompt);
    await sleep(700);
    if (boxText(box).trim().length < 15) {            // thử cách khác: click rồi dán bằng sự kiện paste
      click(box); box.focus(); await sleep(200);
      const dt = new DataTransfer(); dt.setData("text/plain", prompt);
      box.dispatchEvent(new ClipboardEvent("paste", { bubbles: true, cancelable: true, clipboardData: dt }));
      await sleep(600);
    }
    if (boxText(box).trim().length < 15) {
      const ed = editableOf(box); ed.focus(); selectAllIn(ed); document.execCommand("insertText", false, prompt); await sleep(500);
    }
    if (boxText(box).trim().length < 15) {            // cách cuối: gõ bằng chrome.debugger (Input.insertText) như bàn phím thật
      const ed = editableOf(box); click(ed); ed.focus(); selectAllIn(ed); await sleep(200);
      const r = await bg({ type: "type", text: prompt });
      if (!r.ok) log("⚠ Gõ bằng debugger không được: " + r.err);
      await sleep(700);
    }
    if (boxText(box).trim().length < 15) throw err("Dán prompt không thành công (ô nhập trống). Ô đang chọn: " + (box.getAttribute("aria-label") || box.getAttribute("placeholder") || box.tagName), "PANEL");

    if (sheets && ingCount() !== S.ingTotal) {        // v2.19.12: dán prompt mà mất ảnh thì không gửi
      const now = ingCount(); S.ingDiag = { afterPrompt: true, before: S.ingTotal, now, ...dumpIng(openDialogs()) }; S.ing = null;
      throw err("Câu " + it.n + ": dán prompt xong thì số ảnh ở mục Thành phần thay đổi. Đã dừng, chưa gửi nên không tốn hạn mức. Bấm Chẩn đoán và gửi lại kết quả.", "IMAGE");
    }

    it.sent = prompt; it.awaiting = it.tag; it.baseline = videoSet(); it.sentSlot = slot; it.sentShot = (it.plan && it.plan.shot) || "";
    const baseCards = cardCount();
    let gen = await waitFor(() => findGenerate(box), 10000, "nút Tạo/Generate", "PANEL");
    stopCheck();
    const settingsChip=durChip();
    const onChip=chipVariants(settingsChip);
    const chargedSeconds=(settingsChip && chipSec(settingsChip)) || it.secUsed || 10;
    if(onChip && onChip!==count)throw err("Số lượng biến thể trên Vids đã thay đổi. Hãy kiểm tra lại trước khi tạo.","VARIANTS");
    if(chain && (chain.src.pickedVid!==chain.id || chain.src.status!=="done"))
      throw err("Bản nguồn đã thay đổi. Hãy thử lại để lấy khung mới.","CHAIN");
    const alreadyBusy=new Set(busyNodes());
    const clickedAt=Date.now();
    click(gen);
    log("Câu " + it.n + ": đã bấm Tạo ×"+count+", chờ Google Vids xác nhận.");
    const started = await startedEvidence(box, gen, baseCards, alreadyBusy);
    if (!started) {                                   // v4: Vids báo lỗi/từ chối -> nói rõ, KHÔNG tìm cách lách
      const msgEl = [...document.querySelectorAll("[role=alert],[aria-live],[role=status],[role=dialog]")].find((e) => !isOurs(e) && L.error.test(e.innerText || ""));
      if (msgEl) {
        const m = (msgEl.innerText || "").replace(/\s+/g, " ").trim().slice(0, 200);
        if (/prohibited|policy|vi phạm|chính sách|không được phép|not allowed|điều khoản|terms/i.test(m))
          throw err("Vids từ chối prompt: “" + m + "”.", "POLICY");
        throw err("Vids báo lỗi: " + m, "GEN");
      }
    }
    if (!started) throw err("Đã bấm Tạo nhưng Veo chưa bắt đầu tạo clip. Hãy tự bấm Tạo rồi bấm 'Tiếp tục/Thử lại' hoặc 'Lấy clip đang hiện'.", "GEN");

    it.submittedAt=clickedAt;
    if(Number.isFinite(quota.seconds)){
      quota.seconds=Math.max(0,quota.seconds-chargedSeconds*count);
      quota.estimated=true;
    }
    nextProbe=0;
    it.cands=[]; it.pickedVid="";
    if(count>1)it._rnd=(it._rnd||0)+1;
    render();
    log("Câu " + it.n + ": Veo đã nhận prompt, đang tạo clip (đang chạy cùng lúc: " + (S.inflightN + 1) + ").");
  }

  // chế độ không dùng ảnh: chiến lược đổi cỡ cảnh vẫn áp dụng qua prompt (cận cảnh 1 người)
  const textSlot = (it) => (it.stratShot === "close" ? "close" + spkOf(it) : "");

  // ---- ghép clip với câu bằng nhãn thẻ "Video được tạo: <prompt>, 720p, 10 giây"
  const norm = (x) => (x || "").replace(/\s+/g, "").toLowerCase();
  const CARDSEL = "[aria-label^='Video được tạo'],[aria-label^='Generated video']";
  // Prompt của một câu còn chép lời thoại câu trước và câu sau (SCENE CONTEXT), nên chỉ tính lời thoại nằm trong ngoặc kép.
  const lineOf=it=>{const t=norm(it.spoken||it.text);return t.length>=15?t:"";};
  const quoted=(text,l)=>!!l&&["“",'"',"«"].some(q=>text.includes(q+l));
  function saysLine(text,it){
    const l=lineOf(it);
    if(!l||!text.includes(l))return false;
    if(quoted(text,l))return true;
    return !S.items.some(o=>o!==it&&lineOf(o)&&lineOf(o)!==l&&text.includes(lineOf(o)));
  }
  const hasTag=(text,tag)=>{tag=norm(tag);const i=tag?text.indexOf(tag):-1;return i>=0&&!/[a-z0-9]/.test(text[i+tag.length]||"");};
  const isTag=x=>/^REF-/.test(x||"");
  function cardsFor(it) {
    const key = norm(it.sent || it.prompt);
    const all=[...document.querySelectorAll(CARDSEL)];
    const label=bt=>norm(bt.getAttribute("aria-label"));
    const exact=all.filter(bt=>(key && label(bt).includes(key)) || (isTag(it.awaiting) && hasTag(label(bt),it.awaiting)));
    return exact.length ? exact : all.filter(bt=>saysLine(label(bt),it) && !/ref-\d{3}-/.test(label(bt)));
  }
  const clipReady = (v) => v && v.readyState >= 1 && isFinite(v.duration) && v.duration > 0.5;

  // ---- v2.0: chiến lược khả thi với ảnh đang có (cận cảnh 1 người cần ảnh cận cảnh của người nói)
  function feasible(it, id) {
    if (it.kind === "EVIDENCE") return id === "refit";
    const spk = spkOf(it), imgOn = S.cfg.imageMode !== "off";
    // v2.2.2: KHÔNG BAO GIỜ tự đổi cỡ cảnh khi tạo lại: cỡ cảnh do kịch bản/người dùng quyết định. Chiến lược đổi sang cận cảnh bị tắt;
    // chiến lược "khoá toàn cảnh" chỉ dùng được cho câu vốn là toàn cảnh (không đổi cỡ cảnh).
    const curShot = (it.plan && it.plan.shot) || "wide";
    if (id === "solo-close") return false;
    if (id === "wide-lock" && curShot !== "wide") return false;
    if (id === "wide-lock") return !imgOn || hasImg("wide");
    return true;
  }
  function applyStrategy(it, st, rep) {
    it.strategy = st;
    it.stratShot = st.shot || "";
    if (st.sec) it.secOverride = st.sec;
    const solo = st.shot === "close";
    const iss = rep ? rep.issues.filter((i) => !(solo && ["lips", "settle"].includes(i.hint))) : [];
    const qh = rep && window.__psQC ? window.__psQC.hintsFor(iss, false) : "";
    it.hint = [qh || (st.id === "hint" && window.__psQC ? window.__psQC.HINTS.stable : ""), PL.strategyHint(st, { gender: genderOf(it) })].filter(Boolean).join(" ");
    planShots();
  }
  const verRows = (vs) => vs.filter((x) => x.g && x.g !== "qc").map((x) => ({ codes: x.c || [], grade: x.g, strategy: x.st || "base" }));

  async function acceptClip(it, got, v, g, queue, note) {
    let r;
    try { r = await commitClip(got, it.n); }
    catch (e) {   // clip ĐÃ ĐẠT và đã nằm trong kho: không tạo lại (tốn credit), chỉ cần ghi lại từ kho
      if (v && v.saved) { it.status = "fail"; it.grade = g; it.stopReason = "Bản #" + v.a + " đã " + (PL.GRADE_TEXT[g] || g) + " nhưng chưa ghi được ra thư mục (" + e.message + ")."; it.err = it.stopReason + " Bấm 'Lịch sử phiên bản' → 'Chọn bản này' để ghi lại từ kho, KHÔNG tốn credit."; log("✖ Câu " + it.n + ": " + it.err); persist(); render(); return; }
      throw e;
    }
    if (v) { v.disk = true; if (v.saved) vaultPatch(v.id, { disk: true, path: r.path }); it.pickedVid = v.id; }
    it.how = r.how; it.file = r.path; it.size = r.size; it.status = "done"; it.grade = g; it.best = null; it.hint = ""; it.err = ""; if (PL.isApproved(g)) it.stopReason = "";
    persist();
    it.takes = (it.takes || 0) + 1;
    if (PL.isApproved(g) && (it.take_target || 1) > 1 && it.takes < it.take_target) {     // v4: beat đỉnh -> tạo thêm take để bạn chọn trong Podcast Studio
      it.status = "pending"; it.sent = ""; it.runTries = 0; queue.unshift(it);
      log("★ Câu " + it.n + " (beat đỉnh): đã lưu take " + it.takes + "/" + it.take_target + ", tạo thêm take."); persist(); render(); return;
    }
    log((PL.isApproved(g) ? "✔" : "⚠") + " Câu " + it.n + ": " + (PL.GRADE_TEXT[g] || g) + (note ? " · " + note : "") + " · đã lưu (" + r.how + ", " + Math.round((r.size || 0) / 1024) + " KB): " + String(r.path || "").split(/[\\/]/).slice(-2).join("/"));
  }

  // Chỉ đưa các biến thể của lượt này ra màn hình duyệt. Lượt cũ vẫn có trong lịch sử.
  function finalizeParent(p) {
    const cs=(p.versions||[]).filter(v=>v.rnd===p._rnd && v.saved);
    if(!cs.length) return false;
    p.awaiting=""; p.cands=cs.map(v=>v.id); p.status="review"; p.grade=""; p.err=""; p.stopReason="";
    log("Câu "+p.n+" · Có "+cs.length+" biến thể chờ duyệt.");
    return true;
  }

  async function handleClip(it, got, queue) {
    if (got.src) S.rejected[got.src] = true;              // clip này đã thuộc về một lần tạo, không bao giờ gán lại cho lần khác
    const v = await archive(it, got);
    it.status = "qc"; render();
    let rep = null;
    if (S.cfg.qc !== false && got.blob && window.__psQC) {
      try { rep = await runQC(it, got.blob); } catch (e) { log("⚠ Câu " + it.n + ": không rà soát được (" + e.message + ")."); }
    } else if (S.cfg.qc !== false && !got.blob) log("⚠ Câu " + it.n + ": không lấy được dữ liệu clip → không thể kiểm duyệt.");
    it.runTries = (it.runTries || 0) + 1;
    if (rep) { rep.attempts = it.attempt; qcLog(it, rep); it.qc = qcBrief(rep); }
    const g = gradeVersion(it, v, rep);
    it.grade = g; it.codes = v.c;
    if (rep && (!it.best || rep.score > it.best.rep.score)) it.best = { got, rep, v };
    // v2.8.1: KHÔNG tự ghi ra thư mục khi bạn chưa chọn. Clip từ "Thử 1 câu", câu dẫn chứng, hay chế độ 1 bản/câu đều vào hàng "chờ chọn";
    // chỉ khi bạn bấm "Dùng" (ngăn ★ Chọn) hoặc "Chọn bản này" mới ghi line_NNN.mp4. Muốn kiểu cũ: Cài đặt › Số bản mỗi câu › tự lưu khi chỉ có 1 bản.
    if (S.cfg.autoSaveSingle !== true && v && v.saved) {
      it._rnd = (it._rnd || 0) + 1; v.rnd = it._rnd; it.best = null; it.sent = "";
      if (finalizeParent(it)) { persist(); render(); return; }
    }
    if (S.cfg.qc === false) return acceptClip(it, got, v, "unverified", queue, "đang TẮT kiểm duyệt: cần duyệt tay trước khi tổng hợp");
    const dec = PL.decide({ history: verRows((it.versions || []).slice(-it.runTries)), all: verRows(it.versions || []), maxRetries: S.cfg.qcRetries | 0, forever: S.cfg.qcForever !== false,
      feasible: (id) => feasible(it, id), words: it.words || PV.words(it.spoken || it.text), seconds: it.seconds });
    if (dec.action === "accept") return acceptClip(it, got, v, g, queue, "điểm " + (rep ? rep.score : "?") + "/100" + (it.runTries > 1 ? " sau " + it.runTries + " lần" : ""));
    if (dec.action === "retry") {
      applyStrategy(it, dec.strategy, rep);
      it.status = "pending"; it.sent = ""; queue.unshift(it);
      log("↻ Câu " + it.n + ": " + dec.reason + " Tạo lại lần " + (it.runTries + 1) + (S.cfg.qcForever !== false ? " (tạo đến khi đạt)" : "/" + ((S.cfg.qcRetries | 0) + 1)) + (it.secOverride ? " · thời lượng " + it.secOverride + "s" : "") + ".");
      persist(); render(); return;
    }
    // dừng: giữ mọi bản trong kho; mặc định KHÔNG ghi bản chưa đạt ra thư mục dựng
    it.stopReason = dec.reason;
    const b = it.best;
    if (S.cfg.qcKeep && b && b.got && (b.got.blob || b.got.src)) {
      await acceptClip(it, b.got, b.v, b.v ? b.v.g : g, queue, "CHƯA ĐẠT (" + b.rep.score + "/100), đã lưu bản điểm cao nhất theo cài đặt");
      it.err = dec.reason;
    } else {
      it.status = "fail"; it.best = null;
      it.err = dec.reason + " Mã lỗi: " + ((v.c || []).join(", ") || "-") + ". Mọi bản đã nằm trong kho: bấm 'Lịch sử phiên bản' để chọn tay hoặc 'Làm lại câu dưới ngưỡng'.";
      log("✖ Câu " + it.n + ": " + it.err);
    }
    persist(); render();
  }

  // ---- v2.19.7: đọc các NHÓM KẾT QUẢ trong bảng Video AI theo vị trí: dòng "4 biến thể • 6 giây • 1080p" rồi tới các clip bên dưới nó
  const META=/^(\d+)\s*(?:biến thể|variations?|variants?)\s*[•·|]\s*(\d+)\s*(?:giây|s|sec|seconds?)(?![a-z])/i;
  const RETRY=/^(thử lại|retry|try again)$/i, POLICYMSG=/prohibited|policy|vi phạm|chính sách|không được phép|not allowed|điều khoản|terms/i;
  function resultGroups(){
    const clean=t=>(t||"").normalize("NFC").replace(/\s+/g," ").trim();
    const hits=[...document.querySelectorAll("div,span,p")].filter(e=>e.textContent.length<90 && META.test(clean(e.textContent)) && visible(e));
    const groups=hits.filter(e=>!hits.some(o=>o!==e&&e.contains(o))).map(e=>{
      const m=clean(e.textContent).match(META);
      let head=e;                                       // khối tiêu đề: mở rộng tới trước khi chạm clip hoặc nhóm khác
      while(head.parentElement && head.parentElement!==document.body && !head.parentElement.querySelector("video,[contenteditable=true],textarea") &&
        hits.filter(o=>head.parentElement.contains(o)&&!o.contains(e)&&!e.contains(o)).length===0)head=head.parentElement;
      const text=[head.textContent,...[head,...head.querySelectorAll("[aria-label],[title]")].map(x=>(x.getAttribute("aria-label")||"")+" "+(x.title||""))].join(" ");
      return {el:e,head,count:+m[1],sec:+m[2],top:e.getBoundingClientRect().top,text:norm(text),videos:[]};
    }).sort((a,b)=>a.top-b.top);
    // v2.19.9: clip thuộc nhóm nào phải chắc chắn: cùng một khối trang, hoặc thứ tự trong trang và vị trí trên màn hình cùng chỉ một nhóm
    const owner=v=>{
      let p=v.parentElement, inside=[];
      while(p && !(inside=groups.filter(g=>p.contains(g.el))).length)p=p.parentElement;
      let g=null;
      if(inside.length===1 && groups.length>1)g=inside[0];
      else{
        const y=v.getBoundingClientRect().top, byTop=groups.filter(x=>x.top<=y+4).pop();
        const before=groups.filter(x=>x.el.compareDocumentPosition(v)&Node.DOCUMENT_POSITION_FOLLOWING);
        const byDom=before.reduce((a,b)=>!a||(a.el.compareDocumentPosition(b.el)&Node.DOCUMENT_POSITION_FOLLOWING)?b:a,null);
        if(byTop===byDom)g=byTop;
      }
      return g;
    };
    for(const v of document.querySelectorAll("video"))if(visible(v))owner(v)?.videos.push(v);
    // v2.20.2: ô báo lỗi trong nhóm = ô có nút "Thử lại" thay cho clip
    for(const g of groups)g.errors=[];
    for(const b of document.querySelectorAll("button,[role=button]")){
      if(isOurs(b)||!visible(b)||!labelsOf(b).some(l=>RETRY.test(l)))continue;
      let c=b, text="";                                 // khối chứa câu báo lỗi, không lan sang clip hoặc tiêu đề nhóm
      while(c.parentElement && c.parentElement!==document.body && !c.parentElement.querySelector("video,[contenteditable=true],textarea") && !groups.some(g=>c.parentElement.contains(g.el))){
        c=c.parentElement; text=clean(c.innerText);
        if(L.error.test(text.replace(/thử lại|try again|retry/gi,"")))break;
      }
      text=clean(text.replace(/thử lại|try again|retry|xoá|xóa|delete/gi,""));
      const g=owner(b); if(g&&L.error.test(text))g.errors.push({btn:b,text:text.slice(0,160)});
    }
    return groups;
  }
  // v2.19.9: chỉ nhận clip khi nhóm kết quả ghi đúng mã hoặc đúng lời thoại của câu. Không đoán theo thời lượng nữa.
  function groupsFor(it){
    const all=resultGroups();
    const hit=isTag(it.awaiting)?all.filter(g=>hasTag(g.text,it.awaiting)&&!S.items.some(o=>o!==it&&quoted(g.text,lineOf(o))&&lineOf(o)!==lineOf(it))):[];
    return hit.length?hit:all.filter(g=>saysLine(g.text,it));   // mã là duy nhất cho mỗi lần gửi: nhiều nhóm cùng mã đều là của câu này
  }
  function groupFor(it, usable){
    const hit=groupsFor(it).filter(g=>g.videos.some(usable));
    // v2.21.0: Thử lại có thể mở nhóm mới cùng mã; mã là duy nhất nên gộp clip của các nhóm đó
    if(hit.length>1 && isTag(it.awaiting) && hit.every(g=>hasTag(g.text,it.awaiting)))return {...hit[0],videos:hit.flatMap(g=>g.videos)};
    return hit.length===1?hit[0]:null;
  }
  // Vids cắt ngắn prompt: bấm "Xem thêm" của từng nhóm để đọc được lời thoại
  function expandHeads(skipTagged){
    let n=0;
    for(const g of resultGroups()){
      if(skipTagged && /ref-\d{3}-/.test(g.text))continue;
      const b=[...g.head.querySelectorAll("*")].filter(e=>/^(xem thêm|see more|show more)$/i.test((e.textContent||"").normalize("NFC").trim())&&visible(e)).pop();
      if(b&&!b.dataset.psMore){b.dataset.psMore="1";b.click();n++;}
    }
    return n;
  }
  // Clip nằm ngoài khung nhìn có thể chưa được Vids nạp: yêu cầu nạp thông tin để đọc được
  function wakeVideos(){
    for(const v of document.querySelectorAll("video"))if(srcOf(v)&&v.readyState<1&&!v.dataset.psWake){v.dataset.psWake="1";v.preload="auto";try{v.load();}catch(_){}}
  }
  function clipReport(it){
    const gs=resultGroups(), vs=[...document.querySelectorAll("video")].filter(visible);
    return "Vids đang có "+gs.length+" nhóm kết quả ("+gs.map(g=>g.videos.length+" clip, "+g.sec+"s"+(it.awaiting&&g.text.includes(norm(it.awaiting))?", đúng mã":"")).join("; ")+"), "+vs.length+" video, "+vs.filter(clipReady).length+" video đọc được, "+document.querySelectorAll(CARDSEL).length+" nhãn thẻ.";
  }
  // Clip đã tạo xong trong Vids nhưng câu chưa nhận: lấy lại, không tạo mới (không tốn hạn mức).
  // all=true (Kiểm tra clip): xét mọi câu chưa có bản nào, kể cả sau khi mở phiên mới và nạp lại kịch bản.
  async function recoverLost(all){
    const lost=S.items.filter(x=>(x.sent && (x.status==="error" || (x.status==="pending"&&x.awaiting))) || (all && ["pending","error"].includes(x.status)));
    if(!lost.length)return 0;
    const usable=v=>{const s=srcOf(v);return s&&!S.savedSrc[s]&&!S.rejected[s]&&clipReady(v);};
    if(expandHeads())await sleep(900);
    wakeVideos();
    const look=()=>lost.map(it=>({it,gs:groupsFor(it)})).filter(x=>x.gs.length);
    let plan=look();
    for(let i=0;i<12 && plan.some(x=>x.gs.some(g=>g.videos.length<g.count||!g.videos.every(clipReady)));i++){await sleep(1000);wakeVideos();plan=look();}
    const owner=v=>plan.filter(x=>x.gs.some(g=>g.videos.includes(v))).length;
    let n=0;
    for(const {it,gs} of plan){
      const vids=gs.flatMap(g=>g.videos).filter(v=>usable(v)&&owner(v)===1);      // hai câu cùng nhận một clip: không đoán
      if(!vids.length)continue;
      it._rnd=(it._rnd||0)+1; let got=0;
      for(const v of vids){
        try{
          const clip=await fetchClip(v); if(clip.src)S.rejected[clip.src]=true;
          const ver=await archive(it,clip,{manual:"recover"});
          if(ver.saved){gradeVersion(it,ver,null);ver.rnd=it._rnd;got++;}
        }catch(e){log("⚠ Câu "+it.n+": không lấy lại được một clip ("+e.message+").");}
      }
      if(!got)continue;
      it.takeInfo={total:got,done:got}; it.recovered=true; it.awaiting=""; finalizeParent(it); n++;
      it.compareNote="Đã lấy lại "+got+" bản có sẵn trong Vids.";
      log("⤵ Câu "+it.n+" · "+it.compareNote);
    }
    const unknown=resultGroups().filter(g=>g.videos.length&&!/ref-\d{3}-/.test(g.text)&&!S.items.some(x=>saysLine(g.text,x))).length;
    if(unknown)log("ℹ "+unknown+" nhóm clip trong Vids không đọc được lời thoại nên không gán cho câu nào.");
    persist();render();
    return n;
  }

  function freshClips(it, inflight) {
    const matches = new Set(), grouped = new Set();
    const fresh = v => {
      const src=srcOf(v);
      return src && !S.savedSrc[src] && !S.rejected[src] && !it.baseline?.has(src) && clipReady(v);
    };
    const cards = cardsFor(it);
    for (const card of cards) {
      for (let p=card; p && p!==document.body; p=p.parentElement) {
        const all = [...p.querySelectorAll(CARDSEL)];
        if (all.some(e=>!cards.includes(e))) break;
        const clips = [...p.querySelectorAll("video")];
        if (!clips.length) continue;
        for (const v of clips) { grouped.add(v); if (fresh(v)) matches.add(v); }
        break;
      }
    }
    if(matches.size)S.matchProven=true;
    else{                                              // không có nhãn thẻ: nhận theo nhóm kết quả
      const m=groupFor(it,fresh);
      if(m){S.matchProven=true;return m.videos.filter(fresh);}
      if(resultGroups().length){expandHeads(true);return [];}     // có nhóm nhưng chưa nhóm nào ghi đúng câu này: chờ, không lấy tạm clip khác
    }
    // Giao diện cũ, không có nhãn thẻ và không có nhóm kết quả
    if (!matches.size && !it.overlapped && inflight.length===1 && it.baseline) {
      const sec=+(it.secUsed||it.seconds)||0;
      for(const v of document.querySelectorAll("video")) {
        if(!fresh(v) || grouped.has(v) || (sec&&Math.abs(v.duration-sec)>1))continue;
        let p=v.parentElement;
        while(p && p!==document.body && !p.querySelector(CARDSEL)) p=p.parentElement;
        if(!p || p===document.body || [...p.querySelectorAll(CARDSEL)].every(c=>cards.includes(c)))matches.add(v);
      }
    }
    return [...matches];
  }
  // v2.20.2: Vids từ chối một số bản ("vi phạm các điều khoản"). Bấm Thử lại đúng ô đó một lần; vẫn bị từ chối thì:
  // đã có bản khác -> dùng các bản đó, không chờ nữa; chưa có bản nào -> viết lại prompt gọn, rõ hơn (giữ nguyên lời thoại) rồi gửi lại, tối đa 2 mức.
  // Trả về true khi câu đã rời hàng chờ.
  async function handleRejected(it, queue, release){
    const gs=groupsFor(it), errs=gs.flatMap(g=>g.errors).filter(e=>!e.btn.dataset.psOld), R=it.rej=it.rej||{n:0,at:0,seen:0};
    const now=Date.now();
    if(!errs.length){ if(R.n&&now-R.at>4000)R.gone=true; return false; }
    const last=errs[errs.length-1].text;
    if(R.n===0 || (!R.gone && R.n===1 && now-R.at>20000)){       // lần đầu; hoặc bấm rồi mà ô lỗi không đổi thì bấm lại bằng chuột thật
      const again=R.n===1;
      R.n++; R.at=now; R.groups=R.groups||gs.length;
      it.compareNote="Vids từ chối "+errs.length+" bản, đang bấm Thử lại.";
      log("↻ Câu "+it.n+" · Vids báo ở "+errs.length+" bản: “"+last+"”. Đã bấm Thử lại"+(again?" lần nữa":"")+".");
      for(const e of errs){ if(again)await realClick(e.btn); else click(e.btn); await sleep(500); }
      it.waited=0; persist(); render();
      return false;
    }
    if(gs.length>(R.groups||0)){                                 // Vids mở nhóm mới cho lần thử lại: bỏ qua ô lỗi cũ
      const newest=gs.reduce((a,b)=>a.top>b.top?a:b);
      for(const g of gs)if(g!==newest)for(const e of g.errors)e.btn.dataset.psOld="1";
      R.groups=gs.length; R.gone=true; return false;
    }
    if(!R.gone && now-R.at<20000)return false;                   // vừa bấm, trang chưa kịp đổi
    if(gs.some(g=>g.videos.some(v=>{const s=srcOf(v);return s&&!S.savedSrc[s]&&!S.rejected[s]&&!it.baseline?.has(s);})))return false;   // còn clip mới chưa nhận
    const info=it.takeInfo;
    if(gs.reduce((n,g)=>n+g.videos.length+g.errors.filter(e=>!e.btn.dataset.psOld).length,0)<info.total && now-R.at<150000)return false;                 // còn bản đang tạo
    R.last=last; release();
    if(info.done){
      info.total=info.done;
      log("⚠ Câu "+it.n+" · "+errs.length+" bản vẫn bị từ chối sau khi thử lại. Dùng "+info.done+" bản đã nhận.");
      finalizeParent(it); persist(); render(); return true;
    }
    if(POLICYMSG.test(last) && (it.policyLv||0)<2){
      it.policyLv=(it.policyLv||0)+1; it.awaiting="";
      const why=PL.policyScan(it.sent||it.prompt,it.text);
      it.compareNote="Vids từ chối mọi bản. Đang gửi lại với prompt viết gọn hơn (mức "+it.policyLv+"/2).";
      log("✎ Câu "+it.n+" · Mọi bản đều bị từ chối sau khi thử lại."+(why.length?" Chỗ dễ bị hiểu nhầm: "+why.join("; ")+".":"")+" Viết lại prompt mức "+it.policyLv+"/2, giữ nguyên lời thoại, rồi gửi lại.");
      it.status="pending"; it.err=""; if(!queue.includes(it))queue.unshift(it);
      persist(); render(); return true;
    }
    it.status="error"; it.skipOn=true; it.awaiting="";
    it.err=POLICYMSG.test(last)?"Vids vẫn từ chối sau khi thử lại và viết gọn prompt 2 lần. Nhiều khả năng do lời thoại hoặc ảnh của câu này. Hãy xem lại lời, hoặc bấm Tạo lại sau.":"Vids báo lỗi: "+last;
    log("✖ Câu "+it.n+" · "+it.err+" Chuyển sang câu tiếp theo."); persist(); render();
    return true;
  }
  function endBatch(it, message) {
    it.submittedAt=0;
    if (it.takeInfo?.done && finalizeParent(it)) {
      it.err=message;
      log("⚠ Câu "+it.n+": "+message);
    } else {
      it.status="error"; it.err=message;
      log("✖ Câu "+it.n+": "+message);
    }
  }
  // v2.19.8: tab Vids bị che (chuyển tab, mở cửa sổ Chrome khác đè lên) thì Chrome ngừng vẽ trang và không nạp clip.
  // Chỉ tính thời gian chờ khi tab đang hiện; quay lại thì chờ tiếp, không báo lỗi oan.
  let tickAt=0;
  function addWait(inflight){
    const now=Date.now(), dt=tickAt?now-tickAt:0; tickAt=now;
    if(document.hidden)return;
    for(const it of inflight)it.waited=(it.waited||0)+Math.min(dt,5000);
  }
  function noteHidden(){
    if(document.hidden===!!S.hiddenNote)return;
    S.hiddenNote=document.hidden;
    log(document.hidden?"⏸ Tab Vids đang bị che nên tạm chờ. Quay lại tab, hoặc bật Chạy nền trước khi chuyển đi.":"▶ Tab Vids đã hiện lại, tiếp tục.");
    render();
  }
  async function waitVisible(){
    while(document.hidden){stopCheck();noteHidden();await sleep(1000);}
    noteHidden();
  }
  async function collectReady(inflight, queue) {
    addWait(inflight); noteHidden();
    for (const it of [...inflight]) {
      stopCheck();
      const info=it.takeInfo;
      if((it.waited||0)>45000)wakeVideos();
      const release=()=>{
        const idx=inflight.indexOf(it);
        if(idx>=0)inflight.splice(idx,1);
        S.inflightN=inflight.length;
        it.submittedAt=0;
      };
      try {
        for (const video of freshClips(it,inflight)) {
          stopCheck();
          if (!video.isConnected || !clipReady(video) || S.rejected[srcOf(video)] || it.baseline?.has(srcOf(video))) continue;
          const got=await fetchClip(video);
          if (info.total===1) {
            release();
            await handleClip(it,got,queue);
            info.done=1;
            break;
          }
          if (got.src) S.rejected[got.src]=true;
          const v=await archive(it,got);
          if(!v.saved) throw new Error("Không lưu được biến thể vào kho tạm.");
          gradeVersion(it,v,null);
          v.rnd=it._rnd;
          info.done++;
          log("Câu "+it.n+" · Đã lưu "+info.done+"/"+info.total+" biến thể.");
          if(info.done>=info.total) {
            release();
            finalizeParent(it);
            persist(); render();
            break;
          }
          persist();render();
        }
        if (it.submittedAt && !document.hidden && await handleRejected(it,queue,release)) continue;
        if (it.submittedAt && it.waited>S.cfg.timeoutSec*1000) {
          log("Câu "+it.n+" · "+clipReport(it));
          release();
          endBatch(it,"Quá thời gian chờ ("+S.cfg.timeoutSec+" giây). Đã nhận "+info.done+"/"+info.total+" biến thể.");
          persist();render();
        }
      } catch(e) {
        if(e.message==="STOP") throw e;
        release(); endBatch(it,e.message); persist();render();
      }
    }
  }

  // ---- chạy nhiều prompt cùng lúc: gửi tối đa N câu, clip nào xong thì tải về và nhường chỗ cho câu kế tiếp
  async function pipeline(list, conc, auto=true) {          // auto=false: tạo lại 1 câu theo yêu cầu, để bạn tự chọn
    const autoOn=()=>auto && S.cfg.autoChainPick!==false;
    const checked=new Set();
    const queue = list.filter(x=>!["done","skipped","review"].includes(x.status));
    S.waitForScene=null; S.ing=null;
    const inflight = [];
    // v2.19.7: chưa chứng minh nhận đúng clip theo từng câu thì chỉ chạy 1 câu; nhận được rồi mới chạy song song
    let cap = Math.min(2,conc); const tune=()=>{S.effConc=S.matchProven?cap:1;};
    tune(); S.inflightN = 0;
    let fatal = false;
    try {
      if(autoOn())for(const x of list)if(x.recovered&&x.status==="review"){x.recovered=false;checked.add(x);if(await judgeScene(x,queue)==="retry")checked.delete(x);}
      while ((queue.length && !fatal) || inflight.length) {
        stopCheck();
        while (!fatal && queue.length && inflight.length < S.effConc) {
          // Only the head may be submitted. Later independent inserts must wait too.
          const it=queue[0];
          if(it.status==="fail"){
            S.i=S.items.indexOf(it);
            log("Dừng ở câu "+it.n+" chưa đạt. Hãy chọn bản đã lưu, tạo lại hoặc bỏ qua.");
            fatal=true;break;
          }
          if(chainBlocked(it)){
            const src=chainSource(it);
            if(!inflight.includes(src) && src.status!=="review"){
              log("Chưa thể tạo câu "+it.n+". Hãy hoàn thành câu "+src.n+" trước.");
              fatal=true;break;
            }
            if(src.status==="review" && autoOn() && !checked.has(src)){
              checked.add(src);
              const r=await judgeScene(src,queue);
              if(r==="retry")checked.delete(src);
              if(r==="retry"||src.status==="done")continue;
            }
            if(src.status==="review" && !S.waitForScene){
              S.waitForScene={source:src.n,next:it.n};
              S.i=S.items.indexOf(src);
              log("Chờ duyệt câu "+src.n+" để nối sang câu "+it.n+".");
              render();
            }
            break;
          }
          S.waitForScene=null;
          S.i = S.items.indexOf(it._parent || it); render();
          try {
            S.inflightN = inflight.length;
            if(document.hidden){                         // đang bị che: không gửi câu mới, nhưng vẫn thu clip của câu đang chạy
              noteHidden();
              if(inflight.length)break;
              await waitVisible();
            }
            await submitItem(it);
            if(inflight.length){it.overlapped=true; for(const active of inflight)active.overlapped=true;}
            queue.splice(queue.indexOf(it), 1); it.status = "running"; inflight.push(it); S.inflightN = inflight.length; render();
            await sleep(S.cfg.gapMs);
          } catch (e) {
            if (e.message === "STOP") throw e;
            it.status = "pending";
            if (document.hidden && !it.awaiting) {       // chưa bấm Tạo thì tab bị che: làm lại câu này khi tab hiện lại
              log("Câu " + it.n + ": tab Vids bị che khi đang chuẩn bị, sẽ làm lại khi tab hiện lại.");
              if (inflight.length) break;
              await waitVisible(); continue;
            }
            if (e.code === "GEN" && inflight.length) {          // nhiều khả năng Vids đang đầy hạn mức chạy cùng lúc: chờ có chỗ trống
              cap = Math.max(1, inflight.length); tune();
              log("⚠ Câu " + it.n + ": Vids chưa nhận thêm prompt, giảm số chạy cùng lúc xuống " + S.effConc + " và chờ clip xong.");
              break;
            }
            if (e.code === "POLICY" && (it.policyLv||0) < 2) {      // bị từ chối ngay khi gửi: viết gọn prompt rồi gửi lại
              it.policyLv = (it.policyLv||0) + 1; it.awaiting = "";
              log("✎ Câu " + it.n + " · " + e.message + " Viết lại prompt mức " + it.policyLv + "/2, giữ nguyên lời thoại, rồi gửi lại.");
              const bx = findPromptBox(); if (bx) setText(bx, "");
              await sleep(S.cfg.gapMs); continue;
            }
            queue.splice(queue.indexOf(it), 1); it.status = "error"; it.err = e.message; S.lastErrCode = e.code || "";
            log("✖ Câu " + it.n + ": " + e.message); persist();
            if (e.code === "POLICY") {                   
              await notePolicy(it, e.message);
              const bx = findPromptBox(); if (bx) { setText(bx, ""); }
            }
            fatal = true; break;
          }
        }
        const submitted=inflight.slice();
        await collectReady(inflight, queue);
        tune();
        if(submitted.some(x=>["error","fail"].includes(x.status)&&!x.skipOn))fatal=true;
        // v2.19.3: mọi cảnh thoại vừa xong đều được so sánh ngay, kể cả khi cảnh sau không cần nối khung
        if(autoOn())for(const x of submitted){
          if(inflight.includes(x) || x.status!=="review" || PL.isInsert(x))continue;
          checked.add(x);
          if(await judgeScene(x,queue)==="retry")checked.delete(x);
        }
        if(fatal&&!inflight.length)break;
        if (inflight.length || queue.length) await sleep(1500);
      }
    } catch (e) {
      if (e.message !== "STOP") throw e;
      for(const x of list) {
        if (x.status!=="running") continue;
        x.submittedAt=0;
        if(!x.takeInfo?.done || !finalizeParent(x)) x.status="pending";
      }
      persist();render();
      log("Đã tạm dừng." + (inflight.length ? " (" + inflight.length + " câu đã gửi cho Veo nhưng chưa tải; bấm 'Kiểm tra clip' sau khi có clip.)" : ""));
    } finally { S.inflightN = 0; S.waitForScene=null; }
  }

  async function runLoop(list) {          // list: chỉ chạy các câu này (vd. 'Làm lại câu dưới ngưỡng'); mặc định mọi câu chưa xong
    if (S.running) return;
    S.running = true; S.stop = false; render();
    const conc = S.cfg.concurrency===1?1:2;
    try {
      await pipeline(list || S.items, conc);   // pipeline tự bỏ qua câu đã xong/bỏ qua, nên không sót câu chưa làm ở phía trước
      const k = S.items.findIndex((x) => x.status !== "done" && x.status !== "skipped" && x.status !== "review");
      S.i = k < 0 ? Math.max(0, S.items.length - 1) : k; persist();
      const fin = finalState();
      if (S.items.length && fin.ok) log("✔ Tất cả câu đã ĐẠT kiểm duyệt. Bấm 'Ghi danh sách cho hậu kỳ' rồi gửi thư mục tập cho bước hậu kỳ.");
      else if (S.items.length) log("⚠ Chạy xong lượt này nhưng CHƯA thể tổng hợp: " + fin.why);
    } finally { S.running = false; render(); }
  }

  // ------------------------------------------------------------------ đối chiếu trạng thái với file thật
  async function reconcile(markFound) {
    const res = await bg({ type: "list" });
    if (!res.ok) { log("✖ Không kiểm tra được: " + (res.err || "")); return; }
    let up = 0, down = 0;
    for (const it of S.items) {
      const f = res.files[it.n];
      if (it.status === "done" && !f) { it.status = (it.versions || []).some((v) => v.saved) ? "fail" : "pending"; it.file = ""; it.grade = it.status === "fail" ? (it.grade || "fail") : ""; down++; }
      else if (f && markFound && S.cfg.adopt !== false && it.status !== "done" && it.status !== "skipped") { it.status = "done"; it.file = f.path; it.grade = it.grade && PL.isApproved(it.grade) ? it.grade : "manual"; up++; }
      else if (f && it.status === "done") it.file = f.path;
    }
    S.i = Math.max(0, S.items.findIndex((x) => x.status !== "done" && x.status !== "skipped"));
    persist(); render();
    log("Kiểm tra: " + Object.keys(res.files).length + " clip có trong thư mục; +" + up + " câu xác nhận đã có, " + down + " câu bị bỏ tích vì không còn file.");
  }

  // ------------------------------------------------------------------ lưu trạng thái
  // v2.3.0: SỔ CÁC CÂU ĐÃ ĐẠT. Khoá = nội dung câu (loại + người nói + cỡ cảnh + lời thoại), KHÔNG phụ thuộc số thứ tự hay prompt.
  // Nạp lại JSON (kể cả đã đánh lại số thứ tự) thì câu nào đã đạt và file còn trong Downloads/PodcastVideo sẽ được dùng lại, không tạo lại.
  const fpOf = (x) => {
    const str = [x.kind === "EVIDENCE" ? "E" : "P", String(x.speaker || "").toUpperCase(), x.kind === "EVIDENCE" ? "" : (x.shotSel || (x.plan && x.plan.shot) || ""),
      String(x.text || "").normalize("NFC").toLowerCase().replace(/\s+/g, " ").trim()].join("|");
    let h = 5381; for (let i = 0; i < str.length; i++) h = ((h << 5) + h + str.charCodeAt(i)) >>> 0;
    return "f" + h.toString(36);
  };
  function noteDone() {
    S.doneReg = S.doneReg || {};
    S.items.forEach((x) => { if (x.status === "done" && x.file && PL.isApproved(x.grade)) S.doneReg[fpOf(x)] = { n: x.n, file: x.file, grade: x.grade, t: x.text.slice(0, 40), sp: String(x.speaker || ""), sh: x.kind === "EVIDENCE" ? "ev" : (x.shotSel || (x.plan && x.plan.shot) || ""), tx: String(x.text || "").slice(0, 70) }; });
  }
  // v2.3.14: ĐỐI CHIẾU CLIP CÓ SẴN VỚI KỊCH BẢN, KHÔNG phân tích video/tiếng (bạn tự duyệt nội dung).
  // - Câu đã có ghi nhận (loại cảnh + người nói + lời thoại khớp kịch bản hiện tại) và file còn trong thư mục -> dùng lại, không tạo lại.
  // - Câu có file nhưng kịch bản ĐÃ ĐỔI so với lúc tạo (cỡ cảnh / người nói nam-nữ / lời thoại) -> báo rõ khác chỗ nào và TẠO LẠI.
  // - File có sẵn nhưng extension chưa từng ghi nhận -> không kiểm được bằng kịch bản: coi là đã có (duyệt tay), liệt kê để bạn tự xem.
  const epClean = (x) => String(x || "").replace(/[^A-Za-z0-9_-]/g, "").slice(0, 24);
  const dirShown = () => "Downloads/" + (S.cfg.folder || "PodcastVideo") + (epClean(S.cfg.episode) ? "/" + epClean(S.cfg.episode) : "");
  function detectEpisode(arr) {      // scene_id "T3_SCENE_01" / shot_id "t3_1.1" -> TAP3
    for (const x of arr || []) { const m = String((x && (x.scene_id || x.shot_id)) || "").match(/^[Tt](\d{1,3})_/); if (m) return "TAP" + m[1]; }
    return "";
  }
  async function adoptExisting() {
    if (S.cfg.adopt === false) { log("Đang TẮT 'dùng lại clip có sẵn': bỏ qua các file line_NNN trong " + dirShown() + " (tập mới tạo tất cả, file cùng tên sẽ bị ghi đè khi bạn chọn bản)."); return []; }
    const res = await bg({ type: "list" });
    if (!res || !res.ok) { log("Không đọc được thư mục " + dirShown() + " để đối chiếu clip đã có (bấm 'Kiểm tra clip' sau)."); return []; }
    const reg = S.doneReg || {}, byN = {}; Object.values(reg).forEach((r) => { (byN[r.n] = byN[r.n] || []).push(r); });
    const SH = { wide: "toàn cảnh", close: "cận cảnh", ev: "dẫn chứng" }; const same = [], changed = [], unknown = [];
    for (const it of S.items) {
      if (it.status === "done" || it.status === "skipped" || it.status === "review") continue;
      const r = reg[fpOf(it)], f = r && res.files[r.n];
      if (r && f) { it.status = "done"; it.file = f.path; it.grade = r.grade; it.err = ""; it.reused = true; same.push(it.n); continue; }
      const g = res.files[it.n]; if (!g) continue;
      const olds = byN[it.n] || [];
      if (olds.length) {
        const o = olds[olds.length - 1], d = [], cur = it.kind === "EVIDENCE" ? "ev" : (it.shotSel || (it.plan && it.plan.shot) || "");
        if (o.sh !== undefined && o.sh !== cur) d.push("cỡ cảnh " + (SH[o.sh] || o.sh || "?") + " → " + (SH[cur] || cur || "?"));
        if (o.sp !== undefined && String(o.sp).toUpperCase() !== String(it.speaker || "").toUpperCase()) d.push("người nói " + o.sp + " → " + it.speaker);
        if (o.tx !== undefined && o.tx !== String(it.text || "").slice(0, 70)) d.push("lời thoại đã sửa");
        changed.push(it.n + (d.length ? " (" + d.join("; ") + ")" : " (nội dung khác lần tạo trước)"));
      } else { it.status = "done"; it.file = g.path; it.grade = "manual"; it.err = ""; it.reused = true; unknown.push(it.n); }
    }
    if (same.length) log("♻ " + same.length + " câu đã tạo ĐÚNG kịch bản hiện tại (cỡ cảnh + người nói + lời thoại khớp), giữ nguyên, KHÔNG tạo lại.");
    if (changed.length) log("↻ " + changed.length + " câu có file nhưng kịch bản đã đổi → sẽ tạo lại và ghi đè: " + changed.join(" · "));
    if (unknown.length) log("ℹ " + unknown.length + " câu có file line_NNN (câu " + unknown.slice(0, 25).join(", ") + (unknown.length > 25 ? "…" : "") + ") nhưng extension chưa từng ghi nhận nên không đối chiếu được với kịch bản: tạm coi là đã có (duyệt tay), bạn tự xem file. Câu nào sai thì chọn câu đó rồi bấm 'Tạo lại câu này'.");
    if (!same.length && !changed.length && !unknown.length) log("Đối chiếu thư mục " + dirShown() + ": chưa có clip nào khớp số câu, sẽ tạo tất cả.");
    return changed;
  }
  // v2.3.7: RÀ SOÁT CÁC CLIP CÓ SẴN TRONG THƯ MỤC TRƯỚC KHI TẠO. Đọc từng file line_NNN, chạy đúng bộ kiểm duyệt (cỡ cảnh so với ảnh khung đầu của câu,
  // số từ/lời thoại, giọng, khẩu hình, thời lượng...). Đạt -> giữ; sai -> đưa về "chờ tạo" (bản mới tải về sẽ GHI ĐÈ file cũ).
  async function auditExisting() {
    const res = await bg({ type: "list" });
    if (!res || !res.ok) { log("✖ Không đọc được thư mục Downloads/" + S.cfg.folder); return { blocked: true }; }
    const todo = S.items.filter((x) => x.status !== "skipped" && x.status !== "done" && x.status !== "review" && res.files[x.n]);
    if (!todo.length) { log("🔎 Không có clip cũ nào cần rà soát."); return { blocked: false }; }
    log("🔎 Rà soát " + todo.length + " clip có sẵn (cỡ cảnh, lời thoại, giọng…) trước khi tạo. Chờ chút…");
    S.running = true; S.stop = false; render();
    let keep = 0, redo = 0, blocked = false; const redoList = [];
    try {
      for (const it of todo) {
        if (S.stop) { blocked = true; log("Đã dừng rà soát."); break; }
        const f = res.files[it.n];
        let p = String(f.path).replace(/\\/g, "/"); if (!p.startsWith("/")) p = "/" + p;
        const g = await bg({ type: "grab", url: "file://" + encodeURI(p) });
        if (!g.ok) {
          log("✖ Không đọc được file " + p.split("/").pop() + ": " + (g.err || "") + ". Vào chrome://extensions → Podcast Studio → Chi tiết → bật 'Cho phép truy cập URL tệp', rồi bấm Bắt đầu lại. (Chưa tạo gì để khỏi tốn credit.)");
          blocked = true; break;
        }
        let blob; try { blob = await readChunks(g.key); } finally { bg({ type: "tmp:drop", key: g.key }); }
        let rep; try { rep = await runQC(it, blob); } catch (e) { log("⚠ Câu " + it.n + ": không rà soát được (" + e.message + "), sẽ tạo lại."); redo++; redoList.push(it.n); it.status = "pending"; continue; }
        const gr = PL.grade(rep, S.cfg); rep.attempts = 1; qcLog(it, rep); it.qc = qcBrief(rep);
        if (PL.isApproved(gr)) { it.status = "done"; it.file = f.path; it.grade = gr; it.err = ""; it.reused = true; keep++; }
        else { it.status = "pending"; it.file = ""; it.grade = ""; it.runTries = 0; if (S.doneReg) delete S.doneReg[fpOf(it)]; redo++; redoList.push(it.n); }
        persist(); render();
      }
    } finally { S.running = false; render(); }
    if (!blocked) log("🔎 Rà soát xong: GIỮ " + keep + " clip đạt" + (redo ? " · TẠO LẠI " + redo + " clip sai (câu " + redoList.join(", ") + "), bản mới sẽ ghi đè file cũ" : "") + ".");
    S.i = Math.max(0, S.items.findIndex((x) => x.status !== "done" && x.status !== "skipped"));
    persist(); render(); return { blocked };
  }
  function persist() {
    noteDone();
    try { chrome.storage.local.set({ ps_done: S.doneReg || {} }); } catch (_) {}
    try { chrome.storage.local.set({ ps_state: { items: S.items.map((x) => { const { best, baseline, ...rest } = x; return rest; }), i: S.i, cfg: S.cfg, review: S.review, reviewAck: S.reviewAck, proj: S.proj, cast: S.cast, ts: Date.now() } }); } catch (_) {}
  }
  // mã dự án cho kho tạm: băm nội dung JSON (cùng file nạp lại -> cùng kho, thấy lại các bản cũ)
  function projId(items) {
    let h = 5381; const str = items.map((x) => x.n + "|" + x.text + "|" + x.prompt).join("\n");
    for (let i = 0; i < str.length; i++) h = ((h << 5) + h + str.charCodeAt(i)) >>> 0;
    return "p" + h.toString(36);
  }
  const rawOf = (x) => ({ n: x.n, text: x.text, prompt: x.prompt, prompt_image: x.promptImage || undefined, shot_id: x.shot_id || undefined, scene_id: x.scene_id || undefined, seconds: x.seconds, speaker: x.speaker, words: x.words, spoken: x.spoken, kind: x.kind, take_target: x.take_target, intensity: x.intensity || undefined });
  // điều kiện sang bước tổng hợp: mọi câu (trừ câu bỏ qua) đã lưu ra thư mục VÀ được duyệt (đạt chuẩn / đạt có điều kiện / duyệt tay)
  function finalState() {
    const bad = S.items.filter((x) => x.status !== "skipped" && !(x.status === "done" && PL.isApproved(x.grade)));
    return { ok: S.items.length > 0 && !bad.length, bad, why: bad.length ? bad.length + " câu chưa đạt/chưa xong (" + bad.slice(0, 8).map((x) => x.n).join(", ") + (bad.length > 8 ? "…" : "") + ")" : "" };
  }
  // cổng bắt buộc trước khi tạo: JSON phải hết lỗi và đã xác nhận cảnh báo
  function gate() {
    if (!S.review) throw new Error("Chưa rà soát prompts.json. Hãy nạp lại file.");
    if (!S.review.ok) throw new Error("prompts.json còn " + S.review.errors.length + " lỗi: sửa (hoặc bấm 'Tự sửa lỗi an toàn') rồi mới tạo video.");
    if (S.review.warnings.length && !S.reviewAck) throw new Error("prompts.json có " + S.review.warnings.length + " cảnh báo: xem và bấm 'Đã xem cảnh báo, cho phép tạo' trước.");
  }
  async function restore() {
    try {
      const d = await chrome.storage.local.get(["ps_state", "ps_img", "ps_imgs", "ps_done"]);
      S.doneReg = d.ps_done || {};
      if (d.ps_state) {
        S.items = (d.ps_state.items || []).map((x) => (x.status === "running" || x.status === "qc" ? { ...x, status: "pending" } : x));
        S.review = d.ps_state.review || null; S.reviewAck = !!d.ps_state.reviewAck; S.proj = d.ps_state.proj || ""; S.cast = d.ps_state.cast || {};
        S.i = d.ps_state.i || 0;
        S.cfg = { ...DEF, ...(d.ps_state.cfg || {}) }; if(d.ps_state.cfg?.orderedV!==7)Object.assign(S.cfg,{concurrency:2,chain:"link",imageMode:"anchor",orderedV:7});   // v2.19.10: hai cảnh sát nhau cùng khung hình thì nối khung, còn lại dùng ảnh gốc
        S.cfg.takes=takeCount(S.cfg.takes); S.cfg.timeoutSec=Math.max(60,+S.cfg.timeoutSec||300); S.cfg.folder = "PodcastVideo"; S.cfg.qc = false; S.cfg.qcVideo = false;   // v2.3.14: không phân tích video/tiếng, bạn tự duyệt
        {   // v2.3.20: PHIÊN CŨ KHÔNG TỰ DÍNH SANG NGÀY SAU. Quá N giờ kể từ lần lưu cuối (hoặc đã xong hết và quá 1 giờ) -> mở lên là phiên mới, danh sách trống.
          const age = Date.now() - (d.ps_state.ts || 0), hrs = +S.cfg.sessionHours;
          const allDone = S.items.length && S.items.every((x) => x.status === "done" || x.status === "skipped");
          if (S.items.length && ((hrs > 0 && age > hrs * 3600e3) || (allDone && age > 3600e3))) {
            const h = d.ps_state.ts ? Math.round(age / 360000) / 10 : "?";
            S.items = []; S.review = null; S.reviewAck = false; S.proj = ""; S.cast = {}; S.i = 0; S.raw = null; S.doneReg = {}; S.cfg.episode = "";
            try { chrome.storage.local.set({ ps_done: {}, ps_state: { items: [], i: 0, cfg: S.cfg, review: null, reviewAck: false, proj: "", cast: {}, ts: Date.now() } }); } catch (_) {}
            S.freshNote = "🆕 Phiên làm việc cũ (lưu cách đây " + h + " giờ) đã được dọn: mở phiên mới, danh sách trống. Nạp prompts.json của tập cần làm. (Clip trong Downloads và kho tạm không bị xoá.)";
            return restoreImgs(d);
          }
        }
        if (!S.cfg.fmtV) { S.cfg.orient = "keep"; S.cfg.res = "keep"; S.cfg.fmtV = 2; }
        if (S.cfg.fmtV < 3) { S.cfg.orient = "landscape"; S.cfg.res = "1080p"; S.cfg.fmtV = 3; }   // v2.3.21: series podcast mặc định ngang 16:9, 1080p   // bản cũ ép 720p/ngang mỗi câu: chuyển về "giữ nguyên cài đặt trên Vids"
        // v2.0: dữ liệu từ bản 1.9 chưa có xếp loại -> suy từ điểm QC cũ; chưa có kết quả rà soát JSON -> rà soát lại ngay
        S.items.forEach((x) => { if (x.status === "done" && !x.grade) x.grade = x.qc ? (x.qc.v !== "fail" && x.qc.s >= qcMinScore() ? "pass" : "fail") : "unverified"; });
        if (!S.review && S.items.length) { S.review = PV.review(S.items.map(rawOf)); S.cast = (S.review.info && S.review.info.cast) || {}; S.reviewAck = S.review.ok && !S.review.warnings.length; }
        if (!S.proj && S.items.length) S.proj = projId(S.items);
      }
      await restoreImgs(d);
    } catch (_) {}
  }
  async function restoreImgs(d) {     // ảnh tham chiếu giữ nguyên qua các phiên
    S.imgs = d.ps_imgs || (d.ps_img ? { wide: { url: d.ps_img.url, name: d.ps_img.name } } : {});    // bản cũ chỉ có 1 ảnh = ảnh toàn cảnh
    if (S.imgs.wide) { S.imageDataUrl = S.imgs.wide.url; S.imageName = S.imgs.wide.name; }
    planShots(); noteDone();
    await bg({ type: "folder", folder: S.cfg.folder, episode: S.cfg.episode || "" });
  }

  // ------------------------------------------------------------------ chẩn đoán
  function diagnose() {
    const out = {
      url: location.href,
      buttons: [...document.querySelectorAll(CLICKABLE)].filter((e) => visible(e) && !isOurs(e))
        .map((e) => { const r = e.getBoundingClientRect();
          return { t: labelOf(e).slice(0, 70), role: e.getAttribute("role") || e.tagName.toLowerCase(), x: Math.round(r.left), y: Math.round(r.top),
                   expanded: e.getAttribute("aria-expanded"), popup: e.getAttribute("aria-haspopup") }; })
        .filter((b) => b.t).slice(0, 250),
      textboxes: [...document.querySelectorAll("textarea,[contenteditable='true'],[role=textbox],input[type=text]")].filter((e) => visible(e) && !isOurs(e))
        .map((e) => ({ tag: e.tagName, ph: e.getAttribute("placeholder"), aria: e.getAttribute("aria-label"),
                       w: Math.round(e.getBoundingClientRect().width), x: Math.round(e.getBoundingClientRect().left) })),
      videos: [...document.querySelectorAll("video")].filter((v) => !isOurs(v)).map((v) => ({ src: srcOf(v).slice(0, 90), dur: v.duration, visible: visible(v) })),
      fileInputs: fileInputs().map((i) => ({ accept: i.accept || "(any)", hidden: !visible(i) })),
      smallImages: thumbCount(), clipCards: cardCount(),
      ingredients: { now: dumpIng(openDialogs()), lastFail: S.ingDiag || null, attached: (S.ing || []).length },
      groups: resultGroups().map((g) => ({ count: g.count, sec: g.sec, videos: g.videos.length, ready: g.videos.filter(clipReady).length, text: g.text.slice(0, 160), len: g.text.length })),
      cardLabels: [...document.querySelectorAll(CARDSEL)].slice(0, 8).map((e) => ({ start: e.getAttribute("aria-label").slice(0, 120), len: e.getAttribute("aria-label").length })),
      iconOnly: [...document.querySelectorAll("[aria-label]")].filter((e) => visible(e) && !isOurs(e) && onRight(e) && !(e.innerText || "").trim())
        .map((e) => e.getAttribute("aria-label")).slice(0, 80),
    };
    log("Đã chẩn đoán: " + out.buttons.length + " nút, " + out.videos.length + " video, " + out.fileInputs.length + " ô file.");
    return JSON.stringify(out, null, 1);
  }

  // ------------------------------------------------------------------ lệnh từ Side Panel
  async function grabCurrent() {
    const it = S.items[S.i];
    if (!it) { log("Chưa chọn câu nào."); return; }
    const vs = [...document.querySelectorAll("video")].filter((v) => srcOf(v) && visible(v));
    if (!vs.length) { log("Không thấy video nào đang hiện."); return; }
    vs.sort((a, b) => b.getBoundingClientRect().width * b.getBoundingClientRect().height -
                      a.getBoundingClientRect().width * a.getBoundingClientRect().height);
    const v = vs[0], used = S.savedSrc[srcOf(v)];
    if (used && used !== it.n) { log("✖ Clip đang hiện đã được lưu cho câu " + used + ", không gán lại cho câu " + it.n + ". Hãy chọn đúng clip mới rồi thử lại."); return; }
    try {
      const got = await fetchClip(v);
      if (got.src) S.rejected[got.src] = true;
      it.sent = it.sent || ""; const ver = await archive(it, got, { manual: "grab" });
      let rep = null;
      if (S.cfg.qc !== false && got.blob && window.__psQC) { try { rep = await runQC(it, got.blob); rep.attempts = it.attempt; qcLog(it, rep); it.qc = qcBrief(rep); } catch (e) { log("⚠ Không rà soát được: " + e.message); } }
      const g = gradeVersion(it, ver, rep); it.codes = ver.c;
      // bạn chủ động lấy clip này: vẫn lưu ra thư mục, nhưng nếu chưa đạt thì hiện màu cam và chặn bước tổng hợp cho tới khi duyệt tay
      await acceptClip(it, got, ver, S.cfg.qc === false ? "unverified" : g, [], "lấy thủ công");
      persist(); render();
    } catch (e) { log("✖ " + e.message); }
  }

  function logReview() {
    const r = S.review; if (!r) return;
    const inf = r.info || {};
    log((r.ok ? (r.warnings.length ? "⚠" : "✔") : "✖") + " Rà soát prompts.json: " + (inf.count || 0) + " câu, ~" + (inf.totalSec || 0) + "s, " + r.errors.length + " lỗi, " + r.warnings.length + " cảnh báo" +
      (inf.cast && Object.keys(inf.cast).length ? " · nhân vật: " + Object.keys(inf.cast).map((k) => k + "=" + (inf.cast[k] === "F" ? "nữ" : "nam")).join(", ") : "") + ".");
    r.errors.slice(0, 40).forEach((e) => log("   ✖ " + (e.n != null ? "Câu " + e.n + ": " : "") + e.m + (e.fix ? " [tự sửa được]" : "")));
    r.warnings.slice(0, 40).forEach((e) => log("   ⚠ " + (e.n != null ? "Câu " + e.n + ": " : "") + e.m + (e.fix ? " [tự sửa được]" : "")));
    if (!r.ok) log("✖ Chưa thể tạo video: hãy sửa lỗi (hoặc 'Tự sửa lỗi an toàn') rồi kiểm tra lại.");
  }

  async function notePolicy(it, msg) {
    const r = await bg({ type: "note", base: "_policy_line_" + String(it.n).padStart(3, "0"), text: JSON.stringify({ n: it.n, message: msg, at: new Date().toISOString() }) });
    log(r.ok ? "ℹ Câu " + it.n + ": đã báo Podcast Studio để Agent Tuân thủ đề xuất cách sửa hợp lệ." : "⚠ Không ghi được ghi chú chính sách: " + r.err);
  }

  async function runOne() {
    const it = S.items[S.i]; if (!it || S.running) return;
    gate();
    if (it.status === "fail" || it.status === "error" || it.status === "review" || it.status === "skipped") { it.status = "pending"; it.runTries = 0; }   // review: thêm 1 bản, các bản cũ vẫn để chọn
    S.running = true; S.stop = false; render();
    try { await pipeline([it], 1, false); persist(); }
    catch (e) { it.status = "error"; it.err = e.message; S.lastErrCode = e.code || ""; log("✖ " + e.message); if (e.code === "POLICY") await notePolicy(it, e.message); }
    finally { S.running = false; render(); }
  }

  // ------------------------------------------------------------------ v2.4.0: đặt tiêu đề dự án Google Vids
  // Ô tiêu đề nằm góc trên bên trái ("Video không có tiêu đề"). Tìm ô nhập trong dải trên cùng, bên trái trang.
  const TITLE_PATS = [/không có tiêu đề/i, /untitled/i, /^(đổi tên|rename|tiêu đề|title|tên tệp|file name)/i];
  function titleField() {
    const inTop = (e) => { const r = e.getBoundingClientRect(); return r.top >= 0 && r.bottom <= 130 && r.left < innerWidth * 0.6; };
    const cands = [...document.querySelectorAll("input[type=text],input:not([type]),[contenteditable='true'],[contenteditable='plaintext-only'],[role=textbox]")]
      .filter((e) => visible(e) && inTop(e));
    const score = (e) => {
      const lab = [(e.getAttribute("aria-label") || ""), (e.getAttribute("placeholder") || ""), (e.value != null ? e.value : e.innerText || "")].join(" | ");
      return TITLE_PATS.some((p) => p.test(lab)) ? 2 : (/title|tieu-de|name/i.test(e.className || "") ? 1 : 0);
    };
    cands.sort((a, b) => score(b) - score(a) || a.getBoundingClientRect().left - b.getBoundingClientRect().left);
    return cands[0] || null;
  }
  // Có bản Vids hiện tiêu đề dạng nút/chữ, bấm vào mới thành ô nhập
  function titleTrigger() {
    const els = [...document.querySelectorAll(CLICKABLE + ",[aria-label],span,div")].filter((e) => {
      if (!visible(e) || e.children.length > 3) return false;
      const r = e.getBoundingClientRect();
      return r.top >= 0 && r.bottom <= 130 && r.left < innerWidth * 0.6 && r.width < 600;
    });
    const hit = els.filter((e) => labelsOf(e).some((l) => l.length <= 120 && TITLE_PATS.some((p) => p.test(l))));
    // ưu tiên phần tử bấm được, rồi phần tử trong cùng (khung bọc ngoài cũng chứa cùng chữ)
    return hit.find((e) => e.matches(CLICKABLE)) || hit.find((e) => !hit.some((o) => o !== e && e.contains(o))) || null;
  }
  const fieldText = (e) => String(e.value != null && e.tagName === "INPUT" ? e.value : e.innerText || e.textContent || "").replace(/\s+/g, " ").trim();
  async function setVidsTitle(title) {
    title = String(title || "").replace(/\s+/g, " ").trim().slice(0, 200);
    if (!title) throw new Error("Chưa có tiêu đề: nhập ở Cài đặt › Tiêu đề dự án, hoặc thêm \"title\" vào prompts.json.");
    let f = titleField();
    if (f && fieldText(f) === title) { log("🏷 Tiêu đề dự án đã đúng: " + title); return { ok: true, same: true }; }
    if (!f) {
      const t = titleTrigger();
      if (!t) throw new Error("Không tìm thấy ô tiêu đề ở góc trên trái trang Vids. Hãy mở dự án (trang chỉnh sửa) rồi thử lại.");
      click(t); await sleep(500);
      f = titleField() || (document.activeElement && document.activeElement !== document.body ? document.activeElement : null);
      if (!f) { await realClick(t); await sleep(600); f = titleField(); }
      if (!f) throw new Error("Bấm vào tiêu đề nhưng không thấy ô nhập hiện ra.");
    }
    click(f); f.focus(); await sleep(200);
    if (f.tagName === "INPUT") { f.select && f.select(); setText(f, title); }
    else { selectAllIn(f); document.execCommand("insertText", false, title); }
    await sleep(200);
    pressKey(f, "Enter"); f.blur && f.blur();
    await sleep(900);
    const shown = () => [...document.querySelectorAll("input,[contenteditable],[role=button],[aria-label],span,div")].find((e) => {
      if (!visible(e) || e.children.length > 3) return false;
      const r = e.getBoundingClientRect(); return r.top >= 0 && r.bottom <= 130 && r.left < innerWidth * 0.6 && fieldText(e) === title;
    });
    const g = titleField(), now = g ? fieldText(g) : shown() ? title : (document.title || "");
    const ok = now === title || (document.title || "").includes(title);
    log(ok ? "🏷 Đã đặt tiêu đề dự án: " + title : "⚠ Đã gõ tiêu đề nhưng chưa xác nhận được (đang thấy: \"" + now.slice(0, 60) + "\"). Kiểm tra góc trên trái trang Vids.");
    return { ok, now };
  }

  // Keep readings local to this Vids document. Never reuse a manually saved balance.
  const quota={seconds:null,estimated:false,busy:false,failed:false};
  let quotaTask=null, nextProbe=0, quotaTried=false;
  function parseQuota(text){
    const s=(text||"").normalize("NFC").replace(/\s+/g," ").trim();
    const m=s.match(/^(?:bạn còn|you have)\s+([\d., ]+)\s*(?:giây|seconds?)\b/i)
      ||s.match(/^([\d., ]+)\s+seconds?\s+(?:remaining|left)\b/i);
    if(!m || !/^(?:\d+|\d{1,3}(?:[., ]\d{3})+)$/.test(m[1].trim()))return null;
    const n=Number(m[1].replace(/\D/g,""));
    return Number.isSafeInteger(n)?n:null;
  }
  function readQuota(root){
    if(!root)return null;
    const nodes=[root,...root.querySelectorAll("[aria-label],[title],[data-tooltip],[aria-describedby]")];
    for(const el of nodes){
      const ref=document.getElementById(el.getAttribute("aria-describedby")||"");
      for(const t of [el.getAttribute("aria-label"),el.title,el.getAttribute("data-tooltip"),ref?.textContent,el.textContent]){
        if(typeof t!=="string")continue;
        const n=parseQuota(t);
        if(n!==null)return n;
      }
    }
    return null;
  }
  function quotaRow(){
    const label=[...document.querySelectorAll("div,span,p,label")].find(e=>
      e.childElementCount<=4 && e.textContent.length<140 &&
      /^(?:quá trình tạo sẽ tốn|generation will cost|this generation will cost|generating will cost)/i.test(e.textContent.trim()) && visible(e));
    if(!label)return null;
    let row=label;
    for(let i=0;i<3 && row.parentElement && row.parentElement.textContent.length<200;i++){
      if(row.querySelector("button,[role=button],[data-tooltip],[aria-describedby],svg,i,[tabindex]"))break;
      row=row.parentElement;
    }
    return row;
  }
  function visibleTip(){
    for(const e of document.querySelectorAll('[role=tooltip],[class*="tooltip" i],div,span')){
      if(e.childElementCount>2 || e.textContent.length>120 || !/(?:bạn còn|you have|seconds? (?:remaining|left))/i.test(e.textContent) || e.closest("[contenteditable=true],textarea") || !visible(e))continue;
      const n=parseQuota(e.textContent);
      if(n!==null)return n;
    }
    return null;
  }
  // v2.19.6: Vids ghi thẳng số dư trên nút ⓘ ("Bạn còn 9.462 giây") trong bảng Cài đặt tạo video, kể cả khi chưa rê chuột
  function labelledQuota(){
    for(const e of document.querySelectorAll("button[aria-label],[role=button][aria-label],[data-tooltip],[title]")){
      for(const t of [e.getAttribute("aria-label"),e.getAttribute("data-tooltip"),e.title]){
        const n=t?parseQuota(t):null;
        if(n!==null && visible(e))return n;
      }
    }
    return null;
  }
  const settingsOpen=()=>labelledQuota()!==null||!!quotaRow()||variantButtons().size>0;
  const quotaChip=()=>{
    const chip=durChip() || [...document.querySelectorAll("button,[role=button],[aria-haspopup]")].find(e=>
      visible(e) && chipSec(e) && chipVariants(e) && /720p|1080p|480p|omni|veo/i.test(labelOf(e)));
    return chip && (chipSec(chip) || /cài đặt tạo video|video (generation )?settings/i.test(chip.getAttribute("aria-label")||"")) ? chip : null;
  };
  async function until(fn,ms){
    for(let t=0;t<ms;t+=100){if(fn())return true;await sleep(100);}
    return !!fn();
  }
  // openPanel: được phép mở bảng Video AI (khi vừa nạp kịch bản hoặc bấm Đọc lại từ Vids)
  async function probeQuota(openPanel){
    let opened=null, icon=null;
    try{
      const now=labelledQuota();
      if(now!==null)return now;
      let row=quotaRow();
      if(!row){
        let chip=quotaChip();
        if(!chip && openPanel){                       // bảng đang đóng hoặc thu gọn thì chưa có nút cài đặt
          await openVeoPanel(); await ensureExpanded();
          await until(quotaChip,3000); chip=quotaChip();
        }
        if(!chip)return null;
        if(!settingsOpen()){
          opened=chip;
          click(chip);
          if(!(await until(settingsOpen,1200))){      // Vids bỏ qua cú bấm giả lập: bấm chuột thật
            await realClick(chip); await until(settingsOpen,2000);
          }
        }
        await until(()=>labelledQuota()!==null||quotaRow(),1500);
        const n=labelledQuota();
        if(n!==null)return n;
        row=quotaRow();
      }
      if(!row)return null;
      const direct=readQuota(row)??visibleTip();
      if(direct!==null)return direct;
      icon=row.querySelector("button,[role=button],[data-tooltip],[aria-describedby],[tabindex]")||
        row.querySelector("svg,i")?.parentElement||row.lastElementChild||row;
      const r=icon.getBoundingClientRect();
      for(const type of ["pointerover","pointerenter","mouseover","mouseenter","mousemove"]){
        const EventType=type.startsWith("pointer")?PointerEvent:MouseEvent;
        icon.dispatchEvent(new EventType(type,{bubbles:!type.endsWith("enter"),view:window,
          clientX:r.left+r.width/2,clientY:r.top+r.height/2,pointerType:"mouse"}));
      }
      for(let i=0;i<10;i++){
        await sleep(150);
        const n=readQuota(row)??visibleTip();
        if(n!==null)return n;
      }
      return null;
    }finally{
      if(icon)for(const type of ["pointerout","pointerleave","mouseout","mouseleave"])
        icon.dispatchEvent(new MouseEvent(type,{bubbles:!type.endsWith("leave")}));
      if(opened && settingsOpen()){                   // đóng lại đúng bảng do tiện ích mở
        const chip=opened.isConnected?opened:quotaChip();
        if(chip){click(chip); if(!(await until(()=>!settingsOpen(),700)))await realClick(chip);}
      }
    }
  }
  // Also capture a native tooltip when Vids requires real pointer movement.
  let tipTimer;
  document.addEventListener("mouseover",e=>{
    if(!quota.failed || quotaTask || S.running || !e.isTrusted)return;
    const local=e.target.closest("button,[role=button],svg,span,div");
    if(!local)return;
    clearTimeout(tipTimer);
    tipTimer=setTimeout(()=>{
      if(quotaTask || S.running || !quotaRow())return;
      const n=visibleTip();
      if(n===null)return;
      Object.assign(quota,{seconds:n,estimated:false,failed:false});
      nextProbe=Date.now()+300000;
      render();
    },850);
  },true);
  function refreshQuota(force=false){
    if(quotaTask||S.running||document.hidden)return;
    // Bạn đang mở sẵn bảng cài đặt: đọc luôn, không chờ tới lượt
    const seen=labelledQuota();
    if(seen!==null&&(quota.seconds!==seen||quota.failed||quota.estimated)){
      Object.assign(quota,{seconds:seen,estimated:false,failed:false}); nextProbe=Date.now()+300000; render(); return;
    }
    if(!force&&Date.now()<nextProbe)return;
    const openPanel=force||!quotaTried; quotaTried=true;   // tự mở bảng một lần cho mỗi kịch bản, sau đó chỉ khi bạn yêu cầu
    quota.busy=true;
    quotaTask=probeQuota(openPanel).catch(()=>null).then(n=>{
      quota.failed=n===null;
      if(n!==null){quota.seconds=n;quota.estimated=false;}
      nextProbe=Date.now()+(quota.failed?30000:300000);
      quota.busy=false;quotaTask=null;
      render();
    });
  }

  async function handle(msg) {
    if(msg.cmd!=="ping" && msg.cmd!=="stop" && quotaTask)await quotaTask;
    switch (msg.cmd) {
      case "ping":
        if(msg.checkQuota && S.items.length)refreshQuota(msg.forceQuota);
        return { quota, url: location.href, running: S.running };
      case "load": {         nextProbe=0; quotaTried=false;
        const arr = msg.items;
        if (S.running) throw new Error("Đang chạy, hãy Dừng trước khi nạp file khác.");
        if (!Array.isArray(arr) || !arr.length) throw new Error("File không đúng định dạng (cần danh sách câu).");
        // v2.0: RÀ SOÁT toàn bộ JSON trước. Vẫn hiện danh sách để bạn xem, nhưng KHÔNG cho tạo khi còn lỗi.
        { const ep = detectEpisode(arr); if (ep) { S.cfg.episode = ep; await bg({ type: "folder", folder: "PodcastVideo", episode: ep }); log("📁 Tập nhận từ kịch bản: clip sẽ lưu vào " + dirShown() + "/line_NNN.mp4"); } else await bg({ type: "folder", folder: "PodcastVideo", episode: S.cfg.episode || "" }); }
        S.raw = arr; S.review = PV.review(arr); S.cast = (S.review.info && S.review.info.cast) || {};
        S.reviewAck = S.review.ok && !S.review.warnings.length;
        logReview();
        if (!arr.every((x) => x && typeof x === "object")) { S.items = []; persist(); render(); return {}; }
        S.items = arr.map((x) => ({ n: x.n, text: x.text, prompt: x.prompt, promptImage: String(x.prompt_image||""), seconds: x.seconds, speaker: x.speaker, words: x.words, spoken: x.spoken, voiceover:x.voiceover, voice_over:x.voice_over, narration:x.narration, kind: x.kind || "PODCAST", status: "pending",
          displayName:[x.speaker_name,x.character_name,x.speakerName,x.characterName,x.character].find(v=>typeof v==="string"&&v.trim())?.trim()||"",
          sceneTitle:[x.scene_title,x.scene_name,x.sceneTitle].find(v=>typeof v==="string"&&v.trim())?.trim()||"",
          take_target: Math.min(4, Math.max(1, +x.take_target || 1)), is_peak: !!x.is_peak, shot_id: x.shot_id || "", scene_id: x.scene_id || "", entry: x.entry || "", filename: x.filename || "",   // v4: beat đỉnh nhiều take
          intensity: +x.intensity || 0, shotSel: ({ wide: "wide", mcu: "close", cu: "close", mid: "close", close: "close" })[String(x.shot || "").toLowerCase()] || "" }));       // cường độ cảm xúc + cỡ cảnh app đã chọn (nếu có)
        S.items.forEach((x) => { if (!(+x.seconds > 0)) x.seconds = 0; x.speaker = x.kind === "EVIDENCE" ? x.speaker : (String(x.speaker || "").trim().toUpperCase() || x.speaker); });
        S.proj = projId(S.items);
        S.rejected = {}; planShots();
        S.i = 0; S.imageDone = false; S.imgKey = ""; S.modeDone = false; S.savedSrc = {};
        await adoptExisting(); S.i = Math.max(0, S.items.findIndex((x) => x.status !== "done" && x.status !== "skipped")); persist(); render();
        log("Đã nạp " + S.items.length + " câu (" + S.items.filter((x) => x.status === "done").length + " câu đã có sẵn, " + S.items.filter((x) => x.status !== "done").length + " câu cần tạo).");
        if (typeof msg.title === "string" && msg.title.trim()) { S.cfg.projTitle = msg.title.trim(); persist(); }
        if (msg.title !== undefined && S.cfg.autoTitle !== false && S.cfg.projTitle) {
          try { await setVidsTitle(S.cfg.projTitle); } catch (e) { log("⚠ Tiêu đề dự án: " + e.message); }
        }
        return {};
      }
      case "fixjson": {          // v2.0: tự sửa các lỗi an toàn rồi nạp & rà soát lại
        if (S.running) throw new Error("Đang chạy, hãy Dừng trước.");
        const src = S.raw || S.items.map(rawOf);
        const fx = PV.autofix(src);
        if (!fx.applied.length) { log("Không có lỗi nào sửa tự động được: hãy sửa trong Podcast Studio rồi nạp lại."); return { applied: [] }; }
        fx.applied.forEach((m) => log("🔧 " + m));
        const keep = {}; S.items.forEach((x) => { keep[x.n] = x; });
        const r = await handle({ cmd: "load", items: fx.items });
        S.items.forEach((x) => { const o = keep[x.n]; if (o && o.prompt === x.prompt && (o.versions || []).length) Object.assign(x, { status: o.status, grade: o.grade, versions: o.versions, attempt: o.attempt, file: o.file, qc: o.qc, codes: o.codes, pickedVid: o.pickedVid }); });
        persist(); render();
        return Object.assign(r, { applied: fx.applied });
      }
      case "ackreview": {
        if (!S.review) throw new Error("Chưa có kết quả rà soát.");
        if (!S.review.ok) throw new Error("Còn lỗi, không thể bỏ qua: hãy sửa lỗi trước.");
        S.reviewAck = true; log("Đã xác nhận " + S.review.warnings.length + " cảnh báo của prompts.json: cho phép tạo video."); persist(); render(); return {};
      }
      case "redo": {             // v2.0: làm lại các câu dưới ngưỡng / chưa kiểm duyệt (giữ nguyên mọi bản cũ trong kho)
        gate();
        const list = S.items.filter((x) => (x.status === "fail" || x.status === "done") && !PL.isApproved(x.grade));
        if (!list.length) { log("Không có câu nào dưới ngưỡng."); return { count: 0 }; }
        list.forEach((x) => {
          x.status = "pending"; x.runTries = 0; x.err = ""; x.stopReason = "";
          const st = PL.redoStrategy(verRows(x.versions || []), (id) => feasible(x, id), x.words, x.seconds);
          applyStrategy(x, st, null);
          log("↻ Câu " + x.n + ": làm lại với chiến lược " + (PL.STRAT_TEXT[st.id] || st.id) + ".");
        });
        persist(); render(); runLoop(list); return { count: list.length };
      }
      case "pick": {             // v2.0: bạn chọn tay phiên bản đạt yêu cầu trong kho -> ghi ra thư mục dựng
        const it = S.items.find((x) => x.n === msg.n);   // v2.3.15: chọn được ngay cả khi đang tạo câu khác
 if (!it) throw new Error("Không thấy câu " + msg.n);
        if(S.comparing===it)throw Error("Đang so sánh các bản của câu này.");
        const v = (it.versions || []).find((x) => x.id === msg.vid);
        const blob = await readChunks(msg.vid);
        const r = await commitClip({ how: "vault", blob, ext: /webm/.test(blob.type) ? "webm" : "mp4", src: "vault:" + msg.vid }, it.n);
        if (v) v.disk = true;
        vaultPatch(msg.vid, { picked: true, disk: true, path: r.path });
        if(it.pickedVid!==msg.vid)it.qc=null;
        it.compareNote=""; it.autoTry=0; it.pickedVid = msg.vid; it.file = r.path; it.size = r.size; it.how = "vault"; it.status = "done"; it.grade = v && v.g === "pass" ? "pass" : "manual"; it.err = ""; it.stopReason = "";
        log("✔ Câu " + it.n + ": bạn đã chọn tay bản #" + (v ? v.a : "?") + (v && v.s != null ? " (" + v.s + "/100)" : "") + " → " + String(r.path).split(/[\\/]/).slice(-2).join("/"));
        persist(); render(); writeManifest().catch((e) => log("⚠ Chưa ghi được _manifest.json: " + e.message)); return {};
      }
      case "finalize": {         // v2.3.21: ghi _manifest.json bất cứ lúc nào (bước tiếp nhận hậu kỳ đọc file này); _final_manifest.json chỉ khi mọi câu đã xong
        const m = await writeManifest();
        log("✔ Đã ghi " + dirShown() + "/_manifest.json: " + m.have + "/" + m.total + " câu đã có clip.");
        const f = finalState();
        if (!f.ok) { log("ℹ Chưa ghi _final_manifest.json: " + f.why + "."); return {}; }
        const man = { ver: "2.0.0", proj: S.proj, at: new Date().toISOString(), folder: S.cfg.folder,
          lines: S.items.map((x) => ({ n: x.n, status: x.status, grade: x.grade, score: x.qc ? x.qc.s : null, file: x.file ? x.file.split(/[\\/]/).pop() : "", version: x.pickedVid || "" })) };
        const r = await bg({ type: "note", base: "_final_manifest", text: JSON.stringify(man, null, 1) });
        if (!r.ok) throw new Error("Không ghi được danh sách tổng hợp: " + r.err);
        log("✔ Đã chốt danh sách tổng hợp (" + S.items.length + " câu) → Downloads/" + S.cfg.folder + "/_final_manifest.json. Sang Podcast Studio dựng video.");
        return {};
      }
      case "image": {
        const sl = msg.slot || "wide";
        if (msg.url) { S.imgs[sl] = { url: msg.url, name: msg.name }; log("Đã nạp ảnh khung đầu · " + slotName(sl) + ": " + msg.name); }
        else { delete S.imgs[sl]; log("Đã xóa ảnh khung đầu · " + slotName(sl)); }
        if (S.imgKey === sl || !S.imgKey) { S.imageDone = false; S.imgKey = ""; }
        if (S.imgs.wide) { S.imageDataUrl = S.imgs.wide.url; S.imageName = S.imgs.wide.name; }
        planShots(); persist(); render(); return {};
      }
      case "shot": {
        const it = S.items[msg.k]; if (!it) return {};
        it.shotSel = ["wide", "close"].includes(normShot(msg.v)) ? normShot(msg.v) : "";
        it.stratShot = "";   // bạn chọn tay cỡ cảnh -> bỏ cỡ cảnh do chiến lược tự đổi
        planShots(); persist(); render(); return {};
      }
      case "variants": {
        const it=S.items[msg.k];
        if (!it || it.n!==msg.n || S.proj!==msg.proj || S.running) throw new Error("Chưa thể đổi biến thể cho câu này.");
        if (msg.count==null) delete it.variants;
        else it.variants=takeCount(msg.count);
        persist(); render(); return {};
      }
      case "cfg":
        if(S.running && msg.patch && "takes" in msg.patch) throw new Error("Hãy dừng tạo trước khi đổi số biến thể.");
        const patch=msg.patch||{};
        if(S.running && ("concurrency" in patch||"chain" in patch))throw new Error("Hãy dừng trước khi đổi chế độ tạo.");
        Object.assign(S.cfg, patch);

        if("autoRetryMax" in patch)S.cfg.autoRetryMax=Number(patch.autoRetryMax)||0;
        if("concurrency" in patch){
          S.cfg.concurrency=Number(patch.concurrency)===1?1:2;

        }
        S.cfg.takes=takeCount(S.cfg.takes);
        S.cfg.timeoutSec=Math.max(60,+S.cfg.timeoutSec||300); S.cfg.qc = false; S.cfg.qcVideo = false;
                if (msg.patch && msg.patch.imageMode) S.modeDone = false;
        if (msg.patch && "episode" in msg.patch) { S.cfg.episode = epClean(msg.patch.episode); await bg({ type: "folder", folder: "PodcastVideo", episode: S.cfg.episode }); log("📁 Thư mục lưu: " + dirShown() + (S.cfg.episode ? "" : " (không chia theo tập)") + ". Nạp lại prompts.json để đối chiếu clip trong thư mục này."); }
        if (msg.patch && "folder" in msg.patch) msg.patch.folder = "PodcastVideo";   // v2.2.3: tên thư mục cố định, không cho đổi
        if (msg.patch && msg.patch.folder) {
          S.cfg.folder = (S.cfg.folder || "PodcastVideo").normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/đ/g, "d").replace(/Đ/g, "D")
            .replace(/[\\/:*?"<>|]/g, "").replace(/[^\x20-\x7e]/g, "").trim() || "PodcastVideo";   // giống background.js: Chrome từ chối tên có dấu
          await bg({ type: "folder", folder: S.cfg.folder, episode: S.cfg.episode || "" });
          log("Clip sẽ lưu vào Downloads/" + S.cfg.folder + " (đặt cùng thư mục này trong Podcast Studio).");
        }
        persist(); render(); return {};
      case "select": if (!S.running && msg.k >= 0 && msg.k < S.items.length) { S.i = msg.k; persist(); render(); } return {};
      case "start": gate(); if (!S.running) { await adoptExisting(); await recoverLost(); S.i = Math.max(0, S.items.findIndex((x) => x.status !== "done" && x.status !== "skipped" && x.status !== "review")); persist(); render(); } S.items.forEach((x) => { if (x.status === "error") { x.status = "pending"; x.runTries = 0; } }); runLoop(); return {};
      case "retry": {
        const it = S.items[S.i];
        gate();
        if (it && it.status === "error") { if (S.lastErrCode === "IMAGE") { S.imageDone = true; S.imgKey = slotFor(it).slot; } it.status = "pending"; it.runTries = 0; }
        runLoop(); return {};
      }
      case "stop": S.stop = true; render(); return {};
      case "newsession": {    // v2.3.20: xoá danh sách + trạng thái phiên, giữ ảnh tham chiếu và cài đặt; KHÔNG xoá clip
        if (S.running) throw new Error("Đang chạy, hãy Dừng trước.");
        S.items = []; S.review = null; S.reviewAck = false; S.proj = ""; S.cast = {}; S.i = 0; S.raw = null; S.doneReg = {}; S.chainCache = {}; S.savedSrc = {}; S.rejected = {}; S.cfg.episode = ""; S.imageDone = false; S.imgKey = "";
        await bg({ type: "folder", folder: "PodcastVideo", episode: "" }); persist(); render();
        log("🆕 Phiên mới: danh sách trống. Nạp prompts.json của tập cần làm (clip trong Downloads và kho tạm không bị xoá)."); return {};
      }
      case "resetall": {       // v2.3.18: đưa MỌI câu về "chưa tạo" (không xoá file, không xoá kho tạm)
        if (S.running) throw new Error("Đang chạy, hãy Dừng trước.");
        S.items.forEach((x) => { x.status = "pending"; x.file = ""; x.grade = ""; x.err = ""; x.reused = false; x.autoTry=0; x.failLog=[]; x.runTries = 0; x.policyLv = 0; x.best = null; x.hint = ""; x.pickedVid = ""; x.cands = []; x.versions = []; x.attempt = 0; x.takeInfo = null; x.qc = null; x.codes = []; x.stopReason = ""; x.usedKeys = []; x.varN = 0; });
        S.doneReg = {}; S.chainCache = {}; S.i = 0; persist(); render();
        log("↺ Đã đặt lại: " + S.items.length + " câu về trạng thái CHƯA TẠO (file cũ trong thư mục không bị xoá)."); return {};
      }
      case "skip": {
        const it = S.items[S.i]; if (!it || S.running) return {};
        it.status = "skipped"; S.i = Math.min(S.i + 1, Math.max(0, S.items.length - 1)); persist(); render(); return {};
      }
      case "regen": {          // v2.3.6: tạo lại đúng câu đang chọn dù đã có file; bản mới tải về GHI ĐÈ file cũ
        const it = S.items[S.i]; if (!it || S.running) return {};
        if (S.doneReg) delete S.doneReg[fpOf(it)];
        it.status = "pending"; it.file = ""; it.grade = ""; it.err = ""; it.reused = false; it.runTries = 0; it.autoTry=0; it.best = null; it.hint = "";
        log("↻ Câu " + it.n + ": tạo lại theo yêu cầu, file line_" + String(it.n).padStart(3, "0") + ".mp4 cũ sẽ bị ghi đè khi bản mới đạt.");
        persist(); render(); gate(); runOne().catch((e) => log("✖ " + e.message)); return {};
      }
      case "audit": gate(); await adoptExisting(); S.i = Math.max(0, S.items.findIndex((x) => x.status !== "done" && x.status !== "skipped" && x.status !== "review")); persist(); render(); return {};
      case "one": gate(); runOne().catch((e) => log("✖ " + e.message)); return {};
      case "grab": await grabCurrent(); return {};
      case "check": await reconcile(true); if (!S.running) { const n = await recoverLost(true); log(n ? "Đã lấy lại clip có sẵn cho " + n + " câu." : "Không có clip nào trong Vids cần lấy lại. " + clipReport({})); } return {};
      case "qcnow": {            // chỉ rà soát clip đang hiện cho câu đang chọn, KHÔNG tải
        const it = S.items[S.i]; if (!it) throw new Error("Chưa chọn câu nào.");
        const vs = [...document.querySelectorAll("video")].filter((v) => srcOf(v) && visible(v));
        if (!vs.length) throw new Error("Không thấy video nào đang hiện.");
        vs.sort((a, b) => b.getBoundingClientRect().width * b.getBoundingClientRect().height - a.getBoundingClientRect().width * a.getBoundingClientRect().height);
        const got = await fetchClip(vs[0]); if (!got.blob) throw new Error("Clip này ở dạng liên kết, không rà soát được.");
        if (got.src) S.rejected[got.src] = true;
        const ver = await archive(it, got, { manual: "qcnow" });
        const rep = await runQC(it, got.blob); rep.attempts = it.attempt; qcLog(it, rep); it.qc = qcBrief(rep);
        gradeVersion(it, ver, rep); it.codes = ver.c;
        if (it.status !== "done") it.grade = ver.g;
        log("ℹ Câu " + it.n + ": bản này đã vào kho (#" + ver.a + "). Muốn dùng nó: 'Lịch sử phiên bản' → 'Chọn bản này'.");
        persist(); render(); return {};
      }
      case "diag": return { text: diagnose() };
      case "diagdur": return { text: await diagDuration() };
      case "selftest": return { text: await selfTest() };
      case "title": return setVidsTitle(msg.title != null ? msg.title : S.cfg.projTitle);
      case "clearlog": logs = []; pushLive(); return {};
    }
    return {};
  }

  chrome.runtime.onMessage.addListener((msg, _s, send) => {
    if (!msg || msg.type !== "ps:cmd") return;
    handle(msg).then((r) => send({ ok: true, ...r }), (e) => send({ ok: false, err: e.message }));
    return true;
  });

  (async () => {
    await restore();
    if (S.freshNote) { log(S.freshNote); S.freshNote = ""; }
    pushLive();
    if (S.items.length) { log("Khôi phục " + S.items.length + " câu. Đang đối chiếu với clip đã tải..."); reconcile(false); }
    else log("Sẵn sàng. Nạp prompts.json ở Side Panel.");
  })();
})();
