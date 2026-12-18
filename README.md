# kolibri

Kolibrigruppens (SMK Göteborg AB) spelscheman, publicerade på **kolibridocs.pages.dev**:

- `/passet/` – Passet Vemdalen, vinter 2027
- `/bageriet/` – Bageriet Björnrike, vinter 2027
- `/info/passet/`, `/info/bageriet/`, `/info/fakturering/`, `/info/kontakt/` – information till musikerna,
  byggd från Google-dokumentet INFORMATION VEMDALEN (koder och lösenord publiceras aldrig)
- `/` – startsida med underrubrikerna SPELSCHEMAN och INFORMATION

Alla sidor har noindex (via `_headers` och meta-tagg) så att de inte syns i sökmotorer.

## Publicering
Cloudflare Pages-projektet `kolibridocs` publicerar automatiskt vid varje push till `main`
(inget byggsteg, utdatamapp = roten). Allt i repot blir därmed publikt – checka aldrig in arkdata.

## Regel: schemana följer arken
Så fort en ändring syns i arken som rör Passet eller Bageriet ska båda sidorna byggas om och publiceras.
Platsarket VEMDALEN 2027 är styrande. Syns en ändring i BOKNINGAR 2026/2027 som inte finns i
VEMDALEN 2027 stäms den av med David/Ebba först, och arken och sidorna uppdateras i samma veva.

## Bygga om schemana
1. Läs VEMDALEN 2027 (`Blad1!A1:E700`) med Google Sheets-kopplingen och spara svaret (objektet med
   `values`) som en JSON-fil, t.ex. `bygg/vemdalen.json` (`*.json` ignoreras av git).
2. Kör `python3 bygg/bygg.py bygg/vemdalen.json` i repots rot. Det skriver om `passet/index.html`
   och `bageriet/index.html` från arket.
3. Informationssidorna: läs Google-dokumentet (documentId `1CQUvL5v7E6HekbCfh0uPhOs9qDQd9G7fvljvD7owiuw`)
   med Google Docs-kopplingens read_doc, spara svaret som `bygg/info.json` och kör
   `python3 bygg/info.py bygg/info.json`. Rader som börjar med REDIGERAT (borttagen kod/lösenord),
   ERSÄTTNING (känd inaktuell rad) eller OKÄND SEKTION skrivs ut.
4. Läs `git diff`, committa och pusha till `main`.

Uppdragstyper som skriptet inte känner igen visas som de står i arket och ger en VARNING – lägg då till
dem i `passet_typ`/`bageriet_typ` i `bygg/bygg.py`. Mallen för båda sidorna är `bygg/mall.html`.

## Daglig koll av arken
`bygg/jamfor.py` jämför två ögonblicksbilder av ett ark (BOKNINGAR 2026/2027, VEMDALEN 2027, FUNÄSDALEN 2027)
och skriver ut nya, ändrade och borttagna rader. Ögonblicksbilderna sparas privat i Dropbox
(/SMK Göteborg AB/Claude/Synk), aldrig i det här repot.
