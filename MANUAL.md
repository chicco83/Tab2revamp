# MANUAL — Tab2revamp
Versione: v0.1.19 — 2026-11-19 09:00 (ora del PC, branch installer-tab2monitor)

Galaxy Tab 2 10.1 (GT-P5100) come display delle risorse di un PC Windows.

---
## 1. Lato Windows

### 1.1 Requisiti
- Python 3.8+ (`python` nel PATH) — https://www.python.org
- (Consigliato) **LibreHardwareMonitor** per GPU e temperature:
  avviarlo come amministratore → *Options → Remote Web Server → Run* (porta 8085).
  Senza LHM la dashboard funziona lo stesso, con GPU/temperature vuote.
- (Per USB) **Android Platform Tools** (`adb`) nel PATH. Su questo PC adb è in
  `%LOCALAPPDATA%\Android\Sdk\platform-tools` (non nel PATH): in Git Bash
  `export PATH="$PATH:/c/Users/<utente>/AppData/Local/Android/Sdk/platform-tools"`.
- Script `.sh` da **Git Bash**: dalla v0.1.2 impostano `MSYS_NO_PATHCONV=1` da soli
  (per comandi `adb shell` a mano con percorsi `/sys/...` va esportata anche nella shell).

### 1.2 Avvio
Doppio clic su `windows/agent/start_tab2monitor_v0.1.0_20261021-1845.cmd`:
installa `psutil` se manca, esegue `adb reverse tcp:8090 tcp:8090` se trova adb,
avvia il server su `http://0.0.0.0:8090`.
Verifica dal PC: aprire `http://localhost:8090` nel browser.

Firewall: per l'uso via Wi‑Fi consentire Python sulle reti private (porta 8090).

### 1.3 Avvio automatico (opzionale)
Utilità di pianificazione → Crea attività → Trigger "All'accesso" → Azione: il file `.cmd`.

---
## 2. Lato tablet

### 2.1 Preparazione
1. Impostazioni → Info sul dispositivo → toccare 7 volte "Numero build".
2. Opzioni sviluppatore → **Debug USB** attivo; collegare al PC e autorizzare.
3. Opzioni sviluppatore → *Limite processi in background* = 2.

### 2.2 Diagnosi (sola lettura)
```
bash android/diagnose_v0.1.2_20261021-2150.sh
```
Genera `android/logs/diag_<data>.txt` (modello, ROM, RAM, CPU, spazio, app). Da
conservare come baseline prima/dopo.

### 2.3 Ottimizzazione e apertura dashboard
```
bash android/tune_v0.1.2_20261021-2150.sh             # tuning + dashboard via USB
bash android/tune_v0.1.2_20261021-2150.sh --debloat   # anche disattivazione app inutili
URL=http://192.168.1.10:8090 bash android/tune_v0.1.2_20261021-2150.sh   # via Wi-Fi
```
- Animazioni a 0, schermo sempre acceso in carica, landscape, luminosità bassa.
- `adb reverse` richiede **Android 5.0+**: sullo stock 4.x usare la modalità Wi‑Fi.
- Ripristino: `adb shell pm enable <pacchetto>`, scale animazioni a 1.
- **Stock 4.2.2 senza root** (situazione verificata 2026-10-21): `pm disable-user` si blocca,
  lo script v0.1.2 salta il debloat. Alternative: disattivare a mano da
  *Impostazioni → Gestione applicazioni → Tutte → app → Disattiva*, oppure root (sez. 3).
- Con root (`su` presente) lo script usa `su -c pm disable <pacchetto>`.
- Wi‑Fi verificato: tablet e PC sulla stessa LAN, URL `http://<IP-PC>:8090`; il ping dal
  tablet fallisce (Windows blocca ICMP) ma l'HTTP funziona.
- Usare **Chrome** (lo script lo apre se installato): il browser stock 4.2 lascia artefatti.

### 2.4 APK nativa Tab2Monitor (consigliata, dalla v0.1.5)
Sostituisce Jelly + dashboard web: ~15 MB di RAM invece di 60–100, schermo intero, avvio al boot.

**Build** (PC, Git Bash; serve solo ciò che è già installato: Android SDK in
`%LOCALAPPDATA%\Android\Sdk` e il JDK di Android Studio, oppure `JAVA_HOME`):
```
bash android/tab2monitor_app/build_tab2monitor_v0.9.0_20261022-0310.sh
```
Risultato: `android/tab2monitor_app/dist/Tab2Monitor_v0.9.0.apk` (non versionata in git).
Lo script di installazione prende l'APK con la versione più alta in `dist/`.

