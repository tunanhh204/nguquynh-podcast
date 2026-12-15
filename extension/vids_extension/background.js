// Service worker v2.0.0
// v2.0: KHO LƯU TRỮ TẠM (vault.js, IndexedDB của extension): nhận clip từ tab Vids theo từng mảnh base64, lưu mọi phiên bản;
//       đọc lại clip theo mảnh (để tab Vids rà soát / tải bản đã chọn); tự tải clip dạng liên kết khi tab không fetch được.
try { importScripts("vault.js"); } catch (e) { console.warn("[PS] không nạp được vault.js", e); }
// 1) Mọi file tên PodcastStudio_line_NNN.* được tự đưa vào Downloads/<thư mục>/line_NNN.*
// 2) Xác nhận file đã tải xong và có thật trên đĩa (để panel chỉ tích ✔ khi clip đã về máy)
// 3) Liệt kê clip đã tải trong thư mục (để đối chiếu trạng thái từng câu)
// Bấm icon trên thanh công cụ -> mở Side Panel bên phải
try { chrome.sidePanel.setPanelBehavior({ openPanelOnActionClick: true }); } catch (_) {}
chrome.runtime.onInstalled.addListener(() => { try { chrome.sidePanel.setPanelBehavior({ openPanelOnActionClick: true }); } catch (_) {} });

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const reEsc = (x) => String(x).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");   // escape ký tự đặc biệt khi ghép tên thư mục vào regex
const epOf = (x) => String(x || "").replace(/[^A-Za-z0-9_-]/g, "").slice(0, 24);          // tên thư mục tập: chỉ chữ/số/_/- (Chrome từ chối dấu)
const getFolder = async () => {                                                          // v2.3.19: Downloads/PodcastVideo/<TAP3>/line_NNN.mp4
  const d = await chrome.storage.local.get("ps_episode"), ep = epOf(d.ps_episode);
  return "PodcastVideo" + (ep ? "/" + ep : "");
};
const rePath = (f) => String(f).split("/").map(reEsc).join("[\\\\/]");

const WANT = new Map();   // url -> tên file mong muốn cho lệnh 'dl'
chrome.downloads.onDeterminingFilename.addListener((item, suggest) => {
  const base = (item.filename || "").split(/[\\/]/).pop();
  const want = WANT.get(item.url) || WANT.get(item.finalUrl);
  if (want) { WANT.delete(item.url); suggest({ filename: want, conflictAction: /\.mp4$|\/_manifest\.json$/i.test(want) ? "overwrite" : "uniquify" }); return; }   // lệnh 'dl': giữ đúng tên đã yêu cầu
  const m = base.match(/PodcastStudio_(line_\d+)[^.\\/]*\.(mp4|webm|mov)$/i);   // v2.3.11: nhận mọi biến thể tên (có " (1)", dấu cách...), luôn đặt lại đúng line_NNN.ext và GHI ĐÈ nếu trùng
  if (!m) return false;                       // không phải file của mình -> không can thiệp
  getFolder().then((f) => suggest({ filename: f + "/" + m[1] + "." + m[2].toLowerCase(), conflictAction: "overwrite" }));
  return true;                                // trả lời bất đồng bộ
});

const search = (q) => new Promise((r) => chrome.downloads.search(q, r));

// ---- base64 <-> bytes (service worker không có FileReader/URL.createObjectURL cho blob lớn)
function b64ToU8(b64) { const bin = atob(b64), u8 = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i); return u8; }
function u8ToB64(u8) { let s = ""; for (let i = 0; i < u8.length; i += 0x8000) s += String.fromCharCode.apply(null, u8.subarray(i, i + 0x8000)); return btoa(s); }
const UP = new Map();     // id -> { meta, mime, parts[] } đang nhận dở
const TMP = new Map();    // key -> { blob, t } clip tải tạm (chưa vào kho)
const CH = 2 * 1024 * 1024;
async function sourceBlob(id) { const t = TMP.get(id); if (t) return t.blob; return self.PSVault ? PSVault.blob(id) : null; }
setInterval(() => { const now = Date.now(); for (const [k, v] of TMP) if (now - v.t > 10 * 60000) TMP.delete(k); for (const [k, v] of UP) if (now - v.t > 10 * 60000) UP.delete(k); }, 60000);

