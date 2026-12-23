/* Giao diện sáng/tối cho side panel. Chỉ đổi hiển thị, nhớ lựa chọn trong localStorage. Không đụng logic. */
(function () {
  var KEY = "ps_ui_theme", root = document.documentElement, t = "light";
  try { t = localStorage.getItem(KEY) === "dark" ? "dark" : "light"; } catch (e) {}
  root.dataset.theme = t;                      // đặt ngay trong <head> để không bị nháy màu
  function paint(btn) {
    var light = root.dataset.theme === "light";
    btn.innerHTML = studioIcon(light ? "sun" : "moon") + "<span>Giao diện</span><em>" + (light ? "Sáng" : "Tối") + "</em>";
    btn.title = light ? "Chuyển sang giao diện tối" : "Chuyển sang giao diện sáng";
    btn.setAttribute("aria-label", btn.title);
  }
  document.addEventListener("DOMContentLoaded", function () {
    var top = document.querySelector(".top");          // đổ viền header khi cuộn để nội dung không đè lên tên thương hiệu
    if (top) { var on = function () { top.classList.toggle("scrolled", window.scrollY > 4); }; window.addEventListener("scroll", on, { passive: true }); on(); }
    var btn = document.getElementById("themeBtn");
    if (!btn) return;
    paint(btn);
    btn.addEventListener("click", function () {
      root.dataset.theme = root.dataset.theme === "light" ? "dark" : "light";
      try { localStorage.setItem(KEY, root.dataset.theme); } catch (e) {}
      paint(btn);
    });
  });
})();
