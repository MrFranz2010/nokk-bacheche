# NOKK desktop

App desktop **nativa per Windows** che fa da interfaccia a NOKK: Chat, Calendario, Task, Bacheche e
Impostazioni. È scritta interamente in [Blood](https://github.com/anomalyco/blood) (0.0.26). Una sola
finestra, nessuna web view: niente Electron, Tauri, WebView2 o HTML dentro. Il disegno usa il
pacchetto `ui` di Blood (host Win32 + Direct3D 12 + DirectWrite), le chiamate al server usano
`pkg/http`.

Tema predefinito **Blood** (rosso e nero): sfondo `#0a0a0a`, superfici `#141414`/`#1b1b1b`, testo
`#f5f5f5`/`#a3a3a3`, accento `#c8102e` (hover `#e01b36`), pericolo `#ff6b6b`, bordi `#2a2a2a`,
angoli netti (raggio 0), nessun gradiente e nessuna ombra. Nelle Impostazioni si può passare al tema
**NOKK** (il vecchio viola: sfondo `#0b0d17`, pannelli `#111326`/`#14172e`, testo
`#eef0ff`/`#a6abc9`, accento `#7c5cff`, pericolo `#ff5c7a`).

## Cosa fa

La finestra ha una barra in alto (sezione corrente, **Aggiorna**), una barra laterale a sinistra con
le cinque sezioni e una barra di stato in basso con i messaggi in italiano.

- **Chat**: si scrive un messaggio e si preme **Invia** (oppure Invio). Il server risponde con un
  identificativo di lavoro (`POST /api/v1/chat`); l'app lo interroga a intervalli brevi
  (`GET /api/v1/jobs/{id}`) e mostra il testo parziale mentre arriva (`partial_reply`). Se il server
  chiede di approvare un comando (`awaiting_approval`) compare un riquadro con comando, cartella e i
  pulsanti **Approva** / **Rifiuta** (`POST /api/v1/jobs/{id}/approval`). **Annulla richiesta**
  ferma il lavoro (`POST /api/v1/jobs/{id}/cancel`). **Nuova chat** svuota la conversazione. A
  destra c'è la **cronologia chat** (`GET /api/v1/jobs`): toccando una voce si vede la risposta
  (`GET /api/v1/jobs/{id}`).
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
- **Impostazioni**: indirizzo del server, chiave API, il proprio nome in NOKK, tema (Blood o NOKK,
  applicato subito), **Memoria personale** (elenco dei fatti con **Aggiungi** e **Dimentica**) e
  **Uso di oggi e briefing**. I valori di connessione e tema si salvano in `nokk-bacheche.json`
  accanto all'eseguibile.
- **Errori**: ogni chiamata fallita mostra un messaggio in italiano nella barra di stato (chiave
  sbagliata, server spento, elemento non trovato, risposta non valida, ...). L'app non si chiude e
  tiene i dati già caricati.

I testi dell'interfaccia sono in italiano; nomi di funzioni, tipi e commenti del codice sono in
inglese.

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
   - **Chiave API**: la stessa chiave amministrativa usata dall'interfaccia web di NOKK.
   - **Il tuo nome in NOKK**: serve per la vista "Le mie card"; deve corrispondere al nome con cui le
     card sono assegnate (campo `assignee`).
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
  "theme": "blood"
}
```

- Se il file manca o non è JSON valido l'app parte con i valori predefiniti (URL
  `http://127.0.0.1:8765`, chiave e nome vuoti, tema `blood`) e apre le Impostazioni.
- Un file senza `theme` (per esempio quello della versione precedente) viene letto con il tema
  `blood`.
- Gli slash finali dell'URL vengono tolti, spazi iniziali e finali vengono ignorati.
- La chiave è salvata **in chiaro** nel file, come `dock.json`: proteggere la cartella o il file.
- La chiave viene inviata al server nell'intestazione `X-API-Key`.

## Endpoint NOKK usati

