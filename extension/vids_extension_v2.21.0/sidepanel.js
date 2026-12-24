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
  openPane("log");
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
  $("bgTxt").textContent = bgStream ? "Tắt chạy nền" : "Bật chạy nền";
  bgChip(!!(live && live.running));
}
function bgChip(running) {   // v2.9.1: trạng thái chạy nền luôn thấy ở đầu panel
  const c = $("pBg"); if (!c) return;
  if (bgStream) { c.hidden = false; c.className = "chip bgc on"; c.textContent = "● Chạy nền"; c.title = "Đang chia sẻ tab Vids: có thể chuyển tab, Vids vẫn tạo. Bấm 'Chạy nền đang bật' ở dưới để tắt."; }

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

async function ping(force=false) {
  await updateGate();
  try {
    const r=await send("ping",{checkQuota:activeIsVids,forceQuota:force===true});
    if(live)live.quota=r.quota;
    connected=true;
  } catch (_) { connected = false; }
  $("offlineNotice").hidden = connected || !activeIsVids;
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
  { g: "Khung chuẩn: nhìn nhau", h: "Cùng góc máy với ba ảnh trên, chỉ khác hướng đầu. Cảnh nào mở ở tư thế nhìn bạn dẫn sẽ dùng ảnh này.", items: [
    { k: "wideF", t: "Toàn cảnh · nhìn nhau" }, { k: "closeAF", t: "Người A · nhìn bạn dẫn" }, { k: "closeBF", t: "Người B · nhìn bạn dẫn" }] },
  { g: "Ảnh nhiều góc", h: "Mỗi người một ảnh ghép nhiều góc mặt, gắn kèm khung đầu để giữ gương mặt.", items: [
    { k: "sheetA", t: "Người A · nhiều góc" }, { k: "sheetB", t: "Người B · nhiều góc" }] },
];
const SLOT_NAME = { wide: "Toàn cảnh", closeA: "Cận cảnh · người A", closeB: "Cận cảnh · người B", sheetA: "Nhiều góc · người A", sheetB: "Nhiều góc · người B",
  wideF: "Toàn cảnh · nhìn nhau", closeAF: "Cận cảnh người A · nhìn bạn dẫn", closeBF: "Cận cảnh người B · nhìn bạn dẫn" };
const SHOT_OPT = [["wide", "Toàn cảnh (cả 2 người)"], ["close", "Cận cảnh (người nói)"]];
const SHOT_SHORT = { wide: "Toàn", close: "Cận" };
let imgs = {};

function renderSlots() {
  const ev = (live?.items || []).filter((x) => x.kind === "EVIDENCE" && x.shot_id).sort((a, b) => (b.hasImgPrompt ? 1 : 0) - (a.hasImgPrompt ? 1 : 0) || a.n - b.n);
  const groups = !ev.length ? SLOTS : [...SLOTS, { g: "Cảnh dẫn chứng", h: "Không bắt buộc. Có ảnh thì cảnh đó tạo bằng Tạo ảnh động, mở đầu đúng ảnh này. Không có ảnh thì tạo từ chữ.",
    items: ev.map((x) => ({ k: "ev:" + x.shot_id, t: "Câu " + x.n + (x.hasImgPrompt ? " · nên có ảnh" : "") + " · " + esc(String(x.text || "").slice(0, 46)) + "…" })) }];
  $("slots").innerHTML = groups.map((g) => `<div class="grp">${g.g}<span class="gh">${g.h}</span></div>` + g.items.map((x) => {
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
      if (Math.max(im.width, im.height) <= 1920 && url.length < 6e6) return ok(url);   // v2.20.0: đủ nhỏ thì giữ nguyên file, không nén lại
      const k = Math.min(1, 1920 / Math.max(im.width, im.height)), c = document.createElement("canvas");
      c.width = Math.round(im.width * k); c.height = Math.round(im.height * k);
      c.getContext("2d").imageSmoothingQuality = "high"; c.getContext("2d").drawImage(im, 0, 0, c.width, c.height); ok(c.toDataURL("image/jpeg", 0.96));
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
  if (typeof PSVault === "undefined") return;
  for (const el of document.querySelectorAll("#rvBody [data-thumb], #list [data-thumb]")) {
    const id = el.dataset.thumb; if (!id) continue;
    if (THUMB.has(id)) { const d = THUMB.get(id); if (d) el.style.backgroundImage = "url(" + d + ")"; el.classList.toggle("has", !!d); continue; }
    if (thumbBusy.has(id) || thumbBusy.size >= 2) continue;
    if (el.classList.contains("thumb")) {
      const rect = el.getBoundingClientRect();
      if (rect.bottom < -350 || rect.top > innerHeight+350) continue;
    }   // tối đa 2 clip giải mã cùng lúc
    thumbBusy.add(id);
    makeThumb(id).catch(()=>"").then(async d=>{
      if(!d){await new Promise(r=>setTimeout(r,400));d=await makeThumb(id).catch(()=>"")}
      THUMB.set(id,d);thumbBusy.delete(id);paintThumbs();
    });
  }
}
let thumbFrame=0;
function scheduleThumbs(){
  if(!thumbFrame)thumbFrame=requestAnimationFrame(()=>{thumbFrame=0;paintThumbs()});
}
window.addEventListener("scroll",scheduleThumbs,{passive:true});
window.addEventListener("resize",scheduleThumbs);
$("projectInfo").addEventListener("toggle",scheduleThumbs);

const PL = window.__psPolicy;
let flt = "all"; try { flt = localStorage.getItem("ps_flt") || "all"; } catch (_) {}
if (!["all","rv","pass","fail","run","err","pending","skip"].includes(flt)) flt = "all";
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
  rv: 'Chưa có câu nào chờ chọn bản.<br><span class="small">Bấm Tạo clip để tạo. Câu tạo xong sẽ hiện ở đây, bấm vào câu để nghe các bản và bấm "✓ Dùng".</span>',
  pass: 'Chưa có câu nào có clip.<br><span class="small">Clip chỉ được lưu sau khi bạn bấm "✓ Dùng" ở mục Chờ chọn.</span>',
  run: 'Không có câu nào đang tạo.<br><span class="small">Bấm Tạo clip ở thanh dưới để chạy.</span>',
  fail: 'Không còn câu nào chưa xong.',
  err: 'Không có câu nào bị lỗi.',
  other: 'Không có câu nào ở mục lọc này.',
};
const FLT = [["all", "Tất cả câu"], ["rv", "Chờ chọn"], ["pass", "Đã duyệt"], ["run", "Đang tạo"], ["fail", "Chưa đạt"], ["err", "Lỗi"], ["pending","Chưa tạo"],["skip","Bỏ qua"]];   // v2.3.21: bỏ "Đạt có điều kiện" (không còn chấm điểm từ v2.3.14)

function shotRow(x, k, running) {
  const pl = x.plan;
  if (x.kind === "EVIDENCE") return `<div class="shotrow"><span class="ws">Dẫn chứng · ${imgs["ev:"+x.shot_id]?"tạo ảnh động từ ảnh riêng":"tạo từ chữ, không dùng ảnh"}</span></div>`;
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


// The estimate is per accepted prompt. Reopening the side panel keeps the same deadline.
const estimateSeconds=60;
const variantCount=v=>Math.min(4,Math.max(1,Number.isFinite(+v)?Math.trunc(+v):4));
const normalVariants=it=>variantCount(live?.cfg?.takes??4);
const countFor=it=>it.variants==null?normalVariants(it):variantCount(it.variants);
function choices(name){
  return [1,2,3,4].map(n=>'<label><input type="radio" name="'+name+'" value="'+n+'"><span>×'+n+'</span></label>').join("");
}
$("nTakes").innerHTML=choices("defaultTakes");
$("lineTakes").innerHTML=choices("perLine");
function setChoice(root,n,lock){
  for (const r of $(root).querySelectorAll("input")) {
    r.checked=+r.value===n;
    r.disabled=!!lock;
  }
}
$("nTakes").onchange=e=>run("cfg",{patch:{takes:variantCount(e.target.value)}});
function changeLineCount(count){
  if(!lineKey||live?.running)return;
  const {index:k,n,proj}=lineKey;
  run("variants",{k,n,proj,count});
}
$("lineTakes").onchange=e=>changeLineCount(variantCount(e.target.value));
$("resetTakes").onclick=()=>changeLineCount(null);
$("quickOptions").innerHTML=choices("quickVariants");
$("quickOptions").onchange=async e=>{
  const takes=variantCount(e.target.value);
  $("quickCount").textContent="×"+takes;
  $("quickPanel").hidePopover();
  try { await send("cfg",{patch:{takes}}); }
  catch(e) { render();toast(e.message); }
};
const mmss=sec=>Math.floor(sec/60)+":"+String(sec%60).padStart(2,"0");
let clockId=0;
$("refreshQuota").onclick=()=>ping(true);
function forecast(items,cfg,parallel,now){
  const queue=items.filter(x=>["pending","error","running"].includes(x.status));
  const lanes=Array(Math.max(1,Math.min(2,Math.trunc(+parallel||+cfg.concurrency||2)))).fill(0);
  let cost=0, variants=0, fallback=false, next=0;
  const active=x=>x.status==="running" && x.submittedAt>0;
  let studioReady=0;
  for(const x of queue.filter(active)){
    const t=Math.max(1,estimateSeconds-Math.floor((now-x.submittedAt)/1000));
    lanes.sort((a,b)=>a-b);
    lanes[0]+=t;
    if(x.kind!=="EVIDENCE")studioReady=Math.max(studioReady,lanes[0]);
  }
  for(const x of queue.filter(x=>!active(x))){
    const n=countFor(x), sec=cfg.durMode==="off"?0:Number(x.plannedSec||x.seconds);
    variants+=n;
    if(!(sec>0))fallback=true;
    cost+=n*(sec>0?sec:10);
    lanes.sort((a,b)=>a-b);
    const linked=["prev","link"].includes(cfg.chain) && x.kind!=="EVIDENCE";
    next=Math.max(next,lanes[0],linked?studioReady:0);
    lanes[0]=next+estimateSeconds;
    if(linked)studioReady=lanes[0];
    next+=Math.ceil((+cfg.gapMs||0)/1000);
  }
  return {cost:Math.ceil(cost),variants,fallback,eta:Math.max(...lanes),jobs:queue.length};
}
function paintBudget(items,now){
  const cfg=live?.cfg||{}, field=$("balance");
  $("budget").hidden=$("pCost").hidden=!items.length;
  if(!items.length)return;
  const q=connected?live.quota||{}:{};
  $("refreshQuota").disabled=!!live.running||!activeIsVids||!connected||!!q.busy;
  field.textContent=q.busy?"Đang đọc hạn mức từ Vids…":Number.isFinite(q.seconds)?
    (q.estimated?"Hạn mức ước tính":q.failed?"Hạn mức lần đọc trước":"Hạn mức Vids còn lại")+" · "+q.seconds.toLocaleString("vi-VN")+" giây":
    q.failed?"Chưa đọc được hạn mức":"Đang chờ hạn mức Vids";
  $("quotaNote").textContent=q.failed?"Mở bảng Video AI trên Vids. Tiện ích sẽ tự thử lại.":q.estimated?"Tạm trừ theo các lượt đã gửi. Sẽ đọc lại từ Vids khi dừng tạo.":"";
  const f=forecast(items,cfg,live.parallel,now), fmt=n=>n.toLocaleString("vi-VN");
  $("pCost").textContent=f.jobs?f.jobs+" cảnh còn xử lý · "+f.variants+" biến thể chưa gửi · thời gian chờ ước tính "+fmt(f.eta)+" giây"+(cfg.chain!=="off"?" (chưa tính thời gian duyệt)":""):"Đã hết hàng đợi tạo clip.";
  const left=q.seconds-f.cost;
  $("forecast").textContent="Cần thêm khoảng "+fmt(f.cost)+" giây hạn mức"+
    (Number.isFinite(q.seconds)?(left<0?" · Thiếu ":" · Dự kiến còn ")+fmt(Math.abs(left))+" giây":"")+
    (f.fallback?" (tạm tính 10 giây/clip khi chưa rõ thời lượng)":"");
  $("forecast").classList.toggle("short",Number.isFinite(q.seconds)&&left<0);
}
function updateClocks(){
  clearTimeout(clockId); clockId=0;
  const items=live?.items||[], active=live?.running && connected;
  const jobs=active?items.filter(x=>x.status==="running"&&x.submittedAt>0).sort((a,b)=>a.submittedAt-b.submittedAt):[];
  const now=Date.now(), remaining=it=>Math.min(estimateSeconds,estimateSeconds-Math.floor((now-it.submittedAt)/1000));
  paintBudget(items,now);
  const cur=jobs[0];
  $("timeBox").hidden=!cur;
  $("pState").hidden=!live?.running||!!cur||!$("bPickQ").hidden;
  if (!cur) return;
  const left=remaining(cur);
  const info=cur.takeInfo, total=info?.total||countFor(cur);
  $("timeTitle").textContent=jobs.length>1?jobs.map(x=>"Câu "+x.n+" ×"+(x.takeInfo?.total||countFor(x))).join(" · "):"Câu "+String(cur.n).padStart(2,"0")+" · "+(info?.done?info.done+"/"+total+" bản":"×"+total);
  $("timeLeft").textContent=jobs.length>1?jobs.map(x=>remaining(x)>0?mmss(remaining(x)):"Chờ").join(" · "):left>0?"Còn khoảng "+mmss(left):"Đang chờ Vids · +"+mmss(-left);
  $("timeBar").style.width=(100*Math.min(1,1-left/estimateSeconds))+"%";
  for (const it of jobs) {
    const el=$("list").querySelector('[data-k="'+items.indexOf(it)+'"] .what');
    const t=remaining(it);
    if(el)el.textContent=t>0?(jobs.length===1?"Đang tạo":"Còn "+t+"s"):"Chờ Vids";
  }
  if (lineKey && $("linePanel").open) {
    const it=items[lineKey.index];
    if(it?.submittedAt && jobs.includes(it)) {
      const t=remaining(it);
      $("lineTime").textContent=t>0?"Còn khoảng "+t+" giây":"Đang chờ Google Vids · +"+mmss(-t);
    }
  }
  clockId=setTimeout(updateClocks,500);
}
document.addEventListener("visibilitychange",updateClocks);

function paintScriptDuration(items) {
  const el=$("scriptDuration");
  el.hidden=!items.length;
  if(!items.length)return;
  let total=0, missing=0;
  for(const item of items){
    const sec=Number(item.seconds);
    if(Number.isFinite(sec)&&sec>0)total+=sec;
    else missing++;
  }
  const rounded=Math.round(total*1000)/1000;
  const hours=Math.floor(rounded/3600), minutes=Math.floor(rounded/60)%60;
  const seconds=Number((rounded%60).toFixed(3));
  const parts=[hours&&hours+" giờ",minutes&&minutes+" phút",seconds&&seconds.toLocaleString("vi-VN")+" giây"].filter(Boolean);
  el.textContent=missing===items.length?"Kịch bản chưa có thời lượng":
    (missing?"Đã tính được ":"Tổng thời lượng kịch bản · ")+parts.join(" ")+
    (missing?" · "+missing+" cảnh thiếu thời lượng":"");
  el.title="Cộng thời lượng từng cảnh trong JSON một lần, kể cả cảnh đã duyệt hoặc bỏ qua.";
}
function paintHome(items, running, cur, done) {
  paintScriptDuration(items);
  const cfg = live?.cfg || {}, ep = cfg.episode || "";
  const number = ep.match(/^(?:tap|t)(\d+)$/i);
  $("episodeTag").textContent = number ? "Tập " + number[1].padStart(2, "0") : ep || "Dự án";
  $("pTitle").textContent = cfg.projTitle || (items.length ? ep || "Kịch bản hiện tại" : "Dự án mới");
  $("pTitle").title = $("pTitle").textContent;
  const has = !!items.length, waiting = items.filter(x=>x.status === "review").length;
  document.body.classList.toggle("has-list", has);
  $("welcome").hidden = has;
  $("projectMenu").hidden=!has&&!bgStream;
  $("projectInfo").querySelector("summary").inert=!has;
  if(!has)$("projectInfo").open=false;
  $("dropJson").hidden=running||!has;
  $("bRedo").hidden=$("bRedo").disabled;
  $("maintenance").hidden=running||!has;
  $("bAudit").hidden=$("bAudit").disabled;
  $("dock").hidden=!has;
  $("reviewAction").textContent="Duyệt "+waiting+" câu";
  refreshLine();
  $("pState").hidden = !running;
  $("rvStop").hidden = !running;

  $("formatHint").textContent = [cfg.orient==="landscape"?"16:9":cfg.orient==="portrait"?"9:16":"Khổ theo Vids",cfg.res && cfg.res!=="keep"?cfg.res:"Theo Vids","×"+variantCount(cfg.takes??4)+" biến thể"].join(" · ");
  if (running) $("pState").textContent = cur ? "Đang chạy · Câu " + cur.n : "Đang chạy";
  const info = $("reviewBox");
  const target = $(info.classList.contains("ok") ? "validInfo" : "alerts");
  if (info.parentElement !== target) target.appendChild(info);
  const complete = has && done && items.every(x=>x.status==="skipped" || (x.status==="done" && PL.isApproved(x.grade)));
  const wait=running&&live?.waitForScene;
  const first=items.find(x=>!["done","skipped","review"].includes(x.status));
  const issue=!running&&first&&["fail","error"].includes(first.status);
  $("orderNote").hidden=!wait&&!issue;
  $("orderNote").textContent=wait?"Chọn bản cho câu "+wait.source+" để tự động nối sang câu "+wait.next+".":
    issue?"Dừng ở câu "+first.n+". "+(first.status==="fail"?"Mở câu để chọn bản đã lưu, tạo lại hoặc bỏ qua.":(first.err||"Kiểm tra lỗi trước khi thử lại.")):"";
  const reviewOnly = waiting && (flt==="rv" || items.every(x=>["done","skipped","review"].includes(x.status)));
  $("bPickQ").hidden = running ? !waiting || (!wait && items.some(x=>x.status==="running")) : !reviewOnly;
  $("quickExport").hidden = running || !complete;
  $("quickExport").disabled = $("bFinal").disabled;
  $("bGo").hidden = running || !!reviewOnly || !!complete;
  $("quickTakes").hidden=$("bGo").hidden || !has;
  $("quickCount").textContent="×"+variantCount(cfg.takes??4);
  setChoice("nTakes",variantCount(cfg.takes??4),running);
  setChoice("quickOptions",variantCount(cfg.takes??4),running);
  if($("quickTakes").hidden && $("quickPanel").matches(":popover-open"))$("quickPanel").hidePopover();
  updateClocks();
  const blocked=has && !running && !$("bGo").hidden && !!live?.review && (!live.review.ok || (live.review.warnings.length && !live.reviewAck));
  $("dock").hidden = !has || !!blocked;
  $("menuStart").hidden = !$("bGo").hidden || running || !!complete || !items.some(x=>["pending","error"].includes(x.status));
  $("menuStart").disabled = $("bGo").disabled;
  $("queueLink").hidden = !waiting || !$("bPickQ").hidden;
  $("bFinal").hidden = !$("quickExport").hidden || $("bFinal").disabled;
  $("bFinal").setAttribute("aria-label","Xuất danh sách cho hậu kỳ");
  $("dropJson").classList.toggle("disabled",running);
  $("fJson").disabled = running;
  $("dropJson").tabIndex = running ? -1 : 0;
  if (rvOpen()) { $("rvRegen").disabled = $("bRegen").disabled || CF.busy || RV.busy;updateUse(); }
}
// 2.11 — keep sentence operations separate from project settings.
let settingsPage="index";
const deeperPages=["session","vault","diagnostics","speed"];
function setSettingsPage(page) {
  if (page === "images") renderSlots();
  settingsPage=page;
  const index=page==="index";
  $("settingsIndex").hidden=!index;
  $("advancedIndex").hidden=page!=="advanced";
  $("settingTitle").textContent=index?"Cài đặt":document.querySelector('[data-open="'+page+'"] span').firstChild.textContent;
  $("pane-set").querySelectorAll("[data-section]").forEach(el=>el.hidden=el.dataset.section!==page);
  $("pane-set").querySelector(".sbody").scrollTop=0;
  if(page==="vault")vaultInfo();
}
function leaveSettings() {
  if(settingsPage==="index")openPane("run");
  else setSettingsPage(deeperPages.includes(settingsPage)?"advanced":"index");
}
$("settingsBack").onclick=leaveSettings;
$("pane-set").querySelectorAll("[data-open]").forEach(b=>b.onclick=()=>setSettingsPage(b.dataset.open));
$("moreTools").ontoggle=()=>{if(!$("moreTools").open)$("maintenance").open=false};
function updateFilter(f) {
  flt=f;
  try{localStorage.setItem("ps_flt",flt)}catch{}
  render();syncRail();window.scrollTo(0,0);
}
$("filters").onchange=e=>updateFilter(e.target.value);
$("errorLink").onclick=()=>updateFilter("err");
function drawFilters(items,counts) {
  const sig=JSON.stringify([counts,flt]);
  if($("filters").dataset.sig===sig)return;
  $("filters").dataset.sig=sig;
  const list=FLT.filter(([key])=>key==="all"||counts[key]);
  $("filters").innerHTML=list.map(([key,label])=>`<option value="${key}">${label} (${counts[key]})</option>`).join("");
  $("filters").value=flt;
  const chosen=list.find(([k])=>k===flt)||list[0];
  $("filterTitle").textContent=chosen[1]+" ("+counts[chosen[0]]+")";
  $("errorLink").textContent=counts.err+" lỗi";
  $("errorLink").hidden=!counts.err||flt==="err";
}
function speakerNames(items){
  const names=new Map();
  for(const x of items){
    if(x.kind==="EVIDENCE"||!x.speaker)continue;
    const text=String(x.text||"").normalize("NFC");
    const intro=text.match(/(?:^|[.!?,]\s*)(?:[Mm]ình|[Tt]ôi|[Ee]m) là (\p{Lu}\p{L}*(?: \p{Lu}\p{L}*){0,3})(?=[.!?,]|$)/u)
      ||text.match(/^(?:[Cc]hào (?:các bạn|mọi người|cả nhà)[,!]\s*)?(\p{Lu}\p{L}*(?: \p{Lu}\p{L}*){0,3}) đây(?=[.!?,]|$)/u);
    if(x.displayName)names.set(x.speaker,x.displayName);
    else if(intro&&!names.has(x.speaker))names.set(x.speaker,intro[1]);
  }
  return names;
}
function sceneStrip(x,k,names){
  const roll=PL.isInsert(x);
  const voice=roll?PL.narration(x,live?.items||[],k):null;
  const speaker=roll?"Dẫn chứng":x.displayName||names.get(x.speaker)||(x.speaker?"Người "+x.speaker:"Chưa rõ người nói");
  const code=String(x.scene_id||x.shot_id||(roll&&String(x.text).match(/b[- ]roll\s+([a-z]+\d+)/i)?.[1])||String(k+1).padStart(2,"0")).replace(/^(?:T\d+_)?SCENE[_ -]*/i,"");
  const shot=roll?"Giọng "+(voice.name||names.get(voice.id)||(voice.id?"người "+voice.id:"nhân vật")):({wide:"Toàn cảnh",close:"Cận cảnh"})[x.shotSel||x.plan?.shot]||"";
  const label=[x.sceneTitle||"Cảnh "+code,shot].filter(Boolean).join(" · ");
  return '<span class="sceneStrip"><span class="who '+(roll?"roll":x.speaker==="B"?"second":"")+'">'+esc(speaker)+'</span><span>'+esc(label)+'</span></span>';
}
const visibleLine=x=>PL.isInsert(x)?PL.insertText(x):x.text;
function studioLine(x,k,v,running,i,names) {
  const n=String(x.n).padStart(2,"0"), dur=Number(x.seconds);
  const status={pass:"Đã duyệt",cond:"Đã duyệt",rv:"Chờ chọn",run:"Đang tạo",err:"Lỗi",fail:"Chưa đạt",other:x.status==="skipped"?"Bỏ qua":"Chưa tạo"}[v.cat];
  const missing=needsPicture(x);
  const meta=missing?"Xem lại ảnh":x.status==="running"&&!x.submittedAt?"Chuẩn bị":x.status==="pending"&&x.variants!=null?status+" ×"+countFor(x):status;
  const thumb=thumbVid(x);
  return `<div class="row ${v.cls} ${k===i?"cur":""}" data-k="${k}" data-category="${v.cat}">
    <button type="button" class="lineMain" title="${esc(visibleLine(x))}">
      <span class="thumb" data-thumb="${esc(thumb)}"><span class="previewIcon">${studioIcon(v.cat==="run"?"bars":"movie")}</span>
       <span class="tn">Câu ${esc(n)}</span></span>
      <span class="rt">${sceneStrip(x,k,names)}<span class="t">${esc(visibleLine(x)||"Câu "+n)}</span>
        ${x.compareNote?'<span class="compareNote">'+esc(x.compareNote)+'</span>':""}
        <span class="lineMeta"><b>Câu ${esc(n)}</b>${dur>0?`<span>${dur}s</span>`:""}<span class="what ${missing?"needs":""}">${meta}</span></span>
      </span>
    </button>
    <button type="button" class="lineInfo" aria-haspopup="dialog" aria-label="Tùy chọn câu ${esc(n)}" title="Tùy chọn câu ${esc(n)}">${studioIcon("more")}</button>
  </div>`;
}
function needsPicture(x){
  return x.kind!=="EVIDENCE"&&x.status==="pending"&&x.plan&&live?.cfg?.imageMode!=="off"&&(!x.shotSel||(x.plan.want && x.plan.slot!==x.plan.want));
}
let lineKey=null;
function refreshLine(){
  if(!lineKey)return;
  const {index,n,proj}=lineKey,it=live?.items?.[index];
  if(!it||it.n!==n||proj!==live.proj){$("linePanel").close();lineKey=null;return}
  const saved=savedVers(it),meta=view(it);
  const canWatch=playable(it);
  const sig=JSON.stringify([it.text,it.status,it.shotSel,it.err,it.file,it.codes,it.qc?.s,meta.tag,it.plan,live.running]);
  if(lineKey.sig!==sig){
    lineKey.sig=sig;
    $("lineTitle").textContent="Câu "+String(n).padStart(2,"0");
    $("lineText").textContent=visibleLine(it);
    const notes=[it.speaker?"Người "+it.speaker:"",meta.tag,it.qc?.s>0?"Điểm "+it.qc.s+"/100":"",it.file].filter(Boolean);
    const problem=it.err||it.stopReason;
    const codes=(it.codes||[]).filter(c=>c!=="noqc"||it.grade==="unverified").map(c=>PL.LABEL[c]||c);
    $("lineDetails").innerHTML=`<div class="mut small">${esc(notes.join(" · "))}</div>
     ${problem?`<div class="lineError">${esc(problem)}</div>`:""}
     ${codes.length?`<p class="small">${esc(codes.join(" · "))}</p>`:""}
     ${shotRow(it,index,live.running)}
     ${needsPicture(it)?'<button class="photoSetup" data-line="images">Cài đặt ảnh tham chiếu</button>':""}`;
    const select=$("lineDetails").querySelector("select");
    if(select)select.setAttribute("aria-label","Cỡ cảnh");
  }
  $("lineVariantPanel").hidden=live.running && it.status!=="running";
  setChoice("lineTakes",countFor(it),live.running);
  $("resetTakes").hidden=it.variants==null||live.running;
  $("resetTakes").textContent="Mặc định ×"+normalVariants(it);
  $("lineTime").textContent=live.running?"Đang chuẩn bị…":"Dự kiến 60 giây mỗi lượt tạo.";
  const allowed={watch:canWatch,versions:saved.length>0,one:!saved.length&&it.status!=="done",retry:["error"].includes(it.status),
    regen:!!saved.length||it.status==="done",grab:it.status!=="done",skip:!["done","skipped"].includes(it.status)};
  const sources={one:"bOne",retry:"bRetry",regen:"bRegen",grab:"bGrab",skip:"bSkip"};
  $("lineActions").querySelectorAll("button").forEach(b=>{
    const act=b.dataset.line,id=sources[act];
    b.hidden=!allowed[act]||!!(live.running&&id);
    b.disabled=!!(id&&$(id).disabled);
  });
}
function lineOpen(index) {
  const it=live?.items?.[index];if(!it)return;
  lineKey={index,n:it.n,proj:live.proj};
  refreshLine();$("linePanel").showModal();$("linePanel").scrollTop=0; updateClocks();
}
$("linePanel").onclose=()=>{lineKey=null};
$("closeLine").onclick=()=>$("linePanel").close();
$("linePanel").onchange=e=>{
  const s=e.target.closest(".shotsel");if(!s||!lineKey||live?.running)return;
  run("shot",{k:lineKey.index,v:s.value});
};
$("linePanel").onclick=async e=>{
  const act=e.target.closest("[data-line]")?.dataset.line;
  if(e.target===$("linePanel")){
    const b=e.target.getBoundingClientRect();
    if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)$("linePanel").close();
  }
  if(!act||!lineKey)return;
  const {index,n,proj}=lineKey;
  $("linePanel").close();
  if(act==="images"){openPane("set");setSettingsPage("images");return}
  if(act==="versions"){openVers(n);return}
  if(act==="watch"){studioReview(n,flt==="rv");return}
  if(live?.running||live?.proj!==proj||live?.items?.[index]?.n!==n)return;
  if(act==="regen"){askRegen(n,null);return}
  if(!["one","skip","grab","retry"].includes(act))return;
  try{
    await send("select",{k:index});
    if(live?.running||live?.proj!==proj||live?.items?.[index]?.n!==n)return;
    await send(act);
  }catch(err){toast(err.message)}
};
$("list").onclick=e=>{
  const row=e.target.closest(".row");if(!row)return;
  const k=+row.dataset.k,it=live?.items?.[k];if(!it)return;
  if(!live.running)run("select",{k});
  if(e.target.closest(".lineInfo")||!playable(it))lineOpen(k);
  else studioReview(it.n,flt==="rv");
};

function render() {
  const items = (live && live.items) || [];
  const running = !!(live && live.running), i = live ? live.i : 0;
  const done = items.filter((x) => x.status === "done" && PL.isApproved(x.grade)).length;
  $("pDone").textContent = done; $("pTotal").textContent = items.length;
  document.querySelector(".pr-head .mut").lastChild.textContent = " câu đã duyệt";
  $("pBar").style.width = items.length ? (done / items.length) * 100 + "%" : "0%";
  const st = $("pState");
  const all = items.length && items.every((x) => (x.status === "done" && PL.isApproved(x.grade)) || x.status === "skipped");
  st.className = "chip " + (running ? "run" : all ? "done" : "idle");
  st.textContent = running ? "Đang chạy" : all ? "Hoàn tất" : "Đang rảnh";
  const cur = items[i];
  $("pNow").textContent = !items.length ? "Chưa nạp prompts.json" : (running ? "Đang làm câu " : "Câu đang chọn: ") + (cur ? cur.n + (view(cur).tag ? " · " + view(cur).tag : " · chưa tạo") + " · " + visibleLine(cur) : "—");
  $("jsonInfo").textContent = items.length ? "Đã nạp " + items.length + " câu · bấm để nạp file khác" : "Chọn hoặc kéo file từ Podcast Studio";

  const rv = live && live.review, gateOk = !!(rv && rv.ok && (rv.warnings.length === 0 || live.reviewAck));
  renderReview(rv, running);
  $("bGo").disabled = running || !items.length || !connected || !gateOk;
  $("bGo").title = gateOk ? "" : "prompts.json chưa qua rà soát: xem khung rà soát phía trên";
  const below = items.filter((x) => (x.status === "fail" || x.status === "done") && !PL.isApproved(x.grade)).length;
  $("bRedo").disabled = running || !below || !connected || !gateOk; $("bRedoTxt").textContent = "Làm lại câu dưới ngưỡng" + (below ? " (" + below + ")" : "");
  $("bVers").disabled = !cur || !(cur.versions || []).length;
  $("bFinal").disabled = running || !done || !connected;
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
  cnt.pass += cnt.cond;
  cnt.pending=items.filter(x=>x.status==="pending").length;
  cnt.skip=items.filter(x=>x.status==="skipped").length;
  if(!cnt[flt]) flt="all";
  drawFilters(items,cnt);
  const sig = JSON.stringify([items.map((x) => [x.text, x.seconds, x.speaker, x.displayName,x.sceneTitle,x.scene_id,x.shot_id,x.compareNote,x.kind, x.status, x.err, x.n, thumbVid(x), x.qc && x.qc.s, x.attempt, x.runTries, x.grade, x.codes, (x.versions || []).length, x.takeInfo && x.takeInfo.done, x.submittedAt, (x.cands || []).length, x.pickedVid, x.shotSel, x.variants, x.plan && x.plan.shot, x.plan && x.plan.slot]), i, running, flt, live?.cfg?.imageMode]);
  if (sig !== lastList) {
    lastList = sig;
    const names=speakerNames(items);
    const shown = items.map((x, k) => [x, k, vs[k]]).filter(([item, , v]) => (flt==="pending" && item.status==="pending") || (flt==="skip" && item.status==="skipped") || flt === "all" || v.cat === flt || (flt==="pass" && v.cat==="cond"));
    $("list").innerHTML = !items.length ? "" : !shown.length ? `<div class="empty">${EMPTY[flt] || EMPTY.other}</div>` : shown.map(([x,k,v])=>studioLine(x,k,v,running,i,names)).join("");
    const c = $("list").querySelector(".cur"); if (c && running && !document.body.classList.contains("sheet-open")) c.scrollIntoView({ block: "nearest" });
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
    $("sChain").value = g.chain || "link"; $("sAdopt").value = g.adopt === false ? "off" : "on"; if (act !== $("tEpisode")) $("tEpisode").value = g.episode || ""; $("sSess").value = String(g.sessionHours == null ? 8 : g.sessionHours);
    $("sOri").value = g.orient || "keep"; $("sRes").value = g.res || "keep";

    $("sChain").disabled=$("nMax").disabled=running;
    if (act !== $("nMax")) $("nMax").value = g.concurrency===1?1:2;
    if (act !== $("nTo")) $("nTo").value = g.timeoutSec;
    if (act !== $("nGap")) $("nGap").value = g.gapMs / 1000;
    $("tFolder").value = "PodcastVideo";
    if (act !== $("tProjTitle")) $("tProjTitle").value = g.projTitle || "";
    $("cAutoTitle").checked = g.autoTitle !== false;
    $("cleanCorner").checked=g.cleanCorner!==false;
    $("cleanCorner").disabled=running;
    $("autoChainPick").checked=g.autoChainPick!==false;
    $("autoChainPick").disabled=running;
    if(document.activeElement!==$("sRetry"))$("sRetry").value=String(g.autoRetryMax||0);
    $("sRetry").disabled=g.autoChainPick===false;
    $("cAutoSave").checked = g.autoSaveSingle === true;
    $("pTitle").textContent = g.projTitle || "Chưa đặt tiêu đề dự án";
    $("pTitle").classList.toggle("mut", !g.projTitle);
  }
  paintHome(items,running,cur,done);
  const logs = (live && live.logs) || [];
  if (logs.length !== lastLog) {
    const el = $("log"), near = el.scrollHeight - el.scrollTop - el.clientHeight < 60;
    el.innerHTML = logs.map((l) => `<div class="${l.m.startsWith("✖") ? "bad" : l.m.startsWith("⚠") ? "warn" : ""}"><span class="tm">${esc(l.t)}</span>  ${esc(l.m)}</div>`).join("");
    lastLog = logs.length; if (near) el.scrollTop = el.scrollHeight;
  }
}

// ------------------------------------------------------------------ sự kiện
// v2.6.0: thanh biểu tượng dọc. Lưới / Câu đổi kiểu xem danh sách; Cài đặt / Nhật ký là ngăn kéo (bấm lại, ✕ hoặc Esc để đóng)
let listView = "list"; try { listView = localStorage.getItem("ps_view") === "grid" ? "grid" : "list"; } catch (_) {}
function setView(v) {
  listView = v; document.body.classList.toggle("view-grid", v === "grid"); document.body.classList.toggle("view-list", v !== "grid");
  try { localStorage.setItem("ps_view", v); } catch (_) {}
  paintThumbs();
}
function openPane(t) {
  $("moreTools").open = false;
  if($("linePanel").open)$("linePanel").close();
  if(t==="set")setSettingsPage("index");
  if ($("snack") && t!=="run") $("snack").classList.remove("on");
  document.body.classList.toggle("reviewing",t==="rv");
  document.querySelectorAll(".tab").forEach((x) => x.classList.toggle("on", x.dataset.t === t && (t !== "run" || !x.dataset.view || x.dataset.view === listView)));
  document.querySelectorAll(".pane").forEach((p) => p.classList.toggle("on", p.id === "pane-" + t));
  document.body.classList.toggle("sheet-open", t !== "run");
  if (t !== "rv" && typeof rvClear === "function" && $("rvBody").innerHTML) rvClear();
  if (t!=="rv" && !$("cfBar").hidden) cfReset();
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
$("bAll").addEventListener("click", () => { if (flt !== "all") { flt = "all"; try { localStorage.setItem("ps_flt", flt); } catch (_) {} render(); } syncRail("run"); });
document.addEventListener("keydown", (e) => {
  if($("linePanel").open||$("quickPanel").matches(":popover-open"))return;
  if (e.key==="Escape" && !$("cfBar").hidden) {cfReset();return}
  if (e.key !== "Escape" || pk || !$("verModal").hidden || !$("palette").hidden) return;
  if ($("moreTools").open) $("moreTools").open = false;
  else if ($("pane-set").classList.contains("on")) leaveSettings();
  else if (document.body.classList.contains("sheet-open")) openPane("run");
});
$("bRedo").onclick = () => run("redo");
$("bVers").onclick = () => { const it = live && live.items[live.i]; if (it) openPick(it.n); };
$("bFinal").onclick = () => run("finalize");
$("reviewBox").onclick = (e) => {
  if (e.target.closest("#bFix")) run("fixjson");
  if (e.target.closest("#bAck")) run("ackreview");
};

$("bGo").onclick = () => run("start");
$("bStop").onclick = () => run("stop");
$("rvStop").onclick=()=>$("bStop").click();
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
      for (const k of ["wide", "closeA", "closeB", "wideF", "closeAF", "closeBF", "sheetA", "sheetB", ...Object.keys(im).filter((k) => /^ev:/.test(k))]) {
        const v = im[k], url = typeof v === "string" ? v : v && v.url;
        if (typeof url === "string" && /^data:image\//.test(url)) { await setSlot(k, await shrink(url), (v && v.name) || k + ".jpg"); got.push(SLOT_NAME[k] || "cảnh dẫn chứng"); }
      }
    }
    const title = d && !Array.isArray(d) ? String(d.project_title || d.title || "").replace(/\s*[–-]\s*bộ cảnh Google Vids\s*$/i, "") : "";
    await send("load", { items, title });
    $("list").scrollTop=0; $("projectInfo").open=false;
    if (got.length) notice("Đã nạp ảnh tham chiếu từ JSON: " + got.join(", ") + ".");
    document.querySelector('[data-t="run"]').click();
    window.scrollTo(0,0);
  } catch (e) { toast(e.message.includes("JSON") ? "File không phải JSON hợp lệ." : e.message); }
}
$("fJson").onchange = (e) => { loadJson(e.target.files[0]); e.target.value = ""; };
const dz = $("dropJson");
dz.ondragover = (e) => { e.preventDefault(); dz.classList.add("over"); };
dz.ondragleave = () => dz.classList.remove("over");
dz.ondrop = (e) => { e.preventDefault(); dz.classList.remove("over"); if (!live?.running) loadJson(e.dataTransfer.files[0]); };
$("welcomeFile").ondragover=dz.ondragover;
$("welcomeFile").ondragleave=dz.ondragleave;
$("welcomeFile").ondrop=dz.ondrop;
for (const l of [dz,$("welcomeFile")]) l.onkeydown=e=>{if(e.key==="Enter"){e.preventDefault();$("fJson").click()}};
$("setupLink").onclick=()=>openPane("set");
$("quickExport").onclick=()=>$("bFinal").click();
$("queueLink").onclick=()=>$("bPickQ").click();
$("menuStart").onclick=()=>$("bGo").click();
document.addEventListener("click",e=>{
 if (!e.target.closest("#moreTools") || e.target.closest(".pop button,#dropJson")) $("moreTools").open=false;
});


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
  if (btn && btn.offsetParent !== null && btn.id !== "rvRegen") { CF.btn = btn; btn._html = btn.innerHTML; btn.classList.add("arm"); btn.textContent = ask + " · bấm lần nữa để xác nhận"; }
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
    if (rvOpen() && RV.n===it.n) openPane("run");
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

$("nMax").onchange = () => run("cfg", { patch: { concurrency: Number($("nMax").value)===1?1:2 } });
$("nTo").onchange = () => run("cfg", { patch: { timeoutSec: Math.max(60, +$("nTo").value || 300) } });
$("nGap").onchange = () => run("cfg", { patch: { gapMs: Math.max(0, (+$("nGap").value || 0) * 1000) } });
$("tFolder").value = "PodcastVideo";
vidsTab().then(tab=>{if(tab) return send("cfg",{patch:{folder:"PodcastVideo"}})}).catch(()=>{});
try { $("appVer").textContent = "v" + chrome.runtime.getManifest().version; } catch (_) {}
// v2.4.0: tiêu đề dự án Google Vids
$("tProjTitle").onchange = () => run("cfg", { patch: { projTitle: $("tProjTitle").value.replace(/\s+/g, " ").trim() } });
$("cleanCorner").onchange=e=>run("cfg",{patch:{cleanCorner:e.target.checked}});
$("autoChainPick").onchange=e=>run("cfg",{patch:{autoChainPick:e.target.checked}});
$("sRetry").onchange=e=>run("cfg",{patch:{autoRetryMax:+e.target.value}});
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
  if (!rv) { box.hidden = true; delete box.dataset.sig; return; }
  const sig = JSON.stringify([rv.ts,rv.ok,rv.errors.length,rv.warnings.length,live.reviewAck,running]);
  if (box.dataset.sig === sig) return; box.dataset.sig = sig; box.hidden = false;
  const inf = rv.info || {}, cast = inf.cast || {};
  const st = !rv.ok ? "bad" : rv.warnings.length && !live.reviewAck ? "wn" : "ok";
  box.className = "card review " + st;
  const li = (x, c) => `<li class="${c}">${x.n != null ? "Câu " + esc(x.n) + ": " : ""}${esc(x.m)}${x.fix ? '<span class="fx">tự sửa được</span>' : ""}</li>`;
  const summary = st==="bad"?rv.errors.length+" lỗi cần sửa":st==="wn"?rv.warnings.length+" cảnh báo cần xem":"Kịch bản đã kiểm tra";
  box.innerHTML = `<details class="reviewDetails"${st!=="ok" && rv.errors.length+rv.warnings.length<=2?" open":""}>
   <summary>${summary}<span>${studioIcon("down")}</span></summary>
   <div class="reportScroll">${st==="ok"?`<div class="sum">${inf.count||0} câu · ~${inf.totalSec||0}s · ${inf.evidence||0} cảnh dẫn chứng ${esc(Object.keys(cast).map(k=>k+" = "+(cast[k]==="F"?"nữ":"nam")).join(", "))}</div>`:""}
    <ul>${rv.errors.map(x=>li(x,"e")).join("")}${rv.warnings.map(x=>li(x,"w")).join("")}</ul>
   </div>
   ${rv.fixable?`<button class="btn sm" id="bFix"${running?" disabled":""}>Tự sửa ${rv.fixable} lỗi</button>`:""}
   ${st==="wn"?`<button class="btn sm" id="bAck"${running?" disabled":""}>Đã xem, cho phép tạo</button>`:""}
  </details>`;
}

// ------------------------------------------------------------------ v2.0: xem / so sánh / chọn phiên bản (đọc thẳng kho IndexedDB)
let verN = null, verUrls = [];
function releaseVideos(root,urls) {
  root.querySelectorAll("video").forEach(video=>{
    video.pause();
    video.removeAttribute("src");
    video.load();
  });
  urls.splice(0).forEach(url=>URL.revokeObjectURL(url));
}
function closeVers() { releaseVideos($("verGrid"),verUrls); $("verModal").hidden = true; $("verGrid").innerHTML = ""; verN = null; }
$("verClose").onclick = closeVers;
$("verModal").onclick = (e) => { if (e.target === $("verModal")) closeVers(); };
document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !$("verModal").hidden) closeVers(); });
$("verAll").onchange = () => { if (verN != null) openVers(verN); };
async function openVers(n) {
  const it = live && live.items.find((x) => x.n === n); if (!it) return;
  releaseVideos($("verGrid"),verUrls);
  verN = n; $("verModal").hidden = false;
  $("verTitle").textContent = "Câu " + n + " · " + (it.versions || []).length + " phiên bản" + (it.pickedVid ? "" : " · chưa có bản nào được dùng");
  let rows = [];
  try { rows = await PSVault.list(live.proj, n); } catch (e) { toast("Không đọc được kho: " + e.message); }
  if (n!==verN) return;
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
    try { const b = await PSVault.blob(el.dataset.vid); if (!el.isConnected) return; if (b) { const u = URL.createObjectURL(b); verUrls.push(u); el.src = u; } else el.outerHTML = '<div class="nov">Không còn dữ liệu trong kho.</div>'; } catch (_) {}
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
function pkClose() { if (!pk) return; releaseVideos($("pkDeck"),pk.urls); pk = null; $("pickSheet").hidden = true; $("pkDeck").innerHTML = ""; }
async function openPick(n) {
  const items = (live && live.items) || [];
  const it = n != null ? items.find((x) => x.n === n) : reviewItems()[0] || items[live ? live.i : 0];
  if (!it) { notice("Chưa có câu nào để chọn bản."); return; }
  if (rvOpen()) $("rvPlayer")?.pause();
  const cards = rvOpen() && RV.n===it.n ? studioVersions(it) : pkCards(it);
  if (!cards.length) { notice("Câu " + it.n + " chưa có bản nào trong kho."); return; }
  if (pk) releaseVideos($("pkDeck"),pk.urls);
  pk = { n: it.n, cards, idx: 0, urls: [] };
  $("pickSheet").hidden = false;
  $("pkQ").textContent = "“" + visibleLine(it) + "”";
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
  const current = pk;
  const vids = [...$("pkDeck").querySelectorAll("video")];
  await Promise.all(pk.cards.map(async (v, k) => {
    try { const b = await PSVault.blob(v.id); if (b && pk===current) { const u = URL.createObjectURL(b); pk.urls.push(u); vids[k].src = u; } } catch (_) {}
  }));
  if (pk===current) pkHear(0);
}
function pkHear(k) {
  if (!pk || k === pk.focus) return; pk.focus = k;
  $("pkDeck").querySelectorAll(".tv").forEach((el, i) => {
    const v = el.querySelector("video"), on = i === k;
    v.muted = !on; el.classList.toggle("on", on); el.querySelector(".snd").textContent = on ? "🔊" : "🔇";
    if (on) { try { v.currentTime = 0; v.play().catch(()=>{}); } catch (_) {} }
  });
}
async function pkUse(k) {
  if (!pk || pk.saving || RV.busy) return; const v = pk.cards[k], n = pk.n; if (!v) return; const request=pk; pk.saving = true;
  const btns = $("pkDeck").querySelectorAll(".use"); btns.forEach((b) => (b.disabled = true));
  try { await send("pick", { n, vid: v.id }); notice("Đã dùng bản " + (k + 1) + " cho câu " + n + "."); }
  catch (e) { if(pk) pk.saving=false; notice(e.message); btns.forEach((b) => (b.disabled = false)); return; }
  if (request!==pk) return;
  if (rvOpen()) { if(RV.n===n)RV.saved=v.id; pkClose(); afterUse(n); } else setTimeout(() => { if (pk?.n===n) pkNext(n); }, 500);
}
function pkNext(after) {
  const n = after != null ? after : pk && pk.n;
  const nx = reviewItems().find((x) => x.n !== n);
  if (nx) openPick(nx.n); else { pkClose(); notice("Không còn câu nào chờ chọn bản."); }
}
$("pkDeck").addEventListener("mouseover", (e) => { const t = e.target.closest(".tv"); if (t) pkHear(+t.dataset.k); });
$("pkDeck").addEventListener("click", (e) => { const f = e.target.closest("[data-full]"); if (f) { window.open(chrome.runtime.getURL("viewer.html?id=" + encodeURIComponent(f.dataset.full)), "_blank"); return; } const u = e.target.closest("[data-use]"); if (u) { pkUse(+u.dataset.use); return; } const t = e.target.closest(".tv"); if (t) pkHear(+t.dataset.k); });
function pkRegen() { if (pk) askRegen(pk.n, $("pkRegen")); }
// Duyệt từng câu. Chỉ giữ URL của bản đang xem, kể cả khi kho có hàng trăm clip.
const RV = {n:null, queue:false, url:"", id:"", sig:"", seq:0, busy:false, saved:""};
const rvOpen = () => $("pane-rv").classList.contains("on");
try { $("autoNext").checked = localStorage.getItem("ps_autoNext")!=="off"; } catch {}
$("autoNext").onchange=()=>{try{localStorage.setItem("ps_autoNext",$("autoNext").checked?"on":"off")}catch{}};
function studioVersions(it) {
  const all=savedVers(it), ids=new Set(it.cands||[]);
  const current=all.filter(v=>ids.has(v.id));
  if (current.length && (it.status==="review" || ids.has(it.pickedVid))) return current;
  const latest=all.slice(-4), chosen=all.find(v=>v.id===it.pickedVid);
  if (chosen && !latest.includes(chosen)) latest[0]=chosen;
  return latest;
}
function playable(it) {return !["running","qc"].includes(it.status) && savedVers(it).length>0}
function rvQueue() {return (live?.items||[]).filter(x=>playable(x) && (!RV.queue || x.status==="review" || x.n===RV.n))}
function releasePlayer() {
  RV.seq++;
  const p=$("rvPlayer");
  if(p){p.pause();p.removeAttribute("src");p.load()}
  if(RV.url) URL.revokeObjectURL(RV.url);
  RV.url="";
}
function rvClear(){
  releasePlayer();RV.sig="";RV.id="";RV.n=null;RV.saved="";
  $("rvBody").replaceChildren();
}
function studioReview(n,queue=false) {
  if(RV.busy)return;
  if(CF.key.startsWith("regen:"))cfReset();
  if(n==null)n=reviewItems().find(playable)?.n;
  if(n==null){notice("Chưa có clip nào chờ chọn trong kho.");return}
  RV.n=n;RV.queue=queue;RV.id="";RV.saved="";
  openPane("rv");renderRv(true);
}
function moveReview(delta){
  const items=rvQueue(), target=items[items.findIndex(it=>it.n===RV.n)+delta];
  if(target)studioReview(target.n,RV.queue)
}
function renderRv(force=false){
  if(!rvOpen())return;
  const items=rvQueue(),idx=items.findIndex(it=>it.n===RV.n),it=items[idx];
  if(!it){openPane("run");return}
  $("rvPrev").disabled=idx===0||RV.busy;
  $("rvNext").disabled=idx===items.length-1||RV.busy;
  $("rvBody").querySelectorAll("button.take,#rvHistory,#rvCompare").forEach(b=>b.disabled=RV.busy);
  $("rvCount").textContent=(idx+1)+" / "+items.length;
  $("rvRegen").disabled=$("bRegen").disabled||RV.busy||CF.busy;
  const vs=studioVersions(it);
  const sig=JSON.stringify([live.proj,it.n,it.text,it.seconds,it.shotSel,it.speaker,it.compareNote,vs.map(v=>[v.id,v.s])]);
  if(!force && sig===RV.sig){updateUse();return}
  RV.sig=sig;releasePlayer();
  const shot=it.kind==="EVIDENCE"?"Dẫn chứng":it.shotSel==="wide"?"Toàn cảnh":it.shotSel==="close"?"Cận cảnh":"";
  const label=[it.speaker?"Người "+it.speaker:"",shot,it.seconds?it.seconds+" giây":""].filter(Boolean).map(s=>'<span>'+esc(s)+'</span>').join("");
  $("rvBody").innerHTML=`
   <div class="rvScreen">
    <video playsinline preload="auto" id="rvPlayer"></video>
    <button type="button" id="rvFull" aria-label="Xem lớn" title="${FULL_T}">${studioIcon("expand")}</button>
    <span id="rvError" role="status">Đang nạp clip…</span>
   </div>
   <div class="player">
    <button id="rvPlay" type="button" aria-label="Phát clip">${studioIcon("play")}</button>
    <div class="track"><div id="waveView"></div><input type="range" id="rvSeek" min="0" max="1" step="0.01" value="0" aria-label="Tua clip"></div>
    <span id="clock"></span>
   </div>
   <div class="rvMeta"><b>Câu ${esc(String(it.n).padStart(2,"0"))}</b>${label}</div>
   <p class="rvText">${esc(it.text)}</p>
   ${it.compareNote?'<p class="compareNote">'+esc(it.compareNote)+'</p>':""}
   <div class="versionTop"><b>Phiên bản</b><button id="rvHistory" title="Lịch sử mọi phiên bản" aria-label="Lịch sử mọi phiên bản">${studioIcon("history")}</button>
    <button id="rvCompare">${studioIcon("columns")} So sánh</button></div>
   <div class="versionGrid">${vs.map((v,j)=>`<button type="button" class="take" data-j="${j}"><span class="still" data-thumb="${esc(v.id)}"><i>${studioIcon("check")}</i></span>Bản ${j+1}${v.s!=null?" · "+esc(v.s)+"/100":""}${v.fails!=null?"<br>"+v.fails+" lỗi · "+v.warnings+" cảnh báo":""}</button>`).join("")}</div>`;
  $("rvCompare").hidden=vs.length<2;
  $("rvHistory").hidden=it.versions.length<2;
  $("rvBody").querySelector(".versionGrid").hidden=vs.length<2;
  $("rvBody").querySelector(".versionTop").hidden=it.versions.length<2;
  $("rvBody").scrollTop=0;
  $("rvHistory").onclick=()=>{$("rvPlayer").pause();openVers(it.n)};
  $("rvCompare").onclick=()=>openPick(it.n);
  $("rvFull").onclick=()=>{$("rvPlayer").pause();window.open(chrome.runtime.getURL("viewer.html?id="+encodeURIComponent(RV.id)),"_blank")};
  $("rvPlayer").onclick=$("rvPlay").onclick=togglePlayback;
  $("rvSeek").oninput=()=>{const p=$("rvPlayer");if(p.readyState)p.currentTime=+$("rvSeek").value;paintPlayback()};
  $("rvBody").querySelectorAll(".take").forEach((b,j)=>b.onclick=()=>loadTake(vs[j]));
  paintThumbs();
  loadTake(vs.find(v=>v.id===RV.id)||vs.find(v=>v.id===it.pickedVid)||vs[0]);
}
function updateUse(){
  const it=live?.items?.find(x=>x.n===RV.n);
  if(!it||!rvOpen())return;
  const j=studioVersions(it).findIndex(v=>v.id===RV.id);
  const used=RV.saved===RV.id || (it.status==="done"&&it.pickedVid===RV.id);
  $("rvUse").disabled=RV.busy||used||!RV.url||j<0||!connected||!!$("rvPlayer")?.error;
  const single=studioVersions(it).length===1;
  $("rvUse").querySelector("span").textContent=RV.busy?"Đang lưu…":single?(used?"Đã duyệt":"Duyệt clip"):(used?"Đã dùng bản ":"Dùng bản ")+(j+1);
  $("rvUse").title=connected?"":"Kiểm tra kết nối Google Vids";
}
function togglePlayback(){
  const p=$("rvPlayer");if(!p?.src)return;
  if(p.paused)p.play().catch(e=>{if(e.name!=="AbortError")notice("Không phát được clip. Hãy thử Xem lớn.")});else p.pause()
}
function paintPlayback(){
  const p=$("rvPlayer");if(!p)return;
  const time=p.currentTime||0, dur=Number.isFinite(p.duration)?p.duration:0;
  const fmt=s=>Math.floor(s/60)+":"+String(Math.floor(s%60)).padStart(2,"0");
  $("rvSeek").max=dur||1;$("rvSeek").value=time;
  $("clock").innerHTML="<b>"+fmt(time)+"</b> / "+fmt(dur);
  $("waveView").style.setProperty("--played",100*time/(dur||1)+"%");
  Array.from($("waveView").children).forEach((bar,j)=>bar.style.backgroundColor=j<60*time/(dur||1)?"var(--blue)":"");
  $("rvPlay").innerHTML=studioIcon(p.paused?"play":"pause");
  $("rvPlay").setAttribute("aria-label",p.paused?"Phát clip":"Tạm dừng");
}
// Nếu không giải mã được âm thanh, giữ thanh tua thông thường.
async function audioBars(blob,seq){
  if(blob.size>48*1024*1024 || !window.OfflineAudioContext)return;
  try{
    const ctx=new OfflineAudioContext(1,1,16000);
    const pcm=await ctx.decodeAudioData(await blob.arrayBuffer());
    if(seq!==RV.seq)return;
    const samples=pcm.getChannelData(0), bars=[];
    for(let k=0;k<60;k++){
      const a=Math.floor(samples.length*k/60),b=Math.floor(samples.length*(k+1)/60);
      let sum=0;for(let j=a;j<b;j++)sum+=samples[j]*samples[j];
      bars.push(Math.sqrt(sum/Math.max(1,b-a)));
    }
    const top=Math.max(...bars,0.001);
    $("waveView").innerHTML=bars.map(v=>'<i style="height:'+Math.round(3+25*v/top)+'px"></i>').join("");
  }catch{}
}
async function loadTake(v){
  if(!v||RV.busy)return;
  const p=$("rvPlayer"),resume=!p.paused;
  releasePlayer();const seq=RV.seq;
  RV.id=v.id;
  document.querySelectorAll(".take").forEach(b=>b.setAttribute("aria-pressed",b.firstElementChild.dataset.thumb===v.id?"true":"false"));
  $("waveView").replaceChildren();$("rvError").hidden=false;$("rvError").textContent="Đang nạp clip…";
  $("rvPlay").disabled=$("rvFull").disabled=$("rvSeek").disabled=true;
  updateUse();paintPlayback();
  function fail(){if(seq===RV.seq){$("rvError").hidden=false;$("rvError").textContent="Không đọc được video trong kho. Hãy thử bản khác."; $("rvUse").disabled=true}}
  try{
    const blob=await PSVault.blob(v.id);if(seq!==RV.seq)return;
    if(!blob){fail();return}
    p.onerror=fail;
    p.onloadeddata=()=>{if(seq===RV.seq){$("rvError").hidden=true;$("rvPlay").disabled=$("rvSeek").disabled=false;paintPlayback();if(resume)p.play().catch(()=>{})}};
    p.onplay=p.onpause=p.ontimeupdate=p.onloadedmetadata=()=>{if(seq===RV.seq)paintPlayback()};
    RV.url=URL.createObjectURL(blob);p.src=RV.url;$("rvFull").disabled=false;updateUse();
    audioBars(blob,seq);
  }catch{fail()}
}
function afterUse(n){
  if(!rvOpen()||n!==RV.n)return;
  if(!$("autoNext").checked){renderRv();return}
  const a=live.items,start=a.findIndex(x=>x.n===n);
  const next=[...a.slice(start+1),...a.slice(0,start)].find(x=>x.status==="review" && playable(x));
  if(next)studioReview(next.n,RV.queue);
  else {openPane("run");if(flt==="rv")$("bAll").click()}
}
$("rvUse").onclick=async()=>{
  if(RV.busy||$("rvUse").disabled)return;
  const n=RV.n,vid=RV.id;
  $("rvPlayer").pause();RV.busy=true;renderRv();
  let success=false;
  try{
    await send("pick",{n,vid});success=true;notice("Đã lưu clip cho câu "+n+".");
    if(RV.n===n)RV.saved=vid;
  }catch(err){notice(err.message)}
  finally{RV.busy=false;renderRv()}
  if(success)afterUse(n);
};
$("rvRegen").onclick=()=>askRegen(RV.n,null);
$("rvPrev").onclick=()=>moveReview(-1);
$("rvNext").onclick=()=>moveReview(1);
$("bPickQ").onclick=()=>studioReview(live?.waitForScene?.source??null,true);
function studioKey(e){
  if(e.altKey||e.ctrlKey||e.metaKey||e.target.matches("input,select,textarea"))return false;
  if(/^[1-5]$/.test(e.key))document.querySelector('.take[data-j="'+(+e.key-1)+'"]')?.click();
  else if(e.key==="ArrowLeft"||e.key==="ArrowRight")moveReview(e.key==="ArrowLeft"?-1:1);
  else if(e.code==="Space"&&!e.target.closest("button"))togglePlayback();
  else return false;
  e.preventDefault();return true;
}

$("pkClose").onclick = pkClose; $("pkBg").onclick = pkClose;
$("pkRegen").onclick = pkRegen; $("pkHist").onclick = () => { const n = pk && pk.n; pkClose(); if (n != null) openVers(n); }; $("pkNext").onclick = () => pkNext();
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
  if (num) palRows.push({ ic: "#", t: "Đi tới câu " + num.n + ": " + num.text, go: () => { const k = items.indexOf(num); run("select", { k }); if (num.status === "review") studioReview(num.n,true); } });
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
  if ($("linePanel").open) return;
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
  if (rvOpen() && $("verModal").hidden && !pk && studioKey(e)) return;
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
  if ($("linePanel").open || e.target.closest("input,textarea,select,[contenteditable]") || !$("palette").hidden) return;   // giữ menu chuột phải mặc định khi đang gõ chữ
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
  if ($("linePanel").open || e.target.closest("button,summary,label") || e.code !== "Space" || rvOpen() || typingNow() || !$("palette").hidden || (pk && !$("pickSheet").hidden)) return;
  e.preventDefault();
  if (!e.repeat && !wh) wheelOpen(mouseXY[0], mouseXY[1], "key");
}, true);
document.addEventListener("keyup", (e) => {
  if (e.code !== "Space" || !wh || wh.how !== "key") return;
  e.preventDefault(); if (wh.sel >= 0) wheelRun(); else $("wHint").textContent = "rê chuột rồi bấm · Esc để đóng", wh.how = "mouse";
}, true);
