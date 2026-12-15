"""Scrive nell'index.html l'elenco delle riviste del catalogo, per i motori di ricerca.

Due blocchi, tra commenti segnaposto:
- <!-- elenco:inizio --> ... <!-- elenco:fine -->: un elenco HTML dentro #riviste.
  Chi ha il JavaScript non lo vede mai: lo stile lo nasconde e app.js disegna le schede
  al suo posto. Resta per chi legge la pagina senza eseguire il codice.
- <!-- itemlist:inizio --> ... <!-- itemlist:fine -->: lo stesso elenco come dati
  strutturati schema.org (ItemList).

Lo lancia aggiorna.py a fine giro; dopo una modifica a mano del catalogo:
    python scripts/elenco.py
"""

import html
import json
import re
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
CATALOGO = RADICE / "data" / "riviste.json"
PAGINA = RADICE / "index.html"
SITO = "https://atlanteriviste.github.io/"
GENERE = {"racconti": "racconti", "poesia": "poesia", "critica": "critica", "mista": "rivista mista"}


def _riviste():
    righe = json.loads(CATALOGO.read_text(encoding="utf-8"))
    # Le riviste non più online sono nell'atlante ma senza link: qui non servono.
    vive = [r for r in righe if r.get("stato") != "offline"]
    return sorted(vive, key=lambda r: r["nome"].casefold())


def _elenco_html(riviste, rientro="      "):
    e = html.escape
    voci = []
    for r in riviste:
        nome = f'<a href="{e(r["url"])}">{e(r["nome"])}</a>' if r.get("url") else e(r["nome"])
        desc = f' — {e(r["desc"])}' if r.get("desc") else ""
        voci.append(f'{rientro}  <li>{nome} ({GENERE.get(r.get("tipo"), "rivista")}){desc}</li>')
    return "\n".join([
        f'{rientro}<div class="elenco-statico">',
        f"{rientro}<h2>Elenco delle riviste letterarie italiane online</h2>",
        f"{rientro}<ul>",
        *voci,
        f"{rientro}</ul>",
        f"{rientro}</div>",
    ])


def _itemlist(riviste, rientro="  "):
    dati = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": "Elenco delle riviste letterarie italiane online",
        "url": SITO,
        "numberOfItems": len(riviste),
        "itemListElement": [
            {"@type": "ListItem", "position": i, "name": r["nome"], **({"url": r["url"]} if r.get("url") else {})}
            for i, r in enumerate(riviste, 1)
        ],
    }
    testo = json.dumps(dati, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f'{rientro}<script type="application/ld+json">{testo}</script>'


def _sostituisci(pagina, nome, contenuto):
    schema = re.compile(rf"(<!-- {nome}:inizio -->)(.*?)(\n[ \t]*<!-- {nome}:fine -->)", re.S)
    if not schema.search(pagina):
        raise ValueError(f"segnaposto {nome} non trovato in index.html")
    return schema.sub(lambda m: m.group(1) + "\n" + contenuto + m.group(3), pagina, count=1)


def scrivi():
    """Aggiorna i due blocchi. Restituisce True se la pagina è cambiata."""
    riviste = _riviste()
    prima = PAGINA.read_text(encoding="utf-8")
    dopo = _sostituisci(prima, "elenco", _elenco_html(riviste))
    dopo = _sostituisci(dopo, "itemlist", _itemlist(riviste))
    if dopo == prima:
        return False
    PAGINA.write_text(dopo, encoding="utf-8", newline="\n")
    return True


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    print("index.html aggiornato" if scrivi() else "index.html già aggiornato")