**Installazione** (tablet in USB, server Windows avviato):
```
URL=http://192.168.1.237:8090 bash android/install_tab2monitor_v0.1.0_20261021-2350.sh
```
Installa, fa `adb reverse`, toglie il fumetto "schermo intero", chiude Jelly, apre l'app (il primo
avvio manuale serve perché funzioni l'avvio al boot) e salva l'URL Wi‑Fi di riserva.
Con `-home` l'app diventa anche la schermata Home (kiosk); `-nohome` la toglie.

**Uso**
- Pallino verde = dati freschi; rosso + schede velate = nessuna risposta da più di 5 s.
  In alto a destra "USB" o "Wi‑Fi" dice da dove arrivano i dati.
- Ordine dei tentativi: `http://127.0.0.1:8090` (USB), poi l'URL Wi‑Fi. Dopo un riavvio del tablet
  `adb reverse` è perso e l'app passa da sola al Wi‑Fi (il Wi‑Fi del tablet deve essere acceso).
- **Pagine** (v0.4.0): 1 "Sistema" (CPU, core, storico, RAM, Claude, rete, dischi, processi),
  2 "GPU e sensori" (una scheda per GPU con carico, VRAM e tutti i suoi sensori; poi un box per
  hardware - CPU, scheda madre, RAM, dischi, ... - con le sue temperature e le sue ventole).
  Cambiano da sole ogni `page_sec` secondi (impostazioni, default 15; 0 = ferme); **tocco** = pagina
  successiva. La pagina GPU resta 60 s se una GPU supera il 30% (entrambi i valori nelle impostazioni).
  Pallini e nome della pagina al centro dell'intestazione.
- **Icone**: lancetta = carico (blu < 70%, giallo < 90%, rosso), termometro = temperatura
  (blu < 60 °C, giallo < 80 °C, rosso), ventola che gira in proporzione agli RPM (grigia = ferma).
  Le ventole animate costano ~17–21% di CPU del tablet: si spengono da Impostazioni → "Ventole animate".
- **Dischi**: con un server che invia `r`/`w` per disco, ogni disco ha lettura ↓ e scrittura ↑ e un
  pallino verde quando è attivo; altrimenti si vedono i totali.
- **Impostazioni**: **ingranaggio** in alto a destra (v0.4.0) oppure **tenere premuto** lo schermo ~1 s. Interruttori per:
  sorgenti dati (USB, Wi‑Fi e relativo URL), ciascun pannello (CPU, core, storico, RAM, GPU,
  temperature, rete, disco, processi), avvio al boot, intervallo di aggiornamento (ms).
  "Chiudi" o Indietro → la dashboard rilegge tutto subito. I pannelli spenti lasciano spazio agli altri;
  se tutte le sorgenti sono spente compare "Nessuna sorgente dati attiva".
- **Pannello Claude** (v0.3.0): token consumati da Claude Code sul PC (blocco 5 h con orario di fine,
  oggi, output, letti da cache, 7 giorni, modello più usato). Richiede un server che invii il campo
  `claude`; altrimenti mostra "dati non disponibili". Si spegne da Impostazioni → "Claude" o
  `--ez p_claude false`. Non mostra la % del limite del piano claude.ai.
