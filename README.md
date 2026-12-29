# NOKK desktop

App desktop **nativa per Windows** che fa da interfaccia a NOKK: Chat, Calendario, Task, Bacheche,
**Bot** (elenco, editor, avvio, uso in chat, pipeline tra bot), **Altro** (tutte le funzioni del
browser raggiungibili dall'app) e Impostazioni. È scritta interamente in
[Blood](https://github.com/anomalyco/blood) (0.0.26). Una sola finestra, nessuna web view: niente
Electron, Tauri, WebView2 o HTML dentro. Il disegno usa il pacchetto `ui` di Blood (host Win32 +
Direct3D 12 + DirectWrite), le chiamate al server usano `pkg/http`.

Tema predefinito **Blood** (rosso e nero): sfondo `#0a0a0a`, superfici `#141414`/`#1b1b1b`, testo
`#f5f5f5`/`#a3a3a3`, accento `#c8102e` (hover `#e01b36`), pericolo `#ff6b6b`, bordi `#2a2a2a`,
angoli netti (raggio 0), nessun gradiente e nessuna ombra. Nelle Impostazioni si può passare al tema
**NOKK** (il vecchio viola: sfondo `#0b0d17`, pannelli `#111326`/`#14172e`, testo
`#eef0ff`/`#a6abc9`, accento `#7c5cff`, pericolo `#ff5c7a`).

## Cosa fa

La finestra ha una barra in alto (sezione corrente, **Aggiorna**), una barra laterale a sinistra con
le sette sezioni (**Chat**, **Calendario**, **Task**, **Bacheche**, **Bot**, **Altro**,
**Impostazioni**) e una barra di stato in basso con i messaggi in italiano.

### Sezioni già presenti

- **Chat**: si scrive un messaggio e si preme **Invia** (oppure Invio). Il server risponde con un
  identificativo di lavoro (`POST /api/v1/chat`); l'app lo interroga a intervalli brevi
  (`GET /api/v1/jobs/{id}`) e mostra il testo parziale mentre arriva (`partial_reply`). Se il server
  chiede di approvare un comando (`awaiting_approval`) compare un riquadro con comando, cartella e i
  pulsanti **Approva** / **Rifiuta** (`POST /api/v1/jobs/{id}/approval`). **Annulla richiesta**
  ferma il lavoro (`POST /api/v1/jobs/{id}/cancel`). **Nuova chat** svuota la conversazione. A
  destra c'è la **cronologia chat** (`GET /api/v1/jobs`).
  Con un bot attivo compare un'etichetta «In chat: …» e il pulsante **Chat normale**; da quel momento
  ogni messaggio porta `bot_id` a `POST /api/v1/chat`.
- **Calendario**: modulo a sinistra per creare un evento (titolo, inizio, fine facoltativa, luogo,
  tutto il giorno) ed elenco a destra con i filtri **Oggi / 7 giorni / 30 giorni / Tutti**. Ogni
  evento si può modificare o eliminare, con conferma. Date nel formato `AAAA-MM-GG`, con ora
  `AAAA-MM-GG HH:MM`.
- **Task**: modulo per creare una task (titolo, scadenza facoltativa, priorità Bassa/Media/Alta) ed
  elenco con i filtri **Tutte / Da fare / Fatte**. Le task da fare stanno in cima. Ogni task si può
  spuntare, modificare o eliminare, con conferma.
- **Bacheche**: elenco delle bacheche a sinistra, con il campo per crearne una nuova; sotto-navigazione
  **Bacheche / Le mie card**. Nella bacheca: una colonna per lista con le card ordinate, campo per
  creare una card, spunta **DA FARE / FATTA**, **Sposta** nella lista di destinazione, **Elimina
  card** con conferma, e campo per creare una nuova lista. **Le mie card** mostra le card assegnate
  al proprio nome in tre colonne **Da fare / Oggi / In ritardo**.
- **Impostazioni**: indirizzo del server, chiave API, il proprio nome in NOKK, **utente e password
  web** (per le rotte `/api/*`), tema (Blood o NOKK, applicato subito), **Memoria personale** (elenco
  dei fatti con **Aggiungi** e **Dimentica**) e **Uso di oggi e briefing**. I valori di connessione,
  credenziali web e tema si salvano in `nokk-bacheche.json` accanto all'eseguibile. Se cambia
  l'indirizzo del server o la chiave API, i dati caricati (bot, pipeline, procedure, ricordi, ...)
  vengono azzerati perché appartengono al vecchio server.

### Bot (nuova sezione)

Due sotto-schede in alto: **Bot** e **Pipeline**.

- **Bot**: elenco dei bot del server (`GET /api/bots`, gli stessi del pannello Bot del browser), con
  ricerca per nome o compito, conteggio, **+ Nuovo bot**, i **modelli pronti** (schede precompilate
  fornite dal server) e, per il bot attivo in chat, gli **ultimi controlli** (ora, stato, testo).
  Ogni scheda mostra nome/emoji, ruolo, stato dell'avvio automatico, numero di voci di memoria,
  etichette **ATTIVO / AUTO / COMANDI**, ultimo controllo e i pulsanti **Usa in chat** (o **In uso
  in chat**), **Modifica**, **Avvia ora**, **Duplica**, **Esporta JSON**, **Elimina** (con conferma).
- **Editor** (nuovo, modifica, da modello, da duplicato o da JSON importato): nome, emoji, ruolo e
  istruzioni, strumenti (**Terminale**, **Strumenti app**), avvio automatico (sì/no, ora `HH:MM`,
  giorni Lun–Dom, cosa fa quando parte da solo), memoria del bot (elenco con **Rimuovi** e campo con
  **Aggiungi**), webhook Slack/Teams/Discord (`https://`). **Salva bot** chiama
  `POST /api/bots` con `{"action":"save","bot":{...}}`; **Annulla** chiude senza salvare.
- **Avvia ora**: `POST /api/bots` con `{"action":"run","id":"..."}`, poi l'app rilegge l'elenco dopo
  4 secondi per mostrare l'esito.
- **Importa/Esporta JSON**: **Esporta JSON** mostra il JSON del bot in un'area selezionabile;
  incollandolo in **Importa JSON** si apre l'editor con i dati e senza id (si crea un nuovo bot al
  salvataggio).
- **Pipeline**: creazione di una pipeline tra tre bot (argomento, bot delle idee / dello sviluppo /
  della revisione che si scelgono a giro tra i bot esistenti, permesso comandi), elenco delle
  pipeline con stato (In corso / In attesa della scelta / Completata / Errore), fasi
  **Idee / Sviluppo / Revisione**, report finale, campo per scegliere il numero o il testo
  dell'idea e pulsante **Avvia sviluppo**, **Ferma ed elimina** con conferma. Mentre una pipeline è
  in corso l'app rilegge lo stato ogni 3 secondi. Il server non ha un comando di sola pausa:
  fermare una pipeline significa eliminarla (il pulsante lo dice e chiede conferma).

### Altro (nuova sezione)

Scheda a sinistra con le funzioni del browser, una alla volta; **Aggiorna scheda** rilegge i dati
dal server.

| Scheda | Cosa fa nell'app |
|---|---|
| **Procedure salvate** | Elenco, **+ Nuova procedura**, modifica, eliminazione con conferma, programmazione (giorni, ora), **Esegui ora** (`GET/POST /api/workflows`, `POST /api/workflows/run`). |
| **Memoria condivisa** | Ricordi condivisi tra tutte le chat: elenco, aggiunta, modifica, eliminazione (`GET/POST /api/memories` con `save`/`update`/`delete`). |
| **Provider e modelli** | Stato della configurazione del server (provider, modello, provider con chiave, modello suggerito, indirizzo API) e scelta del modello tra quelli dell'elenco o scritto a mano (`GET /api/config`, `GET/POST /api/models`). |
| **Chiavi API** | Attiva/disattiva l'API v1, crea una chiave (la chiave segreta compare una sola volta), revoca con conferma (`GET/POST /api/api-keys`). |
| **Telegram** | Collegamento con il token di BotFather, generazione del codice `/pair`, scollegamento con conferma, promemoria materie (attivo/disattivo e ora) (`GET/POST /api/telegram`). |
| **Google Calendar** | Salvataggio di client ID, client secret e calendario, disconnessione con conferma; mostra l'URI di reindirizzamento e l'indirizzo `/api/google-calendar/start` da aprire nel browser per completare l'OAuth (`GET/POST /api/google-calendar`). |
| **Promemoria** | Frase libera (es. «Riunione domani alle 10») trasformata in task con scadenza, come `/promemoria` (`POST /api/reminders`). |
| **Server MCP** | Elenco, aggiunta (nome, comando, argomenti), scorciatoia **Aggiungi Playwright**, **Prova** (avvia il server e chiede l'elenco degli strumenti), rimozione con conferma (`GET/POST /api/mcp`). |
| **Plugin** | Elenco dei plugin installati sul server con versione e eventuale errore (`GET /api/plugins`). |
| **Stato macchina** | Sistema, memoria, disco, tempo di accensione, temperatura CPU; pulsanti **Stato**, **Processi**, **Rete**, **Volume su/giù**, **Muto**, **Blocca schermo** (con conferma) (`GET /api/system`, `POST /api/machine`). |
| **Export e backup** | Salva `nokk-backup.json` (`GET /api/export`) e `nokk-calendario.ics` (`GET /api/calendar.ics`) nella cartella da cui è stata avviata l'app. |

### Accesso web (utente e password)

Le rotte `/api/bots`, `/api/bot-pipelines`, `/api/workflows`, `/api/memories`, `/api/config`,
`/api/models`, `/api/api-keys`, `/api/telegram`, `/api/google-calendar`, `/api/reminders`,
`/api/mcp`, `/api/plugins`, `/api/system`, `/api/machine`, `/api/export` e `/api/calendar.ics`
richiedono l'accesso web di NOKK (sessione oppure HTTP Basic); non accettano `X-API-Key`. Per
questo l'app, quando è impostata una password web, invia a queste rotte
`Authorization: Basic base64(utente:password)` (utente predefinito `nokk`). Se il server ha la
password disattivata (uso locale), basta lasciare vuota la password. Se il server risponde 401 la
barra di stato dice che serve l'accesso web e rimanda alle Impostazioni.

### Errori

Ogni chiamata fallita mostra un messaggio in italiano nella barra di stato (chiave sbagliata, server
spento, accesso web richiesto, elemento non trovato, risposta non valida, ...). L'app non si chiude e
tiene i dati già caricati.

I testi dell'interfaccia sono in italiano; nomi di funzioni, tipi e commenti del codice sono in
inglese.

## Confronto con NOKK web, funzione per funzione

Fonti: `web/index.html`, `web/app.js`, `web/bots.js`, `web/shared-memory.js`, `web/user-memory.js`,
`web/chat-history.js`, `web/prompt-library.js`, `web/hub.html`/`hub.js`, `web/globe.html`/`globe.js`,
`web/login.html`/`login.js`, `web/boards/*`, e le rotte di `app.py`, `bots.py`, `bot_pipelines.py`,
`shared_memory.py`, `http_get.py`, `http_post.py`. Esito: **Fatta** (fatta in questo giro),
**C'era** (già nella versione precedente dell'app), **Parziale**, **Non fatta** (resta nel browser).

### Pannello Bot e pipeline

| Funzione web | Esito | Note |
|---|---|---|
| Elenco bot e ricerca per nome/compito | Fatta | `GET /api/bots` |
| Modelli pronti («Parti da un modello») | Fatta | schede `templates` del server |
| Creare/modificare bot (nome, emoji, ruolo, strumenti, avvio automatico, memoria, webhook) | Fatta | `POST /api/bots` `save`; validazioni nomine, ora `HH:MM`, prompt se automatico, webhook `https://` |
| Duplicare, eliminare (con conferma) | Fatta | eliminazione via `POST /api/bots` `delete` |
| Importare/esportare JSON | Fatta | export come testo, import nell'editor |
| Avviare un bot ora e vedere l'esito | Fatta | `run` + rilettura elenco |
| Usare un bot nella chat | Fatta | chip e `bot_id` in `POST /api/v1/chat` |
| Attività del bot attivo | Fatta | ultimi controlli dalla scheda del bot |
| Pipeline tra bot (crea, avvia, scegli idea, stato fasi, report) | Fatta | `GET/POST /api/bot-pipelines`; scelta idea con numero o testo |
| Fermare una pipeline | Parziale | il server supporta solo `delete`: «Ferma ed elimina» con conferma |
| Pipeline da Telegram (`/nuova`, `/scegli`, `/report`) | Non fatta | è un comando di Telegram, resta lì |
| Aggiungi Playwright come server MCP dal pannello bot | Fatta | in Altro → Server MCP |

### Chat, calendario, task, bacheche

| Funzione web | Esito | Note |
|---|---|---|
| Chat con risposta e testo parziale | C'era | interrogazione periodica del lavoro |
| Approvazione comandi, annullamento, nuova chat, cronologia | C'era | |
| Modalità di risposta, provider/modello per singola richiesta | Non fatta | resta nel browser |
| Allegati, foto, PDF/DOCX, estrazione testo | Non fatta | richiede selezione file e upload; resta nel browser |
| Microfono, trascrizione, voce/TTS, wake word | Non fatta | audio e servizi voce non fatti in nativo |
| Prompt salvati (solo nel browser) e ricerca «Cerca in NOKK» (Ctrl+K) | Non fatta | la ricerca globale del launcher non è replicata |
| Compattare la chat (`/api/chat/compact`) | Non fatta | |
| Calendario: crea/modifica/elimina, filtri | C'era | |
| Task: crea, spunta, modifica, elimina, filtri | C'era | |
| Promemoria rapido (`/promemoria`) | Fatta | Altro → Promemoria |
| Eventi ricorrenti, inviti, condivisione calendario, notifiche | Non fatta | |
| Bacheche: elenco, crea bacheca, liste, card, spunta, sposta, elimina, «Le mie card» | C'era | |
| Bacheche: rinomina/elimina bacheca, invito, membri, commenti, checklist, attività, descrizione card, ricerca/filtri | Non fatta | restano nella pagina Bacheche del browser |

### Procedure e memoria

| Funzione web | Esito | Note |
|---|---|---|
| Procedure: elenco, crea, modifica, elimina, programmazione, esegui ora | Fatta | Altro → Procedure salvate |
| Parametri delle procedure (`{{nome}}`) | Parziale | l'editor nativo non li mostra né li chiede all'esecuzione; una procedura con parametri va eseguita dal browser |
| Memoria personale (Profilo) | C'era | Impostazioni → Memoria personale |
| Memoria condivisa tra le chat | Fatta | Altro → Memoria condivisa |

### Impostazioni del browser (20 schede)

| Scheda del browser | Esito | Note |
|---|---|---|
| Connessione (provider, chiave, indirizzo, test provider) | Parziale | l'app legge lo stato e mostra i provider con chiave; la modifica di provider/chiave/base URL resta nel browser |
| Modello AI | Fatta | Altro → Provider e modelli (elenco + nome libero) |
| Immagini | Non fatta | |
| Personalità (istruzioni permanenti) | Non fatta | resta nel browser |
| Memoria (personale) | C'era | via `/api/v1/memory` |
| Voce | Non fatta | |
| Strumenti (terminale, modalità di approvazione, workspace, MCP) | Parziale | MCP gestito in Altro; terminale, approvazione e workspace restano nel browser |
| Plugin (store, installa, rimuovi, aggiorna) | Parziale | solo elenco installati; install/rimozione/aggiornamenti nel browser |
| Servizi (app locali, avvio automatico) | Non fatta | |
| Telegram | Fatta | Altro → Telegram |
| Dati (export/import) | Parziale | export backup JSON e `.ics` in Altro; l'import del backup resta nel browser |
| Google Calendar | Parziale | credenziali e disconnessione in Altro; il collegamento OAuth richiede il browser |
| API (chiavi) | Fatta | Altro → Chiavi API |
| Uso | C'era | Impostazioni → Uso di oggi |
| Aspetto (temi) | C'era | Blood e NOKK in Impostazioni |
| Aggiornamenti e manutenzione, Doctor | Non fatta | |
| Ambiente (variabili `.env`) | Non fatta | |
| Attività (registro accessi) | Non fatta | l'app ha la cronologia chat |
| Sicurezza (password, sessioni, blocco) | Parziale | utente/password web si salvano in Impostazioni dell'app (uso Basic); cambio password, sessioni e blocco restano nel browser |
| Utenti (multiuser, ruoli, permessi) | Non fatta | l'app usa un solo utente: quello per l'accesso Basic; la gestione utenti resta nel browser |

### Altre pagine web

| Pagina / funzione | Esito | Perché |
|---|---|---|
| Stato macchina (`/api/system`, `/api/machine`) | Fatta | Altro → Stato macchina (stato, processi, rete, volume, muto, blocco schermo). Non esposti: `media`, `notify`, `open_url`. |
| Export e backup | Fatta | Altro → Export e backup |
| Server MCP | Fatta | Altro → Server MCP |
| Login (`login.html`) | Parziale | l'app usa HTTP Basic con utente/password web salvati; non c'è pagina di login, sessione, recupero password |
| **Hub** (`/hub`: widget, voce, meteo, musica, planner, temi) | Non fatta | è una dashboard per telefono/desktop con riproduzione audio, riconoscimento vocale e widget; l'app nativa non ha queste funzioni. Alternativa: aprire `/hub` nel browser. |
| **Occhio di dio** (`/globe`: mappa 3D, aerei, satelliti, terremoti, webcam, radio, livelli) | Non fatta | richiede un motore di mappe WebGL (MapLibre GL) e fonti dati web; in nativo senza web view non è fattibile. Alternativa: aprire `/globe` nel browser. |
| PWA, installazione, notifiche push, uso offline (`sw.js`, `manifest`) | Non applicabile / Non fatta | l'app è già un eseguibile nativo; le notifiche push non sono implementate. |

## Requisiti per compilare su Windows

Da `docs/windows-bootstrap.md` del repo di Blood (target Windows x86-64, sperimentale in 0.x):

- Windows 10 o 11 a 64 bit (x86-64).
- **LLVM**: `clang.exe` 16 o superiore e `lld-link.exe` nel `PATH` (o installati in Scoop / Visual
  Studio). In alternativa si può indicare un altro clang con la variabile `BLOOD_CC`.
- **Visual Studio Build Tools** con il carico di lavoro "Sviluppo desktop con C++" e un Windows SDK
  10 o 11.
- **PowerShell 7** (`pwsh`) per l'installer (va bene anche Windows PowerShell 5.1).
- Blood **0.0.26** o successivo.

## Passi esatti su Windows

1. Installare LLVM (per esempio `winget install LLVM.LLVM`) e Visual Studio Build Tools con C++ e
   Windows SDK (per esempio `winget install Microsoft.VisualStudio.2022.BuildTools`, poi dal
   Visual Studio Installer aggiungere "Sviluppo desktop con C++"). Aprire un **nuovo** terminale e
   controllare che `clang --version` e `lld-link --version` rispondano. Se Clang non è nel `PATH`,
   aggiungerlo (di solito `C:\Program Files\LLVM\bin`) oppure impostare
   `$env:BLOOD_CC = "C:\Program Files\LLVM\bin\clang.exe"`.

2. Installare Blood dalla release:

   ```powershell
   Invoke-WebRequest https://raw.githubusercontent.com/anomalyco/blood/HEAD/tools/install/install.ps1 -OutFile install.ps1
   pwsh -File install.ps1 -Version 0.0.26
   ```

   L'installer verifica lo SHA-256, installa in `%LOCALAPPDATA%\Programs\Blood` e aggiunge `bin` al
   `PATH` dell'utente. Aprire un nuovo terminale e controllare con `blood --version`.
   In alternativa si può scaricare a mano `blood-0.0.26-windows-x86_64.zip` dalla pagina delle
   release, scompattarlo e aggiungere la sua cartella `bin` al `PATH`.

3. Nella cartella di questo progetto:

   ```powershell
   blood check
   blood test
   blood build nokkdesk.main -o nokk-bacheche.exe
   ```

   `blood build` sul compilatore Windows produce un eseguibile Windows x86-64 e lo collega con
   `lld-link.exe` alla UCRT. Non servono altri file: `nokk-bacheche.exe` è autonomo (circa 3 MB).

4. Avviare:

   ```powershell
   .\nokk-bacheche.exe
   ```

5. Al primo avvio si apre da solo la schermata **Impostazioni**:
   - **Indirizzo del server**: già `http://127.0.0.1:8765`, cambiarlo se NOKK gira altrove.
   - **Chiave API**: la stessa chiave amministrativa usata dall'interfaccia web di NOKK (per le
     chiamate `/api/v1` e le bacheche).
   - **Il tuo nome in NOKK**: serve per la vista "Le mie card"; deve corrispondere al nome con cui le
     card sono assegnate (campo `assignee`).
   - **Utente web** e **Password web**: quelli del login di NOKK, per le rotte `/api/*` (Bot,
     Pipeline, Procedure, Memoria condivisa, Provider e modelli, Chiavi API, Telegram, Google,
     Promemoria, MCP, Plugin, Macchina, Export). Utente predefinito `nokk`. Se il server non ha la
     password (uso locale), lasciare vuota la password web.
   - **Tema**: Blood (predefinito) o NOKK.

   Premere **Salva**: l'app scrive `nokk-bacheche.json` accanto all'eseguibile e apre la Chat. Le
   impostazioni si riaprono dal pulsante **Impostazioni** nella barra laterale.

