// Podcast Studio v1.3.4 - chạy trong "MAIN world" của trang Vids.
// Khi content script "lên đạn" (arm), mọi lần trang mở hộp thoại chọn file sẽ được thay bằng việc đưa thẳng ảnh khung đầu vào ô file,
// nhờ vậy không cần thao tác thật của người dùng để mở hộp thoại hệ thống.
(() => {
  if (window.__ps_main) return; window.__ps_main = true;
  let pending = null;
  const mk = (url, name) => {
    const [head, b64] = url.split(","); const mime = (head.match(/:(.*?);/) || [])[1] || "image/png";
    const bin = atob(b64), u8 = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
    return new File([u8], name || "frame.png", { type: mime });
  };
  window.addEventListener("message", (e) => {
    const d = e.data; if (e.source !== window || !d || !d.__ps) return;
    if (d.__ps === "arm") { try { pending = { file: mk(d.url, d.name), until: Date.now() + (d.ms || 20000) }; } catch (_) { pending = null; } }
    if (d.__ps === "disarm") pending = null;
  });
  const live = () => pending && Date.now() < pending.until;
  const done = () => { pending = null; window.postMessage({ __ps: "delivered" }, "*"); };
  const deliver = (inp) => {
    if (!live()) return false;
    const dt = new DataTransfer(); dt.items.add(pending.file);
    inp.files = dt.files;
    inp.dispatchEvent(new Event("input", { bubbles: true }));
    inp.dispatchEvent(new Event("change", { bubbles: true }));
    done(); return true;
  };
  const oc = HTMLInputElement.prototype.click;
  HTMLInputElement.prototype.click = function () { if (this.type === "file" && deliver(this)) return; return oc.apply(this, arguments); };
  if (HTMLInputElement.prototype.showPicker) {
    const os = HTMLInputElement.prototype.showPicker;
    HTMLInputElement.prototype.showPicker = function () { if (this.type === "file" && deliver(this)) return; return os.apply(this, arguments); };
  }
  document.addEventListener("click", (e) => {
    const t = e.target;
    if (t && t.tagName === "INPUT" && t.type === "file" && live() && deliver(t)) { e.preventDefault(); e.stopImmediatePropagation(); }
  }, true);
  if (window.showOpenFilePicker) {
    const o = window.showOpenFilePicker;
    window.showOpenFilePicker = async function (...a) {
      if (live()) { const f = pending.file; done(); return [{ kind: "file", name: f.name, getFile: async () => f }]; }
      return o.apply(this, a);
    };
  }
})();