| Azione | Metodo e percorso |
|---|---|
| Avviare una chat | `POST /api/v1/chat` con `{"messages": [...], "stream": true}` → `{"job_id": "..."}` |
| Stato di un lavoro | `GET /api/v1/jobs/{id}` (stato, `partial_reply`, `reply`, `error`, `hint`, `details`, `action`) |
| Cronologia chat | `GET /api/v1/jobs` |
| Approvare o rifiutare un comando | `POST /api/v1/jobs/{id}/approval` con `{"action_id": "...", "approved": true\|false, "source": "cli"}` |
| Annullare un lavoro | `POST /api/v1/jobs/{id}/cancel` con `{}` |
| Eventi | `GET /api/v1/calendar/events?from=...&to=...`, `POST /api/v1/calendar/events`, `PATCH /api/v1/calendar/events/{id}`, `DELETE /api/v1/calendar/events/{id}` |
| Task | `GET /api/v1/tasks`, `POST /api/v1/tasks`, `PATCH /api/v1/tasks/{id}`, `DELETE /api/v1/tasks/{id}` |
| Memoria personale | `GET /api/v1/memory`, `POST /api/v1/memory` con `{"action": "add"\|"forget", "fact": "..."}` |
| Uso di oggi | `GET /api/v1/usage` |
| Briefing | `GET /api/v1/briefing` |
| Elenco bacheche | `GET /api/v1/boards` |
| Creare una bacheca | `POST /api/v1/boards` con `{"name": "...", "creator": "..."}` |
| Bacheca con liste e card | `GET /api/v1/boards/{id}` |
| Creare una lista | `POST /api/v1/boards/{id}/lists` con `{"name": "..."}` |
| Le mie card | `GET /api/v1/boards/{id}/my-cards?member={nome}&view={todo\|today\|overdue}` |
| Creare una card | `POST /api/v1/lists/{id}/cards` con `{"title": "..."}` |
| Spuntare una card | `PATCH /api/v1/cards/{id}` con `{"done": true\|false}` |
| Spostare una card | `POST /api/v1/cards/{id}/move` con `{"list_id": "..."}` |
| Eliminare una card | `DELETE /api/v1/cards/{id}` |

## Struttura del progetto

| File | Contenuto |
|---|---|
| `package.blood`, `package.lock` | Manifest Blood: dipendenze `http`, `ui`, `ui.app`, permessi, metadati Windows. |
| `main.blood` | Avvio: fornisce host di sistema, client HTTP (HTTP in chiaro e IP privati abilitati) e host finestra, poi `ui.app.run`. |
| `config.blood` | `Config`, palette del tema Blood e del tema NOKK, lettura/scrittura di `nokk-bacheche.json`. |
| `api.blood` | Tipi JSON, chiamate HTTP a NOKK, `ApiError` con messaggi in italiano. |
| `cards.blood` | Funzioni pure: testo, date, ordinamento di liste/card/eventi, filtri e etichette di task, stati dei lavori chat. |
| `app.blood` | Stato, messaggi, stili comuni, cornice della finestra (barra in alto, barra laterale, barra di stato), avvio e gestione dei messaggi. |
| `screen_boards.blood` | Schermata Bacheche e "Le mie card": disegno e azioni. |
| `screen_chat.blood` | Schermata Chat: messaggi, testo parziale, approvazioni, cronologia. |
| `screen_plan.blood` | Schermate Calendario e Task: disegno e azioni. |
| `screen_settings.blood` | Schermata Impostazioni: connessione, tema, memoria, uso e briefing. |
| `flow.blood` | Aggiornamento della schermata corrente e conferma delle eliminazioni. |
| `*_tests.blood` | 72 test: configurazione e temi, API (con server finto di `pkg/http`), funzioni pure, flusso dell'app, disegno headless della finestra. |

## Cosa è stato verificato e cosa no

Verificato in questo ambiente (Linux x86-64, Blood 0.0.26, compilatore Clang 19):

