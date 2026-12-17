// Side Panel: chỉ lo giao diện. Việc bấm nút/dán prompt/tải clip do content.js làm trong tab Google Vids.
const $ = (id) => document.getElementById(id);
const VIDS = ["https://docs.google.com/videos/*"];
let live = null, connected = false, lastList = "", lastLog = 0, activeIsVids = false, bgStream = null;

// ------------------------------------------------------------------ nói chuyện với tab Vids
async function vidsTab() {
  let t = await chrome.tabs.query({ url: VIDS, active: true, currentWindow: true });
  if (!t.length) t = await chrome.tabs.query({ url: VIDS, currentWindow: true });
  if (!t.length) t = await chrome.tabs.query({ url: VIDS });
  return t[0] || null;
}
async function send(cmd, data) {
  const tab = await vidsTab();
  if (!tab) throw new Error("Chưa mở trang Google Vids (docs.google.com/videos).");
  try {
    const r = await chrome.tabs.sendMessage(tab.id, { type: "ps:cmd", cmd, ...(data || {}) });
    if (!r) throw new Error("no response");
    if (r.ok === false) throw new Error(r.err || "Lỗi không rõ");
    return r;
  } catch (e) {
    if (/Receiving end|no response|Could not establish/i.test(e.message))
      throw new Error("Trang Vids chưa nạp extension. Hãy bấm F5 (tải lại) trang Vids rồi thử lại.");
    throw e;
  }
}
const run = (cmd, data) => send(cmd, data).catch((e) => toast(e.message));

function toast(m) {
  const l = $("log"); const d = document.createElement("div"); d.className = "bad"; d.textContent = "✖ " + m; l.appendChild(d); l.scrollTop = l.scrollHeight;
  document.querySelector('[data-t="log"]').click();
}

