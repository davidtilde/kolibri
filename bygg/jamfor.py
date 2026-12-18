"""Jämför två ögonblicksbilder av ett Google-ark och skriver ut vad som lagts till, ändrats och tagits bort.

Användning:
    python3 bygg/jamfor.py <typ> <namn> <förra.json> <nu.json>

<typ>  = bokningar (BOKNINGAR 2026/2027, kolumn A–I) eller plats (VEMDALEN/FUNÄSDALEN, kolumn A–E)
För bokningar listas även nya platsnamn i kolumn D (påverkar provisionssummeringarna).
<json> = svaret från Google Sheets-kopplingens get_values (objektet med "values").

Rader matchas på innehåll, inte radnummer, så infogade rader ger inte följdändringar.
Summeringsrader (utan datum och uppdrag) hoppas över. Arkdata checkas aldrig in i repot.
"""
import difflib
import json
import re
import sys

KOLUMNER = {
    'bokningar': ['DATUM', 'FNR', 'UPPDRAG', 'PLATS', 'FAKTURERA', 'SMK', 'BOKNING', 'ARVODE', 'INKOMMANDE FAKTUROR'],
    'plats': ['DATUM', 'UPPDRAG', 'PLATS', 'MUSIKER', 'INFO'],
}
PLATSKOLUMN = {'bokningar': 3, 'plats': 2}


def las(path, n):
    data = json.load(open(path, encoding='utf-8'))
    values = data['values'] if isinstance(data, dict) else data
    rader = []
    for i, r in enumerate(values, 1):
        cells = [re.sub(r'\s+', ' ', str(c)).strip() for c in list(r)[:n]] + [''] * max(0, n - len(r))
        rader.append((i, cells))
    return rader


def relevant(typ, cells):
    if not any(cells):
        return False
    if typ == 'bokningar' and not cells[2] and (not cells[0] or re.search(r'(?i)total', cells[0])):
        return False          # summerings- och totalrader (t.ex. "Januari total:")
    return True


def etikett(typ, cells):
    plats = cells[PLATSKOLUMN[typ]]
    return ', '.join(x for x in (cells[0], plats) if x) or '(utan datum)'


def beskriv(typ, cells, kol):
    return ' | '.join(f'{kol[i]}: {c}' for i, c in enumerate(cells) if c and i != 0)


def jamfor(typ, namn, forra, nu):
    kol = KOLUMNER[typ]
    n = len(kol)
    a = [(i, c) for i, c in las(forra, n) if relevant(typ, c)]
    b = [(i, c) for i, c in las(nu, n) if relevant(typ, c)]
    ak = ['|'.join(c) for _, c in a]
    bk = ['|'.join(c) for _, c in b]
    sm = difflib.SequenceMatcher(None, ak, bk, autojunk=False)
    nya, andrade, borta = [], [], []
    for op, a1, a2, b1, b2 in sm.get_opcodes():
        if op == 'equal':
            continue
        gamla = list(range(a1, a2))
        for j in range(b1, b2):
            bi, bc = b[j]
            nyckel = (bc[0], bc[PLATSKOLUMN[typ]])
            par = next((k for k in gamla if (a[k][1][0], a[k][1][PLATSKOLUMN[typ]]) == nyckel), None)
            if par is None and len(gamla) == 1 and (b2 - b1) == 1:
                par = gamla[0]
            if par is not None:
                gamla.remove(par)
                ai, ac = a[par]
                skillnad = [f'{kol[x]} "{ac[x]}" → "{bc[x]}"' for x in range(n) if ac[x] != bc[x]]
                andrade.append(f'ÄNDRAD rad {bi} ({etikett(typ, bc)}): ' + '; '.join(skillnad))
            else:
                nya.append(f'NY rad {bi} ({etikett(typ, bc)}): {beskriv(typ, bc, kol)}')
        for k in gamla:
            ai, ac = a[k]
            borta.append(f'BORTTAGEN (förut rad {ai}) ({etikett(typ, ac)}): {beskriv(typ, ac, kol)}')
    print(f'== {namn}: {len(nya)} nya, {len(andrade)} ändrade, {len(borta)} borttagna rader')
    for rad in nya + andrade + borta:
        print('  ' + rad)
    if typ == 'bokningar':
        # En ny platsbenämning kan hamna i fel provisionsgrupp i månadssummeringarna.
        kanda = {c[3].lower() for _, c in a if c[3]}
        for p in sorted({c[3] for _, c in b if c[3] and c[3].lower() not in kanda}):
            print(f'  NY PLATS i kolumn D: "{p}" – kontrollera att summeringsformlerna fångar den')


if __name__ == '__main__':
    jamfor(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])
