#!/usr/bin/env python3
"""Build the Prep Centers static site. Run: python3 build.py
Pages are folders with index.html so URLs match the old WordPress site (/about/, /contact/, /<service-slug>/)."""
import json, html, datetime, shutil
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "src"
S = json.loads((SRC / "site.json").read_text())
SVCS = json.loads((SRC / "services.json").read_text())
BASE = S["base"].rstrip("/")
VER = datetime.datetime.now().strftime("%Y%m%d%H%M")
e = lambda x: html.escape(str(x), quote=True)
P = {n: (SRC / "partials" / f"{n}.html").read_text() for n in ("head", "header", "footer")}
WA = S["whatsapp"]
URLS = []
ADDR = "<br>".join(e(a) for a in S["address"])
US_ADDR = "<br>".join(e(a) for a in S["us_address"])

ORG = {"@context": "https://schema.org", "@type": "LocalBusiness", "name": S["name"], "url": BASE + "/", "logo": BASE + "/assets/logo-icon.svg", "email": S["email"], "telephone": S["phone"],
       "address": [{"@type": "PostalAddress", "streetAddress": S["address"][0], "addressLocality": "London", "postalCode": "E17 6HN", "addressCountry": "GB"},
                   {"@type": "PostalAddress", "streetAddress": S["us_address"][0], "addressLocality": "Overland Park", "addressRegion": "KS", "postalCode": "66221", "addressCountry": "US"}],
       "description": "Amazon FBA prep centre, storage and 3PL fulfilment in the UK and USA for Amazon and ecommerce sellers.",
       "parentOrganization": {"@type": "Organization", "name": "Amazioo Limited", "url": "https://amazioo.com/"}}

nav_services = "".join(f'<a href="/{s["slug"]}/"><span class="code">{e(s["code"])}</span>{e(s["title"])}</a>' for s in SVCS)
foot_services = "".join(f'<li><a href="/{s["slug"]}/">{e(s["nav"])}</a></li>' for s in SVCS)

import sys; sys.path.insert(0, str(SRC)); import og as OG
OG.make(ROOT, ROOT / "assets/og/default.png", "Amazon FBA prep, storage and 3PL in the UK and USA", "London and Kansas warehouses", "PREP")
def load_posts():
    import markdown as _mdx
    out = []
    for f in sorted((SRC / "posts").glob("*.md")):
        raw = f.read_text(); first, rest = raw.split("\n", 1)
        meta = json.loads(first.strip()[4:-3]); meta["slug"] = f.stem; meta["body_md"] = rest
        out.append(meta)
    return sorted(out, key=lambda m: m["date"], reverse=True)
POSTS_META = load_posts()
def render(path, title, desc, body, cls="", schema=None, og=None):
    canon = BASE + path
    robots = "noindex, nofollow" if S.get("noindex") else "index, follow, max-image-preview:large"
    out = P["head"] + P["header"] + body + P["footer"]
    rep = {"TITLE": e(title), "DESC": e(desc), "ROBOTS": robots, "CANON": canon, "VER": VER, "BODY": cls, "ORG": json.dumps(ORG), "OGIMG": og or BASE + "/assets/og/default.png", "OGTYPE": "website",
           "NAV_SERVICES": nav_services, "FOOT_SERVICES": foot_services, "EMAIL": S["email"], "PHONE": S["phone"], "PHONE_TEL": S["phone_tel"], "WA": WA, "GA": S.get("ga_id", ""),
           "ADDRESS": ADDR, "US_ADDRESS": US_ADDR, "YEAR": str(datetime.date.today().year)}
    for k, v in rep.items(): out = out.replace("{{" + k + "}}", v)
    if schema: out = out.replace("</body>", "".join(f'<script type="application/ld+json">{json.dumps(x)}</script>' for x in schema) + "</body>")
    f = ROOT / ("404.html" if path == "/404.html" else (path.strip("/") + "/index.html" if path != "/" else "index.html"))
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(out)
    if path != "/404.html": URLS.append(canon)

def words(t):  # animated hero heading; <em> parts become lime
    out, i = [], 0
    for w in t.split(" "):
        cls = ""
        if w.startswith("*"): w, cls = w.strip("*"), " hl"
        out.append(f'<span class="word{cls}" style="animation-delay:{120 + i * 70}ms">{e(w)}</span>'); i += 1
    return " ".join(out)

def svc_cards(skip=None):
    return "".join(f'''<a class="scard rv" data-d="{(i % 3) * 90}" href="/{s["slug"]}/"><div class="scard__top"><span class="code">{e(s["code"])}</span><span class="scard__n">0{i+1}</span></div>
<h3>{e(s["title"])}</h3><p>{e(s["desc"])}</p><span class="scard__go">Explore service</span></a>''' for i, s in enumerate(SVCS) if s["slug"] != skip)

SERVICE_OPTS = ["FBA Prep", "FNSKU Labelling", "Pack & Ship", "Storage", "3PL Fulfilment", "FBM orders", "2-Step Dropshipping", "Returns"]
def order_section(title="Get a quote or book an order", sub="Ask for a price, or tell us about stock that's already on its way. We reply on WhatsApp or by email, usually within one working day.", default="quote", sid="quote"):
    opts = "".join(f'<label><input type="checkbox" name="services" value="{e(o)}">{e(o)}</label>' for o in SERVICE_OPTS)
    q, o = ("checked", "") if default == "quote" else ("", "checked")
    return f'''<section class="section" id="{sid}"><div class="wrap"><div class="order rv">
<div class="order__intro"><span class="tag">Quote and orders</span><h2>{e(title)}</h2><p>{e(sub)}</p>
<ul class="order__list"><li>Clear per-unit price, no hidden extras</li><li>UK (London) and USA (Kansas) warehouses</li><li>Wholesale and private label welcome</li><li>Real people on WhatsApp</li></ul>
<div class="order__contact"><a href="https://wa.me/{WA}" target="_blank" rel="noopener"><span>WhatsApp</span>Message us</a><a href="mailto:{e(S["email"])}"><span>Email</span>{e(S["email"])}</a><a href="tel:{e(S["phone_tel"])}"><span>Phone</span>{e(S["phone"])}</a></div></div>
<form class="qf" novalidate>
<div class="qf__tabs" role="radiogroup" aria-label="Request type"><label><input type="radio" name="kind" value="quote" {q}>Get a quote</label><label><input type="radio" name="kind" value="order" {o}>Book an order</label></div>
<div class="qf__row"><label class="f">Your name<input name="name" autocomplete="name" required></label><label class="f">Email<input name="email" type="email" autocomplete="email"></label></div>
<div class="qf__row"><label class="f">Phone or WhatsApp<input name="phone" type="tel" autocomplete="tel"></label>
<label class="f">Warehouse<select name="location"><option>UK (London)</option><option>USA (Kansas)</option><option>Not sure yet</option></select></label></div>
<div class="qf__row"><label class="f">Business model<select name="model"><option value="">Choose one</option><option>Wholesale</option><option>Private label</option><option>Both</option><option>Other</option></select></label>
<label class="f">Monthly units<select name="volume"><option value="">Choose a range</option><option>Just starting</option><option>Up to 500</option><option>500 to 1,000</option><option>1,000 to 2,500</option><option>Over 2,500</option></select></label></div>
<div class="qf__row qf__only-order"><label class="f">Number of SKUs<input name="skus" inputmode="numeric" placeholder="e.g. 4"></label><label class="f">Total units<input name="units" inputmode="numeric" placeholder="e.g. 600"></label></div>
<div class="qf__row qf__only-order"><label class="f">Cartons or pallets<input name="cartons" placeholder="e.g. 12 cartons"></label><label class="f">Expected arrival<input name="eta" type="date"></label></div>
<label class="f qf__only-order">Shipping from<input name="from" placeholder="Supplier, forwarder or country"></label>
<fieldset><legend>Services you need</legend><div class="qf__opts">{opts}</div></fieldset>
<label class="f">Anything else?<textarea name="message" rows="3" placeholder="Products, special prep, Amazon shipment ID"></textarea></label>
<p class="qf__err" role="alert"></p>
<button class="btn btn--lime btn--block" type="submit">Send on WhatsApp</button>
<p class="qf__note">Your details open in WhatsApp so you can check them before sending. <a class="qf__mail" hidden href="#">Prefer email? Send it by email instead.</a></p>
</form></div></div></section>'''