- `blood check`: nessun errore.
- `blood test`: **72 test su 72 passati** con il motore nativo. Coprono: round-trip di
  `nokk-bacheche.json` (anche senza `theme`), tema predefinito e palette; URL, intestazioni, corpi
  JSON e mappatura degli errori (401, 404, 400, 500, JSON non valido, campi mancanti, connessione
  rifiutata) con il server finto di `pkg/http`; ordinamento di liste, card ed eventi, filtri delle
  task, etichette dei lavori chat; flusso completo dell'app (bacheche e "Le mie card", chat con
  testo parziale, approvazione, completamento, errore, annullamento e cronologia, calendario con
  creazione/modifica/eliminazione, task con creazione/spunta/modifica/filtro/eliminazione,
  impostazioni con salvataggio, cambio tema, memoria, uso e briefing, errore 500 che non perde i
  dati, server spento); disegno headless della finestra con `ui.Scene` (barra superiore, barra
  laterale, barra di stato, Bacheche e "Le mie card", Chat con messaggi, approvazione e cronologia,
  Calendario, Task, Impostazioni, tema NOKK).
- `blood build nokkdesk.main -o /tmp/nokk-bacheche`: riuscito, binario nativo Linux di circa 3 MB.
- `blood lint`: nessun errore; restano avvisi di stile (gestione di alcuni `catch` di ripiego,
  `.clone()` su stringhe letterali).

**Non verificato** (in questo ambiente non c'era Windows, né un display, né il server NOKK):

- Compilazione per Windows (`blood build ... -o nokk-bacheche.exe`): non eseguita. Il target Windows
  di Blood è sperimentale e il pacchetto `ui` richiede Direct3D 12 e DirectWrite: i passi sopra
  vengono dalla documentazione di Blood, non da una prova.
- Avvio reale della finestra, aspetto dei colori e interazione con mouse e tastiera (Invio nella
  chat, scorrimento, campi di testo): non provati; i test di disegno usano l'host headless di `ui`,
  non una finestra vera.
- Collegamento al server NOKK reale: non provato; le chiamate sono verificate solo contro il server
  finto di `pkg/http` e seguono le rotte di NOKK (`app.py`, `board_routes.py`, `dock_routes.py`,
  `API.md`).
- Streaming token per token: l'app chiede `"stream": true` e mostra `partial_reply` a ogni
  interrogazione, ma non ha una connessione in streaming; la frequenza di aggiornamento dipende dal
  timer (circa 250-400 ms).
- Compilazione incrociata da Linux a Windows: non tentata.
- Collegamento HTTPS con certificati: il pacchetto `http` gestisce TLS, ma non è stato provato qui
  (l'URL predefinito è HTTP in chiaro su 127.0.0.1).

## Cosa manca

- **Chat**: nessuna sezione per commenti, checklist, allegati o file; niente modifica o ripristino
  di messaggi; niente auto-scorrimento (i messaggi sono mostrati dal più recente in alto, così la
  risposta in arrivo resta visibile); le chiamate al server sono sincrone, quindi la finestra non
  risponde per la durata di ogni singola chiamata.
- **Calendario**: niente ricorrenze, promemoria o notifiche; niente vista a griglia per mese o
  settimana; le date sono validate dal server, non dall'app.
- **Task**: niente sotto-attività o ordinamento manuale.
- **Bacheche**: non si rinominano né eliminano liste o bacheche; non si modificano i dettagli di una
  card (descrizione, etichetta, colore, scadenza, assegnatario); "Le mie card" richiede il nome
  inserito a mano nelle Impostazioni e usa la bacheca selezionata; non c'è una vista "tutte le
  bacheche"; le colonne si restringono per stare nella larghezza della finestra, senza scorrimento
  orizzontale.
- **Generale**: nessun workflow di approvazione diverso da "Approva/Rifiuta", nessuna notifica,
  aggiornamento automatico o icona personalizzata; chiave API in chiaro nel file di configurazione.
