"""Generate the Janush Interiors static site.
usage: python3 site.py <out_dir> <logo_dir> <prod|preview>
prod    -> clean URLs (/modular-kitchen) for Cloudflare Pages
preview -> relative .html links for the in-chat preview
"""
import json, os, sys, shutil, html
from content import SITE, AREAS, SERVICES, HOME_FAQ, PROCESS, PRINCIPLES

OUT, LOGO, MODE = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
BASE = "https://janush.in"
SUPA_URL = "https://llivrngsbkmfjweovlyx.supabase.co"
SUPA_KEY = "sb_publishable_lgMNohWjv1DP-BRNdBX_PQ_I7PYd75A"  # public by design; RPC validates + rate limits
S = SITE
E = html.escape
def ph(v): return v.startswith("[") or v.startswith("+9100") or v.startswith("9100")

def L(path):
    """Internal link for the current mode."""
    if MODE == "prod": return path
    p, _, frag = path.partition("#")
    f = "index.html" if p in ("", "/") else p.strip("/") + ".html"
    return f + ("#" + frag if frag else "")
def asset(name): return ("/" + name) if MODE == "prod" else name

for f in ["logo-on-light.svg", "logo-on-dark.svg", "mark.svg", "favicon.svg"]:
    shutil.copy(os.path.join(LOGO, f), os.path.join(OUT, f))
LOGO_LIGHT = open(os.path.join(LOGO, "logo-on-light.svg")).read()
LOGO_DARK = open(os.path.join(LOGO, "logo-on-dark.svg")).read()

# ---------- tiles ----------
I,B,G,T,Lm,L2 = "#262320","#B98A3E","#35544A","#7A4B2A","#ECEAE3","#DCD6C9"
DEFS = f"""<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
<symbol id="t-a" viewBox="0 0 100 100"><rect width="100" height="100" fill="{Lm}"/><path d="M0 0h50A50 50 0 0 1 0 50z" fill="{I}"/><path d="M100 0v50A50 50 0 0 1 50 0z" fill="{G}"/><path d="M100 100h-50A50 50 0 0 1 100 50z" fill="{I}"/><path d="M0 100v-50A50 50 0 0 1 50 100z" fill="{G}"/><circle cx="50" cy="50" r="7" fill="{B}"/></symbol>
<symbol id="t-b" viewBox="0 0 100 100"><rect width="100" height="100" fill="{I}"/><path d="M50 8L92 50 50 92 8 50z" fill="{B}"/><path d="M50 28L72 50 50 72 28 50z" fill="{I}"/><circle cx="50" cy="50" r="6" fill="{Lm}"/></symbol>
<symbol id="t-c" viewBox="0 0 100 100"><rect width="100" height="100" fill="{Lm}"/><circle cx="50" cy="0" r="24" fill="{T}"/><circle cx="50" cy="100" r="24" fill="{T}"/><circle cx="0" cy="50" r="24" fill="{T}"/><circle cx="100" cy="50" r="24" fill="{T}"/><circle cx="50" cy="50" r="14" fill="{I}"/></symbol>
<symbol id="t-d" viewBox="0 0 100 100"><rect width="100" height="100" fill="{B}"/><path d="M0 0h100L0 100z" fill="{I}"/><path d="M100 100h-42A42 42 0 0 1 100 58z" fill="{Lm}"/></symbol>
<symbol id="t-e" viewBox="0 0 100 100"><rect width="100" height="100" fill="{L2}"/><circle cx="50" cy="50" r="38" fill="none" stroke="{I}" stroke-width="7"/><circle cx="50" cy="50" r="22" fill="none" stroke="{B}" stroke-width="7"/><circle cx="50" cy="50" r="8" fill="{G}"/></symbol>
<symbol id="t-f" viewBox="0 0 100 100"><rect width="100" height="100" fill="{G}"/><rect x="14" y="14" width="72" height="72" fill="none" stroke="{B}" stroke-width="3"/><path d="M14 14L86 86M86 14L14 86" stroke="{B}" stroke-width="3"/></symbol>
<symbol id="t-g" viewBox="0 0 100 100"><rect width="100" height="100" fill="{I}"/><path d="M0 50A50 50 0 0 1 50 0v100A50 50 0 0 1 0 50z" fill="{T}"/><path d="M100 50A50 50 0 0 1 50 100V0a50 50 0 0 1 50 50z" fill="{Lm}"/></symbol>
</defs></svg>"""
def tile(t, rot=0, i=0, cls=""):
    tr = f' transform="rotate({rot} 50 50)"' if rot else ""
    c = f' class="{cls}"' if cls else ""
    return f'<svg{c} viewBox="0 0 100 100" style="--i:{i}" aria-hidden="true"><use href="#t-{t}"{tr}/></svg>'
