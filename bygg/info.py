"""Bygger informationssidorna (info/passet, info/bageriet, info/fakturering, info/kontakt) från
Google-dokumentet INFORMATION VEMDALEN (documentId 1CQUvL5v7E6HekbCfh0uPhOs9qDQd9G7fvljvD7owiuw).

Användning (från repots rot):
    python3 bygg/info.py <info.json>

<info.json> = svaret från Google Docs-kopplingens read_doc för dokumentet (checkas aldrig in).

Skydd: koder och lösenord stryks (rad "REDIGERAT" skrivs ut), utom koder i TILLATNA_KODER som David
uttryckligen valt att visa. Kända inaktuella rader
ersätts enligt ERSATTNINGAR (rad "ERSÄTTNING" skrivs ut). Okända sektioner skrivs ut som "OKÄND SEKTION".
"""
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORGNR = '559148-6963'

CSS = """:root{--navy:#0F1F16;--row:#1C3E2B;--brass:#A87E45;--sand:#D9B47E;--white:#fff;--muted:#A9B8AD;--line:rgba(169,184,173,.18);
--display:'Josefin Sans','Century Gothic',Futura,sans-serif;--body:'DM Sans',system-ui,-apple-system,'Segoe UI',sans-serif}
*{box-sizing:border-box}
html{background:var(--navy)}
body{margin:0;background:var(--navy);color:var(--white);font-family:var(--body);font-size:16px;line-height:1.5;-webkit-font-smoothing:antialiased;position:relative;z-index:0;min-height:100vh}
body::before{content:"";position:fixed;inset:0;z-index:-1;pointer-events:none;background:url(/img/kolibri-ljus.png) no-repeat right -12vh center/auto 88vh;opacity:.05}
.wrap{max-width:860px;margin:0 auto;padding:48px max(16px,env(safe-area-inset-left)) 32px max(16px,env(safe-area-inset-right))}
.top{display:flex;align-items:center;gap:14px;margin-bottom:56px}
.top img{width:52px;height:52px}
.top .x{width:1px;height:40px;background:var(--muted);opacity:.5;margin:0 6px 0 22px}
.top img.venue{width:auto;height:var(--logo-h,58px);margin-left:14px}
.top span{font-family:var(--display);font-weight:700;letter-spacing:.18em;font-size:14px;text-transform:uppercase;padding-top:4px}
.eyebrow,.sub{font-family:var(--display);font-weight:700;font-size:13px;letter-spacing:.22em;text-transform:uppercase;color:var(--brass)}
h1{font-family:var(--display);font-weight:700;font-size:clamp(34px,7vw,64px);line-height:1.02;margin:10px 0 40px;letter-spacing:.02em;overflow-wrap:break-word;hyphens:manual}
h1 span{color:var(--brass)}
.menu{margin-bottom:44px;border-top:2px solid var(--brass)}
.menu .sub{padding:16px 14px 4px}
.menu ul{list-style:none;margin:0;padding:0}
.menu li a{display:flex;justify-content:space-between;align-items:baseline;gap:12px;padding:16px 14px;border-bottom:1px solid var(--line);color:var(--white);text-decoration:none}
.menu li a:hover{background:rgba(28,62,43,.6)}
.menu li b{font-family:var(--display);font-weight:700;font-size:22px;letter-spacing:.04em}
.menu li span{color:var(--muted);white-space:nowrap}
.blk{display:grid;grid-template-columns:170px 1fr;gap:12px;padding:16px 14px;border-bottom:1px solid var(--line)}
.blocks{border-top:2px solid var(--brass)}
.lab{font-family:var(--display);font-weight:700;font-size:13px;letter-spacing:.16em;text-transform:uppercase;color:var(--sand);padding-top:3px}
.val p{margin:0 0 8px}.val p:last-child{margin-bottom:0}
.val a{color:var(--sand)}
.val .muted{color:var(--muted)}
.tel{display:grid;grid-template-columns:1fr auto;gap:2px 16px;max-width:420px}
.tel a{color:var(--white);text-decoration:none;font-variant-numeric:tabular-nums}
.back{display:inline-block;margin-top:36px;color:var(--muted);text-decoration:none}
.back:hover{color:var(--white)}
footer{margin-top:56px;padding-top:24px;border-top:1px solid var(--line);color:var(--muted);font-size:14px;display:flex;gap:18px;align-items:center;flex-wrap:wrap}
footer img{width:44px;height:44px;opacity:.9}
footer b{color:var(--white);font-weight:700}
footer a{color:inherit}
@media (max-width:640px){
 .top{gap:10px}
 .top span{font-size:11px;letter-spacing:.14em}
 .top img{width:42px;height:42px}
 .top img.venue{height:var(--logo-hm,44px);margin-left:6px}
 .top .x{height:32px;margin:0 2px 0 10px}
 .blk{grid-template-columns:1fr;gap:4px}
 .menu li b{font-size:20px}
 .menu li span{font-size:14px}
 body::before{background-size:auto 60vh;background-position:right -30vw center}
}"""

