#!/usr/bin/env python3
"""Build script: python3 build.py  -> writes the site into ./public
Add articles by adding a file to articles/ (copy articles/gas_stove_clean.py)."""
import os, json, glob, importlib.util, shutil, html

SITE = "https://YOUR-DOMAIN.com"      # change before publishing
EMAIL = "sattushikari@gmail.com"      # check this address
NAME = ("Smart Home & Daily Life Tips", "स्मार्ट होम और डेली लाइफ टिप्स")
OUT = "public"
CATS = [
 ("gas-stove-lpg", ("Gas Stove & LPG Cooking", "गैस स्टोव और एलपीजी"), "🔥"),
 ("kitchen-chimney", ("Kitchen Chimney", "किचन चिमनी"), "🌀"),
 ("pressure-cooker-kitchen", ("Pressure Cooker & Kitchen", "प्रेशर कुकर और किचन"), "🍲"),
 ("cooler-ac", ("Cooler & Air Conditioner", "कूलर और एसी"), "❄️"),
 ("furniture-almirah", ("Furniture & Almirah", "फर्नीचर और अलमारी"), "🗄️"),
 ("water-tank-ro", ("Water Tank & RO", "पानी की टंकी और आरओ"), "💧"),
 ("bike-vehicle", ("Bike & Vehicle Care", "बाइक और वाहन"), "🏍️"),
 ("washing-machine", ("Washing Machine", "वॉशिंग मशीन"), "🧺"),
 ("refrigerator", ("Refrigerator", "रेफ्रिजरेटर"), "🧊"),
 ("daily-life", ("Daily Life Topics", "रोज़मर्रा के टिप्स"), "🏠"),
]
CAT = {c[0]: c for c in CATS}

def L(t):
    return f'<span data-l="en">{t[0]}</span><span data-l="hi">{t[1]}</span>'

CSS = """:root{--bg:#fff;--fg:#1d2733;--mut:#5b6877;--pri:#0b6e4f;--acc:#f4a300;--card:#f4f7f6;--bd:#dfe6e3}
@media(prefers-color-scheme:dark){:root{--bg:#10171a;--fg:#e8eef0;--mut:#9fb0b7;--pri:#4fd1a1;--card:#18232a;--bd:#26343c}}
*{box-sizing:border-box}body{margin:0;font:17px/1.7 system-ui,"Noto Sans Devanagari",Segoe UI,Roboto,sans-serif;background:var(--bg);color:var(--fg)}
[data-l=hi]{display:none}body.hi [data-l=en]{display:none}body.hi [data-l=hi]{display:inline}
a{color:var(--pri)}img{max-width:100%;height:auto;border-radius:10px;display:block}
header{position:sticky;top:0;background:var(--bg);border-bottom:1px solid var(--bd);z-index:5}
.w{max-width:1040px;margin:auto;padding:0 16px}.bar{display:flex;gap:12px;align-items:center;flex-wrap:wrap;padding:10px 0}
.logo{font-weight:800;font-size:1.1rem;text-decoration:none;color:var(--pri)}nav{display:flex;gap:14px;flex-wrap:wrap;font-size:.9rem;margin-left:auto}
nav a{text-decoration:none;color:var(--fg)}input,button{font:inherit;padding:7px 12px;border-radius:8px;border:1px solid var(--bd);background:var(--card);color:var(--fg)}
button{cursor:pointer}#sr{position:absolute;background:var(--bg);border:1px solid var(--bd);border-radius:8px;max-width:420px;display:none}
#sr a{display:block;padding:8px 12px;text-decoration:none;color:var(--fg)}
.hero{background:linear-gradient(135deg,var(--pri),#14507a);color:#fff;padding:44px 0}.hero h1{margin:0 0 8px;font-size:2rem}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:16px;margin:18px 0}
.card{background:var(--card);border:1px solid var(--bd);border-radius:12px;padding:16px;text-decoration:none;color:var(--fg)}
.card b{display:block;margin-bottom:4px}.card small{color:var(--mut)}.em{font-size:2rem}
article{max-width:760px;margin:24px auto}article h2{margin-top:1.6em}figure{margin:18px 0}figcaption{font-size:.85rem;color:var(--mut)}
.note{background:#fff3cd;color:#4a3900;border-left:5px solid var(--acc);padding:12px 16px;border-radius:8px}
.ad{min-height:90px;margin:20px 0;text-align:center;color:var(--mut);font-size:.75rem}
footer{border-top:1px solid var(--bd);margin-top:40px;padding:20px 0;font-size:.9rem;color:var(--mut)}footer a{margin-right:12px}
details{background:var(--card);border-radius:8px;padding:10px 14px;margin:8px 0}"""