def faq_html(faqs):
    return '<div class="faq">' + "".join(f'<details class="rv"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faqs) + "</div>"
def faq_schema(faqs):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}
def steps_html(steps):
    return '<div class="steps">' + "".join(f'<div class="step rv" data-d="{i * 90}"><div class="step__n">{i+1}</div><h3>{e(a)}</h3>{f"<p style=margin-top:8px;color:var(--ink-3)>{e(b)}</p>" if b else ""}</div>' for i, (a, b) in enumerate(steps)) + "</div>"

IC = {"box": '<path d="M3 7l9-4 9 4v10l-9 4-9-4z"/><path d="M3 7l9 4 9-4M12 11v10"/>', "shirt": '<path d="M8 3l-5 3 2 4 3-1v12h8V9l3 1 2-4-5-3a4 4 0 0 1-8 0z"/>',
      "glass": '<path d="M7 3h10l-1 9a4 4 0 0 1-8 0z"/><path d="M12 16v5M8 21h8"/>', "stack": '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/>',
      "big": '<rect x="3" y="6" width="18" height="13" rx="2"/><path d="M3 10h18M9 6V3h6v3"/>', "bag": '<path d="M5 8h14l-1 13H6z"/><path d="M9 8a3 3 0 0 1 6 0"/>',
      "return": '<path d="M9 14L4 9l5-5"/><path d="M4 9h11a5 5 0 0 1 0 10h-3"/>', "cart": '<circle cx="9" cy="20" r="1.5"/><circle cx="18" cy="20" r="1.5"/><path d="M2 3h3l3 12h11l2-8H6"/>'}
def ic(n): return f'<span class="pitem__ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{IC[n]}</svg></span>'

PREP = [("box", "Standard units", "Everyday products that need an FNSKU label and a quick check."), ("shirt", "Clothing and textiles", "Folded, bagged with suffocation warnings and labelled."),
        ("glass", "Fragile items", "Bubble wrap and careful packing so they survive Amazon's network."), ("stack", "Bundles and multi-packs", "Sets bagged or wrapped together, with 'sold as set' labels."),
        ("big", "Large and bulky items", "Cartons and pallets checked, labelled and booked in correctly."), ("bag", "Wholesale mixed loads", "Mixed brands and SKUs sorted, counted and matched to your shipment."),
        ("return", "Returns", "Returned stock checked, then restocked or set aside as you decide."), ("cart", "Website and marketplace orders", "Picked, packed and shipped to your own customers.")]
REVIEWS = [("Vasili Tsiskarishvili", "FBA services", "Very responsive, professional and sent staff to FBA within 2 days which is quite fast! Highly recommend."),
           ("Yen Chen", "2-step dropshipping", "Their price is good. Fast prep and well communication. Recommend everyone to use their service."),
           ("Ethan Chan", "FBA services", "Great service and team! Really efficient and quick receiving, labelling and forwarding process.")]
GEN_FAQ = [("Where are your warehouses?", "We have a prep centre in London (E17), United Kingdom, and a location in Overland Park, Kansas, United States. Tell us where your stock needs to go and we'll tell you which one fits."),
           ("How much do you charge?", "We price per unit. The price depends on the product, the prep it needs and your monthly volume. Send us your details and we'll give you a written quote."),
           ("Do you have a minimum order?", "Tell us your volume, even if you're just starting, and we'll tell you honestly whether we're a good fit."),
           ("How do I book an order?", "Use the 'Book an order' form with your SKUs, units, cartons and arrival date. We confirm on WhatsApp or by email and send delivery instructions for your supplier."),
           ("Can my supplier ship straight to you?", "Yes. Your supplier or freight forwarder delivers to our warehouse. We confirm what arrived and tell you about anything missing or damaged before we prep it."),
           ("Do you work with wholesale and private label sellers?", "Yes, both. We handle mixed wholesale deliveries and single-brand private label stock."),
           ("Can you handle orders from my own website?", "Yes. Our 3PL fulfilment service picks, packs and ships website and marketplace orders from the same stock."),
           ("How do I know what happened to my stock?", "We send you updates on WhatsApp or email when stock arrives, when it's prepped and when it ships, with tracking details.")]
JOURNEY = [("Stock arrives", "Your supplier or forwarder delivers to our UK or US warehouse. We book it in against your order."),
           ("Counted and checked", "We count every carton and unit and check for damage, wrong items and short deliveries. You hear about problems before prep starts."),
           ("Labelled to Amazon's rules", "FNSKU labels on every unit, old barcodes covered where needed, plus polybags, bubble wrap or bundles."),
           ("Packed and labelled", "Cartons packed within Amazon's size and weight limits, with carton and shipment labels."),
           ("Shipped with tracking", "We send your shipment to Amazon or your customers and share the tracking details with you.")]
DIY = ["Labelling thousands of units at home", "Shipments delayed or refused for wrong labels", "Paying for Amazon's own prep and relabelling", "No one checks supplier deliveries", "Your time goes on boxes, not growth"]
US = ["Trained team labels and packs your stock", "Prep done to Amazon's current rules", "Clear per-unit price agreed upfront", "Every delivery counted and checked", "You focus on sourcing and selling"]

def stack_html(steps, dark=False):
    return '<ol class="stack">' + "".join(f'<li class="stack__item" style="--i:{i}"><div class="stack__card rv"><span class="stack__n">{i+1:02d}</span><h3>{e(a)}</h3>{f"<p>{e(b)}</p>" if b else ""}</div></li>' for i, (a, b) in enumerate(steps)) + "</ol>"

