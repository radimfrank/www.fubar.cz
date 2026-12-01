#!/usr/bin/env python3
"""Generates the references on the website from the database exports.

    reference_1.xml  -> NEW/reference.html          (current references)
    reference_2.xml  -> NEW/starsi_reference.html   (older references)

Usage (from this folder):  python3 generuj_reference.py

In reference_1.xml an entry whose rok_od starts with "od " (e.g. "od 2016")
goes to "Dlouhodobá spolupráce"; everything else goes to "Aktuální a nedávné
projekty" in the same order as the XML. The sector tag is derived from the
customer name via SEKTORY; a customer not found there gets no tag (the
script prints a warning).
"""
import html
import os
import re
import sys
import xml.etree.ElementTree as ET
from collections import OrderedDict

BASE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(BASE, 'NEW')

# Sector -> tag colour. Classes come from the website's compiled CSS (css/style.css).
BARVY = {
    'Telekomunikace': 'text-blue-400 bg-blue-400/10',
    'Média': 'text-red-400 bg-red-400/10',
    'Energetika': 'text-yellow-400 bg-yellow-400/10',
    'Finance': 'text-green-400 bg-green-400/10',
    'Státní správa': 'text-purple-400 bg-purple-400/10',
    'Samospráva': 'text-pink-400 bg-pink-400/10',
    'Doprava': 'text-orange-400 bg-orange-400/10',
    'Výzkum': 'text-cyan-400 bg-cyan-400/10',
    'Technologie': 'text-indigo-400 bg-indigo-400/10',
    'Zdravotnictví': 'style:color:#2dd4bf;background-color:rgba(45,212,191,0.1)',
}

# Part of the customer name (lowercase) -> sector. The first match wins, so more specific entries come first.
SEKTORY = [
    ('t-mobile', 'Telekomunikace'),
    ('radiokomunikace', 'Telekomunikace'),
    ('cra prague gateway', 'Telekomunikace'),
    ('tv nova', 'Média'),
    ('technická správa komunikací', 'Samospráva'),
    ('hlavní město praha', 'Samospráva'),
    ('dopravní podnik', 'Doprava'),
    ('správa železnic', 'Doprava'),
    ('čd cargo', 'Doprava'),
    ('arriva', 'Doprava'),
    ('ředitelství silnic', 'Doprava'),
    ('čez', 'Energetika'),
    ('čeps', 'Energetika'),
    ('severočeské doly', 'Energetika'),
    ('eg.d', 'Energetika'),
    ('telco pro services', 'Energetika'),
    ('telco infrastructure', 'Energetika'),
    ('újv řež', 'Výzkum'),
    ('zdravotní pojišťovna', 'Zdravotnictví'),
    ('nemocnice', 'Zdravotnictví'),
    ('banka', 'Finance'),
    ('corpus solutions', 'Finance'),
    ('henley & partners', 'Finance'),
    ('kleissner investments', 'Finance'),
    ('státní fond', 'Státní správa'),
    ('ministerstvo', 'Státní správa'),
    ('finanční ředitelství', 'Státní správa'),
    ('czechinvest', 'Státní správa'),
    ('lesy české republiky', 'Státní správa'),
    ('ibm', 'Technologie'),
    ('livesport', 'Technologie'),
    ('dcos', 'Technologie'),
    ('circulos', 'Technologie'),
]

E = html.escape
H = 'font-family:var(--font-heading)'


def nacti(nazev):
    rows = []
    for el in ET.parse(os.path.join(BASE, nazev)).getroot():
        r = {c.tag: ' '.join((c.text or '').split()) for c in el}
        if r.get('zakaznik') and r.get('projekt'):
            rows.append(r)
    return rows


def sektor(zakaznik):
    z = zakaznik.lower()
    for klic, s in SEKTORY:
        if klic in z:
            return s
    print(f'  ! bez sektoru: {zakaznik}')
    return None


def stitek(s, velikost='font-semibold'):
    if not s:
        return ''
    barva = BARVY[s]
    if barva.startswith('style:'):
        return f'<span class="text-xs {velikost} px-2 py-0.5 rounded" style="{H};{barva[6:]}">{E(s)}</span>'
    return f'<span class="text-xs {velikost} px-2 py-0.5 rounded {barva}" style="{H}">{E(s)}</span>'