def tiles(seq): return '<div class="tiles" aria-hidden="true">' + "".join(tile(t,r,i) for i,(t,r) in enumerate(seq)) + "</div>"
HOME_TILES=[("a",0),("b",0),("c",0),("d",90),("b",0),("e",0),("d",270),("a",90),("f",0),("d",0),("a",0),("g",0),("c",0),("g",180),("b",0),("e",0)]
def svc_tiles(t):
    pool=[("c",0),("e",0),("a",0),("d",90),("f",0),("b",0),("g",0),("a",90),("d",180)]
    seq=[p for p in pool if p[0]!=t[0]][:8]; seq.insert(4,t); return seq

# ---------- schema ----------
def ld(o): return '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False) + "</script>"
BIZ_ID = BASE + "/#business"
def business():
    b = {"@context":"https://schema.org","@type":"HomeAndConstructionBusiness","@id":BIZ_ID,
         "name":S["brand"],"legalName":S["legal"],"url":BASE+"/","logo":BASE+"/logo-on-light.svg","image":BASE+"/og.png",
         "description":"Interior design and execution company in Chennai: full home interiors, modular kitchens, wardrobes, false ceilings, renovation, and office and shop interiors.",
         "address":{"@type":"PostalAddress","addressLocality":S["city"],"addressRegion":S["region"],"addressCountry":"IN"},
         "areaServed":[{"@type":"City","name":"Chennai"}]+[{"@type":"Place","name":a+", Chennai"} for a in AREAS],
         "openingHoursSpecification":[{"@type":"OpeningHoursSpecification","dayOfWeek":["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"],"opens":"10:00","closes":"19:00"}],
         "founder":{"@type":"Person","name":S["founder"]},
         "parentOrganization":{"@type":"Organization","name":S["legal"],"identifier":S["cin"]},
         "vatID":S["gstin"],
         "knowsAbout":[s["name"] for s in SERVICES],
         "sameAs":[S["sister"][1]]}
    if not ph(S["street"]): b["address"]["streetAddress"]=S["street"]
    if not ph(S["pincode"]): b["address"]["postalCode"]=S["pincode"]
    if not ph(S["phone_tel"]): b["telephone"]=S["phone_tel"]
    if not ph(S["email"]): b["email"]=S["email"]
    return b
def crumbs_ld(items):
    return ld({"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":i+1,"name":n,"item":BASE+p} for i,(n,p) in enumerate([("Home","/")]+items)]})
def faq_ld(items): return ld({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in items]})

# ---------- page shell ----------
def head(title, desc, path, extra="", noindex=False, page="Home"):
    robots = "noindex,follow" if noindex else "index,follow,max-image-preview:large,max-snippet:-1"
    canon = BASE + (path if path != "/" else "/")
    return f"""<!DOCTYPE html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{canon}">
<link rel="icon" href="{asset('favicon.svg')}" type="image/svg+xml">
<link rel="apple-touch-icon" href="{asset('apple-touch-icon.png')}">
<meta property="og:type" content="website"><meta property="og:site_name" content="{S['brand']}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{canon}"><meta property="og:image" content="{BASE}/og.png"><meta property="og:locale" content="en_IN">
<meta name="twitter:card" content="summary_large_image">
<meta name="geo.region" content="IN-TN"><meta name="geo.placename" content="Chennai">
<meta name="theme-color" content="#ECEAE3">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500&amp;family=Source+Serif+4:opsz,wght@8..60,400;8..60,600&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="{asset('styles.css')}">
{extra}
</head>
<body data-page="{E(page)}">
<a class="skip" href="#main">Skip to content</a>
{'<div class="ph-note">Preview: items in [brackets] (phone, email, address) are placeholders to replace before launch.</div>' if MODE=='preview' else ''}
{DEFS}
"""

NAV = [("Services","/services"),("Renovation","/renovation"),("Offices and shops","/office-interiors"),("Smart home","/smart-home-interiors"),("About","/about"),("Contact","/contact")]
def header(cur):
    items = "".join(f'<a href="{L(p)}"' + (' aria-current="page"' if cur==p else "") + f">{n}</a>" for n,p in NAV)
    return f"""<header class="top" id="top"><div class="wrap">
<a class="logo" href="{L('/')}" aria-label="{S['brand']} home">{LOGO_LIGHT}</a>
<button class="burger" aria-expanded="false" aria-controls="nav" aria-label="Open menu"><span></span></button>
<nav class="main" id="nav" aria-label="Main">{items}<a class="btn" href="#quote">Get a quote</a></nav>
</div></header>
<main id="main">
"""

