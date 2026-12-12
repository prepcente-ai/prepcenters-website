(function () {
  var b = document.getElementById("burger"), m = document.getElementById("mnav");
  if (b && m) b.addEventListener("click", function () { var o = m.classList.toggle("open"); b.setAttribute("aria-expanded", o); });
  document.querySelectorAll(".dd__btn").forEach(function (x) {
    x.addEventListener("click", function () { var d = x.parentNode, o = d.classList.toggle("open"); x.setAttribute("aria-expanded", o); });
  });
  document.addEventListener("click", function (e) { document.querySelectorAll(".dd.open").forEach(function (d) { if (!d.contains(e.target)) d.classList.remove("open"); }); });
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (es) { es.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add("in"); io.unobserve(x.target); } }); }, { rootMargin: "0px 0px -8% 0px" });
    document.querySelectorAll(".rv").forEach(function (el) { io.observe(el); });
  } else document.querySelectorAll(".rv").forEach(function (el) { el.classList.add("in"); });
  /* hero label: tick the steps one by one */
  var items = document.querySelectorAll(".checks li");
  if (items.length) {
    var i = 0, reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduce) items.forEach(function (li) { li.classList.add("on"); });
    else (function tick() {
      if (i < items.length) { items[i].classList.add("on"); i++; setTimeout(tick, 900); }
      else setTimeout(function () { items.forEach(function (li) { li.classList.remove("on"); }); i = 0; setTimeout(tick, 700); }, 2600);
    })();
  }
  /* quote form -> WhatsApp message (and email link as backup) */
  document.querySelectorAll(".qf").forEach(function (f) {
    var err = f.querySelector(".qf__err");
    f.addEventListener("input", function () { if (err) err.textContent = ""; });
    f.addEventListener("submit", function (e) {
      e.preventDefault();
      var d = new FormData(f), name = (d.get("name") || "").trim(), contact = (d.get("email") || "").trim(), phone = (d.get("phone") || "").trim();
      var svcs = d.getAll("services");
      if (!name) { err.textContent = "Please enter your name."; return; }
      if (!contact && !phone) { err.textContent = "Please add your email or WhatsApp number so we can reply."; return; }
      if (!svcs.length) { err.textContent = "Please choose at least one service."; return; }
      var msg = ["Hi Prep Centers, I'd like a quote.", "Name: " + name, contact ? "Email: " + contact : "", phone ? "Phone/WhatsApp: " + phone : "",
        d.get("model") ? "Business model: " + d.get("model") : "", d.get("volume") ? "Monthly volume: " + d.get("volume") : "",
        "Services: " + svcs.join(", "), d.get("message") ? "Details: " + d.get("message") : ""].filter(Boolean).join("\n");
      try { if (window.gtag) gtag("event", "generate_lead", { method: "quote_form" }); } catch (x) {}
      window.open("https://wa.me/" + window.PC_WA + "?text=" + encodeURIComponent(msg), "_blank", "noopener");
      var mail = f.querySelector(".qf__mail");
      if (mail) { mail.href = "mailto:" + window.PC_EMAIL + "?subject=" + encodeURIComponent("Quote request: " + name) + "&body=" + encodeURIComponent(msg); mail.hidden = false; }
    });
  });
})();
