"""Bygger spelschemana (passet/index.html, bageriet/index.html) från platsarket VEMDALEN 2027.

Användning (från repots rot):
    python3 bygg/bygg.py <vemdalen.json>

<vemdalen.json> = svaret från Google Sheets-kopplingens get_values på
VEMDALEN 2027, Blad1!A1:E700 (ett objekt med nyckeln "values"). Arkdatan
ska INTE checkas in i repot – allt i repot publiceras på kolibridocs.pages.dev.

Kolumner i arket: A datum ("lördag 19 december"), B uppdrag, C plats, D musiker, E info.
Veckorubriker står i kolumn A som "V. 51".
"""
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MALL = os.path.join(ROOT, 'bygg', 'mall.html')

MON = {'november': 'nov', 'december': 'dec', 'januari': 'jan', 'februari': 'feb',
       'mars': 'mars', 'april': 'april', 'maj': 'maj'}
MON_LONG = {v: k for k, v in MON.items()}
HOSTAR = ('nov', 'dec')          # månader som hör till säsongens första år
AR = ('2026', '2027')            # säsongens år

# Namn som ska skrivas på ett visst sätt på sidorna
NAMN = {'David, Tilde & Putte': 'Tilde, David & Putte'}


def passet_typ(upp):
    u = upp.strip().lower()
    if u == 'afterski':
        return 'Afterski', ''
    if u in ('afterski + quiz', 'afterski + musikquiz'):
        return 'Afterski + musikquiz', 'kv'
    if u.startswith('kickoff'):
        return 'Kickoff + musikquiz', 'ev'
    if u == 'ssw':
        return 'Student Ski Week', 'ev'
    if u in ('ssw + quiz', 'ssw + musikquiz'):
        return 'SSW + musikquiz', 'ev'
    if u == 'ssw kvällsafterski':
        return 'SSW kvällsafterski', 'ev'
    if u.startswith('afterski + kväll'):
        return 'Afterski + nyårskväll', 'ev'
    return None


def bageriet_typ(upp):
    u = upp.strip().lower()
    if u == 'afterski':
        return 'Afterski', ''
    if u.startswith('pizzaklubben'):
        return 'Pizzaklubben', 'kv'
    if u == 'afterski + privat kvällsgig':
        return 'Afterski + privatgig', ''
    if u == 'afterski + kväll':
        return 'Afterski + kväll', 'kv'
    if u.startswith('countryfest'):
        return 'Countryfest', 'ev'
    if u.startswith('ledig'):
        return 'Ledig', 'off'
    return None


# Noteringar som David lagt till för enskilda spelningar: (plats, datum som i arket) → liten rad under akten
NOTERINGAR = {
    ('bageriet', 'lördag 30 januari'): 'Privatgig: 2 set, 21.15–22.00 och 22.15–23.00, '
                                      'eller 1,5 h i ett svep utan paus – stäm av på plats',
}


def akt_html(mus, upp, notering=''):
    m = mus.strip()
    small = ''
    if '(Passet har bokat)' in m:
        m = m.replace('(Passet har bokat)', '').strip()
        small = 'Bokat av Passet'
    elif re.search(r'\(([^)]*)\)\s*$', m):          # "Band (Putte, Jens …)" → liten rad
        small = re.search(r'\(([^)]*)\)\s*$', m).group(1)
        m = m[:m.rfind('(')].strip()
    if upp.strip().lower().startswith('afterski + kväll ca'):
        small = 'Kväll ca 23.30–00.00 och 00.15–02.00'
    if notering:
        small = f'{small} · {notering}' if small else notering
    m = NAMN.get(m, m)
    out = html.escape(m, quote=False)
    if small:
        out += f'<small>{html.escape(small, quote=False)}</small>'
    return out


