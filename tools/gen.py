#!/usr/bin/env python3
"""Generates the static pages for the Grand Hill site. Usage: gen.py <site_dir>"""
import re, os, sys, html, json, datetime, base64

ROOT = sys.argv[1]
SITE = "https://grandhillcorp.com"
EMAIL = "info@grandhillcorp.com"          # TODO: confirm public inbox
PHONE = "(321) 484-4984"                  # main line (Twilio); appears in footer, contact page and schema. None hides it
PHONE_TEL = ("+1" + re.sub(r"\D", "", PHONE)[-10:]) if PHONE else None
SHOW_PROJECTS = False                     # set True once there are real projects: adds Projects to menu, footer, sitemap
INSTAGRAM = "https://www.instagram.com/grandhillcorp/"
FACEBOOK = "https://www.facebook.com/grandhillcorp/"
YELP = "https://www.yelp.com/biz/grand-hill-orlando"
GOOGLE_TAG = "GTM-PP5QMSCD"                 # Google tag / Analytics ID; set to None to remove tracking from every page
BACKOFFICE = "https://app.grandhillcorp.com"   # "Team login" link in the footer
SHOW_PROOF = False                        # set True once there is a real featured project and a real, authorized testimonial on the home page
OG = "/assets/img/og-image.png"

ARROW = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h16M14 6l6 6-6 6"/></svg>'
SOC = {
 "instagram": '<svg class="gh-soc" viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r=".6" fill="currentColor"/></svg>',
 "facebook": '<svg class="gh-soc" viewBox="0 0 24 24" aria-hidden="true"><path d="M14 8.5h2.5V5H14c-2.2 0-3.5 1.5-3.5 3.6V11H8v3.4h2.5V21H14v-6.6h2.4l.5-3.4H14V9.1c0-.4.2-.6.6-.6z"/></svg>',
 "yelp": '<svg class="gh-soc" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3.5l2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 16.9l-5.2 2.7 1-5.8-4.3-4.1 5.9-.9z"/></svg>',
 "phone": '<svg class="gh-soc" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 4h3.5l1.7 4.3-2.2 1.4a11 11 0 0 0 6.3 6.3l1.4-2.2L20 15.5V19a1 1 0 0 1-1 1A16 16 0 0 1 4 5a1 1 0 0 1 1-1z"/></svg>',
 "mail": '<svg class="gh-soc" viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5.5" width="18" height="13" rx="2"/><path d="M3.5 7l8.5 6 8.5-6"/></svg>',
}
ARROW_UR = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17L17 7M8 7h9v9"/></svg>'
_ICONS = {
    "compass": '<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>',
    "clipboard": '<rect x="6" y="4" width="12" height="17" rx="1"/><path d="M9 4h6v3H9zM9 14l2 2 4-4"/>',
    "users": '<circle cx="9" cy="8" r="3"/><path d="M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6"/><circle cx="17" cy="9" r="2.5"/><path d="M17 14c2.5 0 4.5 2 4.5 4.5"/>',
    "pin": '<path d="M12 21s7-6.2 7-11a7 7 0 10-14 0c0 4.8 7 11 7 11z"/><circle cx="12" cy="10" r="2.5"/>',
    "building": '<path d="M4 20V9l8-5 8 5v11z"/><path d="M9 20v-6h6v6"/>',
    "gear": '<circle cx="12" cy="12" r="3"/><path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M18.4 5.6l-2.1 2.1M7.7 16.3l-2.1 2.1"/>',
    "chart": '<path d="M4 20h16M7 20v-7M12 20V6M17 20v-10"/>',
    "flow": '<circle cx="6" cy="6" r="2.5"/><circle cx="18" cy="18" r="2.5"/><path d="M8.5 6H14a3 3 0 013 3v6.5"/>',
    "ruler": '<path d="M4 16L16 4l4 4L8 20z"/><path d="M7 13l2 2M10 10l2 2M13 7l2 2"/>',
    "doc": '<path d="M7 3h7l4 4v14H7z"/><path d="M14 3v4h4M9.5 12h5M9.5 16h5"/>',
    "roller": '<rect x="4" y="3" width="14" height="6" rx="1"/><path d="M18 6h2v5H11v3"/><rect x="9" y="14" width="4" height="7" rx="1"/>',
    "search": '<circle cx="11" cy="11" r="6"/><path d="M20 20l-4.5-4.5"/>',
}
def ico(name, cls="gh-ico"):
    return f'<span class="{cls}" aria-hidden="true"><svg viewBox="0 0 24 24">{_ICONS[name]}</svg></span>'
def title_block(icon, eyebrow, h2, hid, extra_cls=""):
    return f'<div class="gh-title-plain{extra_cls}"><p class="gh-eyebrow">{eyebrow}</p><h2 class="gh-h2" id="{hid}">{h2}</h2></div>'

CHECK = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M8 12.5l3 3 5-6"/></svg>'

SLOT = ('<div class="gh-photo-slot" aria-hidden="true"><svg viewBox="0 0 400 300" preserveAspectRatio="xMidYMid slice">'
        '<rect class="pl" width="400" height="300"/>'
        '<path class="ln" d="M40 260h320M70 260V90h120v170M190 260V60h140v200M90 120h80M90 160h80M90 200h80M210 100h100M210 140h100M210 180h100M210 220h100"/>'
        '</svg></div>')

SVC_CARD_REAL = {}   # real project photos for service cards go here once we have ones that show the work (finishes, flooring)

def svc_photo(key, label, alt, cls="gh-service-photo"):
    """Placeholder until /assets/img/services/<key>.webp (1600x1200) exists; the real photo then covers it."""
    real = SVC_CARD_REAL.get(key)
    if real and cls == "gh-service-photo":
        return (f'<div class="gh-photo {cls}"><img class="gh-photo-img" src="/assets/img/projects/{real[0]}" alt="{real[1]}" '
                f'width="800" height="600" loading="lazy" decoding="async"></div>')
    ext = "webp"
    exists = os.path.exists(os.path.join(ROOT, "assets", "img", "services", key + "." + ext))
    placeholder = "" if exists else SLOT + f'<span class="gh-photo-caption">Photo placeholder &middot; {label}</span>'
    return (f'<div class="gh-photo {cls}">{placeholder}'
            f'<img class="gh-photo-img" src="/assets/img/services/{key}.{ext}" alt="{alt}" width="1600" height="1200" loading="lazy" decoding="async" onerror="this.remove()"></div>')

SVC_PHOTOS = {
  "painting": ("Painting", "Warm-white Florida apartment exterior with crisp trim and dark windows"),
  "finishes": ("Finishes", "Corner of a Florida home with fresh hand-troweled stucco, a control joint and white window trim"),
  "interiors": ("Interiors", "Family room with new light oak vinyl plank flooring and a sliding door to a screened lanai"),
}

CRUMB = {"/services/":"Services","/services/finishes-and-surface-care/":"Finishes and surface care","/services/interiors-and-flooring/":"Interiors and flooring","/services/commercial-painting/":"Commercial painting","/services/residential-painting/":"Residential painting","/projects/":"Projects","/about/":"About","/contact/":"Contact"}
NAV = [("Services", "/services/")] + ([("Projects", "/projects/")] if SHOW_PROJECTS else []) + [("About", "/about/"), ("Contact", "/contact/")]


# ---------------------------------------------------------------- SERVICES
SERVICES = [
  dict(slug="finishes-and-surface-care", key="finishes", name="Finishes & surface care", path="/services/finishes-and-surface-care/",
       title="Stucco, EIFS, Pressure Washing & Coatings | Grand Hill",
       desc="Stucco and EIFS repair and installation, pressure washing, caulking, protective coatings and wallcoverings for residential and commercial projects across Florida.",
       h1="Stucco and coatings that stand up to Florida.",
       short="Stucco and EIFS, pressure washing, protective coatings and wallcoverings, applied to the architect's intent.",
       lede="Finishes are what people see and what the weather tests. We prepare each surface so the finish lasts, and we specify and apply it with attention to material, color and the architect's intent.",
       items=["Stucco and EIFS repair and installation", "Pressure washing", "Caulking and sealing", "Protective and specialty coatings", "Wallcoverings"],
       stype="Architectural finishes and surface care"),
  dict(slug="interiors-and-flooring", key="interiors", name="Interiors & flooring", path="/services/interiors-and-flooring/",
       title="Flooring & Interior Repairs in Florida | Grand Hill",
       desc="Flooring installation and repair and interior repairs for homes and commercial spaces in Florida, plus store fixture installs, with one point of contact.",
       h1="Flooring and interiors, ready to live and work in.",
       short="Flooring for homes and commercial spaces, interior wall and fixture repairs, and fixture installs, scheduled around you.",
       lede="Flooring and interior work for homes and commercial spaces, planned around your household or your opening hours and delivered with one point of contact at Grand Hill. Repairs and installs are documented and inspected before handoff.",
       items=["Flooring: LVP, ceramic tile, carpet tile, VCT and welded-seam sheet vinyl", "Interior wall and fixture repairs", "Cashwrap and fixture installation", "Fixture and component roll-outs"],
       stype="Flooring and interior repairs"),
]


# ---------------------------------------------------------------- AUDIENCE DATA (residential / commercial painting services)
def _ico(p):
    return f'<svg class="gh-icon gh-why-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false">{p}</svg>'