def footer():
    svc = "".join(f'<a href="{L("/"+s["slug"])}">{s["name"]}</a>' for s in SERVICES)
    tel = f'<a href="tel:{S["phone_tel"]}">{S["phone"]}</a>'
    return f"""</main>
<footer><div class="wrap">
<div class="cols">
<div><a class="logo" href="{L('/')}" aria-label="{S['brand']} home">{LOGO_DARK}</a>
<p style="margin-top:22px;max-width:38ch">Interior design and execution in Chennai. One team, one scope, one itemised quote.</p>
<address>{S['street']}, {S['city']} {S['pincode']}, {S['region']}<br>{tel}<br><a href="mailto:{S['email']}">{S['email']}</a><br>{S['hours']}</address></div>
<div><h4>Services</h4>{svc}</div>
<div><h4>Company</h4><a href="{L('/about')}">About us</a><a href="{L('/projects')}">Projects</a><a href="{L('/faq')}">FAQ</a><a href="{L('/contact')}">Contact</a><a href="{S['sister'][1]}" rel="noopener">{S['sister'][0]}</a><a href="{L('/privacy')}">Privacy policy</a><a href="{L('/terms')}">Terms of use</a></div>
</div>
<div class="legal">{S['brand']} is a brand of {S['legal']} · CIN {S['cin']} · GSTIN {S['gstin']}<br>&copy; 2026 {S['legal']} · Page updated {S['updated']}</div>
</div></footer>
<nav class="bar" aria-label="Quick contact"><a href="tel:{S['phone_tel']}">Call</a><a href="{wa()}" rel="noopener">WhatsApp</a><a class="q" href="#quote">Get a quote</a></nav>
<script>window.JANUSH={json.dumps({"url":SUPA_URL,"key":SUPA_KEY,"phone":S["phone"],"live":MODE=="prod"})}</script>
<script src="{asset('main.js')}" defer></script>
</body></html>
"""

FORM_OPTS = [s["name"] for s in SERVICES] + ["Not sure yet"]
PROP_OPTS = ["Apartment","Villa or independent house","Office","Shop or showroom","Clinic or studio","Other"]
def quote(title, sub, default="Not sure yet"):
    o = "".join(f'<option{" selected" if x==default else ""}>{x}</option>' for x in FORM_OPTS)
    p = "".join(f"<option>{x}</option>" for x in PROP_OPTS)
    return f"""<section class="contact on-ink pad" id="quote"><div class="wrap">
<div><h2>{title}</h2><p class="lede">{sub}</p>
<div class="reach">
<div><small>Call</small><a href="tel:{S['phone_tel']}">{S['phone']}</a></div>
<div><small>WhatsApp</small><a href="{wa()}" rel="noopener">Message us on WhatsApp</a></div>
<div><small>Email</small><a href="mailto:{S['email']}">{S['email']}</a></div>
<div><small>Hours</small><span>{S['hours']}</span></div>
</div></div>
<form class="enq" id="enq" novalidate>
<div class="stepbar" aria-hidden="true"><span class="on"></span><span></span></div>
<fieldset class="step" data-step="1"><legend><h3>Get a free quote</h3><span class="fine">Step 1 of 2 · takes 30 seconds</span></legend>
<div class="fld"><label for="f-name">Name</label><input id="f-name" name="name" autocomplete="name" required maxlength="150"></div>
<div class="fld"><label for="f-phone">Phone or WhatsApp</label><input id="f-phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" required maxlength="20"></div>
<div class="fld"><label for="f-loc">Area in Chennai</label><input id="f-loc" name="location" placeholder="For example, Mogappair" maxlength="200"></div>
<div><button class="btn next" type="button">Continue</button></div>
</fieldset>
<fieldset class="step" data-step="2"><legend><h3>About your project</h3><span class="fine">Step 2 of 2 · all optional</span></legend>
<div class="two"><div class="fld"><label for="f-svc">What do you need?</label><select id="f-svc" name="service">{o}</select></div>
<div class="fld"><label for="f-prop">Property type</label><select id="f-prop" name="property">{p}</select></div></div>
<div class="fld"><label for="f-msg">Size, rooms, timeline</label><textarea id="f-msg" name="message" rows="3" maxlength="2000"></textarea></div>
<div class="fld"><label for="f-email">Email</label><input id="f-email" name="email" type="email" autocomplete="email" maxlength="254"></div>
<div class="actions" style="margin-top:4px"><button class="btn" type="submit">Request a quote</button><button class="btn line back" type="button">Back</button></div>
</fieldset>
<div class="hp" aria-hidden="true"><label for="f-web">Leave this empty</label><input id="f-web" name="website" tabindex="-1" autocomplete="off"></div>
<div class="msg" id="msg" role="status" aria-live="polite"></div>
<p class="fine">No spam calls. We call only about your enquiry, within one working day. See our <a href="{L('/privacy')}">privacy policy</a>.</p>
</form></div></section>
"""

def faq_block(title, items):
    return (f'<section class="pad"><div class="wrap faq"><h2>{title}</h2><div>'
            + "".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q,a in items) + "</div></div></section>")
