# NOKK Bacheche

App desktop **nativa per Windows** che fa da interfaccia per le bacheche di NOKK, scritta
interamente in [Blood](https://github.com/anomalyco/blood) (0.0.26). Una sola finestra, nessuna web
view: niente Electron, Tauri, WebView2 o HTML dentro. Il disegno usa il pacchetto `ui` di Blood
(host Win32 + Direct3D 12 + DirectWrite), le chiamate al server usano `pkg/http`.

Tema NOKK: scuro, piatto, sfondo `#0b0d17`, pannelli `#111326`/`#14172e`, testo
`#eef0ff`/`#a6abc9`, accento `#7c5cff`, pericolo `#ff5c7a`, angoli netti (raggio 0), nessun gradiente
e nessuna ombra.

## Cosa fa

- **Bacheche**: elenco delle bacheche a sinistra (`GET /api/v1/boards`); scegliendo una bacheca si
  caricano liste e card (`GET /api/v1/boards/{id}`).
- **Liste in colonna**: una colonna per lista, ordinata per `position`; dentro le card ordinate per
  `position`, con etichetta, scadenza, assegnatario.
- **Creare una card**: campo "Titolo nuova card" in fondo a ogni colonna, pulsante **Aggiungi**
  (`POST /api/v1/lists/{id}/cards`).
- **Spuntare una card**: pulsante **DA FARE** / **FATTA** su ogni card (`PATCH /api/v1/cards/{id}`).
- **Spostare una card di lista**: pulsante **Sposta…** sulla card, poi il nome della lista di
  destinazione (`POST /api/v1/cards/{id}/move`).
- **Le mie card**: vista con tre colonne **Da fare / Oggi / In ritardo** per la bacheca scelta
  (`GET /api/v1/boards/{id}/my-cards?member=...&view=todo|today|overdue`). Da questa vista si può
  spuntare o spostare una card; per crearne una bisogna tornare in **Bacheche**.
- **Impostazioni**: finestra con indirizzo del server, chiave API e il proprio nome in NOKK. I valori
  sono salvati in `nokk-bacheche.json` accanto all'eseguibile (stile `dock.json`).
- **Errori**: ogni chiamata fallita mostra un messaggio in italiano nella barra di stato (chiave
  sbagliata, server spento, bacheca non trovata, risposta non valida, ...). L'app non si chiude e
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

5. Al primo avvio si apre da solo il pannello **Impostazioni**:
   - **Indirizzo del server**: già `http://127.0.0.1:8765`, cambiarlo se NOKK gira altrove.
   - **Chiave API**: la stessa chiave amministrativa usata dall'interfaccia web di NOKK.
   - **Il tuo nome in NOKK**: serve per la vista "Le mie card"; deve corrispondere al nome con cui le
     card sono assegnate (campo `assignee`).

   Premere **Salva**: l'app scrive `nokk-bacheche.json` accanto all'eseguibile e carica le bacheche.
   Le impostazioni si riaprono dal pulsante **Impostazioni** in alto.

## Configurazione

`nokk-bacheche.json`, nella stessa cartella di `nokk-bacheche.exe`:

```json
{
  "url": "http://127.0.0.1:8765",
  "api_key": "nokk_...",
  "member": "Franz"
}
```

- Se il file manca o non è JSON valido l'app parte con i valori predefiniti (URL
  `http://127.0.0.1:8765`, chiave e nome vuoti) e apre le Impostazioni.
- Gli slash finali dell'URL vengono tolti, spazi iniziali e finali vengono ignorati.
- La chiave è salvata **in chiaro** nel file, come `dock.json`: proteggere la cartella o il file.
- La chiave viene inviata al server nell'intestazione `X-API-Key`.

## Endpoint NOKK usati

| Azione | Metodo e percorso |
|---|---|
| Elenco bacheche | `GET /api/v1/boards` |
| Bacheca con liste e card | `GET /api/v1/boards/{id}` |
| Le mie card | `GET /api/v1/boards/{id}/my-cards?member={nome}&view={todo\|today\|overdue}` |
| Creare una card | `POST /api/v1/lists/{id}/cards` con `{"title": "..."}` |
| Spuntare una card | `PATCH /api/v1/cards/{id}` con `{"done": true\|false}` |
| Spostare una card | `POST /api/v1/cards/{id}/move` con `{"list_id": "..."}` |

