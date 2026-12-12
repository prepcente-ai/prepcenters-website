# Prep Centers SEO playbook

Sites: https://prepcenters.co.uk (main site, sells the services) and https://blog.prepcenters.co.uk (guides).
Repo: prepcente-ai/prepcenters-website. Hostinger deploys automatically about 30-60 seconds after a push to the default branch.
Goal: bring UK and US Amazon/ecommerce sellers to the blog through Google, then send them to the service pages to ask for a quote or book an order.

## Weekly schedule (Asia/Karachi day)
- Monday and Thursday: write and publish ONE new blog guide (first `todo` row in src/seo/TOPICS.md).
- Wednesday: keyword and competitor research with web search. Add 4-6 new `todo` topics to TOPICS.md (no duplicates of existing posts or topics). Look at what UK sellers ask (Amazon Seller Forums, Reddit r/FulfillmentByAmazon, "People also ask", competitor prep-centre blogs). Prefer questions with buyer intent that our services answer.
- Saturday: health check. Run `python3 build.py && python3 seo_check.py`, fix every error and the worst warnings, then improve ONE service page (in src/services.json: clearer lead, an extra useful FAQ, better includes). Rotate service pages; note which one in LOG.md.
- Tuesday, Friday, Sunday: no run.

## How a blog post is made
1. File: `src/posts/<slug>.md`. First line is JSON front matter inside an HTML comment, then Markdown:
   `<!--{"title": "...", "description": "...", "meta": "...", "date": "YYYY-MM-DD", "topic": "fba-prep|shipping|fulfilment|seller-tips", "services": ["<service slug>", ...], "faqs": [["Q", "A"], ...]}-->`
   - title: 45-70 characters, contains the main keyword, written for UK sellers where it fits.
   - description: one or two sentences (shown on cards). meta: 120-158 characters for Google.
   - services: 1-3 slugs from src/services.json, most relevant first (the first one gets the "Need this done for you?" box).
   - faqs: exactly 3 real questions with short, factual answers.
2. Body: 900-1500 words. Plain English, short paragraphs, `##` headings (numbered `## 1.` for step-by-step posts), lists where useful. Start with 2-3 sentences that answer the question directly. End with a short section on how Prep Centers helps (London and Overland Park, Kansas), without hard selling.
3. Slug: lowercase-with-hyphens, keyword first, ends in `-uk` when the topic is UK-specific.
4. If the slug is one of the old WordPress posts listed in TOPICS.md, also change its redirect line in the root `.htaccess` so it points to `https://blog.prepcenters.co.uk/<slug>/` instead of the blog home.
5. Run `python3 build.py && python3 seo_check.py`. Push only with 0 errors.

## Hard rules
- Never invent facts, prices, fees, client numbers, reviews, testimonials, case studies, awards, turnaround times or guarantees. Do not put Prep Centers prices in posts; say "ask for a quote".
- Amazon rules, fees, customs/VAT figures change: check them against official sources (sellercentral.amazon.co.uk help pages, GOV.UK) in the same run, and phrase carefully ("check the current rules"). If unsure, leave the number out.
- Write original text. Never copy sentences from other sites.
- Do not change the design (css, js), header or footer navigation, contact details, addresses, the reviews, the owner section, `googlea2139d74bd8ea1f8.html` (root and blog/), or the cookie/analytics code.
- The blog stays out of the main site's header and footer. Links from the main site to the blog only through the "From our blog" sections that build.py makes.
- No stock photos of people, no fake screenshots.
- One commit per run. End the commit message with the attribution lines the session gives.

## After pushing
- Wait about 60 seconds and check the live URL with WebFetch (the new post on blog.prepcenters.co.uk, or the changed page).
- If it is not live after 3 minutes, push an empty commit "Trigger deploy" once and check again.
- Append a line to src/seo/LOG.md: date, what was done, URL(s), problems.
