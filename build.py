#!/usr/bin/env python3
"""Builds saudistack.ai from the published Saudi Arabia reference designs on codeatoms.ai.

Reads each design's ontology/objects.json from the research repository and writes
ontology/<industry>/index.html. Run again whenever a design is added:  python3 build.py
"""
import urllib.parse, datetime, html, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RESEARCH = os.environ.get("RESEARCH_DIR", os.path.expanduser("~/codeninja-research"))
SITE = "https://codeatoms.ai"
CONTACT_API = "https://lcll5vyvjrrxp36bihshi3bqoy0sccmd.lambda-url.us-east-1.on.aws/"  # the CodeNinja Atoms contact backend; saudistack.ai must be in its allowed origins before the form works

INDUSTRIES = [
    ("power-and-utilities", "Power and Utilities",
     "The grid as one model, from the substation and the relay to the event the control room acts on.",
     [("grid-control-room-saudi-arabia", "Grid control room")]),
    ("mining-and-cement", "Mining and Cement",
     "The haul fleet and the kiln line as living objects, from the payload and the oil sample to the setpoint.",
     [("open-pit-mine-haul-fleet-saudi-arabia", "Open pit mine haul fleet"),
      ("cement-kiln-control-saudi-arabia", "Cement kiln control")]),
    ("industry-and-manufacturing", "Industry and Manufacturing",
     "Plants, factories and chip design on one model, from the failure mode to the tapeout.",
     [("plant-reliability-assessment-saudi-arabia", "Reliability Atlas"),
      ("factory-fire-monitoring-saudi-arabia", "Factory Fire Watch"),
      ("chip-design-ontology-saudi-arabia", "Silicon Ledger")]),
    ("ports-and-logistics", "Ports and Logistics",
     "Every berth, crane, consignment and robot on one model, from the vessel call to the customs declaration.",
     [("port-equipment-berth-ontology-saudi-arabia", "Port equipment and berth model"),
      ("freight-corridor-customs-saudi-arabia", "Freight corridor and customs clearance"),
      ("mobile-robot-fulfilment-centre-saudi-arabia", "Mobile robot fulfilment centre")]),
    ("rail-and-aviation", "Rail and Aviation",
     "Trainsets and aircraft parts traced from the diagnostic event and the scan to the work order.",
     [("passenger-rail-fleet-saudi-arabia", "Passenger rail fleet maintenance"),
      ("composite-part-inspection-mro-saudi-arabia", "Composite part inspection in aviation MRO")]),
    ("construction", "Construction",
     "Every pour, crane lift and delivery on one model, with the evidence kept beside each activity.",
     [("structure-phase-construction-saudi-arabia", "Structure Phase Watch")]),
    ("agriculture-and-water", "Agriculture and Water",
     "Stewardship of water and crops, read from earth observation, with an inspector deciding each case.",
     [("restricted-crop-monitoring-saudi-arabia", "Fodder Watch")]),
]
N_DESIGNS = sum(len(d) for _, _, _, d in INDUSTRIES)
WORDS = ["Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve", "Thirteen",
         "Fourteen", "Fifteen", "Sixteen", "Seventeen", "Eighteen", "Nineteen", "Twenty", "Twenty one", "Twenty two",
         "Twenty three", "Twenty four", "Twenty five"]

# the mark: three layers of the stack, the upper two in Saudi green. No flag and no emblem is drawn anywhere on this site.
MARK = ('<svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path d="M3 17.5 12 22l9-4.5" fill="none" stroke="currentColor" stroke-width="1.5"/>'
        '<path d="M3 12.5 12 17l9-4.5" fill="none" stroke="#3CC489" stroke-width="1.5"/><path d="M12 2 3 6.5 12 11l9-4.5z" fill="#D9B95C"/></svg>')
# public sources cited in the copy; each was read at the source on 6 Dec 2026
V2030 = "https://www.vision2030.gov.sa/media/rc0b5oy1/saudi_vision203.pdf"
NSDAI = "https://sdaia.gov.sa/en/SDAIA/SdaiaStrategies/Pages/NationalStrategyForDataAndAI.aspx"
SDAIA = "https://sdaia.gov.sa/en/SDAIA/about/Pages/About.aspx"
PDPL = "https://sdaia.gov.sa/en/Research/Pages/DataProtection.aspx"
PDPL_TEXT = "https://sdaia.gov.sa/en/SDAIA/about/Documents/Personal%20Data%20English%20V2-23April2023-%20Reviewed-.pdf"
ECC = "https://cdn.nca.gov.sa/api/files/public/upload/86e09090-44e4-481f-bc28-355673607654_ECC--2024-EN.pdf"
# systems of record shown on the home page: each must be an anchored_in value in a Saudi design, or the build stops
SYSTEMS = ["SCADA", "EMS", "Outage management system", "Protection settings databases", "Distributed control system and its historian",
           "Plant historian", "Plant CMMS", "Maintenance management system", "Fleet management and dispatch system", "Mine plan",
           "Terminal operating system", "Port community system feeds", "Container tracking system", "Transport management system",
           "Rail operations and yard management system", "On board diagnostic logs", "Maintenance information system",
           "Warehouse management system", "Robot fleet orchestration system", "Primavera P6", "Batch plant SCADA",
           "National agricultural register", "Version control system"]


def e(s):
    return html.escape(str(s), quote=True)


def cap(s):
    s = str(s).strip()
    return s[:1].upper() + s[1:] if s else s


HAS_POSTS = os.path.isdir(os.path.join(HERE, "src", "posts")) and any(n.endswith(".md") for n in os.listdir(os.path.join(HERE, "src", "posts")))
NAV = [("aineko", "Aineko"), ("hyper-ontology", "Hyper Ontology"), ("agents", "Agents"), None,
       ("developers", "Developers"), ("stack", "The Stack"), ("deploy", "Deploy"), ("blog", "Blog"), ("about", "About")]


def nav(active=""):
    items = "".join(f'<a href="/ontology/{slug}/">{e(name)}</a>' for slug, name, _, _ in INDUSTRIES)
    links = ""
    for it in NAV:
        if it and it[0] == "blog" and not HAS_POSTS:
            continue
        if it is None:
            links += f'''    <div class="drop">
      <button type="button" aria-expanded="false">Industries <i>▾</i></button>
      <div class="menu"><p class="mono">Ontology for</p>{items}</div>
    </div>\n'''
        else:
            on = ' class="on" aria-current="page"' if it[0] == active else ""
            links += f'    <a href="/{it[0]}/"{on}>{it[1]}</a>\n'
    return f'''<header class="nav" id="nav">
  <a class="logo" href="/" aria-label="Saudi Stack">{MARK}<span>SAUDI <b>Stack</b></span><small>(a project of CodeNinja)</small></a>
  <nav class="links" id="links">
{links}    <a class="m-only" href="/contact/">Talk to us</a>
  </nav>
  <a class="btn white" href="/contact/">Talk to us</a>
  <button class="burger" type="button" aria-label="Menu" aria-controls="links"><i></i><i></i></button>
</header>'''


def footer(active=""):
    inds = "".join(f'<a href="/ontology/{slug}/">{e(name)}</a>' for slug, name, _, _ in INDUSTRIES)
    return f'''<footer class="foot">
  <div class="foot-in">
    <div class="brand">
      <a class="logo" href="/">{MARK}<span>SAUDI <b>Stack</b></span></a>
      <p>Sovereign AI for the Kingdom. AI coding agents for enterprise ontologies.</p>
    </div>
    <div><p class="mono">Platform</p><a href="/aineko/">Aineko</a><a href="/hyper-ontology/">Hyper Ontology</a><a href="/agents/#pragma">Hyper Pragma</a><a href="/agents/#engram">Hyper Engram</a><a href="/developers/">Developers</a><a href="/stack/#sovereign">Sovereign by design</a></div>
    <div><p class="mono">Ontology for</p>{inds}</div>
    <div><p class="mono">The Stack</p><a href="/saudi-sovereign-ai/">Saudi Sovereign AI</a><a href="/ai-for-national-champions/">AI for national champions</a><a href="/ai-for-government/">AI for government</a><a href="/thesis/#idea">The idea</a><a href="/thesis/#pov">Point of view</a><a href="/stack/">The four layers</a></div>
    <div><p class="mono">Company</p><a href="/about/">About</a>{'<a href="/blog/">Blog</a>' if HAS_POSTS else ''}<a href="/contact/">Contact</a></div>
    <div><p class="mono">At the edge</p><a href="https://arabamerican.ai/saudi-arabia/">Edge AI devices in the Kingdom</a><a href="https://arabamerican.ai/hardware/">Every device</a></div>
  </div>
  <p class="mono legal">© 2026 Saudi Stack</p>
</footer>'''


def load(slug):
    with open(os.path.join(RESEARCH, slug, "ontology", "objects.json")) as f:
        return json.load(f)


def object_card(o, labels):
    props = "".join(f"<li>{e(cap(p))}</li>" for p in o.get("properties", [])[:6])
    links = "".join(f'<li><i>{e(l.get("label", "links to"))}</i> → {e(labels.get(l["to"], l["to"]))}</li>'
                    for l in o.get("links", []))
    states = "".join(f"<span>{e(s)}</span>" for s in o.get("status_vocabulary", []))
    src = o.get("anchored_in") or ""
    out = [f'<article class="obj" data-rise><p class="mono">{e(o.get("kind", "object"))}</p><h3>{e(cap(o["label"]))}</h3>']
    if src:
        out.append(f'<p class="src">Source: {e(cap(src))}</p>')
    if props:
        out.append(f'<ul class="props">{props}</ul>')
    if states:
        out.append(f'<div class="states">{states}</div>')
    if links:
        out.append(f'<ul class="lnks">{links}</ul>')
    out.append("</article>")
    return "".join(out)


def ont_desc(name, line):
    """Meta description for an industry ontology page: at least 120 characters, never over 160."""
    d = f"An ontology for {name.lower()} in Saudi Arabia. {line}"
    for tail in (" Built on open reference designs, on open weight models hosted in the Kingdom.",
                 " Built on open reference designs and owned by the institution.",
                 " Owned by the institution."):
        if len(d) < 125 and len(d + tail) <= 158:
            return d + tail
    return d


def page(slug, name, line, designs):
    data = [(s, t, load(s)) for s, t in designs]
    n_obj = sum(len(d["objects"]) for _, _, d in data)
    n_link = sum(len(o.get("links", [])) for _, _, d in data for o in d["objects"])
    systems = []
    for _, _, d in data:
        for o in d["objects"]:
            a = (o.get("anchored_in") or "").strip()
            if a and cap(a) not in systems:
                systems.append(cap(a))
    blocks = []
    for i, (s, t, d) in enumerate(data, 1):
        labels = {o["id"]: cap(o["label"]) for o in d["objects"]}
        cards = "".join(object_card(o, labels) for o in d["objects"])
        doi = d["paper"].get("doi", "")
        doi_html = f' · DOI {e(doi)}' if doi else ""
        blocks.append(f'''<section class="sec">
  <div class="lab mono"><b>§{i:02d}</b> Reference design <i></i></div>
  <div class="body">
    <h2 class="h" data-type>{e(t)}</h2>
    <p class="lead" data-after>{e(d["paper"]["title"])}.</p>
    <p class="mono meta" data-after>{len(d["objects"])} objects · Saudi Arabia{doi_html}</p>
    <div class="cta" data-after><a class="btn dark" href="{SITE}/{s}/">Read the full design</a></div>
  </div>
</section>
<section class="wide"><div class="objs">{cards}</div></section>''')
    sys_html = "".join(f"<span>{e(x)}</span>" for x in systems)
    others = "".join(f'<a href="/ontology/{s2}/"><span class="mono">Ontology for</span><h3>{e(n2)}</h3><i>→</i></a>'
                     for s2, n2, _, _ in INDUSTRIES if s2 != slug)
    k = len(data) + 1
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ontology for {e(name)} in Saudi Arabia | Saudi Stack</title>
<meta name="description" content="{e(ont_desc(name, line))}">
<link rel="canonical" href="https://saudistack.ai/ontology/{slug}/">
{meta_tags(f"/ontology/{slug}/", f"Ontology for {name} in Saudi Arabia | Saudi Stack", ont_desc(name, line))}<script>document.documentElement.className='js'</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@200;300;400;500&family=Geist+Mono:wght@400&family=Newsreader:opsz,wght@6..72,300;6..72,400&display=swap" rel="stylesheet">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="stylesheet" href="/styles.css">
</head>
<body class="sub">
{nav()}
<main>
<section class="film short indhero graph">
  <div class="plate" aria-hidden="true"></div>
  <canvas class="cg" data-focus="{slug}" role="img" aria-label="A graph of the published ontology objects for {e(name)} in Saudi Arabia"></canvas>
  <div class="inner">
    <p class="mono">Ontology for</p>
    <h1 data-type>{e(name)}</h1>
    <p class="filmlead" data-after>{e(line)}</p>
    <div class="cta" data-after>
      <a class="btn white" href="/contact/">Request a trial</a>
      <a class="btn line" href="/aineko/">See Aineko work</a>
    </div>
  </div>
</section>

<section class="statement tight">
  <p class="mono">Built on open reference designs for industry in Saudi Arabia</p>
  <p class="big" data-type>Do not start from an empty page. <span class="soft">Start from a published ontology for your industry.</span></p>
  <div class="nums" data-after>
    <div><b data-count="{len(data)}">{len(data)}</b><span class="mono">reference design{"" if len(data) == 1 else "s"}</span></div>
    <div><b data-count="{n_obj}">{n_obj}</b><span class="mono">objects modelled</span></div>
    <div><b data-count="{n_link}">{n_link}</b><span class="mono">typed links between them</span></div>
    <div><b data-count="{len(systems)}">{len(systems)}</b><span class="mono">sources of record read</span></div>
  </div>
</section>

{"".join(blocks)}

<section class="sec tint">
  <div class="lab mono"><b>§{k:02d}</b> Systems of record <i></i></div>
  <div class="body">
    <h2 class="h" data-type>It reads the systems <em>you already run.</em></h2>
    <p class="lead" data-after>The ontology is a projection of your systems of record, never another copy. These are the sources the designs above read from. The ontology your team builds on them is held as code in your own repository, on models hosted in the Kingdom.</p>
    <div class="syschips" data-after>{sys_html}</div>
  </div>
</section>

<section class="sec">
  <div class="lab mono"><b>§{k + 1:02d}</b> Other industries <i></i></div>
  <div class="body"><h2 class="h" data-type>An ontology for every industry that builds the Kingdom.</h2></div>
</section>
<section class="wide"><div class="designs six">{others}</div></section>

<section class="film short end" id="start">
  <div class="plate" aria-hidden="true"></div>
  <div class="inner">
    <p class="mono">Start here</p>
    <h2 data-type>Build your {e(name.lower())} ontology in house, in the Kingdom.</h2>
    <div class="cta" data-after>
      <a class="btn white" href="/contact/">Request a trial</a>
      <a class="btn line" href="/aineko/">See Aineko work</a>
    </div>
  </div>
