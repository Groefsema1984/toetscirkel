# -*- coding: utf-8 -*-
"""De huisstijl van ToetsCirkel: één menubalk, één kleurenset en één voetregel voor alle onderdelen.

De kleuren komen uit het logo (scripts/ToetsCirkel.app): een diep nachtblauw-paarse achtergrond met een
ring van zeven kleuren. Elk onderdeel heeft één eigen ringkleur als accent; verder is alles rustig indigo.
Dit bestand verandert niets aan de apps zelf: koppeling.py en portaal.py voegen de stijl en de voetregel
in elke pagina in. De oude, losse stijlbladen blijven werken als een app los wordt gestart.
"""
from __future__ import annotations

import re
from datetime import date

EIGENAAR = "Sander Groefsema"

# Kleuren uit het logo.
NACHT, PAARS = "#1e195b", "#351363"
RING = {"geel": "#fdd218", "oranje": "#ff8b18", "roze": "#f54e9e", "violet": "#a556ec",
        "blauw": "#258efb", "lucht": "#2abcf8", "groen": "#52ce7a"}
ACCENT = {"construeren": RING["blauw"], "evalueren": RING["violet"], "oefenen": RING["groen"],
          "itembank": RING["oranje"], "start": RING["lucht"]}

LETTER = "-apple-system, BlinkMacSystemFont, 'SF Pro Text', 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"


def _logo(maat: int = 22) -> str:
    """Het logo in het klein: de ring in zeven kleuren met een witte T, als inline SVG (geen extra bestand nodig)."""
    kleuren = [RING[k] for k in ("geel", "oranje", "roze", "violet", "blauw", "lucht", "groen")]
    r, omtrek = 9.0, 2 * 3.14159265 * 9.0
    deel = omtrek / len(kleuren)
    bogen = "".join(
        f'<circle cx="12" cy="12" r="{r}" fill="none" stroke="{k}" stroke-width="4.2" '
        f'stroke-dasharray="{deel - 1.1:.2f} {omtrek:.2f}" stroke-dashoffset="{-i * deel:.2f}" '
        f'transform="rotate(-12 12 12)"/>' for i, k in enumerate(kleuren))
    return (f'<svg class="tc-logo" width="{maat}" height="{maat}" viewBox="0 0 24 24" aria-hidden="true">{bogen}'
            f'<path d="M8.2 8.4h7.6v1.9h-2.75V16h-2.1v-5.7H8.2z" fill="#fff"/></svg>')


MENU_STIJL = (
    "<style>"
    "#toetscirkel-menu{all:initial;box-sizing:border-box;display:flex;align-items:center;gap:2px;padding:0 18px;height:46px;"
    f"background:linear-gradient(90deg,{NACHT} 0%,#24196a 55%,{PAARS} 100%);"
    f"font:500 14px/1 {LETTER};position:relative;z-index:2147483000;"
    "box-shadow:0 1px 0 rgba(0,0,0,.08)}"
    "#toetscirkel-menu::after{content:'';position:absolute;left:0;right:0;bottom:0;height:2px;opacity:.9;"
    f"background:linear-gradient(90deg,{RING['lucht']},{RING['blauw']},{RING['violet']},{RING['roze']},"
    f"{RING['oranje']},{RING['geel']},{RING['groen']})}}"
    "#toetscirkel-menu a{all:unset;box-sizing:border-box;cursor:pointer;color:rgba(255,255,255,.78);padding:8px 12px;"
    "border-radius:8px;display:inline-flex;align-items:center;gap:8px;transition:background .15s,color .15s}"
    "#toetscirkel-menu a:hover{background:rgba(255,255,255,.09);color:#fff}"
    "#toetscirkel-menu a:focus-visible{outline:2px solid #fff;outline-offset:1px}"
    "#toetscirkel-menu a.tc-hier{background:rgba(255,255,255,.15);color:#fff;font-weight:600}"
    "#toetscirkel-menu .tc-stip{width:7px;height:7px;border-radius:50%;flex:none}"
    "#toetscirkel-menu a.tc-merk{color:#fff;font-weight:700;font-size:15px;letter-spacing:-.01em;margin-right:14px;"
    "padding-left:6px;gap:9px}"
    "#toetscirkel-menu a.tc-merk.tc-hier{background:transparent}"
    "#toetscirkel-menu .tc-logo{display:block;flex:none}"
    "@media (max-width:640px){#toetscirkel-menu{padding:0 8px;overflow-x:auto}#toetscirkel-menu a{padding:8px 9px}"
    "#toetscirkel-menu a.tc-merk{margin-right:4px}#toetscirkel-menu .tc-merknaam{display:none}}"
    "@media print{#toetscirkel-menu{display:none}}"
    "</style>"
)