## Configurazione

`nokk-bacheche.json`, nella stessa cartella di `nokk-bacheche.exe`:

```json
{
  "url": "http://127.0.0.1:8765",
  "api_key": "nokk_...",
  "member": "Franz",
  "theme": "blood",
  "web_user": "nokk",
  "web_password": ""
}
```

- Se il file manca o non è JSON valido l'app parte con i valori predefiniti (URL
  `http://127.0.0.1:8765`, chiave, nome, utente e password vuoti, tema `blood`) e apre le
  Impostazioni.
- Un file senza `theme`, `web_user` o `web_password` (per esempio quello della versione precedente)
  viene letto con i valori predefiniti (tema `blood`, utente vuoto che diventa `nokk` alla prima
  chiamata, password vuota).
- Gli slash finali dell'URL vengono tolti, spazi iniziali e finali vengono ignorati.
- Chiave API e password web sono salvate **in chiaro** nel file: proteggere la cartella o il file.
- La chiave API viene inviata al server nell'intestazione `X-API-Key` sulle rotte `/api/v1`; sulle
  rotte web si usa `Authorization: Basic ...` quando la password web è impostata.

## Endpoint NOKK usati

| Azione | Metodo e percorso |
|---|---|
| Avviare una chat (anche con bot) | `POST /api/v1/chat` con `{"messages": [...], "stream": true, "bot_id": "..."}` → `{"job_id": "..."}` |
| Stato di un lavoro | `GET /api/v1/jobs/{id}` |
| Cronologia chat | `GET /api/v1/jobs` |
| Approvare o rifiutare un comando | `POST /api/v1/jobs/{id}/approval` |
| Annullare un lavoro | `POST /api/v1/jobs/{id}/cancel` |
| Eventi, task, memoria personale, uso, briefing, bacheche | come nella versione precedente (`/api/v1/...`) |
| Bot: elenco, salva, elimina, avvia | `GET /api/bots`, `POST /api/bots` con `{"action":"save"\|"delete"\|"run", ...}` |
| Pipeline tra bot | `GET /api/bot-pipelines`, `POST /api/bot-pipelines` con `{"action":"create"\|"choose"\|"delete", ...}` |
| Procedure | `GET /api/workflows`, `POST /api/workflows` (`save`/`delete`), `POST /api/workflows/run` |
| Memoria condivisa | `GET /api/memories`, `POST /api/memories` (`save`/`update`/`delete`) |
| Configurazione e modelli | `GET /api/config`, `GET /api/models`, `POST /api/models` |
| Chiavi API | `GET/POST /api/api-keys` (`set_enabled`/`create`/`revoke`) |
| Telegram | `GET/POST /api/telegram` (`connect`/`pair_code`/`disconnect`/`reminder`) |
| Google Calendar | `GET/POST /api/google-calendar` (`save`/`disconnect`) |
| Promemoria rapido | `POST /api/reminders` |
| Server MCP | `GET/POST /api/mcp` (`add`/`remove`/`test`) |
| Plugin installati | `GET /api/plugins` |
| Stato macchina | `GET /api/system`, `POST /api/machine` (`processes`/`network`/`volume_up`/`volume_down`/`mute`/`lock`) |
| Export | `GET /api/export`, `GET /api/calendar.ics` |