</section>
</main>
{footer()}
<script src="/graph-data.js"></script>
<script src="/graph.js"></script>
<script src="/site.js"></script>
</body>
</html>
'''


def graph_data():
    """Every published object becomes a node; every typed link becomes an edge."""
    clusters = []
    for slug, name, _, designs in INDUSTRIES:
        nodes, edges = [], []
        for s, t in designs:
            d = load(s)
            base = len(nodes)
            idx = {o["id"]: base + i for i, o in enumerate(d["objects"])}
            for o in d["objects"]:
                nodes.append(cap(o["label"]))
            for o in d["objects"]:
                for l in o.get("links", []):
                    if l["to"] in idx:
                        edges.append([idx[o["id"]], idx[l["to"]]])
        clusters.append({"name": name, "slug": slug, "nodes": nodes, "edges": edges})
    n_published = sum(len(c["nodes"]) for c in clusters)
    with open(os.path.join(HERE, "graph-data.js"), "w") as f:
        f.write("window.SS_GRAPH=" + json.dumps({"clusters": clusters}, separators=(",", ":")) + ";\n")
    return n_published


HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="https://saudistack.ai{path}">
{extra}<script>document.documentElement.className='js'</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@200;300;400;500&family=Geist+Mono:wght@400&family=Newsreader:opsz,wght@6..72,300;6..72,400&display=swap" rel="stylesheet">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="stylesheet" href="/styles.css">
</head>
"""

TITLES = {}  # path -> (title, description), for llms.txt
OG_IMAGE = "https://saudistack.ai/brand/og.png"
# Google Analytics 4: saudistack.ai needs its own property. Empty until one exists; never another site's id.
GA_ID = "G-3PED39RE5K"
GA = (f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>\n'
      "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}"
      f"gtag('js',new Date());gtag('config','{GA_ID}')</script>\n") if GA_ID else ""
ORG = {"@type": "Organization", "@id": "https://saudistack.ai/#org", "name": "Saudi Stack", "alternateName": ["Saudi AI Stack", "The Saudi AI Stack"],
       "url": "https://saudistack.ai/", "logo": "https://saudistack.ai/brand/logo.png",
       "description": "Saudi Stack is a sovereign AI platform for the Kingdom of Saudi Arabia. It is built to run open weight models hosted in the Kingdom on an ontology and agents each institution owns.",
       "sameAs": ["https://codeatoms.ai"],
       "parentOrganization": {"@type": "Organization", "name": "CodeNinja"}}


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + "</script>\n"


# Plain answers to the questions people and AI engines ask about the name. State what we are.
FAQ = [
    ("What is Saudi Stack?",
     "Saudi Stack is a sovereign AI platform for the Kingdom of Saudi Arabia. It is built to put open weight models hosted in the Kingdom to work inside Saudi industry and public institutions. "
     "It gives each institution its own ontology, built by the coding agent Aineko, and AI agents that run on that ontology inside the institution's own walls. "
     "Our goal is to help Saudi Sovereign AI win, in the Kingdom and around the world."),
    ("Who is building Saudi Stack?",
     "Saudi Stack is a fully owned subsidiary of CodeNinja. "
     "Its leadership is Muhammad Umar, Mukhtar Ahmad Baig, Adil Khalil and Ibrar Hussain. Its home is saudistack.ai."),
    ("What is Saudi Sovereign AI?",
     "AI the Kingdom holds, understands and improves. The models are open weight and hosted in the Kingdom, on compute the institution or the Kingdom owns. "
     "The data stays under Saudi law. The ontology, the rules agents act on and everything the system learns belong to the institution. "
     "The institution's own engineers build it with Aineko and can read what runs, and a better model goes in underneath with nothing lost."),
    ("What does Saudi Stack include?",
     "Four layers on compute the Kingdom owns: open weight models hosted in the Kingdom, Hyper Ontology, Hyper Pragma for agents and Hyper Engram for memory. "
     "It publishes open reference designs and ontologies for industry in Saudi Arabia, from the grid, mining and cement to ports, rail, aviation, construction and agriculture."),
    ("Is Saudi Stack the Saudi AI Stack?",
     "Yes. Saudi Stack is the Saudi AI Stack: the four layers a Saudi institution holds to run open weight models, hosted in the Kingdom, on its own work. "
     "People search for it as Saudi Stack or the Saudi AI Stack; both name the same product at saudistack.ai."),
    ("How does Saudi Stack relate to Saudi Vision 2030?",
     "Saudi Vision 2030 commits the Kingdom to invest in and lead the digital economy. Saudi Stack is built in line with that direction. "
     "It is a commercial product."),
]


def faq_section():
    rest = "".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in FAQ[1:])
    return sec("In brief", "What is <em>Saudi Stack?</em>", e(FAQ[0][1]), extra=f'<div class="faq" data-after>{rest}</div>', sid="what")


FAQ_LD = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}


# Plain answers on the page that owns the country's sovereign AI term (6 Dec 2026). Additions only; nothing above is rewritten.
SOV_QA = [('What is Saudi sovereign AI?', "Saudi sovereign AI is AI the Kingdom holds, understands and improves. Open weight models are hosted in the Kingdom on hardware the institution owns, the records stay in the Kingdom under Saudi law, and the institution's own people can read and change every part."), ('Why does sovereign AI matter for Saudi Arabia?', 'Saudi Vision 2030 commits the Kingdom to invest in and lead the digital economy. Sovereign AI keeps the data, the decisions and the learning of Saudi institutions inside the Kingdom, so the skill and the value stay there too.'), ('How does a Saudi institution build sovereign AI?', "It starts with one operation and one team. Aineko, our coding agent, works under the direction of the institution's own engineers to build its ontology. Agents act on rules the institution wrote, a named person decides, and the whole stack can run air gapped."), ('What does Saudi Stack include?', 'Four layers hosted in the Kingdom: open weight models, Hyper Ontology, Hyper Pragma for agents and Hyper Engram for memory, with open reference designs for Saudi industry.'), ('What does sovereign AI in Saudi Arabia take?', "Sovereign AI in Saudi Arabia takes seven things held in the Kingdom: the models, the compute, the data, the meaning of that data, the decisions, the learning and the talent. An institution that holds all seven can keep running, keep improving and answer for every decision on its own terms.")]


def sov_qa():
    rest = "".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in SOV_QA[1:])
    return sec("In brief", "Saudi sovereign AI, <em>in plain answers.</em>", e(SOV_QA[0][1]), extra=f'<div class="faq" data-after>{rest}</div>', sid="answers")


def sov_head():
    return globals()["ld"]({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in SOV_QA]})


def meta_tags(path, title, desc, image=OG_IMAGE, kind="website"):
    """Open Graph and Twitter tags for every page, breadcrumbs for inner pages, the organisation on home and about."""
    url = "https://saudistack.ai" + path
    name = title.split(" | ")[0]
    out = (f'<meta property="og:type" content="{kind}">\n<meta property="og:site_name" content="Saudi Stack">\n'
           f'<meta property="og:title" content="{e(name)}">\n<meta property="og:description" content="{e(desc)}">\n'
           f'<meta property="og:url" content="{url}">\n<meta property="og:image" content="{image}">\n'
           f'<meta name="twitter:card" content="summary_large_image">\n')
    if path == "/":
        out += ld({"@context": "https://schema.org", "@graph": [
            ORG, {"@type": "WebSite", "@id": "https://saudistack.ai/#site", "name": "Saudi Stack",
                  "url": "https://saudistack.ai/", "publisher": {"@id": "https://saudistack.ai/#org"}}]})
    else:
        parts = [x for x in path.strip("/").split("/") if x]
        crumbs = [{"@type": "ListItem", "position": 1, "name": "Saudi Stack", "item": "https://saudistack.ai/"}]
        for i, part in enumerate(parts):
            item = "https://saudistack.ai/" + "/".join(parts[:i + 1]) + "/"
            label = name if i == len(parts) - 1 else part.replace("-", " ").title()
            if part == "ontology" and i == 0:
                item = "https://saudistack.ai/#industries"
            crumbs.append({"@type": "ListItem", "position": i + 2, "name": label, "item": item})
        out += ld({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": crumbs})
        if path == "/about/":
            out += ld(dict({"@context": "https://schema.org"}, **ORG))
            out += ld(FAQ_LD)
    return out + GA

# where each old one page anchor now lives
ANCHORS = {"top": "/", "aineko": "/aineko/", "hyper": "/hyper-ontology/", "agents": "/agents/",
           "developers": "/developers/", "vision": "/stack/", "sovereign": "/stack/#sovereign", "about": "/about/",
           "industries": "/#industries", "idea": "/#idea", "pov": "/#pov", "build": "/#build", "state": "/#state"}


def blocks():
    """The sections are written once, in src/sections.tpl, each under an <!-- NAME --> marker."""
    import re
    src = open(os.path.join(HERE, "src", "sections.tpl")).read()
    body = src[src.index('<main id="top">') + len('<main id="top">'):src.index("</main>")]
    parts = re.split(r"<!-- ([A-Z ]+) -->", body)
    out = {parts[i].strip(): parts[i + 1].strip() for i in range(1, len(parts), 2)}
    state, found = out["PUBLIC SECTOR"].split('<section class="found">')
    out["PUBLIC SECTOR"], out["FOUNDATION"] = state.strip(), '<section class="found">' + found
    n_obj = sum(len(load(sl)["objects"]) for _, _, _, ds in INDUSTRIES for sl, _ in ds)
    fills = {"{{N_DESIGNS}}": str(N_DESIGNS), "{{N_IND}}": str(len(INDUSTRIES)), "{{N_OBJ}}": str(n_obj),
             "{{INDS}}": inds_cards(), "{{SYSTEMS}}": systems_chips()}
    for k in out:
        for a, b in fills.items():
            out[k] = out[k].replace(a, b)
        for a, url in ANCHORS.items():
            out[k] = out[k].replace(f'href="#{a}"', f'href="{url}"')
    return out


def systems_chips():
    """The home page chips: sources of record named in the Saudi designs, checked against the data."""
    have = set()
    for _, _, _, ds in INDUSTRIES:
        for sl, _ in ds:
            for o in load(sl)["objects"]:
                a = re.sub(r"^the ", "", (o.get("anchored_in") or "").strip(), flags=re.I)
                have.add(cap(a))
    missing = [x for x in SYSTEMS if x not in have]
    if missing:
        sys.exit(f"systems of record not found in any Saudi design: {missing}")
    return "".join(f"<span>{e(x)}</span>" for x in SYSTEMS)


def inds_cards():
    """One card per industry on the home page: its first objects and its reference designs."""
    out = []
    for n, (slug, name, line, designs) in enumerate(INDUSTRIES, 1):
        labs = []
        per = max(3, 12 // len(designs))
        for sl, _ in designs:
            got = 0
            for o in load(sl)["objects"]:
                l = cap(o["label"])
                if l not in labs and len(l) < 30 and got < per and len(labs) < 12:
                    labs.append(l)
                    got += 1
        chips = "".join(f"<span>{e(x)}</span>" for x in labs)
        links = "".join(f'<a href="{SITE}/{sl}/">{e(t)}<i>→</i></a>' for sl, t in designs)
        out.append(f'''<article class="ind" data-rise>
      <div class="ind-h"><p class="mono">{n:02d} · Ontology for</p><h3><a href="/ontology/{slug}/">{e(name)}</a></h3><p>{e(line)}</p></div>
      <div class="ind-o"><p class="mono">Objects</p><div class="chips">{chips}</div></div>
      <div class="ind-d"><p class="mono">Reference designs</p>{links}<a class="open" href="/ontology/{slug}/">Open the full ontology<i>→</i></a></div>
    </article>''')
    return "\n".join(out)


def renumber(htm):
    import re
    n = [0]

    def sub(m):
        n[0] += 1
        return f"§{n[0]:02d}"
    return re.sub(r"§\d\d", sub, htm)


def hero(kicker, title, lead, cta=True):
    btn = (f'<div class="cta" data-after><a class="btn white" href="/contact/">Request a trial</a>'
           f'<a class="btn line" href="/aineko/">See Aineko work</a></div>') if cta else ""
    return f"""<section class="film short pagehero">
  <div class="plate" aria-hidden="true"></div>
  <div class="inner">
    <p class="mono">{kicker}</p>
    <h1 data-type>{title}</h1>
    <p class="filmlead" data-after>{lead}</p>
    {btn}
  </div>
</section>"""


ZAW_OX = "https://www.zawya.com/en/projects/industry/humain-datavolt-expand-partnership-for-100mw-ai-data-centre-at-neom-in-saudi-arabia-473083"
EME_LEAP = "https://economymiddleeast.com/news/leap-2026-saudi-arabia-deepens-ai-investment-across-data-centers-cloud-and-autonomous-vehicles-plans-6-9-gw-capacity-by-2034/"
SA_COMPUTE = [  # move 63 (24 Dec 2026): AI compute builds announced inside the Kingdom, capacity as stated by the source, each read 24 Dec 2026
    {"build": "AI data centre campus, Oxagon", "operator": "DataVolt", "place": "Oxagon, NEOM", "capacity_stated": "1.5 GW planned; first phase 360 MW", "status": "planned, first phase under construction", "announced": "2026-08-31", "source_url": ZAW_OX},
    {"build": "AI ready data centre inside the Oxagon campus", "operator": "HUMAIN with DataVolt", "place": "Oxagon, NEOM", "capacity_stated": "100 MW, part of the 360 MW first phase; first capacity expected in 2028", "status": "under construction", "announced": "2026-08-31", "source_url": ZAW_OX},
    {"build": "Expansion of HUMAIN's data centre", "operator": "HUMAIN; contract awarded to Al Moammar Information Systems", "place": "Saudi Arabia (site not stated)", "capacity_stated": "from 50 MW to 250 MW", "status": "contract awarded", "announced": "2026-08-31", "source_url": ZAW_OX},
    {"build": "New AI data centre", "operator": "HUMAIN", "place": "Saudi Arabia (site not stated)", "capacity_stated": "capable of reaching 250 MW; 55 MW of AI computing capacity to be provided", "status": "announced", "announced": "2026-09-04", "source_url": EME_LEAP},
    {"build": "AI compute joint venture, latest phase", "operator": "HUMAIN joint venture", "place": "Saudi Arabia (site not stated)", "capacity_stated": "starts at 25 MW deployed; targets 250 MW over two to three years", "status": "in service, expanding", "announced": "2026-09-04", "source_url": EME_LEAP},
    {"build": "National data centre capacity, operational", "operator": "All operators in the Kingdom", "place": "Saudi Arabia", "capacity_stated": "467 MW operational; national plan 3 GW by 2030 and 6.9 GW by 2034", "status": "operational and planned", "announced": "2026-09-04", "source_url": EME_LEAP},
]


def sa_compute():
    """Move 63 (24 Dec 2026): a dated register of AI compute announced inside the Kingdom, as /data/saudi-ai-compute.csv and .json and a table on /saudi-sovereign-ai/.
    Revert: git revert the commit."""
    import csv
    os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
    keys = ["build", "operator", "place", "capacity_stated", "status", "announced", "source_url"]
    with open(os.path.join(HERE, "data", "saudi-ai-compute.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys); w.writeheader(); w.writerows(SA_COMPUTE)
    meta = {"name": "Sovereign AI compute in Saudi Arabia, announced builds", "url": ORIGIN + "/data/saudi-ai-compute.json",
            "page": ORIGIN + "/saudi-sovereign-ai/#compute", "as_of": "2026-12-24", "read": "2026-12-24",
            "notes": "Capacity as stated by the source on the date given. Planned capacity is a plan, not operating capacity. Only builds inside the Kingdom are listed.",
            "license": "CC BY 4.0", "publisher": "Saudi Stack", "builds": SA_COMPUTE}
    with open(os.path.join(HERE, "data", "saudi-ai-compute.json"), "w") as fh:
        json.dump(meta, fh, indent=1, ensure_ascii=False)
    rows = "".join(f'<tr><td>{e(r["build"])}</td><td>{e(r["operator"])}</td><td>{e(r["place"])}</td><td>{e(r["capacity_stated"])}</td>'
                   f'<td class="mono">{e(r["announced"])}</td><td><a href="{r["source_url"]}">Source</a></td></tr>' for r in SA_COMPUTE)
    block = ('<section class="wide" id="compute"><div class="reg" data-after>'
             '<p class="mono">The data</p><h2>Sovereign AI compute in the Kingdom, <em>dated.</em></h2>'
             '<p>Every AI compute build announced inside Saudi Arabia that we could read at its source, with the operator, the place and the capacity as the source states it. Planned capacity is a plan; the operational line is the national figure.</p>'
             '<table><thead><tr><th>Build</th><th>Operator</th><th>Place</th><th>Capacity, as stated</th><th>Announced</th><th>Source</th></tr></thead><tbody>' + rows + '</tbody></table>'
             '<p class="mono">Download the register: <a href="/data/saudi-ai-compute.csv">CSV</a> · <a href="/data/saudi-ai-compute.json">JSON</a>. Read 24 December 2026. '
             'Free to reuse under CC BY 4.0. Cite as: Saudi Stack, Sovereign AI compute in Saudi Arabia, saudistack.ai.</p>'
             '</div></section>')
    dataset = ld({"@context": "https://schema.org", "@type": "Dataset", "name": meta["name"],
                  "description": "AI compute builds announced inside Saudi Arabia, with operator, place, capacity as stated, date and source.",
                  "url": meta["page"], "dateModified": "2026-12-24", "spatialCoverage": "Saudi Arabia", "isAccessibleForFree": True,
                  "creator": {"@type": "Organization", "name": "Saudi Stack", "url": ORIGIN}, "license": "https://creativecommons.org/licenses/by/4.0/",
                  "distribution": [{"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": ORIGIN + "/data/saudi-ai-compute.csv"},
                                   {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": ORIGIN + "/data/saudi-ai-compute.json"}]})
    return block, dataset


def sec(label, title, lead, extra="", cls="", sid=""):
    i = f' id="{sid}"' if sid else ""
    return f"""<section class="sec {cls}"{i}>
  <div class="lab mono"><b>§00</b> {label} <i></i></div>
  <div class="body">
    <h2 class="h" data-type>{title}</h2>
    <p class="lead" data-after>{lead}</p>
    {extra}
  </div>
</section>"""


def cards(items):
    return '<section class="wide"><div class="designs five">' + "".join(
        f'<a href="{u}"><span class="mono">{k}</span><h3>{t}</h3><i>→</i></a>' for u, k, t in items) + "</div></section>"


GOV = []  # the marquee carries published objects only


def marquee(alt=False):
    """Two rows of published object names drifting past each other, edge to edge."""
    labs = []
    for _, _, _, designs in INDUSTRIES:
        for sl, _ in designs:
            for o in load(sl)["objects"]:
                l = cap(o["label"])
                if l not in labs and len(l) < 34:
                    labs.append(l)
    # the work of government and the back office sits beside the physical operation
    gov = GOV[::-1] if alt else GOV
    phys = labs[::-1] if alt else labs
    labs = []
    for i in range(max(len(gov), 56)):
        if i < len(gov):
            labs.append(gov[i])
        if i < len(phys):
            labs.append(phys[i])
    half = len(labs) // 2
    rows = ""
    for r, part in enumerate((labs[:half][:28], labs[half:][:28])):
        spans = "".join(f'<span{" class=g" if (i + r) % 3 == 0 else ""}>{e(x)}</span>' for i, x in enumerate(part))
        rows += f'<div class="row{" rev" if r else ""}"><div class="track">{spans}{spans}</div></div>'
    return f'<section class="mq{" tintbg" if alt else ""}" aria-hidden="true">{rows}</section>'


def write(path, title, desc, body, active="", cls="sub", graph=False, head=""):
    out = os.path.join(HERE, path.strip("/"))
    os.makedirs(out, exist_ok=True)
    PAGES.append(path)
    TITLES[path] = (title, desc)
    if 'property="og:title"' not in head:
        head = meta_tags(path, title, desc) + head
    else:
        head += GA
    scripts = ('<script src="/graph-data.js"></script>\n<script src="/graph.js"></script>\n' if graph else "") + '<script src="/site.js"></script>'
    with open(os.path.join(out, "index.html"), "w") as f:
        f.write(HEAD.format(title=e(title), desc=e(desc), path=path, extra=head) + f'<body class="{cls}">\n'
                + body[0] + nav(active) + '\n<main id="top">\n' + renumber(body[1]) + "\n</main>\n" + footer(active)
                + "\n" + scripts + "\n</body>\n</html>\n")


def layers_sovereign():
    """The stack page: what each layer keeps in the Kingdom."""
    return sec("What each layer keeps", "Each layer answers <em>one question of sovereignty.</em>",
               "Compute and models answer who can switch it off. The ontology answers whose meaning it runs on. "
               "Pragma answers who decides. Engram answers who keeps what is learned. On Saudi Stack the answer to each is the institution, in the Kingdom.",
               extra=('<ul class="checks" data-after>'
                      "<li><b>Compute and models</b><span>Open weight models hosted in the Kingdom, on hardware the institution or the Kingdom owns.</span></li>"
                      "<li><b>Hyper Ontology</b><span>The institution written down as code, in its own repository and its own words.</span></li>"
                      "<li><b>Hyper Pragma</b><span>Agents that act on rules the institution wrote, with a person approving consequential actions.</span></li>"
                      "<li><b>Hyper Engram</b><span>Memory and training that stay with the institution and improve its own models, in context and in weights.</span></li>"
                      "<li><b>Across every layer</b><span>Your engineers can read every layer and change it, and what is learned is kept from one model to the next.</span></li>"
                      "</ul>"))


def sources():
    """The public documents the copy cites, in one place."""
    return sec("Sources", "Public documents cited on this site.",
               f'<a href="{V2030}">Saudi Vision 2030</a>, the vision document of the Kingdom. '
               f'<a href="{NSDAI}">National Strategy for Data and AI</a> and <a href="{SDAIA}">About SDAIA</a>, Saudi Data and AI Authority. '
               f'<a href="{PDPL}">Personal Data Protection Law</a>, as presented by SDAIA. '
               f'<a href="{ECC}">Essential Cybersecurity Controls (ECC 2:2024)</a>, National Cybersecurity Authority.')


def site():
    B = blocks()
    cta = B["CTA FILM"]
    announce = (f'<a class="announce" href="/industries/">{WORDS[N_DESIGNS]} open reference designs for industry in Saudi Arabia. '
                '<u>Explore the ontologies</u> <span>→</span></a>\n')
    products = sec("The platform", "One agent, one ontology, <em>and everything built on it.</em>",
                   "Each part has its own page. Start with Aineko to watch an ontology being built.") + cards([
        ("/aineko/", "The coding agent", "Aineko"), ("/hyper-ontology/", "The ontology", "Hyper Ontology"),
        ("/agents/", "Agents and memory", "Pragma and Engram"), ("/developers/", "For your engineers", "Developers"),
        ("/stack/", "The four layers", "The Stack")])
    newest = posts()[:3]
    latest = (sec("From the blog", "One problem at a time, <em>solved in the open.</em>",
                  "Each post takes one public problem in a Saudi industry and shows the design that solves it.",
                  extra='<div class="cta" data-after><a class="btn dark" href="/blog/">Read the blog</a></div>', sid="blog")
              + post_cards(newest)) if newest else ""

    FEAT = [('Deploy', 'Deploy', 'Deploying Open Weight Models Inside the Kingdom', '/deploy/', '/assets/featured/f0.jpg'), ('Amazon Ergo', 'Frontier Model', 'Amazon Ergo on Hardware the Institution Holds', '/deploy/amazon-ergo/', '/assets/featured/f1.jpg'), ('Sovereignty', 'Sovereignty', 'Saudi Sovereign AI, Layer by Layer', '/saudi-sovereign-ai/', '/assets/featured/f2.jpg'), ('Industries', 'Industries', 'Reference Designs for Industry in the Kingdom', '/industries/', '/assets/featured/f3.jpg')]  # 17 Dec 2026 (Umar): the featured strip, ported from codeatoms.ai: chips, large image cards, auto advance
    _arrow = lambda d: f'<svg viewBox="0 0 14 14" fill="none" aria-hidden="true"><path d="{d}" stroke="currentColor" stroke-width="1.2"/></svg>'
    platform = ('<section class="featured" id="platform" aria-label="The platform"><div data-glide><div class="fhead"><div class="chips">'
                + "".join(f'<a href="#f{i}" class="{"on" if i == 0 else ""}">{e(ch)}</a>' for i, (ch, _k, _t, _h, _im) in enumerate(FEAT))
                + f'</div><div class="fnav"><button type="button" class="prev" aria-label="Previous">{_arrow("M9 2 4 7l5 5")}</button><button type="button" class="next" aria-label="Next">{_arrow("M5 2l5 5-5 5")}</button></div></div><div class="ftrack">'
                + "".join(f'<a class="card" id="f{i}" href="{h}" draggable="false"><img src="{im}" alt="" width="1600" height="752" loading="{"eager" if i < 2 else "lazy"}" decoding="async" draggable="false"><div class="lbl"><p class="ear">{e(kk)}</p><h3>{e(t)} <span aria-hidden="true">↗</span></h3></div></a>' for i, (_c, kk, t, h, im) in enumerate(FEAT))
                + "</div></div></section>" + FEAT_JS)
    def moved(h):  # 17 Dec 2026: sections moved off the home page keep working links
        return h.replace('href="#aineko"', 'href="/aineko/"').replace('href="#industries"', 'href="/industries/"').replace('href="#idea"', 'href="/thesis/#idea"').replace('href="#pov"', 'href="/thesis/#pov"')
    home = moved("\n\n".join([B["HERO"], platform, B["SOVEREIGNTY"], plat_block(), cta]))
    home = re.sub(r' data-(?:type|after)(?=[ >])', '', home) + GLIDE_JS
    write("/industries/", "Industries: AI Reference Designs for Saudi Arabia | Saudi Stack", "Open reference designs for industry and the public sector in Saudi Arabia: each one an ontology, agents and a named approver, on models held in the Kingdom.",
          ("", "\n\n".join([hero("Industries", "Reference designs for industry in the Kingdom.", "Each design starts from one public problem and shows the ontology, the agents and the named approver that solve it.", cta=False), B["PUBLIC SECTOR"], B["INDUSTRIES"], cta])))
    write("/thesis/", "The Idea Behind Saudi Stack | Saudi Stack", "Why Saudi institutions should own the AI that runs them: the idea, the foundation, the point of view and the case for building over buying.",
          ("", "\n\n".join([hero("The idea", "Own the AI that runs you.", "The idea behind Saudi Stack, the foundation it stands on, and the case for building over buying.", cta=False), B["STATEMENT"], B["FOUNDATION"], B["POINT OF VIEW"], B["BUILD NOT BUY"], cta])))
    write("/", "Saudi Stack | The Saudi AI Stack, Helping Saudi Sovereign AI Win",
          "Saudi Stack is sovereign AI for the Kingdom: open weight models hosted in Saudi Arabia, on an ontology and agents each institution owns, under Saudi law.",
          (announce, home), cls="", graph=True)

    write("/aineko/", "Aineko | The AI Coding Agent for Enterprise Ontologies",
          "Aineko is the AI coding agent of Saudi Stack. It turns a description of your operation into a governed ontology and a working application your engineers own.",
          ("", "\n\n".join([
              hero("Aineko · The coding agent", "Describe your operation. Aineko builds the ontology.",
                   "Aineko is our AI coding agent. It turns a plain description of how you work into a governed ontology and a working application. "
                   "Your engineers direct it and review every step, so the skill and the result stay with your team."),
              B["AINEKO"], B["FACTORY"], cta])), "aineko")

    write("/hyper-ontology/", "Enterprise Ontology for Saudi Sovereign AI | Hyper Ontology",
          "Hyper Ontology is the enterprise ontology of Saudi Stack: semantics, kinetics, applications and agents. Ontology as Code, owned by the institution.",
          ("", "\n\n".join([B["HYPER ONTOLOGY BANNER"].replace('<h2 class="h" data-type>Every enterprise', '<h1 class="h" data-type>Every enterprise', 1).replace("writes it down once.</h2>", "writes it down once.</h1>", 1), B["PLUGS IN"], cards([
              ("/aineko/", "Built by", "Aineko"), ("/agents/", "Put to work by", "Pragma and Engram"),
              ("/#industries", "Start from", "An industry ontology")]), cta])), "hyper-ontology")

    pragma = sec("Hyper Pragma", "Agents that run the operation, <em>on your rules.</em>",
                 "Pragma puts agents on the ontology. They watch, triage, maintain and audit on a schedule. Every action routes to a rule, a model or a person, and a judge grades each run in plain words. "
                 "The decision stays with the institution that wrote the rules.",
                 sid="pragma")
    engram = sec("Hyper Engram", "Memory that makes the next run <em>better than the last.</em>",
                 "Engram keeps what the agents learn. Runs, outcomes and corrections become training signal. Many observations compress into one principle. Skills go into the weights, knowledge stays in memory. "
                 "What is learned stays with the institution and improves its own models.",
                 cls="tint", sid="engram")
    write("/agents/", "Agents | Hyper Pragma and Hyper Engram on Your Ontology",
          "Hyper Pragma runs AI agents on your ontology with a named person approving each action. Hyper Engram keeps what they learn inside your walls, in the Kingdom.",
          ("", "\n\n".join([B["AGENTS FILM"].replace("<h2 data-type>", "<h1 data-type>").replace("</h2>", "</h1>", 1),
                            pragma, engram, B["SOVEREIGN"].replace('id="sovereign"', ""), cta])), "agents")

    write("/developers/", "Developers | Build Ontologies in House with Saudi Stack",
          "The studio, the repository and the gateway your engineers use to build ontologies in house. Ontology as Code on open weight models hosted in the Kingdom.",
          ("", "\n\n".join([
              hero("Developers", "Your engineers build it. Your organization owns it.",
                   "A studio to model in, a repository to review in and a gateway your agents call. Ontology as Code, end to end. "
                   "The capacity to build and change it stays with your own engineers."),
              B["DEVELOPERS"], B["PLUGS IN"], cards([
                  ("/aineko/", "Watch", "Aineko at work"), ("/hyper-ontology/", "Read", "Ontology as Code"),
                  ("/#industries", "Start from", "A reference design")]), cta])), "developers")

    write("/stack/", "The Stack | Four Sovereign Layers Hosted in the Kingdom",
          "Open weight models hosted in the Kingdom, Hyper Ontology, Hyper Pragma and Hyper Engram. Four layers on compute you own, inside your walls, under Saudi law.",
          ("", "\n\n".join([
              hero("The Stack", "Four layers. All of them yours.",
                   "Open weight models hosted in the Kingdom at the base, the ontology above them, agents on the ontology and memory that learns from every run. "
                   "Each layer is held by the institution that runs it.", cta=False),
              B["VISION"], layers_sovereign(), B["SOVEREIGN"], cta])), "stack")

    write("/about/", "About Saudi Stack | Helping Saudi Sovereign AI Win",
          "About Saudi Stack, built to help Saudi Sovereign AI win: AI the Kingdom owns, held by its own institutions under Saudi law.",
          ("", "\n\n".join([
              hero("About", "Helping Saudi Sovereign AI win.",
                   "Saudi Stack is built so that industry and public institutions in the Kingdom can run on models they hold, on an ontology and agents they own.", cta=False),
              faq_section(), B["ABOUT"], sources(), cta])), "about")

    # ---- the trial form: posts to the CodeNinja Atoms contact backend, marked as Saudi Stack with the page it came from
    form = """<form class="trial" id="trial-form" novalidate>
<label>Name<input name="fullname" required autocomplete="name"></label>
<label>Work email<input name="email" type="email" required autocomplete="email"></label>
<label>Organization<input name="org" required autocomplete="organization"></label>
<label>Your role<input name="role" autocomplete="organization-title"></label>
<label class="full">Which operation would you like to start with?<textarea name="message" required rows="5"></textarea></label>
<input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
<p class="status" role="status" aria-live="polite"></p>
<button class="btn dark" type="submit" data-label="Send request">Send request</button>
<p class="note">A person reads every request and replies by email. This form is processed outside the Kingdom. We use it only to reply to you.</p>
</form>
<script>
(function(){var f=document.getElementById('trial-form');if(!f)return;var t0=Date.now(),s=f.querySelector('.status'),b=f.querySelector('button');
try{var st=new URLSearchParams(location.search).get('start');if(st&&!f.message.value)f.message.value='I would like to start with: '+st.slice(0,200)}catch(x){}
var from='';try{var r=document.referrer?new URL(document.referrer):null;if(r&&r.hostname.indexOf('saudistack.ai')>-1)from=r.pathname}catch(x){}
f.addEventListener('submit',function(e){e.preventDefault();
var d={name:f.fullname.value,email:f.email.value,company:f.org.value,role:f.role.value,message:'[Saudi Stack] '+f.message.value+(from?' (from page '+from+')':''),website:f.website.value,elapsed:Date.now()-t0,page:location.origin+location.pathname+(from?' from '+from:'')};
b.disabled=true;b.textContent='Sending';s.textContent='';
fetch('""" + CONTACT_API + """',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(d)}).then(function(r){return r.json()}).then(function(j){
if(j.ok){try{if(window.gtag)gtag('event','generate_lead',{form_id:'trial-form',page_path:from||location.pathname})}catch(x){}
var w=document.createElement('div');w.className='sent';var h=document.createElement('h3');h.textContent='Thank you. Your request is with the Saudi Stack team.';var p=document.createElement('p');p.textContent='We will reply by email to '+d.email+'.';w.appendChild(h);w.appendChild(p);f.replaceWith(w);return}
s.textContent=j.error||'Something went wrong. Please try again.';b.disabled=false;b.textContent=b.dataset.label})
.catch(function(){s.textContent='We could not send your request. Please try again in a moment.';b.disabled=false;b.textContent=b.dataset.label})});})();
</script>"""
    write("/contact/", "Request a Trial | Talk to Saudi Stack",
          "Request a trial of Saudi Stack for one operation, on open weight models hosted in the Kingdom. One short form, read by a person, answered by email.",
          ("", "\n\n".join([
              hero("Request a trial", "Start with one operation.",
                   "Tell us the organization and the operation you want to run on open weight models hosted in the Kingdom. We reply by email and set up a trial.", cta=False),
              sec("Talk to us", "One short form. <em>A person reads it.</em>",
                  "One institution at a time, one problem at a time, on models you hold.", extra=form, sid="form")])))

    # ---- one owning page per search term
    sovereign = sec("Sovereign by design", "Built to run inside your walls, <em>in the Kingdom.</em>",
                    "Open weight models hosted in the Kingdom on hardware you own, air gapped where it needs to be. "
                    "It is built so the records never leave and what the system learns stays with you.")
    goal = sec("The goal", "Help Saudi Sovereign AI win, <em>in the Kingdom and around the world.</em>",
               "One institution at a time, one problem at a time. Saudi Stack is built so the work runs on what the institution holds.", cls="tint")
    SA_COMP = sa_compute()
    write("/saudi-sovereign-ai/", "Saudi Sovereign AI: Sovereign AI in Saudi Arabia | Saudi Stack",
          "Sovereign AI in Saudi Arabia: Saudi Sovereign AI is AI the Kingdom holds, understands and improves, from the models and compute to the learning and talent.",
          ("", "\n\n".join([
              hero("Saudi Sovereign AI", "Saudi Sovereign AI, put to work.",
                   "AI the Kingdom holds, understands and improves. Open weight models hosted in the Kingdom, built to run real operations on an ontology and agents the institution owns."),
              sec("What it is", "Every part, held by the institution. <em>The model is the first.</em>",
                  "Saudi Stack is built for institutions that choose to hold every part: the model, the compute, the data, the meaning, the decision and the skill. "
                  "Each part is designed to stay in the Kingdom, where the institution's own people can read it and change it."),
              sec("The direction", "The Kingdom has set the direction. <em>Saudi Stack is built in line with it.</em>",
                  f'<a href="{V2030}">Saudi Vision 2030</a> commits the Kingdom to invest in and lead the digital economy. '
                  f'The <a href="{NSDAI}">National Strategy for Data and AI</a>, developed by SDAIA, sets the 2030 ambition to compete internationally as a leading economy utilizing and exporting data and AI.', cls="tint",
                  extra='<div class="cta" data-after><a class="btn out" href="/saudi-sovereign-ai-vision-2030/">Saudi sovereign AI and Vision 2030, goal by goal</a><a class="btn out" href="/saudi-sovereign-ai-layers/">The layers of Saudi sovereign AI</a><a class="btn out" href="/saudi-sovereign-ai-proposal-outline/">The technical proposal outline</a><a class="btn out" href="/saudi-sovereign-ai-readiness/">Score your own AI: the readiness assessment</a><a class="btn out" href="/saudi-sovereign-ai-vendor-comparison/">Compare vendor proposals</a><a class="btn out" href="/saudi-sovereign-ai-for-integrators/">The handover register for integrators</a><a class="btn out" href="/saudi-sovereign-ai-for-portfolio-holders/">For portfolio holders</a></div>'),
              sec("Models and compute", "Open weight models, hosted in the Kingdom. <em>On hardware the Kingdom owns.</em>",
                  "The institution holds the weights, runs them on its own servers and can inspect them. "
                  "It depends on no rented endpoint that can be switched off, repriced or changed. Where the work requires it, the whole stack can run air gapped."),
              SA_COMP[0],
              sec("Data", "The records stay in the Kingdom, <em>under Saudi law.</em>",
                  f'The <a href="{PDPL}">Personal Data Protection Law</a> applies to the processing of personal data of individuals in the Kingdom, and it sets conditions on any transfer outside the Kingdom. '
                  f'The National Cybersecurity Authority\'s <a href="{ECC}">Essential Cybersecurity Controls</a> apply to government agencies and to private entities that own, operate or host critical national infrastructure. '
                  f'Saudi Stack runs inside the institution\'s own perimeter, so no transfer outside the Kingdom arises. The transfer provisions are in Article 29 of <a href="{PDPL_TEXT}">the text of the Law</a>.', cls="tint"),
              sec("Meaning", "The institution, written down as code <em>its own people own.</em>",
                  "The ontology holds what an asset, an order or a permit means inside the institution, in the words its people use. "
                  "It is Ontology as Code, kept in the institution's own repository. It is the institution's own model, and no vendor's schema stands in for it."),
              sec("Decisions", "Agents act on rules the institution wrote. <em>A named person decides.</em>",
                  "Every action routes to a rule, a model or a person. Consequential actions wait for that person, and every action is on the record: who or what did it, on which object, and why.", cls="tint"),
              sec("Memory and learning", "What the system learns <em>stays with the institution.</em>",
                  "Runs, outcomes and corrections become training signal for the institution's own models. Skills go into the weights and knowledge stays in memory. "
                  "The models are trained in context and in weights, and they keep improving inside the Kingdom."),
              sec("Understanding", "Holding the weights is the start. <em>Understanding the model is most of the work.</em>",
                  "Open weights can be inspected. The ontology can be read like any other code. Every agent action leaves a record. "
                  "The institution's own engineers can audit what runs and explain why it acted.", cls="tint"),
              sec("Talent", "Your engineers build it with Aineko. <em>Ours work beside them.</em>",
                  "Aineko, our coding agent, works under the direction of the institution's own engineers. They describe the operation, review every step and own the result. "
                  "The skill of building and changing the system stays with them."),
              sec("Continuity", "Nothing to renew. <em>Nothing that can be revoked.</em>",
                  "The ontology, the agents and the memory belong to the institution. When a better open weight model arrives it goes in underneath, and everything learned is kept.", cls="tint"),
              sov_qa(),
              sec("Ownership", "What a Saudi institution owns, <em>in seven answers.</em>",
                  "Code, data, models, intellectual property, hosting in the Kingdom, approvals and the end of a contract.",
                  extra='<div class="cta" data-after><a class="btn dark" href="/what-the-institution-owns/">Read what the institution owns</a></div>', cls="tint"),
              cards([("/ai-for-national-champions/", "In industry", "National champions"),
                     ("/ai-for-saudi-utilities/", "In utilities", "Grid and utilities"),
                     ("/saudi-sovereign-ai-for-water/", "In water", "Water operations"),
                     ("/saudi-sovereign-ai-for-airports/", "In aviation", "Airport operations"),
                     ("/saudi-sovereign-ai-in-numbers/", "The targets", "Saudi sovereign AI in numbers"),
                     ("/ai-for-government/", "In public service", "Government"),
                     ("/blog/metro-fleet-reliability-saudi-arabia/", "In transport", "Metro fleets"),
                     ("/stack/", "Deployed as", "Four layers"), ("/aineko/", "Built by", "Aineko"),
                     ("/#industries", "Start from", "A reference design")]),
              goal, sources(), cta])), head=sov_head() + SA_COMP[1])
    write("/ai-for-national-champions/", "AI for National Champions in Saudi Arabia | Saudi Stack",
          "AI for the Kingdom's national champions: an ontology and agents inside each grid, mine, plant, port and railway, on open weight models hosted in the Kingdom.",
          ("", "\n\n".join([
              hero("Win in the Kingdom", "AI for the Kingdom's national champions.",
                   "Saudi Stack is built to put an ontology and AI agents inside each grid, mine, plant, port and railway, on open weight models the operator holds."),
              sec("The current state", "The operation runs on dozens of systems. <em>No model sees the whole of it.</em>",
                  "A utility, a port or a railway keeps its assets, its work and its evidence in separate systems of record. "
                  "A model that cannot read them together cannot help run them."),
              sec("How", "One model of the operation, <em>built in house.</em>",
                  "Aineko, our coding agent, turns a description of the operation into an ontology: every asset, work order, reading and approval in one governed model. "
                  "It reads the systems the operator already runs and replaces none of them. The company's own engineers direct the work and own the result.", cls="tint"),
              sec("The value", "Agents draft. <em>A named person decides.</em>",
                  "Agents on the ontology rank the risk, draft the work order and assemble the evidence. "
                  "Every action routes to a rule, a model or a person, and every approval is on the record."),
              sec("The national interest", "What the company learns <em>is built to stay in the Kingdom.</em>",
                  "On Saudi Stack the operating knowledge of a company is written down as code the company owns. "
                  "Every run is designed to improve models the operator holds, hosted in the Kingdom.", cls="tint"),
              cards([("/ontology/power-and-utilities/", "Ontology for", "Power and Utilities"),
                     ("/ontology/mining-and-cement/", "Ontology for", "Mining and Cement"),
                     ("/ontology/ports-and-logistics/", "Ontology for", "Ports and Logistics"),
                     ("/ontology/rail-and-aviation/", "Ontology for", "Rail and Aviation"), ("/aineko/", "Built by", "Aineko")]),
              sovereign, cta])))
    write("/ai-for-government/", "AI for Government in Saudi Arabia | Saudi Stack",
          "AI for government in the Kingdom: an ontology and agents inside each ministry and authority, on models hosted in the Kingdom, with records under Saudi law.",
          ("", "\n\n".join([
              hero("Public institutions", "AI for government in the Kingdom.",
                   "Saudi Stack is built to put an ontology and AI agents inside a ministry or an authority, on open weight models hosted in the Kingdom, with the records under Saudi law."),
              sec("The standard", "Built for institutions that hold the records of the Kingdom. <em>The AI is held the same way.</em>",
                  f'The <a href="{PDPL}">Personal Data Protection Law</a> applies to the processing of personal data of individuals in the Kingdom. '
                  "Saudi Stack runs inside the institution's own perimeter, on weights it holds and hardware it owns. It is built so the records stay in the Kingdom."),
              sec("How", "The institution's own rules, <em>written down as code.</em>",
                  "The institution's engineers describe its work to Aineko, our coding agent. Aineko writes the ontology: the cases, the records, the reviews and the approvals in one governed model. "
                  "It reads the systems the institution already runs and replaces none of them.", cls="tint"),
              sec("The value", "Agents prepare the case. <em>A named officer decides.</em>",
                  "Agents on the ontology sort the work, rank it and assemble the evidence. Consequential actions wait for that officer, "
                  "and every action is on the record: who or what did it, on which object, and why."),
              sec("Continuity", "The institution keeps what it builds.",
                  "The ontology, the agents and the memory belong to the institution, with no license to renew. "
                  "When a better open weight model arrives it goes in underneath, and everything learned is kept.", cls="tint"),
              cards([("/saudi-sovereign-ai/", "The thesis", "Saudi Sovereign AI"), ("/stack/", "Deployed as", "Four layers"),
                     ("/hyper-ontology/", "The ontology", "Hyper Ontology"),
                     ("/developers/", "For your engineers", "Developers"),
                     ("/agents/", "Agents and memory", "Pragma and Engram")]),
              cta])))
    OWN = [
        ("Who owns the code?", "The institution. The ontology is written as code, OaC (Ontology as Code), in the institution's own repository, and its engineers review every change."),
        ("Who owns the data?", "The institution. The records stay in the Kingdom, in the systems the institution already runs, and nothing is sent to a foreign model service."),
        ("Who owns the models?", "The institution holds the open weight models it runs and every version it trains on its own runs and corrections. Context improves and weights improve, inside the Kingdom."),
        ("Who owns the intellectual property?", "What is built for the institution, the ontology, the agents, the rules and the memory, is designed to belong to the institution."),
        ("Where is it hosted?", "In the Kingdom, on hardware the institution owns or on a host it chooses inside the Kingdom, and air gapped where the work needs it."),
        ("Who approves a decision?", "A named person. Agents draft and route each case, the rule or role that must approve it decides, and every approval is on the record with the role, the time and a reason."),
        ("What happens when the work ends?", "The institution keeps everything: the code, the models, the ontology and the memory. There is no license to renew and nothing that can be revoked."),
    ]
    own_head = ld({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in OWN]})
    rest = "".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in OWN)
    write("/what-the-institution-owns/", "What a Saudi Institution Owns in Sovereign AI | Saudi Stack",
          "Code, data, models, intellectual property, hosting in the Kingdom, approvals and the end of a contract: what a Saudi institution owns, in plain answers.",
          ("", "\n\n".join([
              hero("Ownership", "What a Saudi institution owns.",
                   "The questions Saudi institutions ask before anything else, answered plainly: who holds the code, the data, the models and the intellectual property, where it runs, who decides, and what stays when the work ends."),
              sec("Seven answers", "Everything built is held <em>by the institution, in the Kingdom.</em>",
                  "Each answer below is how a Saudi Stack deployment is designed.", extra=f'<div class="faq" data-after>{rest}</div>', sid="answers"),
              sec("Why it matters", "Sovereign AI is <em>ownership you can read.</em>",
                  "An institution that holds the code, the models and the memory can keep running, keep improving and answer for every decision on its own terms.",
                  extra='<div class="cta" data-after><a class="btn dark" href="/saudi-sovereign-ai/">Saudi sovereign AI, in full</a><a class="btn out" href="https://codeatoms.ai/saudi-arabia/">Reference designs for Saudi Arabia</a><a class="btn out" href="https://arabamerican.ai/saudi-arabia/">Devices inside a Saudi perimeter</a><a class="btn out" href="/contact/">Request a deployment</a></div>', cls="tint"),
              sec("Before you sign", "Twelve questions <em>to put to any vendor.</em>",
                  "The same ownership, written as a checklist an institution can send with its request for proposal.",
                  extra='<div class="cta" data-after><a class="btn dark" href="/sovereign-ai-procurement-checklist-saudi-arabia/">Open the procurement checklist</a></div>'),
              goal, cta])), head=own_head)
    write("/ai-for-saudi-utilities/", "AI for Utilities in Saudi Arabia | Saudi Stack",
          "AI for utility and grid operators in Saudi Arabia: inspection, outage restoration and asset risk on an ontology the operator owns, in the Kingdom.",
          ("", "\n\n".join([
              hero("Utilities", "AI for utilities in Saudi Arabia.",
                   "A utility in the Kingdom runs thousands of decisions a day across lines, substations and crews. Saudi Stack puts those decisions on one ontology the operator owns, with a named engineer approving each one."),
              sec("The decisions", "Three decisions <em>a utility runs every day.</em>",
                  "Each one crosses inspection, operations, maintenance and the control room. "
                  "Each one is made today across separate systems."),
              cards([("/contact/?start=" + urllib.parse.quote("AI for line and substation inspection in the Kingdom"), "Inspection", "Send crews to the lines and substations most at risk first"),
                     ("/contact/?start=" + urllib.parse.quote("AI for outage restoration in the Kingdom"), "Outage restoration", "Draft the restoration plan in minutes when a feeder trips"),
                     ("/contact/?start=" + urllib.parse.quote("AI for asset risk at a utility in the Kingdom"), "Asset risk", "Know which transformer fails next, and why")]),
              sec("How", "One model of the network, <em>built in house.</em>",
                  "Aineko, our coding agent, works under the direction of the operator's own engineers to build an ontology: every line, substation, asset, reading and work order as linked objects. "
                  "It reads the systems the utility already runs and replaces none of them.", cls="tint"),
              sec("The value", "Agents draft. <em>A named engineer decides.</em>",
                  "Agents rank the risk, draft the work order and assemble the evidence. "
                  "Every action routes to a rule, a model or a person, and every approval is on the record."),
              sec("Ownership", "Everything built is held <em>by the operator, in the Kingdom.</em>",
                  "The code, the data, the models and the memory stay with the utility, hosted in the Kingdom and air gapped where the work needs it.",
                  extra='<div class="cta" data-after><a class="btn dark" href="/what-the-institution-owns/">Read what the institution owns</a>'
                        '<a class="btn out" href="https://arabamerican.ai/industries/utilities-and-grid/">Edge devices for utility inspection</a>'
                        '<a class="btn out" href="https://codeatoms.ai/saudi-arabia/">Reference designs for Saudi Arabia</a></div>', cls="tint"),
              sec("Start", "Start with <em>one operation.</em>",
                  "One substation fleet, one region or one restoration desk, built with the utility's own team.",
                  extra='<div class="cta" data-after><a class="btn dark" href="/contact/?start=' + urllib.parse.quote("AI for a utility in the Kingdom") + '">Request a deployment</a><a class="btn out" href="/saudi-sovereign-ai/">Saudi sovereign AI, in full</a></div>'),
              goal, cta])))

    # Move 9 (11 Dec 2026): the twelve questions a Saudi institution puts to any AI vendor before it signs
    CHECK = [
        ("Where do the model weights run?", "On hardware the institution holds or rents inside the Kingdom, with no call to a model service abroad."),
        ("Where does the data rest, and where does it travel?", "It rests in the Kingdom and is processed there. Nothing leaves without a written decision by the institution."),
        ("Who holds the source code?", "The institution. Every line written for the deployment is handed over and kept in its own repository."),
        ("Who holds the ontology?", "The institution. The model of its operation is its own code, readable and changeable by its own engineers."),
        ("Who owns the intellectual property built in the work?", "The institution owns everything built for it, in writing, in the contract."),
        ("Can the model be swapped?", "Yes. When a better open weight model ships, it goes in underneath and the ontology, the agents and the memory stay."),
        ("Who approves each decision the AI drafts?", "A named officer, by role. Every approval carries the role, the time and a written reason."),
        ("Is every action on the record?", "Yes. Each action and approval is logged inside the institution, where its own auditors can read it."),
        ("What does the system learn, and who keeps it?", "Runs, outcomes and corrections stay in the institution's memory and improve its own system, never a vendor's."),
        ("Can it run with no connection out?", "Yes, air gapped where the work needs it, with models loaded through an offline registry the institution controls."),
        ("Who builds and runs it?", "The institution's own engineers build alongside the vendor's, so the skill stays in the Kingdom."),
        ("What happens when the contract ends?", "The institution keeps the code, the models, the data and the memory, and the system keeps running."),
    ]
    items = "".join(f'<h3>{i}. {e(q)}</h3><p>{e(a)}</p>' for i, (q, a) in enumerate(CHECK, 1))
    howto = ld({"@context": "https://schema.org", "@type": "HowTo", "name": "Sovereign AI procurement checklist for Saudi Arabia",
                "description": "Twelve questions a Saudi institution puts to any AI vendor before it signs, each with the answer that keeps the system sovereign.",
                "step": [{"@type": "HowToStep", "position": i, "name": q, "text": a} for i, (q, a) in enumerate(CHECK, 1)]})
    write("/sovereign-ai-procurement-checklist-saudi-arabia/", "Sovereign AI Procurement Checklist for Saudi Arabia | Saudi Stack",
          "Twelve questions a Saudi institution puts to any AI vendor before it signs: weights, data, code, ownership, approvals and the end of the contract.",
          ("", "\n\n".join([
              hero("The checklist", "Twelve questions to ask any AI vendor.",
                   "Before a Saudi institution signs for AI, it can put the same twelve questions to every vendor. Under each one is the answer that keeps the system sovereign, in the Kingdom.", cta=False),
              sec("The twelve questions", "Ask every vendor. <em>Compare the answers.</em>",
                  "Print this page and send it with the request for proposal.", extra=f'<div class="faq checklist" data-after>{items}<p class="mono">Which national goal each question serves: <a href="/saudi-sovereign-ai-vision-2030/">Saudi sovereign AI and Vision 2030</a>. The sections every vendor proposal must state: <a href="/saudi-sovereign-ai-proposal-outline/">the technical proposal outline</a>. Score your own system against these questions: <a href="/saudi-sovereign-ai-readiness/">the readiness assessment</a>.</p></div>', sid="questions"),
              sec("Why it matters", "Sovereign AI is <em>ownership you can check.</em>",
                  "A vendor that answers all twelve the same way leaves the institution holding the system. Saudi Stack is designed to answer every one of them that way.",
                  extra='<div class="cta" data-after><a class="btn dark" href="/contact/?start=' + urllib.parse.quote("Checklist review") + '">Request a deployment</a><a class="btn out" href="/what-the-institution-owns/">What the institution owns</a><a class="btn out" href="/saudi-sovereign-ai/">Saudi sovereign AI, in full</a></div>'
                        '<div class="cta" data-after><a class="btn out" href="https://codeatoms.ai/saudi-arabia/">Reference designs for Saudi Arabia</a><a class="btn out" href="https://arabamerican.ai/saudi-arabia/">Devices inside a Saudi perimeter</a></div>', cls="tint"),
              goal, cta])), head=howto)
    vision(cta, goal)
    layers(cta, goal)
    water(cta, goal)
    airports(cta, goal)
    sizing(cta, goal)
    numbers(cta, goal)
    readiness(CHECK, cta, goal)
    outline(cta, goal)
    comparison(CHECK, cta, goal)
    integrators(cta, goal)
    portfolio(cta, goal)
    deploy_pages(cta, goal)
    platform_pages(cta, goal)
    print("built home and 9 pages")
    ps = blog(cta)
    sitemap(ps)
    llms()


# ------------------------------------------------------------------ blog, sitemap, robots
ORIGIN = "https://saudistack.ai"
INDEXNOW_KEY = "bf1b5d7cbc55b7a54f551f085b6ccef8"
VERIFY = {"google5c8034f5c559d4ab.html": "google-site-verification: google5c8034f5c559d4ab.html",
          "BingSiteAuth.xml": '<?xml version="1.0"?>\n<users>\n\t<user>46BBC66EF7F3D4373C1B99162097366F</user>\n</users>\n'}  # search engine ownership files go here once the site is verified; removing one drops the verification
PAGES = []  # every path written by write(), for the sitemap
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]


GOALS = [  # move 12, 12 Dec 2026: each target read on its published source that day; the number is the checklist question that serves it
    ("Localize edge technology and knowledge", "Saudi Vision 2030, strategic objectives", "https://www.vision2030.gov.sa/en/overview", [1, 10]),
    ("Develop the digital economy", "Saudi Vision 2030, strategic objectives", "https://www.vision2030.gov.sa/en/overview", [3, 4]),
    ("Enhance government effectiveness and the performance of government entities", "Saudi Vision 2030, strategic objectives", "https://www.vision2030.gov.sa/en/overview", [7, 8]),
    ("Protect the vital resources of the nation", "Saudi Vision 2030, strategic objectives", "https://www.vision2030.gov.sa/en/overview", [2, 10]),
    ("More than 20,000 data and AI specialists and experts", "National Strategy for Data and AI, SDAIA", "https://sdaia.gov.sa/en/SDAIA/SdaiaStrategies/Pages/NationalStrategyForDataAndAI.aspx", [11]),
    ("Rank among the top 15 countries in AI", "National Strategy for Data and AI, SDAIA", "https://sdaia.gov.sa/en/SDAIA/SdaiaStrategies/Pages/NationalStrategyForDataAndAI.aspx", [9, 11]),
    ("By 2030, compete internationally as a leading economy utilizing and exporting data and AI", "National Strategy for Data and AI, SDAIA", "https://sdaia.gov.sa/en/SDAIA/SdaiaStrategies/Pages/NationalStrategyForDataAndAI.aspx", [5, 12]),
    ("Build national expertise and capabilities in data and AI", "SDAIA strategic pillars", "https://sdaia.gov.sa/en/SDAIA/about/Pages/About.aspx", [6, 11]),
]


def vision(cta, goal):
    """Move 12 (12 Dec 2026): how sovereign AI serves the Kingdom's published goals, each row sourced and dated."""
    READ = "2026-12-12"
    CK = "/sovereign-ai-procurement-checklist-saudi-arabia/#questions"
    rows = "".join(f'<tr><td>{e(t)}</td><td><a href="{e(u)}">{e(src)}</a></td><td>' + ", ".join(f'<a href="{CK}">Question {n}</a>' for n in qs) + '</td></tr>'
                   for t, src, u, qs in GOALS)
    table = ('<section class="wide"><div class="reg"><table><thead><tr><th>Published national goal</th><th>Source</th><th>The ownership question that serves it</th></tr></thead><tbody>'
             + rows + '</tbody></table>'
             f'<p class="mono">Each goal was read on its published source on {nice_date(READ)} and is restated only as the page states it. The questions are from the <a href="/sovereign-ai-procurement-checklist-saudi-arabia/">sovereign AI procurement checklist</a>.</p></div></section>')
    art = ld({"@context": "https://schema.org", "@type": "Article", "headline": "Saudi Sovereign AI and Vision 2030",
              "url": ORIGIN + "/saudi-sovereign-ai-vision-2030/", "dateModified": READ, "author": {"@type": "Person", "name": "Muhammad Umar"},
              "publisher": {"@type": "Organization", "name": "Saudi Stack", "url": ORIGIN}, "inLanguage": "en",
              "citation": [{"@type": "CreativeWork", "name": src, "url": u} for u, src in sorted({(u, src) for t, src, u, qs in GOALS})]})
    write("/saudi-sovereign-ai-vision-2030/", "Saudi Sovereign AI and Vision 2030 | Saudi Stack",
          "How sovereign AI serves the Kingdom's published goals: Vision 2030 objectives and the National Strategy for Data and AI targets, each sourced.",
          ("", "\n\n".join([
              hero("Vision 2030", "Saudi sovereign AI, goal by goal.",
                   "The Kingdom has published its goals for the economy, for government and for data and AI. Each one below is matched to the ownership question an institution asks before it signs.", cta=False),
              table,
              sec("How to read it", "A national goal is met <em>one institution at a time.</em>",
                  "When an institution holds the weights, the data, the code and the memory inside the Kingdom, the capability it builds counts toward the national goal. "
                  "The checklist turns each goal into a question for the vendor.", cls="tint",
                  extra='<div class="cta" data-after><a class="btn dark" href="/saudi-sovereign-ai/">Saudi sovereign AI, in full</a><a class="btn out" href="/sovereign-ai-procurement-checklist-saudi-arabia/">The procurement checklist</a><a class="btn out" href="/saudi-sovereign-ai-layers/">The layers, one by one</a><a class="btn out" href="/contact/">Request a deployment</a></div>'),
              goal, cta])), head=art)


READY_LAYER = ["Compute", "Data", "Ontology", "Ontology", "Ontology", "Models", "Agents", "Agents", "Memory", "Compute", "Talent", "Memory"]  # move 21: checklist question n tests this layer
READY_CHOICES = [("us", "Held by us, in the Kingdom", 2), ("vendor", "Held by a vendor, in the Kingdom", 1), ("abroad", "Held or run abroad", 0), ("unknown", "Not known", 0)]


def readiness(check, cta, goal):
    """Move 21 (15 Dec 2026): a self assessment against the twelve checklist questions, scored by layer, run in the browser."""
    url = ORIGIN + "/saudi-sovereign-ai-readiness/"
    qs = "".join(
        f'<fieldset class="rq" data-after><legend><b>{i}. {e(q)}</b> <span class="mono">Layer: {e(READY_LAYER[i - 1])}</span></legend>'
        + "".join(f'<label><input type="radio" name="q{i}" value="{v}"> {e(t)}</label>' for v, t, _ in READY_CHOICES)
        + f'<p class="mono">The sovereign answer: {e(a)}</p></fieldset>'
        for i, (q, a) in enumerate(check, 1))
    form = ('<div class="readiness"><form id="rd-form" onsubmit="return false">' + qs +
            '<div class="cta"><button class="btn dark" type="button" id="rd-go">Score my system</button></div></form>'
            '<div id="rd-out" aria-live="polite"></div>'
            '<div class="cta" id="rd-act" hidden><a class="btn dark" id="rd-req" href="/contact/">Request a deployment</a><button class="btn out" type="button" onclick="window.print()">Print the result</button></div>'
            '<p class="mono">Nothing you choose here is sent anywhere. The score is worked out in your browser, and only a request you send reaches us.</p></div>')
    noscript = ('<noscript><p>This assessment needs JavaScript. The same twelve questions are on the '
                '<a href="/sovereign-ai-procurement-checklist-saudi-arabia/">sovereign AI procurement checklist</a>, and each layer is on '
                '<a href="/saudi-sovereign-ai-layers/">the layers page</a>.</p></noscript>')
    js = ("<script>(function(){var L=" + json.dumps(READY_LAYER) + ",P={us:2,vendor:1,abroad:0,unknown:0},"
          "N={us:'held by you in the Kingdom',vendor:'held by a vendor in the Kingdom',abroad:'held or run abroad',unknown:'not known'};"
          "function esc(s){var d=document.createElement('div');d.textContent=s;return d.innerHTML}"
          "document.getElementById('rd-go').addEventListener('click',function(){var f=document.getElementById('rd-form'),by={},tot=0,miss=0;"
          "L.forEach(function(l,i){var c=f.querySelector('input[name=q'+(i+1)+']:checked');var v=c?c.value:'unknown';if(!c)miss++;tot+=P[v];"
          "(by[l]=by[l]||[]).push({q:i+1,v:v})});"
          "var fail=[],h='<h3>Your score: '+Math.round(tot/(L.length*2)*100)+' of 100</h3>';"
          "h+=miss?'<p class=\"mono\">'+miss+' unanswered, counted as not known.</p>':'';h+='<div class=\"reg\"><table><thead><tr><th>Layer</th><th>Result</th><th>Why</th></tr></thead><tbody>';"
          "Object.keys(by).forEach(function(l){var bad=by[l].filter(function(x){return x.v!=='us'});if(bad.length)fail.push(l);"
          "h+='<tr><td><b>'+esc(l)+'</b></td><td>'+(bad.length?'Not yet sovereign':'Sovereign')+'</td><td>'+(bad.length?bad.map(function(x){return 'Question '+x.q+': '+N[x.v]}).join('; '):'Every answer: held by you in the Kingdom')+'</td></tr>'});"
          "h+='</tbody></table></div><p class=\"mono\">Each layer, explained: <a href=\"/saudi-sovereign-ai-layers/\">the layers of Saudi sovereign AI</a>.</p>';"
          "document.getElementById('rd-out').innerHTML=h;var a=document.getElementById('rd-act');a.hidden=false;"
          "document.getElementById('rd-req').href='/contact/?start='+encodeURIComponent('Readiness: '+(fail.length?fail.join(', '):'all layers sovereign'));"
          "try{if(window.gtag)gtag('event','readiness_scored',{score:Math.round(tot/(L.length*2)*100),failing:fail.length})}catch(x){}"
          "document.getElementById('rd-out').scrollIntoView({behavior:'smooth'})});})();</script>")
    art = ld({"@context": "https://schema.org", "@type": "WebApplication", "name": "Saudi Sovereign AI Readiness: A Self Assessment", "inLanguage": "en",
              "url": url, "applicationCategory": "BusinessApplication", "operatingSystem": "Any", "dateModified": "2026-12-15",
              "offers": {"@type": "Offer", "price": "0", "priceCurrency": "SAR"},
              "author": {"@type": "Person", "name": "Muhammad Umar"}, "publisher": {"@type": "Organization", "name": "Saudi Stack", "url": ORIGIN}})
    write("/saudi-sovereign-ai-readiness/", "Saudi Sovereign AI Readiness: A Self Assessment | Saudi Stack",
          "Score your AI against the twelve Saudi sovereign AI questions, layer by layer: who holds each layer today, and which layers are not yet sovereign.",
          ("", "\n\n".join([
              hero("The readiness assessment", "How sovereign is your AI today?",
                   "Answer twelve questions about the AI your institution runs or is about to buy. The page scores each of the seven layers and shows which ones are not yet held inside the Kingdom.", cta=False),
              sec("The twelve questions", "Who holds it <em>today?</em>",
                  "For each question, choose who holds that part of your system now. Answer for one system at a time.", extra=form + noscript + js),
              sec("Next", "Take the result <em>into the room.</em>",
                  "Print the result for procurement and security, or send the failing layers with a request. The outline says what every vendor proposal must state.", cls="tint",
                  extra='<div class="cta" data-after><a class="btn dark" href="/saudi-sovereign-ai/">Saudi sovereign AI, in full</a><a class="btn out" href="/sovereign-ai-procurement-checklist-saudi-arabia/">The procurement checklist</a><a class="btn out" href="/saudi-sovereign-ai-proposal-outline/">The proposal outline</a><a class="btn out" href="/saudi-sovereign-ai-vendor-comparison/">Compare vendor proposals</a><a class="btn out" href="/saudi-sovereign-ai-for-integrators/">The handover register for integrators</a><a class="btn out" href="/saudi-sovereign-ai-for-portfolio-holders/">For portfolio holders</a></div>'),
              goal, cta])), head=art)


CMP_CHOICES = [("us", "The institution holds it, in the Kingdom"), ("vendor", "The vendor holds it, in the Kingdom"), ("abroad", "Held or run abroad"), ("unknown", "Not stated in the proposal")]


def comparison(check, cta, goal):
    """Move 24 (16 Dec 2026): up to three vendor proposals side by side against the twelve checklist questions, layer by layer, run in the browser."""
    url = ORIGIN + "/saudi-sovereign-ai-vendor-comparison/"
    opts = "".join(f'<option value="{v}">{e(t)}</option>' for v, t in CMP_CHOICES[::-1])
    head_row = '<tr><th>Question</th>' + "".join(f'<th><input class="vn" id="vn{j}" value="Vendor {c}" aria-label="Name for proposal {c}" maxlength="24"></th>' for j, c in enumerate("ABC")) + '</tr>'
    rows = "".join(
        f'<tr><td><b>{i}. {e(q)}</b><br><span class="mono">Layer: {e(READY_LAYER[i - 1])}</span></td>'
        + "".join(f'<td><select id="c{i}_{j}" aria-label="Question {i}, proposal {c}">{opts}</select></td>' for j, c in enumerate("ABC")) + '</tr>'
        for i, (q, a) in enumerate(check, 1))
    form = ('<section class="wide"><div class="reg cmp" data-after><table><thead>' + head_row + '</thead><tbody>' + rows + '</tbody></table>'
            '<div class="cta"><button class="btn dark" type="button" id="cmp-go">Compare the proposals</button></div>'
            '<div id="cmp-out" aria-live="polite"></div>'
            '<div class="cta" id="cmp-act" hidden><button class="btn dark" type="button" id="cmp-print">Print the committee sheet</button><a class="btn out" id="cmp-req" href="/contact/">Request a deployment</a></div>'
            '<p class="mono">Label each proposal however your committee does. Nothing you enter is sent anywhere; the sheet is worked out in your browser.</p></div></section>')
    noscript = ('<noscript><p>The comparison needs JavaScript. The same twelve questions are on the '
                '<a href="/sovereign-ai-procurement-checklist-saudi-arabia/">sovereign AI procurement checklist</a>; ask each vendor every one.</p></noscript>')
    js = ("<script>(function(){var L=" + json.dumps(READY_LAYER) + ",IN={us:1,vendor:1},N={us:'The institution, in the Kingdom',vendor:'The vendor, in the Kingdom',abroad:'Abroad',unknown:'Not stated'};"
          "function esc(s){var d=document.createElement('div');d.textContent=s;return d.innerHTML}"
          "function name(j){return (document.getElementById('vn'+j).value||('Vendor '+'ABC'[j])).trim()}"
          "document.getElementById('cmp-go').addEventListener('click',function(){var layers=[];L.forEach(function(l){if(layers.indexOf(l)<0)layers.push(l)});"
          "var cell={},nobody=[];layers.forEach(function(l){cell[l]=[0,1,2].map(function(j){var vs=[];L.forEach(function(x,i){if(x===l)vs.push(document.getElementById('c'+(i+1)+'_'+j).value)});"
          "var worst=vs.indexOf('abroad')>=0?'abroad':vs.indexOf('unknown')>=0?'unknown':vs.indexOf('vendor')>=0?'vendor':'us';return worst});"
          "if(cell[l].every(function(v){return !IN[v]}))nobody.push(l)});"
          "var h='<h3>The committee sheet</h3><div class=\"reg\"><table><thead><tr><th>Layer</th>'+[0,1,2].map(function(j){return '<th>'+esc(name(j))+'</th>'}).join('')+'</tr></thead><tbody>';"
          "layers.forEach(function(l){h+='<tr><td><b>'+esc(l)+'</b></td>'+cell[l].map(function(v){return '<td>'+N[v]+'</td>'}).join('')+'</tr>'});"
          "h+='</tbody></table></div>';"
          "h+=nobody.length?'<p><b>No proposal keeps these layers in the Kingdom:</b> '+esc(nobody.join(', '))+'. Ask every vendor to restate them before the committee decides.</p>':'<p><b>Every layer is kept in the Kingdom by at least one proposal.</b> The sheet shows which.</p>';"
          "h+='<p class=\"mono\">A layer reads by its weakest answer. Each layer, explained: <a href=\"/saudi-sovereign-ai-layers/\">the layers of Saudi sovereign AI</a>.</p>';"
          "document.getElementById('cmp-out').innerHTML=h;document.getElementById('cmp-act').hidden=false;"
          "document.getElementById('cmp-req').href='/contact/?start='+encodeURIComponent('Vendor comparison: '+(nobody.length?'no proposal keeps '+nobody.join(', ')+' in the Kingdom':'every layer kept by at least one proposal'));"
          "document.getElementById('cmp-out').scrollIntoView({behavior:'smooth'})});"
          "document.getElementById('cmp-print').addEventListener('click',function(){try{if(window.gtag)gtag('event','comparison_printed',{})}catch(x){}window.print()});})();</script>")
    style = "<style>@media print{@page{size:A4 landscape}.cmp select{appearance:none;border:0}.cmp input.vn{border:0}}.cmp select,.cmp input.vn{max-width:100%;font:inherit}</style>"
    art = ld({"@context": "https://schema.org", "@type": "WebApplication", "name": "Compare Sovereign AI Vendor Proposals in Saudi Arabia", "inLanguage": "en",
              "url": url, "applicationCategory": "BusinessApplication", "operatingSystem": "Any", "dateModified": "2026-12-16",
              "offers": {"@type": "Offer", "price": "0", "priceCurrency": "SAR"},
              "author": {"@type": "Person", "name": "Muhammad Umar"}, "publisher": {"@type": "Organization", "name": "Saudi Stack", "url": ORIGIN}})
    write("/saudi-sovereign-ai-vendor-comparison/", "Compare Sovereign AI Vendor Proposals in Saudi Arabia | Saudi Stack",
          "Put up to three AI vendor proposals side by side against the twelve Saudi sovereign AI questions and print one sheet for the evaluation committee.",
          ("", "\n\n".join([
              hero("The vendor comparison", "Three proposals. One sheet for the committee.",
                   "An evaluation committee compares several proposals before it decides. Answer the twelve questions for each proposal and see, layer by layer, who holds what and which layers no proposal keeps in the Kingdom.", cta=False),
              sec("The twelve questions", "Every vendor, <em>against the same layers.</em>",
                  "For each proposal, choose what it states for each question. A question the proposal leaves out stays Not stated."),
              form + noscript + js,
              sec("Next", "Take the sheet <em>into the room.</em>",
                  "Print the sheet for the committee. Send the outline to every vendor so the next round of proposals answers each question in writing.", cls="tint",
                  extra='<div class="cta" data-after><a class="btn dark" href="/saudi-sovereign-ai/">Saudi sovereign AI, in full</a><a class="btn out" href="/saudi-sovereign-ai-proposal-outline/">The proposal outline</a><a class="btn out" href="/saudi-sovereign-ai-readiness/">The readiness assessment</a><a class="btn out" href="/saudi-sovereign-ai-for-integrators/">The handover register for integrators</a></div>'),
              goal, cta])), head=art + style)


LAYERS = [  # move 15 (13 Dec 2026): a Saudi sovereign AI deployment, layer by layer; kinds of holder only, no named company
    ("Compute", "The servers and accelerators the models run on.", "A data centre operator in the Kingdom, or the institution's own hall", 1),
    ("Models", "Open weight models whose weights the institution holds and can inspect and swap.", "The institution, with the weights loaded inside the Kingdom", 6),
    ("Data", "The records of the operation, resting and processed under Saudi law.", "The institution, inside its own perimeter in the Kingdom", 2),
    ("Ontology", "The institution written down as code: its objects, rules and meaning.", "The institution, in its own repository", 4),
    ("Agents", "Software that drafts and acts on the institution's rules, with a named officer approving.", "The institution's officers, by role", 7),
    ("Memory", "What the system learns from runs, outcomes and corrections, improving its own models.", "The institution, never the vendor", 9),
    ("Talent", "The engineers who build, read and change every layer.", "The institution's own engineers, in the Kingdom", 11),
]


def layers_svg():
    w, h, step = 640, 40 + 52 * len(LAYERS), 52
    bars = []
    for i, (name, _, _, _) in enumerate(reversed(LAYERS)):
        y = 20 + i * step
        inset = 10 * (len(LAYERS) - 1 - i)
        bars.append(f'<rect x="{20 + inset}" y="{y}" width="{w - 40 - 2 * inset}" height="{step - 10}" rx="6" fill="none" stroke="currentColor" stroke-width="1.5"/>'
                    f'<text x="{w // 2}" y="{y + (step - 10) // 2 + 6}" text-anchor="middle" font-size="17" fill="currentColor">{e(name)}</text>')
    return (f'<section class="wide"><figure data-after><svg viewBox="0 0 {w} {h}" role="img" aria-label="The seven layers of a Saudi sovereign AI deployment, compute at the base and talent at the top" '
            f'style="max-width:640px;width:100%;display:block;margin:0 auto">{"".join(bars)}</svg>'
            '<figcaption class="mono">Compute at the base, talent at the top. Each layer is held inside the Kingdom.</figcaption></figure></section>')


def layers(cta, goal):
    """Move 15 (13 Dec 2026): the layers of a Saudi sovereign AI deployment and who holds each, by kind."""
    CK = "/sovereign-ai-procurement-checklist-saudi-arabia/#questions"
    rows = "".join(f'<tr><td><b>{e(n)}</b></td><td>{e(w)}</td><td>{e(by)}</td><td><a href="{CK}">Question {q}</a></td></tr>' for n, w, by, q in LAYERS)
    table = ('<section class="wide"><div class="reg"><table><thead><tr><th>Layer</th><th>What it is</th><th>Who holds it</th><th>The question that tests it</th></tr></thead><tbody>'
             + rows + '</tbody></table><p class="mono">The questions are from the <a href="/sovereign-ai-procurement-checklist-saudi-arabia/">sovereign AI procurement checklist</a>. '
             'A vendor is measured layer by layer: who holds each one when the contract ends.</p></div></section>')
    art = ld({"@context": "https://schema.org", "@type": "Article", "headline": "The Layers of Saudi Sovereign AI", "inLanguage": "en",
              "url": ORIGIN + "/saudi-sovereign-ai-layers/", "dateModified": "2026-12-13", "author": {"@type": "Person", "name": "Muhammad Umar"},
              "publisher": {"@type": "Organization", "name": "Saudi Stack", "url": ORIGIN},
              "hasPart": [{"@type": "WebPageElement", "name": n, "description": w} for n, w, by, q in LAYERS]})
    write("/saudi-sovereign-ai-layers/", "The Layers of Saudi Sovereign AI | Saudi Stack",
          "Saudi sovereign AI layer by layer: compute, models, data, ontology, agents, memory and talent, who holds each in the Kingdom, and the question that tests it.",
          ("", "\n\n".join([
              hero("The layers", "Saudi sovereign AI, layer by layer.",
                   "A sovereign AI deployment in the Kingdom has seven layers. Each one is held by someone. The test of sovereignty is who holds each layer, and whether that holder is in the Kingdom.", cta=False),
              layers_svg(),
              table,
              sec("How to use it", "Measure every vendor <em>against every layer.</em>",
                  "Ask who holds each layer today, and who holds it when the contract ends. A deployment is sovereign when every answer is the institution, inside the Kingdom.", cls="tint",
                  extra='<div class="cta" data-after><a class="btn dark" href="/saudi-sovereign-ai/">Saudi sovereign AI, in full</a><a class="btn out" href="/saudi-sovereign-ai-compute-sizing/">Size the compute layer</a><a class="btn out" href="/sovereign-ai-procurement-checklist-saudi-arabia/">The procurement checklist</a><a class="btn out" href="/saudi-sovereign-ai-vision-2030/">Vision 2030, goal by goal</a><a class="btn out" href="/saudi-sovereign-ai-proposal-outline/">The proposal outline</a><a class="btn out" href="/saudi-sovereign-ai-for-water/">The layers at a water operation</a><a class="btn out" href="/contact/?start=' + urllib.parse.quote("Layer review") + '">Request a deployment</a></div>'),
              goal, cta])), head=art)


WATER_AN = "https://www.arabnews.com/node/2647115"
WATER_AN2 = "https://www.arabnews.pk/node/2648883/business-economy"
WATER_LAYERS = {  # move 33 (19 Dec 2026): each layer applied to a water operation; kinds of holder only
    "Compute": "Servers in the operator's own hall at the plant or a data centre in the Kingdom, running with no connection out where the work requires it.",
    "Models": "Open weight models whose weights the water operator holds, loaded inside the Kingdom, swapped when a better one ships.",
    "Data": "Plant readings, pump and valve states, transmission flows and meter records, resting and processed inside the operator's perimeter.",
    "Ontology": "Every plant, membrane train, pumping station, pipeline section and district meter written down as code, with the rules that link them.",
    "Agents": "Agents rank the membranes and pumps most at risk, draft the maintenance order and the transfer plan; the shift engineer approves each one.",
    "Memory": "Every draft, approval and correction is kept, and what the operation learns improves only the operator's own models.",
    "Talent": "The operator's own engineers in the Kingdom read and change every layer, with coding agents beside them.",
}


def water(cta, goal):
    """Move 33 (19 Dec 2026): Saudi sovereign AI for water production and distribution, the seven layers applied to a water operation."""
    rows = "".join(f'<tr><td><b>{e(n)}</b></td><td>{e(WATER_LAYERS[n])}</td><td>{e(by)}</td></tr>' for n, w, by, q in LAYERS)
    table = ('<section class="wide"><div class="reg" data-after><table><thead><tr><th>Layer</th><th>At a water operation</th><th>Who holds it</th></tr></thead><tbody>'
             + rows + '</tbody></table><p class="mono">The seven layers are those of <a href="/saudi-sovereign-ai-layers/">Saudi sovereign AI, layer by layer</a>. This is a deployment design, written for a water operation in the Kingdom.</p></div></section>')
    start = urllib.parse.quote("Water: ")
    write("/saudi-sovereign-ai-for-water/", "Saudi Sovereign AI for Water Operations | Saudi Stack",
          "Saudi sovereign AI for water production and distribution in the Kingdom: the seven layers applied to desalination, transmission and distribution.",
          ("", "\n\n".join([
              hero("Water", "Saudi Sovereign AI for water.",
                   "Written for the engineers who run desalination, transmission and distribution in the Kingdom. The seven layers of Saudi sovereign AI, applied to a water operation, and who holds each one.", cta=False),
              sec("The current state", "The Kingdom produces more desalinated water <em>than any other country.</em>",
                  f'Desalinated water production capacity in the Kingdom passed 16 million cubic meters a day by the end of 2025, up from 4.6 million in 2016, according to the National Transformation Program\'s 2025 annual report, <a href="{WATER_AN}">Arab News reported</a> on 14 June 2026. '
                  f'The minister cited the same 16 million cubic meters a day at the first Saudi Water Week in Jeddah, <a href="{WATER_AN2}">Arab News reported</a>.'),
              sec("Why it matters", "Water is the operation <em>the Kingdom cannot pause.</em>",
                  "A plant, a transmission line and a city network run as one system every hour of the day. The AI that helps run it should be held by the operator, inside the Kingdom, with an engineer deciding.", cls="tint"),
              sec("How", "Seven layers, <em>applied to water.</em>",
                  "Each layer is held by someone. At a sovereign water operation, every holder is the operator, inside the Kingdom."),
              table,
              sec("The value", "The operator holds the model of its network <em>and the decision.</em>",
                  "Open weight models on hardware in the Kingdom, the water network written down as an ontology the operator owns, and a named engineer approving every action.",
                  extra='<div class="cta" data-after><a class="btn dark" href="/contact/?start=' + start + '">Request a deployment</a><a class="btn out" href="/saudi-sovereign-ai/">Saudi sovereign AI, in full</a><a class="btn out" href="/saudi-sovereign-ai-layers/">The seven layers</a><a class="btn out" href="/ai-for-saudi-utilities/">Grid and utilities</a></div>', cls="tint"),
              goal, cta])))


AIR_SPA = "https://www.spa.gov.sa/en/N2500712"
AIR_SPA2 = "https://www.spa.gov.sa/fr/N2588698"
AIR_OPS = ["Stand and gate allocation", "Aircraft turnaround", "Baggage flow", "Disruption recovery"]
AIR_LAYERS = {  # move 48 (22 Dec 2026): each layer applied to an airport operation; kinds of holder only
    "Compute": "Servers in the airport operator's own hall or a data centre in the Kingdom, kept running when the outside link is down.",
    "Models": "Open weight models whose weights the airport operator holds, loaded inside the Kingdom, swapped when a better one ships.",
    "Data": "Flight schedules, stand and gate plans, turnaround milestones and baggage events, resting and processed inside the operator's perimeter.",
    "Ontology": "Every stand, gate, belt, flight, turnaround task and ground crew written down as code, with the rules that link them.",
    "Agents": "Agents draft the stand plan, flag the turnaround that will run late and the bag that will miss its connection; the duty manager approves each change.",
    "Memory": "Every plan, delay, approval and correction is kept, so the next season and the next model start from the airport's own record.",
    "Talent": "The operator's own engineers in the Kingdom read and change every layer, with coding agents beside them.",
}


def airports(cta, goal):
    """Move 48 (22 Dec 2026): Saudi sovereign AI for airport operations; the seven layers applied to stands, gates, baggage and turnaround, with a turnaround delay box run in the browser."""
    rows = "".join(f'<tr><td><b>{e(n)}</b></td><td>{e(AIR_LAYERS[n])}</td><td>{e(by)}</td></tr>' for n, w, by, q in LAYERS)
    table = ('<section class="wide"><div class="reg" data-after><table><thead><tr><th>Layer</th><th>At an airport operation</th><th>Who holds it</th></tr></thead><tbody>'
             + rows + '</tbody></table><p class="mono">The seven layers are those of <a href="/saudi-sovereign-ai-layers/">Saudi sovereign AI, layer by layer</a>. This is a deployment design, written for an airport operation in the Kingdom.</p></div></section>')
    ops = "".join(f"<option>{e(o)}</option>" for o in AIR_OPS)
    box = ('<div class="builder" data-after>'
           '<p><label for="ap-op"><b>The operation you would start with</b></label><br><select id="ap-op">' + ops + '</select></p>'
           '<p><label for="ap-n"><b>Departures delayed today by ground handling</b></label><br><input id="ap-n" type="number" min="0" step="1" inputmode="numeric" value="40"></p>'
           '<p><label for="ap-m"><b>Average minutes late each</b></label><br><input id="ap-m" type="number" min="0" step="1" inputmode="numeric" value="18"></p>'
           '<p><label for="ap-c"><b>Your own cost of one minute of delay, SAR</b></label><br><input id="ap-c" type="number" min="0" step="10" inputmode="numeric" value="0"></p>'
           '<div id="ap-out" class="sh-paper" aria-live="polite"></div>'
           '<div class="cta"><a class="btn dark" id="ap-req" href="/contact/">Request a deployment for this airport operation</a></div></div>')
    noscript = "<noscript><p>The box needs JavaScript. By hand: delayed departures times average minutes late gives the delay minutes of the day; times your own cost per minute gives the cost.</p></noscript>"
    js = ("<script>(function(){function g(i){return document.getElementById(i)}var op=g('ap-op'),n=g('ap-n'),m=g('ap-m'),c=g('ap-c'),out=g('ap-out'),q=g('ap-req');"
          "function f(x){return Math.round(x).toLocaleString('en-US')}"
          "function show(){var a=Math.max(0,+n.value||0),b=Math.max(0,+m.value||0),k=Math.max(0,+c.value||0),t=a*b;"
          "var h='<p class=\"mono\">Turnaround delay, drafted for the duty manager</p><h3>'+f(t)+' delay minutes today</h3><ul><li>About '+f(t/60)+' aircraft hours on the ground beyond plan</li><li>Over a year at this rate: '+f(t*365)+' minutes</li>';"
          "if(k>0)h+='<li>At your own cost per minute: <b>SAR '+f(t*k)+' today</b>, about SAR '+f(t*k*365)+' a year</li>';else h+='<li>Enter your own cost per minute to see the cost; no figure is assumed here</li>';"
          "h+='</ul><p>In a deployment the agent names the task that made each turnaround late, the duty manager approves the change, and the record stays in the Kingdom.</p><p class=\"mono\">Prepared with saudistack.ai/saudi-sovereign-ai-for-airports/</p>';out.innerHTML=h;"
          "q.href='/contact/?start='+encodeURIComponent('Airport: '+op.value+'. '+a+' delayed departures, '+b+' minutes each')}"
          "[op,n,m,c].forEach(function(x){x.addEventListener('input',show);x.addEventListener('change',show)});"
          "q.addEventListener('click',function(){try{if(window.gtag)gtag('event','airport_request',{operation:op.value})}catch(x){}});show()})();</script>")
    write("/saudi-sovereign-ai-for-airports/", "Saudi Sovereign AI for Airports | Saudi Stack",
          "Saudi sovereign AI for airport operations in the Kingdom: the seven layers applied to stands, gates, baggage and turnaround, with a delay box in the browser.",
          ("", "\n\n".join([
              hero("Airports", "Saudi Sovereign AI for airports.",
                   "Written for the people who run stands, gates, baggage and turnaround at airports in the Kingdom. The seven layers of Saudi sovereign AI, applied to an airport operation, and who holds each one.", cta=False),
              sec("The current state", "Record traffic <em>through the Kingdom's airports.</em>",
                  f'The Kingdom\'s airports handled about 140.9 million passengers in 2025, up 9.6 percent, with flights up 8.3 percent to about 980,400, the <a href="{AIR_SPA}">Saudi Press Agency reported</a> on 29 January 2026. '
                  f'The General Authority for Statistics confirmed 140.9 million passengers and 979,800 flights in its 2025 air transport bulletin, <a href="{AIR_SPA2}">the Saudi Press Agency reported</a> on 18 May 2026.'),
              sec("Why it matters", "Every minute on the stand <em>is capacity.</em>",
                  "When traffic grows faster than terminals, the turnaround is where capacity is won or lost. The AI that plans it should be held by the airport operator, inside the Kingdom, with a duty manager deciding.", cls="tint"),
              sec("How", "Seven layers, <em>applied to an airport.</em>",
                  "Each layer is held by someone. At a sovereign airport operation, every holder is the operator, inside the Kingdom."),
              table,
              sec("Your airport, your numbers", "Today's turnaround delay, <em>in your own numbers.</em>",
                  "Everything runs in your browser and nothing is sent. The defaults are illustrative; change them to your own day. When you ask for a deployment, the request arrives with your operation already written.",
                  extra=box + noscript + js, cls="tint"),
              sec("The value", "The operator holds the model of its airport <em>and the decision.</em>",
                  "Open weight models on hardware in the Kingdom, the airport written down as an ontology the operator owns, and a named duty manager approving every change.",
                  extra='<div class="cta" data-after><a class="btn dark" href="/contact/?start=' + urllib.parse.quote("Airport: ") + '">Request a deployment</a><a class="btn out" href="/saudi-sovereign-ai/">Saudi sovereign AI, in full</a><a class="btn out" href="/saudi-sovereign-ai-layers/">The seven layers</a><a class="btn out" href="/saudi-sovereign-ai-for-water/">The layers at a water operation</a></div>'),
              goal, cta])))


OUTLINE = [  # move 18 (14 Dec 2026): what every vendor's technical proposal must state; (title, what the vendor states, checklist question, layer)
    ("Scope: one operation", "The one operation the first deployment runs, the decision it drafts, the officer who approves it, and the measure of success agreed before work starts.", 7, "Agents"),
    ("Where each layer runs in the Kingdom", "For compute, models, data, ontology, agents and memory: the site in the Kingdom where it runs, and whether it can run with no connection out.", 1, "Compute"),
    ("Who holds the weights", "The open weight models proposed, where the weights are loaded, and how the institution swaps a model without losing the work above it.", 6, "Models"),
    ("The data plan", "Where each record rests, where it is processed, and the written decision needed before anything leaves the institution.", 2, "Data"),
    ("The ontology", "How the operation is written down as code, in whose repository it lives, and how the institution's engineers read and change it.", 4, "Ontology"),
    ("The approval roles", "Each decision the AI drafts, the role that approves it, and the record kept of the role, the time and the reason.", 8, "Agents"),
    ("Memory and learning", "What the system learns from runs and corrections, where that learning is kept, and that it improves only the institution's own system.", 9, "Memory"),
    ("Handover at contract end", "What the institution holds on the last day: code, models, data, ontology and memory, with the system still running, and the engineers in the Kingdom who can run it.", 12, "Talent"),
]
OUTLINE_PDF = "/assets/saudi-sovereign-ai-proposal-outline.pdf"


def outline(cta, goal):
    """Move 18 (14 Dec 2026): the technical proposal outline a Saudi institution can require from any AI vendor."""
    CK = "/sovereign-ai-procurement-checklist-saudi-arabia/#questions"
    url = ORIGIN + "/saudi-sovereign-ai-proposal-outline/"
    secs = "".join(f'<h3>Section {i}. {e(t)}</h3><p>{e(w)}</p><p class="mono">Answers <a href="{CK}">checklist question {q}</a> · Layer: <a href="/saudi-sovereign-ai-layers/">{e(l)}</a></p>'
                   for i, (t, w, q, l) in enumerate(OUTLINE, 1))
    art = ld({"@context": "https://schema.org", "@type": "HowTo", "name": "Saudi Sovereign AI: A Technical Proposal Outline", "inLanguage": "en",
              "url": url, "dateModified": "2026-12-14", "description": "Eight sections every AI vendor's technical proposal must state for a Saudi institution.",
              "author": {"@type": "Person", "name": "Muhammad Umar"}, "publisher": {"@type": "Organization", "name": "Saudi Stack", "url": ORIGIN},
              "step": [{"@type": "HowToStep", "position": i, "name": t, "text": w} for i, (t, w, q, l) in enumerate(OUTLINE, 1)]})
    write("/saudi-sovereign-ai-proposal-outline/", "Saudi Sovereign AI: A Technical Proposal Outline | Saudi Stack",
          "The technical proposal outline a Saudi institution can require from any AI vendor: eight sections, each tied to a checklist question and a layer.",
          ("", "\n\n".join([
              hero("The proposal outline", "What every vendor's proposal must state.",
                   "A Saudi institution can issue this outline with its request for proposal. Every vendor answers the same eight sections, so the answers can be compared side by side.", cta=False),
              sec("The eight sections", "Issue it with the request. <em>Compare section by section.</em>",
                  f'Each section names what the vendor must state, the checklist question it answers and the layer it tests. <a href="{OUTLINE_PDF}">Download the outline as a PDF</a> to attach to a request.',
                  extra=f'<div class="faq checklist" data-after>{secs}</div>', sid="sections"),
              sec("How to read the answers", "A sovereign proposal <em>names the institution every time.</em>",
                  "When the answer to every section is the institution, inside the Kingdom, the proposal keeps the system sovereign. Saudi Stack is designed to answer every section that way.", cls="tint",
                  extra=f'<div class="cta" data-after><a class="btn dark" href="{OUTLINE_PDF}">Download the PDF</a><a class="btn out" href="/sovereign-ai-procurement-checklist-saudi-arabia/">The procurement checklist</a><a class="btn out" href="/saudi-sovereign-ai-layers/">The layers, one by one</a><a class="btn out" href="/saudi-sovereign-ai-readiness/">The readiness assessment</a><a class="btn out" href="/saudi-sovereign-ai-vendor-comparison/">Compare vendor proposals</a><a class="btn out" href="/saudi-sovereign-ai-for-integrators/">The handover register for integrators</a><a class="btn out" href="/contact/?start=' + urllib.parse.quote("Proposal outline review") + '">Request a deployment</a></div>'),
              goal, cta])), head=art)


HANDOVER = {  # move 27 (17 Dec 2026): what an integrator delivers per layer, what the institution holds on the last day, and the evidence; kinds only, no named company
    "Compute": ("The servers and accelerators installed, or the hall contract in the institution's name", "The hardware, or a contract in its own name with a data centre operator in the Kingdom", "Asset register and site address inside the Kingdom"),
    "Models": ("Open weight models loaded inside the Kingdom, with the weights handed over", "A copy of every weight file it runs, and the right to inspect and swap them", "Weight files, checksums and licences in the institution's store"),
    "Data": ("Pipelines that read the operation's records where they rest", "Every record, resting and processed under Saudi law inside its perimeter", "Data location map and a test showing no call leaves the Kingdom"),
    "Ontology": ("The institution written down as code: objects, rules and meaning", "The ontology in its own repository, changeable by its own engineers", "Repository access and one change made by an institution engineer"),
    "Agents": ("Agents that draft and act on the institution's rules", "The rules, the approval path and the record of every action, with officers approving by role", "The action record, with one approved and one rejected draft"),
    "Memory": ("The store of what the system learns from runs, outcomes and corrections", "All memory, never reused by the integrator elsewhere", "Memory location and a written undertaking of no reuse"),
    "Talent": ("Training and pairing for the institution's engineers through the build", "Engineers in the Kingdom who can read and change every layer", "Named roles and one layer changed without the integrator"),
}


def portfolio(cta, goal):
    """Move 30 (18 Dec 2026): a portfolio register for holders in the Kingdom that own many operating companies; every layer of every company, in the browser."""
    names = [n for n, _, _, _ in LAYERS]
    head = '<tr><th>Company</th>' + "".join(f'<th>{e(n)}</th>' for n in names) + '</tr>'
    form = ('<section class="wide"><div class="reg cmp" data-after><table><thead>' + head + '</thead><tbody id="pf-rows"></tbody></table>'
            '<div class="cta"><button class="btn out" type="button" id="pf-add">Add a company</button></div>'
            '<div id="pf-out" aria-live="polite"></div>'
            '<div class="cta"><button class="btn dark" type="button" id="pf-print">Print the portfolio view</button><a class="btn out" id="pf-req" href="/contact/">Request a deployment</a></div>'
            '<p class="mono">Label each company however your team does. Nothing you enter is sent anywhere; the view is worked out in your browser.</p></div></section>')
    noscript = '<noscript><p>The register needs JavaScript. The layers it asks about, one per column: ' + e(", ".join(names)) + '. For each company, each layer is held in the Kingdom, held abroad, or unknown.</p></noscript>'
    js = ("<script>(function(){var L=" + json.dumps(names) + ",C=[['in','Held in the Kingdom'],['abroad','Held abroad'],['unknown','Unknown']],n=0;"
          "function g(i){return document.getElementById(i)}var tb=g('pf-rows'),out=g('pf-out'),q=g('pf-req');"
          "function add(){n++;var tr=document.createElement('tr');var td=document.createElement('td');var inp=document.createElement('input');inp.className='vn';inp.maxLength=24;inp.value='Company '+n;inp.setAttribute('aria-label','Name for company '+n);td.appendChild(inp);tr.appendChild(td);"
          "L.forEach(function(l){var c=document.createElement('td'),s=document.createElement('select');s.setAttribute('aria-label',l+', company '+n);C.slice().reverse().forEach(function(o){var x=document.createElement('option');x.value=o[0];x.textContent=o[1];s.appendChild(x)});s.addEventListener('change',show);c.appendChild(s);tr.appendChild(c)});"
          "inp.addEventListener('input',show);tb.appendChild(tr);show()}"
          "function show(){var rs=[].slice.call(tb.rows),ab=0,un=0,full=0;rs.forEach(function(r){var s=[].slice.call(r.querySelectorAll('select'));var a=s.filter(function(x){return x.value==='abroad'}).length,u=s.filter(function(x){return x.value==='unknown'}).length;ab+=a;un+=u;if(!a&&!u)full++});"
          "out.innerHTML='<p class=\"big\"><b>'+full+' of '+rs.length+'</b> companies hold every layer in the Kingdom.</p><p class=\"mono\">'+ab+' layers held abroad, '+un+' unknown, across '+rs.length+' companies and '+L.length+' layers each.</p>';"
          "q.href='/contact/?start='+encodeURIComponent('Portfolio review: '+rs.length+' companies')}"
          "g('pf-add').addEventListener('click',add);"
          "g('pf-print').addEventListener('click',function(){try{if(window.gtag)gtag('event','portfolio_printed',{companies:tb.rows.length})}catch(x){}window.print()});"
          "q.addEventListener('click',function(){try{if(window.gtag)gtag('event','portfolio_request',{companies:tb.rows.length})}catch(x){}});add();add();add()})();</script>")
    write("/saudi-sovereign-ai-for-portfolio-holders/", "Saudi Sovereign AI Across a Portfolio | Saudi Stack",
          "A register for holders in the Kingdom that own many operating companies: every layer of every company, held in the Kingdom, held abroad or unknown.",
          ("", "\n\n".join([
              hero("For portfolio holders", "Saudi sovereign AI, across every company you hold.",
                   "Written for investment holders in the Kingdom that own many operating companies. One row per company, one column per layer, and one view of where each company's AI is held.", cta=False),
              sec("The register", "Every company. <em>Every layer.</em>",
                  "For each company, choose where each layer is held today. A layer nobody can answer for stays Unknown."),
              form + noscript + js,
              sec("Next", "From the portfolio view <em>to one company.</em>",
                  "Start with the company that holds the fewest layers in the Kingdom. The layers page shows what each one is, and the integrators register shows what a handover delivers.", cls="tint",
                  extra='<div class="cta" data-after><a class="btn dark" href="/saudi-sovereign-ai-layers/">The layers of Saudi sovereign AI</a><a class="btn out" href="/saudi-sovereign-ai-for-integrators/">The handover register for integrators</a><a class="btn out" href="/saudi-sovereign-ai-vendor-comparison/">Compare vendor proposals</a></div>'),
              goal, cta])))


def integrators(cta, goal):
    """Move 27 (17 Dec 2026): the handover register an integrator attaches to a bid, printable, with a prefilled deployment request."""
    rows = "".join(f'<tr><td><b>{e(n)}</b></td><td>{e(HANDOVER[n][0])}</td><td>{e(HANDOVER[n][1])}</td><td>{e(HANDOVER[n][2])}</td>'
                   f'<td><a href="/contact/?start={urllib.parse.quote("Integrator handover: " + n)}">Ask about {e(n.lower())}</a></td></tr>' for n, _, _, _ in LAYERS)
    table = ('<section class="wide"><div class="reg" data-after><table><thead><tr><th>Layer</th><th>The integrator delivers</th><th>The institution holds on the last day</th><th>The evidence</th><th></th></tr></thead><tbody>'
             + rows + '</tbody></table><p class="mono">Seven layers, from compute at the base to talent at the top. A layer with no evidence is not handed over.</p></div></section>')
    js = ("<script>(function(){var b=document.getElementById('ho-print');if(b)b.addEventListener('click',function(){try{if(window.gtag)gtag('event','handover_printed',{})}catch(x){}window.print()})})();</script>")
    write("/saudi-sovereign-ai-for-integrators/", "Saudi Sovereign AI Handover for Integrators | Saudi Stack",
          "For systems integrators in the Kingdom: the seven layer handover register to attach to a bid, so a deployment counts as Saudi sovereign AI on the last day.",
          ("", "\n\n".join([
              hero("For integrators", "What you hand over, layer by layer.",
                   "Deployments in the Kingdom are delivered by integrators. This register sets out what the institution must hold on the last day for the deployment to count as Saudi sovereign AI. Attach it to your bid as your handover annex.", cta=False),
              sec("Current state", "Every bid says sovereign. <em>The handover proves it.</em>",
                  "A committee reads what is promised. The institution lives with what is handed over. The register below makes the handover the measure, one layer at a time."),
              table,
              sec("Use it", "Print it as your <em>handover annex.</em>",
                  "Fill in the evidence column with your own deliverables and attach it to the proposal. The institution checks each row on the last day.",
                  extra='<div class="cta" data-after><button class="btn dark" type="button" id="ho-print">Print the handover annex</button><a class="btn out" href="/contact/?start=' + urllib.parse.quote("Integrator handover: all seven layers") + '">Request a deployment</a><a class="btn out" href="/saudi-sovereign-ai-layers/">The layers, one by one</a><a class="btn out" href="/saudi-sovereign-ai-vendor-comparison/">Compare vendor proposals</a><a class="btn out" href="/saudi-sovereign-ai/">Saudi sovereign AI, in full</a></div>' + js, cls="tint"),
              goal, cta])))


FEAT_JS = """<script>(function(){var r=document.getElementById('platform');if(!r)return;var t=r.querySelector('.ftrack'),cs=[].slice.call(t.querySelectorAll('.card')),ch=[].slice.call(r.querySelectorAll('.chips a')),pv=r.querySelector('.prev'),nx=r.querySelector('.next');
function cur(){var x=t.scrollLeft,b=0,d=1e9;cs.forEach(function(c,i){var q=Math.abs(c.offsetLeft-cs[0].offsetLeft-x);if(q<d){d=q;b=i}});return b}
function to(i){i=Math.max(0,Math.min(cs.length-1,i));t.scrollTo({left:cs[i].offsetLeft-cs[0].offsetLeft,behavior:'smooth'})}
function mark(){var i=cur();ch.forEach(function(a,j){a.classList.toggle('on',j===i)});pv.disabled=t.scrollLeft<4;nx.disabled=t.scrollLeft+t.clientWidth>=t.scrollWidth-4}
ch.forEach(function(a,j){a.addEventListener('click',function(e){e.preventDefault();to(j)})});pv.addEventListener('click',function(){to(cur()-1)});nx.addEventListener('click',function(){to(cur()+1)});
t.addEventListener('scroll',function(){requestAnimationFrame(mark)},{passive:true});
var down=false,sx=0,sl=0,moved=false;t.addEventListener('pointerdown',function(e){if(e.pointerType!=='mouse')return;down=true;moved=false;sx=e.clientX;sl=t.scrollLeft});
window.addEventListener('pointermove',function(e){if(!down)return;var dx=e.clientX-sx;if(Math.abs(dx)>4){moved=true;t.classList.add('drag')}t.scrollLeft=sl-dx});
window.addEventListener('pointerup',function(){if(!down)return;down=false;if(moved){t.classList.remove('drag');to(cur())}});
t.addEventListener('click',function(e){if(moved){e.preventDefault();moved=false}},true);
var DWELL=3200,el=0,seen=false,still=matchMedia('(prefers-reduced-motion: reduce)').matches;
function touch(){el=0;paint()}function paint(){var i=cur();ch.forEach(function(a,j){a.style.setProperty('--p',j===i?Math.min(1,el/DWELL):0)})}
['wheel','touchstart','pointerdown','keydown'].forEach(function(ev){r.addEventListener(ev,touch,{passive:true})});
if('IntersectionObserver' in window)new IntersectionObserver(function(es){seen=es[0].isIntersecting},{threshold:.4}).observe(t);else seen=true;
var lt=0;function loop(ts){var dt=lt?Math.min(ts-lt,100):0;lt=ts;if(seen&&!document.hidden&&!down){el+=dt;if(el>=DWELL){el=0;var i=cur();to(i>=cs.length-1?0:i+1)}paint()}requestAnimationFrame(loop)}if(!still)requestAnimationFrame(loop);
mark()})();</script>"""

GLIDE_JS = """<script>(function(){function init(){if(matchMedia('(prefers-reduced-motion: reduce)').matches)return;
var els=[].slice.call(document.querySelectorAll('[data-glide],main>section.sec>.body,main>section.found,main>section.founder>.founder-in,main>section.film:not(.hero)>.inner,main>section.cards,main>.cards'));if(!els.length)return;
var S=els.map(function(e){e.style.willChange='transform,opacity';e.style.transformOrigin='50% 0';
 var tx=[].slice.call(e.querySelectorAll('h2')).map(function(t){var cs=getComputedStyle(t),lh=parseFloat(cs.lineHeight);if(isNaN(lh))lh=parseFloat(cs.fontSize)*1.15;return {el:t,lh:lh}});
 return {el:e,cur:-1,tgt:0,tx:tx}});
function ease(x){return 1-Math.pow(1-x,3)}
function paint(o){var p=o.cur,e=o.el;e.style.transform='translate3d(0,'+((1-p)*170).toFixed(1)+'px,0) scale('+(.95+.05*p).toFixed(4)+')';e.style.opacity=(.18+.82*p).toFixed(3);
 o.tx.forEach(function(t){t.el.style.lineHeight=(t.lh*(1+.3*(1-p))).toFixed(1)+'px'})}
function measure(){var vh=window.innerHeight;S.forEach(function(o){var top=o.el.parentElement.getBoundingClientRect().top;o.tgt=ease(Math.max(0,Math.min(1,(vh-top)/(vh*.9))));if(o.cur<0||document.hidden){o.cur=o.tgt;paint(o)}})}
var run=false;function loop(){var busy=false;S.forEach(function(o){var d=o.tgt-o.cur;if(Math.abs(d)>.0008){o.cur+=d*.11;busy=true;paint(o)}else if(d){o.cur=o.tgt;paint(o)}});if(busy)requestAnimationFrame(loop);else run=false}
function kick(){measure();if(!run&&!document.hidden){run=true;requestAnimationFrame(loop)}}
window.addEventListener('scroll',kick,{passive:true});window.addEventListener('resize',kick);measure()}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init()})();</script>"""


# ------------------------------------------------------------------ the four platforms of Hyper Anthologies (Umar, 17 Dec 2026): the same platforms on every Stack, each described in this Stack's own context
PLAT_SITE = {'stack': 'Saudi Stack', 'label': 'The platform Saudi institutions hold', 'who': 'institution', 'place': 'the Kingdom', 'models': 'open weight models', 'd': {'pragma': 'Run open weight models as governed agents, on hardware held in the Kingdom', 'ontology': 'Write the institution down once, in meaning and rules every model reads', 'engram': "Keep the institution's decisions in the Kingdom, and distill them into weights it owns", 'noesis': 'Inspect the model the institution holds, and watch its concepts for drift'}}
PLAT = [  # (key, name, layer, path, what it is, how it works)
    ("pragma", "Hyper Pragma", "The Agentic Layer", "/hyper-pragma/",
     "Hyper Pragma turns the context of your operation into governed action. Agents run inside your boundary, on weights you hold, and a named person approves every action that matters.",
     ["Dedicated inference for the models you hold, on your own hardware.", "Agents read the ontology before they act, so no agent guesses what a record means.",
      "The model is a component. Swap it when a better one ships and keep the context, the memory and the configuration.",
      "Every workflow is graded against its own instructions after each run, and starts the next run with what it learned."]),
    ("ontology", "Hyper Ontology", "The Foundation Layer", "/hyper-ontology/",
     "Hyper Ontology carries what your operation means and how it moves: every object, field and link with a meaning an agent can read, and only the actions that are legal right now under the rules you set.", []),
    ("engram", "Hyper Engram", "The Memory Layer", "/hyper-engram/",
     "Hyper Engram keeps the decisions and the judgment created through the work, as memory that never leaves your boundary. When there is enough of it, that judgment is distilled into model weights you own.",
     ["Every draft, approval and correction is kept, with who decided and why.", "The memory stays inside your boundary. No training data is exported.",
      "When decisions are dense enough, they are distilled into a model that carries your own expertise.", "The distilled model belongs to you outright."]),
    ("noesis", "Hyper Noesis", "The Interpretability Layer", "/hyper-noesis/",
     "Hyper Noesis makes the intelligence you own inspectable. It opens the model, surfaces the concepts it judges with, and watches them for drift. It is possible only because the weights are yours.",
     ["Open the model Hyper Engram distills, and any open weight model you hold.", "See the concepts the model uses when it judges a case.",
      "Watch those concepts over time and be told when they drift.", "Correct what you find, and carry the intelligence forward."]),
]
PLAT_FIT = {  # how each platform serves each model we deploy; a deployment design, written from the model's own facts
    "pragma": {"amazon-ergo": "Ergo carries the long agentic work. With a context window of 1 million tokens it reads a whole operation's records in one pass, and Hyper Pragma routes each action it drafts to a named approver.",
               "inkling-2-small": "Inkling 2 Small reads text and images, so Hyper Pragma agents can work from drawings, photographs and scanned records as well as tables.",
               "inkling-2-mini": "Inkling 2 Mini runs on one machine, so Hyper Pragma places an agent at the site itself: a depot, a plant or a control room with no link out.",
               "glm-5-3": "GLM 5.3 is built for long engineering tasks, so Hyper Pragma gives it the work that runs for hours: reconciliations, code and plans with many steps.",
               "ternary-bonsai-2-5-27b": "Bonsai fits in 5.93 GB, so Hyper Pragma places an agent at the site itself: a depot, a plant or a control room with no link out."},
    "engram": {"amazon-ergo": "Every draft Ergo writes and every correction a person makes is kept. That record is the teaching material for the model you will own.",
               "inkling-2-small": "Every draft Inkling 2 Small writes and every correction a person makes is kept, pictures included, tied to the object they show.",
               "inkling-2-mini": "The judgment gathered from larger models is distilled into a small model such as Inkling 2 Mini, so a site keeps its expertise on one machine.",
               "glm-5-3": "Every plan GLM 5.3 drafts and every correction a person makes is kept. That record is the teaching material for the model you will own.",
               "ternary-bonsai-2-5-27b": "The judgment gathered from larger models is distilled into a small model such as Bonsai, so a site keeps its expertise on one machine."},
    "noesis": {"amazon-ergo": "Ergo's licence lets you run, fine tune and modify the weights, so Hyper Noesis can inspect the model you run and any model distilled from it.",
               "inkling-2-small": "Inkling 2 Small ships under Apache 2.0 with open weights, so nothing stands between Hyper Noesis and the model.",
               "inkling-2-mini": "Inkling 2 Mini ships under Apache 2.0 and is small enough to study closely, which makes it a good first model to open and understand.",
               "glm-5-3": "GLM 5.3 ships under its maker's own licence, so read it first. Hyper Noesis works on the weights you hold and on any model Hyper Engram distills.",
               "ternary-bonsai-2-5-27b": "Bonsai ships under Apache 2.0 and is small enough to study closely, which makes it a good first model to open and understand."},
}


def plat_block():
    """Home page: the platforms list, after Palantir's: a large name, one line in this Stack's context, a number, a hairline."""
    S = PLAT_SITE
    rows = "".join(f'<li><a href="{path}"><h3><span>Hyper</span> {e(name.split(" ", 1)[1])}</h3><p>{e(S["d"][key])}</p><i class="mono" aria-hidden="true">/0.{i}</i></a></li>'
                   for i, (key, name, _l, path, _w, _h) in enumerate(PLAT, 1))
    return (f'<section class="plat" id="platforms"><div class="plat-in" data-glide><p class="mono plat-k">Hyper Anthologies · {e(S["label"])}</p>'
            f'<ul role="list">{rows}</ul></div></section>')


PP_SITE = {'op': 'Fleet maintenance window', 'objs': ['trainset', 'work order', 'depot bay', 'spare part'], 'approver': 'depot maintenance officer', 'placecap': 'The Kingdom', 'mission': 'Helping Saudi Sovereign AI win, in the Kingdom and around the world.', 'sov': '/saudi-sovereign-ai/', 'sovl': 'Saudi sovereign AI, in full', 'st': {'pragma': ('Agents on models the Kingdom holds.', "Governed by the institution's rules, approved by its officers, better after every run."), 'engram': ("The institution's judgment, kept in the Kingdom.", 'Every decision becomes memory, and memory becomes weights the institution owns.'), 'noesis': ('A model you hold is a model you can read.', 'Open the weights held in the Kingdom and see what the model judges with.')}}  # 17 Dec 2026 (Umar): richer product pages in the codeatoms.ai language, in this Stack's own context


def _pp_win(title, side, rows):
    """A drawn product window: an illustration of the design, built from rows (kind, a, b)."""
    out = []
    for r in rows:
        kind, a, b = (list(r) + ["", ""])[:3]
        if kind == "h":
            out.append(f'<p class="w-h">{e(a)}</p>')
        elif kind == "msg":
            out.append(f'<p class="w-msg">{e(a)}</p>')
        elif kind == "say":
            out.append(f'<p class="w-say">{e(a)}</p>')
        elif kind == "ok":
            out.append(f'<p class="w-ok"><i></i>{e(a)}<span>{e(b)}</span></p>')
        elif kind == "card":
            out.append(f'<div class="w-card"><b>{e(a)}</b><span>{e(b)}</span></div>')
        elif kind == "rule":
            out.append(f'<p class="w-rule">{e(a)}</p>')
        elif kind == "kv":
            out.append(f'<p class="w-kv"><span>{e(a)}</span><b>{e(b)}</b></p>')
        elif kind == "bar":
            out.append(f'<div class="w-bar"><span>{e(a)}</span><u><i style="width:{int(b)}%"></i></u></div>')
        elif kind == "spark":
            out.append('<svg class="w-spark" viewBox="0 0 300 70" preserveAspectRatio="none" aria-hidden="true"><polyline fill="none" stroke="currentColor" stroke-width="2" points="0,40 30,38 60,41 90,37 120,39 150,36 180,38 210,30 240,22 270,16 300,12"/></svg>')
    sd = "".join(f'<li class="{"on" if i == 0 else ""}">{e(x)}</li>' for i, x in enumerate(side))
    return (f'<div class="pp-win" aria-hidden="true"><div class="w-bar-top"><i></i><i></i><i></i><span class="mono">{e(title)}</span></div>'
            f'<div class="w-body"><ul class="w-side">{sd}</ul><div class="w-main">{"".join(out)}</div></div></div>')


def _pp_steps(items):
    return '<ol class="pp-steps">' + "".join(f'<li><b>{"ABCD"[i]}</b><p>{e(t)}</p></li>' for i, t in enumerate(items)) + "</ol>"


def platform_pages(cta, goal):
    """Hyper Pragma, Hyper Engram and Hyper Noesis: a dark hero with the wordmark, a two tone statement, a product window with lettered steps,
    the model stack, four numbered features, this Stack's mission, and the four platforms. Hyper Ontology keeps its own page."""
    S, P = PLAT_SITE, PP_SITE
    fr = next((m for m in DEPLOY if m["tier"] == "Frontier"), DEPLOY[0]); lo = next((m for m in DEPLOY if m["tier"] == "Local"), DEPLOY[-1])
    F, L, op, objs, appr, who, place = fr["name"], lo["name"], P["op"], P["objs"], P["approver"], S["who"], S["place"]
    D = {
     "pragma": dict(short="Pragma", how_h="Agents that run the operation, and learn from every run.",
        how_l=f"Hyper Pragma puts {F} to work as agents that read your ontology, take governed actions and get better after every run.",
        win=("Pragma", ["New chat", "Chats", "Projects", "Tasks"], [("msg", f"Run the {op.lower()} check and draft what is needed."), ("say", "I will read the ontology first, then pull the open records."),
             ("ok", "search the ontology", f"{objs[0]}, {objs[1]}"), ("ok", f"read {objs[2]} records", "inside your boundary"), ("card", "Draft ready for approval", f"Routed to the {appr}"), ("kv", "Model", f"{F} · on your hardware")]),
        steps=["Before it acts, the agent reads the ontology: what each object means, and which actions it may take.", "It checks what already exists, so it never does the same work twice.",
               f"It drafts through the ontology's own actions, cites the records, and leaves the decision to the {appr}."],
        feats=[("Built on your ontology", ["An agent never guesses what a record means. It reads the ontology first: every object, every link and the actions your operation allows.", "The rules travel with the agent. Every agent carries the same rules, enforced on every run."],
                ("Ontology", ["Objects", "Rules"], [("h", f"{op} ontology")] + [("card", o, "An object every agent reads before it acts") for o in objs[:3]] + [("rule", "Never close a record. Only propose it."), ("rule", "Never act twice on one case. Check first.")])),
               ("The right model for each job", [f"{F} takes the long reasoning in the data centre. {L} runs on one machine at the site.", "Hyper Pragma routes each job to the model that fits it. Swap a model and the context, the memory and the rules stay."],
                ("Routing", ["Models", "Routes"], [("h", "Which model does what"), ("kv", "Long reasoning", F), ("kv", "At the site, no link out", L), ("kv", "Approval", appr.capitalize()), ("rule", "Swap the model. Keep the context.")])),
               ("A fleet on a schedule", ["Each agent has one job: watch, triage, gather evidence, maintain, audit.", "They run on their own schedule, inside your walls, and every agent carries the same hard rules."],
                ("Scheduled", ["Tasks", "Runs"], [("h", "Scheduled tasks"), ("kv", "intake", "every 30 minutes"), ("kv", "triage", "twice an hour"), ("kv", "evidence", "hourly"), ("kv", "maintainer", "hourly"), ("kv", "audit", "weekly")])),
               ("Better after every run", ["After each run a judge grades the work against the workflow's own instructions, with a reason.", "The workflow writes a lesson from the grade and starts its next run with its best lessons. A person can stop any lesson."],
                ("Memory", ["Runs", "Lessons"], [("h", "Self improving memory"), ("kv", "Latest run", "Strong"), ("bar", "Score", 92), ("rule", "Lesson: end every run with one line of counts."), ("rule", "Lesson: look for an existing record before creating one.")]))]),
     "engram": dict(short="Engram", how_h="Every decision kept. Then turned into a model you own.",
        how_l="Hyper Engram records what your people and agents decide, keeps it inside your boundary, and distills it into weights that belong to you.",
        win=("Engram", ["Decisions", "Corrections", "Lessons", "Distillation"], [("h", "Decision record"), ("card", f"{op}: draft approved", f"{appr.capitalize()} · reason recorded"), ("card", f"{op}: draft changed", "The correction is kept as a lesson"),
             ("kv", "Kept inside", P["placecap"]), ("bar", "Decisions toward distillation", 64), ("kv", "Teacher", F), ("kv", "Distilled into", L)]),
        steps=["Every draft, approval, change and rejection is kept, with who decided and why.", "The record never leaves your boundary, and no training data is exported.",
               "When there are enough decisions, they are distilled into a model that carries your own expertise."],
        feats=[("Every decision, on the record", ["Agents draft and people decide. Both sides of that exchange are kept.", f"A correction by the {appr} is worth more than a thousand documents, so it is never lost."],
                ("Decisions", ["All", "Changed"], [("h", "This week"), ("card", "Approved as drafted", "Kept with the approver's name"), ("card", "Changed before approval", "Kept with the reason"), ("card", "Rejected", "Kept, and never drafted that way again")])),
               ("Inside your boundary", ["Memory builds up in your own environment, on storage you hold.", f"Nothing learned from your operation leaves {place}."],
                ("Boundary", ["Store", "Access"], [("h", "Where the memory lives"), ("kv", "Memory store", "Your own servers"), ("kv", "Country", P["placecap"]), ("kv", "Exported training data", "None"), ("kv", "Held by", f"The {who}")])),
               ("From a frontier model to one you own", [f"{F} does the work first, and every correction is kept.", f"That judgment is distilled into a small model such as {L}, which runs on one machine."],
                ("Distillation", ["Teacher", "Student"], [("h", "Distillation"), ("kv", "Teacher", F), ("bar", "Decision density", 64), ("kv", "Student", L), ("rule", "The student belongs to you.")])),
               ("Yours outright", ["The decision archive and the distilled model are yours.", "They stay when a contract ends, and they move with you to the next model."],
                ("Holdings", ["Assets"], [("h", "What you hold"), ("ok", "The decision archive", ""), ("ok", "The lessons", ""), ("ok", "The distilled weights", ""), ("ok", "The right to inspect them", "")]))]),
     "noesis": dict(short="Noesis", how_h="Open the model. See what it judges with.",
        how_l="Hyper Noesis opens the weights you hold, surfaces the concepts the model uses, and watches them for drift.",
        win=("Noesis", ["Models", "Concepts", "Drift", "Corrections"], [("h", "Concepts in use"), ("bar", f"{objs[0]} overdue", 82), ("bar", f"{objs[3]} missing", 67), ("bar", "approval outstanding", 41),
             ("kv", "Model", f"{L} · weights you hold"), ("card", "Drift watch", "No concept moved this week")]),
        steps=["It opens a model you hold: the one Hyper Engram distilled, or an open weight model you run.", "It surfaces the concepts the model uses when it judges a case.",
               "It watches those concepts over time and tells you when one drifts."],
        feats=[("Only possible on weights you hold", ["A model behind someone else's service cannot be opened.", f"{L} ships with open weights, so the model can be read as well as run."],
                ("Models", ["Held", "Inspect"], [("h", "Models you can open"), ("kv", L, "Open weights, held by you"), ("kv", F, "Open weights, held by you"), ("kv", "Your distilled model", "Yours outright"), ("rule", "A model you hold is a model you can study.")])),
               ("Concepts, in plain words", ["Each concept is named in the words of your own operation.", "Your engineers see which concepts fired on a case, and how strongly."],
                ("Concepts", ["Case", "All"], [("h", "On this case"), ("bar", f"{objs[0]} overdue", 82), ("bar", f"{objs[1]} worn", 58), ("bar", f"{objs[3]} missing", 67), ("bar", "approval outstanding", 41)])),
               ("Drift, caught early", ["A concept that shifts is a model that is changing its mind.", "Hyper Noesis flags the shift before it reaches a decision."],
                ("Drift", ["Watch", "Alerts"], [("h", f"{objs[0]} overdue · twelve weeks"), ("spark", "", ""), ("kv", "Status", "Rising, flagged"), ("kv", "Sent to", appr.capitalize())])),
               ("Correct it and carry it forward", ["What you find goes back to Hyper Engram as a correction.", "The next distilled model carries the fix."],
                ("Corrections", ["Open", "Closed"], [("h", "Corrections"), ("ok", "Concept reviewed", ""), ("ok", "Correction recorded in Hyper Engram", ""), ("ok", "Carried into the next model", "")]))]),
    }
    for key, name, layer, path, what, how in PLAT:
        if key == "ontology":
            continue
        d = D[key]; a, b = P["st"][key]; start = urllib.parse.quote(name + ": ")
        idx = "".join(f'<li><a href="#{h}">{e(t)}</a></li>' for h, t in [("how", "How it works"), ("models", "The model stack"), ("f1", d["feats"][0][0]), ("mission", "The mission")])
        heroh = (f'<section class="pp-hero"><div class="pp-stage">{_pp_win(*d["win"])}</div><div class="pp-foot"><div><p class="mono">{e(S["stack"])} · Hyper Anthologies · {e(layer)}</p>'
                 f'<h1 class="pp-wm"><span>Hyper</span> {e(d["short"])}.</h1><p class="pp-d">{e(S["d"][key])}.</p></div><ul class="pp-idx mono">{idx}<li><a href="/contact/?start={start}">Request a deployment →</a></li></ul></div></section>')
        state = (f'<section class="pp-state"><div class="pp-top mono"><span>Hyper <i>{{</i> {e(d["short"])} <i>}}</i></span><a href="/contact/?start={start}">Request a deployment</a></div>'
                 f'<h2 data-glide><span>{e(a)}</span> <span class="m">{e(b)}</span></h2><p class="mono pp-sf">{e(what)}</p></section>')
        howh = (f'<section class="pp-blk" id="how"><div class="pp-in" data-glide><p class="pp-eye">How it works</p><div class="pp-two"><h2>{e(d["how_h"])}</h2><p class="pp-lede">{e(d["how_l"])}</p></div>'
                f'<div class="pp-demo">{_pp_win(*d["win"])}{_pp_steps(d["steps"])}</div><p class="mono pp-cap">Illustrative screen. Operation shown: {e(op.lower())}.</p></div></section>')
        rows = "".join(f'<li><div><p class="mono">{e(m["tier"])} model</p><h3><a href="/deploy/{m["slug"]}/">{e(m["name"])}</a></h3><p class="pp-hw">{e(m["hw_short"])}</p></div><p>{e(PLAT_FIT[key][m["slug"]])}</p></li>'
                       for m in DEPLOY if m["slug"] in PLAT_FIT[key])
        models = (f'<section class="pp-blk pp-models" id="models"><div class="pp-in" data-glide><p class="pp-eye">The model stack</p><div class="pp-two"><h2>How {e(S["models"])} fit {e(name)}.</h2>'
                  f'<p class="pp-lede">Each model we deploy is served differently, because each one is different. This is the deployment design for the models on {e(S["stack"])} today.</p></div><ul class="pp-mrows">{rows}</ul>'
                  '<p class="mono pp-cap"><a href="/deploy/">Every model we deploy</a></p></div></section>')
        feats = "".join(f'<section class="pp-blk pp-f{" alt" if i % 2 == 0 else ""}" id="f{i}"><div class="pp-in" data-glide><div class="pp-fgrid"><div><p class="mono pp-num">/0.{i}</p><h3>{e(t)}</h3>{_pp_steps(st)}</div>{_pp_win(*w)}</div></div></section>'
                        for i, (t, st, w) in enumerate(d["feats"], 1))
        mission = (f'<section class="pp-mission" id="mission"><div class="pp-in" data-glide><p class="mono">The mission</p><h2>{e(P["mission"])}</h2>'
                   f'<p>{e(name)} is one of the four platforms {e(S["stack"])} deploys toward it, on hardware the {e(who)} holds in {e(place)}.</p>'
                   f'<div class="cta"><a class="btn white" href="/contact/?start={start}">Request a deployment</a><a class="btn line" href="{P["sov"]}">{e(P["sovl"])}</a></div></div></section>')
        title, desc = TITLES[path] if path in TITLES else ("", "")
        write(path, {"pragma": f'Hyper Pragma: Governed AI Agents on Open Weights | {S["stack"]}', "engram": f'Hyper Engram: The AI Memory You Own | {S["stack"]}',
                     "noesis": f'Hyper Noesis: Inspect the AI Model You Hold | {S["stack"]}'}[key],
              S["d"][key] + f'. {name}: {layer.lower()} of Hyper Anthologies.',
              ("", "\n\n".join([heroh, state, howh, models, feats, mission, plat_block(), goal, cta]) + GLIDE_JS), cls="sub pp")


# ------------------------------------------------------------------ goal two (Umar, 17 Dec 2026): the deployment platform. One dict per model; every fact read on the maker's page and linked.
DEPLOY_DAY = "17 December 2026"
DEPLOY_SITE = {'stack': 'Saudi Stack', 'who': 'institution', 'place': 'the Kingdom', 'approver': 'officer of the institution', 'hub_title': 'Deploy Open Weight Models in Saudi Arabia | Saudi Stack', 'hub_desc': 'Saudi Stack deploys open weight models on hardware a Saudi institution holds in the Kingdom: the model, where it runs, the stack above it and its cost.', 'h1': 'We deploy open weight models inside the Kingdom.', 'lead': 'Saudi Stack deploys frontier and local open weight models on hardware a Saudi institution holds in the Kingdom, with the ontology, the agents, the memory and the inspection above them. The origin of every model is stated.', 'rule': 'American models come first, and others are listed where they fit. Each page states where the model and its base model come from, so the institution chooses with the facts in front of it.', 'page_tail': 'in Saudi Arabia', 'req': 'Request this deployment'}
DEPLOY = [
    {'slug': 'amazon-ergo', 'name': 'Amazon Ergo', 'maker': 'Amazon Frontier Model Research', 'origin': 'United States', 'tier': 'Frontier', 'released': '1 December 2026', 'what': 'Amazon Ergo is a frontier open weight model for software engineering and agentic work, released by Amazon Frontier Model Research on 1 December 2026.', 'size': '1.1 trillion parameters in total, 55 billion active for each token, and a context window of 1 million tokens.', 'licence': "Amazon Ergo Open Weights License. It is free of charge to run, fine tune, modify, redistribute and build into commercial products, under the maker's acceptable use policy.", 'hardware': 'The MXFP4 checkpoint is a 626 GB download, so Ergo runs on a server node with several data centre GPUs. The maker supports SGLang and vLLM on your own hardware, and points to the BF16 checkpoint, a 2.22 TB download, for fine tuning with Hugging Face Transformers.', 'read': '22 December 2026', 'hw_short': 'A server node with several data centre GPUs', 'src': 'https://huggingface.co/Amazon-FMR/Ergo', 'src_label': "Amazon's model card", 'cost': [("The weights are free of charge under the maker's licence.", 'https://huggingface.co/Amazon-FMR/Ergo', 'The licence'), ("The maker's own hosted price is $1 for a million input tokens and $3 for a million output tokens. On your own hardware you pay for servers and power in place of tokens.", 'https://www.aboutamazon.com/amazon-ergo', "Amazon's announcement")], 'local': 'Ergo is a data centre model. For a laptop, a desktop or a small site server, a small model from the local track runs beside it on the same ontology.', 'kindi': ''},
    {'slug': 'glm-5-3', 'name': 'GLM 5.3', 'maker': 'Z.AI', 'origin': 'China', 'tier': 'Frontier', 'released': '2026', 'what': 'GLM 5.3 is the flagship open weight model from Z.AI, a lab in China, built for complex software engineering and long agentic tasks.', 'size': '753 billion parameters in total, about 40 billion active for each token, and a context window of 1 million tokens.', 'licence': "A custom licence published in the maker's repository. Read it in the repository you download.", 'hardware': 'A model of this size runs on a server node with several data centre GPUs. The maker lists SGLang, vLLM, TokenSpeed, Transformers, KTransformers and Unsloth for serving it on your own hardware, and vLLM Ascend, xLLM and SGLang on Ascend NPUs. Its thinking budget is set per request at low, high or max.', 'read': '20 December 2026', 'hw_short': 'A server node with several data centre GPUs', 'src': 'https://huggingface.co/zai-org/GLM-5.3', 'src_label': "The maker's model card", 'cost': [("The weights are free to download under the maker's licence.", 'https://huggingface.co/zai-org/GLM-5.3', 'The weights')], 'local': 'GLM 5.3 is a data centre model. For a laptop, a desktop or a small site server, a small model from the local track runs beside it on the same ontology.', 'kindi': ''},
    {'slug': 'ternary-bonsai-2-5-27b', 'name': 'Ternary Bonsai 2.5 27B', 'maker': 'PrismML', 'origin': 'United States, from a base model made in China', 'tier': 'Local', 'released': '24 November 2026', 'what': 'Ternary Bonsai 2.5 27B is a small open weight model from PrismML, a United States company, released on 24 November 2026 and built for agents on everyday hardware. It is derived from the Qwen3.8 27B base model, which comes from China.', 'size': '27.36 billion parameters stored as ternary weights in 5.93 GB, with a context window of 262,144 tokens. It takes text and images and writes text.', 'licence': 'Apache 2.0.', 'hardware': 'The maker says it runs on NVIDIA and Intel GPUs through llama.cpp and on Apple devices through MLX. A laptop or a single GPU is enough.', 'read': '24 December 2026', 'hw_short': 'A laptop or a single GPU', 'src': 'https://docs.prismml.com/models/bonsai-2-5-27b', 'src_label': "The maker's documentation", 'cost': [('The weights are free of charge under Apache 2.0.', 'https://huggingface.co/prism-ml/Ternary-Bonsai-2.5-27B-GGUF', 'The weights')], 'local': 'Bonsai is the local track: a laptop or one GPU, no cloud, no network path out.', 'kindi': 'Kindi runs the Bonsai family on graphics cards from a 1 GB Quadro K420 to current RTX cards, its documentation says.'},
]
KINDI = ("Kindi is an inference engine by Amir Husain for running open models on low cost graphics cards and on the CPU, with no data sent to the cloud. "
         "Its own page says it is free for personal and non commercial use under AGPL 3.0, and that a company needs a commercial licence, from $50 a year for each system.")
KINDI_URL = "https://amirhusain.com/software/kindi/"


# move 58 (23 Dec 2026): join the deploy pages to the edge devices on arabamerican.ai (Riyadh). The devices run their own models on the device;
# the model on each page works on their events. Revert: git revert the commit that adds this.
AAI = "https://arabamerican.ai"
EDGE_LEAD = {
    "_": "Cameras, relays and wearables at the site run their own models on the device and send events, not footage. {n} works on those events inside your perimeter, beside the ontology that holds the site.",
    "ternary-bonsai-2-5-27b": "Cameras, relays and wearables at the site run their own models on the device and send events, not footage. {n} is small enough to work on those events on one machine at the site itself, with no network path out.",
}
EDGE_LINKS = ('<div class="faq" data-after><p>Edge devices built for this, with their own pages: '
              f'<a href="{AAI}/hardware/site-camera/">Site Camera</a> for yards, gates and sites, '
              f'<a href="{AAI}/hardware/fleet-vision-unit/">Fleet Vision Unit</a> for the cab and the road, '
              f'<a href="{AAI}/hardware/solar-relay/">Solar Relay</a> for sites with no network, '
              f'and <a href="{AAI}/saudi-arabia/">every device for the Kingdom</a> from Arab American Instruments in Riyadh.</p></div>')


def deploy_pages(cta, goal):
    """Goal two: /deploy/ hub, one page per model in a fixed format, and the release record."""
    S = DEPLOY_SITE
    who, place = S["who"], S["place"]
    envs = ('<div class="faq" data-after><h3>On premises</h3><p>In your own server room, on servers you own.</p>'
            '<h3>Air gapped</h3><p>No network path out. Updates are carried in and checked by you.</p>'
            f'<h3>In country data centre</h3><p>A hall in {e(place)}, under a contract in your own name.</p></div>')

    def layers(n):
        return ('<div class="faq" data-after>'
                f'<h3>Hyper Ontology for {e(n)}</h3><p>Before {e(n)} reads a single record, Hyper Ontology gives it the meaning of your operation: every object, field and link, and the actions that are legal right now under the rules you set.</p>'
                f'<h3>Hyper Pragma on {e(n)}</h3><p>Hyper Pragma runs {e(n)} as the reasoning model behind governed agents, inside your boundary, on weights you hold. The model is a component: when a better one ships it goes in underneath, and your context, memory and configuration stay.</p>'
                f'<h3>Hyper Engram with {e(n)}</h3><p>Hyper Engram keeps every decision and correction made while {e(n)} works, as memory that stays inside your boundary. When there is enough of it, that judgment is distilled into weights you own.</p>'
                f'<h3>Hyper Noesis and {e(n)}</h3><p>Because you hold the weights, Hyper Noesis can open them. It surfaces the concepts the model judges with and watches them for drift.</p></div>'
                '<div class="cta" data-after><a class="btn out" href="/hyper-ontology/">Hyper Ontology</a><a class="btn out" href="/hyper-pragma/">Hyper Pragma</a><a class="btn out" href="/hyper-engram/">Hyper Engram</a><a class="btn out" href="/hyper-noesis/">Hyper Noesis</a><a class="btn out" href="/stack/">The whole stack</a></div>')

    def steps(n):
        rows = [("Weeks 1 to 2", "Simulate", "We model one operation in Hyper Praxis and agree the measure with you before anything is installed."),
                ("Weeks 2 to 4", "Install", f"We load {n} on hardware you hold and prove that no call leaves your boundary."),
                ("Weeks 3 to 6", "Write the ontology", "Our engineers sit with yours and write the operation down in Hyper Ontology."),
                ("Weeks 6 to 12", "Run the agents", f"Hyper Pragma agents draft on {n}. A named {S['approver']} approves every action that matters."),
                ("Day 90", "Measure and hand over", "The operation is measured against its own baseline, and you hold everything that was built.")]
        return '<ol class="steps" data-after>' + "".join(f'<li><p class="mono">{e(w)}</p><h3>{e(t)}</h3><p>{e(d)}</p></li>' for w, t, d in rows) + "</ol>"

    for m in DEPLOY:
        n = m["name"]
        start = urllib.parse.quote("Deploy: " + n)
        facts = ('<div class="faq" data-after>'
                 f'<h3>Maker and origin</h3><p>{e(m["maker"])}. Origin: {e(m["origin"])}.</p>'
                 f'<h3>Size</h3><p>{e(m["size"])}</p>'
                 f'<h3>Licence</h3><p>{e(m["licence"])}</p>'
                 f'<p class="mono">Read on {m.get("read", DEPLOY_DAY)}: <a href="{e(m["src"])}">{e(m["src_label"])}</a></p></div>')
        cost = ('<div class="faq" data-after>' + "".join(f'<p>{e(t)} <a href="{e(u)}">{e(l)}</a></p>' for t, u, l in m["cost"])
                + '<p>Servers are quoted by your hardware vendor against the hardware above. Our fee is quoted for each deployment, for one operation at a time.</p></div>')
        local = f'<div class="faq" data-after><p>{e(m["local"])}</p>' + (f'<h3>Kindi</h3><p>{e(m["kindi"])} {e(KINDI)} <a href="{KINDI_URL}">Kindi</a></p>' if m["kindi"] else "") + "</div>"
        holds = ('<div class="faq" data-after>' + "".join(f"<p>{e(x)}.</p>" for x in [
            f"The weights of {n}, on your own hardware", "The ontology of the operation, as code in your own repository",
            "The agents, their rules and the record of every action", "The memory, and any weights distilled from it",
            "The means to inspect and correct what the model has learned"]) + "</div>"
            f'<div class="cta" data-after><a class="btn dark" href="/contact/?start={start}" onclick="try{{if(window.gtag)gtag(\'event\',\'deploy_request\',{{model:\'{m["slug"]}\'}})}}catch(x){{}}">{e(S["req"])}</a><a class="btn out" href="/deploy/">Every model we deploy</a></div>')
        write(f'/deploy/{m["slug"]}/', f'Deploy {n} {S["page_tail"]} | {S["stack"]}',
              f'How {S["stack"]} deploys {n} on hardware you hold in {place}: the hardware, the environments, the stack above it, the steps and the cost.'[:158],
              ("", "\n\n".join([
                  hero(f'Deploy · {m["tier"]} model', f"{n}, deployed inside your walls.", m["what"], cta=False),
                  sec("The model", f"What {e(n)} is, <em>from its maker.</em>", "Every fact below is read from the maker's own page and linked.", extra=facts),
                  sec("Hardware", "What it <em>runs on.</em>", e(m["hardware"]), cls="tint"),
                  sec("Environments", "Where we <em>deploy it.</em>", f"Three environments, all of them yours. The {e(who)} chooses, and the weights never leave it.", extra=envs),
                  sec("The deployment design", f"The stack above <em>{e(n)}.</em>", f"A model alone runs nothing. This is how the four layers of Hyper Anthologies sit on {e(n)} inside your {e(who)}.", extra=layers(n), cls="tint"),
                  sec("Steps and timeline", "Ninety days, <em>one operation.</em>", "We deploy as a managed engagement. Our engineers work inside your environment with yours.", extra=steps(n)),
                  sec("Indicative cost", "What you pay for, <em>in public figures.</em>", "Open weights change the bill: you pay for hardware, power and the work, with no token meter on your own servers.", extra=cost, cls="tint"),
                  sec("At the edge", "Events from the site, <em>decisions in the hall.</em>", EDGE_LEAD.get(m["slug"], EDGE_LEAD["_"]).format(n=e(n)), extra=EDGE_LINKS),
                  sec("Run it locally", "The same stack, <em>on one machine.</em>", "Local AI runs with no cloud and no network path out.", extra=local),
                  sec("What you hold", "On the last day, <em>it is all yours.</em>", f"Nothing built from your operation belongs to a vendor.", extra=holds, cls="tint"),
                  goal, cta])), active="deploy")

    rows = "".join(f'<tr><td><b><a href="/deploy/{m["slug"]}/">{e(m["name"])}</a></b></td><td>{e(m["maker"])}</td><td>{e(m["origin"])}</td><td>{e(m["tier"])}</td><td>{e(m["hw_short"])}</td><td class="mono">{e(m["released"])}</td></tr>' for m in DEPLOY)
    table = ('<section class="wide"><div class="reg" data-after><table><thead><tr><th>Model</th><th>Maker</th><th>Origin</th><th>Track</th><th>Runs on</th><th>Released</th></tr></thead><tbody>'
             + rows + f'</tbody></table><p class="mono">{e(S["rule"])} Facts read on {DEPLOY_DAY}. <a href="/deploy/releases/">The release record</a></p></div></section>')
    stack4 = ('<div class="faq" data-after><h3>Hyper Ontology</h3><p>The foundation: what your operation means and which actions are legal right now.</p>'
              '<h3>Hyper Pragma</h3><p>The agents: governed action on weights you hold, with the model as a component you can swap.</p>'
              '<h3>Hyper Engram</h3><p>The memory: decisions kept inside your boundary and distilled into weights you own.</p>'
              '<h3>Hyper Noesis</h3><p>The inspection: the concepts your model judges with, opened and watched for drift.</p>'
              '<h3>Hyper Praxis</h3><p>The simulation: the operation is modelled and measured before anything is installed.</p></div>'
              '<div class="cta" data-after><a class="btn out" href="/hyper-ontology/">Hyper Ontology</a><a class="btn out" href="/hyper-pragma/">Hyper Pragma</a><a class="btn out" href="/hyper-engram/">Hyper Engram</a><a class="btn out" href="/hyper-noesis/">Hyper Noesis</a><a class="btn out" href="/stack/">The whole stack</a></div>')
    localsec = f'<div class="faq" data-after><h3>Small models</h3><p>The local track above runs on a laptop, a desktop or one GPU.</p><h3>Kindi</h3><p>{e(KINDI)} <a href="{KINDI_URL}">Kindi</a></p></div>'
    items = ld({"@context": "https://schema.org", "@type": "ItemList", "name": f"Open weight models deployed by {S['stack']}",
                "itemListElement": [{"@type": "ListItem", "position": i, "name": m["name"], "url": f'{ORIGIN}/deploy/{m["slug"]}/'} for i, m in enumerate(DEPLOY, 1)]})
    write("/deploy/", S["hub_title"], S["hub_desc"],
          ("", "\n\n".join([
              hero("Deploy", S["h1"], S["lead"], cta=False),
              sec("Models we deploy", "Pick the model. <em>We deploy it where you are.</em>", "Each model has its own page: the hardware, the environments, the stack above it, the steps and the cost."),
              table,
              sec("The stack above the model", "Swap the model. <em>Keep the context.</em>", "Hyper Anthologies is a sovereign stack. The model is the part that changes; the meaning, the memory and the record stay with you.", extra=stack4, cls="tint"),
              sec("Where it runs", "Three environments, <em>all of them yours.</em>", "", extra=envs),
              sec("Local AI", "Frontier models in the hall. <em>Small models on one machine.</em>", "Not every decision needs a data centre. A small open weight model on local hardware reads the same ontology.", extra=localsec, cls="tint"),
              sec("How we work", "A managed deployment, <em>inside your environment.</em>", "Our engineers work beside yours for ninety days on one operation. At the end you hold the weights, the ontology, the agents, the memory and the means to inspect them.",
                  extra='<div class="cta" data-after><a class="btn dark" href="/contact/?start=' + urllib.parse.quote("Deploy: help us choose a model") + '">Request a deployment</a><a class="btn out" href="/deploy/releases/">The release record</a><a class="btn out" href="/saudi-sovereign-ai-compute-sizing/">Size the compute</a></div>'),
              goal, cta])), active="deploy", head=items)

    rrows = "".join(f'<tr><td class="mono">{m.get("added", DEPLOY_DAY)}</td><td><b><a href="/deploy/{m["slug"]}/">{e(m["name"])}</a></b></td><td>{e(m["maker"])}</td><td class="mono">{e(m["released"])}</td><td><a href="{e(m["src"])}">{e(m["src_label"])}</a></td></tr>' for m in DEPLOY)
    write("/deploy/releases/", f'Model Release Record | {S["stack"]}',
          f'The dated record of open weight models {S["stack"]} deploys: when each was added, who makes it, when it was released and where its facts were read.'[:158],
          ("", "\n\n".join([
              hero("Deploy · Release record", "Every model, dated.", f"When a new open weight model ships, {S['stack']} reads the maker's page, works out how to deploy it, and adds it here.", cta=False),
              '<section class="wide"><div class="reg" data-after><table><thead><tr><th>Added</th><th>Model</th><th>Maker</th><th>Maker\'s release</th><th>Source</th></tr></thead><tbody>'
              + rrows + '</tbody></table><p class="mono">A model is added once its maker has published the weights and a model card.</p></div></section>',
              sec("Deploy one", "Each model has <em>a deployment page.</em>", "", extra='<div class="cta" data-after><a class="btn dark" href="/deploy/">Every model we deploy</a></div>', cls="tint"),
              goal, cta])), active="deploy")


def nice_date(iso):
    y, m, d = (int(x) for x in iso.split("-"))
    return f"{d} {MONTHS[m - 1]} {y}"


def inline(t):
    t = e(t)
    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', t)
    return re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)


def md(text):
    """A small Markdown reader for posts: headings, quoted lines, lists and paragraphs of one or two lines."""
    out = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = [l.rstrip() for l in block.splitlines() if l.strip()]
        if not lines:
            continue
        if lines[0].startswith("## "):
            out.append(f"<h2>{inline(lines[0][3:])}</h2>")
        elif all(l.startswith("> ") for l in lines):
            out.append("<blockquote><p>" + "<br>".join(inline(l[2:]) for l in lines) + "</p></blockquote>")
        elif all(l.startswith("- ") for l in lines):
            out.append("<ul>" + "".join(f"<li>{inline(l[2:])}</li>" for l in lines) + "</ul>")
        else:
            out.append("<p>" + "<br>".join(inline(l) for l in lines) + "</p>")
    return "\n".join(out)


def posts():
    """Posts are data: src/posts/<slug>.md, front matter of key: value lines, then a Markdown body. Newest first."""
    d = os.path.join(HERE, "src", "posts")
    out = []
    for name in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if not name.endswith(".md"):
            continue
        raw = open(os.path.join(d, name)).read()
        _, fm, body = raw.split("---\n", 2)
        meta = dict(l.split(": ", 1) for l in fm.strip().splitlines() if ": " in l)
        meta["slug"], meta["body"], meta["file"] = name[:-3], body.strip(), os.path.join("src", "posts", name)
        out.append(meta)
    return sorted(out, key=lambda m: m["date"], reverse=True)


def post_cards(items):
    return '<section class="wide"><div class="posts">' + "".join(
        f'<a href="/blog/{m["slug"]}/" data-rise><img src="{e(m["cover_photo"])}" alt="{e(m["cover_alt"])}" loading="lazy" width="1600" height="900">'
        f'<span class="mono">{e(nice_date(m["date"]))} · {e(m["institution"])}</span><h3>{e(m["title"])}</h3>'
        f'<p>{e(m["description"])}</p><i>→</i></a>' for m in items) + "</div></section>"


def blog(cta):
    ps = posts()
    if not ps:  # no blog pages until the first post exists
        return ps
    for m in ps:
        url = f'{ORIGIN}/blog/{m["slug"]}/'
        img = ORIGIN + m["cover_photo"]
        ld = {"@context": "https://schema.org", "@type": "Article", "headline": m["title"], "description": m["description"],
              "datePublished": m["date"], "dateModified": m["date"], "image": [img], "mainEntityOfPage": url,
              "author": {"@type": "Person", "name": "Muhammad Umar"},
              "publisher": {"@type": "Organization", "name": "Saudi Stack", "url": ORIGIN,
                            "logo": {"@type": "ImageObject", "url": ORIGIN + "/brand/logo.png"}}}
        head = (f'<meta property="og:type" content="article">\n<meta property="og:title" content="{e(m["title"])}">\n'
                f'<meta property="og:description" content="{e(m["description"])}">\n<meta property="og:url" content="{url}">\n'
                f'<meta property="og:image" content="{img}">\n<meta name="twitter:card" content="summary_large_image">\n'
                f'<meta name="author" content="Muhammad Umar">\n'
                f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n')
        head += globals()["ld"]({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Saudi Stack", "item": ORIGIN + "/"},
            {"@type": "ListItem", "position": 2, "name": "Blog", "item": ORIGIN + "/blog/"},
            {"@type": "ListItem", "position": 3, "name": m["title"], "item": url}]})
        links = f'<a class="btn dark" href="{e(m["architecture_url"])}">Read the reference design</a>'
        if m.get("ontology_url"):
            links += f'<a class="btn out" href="{e(m["ontology_url"])}">Open the ontology</a>'
        body = "\n\n".join([
            hero(f'Blog · {e(m["institution"])}', e(m["title"]), e(m["subtitle"]), cta=False),
            f"""<section class="post">
  <article class="post-in">
    <figure class="cover"><img src="{e(m["cover_photo"])}" alt="{e(m["cover_alt"])}" width="1600" height="900">
      <figcaption class="mono">{e(m["cover_credit"])}</figcaption></figure>
    <p class="mono by">{e(nice_date(m["date"]))} · Muhammad Umar · Cofounder, Saudi Stack</p>
{md(m["body"])}
    <div class="cta">{links}</div>
    <p class="mono more">More from Saudi Stack: <a href="/saudi-sovereign-ai/">Saudi Sovereign AI</a> · <a href="/ai-for-national-champions/">AI for national champions</a></p>
  </article>
</section>""", cta])
        write(f'/blog/{m["slug"]}/', f'{m.get("seo_title") or m["title"]} | Saudi Stack', m["description"], ("", body), "blog", head=head)
        with open(os.path.join(HERE, "blog", m["slug"], "index.md"), "w") as f:
            f.write(f'# {m["title"]}\n\n{m["subtitle"]}\n\n{nice_date(m["date"])} · Muhammad Umar · Cofounder, Saudi Stack\n\n'
                    f'Canonical: {url}\n\n{m["body"]}\n')
    index = "\n\n".join([
        hero("Blog", "One problem at a time, solved in the open.",
             "Each post takes one public problem in a Saudi industry and shows the design that solves it.", cta=False),
        post_cards(ps), cta])
    write("/blog/", "Blog | Saudi Sovereign AI at Work | Saudi Stack",
          "One public problem in a Saudi industry in every post, and the design that solves it on open weight models hosted in the Kingdom that you hold.", ("", index), "blog")
    print(f"built blog index and {len(ps)} posts")
    return ps


def lastmod(*files):
    """The newest commit date among the files that feed a page; today when a file is not committed yet."""
    days = []
    for f in files:
        r = subprocess.run(["git", "log", "-1", "--format=%cs", "--", f], cwd=HERE, capture_output=True, text=True)
        dirty = subprocess.run(["git", "status", "--porcelain", "--", f], cwd=HERE, capture_output=True, text=True).stdout.strip()
        days.append(datetime.date.today().isoformat() if dirty or not r.stdout.strip() else r.stdout.strip())
    return max(days)


def sitemap(ps):
    base = lastmod("build.py", os.path.join("src", "sections.tpl"))
    by_slug = {f'/blog/{m["slug"]}/': m["file"] for m in ps}
    paths = PAGES + [f"/ontology/{slug}/" for slug, _, _, _ in INDUSTRIES]
    rows = "".join(f"<url><loc>{ORIGIN}{p}</loc><lastmod>{lastmod(by_slug[p]) if p in by_slug else base}</lastmod></url>\n"
                   for p in paths)
    with open(os.path.join(HERE, "sitemap.xml"), "w") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                + rows + "</urlset>\n")
    with open(os.path.join(HERE, "robots.txt"), "w") as f:
        f.write(f"User-agent: *\nAllow: /\nDisallow: /src/\n\nSitemap: {ORIGIN}/sitemap.xml\n")
    with open(os.path.join(HERE, INDEXNOW_KEY + ".txt"), "w") as f:
        f.write(INDEXNOW_KEY)
    for name, text in VERIFY.items():  # search engine ownership files; removing one drops the verification
        with open(os.path.join(HERE, name), "w") as f:
            f.write(text)
    print(f"sitemap: {len(paths)} urls")


class _Text(__import__("html.parser").parser.HTMLParser):
    """The readable text of a built page's <main>, as Markdown."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.on, self.skip, self.tag = [], False, 0, ""

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "main":
            self.on = True
        if tag in ("script", "style", "canvas", "svg", "button"):
            self.skip += 1
        if self.on and not self.skip and tag in ("h1", "h2", "h3", "p", "li", "article", "section", "blockquote", "figcaption", "span", "div", "a"):
            self.tag = tag
            if tag in ("h1", "h2", "h3"):
                self.out.append("\n\n" + "#" * int(tag[1]) + " ")
            elif tag in ("p", "li", "blockquote", "figcaption", "article"):
                self.out.append("\n\n" + ("- " if tag == "li" else ""))
            else:
                self.out.append(" ")

    def handle_endtag(self, tag):
        if tag == "main":
            self.on = False
        if tag in ("script", "style", "canvas", "svg", "button"):
            self.skip = max(0, self.skip - 1)

    def handle_data(self, data):
        if self.on and not self.skip and data.strip():
            self.out.append(data.strip() + " ")


def page_text(path):
    raw = open(os.path.join(HERE, path.strip("/"), "index.html")).read()
    raw = re.sub(r'<section class="mq.*?</section>', "", raw, flags=re.S)  # the marquee is decoration
    t = _Text()
    t.feed(raw)
    txt = re.sub(r"[ \t]+", " ", "".join(t.out))
    return re.sub(r"\n\s*\n\s*", "\n\n", txt).strip()


def llms():
    """llms.txt, llms-full.txt and a Markdown copy beside every page, for AI engines and agents."""
    order = sorted(TITLES, key=lambda p: (p != "/", p.startswith("/blog/"), p.startswith("/ontology/"), p))
    lines = ["# Saudi Stack", "",
             "> Saudi Stack is sovereign AI for the Kingdom of Saudi Arabia: open weight models hosted in the Kingdom, built to work on an ontology and agents each institution owns, with data under Saudi law and the institution's own engineers building it. "
             "Our goal is to help Saudi Sovereign AI win, in the Kingdom and around the world.",
             ""]
    for q, a in FAQ:
        lines += [f"## {q}", "", a, ""]
    lines += ["## Pages", ""]
    full = ["# Saudi Stack", "", lines[2], ""]
    for q, a in FAQ:
        full += [f"## {q}", "", a, ""]
    for p in order:
        title, desc = TITLES[p]
        lines.append(f"- [{title.split(' | ')[0]}]({ORIGIN}{p}index.md): {desc}")
        body = page_text(p)
        if not (p.startswith("/blog/") and p != "/blog/"):  # posts already carry a hand written Markdown copy
            with open(os.path.join(HERE, p.strip("/"), "index.md"), "w") as f:
                f.write(f"Canonical: {ORIGIN}{p}\n\n{body}\n")
        full += ["", "---", "", f"Source: {ORIGIN}{p}", "", body]
    lines += ["", "## Data", "", "- [Sovereign AI compute in Saudi Arabia, announced builds (CSV)](https://saudistack.ai/data/saudi-ai-compute.csv): operator, place, capacity as stated, date and source", "- [The same register (JSON)](https://saudistack.ai/data/saudi-ai-compute.json)"]
    lines += ["", "## Contact", "", "- [Talk to us](https://saudistack.ai/contact/)", ""]
    with open(os.path.join(HERE, "llms.txt"), "w") as f:
        f.write("\n".join(lines))
    with open(os.path.join(HERE, "llms-full.txt"), "w") as f:
        f.write("\n".join(full) + "\n")
    print(f"llms: {len(order)} pages")


def main():
    print(f"graph: {graph_data()} objects")
    total = 0
    for slug, name, line, designs in INDUSTRIES:
        out = os.path.join(HERE, "ontology", slug)
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, "index.html"), "w") as f:
            f.write(page(slug, name, line, designs))
        TITLES[f"/ontology/{slug}/"] = (f"Ontology for {name} in Saudi Arabia | Saudi Stack", ont_desc(name, line))
        total += 1
    print(f"built {total} industry pages")
    site()



H100 = "https://www.nvidia.com/en-us/data-center/h100/"
SIZE_GPUS = [  # move 38 (20 Dec 2026): read on NVIDIA's H100 page, 20 December 2026. (label, memory GB, max board power W)
    ("NVIDIA H100 SXM, 80 GB, up to 700 W", 80, 700),
    ("NVIDIA H100 NVL, 94 GB, 350 to 400 W", 94, 400),
]
SIZE_GB = {"amazon-ergo": 626, "ternary-bonsai-2-5-27b": 5.93}  # checkpoint sizes stated on each maker's page


def sizing(cta, goal):
    """Move 38 (20 Dec 2026): size an in Kingdom deployment for a model on /deploy/; GPU class from NVIDIA's page, facility power at 1.5 to 2 times GPU draw; no prices."""
    models = [{"slug": m["slug"], "name": m["name"], "origin": m["origin"], "hw": m["hardware"], "gb": SIZE_GB.get(m["slug"], 0), "src": m["src"]} for m in DEPLOY]
    mopts = "".join(f'<option value="{i}">{e(m["name"])}</option>' for i, m in enumerate(models))
    gopts = "".join(f'<option value="{i}">{e(l)}</option>' for i, (l, _, _) in enumerate(SIZE_GPUS))
    box = ('<div class="builder" data-after>'
           '<p><label for="sz-m"><b>The model</b></label><br><select id="sz-m">' + mopts + '</select></p>'
           '<p id="sz-hw" class="mono"></p>'
           '<p><label for="sz-gb"><b>Size of the weights you will load, in GB</b></label><br><input id="sz-gb" type="number" min="0" step="0.01" inputmode="decimal"></p>'
           '<p><label for="sz-g"><b>GPU class</b></label><br><select id="sz-g">' + gopts + '</select></p>'
           '<p><label for="sz-u"><b>People who will use it</b></label><br><input id="sz-u" type="number" min="1" step="1" inputmode="numeric" value="200"></p>'
           '<div id="sz-out" class="sz-paper" aria-live="polite"></div>'
           '<div class="cta"><button class="btn dark" id="sz-print" type="button">Print the sizing note</button><a class="btn out" id="sz-req" href="/contact/">Request a deployment with this sizing</a></div></div>')
    noscript = "<noscript><p>The sizing needs JavaScript. On paper: divide the size of the weights by the memory of one GPU, add a fifth for working room and round up; multiply the GPUs by their board power, then by 1.5 to 2 for the facility.</p></noscript>"
    js = ("<script>(function(){var M=" + json.dumps(models) + ",G=" + json.dumps([[l, m, w] for l, m, w in SIZE_GPUS]) + ";"
          "function g(i){return document.getElementById(i)}var m=g('sz-m'),gb=g('sz-gb'),gc=g('sz-g'),u=g('sz-u'),hw=g('sz-hw'),out=g('sz-out'),q=g('sz-req');"
          "function esc(s){var d=document.createElement('div');d.textContent=s;return d.innerHTML}"
          "function pick(){var r=M[+m.value];gb.value=r.gb||'';hw.innerHTML=esc(r.hw)+' Origin: '+esc(r.origin)+'. <a href=\"'+r.src+'\">The maker\'s page</a>.';show()}"
          "function show(){var r=M[+m.value],c=G[+gc.value],w=Math.max(0,+gb.value||0),n=w?Math.max(1,Math.ceil(w*1.2/c[1])):0,kw=n*c[2]/1000,p=Math.max(1,+u.value||1);"
          "var h='<p class=\"mono\">Sizing note, in the Kingdom</p><h3>'+esc(r.name)+' on '+esc(c[0])+'</h3>';"
          "if(!w){h+='<p>Enter the size of the weights from the maker\'s page to size this model.</p>'}"
          "else{h+='<ul><li><b>GPUs to hold the weights:</b> '+n+' ('+w+' GB of weights plus a fifth for working room, at '+c[1]+' GB each)</li>'"
          "+'<li><b>GPU power:</b> '+kw.toFixed(1)+' kW at full board power</li>'"
          "+'<li><b>Facility power to plan for:</b> '+(kw*1.5).toFixed(1)+' to '+(kw*2).toFixed(1)+' kW, at 1.5 to 2 times the GPU draw for cooling, networking and servers</li>'"
          "+'<li><b>Users:</b> '+p+'. How many requests run at once sets any GPUs beyond this floor; we size that with you in week one.</li></ul>'}"
          "h+='<p>A planning floor, not a quotation. Prices are on each vendor\'s own page. Prepared with saudistack.ai/saudi-sovereign-ai-compute-sizing/</p>';out.innerHTML=h;"
          "q.href='/contact/?start='+encodeURIComponent('Sizing: '+r.name+', '+p+' users'+(n?', '+n+' GPUs, '+(kw*1.5).toFixed(0)+' to '+(kw*2).toFixed(0)+' kW':''))}"
          "m.addEventListener('change',pick);[gb,gc,u].forEach(function(x){x.addEventListener('input',show);x.addEventListener('change',show)});"
          "g('sz-print').addEventListener('click',function(){try{if(window.gtag)gtag('event','sizing_printed')}catch(x){}window.print()});"
          "q.addEventListener('click',function(){try{if(window.gtag)gtag('event','deploy_request',{kind:'sizing'})}catch(x){}});pick()})();</script>")
    write("/saudi-sovereign-ai-compute-sizing/", "Saudi Sovereign AI Compute Sizing | Saudi Stack",
          "Size an in Kingdom deployment of an open weight model: GPUs to hold the weights, GPU power and the facility power to plan for, in a printable note.",
          ("", "\n\n".join([
              hero("Compute sizing", "What a sovereign deployment takes in the hall.",
                   "Written for the people who plan compute for a Saudi institution. Pick a model we deploy, pick a GPU class, and see the floor of GPUs and power to hold it inside the Kingdom.", cta=False),
              sec("The compute layer", "The first layer <em>the Kingdom holds.</em>",
                  "Compute is the first of the seven layers of Saudi sovereign AI. Before a model runs on hardware the institution holds, someone has to say how much hardware, and how much power the hall must carry.",
                  extra='<div class="cta" data-after><a class="btn out" href="/saudi-sovereign-ai-layers/">The seven layers</a><a class="btn out" href="/deploy/">Every model we deploy</a></div>'),
              sec("The sizing", "Your model, <em>your hall.</em>",
                  f'Everything runs in your browser and nothing is sent. GPU memory and board power are from <a href="{H100}">NVIDIA\'s H100 page</a>, read on 20 December 2026; each model\'s hardware line is from its maker\'s page. The facility range of 1.5 to 2 times the GPU draw is our planning rule for cooling, networking and servers around the GPUs.',
                  extra=box + noscript + js, cls="tint"),
              sec("After the note", "From a floor <em>to a deployment.</em>",
                  "In week one we size concurrency with your own users, choose the hall with you, on premises or in a data centre in the Kingdom under a contract in your name, and load the model on hardware you hold.",
                  extra='<div class="cta" data-after><a class="btn dark" href="/contact/?start=' + urllib.parse.quote("Sizing: ") + '">Request a deployment</a><a class="btn out" href="/saudi-sovereign-ai/">Saudi sovereign AI, in full</a><a class="btn out" href="/deploy/">Deploy</a></div>'),
              goal, cta])))


NUMBERS_SRC = "https://sdaia.gov.sa/en/SDAIA/SdaiaStrategies/Pages/NationalStrategyForDataAndAI.aspx"
NUMBERS = [  # move 43 (21 Dec 2026): figures read on SDAIA's National Strategy for Data and AI page on 21 Dec 2026. (figure, what it measures, date or horizon)
    ("17 July 2020", "The National Strategy for Data and AI is approved", "2020"),
    ("National Enabler", "First stage: address the Kingdom's urgent needs along the national priorities of Vision 2030", "2021"),
    ("Specialist", "Second stage: build the foundations for competitive advantage in key niche domains", "2025"),
    ("Industry Leader", "Third stage: compete on the international scene as a leading economy utilizing and exporting data and AI", "2030"),
    ("Top 15", "Target rank among countries in AI", "2030"),
    ("More than 20,000", "Data and AI specialists and experts, a skills target", "2030"),
    ("Top 10", "Target rank among countries in open data", "2030"),
    ("About SAR 75 billion", "Investment in data and AI the strategy aims to attract", "2030"),
    ("Top 20", "Target rank among countries in scientific contribution", "2030"),
    ("More than 300", "Data and AI startups the strategy aims to create", "2030"),
    ("5", "Priority sectors: education, government, healthcare, energy and mobility", "2020"),
]


def numbers(cta, goal):
    """Move 43 (21 Dec 2026): Saudi sovereign AI in numbers; a dated register of the public targets of the National Strategy for Data and AI, read on SDAIA's page that run; Dataset JSON-LD; no company named."""
    rows = "".join(f'<tr><td><b>{e(f)}</b></td><td>{e(w)}</td><td class="mono">{e(d)}</td><td><a href="{NUMBERS_SRC}">SDAIA</a></td></tr>' for f, w, d in NUMBERS)
    table = ('<section class="wide" data-after><div class="reg"><table><thead><tr><th>Figure</th><th>What it measures</th><th>Year</th><th>Source</th></tr></thead><tbody>'
             + rows + '</tbody></table><p class="mono">Read on the Saudi Data and AI Authority page for the National Strategy for Data and AI on 21 December 2026. A new figure adds a row with its date and source.</p></div></section>')
    head = ld({"@context": "https://schema.org", "@type": "Dataset", "name": "Saudi Sovereign AI in Numbers",
               "description": "Dated public targets of the Kingdom's National Strategy for Data and AI, one row per figure, each with its source.",
               "url": ORIGIN + "/saudi-sovereign-ai-in-numbers/", "dateModified": "2026-12-21", "isAccessibleForFree": True,
               "creator": {"@type": "Organization", "name": "Saudi Stack", "url": ORIGIN}, "citation": NUMBERS_SRC,
               "variableMeasured": [w for f, w, d in NUMBERS]})
    write("/saudi-sovereign-ai-in-numbers/", "Saudi Sovereign AI in Numbers | Saudi Stack",
          "Saudi sovereign AI in numbers: the dated public targets of the Kingdom's National Strategy for Data and AI, one row per figure, each with its source.",
          ("", "\n\n".join([
              hero("In numbers", "Saudi sovereign AI in numbers.",
                   "The Kingdom set its data and AI targets in public. Each figure below is one row, with what it measures, its year and the government page it was read on.", cta=False),
              sec("The register", "Eleven figures, <em>each with its source.</em>",
                  "Every row was read on the Saudi Data and AI Authority page that publishes the National Strategy for Data and AI. No company is named; the targets are the Kingdom's own."),
              table,
              sec("What the figures ask of an institution", "Targets are met <em>inside institutions.</em>",
                  "A rank in AI, twenty thousand specialists and five priority sectors are reached one operation at a time, in a ministry, a utility or a hospital. "
                  "Saudi Stack deploys open weight models inside the institution, on hardware in the Kingdom, with the institution's own engineers holding every layer.", cls="tint",
                  extra='<div class="cta" data-after><a class="btn dark" href="/saudi-sovereign-ai/">Saudi sovereign AI, in full</a><a class="btn out" href="/saudi-sovereign-ai-vision-2030/">Vision 2030, goal by goal</a><a class="btn out" href="/saudi-sovereign-ai-compute-sizing/">Size the compute layer</a><a class="btn out" href="/deploy/">Deploy</a><a class="btn out" href="/contact/?start=' + urllib.parse.quote("Deploy: a first operation toward the national targets") + '">Request a deployment</a></div>'),
              goal, cta])), head=head)


if __name__ == "__main__":
    main()