def obdobi(r):
    od = r.get('rok_od', '')
    do = r.get('rok_do', '')
    if od.startswith('od ') or not do:
        return od if od.startswith('od ') else f'od {od}'
    return od if od == do else f'{od}–{do}'


def projekty(n):
    return 'projekt' if n == 1 else 'projekty' if 1 < n < 5 else 'projektů'


# ---------------------------------------------------------------- current references
def aktualni(rows, stare_roky):
    dlouhodobe = [r for r in rows if r.get('rok_od', '').startswith('od ')]
    ostatni = [r for r in rows if not r.get('rok_od', '').startswith('od ')]

    karty_d = ''.join(
        f'<div class="card-fubar p-6" style="border-left:3px solid var(--fubar-cyan)"><div class="flex items-start justify-between gap-4 mb-3">'
        f'<h3 class="font-bold text-base" style="{H};color:var(--fubar-text)">{E(r["zakaznik"])}</h3>'
        f'<span class="text-xs font-bold whitespace-nowrap px-2 py-1 rounded" style="{H};color:var(--fubar-cyan);background-color:rgba(0,168,224,0.12);letter-spacing:0.05em">{E(obdobi(r))}</span></div>'
        f'<p class="text-fubar-text-muted text-sm leading-relaxed mb-3">{E(r["projekt"])}</p>{stitek(sektor(r["zakaznik"]), "font-bold")}</div>'
        for r in dlouhodobe)
    karty_o = ''.join(
        f'<div class="card-fubar p-5"><div class="flex items-start justify-between gap-3 mb-2">'
        f'<h3 class="font-bold text-sm leading-tight" style="{H};color:var(--fubar-text)">{E(r["zakaznik"])}</h3>'
        f'<span class="text-xs text-fubar-text-muted whitespace-nowrap" style="{H}">{E(obdobi(r))}</span></div>'
        f'<p class="text-fubar-text-muted text-xs leading-relaxed mb-3">{E(r["projekt"])}</p>{stitek(sektor(r["zakaznik"]))}</div>'
        for r in ostatni)

    obsah = ''
    if dlouhodobe:
        sloupce = 'md:grid-cols-2 lg:grid-cols-3' if len(dlouhodobe) % 3 == 0 else 'md:grid-cols-2'
        obsah += f'<div class="mb-16"><div class="section-label mb-6">Dlouhodobá spolupráce</div><div class="grid grid-cols-1 {sloupce} gap-6">{karty_d}</div></div>'
    obsah += (f'<div><div class="section-label mb-6">Aktuální a nedávné projekty</div><div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">{karty_o}</div></div>'
              f'<div class="mt-8"><a class="btn-outline" href="starsi_reference.html">Starší reference ({stare_roky[0]}–{stare_roky[1]}) →</a></div>')

    path = os.path.join(WEB, 'reference.html')
    page = open(path, encoding='utf-8').read()
    vzor = re.compile(r'<div class="mb-16"><div class="section-label mb-6">Dlouhodobá spolupráce</div>.*?<a class="btn-outline" href="starsi_reference\.html">[^<]*</a></div>', re.S)
    if not vzor.search(page):
        sys.exit('reference.html: nenalezen blok s referencemi')
    page = vzor.sub(lambda m: obsah, page, count=1)
    open(path, 'w', encoding='utf-8').write(page)
    print(f'reference.html: {len(dlouhodobe)} dlouhodobých, {len(ostatni)} aktuálních')
    return page