FOOTER = """  <footer>
    <img src="/img/kolibri-ljus.png" alt="">
    <div><b>Kolibrigruppen</b> · SMK Göteborg AB · Org.nr 559148-6963<br>
    Hagtornsvägen 13, 475 37 Bohus-Björkö · 0768-72 50 96 · <a href="https://www.kolibrigruppen.se">kolibrigruppen.se</a></div>
  </footer>"""


def page(title, top, eyebrow, h1, body, back=True, logo_vars=''):
    eb = f'  <div class="eyebrow">{eyebrow}</div>\n' if eyebrow else ''
    bk = '  <a class="back" href="/">← Alla sidor</a>\n' if back else ''
    return f"""<!doctype html>
<html lang="sv">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="noindex,nofollow">
<title>{title}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Josefin+Sans:wght@600;700&family=DM+Sans:wght@400;500;700&display=swap" rel="stylesheet">
<style>
{CSS}
</style>
</head>
<body{logo_vars}>
<div class="wrap">
{top}
{eb}  <h1>{h1}</h1>
{body}
{bk}{FOOTER}
</div>
</body>
</html>
"""


def top(venue_logo=None, alt=''):
    t = '  <div class="top"><img src="/img/kolibri-ljus.png" alt="Kolibrigruppen"><span>Kolibrigruppen</span>'
    if venue_logo:
        t += f'<i class="x" aria-hidden="true"></i><img class="venue" src="{venue_logo}" alt="{alt}">'
    return t + '</div>'


def tel(num):
    digits = ''.join(ch for ch in num if ch.isdigit())
    return f'<a href="tel:+46{digits[1:]}">{html.escape(num)}</a>'


# ---------------------------------------------------------------- inläsning av dokumentet

TEL_RE = re.compile(r'(?<!\d)(0\d{1,3}[-–]?\s?\d{2,3}(?:[\s-]?\d{2,3}){1,3})(?!\d)')
TID_RE = re.compile(r'(?<![\d.:])(\d{1,2}(?:[.:]\d{2})?)-(\d{1,2}(?:[.:]\d{2})?)(?![\d])')
KOD_RE = re.compile(r'(?i)\b(?:kod|koden|portkod|kodlås|dörrkod|code|pin)\s*[:=]?\s*\d{3,8}\.?')
# Koder som David uttryckligen valt att visa på sidorna (25/12 2026: nyckelboxen vid Passets boende i Klockargården).
TILLATNA_KODER = {'3115'}
LOSEN_RE = re.compile(r'(?i)\b(?:lösenord|lösen|password|wifi[- ]?lösenord)\s*[:=]\s*\S+')

# Kända inaktuella rader i dokumentet: (sida, rubrik, mönster, ersättning)
ERSATTNINGAR = [
    ('bageriet', 'Tider', re.compile(r'(?i)fredag\w*\s*kväll'),
     'Söndagar från 10 januari: Pizzaklubben 2.0 i samarbete med Aperol – livemusik 16.00–17.30 (DJ före och efter)'),
]

meddelanden = []


def rader_ur_dokument(doc):
    """Ger rader som listor av segment (text, fet, länk)."""
    body = doc['tabs'][0]['documentTab']['body']['content'] if 'tabs' in doc else doc['body']['content']
    for el in body:
        p = el.get('paragraph')
        if not p:
            continue
        rad = []
        for e in p.get('elements', []):
            tr = e.get('textRun')
            if not tr:
                continue
            st = tr.get('textStyle', {})
            lank = (st.get('link') or {}).get('url')
            delar = re.split(r'[\u000b\n]', tr['content'].replace('\u200b', ''))
            for i, del_ in enumerate(delar):
                if i > 0:
                    yield rad
                    rad = []
                if del_:
                    rad.append((del_, bool(st.get('bold')), lank))
        if rad:
            yield rad


def text(rad):
    return ''.join(s[0] for s in rad).strip()


def ar_rubrik(rad):
    t = text(rad)
    if not t or not (t.endswith(':') or t.endswith('?')):
        return False
    feta = sum(len(s[0].strip()) for s in rad if s[1])
    return feta >= len(t.rstrip(':?').strip())