AUDIENCES = [
  dict(slug="residential-painting", path="/services/residential-painting/", name="Residential painting", short_name="Residential", eyebrow="Painting · Residential", img="hero-residential.webp",
       card_blurb="Interior and exterior painting for homes, condos and HOAs, inspected before handoff.",
       title="Residential Painting in Florida | Grand Hill",
       desc="Interior and exterior painting for homes in Florida: careful preparation, a clear written scope and a finish inspected before handoff.",
       h1="Your home, painted with care.",
       short="Interior and exterior painting for homes, with careful preparation, a clear written scope and a finish inspected before handoff.",
       lede="A home repaint should be straightforward. We walk the property with you, write down the scope and colors, protect your space, prepare every surface and inspect the finish before we call it done.",
       cards_eyebrow="Who we work with", cards_h="Built for homes and communities.",
       cards=[
         ("Homeowners", _ico('<path d="M3 11l9-8 9 8"/><path d="M5 10v11h14V10"/><path d="M10 21v-6h4v6"/>'), "Interior and exterior repaints with a written scope and agreed colors."),
         ("Townhomes and condos", _ico('<rect x="3" y="10" width="7" height="11"/><rect x="12" y="3" width="9" height="18"/><path d="M15 8h3M15 12h3M15 16h3M6 14h1M6 18h1"/>'), "Units and shared exteriors painted with clear scheduling for neighbors."),
         ("HOAs and community associations", _ico('<rect x="4" y="4" width="16" height="16"/><path d="M4 10h16M10 4v16"/>'), "Exteriors and common areas planned and documented for the board."),
         ("Landlords and rental properties", _ico('<rect x="5" y="4" width="14" height="17"/><path d="M9 4V2h6v2"/><path d="M9 11h6M9 15h4"/>'), "Repaints planned around tenant turnovers."),
       ],
       steps_h="How a home project runs.",
       steps=[("Walk and scope", "We walk the property with you and write down the scope and colors."),
              ("Protect and prepare", "Floors and furniture are protected, and surfaces are cleaned, repaired and primed."),
              ("Paint", "Coats are applied to specification, one area at a time."),
              ("Final walkthrough", "We check the finish against the scope before handoff.")],
       related=["/services/finishes-and-surface-care/", "/services/interiors-and-flooring/"], sibling="/services/commercial-painting/",
       caps=[("Interior painting", "Walls, ceilings and trim in the rooms you live in, finished to one consistent standard.", "residential-sala.webp", "Open living room with a vaulted ceiling, skylights and freshly painted white walls"),
             ("Exterior painting", "Home exteriors prepared and coated to stand up to Florida sun, humidity and rain.", "residential-celeste.webp", "Light blue siding with freshly painted navy window trim and a new hedge"),
             ("Surface preparation and repair", "Cleaning, patching and priming before any coat goes on.", "residential-entrada.webp", "Covered stucco entry painted olive green with a white double front door")],
       work=[("residential-arcos.webp", "Peach stucco home with arched windows, a tile roof and an arched entry", "Residential exterior."),
             ("residential-a46.webp", "Two-story white stucco home with red shutters and a brick paver driveway", "Residential exterior.")],
       work_h="Residential work in Florida.",
       faq=[("How long does a home repaint take?", "It depends on the size of the home, the condition of the surfaces and the weather. Your written estimate includes the schedule, so you know the start date and how long the work will take before we begin."),
            ("Do I need to be home while you work?", "No. Before work starts we agree on access, working hours and which rooms or sides of the house we will be in each day."),
            ("Can you help me choose colors?", "Yes. Our team brings an architectural eye to color selection. We suggest colors and sheens for each surface, and every color is agreed in writing before painting starts."),
            ("What happens to my floors and furniture?", "Floors, furniture and fixtures are covered before any work starts, and each area is cleaned before the final walkthrough."),
            ("Do you work with HOAs and condo associations?", "Yes. We work with boards and property managers on exteriors and common areas, with a written scope, a schedule residents can plan around and documentation for the board."),
            ("Do you also install flooring in homes?", "Yes. We install and repair flooring in homes as well as commercial spaces, including LVP and ceramic tile."),
            ("Which areas do you serve?", "We are based in Central Florida and take on residential projects across the state.")],
       stype="Residential painting", audience="Homeowners in Florida"),
  dict(slug="commercial-painting", path="/services/commercial-painting/", name="Commercial painting", short_name="Commercial", eyebrow="Painting · Commercial", img="hero-exterior.webp",
       card_blurb="Retail, offices and multifamily, planned around your operations.",
       title="Commercial Painting Contractor in Florida | Grand Hill",
       desc="Commercial painting for retail, offices and multifamily properties across Florida. Work scheduled around your operations, documented and inspected before handoff.",
       h1="Commercial painting, planned around your operations.",
       short="Retail, offices and multifamily properties painted on schedule, with one point of contact from the first walkthrough to handoff.",
       lede="Commercial properties cannot stop for a repaint. We plan each project around opening hours, tenants and access, put the scope in writing and inspect every area before handoff.",
       cards_eyebrow="Who we work with", cards_h="Built for commercial properties.",
       cards=[
         ("Retail and store roll-outs", _ico('<path d="M3 9l1.5-5h15L21 9"/><path d="M4 9v11h16V9"/><path d="M9 20v-6h6v6"/>'), "One standard across every location, scheduled and reported store by store."),
         ("Offices and common areas", _ico('<rect x="5" y="3" width="14" height="18"/><path d="M9 7h2M13 7h2M9 11h2M13 11h2M9 15h2M13 15h2"/>'), "Work sequenced around the people using the building, including after-hours scopes."),
         ("Multifamily properties", _ico('<rect x="3" y="10" width="7" height="11"/><rect x="12" y="3" width="9" height="18"/><path d="M15 8h3M15 12h3M15 16h3M6 14h1M6 18h1"/>'), "Exteriors, common areas and unit turns planned around residents and tenants."),
         ("Property managers and facility teams", _ico('<rect x="5" y="4" width="14" height="17"/><path d="M9 4V2h6v2"/><path d="M9 11h6M9 15h4"/>'), "A written scope, clear documentation and one team that answers for the work."),
       ],
       steps_h="How a commercial project runs.",
       steps=[("Walk and scope", "We visit the site, confirm access and hours, and write the scope down."),
              ("Sequence", "Work is planned around operations, tenants and deliveries."),
              ("Prepare and coat", "Surfaces are cleaned, repaired and primed, then coated to specification."),
              ("Inspect and hand off", "Each area is checked against the scope before it is handed back.")],
       related=["/services/finishes-and-surface-care/", "/services/interiors-and-flooring/"], sibling="/services/residential-painting/",
       caps=[("Interior painting", "Offices, retail floors and common areas, finished to one consistent standard.", "painting-interior-painting"),
             ("Exterior painting", "Building exteriors prepared and coated to stand up to Florida sun, humidity and rain.", "painting-exterior-painting"),
             ("Surface preparation and repair", "Cleaning, patching and priming before any coat goes on.", "painting-surface-preparation-and-repair"),
             ("Occupied buildings", "Work sequenced around opening hours, tenants and residents.", "painting-occupied-buildings")],
       work_h="Commercial work in Florida.",
       work=[("commercial-01.webp", "Commercial building with a tile roof, arched entrance and pale green and cream stucco", "Commercial exterior."),
             ("commercial-02.webp", "Side of a one-story commercial building with palms and large windows", "Commercial exterior, side elevation.")],
       stype="Commercial painting", audience="Owners and managers of retail, office and multifamily properties"),
]


_AUD_BY_PATH_ = {a["path"]: a for a in AUDIENCES}
_SVC_BY_PATH = {x["path"]: x for x in SERVICES}
_CARD = {"finishes-and-surface-care": "Stucco, EIFS, pressure washing, coatings and wallcoverings.",
         "interiors-and-flooring": "Flooring for homes and businesses, plus wall and fixture repairs and installs."}
for _x in SERVICES: _x["card_blurb"] = _CARD[_x["slug"]]
ALL = AUDIENCES + SERVICES   # order shown in menus, footer and cards: residential first

# Card photos for the two painting services (home and Services pages). Illustrative generated images,
# like the Finishes and Interiors cards; the real project photos stay in each page's "Recent work".
AUD_CARD_REAL = {
  "residential-painting": ("/assets/img/services/card-residential.webp", "Sage green Florida home with navy shutters and a landscaped front yard", 1200, 675),
  "commercial-painting": ("/assets/img/services/card-commercial.webp", "Single-story stucco office and retail building with a covered walkway, seen from its parking lot", 1200, 675),
}

def card_photo(x, heading_cls="gh-service-photo"):
    real = AUD_CARD_REAL.get(x.get("slug"))
    if real and heading_cls == "gh-service-photo":
        return (f'<div class="gh-photo {heading_cls}"><img class="gh-photo-img" src="{real[0]}" alt="{real[1]}" '
                f'width="{real[2]}" height="{real[3]}" loading="lazy" decoding="async"></div>')
    if "img" in x:
        return f'<div class="gh-photo {heading_cls}"><img class="gh-photo-img" src="/assets/img/{x["img"]}" alt="" width="1672" height="941" loading="lazy" decoding="async" onerror="this.remove()"></div>'
    return svc_photo(x["key"], *SVC_PHOTOS[x["key"]])

# Render-blocking fix. The web fonts load without holding up the first paint (they already use
# display=swap, so text shows in the fallback font and switches when Inter arrives), and the
# three site stylesheets are inlined as one minified <style> instead of three blocking requests.
# Edit assets/css/*.css as before; the next gen run picks the changes up.
FONTS_CSS = "https://fonts.googleapis.com/css2?family=Inter+Tight:wght@300;400;500;600;700&family=Inter:wght@400;500;600&display=swap"

def _min_css(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{};,>])\s*", r"\1", css)
    return css.replace(";}", "}").strip()

SITE_CSS = _min_css("".join(open(os.path.join(ROOT, "assets", "css", f)).read() + "\n" for f in ("tokens.css", "components.css", "site.css")))

# Responsive images: tools/make_variants.py writes an 800 px copy of every large photo
# (and a phone-shaped centre crop of each page header) plus assets/img/variants.json.
# Every <img> that points at one of those photos gets srcset/sizes, so phones stop
# downloading 1600 px files. Headers (fetchpriority=high or carousel slides) offer the crop.
try:
    with open(os.path.join(ROOT, "assets", "img", "variants.json")) as _f:
        VARIANTS = json.load(_f)
except FileNotFoundError:
    VARIANTS = {}
# On a phone the header shows only the centre ~800 px of the photo, which is exactly the crop,
# so a slot width under crop width / 3 makes every phone (even 3x screens) take the crop.
SIZES_HEADER = "(max-width: 480px) 210px, 100vw"
SIZES_CARD = "(max-width: 640px) 100vw, (max-width: 1000px) 50vw, 600px"

def _srcset_attrs(tag):
    m = re.search(r'\s(src|data-src)="(/assets/img/[^"]+\.webp)"', tag)
    if not m or "srcset=" in tag or m.group(2) not in VARIANTS:
        return tag
    v = VARIANTS[m.group(2)]
    header = 'fetchpriority="high"' in tag or "fetchpriority=high" in tag or "gh-hero-slide" in tag
    if header and "m" in v:
        srcset, sizes = f'{v["m"]} {v.get("mw", 800)}w, {m.group(2)} {v["w"]}w', SIZES_HEADER
    else:
        srcset, sizes = f'{v["small"]} 800w, {m.group(2)} {v["w"]}w', SIZES_CARD
    attr = "data-srcset" if m.group(1) == "data-src" else "srcset"
    return tag[:-1].rstrip() + f' {attr}="{srcset}" sizes="{sizes}">'

def responsive(doc):
    doc = re.sub(r"<img\b[^>]*>", lambda m: _srcset_attrs(m.group(0)), doc)
    # A preload for a header photo must offer the same candidates as the <img>.
    def _preload(m):
        href = m.group(1); v = VARIANTS.get(href)
        if not v or "m" not in v:
            return m.group(0)
        return m.group(0)[:-1] + f' imagesrcset="{v["m"]} {v.get("mw", 800)}w, {href} {v["w"]}w" imagesizes="{SIZES_HEADER}">'
    return re.sub(r'<link rel="preload" as="image" href="([^"]+)"[^>]*>', _preload, doc)


def more_services(current_path, cls="gh-section"):
    """Photo cards for the other services, shown at the bottom of every service page."""
    cards = ""
    for o in ALL:
        if o["path"] == current_path:
            continue
        nm = o["name"].replace("&", "&amp;")
        cards += f'''
    <article class="gh-service">{card_photo(o)}<h3 class="gh-h4">{nm}</h3>
      <p>{o["card_blurb"]}</p>
      <a class="gh-link" href="{o["path"]}">{nm} {ARROW}</a></article>'''
    return f'''<section class="{cls}" aria-labelledby="more-h"><div class="gh-container">
  <div class="gh-more-head"><div><p class="gh-eyebrow">More services</p><h2 class="gh-h2" id="more-h">Explore the rest.</h2></div>
  <a class="gh-link" href="/services/">All services {ARROW}</a></div>
  <div class="gh-cards-3">{cards}
  </div>
</div></section>'''

def header(current, transparent=False, here=""):
    logo = "reversed-transparent" if transparent else "primary"
    cls = "gh-header gh-header-transparent" if transparent else "gh-header"
    chev = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>'
    def sub():
        items = '<a href="/services/"%s>All services</a>' % (' aria-current="page"' if here == "/services/" else "")
        for x in ALL:
            items += '<a href="%s"%s>%s</a>' % (x["path"], ' aria-current="page"' if x["path"] == here else "", x["name"].replace("&", "&amp;"))
        return ('<div class="gh-subnav" id="sub-services"><div class="gh-subnav-panel">' + items + '</div></div>')
    parts = []
    for t, h in NAV:
        a = '<a href="%s"%s>%s</a>' % (h, ' aria-current="page"' if h == current else "", t)
        if h == "/services/":
            a = ('<div class="gh-nav-item has-sub">' + a +
                 '<button class="gh-sub-toggle" type="button" aria-expanded="false" aria-controls="sub-services" aria-label="Services menu">' + chev + '</button>' + sub() + '</div>')
        parts.append(a)
    links = "".join(parts)
    return f'''<header class="{cls}">
  <div class="gh-container">
    <div class="gh-header-bar">
      <a class="gh-logo" href="/" aria-label="Grand Hill, home"><img src="/assets/logo/grand-hill-logo-{logo}.svg" alt="Grand Hill" width="170" height="36"></a>
      <nav class="gh-nav" id="site-nav" aria-label="Main">{links}<a class="gh-btn gh-btn-primary gh-btn-sm gh-nav-cta" href="/contact/">Request a quote</a></nav>
      <div class="gh-header-actions">
        <a class="gh-btn gh-btn-primary gh-btn-sm" href="/contact/">Request a quote</a>
        <button class="gh-menu-btn" type="button" aria-expanded="false" aria-controls="site-nav" aria-label="Open menu">
          <svg class="i-menu" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 7h18M3 12h18M3 17h18"/></svg>
          <svg class="i-close" viewBox="0 0 24 24" aria-hidden="true" hidden><path d="M5 5l14 14M19 5L5 19"/></svg>
        </button>
      </div>
    </div>
  </div>
</header>'''


def quote_band():
    return f'''<section class="gh-cta-band" aria-labelledby="cta-h">
  <div class="gh-container"><div class="gh-cta-band-inner">
    <div><p class="gh-eyebrow">Request a quote</p><h2 class="gh-h1" id="cta-h">Tell us about your project.</h2>
    <p>Share the scope, location and timeline. We respond within one business day.</p></div>
    <a class="gh-btn gh-btn-primary" href="/contact/">Request a quote {ARROW}</a>
  </div></div>
</section>'''


