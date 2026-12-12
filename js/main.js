(function () {
  var $ = function (s, r) { return (r || document).querySelector(s); }, $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  /* menu */
  var b = $("#burger"), m = $("#mnav");
  if (b && m) b.addEventListener("click", function () { var o = m.classList.toggle("open"); b.setAttribute("aria-expanded", o); });
  $$(".dd__btn").forEach(function (x) { x.addEventListener("click", function () { var o = x.parentNode.classList.toggle("open"); x.setAttribute("aria-expanded", o); }); });
  document.addEventListener("click", function (e) { $$(".dd.open").forEach(function (d) { if (!d.contains(e.target)) d.classList.remove("open"); }); });
  /* header + progress */
  var hd = $("#hd"), prog = $(".prog");
  function onScroll() {
    var y = window.scrollY, h = document.documentElement.scrollHeight - innerHeight;
    if (hd) hd.classList.toggle("scrolled", y > 30);
    if (prog) prog.style.transform = "scaleX(" + (h > 0 ? y / h : 0) + ")";
    journey();
  }
  addEventListener("scroll", onScroll, { passive: true });
  /* reveal */
  if ("IntersectionObserver" in window && !reduce) {
    var io = new IntersectionObserver(function (es) { es.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add("in"); io.unobserve(x.target); } }); }, { rootMargin: "0px 0px -8% 0px" });
    $$(".rv").forEach(function (el, i) { el.style.transitionDelay = (el.dataset.d || 0) + "ms"; io.observe(el); });
  } else $$(".rv").forEach(function (el) { el.classList.add("in"); });
  /* card glow follows the mouse */
  $$(".scard").forEach(function (c) {
    c.addEventListener("pointermove", function (e) { var r = c.getBoundingClientRect(); c.style.setProperty("--mx", (e.clientX - r.left) + "px"); c.style.setProperty("--my", (e.clientY - r.top) + "px"); });
  });
  /* conveyor: boxes get a label after passing the scanner */
  var boxes = $$(".belt__box"), scanner = $(".scanner");
  if (boxes.length && scanner && !reduce) (function loop() {
    var s = scanner.getBoundingClientRect(), mid = s.left + s.width / 2;
    boxes.forEach(function (bx) { var r = bx.getBoundingClientRect(); bx.classList.toggle("lbl", r.left + r.width / 2 > mid); });
    requestAnimationFrame(loop);
  })();
  /* 3D cube: spins by itself; drag it in any direction and it keeps turning that way */
  var scene = $(".scene"), cube = $(".cube");
  if (scene && cube && window.DOMMatrix) {
    cube.classList.add("js");
    var M = new DOMMatrix().rotate(-22, 0, 0), drag = false, lx = 0, ly = 0, ax = 0, ay = 1, speed = reduce ? 0 : 0.3, last = 0;
    var spin = function (x, y, deg) { M = new DOMMatrix().rotateAxisAngle(x, y, 0, deg).multiply(M); cube.style.transform = M.toString(); };
    (function tick() {
      if (!drag) {
        if (speed > 0.3) speed *= 0.97; else { speed += (0.3 - speed) * 0.02; ax += (0 - ax) * 0.01; ay += (1 - ay) * 0.01; }
        if (speed > 0.001) spin(ax, ay, speed);
      }
      requestAnimationFrame(tick);
    })();
    scene.addEventListener("pointerdown", function (e) { drag = true; lx = e.clientX; ly = e.clientY; last = performance.now(); scene.classList.add("dragging"); try { scene.setPointerCapture(e.pointerId); } catch (x) {} });
    scene.addEventListener("pointermove", function (e) {
      if (!drag) return;
      var dx = e.clientX - lx, dy = e.clientY - ly, d = Math.sqrt(dx * dx + dy * dy); lx = e.clientX; ly = e.clientY;
      if (d < 0.5) return;
      var now = performance.now(), dt = Math.max(8, now - last); last = now;
      ax = -dy / d; ay = dx / d;                 /* turn around the axis at right angles to the drag */
      spin(ax, ay, d * 0.6);
      speed = Math.min(12, d * 0.6 * 16 / dt);   /* flick speed carries on after release */
    });
    var end = function () { if (!drag) return; drag = false; scene.classList.remove("dragging"); if (performance.now() - last > 120) speed = 0.3; };
    scene.addEventListener("pointerup", end); scene.addEventListener("pointercancel", end);
  }
  /* reviews slider: auto-plays, arrows and dots */
  $$(".rs").forEach(function (rs) {
    var tr = $(".rs__track", rs), dots = $$(".rs__dot", rs), slides = $$(".rev", tr), i = 0, timer;
    function go(n) { i = (n + slides.length) % slides.length; tr.scrollTo({ left: slides[i].offsetLeft - tr.offsetLeft, behavior: "smooth" }); dots.forEach(function (d, k) { d.classList.toggle("on", k === i); }); }
    function auto() { clearInterval(timer); if (!reduce) timer = setInterval(function () { go(i + 1); }, 4500); }
    $$(".rs__btn", rs).forEach(function (b) { b.addEventListener("click", function () { go(i + (+b.dataset.dir)); auto(); }); });
    dots.forEach(function (d, k) { d.addEventListener("click", function () { go(k); auto(); }); });
    tr.addEventListener("scroll", function () { var best = 0, bd = 1e9; slides.forEach(function (s, k) { var dd = Math.abs(s.offsetLeft - tr.offsetLeft - tr.scrollLeft); if (dd < bd) { bd = dd; best = k; } }); i = best; dots.forEach(function (d, k) { d.classList.toggle("on", k === i); }); }, { passive: true });
    rs.addEventListener("pointerenter", function () { clearInterval(timer); }); rs.addEventListener("pointerleave", auto);
    if (dots[0]) dots[0].classList.add("on"); auto();
  });
  /* journey: box travels through stations as you scroll */
  var J = $(".journey"), steps = $$(".jstep"), stops = $$(".jstop"), fill = $(".jpath__fill"), jbox = $(".jbox"), jst = $("#jstate");
  var labels = ["Waiting at supplier", "Received and counted", "Checked: no damage", "FNSKU labelled", "Packed in cartons", "On its way to Amazon"];
  function journey() {
    if (!J || !steps.length) return;
    var active = 0;
    steps.forEach(function (s, i) { var r = s.getBoundingClientRect(); if (r.top < innerHeight * 0.6) active = i; });
    var rect = J.getBoundingClientRect(), p = Math.min(1, Math.max(0, (innerHeight * 0.6 - rect.top) / rect.height));
    steps.forEach(function (s, i) { s.classList.toggle("on", i === active); });
    stops.forEach(function (s, i) { s.classList.toggle("on", i <= active); });
    var pct = active / (stops.length - 1);
    if (fill) fill.style.width = (pct * 100) + "%";
    if (jbox) { jbox.style.left = (12 + pct * 76) + "%"; jbox.classList.toggle("lbl", active >= 3); }
    if (jst) jst.textContent = labels[Math.min(active + 1, labels.length - 1)];
  }
  onScroll();
  /* quote / order form */
  $$(".qf").forEach(function (f) {
    var err = $(".qf__err", f), btn = $("button[type=submit]", f);
    function mode() { var o = f.querySelector("input[name=kind]:checked"); var isOrder = o && o.value === "order"; f.classList.toggle("is-order", isOrder); if (btn) btn.textContent = isOrder ? "Send my order on WhatsApp" : "Send my quote request on WhatsApp"; }
    f.addEventListener("change", mode); mode();
    f.addEventListener("input", function () { if (err) err.textContent = ""; });
    f.addEventListener("submit", function (e) {
      e.preventDefault();
      var d = new FormData(f), name = (d.get("name") || "").trim(), mail = (d.get("email") || "").trim(), phone = (d.get("phone") || "").trim(), svcs = d.getAll("services"), isOrder = d.get("kind") === "order";
      if (!name) { err.textContent = "Please enter your name."; return; }
      if (!mail && !phone) { err.textContent = "Please add your email or WhatsApp number so we can reply."; return; }
      if (!svcs.length) { err.textContent = "Please choose at least one service."; return; }
      if (isOrder && !(d.get("units") || "").trim()) { err.textContent = "Please add how many units are coming."; return; }
      var msg = [isOrder ? "Hi Prep Centers, I'd like to book an order." : "Hi Prep Centers, I'd like a quote.", "Name: " + name, mail ? "Email: " + mail : "", phone ? "Phone/WhatsApp: " + phone : "",
        d.get("location") ? "Warehouse: " + d.get("location") : "", d.get("model") ? "Business model: " + d.get("model") : "", d.get("volume") ? "Monthly volume: " + d.get("volume") : "",
        isOrder && d.get("skus") ? "SKUs: " + d.get("skus") : "", isOrder && d.get("units") ? "Units: " + d.get("units") : "", isOrder && d.get("cartons") ? "Cartons/pallets: " + d.get("cartons") : "",
        isOrder && d.get("eta") ? "Arriving: " + d.get("eta") : "", isOrder && d.get("from") ? "Shipping from: " + d.get("from") : "",
        "Services: " + svcs.join(", "), d.get("message") ? "Details: " + d.get("message") : ""].filter(Boolean).join("\n");
      try { if (window.gtag) gtag("event", "generate_lead", { method: isOrder ? "order_form" : "quote_form" }); } catch (x) {}
      window.open("https://wa.me/" + window.PC_WA + "?text=" + encodeURIComponent(msg), "_blank", "noopener");
      var ml = $(".qf__mail", f);
      if (ml) { ml.href = "mailto:" + window.PC_EMAIL + "?subject=" + encodeURIComponent((isOrder ? "Order: " : "Quote request: ") + name) + "&body=" + encodeURIComponent(msg); ml.hidden = false; }
    });
  });
})();