// ------------------------------------------------------------------ chỉ hoạt động trên Google Vids
async function updateGate() {
  const t = (await chrome.tabs.query({ active: true, currentWindow: true }))[0];
  activeIsVids = !!(t && /^https:\/\/docs\.google\.com\/videos\//.test(t.url || ""));
  $("gate").hidden = activeIsVids || !!bgStream;           // bật chạy nền thì được đứng ở trang khác
  $("gateRun").hidden = !(live && live.running);
  document.documentElement.style.setProperty("--hh", document.querySelector(".top").offsetHeight + "px");
}
$("gateGo").onclick = async () => {
  const t = (await chrome.tabs.query({ url: VIDS, currentWindow: true }))[0] || (await chrome.tabs.query({ url: VIDS }))[0];
  if (t) { await chrome.tabs.update(t.id, { active: true }); try { await chrome.windows.update(t.windowId, { focused: true }); } catch (_) {} }
  else chrome.tabs.create({ url: "https://docs.google.com/videos/" });
};
$("gateRecheck").onclick = () => ping();
$("gateBg").onclick = () => toggleBg();

// ------------------------------------------------------------------ chạy nền: giữ tab Vids luôn "đang hiển thị" bằng chia sẻ tab
function setBgUi() {
  $("bBg").classList.toggle("on", !!bgStream);
  $("bgTxt").textContent = bgStream ? "Chạy nền đang bật · bấm để tắt" : "Bật chạy nền";
  bgChip(!!(live && live.running));
}
function bgChip(running) {   // v2.9.1: trạng thái chạy nền luôn thấy ở đầu panel
  const c = $("pBg"); if (!c) return;
  if (bgStream) { c.hidden = false; c.className = "chip bgc on"; c.textContent = "● Chạy nền"; c.title = "Đang chia sẻ tab Vids: có thể chuyển tab, Vids vẫn tạo. Bấm 'Chạy nền đang bật' ở dưới để tắt."; }
  else if (running) { c.hidden = false; c.className = "chip bgc off"; c.textContent = "Chạy nền tắt"; c.title = "Giữ tab Google Vids hiện trên màn hình, hoặc bấm 'Bật chạy nền' ở dưới."; }
  else c.hidden = true;
}
function stopBg() {
  if (bgStream) bgStream.getTracks().forEach((t) => { t.onended = null; t.stop(); });
  bgStream = null; $("bgVideo").srcObject = null; setBgUi(); updateGate();
}
async function toggleBg() {
  if (bgStream) { stopBg(); return; }
  try {
    const st = await navigator.mediaDevices.getDisplayMedia({
      video: { frameRate: 2 }, audio: false, preferCurrentTab: false,
      selfBrowserSurface: "exclude", surfaceSwitching: "exclude", monitorTypeSurfaces: "exclude",
    });
    const tr = st.getVideoTracks()[0], surf = (tr.getSettings() || {}).displaySurface;
    if (surf && surf !== "browser") {
      st.getTracks().forEach((t) => t.stop());
      toast("Hãy chọn thẻ (Tab) Chrome rồi chọn đúng tab Google Vids, đừng chọn cả màn hình hoặc cửa sổ.");
      return;
    }
    bgStream = st; $("bgVideo").srcObject = st; await $("bgVideo").play().catch(() => {});
    tr.onended = stopBg;                                    // người dùng bấm "Dừng chia sẻ"
    setBgUi(); updateGate();
  } catch (e) { if (e.name !== "NotAllowedError") toast("Không bật được chạy nền: " + e.message); }
}
$("bBg").onclick = toggleBg;

async function ping() {
  await updateGate();
  try { await send("ping"); connected = true; } catch (_) { connected = false; }
  const c = $("conn");
  c.className = "pill " + (connected ? "ok" : "warn");
  c.querySelector("span").textContent = connected ? (bgStream ? "Chạy nền · Đã kết nối" : "Đã kết nối Vids") : "Mở trang Google Vids";
  c.title = c.querySelector("span").textContent;   // v2.5.0: panel hẹp chỉ hiện chấm màu, rê chuột để xem chữ
  render();
}

// ------------------------------------------------------------------ ảnh khung đầu theo cỡ cảnh
const SLOTS = [
  { g: "Toàn cảnh", h: "Thấy cả bàn và cả 2 nhân vật.", items: [{ k: "wide", t: "Toàn cảnh (cả 2 nhân vật)" }] },
  { g: "Cận cảnh", h: "Sát mặt và vai, chỉ 1 nhân vật trong khung.", items: [
    { k: "closeA", t: "Người A (1 người)" }, { k: "closeB", t: "Người B (1 người)" }] },
];
const SLOT_NAME = { wide: "Toàn cảnh", closeA: "Cận cảnh · người A", closeB: "Cận cảnh · người B" };
const SHOT_OPT = [["wide", "Toàn cảnh (cả 2 người)"], ["close", "Cận cảnh (người nói)"]];
const SHOT_SHORT = { wide: "Toàn", close: "Cận" };
let imgs = {};

function renderSlots() {
  $("slots").innerHTML = SLOTS.map((g) => `<div class="grp">${g.g}<span class="gh">${g.h}</span></div>` + g.items.map((x) => {
    const im = imgs[x.k];
    return `<div class="slot"><${im ? `img class="prev" src="${im.url}"` : `div class="prev empty"`}${im ? ' alt=""' : ""}>${im ? "" : "trống</div>"}` +
      `<div class="sl"><b>${x.t}</b><span>${im ? esc(im.name) : "(chưa có)"}</span></div>` +
      `<div class="act"><label class="btn sm file"><input type="file" accept="image/*" hidden data-slot="${x.k}">${im ? "Đổi" : "Chọn ảnh"}</label>` +
      (im ? `<button class="btn sm" data-del="${x.k}" type="button">Xóa</button>` : "") + `</div></div>`;
  }).join("")).join("");
}
function shrink(url) {         // ảnh quá lớn thì thu nhỏ (cạnh dài <= 1920px, JPEG) để vừa bộ nhớ extension; ảnh vừa thì giữ nguyên
  return new Promise((ok) => {
    if (url.length < 1.4e6) return ok(url);
    const im = new Image();
    im.onload = () => {
      const k = Math.min(1, 1920 / Math.max(im.width, im.height)), c = document.createElement("canvas");
      c.width = Math.round(im.width * k); c.height = Math.round(im.height * k);
      c.getContext("2d").drawImage(im, 0, 0, c.width, c.height); ok(c.toDataURL("image/jpeg", 0.92));
    };
    im.onerror = () => ok(url); im.src = url;
  });
}
async function setSlot(slot, url, name) {
  if (url) imgs[slot] = { url, name }; else delete imgs[slot];
  try {
    await chrome.storage.local.set({ ps_imgs: imgs });
    if (slot === "wide") { if (url) await chrome.storage.local.set({ ps_img: { url, name } }); else await chrome.storage.local.remove("ps_img"); }   // khóa cũ ps_img = ảnh toàn cảnh (giữ tương thích)
  }
  catch (e) { toast("Không lưu được ảnh (bộ nhớ extension đầy). Hãy dùng ảnh nhỏ hơn."); return; }
  renderSlots();
  run("image", { slot, url: url || "", name: name || "" });
}
$("slots").onchange = (e) => {
  const inp = e.target.closest("input[type=file]"); if (!inp || !inp.files[0]) return;
  const f = inp.files[0], slot = inp.dataset.slot, rd = new FileReader();
  rd.onload = async () => setSlot(slot, await shrink(rd.result), f.name);
  rd.readAsDataURL(f); inp.value = "";
};
$("slots").onclick = (e) => { const b = e.target.closest("[data-del]"); if (b) setSlot(b.dataset.del, "", ""); };

// ------------------------------------------------------------------ hiển thị
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
// v2.6.0: ảnh khung hình cho lưới clip, cắt từ bản đã chọn (hoặc bản mới nhất) trong kho tạm
const THUMB = new Map(), thumbBusy = new Set();
function thumbVid(x) {
  if (x.pickedVid) return x.pickedVid;
  const s = (x.versions || []).filter((v) => v.saved).sort((a, b) => b.ts - a.ts)[0];
  return s ? s.id : "";
}
async function makeThumb(id) {
  const b = await PSVault.blob(id); if (!b) return "";
  const u = URL.createObjectURL(b);
  try {
    const v = document.createElement("video"); v.muted = true; v.preload = "auto"; v.playsInline = true; v.src = u;
    await new Promise((res, rej) => { v.onloadeddata = res; v.onerror = () => rej(new Error("video")); setTimeout(() => rej(new Error("timeout")), 8000); });
    v.currentTime = Math.min(1.5, (v.duration || 2) / 2);
    await new Promise((res) => { v.onseeked = res; setTimeout(res, 3000); });
    const c = document.createElement("canvas"); c.width = 320; c.height = 180;
    c.getContext("2d").drawImage(v, 0, 0, 320, 180);
    return c.toDataURL("image/jpeg", 0.72);
  } finally { URL.revokeObjectURL(u); }
}
function paintThumbs() {
  if (listView !== "grid" || typeof PSVault === "undefined") return;
  for (const el of $("list").querySelectorAll("[data-thumb]")) {
    const id = el.dataset.thumb; if (!id) continue;
    if (THUMB.has(id)) { const d = THUMB.get(id); if (d) el.style.backgroundImage = "url(" + d + ")"; el.classList.toggle("has", !!d); continue; }
    if (thumbBusy.has(id) || thumbBusy.size >= 2) continue;   // tối đa 2 clip giải mã cùng lúc
    thumbBusy.add(id);
    makeThumb(id).then((d) => d, () => "").then((d) => { THUMB.set(id, d); thumbBusy.delete(id); paintThumbs(); });
  }
}
const ICON = { pending: "", running: "⏳", qc: "🔍", done: "✔", cond: "✔", below: "⚠", error: "✖", skipped: "–" };
const PL = window.__psPolicy;
let flt = "all"; try { flt = localStorage.getItem("ps_flt") || "all"; } catch (_) {}
if (flt === "rv") flt = "all";   // v2.9.4: Chờ chọn không còn là bộ lọc của danh sách
// v2.0: trạng thái hiển thị tách rõ: đã lưu / đạt chuẩn / đạt có điều kiện / chưa đạt (cam) / đang tạo / lỗi
function savedVers(x) {   // v2.9.2: chỉ đếm bản thật sự nằm trong kho (saved), theo thứ tự tạo
  return (x.versions || []).filter((v) => v && v.saved).sort((a, b) => (a.ts || 0) - (b.ts || 0));
}
function nvTxt(x) {   // " · bản k/N" khi biết bản đang dùng, " · N bản" khi chưa, "" khi chưa có bản nào
  const sv = savedVers(x), n = sv.length;
  if (!n) return "";
  const k = x.pickedVid ? sv.findIndex((v) => v.id === x.pickedVid) : -1;
  return k >= 0 ? " · bản " + (k + 1) + "/" + n : " · " + n + " bản";
}
function candN(x) {   // số bản đang chờ chọn = các bản ứng viên còn trong kho (khớp ngăn chọn bản)
  const ids = new Set(savedVers(x).map((v) => v.id));
  return (x.cands || []).filter((id) => ids.has(id)).length;
}
function view(x) {
  const ap = PL.isApproved(x.grade);
  if (x.status === "review") return { cls: "cond", cat: "rv", tag: "Chờ bạn chọn" + (candN(x) ? " · " + candN(x) + " bản" : ""), tc: "cond" };
  if (x.status === "running") return { cls: "running", cat: "run", tag: "Đang tạo" + (x.takeInfo ? " · bản " + x.takeInfo.done + "/" + x.takeInfo.total : x.runTries ? " · lần " + (x.runTries + 1) : "") + (savedVers(x).length ? " · " + savedVers(x).length + " bản trong kho" : ""), tc: "run" };
  if (x.status === "qc") return { cls: "qc", cat: "run", tag: "Đang kiểm duyệt", tc: "run" };
  if (x.status === "done" && ap) return x.grade === "cond" ? { cls: "cond", cat: "cond", tag: "Đạt có điều kiện · đã lưu" + nvTxt(x), tc: "cond" }
    : { cls: "done", cat: "pass", tag: "Đã chọn" + nvTxt(x), tc: "pass" };
  if (x.status === "done") return { cls: "below", cat: "fail", tag: (x.grade === "unverified" ? "Đã lưu · CHƯA kiểm duyệt" : "Đã lưu · DƯỚI NGƯỠNG") + nvTxt(x), tc: "below" };
  if (x.status === "fail") return { cls: "below", cat: "fail", tag: "Chưa đạt · " + (savedVers(x).length ? savedVers(x).length + " bản thử trong kho" : "chưa lưu"), tc: "below" };
  if (x.status === "error") return { cls: "error", cat: "err", tag: "Lỗi", tc: "err" };
  if (x.status === "skipped") return { cls: "skipped", cat: "other", tag: "Bỏ qua", tc: "" };
  return { cls: "pending", cat: "other", tag: "", tc: "" };
}
const EMPTY = {   // v2.9.1: thông báo trống nói rõ bước tiếp theo
  rv: 'Chưa có câu nào chờ chọn bản.<br><span class="small">Bấm Bắt đầu để tạo. Câu tạo xong sẽ hiện ở đây, bấm vào câu để nghe các bản và bấm "✓ Dùng".</span>',
  pass: 'Chưa có câu nào có clip.<br><span class="small">Clip chỉ được lưu sau khi bạn bấm "✓ Dùng" ở ★ Chờ chọn.</span>',
  run: 'Không có câu nào đang tạo.<br><span class="small">Bấm Bắt đầu ở thanh dưới để chạy.</span>',
  fail: 'Không còn câu nào chưa xong.',
  err: 'Không có câu nào bị lỗi.',
  other: 'Không có câu nào ở mục lọc này.',
};
const FLT = [["all", "Tất cả"], ["rv", "Chờ chọn"], ["pass", "Đã có clip"], ["run", "Đang tạo"], ["fail", "Chưa xong"], ["err", "Lỗi"]];   // v2.3.21: bỏ "Đạt có điều kiện" (không còn chấm điểm từ v2.3.14)

function shotRow(x, k, running) {
  const pl = x.plan;
  if (x.kind === "EVIDENCE") return `<div class="shotrow"><span class="ws">Dẫn chứng · tạo từ chữ, không dùng ảnh</span></div>`;
  if (!pl) return "";
  const sel = x.shotSel || "";
  const opts = (sel ? "" : `<option value="" selected>⚠ Chưa có cỡ cảnh</option>`) + SHOT_OPT.map(([v, t]) => `<option value="${v}"${v === sel ? " selected" : ""}>${t}</option>`).join("");
  const miss = pl.want && pl.slot !== pl.want;
  const ws = !pl.slot ? `<span class="ws warn">⚠ chưa có ảnh ${esc(SLOT_NAME[pl.want] || "")}</span>`
    : miss ? `<span class="ws warn" title="${esc(pl.why)}">⚠ thiếu ảnh ${esc(SLOT_NAME[pl.want])} → dùng ${esc(SLOT_NAME[pl.slot])}</span>`
    : `<span class="ws" title="${esc(pl.why)}">ảnh: ${esc(SLOT_NAME[pl.slot])}</span>`;
  const sw = "";
  return `<div class="shotrow"><select class="shotsel" data-k="${k}"${running ? " disabled" : ""}>${opts}</select>${ws}${sw}</div>`;
}

function render() {
  const items = (live && live.items) || [];
  const running = !!(live && live.running), i = live ? live.i : 0;
  const done = items.filter((x) => x.status === "done" && PL.isApproved(x.grade)).length;
  $("pDone").textContent = done; $("pTotal").textContent = items.length;
  document.querySelector(".pr-head .mut").lastChild.textContent = " câu đã có clip";
  $("pBar").style.width = items.length ? (done / items.length) * 100 + "%" : "0%";
  const st = $("pState");
  const all = items.length && items.every((x) => (x.status === "done" && PL.isApproved(x.grade)) || x.status === "skipped");
  st.className = "chip " + (running ? "run" : all ? "done" : "idle");
  st.textContent = running ? "Đang chạy" : all ? "Hoàn tất" : "Đang rảnh";
  const cur = items[i];
  $("pNow").textContent = !items.length ? "Chưa nạp prompts.json" : (running ? "Đang làm câu " : "Câu đang chọn: ") + (cur ? cur.n + (view(cur).tag ? " · " + view(cur).tag : " · chưa tạo") + " · " + cur.text : "—");
  $("jsonInfo").textContent = items.length ? "Đã nạp " + items.length + " câu · bấm để nạp file khác" : "Chọn hoặc kéo file từ Podcast Studio";

  const rv = live && live.review, gateOk = !!(rv && rv.ok && (rv.warnings.length === 0 || live.reviewAck));
  renderReview(rv, running);
  $("bGo").disabled = running || !items.length || !connected || !gateOk;
  $("bGo").title = gateOk ? "" : "prompts.json chưa qua rà soát: xem khung rà soát phía trên";
  const below = items.filter((x) => (x.status === "fail" || x.status === "done") && !PL.isApproved(x.grade)).length;
  $("bRedo").disabled = running || !below || !connected || !gateOk; $("bRedoTxt").textContent = "Làm lại câu dưới ngưỡng" + (below ? " (" + below + ")" : "");
  $("bVers").disabled = !cur || !(cur.versions || []).length;
  $("bFinal").disabled = running || !done || !connected;
  // v2.3.21: ước tính lượt tạo (credit) cho các câu chưa có clip
  { const left = items.filter((x) => x.status !== "done" && x.status !== "skipped"), tk = Math.max(1, +((live && live.cfg && live.cfg.takes) || 5));
    const lp = left.filter((x) => x.kind !== "EVIDENCE").length, le = left.length - lp;
    $("pCost").hidden = !items.length;
    $("pCost").textContent = left.length ? "Còn " + left.length + " câu · ước tính " + (lp * tk + le) + " lượt tạo (" + lp + " câu thoại × " + tk + " bản" + (le ? " + " + le + " dẫn chứng" : "") + ")" : "Mọi câu đã có clip · bấm 'Ghi danh sách cho hậu kỳ'"; }
  $("bRetry").disabled = running || !items.length || !connected || !gateOk;
  $("bStop").disabled = !running;
  document.body.classList.toggle("is-running", running);
  bgChip(running);   // v2.9.0: Bắt đầu và Dừng dùng chung một chỗ
  $("bSkip").disabled = running || !items.length || !connected;
  $("bAudit").disabled = running || !items.length || !connected || !gateOk;
  $("bRegen").disabled = running || !items.length || !connected || !gateOk;
  $("bOne").disabled = running || !items.length || !connected || !gateOk;
  $("bGrab").disabled = running || !items.length || !connected;
  $("bCheck").disabled = running || !items.length || !connected;
  $("bQcNow").disabled = running || !items.length || !connected;
  $("bTitle").disabled = !connected;

  const cnt = { all: items.length, rv: 0, pass: 0, cond: 0, fail: 0, run: 0, err: 0, other: 0 };
  const vs = items.map(view); vs.forEach((v) => cnt[v.cat]++);
  const fsig = JSON.stringify([cnt, flt]);
  if ($("filters").dataset.sig !== fsig) {
    $("filters").dataset.sig = fsig;
    $("filters").innerHTML = items.length ? FLT.filter(([k]) => k !== "rv").map(([k, t]) => `<button class="fchip${flt === k ? " on" : ""}" data-f="${k}" role="tab" aria-selected="${flt === k}">${t}<b>${cnt[k]}</b></button>`).join("") : "";
  }
  const sig = JSON.stringify([items.map((x) => [x.status, x.err, x.n, x.qc && x.qc.s, x.attempt, x.runTries, x.grade, x.codes, (x.versions || []).length, x.takeInfo && x.takeInfo.done, (x.cands || []).length, x.pickedVid, x.shotSel, x.plan && x.plan.shot, x.plan && x.plan.slot]), i, running, flt]);
  if (sig !== lastList) {
    lastList = sig;
    const shown = items.map((x, k) => [x, k, vs[k]]).filter(([, , v]) => flt === "all" || v.cat === flt);
    $("list").innerHTML = !items.length ? '<div class="empty">Chưa nạp kịch bản.<br><span class="small">Bấm "Nạp prompts.json" ở phía trên để hiện các câu của tập.</span></div>' : !shown.length ? `<div class="empty">${EMPTY[flt] || EMPTY.other}</div>` : shown.map(([x, k, v]) => {
      const nv = savedVers(x).length, codes = (x.codes || []).filter((c) => c !== "noqc" || x.grade === "unverified");
      const rpt = (c) => (x.versions || []).filter((q) => (q.c || []).includes(c)).length;
      const isWarnOnly = PL.isApproved(x.grade);
      const tags = (v.tag ? `<span class="gt ${v.tc}">${esc(v.tag)}</span>` : "") +
        codes.map((c) => { const r = rpt(c); return `<span class="code${isWarnOnly ? " w" : ""}" title="${esc(PL.LABEL[c] || c)}${r > 1 ? " · gặp " + r + " lần" : ""}">${esc(c)}${r > 1 ? "×" + r : ""}</span>`; }).join("") +
        (nv ? `<button class="vbtn" data-vers="${x.n}" title="${x.status === "review" ? "Nghe các bản và bấm Dùng" : "Xem các bản, đổi bản đang dùng"}">🎞 ${x.status === "review" ? "Chọn bản" : "Xem bản"}</button>` : "");
      return `<div class="row ${v.cls} ${k === i ? "cur" : ""}" data-k="${k}" title="${esc(x.file || "")}">` +
        `<div class="thumb${x.kind === "EVIDENCE" ? " ev" : ""}" data-thumb="${esc(thumbVid(x))}"><span class="tn">${x.n}</span><span class="tk">${x.kind === "EVIDENCE" ? "B-roll" : esc(x.speaker || "")}${x.seconds ? " · " + x.seconds + "s" : ""}</span>${thumbVid(x) ? "" : `<span class="nc">${x.status === "running" ? "Đang tạo…" : "Chưa có clip"}</span>`}${k === i ? '<span class="curb">Đang chọn</span>' : ""}</div>` +
        `<span class="st">${ICON[v.cls] || ""}</span><span class="rn">${x.n}</span>` +
        `<div class="rt"><div class="t">${esc(x.text)}</div>${tags ? `<div class="tags">${tags}</div>` : ""}${x.err ? `<div class="e">${esc(x.err)}</div>` : ""}${shotRow(x, k, running)}</div>` +
        (x.qc ? `<span class="qc ${x.grade === "pass" || x.grade === "manual" ? "ok" : x.grade === "cond" ? "warn" : "fail"}" title="Điểm kiểm duyệt: ${x.qc.s}/100">${x.qc.s}${x.attempt > 1 ? " ·" + x.attempt + "x" : ""}</span>` : "") +
        (x.seconds ? `<span class="sec">${x.seconds}s</span>` : "") + `</div>`;
    }).join("");
    const c = $("list").querySelector(".cur"); if (c && running) c.scrollIntoView({ block: "nearest" });
    paintThumbs();
    if (typeof pickBadge === "function") pickBadge();
  }
  const qb = $("qcBox"), q = cur && cur.qc;
  qb.hidden = !q;
  if (q) qb.innerHTML = `<h4>Kiểm duyệt câu ${cur.n} (bản mới nhất): ${esc(PL.GRADE_TEXT[q.g] || (q.v === "fail" ? "Còn lỗi" : ""))} · ${q.s}/100${q.a > 1 ? " · bản #" + q.a : ""}</h4>` +
    (cur.stopReason ? `<div class="is fail">⛔ ${esc(cur.stopReason)}</div>` : "") +
    (q.issues.length ? q.issues.map((x) => `<div class="is ${x.l}">${x.l === "fail" ? "✖" : "⚠"} ${esc(x.m)}</div>`).join("") : '<div class="is">Không phát hiện vấn đề.</div>') +
    (q.checks && q.checks.length ? '<div class="is mut"><b>Đối chiếu prompt ↔ clip</b></div>' + q.checks.map((c) => `<div class="is ${c.ok === false ? "fail" : ""}">${c.ok === true ? "✔" : c.ok === false ? "✖" : "?"} ${esc(c.k)}${c.d ? " · " + esc(c.d) : ""}</div>`).join("") : "") +
    (q.notes || []).map((n) => `<div class="is mut">ℹ ${esc(n)}</div>`).join("") +
    `<div class="met">${esc(JSON.stringify(q.M || {}))}</div>`;

  if (live && live.cfg) {
    const g = live.cfg, act = document.activeElement;
    if (act !== $("nQcRetry")) $("nQcRetry").value = g.qcRetries == null ? 3 : g.qcRetries;
    if (act !== $("nQcMin")) $("nQcMin").value = g.qcMin == null ? 95 : g.qcMin;
    if (act !== $("nQcCond")) $("nQcCond").value = g.qcCond == null ? 85 : g.qcCond;
    $("cQc").checked = g.qc !== false; $("cQcVideo").checked = g.qcVideo !== false; $("cQcStrict").checked = !!g.qcStrict; $("cQcForever").checked = g.qcForever !== false; $("cQcKeep").checked = g.qcKeep === true;
    $("sSide").value = g.aSide || "L";
    $("sImg").value = g.imageMode; $("sDur").value = g.durMode;
    $("sChain").value = g.chain || "same"; $("sAdopt").value = g.adopt === false ? "off" : "on"; if (act !== $("tEpisode")) $("tEpisode").value = g.episode || ""; $("sSess").value = String(g.sessionHours == null ? 8 : g.sessionHours);
    $("sOri").value = g.orient || "keep"; $("sRes").value = g.res || "keep";
    if (act !== $("nTakes")) $("nTakes").value = g.takes == null ? 5 : g.takes;
    if (act !== $("nMax")) $("nMax").value = g.concurrency == null ? 5 : g.concurrency;
    if (act !== $("nTo")) $("nTo").value = g.timeoutSec;
    if (act !== $("nGap")) $("nGap").value = g.gapMs / 1000;
    $("tFolder").value = "PodcastVideo";
    if (act !== $("tProjTitle")) $("tProjTitle").value = g.projTitle || "";
    $("cAutoTitle").checked = g.autoTitle !== false;
    $("cAutoSave").checked = g.autoSaveSingle === true;
    $("pTitle").textContent = g.projTitle || "Chưa đặt tiêu đề dự án";
    $("pTitle").classList.toggle("mut", !g.projTitle);
  }
  const logs = (live && live.logs) || [];
  if (logs.length !== lastLog) {
    const el = $("log"), near = el.scrollHeight - el.scrollTop - el.clientHeight < 60;
    el.innerHTML = logs.map((l) => `<div class="${l.m.startsWith("✖") ? "bad" : l.m.startsWith("⚠") ? "warn" : ""}"><span class="tm">${esc(l.t)}</span>  ${esc(l.m)}</div>`).join("");
    lastLog = logs.length; if (near) el.scrollTop = el.scrollHeight;
  }
}

// ------------------------------------------------------------------ sự kiện
// v2.6.0: thanh biểu tượng dọc. Lưới / Câu đổi kiểu xem danh sách; Cài đặt / Nhật ký là ngăn kéo (bấm lại, ✕ hoặc Esc để đóng)
let listView = "grid"; try { listView = localStorage.getItem("ps_view") === "list" ? "list" : "grid"; } catch (_) {}
function setView(v) {
  listView = v; document.body.classList.toggle("view-grid", v === "grid"); document.body.classList.toggle("view-list", v !== "grid");
  try { localStorage.setItem("ps_view", v); } catch (_) {}
  paintThumbs();
}
function openPane(t) {
  document.querySelectorAll(".tab").forEach((x) => x.classList.toggle("on", x.dataset.t === t && (t !== "run" || !x.dataset.view || x.dataset.view === listView)));
  document.querySelectorAll(".pane").forEach((p) => p.classList.toggle("on", p.id === "pane-" + t));
  document.body.classList.toggle("sheet-open", t !== "run");
  if (t !== "rv" && typeof rvClear === "function" && $("rvBody").innerHTML) rvClear();
  syncRail(t);
}
// v2.8.2: ★ Chọn là một trang: lưới chỉ gồm các câu đang chờ chọn bản
function syncRail(t) {
  const pickOn = (t || ($("pane-rv").classList.contains("on") ? "rv" : "x")) === "rv";   // v2.9.4: ★ sáng khi trang Chờ chọn mở
  $("bPickQ").classList.toggle("on", pickOn);
  if (pickOn) $("bAll").classList.remove("on");
}
document.querySelectorAll(".tab").forEach((b) => (b.onclick = () => {
  if (b.dataset.view) { setView(b.dataset.view); openPane("run"); return; }
  openPane(b.classList.contains("on") && b.dataset.t !== "run" ? "run" : b.dataset.t);
}));
setView(listView); openPane("run");
$("bAll").addEventListener("click", () => { if (flt === "rv") { flt = "all"; try { localStorage.setItem("ps_flt", flt); } catch (_) {} render(); } syncRail("run"); });
document.addEventListener("keydown", (e) => { if (e.key === "Escape" && document.body.classList.contains("sheet-open")) document.querySelector('.tab[data-t="run"]').click(); });
$("list").onclick = (e) => {
  if (e.target.closest(".shotsel")) return;
  const vb = e.target.closest("[data-vers]"); if (vb) { openPick(+vb.dataset.vers); return; }   // v2.9.0: một nơi chọn bản duy nhất
  const r = e.target.closest(".row"); if (r) run("select", { k: +r.dataset.k });
};
$("filters").onclick = (e) => { const b = e.target.closest("[data-f]"); if (!b) return; flt = b.dataset.f; try { localStorage.setItem("ps_flt", flt); } catch (_) {} render(); syncRail(); if (flt !== "rv" && !document.body.classList.contains("sheet-open")) $("bAll").classList.add("on"); };
$("bRedo").onclick = () => run("redo");
$("bVers").onclick = () => { const it = live && live.items[live.i]; if (it) openPick(it.n); };
$("bFinal").onclick = () => run("finalize");
$("reviewBox").onclick = (e) => {
  if (e.target.closest("#bFix")) run("fixjson");
  if (e.target.closest("#bAck")) run("ackreview");
};
$("list").onchange = (e) => { const s = e.target.closest(".shotsel"); if (s) run("shot", { k: +s.dataset.k, v: s.value }); };
$("bGo").onclick = () => run("start");
$("bStop").onclick = () => run("stop");
$("bRetry").onclick = () => run("retry");
$("bSkip").onclick = () => run("skip");
$("bOne").onclick = () => run("one");
$("bRegen").onclick = () => askRegen(null, $("bRegen"));   // v2.9.2: trước đây chạy ngay, không hỏi
$("bAudit").onclick = () => run("audit");
$("bGrab").onclick = () => run("grab");
$("bCheck").onclick = () => run("check");
$("bQcNow").onclick = () => run("qcnow");
$("cQc").onchange = () => run("cfg", { patch: { qc: $("cQc").checked } });
$("cQcVideo").onchange = () => run("cfg", { patch: { qcVideo: $("cQcVideo").checked } });
$("cQcStrict").onchange = () => run("cfg", { patch: { qcStrict: $("cQcStrict").checked } });
$("cQcForever").onchange = () => run("cfg", { patch: { qcForever: $("cQcForever").checked } });
$("cQcKeep").onchange = () => run("cfg", { patch: { qcKeep: $("cQcKeep").checked } });
$("nQcRetry").onchange = () => run("cfg", { patch: { qcRetries: Math.max(0, Math.min(4, +$("nQcRetry").value || 0)) } });
$("nQcMin").onchange = () => run("cfg", { patch: { qcMin: Math.max(0, Math.min(100, +$("nQcMin").value || 0)) } });
$("nQcCond").onchange = () => run("cfg", { patch: { qcCond: Math.max(0, Math.min(100, +$("nQcCond").value || 0)) } });
$("sSide").onchange = () => run("cfg", { patch: { aSide: $("sSide").value } });
$("bClear").onclick = () => { lastLog = -1; run("clearlog"); };

async function loadJson(file) {
  if (!file) return;
  try {
    const d = JSON.parse(await file.text());
    const items = Array.isArray(d) ? d : d && d.items;
    // v2.2.0: prompts.json có thể nhúng sẵn ảnh khung đầu: "images": { "wide": {name,url}, "closeA": {...}, "closeB": {...} } (url = data:image/...;base64,...)
    const im = d && !Array.isArray(d) && d.images, got = [];
    if (im && typeof im === "object") {
      for (const k of ["wide", "closeA", "closeB"]) {
        const v = im[k], url = typeof v === "string" ? v : v && v.url;
        if (typeof url === "string" && /^data:image\//.test(url)) { await setSlot(k, await shrink(url), (v && v.name) || k + ".jpg"); got.push(SLOT_NAME[k]); }
      }
    }
    const title = d && !Array.isArray(d) ? String(d.project_title || d.title || "").replace(/\s*[–-]\s*bộ cảnh Google Vids\s*$/i, "") : "";
    await send("load", { items, title });
    if (got.length) toast("Đã nạp ảnh khung đầu từ JSON: " + got.join(", ") + ".");
    document.querySelector('[data-t="run"]').click();
  } catch (e) { toast(e.message.includes("JSON") ? "File không phải JSON hợp lệ." : e.message); }
}
$("fJson").onchange = (e) => { loadJson(e.target.files[0]); e.target.value = ""; };
const dz = $("dropJson");
dz.ondragover = (e) => { e.preventDefault(); dz.classList.add("over"); };
dz.ondragleave = () => dz.classList.remove("over");
dz.ondrop = (e) => { e.preventDefault(); dz.classList.remove("over"); loadJson(e.dataTransfer.files[0]); };

$("sImg").onchange = () => run("cfg", { patch: { imageMode: $("sImg").value } });
$("sSess").onchange = () => run("cfg", { patch: { sessionHours: +$("sSess").value } });
// v2.9.2: MỘT cơ chế xác nhận 2 lần cho mọi thao tác nguy hiểm (hộp confirm() của Chrome không hiện trong side panel).
// Lần 1: nút (nếu đang thấy) hoặc thanh đỏ #cfBar hiện cảnh báo. Lần 2 cùng thao tác trong 5 giây (bấm lại, phím, Ctrl K, vòng lệnh hoặc nút Xác nhận) mới chạy.
// Hết 5 giây tự hủy. Đang chạy thì mọi lần bấm thêm bị bỏ qua (không tạo 2 tác vụ). Lỗi thì nút trở lại bình thường.
const CF_MS = 5000;
const CF = { key: "", fn: null, btn: null, t: 0, busy: false };
function cfReset() {
  clearTimeout(CF.t);
  if (CF.btn && CF.btn._html != null) { CF.btn.innerHTML = CF.btn._html; CF.btn._html = null; CF.btn.classList.remove("arm"); }
  CF.key = ""; CF.fn = null; CF.btn = null; $("cfBar").hidden = true;
}
async function confirm2(key, btn, ask, fn) {
  if (CF.busy) return false;
  if (CF.key === key && CF.fn) {
    const go = CF.fn, b = CF.btn || btn; cfReset();
    CF.busy = true; if (b) b.disabled = true;
    try { await go(); return true; } catch (e) { toast(e.message); return false; }
    finally { CF.busy = false; if (b) b.disabled = false; try { render(); } catch (_) {} }
  }
  cfReset(); CF.key = key; CF.fn = fn;
  if (btn && btn.offsetParent !== null) { CF.btn = btn; btn._html = btn.innerHTML; btn.classList.add("arm"); btn.textContent = ask + " · bấm lần nữa để xác nhận"; }
  else { $("cfTxt").textContent = ask; $("cfBar").hidden = false; }
  CF.t = setTimeout(cfReset, CF_MS);
  return false;
}
$("cfOk").onclick = () => { if (CF.key) confirm2(CF.key, null, "", CF.fn); };
$("cfNo").onclick = cfReset;
// Tạo lại câu: mọi đường (nút ẩn bRegen ← Ctrl K / vòng lệnh, nút trong ngăn chọn bản, phím R) đều qua đây.
function askRegen(n, btn) {
  const items = (live && live.items) || [];
  const k = n != null ? items.findIndex((x) => x.n === n) : (live ? live.i : -1);
  const it = items[k]; if (!it) { notice("Chưa có câu nào để tạo lại."); return; }
  return confirm2("regen:" + it.n, btn, "Tạo lại câu " + it.n + "? Bản cũ vẫn giữ trong kho", async () => {
    if (!live || live.i !== k) await send("select", { k });
    await send("regen");
    if (pk && pk.n === it.n) pkClose();
  });
}
$("bNewSess").onclick = () => confirm2("newsession", $("bNewSess"), "Xoá danh sách câu (clip đã tải giữ nguyên)?", () => send("newsession"));
$("tEpisode").onchange = () => run("cfg", { patch: { episode: $("tEpisode").value } });
$("sAdopt").onchange = () => run("cfg", { patch: { adopt: $("sAdopt").value !== "off" } });
$("bResetAll").onclick = () => confirm2("resetall", $("bResetAll"), "Đặt lại mọi câu (file giữ nguyên)?", () => send("resetall"));
$("sChain").onchange = () => run("cfg", { patch: { chain: $("sChain").value } });
$("sDur").onchange = () => run("cfg", { patch: { durMode: $("sDur").value } });
$("sOri").onchange = () => run("cfg", { patch: { orient: $("sOri").value } });
$("sRes").onchange = () => run("cfg", { patch: { res: $("sRes").value } });
$("nTakes").onchange = () => run("cfg", { patch: { takes: Math.max(1, Math.min(5, +$("nTakes").value || 5)) } });
$("nMax").onchange = () => run("cfg", { patch: { concurrency: Math.max(1, Math.min(5, +$("nMax").value || 5)) } });
$("nTo").onchange = () => run("cfg", { patch: { timeoutSec: Math.max(30, +$("nTo").value || 300) } });
$("nGap").onchange = () => run("cfg", { patch: { gapMs: Math.max(0, (+$("nGap").value || 0) * 1000) } });
$("tFolder").value = "PodcastVideo"; run("cfg", { patch: { folder: "PodcastVideo" } });
try { $("appVer").textContent = "v" + chrome.runtime.getManifest().version; } catch (_) {}
// v2.4.0: tiêu đề dự án Google Vids
$("tProjTitle").onchange = () => run("cfg", { patch: { projTitle: $("tProjTitle").value.replace(/\s+/g, " ").trim() } });
$("cAutoSave").onchange = () => run("cfg", { patch: { autoSaveSingle: $("cAutoSave").checked } });
$("cAutoTitle").onchange = () => run("cfg", { patch: { autoTitle: $("cAutoTitle").checked } });
$("bTitle").onclick = async () => {
  const t = $("tProjTitle").value.replace(/\s+/g, " ").trim();
  if (!t) { toast("Nhập tiêu đề trước, hoặc nạp prompts.json có sẵn tiêu đề."); $("tProjTitle").focus(); return; }
  $("bTitle").disabled = true;
  try { await send("cfg", { patch: { projTitle: t } }); const r = await send("title", { title: t }); toast(r && r.ok ? "Đã đặt tiêu đề dự án." : "Đã gõ tiêu đề, hãy kiểm tra góc trên trái trang Vids."); }
  catch (e) { toast(e.message); }
  finally { $("bTitle").disabled = !connected; }
};

async function diag(cmd) {
  try {
    const r = await send(cmd);
    $("diagOut").value = r.text;
    try { await navigator.clipboard.writeText(r.text); } catch (_) { $("diagOut").select(); }
  } catch (e) { toast(e.message); }
}
$("bDiag").onclick = () => diag("diag");
$("bDur").onclick = () => diag("diagdur");
$("bTest").onclick = () => { $("diagOut").value = "Đang tự kiểm tra, vui lòng chờ ~20 giây (đừng bấm gì trên trang Vids)..."; diag("selftest"); };

// ------------------------------------------------------------------ v2.0: khung rà soát JSON
function renderReview(rv, running) {
  const box = $("reviewBox");
  if (!rv) { box.hidden = true; return; }
  const sig = JSON.stringify([rv.ts, rv.ok, live.reviewAck, running]);
  if (box.dataset.sig === sig) return; box.dataset.sig = sig; box.hidden = false;
  const inf = rv.info || {}, cast = inf.cast || {};
  const st = !rv.ok ? "bad" : rv.warnings.length && !live.reviewAck ? "wn" : "ok";
  box.className = "card review " + st;
  const li = (x, c) => `<li class="${c}">${x.n != null ? "Câu " + esc(x.n) + ": " : ""}${esc(x.m)}${x.fix ? '<span class="fx">tự sửa được</span>' : ""}</li>`;
  box.innerHTML = `<h4>${st === "bad" ? "✖ prompts.json còn " + rv.errors.length + " lỗi: chưa thể tạo video" : st === "wn" ? "⚠ prompts.json hợp lệ, có " + rv.warnings.length + " cảnh báo cần xem" : "✔ prompts.json đã qua rà soát" + (rv.warnings.length ? " (đã xác nhận " + rv.warnings.length + " cảnh báo)" : "")}</h4>` +
    `<div class="sum">${inf.count || 0} câu · ~${inf.totalSec || 0}s · ${inf.evidence || 0} cảnh dẫn chứng${Object.keys(cast).length ? " · " + Object.keys(cast).map((k) => k + " = " + (cast[k] === "F" ? "nữ" : "nam")).join(", ") : ""}</div>` +
    (rv.errors.length ? `<ul>${rv.errors.map((x) => li(x, "e")).join("")}</ul>` : "") +
    (rv.warnings.length ? `<details${st === "wn" ? " open" : ""}><summary class="small">${rv.warnings.length} cảnh báo</summary><ul>${rv.warnings.map((x) => li(x, "w")).join("")}</ul></details>` : "") +
    `<div class="btnrow">` + (rv.fixable ? `<button id="bFix" class="btn sm"${running ? " disabled" : ""}>Tự sửa lỗi an toàn (${rv.fixable})</button>` : "") +
    (rv.ok && rv.warnings.length && !live.reviewAck ? `<button id="bAck" class="btn sm"${running ? " disabled" : ""}>Đã xem cảnh báo, cho phép tạo</button>` : "") + `</div>`;
}

// ------------------------------------------------------------------ v2.0: xem / so sánh / chọn phiên bản (đọc thẳng kho IndexedDB)
let verN = null, verUrls = [];
function closeVers() { verUrls.forEach((u) => URL.revokeObjectURL(u)); verUrls = []; $("verModal").hidden = true; $("verGrid").innerHTML = ""; verN = null; }
$("verClose").onclick = closeVers;
$("verModal").onclick = (e) => { if (e.target === $("verModal")) closeVers(); };
document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !$("verModal").hidden) closeVers(); });
$("verAll").onchange = () => { if (verN != null) openVers(verN); };
async function openVers(n) {
  const it = live && live.items.find((x) => x.n === n); if (!it) return;
  verUrls.forEach((u) => URL.revokeObjectURL(u)); verUrls = [];
  verN = n; $("verModal").hidden = false;
  $("verTitle").textContent = "Câu " + n + " · " + (it.versions || []).length + " phiên bản" + (it.pickedVid ? "" : " · chưa có bản nào được dùng");
  let rows = [];
  try { rows = await PSVault.list(live.proj, n); } catch (e) { toast("Không đọc được kho: " + e.message); }
  const byId = {}; rows.forEach((r) => { byId[r.id] = r; });
  const vers = (it.versions || []).slice().sort((a, b) => b.ts - a.ts);
  $("verHist").innerHTML = `<table><tr><th>#</th><th>Lúc</th><th>Chiến lược</th><th>Cỡ cảnh</th><th>Điểm</th><th>Xếp loại</th><th>Mã lỗi</th></tr>` +
    vers.map((v) => `<tr><td>${v.a}${it.pickedVid === v.id ? " ✔" : ""}</td><td>${new Date(v.ts).toLocaleTimeString("vi-VN")}</td><td>${esc(PL.STRAT_TEXT[v.st] || v.st || "")}</td><td>${esc(v.slot || v.shot || "")}</td>` +
      `<td>${v.s == null ? "–" : v.s}</td><td>${esc(PL.GRADE_TEXT[v.g] || v.g || "")}</td><td>${esc((v.c || []).join(", "))}</td></tr>`).join("") + `</table>`;
  const cset = it.cands && it.cands.length && !it.pickedVid ? it.cands : null;
  const list = $("verAll").checked ? vers : cset ? vers.filter((v) => cset.includes(v.id)).sort((a, b) => (b.s || 0) - (a.s || 0)) : vers.slice(0, 5);
  const gcls = (g) => (g === "pass" || g === "manual" ? "pass" : g === "cond" ? "cond" : g === "qc" ? "run" : "below");
  $("verGrid").innerHTML = list.map((v) => {
    const m = byId[v.id] || {}, sel = it.pickedVid === v.id;
    const iss = (m.issues || []).map((x) => `<li class="${x.l}">${x.l === "fail" ? "✖" : "⚠"} ${esc(x.m)}</li>`).join("");
    const chk = (m.checks || []).map((c) => `<li class="${c.ok === false ? "fail" : ""}">${c.ok === true ? "✔" : c.ok === false ? "✖" : "?"} ${esc(c.k)}${c.d ? " · " + esc(c.d) : ""}</li>`).join("");
    return `<div class="vcard${sel ? " sel" : ""}">` +
      (v.saved ? `<video controls preload="metadata" playsinline data-vid="${esc(v.id)}"></video>` : `<div class="nov">Bản này không lưu được dữ liệu video (chỉ còn thông tin).</div>`) +
      `<div class="vh"><b>#${v.a}</b><span class="gt ${gcls(v.g)}">${esc(PL.GRADE_TEXT[v.g] || v.g)}</span>${v.s != null ? `<b>${v.s}/100</b>` : ""}` +
      (v.c || []).map((c) => `<span class="code" title="${esc(PL.LABEL[c] || c)}">${esc(c)}</span>`).join("") + `</div>` +
      `<div class="mut small">${new Date(v.ts).toLocaleString("vi-VN")} · ${esc(PL.STRAT_TEXT[v.st] || v.st || "")} · ${esc(v.slot || v.shot || "–")}${m.sec ? " · " + m.sec + "s" : ""}${m.size ? " · " + Math.round(m.size / 1024) + " KB" : ""}</div>` +
      (iss ? `<ul class="vi">${iss}</ul>` : v.g !== "qc" && v.g !== "unverified" ? `<div class="small" style="color:var(--ok)">Không phát hiện lỗi.</div>` : "") +
      (chk ? `<details><summary>Đối chiếu prompt ↔ clip</summary><ul class="vi">${chk}</ul></details>` : "") +
      `<details><summary>Prompt đã gửi (lịch sử prompt)</summary><pre>${esc(m.prompt || "(không có)")}</pre>${m.hint ? `<div class="mut small">Yêu cầu bổ sung lần này:</div><pre>${esc(m.hint)}</pre>` : ""}</details>` +
      `<div class="btnrow">${v.saved ? `<button class="btn sm" data-full="${esc(v.id)}" title="${FULL_T}">⛶ Xem lớn</button>` : ""}<button class="btn sm" data-pick="${esc(v.id)}"${!v.saved || sel ? " disabled" : ""}>${sel ? "✔ Đang dùng bản này" : "Chọn bản này"}</button></div></div>`;
  }).join("") || '<div class="empty">Chưa có phiên bản nào.</div>';
  for (const el of $("verGrid").querySelectorAll("video[data-vid]")) {
    try { const b = await PSVault.blob(el.dataset.vid); if (b) { const u = URL.createObjectURL(b); verUrls.push(u); el.src = u; } else el.outerHTML = '<div class="nov">Không còn dữ liệu trong kho.</div>'; } catch (_) {}
  }
}
$("verGrid").onclick = async (e) => {
  const fb = e.target.closest("[data-full]"); if (fb) { window.open(chrome.runtime.getURL("viewer.html?id=" + encodeURIComponent(fb.dataset.full)), "_blank"); return; }
  const b = e.target.closest("[data-pick]"); if (!b || verN == null) return;
  const n = verN; b.disabled = true; b.textContent = "Đang ghi ra thư mục…";
  try { await send("pick", { n, vid: b.dataset.pick }); setTimeout(() => openVers(n), 400); } catch (er) { toast(er.message); b.disabled = false; b.textContent = "Chọn bản này"; }
};