def footer():
    return f'''<footer class="gh-footer">
  <div class="gh-container">
    <div class="gh-footer-top">
      <div><a class="gh-footer-logo" href="/" aria-label="Grand Hill, home"><img src="/assets/logo/grand-hill-logo-reversed-transparent.svg" alt="Grand Hill" width="189" height="40"></a>
        <p class="gh-footer-tag">Painting, finishes and flooring for residential and commercial projects across Florida. Direct, accountable and careful with every surface.</p></div>
      <div><h4>Contact</h4><ul>{('<li><a class="gh-soc-link" href="tel:' + PHONE_TEL + '">' + SOC["phone"] + PHONE + "</a></li>") if PHONE else ""}<li><a class="gh-soc-link" href="mailto:{EMAIL}">{SOC["mail"]}{EMAIL}</a></li>{('<li><a class="gh-soc-link" href="' + INSTAGRAM + '" target="_blank" rel="noopener">' + SOC["instagram"] + 'Instagram</a></li>') if INSTAGRAM else ""}{('<li><a class="gh-soc-link" href="' + FACEBOOK + '" target="_blank" rel="noopener">' + SOC["facebook"] + 'Facebook</a></li>') if FACEBOOK else ""}{('<li><a class="gh-soc-link" href="' + YELP + '" target="_blank" rel="noopener">' + SOC["yelp"] + 'Yelp</a></li>') if YELP else ""}</ul></div>
      <div><h4>Services</h4><ul><li><a href="/services/residential-painting/">Residential painting</a></li><li><a href="/services/commercial-painting/">Commercial painting</a></li><li><a href="/services/finishes-and-surface-care/">Finishes &amp; surface care</a></li><li><a href="/services/interiors-and-flooring/">Interiors &amp; flooring</a></li></ul></div>
      <div><h4>Company</h4><ul><li><a href="/services/">Services</a></li>{'<li><a href="/projects/">Projects</a></li>' if SHOW_PROJECTS else ""}<li><a href="/about/">About</a></li><li><a href="/contact/">Contact</a></li><li><a href="{BACKOFFICE}" rel="nofollow noopener">Team login</a></li></ul></div>
    </div>
    <div class="gh-footer-bottom"><span>&copy; 2026 Grand Hill, LLC. All rights reserved.</span><span class="gh-footer-legal"><a href="/privacy/">Privacy Policy</a><a href="/terms/">Terms &amp; Conditions</a></span></div>
  </div>
</footer>'''


def gtag_snippet(path):
    if not GOOGLE_TAG:
        return ""
    # The dataLayer is set up at once, so nothing pushed early is lost; the container itself
    # (about 185 KB) is fetched only after the page has loaded, so it no longer competes with
    # the header photo for bandwidth on slow phones. Trade-off: a visit that leaves before the
    # page finishes loading is not recorded.
    s = ('<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag("js",new Date());'
         + ('gtag("event","generate_lead");' if path == "/thank-you/" else "")
         + 'addEventListener("load",function(){setTimeout(function(){var t=document.createElement("script");t.async=true;'
         + f't.src="https://www.googletagmanager.com/gtm.js?id={GOOGLE_TAG}";document.head.appendChild(t);}},0);}});</script>\n')
    return s