async function verify({ id, base, since, timeoutMs }) {
  const t0 = Date.now();
  let last = "", healed = false, healT = 0;
  while (Date.now() - t0 < (timeoutMs || 90000)) {
    let items;
    if (id != null) items = await search({ id });
    else items = await search({ filenameRegex: "[\\\\/](PodcastStudio_)?" + base + "( \\(\\d+\\))?\\.(mp4|webm|mov)$", startedAfter: since, orderBy: ["-startTime"], limit: 5 });
    const it = items && items[0];
    if (it && id == null && it.state === "complete" && !healed && /PodcastStudio_/i.test(it.filename.split(/[\\\\/]/).pop())) {
      // v2.3.10: file rơi ra NGOÀI thư mục với tên PodcastStudio_line_NNN: tải lại đúng chỗ + đúng tên (liên kết blob còn sống vài giây)
      healed = true; healT = Date.now();
      const f = await getFolder(), ext = (it.filename.match(/\.(mp4|webm|mov)$/i) || [, "mp4"])[1].toLowerCase();
      try {
        WANT.set(it.url, f + "/" + base + "." + ext);
        await new Promise((res, rej) => chrome.downloads.download({ url: it.url, filename: f + "/" + base + "." + ext, conflictAction: "overwrite", saveAs: false }, (did) => (chrome.runtime.lastError || !did ? rej(new Error((chrome.runtime.lastError && chrome.runtime.lastError.message) || "không tải lại được")) : res(did))));
        last = "đang đưa vào đúng thư mục"; await sleep(1200); continue;
      } catch (e) { return { ok: false, err: "File bị lưu ngoài thư mục (" + it.filename + ") và không tự đưa vào " + f + " được: " + e.message }; }
    }
    if (it && healed && /PodcastStudio_/i.test(it.filename.split(/[\\/]/).pop())) {   // bản lạc vẫn là bản mới nhất: chờ bản đúng chỗ, quá 12s thì báo lỗi rõ
      if (Date.now() - healT < 12000) { await sleep(700); continue; }
      return { ok: false, err: "File vẫn nằm ngoài thư mục PodcastVideo: " + it.filename };
    }
    if (it) {
      if (it.state === "complete") {
        if (it.exists === false) return { ok: false, err: "File đã tải nhưng không còn trên đĩa." };
        if ((it.fileSize || 0) < 20000) return { ok: false, err: "File tải về quá nhỏ (" + (it.fileSize || 0) + " byte)." };
        return { ok: true, path: it.filename, size: it.fileSize };
      }
      if (it.state === "interrupted") return { ok: false, err: "Tải bị gián đoạn: " + (it.error || "") };
      last = "đang tải";
    }
    await sleep(700);
  }
  return { ok: false, err: "Hết thời gian chờ Chrome tải xong file" + (last ? " (" + last + ")" : " (không thấy lượt tải nào)") + "." };
}