// ------------------------------------------------------------------ v2.0: kho lưu trữ tạm
async function vaultInfo() {
  try {
    const u = await PSVault.usage(), mine = live && live.proj ? (await PSVault.list(live.proj)).length : 0;
    $("vaultInfo").textContent = u.count + " phiên bản · " + (u.bytes / 1048576).toFixed(1) + " MB" + (live && live.proj ? " · dự án hiện tại: " + mine + " bản" : "") + (u.quota ? " · dung lượng trống của trình duyệt ~" + (u.quota / 1073741824).toFixed(0) + " GB" : "");
  } catch (e) { $("vaultInfo").textContent = "Không đọc được kho: " + e.message; }
}
$("bVaultRefresh").onclick = vaultInfo;
$("bVaultClear").onclick = async () => {
  let n = ""; if (CF.key !== "vaultclear") { try { n = (await PSVault.usage()).count + " bản"; } catch (_) {} }
  confirm2("vaultclear", $("bVaultClear"), "Xóa " + (n || "mọi bản") + " của mọi dự án, không hoàn tác được?", async () => { await PSVault.clearAll(); vaultInfo(); });
};
document.querySelector('[data-t="set"]').addEventListener("click", vaultInfo);
try { navigator.storage && navigator.storage.persist && navigator.storage.persist(); } catch (_) {}