def page(path, title, desc, body, current="", transparent=False, noindex=False, extra_head="", scripts=True):
    url = SITE + path
    crumbs = ""
    if not noindex and path != "/":
        label = CRUMB.get(path, title.split("|")[0].strip())
        trail = [("Home", SITE+"/")]
        if path.startswith("/services/") and path != "/services/":
            trail.append(("Services", SITE+"/services/"))
        trail.append((label, url))
        crumbs = ('<script type="application/ld+json">' + json.dumps({"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
            {"@type":"ListItem","position":i+1,"name":n,"item":u} for i,(n,u) in enumerate(trail)]}, separators=(",",":")) + '</script>\n')
        extra_head = crumbs + extra_head
    robots = '<meta name="robots" content="noindex, nofollow">\n' if noindex else ""
    doc = f'''<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
{gtag_snippet(path)}<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc, quote=True)}">
{robots}<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:locale" content="en_US">
<meta property="og:site_name" content="Grand Hill">
<meta property="og:title" content="{html.escape(title, quote=True)}">
<meta property="og:description" content="{html.escape(desc, quote=True)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}{OG}">
<meta property="og:image:alt" content="Grand Hill, painting and finishes in Florida">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title, quote=True)}">
<meta name="twitter:description" content="{html.escape(desc, quote=True)}">
<meta name="twitter:image" content="{SITE}{OG}">
<meta name="theme-color" content="#262B33">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<script>document.documentElement.classList.add("js")</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preload" as="style" href="{FONTS_CSS}" onload="this.onload=null;this.rel='stylesheet'">
<noscript><link rel="stylesheet" href="{FONTS_CSS}"></noscript>
<style>{SITE_CSS}</style>
{extra_head}</head>
<body class="gh">
<a class="gh-skip" href="#main">Skip to content</a>
{body[0] if transparent else header(current, here=path) + body}
{footer()}
<script src="/assets/js/site.js" defer></script>
</body>
</html>
'''
    doc = responsive(doc)
    out = os.path.join(ROOT, path.lstrip("/"))
    if path.endswith("/"):
        out = os.path.join(out, "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as f:
        f.write(doc)


def page_head(eyebrow, h1, lede):
    return f'''<section class="gh-page-head"><div class="gh-container">
  <p class="gh-eyebrow">{eyebrow}</p><h1 class="gh-h1">{h1}</h1><p class="gh-body-lg">{lede}</p>
</div></section>'''





# ---------------------------------------------------------------- HOME
home_hero = f'''<section class="gh-hero gh-inverse gh-on-image" data-hero-carousel aria-label="Painting and finishes inspiration">
  <div class="gh-photo" aria-hidden="true">
    {''.join(f'<img class="gh-hero-slide{" is-active" if i == 0 else ""}" {"src" if i == 0 else "data-src"}="/assets/img/hero-{name}.webp" alt="" width="1672" height="941" {"fetchpriority=high" if i == 0 else ""}>' for i, name in enumerate(["home", "prep-room", "prep", "interior-home"]))}
    <div class="gh-hero-veil"></div>
  </div>
  <div class="gh-carousel-controls" hidden>
    <div class="gh-carousel-dots" role="group" aria-label="Choose background image">
      {''.join(f'<button type="button" data-hero-go="{i}" aria-label="Show {label}" aria-pressed="{"true" if i == 0 else "false"}"><span></span></button>' for i, label in enumerate(["Florida home", "living room prepared for painting", "home exterior prepared for painting", "freshly painted living room"]))}
    </div>
    <button class="gh-carousel-pause" type="button" aria-label="Pause slideshow" aria-pressed="false">Pause</button>
  </div>
  <div class="gh-hero-inner">
    {header("", transparent=True)}
    <div class="gh-container gh-hero-wrap">
      <div class="gh-hero-main">
        <div class="gh-hero-body">
          <p class="gh-eyebrow">Precision in every finish.</p>
          <h1 class="gh-display">Residential and commercial painting in Florida.</h1>
          <p class="gh-body-lg">Interior and exterior painting for Florida homes, from a single room to the whole exterior, and for commercial properties. Planned around your schedule and inspected before handoff.</p>
          <div class="gh-hero-actions"><a class="gh-btn gh-btn-primary" href="/contact/">Request a quote {ARROW}</a></div>
        </div>
      </div>
    </div>
  </div>
</section>'''

proof_html = f'''<section class="gh-section" aria-labelledby="feat-h"><div class="gh-container">
  <div class="gh-section-head"><p class="gh-eyebrow">Featured project</p><h2 class="gh-h2" id="feat-h">Recent work.</h2></div>
  <div class="gh-featured" data-placeholder="featured-project">
    <a href="/projects/" class="gh-project" aria-label="View projects"><div class="gh-photo">{SLOT}<span class="gh-photo-caption">Photo placeholder</span></div></a>
    <div>
      <p class="gh-label">Location &middot; Scope</p>
      <h3 class="gh-h3">Featured project name</h3>
      <p>Short description of the project, the finish challenge and the result.</p>
      <ul class="gh-meta-list"><li><span>Client</span><span>To be added</span></li><li><span>Scope</span><span>To be added</span></li><li><span>Credit</span><span>To be added</span></li></ul>
      <a class="gh-link" href="/projects/">All projects {ARROW}</a>
      <p class="gh-placeholder-note">Placeholder. Replace with the first real project, with photos, scope and credit, before launch.</p>
    </div>
  </div>
</div></section>

<section class="gh-section gh-section-alt" aria-labelledby="test-h"><div class="gh-container">
  <h2 class="gh-label" id="test-h" style="margin-bottom:24px">Testimonials</h2>
  <figure class="gh-testimonial" data-placeholder="testimonial" style="margin:0">
    <div class="gh-testimonial-rule"></div>
    <blockquote>Client quote goes here.</blockquote>
    <figcaption><span class="gh-name">Client name</span><span class="gh-role">Title, company</span></figcaption>
    <p class="gh-placeholder-note">Placeholder. Use only a real quote, with the client's written permission, before launch.</p>
  </figure>
</div></section>
''' if SHOW_PROOF else ""

home_main = f'''<main id="main">
<section class="gh-section" aria-labelledby="who-h"><div class="gh-container"><div class="gh-two-col">
  <div><p class="gh-eyebrow">Who we are</p><h2 class="gh-h2" id="who-h" style="margin-top:16px">A finishing partner for homes and businesses.</h2></div>
  <div class="gh-prose gh-who">
    <p class="gh-body-lg">Grand Hill is a Florida company focused on painting and finishes for homes and commercial properties. We deliver the work from the first walkthrough to the final handoff, on schedule and inspected, and we answer for every surface.</p>
    <p>Our team brings an architectural and engineering eye to material and color selection.</p>
    <div class="gh-actions"><a class="gh-link" href="/services/">Our services {ARROW}</a><a class="gh-link gh-link-quiet" href="/about/">About Grand Hill</a></div>
  </div>
</div></div></section>

<section class="gh-section gh-section-alt" aria-labelledby="svc-h"><div class="gh-container">
  <div class="gh-section-head"><p class="gh-eyebrow">Services</p><h2 class="gh-h2" id="svc-h">Painting and finishes for every project.</h2></div>
  <div class="gh-cards-4">
    <article class="gh-service">{card_photo(_AUD_BY_PATH_["/services/residential-painting/"])}<h3 class="gh-h4">Residential painting</h3>
      <p>{_AUD_BY_PATH_["/services/residential-painting/"]["card_blurb"]}</p>
      <a class="gh-link" href="/services/residential-painting/">Residential painting {ARROW}</a></article>
    <article class="gh-service">{card_photo(_AUD_BY_PATH_["/services/commercial-painting/"])}<h3 class="gh-h4">Commercial painting</h3>
      <p>{_AUD_BY_PATH_["/services/commercial-painting/"]["card_blurb"]}</p>
      <a class="gh-link" href="/services/commercial-painting/">Commercial painting {ARROW}</a></article>
    <article class="gh-service">{svc_photo("finishes", *SVC_PHOTOS["finishes"])}<h3 class="gh-h4">Finishes &amp; surface care</h3>
      <p>{_SVC_BY_PATH["/services/finishes-and-surface-care/"]["card_blurb"]}</p>
      <a class="gh-link" href="/services/finishes-and-surface-care/">Finishes {ARROW}</a></article>
    <article class="gh-service">{svc_photo("interiors", *SVC_PHOTOS["interiors"])}<h3 class="gh-h4">Interiors &amp; flooring</h3>
      <p>{_SVC_BY_PATH["/services/interiors-and-flooring/"]["card_blurb"]}</p>
      <a class="gh-link" href="/services/interiors-and-flooring/">Interiors {ARROW}</a></article>
  </div>
</div></section>

<section class="gh-section" aria-labelledby="why-h"><div class="gh-container">
  <div class="gh-section-head"><p class="gh-eyebrow">Why Grand Hill</p><h2 class="gh-h2" id="why-h">Why work with Grand Hill.</h2></div>
  <ul class="gh-why">
    <li><svg class="gh-icon gh-why-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="12" cy="8" r="4"/><path d="M4 21v-2a5 5 0 0 1 5-5h6a5 5 0 0 1 5 5v2"/></svg><h3>One point of contact</h3><p>One team from the first walkthrough to the final handoff, so you always know who answers for the work.</p></li>
    <li><svg class="gh-icon gh-why-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/></svg><h3>Planned around your schedule</h3><p>Work is sequenced around your family, your tenants or your opening hours, so your home or business keeps working.</p></li>
    <li><svg class="gh-icon gh-why-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="4"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M4.9 19.1L7 17M17 7l2.1-2.1"/></svg><h3>Built for Florida</h3><p>Preparation and coatings are chosen for Florida's sun, humidity and rain, so finishes last.</p></li>
    <li><svg class="gh-icon gh-why-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 3l8 3v6c0 4.5-3.4 7.8-8 9-4.6-1.2-8-4.5-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/></svg><h3>Your space, protected</h3><p>Floors, furniture and fixtures are covered before work starts, and each area is cleaned before the final walkthrough.</p></li>
  </ul>
</div></section>

<section class="gh-section gh-section-alt" aria-labelledby="feat-h"><div class="gh-container">
  <div class="gh-featured">
    <a href="/services/residential-painting/" class="gh-project" aria-label="Residential painting"><div class="gh-photo"><img class="gh-photo-img" src="/assets/img/projects/residential-arcos.webp" alt="Peach stucco home with arched windows, a tile roof and an arched entry" width="1200" height="900" loading="lazy" decoding="async"></div></a>
    <div class="gh-featured-copy">
      <p class="gh-eyebrow">Recent work</p><h2 class="gh-h2" id="feat-h">Finished to one standard.</h2>
      <h3 class="gh-h3">Home exteriors that hold up.</h3>
      <p>Florida homes need a finish that stands up to sun, humidity and rain. We walk the property with you, write down the scope and colors, and inspect every surface before handoff.</p>
      <div class="gh-actions"><a class="gh-btn gh-btn-primary" href="/services/residential-painting/">Residential painting {ARROW}</a><a class="gh-btn gh-btn-secondary" href="/services/commercial-painting/">Commercial painting</a></div>
    </div>
  </div>
</div></section>

{proof_html}
</main>
{quote_band()}'''


HOME_SCHEMA = {"@context":"https://schema.org","@graph":[
  {"@type":["HousePainter","LocalBusiness"],"@id":SITE+"/#business","name":"Grand Hill","legalName":"Grand Hill, LLC","url":SITE+"/",
   "logo":SITE+"/assets/logo/grand-hill-logo-primary.svg","image":SITE+OG,
   "description":"Painting, finishes and flooring for residential and commercial projects across Florida.",
   "slogan":"Precision in every finish.","sameAs":[u for u in (INSTAGRAM, FACEBOOK, YELP) if u],**({"telephone":PHONE_TEL} if PHONE else {}),"areaServed":{"@type":"State","name":"Florida"},
   "knowsAbout":["Residential painting","Commercial painting","Exterior painting","Interior painting","Stucco","EIFS","Pressure washing","Protective coatings","Wallcoverings","Flooring"]},
  {"@type":"WebSite","@id":SITE+"/#website","url":SITE+"/","name":"Grand Hill","publisher":{"@id":SITE+"/#business"},"inLanguage":"en-US"}]}
HOME_HEAD = ('<link rel="preload" as="image" href="/assets/img/hero-home.webp" fetchpriority="high">\n'
             '<script type="application/ld+json">' + json.dumps(HOME_SCHEMA, separators=(",",":")) + '</script>\n')
page("/", "Residential & Commercial Painting in Florida | Grand Hill",
     "Residential and commercial painting across Florida, for homes, condos, HOAs and businesses. Planned around your schedule, inspected before handoff.",
     (home_hero + home_main,), transparent=True,
     extra_head=HOME_HEAD)


DETAILS = {
  "finishes-and-surface-care": [
    ("Stucco and EIFS", "Repair and installation, with patches and new work matched to the existing finish."),
    ("Pressure washing", "Exterior cleaning to prepare surfaces for coating or restore their appearance."),
    ("Caulking and sealing", "Joints and openings sealed to keep water out and finishes intact."),
    ("Protective and specialty coatings", "Coatings selected for moisture, wear and corrosion resistance."),
    ("Wallcoverings", "Installed to specification, with seams and edges checked before handoff."),
  ],
  "interiors-and-flooring": [
    ("Flooring", "LVP, ceramic tile, carpet tile, VCT and welded-seam sheet vinyl, installed and repaired in homes and commercial spaces."),
    ("Interior wall and fixture repairs", "Patching, refinishing and repair of walls and fixtures, ready to use again."),
    ("Cashwrap and fixture installation", "Counters, shelving and display fixtures installed and secured to plan."),
    ("Fixture and component roll-outs", "Repeatable installs across multiple stores, scheduled and reported by location."),
  ],
}

def svc_ld(x):
    cat = {"@type":"OfferCatalog","name":x["name"].replace("&","and")+" services","itemListElement":[
        {"@type":"Offer","itemOffered":{"@type":"Service","name":t,"description":d}} for t,d in DETAILS[x["slug"]]]}
    return '<script type="application/ld+json">' + json.dumps({"@context":"https://schema.org","@type":"Service","name":x["name"].replace("&","and"),"serviceType":x["stype"],
        "url":SITE+x["path"],"description":x["short"],"provider":{"@id":SITE+"/#business"},"areaServed":{"@type":"State","name":"Florida"},"hasOfferCatalog":cat}, separators=(",",":")) + '</script>\n'

# Landing: short, scannable, every card leads to a detail page
rows = "".join(f'''
    <article class="gh-service">{card_photo(x)}<h2 class="gh-h4">{x["name"].replace("&","&amp;")}</h2>
      <p>{x["card_blurb"]}</p>
      <a class="gh-link" href="{x["path"]}">View service {ARROW}</a></article>''' for i, x in enumerate(ALL))
# On a phone the first card's photo is on screen at load, so it must not wait for lazy loading.
rows = rows.replace('loading="lazy" decoding="async"', 'fetchpriority="high" decoding="async"', 1)
services_body = f'''<main id="main" class="gh-services-landing">
<section class="gh-band gh-inverse gh-on-image" style="--band-img:url(/assets/img/services-bg.svg)"><div class="gh-container"><p class="gh-eyebrow">Services</p><h1 class="gh-h1">Painting and finishes.</h1><p class="gh-body-lg">Residential and commercial painting, finishes and flooring. One quality standard.</p></div></section>
<section class="gh-section gh-section-alt"><div class="gh-container">
  <div class="gh-cards-4">{rows}
  </div>
</div></section>
<section class="gh-section" aria-labelledby="proc-h"><div class="gh-container">
  <div class="gh-section-head"><p class="gh-eyebrow">How we work</p><h2 class="gh-h2" id="proc-h">The same process on every project.</h2></div>
  <ol class="gh-steps">
    <li><h3>{ico('clipboard','gh-ico gh-ico-inline')}Scope</h3><p>We walk the site, confirm surfaces, substrates and finish specifications, and note access constraints.</p></li>
    <li><h3>{ico('doc','gh-ico gh-ico-inline')}Estimate</h3><p>A clear written estimate with scope, exclusions and schedule. No surprises in the numbers.</p></li>
    <li><h3>{ico('roller','gh-ico gh-ico-inline')}Execute</h3><p>The work follows a schedule built around your home or business and the people in it.</p></li>
    <li><h3>{ico('search','gh-ico gh-ico-inline')}Inspect</h3><p>We inspect against the specification, correct anything that falls short and hand off.</p></li>
  </ol>
</div></section>
</main>
{quote_band()}'''

SVC_SCHEMA = {"@context":"https://schema.org","@type":"ItemList","name":"Grand Hill services","itemListElement":[
    {"@type":"ListItem","position":i+1,"name":x["name"].replace("&","and"),"url":SITE+x["path"]} for i,x in enumerate(ALL)]}
SVC_HEAD = '<script type="application/ld+json">' + json.dumps(SVC_SCHEMA, separators=(",",":")) + '</script>\n'
page("/services/", "Painting, Finishes & Flooring Services | Grand Hill", "Residential and commercial painting; stucco, EIFS, pressure washing and coatings; and flooring and interior repairs across Florida.", services_body, current="/services/", extra_head=SVC_HEAD)

# Detail pages
for x in SERVICES:
    others = "".join(f'''<a class="gh-link" href="{o["path"]}">{o["name"].replace("&","&amp;")} {ARROW}</a>''' for o in ALL if o is not x)
    def _slug(t): return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
    caps = "".join(f'<article class="gh-capability">{svc_photo(x["key"] + "-" + _slug(t), t, t, cls="gh-capability-photo")}<h3 class="gh-h4">{t}</h3><p>{d}</p></article>' for t, d in DETAILS[x["slug"]])
    capcls = "gh-capabilities is-" + str(len(DETAILS[x["slug"]]))
    hero_ext = "webp"
    hero = f'''<section class="gh-hero gh-hero-service gh-inverse gh-on-image">
  <div class="gh-photo" aria-hidden="true">{SLOT}<img class="gh-photo-img" src="/assets/img/services/{x["key"]}.{hero_ext}" alt="" width="1600" height="1200" fetchpriority="high" onerror="this.remove()"><div class="gh-hero-veil"></div></div>
  <div class="gh-hero-inner">
    {header("/services/", transparent=True, here=x["path"])}
    <div class="gh-container gh-hero-wrap">
      <div class="gh-hero-main">
        <div class="gh-hero-body">
          <p class="gh-eyebrow">{x["name"].replace("&","&amp;")}</p>
          <h1 class="gh-display">{x["h1"]}</h1>
          <p class="gh-body-lg">{x["short"]}</p>
          <div class="gh-hero-actions"><a class="gh-btn gh-btn-primary" href="/contact/">Request a quote {ARROW}</a></div>
        </div>
      </div>
    </div>
  </div>
</section>'''
    body = f'''{hero}<main id="main">
<section class="gh-section"><div class="gh-container">
  <div class="gh-two-col">
    <div><p class="gh-eyebrow">Overview</p><h2 class="gh-h2" style="margin-top:16px">What this includes.</h2></div>
    <div class="gh-prose"><p class="gh-body-lg">{x["lede"]}</p>
    <p><a class="gh-link" href="/contact/">Request a quote {ARROW}</a></p></div>
  </div>
</div></section>
<section class="gh-section gh-section-alt" aria-labelledby="cap-h"><div class="gh-container">
  <div class="gh-section-head"><p class="gh-eyebrow">Scope</p><h2 class="gh-h2" id="cap-h">{x["name"].replace("&","&amp;")}, in detail.</h2></div>
  <div class="{capcls}">{caps}</div>
</div></section>
{more_services(x["path"])}
</main>
{quote_band()}'''
    page(x["path"], x["title"], x["desc"], (body,), current="/services/", transparent=True, extra_head=svc_ld(x))

# ---------------------------------------------------------------- AUDIENCE PAGES (commercial / residential painting)
_AUD_BY_PATH = {a["path"]: a for a in AUDIENCES}

for a in AUDIENCES:
    who = "".join(f'<li>{ico}<h3>{t}</h3><p>{d}</p></li>' for t, ico, d in a["cards"])
    def _cap_photo(k, t, alt):
        if k.endswith(".webp") and os.path.exists(os.path.join(ROOT, "assets", "img", "projects", k)):
            return f'<div class="gh-photo gh-capability-photo"><img class="gh-photo-img" src="/assets/img/projects/{k}" alt="{alt}" width="800" height="600" loading="lazy" decoding="async" onerror="this.remove()"></div>'
        return svc_photo(k, t, t, cls="gh-capability-photo")
    caps = "".join(f'<article class="gh-capability">{_cap_photo(c[2], c[0], c[3] if len(c) > 3 else c[0])}<h3 class="gh-h4">{c[0]}</h3><p>{c[1]}</p></article>' for c in a["caps"])
    steps = "".join(f'<li><h3>{t}</h3><p>{d}</p></li>' for t, d in a["steps"])
    work = a.get("work")
    work_html = ""
    if work:
        figs = "".join(f'<figure><button type="button" class="gh-work-open" data-full="/assets/img/projects/{f}" data-caption="{cap}" aria-label="View larger: {alt}"><img src="/assets/img/projects/{f}" alt="{alt}" width="680" height="510" loading="lazy" decoding="async"></button><figcaption>{cap}</figcaption></figure>' for f, alt, cap in work)
        work_html = f'''<section class="gh-section gh-section-alt" aria-labelledby="work-h"><div class="gh-container">
  <div class="gh-section-head"><p class="gh-eyebrow">Recent work</p><h2 class="gh-h2" id="work-h">{a["work_h"]}</h2></div>
  <div class="gh-work">{figs}<div class="gh-work-cta"><h3 class="gh-h4">Planning a project?</h3><p>Share the scope, location and timeline. We respond within one business day.</p><a class="gh-link" href="/contact/">Request a quote {ARROW}</a></div></div>
</div></section>
'''
    steps_cls = "gh-section" if work else "gh-section gh-section-alt"
    rel_cls = "gh-section gh-section-alt" if work else "gh-section"
    faq = a.get("faq")
    faq_html = ""
    if faq:   # frequently asked questions, between the process and the related services
        faq_cls, rel_cls = rel_cls, steps_cls
        items = "".join(f'<details class="gh-faq-item"><summary>{q}</summary><p>{ans}</p></details>' for q, ans in faq)
        faq_html = f'''<section class="{faq_cls}" aria-labelledby="faq-h"><div class="gh-container"><div class="gh-two-col">
  <div><p class="gh-eyebrow">Questions</p><h2 class="gh-h2" id="faq-h" style="margin-top:16px">Common questions.</h2></div>
  <div class="gh-faq">{items}</div>
</div></div></section>
'''
    rel = f'<a class="gh-link" href="{a["sibling"]}">{_AUD_BY_PATH[a["sibling"]]["name"]} {ARROW}</a>'
    rel += "".join(f'<a class="gh-link" href="{p}">{_SVC_BY_PATH[p]["name"].replace("&","&amp;")} {ARROW}</a>' for p in a["related"])
    rel += f'<a class="gh-link" href="/services/">All services {ARROW}</a>'
    img_ok = os.path.exists(os.path.join(ROOT, "assets", "img", a["img"]))
    photo = (f'<img class="gh-photo-img" src="/assets/img/{a["img"]}" alt="" width="1672" height="941" fetchpriority="high" onerror="this.remove()">' if img_ok else "")
    hero = f'''<section class="gh-hero gh-hero-service gh-inverse gh-on-image">
  <div class="gh-photo" aria-hidden="true">{photo}<div class="gh-hero-veil"></div></div>
  <div class="gh-hero-inner">
    {header("/services/", transparent=True, here=a["path"])}
    <div class="gh-container gh-hero-wrap">
      <div class="gh-hero-main">
        <div class="gh-hero-body">
          <p class="gh-eyebrow">{a["eyebrow"]}</p>
          <h1 class="gh-display">{a["h1"]}</h1>
          <p class="gh-body-lg">{a["short"]}</p>
          <div class="gh-hero-actions"><a class="gh-btn gh-btn-primary" href="/contact/">Request a quote {ARROW}</a></div>
        </div>
      </div>
    </div>
  </div>
</section>'''
    body = f'''{hero}<main id="main">
<section class="gh-section"><div class="gh-container">
  <div class="gh-two-col">
    <div><p class="gh-eyebrow">Overview</p><h2 class="gh-h2" style="margin-top:16px">{a["name"]}.</h2></div>
    <div class="gh-prose"><p class="gh-body-lg">{a["lede"]}</p>
    <p><a class="gh-link" href="/contact/">Request a quote {ARROW}</a></p></div>
  </div>
</div></section>
<section class="gh-section gh-section-alt" aria-labelledby="aud-h"><div class="gh-container">
  <div class="gh-section-head"><p class="gh-eyebrow">{a["cards_eyebrow"]}</p><h2 class="gh-h2" id="aud-h">{a["cards_h"]}</h2></div>
  <ul class="gh-why">{who}</ul>
</div></section>
<section class="gh-section" aria-labelledby="cap-h"><div class="gh-container">
  <div class="gh-section-head"><p class="gh-eyebrow">Scope</p><h2 class="gh-h2" id="cap-h">{a["name"]}, in detail.</h2></div>
  <div class="gh-capabilities is-{len(a["caps"])}">{caps}</div>
</div></section>
{work_html}<section class="{steps_cls}" aria-labelledby="steps-h"><div class="gh-container">
  <div class="gh-section-head"><p class="gh-eyebrow">Our process</p><h2 class="gh-h2" id="steps-h">{a["steps_h"]}</h2></div>
  <ol class="gh-method gh-method-plain gh-timeline is-4" aria-label="{a["steps_h"]}">{steps}</ol>
</div></section>
{faq_html}{more_services(a["path"], rel_cls)}
</main>
{quote_band()}'''
    cat = {"@type":"OfferCatalog","name":a["name"]+" services","itemListElement":[
        {"@type":"Offer","itemOffered":{"@type":"Service","name":t,"description":d}} for t,d,*_ in a["caps"]]}
    ld = '<script type="application/ld+json">' + json.dumps({"@context":"https://schema.org","@type":"Service","name":a["stype"],"serviceType":a["stype"],
        "url":SITE+a["path"],"description":a["desc"],"provider":{"@id":SITE+"/#business"},"areaServed":{"@type":"State","name":"Florida"},
        "audience":{"@type":"Audience","audienceType":a["audience"]},"hasOfferCatalog":cat}, separators=(",",":")) + '</script>\n'
    if faq:
        ld += '<script type="application/ld+json">' + json.dumps({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
            {"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":ans}} for q, ans in faq]}, separators=(",",":")) + '</script>\n'
    page(a["path"], a["title"], a["desc"], (body,), current="/services/", transparent=True, extra_head=ld)

