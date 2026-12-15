"""Pubblica sul canale Telegram dell'atlante le uscite nuove del giorno, in un solo riepilogo.

Lo lancia l'Action delle 10 dopo aggiorna.py e prima di salvare: confronta il nuovo
data/stato.json con quello dell'ultimo commit e pubblica solo gli articoli comparsi
da allora (e usciti negli ultimi giorni, per non ripubblicare l'arretrato di una
rivista che torna raggiungibile).

Variabili d'ambiente:
    TELEGRAM_TOKEN   token del bot (nei Secrets del repo, mai nel codice)
    TELEGRAM_CHAT    canale, predefinito @atlanteriviste

Uso:
    python scripts/telegram.py           # pubblica, se c'è il token
    python scripts/telegram.py --prova   # stampa il messaggio senza inviare nulla
"""

import html
import json
import os
import re
import subprocess
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
STATO = RADICE / "data" / "stato.json"
CATALOGO = RADICE / "data" / "riviste.json"
SITO = "https://atlanteriviste.github.io/"
GIORNI = 3              # più vecchi di così non sono "uscite di oggi"
PER_RIVISTA = 3         # oltre, "e altri N"
LIMITE = 4000           # Telegram accetta fino a 4096 caratteri per messaggio


def _stato_precedente():
    """Lo stato.json dell'ultimo commit, o None se non si trova."""
    try:
        testo = subprocess.run(["git", "show", "HEAD:data/stato.json"], cwd=RADICE,
                               capture_output=True, check=True).stdout.decode("utf-8")
        return json.loads(testo)
    except Exception:
        return None


def _semplifica(t):
    return re.sub(r"\W+", " ", (t or "").casefold()).strip()


def nuove_uscite(prima, dopo, catalogo, ora=None):
    """[(nome rivista, [articoli])] con gli articoli presenti in `dopo` e non in `prima`."""
    ora = ora or datetime.now(timezone.utc)
    soglia = ora - timedelta(days=GIORNI)
    gia = {a.get("link") for s in prima["riviste"].values() for a in s.get("recenti") or []}
    nomi = {r["id"]: r["nome"] for r in catalogo if r.get("stato") != "offline"}
    out = []
    for rid, s in dopo["riviste"].items():
        if rid not in nomi or s.get("sospetto"):
            continue
        visti, arts = set(), []
        for a in s.get("recenti") or []:
            k = _semplifica(a.get("titolo"))
            if not a.get("link") or not k or a["link"] in gia or k in visti:
                continue
            try:
                quando = datetime.fromisoformat(a["data"].replace("Z", "+00:00"))
            except (KeyError, ValueError):
                continue
            if quando < soglia or quando > ora + timedelta(days=1):
                continue
            visti.add(k)
            arts.append(a)
        if arts:
            out.append((nomi[rid], sorted(arts, key=lambda a: a["data"], reverse=True)))
    return sorted(out, key=lambda x: x[1][0]["data"], reverse=True)


def messaggi(gruppi):
    """Il riepilogo in HTML per Telegram, spezzato se supera il limite."""
    e = lambda t: html.escape(t or "", quote=False)
    blocchi = []
    for nome, arts in gruppi:
        righe = [f"<b>{e(nome)}</b>"]
        righe += [f'• <a href="{html.escape(a["link"])}">{e(a["titolo"])}</a>' for a in arts[:PER_RIVISTA]]
        if len(arts) > PER_RIVISTA:
            n = len(arts) - PER_RIVISTA
            righe.append(f"<i>e {'un altro articolo' if n == 1 else f'altri {n} articoli'}</i>")
        blocchi.append("\n".join(righe))
    testa = "<b>Le nuove uscite delle riviste</b>"
    coda = f'<a href="{SITO}">L\'atlante delle riviste</a>'
    out, corrente = [], testa
    for b in blocchi:
        if len(corrente) + len(b) + len(coda) + 4 > LIMITE:
            out.append(corrente)
            corrente = b
        else:
            corrente += "\n\n" + b
    out.append(corrente + "\n\n" + coda)
    return out


def invia(token, chat, testo):
    dati = json.dumps({"chat_id": chat, "text": testo, "parse_mode": "HTML",
                       "link_preview_options": {"is_disabled": True}}).encode()
    req = urllib.request.Request(f"https://api.telegram.org/bot{token}/sendMessage", data=dati,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        risposta = json.load(r)
    if not risposta.get("ok"):
        raise RuntimeError(risposta.get("description", "errore sconosciuto"))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    prova = "--prova" in sys.argv
    token = os.environ.get("TELEGRAM_TOKEN", "").strip()
    chat = os.environ.get("TELEGRAM_CHAT", "").strip() or "@atlanteriviste"
    prima = _stato_precedente()
    if prima is None:
        print("Telegram: stato precedente non trovato, non pubblico nulla per non ripetere l'arretrato.")
        return
    dopo = json.loads(STATO.read_text(encoding="utf-8"))
    catalogo = json.loads(CATALOGO.read_text(encoding="utf-8"))
    gruppi = nuove_uscite(prima, dopo, catalogo)
    n = sum(len(a) for _, a in gruppi)
    if not n:
        print("Telegram: nessuna uscita nuova.")
        return
    testi = messaggi(gruppi)
    if prova or not token:
        print(f"Telegram ({'prova' if prova else 'manca il token'}): {n} articoli da {len(gruppi)} riviste, "
              f"{len(testi)} messaggi. Non invio nulla.\n")
        print("\n\n-----\n\n".join(testi))
        return
    for t in testi:
        invia(token, chat, t)
    print(f"Telegram: pubblicati {n} articoli da {len(gruppi)} riviste in {len(testi)} messaggi.")


if __name__ == "__main__":
    main()