def menu_link(pad: str, naam: str, uitleg: str, hier: bool, stip: str) -> str:
    klasse = ' class="tc-hier"' if hier else ""
    huidig = ' aria-current="page"' if hier else ""
    return (f'<a href="{pad}"{klasse}{huidig} title="{uitleg}"><span class="tc-stip" style="background:{stip}"></span>'
            f'{naam}</a>')


def merk_link(hier: bool) -> str:
    return (f'<a href="/" class="tc-merk{" tc-hier" if hier else ""}" title="Startpagina">{_logo()}'
            f'<span class="tc-merknaam">toetscirkel</span></a>')


# De stijl voor de inhoud van de drie apps. Alles hangt aan html[data-tc=...], zodat de losse apps (zonder
# ToetsCirkel) en de startpagina er geen last van hebben. De apps gebruiken al kleurvariabelen; die krijgen hier
# de logokleuren, en de koppen van de apps krijgen dezelfde vorm.
APP_STIJL = f"""
html[data-tc]{{--tc-nacht:{NACHT};--tc-indigo:#3b3aa8;--tc-indigo-donker:#2c2a8a;--tc-tint:#eeedfb;--tc-lijn:#e2e1ef;
  --tc-app:{RING['lucht']}}}
html[data-tc=construeren]{{--tc-app:{ACCENT['construeren']}}}
html[data-tc=evalueren]{{--tc-app:{ACCENT['evalueren']}}}
html[data-tc=oefenen]{{--tc-app:{ACCENT['oefenen']}}}

/* Toetsevaluatie en Oefentool: dezelfde variabelen, nu in de logokleuren */
html[data-tc=evalueren],html[data-tc=oefenen]{{
  --papier:#f6f6fb;--vel:#fff;--inkt:#1b1a3a;--inkt-2:#5d5c7a;--lijn:#dfdeec;--lijn-zacht:#eeedf6;
  --kantlijn:{RING['violet']};--balpen:#3b3aa8;--balpen-donker:#2c2a8a;--grafiek:#3b3aa8;--grafiek-2:{RING['oranje']};
  --schaduw:0 1px 2px rgba(30,25,91,.05),0 8px 24px rgba(30,25,91,.05);
  --tekst:{LETTER};--kop:{LETTER};--pen:{LETTER}}}
@media (prefers-color-scheme:dark){{
  html[data-tc=evalueren]:not([data-theme="light"]),html[data-tc=oefenen]:not([data-theme="light"]){{
    --papier:#12112a;--vel:#1c1b3a;--inkt:#ecebff;--inkt-2:#b0aed0;--lijn:#34335c;--lijn-zacht:#27264b;
    --kantlijn:#7d5bc4;--balpen:#a9a7ff;--balpen-donker:#cdccff;--grafiek:#8f8dff;--tc-tint:rgba(169,167,255,.14);
    --tc-lijn:#34335c;--tc-indigo:#8f8dff;--tc-indigo-donker:#cdccff}}
}}
html[data-tc=evalueren] h1,html[data-tc=evalueren] h2,html[data-tc=evalueren] h3,
html[data-tc=oefenen] h1,html[data-tc=oefenen] h2,html[data-tc=oefenen] h3{{font-weight:650;letter-spacing:-.015em}}
html[data-tc] .kop{{align-items:center;gap:.6rem 1.6rem;padding-top:.7rem;padding-bottom:.7rem;border-bottom-color:var(--tc-lijn)}}
html[data-tc] .kop .merk{{display:inline-flex;align-items:center;gap:.55rem;font:650 1.08rem/1.2 {LETTER};
  letter-spacing:-.01em;color:var(--inkt)}}
html[data-tc] .kop .merk::before{{content:"";width:.6rem;height:.6rem;border-radius:50%;background:var(--tc-app)}}
html[data-tc] .stappen a,html[data-tc] .stappen span.stapnaam{{font-size:.92rem;padding:.38rem .8rem;border-radius:8px}}
html[data-tc] .stappen a:hover{{background:var(--lijn-zacht)}}
html[data-tc] .stappen .actief a,html[data-tc] .stappen .actief span.stapnaam{{background:var(--tc-tint);
  color:var(--tc-indigo-donker)}}
html[data-tc] .stappen .actief .nr{{background:var(--tc-indigo);border-color:var(--tc-indigo);color:#fff}}
html[data-tc] .kop .rechts{{gap:1rem;font-size:.88rem}}
html[data-tc] .kop .rechts a{{color:var(--inkt-2);text-decoration:none;font-weight:500}}
html[data-tc] .kop .rechts a:hover{{color:var(--balpen)}}
html[data-tc] .knop{{border-radius:8px}}
/* De links naar het andere onderdeel staan al in de menubalk */
html[data-tc] .kop .rechts a[href="/oefenen/"],html[data-tc] .kop .rechts a[href="/evalueren/"]{{display:none}}

/* Toetsconstructie: zelfde kleuren en dezelfde kop */
html[data-tc=construeren]{{--ink:#1b1a3a;--zacht:#5d5c7a;--lijn:#e2e1ef;--vlak:#f6f6fb;--accent:#3b3aa8;--accent2:#eeedfb}}
html[data-tc=construeren] body{{font-family:{LETTER}}}
html[data-tc=construeren] body>header{{min-height:52px;padding:8px 18px;border-bottom-color:var(--tc-lijn)}}
html[data-tc=construeren] body>header .merk{{font-size:1.08em;font-weight:650;letter-spacing:-.01em;gap:.55rem}}
html[data-tc=construeren] body>header .blok{{width:.6rem;height:.6rem;border-radius:50%;background:var(--tc-app)}}
html[data-tc=construeren] button{{border-radius:8px}}
html[data-tc=construeren] button:not(.licht):not(.rij):not(:disabled):hover{{background:var(--tc-indigo-donker);
  border-color:var(--tc-indigo-donker)}}
"""