# ---------------------------------------------------------------- PROJECTS
projects_body = f'''<main id="main">
{page_head("Projects", "Selected work.", "Residential and commercial projects, and the finishes that define them.")}
<section class="gh-section gh-section-alt" style="padding-top:64px"><div class="gh-container">
  <div class="gh-projects-grid">
    <a class="gh-project" href="/projects/sample-project/" data-placeholder="project-card">
      <div class="gh-photo">{SLOT}<span class="gh-photo-caption">Photo placeholder</span></div>
      <div class="gh-project-meta"><div><h2 class="gh-h4">Project name</h2><p class="gh-label">Location &middot; Scope</p></div><span class="gh-project-arrow">{ARROW_UR}</span></div>
    </a>
  </div>
  <p class="gh-placeholder-note">Placeholder. Each project needs real photos, a short scope and the right credit (team experience, or the partner company with its authorization).</p>
</div></section>
</main>
{quote_band()}'''
if SHOW_PROJECTS:
    page("/projects/", "Painting & Finishes Projects in Florida | Grand Hill", "Selected residential and commercial painting and finishes projects completed by Grand Hill across Florida.", projects_body, current="/projects/")

project_detail = f'''<main id="main">
<section class="gh-page-head"><div class="gh-container">
  <p class="gh-eyebrow">Project</p><h1 class="gh-h1">Project name</h1>
  <p class="gh-body-lg">Location &middot; Year &middot; Scope</p>
</div></section>
<div class="gh-container" style="padding-bottom:128px">
  <div class="gh-photo" style="aspect-ratio:16/9">{SLOT}<span class="gh-photo-caption">Photo placeholder</span></div>
  <div class="gh-two-col" style="margin-top:64px">
    <ul class="gh-meta-list"><li><span>Client</span><span>To be added</span></li><li><span>Scope</span><span>To be added</span></li><li><span>Credit</span><span>To be added</span></li></ul>
    <div class="gh-prose"><p class="gh-body-lg">Project description: the brief, the finish challenge and the result.</p>
    <p class="gh-placeholder-note">Template page for project details. Duplicate this folder for each project. It is hidden from search engines until it holds real content.</p>
    <p style="margin-top:32px"><a class="gh-link" href="/projects/">All projects {ARROW}</a></p></div>
  </div>
</div>
</main>
{quote_band()}'''
if SHOW_PROJECTS:
    page("/projects/sample-project/", "Project name | Grand Hill", "Project detail template.", project_detail, current="/projects/", noindex=True)