def las(doc):
    sektioner = {}   # NAMN -> [(underrubrik, [rader])]
    akt = None
    for rad in rader_ur_dokument(doc):
        t = text(rad)
        if not t:
            continue
        if ar_rubrik(rad):
            namn = t.rstrip(':?').strip()
            if namn.upper() == namn and re.search('[A-ZÅÄÖ]', namn):
                akt = namn
                sektioner[akt] = [(None, [])]
            elif akt:
                sektioner[akt].append((namn, []))
            continue
        if akt:
            sektioner[akt][-1][1].append(rad)
    return sektioner


# ---------------------------------------------------------------- rendering

def skydda(t):
    def kod(m):
        if re.search(r'\d+', m.group(0)).group(0) in TILLATNA_KODER:
            return m.group(0)
        return 'Koden får ni av Kolibrigruppen inför er vecka.'
    t2 = KOD_RE.sub(kod, t)
    t2 = LOSEN_RE.sub('Lösenordet får ni av Kolibrigruppen.', t2)
    if t2 != t:
        meddelanden.append('REDIGERAT: en kod eller ett lösenord togs bort ur dokumentets text')
    return t2


def ren_text(t):
    t = skydda(t)
    t = re.sub(r'\s{2,}', ' ', t)
    out, pos = [], 0
    for m in TEL_RE.finditer(t):                      # telefonnummer blir klickbara
        out.append(TID_RE.sub(r'\1–\2', html.escape(t[pos:m.start()], quote=False)))
        out.append(tel(m.group(1)))
        pos = m.end()
    out.append(TID_RE.sub(r'\1–\2', html.escape(t[pos:], quote=False)))
    return ''.join(out)


def lanktext(t, url):
    t = t.strip().rstrip(':').strip()
    if re.match(r'^(https?://|www\.)', t):
        if 'docs.google.com/document' in url:
            return 'Öppna dokumentet (Google Docs)'
        return re.sub(r'^https?://(www\.)?', '', t).split('/')[0]
    return t


def rad_html(rad, etikett=''):
    delar = []
    for t, _fet, lank in rad:
        if lank and (lank.startswith('http') or lank.startswith('mailto:')):
            lt = lanktext(t, lank)
            if etikett == 'Musikquiz' and 'docs.google.com' in lank and lt.startswith('Öppna'):
                lt = 'Quizformuläret (Google Docs)'
            delar.append(f'<a href="{html.escape(lank)}">{html.escape(lt, quote=False)}</a>')
        else:
            delar.append(ren_text(t))
    return ''.join(delar).strip()


ETIKETT = {'adress': 'Adress', 'kontakt': 'Kontakt', 'tider': 'Tider', 'soundcheck': 'Soundcheck',
           'adress till boende': 'Boende', 'övrig info boende': 'Boende', 'teknik': 'Teknik',
           'länk till quizformulär': 'Musikquiz', 'mat/dryck': 'Mat & dryck'}


def platsblock(plats, delar):
    block = {}
    for rubrik, rader in delar:
        if rubrik is None and not rader:
            continue
        etikett = ETIKETT.get((rubrik or '').lower(), (rubrik or 'Övrigt').capitalize())
        for rad in rader:
            t = text(rad)
            for sida, rub, monster, ers in ERSATTNINGAR:
                if sida == plats and rub == etikett and monster.search(t):
                    meddelanden.append(f'ERSÄTTNING: "{t}" ({plats}, {etikett}) visas som "{ers}"')
                    rad = [(ers, False, None)]
            h = rad_html(rad, etikett)
            if h:
                block.setdefault(etikett, []).append(h)
    if 'Adress' in block:                      # adressrader hålls ihop
        block['Adress'] = ['<br>'.join(block['Adress'])]
    return list(block.items())


def blocks(rows):
    out = ['  <div class="blocks">']
    for lab, paras in rows:
        inner = ''.join(f'<p>{p}</p>' for p in paras)
        out.append(f'    <div class="blk"><div class="lab">{html.escape(lab)}</div><div class="val">{inner}</div></div>')
    out.append('  </div>')
    return '\n'.join(out)


def namn_och_nummer(rad):
    t = skydda(text(rad))
    m = TEL_RE.search(t)
    if not m:
        return None
    return t[:m.start()].strip().rstrip(':').strip(), m.group(1).strip()


def telgrid(par):
    return '<span class="tel">' + ''.join(f'<span>{html.escape(n)}</span>{tel(t)}' for n, t in par) + '</span>'


def write(path, content):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'w', encoding='utf-8') as f:
        f.write(content)