_VOET_STIJL = ("#toetscirkel-voet{all:initial;box-sizing:border-box;display:block;padding:14px 18px;text-align:center;"
               f"font:12px/1.4 {LETTER};color:#8a89a6;border-top:1px solid rgba(30,25,91,.08);flex:none}}"
               "@media (prefers-color-scheme:dark){#toetscirkel-voet{color:#8d8cb0;border-top-color:rgba(255,255,255,.08)}}"
               "@media print{#toetscirkel-voet{display:none}}")


def voetregel() -> str:
    """De regel onderaan elke pagina met de rechten van de maker."""
    return (f'<footer id="toetscirkel-voet" data-toetscirkel="1">© {date.today().year} {EIGENAAR} · ToetsCirkel · '
            f'Alle rechten voorbehouden.</footer>')


def voeg_in(html: str, onderdeel: str) -> str:
    """Zet de huisstijl en de voetregel in een pagina. onderdeel: 'construeren', 'evalueren', 'oefenen' of 'start'."""
    if 'id="toetscirkel-huisstijl"' in html:
        return html
    stijl = (f'<style id="toetscirkel-huisstijl">{_VOET_STIJL}'
             + (APP_STIJL if onderdeel != "start" else "") + "</style>")
    m = re.search(r"</head\s*>", html, re.I)
    html = html[:m.start()] + stijl + html[m.start():] if m else stijl + html
    m = re.search(r"<html\b", html, re.I)
    if m:
        html = html[:m.end()] + f' data-tc="{onderdeel}"' + html[m.end():]
    m = None
    for m in re.finditer(r"</body\s*>", html, re.I):
        pass
    return html[:m.start()] + voetregel() + html[m.start():] if m else html + voetregel()