# ---------------------------------------------------------------- ABOUT
about_body = f'''<main id="main" class="gh-about">
<section class="gh-band gh-inverse gh-on-image" style="--band-img:url(/assets/img/about-bg.svg)"><div class="gh-container"><p class="gh-eyebrow">About</p><h1 class="gh-h1">A finishing company built on one standard.</h1><p class="gh-body-lg">Direct, accountable and careful with every surface.</p></div></section>
<section class="gh-section gh-story" aria-labelledby="story-h"><div class="gh-container">
  <div class="gh-two-col">
    <div>{title_block('compass','Our story','Four disciplines. One team.','story-h')}</div>
    <div class="gh-prose">
      <p class="gh-body-lg">Grand Hill brings architecture, engineering, finance and operations into one team, so every project is planned, priced and delivered with the same care.</p>
      <p>We came together in Orlando around one commitment: executing high-quality projects. Each of us owns a part of the work, and together we answer for the result.</p>
    </div>
  </div>
  <ul class="gh-disc" aria-label="What each discipline brings">
    <li>{ico('building','gh-ico gh-ico-line')}<h3>Architecture</h3><p>Experience leading large-scale projects, from design intent to completion.</p></li>
    <li>{ico('gear','gh-ico gh-ico-line')}<h3>Engineering</h3><p>An eye for how a building is built and how finishes perform on it.</p></li>
    <li>{ico('chart','gh-ico gh-ico-line')}<h3>Finance</h3><p>Clear estimates and honest numbers, with no surprises.</p></li>
    <li>{ico('flow','gh-ico gh-ico-line')}<h3>Operations</h3><p>Systems and communication that keep you informed from walkthrough to handoff.</p></li>
  </ul>
</div></section>

<section class="gh-section gh-section-alt" aria-labelledby="how-h"><div class="gh-container">
  <div class="gh-two-col gh-how">
    <figure class="gh-how-photo"><img src="/assets/img/projects/residential-sala-2.webp" alt="Living room with a vaulted ceiling, skylights and a ceiling fan, freshly painted in white" width="1200" height="900" loading="lazy" decoding="async"></figure>
    <div class="gh-prose">{title_block('clipboard','How we work','From walkthrough to handoff.','how-h')}
    <p class="gh-body-lg">Every project is planned, directed and inspected by Grand Hill, from the first walkthrough to the final handoff. We answer for the result.</p>
    <p>You have one point of contact throughout. Scope, finishes and schedule are confirmed in writing before work begins.</p>
    <p><a class="gh-link" href="/contact/">Request a quote {ARROW}</a></p></div>
  </div>
  <ol class="gh-steps">
    <li><h3>{ico('ruler','gh-ico gh-ico-inline')}Scope</h3><p>We walk the site, confirm surfaces, substrates and finish specifications, and note access constraints.</p></li>
    <li><h3>{ico('doc','gh-ico gh-ico-inline')}Estimate</h3><p>A clear written estimate with scope, exclusions and schedule. No surprises in the numbers.</p></li>
    <li><h3>{ico('roller','gh-ico gh-ico-inline')}Execute</h3><p>The work follows a schedule built around your home or business and the people in it.</p></li>
    <li><h3>{ico('search','gh-ico gh-ico-inline')}Inspect</h3><p>We inspect against the specification, correct anything that falls short and hand off.</p></li>
  </ol>
</div></section>

<section class="gh-section" aria-labelledby="team-h"><div class="gh-container">
  <div class="gh-section-head">{title_block('users','Leadership','The people behind Grand Hill.','team-h')}</div>
  <div class="gh-cards-2">
    <article class="gh-person"><span class="gh-mono" aria-hidden="true">JC</span><h3>Julio Canelo</h3><p class="gh-label">Sales &amp; Marketing Manager</p><p>Brings projects and client relationships. Leads safety and supervises work in the field.</p></article>
    <article class="gh-person"><span class="gh-mono" aria-hidden="true">AG</span><h3>Adrian Gerig</h3><p class="gh-label">Business Manager</p><p>Leads administration, project management and client communication.</p></article>
    <article class="gh-person"><span class="gh-mono" aria-hidden="true">SD</span><h3>Servia Dietsch</h3><p class="gh-label">Project Manager</p><p>Architectural background and hands-on experience running large construction projects. Oversees plans, specifications and quality.</p></article>
    <article class="gh-person"><span class="gh-mono" aria-hidden="true">ST</span><h3>Susana Tomasicchio</h3><p class="gh-label">Finance Manager</p><p>Leads finance, budgeting and cost control across every project.</p></article>
  </div>
</div></section>

<section class="gh-section gh-section-alt" aria-labelledby="area-h"><div class="gh-container"><div class="gh-two-col gh-area">
  <div class="gh-prose">
    {title_block('pin','Service area','All of Florida.','area-h')}
    <p class="gh-body-lg">We are based in Central Florida and take on residential and commercial projects across the state.</p>
    <ul class="gh-regions" aria-label="Regions we serve"><li class="is-base">Central Florida <span>our base</span></li><li>North Florida</li><li>Panhandle</li><li>Tampa Bay</li><li>Southwest Florida</li><li>South Florida</li></ul>
    <p>Not sure whether your project is in range? <a href="/contact/" style="color:var(--ink);text-underline-offset:4px;text-decoration-color:var(--accent);text-decoration-thickness:2px">Ask us.</a></p>
  </div>
  <figure class="gh-map"><svg viewBox="0 0 720 696" role="img" aria-labelledby="map-t"><title id="map-t">Map of Florida. Grand Hill serves the whole state and is based in Central Florida.</title>
    <path class="gh-map-land" d="M252 10 L254 17 L258 22 L261 36 L265 40 L509 55 L507 56 L508 61 L510 64 L509 70 L513 77 L525 76 L528 54 L524 46 L525 36 L528 35 L527 33 L531 33 L534 28 L538 29 L541 32 L546 32 L555 37 L571 40 L576 39 L581 42 L580 52 L581 60 L580 62 L583 64 L585 83 L592 118 L597 129 L597 134 L606 161 L626 207 L648 244 L660 262 L665 275 L659 280 L657 285 L657 293 L661 313 L678 350 L690 388 L704 425 L710 448 L710 469 L702 533 L701 555 L699 566 L697 564 L698 560 L696 558 L691 560 L688 569 L686 571 L682 587 L684 590 L683 594 L685 596 L682 600 L680 602 L679 606 L686 603 L694 585 L697 581 L697 585 L680 620 L660 641 L652 647 L652 645 L667 631 L672 616 L670 614 L667 615 L665 613 L663 614 L652 616 L644 620 L638 616 L632 618 L630 621 L621 623 L613 623 L608 619 L605 613 L608 600 L610 600 L609 596 L605 587 L602 583 L602 580 L600 575 L596 572 L594 564 L592 562 L589 564 L586 555 L578 552 L564 542 L560 543 L557 547 L547 522 L545 507 L541 492 L532 482 L528 481 L528 476 L524 474 L524 480 L519 481 L516 465 L512 460 L513 458 L517 459 L520 462 L524 448 L523 440 L521 439 L521 435 L523 434 L522 432 L518 432 L516 435 L513 436 L515 449 L506 452 L504 456 L504 450 L502 445 L488 421 L479 400 L465 382 L460 371 L464 373 L464 375 L469 373 L472 366 L476 364 L481 355 L485 352 L484 350 L489 347 L493 340 L491 333 L484 331 L485 341 L478 339 L480 336 L478 326 L465 320 L466 326 L462 328 L466 332 L471 332 L475 342 L471 346 L470 354 L463 354 L462 357 L464 361 L461 363 L460 360 L461 352 L451 337 L453 321 L450 300 L453 300 L454 316 L457 317 L456 303 L458 300 L464 285 L464 281 L467 277 L469 261 L467 255 L467 250 L463 248 L464 244 L461 234 L465 229 L458 219 L459 216 L457 211 L454 211 L455 208 L455 203 L437 200 L434 205 L432 205 L429 196 L430 192 L421 188 L420 183 L415 173 L410 173 L408 169 L400 165 L399 149 L395 148 L391 145 L387 143 L383 138 L383 134 L378 126 L374 122 L351 110 L342 104 L330 107 L320 104 L320 107 L311 113 L314 122 L313 125 L305 124 L303 122 L295 124 L263 142 L262 142 L264 138 L261 137 L253 144 L241 144 L246 148 L246 152 L252 154 L271 145 L280 138 L281 139 L273 146 L248 157 L232 148 L226 147 L220 150 L216 141 L214 131 L217 127 L217 136 L219 145 L221 147 L224 143 L225 134 L219 125 L213 120 L208 118 L197 108 L188 104 L168 90 L133 76 L102 73 L91 74 L54 80 L41 81 L21 85 L26 83 L23 81 L26 79 L29 72 L35 69 L28 64 L27 59 L32 50 L31 44 L19 37 L18 33 L11 26 L10 24 L14 14 L13 10 Z M546 681 L552 671 L559 667 L567 663 L568 661 L580 655 L593 661 L594 666 L599 670 L597 671 L584 675 L583 673 L574 673 L573 675 L558 682 L546 683 Z M504 459 L506 460 L512 479 L515 482 L521 484 L523 482 L528 484 L523 487 L520 487 L513 483 L511 480 L506 470 L504 463 Z M610 666 L627 658 L629 661 L614 668 Z M528 683 L540 681 L537 685 L532 686 L527 686 Z"/>
    <g class="gh-map-dots" aria-hidden="true"><circle cx="48" cy="71" r="5"/><circle cx="319" cy="68" r="5"/><circle cx="560" cy="80" r="5"/><circle cx="499" cy="151" r="5"/><circle cx="486" cy="328" r="5"/><circle cx="541" cy="465" r="5"/><circle cx="696" cy="556" r="5"/><circle cx="192" cy="98" r="5"/></g>
    <g aria-hidden="true"><circle class="gh-map-halo" cx="586" cy="267" r="26"/><circle class="gh-map-base" cx="586" cy="267" r="9"/></g>
  </svg><figcaption><span class="gh-map-key"><i class="is-base"></i>Our base, Central Florida</span><span class="gh-map-key"><i></i>Projects across the state</span></figcaption></figure>
</div></div></section>
</main>
{quote_band()}'''
page("/about/", "About Grand Hill | Florida Painting & Finishes Contractor", "Meet the team behind Grand Hill, a Florida painting and finishes contractor. See how we work from walkthrough to handoff and where we serve.", about_body, current="/about/")

# ---------------------------------------------------------------- CONTACT
# SMS consent for the Twilio (A2P 10DLC) customer-care campaign. The wording is fixed by the
# campaign registration: change it only together with the registration. The plain text is sent
# with each submission (sms_consent_text) so every record shows exactly what the person agreed to.
SMS_CONSENT_TEXT = ("I agree to receive text messages from Grand Hill about my project, such as scheduling, reminders "
    "and status updates. Message frequency varies. Message and data rates may apply. Reply STOP to opt out or HELP "
    "for help. Consent is not a condition of any purchase. See our Privacy Policy and Terms.")
SMS_CONSENT_HTML = SMS_CONSENT_TEXT.replace("Privacy Policy",
    '<a href="/privacy/" target="_blank" rel="noopener">Privacy Policy</a>').replace("and Terms.",
    'and <a href="/terms/" target="_blank" rel="noopener">Terms</a>.')

def field(id_, label, kind="text", req=False, span2=False, autocomplete="", placeholder=""):
    r = ' <span class="req" aria-hidden="true">*</span>' if req else ""
    reqa = " required" if req else ""
    ac = f' autocomplete="{autocomplete}"' if autocomplete else ""
    ph = f' placeholder="{placeholder}"' if placeholder else ""
    return f'''<div class="gh-field{' gh-span-2' if span2 else ''}"><label class="gh-field-label" for="{id_}">{label}{r}</label>
<input class="gh-input" id="{id_}" name="{id_}" type="{kind}"{reqa}{ac}{ph}></div>'''

contact_body = f'''<main id="main">
<section class="gh-band gh-band-sm gh-inverse gh-on-image" style="--band-img:url(/assets/img/contact-bg.svg)"><div class="gh-container"><p class="gh-eyebrow">Contact</p><h1 class="gh-h1">Request a quote.</h1><p class="gh-body-lg">Tell us about the project. We respond within one business day.</p></div></section>
<section class="gh-section gh-section-alt gh-contact-section"><div class="gh-container"><div class="gh-contact">
  <div class="gh-form-card">
    <h2 class="gh-h3">Tell us about the project</h2>
    <p class="gh-form-intro">Six quick fields. We reply within one business day.</p>
    <form id="quote-form" class="gh-form" name="quote" method="POST" action="/thank-you/" data-netlify="true" netlify-honeypot="bot-field" novalidate>
      <input type="hidden" name="form-name" value="quote">
      <p class="gh-hp" aria-hidden="true"><label>Leave this field empty <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
      {field("name", "Name", req=True, autocomplete="name")}
      {field("email", "Email", "email", req=True, autocomplete="email")}
      {field("phone", "Mobile phone (optional)", "tel", autocomplete="tel")}
      <div class="gh-field"><label class="gh-field-label" for="service">Service <span class="req" aria-hidden="true">*</span></label>
        <select class="gh-select" id="service" name="service" required><option value="">Select a service</option><option>Residential painting</option><option>Commercial painting</option><option>Finishes and surface care</option><option>Interiors and flooring</option><option>Other</option><option>Not sure yet</option></select></div>
      {field("location", "Project city", req=True, span2=True, autocomplete="address-level2", placeholder="City, Florida")}
      <div class="gh-field gh-span-2"><label class="gh-field-label" for="details">Project details <span class="req" aria-hidden="true">*</span></label>
        <textarea class="gh-textarea" id="details" name="details" required placeholder="Company (if any), what needs to be done, approximate size and timeline."></textarea>
        <p class="gh-help">Plans or specifications help, but are not needed to start.</p></div>
      <div class="gh-field gh-span-2 gh-sms-consent"><label class="gh-consent" for="sms_consent"><input type="checkbox" id="sms_consent" name="sms_consent" value="yes"><span>{SMS_CONSENT_HTML}</span></label>
        <input type="hidden" name="sms_consent_at" value="">
        <input type="hidden" name="sms_consent_text" value="{SMS_CONSENT_TEXT}"></div>
      <div class="gh-span-2"><button class="gh-btn gh-btn-primary" type="submit">Send request {ARROW}</button><div id="form-status" class="gh-form-status" aria-live="polite"></div></div>
    </form>
    <div id="form-success" class="gh-form-success" role="status" tabindex="-1" hidden>{CHECK}<div><strong>Request received.</strong><p>Thank you. We will respond within one business day.</p></div></div>
  </div>
  <aside class="gh-contact-side" aria-label="Contact details">
    <div class="gh-side-photo"><img src="/assets/img/contact-walkthrough.webp" alt="Clipboard and tape measure on a porch ledge overlooking a front lawn" width="800" height="450" loading="lazy" decoding="async"></div>
    <h2 class="gh-h4">What happens next</h2>
    <ol class="gh-next">
      <li><strong>We review your request.</strong> You hear from us within one business day.</li>
      <li><strong>We walk the site.</strong> We confirm surfaces, access and finish specifications.</li>
      <li><strong>You receive a written estimate.</strong> Scope, exclusions and schedule, in writing.</li>
    </ol>
    <h2 class="gh-h4">Direct contact</h2>
    <dl>
      {('<dt class="gh-label">Phone</dt><dd><a class="gh-soc-link" href="tel:' + PHONE_TEL + '">' + SOC["phone"] + PHONE + "</a></dd>") if PHONE else ""}
      <dt class="gh-label">Email</dt><dd><a class="gh-soc-link" href="mailto:{EMAIL}">{SOC["mail"]}{EMAIL}</a></dd>
      <dt class="gh-label">Follow</dt><dd class="gh-side-social">{('<a class="gh-soc-link" href="' + INSTAGRAM + '" target="_blank" rel="noopener">' + SOC["instagram"] + 'Instagram</a>') if INSTAGRAM else ""}{('<a class="gh-soc-link" href="' + FACEBOOK + '" target="_blank" rel="noopener">' + SOC["facebook"] + 'Facebook</a>') if FACEBOOK else ""}{('<a class="gh-soc-link" href="' + YELP + '" target="_blank" rel="noopener">' + SOC["yelp"] + 'Yelp</a>') if YELP else ""}</dd>
      <dt class="gh-label">Service area</dt><dd>Florida, commercial and residential</dd>
    </dl>
  </aside>
</div></div></section>
</main>'''
page("/contact/", "Request a Painting Quote in Florida | Grand Hill", "Request a quote for a commercial or residential painting or finishes project in Florida. Grand Hill responds within one business day.", contact_body, current="/contact/")

thanks = f'''<main id="main">
{page_head("Thank you", "Request received.", "Thank you. We will respond within one business day.")}
<div class="gh-container" style="padding-bottom:128px"><a class="gh-link" href="/">Back to home {ARROW}</a></div>
</main>'''
page("/thank-you/", "Thank you | Grand Hill", "Your request has been received.", thanks, noindex=True)

# ---------------------------------------------------------------- INSIGHTS (built, hidden at launch)
insights = f'''<main id="main">
{page_head("Insights", "Insights.", "Notes on finishes, coatings and project planning.")}
<div class="gh-container" style="padding-bottom:128px"><div class="gh-empty"><h2 class="gh-h4">No articles yet.</h2>
<p class="gh-muted">This section is built but hidden at launch: it is not linked in the navigation or the sitemap, and it is marked noindex. To publish it, add the link to the header and footer, remove the noindex tag and add the URL to sitemap.xml.</p></div></div>
</main>'''
page("/insights/", "Insights | Grand Hill", "Insights from Grand Hill on finishes and coatings.", insights, noindex=True)