- **Presenza** (v0.6.0, opzione "Presenza (fotocamera frontale)" nelle impostazioni, spenta di default):
  la fotocamera frontale guarda se c'è movimento o un volto; dopo N secondi senza nessuno (default 120)
  lo schermo si spegne, al primo movimento/volto si riaccende sulla dashboard.
  Per lo spegnimento **reale** serve "Attiva spegnimento reale" (amministratore dispositivo); senza,
  lo schermo diventa solo nero a luminosità minima (un tocco lo riaccende). Da PC:
  ```
  adb shell pm grant it.tab2revamp.monitor android.permission.CAMERA
  adb shell dpm set-active-admin it.tab2revamp.monitor/.AdminReceiver
  adb shell am start -n it.tab2revamp.monitor/.MainActivity --ez presence true --ei presence_off_sec 120 --ei presence_sens 20
  ```
  Disattivare: interruttore nelle impostazioni o `--ez presence false`; togliere l'amministratore:
  `adb shell dpm remove-active-admin it.tab2revamp.monitor/.AdminReceiver` (va fatto prima di
  disinstallare l'APK). Log: `adb logcat -s Tab2Presence`. Al buio il movimento non viene visto.
- **Carico** (v0.8.0, impostazioni → "Carico"): se CPU, GPU, RAM o VRAM superano la soglia lo schermo
  si riaccende e resta acceso finché il carico dura (anche senza nessuno davanti). "Adesso: ..." mostra
  cosa sta tenendo acceso lo schermo.
- **Allarmi temperatura** (v0.8.0, impostazioni → "Allarmi temperatura (voce)", spenti di default):
  voce italiana quando un sensore supera la soglia; soglia generale + una casella per ogni sensore
  (vuoto = generale, 0 = mai). "Prova voce" per sentire l'audio. Serve il motore **Pico**: se è stato
  disattivato, `adb shell pm enable com.svox.pico` (il debloat `tune_v0.1.4` non lo tocca più).
- **Animazioni** (v0.9.0): "Animazioni fluide" (valori e grafici scorrono invece di scattare) e
  "Gauge check all'accensione" (indicatori al massimo e ritorno alla lettura reale in ~2,3 s quando lo
  schermo si accende; non al cambio pagina) nelle impostazioni, entrambe attive di default. In alto a destra, in piccolo, il carico
  di CPU e RAM del tablet.
- **Tablet al rovescio** (v0.9.2): Impostazioni → "Capovolgi l'interfaccia di 180 gradi" (o
  `--ez flip180 true`). Non è automatico: il driver dei sensori è disattivato.
- Uscire: scorrere dal bordo per far comparire le barre → Home/Indietro.
- Configurazione da PC:
  ```
  adb shell am start -n it.tab2revamp.monitor/.MainActivity --es url http://<IP-PC>:8090
  adb shell am start -n it.tab2revamp.monitor/.MainActivity --ei poll_ms 2000
  adb shell am start -n it.tab2revamp.monitor/.MainActivity --ez autostart false
  adb shell am start -n it.tab2revamp.monitor/.MainActivity --ez p_gpu false --ez src_usb false
  adb shell am start -n it.tab2revamp.monitor/.SettingsActivity
  ```
  Chiavi booleane: `src_usb`, `src_wifi`, `p_cpu`, `p_cores`, `p_hist`, `p_ram`, `p_gpu`, `p_temps`, `p_net`, `p_disk`, `p_procs`, `p_claude`, `p_fans`, `anim_fans`.
  Intere (`--ei`): `poll_ms`, `page_sec`, `gpu_busy_pct`, `gpu_busy_sec`, `presence_off_sec`, `presence_sens`.
  Booleane con default falso: `presence`, `alarm_on`; `load_wake`, `anim_smooth`, `gauge_check` (default vero).
  Soglie (`--ei`): `th_cpu`, `th_gpu`, `th_ram`, `th_vram`, `alarm_def`.
- Disinstallare: `adb uninstall it.tab2revamp.monitor` (dashboard in Jelly con `tune_v0.1.3`).

---
## 3. Refactor Android (ROM custom) — da eseguire nella sessione locale

> ⚠️ Operazione a rischio (brick/perdita IMEI). Procedere solo dopo la diagnosi.
> Fonti, versioni di TWRP/ROM ed eventuale repartition **vanno verificate al
> momento** (i build per Tab 2 sono non ufficiali, codename `espresso3g`/`p5100`).

0. Verifica file: `sha256sum twrp-3.4.0-0-espresso3g.img.tar` deve dare
   `7e90f863da0d0a64e45acb3d4aba8a53bd32e17b36b77d965b8f1290f91f789d` (valore ufficiale twrp.me).
   I binari (TWRP, Odin, ROM, backup) stanno nella cartella repo ma sono esclusi da `.gitignore`.
1. **Backup**: foto/dati utente; poi in TWRP backup della partizione **EFS**
   (IMEI/rete mobile) e copiarlo sul PC. Senza EFS il 3G non funziona più.
   In TWRP (adb gira come root): `adb shell dd if=/dev/block/mmcblk0p1 of=/tmp/efs.img`
   e `adb pull /tmp/efs.img` — **verificare prima** che p1 sia EFS
   (`ls -l /dev/block/platform/omap/omap_hsmmc.1/by-name/`; mmcblk0p1 = 20 MB come /efs).
   Conservare anche il backup EFS fatto dall'interfaccia TWRP (Backup → EFS).
2. Batteria > 60 %.
3. Download mode (Power + Volume giù) → flash TWRP con **Odin** (Windows) o
   **Heimdall** (Linux). File verificato: `twrp-3.4.0-0-espresso3g.img.tar` (7,2 MB)
   da https://eu.dl.twrp.me/espresso3g/ (pagina: twrp.me → Samsung Galaxy Tab 2 GSM unified,
   p3100/p5100). Odin: slot PDA/AP, togliere "Auto Reboot", poi Volume su + Power
   direttamente in TWRP (al primo avvio normale lo stock sovrascrive la recovery).
   Il contatore download aumenta di 1.
