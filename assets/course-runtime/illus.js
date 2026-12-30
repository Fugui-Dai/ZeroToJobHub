/* ZeroToJobHub shared illustration lightbox script (supports static & dynamic inline figures). */
(function () {
  var lb = document.getElementById("ztjhIllusLb");
  var im = document.getElementById("ztjhIllusLbImg");
  var cp = document.getElementById("ztjhIllusLbCap");
  if (!lb || !im || !cp || lb.dataset.bound) return;
  lb.dataset.bound = "1";

  var cards = [];
  var idx = 0, scale = 1, tx = 0, ty = 0;
  var dragging = false, sx = 0, sy = 0, moved = false;

  var counter = document.createElement("div");
  counter.className = "ztjh-lb-counter";
  var prevBtn = document.createElement("button");
  prevBtn.type = "button"; prevBtn.className = "ztjh-lb-nav ztjh-lb-prev"; prevBtn.setAttribute("aria-label", "上一张"); prevBtn.textContent = "‹";
  var nextBtn = document.createElement("button");
  nextBtn.type = "button"; nextBtn.className = "ztjh-lb-nav ztjh-lb-next"; nextBtn.setAttribute("aria-label", "下一张"); nextBtn.textContent = "›";
  var hint = document.createElement("div");
  hint.className = "ztjh-lb-hint";
  hint.textContent = "滚轮/双击缩放 · 拖拽平移 · ←/→ 切换 · Esc 关闭";

  lb.appendChild(counter);
  lb.appendChild(prevBtn);
  lb.appendChild(nextBtn);
  lb.appendChild(hint);

  function getCards() {
    return [].slice.call(document.querySelectorAll("[data-ztjh-zoom]"));
  }
  function applyTransform() {
    im.style.transform = "translate3d(" + tx.toFixed(1) + "px," + ty.toFixed(1) + "px,0) scale(" + scale.toFixed(2) + ")";
    im.classList.toggle("is-zoomed", scale > 1.05);
  }
  function resetView() { scale = 1; tx = 0; ty = 0; applyTransform(); }
  function showAt(i) {
    cards = getCards();
    if (!cards.length) return;
    idx = (i + cards.length) % cards.length;
    var el = cards[idx];
    im.src = el.getAttribute("data-ztjh-zoom") || "";
    cp.textContent = el.getAttribute("data-ztjh-cap") || "";
    counter.textContent = (idx + 1) + " / " + cards.length;
    prevBtn.style.display = cards.length > 1 ? "" : "none";
    nextBtn.style.display = cards.length > 1 ? "" : "none";
    resetView();
    lb.classList.add("open");
  }
  function closeLb() {
    lb.classList.remove("open");
    im.src = "";
    resetView();
  }

  document.addEventListener("click", function (e) {
    var target = e.target && e.target.closest ? e.target.closest("[data-ztjh-zoom]") : null;
    if (!target || lb.contains(target)) return;
    cards = getCards();
    var i = cards.indexOf(target);
    if (i !== -1) showAt(i);
  });
  prevBtn.addEventListener("click", function (e) { e.stopPropagation(); showAt(idx - 1); });
  nextBtn.addEventListener("click", function (e) { e.stopPropagation(); showAt(idx + 1); });
  im.addEventListener("click", function (e) { e.stopPropagation(); });
  im.addEventListener("dblclick", function (e) {
    e.stopPropagation();
    if (scale > 1.1) resetView();
    else { scale = 2.1; applyTransform(); }
  });
  lb.addEventListener("wheel", function (e) {
    if (!lb.classList.contains("open")) return;
    e.preventDefault();
    var delta = e.deltaY < 0 ? 0.25 : -0.25;
    scale = Math.max(1, Math.min(3.5, scale + delta));
    if (scale <= 1.02) { tx = 0; ty = 0; }
    applyTransform();
  }, { passive: false });
  im.addEventListener("pointerdown", function (e) {
    if (scale <= 1.05) return;
    e.stopPropagation();
    dragging = true; moved = false; sx = e.clientX - tx; sy = e.clientY - ty;
    im.setPointerCapture && im.setPointerCapture(e.pointerId);
  });
  im.addEventListener("pointermove", function (e) {
    if (!dragging) return;
    moved = true; tx = e.clientX - sx; ty = e.clientY - sy; applyTransform();
  });
  im.addEventListener("pointerup", function () { dragging = false; });
  lb.addEventListener("click", function () {
    if (moved) { moved = false; return; }
    closeLb();
  });
  document.addEventListener("keydown", function (e) {
    if (!lb.classList.contains("open")) return;
    if (e.key === "Escape") closeLb();
    else if (e.key === "ArrowLeft" && cards.length > 1) showAt(idx - 1);
    else if (e.key === "ArrowRight" && cards.length > 1) showAt(idx + 1);
  });
})();