## Struttura del progetto

| File | Contenuto |
|---|---|
| `package.blood`, `package.lock` | Manifest Blood: dipendenze `http`, `ui`, `ui.app`, permessi, metadati Windows. |
| `main.blood` | Avvio: fornisce host di sistema, client HTTP (HTTP in chiaro e IP privati abilitati) e host finestra, poi `ui.app.run`. |
| `config.blood` | `Config` (anche `web_user`/`web_password`), palette del tema Blood e del tema NOKK, lettura/scrittura di `nokk-bacheche.json`. |
| `api.blood` | Tipi JSON, chiamate HTTP a NOKK (`/api/v1`), `ApiError` con messaggi in italiano. |
| `api_web.blood` | Client per le rotte web `/api/*` con HTTP Basic, tipi JSON e funzioni per bot, pipeline, procedure, memoria condivisa, config/modelli, chiavi API, Telegram, Google, promemoria, MCP, plugin, sistema/macchina ed export. |
| `cards.blood` | Funzioni pure: testo, date, ordinamento di liste/card/eventi, filtri e etichette di task, stati dei lavori chat, base64. |
| `app.blood` | Stato, messaggi, stili comuni, cornice della finestra (barra in alto, barra laterale, barra di stato), avvio e gestione dei messaggi. |
| `screen_boards.blood` | Schermata Bacheche e "Le mie card": disegno e azioni. |
| `screen_chat.blood` | Schermata Chat: messaggi, testo parziale, approvazioni, cronologia, chip del bot attivo. |
| `screen_plan.blood` | Schermate Calendario e Task: disegno e azioni. |
| `screen_bot.blood` | Schermata Bot: elenco, ricerca, modelli, editor, import/export JSON, uso in chat, attività, pipeline. |
| `screen_more.blood` | Schermata Altro: tutte le schede web (procedure, memoria condivisa, modelli, chiavi API, Telegram, Google, promemoria, MCP, plugin, macchina, export) con disegno e azioni. |
| `screen_settings.blood` | Schermata Impostazioni: connessione, utente/password web, tema, memoria, uso e briefing. |
| `flow.blood` | Aggiornamento della schermata corrente e conferma delle eliminazioni. |
| `*_tests.blood` | 82 test: configurazione e temi, API (con server finto di `pkg/http`), funzioni pure, flusso dell'app, bot e pipeline, schede di Altro, disegno headless delle finestre. |