def founder_html():
    return f'''<section class="section founder"><div class="wrap"><div class="founder__card rv">
<figure class="founder__img"><img src="/assets/umar-farooq-2-800.webp" srcset="/assets/umar-farooq-2-480.webp 480w, /assets/umar-farooq-2-800.webp 800w" sizes="(max-width:800px) 80vw, 360px" alt="Umar Farooq, owner of Prep Centers" width="800" height="1000" loading="lazy"><figcaption><b>Umar Farooq</b><span>Owner and CEO</span></figcaption></figure>
<div class="founder__body"><span class="tag">Meet the owner</span><h2>A real owner behind <span class="hl">every shipment.</span></h2>
<p>Prep Centers is owned and run by Umar Farooq, who also founded our sister company Amazioo Limited (amazioo.com). He has worked with Amazon and ecommerce sellers for more than six years, and set up Prep Centers so sellers have a prep and fulfilment partner they can actually reach.</p>
<p>When you work with us, you deal with a small team that knows your account, and the owner is never more than a message away.</p>
<div class="hero__ctas"><a class="btn btn--lime" href="/contact/#quote">Talk to us <span class="arr">→</span></a><a class="btn btn--ghost" href="https://www.linkedin.com/in/umar-farooq-685153454/" target="_blank" rel="noopener">Umar on LinkedIn</a></div></div>
</div></div></section>'''

def journey_html():
    stops = "".join(f'<span class="jstop" style="left:{12 + i * 19}%"><small>{e(t.split(" ")[0])}</small></span>' for i, (t, _) in enumerate(JOURNEY))
    steps = "".join(f'<div class="jstep" style="--i:{i}"><span class="jstep__n">STEP 0{i+1}</span><h3>{e(t)}</h3><p>{e(d)}</p></div>' for i, (t, d) in enumerate(JOURNEY))
    return f'''<section class="section journey"><div class="wrap"><div class="shead"><span class="tag">How it works</span><h2>Follow one box from supplier to Amazon.</h2><p>Scroll down and watch the box move through our warehouse.</p></div>
<div class="journey__in"><div class="journey__sticky" aria-hidden="true"><div class="jtitle"><small>Live shipment</small><b>Carton #PC-0042</b></div><div class="jpath"><div class="jpath__fill"></div></div>{stops}<div class="jbox"></div>
<div class="jstatus"><span>Status</span><b id="jstate">Waiting at supplier</b></div></div><div class="jsteps">{steps}</div></div></div></section>'''

def reviews_html():
    one = "".join(f'<figure class="rev" style="margin:0"><div class="rev__stars" aria-label="5 stars">★★★★★</div><p>{e(t)}</p><figcaption class="rev__who"><span class="rev__av">{e(n[0])}</span><span><b>{e(n)}</b><small>{e(r)}</small></span></figcaption></figure>' for n, r, t in REVIEWS)
    group = one * 2  # enough cards to fill wide screens
    return f'''<div class="rmq rv" aria-label="Client reviews"><div class="rmq__track"><div class="rmq__group">{group}</div><div class="rmq__group" aria-hidden="true">{group}</div></div></div>'''

STORY = [("6+ years ago", "It started with Amazon sellers", "Umar Farooq began helping Amazon and online sellers with their accounts, sourcing and setup, and founded Amazioo Limited."),
         ("3 years ago", "Prep Centers opens in London", "Sellers kept asking for a prep partner they could trust, so we started our own FBA prep service in London. We've been prepping, labelling and shipping stock to Amazon ever since."),
         ("Since then", "More services, more sellers", "We added storage, 3PL fulfilment, FBM and 2-step dropshipping, and worked with wholesale and private label sellers from the UK and abroad."),
         ("Today", "UK and USA", "Prep, storage and fulfilment from London and Overland Park, Kansas, with the same small team you can reach on WhatsApp.")]
def story_html():
    items = "".join(f'<li class="story__item rv" data-d="{i * 90}"><span class="story__when">{e(w)}</span><h3>{e(h)}</h3><p>{e(t)}</p></li>' for i, (w, h, t) in enumerate(STORY))
    return f'''<section class="section dark story"><div class="wrap"><div class="shead"><span class="tag">Our story</span><h2>Three years of prepping stock for <span class="hl">Amazon sellers.</span></h2><p>Prep Centers grew out of years of helping sellers. Here's how we got here.</p></div><ol class="story__list">{items}</ol></div></section>'''

def locations_html():
    return f'''<section class="section"><div class="wrap"><div class="shead"><span class="tag">Our locations</span><h2>Two warehouses. <span style="color:var(--lime-d)">UK and USA.</span></h2><p>Send stock to London for Amazon UK and Europe-facing sales, or to Kansas for Amazon US. One team, one way of working.</p></div>
<div class="locs"><div class="loc loc--uk rv"><span class="loc__flag">UK</span><h3>London, United Kingdom</h3><p>{ADDR}</p><span class="loc__k">FBA prep · storage · 3PL</span></div>
<div class="loc rv" data-d="120"><span class="loc__flag">USA</span><h3>Overland Park, Kansas</h3><p>{US_ADDR}</p><span class="loc__k">FBA prep · storage · fulfilment</span></div></div></div></section>'''

