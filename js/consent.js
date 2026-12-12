/* Cookie consent + Google Analytics 4 for prepcenters.co.uk and blog.prepcenters.co.uk.
   GA loads only after the visitor clicks Accept. The choice is kept in a cookie shared by both sites. */
(function(){
  var ID = window.PC_GA || "";
  var NAME = "pc_consent";
  var DOM = /prepcenters\.co\.uk$/.test(location.hostname) ? ";domain=.prepcenters.co.uk" : "";
  function get(){ var m = document.cookie.match(/(?:^|; )pc_consent=([^;]*)/); return m ? m[1] : null; }
  function set(v){ document.cookie = NAME + "=" + v + ";path=/;max-age=" + (v ? 31536000 : 0) + DOM + ";SameSite=Lax;Secure"; }
  function loadGA(){
    if(!ID || window.__pcGA) return; window.__pcGA = 1;
    var s = document.createElement("script"); s.async = 1;
    s.src = "https://www.googletagmanager.com/gtag/js?id=" + ID;
    document.head.appendChild(s);
    window.dataLayer = window.dataLayer || [];
    window.gtag = function(){ dataLayer.push(arguments); };
    gtag("js", new Date());
    gtag("config", ID, { anonymize_ip: true, cookie_domain: "auto", site_section: /^blog\./.test(location.hostname) ? "blog" : "main" });
  }
  var bar;
  function hide(){ if(bar){ bar.remove(); bar = null; } }
  function show(){
    if(bar || !ID) return;
    bar = document.createElement("div");
    bar.className = "ck"; bar.setAttribute("role","dialog"); bar.setAttribute("aria-label","Cookie choice");
    bar.innerHTML = '<p>We use Google Analytics cookies to see how visitors use our sites, only if you allow it. <a href="https://prepcenters.co.uk/privacy-policy/#cookies">Privacy policy</a></p>' +
      '<div class="ck__btns"><button type="button" class="ck__no">Reject</button><button type="button" class="ck__yes">Accept</button></div>';
    document.body.appendChild(bar);
    bar.querySelector(".ck__yes").onclick = function(){ set("yes"); hide(); loadGA(); };
    bar.querySelector(".ck__no").onclick = function(){ set("no"); hide(); };
  }
  /* Lead events: sent only when GA is loaded. No names, phones or emails are sent. */
  function track(name, params){ try{ if(window.__pcGA && window.gtag) gtag("event", name, params || {}); }catch(e){} }
  window.pcTrack = track;
  function pageName(){ return location.hostname.replace(/^www\./,"") + location.pathname; }
  document.addEventListener("click", function(e){
    var a = e.target.closest && e.target.closest("a[href]");
    if(!a) return;
    var h = a.getAttribute("href") || "";
    if(/wa\.me\//.test(h)) track("whatsapp_click", { page: pageName(), link_text: (a.textContent||"").trim().slice(0,40) });
    else if(/^mailto:/.test(h)) track("email_click", { page: pageName() });
    else if(/^tel:/.test(h)) track("phone_click", { page: pageName() });
    else if(/#quote|\/order\/|\/contact\//.test(h)) track("quote_button_click", { page: pageName(), target: h.replace(/^https?:\/\/[^/]+/,"") });
    else if(/blog\.prepcenters\.co\.uk/.test(h) && !/^blog\./.test(location.hostname)) track("blog_link_click", { page: pageName() });
  }, true);
  var c = get();
  if(c === "yes") loadGA(); else if(c !== "no") show();
  document.addEventListener("click", function(e){
    var a = e.target.closest && e.target.closest("[data-cookie-settings]");
    if(a){ e.preventDefault(); set(""); show(); }
  });
})();