# ---------------------------------------------------------------- older references
STYL = '''<style>
.ref-toolbar{display:flex;flex-wrap:wrap;align-items:center;gap:1rem;margin-bottom:1.25rem}
.ref-search{flex:1 1 280px;max-width:28rem;background:var(--fubar-surface);border:1px solid rgba(0,168,224,.25);border-radius:.375rem;padding:.65rem .9rem;color:var(--fubar-text);font:inherit;font-size:.9rem}
.ref-search::placeholder{color:var(--fubar-text-muted)}
.ref-search:focus{outline:none;border-color:var(--fubar-cyan)}
.ref-chips{display:flex;flex-wrap:wrap;gap:.4rem;margin-bottom:3rem}
.ref-chip{font-family:var(--font-heading);font-size:.75rem;font-weight:700;letter-spacing:.05em;padding:.3rem .6rem;border-radius:.25rem;color:var(--fubar-text-muted);background:rgba(0,168,224,.06);border:1px solid rgba(0,168,224,.12);transition:color .2s,border-color .2s}
.ref-chip:hover{color:var(--fubar-cyan);border-color:rgba(0,168,224,.45)}
.ref-year{display:grid;grid-template-columns:7rem 1fr;gap:2rem;margin-bottom:2.5rem;scroll-margin-top:6rem}
.ref-year-label{font-size:2rem;font-weight:800;line-height:1;color:var(--fubar-cyan);position:sticky;top:5.5rem;align-self:start}
.ref-year-label span{display:block;margin-top:.5rem;font-size:.7rem;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--fubar-text-muted)}
.ref-list{list-style:none;margin:0;padding:0}
.ref-row{padding:1rem 1.5rem}
.ref-row+.ref-row{border-top:1px solid rgba(0,168,224,.1)}
.ref-row h3{margin-bottom:.25rem}
.ref-year[hidden],.ref-row[hidden],.ref-chips[hidden]{display:none}
.ref-years{font-family:var(--font-heading);font-size:.7rem;font-weight:700;white-space:nowrap;padding:.15rem .45rem;border-radius:.25rem;color:var(--fubar-cyan);background:rgba(0,168,224,.12);letter-spacing:.05em}
@media (max-width:640px){.ref-year{grid-template-columns:1fr;gap:.75rem}.ref-year-label{position:static;font-size:1.5rem}.ref-year-label span{display:inline;margin:0 0 0 .75rem}.ref-row{padding:.9rem 1rem}}
</style>'''

SKRIPT = '''<script>
(function () {
  var input = document.getElementById('ref-search');
  var count = document.getElementById('ref-count');
  var empty = document.getElementById('ref-empty');
  var chips = document.querySelector('.ref-chips');
  var years = document.querySelectorAll('.ref-year');
  var rows = document.querySelectorAll('.ref-row');
  function plural(n) { return n === 1 ? 'projekt' : n > 1 && n < 5 ? 'projekty' : 'projektů'; }
  function filter() {
    var q = input.value.trim().toLowerCase();
    var total = 0;
    years.forEach(function (y) {
      var shown = 0;
      y.querySelectorAll('.ref-row').forEach(function (r) {
        var hit = !q || r.getAttribute('data-search').indexOf(q) !== -1;
        r.hidden = !hit;
        if (hit) shown++;
      });
      y.hidden = shown === 0;
      total += shown;
    });
    count.textContent = q ? 'Nalezeno: ' + total + ' z ' + rows.length : rows.length + ' ' + plural(rows.length);
    empty.hidden = total !== 0;
    chips.hidden = !!q;
  }
  input.addEventListener('input', filter);
  filter();
})();
</script>'''


def roky(r):
    od = r['rok_od'].replace('od ', '')
    return od, r.get('rok_do') or od