3b. Root dello stock (opzionale): da TWRP flash dello zip SuperSU 2.82 (Magisk non supporta 4.2).
   Poi `bash android/tune_v0.1.2_20261021-2150.sh --debloat` usa `su`.
4. Avvio in recovery (Power + Volume su) → Wipe: system, data, cache, dalvik.
5. Flash ROM leggera — scelta: `lineage-14.1_espresso3g-7.1.2-20200623-1945.zip`
   (andi34, MD5 `b6df6ac6041d68a4ae3ac9a65b32027b`), **senza GApps**. Verificare l'MD5 sul PC
   (`md5sum`), poi in TWRP: Advanced → ADB Sideload → `adb sideload <zip>`
   (oppure `adb push <zip> /sdcard/` e Install). Android 7.1 consente `adb reverse`.
   Niente RIL: 3G e SMS non funzionano con questa ROM.
   Se l'installazione fallisce con **E1001 / cause 101** subito dopo il wipe: `/cache` non è
   montata → `adb shell twrp mount /cache` e reinstallare.
   Da PC, in TWRP, il wipe si può fare via adb: `adb shell twrp wipe system|data|cache|dalvik`
   (`data` non tocca i file utente) e `adb shell twrp install /sdcard/<zip>`.
6. Primo avvio (5–10 min). LineageOS parte con **debug USB spento**: Impostazioni → Info →
   7 tocchi su Numero build → Opzioni sviluppatore → Debug Android. Poi
   `bash android/tune_v0.1.4_20261022-0250.sh --debloat` (via USB con `adb reverse`, apre Jelly).
6b. rild (3G) in loop al 50% CPU: `adb root && adb remount`, salvare `/system/etc/init/rild.rc`,
   aggiungere la riga `    disabled` sotto `service ril-daemon`, riavviare. 3G/SMS non
   funzionano comunque con questa ROM; IMEI/EFS non vengono toccati.