JS = """const b=document.body;function sl(l){b.className=l=='hi'?'hi':'';b.lang=l;try{localStorage.setItem('lg',l)}catch(e){}}
try{sl(localStorage.getItem('lg')||'en')}catch(e){}
document.getElementById('lg').onclick=()=>sl(b.className=='hi'?'en':'hi');
let ix=null;const q=document.getElementById('q'),r=document.getElementById('sr');
q.oninput=async()=>{if(!ix)ix=await (await fetch('/search.json')).json();const v=q.value.toLowerCase().trim();
const m=v?ix.filter(a=>(a.en+' '+a.hi+' '+a.c).toLowerCase().includes(v)).slice(0,8):[];
r.innerHTML=m.map(a=>`<a href="${a.u}">${a.en}</a>`).join('')||(v?'<a>No results / कोई परिणाम नहीं</a>':'');r.style.display=v?'block':'none'}"""

def page(path, title, desc, body, extra_head=""):
    nav = "".join(f'<a href="/category/{s}/">{c[2]}</a>' for s, _, c in [(x[0], 0, x) for x in CATS][:0])
    cats = "".join(f'<a href="/category/{s}/">{L(n)}</a>' for s, n, _ in CATS[:5])
    h = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}"><link rel="canonical" href="{SITE}{path}">
<link rel="stylesheet" href="/style.css">{extra_head}
<!-- AdSense: paste your verification script here after approval -->
</head><body><header><div class="w bar"><a class="logo" href="/">🏠 {L(NAME)}</a>
<div style="position:relative"><input id="q" type="search" placeholder="Search / खोजें" aria-label="Search"><div id="sr"></div></div>
<button id="lg" aria-label="Language">हिं / EN</button><nav>{cats}<a href="/about/">{L(("About","हमारे बारे में"))}</a></nav></div></header>
<main>{body}</main><footer><div class="w">
<a href="/about/">About</a><a href="/contact/">Contact</a><a href="/privacy-policy/">Privacy Policy</a><a href="/disclaimer/">Disclaimer</a><a href="/terms/">Terms</a>
<p>© 2026 {NAME[0]}. {L(("Information only. Not professional advice.","केवल जानकारी के लिए, पेशेवर सलाह नहीं।"))}</p></div></footer><script src="/app.js"></script></body></html>"""
    p = os.path.join(OUT, path.strip("/"), "index.html")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(h)

def img(a, i, im):
    f, alt, cap = im
    web = f"images/{a['slug']}-{i}.webp"
    if not os.path.exists(os.path.join("assets", web)):
        return ""  # no photo yet: show nothing
    src = "/" + web
    lazy = "" if i == 1 else ' loading="lazy"'
    return f'<figure><img src="{src}" alt="{html.escape(alt)}" width="800" height="450"{lazy}><figcaption>{L(cap)}</figcaption></figure>'

def ul(items, tag="ul"):
    return f"<{tag}>" + "".join(f"<li>{L(x)}</li>" for x in items) + f"</{tag}>"

def article(a, all_a):
    H = lambda t: f"<h2>{L(t)}</h2>"
    imgs = a["images"]
    steps = "<ol>" + "".join(f"<li><b>{L(s[0])}</b> {L(s[1])}</li>" for s in a["steps"]) + "</ol>"
    faq = "".join(f"<details><summary><b>{L(q)}</b></summary><p>{L(ans)}</p></details>" for q, ans in a["faq"])
    rel = "".join(f'<li><a href="/{r["cat"]}/{r["slug"]}/">{L(r["title"])}</a></li>' for r in all_a if r["slug"] in a["related"])
    cat = CAT[a["cat"]]
    body = f"""<div class="w"><article><p><a href="/category/{cat[0]}/">{cat[2]} {L(cat[1])}</a> · {a["date"]}</p>
