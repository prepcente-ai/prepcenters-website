#!/usr/bin/env python3
"""Build the Prep Centers UK static site. Run: python3 build.py
Pages are written as folders with index.html so URLs match the old WordPress site (/about/, /contact/, /<service-slug>/)."""
import json, html, datetime, shutil
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "src"
S = json.loads((SRC / "site.json").read_text())
SVCS = json.loads((SRC / "services.json").read_text())
BASE = S["base"].rstrip("/")
VER = datetime.date.today().strftime("%Y%m%d")
e = lambda x: html.escape(str(x), quote=True)
P = {n: (SRC / "partials" / f"{n}.html").read_text() for n in ("head", "header", "footer")}
LOGO = '<svg viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="14" fill="#101814"/><path d="M14 24l18-9 18 9v18l-18 9-18-9z" fill="none" stroke="#ff6a1a" stroke-width="4" stroke-linejoin="round"/><path d="M14 24l18 9 18-9M32 33v18" fill="none" stroke="#fff" stroke-width="4" stroke-linejoin="round"/></svg>'
WA = S["whatsapp"]
URLS = []

ORG = {"@context": "https://schema.org", "@type": "LocalBusiness", "name": S["name"], "url": BASE + "/", "email": S["email"], "telephone": S["phone"],
       "address": {"@type": "PostalAddress", "streetAddress": S["address"][0], "addressLocality": "London", "postalCode": "E17 6HN", "addressCountry": "GB"},
       "description": "Amazon FBA prep centre and 3PL fulfilment in London for UK and international ecommerce sellers.",
       "parentOrganization": {"@type": "Organization", "name": "Amazioo Limited", "url": "https://amazioo.com/"}}

nav_services = "".join(f'<a href="/{s["slug"]}/"><span class="code">{e(s["code"])}</span>{e(s["title"])}</a>' for s in SVCS)
foot_services = "".join(f'<li><a href="/{s["slug"]}/">{e(s["nav"])}</a></li>' for s in SVCS)

def render(path, title, desc, body, cls="", schema=None):
    canon = BASE + path
    robots = "noindex, nofollow" if S.get("noindex") else "index, follow, max-image-preview:large"
    out = P["head"] + P["header"] + body + P["footer"]
    rep = {"TITLE": e(title), "DESC": e(desc), "ROBOTS": robots, "CANON": canon, "VER": VER, "BODY": cls, "ORG": json.dumps(ORG),
           "LOGO": LOGO, "NAV_SERVICES": nav_services, "FOOT_SERVICES": foot_services, "EMAIL": S["email"], "PHONE": S["phone"],
           "PHONE_TEL": S["phone_tel"], "WA": WA, "ADDRESS": "<br>".join(e(a) for a in S["address"]), "YEAR": str(datetime.date.today().year)}
    for k, v in rep.items(): out = out.replace("{{" + k + "}}", v)
    if schema: out = out.replace("</body>", "".join(f'<script type="application/ld+json">{json.dumps(x)}</script>' for x in schema) + "</body>")
    f = ROOT / ("404.html" if path == "/404.html" else (path.strip("/") + "/index.html" if path != "/" else "index.html"))
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(out)
    if path != "/404.html": URLS.append(canon)

def svc_cards(skip=None):
    return "".join(f'''<a class="scard rv" href="/{s["slug"]}/"><div class="scard__top"><span class="code">{e(s["code"])}</span><span class="scard__n">0{i+1}</span></div>
<h3>{e(s["title"])}</h3><p>{e(s["desc"])}</p><span class="scard__go">Learn more →</span></a>''' for i, s in enumerate(SVCS) if s["slug"] != skip)