## Cosa è stato verificato e cosa no

Verificato in questo ambiente (Linux x86-64, Blood 0.0.26, compilatore Clang 19):

- `blood check`: nessun errore.
- `blood test`: **82 test su 82 passati** con il motore nativo. Ai 72 della versione precedente si
  aggiungono:
  - base64 per HTTP Basic (`nokk:password` → valore atteso) e invio dell'intestazione
    `Authorization: Basic ...` sulle rotte web;
  - bot: lettura di `GET /api/bots`, editor da modello, validazioni (nome, ora `HH:MM`), salvataggio
    con corpo JSON completo, uso in chat con `bot_id` in `POST /api/v1/chat`, export/import JSON
    (anche JSON non valido), **Avvia ora**, eliminazione con conferma, 401 → messaggio «accesso web»;
  - pipeline: lettura, validazione argomento, scelta dei tre bot, creazione, scelta idea (con
    rifiuto della scelta vuota), eliminazione con conferma;
  - Altro: procedure (lettura, validazione, salvataggio con `id: null`, esecuzione, eliminazione,
    401), memoria condivisa (aggiunta, modifica, eliminazione), modelli (lettura, scelta,
    salvataggio), chiavi API (creazione con chiave segreta, attivazione/disattivazione, revoca),
    Telegram (token, `/pair`, promemoria, scollegamento), Google Calendar (salvataggio credenziali,
    disconnessione), promemoria rapido, MCP (aggiunta, prova, Playwright già presente, rimozione),
    export (`nokk-backup.json` e `nokk-calendario.ics` scritti davvero su `MemFs`), macchina
    (stato, processi, blocco schermo con conferma);
  - Impostazioni: salvataggio di utente/password web in `nokk-bacheche.json`, conservazione dei dati
    a parità di server, azzeramento di bot e selezione al cambio di server;
  - disegno headless (`ui.Scene`) di Bot (elenco, editor, pipeline) e di tutte le 11 schede di
    Altro, con presenza e dimensioni dei pulsanti e dei campi principali.