chrome.runtime.onMessage.addListener((msg, _s, sendResponse) => {
  if (!msg) return;
  if (msg.type === "folder") { chrome.storage.local.set({ ps_folder: "PodcastVideo", ps_episode: epOf(msg.episode) }, () => sendResponse({ ok: true })); return true; }
  if (msg.type === "dl") {
    getFolder().then((f) => (WANT.set(msg.url, f + "/" + msg.base + ".mp4"), chrome.downloads.download(
      { url: msg.url, filename: f + "/" + msg.base + ".mp4", conflictAction: "overwrite", saveAs: false },
      (id) => sendResponse(chrome.runtime.lastError ? { ok: false, err: chrome.runtime.lastError.message } : { ok: true, id }))));
    return true;
  }
  if (msg.type === "note") {   // v4.3: ghi chú nhỏ cho Podcast Studio (vd. Vids từ chối do điều khoản) vào cùng thư mục clip
    const url = "data:application/json;base64," + btoa(unescape(encodeURIComponent(msg.text || "{}")));
    getFolder().then((f) => (WANT.set(url, f + "/" + msg.base + ".json"), chrome.downloads.download(
      { url, filename: f + "/" + msg.base + ".json", conflictAction: msg.overwrite ? "overwrite" : "uniquify", saveAs: false },
      (id) => sendResponse(chrome.runtime.lastError ? { ok: false, err: chrome.runtime.lastError.message } : { ok: true, id }))));
    return true;
  }
  if (msg.type === "type") {   // gõ chữ vào ô đang focus bằng chrome.debugger (dự phòng khi dán thường thất bại)
    const tabId = _s && _s.tab && _s.tab.id;
    if (tabId == null) { sendResponse({ ok: false, err: "không rõ tab" }); return; }
    chrome.debugger.attach({ tabId }, "1.3", () => {
      const a = chrome.runtime.lastError;
      if (a && !/already attached/i.test(a.message)) { sendResponse({ ok: false, err: a.message }); return; }
      chrome.debugger.sendCommand({ tabId }, "Input.insertText", { text: msg.text }, () => {
        const e = chrome.runtime.lastError;
        chrome.debugger.detach({ tabId }, () => { void chrome.runtime.lastError; });
        sendResponse(e ? { ok: false, err: e.message } : { ok: true });
      });
    });
    return true;
  }
  if (msg.type === "click") {   // bấm chuột thật tại toạ độ (x, y) của tab gửi lệnh
    const tabId = _s && _s.tab && _s.tab.id;
    if (tabId == null) { sendResponse({ ok: false, err: "không rõ tab" }); return; }
    chrome.debugger.attach({ tabId }, "1.3", async () => {
      const a = chrome.runtime.lastError;
      if (a && !/already attached/i.test(a.message)) { sendResponse({ ok: false, err: a.message }); return; }
      const cmd = (m, p) => new Promise((r) => chrome.debugger.sendCommand({ tabId }, m, p, () => r(chrome.runtime.lastError ? chrome.runtime.lastError.message : "")));
      let e = await cmd("Input.dispatchMouseEvent", { type: "mouseMoved", x: msg.x, y: msg.y });
      e = e || await cmd("Input.dispatchMouseEvent", { type: "mousePressed", x: msg.x, y: msg.y, button: "left", clickCount: 1 });
      e = e || await cmd("Input.dispatchMouseEvent", { type: "mouseReleased", x: msg.x, y: msg.y, button: "left", clickCount: 1 });
      chrome.debugger.detach({ tabId }, () => { void chrome.runtime.lastError; });
      sendResponse(e ? { ok: false, err: e } : { ok: true });
    });
    return true;
  }
  if (msg.type === "keys") {   // gửi phím thật (mũi tên...) tới phần tử đang focus của tab
    const tabId = _s && _s.tab && _s.tab.id;
    if (tabId == null) { sendResponse({ ok: false, err: "không rõ tab" }); return; }
    const VK = { ArrowLeft: 37, ArrowRight: 39, ArrowUp: 38, ArrowDown: 40, Home: 36, End: 35 };
    chrome.debugger.attach({ tabId }, "1.3", async () => {
      const a = chrome.runtime.lastError;
      if (a && !/already attached/i.test(a.message)) { sendResponse({ ok: false, err: a.message }); return; }
      const cmd = (p) => new Promise((r) => chrome.debugger.sendCommand({ tabId }, "Input.dispatchKeyEvent", p, () => r(chrome.runtime.lastError ? chrome.runtime.lastError.message : "")));
      let e = "";
      for (let i = 0; i < Math.min(msg.times || 1, 40) && !e; i++) {
        const base = { key: msg.key, code: msg.key, windowsVirtualKeyCode: VK[msg.key] || 0, nativeVirtualKeyCode: VK[msg.key] || 0 };
        e = await cmd({ type: "rawKeyDown", ...base }) || await cmd({ type: "keyUp", ...base });
        await sleep(80);
      }
      chrome.debugger.detach({ tabId }, () => { void chrome.runtime.lastError; });
      sendResponse(e ? { ok: false, err: e } : { ok: true });
    });
    return true;
  }
  if (msg.type === "verify") { verify(msg).then(sendResponse); return true; }
  // ---- kho lưu trữ tạm
  if (msg.type === "vault:begin") { UP.set(msg.id, { meta: msg.meta, mime: msg.mime || "video/mp4", parts: [], t: Date.now() }); sendResponse({ ok: true }); return; }
  if (msg.type === "vault:chunk") {
    const u = UP.get(msg.id); if (!u) { sendResponse({ ok: false, err: "phiên tải lên đã hết hạn" }); return; }
    try { u.parts[msg.i] = b64ToU8(msg.b64); u.t = Date.now(); sendResponse({ ok: true }); } catch (e) { sendResponse({ ok: false, err: e.message }); }
    return;
  }
  if (msg.type === "vault:end") {
    const u = UP.get(msg.id); if (!u) { sendResponse({ ok: false, err: "phiên tải lên đã hết hạn" }); return; }
    UP.delete(msg.id);
    if (u.parts.some((x) => !x) || u.parts.length !== msg.count) { sendResponse({ ok: false, err: "thiếu mảnh dữ liệu (" + u.parts.length + "/" + msg.count + ")" }); return; }
    const blob = new Blob(u.parts, { type: u.mime });
    PSVault.put(u.meta, blob).then((m) => sendResponse({ ok: true, size: m.size }), (e) => sendResponse({ ok: false, err: "không ghi được vào kho: " + (e && e.message) }));
    return true;
  }
  if (msg.type === "vault:put") {    // lưu clip đang nằm trong TMP (đã tải bằng 'grab') vào kho, không cần truyền lại
    const t = TMP.get(msg.key); if (!t) { sendResponse({ ok: false, err: "không còn clip tạm" }); return; }
    PSVault.put(msg.meta, t.blob).then((m) => sendResponse({ ok: true, size: m.size }), (e) => sendResponse({ ok: false, err: e && e.message }));
    return true;
  }
  if (msg.type === "vault:patch") { PSVault.patch(msg.id, msg.patch || {}).then((m) => sendResponse({ ok: !!m }), (e) => sendResponse({ ok: false, err: e && e.message })); return true; }
  if (msg.type === "vault:read") {   // đọc một mảnh của clip (trong kho hoặc tạm) dạng base64
    sourceBlob(msg.id).then(async (b) => {
      if (!b) return sendResponse({ ok: false, err: "không có clip " + msg.id });
      const i = msg.i | 0, part = b.slice(i * CH, (i + 1) * CH);
      sendResponse({ ok: true, b64: u8ToB64(new Uint8Array(await part.arrayBuffer())), count: Math.ceil(b.size / CH), size: b.size, mime: b.type });
    }, (e) => sendResponse({ ok: false, err: e && e.message }));
    return true;
  }
  if (msg.type === "grab") {         // tab Vids không fetch được clip: service worker tải hộ (có quyền host), giữ tạm để rà soát
    fetch(msg.url, { credentials: "include" }).then(async (r) => {
      if (!r.ok) throw new Error("http " + r.status);
      const b = await r.blob(); if (b.size < 20000) throw new Error("file quá nhỏ");
      const key = "tmp_" + Date.now() + "_" + Math.random().toString(36).slice(2, 8);
      TMP.set(key, { blob: b, t: Date.now() }); sendResponse({ ok: true, key, size: b.size, mime: b.type });
    }).catch((e) => sendResponse({ ok: false, err: e.message }));
    return true;
  }
  if (msg.type === "tmp:drop") { TMP.delete(msg.key); sendResponse({ ok: true }); return; }
  if (msg.type === "list") {
    getFolder().then(async (f) => {
      const items = await search({ filenameRegex: "[\\\\/]" + rePath(f) + "[\\\\/]line_\\d+( \\(\\d+\\))?\\.(mp4|webm|mov)$", state: "complete", orderBy: ["-startTime"], limit: 1000 });
      const out = {};
      for (const it of items) {
        if (it.exists === false || (it.fileSize || 0) < 20000) continue;
        const n = +(it.filename.match(/line_(\d+)/) || [])[1];
        if (n && !out[n]) out[n] = { path: it.filename, size: it.fileSize };
      }
      sendResponse({ ok: true, files: out });
    });
    return true;
  }
});