PLATSER = {
    'PASSET': dict(slug='passet', titel='Passet – information – Kolibrigruppen', logo='/passet/img/passet-ljus.png',
                   alt='Passet Vemdalen', eyebrow='Information · Passet Vemdalen', h1='PASSET <span>INFO</span>',
                   vars=' style="--logo-h:64px;--logo-hm:48px"', kort='Passet'),
    'BAGERIET': dict(slug='bageriet', titel='Bageriet – information – Kolibrigruppen', logo='/bageriet/img/bageriet-ljus.png',
                     alt='Bageriet', eyebrow='Information · Bageriet Björnrike', h1='BAGERIET <span>INFO</span>',
                     vars=' style="--logo-h:58px;--logo-hm:44px"', kort='Bageriet'),
}


def bygg(doc):
    s = las(doc)
    kanda = set(PLATSER) | {'FAKTURERING', 'KONTAKTLISTA MUSIKER', 'FRÅGOR MED BRÅDSKANDE SVAR'}
    for namn in s:
        if namn not in kanda:
            meddelanden.append(f'OKÄND SEKTION: "{namn}" i dokumentet visas inte på sidorna')
    platskontakter = []
    for namn, cfg in PLATSER.items():
        if namn not in s:
            raise SystemExit(f'Sektionen {namn} saknas i dokumentet – inget skrivs')
        rows = platsblock(cfg['slug'], s[namn])
        if len(rows) < 3:
            raise SystemExit(f'Sektionen {namn} gav för lite innehåll – inget skrivs')
        for rubrik, rader in s[namn]:
            if (rubrik or '').lower() == 'kontakt':
                for rad in rader:
                    nn = namn_och_nummer(rad)
                    if nn:
                        platskontakter.append((f'{nn[0]}, {cfg["kort"]}', nn[1]))
        write(f'info/{cfg["slug"]}/index.html', page(cfg['titel'], top(cfg['logo'], cfg['alt']), cfg['eyebrow'],
                                                     cfg['h1'], blocks(rows), logo_vars=cfg['vars']))
    # Fakturering
    till, skicka, villkor = [], [], []
    for _r, rader in s.get('FAKTURERING', []):
        for rad in rader:
            t = text(rad)
            if '@' in t:
                skicka.append(rad_html(rad))
            elif 'förfallo' in t.lower() or 'dagar' in t.lower():
                villkor.append(ren_text(t))
            else:
                till.append(ren_text(t))
    if not till:
        raise SystemExit('Sektionen FAKTURERING saknas eller är tom – inget skrivs')
    fakt = [('Fakturera till', ['<br>'.join(till), f'Org.nr {ORGNR}'])]
    if skicka:
        fakt.append(('Skicka till', skicka))
    if villkor:
        fakt.append(('Betalningsvillkor', villkor))
    write('info/fakturering/index.html', page('Fakturering – Kolibrigruppen', top(), 'Information · Vinter 2027',
                                               'FAKTURERING', blocks(fakt)))
    # Kontaktuppgifter
    musiker = [nn for _r, rader in s.get('KONTAKTLISTA MUSIKER', []) for nn in map(namn_och_nummer, rader) if nn]
    fornamn = {}
    for n, _t in musiker:
        fornamn.setdefault(n.split()[0], []).append(n)
    bradskande = []
    for _r, rader in s.get('FRÅGOR MED BRÅDSKANDE SVAR', []):
        for rad in rader:
            nn = namn_och_nummer(rad)
            if nn:
                hel = fornamn.get(nn[0], [nn[0]])
                bradskande.append((hel[0] if len(hel) == 1 else nn[0], nn[1]))
    kontakt = []
    if bradskande:
        kontakt.append(('Brådskande frågor', [telgrid(bradskande)]))
    if platskontakter:
        kontakt.append(('På plats', [telgrid(platskontakter)]))
    if musiker:
        kontakt.append(('Musiker', [telgrid(musiker)]))
    if not kontakt:
        raise SystemExit('Inga kontaktuppgifter hittades – inget skrivs')
    write('info/kontakt/index.html', page('Kontaktuppgifter – Kolibrigruppen', top(), 'Information · Vinter 2027',
                                           'KONTAKT&shy;UPPGIFTER', blocks(kontakt)))
    print(f'info: passet, bageriet, fakturering, kontakt – {len(musiker)} musiker, {len(platskontakter)} platskontakter')
    for m in dict.fromkeys(meddelanden):
        print(' ', m)


if __name__ == '__main__':
    data = json.load(open(sys.argv[1], encoding='utf-8'))
    bygg(data.get('content', data))