def starsi(rows, sablona):
    # grouped by end year, newest first; XML order kept within a year
    skupiny = OrderedDict()
    for r in sorted(rows, key=lambda r: -int(roky(r)[1])):
        skupiny.setdefault(roky(r)[1], []).append(r)
    prvni = min(roky(r)[0] for r in rows)
    posledni = max(skupiny)

    bloky = []
    for rok, polozky in skupiny.items():
        radky = []
        for r in polozky:
            od, do = roky(r)
            obd = od if od == do else f'{od}–{do}'
            hledat = E(f'{r["zakaznik"]} {obd} {r["projekt"]}'.lower())
            odznak = f'<span class="ref-years">{obd}</span>' if obd != rok else ''
            radky.append(
                f'<li class="ref-row" data-search="{hledat}"><div class="flex items-baseline justify-between gap-4">'
                f'<h3 class="font-bold text-sm" style="{H};color:var(--fubar-text)">{E(r["zakaznik"])}</h3>{odznak}</div>'
                f'<p class="text-fubar-text-muted text-sm leading-relaxed">{E(r["projekt"])}</p></li>')
        bloky.append(
            f'<section class="ref-year" id="rok-{rok}"><div class="ref-year-label" style="{H}">{rok}<span>{len(polozky)} {projekty(len(polozky))}</span></div>'
            f'<ul class="card-fubar ref-list">{"".join(radky)}</ul></section>')
    stitky = ''.join(f'<a class="ref-chip" href="#rok-{rok}">{rok}</a>' for rok in skupiny)

    obsah = (
        f'<main><div><section class="relative pt-32 pb-20 grid-bg overflow-hidden" style="background-color:var(--fubar-surface)"><div class="absolute inset-0">'
        f'<img alt="Zabezpečená globální komunikační síť" decoding="async" class="object-cover object-center" style="position:absolute;height:100%;width:100%;left:0;top:0;right:0;bottom:0;color:transparent" src="images/generated/generated-sRUJ9e1J.png"/>'
        f'<div class="absolute inset-0" style="background-color:rgba(7,17,31,0.82)"></div></div><div class="relative max-w-7xl mx-auto px-6 lg:px-8">'
        f'<div class="section-label">Naše reference</div><h1 class="section-title mb-4" style="font-size:clamp(2rem, 5vw, 3.5rem)">Starší reference</h1>'
        f'<p class="text-fubar-text-muted text-lg max-w-2xl">Přehled {len(rows)} {projekty(len(rows))}, které jsme realizovali v letech {prvni}–{posledni}. Aktuální projekty najdete na stránce <a href="reference.html" style="color:var(--fubar-cyan)">Reference</a>.</p></div></section>'
        f'<div class="max-w-7xl mx-auto px-6 lg:px-8 py-16"><div class="ref-toolbar"><input id="ref-search" type="search" class="ref-search" placeholder="Hledat klienta nebo projekt…" aria-label="Hledat v referencích" autocomplete="off"/>'
        f'<span id="ref-count" class="text-fubar-text-muted text-sm" style="{H}"></span></div><nav class="ref-chips" aria-label="Roky">{stitky}</nav>'
        f'<div id="ref-groups">{"".join(bloky)}</div><p id="ref-empty" class="text-fubar-text-muted text-sm" hidden>Hledanému výrazu neodpovídá žádná reference.</p>'
        f'<div class="mt-8"><a class="btn-outline" href="reference.html">← Aktuální reference</a></div></div>'
        f'<section style="background-color:var(--fubar-surface)" class="py-20 border-t border-fubar-cyan/10"><div class="max-w-2xl mx-auto px-6 lg:px-8 text-center">'
        f'<h2 class="section-title mb-4">Staňte se naším dalším<br/><span style="color:var(--fubar-cyan)">úspěšným projektem</span></h2>'
        f'<p class="text-fubar-text-muted mb-8">Kontaktujte nás a zjistěte, jak vám FUBAR může pomoci s vaší ICT infrastrukturou nebo kybernetickou bezpečností.</p>'
        f'<a class="btn-primary" href="kontakty.html">Zahájit spolupráci</a></div></section></div>')

    page = sablona[:sablona.find('<main>')] + obsah + sablona[sablona.find('</main>'):]
    page = re.sub(r'<title>[^<]*</title>', '<title>Starší reference | FUBAR a.s.</title>', page, count=1)
    page = re.sub(r'<meta name="description" content="[^"]*"/>',
                  f'<meta name="description" content="Starší reference FUBAR a.s. — {len(rows)} projektů z let {prvni}–{posledni}."/>', page, count=1)
    page = re.sub(r'(<meta property="og:title" content=")[^"]*', r'\1Starší reference | FUBAR a.s.', page)
    page = re.sub(r'(<meta name="twitter:title" content=")[^"]*', r'\1Starší reference | FUBAR a.s.', page)
    page = page.replace('</head>', STYL + '</head>', 1)
    page = page.replace('<script src="js/main.js" defer></script>', '<script src="js/main.js" defer></script>' + SKRIPT, 1)
    open(os.path.join(WEB, 'starsi_reference.html'), 'w', encoding='utf-8').write(page)
    print(f'starsi_reference.html: {len(rows)} referencí, {prvni}–{posledni}')


if __name__ == '__main__':
    stare = nacti('reference_2.xml')
    rozsah = (min(roky(r)[0] for r in stare), max(roky(r)[1] for r in stare))
    sablona = aktualni(nacti('reference_1.xml'), rozsah)
    starsi(stare, sablona)
