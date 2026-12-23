// Podcast Studio - KHO LƯU TRỮ TẠM các phiên bản clip v2.0
// IndexedDB trong origin của extension (chrome-extension://...): dùng chung giữa service worker (ghi) và side panel (xem/chọn).
// Không phụ thuộc tab Vids: chuyển tab, đóng panel, khởi động lại Chrome/extension vẫn còn. Mọi bản thử, kể cả bản bị loại, đều được giữ.
// Store "meta": { id, proj, n, attempt, ts, prompt, hint, strategy, shot, slot, sec, size, mime, grade, score, codes, issues, checks, M, picked, disk }
// Store "blobs": { id, blob }
(function (root) {
  "use strict";
  const DB = "ps_vault", VER = 1;
  let _db = null;
  function open() {
    if (_db) return Promise.resolve(_db);
    return new Promise((res, rej) => {
      const rq = indexedDB.open(DB, VER);
      rq.onupgradeneeded = () => {
        const db = rq.result;
        if (!db.objectStoreNames.contains("meta")) {
          const m = db.createObjectStore("meta", { keyPath: "id" });
          m.createIndex("proj", "proj"); m.createIndex("proj_n", ["proj", "n"]);
        }
        if (!db.objectStoreNames.contains("blobs")) db.createObjectStore("blobs", { keyPath: "id" });
      };
      rq.onsuccess = () => { _db = rq.result; _db.onversionchange = () => { _db.close(); _db = null; }; res(_db); };
      rq.onerror = () => rej(rq.error);
    });
  }
  const tx = async (stores, mode, fn) => {
    const db = await open();
    return new Promise((res, rej) => {
      const t = db.transaction(stores, mode); let out;
      Promise.resolve(fn(t)).then((v) => { out = v; });
      t.oncomplete = () => res(out); t.onerror = () => rej(t.error); t.onabort = () => rej(t.error || new Error("abort"));
    });
  };
  const req = (r) => new Promise((res, rej) => { r.onsuccess = () => res(r.result); r.onerror = () => rej(r.error); });

  const V = {
    async put(meta, blob) {
      meta = Object.assign({ ts: Date.now() }, meta, { size: blob ? blob.size : meta.size || 0, mime: blob ? blob.type : meta.mime || "" });
      await tx(["meta", "blobs"], "readwrite", (t) => { t.objectStore("meta").put(meta); if (blob) t.objectStore("blobs").put({ id: meta.id, blob }); });
      return meta;
    },
    async patch(id, p) {
      return tx(["meta"], "readwrite", async (t) => {
        const st = t.objectStore("meta"), cur = await req(st.get(id));
        if (!cur) return null;
        const nx = Object.assign(cur, p); st.put(nx); return nx;
      });
    },
    async get(id) { return tx(["meta"], "readonly", (t) => req(t.objectStore("meta").get(id))); },
    async blob(id) { const r = await tx(["blobs"], "readonly", (t) => req(t.objectStore("blobs").get(id))); return r ? r.blob : null; },
    async list(proj, n) {
      const rows = await tx(["meta"], "readonly", (t) => {
        const st = t.objectStore("meta");
        if (proj != null && n != null) return req(st.index("proj_n").getAll([proj, n]));
        if (proj != null) return req(st.index("proj").getAll(proj));
        return req(st.getAll());
      });
      return (rows || []).sort((a, b) => a.ts - b.ts);
    },
    async remove(ids) {
      return tx(["meta", "blobs"], "readwrite", (t) => { for (const id of ids) { t.objectStore("meta").delete(id); t.objectStore("blobs").delete(id); } });
    },
    async clearAll() { return tx(["meta", "blobs"], "readwrite", (t) => { t.objectStore("meta").clear(); t.objectStore("blobs").clear(); }); },
    async usage() {
      const rows = await V.list();
      let est = null; try { est = navigator.storage && navigator.storage.estimate ? await navigator.storage.estimate() : null; } catch (_) {}
      return { count: rows.length, bytes: rows.reduce((a, r) => a + (r.size || 0), 0), quota: est ? est.quota : null };
    },
  };
  root.PSVault = V;
})(typeof self !== "undefined" ? self : this);