// ------------------------------------------------------------------ khởi động
(async () => {
  const d = await chrome.storage.local.get(["ps_live", "ps_img", "ps_imgs"]);
  live = d.ps_live || null;
  imgs = d.ps_imgs || (d.ps_img ? { wide: { url: d.ps_img.url, name: d.ps_img.name } } : {});    // bản cũ: 1 ảnh = Toàn cảnh
  renderSlots(); render(); ping();
})();
chrome.storage.onChanged.addListener((ch) => {
  if (ch.ps_live) { live = ch.ps_live.newValue; render(); renderRv(); }
  if (ch.ps_imgs) { imgs = ch.ps_imgs.newValue || {}; renderSlots(); }
});
chrome.tabs.onActivated.addListener(ping);
chrome.tabs.onUpdated.addListener((_id, info) => { if (info.status === "complete") ping(); });
setInterval(ping, 3000);

// ================================================================== v2.7.0: ★ Chọn (ngăn vuốt chọn bản) + bảng lệnh
// thông báo nhẹ (không mở Nhật ký, không tính là lỗi)
let _snT = 0;
function notice(m) {
  let el = document.getElementById("snack");
  if (!el) { el = document.createElement("div"); el.id = "snack"; el.className = "snack"; el.setAttribute("role", "status"); document.body.appendChild(el); }
  el.textContent = m; el.classList.add("on"); clearTimeout(_snT); _snT = setTimeout(() => el.classList.remove("on"), 2600);
}
const reviewItems = () => ((live && live.items) || []).filter((x) => x.status === "review");
function pickBadge() {
  const n = reviewItems().length, b = $("pickBadge");
  b.hidden = !n; b.textContent = n; $("bPickQ").classList.toggle("has", !!n);
}
let pk = null;   // { n, cards: [version], idx, urls: [] }
function pkCards(it) {
  const vers = (it.versions || []).filter((v) => v.saved);
  const c = it.cands && it.cands.length && !it.pickedVid ? vers.filter((v) => it.cands.includes(v.id)) : vers.slice().sort((a, b) => b.ts - a.ts).slice(0, 5);
  return c.sort((a, b) => (b.s || 0) - (a.s || 0));
}
function pkClose() { if (!pk) return; pk.urls.forEach((u) => URL.revokeObjectURL(u)); pk = null; $("pickSheet").hidden = true; $("pkDeck").innerHTML = ""; }
async function openPick(n) {
  const items = (live && live.items) || [];
  const it = n != null ? items.find((x) => x.n === n) : reviewItems()[0] || items[live ? live.i : 0];
  if (!it) { notice("Chưa có câu nào để chọn bản."); return; }
  const cards = pkCards(it);
  if (!cards.length) { notice("Câu " + it.n + " chưa có bản nào trong kho."); return; }
  if (pk) pk.urls.forEach((u) => URL.revokeObjectURL(u));
  pk = { n: it.n, cards, idx: 0, urls: [] };
  $("pickSheet").hidden = false;
  $("pkQ").textContent = "“" + it.text + "”";
  await pkPaint();
}
// v2.8.0: lưới các bản phát cùng lúc (tắt tiếng); rê chuột / phím số để nghe; "Dùng" để chọn
const FULL_T = "Mở clip trong tab riêng để xem toàn màn hình";   // v2.9.1: một tên, một mô tả cho mọi nút xem lớn
async function pkPaint() {
  if (!pk) return;
  const it = live.items.find((x) => x.n === pk.n);
  $("pkHead").textContent = "CÂU " + String(pk.n).padStart(2, "0") + " · " + (it && it.kind === "EVIDENCE" ? "B-ROLL" : (it && it.speaker) || "") + " · " + pk.cards.length + " BẢN";
  $("pkDeck").innerHTML = pk.cards.map((v, k) => `<div class="tv${k === 0 ? " big" : ""}" data-k="${k}"><video muted autoplay loop playsinline preload="auto"></video>` +
    `<span class="tl">${k + 1}${it && it.pickedVid === v.id ? " · đang dùng" : ""}</span><span class="snd">🔇</span>` +
    `<div class="tu"><span>${v.s != null ? v.s + "/100" : "Bản " + (v.a || k + 1)}${v.slot || v.shot ? " · " + esc(v.slot || v.shot) : ""}</span><span class="tb"><button class="full" type="button" data-full="${esc(v.id)}" title="${FULL_T}" aria-label="Xem lớn">⛶<i> Xem lớn</i></button><button class="use" type="button" data-use="${k}">✓ Dùng</button></span></div></div>`).join("");
  pk.focus = -1;
  const vids = [...$("pkDeck").querySelectorAll("video")];
  await Promise.all(pk.cards.map(async (v, k) => {
    try { const b = await PSVault.blob(v.id); if (b && pk) { const u = URL.createObjectURL(b); pk.urls.push(u); vids[k].src = u; } } catch (_) {}
  }));
  pkHear(0);
}
function pkHear(k) {
  if (!pk || k === pk.focus) return; pk.focus = k;
  $("pkDeck").querySelectorAll(".tv").forEach((el, i) => {
    const v = el.querySelector("video"), on = i === k;
    v.muted = !on; el.classList.toggle("on", on); el.querySelector(".snd").textContent = on ? "🔊" : "🔇";
    if (on) { try { v.currentTime = 0; v.play(); } catch (_) {} }
  });
}
async function pkUse(k) {
  if (!pk) return; const v = pk.cards[k], n = pk.n; if (!v) return;
  const btns = $("pkDeck").querySelectorAll(".use"); btns.forEach((b) => (b.disabled = true));
  try { await send("pick", { n, vid: v.id }); notice("Đã dùng bản " + (k + 1) + " cho câu " + n + "."); }
  catch (e) { toast(e.message); btns.forEach((b) => (b.disabled = false)); return; }
  setTimeout(() => pkNext(n), 500);
}
function pkNext(after) {
  const n = after != null ? after : pk && pk.n;
  const nx = reviewItems().find((x) => x.n !== n);
  if (nx) openPick(nx.n); else { pkClose(); notice("Không còn câu nào chờ chọn bản."); }
}
$("pkDeck").addEventListener("mouseover", (e) => { const t = e.target.closest(".tv"); if (t) pkHear(+t.dataset.k); });
$("pkDeck").addEventListener("click", (e) => { const f = e.target.closest("[data-full]"); if (f) { window.open(chrome.runtime.getURL("viewer.html?id=" + encodeURIComponent(f.dataset.full)), "_blank"); return; } const u = e.target.closest("[data-use]"); if (u) { pkUse(+u.dataset.use); return; } const t = e.target.closest(".tv"); if (t) pkHear(+t.dataset.k); });
function pkRegen() { if (pk) askRegen(pk.n, $("pkRegen")); }
// v2.9.4: ★ Chờ chọn là trang duyệt riêng: chỉ các câu đang chờ chọn bản, mỗi câu một khối có các Bản 1..N,
// xem trước có tiếng, nút "Dùng phiên bản này". Không có nạp JSON, tổng quan hay trạng thái tạo ở đây.
const RV = { sel: new Map(), url: new Map(), sig: "", busy: new Set() };
const rvOpen = () => $("pane-rv").classList.contains("on");
function rvVers(it) {   // các bản đang chờ chọn còn trong kho, theo thứ tự tạo → Bản 1, Bản 2, ...
  const ids = new Set(it.cands || []);
  return savedVers(it).filter((v) => ids.has(v.id));
}
function rvItems() { return reviewItems().filter((it) => rvVers(it).length); }
function rvClear() { RV.url.forEach((u) => URL.revokeObjectURL(u)); RV.url.clear(); RV.sig = ""; $("rvBody").innerHTML = ""; }
function renderRv(force) {
  if (!rvOpen()) return;
  const its = rvItems();
  $("rvCount").textContent = its.length ? its.length + " câu đang chờ" : "";
  const sig = JSON.stringify(its.map((it) => [it.n, rvVers(it).map((v) => v.id)]));
  if (!force && sig === RV.sig) return;
  RV.sig = sig;
  if (!its.length) { $("rvBody").innerHTML = '<div class="empty">Không có câu nào đang chờ chọn bản.<br><span class="small">Câu tạo xong sẽ hiện ở đây. Câu chưa tạo hoặc đã chọn xong nằm ở mục Tất cả.</span></div>'; return; }
  $("rvBody").innerHTML = its.map((it) => {
    const vs = rvVers(it); let k = RV.sel.get(it.n); if (!(k >= 0 && k < vs.length)) { k = 0; RV.sel.set(it.n, 0); }
    return `<section class="rvi" data-n="${it.n}"><div class="rvh"><span class="rvn">Câu ${String(it.n).padStart(2, "0")}</span><span class="rvs">${it.kind === "EVIDENCE" ? "B-roll" : esc(it.speaker || "")}${it.seconds ? " · " + it.seconds + "s" : ""}</span></div>` +
      `<div class="rvt">${esc(it.text)}</div>` +
      `<div class="rvp"><video controls playsinline preload="metadata"></video></div>` +
      `<div class="rvv" role="tablist">${vs.map((v, j) => `<button type="button" class="rvb${j === k ? " on" : ""}" data-j="${j}" role="tab" aria-selected="${j === k}" style="${THUMB.get(v.id) ? "background-image:url(" + THUMB.get(v.id) + ")" : ""}" data-tid="${esc(v.id)}"><span>Bản ${j + 1}${v.s != null ? " · " + v.s : ""}</span></button>`).join("")}</div>` +
      `<div class="rva"><button type="button" class="btn go rvuse"><span>✓ Dùng phiên bản này (Bản <b>${k + 1}</b>)</span></button><button type="button" class="btn sm rvfull" title="${FULL_T}">⛶ Xem lớn</button></div></section>`;
  }).join("");
  its.forEach((it) => rvLoad(it.n));
  rvThumbs();
}
async function rvLoad(n) {   // nạp bản đang chọn của câu n vào trình phát (có tiếng, người dùng tự bấm phát)
  const it = rvItems().find((x) => x.n === n), el = $("rvBody").querySelector(`.rvi[data-n="${n}"]`); if (!it || !el) return;
  const v = rvVers(it)[RV.sel.get(n) || 0]; if (!v) return;
  const vid = el.querySelector("video"), was = !vid.paused;
  try {
    const b = await PSVault.blob(v.id); if (!b) return;
    if (RV.url.has(n)) URL.revokeObjectURL(RV.url.get(n));
    const u = URL.createObjectURL(b); RV.url.set(n, u); vid.src = u; vid.dataset.vid = v.id;
    if (was) vid.play().catch(() => {});
  } catch (_) {}
}
function rvThumbs() {
  for (const b of $("rvBody").querySelectorAll("[data-tid]")) {
    const id = b.dataset.tid; if (THUMB.get(id)) { b.style.backgroundImage = "url(" + THUMB.get(id) + ")"; continue; }
    if (THUMB.has(id) || thumbBusy.has(id) || thumbBusy.size >= 2) continue;
    thumbBusy.add(id);
    makeThumb(id).then((d) => d, () => "").then((d) => { THUMB.set(id, d); thumbBusy.delete(id); rvThumbs(); });
  }
}
$("rvBody").addEventListener("click", async (e) => {
  const sec = e.target.closest(".rvi"); if (!sec) return; const n = +sec.dataset.n;
  const it = rvItems().find((x) => x.n === n); if (!it) return; const vs = rvVers(it);
  const tb = e.target.closest(".rvb");
  if (tb) {
    const j = +tb.dataset.j; RV.sel.set(n, j);
    sec.querySelectorAll(".rvb").forEach((b, i) => { b.classList.toggle("on", i === j); b.setAttribute("aria-selected", i === j); });
    sec.querySelector(".rvuse b").textContent = j + 1;
    rvLoad(n); return;
  }
  const v = vs[RV.sel.get(n) || 0]; if (!v) return;
  if (e.target.closest(".rvfull")) { window.open(chrome.runtime.getURL("viewer.html?id=" + encodeURIComponent(v.id)), "_blank"); return; }
  const ub = e.target.closest(".rvuse");
  if (ub) {
    if (RV.busy.has(n)) return; RV.busy.add(n); ub.disabled = true;
    try { await send("pick", { n, vid: v.id }); notice("Đã dùng Bản " + ((RV.sel.get(n) || 0) + 1) + " cho câu " + n + "."); }
    catch (err) { toast(err.message); ub.disabled = false; }
    finally { RV.busy.delete(n); }
  }
});
$("rvBody").addEventListener("play", (e) => {   // chỉ một video phát tiếng tại một thời điểm
  $("rvBody").querySelectorAll("video").forEach((v) => { if (v !== e.target && !v.paused) v.pause(); });
}, true);
$("bPickQ").onclick = () => {
  if (rvOpen()) { openPane("run"); return; }
  if (flt === "rv") { flt = "all"; try { localStorage.setItem("ps_flt", flt); } catch (_) {} }
  openPane("rv"); renderRv(true);
};
$("pkClose").onclick = pkClose; $("pkBg").onclick = pkClose;
$("pkRegen").onclick = pkRegen; $("pkHist").onclick = () => { const n = pk && pk.n; pkClose(); if (n != null) openVers(n); }; $("pkNext").onclick = () => pkNext();
// bấm ô đang "chờ chọn" trong lưới/danh sách thì mở ngăn chọn bản
$("list").addEventListener("click", (e) => {
  if (e.target.closest(".shotsel,[data-vers]")) return;
  const r = e.target.closest(".row"); if (!r || !live) return;
  const it = live.items[+r.dataset.k]; if (it && it.status === "review") openPick(it.n);
});