- `blood build nokkdesk.main -o /tmp/nokk-bacheche`: riuscito, binario nativo Linux di circa 3 MB.

**Non verificato** (in questo ambiente non c'erano Windows, né un display, né il server NOKK):

- Compilazione per Windows (`blood build ... -o nokk-bacheche.exe`): non eseguita. Il target Windows
  di Blood è sperimentale e il pacchetto `ui` richiede Direct3D 12 e DirectWrite: i passi sopra
  vengono dalla documentazione di Blood, non da una prova.
- Avvio reale della finestra, aspetto dei colori e interazione con mouse e tastiera: non provati; i
  test di disegno usano l'host headless di `ui`, non una finestra vera.
- Collegamento al server NOKK reale: non provato. Le rotte e i formati dei corpi sono stati
  confrontati con `app.py`, `bots.py`, `bot_pipelines.py`, `shared_memory.py`, `http_get.py`,
  `http_post.py`, `machine.py`, ma le chiamate sono verificate solo contro il server finto di
  `pkg/http`. In particolare non sono stati provati: autenticazione Basic reale con password web
  attiva, OAuth Google, salvataggio file su Windows, avvio di Playwright tramite MCP.
- Streaming token per token: l'app chiede `"stream": true` e mostra `partial_reply` a ogni
  interrogazione, ma non ha una connessione in streaming.
- Compilazione incrociata da Linux a Windows e collegamento HTTPS con certificati: non tentati.

## Cosa manca

- **Bot**: nessun limite locale oltre a quelli del server; la memoria si aggiunge voce per voce (non
  c'è import massivo); non c'è anteprima del risultato di «Avvia ora» dentro l'app oltre agli ultimi
  controlli; il JSON esportato si copia a mano (non c'è un file dialog).
- **Pipeline**: non c'è pausa (solo eliminazione); non si scelgono i bot della pipeline con un
  elenco a discesa (si scorrono a giro); niente integrazione Telegram.
- **Procedure**: niente parametri `{{nome}}`; niente import da prompt salvati del browser.
- **Altro**: provider/chiave API, personalità, voce, immagini, servizi locali, ambiente, utenti,
  sicurezza, aggiornamenti, doctor, registro attività e import del backup restano nella pagina
  Impostazioni del browser; i plugin si possono solo elencare; per Google Calendar il collegamento
  OAuth richiede il browser; l'emoji del bot si scrive in un campo di testo (niente selettore).
- **Chat**: niente allegati, foto, voce, ricerca globale, compattazione, provider per richiesta;
  chiamate sincrone.
- **Calendario, Task, Bacheche**: restano le mancanze della versione precedente (ricorrenze,
  promemoria su calendario, rinomina/elimina bacheche e liste, dettagli card, membri, commenti,
  checklist, ricerca/filtri).
- **Pagine non replicate**: Hub (`/hub`), Occhio di dio (`/globe`), login con sessione e ruoli,
  notifiche push. Per Hub e Occhio di dio l'alternativa è il browser.