SERVICE_OPTS = ["FBA Prep", "FNSKU Labelling", "Pack & Ship", "Storage", "3PL Fulfilment", "FBM orders", "2-Step Dropshipping", "Returns"]
def quote_section(title="Get a free quote", sub="Tell us what you sell and how much. We reply with a clear per-unit price, usually within one working day."):
    opts = "".join(f'<label><input type="checkbox" name="services" value="{e(o)}">{e(o)}</label>' for o in SERVICE_OPTS)
    return f'''<section class="section" id="quote"><div class="wrap"><div class="quote rv">
<div class="quote__intro"><span class="tag tag--dark">Quote</span><h2>{e(title)}</h2><p>{e(sub)}</p>
<div class="quote__contact"><a href="https://wa.me/{WA}" target="_blank" rel="noopener"><span>WhatsApp</span>Message us</a><a href="mailto:{e(S["email"])}"><span>Email</span>{e(S["email"])}</a><a href="tel:{e(S["phone_tel"])}"><span>Phone</span>{e(S["phone"])}</a></div></div>
<form class="qf" novalidate>
<div class="qf__row"><label>Your name<input name="name" autocomplete="name" required></label><label>Email<input name="email" type="email" autocomplete="email"></label></div>
<div class="qf__row"><label>Phone or WhatsApp<input name="phone" type="tel" autocomplete="tel"></label>
<label>Business model<select name="model"><option value="">Choose one</option><option>Wholesale</option><option>Private label</option><option>Both</option><option>Other</option></select></label></div>
<label>Monthly units<select name="volume"><option value="">Choose a range</option><option>Just starting</option><option>Up to 500</option><option>500 to 1,000</option><option>1,000 to 2,500</option><option>Over 2,500</option></select></label>
<fieldset><legend>Services you need</legend><div class="qf__opts">{opts}</div></fieldset>
<label>Anything else?<textarea name="message" rows="3" placeholder="Products, where they ship from, any special prep"></textarea></label>
<p class="qf__err" role="alert"></p>
<button class="btn btn--accent btn--block" type="submit">Send my quote request on WhatsApp</button>
<p class="qf__note">Your details open in WhatsApp so you can check them before sending. <a class="qf__mail" hidden href="#">Prefer email? Send it by email instead.</a></p>
</form></div></div></section>'''

def faq_html(faqs):
    return '<div class="faq">' + "".join(f'<details class="rv"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faqs) + "</div>"
def faq_schema(faqs):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}

STEPS_HOME = [("Request a quote", "Tell us your products, monthly volume and the services you need. We reply with a clear per-unit price."),
              ("Ship to our warehouse", "Your supplier or freight forwarder delivers to our London warehouse. We confirm what arrived."),
              ("We prep your stock", "Quality checks, FNSKU labels, polybags and bundles, done to Amazon's rules."),
              ("Off to Amazon or your customers", "Tracked shipments to Amazon fulfilment centres, or orders picked and packed for your customers.")]
def steps_html(steps):
    return '<div class="steps">' + "".join(f'<div class="step rv"><div class="step__n">{i+1}</div><h3>{e(a)}</h3><p style="margin-top:8px">{e(b)}</p></div>' for i, (a, b) in enumerate(steps)) + "</div>"

IC = {"pin": '<path d="M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>',
      "tag": '<path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.5" cy="7.5" r="1.5"/>', "eye": '<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
      "box": '<path d="M3 7l9-4 9 4v10l-9 4-9-4z"/><path d="M3 7l9 4 9-4M12 11v10"/>', "chat": '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/>',
      "link": '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>'}
def ic(n): return f'<span class="why__ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{IC[n]}</svg></span>'
WHY = [("pin", "London warehouse", "A short trip from UK suppliers and ports, and close to Amazon's UK fulfilment network."),
       ("tag", "Clear per-unit pricing", "You get a written quote based on your products and volume. No surprise charges."),
       ("eye", "Checked before it ships", "We count and inspect deliveries and tell you about missing or damaged items before prep."),
       ("box", "Wholesale and private label", "Mixed wholesale deliveries or single-brand stock, FBA or your own channels."),
       ("chat", "Real people on WhatsApp", "Ask about a shipment and get a straight answer from the team handling it."),
       ("link", "Part of the Amazioo group", "Need a UK LTD, US LLC, brand approval or account help too? Our sister company Amazioo does that.")]
GEN_FAQ = [("Where is your warehouse?", "We're in London (E17). Your supplier or freight forwarder delivers straight to us, and we send stock on to Amazon UK fulfilment centres or to your customers."),
           ("How much do you charge?", "We price per unit, based on the product, the prep it needs and your monthly volume. Send us your details and we'll give you a written quote."),
           ("Do you have a minimum order?", "Tell us your volume, even if you're just starting, and we'll tell you honestly whether we're a good fit."),
           ("Can you handle orders from my own website?", "Yes. Our 3PL fulfilment service picks, packs and ships website and marketplace orders from the same stock.")]