PLATSER = {
    'passet': dict(
        nyckel='passet', typ=passet_typ,
        TITLE='Passet vinter 2027 – Kolibrigruppen', LOGO='passet-ljus.png', LOGO_ALT='Passet Vemdalen',
        LOGO_H='64', LOGO_HM='48', EYEBROW='Spelschema · Passet Vemdalen',
        H1='PASSET <span>VINTER 2027</span>', LEGEND_K='Musikquiz / kväll / event',
        veckonotis={4: 'Student Ski Week 24–27/1', 6: 'bokat av Passet'},
        julafton=True),
    'bageriet': dict(
        nyckel='bageriet', typ=bageriet_typ,
        TITLE='Bageriet vinter 2027 – Kolibrigruppen', LOGO='bageriet-ljus.png', LOGO_ALT='Bageriet',
        LOGO_H='58', LOGO_HM='44', EYEBROW='Spelschema · Bageriet Björnrike',
        H1='BAGERIET <span>VINTER 2027</span>', LEGEND_K='Pizzaklubben / kväll / event',
        veckonotis={}, julafton=False),
}


def rader(values, nyckel):
    vecka = None
    for r in values:
        r = list(r) + [''] * (5 - len(r))
        if re.match(r'^V\.?\s*\d+', r[0].strip()):
            vecka = int(re.sub(r'\D', '', r[0]))
        if nyckel in r[2].lower() and r[0].strip():
            yield vecka, r[0].strip(), r[1], r[3]


def intervall(n, items, notis):
    (d1, m1), (d2, m2) = items[0][1].split(), items[-1][1].split()
    y1 = AR[0] if m1 in HOSTAR else AR[1]
    y2 = AR[0] if m2 in HOSTAR else AR[1]
    if m1 == m2:
        s = f'{d1}–{d2} {MON_LONG[m2]}' + (f' {y2}' if y2 == AR[0] else '')
    elif y1 != y2:
        s = f'{d1} {MON_LONG[m1]} {y1} – {d2} {MON_LONG[m2]} {y2}'
    else:
        s = f'{d1} {MON_LONG[m1]} – {d2} {MON_LONG[m2]}' + (f' {y2}' if y2 == AR[0] else '')
    if n in notis:
        s += f' · {notis[n]}'
    return s


def bygg(plats, values):
    cfg = PLATSER[plats]
    veckor, varningar = [], []
    alla = list(rader(values, cfg['nyckel']))
    for i, (n, datum, upp, mus) in enumerate(alla):
        dag, d, mon = datum.split()
        t = cfg['typ'](upp)
        if t is None:
            varningar.append(f'Okänt uppdrag "{upp}" {datum} – visas som det står')
            t = (upp.strip(), 'ev')
        typ, cls = t
        if cls == 'off' and not mus.strip():
            mus = 'Säsongsavslutning' if i == len(alla) - 1 else 'Ingen spelning'
        item = (dag.capitalize(), f'{int(d)} {MON[mon]}', typ, akt_html(mus, upp, NOTERINGAR.get((plats, datum.strip().lower()), '')), cls)
        if not veckor or veckor[-1][0] != n:
            veckor.append((n, []))
        veckor[-1][1].append(item)
    if cfg['julafton']:
        for n, items in veckor:
            datum = [it[1] for it in items]
            if '25 dec' in datum and '24 dec' not in datum:
                items.insert(datum.index('25 dec'), ('Torsdag', '24 dec', 'Julafton', 'Ingen spelning', 'off'))
    ut = []
    for n, items in veckor:
        li = ''.join(f'<li class="{c}"><span class="d"><b>{a}</b> {b}</span><span class="t">{html.escape(t)}</span>'
                     f'<span class="w">{w}</span></li>' for a, b, t, w, c in items)
        ut.append(f'<section class="week"><header><span class="no">Vecka {n}</span>'
                  f'<span class="range">{intervall(n, items, cfg["veckonotis"])}</span></header><ul>{li}</ul></section>')
    sida = open(MALL, encoding='utf-8').read()
    for k in ('TITLE', 'LOGO', 'LOGO_ALT', 'LOGO_H', 'LOGO_HM', 'EYEBROW', 'H1', 'LEGEND_K'):
        sida = sida.replace('{{' + k + '}}', cfg[k])
    sida = sida.replace('{{WEEKS}}', '\n'.join(ut))
    with open(os.path.join(ROOT, plats, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(sida)
    print(f'{plats}: {len(veckor)} veckor, {sum(len(i) for _, i in veckor)} rader')
    for v in varningar:
        print('  VARNING:', v)


if __name__ == '__main__':
    data = json.load(open(sys.argv[1], encoding='utf-8'))
    values = data['values'] if isinstance(data, dict) else data
    for plats in PLATSER:
        bygg(plats, values)
