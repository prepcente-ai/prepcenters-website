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
    /* replays every time a card comes into view, scrolling down or back up */
    var io = new IntersectionObserver(function (es) { es.forEach(function (x) { x.target.classList.toggle("in", x.isIntersecting); }); }, { rootMargin: "0px 0px -6% 0px" });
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
      try { if (window.pcTrack) pcTrack("generate_lead", { method: isOrder ? "order_form" : "quote_form", page: location.hostname + location.pathname }); } catch (x) {}
      window.open("https://wa.me/" + window.PC_WA + "?text=" + encodeURIComponent(msg), "_blank", "noopener");
      var ml = $(".qf__mail", f);
      if (ml) { ml.href = "mailto:" + window.PC_EMAIL + "?subject=" + encodeURIComponent((isOrder ? "Order: " : "Quote request: ") + name) + "&body=" + encodeURIComponent(msg); ml.hidden = false; }
    });
  });
  /* light green glow that follows the cursor (like amazioo.com) */
  if (!reduce) {
    var fx = document.createElement("canvas"), DPR = Math.min(2, window.devicePixelRatio || 1);
    fx.className = "bgfx"; fx.setAttribute("aria-hidden", "true"); document.body.appendChild(fx);
    var fc = fx.getContext("2d"), FW, FH, bubbles = [], px = null, py = null, running = false, prev = 0;
    var fit = function () { FW = innerWidth; FH = innerHeight; fx.width = FW * DPR; fx.height = FH * DPR; fc.setTransform(DPR, 0, 0, DPR, 0, 0); };
    fit(); addEventListener("resize", fit);
    var spawn = function (cx, cy, force) {
      if (force || px === null || Math.hypot(cx - px, cy - py) > 40) {
        px = cx; py = cy;
        bubbles.push({ x: cx + (Math.random() - .5) * 26, y: cy + 30 + Math.random() * 20, r: 26 + Math.random() * 20, R: 100 + Math.random() * 80, life: 0, max: 1400 + Math.random() * 600, drift: (Math.random() - .5) * 20 });
        if (bubbles.length > 40) bubbles.shift();
        if (!running) { running = true; requestAnimationFrame(tick); }
      }
    };
    var tick = function (ts) {
      var dt = prev ? Math.min(50, ts - prev) : 16; prev = ts;
      fc.clearRect(0, 0, FW, FH);
      bubbles = bubbles.filter(function (b) { return (b.life += dt) < b.max; });
      bubbles.forEach(function (b) {
        var k = b.life / b.max, ease = 1 - Math.pow(1 - k, 3), r = b.r + (b.R - b.r) * ease, y = b.y - 60 * ease, x = b.x + b.drift * ease;
        var a = Math.sin(Math.PI * Math.min(1, k * 1.15)) * 0.3, g = fc.createRadialGradient(x, y, 0, x, y, r);
        g.addColorStop(0, "rgba(132,223,92," + a + ")"); g.addColorStop(.55, "rgba(132,223,92," + (a * .45) + ")"); g.addColorStop(1, "rgba(132,223,92,0)");
        fc.fillStyle = g; fc.beginPath(); fc.arc(x, y, r, 0, 7); fc.fill();
      });
      if (bubbles.length) requestAnimationFrame(tick); else { running = false; prev = 0; }
    };
    document.addEventListener("pointermove", function (e) { if (e.pointerType === "mouse") spawn(e.clientX, e.clientY); }, { passive: true });
    document.addEventListener("touchstart", function (e) { var t = e.touches[0]; if (t) { spawn(t.clientX, t.clientY, true); spawn(t.clientX + 20, t.clientY - 10, true); } }, { passive: true });
    document.addEventListener("touchmove", function (e) { var t = e.touches[0]; if (t) spawn(t.clientX, t.clientY); }, { passive: true });
  }
})();

/* Blog: topic filter, search, TOC highlight */
(function(){
  var grid=document.getElementById('bgrid'); if(grid){
    var cards=[].slice.call(grid.querySelectorAll('.bcard')),q=document.getElementById('bq'),cnt=document.getElementById('bcount'),empty=document.getElementById('bempty'),topic='all';
    function run(){var t=(q&&q.value||'').trim().toLowerCase(),n=0;cards.forEach(function(c){var ok=(topic==='all'||c.dataset.topic===topic)&&(!t||c.dataset.text.indexOf(t)>-1);c.hidden=!ok;if(ok){n++;c.classList.add('in')}});if(cnt)cnt.textContent=n;if(empty)empty.hidden=n>0}
    document.querySelectorAll('.bchip').forEach(function(b){b.addEventListener('click',function(){document.querySelectorAll('.bchip').forEach(function(x){x.classList.remove('is-on')});b.classList.add('is-on');topic=b.dataset.filter;run()})});
    if(q)q.addEventListener('input',run);
  }
  var links=[].slice.call(document.querySelectorAll('.btoc a'));
  if(links.length&&'IntersectionObserver' in window){
    var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){links.forEach(function(a){a.classList.toggle('is-on',a.getAttribute('href')==='#'+e.target.id)})}})},{rootMargin:'-20% 0px -70% 0px'});
    links.forEach(function(a){var h=document.getElementById(a.getAttribute('href').slice(1));if(h)io.observe(h)});
  }
})();