# ---------- home ----------
home = f'''
<section class="hero"><div class="wrap hero__in">
  <div>
    <span class="tag rv">London FBA prep centre and 3PL</span>
    <h1 class="rv">Your stock, prepped right and <em>on its way</em> to Amazon.</h1>
    <p class="hero__sub rv">We receive your stock in London, check it, label it, pack it to Amazon's rules and ship it with tracking. We also pick and pack orders for your website and other marketplaces.</p>
    <div class="hero__ctas rv"><a class="btn btn--accent" href="/contact/#quote">Get a free quote</a><a class="btn btn--ghost" href="https://wa.me/{WA}" target="_blank" rel="noopener">WhatsApp us</a></div>
    <div class="hero__chips rv"><span class="chip">FBA prep</span><span class="chip">FNSKU labels</span><span class="chip">Pack and ship</span><span class="chip">Storage</span><span class="chip">3PL fulfilment</span></div>
  </div>
  <div class="label rv" aria-label="Example shipment progress">
    <div class="label__row"><div class="label__cell"><div class="label__k">From</div><div class="label__v">Your supplier</div></div><div class="label__cell"><div class="label__k">To</div><div class="label__v">Amazon UK FC</div></div></div>
    <div class="barcode" aria-hidden="true"></div><div class="label__sku">X00-PREP-CENTERS</div>
    <ul class="checks"><li><i></i>Received in London<small>Step 1</small></li><li><i></i>Counted and checked<small>Step 2</small></li><li><i></i>FNSKU labelled and bagged<small>Step 3</small></li><li><i></i>Shipped to Amazon, tracked<small>Step 4</small></li></ul>
  </div>
</div></section>
<section class="strip"><div class="wrap strip__in"><span>We prep and ship for</span><span>Amazon FBA</span><span>Amazon FBM</span><span>Shopify</span><span>eBay</span><span>Etsy</span><span>TikTok Shop</span><span>B2B orders</span></div></section>
<section class="section"><div class="wrap">
  <div class="shead"><span class="tag">Services</span><h2>Everything between your supplier and your customer.</h2><p>Pick one service or combine them. Every quote is per unit, based on what your products actually need.</p></div>
  <div class="sgrid">{svc_cards()}<a class="scard scard--cta rv" href="/contact/#quote"><div class="scard__top"><span class="code" style="background:var(--accent)">NEW</span></div><h3>Not sure what you need?</h3><p>Tell us what you sell and where it comes from. We'll suggest the simplest, cheapest setup.</p><span class="scard__go" style="color:#fff">Ask for advice →</span></a></div>
</div></section>
<section class="section" style="padding-top:0"><div class="wrap">
  <div class="shead"><span class="tag">How it works</span><h2>Four steps from supplier to Amazon.</h2></div>
  {steps_html(STEPS_HOME)}
</div></section>
<section class="section why"><div class="wrap">
  <div class="shead"><span class="tag">Why Prep Centers</span><h2>A prep partner you can actually reach.</h2></div>
  <div class="why__grid">{"".join(f'<div class="why__item rv">{ic(i)}<b>{e(a)}</b><p>{e(b)}</p></div>' for i, a, b in WHY)}</div>
</div></section>
<section class="section"><div class="wrap"><div class="shead shead--c"><span class="tag">FAQ</span><h2>Common questions</h2></div>{faq_html(GEN_FAQ)}</div></section>
{quote_section()}
'''
render("/", "Amazon FBA Prep Centre and 3PL in London | Prep Centers UK",
       "London Amazon FBA prep centre and 3PL: receiving, quality checks, FNSKU labelling, pack and ship to Amazon, storage and ecommerce fulfilment.", home, "home",
       [faq_schema(GEN_FAQ)])