# ---------------------------------------------------------------- 404
nf = f'''<main id="main">
{page_head("404", "Page not found.", "The page you are looking for does not exist or has moved.")}
<div class="gh-container" style="padding-bottom:128px"><a class="gh-link" href="/">Back to home {ARROW}</a></div>
</main>'''
page("/404.html", "Page not found | Grand Hill", "Page not found.", nf, noindex=True)


# ---------------------------------------------------------------- PRIVACY
LEGAL_UPDATED = "December 15, 2026"         # "Last updated" date on /privacy/ and /terms/
ADDRESS = "8430 Kelsall Dr, Orlando, FL 32832"   # mailing address shown on /privacy/ and /terms/
privacy = f'''<main id="main">
{page_head("Legal", "Privacy Policy", "How Grand Hill, LLC handles the information you share with us. Last updated " + LEGAL_UPDATED + ".")}
<section class="gh-section"><div class="gh-container"><div class="gh-prose gh-legal-doc">
<h2 class="gh-h3">Who we are</h2>
<p>This website is operated by Grand Hill, LLC ("Grand Hill", "we", "us"), a Florida company based in the Orlando area. You can reach us at <a class="gh-link" href="mailto:{EMAIL}">{EMAIL}</a>{(" or " + PHONE) if PHONE else ""}, or by mail at {ADDRESS}.</p>

<h2 class="gh-h3">What we collect</h2>
<p><strong>Information you send us.</strong> When you request a quote, we receive your name, email address, project city, the service you are asking about, your project details, and your mobile phone number if you choose to give it. We use it to respond to your request, prepare an estimate and manage the project if you hire us.</p>
<p><strong>Text message consent.</strong> If you tick the text message box on our quote form, we also record that you agreed, the date and time you agreed, and the exact consent wording you saw. We keep this record to show that you asked to receive texts from us.</p>
<p><strong>Mailing list.</strong> If you sign up on one of our business card pages, we receive your name, email address, company if you give it, and which page you signed up from. We use it only to send occasional emails about our projects and availability, and only if you checked the consent box. Every email lets you unsubscribe, and you can also ask us to remove you by emailing <a class="gh-link" href="mailto:{EMAIL}">{EMAIL}</a>.</p>
<p><strong>Information collected automatically.</strong> We use Google Analytics to understand how the site is used. It records things like the pages you visit, approximate location (city level), device and browser type, and how you arrived at the site. It uses cookies or similar technologies to do this. We do not use it to identify you personally.</p>
<p><strong>Technical logs.</strong> Our hosting provider keeps standard server logs, such as IP address and request time, for security and reliability.</p>

<h2 class="gh-h3" id="messages">Messages on Facebook and Instagram</h2>
<p>When you send a message to the Grand Hill Facebook Page (Messenger) or to @grandhillcorp on Instagram, Meta shares with us your message, the time it was sent, the type of any attachment (for example, an image), and the name and username shown on your profile. We store this in our internal customer management system so our team can follow up on your request, prepare an estimate and keep a record of the conversation. Our replies to you are stored with it, together with the name of the team member who sent them. Only Grand Hill staff can see this information. We do not use your messages for advertising, and we do not sell them or share them with anyone else.</p>
<p><strong>Deleting your data.</strong> To have us delete the messages and profile information we received from Facebook or Instagram, send a message saying "delete my data" to our Facebook Page or Instagram account, or email <a class="gh-link" href="mailto:{EMAIL}">{EMAIL}</a> with your name and the account you wrote from. We will delete it from our systems within 30 days and confirm through the same channel. Your messages also remain in your own Messenger or Instagram inbox, which Meta controls.</p>

<h2 class="gh-h3" id="sms">SMS and text messages</h2>
<p>If you agree to receive text messages, we use your mobile number only to send customer care messages about your project, such as scheduling, appointment reminders, project status updates and answers to your questions. We do not send marketing texts. Message frequency varies. Message and data rates may apply. Reply STOP to any message to opt out, or HELP for help. Giving consent is not a condition of any purchase. Our text messages are sent through Twilio, which processes your number and messages only to deliver them for us. See the SMS Terms section of our <a class="gh-link" href="/terms/#sms">Terms &amp; Conditions</a> for details.</p>
<p>We do not sell or share your SMS opt-in data or personal information with third parties for marketing purposes. No mobile information will be shared with third parties or affiliates for marketing or promotional purposes. Text messaging originator opt-in data and consent will not be shared with any third parties.</p>

<h2 class="gh-h3">How we use it</h2>
<p>We use the information to answer your inquiry, provide estimates and services, operate and improve the website, keep it secure, and meet legal and accounting obligations. We do not sell your personal information, and we do not use it for advertising profiles.</p>

<h2 class="gh-h3">Who we share it with</h2>
<p>We share information only with service providers that help us run the site and handle your request, such as website hosting and form processing (Netlify), our customer records database (Supabase), text message delivery (Twilio), analytics (Google), email, and Meta, which delivers the messages you send us on Facebook or Instagram and our replies. We may also share what is needed to carry out your project, and where required by law. These providers may only use the information for the services they perform for us.</p>

<h2 class="gh-h3">Cookies and analytics choices</h2>
<p>You can block or delete cookies in your browser settings, and you can opt out of Google Analytics with the <a class="gh-link" href="https://tools.google.com/dlpage/gaoptout" target="_blank" rel="noopener">Google Analytics opt-out browser add-on</a>. The site works the same way if you do.</p>

<h2 class="gh-h3">How we store it</h2>
<p>Quote requests, consent records and project information are stored with the service providers listed above, in their secure, access-controlled systems, and in our internal customer management system. Only Grand Hill staff who need the information to serve you can access it.</p>

<h2 class="gh-h3">How long we keep it</h2>
<p>We keep quote requests and project records for as long as needed to respond to you, complete any work and meet business and legal requirements, and then delete or anonymize them. Analytics data is kept for the period set in our Google Analytics account.</p>

<h2 class="gh-h3">Your choices</h2>
<p>You can ask us to tell you what personal information we hold about you, correct it, or delete it, by emailing <a class="gh-link" href="mailto:{EMAIL}">{EMAIL}</a>. We will respond within a reasonable time.</p>

<h2 class="gh-h3">Security</h2>
<p>The site is served over HTTPS and we limit access to the information you send us. No method of transmission or storage is completely secure, so we cannot guarantee absolute security.</p>

<h2 class="gh-h3">Children</h2>
<p>This site is intended for adults and businesses. We do not knowingly collect information from children under 13.</p>

<h2 class="gh-h3">Other websites</h2>
<p>Our pages link to other sites, such as Instagram and Facebook. Their privacy practices are their own, and this policy does not cover them.</p>

<h2 class="gh-h3">Changes to this policy</h2>
<p>If we change this policy, we will post the new version on this page and update the date above.</p>

<h2 class="gh-h3">Contact</h2>
<p>Questions about this policy? Email <a class="gh-link" href="mailto:{EMAIL}">{EMAIL}</a>{(", call " + PHONE) if PHONE else ""} or write to Grand Hill, LLC, {ADDRESS}.</p>
</div></div></section>
</main>'''
page("/privacy/", "Privacy Policy | Grand Hill", "How Grand Hill, LLC collects, uses and protects the information you share through this website.", privacy)

# ---------------------------------------------------------------- TERMS
terms = f'''<main id="main">
{page_head("Legal", "Terms &amp; Conditions", "The terms and conditions that apply when you use this website or our text messages. Last updated " + LEGAL_UPDATED + ".")}
<section class="gh-section"><div class="gh-container"><div class="gh-prose gh-legal-doc">
<h2 class="gh-h3">About these terms</h2>
<p>These Terms &amp; Conditions apply to grandhillcorp.com and to the text messages described below. They are offered by Grand Hill, LLC ("Grand Hill", "we", "us"), a Florida company based in the Orlando area. By using the site or agreeing to receive our text messages, you accept these terms. Our <a class="gh-link" href="/privacy/">Privacy policy</a> explains how we handle your information.</p>

<h2 class="gh-h3">Quotes and project work</h2>
<p>Requesting a quote through this site does not create a contract. Estimates are based on the information available at the time and are confirmed after a site walkthrough. Any project is governed by the written estimate or agreement we sign with you, which takes precedence over this website.</p>

<h2 class="gh-h3" id="sms">SMS Terms</h2>
<p><strong>Program description.</strong> Grand Hill sends customer care text messages to people who agree to receive them, for example by ticking the text message box on our quote form. Messages are about your project: scheduling, appointment reminders, project status updates and answers to your questions. We do not send marketing texts.</p>
<p><strong>Message frequency.</strong> Message frequency varies with the stage of your project.</p>
<p><strong>Costs.</strong> Message and data rates may apply, according to your mobile plan.</p>
<p><strong>Opting out.</strong> Reply STOP to any message to stop receiving texts. We will send one message confirming that you have been unsubscribed, and then no more texts unless you opt in again. You can also opt out by emailing <a class="gh-link" href="mailto:{EMAIL}">{EMAIL}</a>.</p>
<p><strong>Help.</strong> Reply HELP to any message for help, or contact us at <a class="gh-link" href="mailto:{EMAIL}">{EMAIL}</a>{(" or " + PHONE) if PHONE else ""}.</p>
<p><strong>Consent.</strong> Agreeing to receive text messages is not a condition of any purchase.</p>
<p><strong>Carriers.</strong> Mobile carriers are not liable for delayed or undelivered messages.</p>
<p><strong>Privacy.</strong> We do not sell or share your SMS opt-in data or personal information with third parties for marketing purposes. See our <a class="gh-link" href="/privacy/#sms">Privacy policy</a>.</p>

<h2 class="gh-h3">Using this website</h2>
<p>You may use this site to learn about our services and contact us. Please do not misuse it, for example by sending spam through our forms or trying to interfere with how it works.</p>

<h2 class="gh-h3">Content</h2>
<p>The text, design and logo on this site belong to Grand Hill, LLC. Photos and illustrations show the kind of work and settings we serve and may not depict a specific Grand Hill project. You may not copy or reuse site content for commercial purposes without our permission.</p>

<h2 class="gh-h3">No warranties on site content</h2>
<p>We keep the site accurate and up to date, but it is provided "as is" for general information. Service availability, timelines and pricing are confirmed only in a written estimate.</p>

<h2 class="gh-h3">Limitation of liability</h2>
<p>To the extent allowed by law, Grand Hill is not liable for indirect or consequential damages arising from use of this website or our text messages. This does not limit any rights you have under a signed project agreement.</p>

<h2 class="gh-h3">Governing law</h2>
<p>These terms are governed by the laws of the State of Florida.</p>

<h2 class="gh-h3">Changes</h2>
<p>We may update these terms. The new version will be posted on this page with a new date.</p>

<h2 class="gh-h3">Contact</h2>
<p>Grand Hill, LLC, {ADDRESS}. Email <a class="gh-link" href="mailto:{EMAIL}">{EMAIL}</a>{(" or call " + PHONE) if PHONE else ""}.</p>
</div></div></section>
</main>'''
page("/terms/", "Terms & Conditions | Grand Hill", "Terms and conditions for grandhillcorp.com and the Grand Hill customer care text messaging program.", terms)

# ---------------------------------------------------------------- BUSINESS CARDS (/card/<slug>, noindex, not in sitemap)
# People and the shared main line live in tools/cards.json. QR codes: tools/make-qr.py.
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cards.json")) as f:
    CARDS = json.load(f)

def _digits(phone):
    d = re.sub(r"\D", "", phone)
    return d if len(d) == 11 else "1" + d          # US numbers: country code 1

def _utm(path, slug):
    return f"{path}?utm_source=business-card&amp;utm_medium=qr&amp;utm_campaign={slug}"

def _vesc(s):
    return s.replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;")

PHOTO_MAX_KB = 40   # keeps the .vcf small enough to open quickly on mobile data

def card_photo_file(p):
    """Optional photo: a square JPEG under /assets/img/team/. Used on the page and inside the vCard."""
    rel = p.get("photo")
    if not rel:
        return None
    f = os.path.join(ROOT, rel.lstrip("/"))
    if not rel.startswith("/assets/img/team/") or not rel.lower().endswith((".jpg", ".jpeg")):
        sys.exit(f"cards.json: photo for {p['slug']} must be a .jpg under /assets/img/team/ (got {rel})")
    if not os.path.exists(f):
        sys.exit(f"cards.json: photo for {p['slug']} not found: {rel}")
    with open(f, "rb") as fh:
        data = fh.read()
    if data[:3] != b"\xff\xd8\xff":
        sys.exit(f"cards.json: photo for {p['slug']} is not a JPEG file: {rel}")
    if len(data) > PHOTO_MAX_KB * 1024:
        sys.exit(f"cards.json: photo for {p['slug']} is {len(data) // 1024} KB; keep it under {PHOTO_MAX_KB} KB (300x300, quality 80)")
    return data