// ---- bảng lệnh (Ctrl K hoặc phím /)
const CMDS = [
  ["▶", "Bắt đầu tạo", "bGo"], ["■", "Dừng", "bStop"], ["↻", "Tiếp tục / Thử lại câu đang chọn", "bRetry"], ["⏭", "Bỏ qua câu đang chọn", "bSkip"],
  ["★", "Trang các câu chờ chọn bản", null, () => $("bPickQ").click()], ["🎞", "Chọn bản cho câu đang chọn", "bVers"],
  ["↻", "Tạo lại câu đang chọn", "bRegen"], ["⚡", "Thử 1 câu", "bOne"], ["🛡", "Đối chiếu clip có sẵn với kịch bản", "bAudit"],
  ["⬇", "Lấy clip đang hiện", "bGrab"], ["✔", "Kiểm tra clip", "bCheck"], ["↺", "Làm lại câu dưới ngưỡng", "bRedo"],
  ["📁", "Ghi danh sách cho hậu kỳ", "bFinal"], ["🏷", "Đặt tiêu đề dự án Vids", "bTitle"], ["📄", "Nạp prompts.json", null, () => $("fJson").click()],
  ["◐", "Bật / tắt chạy nền", "bBg"], ["▦", "Xem dạng lưới ảnh", null, () => document.querySelector('.vtog [data-view="grid"]').click()],
  ["☰", "Xem dạng danh sách", null, () => document.querySelector('.vtog [data-view="list"]').click()],
  ["⚙", "Mở cài đặt", null, () => document.querySelector('.rail [data-t="set"]').click()], [">_", "Mở nhật ký", null, () => document.querySelector('.rail [data-t="log"]').click()],
  ["☀", "Đổi giao diện sáng / tối", "themeBtn"],
];
const fold = (t) => t.normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/đ/g, "d").toLowerCase();
let palSel = 0, palRows = [];
function palRender() {
  const q = fold($("palIn").value.trim()), items = (live && live.items) || [];
  palRows = [];
  const num = q.match(/^\d+$/) && items.find((x) => String(x.n) === q);
  if (num) palRows.push({ ic: "#", t: "Đi tới câu " + num.n + ": " + num.text, go: () => { const k = items.indexOf(num); run("select", { k }); if (num.status === "review") openPick(num.n); } });
  for (const [ic, t, id, fn] of CMDS) {
    if (q && !num && !fold(t).includes(q)) continue;
    const b = id && $(id), dis = !!(b && b.disabled);
    palRows.push({ ic, t, dis, go: fn || (() => b && b.click()) });
  }
  if (!num && /^\d+$/.test(q)) palRows.unshift({ ic: "#", t: "Không có câu số " + q, dis: true, go: () => {} });
  palSel = Math.max(0, Math.min(palSel, palRows.length - 1));
  if (palRows[palSel] && palRows[palSel].dis) { const f = palRows.findIndex((r) => !r.dis); if (f >= 0) palSel = f; }
  $("palList").innerHTML = palRows.map((r, k) => `<div class="po${k === palSel ? " on" : ""}${r.dis ? " dis" : ""}" data-pi="${k}" role="option"><i>${r.ic}</i><span>${esc(r.t)}</span></div>`).join("") || '<div class="po dis"><span>Không có lệnh nào khớp.</span></div>';
}
function palOpen() { $("palette").hidden = false; $("palIn").value = ""; palSel = 0; palRender(); $("palIn").focus(); }
function palClose() { $("palette").hidden = true; }
function palRun(k) { const r = palRows[k]; if (!r || r.dis) return; palClose(); r.go(); }
if ($("cmdBar")) $("cmdBar").onclick = palOpen;
$("palIn").oninput = () => { palSel = 0; palRender(); };
$("palList").onclick = (e) => { const o = e.target.closest("[data-pi]"); if (o) palRun(+o.dataset.pi); };
$("palette").onclick = (e) => { if (e.target === $("palette")) palClose(); };
$("palIn").onkeydown = (e) => {
  if (e.key === "ArrowDown" || e.key === "ArrowUp") { e.preventDefault(); const d = e.key === "ArrowDown" ? 1 : -1; let k = palSel; for (let i = 0; i < palRows.length; i++) { k = (k + d + palRows.length) % palRows.length; if (!palRows[k].dis) break; } palSel = k; palRender(); }
  else if (e.key === "Enter") { e.preventDefault(); palRun(palSel); }
  else if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); palClose(); }
};
document.addEventListener("keydown", (e) => {
  const typing = /^(INPUT|TEXTAREA|SELECT)$/.test((document.activeElement || {}).tagName || "");
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") { e.preventDefault(); $("palette").hidden ? palOpen() : palClose(); return; }
  if (!$("palette").hidden) return;
  if (pk && !$("pickSheet").hidden && !typing) {
    if (/^[1-9]$/.test(e.key) && +e.key <= pk.cards.length) { e.preventDefault(); pkHear(+e.key - 1); }
    else if (e.key === "Enter") { e.preventDefault(); pkUse(Math.max(0, pk.focus)); }
    else if (e.key === "ArrowRight" || e.key === "ArrowLeft") { e.preventDefault(); const d = e.key === "ArrowRight" ? 1 : -1; pkHear((Math.max(0, pk.focus) + d + pk.cards.length) % pk.cards.length); }
    else if (e.key.toLowerCase() === "r") { e.preventDefault(); pkRegen(); }
    else if (e.key.toLowerCase() === "n") { e.preventDefault(); pkNext(); }
    else if (e.key === "Escape") { e.preventDefault(); pkClose(); }
    return;
  }
  if (e.key === "/" && !typing) { e.preventDefault(); palOpen(); }
});