def process_block(title="From first call to handover"):
    return (f'<section class="pad" id="process"><div class="wrap"><h2>{title}</h2><ol class="steps">'
            + "".join(f"<li><b>{a}</b><span>{b}</span></li>" for a,b in PROCESS) + "</ol></div></section>")
def principles_block():
    return ('<section class="on-ink pad"><div class="wrap"><h2>How we keep your project clear</h2><div class="three">'
            + "".join(f"<div><h3>{a}</h3><p>{b}</p></div>" for a,b in PRINCIPLES) + "</div></div></section>")
def rows(items):
    return '<div class="rows">' + "".join(f'<div class="row">{tile(*t)}<h3>{h}</h3><p>{p}</p></div>' for t,h,p in items) + "</div>"
def svc_grid(exclude=None):
    out = '<div class="svc-grid">'
    for s in SERVICES:
        if s["key"] == exclude: continue
        out += f'<a href="{L("/"+s["slug"])}">{tile(*s["tile"])}<span><b>{s["name"]}</b>{s["short"]}</span></a>'
    return out + "</div>"
MATERIALS = """<section class="pad" style="background:var(--lime2)"><div class="wrap"><h2>Materials named in your quote</h2><p class="lede">Your quotation lists the material, finish and hardware for each item, so you know exactly what goes into your home.</p>
<div class="mats">
<div class="mat"><div class="sw ply"></div><b>Plywood</b><span>BWR and BWP grades</span></div>
<div class="mat"><div class="sw lam"></div><b>Laminates</b><span>Matte, gloss, textured</span></div>
<div class="mat"><div class="sw ven"></div><b>Veneers</b><span>Natural wood finishes</span></div>
<div class="mat"><div class="sw qtz"></div><b>Quartz</b><span>Kitchen and vanity tops</span></div>
<div class="mat"><div class="sw gra"></div><b>Granite</b><span>Durable countertops</span></div>
<div class="mat"><div class="sw hw"></div><b>Hardware</b><span>Hinges, channels, handles</span></div>
</div></div></section>"""
SMART = f"""<section class="pad" id="smart-home" style="background:var(--lime2)"><div class="wrap split2">
<div><h2>Interiors and smart home, planned together</h2>
<p class="lede">Our sister company Janush Automation installs lighting control, smart switches, CCTV and video door phones. Planned with your interiors, the wiring goes in before the false ceiling and panels close, so nothing is cut open later.</p>
<div class="actions"><a class="btn" href="{L('/smart-home-interiors')}">See smart home interiors</a><a class="btn line" href="{S['sister'][1]}" rel="noopener">Visit Janush Automation</a></div></div>
<ul class="combo">
<li><b>Lighting scenes</b>Cove and spot lights in the false ceiling, controlled from your phone or a wall keypad.</li>
<li><b>Motorised curtains</b>Curtain tracks hidden in the ceiling pelmet.</li>
<li><b>TV unit wiring</b>Concealed conduits for TV, sound bar and set-top box.</li>
<li><b>Security</b>CCTV and video door phone points planned with the woodwork.</li>
</ul></div></section>"""
def areas_block():
    return (f'<section class="pad" id="areas"><div class="wrap split2"><div><h2>Interior designers across Chennai</h2>'
            f'<p class="lede">We take up home and office interior projects across Chennai and nearby areas. Not on the list? Ask us.</p></div>'
            f'<ul class="areas">' + "".join(f"<li>{a}</li>" for a in AREAS) + "</ul></div></section>")
def crumb_html(items):
    parts = [f'<a href="{L("/")}">Home</a>'] + [f'<a href="{L(p)}">{n}</a>' if i < len(items)-1 else f'<span aria-current="page">{n}</span>' for i,(n,p) in enumerate(items)]
    return '<nav class="crumbs" aria-label="Breadcrumb">' + " / ".join(parts) + "</nav>"

pages = {}
CUR = {"svc": None}
from urllib.parse import quote as uq
def wa():
    t = f"Hi Janush Interiors, I'm interested in {CUR['svc'].lower()} for my home. Please call me." if CUR['svc'] else "Hi Janush Interiors, I'm interested in interiors for my home. Please call me."
    if CUR['svc']=="Interiors with smart home": t="Hi Janush Interiors, I'm interested in smart home interiors. Please call me."
    if CUR['svc']=="Office and shop interiors": t="Hi Janush Interiors, I'm interested in interiors for my office or shop. Please call me."
    return f"https://wa.me/{S['whatsapp']}?text={uq(t)}"
def page(path, content): pages[path] = content