<h1>{L(a["title"])}</h1>{img(a,1,imgs[0])}<p>{L(a["intro"])}</p><div class="ad"><!-- ad slot 1 --></div>
{H(("What you need","ज़रूरी सामान"))}{ul(a["materials"])}{img(a,2,imgs[1])}
{H(("Step-by-step method","स्टेप-बाय-स्टेप तरीका"))}{steps}{img(a,3,imgs[2])}{img(a,4,imgs[3])}
<div class="ad"><!-- ad slot 2 --></div>
{H(("Common mistakes to avoid","आम गलतियाँ"))}{ul(a["mistakes"])}
{H(("Safety precautions","सुरक्षा सावधानियाँ"))}<div class="note">{ul(a["safety"])}</div>
{H(("FAQ","अक्सर पूछे जाने वाले सवाल"))}{faq}{H(("Related articles","संबंधित लेख"))}<ul>{rel}</ul></article></div>"""
    ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q[0], "acceptedAnswer": {"@type": "Answer", "text": x[0]}} for q, x in a["faq"]]})
    page(f'/{a["cat"]}/{a["slug"]}/', a["meta_title"], a["meta_desc"], body, f'<script type="application/ld+json">{ld}</script>')

LEGAL = {
 "about": (("About Us", "हमारे बारे में"), ("We publish simple, original guides on cleaning, maintaining and troubleshooting home appliances, bikes and household items in Hindi and English. Every guide is written to be practical and safe. Where a job needs a licensed technician (gas, electrical, wiring) we say so clearly.", "हम घरेलू उपकरणों, बाइक और घर की चीज़ों की सफाई, देखभाल और आम समस्याओं पर आसान और मौलिक गाइड हिंदी व अंग्रेज़ी में प्रकाशित करते हैं। जहाँ काम किसी लाइसेंसधारी तकनीशियन का हो (गैस, बिजली), वहाँ हम साफ़ बताते हैं।")),
 "contact": (("Contact Us", "संपर्क करें"), (f"Questions, corrections or suggestions? Email us at <a href='mailto:{EMAIL}'>{EMAIL}</a>.", f"सवाल, सुधार या सुझाव के लिए ईमेल करें: <a href='mailto:{EMAIL}'>{EMAIL}</a>।")),
 "privacy-policy": (("Privacy Policy", "गोपनीयता नीति"), ("We do not require registration. Standard server logs and analytics may record anonymous visit data. Third-party advertisers such as Google AdSense may use cookies to show ads; you can manage ad personalisation in your Google Ads Settings. Your language choice is stored only in your browser. We never sell personal data. Contact us to request any information we hold about you.", "हम पंजीकरण नहीं माँगते। सर्वर लॉग और एनालिटिक्स गुमनाम विज़िट डेटा दर्ज कर सकते हैं। Google AdSense जैसे विज्ञापनदाता विज्ञापन दिखाने के लिए कुकी का उपयोग कर सकते हैं; आप Google Ads Settings में इसे बदल सकते हैं। भाषा की पसंद केवल आपके ब्राउज़र में रहती है। हम व्यक्तिगत डेटा नहीं बेचते।")),
 "disclaimer": (("Disclaimer", "अस्वीकरण"), ("Content is for general information only and is not professional advice. Appliances differ by brand and model; follow your manual. Gas, LPG and electrical faults must be handled by a qualified technician or your gas supplier. We are not liable for damage resulting from use of this information.", "सामग्री केवल सामान्य जानकारी के लिए है, पेशेवर सलाह नहीं। उपकरण ब्रांड और मॉडल के अनुसार अलग होते हैं; अपना मैनुअल देखें। गैस, एलपीजी और बिजली की खराबी योग्य तकनीशियन या गैस एजेंसी से ही ठीक कराएँ।")),
 "terms": (("Terms and Conditions", "नियम और शर्तें"), ("By using this site you agree to use its content at your own risk. Content is copyrighted and may not be republished without permission. We may update articles and these terms at any time.", "इस साइट का उपयोग करके आप सहमत होते हैं कि सामग्री का उपयोग आपके अपने जोखिम पर है। सामग्री कॉपीराइट है और अनुमति के बिना दोबारा प्रकाशित नहीं की जा सकती। हम लेख और शर्तें कभी भी बदल सकते हैं।")),
}

def main():
    shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
    if os.path.isdir("assets"): shutil.copytree("assets", OUT, dirs_exist_ok=True)
    open(f"{OUT}/style.css", "w").write(CSS); open(f"{OUT}/app.js", "w").write(JS)
    A = []
    for f in sorted(glob.glob("articles/*.py")):
        s = importlib.util.spec_from_file_location("m", f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
        A.append(m.ARTICLE)
    A.sort(key=lambda a: a["date"], reverse=True)
    for a in A: article(a, A)
    card = lambda a: f'<a class="card" href="/{a["cat"]}/{a["slug"]}/"><small>{L(CAT[a["cat"]][1])}</small><b>{L(a["title"])}</b></a>'
    cc = "".join(f'<a class="card" href="/category/{s}/"><span class="em">{e}</span><b>{L(n)}</b></a>' for s, n, e in CATS)
    home = f'<section class="hero"><div class="w"><h1>{L(NAME)}</h1><p>{L(("Simple, safe, step-by-step guides for your home, kitchen and bike.","आपके घर, किचन और बाइक के लिए आसान और सुरक्षित गाइड।"))}</p></div></section><div class="w"><h2>{L(("Categories","श्रेणियाँ"))}</h2><div class="grid">{cc}</div><div class="ad"><!-- ad slot --></div><h2>{L(("Latest articles","नए लेख"))}</h2><div class="grid">{"".join(card(a) for a in A)}</div><h2>{L(("Popular articles","लोकप्रिय लेख"))}</h2><div class="grid">{"".join(card(a) for a in A[:6])}</div></div>'
    page("/", NAME[0] + " | Home, Kitchen & Bike Care Guides", "Hindi and English step-by-step guides to clean and maintain gas stoves, chimneys, coolers, water tanks, bikes and more.", home)
    for s, n, e in CATS:
        items = "".join(card(a) for a in A if a["cat"] == s) or f'<p>{L(("Articles coming soon.","लेख जल्द आ रहे हैं।"))}</p>'
        page(f"/category/{s}/", f"{n[0]} Guides | {NAME[0]}", f"Guides on {n[0]}.", f'<div class="w"><h1>{e} {L(n)}</h1><div class="grid">{items}</div></div>')
    for k, (t, b) in LEGAL.items():
        page(f"/{k}/", f"{t[0]} | {NAME[0]}", t[0], f'<div class="w"><article><h1>{L(t)}</h1><p>{L(b)}</p></article></div>')
    json.dump([{"u": f'/{a["cat"]}/{a["slug"]}/', "en": a["title"][0], "hi": a["title"][1], "c": CAT[a["cat"]][1][0]} for a in A], open(f"{OUT}/search.json", "w"), ensure_ascii=False)
    urls = ["/"] + [f"/category/{c[0]}/" for c in CATS] + [f"/{k}/" for k in LEGAL] + [f'/{a["cat"]}/{a["slug"]}/' for a in A]
    open(f"{OUT}/sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{SITE}{u}</loc></url>" for u in urls) + "</urlset>")
    open(f"{OUT}/robots.txt", "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    open(f"{OUT}/.nojekyll", "w").write("")
    print(len(A), "articles,", len(urls), "pages built")

main()