## Struttura del progetto

| File | Contenuto |
|---|---|
| `package.blood`, `package.lock` | Manifest Blood: dipendenze `http`, `ui`, `ui.app`, permessi, metadati Windows. |
| `main.blood` | Avvio: fornisce host di sistema, client HTTP (HTTP in chiaro e IP privati abilitati) e host finestra, poi `ui.app.run`. |
| `config.blood` | `Config`, percorso e lettura/scrittura di `nokk-bacheche.json`. |
| `api.blood` | Tipi JSON, chiamate HTTP a NOKK, `ApiError` con messaggi in italiano. |
| `cards.blood` | Funzioni pure su liste e card (ordinamento, filtro, testo della riga). |
| `app.blood` | Stato, messaggi, disegno della finestra (tema NOKK) e gestione delle azioni. |
| `*_tests.blood` | 38 test: configurazione, API (con server finto di `pkg/http`), liste/card, flusso dell'app, disegno headless della finestra. |

## Cosa è stato verificato e cosa no

Verificato in questo ambiente (Linux x86-64, Blood 0.0.26, compilatore Clang 19):

- `blood check`: nessun errore.
- `blood test`: **38 test su 38 passati** con il motore nativo. Coprono: round-trip di
  `nokk-bacheche.json` su file system in memoria; URL, intestazioni, corpi JSON e mappatura degli
  errori (401, 404, 400, 500, JSON non valido, campi mancanti, connessione rifiutata) con il server
  finto di `pkg/http`; ordinamento di liste e card; flusso completo dell'app (caricamento bacheche,
  creazione card, card vuota, spunta, spostamento, "Le mie card", errore 500 che non perde i dati,
  server spento, primo avvio con Impostazioni e salvataggio); disegno headless della finestra con
  `ui.Scene` (barra superiore, elenco bacheche, colonne, pulsanti di spostamento della card
  selezionata, tre colonne di "Le mie card", pannello Impostazioni, schermata vuota) e relative
  posizioni misurate.
- `blood build nokkdesk.main -o /tmp/nokk-bacheche`: riuscito, binario nativo Linux di circa 3 MB.
- `blood lint`: nessun errore; restano avvisi di stile (gestione di alcuni `catch` di ripiego e
  parametri `str` adiacenti).

**Non verificato** (in questo ambiente non c'era Windows, né un display, né il server NOKK):

- Compilazione per Windows (`blood build ... -o nokk-bacheche.exe`): non eseguita. Il target Windows
  di Blood è sperimentale e il pacchetto `ui` richiede Direct3D 12 e DirectWrite: i passi sopra
  vengono dalla documentazione di Blood, non da una prova.
- Avvio reale della finestra e interazione con mouse e tastiera: non provati; i test di disegno
  usano l'host headless di `ui`, non una finestra vera.
- Collegamento al server NOKK reale: non provato; le chiamate sono verificate solo contro il server
  finto di `pkg/http` e seguono `API.md` e `board_routes.py` di NOKK.
- Compilazione incrociata da Linux a Windows: non tentata.
- Collegamento HTTPS con certificati: il pacchetto `http` gestisce TLS, ma non è stato provato qui
  (l'URL predefinito è HTTP in chiaro su 127.0.0.1).

## Cosa manca

- Nessuna creazione, rinomina o eliminazione di liste; nessuna modifica di bacheca.
- Nessuna modifica dei dettagli di una card (descrizione, etichetta, colore, scadenza,
  assegnatario), checklist, commenti o allegati: si vedono solo i campi principali.
- "Le mie card" richiede il nome inserito a mano nelle Impostazioni e usa la bacheca selezionata;
  non c'è una vista "tutte le bacheche".
- Le colonne si restringono per stare nella larghezza della finestra: non c'è scorrimento
  orizzontale, con molte liste diventano strette. Le card in eccesso scorrono in verticale.
- Le chiamate HTTP sono sincrone nel gestore dei messaggi: con il server lento la finestra non
  risponde per la durata della chiamata.
- Non ci sono notifiche, aggiornamento automatico né icone personalizzate.