# ---------- HOME ----------
home = head("Interior Designers in Chennai | Janush Interiors",
  "Interior designers in Chennai for full home interiors, modular kitchens, wardrobes, false ceilings, renovation and offices, with an itemised quote.",
  "/", ld(business())+ld({"@context":"https://schema.org","@type":"WebSite","@id":BASE+"/#website","url":BASE+"/","name":S["brand"],"publisher":{"@id":BIZ_ID},"inLanguage":"en-IN"})+faq_ld(HOME_FAQ), page="Home")
home += header("/") + f"""
<section class="hero"><div class="wrap">
<div><p class="where">Interior designers in Chennai</p>
<h1>Home interiors in Chennai, designed and built by one team.</h1>
<p class="lede">Full home interiors, modular kitchens, wardrobes, false ceilings and makeovers for apartments, villas, offices and shops, with every item priced before work begins.</p>
<div class="actions"><a class="btn" href="#quote">Get a quote</a><a class="btn line" href="{L('/services')}">See services</a></div>
<div class="assure"><div><b>Itemised quote</b>every line priced</div><div><b>Stage-wise payments</b>pay as work completes</div><div><b>One team</b>from design to handover</div></div>
</div>
{tiles(HOME_TILES)}
</div></section>

<section class="pad" style="padding-top:24px"><div class="wrap"><h2>What we design and build</h2>
<p class="lede">Start with one room, or take up the whole home or office.</p>
{svc_grid()}
</div></section>

<section class="duo" aria-label="Who we work with">
<a class="int" href="{L('/full-home-interiors')}">{tile('c',0,0,'ic')}<div><h2>For your new flat or villa</h2><ul><li>Full home interiors</li><li>Modular kitchens</li><li>Wardrobes and storage</li><li>False ceilings and lighting</li></ul></div><span class="go">Full home interiors</span></a>
<a class="con" href="{L('/renovation')}">{tile('e',0,0,'ic')}<div><h2>For the home you live in</h2><ul><li>Painting and wall finishes</li><li>Flooring</li><li>Kitchen and wardrobe upgrades</li><li>Bathroom refresh</li></ul></div><span class="go">Renovation and makeovers</span></a>
</section>
{principles_block()}
{SMART}
{process_block()}
{areas_block()}
{faq_block("Common questions", HOME_FAQ)}
{quote("Planning your interiors?","Share a few details. We will call you, understand the plan and send an itemised quote.")}
""" + footer()
page("/", home)

# ---------- SERVICES HUB ----------
hub = head("Interior Design Services in Chennai | Janush Interiors",
  "Janush Interiors services in Chennai: full home interiors, modular kitchens, wardrobes, false ceilings, renovation, offices and smart home interiors.",
  "/services", crumbs_ld([("Services","/services")])+ld({"@context":"https://schema.org","@type":"ItemList","itemListElement":[{"@type":"ListItem","position":i+1,"url":BASE+"/"+s["slug"],"name":s["name"]} for i,s in enumerate(SERVICES)]}), page="Services")
hub += header("/services") + f"""
<section class="hero slim"><div class="wrap">
<div>{crumb_html([("Services","/services")])}
<h1>Interior design services in Chennai.</h1>
<p class="lede">Everything we design and build, for homes, offices and shops. Each service comes with a site visit and an itemised quote.</p>
<div class="actions"><a class="btn" href="#quote">Get a quote</a></div></div>
{tiles(svc_tiles(("a",0)))}
</div></section>
<section class="pad" style="padding-top:24px"><div class="wrap">{svc_grid()}</div></section>
{MATERIALS}
{process_block()}
{quote("Not sure where to start?","Tell us about your space and we will suggest the right scope.")}
""" + footer()
page("/services", hub)

