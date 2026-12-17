# kolibri

Kolibrigruppens (SMK Göteborg AB) spelscheman och andra delningsbara sidor. En mapp per sida:

- `/passet/` – Passet Vemdalen, vinter 2027
- `/bageriet/` – Bageriet Björnrike, vinter 2027

Alla sidor har noindex (via `_headers` och meta-tagg) så att de inte syns i sökmotorer.

## Publicering
Sajten publiceras av Cloudflare Pages vid varje push till `main` (inget byggsteg, utdatamapp = roten).

## Uppdatera schemana
Schemana byggs från platsarken (VEMDALEN 2027 m.fl.), som är styrande. Hjort-repots kopia av Bageriet-sidan
(hjort.pages.dev/bageriet) ligger kvar tills vidare.