# ---------- home ----------
home = f'''
<section class="hero"><div class="grid-bg"></div><div class="wrap hero__in">
  <div>
    <span class="tag">FBA prep centre · UK and USA</span>
    <h1>{words("Your stock, *prepped* right and *shipped* on time.")}</h1>
    <p class="hero__sub">Send your stock to our London or Kansas warehouse. We check it, label it, pack it to Amazon's rules and ship it with tracking. We also pick and pack orders for your website and other marketplaces.</p>
    <div class="hero__ctas"><a class="btn btn--lime" href="/order/">Book an order <span class="arr">→</span></a><a class="btn btn--ghost" href="/contact/#quote">Get a free quote</a></div>
    <div class="hero__trust"><span><i></i>London and Kansas warehouses</span><span><i></i>Wholesale and private label</span><span><i></i>Replies on WhatsApp</span></div>
  </div>
  <div class="scene" aria-hidden="true"><div class="orbit"></div><div class="orbit orbit--2"></div>
    <div class="cube"><div class="cube__f f1"><img src="/assets/logo-icon.svg" alt=""></div><div class="cube__f f2"><span><b>FBA</b>PREP</span></div><div class="cube__f f3"><span><b>3PL</b>FULFIL</span></div><div class="cube__f f4"><span><b>SKU</b>LABELS</span></div><div class="cube__f f5"></div><div class="cube__f f6"></div></div>
    <span class="scene__hint">Drag to turn the box</span><span class="float float--1"><i></i>Received · 48 cartons</span><span class="float float--2"><i></i>FNSKU labelled</span><span class="float float--3"><i></i>Shipped to Amazon</span>
  </div>
</div>
<div class="belt" aria-hidden="true"><div class="scanner"></div><div class="belt__box"></div><div class="belt__box belt__box--b"></div><div class="belt__box belt__box--c"></div><div class="belt__box belt__box--d"></div><div class="belt__track"></div><div class="belt__rollers"></div></div>
</section>
<div class="marq" aria-hidden="true"><div class="marq__track">{"".join(f"<span>{x}</span>" for x in ["Amazon FBA", "FNSKU labelling", "Amazon FBM", "Shopify", "eBay", "Etsy", "TikTok Shop", "B2B orders", "Storage", "Returns"] * 2)}</div></div>
<section class="section"><div class="wrap">
  <div class="shead"><span class="tag">Services</span><h2>Everything between your supplier and your customer.</h2><p>Pick one service or combine them. Every quote is per unit, based on what your products actually need.</p></div>
  <div class="sgrid">{svc_cards()}<a class="scard scard--dark rv" data-d="180" href="/order/"><div class="scard__top"><span class="code" style="background:var(--lime);color:var(--night)">ORDER</span></div><h3>Stock already on its way?</h3><p>Book it in now with your SKUs, units and arrival date, and we'll send delivery instructions for your supplier.</p><span class="scard__go">Book an order</span></a></div>
</div></section>
{journey_html()}
{locations_html()}
<section class="section dark"><div class="wrap"><div class="shead"><span class="tag">What we prep</span><h2>From single units to mixed pallets.</h2><p>If it's sold on Amazon or your own store, we can most likely prep it. Ask us about anything special.</p></div>
<div class="pgrid">{"".join(f'<div class="pitem rv" data-d="{(i % 4) * 80}">{ic(a)}<b>{e(b)}</b><p>{e(c)}</p></div>' for i, (a, b, c) in enumerate(PREP))}</div></div></section>
<section class="section"><div class="wrap"><div class="shead shead--c"><span class="tag">Why sellers switch</span><h2>Doing it yourself vs. Prep Centers</h2></div>
<div class="cmp"><div class="cmp__col cmp__col--diy rv"><h3>Doing it yourself</h3><ul>{"".join(f"<li>{e(x)}</li>" for x in DIY)}</ul></div><div class="cmp__col cmp__col--us rv" data-d="120"><h3>With Prep Centers</h3><ul>{"".join(f"<li>{e(x)}</li>" for x in US)}</ul></div></div></div></section>
<section class="section" style="padding-top:0"><div class="wrap"><div class="shead"><span class="tag">Reviews</span><h2>What sellers say about us.</h2></div>{reviews_html()}</div></section>
{story_html()}
{founder_html()}
<section class="section" style="padding-top:0"><div class="wrap"><div class="shead shead--c"><span class="tag">FAQ</span><h2>Common questions</h2></div>{faq_html(GEN_FAQ)}</div></section>
{order_section()}
'''
render("/", "Amazon FBA Prep Centre and 3PL in the UK and USA | Prep Centers",
       "Amazon FBA prep centre and 3PL in London and Kansas: receiving, quality checks, FNSKU labelling, pack and ship to Amazon, storage and ecommerce fulfilment.", home, "home",
       [faq_schema(GEN_FAQ)])

# ---------- services ----------
EXTRA = {
 "amazon-fba-prep-services-uk": (["New Amazon FBA sellers", "Wholesale sellers", "Private label brands", "Sellers sourcing from China", "Sellers based outside the UK"],
   [("Missing or wrong labels", "Every unit is labelled and scan-checked before it leaves."), ("Units without polybags", "Loose or soft items are bagged with suffocation warnings."), ("Short or damaged deliveries", "We count and check on arrival and tell you straight away.")]),
 "fnsku-labelling-service-uk": (["Wholesale sellers with mixed stock", "Private label brands", "Sellers commingling by mistake", "Sellers relabelling returns"],
   [("Two barcodes showing", "Old barcodes are covered so only the FNSKU scans."), ("Label on the wrong product", "Each label is matched and scan-checked against the listing."), ("Labels that peel off", "We use labels that stay on through Amazon's network.")]),
 "pack-and-ship-to-amazon-fba": (["Sellers shipping to Amazon every week", "Overseas sellers", "Sellers with transit-ready stock"],
   [("Overweight cartons", "Cartons are weighed and kept within Amazon's limits."), ("Missing box contents", "Contents and weights are recorded for every carton."), ("Lost shipments", "Every shipment goes out tracked, and you get the tracking.")]),
 "storage-warehousing-london": (["Sellers hitting Amazon storage limits", "Sellers buying in bulk", "Brands selling on several channels"],
   [("Long-term storage fees", "Keep overflow stock with us and send Amazon what sells."), ("Stock-outs", "Replenish Amazon in smaller batches when you need to."), ("No idea what's in stock", "We keep a clear count and update you.")]),
 "3pl-ecommerce-fulfilment-uk": (["Shopify and website sellers", "eBay, Etsy and TikTok Shop sellers", "Amazon FBM sellers", "Brands with B2B orders"],
   [("Late dispatch", "Orders are picked, packed and shipped with tracking."), ("Wrong items sent", "Orders are checked before they're sealed."), ("Messy returns", "Returns are checked and restocked or set aside.")])}
def svc_guides(slug):
    ps = [m for m in POSTS_META if slug in m.get("services", [])] or POSTS_META
    ps = ps[:3]
    if not ps: return ""
    cards = "".join(f'<a class="gcard rv" href="https://blog.prepcenters.co.uk/{m["slug"]}/"><span class="gcard__k">Guide</span><h3>{e(m["title"])}</h3><p>{e(m["description"])}</p><span class="gcard__go">Read on our blog →</span></a>' for m in ps)
    return f'<section class="section" style="padding-top:0"><div class="wrap"><div class="shead"><span class="tag">From our blog</span><h2>Guides before you ship</h2><p>Free, plain guides from the team that preps stock every day.</p></div><div class="ggrid">{cards}</div><p class="gmore"><a class="btn btn--line" href="https://blog.prepcenters.co.uk/">Visit the Prep Centers blog <span class="arr">→</span></a></p></div></section>'