# ---------- SERVICE PAGES ----------
for s in SERVICES:
    CUR["svc"] = s["name"]
    path = "/" + s["slug"]
    others = [o for o in SERVICES if o["key"] != s["key"]][:3] if s["key"] not in ("smart",) else [o for o in SERVICES if o["key"] in ("ceiling","full","office")]
    rel = "".join(f'<a href="{L("/"+o["slug"])}">{tile(*o["tile"])}<span><b>{o["name"]}</b>{o["short"]}</span></a>' for o in others)
    svc_ld = ld({"@context":"https://schema.org","@type":"Service","name":s["name"]+" in Chennai","serviceType":s["name"],"description":s["answer"],"url":BASE+path,
                 "provider":{"@id":BIZ_ID,"@type":"HomeAndConstructionBusiness","name":S["brand"]},"areaServed":{"@type":"City","name":"Chennai"}})
    t = head(s["title"], s["desc"], path, crumbs_ld([("Services","/services"),(s["name"],path)]) + svc_ld + faq_ld(s["faq"]), page=s["name"])
    inc = rows([(("a",0) if i%3==0 else ("e",0) if i%3==1 else ("c",0), h, p) for i,(h,p) in enumerate(s["includes"])])
    fac = "".join(f"<li>{f}</li>" for f in s["factors"])
    t += header(path) + f"""
<section class="hero slim"><div class="wrap">
<div>{crumb_html([("Services","/services"),(s["name"],path)])}
<h1>{s['h1']}</h1>
<p class="lede">{s['lede']}</p>
<div class="actions"><a class="btn" href="#quote">Get a quote</a><a class="btn line" href="#included">What's included</a></div></div>
{tiles(svc_tiles(s['tile']))}
</div></section>

<section class="pad answer-sec" style="padding-top:16px"><div class="wrap"><div class="answer">
<h2>What is {s['name'].lower()}?</h2>
<p>{s['answer']}</p>
</div></div></section>

<section class="pad" id="included" style="padding-top:24px"><div class="wrap"><h2>What's included</h2>{inc}</div></section>

<section class="pad" style="background:var(--lime2)"><div class="wrap split2">
<div><h2>What affects the cost?</h2><p class="lede">We don't quote one flat rate per square foot. Your quote is itemised, so each of these is visible and you can adjust it.</p>
<div class="actions"><a class="btn" href="#quote">Get an itemised quote</a></div></div>
<ul class="factors">{fac}</ul>
</div></section>
{MATERIALS if s['key'] in ('full','kitchen','wardrobe') else ''}
{SMART if s['key'] in ('ceiling','full') else ''}
{principles_block()}
{process_block("How a " + ("project" if s['key'] in ('office','renovation') else "home interior project") + " runs")}
{faq_block(s['name'] + ": common questions", s['faq'])}
<section class="pad" style="padding-top:0"><div class="wrap"><h2>Related services</h2><div class="svc-grid three-up">{rel}</div></div></section>
{quote("Get a quote for " + s['name'].lower(), "Share a few details and we will call you to plan a site visit.", s['name'])}
""" + footer()
    page(path, t)

CUR["svc"] = None
# ---------- PROJECTS (noindex until photos are added) ----------
pr = head("Interior Projects in Chennai | Janush Interiors","Interior projects by Janush Interiors in Chennai. Photos and details are added as each project is handed over.","/projects", crumbs_ld([("Projects","/projects")]), noindex=True, page="Projects")
pr += header("/projects") + f"""
<section class="hero slim"><div class="wrap">
<div>{crumb_html([("Projects","/projects")])}
<h1>Our projects</h1>
<p class="lede">Our first interior projects in Chennai are under way. Photos, scope and details of each project will be added here after handover.</p>
<div class="actions"><a class="btn" href="#quote">Start your project</a><a class="btn line" href="{L('/services')}">See services</a></div></div>
{tiles(svc_tiles(("e",0)))}
</div></section>
<section class="pad" style="padding-top:24px"><div class="wrap"><h2>What each project page will show</h2>
{rows([(("a",0),"Before and after photos","Real photos of the finished space, room by room."),(("e",0),"Scope of work","What was designed and built, and the materials used."),(("c",0),"Location and size","Area of Chennai and the size of the home or office.")])}
</div></section>
{quote("Planning your interiors?","Share a few details and we will get back with next steps.")}
""" + footer()
page("/projects", pr)

# ---------- ABOUT ----------
facts = [("Brand",S["brand"]),("Company",S["legal"]),("CIN",S["cin"]),("GSTIN",S["gstin"]),("Based in","Chennai, Tamil Nadu"),("Founder",S["founder"]),
         ("Services",", ".join(s["name"] for s in SERVICES)),("Sister company",f'<a href="{S["sister"][1]}" rel="noopener">{S["sister"][0]}</a> (home automation, CCTV and smart security)')]
ab = head("About Janush Interiors | Interior Design Company in Chennai","Janush Interiors is a Chennai interior design brand of Janush Ventures Pvt. Ltd., offering home, office and smart home interiors with itemised quotes.","/about",
          crumbs_ld([("About","/about")])+ld({"@context":"https://schema.org","@type":"AboutPage","url":BASE+"/about","about":{"@id":BIZ_ID}})+ld(business()), page="About")
ab += header("/about") + f"""
<section class="hero slim"><div class="wrap">
<div>{crumb_html([("About","/about")])}
<h1>About Janush Interiors</h1>
<p class="lede">Janush Interiors designs and builds home and office interiors in Chennai. We are a brand of {S['legal']}, the same company behind Janush Automation.</p></div>
{tiles(svc_tiles(("b",0)))}
</div></section>
<section class="pad" style="padding-top:24px"><div class="wrap split2">
<div><h2>Why we started</h2>
<p class="lede">Most people doing interiors for the first time get a single lump-sum price and little clarity on what is inside it. We set up Janush Interiors to work differently: every item is listed in the quote with its material, size and rate, payments follow completed stages, and one team stays with you from design to handover.</p>
<p class="lede">Because Janush Ventures also runs Janush Automation, we can plan smart lighting, curtains and security with your interiors, which most interior firms have to subcontract.</p></div>
<dl class="facts">{''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a,b in facts)}</dl>
</div></section>
{principles_block()}
{process_block()}
{quote("Talk to us about your space","Share a few details and we will call you.")}
""" + footer()
page("/about", ab)

