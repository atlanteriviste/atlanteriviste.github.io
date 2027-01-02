# Compilare il catalogo

Come aggiungere o correggere una rivista in [`data/riviste.json`](data/riviste.json). Date, articoli e loghi non si scrivono a mano: li trova l'aggiornamento automatico.

## La riga di una rivista

Una rivista per riga, in ordine alfabetico di nome:

```json
{"id": "finzioni", "nome": "Finzioni", "url": "https://finzioni.unibo.it/", "tipo": "critica", "funzioni": ["critica"], "formato": ["web", "numeri"], "nata": null, "desc": "Rivista accademica dell'Università di Bologna: saggi di critica letteraria."},
```

Attenzione al JSON: virgolette doppie, virgola alla fine di ogni riga tranne l'ultima, `\"` per le virgolette dentro un testo.

## Campi obbligatori

| Campo | Che cosa | Esempio |
|---|---|---|
| `id` | Identificativo unico: minuscole, cifre e trattini. Dà il nome al file del logo e ai link alle schede: una volta scelto non si cambia. | `"cronache-aldiqua"` |
| `nome` | Il nome come lo scrive la rivista. | `"Cronache dall'aldiquà"` |
| `url` | Indirizzo del sito (vedi [sotto](#lindirizzo)). `null` se non esiste più. | `"https://www.alkalina.net/"` |
| `tipo` | La forma prevalente, uno solo tra: `racconti`, `poesia`, `critica`, `mista`. `mista` quando nessuna forma prevale. | `"poesia"` |
| `funzioni` | Che cosa pubblica, uno o più valori (tabella sotto). Prima i più importanti: le schede mostrano solo i primi tre. | `["racconti", "recensioni"]` |
| `formato` | Come pubblica, uno o più valori (tabella sotto). | `["web", "cartaceo"]` |
| `nata` | Anno di nascita, o `null` se non si sa. | `2019` |
| `desc` | Una frase breve e fattuale: che cosa pubblica e che cosa la distingue. | `"Racconti di autori under 30."` |

### Funzioni

| Valore | Etichetta nel sito |
|---|---|
| `racconti` | racconti |
| `poesia` | poesia |
| `critica` | critica e saggi |
| `recensioni` | recensioni |
| `interviste` | interviste |
| `traduzioni` | traduzioni |
| `reportage` | reportage |
| `genere` | fantastico e genere |
| `immagini` | immagini e fumetto |
| `cultura` | cultura e arti |
| `audio` | podcast |

### Formato

| Valore | Quando |
|---|---|
| `web` | Pubblica articoli sul sito, uno alla volta. |
| `numeri` | Esce a numeri (PDF, EPUB, fascicoli). |
| `cartaceo` | Ha anche un'edizione su carta. |
| `newsletter` | Esce per email (Substack e simili). |
| `social` | Pubblica soprattutto su Instagram o altri social. |

Una rivista con `numeri` ma senza `web` né `newsletter` è considerata lenta: resta *attiva* fino a un anno senza uscite invece di sei mesi.

## Campi facoltativi

| Campo | Quando usarlo | Esempio |
|---|---|---|
| `tag` | Temi o tratti particolari. Meglio riusare quelli già presenti (`esordienti`, `femminista`, `sperimentale`, `narrativa breve`, `autrici`, `weird`…): le riviste con tag in comune risultano affini. | `["flash fiction"]` |
| `stato` | `chiusa` se ha annunciato la chiusura, `pausa` se è ferma per scelta, `offline` se il sito non c'è più. `offline` la toglie da Telegram e dall'elenco per i motori di ricerca. | `"chiusa"` |
| `dal` | Anno di chiusura o di pausa, insieme a `stato`. | `2022` |
| `monitor` | `false` per escluderla dal controllo automatico (siti spariti, `url` a `null`). | `false` |
| `sito_perso` | Il vecchio dominio, quando ora porta a un sito estraneo. Va con `"url": null` e `"monitor": false`. | `"aquattro.org"` |
| `ultimo_manuale` | Data dell'ultima uscita controllata a mano, per le riviste che lo script non sa leggere (PDF, cartaceo). Anche solo anno o mese. Vale se è più recente della data trovata in automatico. | `"2026-10"` |
| `nota_manuale` | Che cosa è uscito in quella data. | `"Numero di ottobre 2026"` |
| `verificata` | Data in cui si è visto a mano che la rivista è attiva. Per sei mesi la mostra come *attiva* anche se lo script non trova date. Utile per i social. | `"2026-12-14"` |
| `logo` | `false` se il logo trovato non va bene: la scheda mostra le iniziali. | `false` |

## L'indirizzo

Lo script riconosce da solo la piattaforma a partire dall'indirizzo. Alcune si leggono molto meglio di altre:

| Sito | Che cosa legge lo script | Risultato |
|---|---|---|
| WordPress, anche `*.wordpress.com` | API: date, titoli, autori, estratti, numero di uscite | Ottimo |
| Substack, `*.substack.com` o dominio proprio | API: date, titoli, autori, sottotitoli | Ottimo dal proprio computer; dai server di GitHub Substack spesso rifiuta la lettura e la rivista risulta `bloccata` |
| Siti con feed RSS o Atom (Blogger, Ghost, blog Wix…) | Il feed: date, titoli, spesso autori ed estratti | Buono |
| Siti senza feed (molti Wix e Squarespace, siti fatti a mano) | Sitemap e date scritte nella homepage | Solo una data, segnata come stima; a volte *Da verificare* |
| Instagram, Facebook, Issuu, Spotify | Niente | Non controllata: usare `verificata` |
| Riviste solo in PDF o su carta | Poco o niente | Usare `ultimo_manuale` |

Come scriverlo:

- Indirizzo completo, con `https://`.
- L'indirizzo finale, dopo eventuali redirect. Lo script non segue un redirect verso un altro dominio: la rivista risulterebbe `redirect-esterno`. Il passaggio da `http` a `https` o l'aggiunta di `www` vanno bene.
- Se la rivista è una sezione di un sito più grande, l'indirizzo della sezione (per esempio `https://internopoesia.com/blog/`): sitemap e date della homepage si limitano a quella sezione. Su WordPress però l'API legge tutti gli articoli del sito.
- Se la rivista esiste solo su un social, va bene il link al profilo.

## Prima di salvare

1. Controllare che il file sia ancora JSON valido:
   ```powershell
   python -c "import json; json.load(open('data/riviste.json', encoding='utf-8')); print('ok')"
   ```
2. Provare l'aggiornamento solo sulla rivista nuova:
   ```powershell
   python scripts/aggiorna.py --solo id-della-rivista
   ```
3. Leggere l'esito nella riga stampata:

   | Esito | Significa | Che cosa fare |
   |---|---|---|
   | `ok` | Data trovata | Niente, se la data è plausibile |
   | `senza-date` | Il sito risponde ma non c'è nessuna data | `ultimo_manuale` o `verificata` |
   | `social`, `non-monitorata` | Non controllata di proposito | `verificata` se serve |
   | `redirect-esterno` | Il sito porta a un altro dominio | Aprirlo a mano e, se è la rivista, mettere il nuovo indirizzo |
   | `irraggiungibile` | Il sito non risponde | Riprovare più tardi |
   | `bloccata` | Substack rifiuta il controllo automatico (succede dai server di GitHub); restano data e articoli dell'ultima lettura riuscita | Niente: una prova dal proprio computer li aggiorna |
   | `non-trovata`, `dominio-inesistente`, `dominio-scaduto` | La rivista a quell'indirizzo non c'è più | Cercare il nuovo indirizzo, oppure `stato: offline` e `monitor: false` |

4. Fare commit di `data/riviste.json`. Se si è fatta la prova, aggiungere anche `data/stato.json`, `data/indice.json`, `index.html` e il logo in `assets/loghi/`: così gli articoli già usciti non arrivano su Telegram come novità.