def _vfold(line):
    """vCard lines longer than 75 characters continue on the next line after a single space."""
    out = [line[:75]]
    line = line[75:]
    while line:
        out.append(" " + line[:74]); line = line[74:]
    return "\r\n".join(out)

def vcard(p, main_line):
    lines = ["BEGIN:VCARD", "VERSION:3.0",
             f"N:{_vesc(p['family'])};{_vesc(p['given'])};;;",
             f"FN:{_vesc(p['given'] + ' ' + p['family'])}",
             "ORG:Grand Hill\\, LLC",
             f"TITLE:{_vesc(p['title'])}",
             f"TEL;TYPE=CELL:+{_digits(p['mobile'])}"]
    if main_line:
        lines.append(f"TEL;TYPE=WORK,VOICE:+{_digits(main_line)}")
    lines += [f"EMAIL;TYPE=INTERNET,WORK:{p['email']}", f"URL:{SITE}"]
    photo = card_photo_file(p)
    if photo:
        lines.append(_vfold("PHOTO;ENCODING=b;TYPE=JPEG:" + base64.b64encode(photo).decode("ascii")))
    lines.append("END:VCARD")
    return "\r\n".join(lines) + "\r\n"

CARD_ICO = {
 "save": '<path d="M12 4v11M7 10l5 5 5-5"/><path d="M5 20h14"/>',
 "call": '<path d="M6.5 3.5h3l1.5 4-2 1.5a11 11 0 005.5 5.5l1.5-2 4 1.5v3a2 2 0 01-2 2A16 16 0 014.5 5.5a2 2 0 012-2z"/>',
 "email": '<rect x="3" y="5.5" width="18" height="13" rx="1"/><path d="M3.5 7l8.5 6 8.5-6"/>',
 "whatsapp": '<path d="M4 20l1.3-4A8 8 0 1112 20a8 8 0 01-4-1.1z"/><path d="M9.2 8.6c.3-.4.8-.4 1 0l.7 1.5-.6.8a5 5 0 002.8 2.8l.8-.6 1.5.7c.4.2.4.7 0 1-1.6 1.6-6.9-3.6-6.2-6.2z"/>',
}
def card_ico(name):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">{CARD_ICO[name]}</svg>'

CARD_CSS = """
.gh-card{max-width:480px;margin:0 auto;padding:24px 20px 0}
.gh-card-logo{display:inline-block}
.gh-card-logo img{width:151px;height:32px}
.gh-card-id{padding:40px 0 32px}
.gh-card-id.has-photo{display:grid;grid-template-columns:72px 1fr;gap:16px;align-items:center}
.gh-card-photo{width:72px;height:72px;object-fit:cover;background:var(--surface-alt)}
.has-photo .gh-card-name{font-size:32px;line-height:1.1;letter-spacing:-.02em}
.has-photo .gh-label{margin-top:8px}
.gh-card-name{font-size:40px;line-height:1.08;letter-spacing:-.025em}
.gh-card-id .gh-label{margin-top:12px}
.gh-card-save{width:100%;height:56px;font-size:14px}
.gh-card-save svg{width:20px;height:20px}
.gh-card-quick{list-style:none;margin:12px 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(0,1fr));gap:12px}
.gh-card-quick a{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;height:72px;padding:0 4px;border:1px solid var(--ink);color:var(--ink);text-decoration:none;font-size:12px;font-weight:600;letter-spacing:.14em;text-transform:uppercase;transition:background-color .15s ease,color .15s ease}
.gh-card-quick a:hover{background:var(--ink);color:var(--surface)}
.gh-card-quick svg{width:22px;height:22px;stroke:currentColor;fill:none;stroke-width:1.5;stroke-linejoin:round;stroke-linecap:round}
.gh-card-main{margin:16px 0 0;font-size:15px;color:var(--ink-muted)}
.gh-card-main a{color:var(--ink);text-underline-offset:3px}
.gh-card-quote{margin:32px 0 0}
.gh-card-sub{margin:48px -20px 0;padding:40px 20px;background:var(--surface-alt)}
.gh-card-sub .gh-h3{margin:0 0 8px}
.gh-card-sub > p{margin:0 0 24px;color:var(--ink-muted)}
.gh-card-sub .gh-form{grid-template-columns:1fr;gap:20px}
.gh-card-sub .gh-input{width:100%}
.gh-consent{display:flex;gap:12px;align-items:flex-start;font-size:15px;line-height:1.5;cursor:pointer}
.gh-consent input{flex:none;width:22px;height:22px;margin:1px 0 0;accent-color:var(--charcoal)}
.gh-consent-note{margin:0;font-size:14px;color:var(--ink-muted)}
.gh-consent-note a{color:var(--ink);text-underline-offset:3px}
.gh-card-sub .gh-btn{width:100%}
.gh-card-sub form[hidden]{display:none}
.gh-card-done{display:none}
.gh-card-done:focus{outline:none}
.gh-card-done:target,.gh-card-done.is-on{display:flex}
.gh-card-err{margin:0;color:var(--danger);font-size:14px}
.gh-card-foot{padding:32px 0 40px;font-size:14px;color:var(--ink-muted);display:flex;flex-wrap:wrap;gap:4px 16px}
.gh-card-foot a{color:var(--ink);text-underline-offset:3px}
.gh-hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
.gh-vh{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
"""

CARD_JS = """(function(){var f=document.getElementById('sub-form');if(!f)return;var d=document.getElementById('subscribed'),e=document.getElementById('sub-err');
f.elements.page.value=location.pathname;
f.addEventListener('submit',function(ev){if(!window.fetch)return;ev.preventDefault();e.hidden=true;var b=f.querySelector('button');b.disabled=true;
fetch('/',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams(new FormData(f)).toString()})
.then(function(r){if(!r.ok)throw 0;f.hidden=true;d.classList.add('is-on');d.focus();if(window.dataLayer)dataLayer.push({event:'card_subscribe',card:f.elements.source.value});})
.catch(function(){e.hidden=false;b.disabled=false;});});
var s=document.getElementById('save');if(s)s.addEventListener('click',function(){if(window.dataLayer)dataLayer.push({event:'card_save_contact',card:f.elements.source.value});});})();"""

def card_page(p, main_line):
    slug, name = p["slug"], p["given"] + " " + p["family"]
    path = f"/card/{slug}"
    e = lambda s: html.escape(s, quote=True)
    # alt is empty on purpose: the name is right next to the photo
    photo = (f'<img class="gh-card-photo" src="{e(p["photo"])}" alt="" width="72" height="72" fetchpriority="high">'
             if card_photo_file(p) else "")
    first = e(p["given"])
    quick = (f'<li><a href="tel:+{_digits(p["mobile"])}">{card_ico("call")}Call<span class="gh-vh"> {first}</span></a></li>'
             f'<li><a href="mailto:{e(p["email"])}">{card_ico("email")}Email<span class="gh-vh"> {first}</span></a></li>')
    if p.get("whatsapp"):
        quick += f'<li><a href="https://wa.me/{_digits(p["mobile"])}">{card_ico("whatsapp")}WhatsApp<span class="gh-vh"> {first}</span></a></li>'
    main = (f'<p class="gh-card-main">Main office: <a href="tel:+{_digits(main_line)}">{e(main_line)}</a></p>') if main_line else ""
    title = f"{name}, {p['title']} | Grand Hill"
    doc = f'''<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
{gtag_snippet(path)}<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(f"Save the contact details of {name}, {p['title']} at Grand Hill, LLC. Painting, finishes and flooring across Florida.")}">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#262B33">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preload" as="style" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@300;400&family=Inter:wght@400;600&display=swap" onload="this.onload=null;this.rel='stylesheet'">
<noscript><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@300;400&family=Inter:wght@400;600&display=swap"></noscript>
<link rel="stylesheet" href="/assets/css/tokens.css">
<link rel="stylesheet" href="/assets/css/components.css">
<style>{CARD_CSS.strip()}</style>
</head>
<body class="gh">
<main class="gh-card">
  <a class="gh-card-logo" href="{_utm("/", slug)}"><img src="/assets/logo/grand-hill-logo-primary.svg" alt="Grand Hill, home page" width="151" height="32"></a>
  <section class="gh-card-id{' has-photo' if photo else ''}" aria-labelledby="card-name">
    {photo}<div><h1 class="gh-h1 gh-card-name" id="card-name">{e(name)}</h1>
    <p class="gh-label">{e(p["title"])}</p></div>
  </section>
  <section aria-label="Contact {first}">
    <a class="gh-btn gh-btn-primary gh-card-save" id="save" href="/card/{slug}.vcf">{card_ico("save")}Save contact</a>
    <ul class="gh-card-quick">{quick}</ul>
    {main}
    <p class="gh-card-quote"><a class="gh-link" href="{_utm("/contact/", slug)}">Request a quote {ARROW}</a></p>
  </section>
  <section class="gh-card-sub" aria-labelledby="sub-h">
    <h2 class="gh-h3" id="sub-h">Stay in touch</h2>
    <p>Project updates and news from Grand Hill. Unsubscribe anytime.</p>
    <form id="sub-form" class="gh-form" name="card-subscribe" method="POST" action="{path}#subscribed" data-netlify="true" netlify-honeypot="bot-field">
      <input type="hidden" name="form-name" value="card-subscribe">
      <input type="hidden" name="source" value="{slug}">
      <input type="hidden" name="page" value="{path}">
      <p class="gh-hp" aria-hidden="true"><label>Leave this field empty <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
      <div class="gh-field"><label class="gh-field-label" for="sub-name">Name <span class="req" aria-hidden="true">*</span></label><input class="gh-input" id="sub-name" name="name" type="text" required autocomplete="name"></div>
      <div class="gh-field"><label class="gh-field-label" for="sub-email">Email <span class="req" aria-hidden="true">*</span></label><input class="gh-input" id="sub-email" name="email" type="email" required autocomplete="email"></div>
      <div class="gh-field"><label class="gh-field-label" for="sub-company">Company (optional)</label><input class="gh-input" id="sub-company" name="company" type="text" autocomplete="organization"></div>
      <label class="gh-consent"><input type="checkbox" name="consent" value="yes" required>I agree to receive occasional emails from Grand Hill. Unsubscribe anytime.</label>
      <p class="gh-consent-note">See our <a href="{_utm("/privacy/", slug)}">privacy policy</a>.</p>
      <button class="gh-btn gh-btn-secondary" type="submit">Sign up</button>
      <p class="gh-card-err" id="sub-err" role="alert" hidden>That did not go through. Please try again.</p>
    </form>
    <div id="subscribed" class="gh-form-success gh-card-done" role="status" tabindex="-1">{CHECK}<div><strong>You are on the list.</strong><p>Thank you. We'll be in touch.</p></div></div>
  </section>
  <footer class="gh-card-foot"><a href="{_utm("/", slug)}">grandhillcorp.com</a><span>Serving Florida</span><span>Grand Hill, LLC</span><a href="{_utm("/privacy/", slug)}">Privacy Policy</a><a href="{_utm("/terms/", slug)}">Terms &amp; Conditions</a></footer>
</main>
<script>{CARD_JS}</script>
</body>
</html>
'''
    os.makedirs(os.path.join(ROOT, "card"), exist_ok=True)
    with open(os.path.join(ROOT, "card", f"{slug}.html"), "w") as f:
        f.write(doc)
    with open(os.path.join(ROOT, "card", f"{slug}.vcf"), "w", newline="") as f:
        f.write(vcard(p, main_line))

for _p in CARDS["people"]:
    card_page(_p, CARDS.get("main_line", "").strip())

# ---------------------------------------------------------------- robots + sitemap
urls = ["/", "/services/"] + [x["path"] for x in ALL] + (["/projects/"] if SHOW_PROJECTS else []) + ["/about/", "/contact/", "/privacy/", "/terms/"]
with open(os.path.join(ROOT, "sitemap.xml"), "w") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{datetime.date.today().isoformat()}</lastmod></url>\n" for u in urls) + "</urlset>\n")
with open(os.path.join(ROOT, "robots.txt"), "w") as f:
    f.write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
print("ok")