for s in SVCS:
    who, mist = EXTRA.get(s["slug"], ([], []))
    OG.make(ROOT, ROOT / f'assets/og/{s["slug"]}.png', s["h1"].replace("*", ""), s["title"], s["code"])
    body = f'''
<section class="phero"><div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><span>Services</span><span>/</span><span>{e(s["title"])}</span></nav>
  <span class="tag">{e(s["title"])}</span>
  <h1>{words(s["h1"])}</h1><p class="phero__lead">{e(s["lead"])}</p>
  <div class="hero__ctas"><a class="btn btn--lime" href="#quote">Get a quote <span class="arr">→</span></a><a class="btn btn--ghost" href="/order/">Book an order</a></div>
</div><span class="phero__glyph" aria-hidden="true">{e(s["code"])}</span></section>
<section class="section"><div class="wrap"><div class="shead"><span class="tag">What's included</span><h2>What we do for you</h2></div>
<ul class="inc">{"".join(f'<li class="rv" data-d="{(i % 3) * 80}">{e(x)}</li>' for i, x in enumerate(s["includes"]))}</ul></div></section>
{f'<section class="section" style="padding-top:0"><div class="wrap"><div class="shead"><span class="tag">Who it is for</span><h2>Built for sellers like you</h2></div><div class="who rv">{"".join(f"<span>{e(x)}</span>" for x in who)}</div></div></section>' if who else ""}
<section class="section" style="padding-top:0"><div class="wrap stack-wrap"><div class="shead stack-head"><span class="tag">How it works</span><h2>Simple from start to finish</h2><p>Four steps, and we keep you updated at each one.</p><a class="btn btn--dark" href="/order/">Book an order</a></div>{stack_html([(x, "") for x in s["steps"]])}</div></section>
{f'<section class="section dark"><div class="wrap"><div class="shead"><span class="tag">Problems we prevent</span><h2>The mistakes that cost sellers money.</h2></div><div class="mistakes">{"".join(f"<div class=\"mistake rv\"><b>{e(a)}</b><p>{e(b)}</p></div>" for a, b in mist)}</div></div></section>' if mist else ""}
{locations_html()}
<section class="section" style="padding-top:0"><div class="wrap"><div class="shead shead--c"><span class="tag">FAQ</span><h2>Questions about {e(s["title"])}</h2></div>{faq_html(s["faqs"])}</div></section>
{svc_guides(s["slug"])}
{order_section("Get a quote for " + s["title"])}
<section class="section" style="padding-top:0"><div class="wrap"><div class="shead"><span class="tag">More services</span><h2>Often combined with</h2></div><div class="sgrid">{svc_cards(s["slug"])}</div></div></section>
'''
    schema = [faq_schema(s["faqs"]), {"@context": "https://schema.org", "@type": "Service", "name": s["title"], "description": s["desc"], "areaServed": ["GB", "US"],
              "provider": {"@type": "LocalBusiness", "name": S["name"], "url": BASE + "/"}},
              {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"}, {"@type": "ListItem", "position": 2, "name": s["title"], "item": f'{BASE}/{s["slug"]}/'}]}]
    render(f'/{s["slug"]}/', s["seo_title"], s["desc"], body, "svc", schema, og=f'{BASE}/assets/og/{s["slug"]}.png')

# ---------- order ----------
order = f'''
<section class="phero"><div class="wrap"><nav class="crumbs"><a href="/">Home</a><span>/</span><span>Book an order</span></nav>
<span class="tag">Book an order</span><h1>{words("Book your stock *in.*")}</h1>
<p class="phero__lead">Tell us what's arriving, how much and when. We confirm the booking and send delivery instructions for your supplier or forwarder.</p></div><span class="phero__glyph" aria-hidden="true">PO</span></section>
<section class="section" style="padding-bottom:0"><div class="wrap stack-wrap"><div class="shead stack-head"><span class="tag">How booking works</span><h2>From form to shipped in four steps.</h2></div>{stack_html([("Fill in the order form", "SKUs, units, cartons, arrival date and the services you need."), ("We confirm", "You get a confirmation and our delivery instructions on WhatsApp or email."), ("Your stock arrives", "We count, check and prep it, and keep you updated."), ("Shipped", "Sent to Amazon or your customers, with tracking.")])}</div></section>
{order_section("Book an order", "Choose 'Book an order', fill in the details and send. Need a price first? Switch to 'Get a quote'.", "order", "form")}
'''
render("/order/", "Book an Order | Prep Centers UK and USA", "Book stock into Prep Centers in London or Kansas for FBA prep, storage or fulfilment. Send your SKUs, units and arrival date.", order, "order")
booking = order.replace('<span>Book an order</span></nav>', '<span>Booking</span></nav>')
render("/booking/", "Booking | Prep Centers UK and USA", "Book a delivery into Prep Centers for FBA prep, storage or 3PL fulfilment.", booking, "order")

# ---------- about ----------
about = f'''
<section class="phero"><div class="wrap"><nav class="crumbs"><a href="/">Home</a><span>/</span><span>About</span></nav>
<span class="tag">About us</span><h1>{words("A prep centre built by *ecommerce* sellers.")}</h1>
<p class="phero__lead">Prep Centers helps Amazon and online sellers get stock from suppliers to customers without the mistakes that cost money: wrong labels, refused shipments and lost stock.</p></div><span class="phero__glyph" aria-hidden="true">PC</span></section>
<section class="section"><div class="wrap two">
  <div class="prose rv"><h2 style="margin-top:0">What we do</h2>
  <p>We run Amazon FBA prep and 3PL fulfilment from London in the United Kingdom and Overland Park, Kansas in the United States. Sellers send us their stock, and we receive it, check it, label it, pack it and ship it to Amazon fulfilment centres or straight to their customers.</p>
  <p>We've been providing FBA prep services for the last three years, and our team brings a combined 20 years of ecommerce experience. We work with wholesale and private label sellers, from people sending their first shipment to brands shipping every week. Every client gets a clear per-unit price and a team they can reach on WhatsApp.</p>
  <h2>Part of the Amazioo group</h2>
  <p>Prep Centers is the sister company of <a href="https://amazioo.com/">Amazioo Limited (amazioo.com)</a>, which helps sellers with Amazon account management, brand approvals, US LLC and UK LTD formation, trademarks and tax. Together, you can set up, stock and grow your store with one group.</p></div>
  <div class="card rv" data-d="120"><h3>Talk to us</h3><div class="info"><div><b>Email</b><a href="mailto:{e(S["email"])}">{e(S["email"])}</a></div><div><b>Phone</b><a href="tel:{e(S["phone_tel"])}">{e(S["phone"])}</a></div><div><b>WhatsApp</b><a href="https://wa.me/{WA}" target="_blank" rel="noopener">Message us</a></div><div><b>UK</b><span>{ADDR}</span></div><div><b>USA</b><span>{US_ADDR}</span></div></div>
  <a class="btn btn--lime btn--block" href="/contact/#quote">Get a free quote</a></div>
</div></section>
{story_html()}
{founder_html()}
{journey_html()}
{locations_html()}
<section class="section" style="padding-top:0"><div class="wrap"><div class="shead"><span class="tag">Reviews</span><h2>What sellers say about us.</h2></div>{reviews_html()}</div></section>
{order_section()}
'''
render("/about/", "About Prep Centers | FBA Prep and 3PL in the UK and USA", "Prep Centers runs FBA prep and 3PL fulfilment in London and Kansas for Amazon and ecommerce sellers, and is the sister company of Amazioo.", about, "about")

# ---------- contact ----------
contact = f'''
<section class="phero"><div class="wrap"><nav class="crumbs"><a href="/">Home</a><span>/</span><span>Contact</span></nav>
<span class="tag">Contact</span><h1>{words("Get a quote or ask a *question.*")}</h1>
<p class="phero__lead">Send the form, message us on WhatsApp or email us. We usually reply within one working day.</p></div><span class="phero__glyph" aria-hidden="true">HI</span></section>
<section class="section" style="padding-bottom:0"><div class="wrap two"><div class="card rv"><h3>Contact details</h3><div class="info"><div><b>Email</b><a href="mailto:{e(S["email"])}">{e(S["email"])}</a></div><div><b>Phone</b><a href="tel:{e(S["phone_tel"])}">{e(S["phone"])}</a></div><div><b>WhatsApp</b><a href="https://wa.me/{WA}" target="_blank" rel="noopener">Message us</a></div><div><b>UK</b><span>{ADDR}</span></div><div><b>USA</b><span>{US_ADDR}</span></div></div></div>
<div class="card rv" data-d="120"><h3>Sending stock for the first time?</h3><p>Please book your order first, so we know what's coming. We'll send the delivery address details and what to write on your cartons.</p><a class="btn btn--dark" href="/order/">Book an order</a></div></div></section>
<section class="section" style="padding-bottom:0"><div class="wrap"><div class="shead"><span class="tag">Find us</span><h2>Our warehouses on the map</h2></div><div class="maps">
<figure class="map rv"><iframe title="Prep Centers UK on Google Maps" src="https://www.google.com/maps?q={e("Pembar Avenue, London E17 6HN, United Kingdom").replace(" ", "+")}&output=embed" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe><figcaption><b>London, United Kingdom</b>{ADDR}</figcaption></figure>
<figure class="map rv" data-d="120"><iframe title="Prep Centers USA on Google Maps" src="https://www.google.com/maps?q={e("11506 W 165th Terrace, Overland Park, KS 66221").replace(" ", "+")}&output=embed" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe><figcaption><b>Overland Park, Kansas, USA</b>{US_ADDR}</figcaption></figure></div></div></section>
{order_section("Request a quote")}
<section class="section" style="padding-top:0"><div class="wrap"><div class="shead shead--c"><span class="tag">FAQ</span><h2>Before you get in touch</h2></div>{faq_html(GEN_FAQ[:5])}</div></section>
'''
render("/contact/", "Contact Prep Centers | Get an FBA Prep Quote", "Contact Prep Centers in London or Kansas for an FBA prep, storage or 3PL fulfilment quote by form, WhatsApp, email or phone.", contact, "contact")

# ---------- privacy + 404 ----------
privacy = f'''
<section class="phero"><div class="wrap"><span class="tag">Privacy</span><h1>Privacy policy</h1></div></section>
<section class="section"><div class="wrap prose">
<p>This policy explains what personal information Prep Centers collects through this website and how we use it.</p>
<h2>What we collect</h2><p>When you use the quote or order form, your details open in WhatsApp (or your email app) and are only sent when you choose to send them. We receive the name, contact details and shipment information you include, and use it to reply and to provide our services.</p>
<h2>How long we keep it</h2><p>We keep enquiry and client records for as long as needed to provide our services and meet legal and accounting requirements.</p>
<h2>Your rights</h2><p>You can ask to see, correct or delete the personal information we hold about you by emailing <a href="mailto:{e(S["email"])}">{e(S["email"])}</a>.</p>
<h2 id="cookies">Cookies and analytics</h2><p>We do not use advertising cookies. With your consent, prepcenters.co.uk and blog.prepcenters.co.uk use Google Analytics 4 to see how visitors use our sites, for example which pages are viewed and whether someone clicks to contact us. Google Analytics only loads after you click Accept, and we never send your name, email or phone number to it. We keep your choice in a cookie called pc_consent for 12 months. You can change your choice at any time with the Cookie settings link at the bottom of every page.</p>
</div></section>'''
render("/privacy-policy/", "Privacy Policy | Prep Centers", "How Prep Centers collects and uses personal information sent through this website.", privacy, "privacy")
nf = f'''<section class="phero"><div class="wrap"><span class="tag">404</span><h1>{words("This box went to the *wrong* shelf.")}</h1><p class="phero__lead">The page you're looking for isn't here. Try one of our services or get in touch.</p>
<div class="hero__ctas"><a class="btn btn--lime" href="/">Homepage</a><a class="btn btn--ghost" href="/contact/">Contact us</a></div></div><span class="phero__glyph" aria-hidden="true">404</span></section>
<section class="section"><div class="wrap"><div class="sgrid">{svc_cards()}</div></div></section>'''
render("/404.html", "Page not found | Prep Centers", "This page could not be found.", nf, "nf")

# ---------- Blog: blog.prepcenters.co.uk (served from the blog/ folder) ----------
import re as _re, markdown as _md
BLOG = "https://blog.prepcenters.co.uk"
MAIN = "https://prepcenters.co.uk"
TOPICS = {"fba-prep": ("FBA prep", "FBA"), "shipping": ("Shipping to Amazon", "SHIP"), "fulfilment": ("3PL and fulfilment", "3PL"), "seller-tips": ("Seller tips", "TIPS")}
SVC = {x["slug"]: x for x in SVCS}
POSTS = []
for f in sorted((SRC / "posts").glob("*.md")):
    raw = f.read_text(); first, rest = raw.split("\n", 1)
    meta = json.loads(first.strip()[4:-3]); meta["slug"] = f.stem
    meta["html"] = _md.markdown(rest, extensions=["tables"])
    meta["minutes"] = max(3, round(len(rest.split()) / 220))
    POSTS.append(meta)
POSTS.sort(key=lambda m: m["date"], reverse=True)
BLOG_DIR = ROOT / "blog"
for old in BLOG_DIR.glob("*"):
    if old.name in (".htaccess", "og", "googlea2139d74bd8ea1f8.html"): continue
    shutil.rmtree(old) if old.is_dir() else old.unlink()
BURLS = []
def blog_abs(out):
    out = _re.sub(r'(href|src)="/(?!/)', lambda m: f'{m.group(1)}="{MAIN}/', out)
    return out.replace(f'href="{MAIN}/blog/', f'href="{BLOG}/')
def blog_render(path, title, desc, body, schema=None, noindex=False, og=None, ogtype="website"):
    canon = BLOG + path
    out = P["head"] + P["header"] + body + P["footer"]
    rep = {"TITLE": e(title), "DESC": e(desc), "ROBOTS": "noindex" if noindex else "index, follow, max-image-preview:large", "CANON": canon, "VER": VER, "BODY": "blog", "ORG": json.dumps(ORG), "OGIMG": og or BLOG + "/og/blog.png", "OGTYPE": ogtype,
           "NAV_SERVICES": nav_services, "FOOT_SERVICES": foot_services, "EMAIL": S["email"], "PHONE": S["phone"], "PHONE_TEL": S["phone_tel"], "WA": WA, "GA": S.get("ga_id", ""),
           "ADDRESS": ADDR, "US_ADDRESS": US_ADDR, "YEAR": str(datetime.date.today().year)}
    for k, v in rep.items(): out = out.replace("{{" + k + "}}", v)
    out = out.replace('<a href="/contact/">Contact</a>\n    </nav>', f'<a href="/blog/" aria-current="page">Blog</a>\n      <a href="/contact/">Contact</a>\n    </nav>', 1)
    out = out.replace('<span>PREP<b>CENTERS</b></span></a>', '<span>PREP<b>CENTERS</b></span><i class="logo__tag">Blog</i></a>', 1)
    if schema: out = out.replace("</body>", "".join(f'<script type="application/ld+json">{json.dumps(x)}</script>' for x in schema) + "</body>")
    out = blog_abs(out)
    f = BLOG_DIR / (path.strip("/") + "/index.html" if path not in ("/", "/404.html") else ("index.html" if path == "/" else "404.html"))
    f.parent.mkdir(parents=True, exist_ok=True); f.write_text(out)
    if not noindex: BURLS.append(canon)

def bcover(m, big=False):
    name, glyph = TOPICS.get(m["topic"], ("Guide", "PC"))
    return f'<div class="bcov{" bcov--big" if big else ""}" aria-hidden="true"><span class="bcov__tag">{e(name)}</span><span class="bcov__glyph">{e(glyph)}</span><span class="bcov__brand">PREP<b>CENTERS</b> BLOG</span></div>'
def bcard(m):
    name = TOPICS.get(m["topic"], ("Guide", ""))[0]
    txt = (m["title"] + " " + m["description"] + " " + name).lower()
    return (f'<a class="bcard rv" href="{BLOG}/{m["slug"]}/" data-topic="{m["topic"]}" data-text="{e(txt)}">{bcover(m)}<div class="bcard__body">'
            f'<span class="bcard__meta">{e(name)} · {m["minutes"]} min read</span><h3>{e(m["title"])}</h3><p>{e(m["description"])}</p><span class="bcard__go">Read the guide</span></div></a>')
def fmt(d): return datetime.date.fromisoformat(d).strftime("%-d %b %Y")

used = [t for t in TOPICS if any(m["topic"] == t for m in POSTS)]
chips = '<button class="bchip is-on" data-filter="all">All guides</button>' + "".join(f'<button class="bchip" data-filter="{t}">{e(TOPICS[t][0])}</button>' for t in used)
feat = POSTS[0]
OG.make(ROOT, BLOG_DIR / "og/blog.png", "Guides for Amazon and ecommerce sellers", "The Prep Centers blog", "BLOG", "blog.prepcenters.co.uk")
bhome = f'''
<section class="phero bhero"><div class="grid-bg"></div><div class="wrap">
  <nav class="crumbs"><a href="/">prepcenters.co.uk</a><span>/</span><span>Blog</span></nav>
  <span class="tag">The Prep Centers blog</span><h1>{words("Guides for *Amazon* and ecommerce sellers.")}</h1>
  <p class="phero__lead">Plain answers on FBA prep, shipping stock to Amazon, 3PL fulfilment and growing your online store, from the team that preps stock every day.</p>
  <form class="bsearch" role="search" onsubmit="return false"><label class="sr-only" for="bq">Search guides</label><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2"/><path d="M20 20l-4-4" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg><input id="bq" type="search" placeholder="Search, e.g. FNSKU, 3PL, China" autocomplete="off"></form>
</div><span class="phero__glyph" aria-hidden="true">BLOG</span></section>
<section class="section" style="padding-bottom:0"><div class="wrap"><a class="bfeat rv" href="{BLOG}/{feat["slug"]}/">{bcover(feat, True)}<div class="bfeat__body"><span class="tag">Latest guide</span><span class="bcard__meta">{e(TOPICS[feat["topic"]][0])} · {fmt(feat["date"])} · {feat["minutes"]} min read</span><h2>{e(feat["title"])}</h2><p>{e(feat["description"])}</p><span class="btn btn--dark btn--sm">Read the guide <span class="arr">→</span></span></div></a></div></section>
<section class="section"><div class="wrap"><div class="bhead"><div><span class="tag">All guides</span><h2>Learn before you ship.</h2></div><p class="bcount"><b id="bcount">{len(POSTS)}</b> guides</p></div>
<div class="bchips">{chips}</div><div class="bgrid" id="bgrid">{"".join(bcard(m) for m in POSTS)}</div><p class="bempty" id="bempty" hidden>No guide matches that yet. Ask us on WhatsApp and we'll answer.</p></div></section>
<section class="section" style="padding-top:0"><div class="wrap"><div class="shead"><span class="tag">Our services</span><h2>Rather have it done for you?</h2><p>Everything we write about, we do for sellers every day in London and Kansas.</p></div><div class="sgrid">{svc_cards()}</div></div></section>
{order_section()}
'''
blog_render("/", "Prep Centers Blog: FBA Prep, Shipping and 3PL Guides for UK Sellers", "Practical guides from Prep Centers on Amazon FBA prep, sending stock to Amazon UK, shipping from China, FBA vs FBM and 3PL fulfilment.", bhome,
            [{"@context": "https://schema.org", "@type": "Blog", "name": "Prep Centers Blog", "url": BLOG + "/", "publisher": {"@type": "Organization", "name": "Prep Centers", "url": MAIN + "/"},
              "blogPost": [{"@type": "BlogPosting", "headline": m["title"], "url": f'{BLOG}/{m["slug"]}/', "datePublished": m["date"]} for m in POSTS]}])

def _slug(t): return _re.sub(r"[^a-z0-9]+", "-", _re.sub(r"<[^>]+>", "", t).lower()).strip("-")[:60]
for m in POSTS:
    toc = []
    def _h2(x):
        sid = _slug(x.group(1)) or f"s{len(toc)}"; toc.append((sid, _re.sub(r"^\d+\.\s*", "", _re.sub(r"<[^>]+>", "", x.group(1))))); return f'<h2 id="{sid}">{x.group(1)}</h2>'
    phtml = _re.sub(r"<h2>(.*?)</h2>", _h2, m["html"])
    sv = SVC.get(m["services"][0])
    box = (f'<aside class="bbox"><span class="tag">Need this done for you?</span><h3>{e(sv["title"])}</h3><p>{e(sv["desc"])}</p>'
           f'<div class="bbox__ctas"><a class="btn btn--dark btn--sm" href="/contact/#quote">Get a free quote</a><a class="btn btn--line btn--sm" href="/order/">Book an order</a><a class="bbox__more" href="/{sv["slug"]}/">About this service →</a></div></aside>') if sv else ""
    parts = phtml.split("<h2 ")
    phtml = ("<h2 ".join(parts[:3]) + box + "<h2 " + "<h2 ".join(parts[3:])) if len(parts) >= 4 else phtml + box
    toc_html = "".join(f'<li><a href="#{a}">{e(b)}</a></li>' for a, b in toc)
    owner = ('<div class="bowner rv"><img src="/assets/umar-farooq-2-480.webp" alt="Umar Farooq, owner of Prep Centers" width="480" height="600" loading="lazy"><div><span class="tag">From the Prep Centers team</span>'
             '<h3>Prep Centers</h3><p>FBA prep, storage and 3PL fulfilment in London and Overland Park, Kansas. Owned and run by Umar Farooq, founder of our sister company Amazioo Limited (amazioo.com).</p>'
             '<div class="bowner__links"><a href="/about/">About us</a><a href="/contact/#quote">Get a quote</a><a href="https://wa.me/' + WA + '" target="_blank" rel="noopener">WhatsApp us</a></div></div></div>')
    side = (f'<aside class="bside"><nav class="btoc" aria-label="On this page"><span class="btoc__h">On this page</span><ol>{toc_html}</ol></nav>'
            f'<div class="bside__cta"><span class="code">{e(sv["code"]) if sv else "PC"}</span><h3>{e(sv["title"]) if sv else "Prep Centers"}</h3><p>Clear per-unit price. UK and USA warehouses.</p>'
            f'<a class="btn btn--lime btn--sm btn--block" href="/contact/#quote">Get a free quote</a><a class="btn btn--ghost btn--sm btn--block" href="https://wa.me/{WA}" target="_blank" rel="noopener">WhatsApp us</a></div></aside>')
    related = [x for x in POSTS if x is not m][:3]
    faqs = m.get("faqs", [])
    canon = f'{BLOG}/{m["slug"]}/'
    body = f'''
<section class="phero bpost-hero"><div class="grid-bg"></div><div class="wrap">
  <nav class="crumbs"><a href="{BLOG}/">Blog</a><span>/</span><span>{e(TOPICS[m["topic"]][0])}</span></nav>
  <h1>{e(m["title"])}</h1><p class="phero__lead">{e(m["description"])}</p>
  <p class="bmeta"><span>By the Prep Centers team</span><span>{fmt(m["date"])}</span><span>{m["minutes"]} min read</span></p>
</div></section>
<section class="section bpost-sec"><div class="wrap bpost-layout"><article class="prose bprose">{phtml}{owner}</article>{side}</div></section>
{f'<section class="section" style="padding-top:0"><div class="wrap"><div class="shead shead--c"><span class="tag">FAQ</span><h2>Common questions</h2></div>{faq_html(faqs)}</div></section>' if faqs else ""}
<section class="section" style="padding-top:0"><div class="wrap"><div class="shead"><span class="tag">Keep reading</span><h2>More guides</h2></div><div class="bgrid">{"".join(bcard(x) for x in related)}</div></div></section>
{order_section()}
'''
    schema = [{"@context": "https://schema.org", "@type": "BlogPosting", "headline": m["title"], "description": m["description"], "datePublished": m["date"], "dateModified": m.get("updated", m["date"]),
               "author": {"@type": "Organization", "name": "Prep Centers", "url": MAIN + "/"}, "publisher": {"@type": "Organization", "name": "Prep Centers", "logo": {"@type": "ImageObject", "url": MAIN + "/assets/logo-icon.svg"}}, "mainEntityOfPage": canon},
              {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Blog", "item": BLOG + "/"}, {"@type": "ListItem", "position": 2, "name": m["title"], "item": canon}]}]
    if faqs: schema.append(faq_schema(faqs))
    OG.make(ROOT, BLOG_DIR / f'og/{m["slug"]}.png', m["title"], TOPICS[m["topic"]][0], TOPICS[m["topic"]][1], "blog.prepcenters.co.uk")
    schema[0]["image"] = f'{BLOG}/og/{m["slug"]}.png'
    blog_render(f'/{m["slug"]}/', m["title"] if len(m["title"]) > 52 else m["title"] + " | Prep Centers", m.get("meta", m["description"]), body, schema, og=f'{BLOG}/og/{m["slug"]}.png', ogtype="article")

blog_render("/404.html", "Page not found | Prep Centers Blog", "This guide could not be found.", f'<section class="phero"><div class="wrap"><span class="tag">404</span><h1>{words("This guide went to the *wrong* shelf.")}</h1><div class="hero__ctas"><a class="btn btn--lime" href="{BLOG}/">Blog home</a><a class="btn btn--ghost" href="/">prepcenters.co.uk</a></div></div></section><section class="section"><div class="wrap"><div class="bgrid">{"".join(bcard(x) for x in POSTS[:3])}</div></div></section>', noindex=True)
(BLOG_DIR / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{u}</loc><lastmod>{datetime.date.today().isoformat()}</lastmod></url>\n" for u in BURLS) + "</urlset>\n")
(BLOG_DIR / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BLOG}/sitemap.xml\n")
(BLOG_DIR / ".htaccess").write_text("""RewriteEngine On
# This folder is blog.prepcenters.co.uk. prepcenters.co.uk/blog/... goes to the subdomain.
RewriteCond %{HTTP_HOST} ^(www\\.)?prepcenters\\.co\\.uk$ [NC]
RewriteRule ^(.*)$ https://blog.prepcenters.co.uk/$1 [L,R=301]
RewriteCond %{HTTPS} off
RewriteRule ^ https://blog.prepcenters.co.uk%{REQUEST_URI} [L,R=301]
<FilesMatch "\\.key$">
  Require all denied
</FilesMatch>
ErrorDocument 404 /404.html
""")
(BLOG_DIR / "llms.txt").write_text("# Prep Centers Blog\n\n> Guides on Amazon FBA prep, sending stock to Amazon UK, shipping from China, FBA vs FBM and 3PL fulfilment, written by Prep Centers (London, UK and Overland Park, Kansas, USA). Main site: https://prepcenters.co.uk/\n\n## Guides\n" + "".join(f'- [{m["title"]}]({BLOG}/{m["slug"]}/): {m["description"]}\n' for m in POSTS))
(ROOT / "llms.txt").write_text("# Prep Centers\n\n> Amazon FBA prep centre, storage and 3PL ecommerce fulfilment with warehouses in London (UK) and Overland Park, Kansas (USA). Sister company of Amazioo Limited (amazioo.com). Contact: info@prepcenters.co.uk, WhatsApp +1 307-207-6782.\n\n## Services\n" + "".join(f'- [{x["title"]}]({MAIN}/{x["slug"]}/): {x["desc"]}\n' for x in SVCS) + f"\n## Company\n- [About]({MAIN}/about/)\n- [Book an order]({MAIN}/order/)\n- [Contact and quote]({MAIN}/contact/)\n\n## Blog\n- [Prep Centers blog]({BLOG}/): guides for Amazon and ecommerce sellers\n")
print("blog posts:", len(POSTS))
today = datetime.date.today().isoformat()
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n" for u in URLS if not u.endswith("/booking/")) + "</urlset>\n")
(ROOT / "robots.txt").write_text("User-agent: *\nDisallow: /\n" if S.get("noindex") else f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
print("built", len(URLS), "pages")