6c. SensorService al 50% CPU (bug dell'HAL sensori, pollfd non inizializzata): disattivare l'HAL.
   ```
   adb root && adb remount
   adb pull /system/lib/hw/sensors.omap4.so backup/lineage14.1_20200623/sensors.omap4.so.orig
   adb shell mv /system/lib/hw/sensors.omap4.so /system/lib/hw/sensors.omap4.so.off
   adb reboot
   ```
   Effetto: niente rotazione/luminosità automatiche (inutili con l'APK in landscape fisso).
   Ripristino: `adb shell mv /system/lib/hw/sensors.omap4.so.off /system/lib/hw/sensors.omap4.so` e riavvio.
   Va rifatto dopo ogni reflash della ROM.
7. Controllo IMEI: Impostazioni → Info → Stato.

---
## 4. Risoluzione problemi
| Sintomo | Causa / Rimedio |
|---|---|
| Pallino rosso in alto a destra | server non raggiungibile: verificare `.cmd` aperto, `adb reverse`, firewall |
| GPU "--" | LibreHardwareMonitor non avviato o web server spento (porta 8085) |
| Temperature CPU assenti | LHM va eseguito come amministratore |
| Pagina lenta | ridurre `POLL_MS` a 2000 nella dashboard; valutare app nativa |
| `adb reverse` errore | Android < 5.0 → usare Wi‑Fi |
| `adb devices` = unauthorized | accettare "Consentire debug USB?" sul tablet (spuntare "Consenti sempre") |
| ADB in Wi-Fi sparisce dopo il riavvio | una volta sola: `SERIAL=192.168.1.234:5555 bash android/adb_wifi_persist_v0.1.0_20261023-0930.sh` (imposta `persist.adb.tcp.port`; `--off` per togliere) |
| `adb connect` resta "offline" | sul tablet spegnere e riaccendere "Debug ADB in rete" (adbd bloccato) o accettare la richiesta di autorizzazione |
| adb non vede il tablet dopo `adb root` | PowerShell: `Get-Process adb \| Stop-Process -Force`, poi `adb devices` |
| Git Bash + `adb pull` su `/g/...` con `MSYS_NO_PATHCONV=1` | usare percorsi Windows `G:/...` |
| Dashboard in verticale | `adb shell settings put system user_rotation 0` (Tab 2 10.1 è nativamente orizzontale) |
| APK: "In attesa del server Tab2Monitor…" | server Windows spento, oppure `adb reverse` perso (riavvio) e Wi‑Fi del tablet spento (`adb shell svc wifi enable`) o URL Wi‑Fi non impostato (`--es url`) |
| Build APK: `invalid flag: /g/Il` o percorso spezzato | usare lo script di build (gestisce gli spazi); non chiamare `d8.bat` a mano |
| SensorService al 50% CPU | bug dell'HAL `sensors.omap4.so` (pollfd non inizializzata): disattivarlo, sez. 3 punto 6c |
| Script tune bloccato su "disable ..." | stock < 4.3 senza root; usare v0.1.2; uccidere i `pm` orfani: `adb shell ps` → `adb shell kill <pid>` degli `app_process` dell'utente shell |

## Server Windows v0.2.0 (2026-10-22)
- Avvio manuale: `windows/agent/start_tab2monitor_v0.2.0_20261022-0055.cmd` (tasto destro → Esegui come
  amministratore per CPU/scheda madre/ventole). `adb reverse` lo rifà il server da solo.
- Avvio automatico all'accesso: doppio clic su `install_tab2monitor_service_v0.2.1_20261112-1510.cmd` (crea l'attività con priorità normale, 4)
  (UAC). Togliere: stesso .cmd con `-Remove`. Log: `windows/agent/logs/tab2monitor_service.log`.
- Sensori: dopo un nuovo download di LHM in `windows/lhm/LibreHardwareMonitor_vX/` ricompilare
  `bash windows/agent/sensors/build_tab2sensors_v0.2.0_20261028-1200.sh`.
- Abbinare una ventola a una temperatura: modificare `windows/agent/fan_map_*.json` (nuova versione) e
  riavviare il server.
- v0.2.1: campo `claude` con i token di Claude Code dai log locali; `--no-claude` per disattivarlo.
- Riavviare il servizio senza admin: `schtasks /End /TN Tab2Monitor` e poi `schtasks /Run /TN Tab2Monitor`
  (dalla v0.2.3 il server si chiude insieme al supervisore). Non avviare anche il .cmd a mano: la seconda
  copia ora fallisce con "indirizzo già in uso" (10048) e riprova ogni 10 s.
- Nomi di ventole/temperature/componenti e abbinamento ventola→temperatura: dal PC aprire
  `http://localhost:8090/config`, scrivere i nomi (vuoto = originale), scegliere la temperatura per ogni
  ventola ("non mostrare" la toglie dal tablet; per le temperature c'è la casella "nascondi"), **Salva**. Effetto sul tablet entro 2 s.
- Limiti del piano Claude (`claude_plan`): letti dall'app Claude Desktop; in `/config` impostare giorno e
  ora del reset settimanale (come su claude.ai → Utilizzo). Stato in `/api/metrics` → `srv.plan`.
- Controllo ventole (v0.3.1, solo scheda madre): in `/config` riga "Controllo" sotto ogni ventola → *BIOS* (nessun intervento,
  vale Q-Fan), *fissa* (%), *curva* (temperatura + punti `gradi:%`, es. `40:25, 60:45, 75:80, 85:100`), **Salva**. Minimo 20%;
  100% se la temperatura non si legge o la CPU supera 90 °C; se il server si ferma le ventole tornano al BIOS. Per non usare il
  controllo basta lasciare tutto su *BIOS*. Dopo aver ricompilato Tab2Sensors serve il riavvio del servizio.
- Scheda senza ventola propria (MI50): impostare il suo header a piena velocità nel BIOS. A server fermo, o prima che parta, le ventole seguono il BIOS.
- adb via Wi‑Fi: il server rifà `adb connect <IP>:5555` da solo (IP in `/config` → "IP dei tablet"). Stato in
  `/api/metrics` → `srv.adb`. Se compare `rete: unauthorized` accettare la richiesta sul tablet.
- Priorità del servizio: l'attività "Tab2Monitor" deve avere priorità 4 (normale). Con la 7 predefinita di Task Scheduler ("sotto la norma")
  il server si blocca quando un altro programma occupa tutta la CPU. Controllo: `(Get-ScheduledTask -TaskName Tab2Monitor).Settings.Priority`.
  Correzione su un'attività esistente (PowerShell come amministratore):
  `$s=(Get-ScheduledTask -TaskName Tab2Monitor).Settings; $s.Priority=4; Set-ScheduledTask -TaskName Tab2Monitor -Settings $s`, poi
  `schtasks /End /TN Tab2Monitor` e `schtasks /Run /TN Tab2Monitor`.

## PC spento: schermo spento e risveglio automatico (APK v0.14.0, 2026-11-19)
- Impostazioni -> «PC spento» (`pc_sleep`, default acceso). Se il server non risponde per 30 s il tablet spegne lo schermo e ferma il rilevamento movimento (fotocamera chiusa); non si riaccende per movimento, volto o carico.
- Si riaccende da solo quando il server risponde di nuovo oppure riceve il pacchetto UDP `tab2monitor-up` (porta 8092) che il server invia all'avvio. A server assente l'app cerca il PC in rete (UDP 8091) anche a schermo spento.
- Dalla v0.14.1 vale anche quando lo schermo del PC si spegne (campo `srv.display_on` del server, se presente).
- Lato PC serve il server v0.4.7 o successivo: `srv.display_on` e' `false` solo quando i monitor si spengono per risparmio energia (non quando si blocca la sessione); nel log del server `%LOCALAPPDATA%\Tab2Monitor\server.log` compaiono le righe «schermo del PC: spento/acceso». Controllo: `(Invoke-RestMethod http://127.0.0.1:8090/api/metrics).srv.display_on`.
- Per lo spegnimento reale serve l'amministratore dispositivo (altrimenti schermo nero a luminosita' minima).
- Stato: provata sul tablet fermando e riavviando il server (spento in ~30 s, riacceso in ~4 s); da PowerShell `schtasks /End /TN Tab2Monitor` e `/Run`.

## Avvio da solo quando la batteria torna al 100% (boot modificata, 2026-11-22)
- Cosa fa: se il tablet si spegne per batteria scarica e resta collegato al caricatore, in modalita' ricarica (schermo con la batteria) controlla la carica ogni 30 s; quando arriva a 100% (essendo stata sotto 100) avvia Android. Se lo spegni tu mentre e' gia' al 100% non si riaccende.
- Stato: provate la catena di avvio e la lettura della batteria; la partenza reale al 100% va ancora vista con un caricatore a muro (da USB del PC la carica in modalita' ricarica non saliva).
- Gia' installata sul tablet. Per rifarla da zero: da TWRP (`adb reboot recovery`) scrivere l'immagine generata da `scripts/mkboot_chargerboot.py` (parte da `backup/pre_charger_20261122/mmcblk0p5.img`, scrive `scratchpad/boot_new.img`): `adb push boot_new.img /tmp/b.img`, `md5sum` uguale sul tablet, `dd if=/tmp/b.img of=/dev/block/mmcblk0p5 bs=4096 && sync`, rilettura con `dd ... count=2048 | md5sum` (8 MB), poi riavvio. Da Git Bash usare `MSYS_NO_PATHCONV=1` e percorsi Windows per i file locali.
- Tornare indietro: da TWRP riscrivere `backup/pre_charger_20261122/mmcblk0p5.img` (md5 `96ff304873b9673066f26134769a1422`) su `mmcblk0p5`.
- Diagnosi: con l'immagine generata con `DIAG=1` adb funziona anche in modalita' ricarica; li' `getprop debug.tab2.level` mostra l'ultima carica letta e `dmesg | grep tab2chg` il servizio. L'immagine DIAG ha `ro.secure=0`: tornare sempre a quella normale.
- Se il tablet va in bootloop dopo un flash: Power + Volume su (TWRP) o Power + Volume giu' (Download), poi riscrivere la boot di backup. Causa nota di un bootloop: intestazione cpio con 14 campi invece di 13.
- Nota di sicurezza: il dominio SELinux `shell` e' permissive anche in uso normale; il resto e' enforcing.

## Grafici che scorrono (APK v0.14.2, 2026-12-04)
- Con «animazioni fluide» accese i grafici scorrono in modo continuo da destra a sinistra, fino al bordo; la velocita' si adatta al tempo reale tra due dati. Se il PC risponde in ritardo lo scorrimento si ferma finche' non arriva il dato.
- Installazione: `adb install -r android\tab2monitor_app\dist\Tab2Monitor_v0.14.2.apk`.

## Pagine e modalita' «Modifica layout» (APK v0.13.0, 2026-11-19)
- Ogni blocco (CPU, Core, Storico 60 s, RAM, GPU, Rete, Dischi, Top processi, Claude, Sensori) sta su una pagina (max 5) e in una colonna (max 3).
- **Dalle impostazioni:** sezione «Pagine: dove sta ogni blocco», un menu per blocco; «Ripristina il layout predefinito».
- **Sul tablet:** Impostazioni -> «Modifica layout sul tablet». Trascinare una tessera su una scheda pagina (cambia pagina), in una colonna (riordina) o sulla striscia verde a destra (nuova colonna); un tocco nasconde/mostra il blocco. Fine salva, Annulla/Indietro scarta, Predefinito ripristina.
- **adb:** `am start -n it.tab2revamp.monitor/.MainActivity --ez edit_layout true`; `--es layout default` ripristina (il vecchio `am` non accetta valori vuoti).
- Storico: prima della v0.13.0 l'organizzazione (pagina 1 sistema+GPU, pagina 2 Claude+sensori) era fissa nel codice; ora e' quella predefinita.

## Storico modifiche (sezione server Windows)

- 2026-12-07: server v0.5.0. Prima: con la scheda video disattivata la ventola andava al 100% (temperatura non letta). Ora: se la scheda della curva e' disattivata in Gestione dispositivi la ventola si ferma («scheda video disattivata: ventola ferma» in /config); scheda in errore, assente o non letta restano al 100%. Una scheda passiva disattivata resta alimentata: controllare che non si scaldi.- 2026-11-22: server v0.4.8 e pagina /config v0.2.1. Prima: la curva usava la temperatura istantanea. Ora: campo «reattivita': media su N s» per ventola (0-120, 0 = come prima). Perche': evitare che la ventola ondeggi con i picchi brevi di temperatura. Uso: in /config, riga Controllo, modo curva; per una ventola calma 20-30 s; per la CPU/pompa 0-5 s.
- 2026-11-19: server v0.4.7. Prima: nessuna informazione sullo schermo del PC. Ora: campo `srv.display_on`. Perche': l'APK v0.14.1 spegne il tablet quando si spengono i monitor del PC.
- 2026-11-12: installer `install_tab2monitor_service_v0.2.1_20261112-1510` al posto della v0.2.0 (2026-10-22). Prima: attività con la priorità
  predefinita 7, sotto la norma. Ora: priorità 4. Perché: con Citrix Workspace al 100% su tutti i core il server non riceveva CPU e non rispondeva.

## Pacchetto portabile per altri PC e tablet (branch `installer-tab2monitor`, aggiornato 2026-11-19)
- Costruzione: `bash android/tab2monitor_app/build_tab2monitor_v0.12.0_20261119-1000.sh`, poi
  `powershell -ExecutionPolicy Bypass -File windows\installer\build_portable_v0.2.0_20261119-0900.ps1`
  → `%LOCALAPPDATA%\Tab2Monitor-build\dist\Tab2Monitor_v0.2.0.zip` (server v0.4.4, APK v0.12.0).
- Sull'altro PC: estrarre, `Tab2Monitor.cmd` (UAC = sensori CPU/scheda madre); `Setup.cmd` per
  installazione in Programmi, avvio automatico (accesso con admin / avvio PC / accesso senza admin /
  nessuno; priorità 4), firewall solo rete privata (TCP 8090 + UDP 8091), driver PawnIO, tablet, disinstallazione.
- Tablet (Android 7.1+): browser → `http://<IP-PC>:8090/apk`, oppure `Install-Tablet.cmd` con il cavo.
  L'app cerca da sola il PC sulla rete (UDP 8091); impostazioni → "Cerca il PC in rete" o indirizzo a mano.
- Cartella dati: `data\` (portabile) o `%ProgramData%\Tab2Monitor` (installato): `config.json` (port, bind,
  gpu, claude, claude_dir, adb auto/off/percorso, sensors, discovery, name), `fan_config.json`, `logs\`.
- Problemi e comandi di controllo: `RUNBOOK_INSTALLER_v0.2.0_20261119-0900.md` §4 (es. rete "Pubblica" →
  Setup voce 3; Home non impostabile da Android 11 con l'APK v0.12.0 → aprire l'app a mano dopo un riavvio).

- **Per chi gira il server (setup v0.3.0, 2026-11-21):** `Setup.cmd` voce 1 chiede 1) per TUTTI gli utenti (avvio del PC, account SYSTEM, funziona qualunque utente acceda: predefinito) 2) solo per l'utente che installa (all'accesso, con o senza amministratore) 3) nessuno. Non interattivo: `-Action Install -Scope All|User [-Yes]`.

- **Aggiornamenti (pacchetto 0.3.2, 2026-12-06):** la pagina `/config` mostra «Aggiornamento disponibile» quando su GitHub c'e' un pacchetto piu' nuovo (controllo giornaliero; `"update_check": false` in `config.json` per spegnerlo). Per installarlo: menu Start -> **Tab2Monitor Aggiorna** (o `Aggiorna.cmd` nella cartella del programma), confermare UAC e versione. Tornare indietro: `Aggiorna.cmd -Rollback`. Solo controllo: `Aggiorna.cmd -CheckOnly`. Zip gia' scaricato: `Aggiorna.cmd -ZipFile <zip> -Sha256 <hash>`. La configurazione in `%ProgramData%\Tab2Monitor` resta; i sensori `-mi50` installati restano (`-NewSensors` per sostituirli). La pagina web non installa nulla di proposito (il server gira come SYSTEM ed e' in rete senza password).

### Storico modifiche (sezione pacchetto portabile)
- 2026-12-06: aggiunti avviso di aggiornamento e `Aggiorna.cmd`. Prima: pacchetto scaricato a mano e `Setup.cmd` voce 1. Perche': aggiornare l'installazione per tutti gli utenti con un doppio clic, senza che il server possa installare da solo.
- 2026-11-21: setup v0.3.0. Prima: menu unico con avvio all'accesso con admin come predefinito, 3 riprovi. Ora: domanda «per chi» con predefinito tutti gli utenti (SYSTEM), 10 riprovi. Perche': il server deve girare qualunque utente acceda; l'avvio all'accesso e' fallito il 2026-11-20 con Google Drive non ancora montato.
- 2026-11-19: prima build APK v0.10.0 del branch installer, pacchetto 0.1.0, Android 5.0+, ricerca UDP 8090,
  extra adb `--es lang en|it` e `--ez home true|false`, firewall TCP+UDP 8090. Ora APK v0.12.0 del branch
  principale (Android 7.1+, solo italiano, quegli extra non esistono), UDP 8091, pacchetto 0.2.0. Perché: un
  solo protocollo di ricerca, quello già verificato sul tablet. Testo di prima:
  > Dettagli e problemi noti: `RUNBOOK_INSTALLER_v0.1.0_20261022-0545.md`.
  > - Costruzione: `bash android/tab2monitor_app/build_tab2monitor_v0.10.0_20261022-0230.sh`, poi
  >   `powershell -ExecutionPolicy Bypass -File windows\installer\build_portable_v0.1.0_20261022-0300.ps1`
  >   → `%LOCALAPPDATA%\Tab2Monitor-build\dist\Tab2Monitor_v0.1.0.zip`.
  > - Sull'altro PC: estrarre, `Tab2Monitor.cmd` (UAC = sensori CPU/scheda madre); `Setup.cmd` per
  >   installazione in Programmi, avvio automatico (accesso con admin / avvio PC / accesso senza admin /
  >   nessuno), firewall solo rete privata, driver PawnIO, tablet, disinstallazione.
  > - Tablet (Android 5.0+): browser → `http://<IP-PC>:8090/apk`, oppure `Install-Tablet.cmd` con il cavo.
  >   L'app cerca da sola il PC sulla rete (UDP 8090); impostazioni → "Cerca PC" o indirizzo a mano;
  >   lingua: sistema / italiano / English; "Usa come schermata Home" per ripartire da sola dopo un riavvio
  >   (da Android 10 è l'unico modo).
  > - Da adb: `--es lang en|it`, `--ez home true|false`.