# ---------- services ----------
for s in SVCS:
    body = f'''
<section class="phero"><div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><span>Services</span><span>/</span><span>{e(s["title"])}</span></nav>
  <span class="tag">{e(s["title"])}</span>
  <h1>{e(s["h1"])}</h1><p class="phero__lead">{e(s["lead"])}</p>
  <div class="hero__ctas"><a class="btn btn--accent" href="#quote">Get a quote</a><a class="btn btn--ghost" href="https://wa.me/{WA}?text={e("Hi Prep Centers, I'm interested in " + s["title"])}" target="_blank" rel="noopener">WhatsApp us</a></div>
</div><span class="phero__code" aria-hidden="true">{e(s["code"])}</span></section>
<section class="section"><div class="wrap"><div class="shead"><span class="tag">What's included</span><h2>What we do for you</h2></div>
<ul class="inc">{"".join(f'<li class="rv">{e(x)}</li>' for x in s["includes"])}</ul></div></section>
<section class="section" style="padding-top:0"><div class="wrap"><div class="shead"><span class="tag">How it works</span><h2>Simple from start to finish</h2></div>
{steps_html([(x, "") for x in s["steps"]]).replace('<p style="margin-top:8px"></p>', "")}</div></section>
<section class="section" style="padding-top:0"><div class="wrap"><div class="shead shead--c"><span class="tag">FAQ</span><h2>Questions about {e(s["title"])}</h2></div>{faq_html(s["faqs"])}</div></section>
{quote_section("Get a quote for " + s["title"])}
<section class="section" style="padding-top:0"><div class="wrap"><div class="shead"><span class="tag">More services</span><h2>Often combined with</h2></div><div class="sgrid">{svc_cards(s["slug"])}</div></div></section>
'''
    schema = [faq_schema(s["faqs"]), {"@context": "https://schema.org", "@type": "Service", "name": s["title"], "description": s["desc"], "areaServed": "GB",
              "provider": {"@type": "LocalBusiness", "name": S["name"], "url": BASE + "/"}},
              {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"}, {"@type": "ListItem", "position": 2, "name": s["title"], "item": f'{BASE}/{s["slug"]}/'}]}]
    render(f'/{s["slug"]}/', s["seo_title"], s["desc"], body, "svc", schema)

# ---------- about ----------
about = f'''
<section class="phero"><div class="wrap"><nav class="crumbs"><a href="/">Home</a><span>/</span><span>About</span></nav>
<span class="tag">About us</span><h1>A London prep centre built by ecommerce sellers.</h1>
<p class="phero__lead">Prep Centers UK helps Amazon and online sellers get stock from suppliers to customers without the mistakes that cost money: wrong labels, rejected shipments and lost stock.</p></div></section>
<section class="section"><div class="wrap two">
  <div class="prose"><h2 style="margin-top:0">What we do</h2>
  <p>We run an Amazon FBA prep centre and 3PL warehouse in London. Sellers send us their stock, and we receive it, check it, label it, pack it and ship it to Amazon fulfilment centres or straight to their customers.</p>
  <p>We work with wholesale and private label sellers, from people sending their first shipment to brands shipping every week. Every client gets a clear per-unit price and a team they can reach on WhatsApp.</p>
  <h2>Part of the Amazioo group</h2>
  <p>Prep Centers UK is the sister company of <a href="https://amazioo.com/" style="color:var(--accent-d);font-weight:600">Amazioo</a>, which helps sellers with Amazon account management, brand approvals, US LLC and UK LTD formation, trademarks and tax. Between the two, you can set up, stock and grow your store with one group.</p></div>
  <div class="card rv"><h3>Talk to us</h3><div class="info"><div><b>Email</b><a href="mailto:{e(S["email"])}">{e(S["email"])}</a></div><div><b>Phone</b><a href="tel:{e(S["phone_tel"])}">{e(S["phone"])}</a></div><div><b>WhatsApp</b><a href="https://wa.me/{WA}" target="_blank" rel="noopener">Message us</a></div><div><b>Address</b><span>{"<br>".join(e(a) for a in S["address"])}</span></div></div>
  <a class="btn btn--accent btn--block" href="/contact/#quote">Get a free quote</a></div>
</div></section>
<section class="section why"><div class="wrap"><div class="shead"><span class="tag">How we work</span><h2>What you can expect from us</h2></div>
<div class="why__grid">{"".join(f'<div class="why__item rv">{ic(i)}<b>{e(a)}</b><p>{e(b)}</p></div>' for i, a, b in WHY)}</div></div></section>
'''
render("/about/", "About Prep Centers UK | London FBA Prep and 3PL", "Prep Centers UK is a London FBA prep centre and 3PL for Amazon and ecommerce sellers, and the sister company of Amazioo.", about, "about")

# ---------- contact + booking ----------
contact = f'''
<section class="phero"><div class="wrap"><nav class="crumbs"><a href="/">Home</a><span>/</span><span>Contact</span></nav>
<span class="tag">Contact</span><h1>Get a quote or ask a question.</h1>
<p class="phero__lead">Send the form, message us on WhatsApp or email us. We usually reply within one working day.</p></div></section>
<section class="section" style="padding-bottom:0"><div class="wrap two"><div class="card rv"><h3>Contact details</h3><div class="info"><div><b>Email</b><a href="mailto:{e(S["email"])}">{e(S["email"])}</a></div><div><b>Phone</b><a href="tel:{e(S["phone_tel"])}">{e(S["phone"])}</a></div><div><b>WhatsApp</b><a href="https://wa.me/{WA}" target="_blank" rel="noopener">Message us</a></div><div><b>Address</b><span>{"<br>".join(e(a) for a in S["address"])}</span></div></div></div>
<div class="card rv"><h3>Sending stock for the first time?</h3><p>Please get a quote first, so we know what's coming and can book it in. We'll send you the delivery address details and what to put on your cartons.</p></div></div></section>
{quote_section("Request a quote")}
'''
render("/contact/", "Contact Prep Centers UK | Get an FBA Prep Quote", "Contact Prep Centers UK in London for an FBA prep, storage or 3PL fulfilment quote by form, WhatsApp, email or phone.", contact, "contact")
booking = f'''
<section class="phero"><div class="wrap"><nav class="crumbs"><a href="/">Home</a><span>/</span><span>Booking</span></nav>
<span class="tag">Booking</span><h1>Book your stock in.</h1>
<p class="phero__lead">Tell us what's arriving and when. We'll confirm the booking and send you delivery instructions for your supplier or forwarder.</p></div></section>
{quote_section("Book a delivery", "Add your products, units and expected delivery date in the last box. We confirm on WhatsApp or by email.")}
'''
render("/booking/", "Book a Delivery | Prep Centers UK", "Book stock into the Prep Centers UK warehouse in London for FBA prep, storage or 3PL fulfilment.", booking, "booking")

# ---------- blog index (posts still on the current WordPress site until they are moved) ----------
POSTS = json.loads((SRC / "posts.json").read_text())
blog = f'''
<section class="phero"><div class="wrap"><nav class="crumbs"><a href="/">Home</a><span>/</span><span>Blog</span></nav>
<span class="tag">Blog</span><h1>Guides for UK Amazon and ecommerce sellers.</h1>
<p class="phero__lead">Practical guides on FBA prep, shipping to Amazon UK and fulfilment.</p></div></section>
<section class="section"><div class="wrap"><div class="posts">{"".join(f'<a class="post rv" href="{e(p["url"])}"><h3>{e(p["title"])}</h3><span>Read the guide →</span></a>' for p in POSTS)}</div></div></section>
'''
render("/blog/", "Blog: FBA Prep and Fulfilment Guides | Prep Centers UK", "Guides for UK Amazon and ecommerce sellers on FBA prep, shipping to Amazon UK, 3PL fulfilment and storage.", blog, "blog")

# ---------- privacy + 404 ----------
privacy = f'''
<section class="phero"><div class="wrap"><span class="tag">Privacy</span><h1>Privacy policy</h1></div></section>
<section class="section"><div class="wrap prose">
<p>This policy explains what personal information Prep Centers UK collects through this website and how we use it.</p>
<h2>What we collect</h2><p>When you use the quote form, your details open in WhatsApp (or your email app) and are only sent when you choose to send them. We receive the name, contact details and shipment information you include, and use it to reply and to provide our services.</p>
<h2>How long we keep it</h2><p>We keep enquiry and client records for as long as needed to provide our services and meet legal and accounting requirements.</p>
<h2>Your rights</h2><p>You can ask to see, correct or delete the personal information we hold about you by emailing <a href="mailto:{e(S["email"])}">{e(S["email"])}</a>.</p>
<h2>Cookies</h2><p>This website does not use advertising cookies. If we add analytics in future, we will ask for your consent first.</p>
</div></section>'''
render("/privacy-policy/", "Privacy Policy | Prep Centers UK", "How Prep Centers UK collects and uses personal information sent through this website.", privacy, "privacy")
nf = f'''<section class="phero"><div class="wrap"><span class="tag">404</span><h1>This box went to the wrong shelf.</h1><p class="phero__lead">The page you're looking for isn't here. Try one of our services or get in touch.</p>
<div class="hero__ctas"><a class="btn btn--accent" href="/">Homepage</a><a class="btn btn--ghost" href="/contact/">Contact us</a></div></div></section>
<section class="section"><div class="wrap"><div class="sgrid">{svc_cards()}</div></div></section>'''
render("/404.html", "Page not found | Prep Centers UK", "This page could not be found.", nf, "nf")

# ---------- sitemap, robots, htaccess ----------
today = datetime.date.today().isoformat()
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n" for u in URLS) + "</urlset>\n")
(ROOT / "robots.txt").write_text("User-agent: *\nDisallow: /\n" if S.get("noindex") else f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
print("built", len(URLS), "pages")
