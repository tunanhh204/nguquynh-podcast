// v2.3.16: trang xem clip trong tab riêng (Side Panel của Chrome không cho phép toàn màn hình video)
(async () => {
  const id = new URLSearchParams(location.search).get("id"), v = document.getElementById("v"), msg = document.getElementById("msg");
  try {
    const b = id && await PSVault.blob(id);
    if (!b) throw new Error("Không còn dữ liệu clip trong kho.");
    v.src = URL.createObjectURL(b); v.hidden = false; msg.remove();
    document.getElementById("ttl").textContent = "Clip " + id.split("_").slice(1, 3).join(" · bản ") + " · bấm F hoặc nút bên phải để toàn màn hình";
  } catch (e) { msg.textContent = e.message; }
  const fs = () => { if (document.fullscreenElement) document.exitFullscreen(); else document.documentElement.requestFullscreen().catch(() => {}); };
  document.getElementById("fs").onclick = fs;
  addEventListener("keydown", (e) => { if (e.key === "f" || e.key === "F") fs(); if (e.key === " ") { e.preventDefault(); v.paused ? v.play() : v.pause(); } });
})();