# ---------- CONTACT ----------
ct = head("Contact Janush Interiors | Interior Designers in Chennai","Contact Janush Interiors in Chennai for home, office and smart home interiors. Call, WhatsApp or send the form for a site visit and an itemised quote.","/contact",
          crumbs_ld([("Contact","/contact")])+ld({"@context":"https://schema.org","@type":"ContactPage","url":BASE+"/contact","about":{"@id":BIZ_ID}})+ld(business()), page="Contact")
ct += header("/contact") + f"""
<section class="hero slim" style="padding-bottom:40px"><div class="wrap">
<div>{crumb_html([("Contact","/contact")])}
<h1>Contact Janush Interiors</h1>
<p class="lede">Call, WhatsApp or send the form. We reply within one working day and can plan a site visit anywhere in Chennai.</p></div>
<dl class="facts"><div><dt>Phone</dt><dd><a href="tel:{S['phone_tel']}">{S['phone']}</a></dd></div><div><dt>Email</dt><dd><a href="mailto:{S['email']}">{S['email']}</a></dd></div><div><dt>Office</dt><dd>{S['street']}, {S['city']} {S['pincode']}</dd></div><div><dt>Hours</dt><dd>{S['hours']}</dd></div></dl>
</div></section>
{quote("Request a quote","Tell us about your space and we will call you to plan a site visit.")}
{areas_block()}
""" + footer()
page("/contact", ct)

# ---------- FAQ ----------
allfaq = HOME_FAQ + [qa for s in SERVICES for qa in s["faq"]]
fq = head("Interior Design FAQ: Costs & Materials | Janush Interiors","Answers to common questions about interiors in Chennai: costs, timelines, plywood, kitchens, wardrobes, false ceilings, renovation and smart home interiors.","/faq",
          crumbs_ld([("FAQ","/faq")])+faq_ld(allfaq), page="FAQ")
groups = '<section class="pad" style="padding-top:24px"><div class="wrap">' + faq_block("General", HOME_FAQ).split('<div class="wrap faq">',1)[1].rsplit("</div></div></section>",1)[0].join(['<div class="faq">','</div>'])
for s in SERVICES:
    groups += f'<div class="faq" style="margin-top:56px"><h2><a href="{L("/"+s["slug"])}">{s["name"]}</a></h2><div>' + "".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q,a in s["faq"]) + "</div></div>"
groups += "</div></section>"
fq += header("/faq") + f"""
<section class="hero slim" style="padding-bottom:24px"><div class="wrap"><div>{crumb_html([("FAQ","/faq")])}
<h1>Interior design questions, answered.</h1>
<p class="lede">Costs, timelines, materials and how we work, for homes and offices in Chennai.</p></div></div></section>
{groups}
{quote("Have a question we didn't answer?","Send it with the form and we will reply within one working day.")}
""" + footer()
page("/faq", fq)

# ---------- LEGAL ----------
def legal(path, title, h1, body, page_name):
    t = head(title, h1 + " for the Janush Interiors website.", path, crumbs_ld([(h1,path)]), page=page_name)
    return t + header(path) + f"""<section class="pad prose"><div class="wrap">{crumb_html([(h1,path)])}<h1>{h1}</h1><p class="fine">Last updated {S['updated']}</p>{body}</div></section>""" + footer()