// ================================================================== v2.8.0: vòng lệnh (chuột phải hoặc giữ Space)
const WHEEL = [   // v2.9.0: chỉ các lệnh KHÔNG có nút trên màn hình (Bắt đầu/Dừng/Tiếp tục/Bỏ qua nằm ở thanh dưới)
  ["★", "Chọn bản", null, () => { const it = live && (reviewItems()[0] || live.items[live.i]); if (it && (it.versions || []).some((v) => v.saved)) openPick(it.n); else $("bPickQ").click(); }],
  ["↻", "Tạo lại câu", "bRegen"], ["⚡", "Thử 1 câu", "bOne"], ["⬇", "Lấy clip đang hiện", "bGrab"],
  ["🏷", "Đặt tiêu đề", "bTitle"], ["🔍", "Tìm lệnh", null, () => palOpen()],
]
const WR = 120;   // bán kính vòng (px)
let wh = null, mouseXY = [innerWidth / 2, innerHeight / 2];
const wDis = (k) => { const id = WHEEL[k][2]; return !!(id && $(id) && $(id).disabled); };
function wheelOpen(x, y, how) {
  if (!Number.isFinite(x) || !Number.isFinite(y)) [x, y] = mouseXY;
  x = Math.max(WR + 4, Math.min(innerWidth - WR - 4, x)); y = Math.max(WR + 4, Math.min(innerHeight - WR - 4, y));
  const w = $("wheel"); w.style.left = x - WR + "px"; w.style.top = y - WR + "px";
  $("wSegs").innerHTML = WHEEL.map(([ic, t], k) => {
    const a = (k * 360 / WHEEL.length - 90) * Math.PI / 180;
    return `<div class="wseg${wDis(k) ? " dis" : ""}" data-w="${k}" style="left:${WR + Math.cos(a) * 84}px;top:${WR + Math.sin(a) * 84}px"><i>${ic}</i><span>${t}</span></div>`;
  }).join("");
  wh = { x, y, sel: -1, how, t: Date.now() };
  $("wLabel").textContent = "Vòng lệnh"; $("wHint").textContent = how === "key" ? "rê chuột · thả Space để chạy" : "rê theo hướng · bấm để chạy";
  w.hidden = false;
}
function wheelAim(px, py) {
  if (!wh) return;
  const dx = px - wh.x, dy = py - wh.y, d = Math.hypot(dx, dy);
  let sel = -1;
  if (d > 26) { let ang = Math.atan2(dy, dx) * 180 / Math.PI + 90; ang = (ang + 360) % 360; const st = 360 / WHEEL.length; sel = Math.round(ang / st) % WHEEL.length; }
  if (sel === wh.sel) return; wh.sel = sel;
  $("wSegs").querySelectorAll(".wseg").forEach((el, k) => el.classList.toggle("on", k === sel));
  $("wLabel").textContent = sel < 0 ? "Vòng lệnh" : WHEEL[sel][1];
  $("wHint").textContent = sel < 0 ? $("wHint").textContent : wDis(sel) ? "đang khoá" : wh.how === "key" ? "thả Space để chạy" : "bấm hoặc thả để chạy";
}
function wheelClose() { wh = null; $("wheel").hidden = true; }
function wheelRun() {
  if (!wh) return; const k = wh.sel; wheelClose();
  if (k < 0 || wDis(k)) return;
  const [, , id, fn] = WHEEL[k]; if (fn) fn(); else if ($(id)) $(id).click();
}
const typingNow = () => /^(INPUT|TEXTAREA|SELECT)$/.test((document.activeElement || {}).tagName || "");
document.addEventListener("contextmenu", (e) => {
  if (e.target.closest("input,textarea,select,[contenteditable]") || !$("palette").hidden) return;   // giữ menu chuột phải mặc định khi đang gõ chữ
  e.preventDefault(); wheelOpen(e.clientX, e.clientY, "mouse");
});
document.addEventListener("mousemove", (e) => { mouseXY = [e.clientX, e.clientY]; if (wh) wheelAim(e.clientX, e.clientY); }, { passive: true });
document.addEventListener("mouseup", (e) => { if (wh && wh.how === "mouse" && e.button === 2 && wh.sel >= 0 && Date.now() - wh.t > 150) wheelRun(); });
document.addEventListener("mousedown", (e) => {
  if (!wh) return;
  if (e.target.closest("#wheel") || e.button === 0) { e.preventDefault(); wheelAim(e.clientX, e.clientY); if (wh.sel >= 0) wheelRun(); else wheelClose(); }
}, true);
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape" && wh) { e.preventDefault(); e.stopImmediatePropagation(); wheelClose(); return; }
  if (e.code !== "Space" || typingNow() || !$("palette").hidden || (pk && !$("pickSheet").hidden)) return;
  e.preventDefault();
  if (!e.repeat && !wh) wheelOpen(mouseXY[0], mouseXY[1], "key");
}, true);
document.addEventListener("keyup", (e) => {
  if (e.code !== "Space" || !wh || wh.how !== "key") return;
  e.preventDefault(); if (wh.sel >= 0) wheelRun(); else $("wHint").textContent = "rê chuột rồi bấm · Esc để đóng", wh.how = "mouse";
}, true);