PRIV = f"""
<h2>Who we are</h2><p>This website is run by {S['legal']} (CIN {S['cin']}), {S['city']}, {S['region']}, India, under the brand {S['brand']}.</p>
<h2>What we collect</h2><p>When you send the enquiry form we collect your name, phone number and, if you give them, your email address, project location, property type, the service you are interested in and your message. We also record the page you sent the form from and any campaign tags in the link you used.</p>
<h2>How we use it</h2><p>We use these details only to respond to your enquiry, plan a site visit and send you a quotation. We do not sell or rent your details.</p>
<h2>Where it is stored</h2><p>Enquiries are stored in our customer management system, hosted with Supabase. The website is served through Cloudflare. These providers process data on our behalf.</p>
<h2>How long we keep it</h2><p>We keep enquiry details while we are discussing or carrying out your project, and for as long as needed for accounting and legal records.</p>
<h2>Your choices</h2><p>You can ask us to see, correct or delete your details by writing to <a href="mailto:{S['email']}">{S['email']}</a>.</p>
<h2>Cookies</h2><p>This website does not use advertising cookies. Fonts are loaded from Google Fonts.</p>
<h2>Contact</h2><p>Questions about this policy: <a href="mailto:{S['email']}">{S['email']}</a>.</p>"""
TERMS = f"""
<h2>About this website</h2><p>This website gives information about the interior services offered by {S['legal']} under the brand {S['brand']}.</p>
<h2>Information on this site</h2><p>Descriptions of services, materials and processes are general. The exact scope, materials, price, schedule and payment terms of any project are set only in the written quotation and agreement for that project.</p>
<h2>Quotations</h2><p>A quotation is valid for the period stated on it. Prices may change if the scope, materials or site conditions change. GST is charged as applicable.</p>
<h2>Photos and content</h2><p>Text, designs, logos and photos on this site belong to {S['legal']} unless stated otherwise and may not be reused without permission.</p>
<h2>Links</h2><p>Links to other websites, including {S['sister'][0]}, are provided for convenience.</p>
<h2>Governing law</h2><p>These terms are governed by the laws of India, with courts in Chennai having jurisdiction.</p>
<h2>Contact</h2><p><a href="mailto:{S['email']}">{S['email']}</a></p>"""
page("/privacy", legal("/privacy","Privacy Policy | Janush Interiors","Privacy policy",PRIV,"Privacy"))
page("/terms", legal("/terms","Terms of Use | Janush Interiors","Terms of use",TERMS,"Terms"))

nf = head("Page not found | Janush Interiors","This page does not exist.","/404",noindex=True,page="404") + header("") + f"""
<section class="hero"><div class="wrap"><div><h1>This page doesn't exist.</h1><p class="lede">The link may be old or mistyped. Try one of these instead.</p>
<div class="actions"><a class="btn" href="{L('/')}">Go to home</a><a class="btn line" href="{L('/services')}">See services</a></div></div>{tiles(svc_tiles(("g",0)))}</div></section>""" + footer()
page("/404", nf)

# ---------- write ----------
for p, c in pages.items():
    name = "index.html" if p == "/" else p.strip("/") + ".html"
    open(os.path.join(OUT, name), "w", encoding="utf-8").write(c)

idx = [p for p in pages if p not in ("/404", "/projects")]
prio = {"/":"1.0","/services":"0.9"}
open(os.path.join(OUT,"sitemap.xml"),"w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
  + "".join(f"<url><loc>{BASE}{p if p!='/' else '/'}</loc><lastmod>2026-12-08</lastmod><priority>{prio.get(p,'0.8' if any(p=='/'+s['slug'] for s in SERVICES) else '0.5')}</priority></url>\n" for p in idx) + "</urlset>\n")
open(os.path.join(OUT,"robots.txt"),"w").write(
"""User-agent: *
Allow: /

# AI search and answer engines are welcome
User-agent: GPTBot
Allow: /
User-agent: OAI-SearchBot
Allow: /
User-agent: ChatGPT-User
Allow: /
User-agent: ClaudeBot
Allow: /
User-agent: Claude-SearchBot
Allow: /
User-agent: PerplexityBot
Allow: /
User-agent: Google-Extended
Allow: /

Sitemap: https://janush.in/sitemap.xml
""")
llms = f"""# {S['brand']}

> {S['brand']} is an interior design and execution company in Chennai, Tamil Nadu, India. It designs and builds full home interiors, modular kitchens, wardrobes, false ceilings, renovations, and office and shop interiors, and gives every client an itemised quotation. It is a brand of {S['legal']} (CIN {S['cin']}, GSTIN {S['gstin']}). Its sister company, {S['sister'][0]} ({S['sister'][1]}), adds home automation, CCTV and smart security.

Key facts:
- Location: Chennai, Tamil Nadu, India. Serves Chennai and nearby areas including {", ".join(AREAS)}.
- Founder: {S['founder']}
- Pricing approach: itemised quotation after a site visit; no flat per-square-foot rate; GST shown separately; stage-wise payments.
- Contact: {BASE}/contact

## Services
""" + "".join(f"- [{s['name']}]({BASE}/{s['slug']}): {s['answer']}\n" for s in SERVICES) + f"""
## Company
- [About]({BASE}/about): who we are and company details
- [FAQ]({BASE}/faq): costs, timelines, materials
- [Contact]({BASE}/contact)
"""
open(os.path.join(OUT,"llms.txt"),"w").write(llms)
open(os.path.join(OUT,"_headers"),"w").write("""/*
  X-Content-Type-Options: nosniff
  X-Frame-Options: SAMEORIGIN
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=()
/styles.css
  Cache-Control: public, max-age=86400
/main.js
  Cache-Control: public, max-age=86400
/*.svg
  Cache-Control: public, max-age=604800
/*.png
  Cache-Control: public, max-age=604800
""")
open(os.path.join(OUT,"_redirects"),"w").write("/interiors /services 301\n/interiors.html /services 301\n/construction / 301\n/construction.html / 301\n")
print("pages:", len(pages))
