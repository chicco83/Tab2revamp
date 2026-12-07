# CHANGELOG — Tab2revamp
Versione documento: v0.1.25 — 2026-12-06 10:00

## 57. Tab2Monitor installato per tutti gli utenti su questo PC (pacchetto 0.3.4) — 2026-12-07 13:51
- **Prima:** attivita' «Tab2Monitor» dell'utente chicco, all'accesso, dal repository su Google Drive (`windows/agent/`); falliva con 0x8007010B se G: non era ancora montato. **Ora:** copia installata in `C:\Program Files\Tab2Monitor`, attivita' all'avvio del PC come SYSTEM, dati in `C:\ProgramData\Tab2Monitor` (scrivibili solo da SYSTEM e amministratori). Eseguito dall'utente con `scratchpad/installa_per_tutti.ps1`.
- ✅ **Verificato:** il server risponde (v0.5.0, sensori `lib`, 2 ventole controllate, `display_on`), rete `Xiaomi_1C92` ora «Private» (era «Pubblica» durante il setup), tablet collegato via Wi-Fi (192.168.1.207), MI50 disattivata in Windows in quel momento -> ventole 0% (prova dal vivo della voce 55). `Get-ScheduledTask` da utente normale non vede l'attivita' di SYSTEM: e' normale. ⏳ Avvio dopo un riavvio del PC senza accesso: non ancora provato.
- **Cambiamenti di comportamento:** (1) le modifiche nel repository **non** vanno piu' in servizio riavviando l'attivita': serve un pacchetto nuovo e `Aggiorna.cmd` (o `Setup.cmd`); (2) la configurazione viva e' `C:\ProgramData\Tab2Monitor\fan_config.json`, quella in `windows/agent/` e' la copia di partenza; (3) pannello Claude spento (`"claude": false`, e come SYSTEM non si leggono i file dell'utente); (4) `adb` non trovato da SYSTEM: niente `adb reverse` via USB, il tablet usa il Wi-Fi.
- **Rollback (amministratore):** `C:\Program Files\Tab2Monitor\Setup.cmd` voce 6, poi ricreare l'attivita' dal repository con `windows/agent/install_tab2monitor_service_v0.2.1_20261112-1510.cmd`.

## 56. Installazione per tutti fallita: pacchetto invisibile fuori dall'app di Claude (setup v0.3.2, build v0.2.2, pacchetto 0.3.4) — 2026-12-07 15:00
- **Segnalazione:** lanciando `scratchpad/installa_per_tutti.ps1` PowerShell diceva che `%LOCALAPPDATA%\Tab2Monitor-build\dist\Tab2Monitor_v0.3.3\tools\setup.ps1` non esiste; lo script proseguiva e stampava «OK» (era il vecchio server ancora attivo come chicco).
- **Causa (verificata):** l'app di Claude e' un'app pacchettizzata: i suoi processi vedono le proprie scritture in `AppData`, ma i file finiscono in `AppData\Local\Packages\Claude_pzs8sxrjxfjjc\LocalCache\...` e gli altri programmi non li trovano. Quindi anche i percorsi dei pacchetti 0.2.0-0.3.3 sotto `%LOCALAPPDATA%` indicati nelle voci precedenti, costruiti da Claude, **non esistono per l'utente**. Vale per ogni file che una sessione Claude scrive in AppData e che l'utente deve usare.
- **Prima / ora:** pacchetto in `%LOCALAPPDATA%\Tab2Monitor-build\dist` -> `%USERPROFILE%\Tab2Monitor-build\dist` (`build_portable_v0.2.2_20261207-1500.ps1`), pacchetto 0.3.4 (sha256 `070cb3ae...5a0`, server v0.5.0, APK v0.14.2, sensori `-mi50`). Script di installazione: controlla amministratore (se manca si riapre con la richiesta di Windows) e presenza del pacchetto **prima** di fermare il server; se il setup fallisce lo dice e riavvia l'attivita' presente; scrive «OK» solo se l'attivita' e' di SYSTEM e il server risponde.
- **Sicurezza (`setup_v0.3.2_20261207-1500.ps1`):** con avvio SYSTEM o con amministratore la cartella `%ProgramData%\Tab2Monitor` diventa scrivibile solo da SYSTEM e amministratori (gli utenti leggono): `config.json` indica quale `adb` eseguire, e un utente che potesse scriverlo otterrebbe i privilegi del server. Il tentativo fallito aveva creato la cartella come utente chicco (conteneva solo `fan_config.json`): il setup ne prende la proprieta' e azzera i permessi.
- ✅ Provato: sintassi, `-DryRun` del setup nuovo, comandi `icacls` su una cartella di prova (file ereditano Utenti RX, Administrators e SYSTEM F). ⏳ Installazione vera da eseguire (UAC dell'utente).
- **Rollback:** `git revert` del commit; l'attivita' dell'utente resta quella di prima finche' l'installazione non riesce.

## 55. Scheda video disattivata = ventola ferma (server v0.5.0, pagina v0.2.4, pacchetto 0.3.3) — 2026-12-07 13:45
- **Richiesta:** se la scheda video viene disattivata la ventola deve spegnersi; invece andava al 100%.
- **Prima (v0.4.9):** con la scheda disattivata la temperatura della curva non si legge, e «temperatura non letta» vuol dire 100% (scelta di sicurezza).
- **Ora (v0.5.0, `tab2monitor_server_v0.5.0_20261207-1000.py`):** ogni 3 s si legge lo stato Plug and Play delle schede video (cfgmgr32, senza amministratore). Se la scheda indicata nel `ref` della curva ha il problema 22 (disattivata in Gestione dispositivi) la ventola va a 0% (con la discesa graduale di 2 punti al secondo) e `fans[].ctl.gpu_off = true`; pagina `config_page_v0.2.4_20261207-1000.html`: «scheda video disattivata: ventola ferma». **Restano al 100%:** scheda in errore (es. codice 43), non presente, o attiva ma non letta dal lettore sensori; CPU >= 90 °C. Con due schede dello stesso nome devono essere disattivate entrambe. Numero 0.5.0 e non 0.4.10 perche' il supervisore sceglie il file per ordine di nome.
- **Avvertenza (accettata dalla richiesta):** una scheda passiva disattivata resta alimentata e, senza driver, senza controllo dei consumi: con la ventola ferma conviene controllare che non si scaldi (la temperatura non e' piu' leggibile).
- ✅ **Provato:** il riconoscimento trova la grafica integrata di questo PC, che e' disattivata («amd radeon(tm) graphics» anche nel log del servizio); prova isolata di `FanControl`: disattivata (con o senza valore vecchio) -> 0%, attiva ma non letta -> 100%, disattivata un'altra scheda -> curva normale. Servizio riavviato in v0.5.0, MI50 attiva: curva normale. ⏳ Non provato disattivando davvero la MI50 (scheda dell'utente).
- **Pacchetto 0.3.3** costruito (sensori `-mi50`, sha256 `2475c1b5...67b6`); `scratchpad/installa_per_tutti.ps1` punta a questo. ⏳ Installazione per tutti non ancora eseguita (verificato il 2026-12-07: l'attivita' e' ancora dell'utente chicco).
- **Rollback:** spostare `tab2monitor_server_v0.5.0_*.py` e `config_page_v0.2.4_*.html` fuori da `windows/agent/` e riavviare l'attivita'.

## 54. Aggiornamenti: avviso nella pagina /config e `Aggiorna.cmd` (server v0.4.9, pacchetto 0.3.2) — 2026-12-06 10:00
- **Richiesta:** con l'installazione per tutti gli utenti, come si aggiorna? Proposta dell'utente: un pulsante nella pagina web che avvisa e scarica l'aggiornamento da GitHub.
- **Decisione (confermata dall'utente):** la pagina **avvisa soltanto**; l'installazione si lancia a mano con `Aggiorna.cmd` e una conferma UAC. **Non** si fa il pulsante che installa: il server installato gira come SYSTEM ed e' raggiungibile dalla rete senza password, quindi chiunque in rete (o un sito che invia richieste al server) potrebbe far partire un'installazione, e chi controllasse l'account GitHub otterrebbe il PC (repository pubblico; uno SHA256 preso dalla stessa release non protegge da questo).
- **Prima:** per aggiornare si prendeva il pacchetto a mano e si rilanciava `Setup.cmd` voce 1.
- **Ora:** (1) server v0.4.9 (`tab2monitor_server_v0.4.9_20261206-1000.py`): una volta al giorno (riprova dopo 1 ora se fallisce) legge le release di `chicco83/Tab2revamp`, cerca l'asset `Tab2Monitor_v<x.y.z>.zip` piu' alto; `GET /api/update`; versione in uso da `VERSION.txt` del pacchetto (dal repository non controlla); `"update_check": false` in `config.json` lo spegne. (2) Pagina `config_page_v0.2.3_20261206-1000.html`: riquadro «Aggiornamento disponibile» con link alle note. (3) `tools\update.ps1` (`update_v0.1.0_20261206-1000.ps1`) + `Aggiorna.cmd` (`launcher_Aggiorna_v0.1.0_20261206-1000.cmd`) + collegamento nel menu Start (`setup_v0.3.1_20261206-1000.ps1`): UAC, mostra versione e note, chiede conferma, scarica in `Program Files\Tab2Monitor-update` (scrivibile solo da amministratori), verifica lo SHA256 (digest GitHub o asset `.sha256`, altrimenti non installa), salva la copia in `Program Files\Tab2Monitor-backup`, rilancia il setup con la stessa modalita' di avvio e l'opzione Claude, ripristina se il server non risponde; `-Rollback`, `-CheckOnly`, `-ZipFile`+`-Sha256`. Se i sensori installati sono la build `-mi50` e il pacchetto nuovo ha quelli ufficiali di LibreHardwareMonitor 0.9.6, restano quelli installati (`-NewSensors` per sostituirli). La configurazione in `%ProgramData%\Tab2Monitor` non viene toccata. (4) `build_portable_v0.2.1_20261206-1000.ps1`: include i file nuovi e scrive il `.sha256` accanto allo zip.
- ✅ **Provato:** scelta della release (prova isolata: prende la 0.10.0 sulla 0.3.2, scarta bozze, APK e indirizzi esterni al repository); sintassi dei tre script; pacchetto 0.3.2 costruito (sha256 `59d9c09e...1624`); server del pacchetto avviato sulla porta 8199: `/api/update` = current 0.3.2, nessun errore, pagina con il riquadro; `update.ps1 -CheckOnly` risponde «Nessun pacchetto nelle release di GitHub» (corretto: oggi c'e' solo la release APK v0.12.0). ⏳ **Non provati:** installazione, aggiornamento vero, ripristino (serve amministratore e una release con il pacchetto); riquadro visibile con una versione nuova.
- ⏳ **Per attivare gli aggiornamenti:** pubblicare una release con asset `Tab2Monitor_v<ver>.zip` e `.sha256`, costruita **senza** `-LhmDir` (sensori ufficiali) e con numero piu' alto di quello installato. Non ancora pubblicata (serve il consenso dell'utente). La 0.3.2 locale (`%LOCALAPPDATA%\Tab2Monitor-build\dist`) ha i sensori `-mi50` ed e' quella che `scratchpad/installa_per_tutti.ps1` installa su questo PC.
- **Rollback:** spostare i file nuovi (server v0.4.9, pagina v0.2.3, setup v0.3.1, build v0.2.1, update, launcher Aggiorna) o `git revert` del commit.

## 53. Pacchetto portabile 0.3.1 con APK v0.14.2 — 2026-12-05 21:30
- **Richiesta:** aggiornare il pacchetto in base alle modifiche all'APK.
- **Prima:** pacchetto 0.3.0 (2026-11-22) con APK v0.14.1. **Ora:** pacchetto 0.3.1 (`%LOCALAPPDATA%\Tab2Monitor-build\dist\Tab2Monitor_v0.3.1` e `.zip`, 13,1 MB) con APK v0.14.2 (grafici che scorrono fino al bordo sinistro e senza fermate), server v0.4.8, setup v0.3.0, pagina /config v0.2.2, sensori `LibreHardwareMonitor_v0.9.6-mi50` (con la MI50; per altri PC la release 0.9.6 non -mi50 con `-LhmDir`). Costruito con `build_portable_v0.2.0_20261119-0900.ps1 -PackageVersion 0.3.1`.
- ✅ **Verificato:** l'APK nel pacchetto e' identica byte per byte a `android/tab2monitor_app/dist/Tab2Monitor_v0.14.2.apk`. ⏳ Installazione vera del pacchetto non provata. `scratchpad/installa_per_tutti.ps1` ora punta alla 0.3.1.
- **Rollback:** usare la cartella `Tab2Monitor_v0.3.0` (resta in `dist`).

## 52. Grafici: scorrimento fino al bordo sinistro e senza fermate: APK v0.14.2 — 2026-12-04 10:00
- **Segnalazione:** «i grafici che scorrono non arrivano al bordo ma dal lato sinistro saltano a scatti».
- **Causa:** (1) si conservavano esattamente i 60 campioni visibili: durante lo scorrimento il piu' vecchio si staccava dal bordo sinistro lasciando un vuoto fino a un passo, poi veniva eliminato di colpo all'arrivo del nuovo; (2) la durata dello scorrimento era l'intervallo di polling, ma i campioni arrivano a intervallo piu' tempo di risposta: a ogni ciclo l'animazione finiva prima e restava ferma.
- **Prima (v0.14.1):** `HIST = 60` elementi negli array `hCpu`, `hRam`, `tHist`; `animMs` = `poll_ms` (minimo 200). **Ora (v0.14.2, versionCode 34):** array di `CAP = HIST + 1` (il 61-esimo campione sta uscendo a sinistra ed e' tagliato dal clip, cosi' la linea e l'area arrivano sempre al bordo); `animMs` = media mobile (0,7 vecchio + 0,3 nuovo) dell'intervallo reale tra campioni, piu' 5%; intervalli fuori da 0,5-3 volte il polling (pause, server assente) non contano; un cambio di `poll_ms` riparte da quello.
- **File:** `MonitorView.java`, `build_tab2monitor_v0.14.2_20261204-1000.sh`; APK `android/tab2monitor_app/dist/Tab2Monitor_v0.14.2.apk`.
- **Stato:** compilata, installata il 2026-12-04 (adb Wi-Fi 192.168.1.206) e verificata con tre catture a 1 s di distanza: la linea dello storico parte dal bordo sinistro in tutte, nessun crash. ⏳ Fluidita' da giudicare a occhio.
- **Rollback:** reinstallare l'APK v0.14.1 (`dist/Tab2Monitor_v0.14.1.apk`, con `adb install -r -d`) o `git revert` del commit.

## 51. Tablet spento in ricarica: si avvia da solo quando la batteria arriva al 100% (immagine boot modificata) — 2026-11-22 20:00
- **Richiesta:** «modifica la recovery in modo che il tablet si riaccenda da solo quando la batteria torna al 100%». Chiarita: il tablet spento per batteria scarica (collegato al caricatore) deve ripartire in Android quando la carica arriva a 100%. Non serve toccare la recovery: la modalita' di ricarica da spento (LPM, Samsung `ro.bootmode=charger`) e' gestita dal ramdisk della partizione **boot** (`mmcblk0p5`), che e' stato modificato.
- **Prima:** da spento con il cavo il tablet mostrava la batteria (healthd `-c`) e restava li' anche al 100%. **Ora:** quando in quella modalita' la capacita' scende sotto 100 e poi arriva a 100, parte Android da solo. Se il tablet viene spento di proposito gia' al 100% non si riaccende (serve che la capacita' sia stata sotto 100 almeno una volta nella sessione di ricarica).
- **Cosa contiene l'immagine** (script `scripts/mkboot_chargerboot.py`: parte dall'immagine originale e scrive `scratchpad/boot_new.img`, 8 MB, header Android v0): (1) in `init.espresso.rc` un servizio `tab2chgboot` (`/system/bin/sh -c "<ciclo>"`, `seclabel u:r:shell:s0`, oneshot) avviato da `on property:ro.bootmode=charger`: ogni 30 s legge `/sys/class/power_supply/battery/capacity`, scrive `debug.tab2.level` e, quando serve, `debug.tab2.boot=1`, aspetta 25 s e scrive `debug.tab2.fw=1`; (2) due azioni dell'init: `on property:debug.tab2.boot=1` -> `setprop sys.boot_from_charger_mode 1` (percorso integrato di healthd: `class_stop charger` + `trigger late-init`) e `on property:debug.tab2.fw=1` -> `setprop vold.decrypt trigger_restart_framework` (`class_start main` + `late_start`: avvia lo zygote); (3) nel `/sepolicy` binario il dominio `shell` (tipo n. 628) e' reso **permissive** (bit 52 del nodo 576 della `permissive_map`, offset 56).
- **Perche' cosi' (decisioni):** SELinux e' enforcing e blocca ogni alternativa, tutte provate sul tablet: init non puo' eseguire `sh` ne' con `seclabel u:r:su:s0` (`transition` negata) ne' con `u:r:init:s0` (`execute_no_trans` negato); init non puo' fare `setenforce` (negato); la cmdline dell'immagine e' ignorata dal bootloader Samsung (quindi `androidboot.selinux=permissive` non serve); nel dominio `shell` la lettura di `sysfs` (la batteria) e' negata. Per questo `shell` e' permissive. Il secondo passo (`vold.decrypt`) e' ritardato di 25 s perche' con `late-init` appena partito `/system/etc/init/*.rc` non e' ancora letto e `installd` non parte (system_server resta in «installd not ready»). `debug.*` e' scrivibile dal dominio shell, mentre `sys.boot_from_charger_mode` e `vold.decrypt` li imposta l'init (che puo' impostare qualsiasi proprieta').
- **Conseguenza di sicurezza:** il dominio `shell` (processi lanciati da `adb shell` senza root) e' permissive anche nell'uso normale: SELinux registra ma non blocca. Il resto resta enforcing (verificato `getenforce` = Enforcing in avvio normale). `ro.secure=1` e adb con autorizzazione come prima.
- **Verificato sul tablet (2026-11-22):** immagine finale (md5 `0af342ab0941074a7eb974d33287efb5`) scritta con dd e riletta identica; avvio normale ok (`sys.boot_completed=1`, `ro.bootmode=reboot_normal`, Enforcing); in modalita' ricarica il servizio legge la batteria (`debug.tab2.level`); la catena `debug.tab2.boot` -> `debug.tab2.fw` avvia Android completo (`boot_completed=1`, `installd` running), prova fatta impostando le proprieta' a mano. ⏳ **Non ancora vista la partenza al 100% reale**: durante le prove la batteria era al 95-96% e in ricarica da USB del PC non saliva (0,5 A); con un caricatore a muro la prova completa va fatta (tablet spento da batteria scarica -> collegare -> attendere).
- **Incidenti nel lavoro:** (a) primo flash: bootloop perche' lo script di generazione scriveva 14 campi invece di 13 nell'intestazione cpio della voce aggiunta (ramdisk non leggibile); corretto con controllo `assert len(f)==13`, ripristinata l'originale da TWRP; (b) una prova di 60 minuti con la prima versione non ha avviato nulla: il servizio usciva con codice 127 per i blocchi SELinux descritti sopra.
- **Backup e rollback:** originali in `backup/pre_charger_20261122/` (cartella ignorata da git): `mmcblk0p1.img` (EFS/IMEI) md5 `2e6ac9ba7ca3db9ce13670ea031c311a`, `mmcblk0p5.img` (boot) md5 `96ff304873b9673066f26134769a1422`, `mmcblk0p6.img` (recovery) md5 `9dd7956896750849610c936bdbe8e593`. Ripristino del boot da TWRP: `adb push backup\pre_charger_20261122\mmcblk0p5.img /tmp/b.img` poi `adb shell "dd if=/tmp/b.img of=/dev/block/mmcblk0p5 bs=4096 && sync"` (in Git Bash con `MSYS_NO_PATHCONV=1`). Si entra in TWRP con `adb reboot recovery` (anche dalla modalita' ricarica) o Power + Volume su.
- **File:** `scripts/mkboot_chargerboot.py` (generatore), `scripts/unboot.py` (estrae header/kernel/ramdisk di un'immagine boot), `scripts/tab2_chargerboot.sh` (copia messa nel ramdisk in `/sbin`, **non piu' usata**: il ciclo e' dentro al servizio).

## 50. Pagina /config v0.2.2: «reattivita'» non va piu' a capo — 2026-11-22 11:00
- **Segnalazione:** nella riga Controllo il campo «reattivita': media su N s» andava a capo.
- **Prima (v0.2.1):** schede larghe al massimo 980 px, campo curva 260 px. **Ora (`config_page_v0.2.2_20261122-1100.html`):** schede fino a 1280 px, curva 220 px, e il gruppo «reattivita' ... s» e' un blocco che non si spezza (se manca spazio va a capo intero). Solo grafica, server invariato (v0.4.8).
- **Rollback:** spostare `config_page_v0.2.2_*.html` fuori da `windows/agent/` (si riprende la v0.2.1).

## 49. Server v0.4.8: reattivita' della ventola alle fluttuazioni di temperatura (`fan_ctl[].smooth`) + pacchetto 0.3.0 — 2026-11-22 10:00
- **Richiesta:** un campo per regolare quanto la ventola reagisce alle fluttuazioni della temperatura.
- **Prima (v0.4.7):** la curva usava la temperatura letta ogni secondo; in discesa la % calava al massimo di 2 punti/s, in salita seguiva subito, quindi i picchi brevi facevano ondeggiare la ventola.
- **Ora (v0.4.8, `tab2monitor_server_v0.4.8_20261122-1000.py`, pagina `config_page_v0.2.1_20261122-1000.html`):** campo per ventola `fan_ctl[id].smooth` = secondi (0-120, predefinito 0 = come prima). La temperatura data alla curva e' una media mobile esponenziale con costante di tempo `smooth` (alpha = 1 - exp(-1/smooth) a ogni campione da 1 s): piu' alto = i picchi brevi vengono ignorati. Solo in modo curva. Nessun ritardo con sensore perso (100% subito), cambio di modo o CPU >= 90 °C (100% su tutte); il filtro riparte dal valore letto. Nuovi in `fans[].ctl`: `temp_raw` (letta) e `smooth`; `ctl.temp` e' la temperatura USATA dalla curva (filtrata). In `/config` il campo «reattivita': media su N s» sulla riga Controllo; da APK `POST /api/fan {"id","mode","smooth"}`. Limite: con 60 s ci vogliono circa 2 minuti per coprire il 90% di un salto di temperatura; per ventole senza altra protezione tenerlo basso.
- ✅ **Provato:** prova isolata della classe `FanControl` (temperatura 40 -> 80 °C con smooth 10: la % sale 9,5 / 18 / 26 / 33 ... invece di saltare); validazione (999 -> 120, 0 -> campo omesso); servizio riavviato, `/api/metrics` v0.4.8 con 2 ventole controllate, `/config` contiene il campo. ⏳ Non provato a lungo con un carico reale.
- **Pacchetto portabile 0.3.0** ricostruito (`%LOCALAPPDATA%\Tab2Monitor-build\dist\Tab2Monitor_v0.3.0` e `.zip`, 13,1 MB): server v0.4.8, setup v0.3.0 (scelta «per chi»), APK v0.14.1, sensori `LibreHardwareMonitor_v0.9.6-mi50` (quelli di questo PC, con la MI50; per altri PC usare la release 0.9.6 non -mi50 con `-LhmDir`). Script di installazione per questo PC: `scratchpad/installa_per_tutti.ps1` (da amministratore): ferma il server dell'utente, installa con `-Scope All`, copia `fan_config.json` in `%ProgramData%\Tab2Monitor`. ⏳ Non ancora eseguito (serve amministratore).
- **Rollback:** spostare `tab2monitor_server_v0.4.8_*.py` e `config_page_v0.2.1_*.html` fuori da `windows/agent/` (si riprendono v0.4.7 e v0.2.0) e riavviare l'attivita' con `schtasks /End` + `/Run` da PowerShell; il campo `smooth` salvato in `fan_config.json` viene ignorato dalle versioni vecchie.

## 48. Installer: scelta «per tutti gli utenti» o «solo per questo utente» (setup v0.3.0) — 2026-11-21 10:00
- **Richiesta:** il server deve girare per tutta la macchina, qualunque utente acceda, non solo per l'utente che l'ha installato; l'installer deve far scegliere.
- **Motivo:** il 2026-11-20 l'attivita' «Tab2Monitor» di questo PC (all'accesso di chicco, con la cartella su Google Drive G:) e' fallita con 0x8007010B perche' G: non era ancora montata; ripartita solo a mano.
- **Prima (setup v0.2.0):** un menu unico 1) accesso con admin (predefinito, anche con `-Yes`) 2) avvio del PC (SYSTEM) 3) accesso senza admin 4) nessuno; riprovi dell'attivita' 3.
- **Ora (`windows/installer/setup_v0.3.0_20261121-1000.ps1`):** nuovo parametro `-Scope All|User`. Prima domanda: 1) **per tutti gli utenti** (all'avvio del PC, account SYSTEM, prima dell'accesso; **predefinito**, anche con `-Yes`) 2) solo per l'utente che installa (poi: con admin = `Logon`, senza = `LogonUser`) 3) nessuno. `-Autostart Logon|Boot|LogonUser|None` resta e vince su `-Scope`. Riprovi dell'attivita' da 3 a 10 (ogni minuto). Menu voce 1 aggiornata. Limiti di SYSTEM (gia' avvisati dal setup): il pannello Claude non legge i log dell'utente, adb usa chiavi proprie (il tablet richiede di nuovo l'autorizzazione USB).
- ✅ Provato in `-DryRun`: `-Scope All` -> Boot, `-Scope User -Yes` -> Logon, `-Autostart LogonUser` -> LogonUser; sintassi PowerShell valida. ⏳ **Non provata l'installazione vera** (serve amministratore) ne' una nuova build del pacchetto: `build_portable_v0.2.0` prende da solo il setup piu' recente per nome, ma contiene ancora il server v0.4.4 (va ricostruito con la v0.4.7).
- ⏳ **Questo PC:** l'attivita' in uso parte da G: (Google Drive dell'utente), quindi non puo' girare come SYSTEM; per renderla valida per tutti serve installare il pacchetto in Program Files con `-Scope All` (copia del server, `fan_config.json` in `%ProgramData%\Tab2Monitor`).
- **Rollback:** togliere `setup_v0.3.0_20261121-1000.ps1` (il pacchetto riprende la v0.2.0); `git revert` del commit.

## 47. Server Windows v0.4.7: campo `srv.display_on` (schermo del PC acceso/spento) — 2026-11-19 19:50
- **Richiesta (sessione APK, per APK v0.14.1):** sapere se i monitor del PC sono spenti per risparmio energia, per spegnere anche il tablet.
- **Prima (v0.4.6):** `/api/metrics` non diceva nulla sullo schermo del PC.
- **Ora (v0.4.7, `tab2monitor_server_v0.4.7_20261119-1400.py`):** un thread crea una finestra message-only e si registra con `RegisterPowerSettingNotification` su `GUID_CONSOLE_DISPLAY_STATE` (6FE69556-704A-47A0-8F24-C28D936FDA47). Windows invia `WM_POWERBROADCAST` / `PBT_POWERSETTINGCHANGE` con 0 = spento, 1 = acceso, 2 = attenuato (contato come acceso). `srv.display_on` = booleano, iniziale `true`; omesso se l'API non funziona (l'APK lo tratta come acceso). Solo spegnimento dei monitor, non blocco della sessione. Ogni cambio scrive nel log «schermo del PC: acceso/spento (stato N)». Il valore entra nell'istantanea a ogni campione (circa 1 s di ritardo massimo).
- ✅ **Verificato sul PC (2026-11-19 19:48):** servizio riavviato con `schtasks /End` + `/Run` -> `v0.4.7`, `display_on=True`; monitor spenti con `SC_MONITORPOWER` -> dopo 6 s `display_on=False` e log «spento (stato 0)»; mouse mosso -> `True` e log «acceso (stato 1)». ⏳ Non provato col timeout reale di risparmio energia e sul tablet (lo fa la sessione APK).
- **Rollback:** rinominare o spostare `tab2monitor_server_v0.4.7_20261119-1400.py` fuori da `windows/agent/` (il supervisore riprende la v0.4.6, la piu' recente per nome) e riavviare l'attivita' (`schtasks /End /TN Tab2Monitor` poi `/Run`, da PowerShell); nel codice `git revert` del commit di questa voce.

## 46. Schermo del PC spento = tablet spento: APK v0.14.1 — 2026-11-19 14:00
- **Richiesta:** se lo schermo del PC si spegne deve spegnersi anche il tablet.
- **APK:** `PresenceService` legge `srv.display_on` da `/api/metrics`; se resta `false` per piu' di 5 s (con `pc_sleep` acceso) fa come per il PC spento (schermo e fotocamera spenti, nessuna riaccensione per movimento o carico); al ritorno a `true` riaccende. Campo assente = schermo acceso (compatibile con i server precedenti). Build `build_tab2monitor_v0.14.1_20261119-1400.sh` (VERSION_CODE 33), installata sul tablet 192.168.1.206.
- **Server v0.4.7** (commit 11ef663, sessione Windows): campo `srv.display_on` (notifica `GUID_CONSOLE_DISPLAY_STATE`, finestra message-only, 0 = false, 1/2 = true, assente se l'API fallisce).
- ✅ **Provato sul tablet (19:49-19:50):** monitor del PC spenti con `SC_MONITORPOWER` -> `display_on=false`, dopo 5 s di conferma log «schermo del PC spento: PC spento, spengo schermo e fotocamera», tablet `Asleep`; mouse mosso -> `display_on=true`, dopo ~12 s (misura dal movimento) «server tornato», tablet `Awake`, fotocamera riaperta.
- Nota: `fan_config.json` ha ancora `adb_ips` = 192.168.1.208 mentre il tablet e' ora .206 (della sessione Windows).
- **Rollback:** reinstallare `dist/Tab2Monitor_v0.14.0.apk`.

## 45. PC spento = schermo e rilevamento movimento fermi; risveglio al ritorno del server: APK v0.14.0 — 2026-11-19 13:00
- **Richiesta:** se l'app non rileva il server perche' il PC e' spento, il tablet spegne schermo e rilevamento movimenti e si riaccende quando il PC torna online; il server deve dare un segnale di risveglio all'avvio.
- **Prima:** il servizio `PresenceService` spegneva lo schermo solo per assenza di persone (fotocamera) e leggeva `/api/metrics` solo per carico/allarmi; a PC spento il tablet restava acceso su «In attesa del server». L'URL Wi-Fi nel servizio era fissato all'avvio e, a schermo spento, nessuno cercava il PC dopo un cambio di IP.
- **Ora (APK, `PresenceService`):** se il server non risponde per 30 s (`OFFLINE_SEC`) e l'opzione `pc_sleep` (default acceso; Impostazioni -> «PC spento») e' attiva: schermo spento (`lockNow` se amministratore, altrimenti nero), fotocamera chiusa, nessuna riaccensione per movimento/volto/carico. Il servizio rilegge l'URL Wi-Fi a ogni ciclo e, dopo 3 cicli falliti, cerca il PC in rete (UDP 8091, ogni 10 s al massimo) anche a schermo spento. Al ritorno: una risposta del server **oppure** il pacchetto UDP `{"app":"tab2monitor-up","port":...}` sulla porta **8092** (indirizzo preso dal mittente) -> schermo acceso, dashboard, fotocamera riaperta. Wake lock Wi-Fi + multicast lock a schermo spento (permessi `ACCESS_WIFI_STATE`, `CHANGE_WIFI_MULTICAST_STATE`). Il servizio ora parte anche con presenza e allarmi spenti (basta `pc_sleep`). Build `build_tab2monitor_v0.14.0_20261119-1300.sh` (VERSION_CODE 32).
- **Segnale dal server:** richiesto alla sessione «Sorgente dati Windows» l'invio all'avvio di `TAB2MON-UP` in broadcast sulla 8092 (5 volte: 0, 2, 5, 10, 20 s). Finche' non c'e', l'APK si risveglia comunque col polling (circa 3 s dopo che il server risponde).
- ✅ **Provato sul tablet (2026-11-19 12:10-12:11, IP `192.168.1.206`; dopo il riavvio del tablet gli IP `.206` e `.208` si erano scambiati e per un po' ho tentato adb sul dispositivo sbagliato, `.208`):** server fermato con `schtasks /End /TN Tab2Monitor` -> dopo ~25-30 s log «server assente da 30 s: PC spento, spengo schermo e fotocamera» e `mWakefulness=Asleep`; server riavviato con `schtasks /Run` -> dopo ~4 s «server tornato (risposta del server)», schermo `Awake`, fotocamera frontale riaperta. Il risveglio e' avvenuto col polling; il segnale UDP 8092 del server v0.4.6 non e' stato distinto dalla risposta HTTP (porta HTTP pronta quasi insieme al primo invio). ⏳ Non provato: PC realmente spento/riavviato con rete che si riassocia, e con amministratore dispositivo non attivo (modo schermo nero).
- Nota operativa: da Git Bash `schtasks /End ...` viene storpiato (`/End` letto come percorso): usare PowerShell.
- **Rollback:** reinstallare `dist/Tab2Monitor_v0.13.0.apk` (o v0.12.0); nel codice `git revert` del commit di questa voce.

## 44. Pagine configurabili e modalita' «Modifica layout»: APK v0.13.0 — 2026-11-19 12:00
- **Richiesta:** ogni blocco (CPU, Core, Storico, RAM, GPU, Rete, Dischi, Top processi, Claude, Sensori) deve poter stare su una pagina a scelta, e una modalita' sul tablet per spostarli trascinandoli.
- **Prima:** l'organizzazione era fissa nel codice (`MonitorView.PAGES`): pagina 1 = {CPU, Core, Storico} {RAM, GPU} {Rete, Dischi, Processi}; pagina 2 = {Claude} {Sensori}.
  **Ora:** e' un dato (`Layout.java`, JSON nella preferenza `layout`): pagine (max 5) -> colonne (max 3) -> blocchi. Un layout non valido o incompleto si ripara da solo (mancanti in fondo, doppi e sconosciuti tolti). Predefinito identico al vecchio (nomi «Sistema e GPU», «Claude e sensori»; dopo una modifica i nomi diventano «Pagina N»).
  Il blocco «Sensori» (temperature + ventole) occupa una colonna doppia; gli interruttori Temperature/Ventole restano righe dentro di esso.
- **Modifica layout (sul tablet):** Impostazioni -> «Modifica layout sul tablet». Si vedono i blocchi come tessere: trascinare su una scheda pagina per cambiare pagina, in una colonna per riordinare, sulla striscia verde a destra per creare una colonna; un tocco mostra/nasconde il blocco. Pulsanti Fine (salva), Annulla, Predefinito; il tasto Indietro annulla. Le pagine vuote spariscono al salvataggio.
- **Impostazioni:** sezione «Pagine: dove sta ogni blocco» con un menu Pagina 1..5 per blocco (salva subito); pulsante «Ripristina il layout predefinito».
- **Extra adb:** `--ez edit_layout true` apre l'editor; `--es layout '<json>'` imposta il layout (`default` lo ripristina).
- ✅ **Verificato sul tablet 192.168.1.208:** trascinamento di Rete su pagina 2 e sotto Claude, Fine salva, la pagina 2 normale mostra Claude + Rete, il menu in Impostazioni riporta Rete su Pagina 1; poi layout predefinito ripristinato (schermata verificata). Build `build_tab2monitor_v0.13.0_20261119-1200.sh` (VERSION_CODE 31).
- Anche in questa versione: «GPU VR VDDC» escluso dalle temperature, grafici scorrevoli colorati in base alla temperatura (v0.11.1-v0.11.4).
- **Rollback:** reinstallare `dist/Tab2Monitor_v0.12.0.apk`; nel codice `git checkout db609ca -- android/tab2monitor_app/src/it/tab2revamp/monitor/` e cancellare `Layout.java`.

## 31. Server Windows con la nostra build di LHM (MI50) — 2026-10-29
- Il server usa ora la cartella `windows/lhm/LibreHardwareMonitor_v0.9.6-mi50/` (fuori da git): copia di v0.9.6 con `LibreHardwareMonitorLib.dll`, `BlackSharp.Core`, `DiskInfoToolkit`,
  `RAMSPDToolkit-NDD` dalla build `x64/net472` del branch `amd-mi50-support` (PR LibreHardwareMonitor#2597, commit 17b0e1c + 529a670, base upstream 71040ce).
  `find_tab2sensors()` sceglie la cartella `LibreHardwareMonitor_v*` piu' alta per nome: `-mi50` viene dopo `v0.9.6`. Il codice del server non e' cambiato.
- ✅ Verificato dal vivo dopo riavvio dell'attivita' `Tab2Monitor`: `/api/metrics` `srv.lhm` = `lib ok`; MI50 (`/gpu-amd/5`) con temperature core, memoria, VR VDDC e hot spot e ventola; altri sensori presenti.
- ⏳ Non ancora usati dal server/APK: potenza, tensioni, clock e carichi della MI50 (ora disponibili in LHM). Clock memoria in app: rifiutato dall'utente.
- **Rollback:** eliminare la cartella `LibreHardwareMonitor_v0.9.6-mi50` e riavviare l'attivita' (`schtasks /end /tn Tab2Monitor` poi `/run`): torna v0.9.6.
- Quando la PR sara' fusa e uscira' una release: sostituire la cartella con la release ufficiale e togliere `-mi50`.

## 43. (2) Cartella del fork eliminata — 2026-11-19 09:20 (sessione «Piano installer Tab2Monitor», branch `installer-tab2monitor`)
- Su richiesta dell'utente la cartella `C:\Users\chicco\Desktop\tab pc monitor` e' stata spostata nel Cestino (recuperabile da li'). Controllo prima: 104 file su 111 identici (hash git) a oggetti gia' nel repository, immagini di `docs\` comprese; i 7 file unici (CONTEXT_REVISIONE, server v0.5.0, SettingsActivity_v0.12.0, 4 file dell'installer) non avevano idee non ancora adottate o gia' decise. Elenco e valutazione nel PIANO_INSTALLER v0.3.0 par. 2.
- Rollback: ripristinare la cartella dal Cestino di Windows.

## 43. Pacchetto portabile 0.2.0: server v0.4.4 + APK v0.12.0, ricerca su UDP 8091 — 2026-11-19 09:00 (sessione «Piano installer Tab2Monitor», branch `installer-tab2monitor`)
- **Richiesta** della sessione «APK nativa Tab2Monitor per GT-P5100»: confrontare il pacchetto con l'installer
  del fork (`C:\Users\chicco\Desktop\tab pc monitor\windows\installer\`), includere server v0.4.3 e APK
  v0.12.0, aprire anche UDP 8091, non toccare l'attività `Tab2Monitor` di questo PC.
- **Branch principale unito nel branch installer** (merge di `origin/ccr-734baad4-t02ry6` fino a `4ce1807`;
  il branch principale non cambia). Conflitti: `MANUAL.md` (tenute entrambe le parti), sorgenti Java (presa
  la versione del branch principale = APK v0.12.0).
- **Confronto con il fork** (solo letto, mai eseguito perché cancella e ricrea `Tab2Monitor`): il fork avvia
  `pythonw` senza supervisore e con priorità 7; copia solo il `.py`, cerca Tab2Sensors in `..\lhm` (fuori da
  git) e non porta Python/psutil; scrive un `config.json` che il server non legge; firewall senza UDP 8091.
  Il pacchetto copre tutti e tre i punti. Preso dal fork: nel LEGGIMI le tre modalità di collegamento e
  l'avviso sui router che bloccano il broadcast. Non preso: domanda della porta nel wizard.
- **Server v0.4.4** (`windows/agent/tab2monitor_server_v0.4.4_20261119-0900.py`) = v0.4.3 + parti portabili:
  `--data`, `config.json` (port, bind, gpu, claude, claude_dir, adb, sensors, discovery, name), `adb_ips`
  vuoto su PC nuovo (prima `192.168.1.234`), `/api/info`, `/apk`, cartelle `../web` `../sensors` `../apk`,
  log in `<dati>\logs\server.log` con `--data` (prima sempre `%LOCALAPPDATA%\Tab2Monitor\server.log`),
  `--no-discovery`, nome della ricerca da `name`. Senza `--data` né `config.json` = v0.4.3.
- **Ritirati dal branch installer** (restano nel commit `2d2fc0b`): server `v0.3.0_20261022-0200` (stesso numero
  del `v0.3.0_20261023-0010` del branch principale; ricerca su UDP 8090 con chiave `ver`), APK v0.10.0
  (`L.java`, `Discovery.java`, `build_tab2monitor_v0.10.0_20261022-0230.sh`: minSdk 21, IT/EN, Home dall'app).
  Le loro funzioni sono proposte per la v0.12.x (piano v0.3.0 §7.4).
- **Installer v0.2.0** (`windows/installer/*_v0.2.0_20261119-0900.*`): Setup con firewall TCP 8090 + **UDP 8091**
  (prima TCP+UDP 8090) e attività con **priorità 4** (prima 7 predefinita); install_tablet per Android 7.1+
  (prima 5.0+), Home con `pm enable` e avviso se Android lo vieta (prima `--ez home true`); build pacchetto
  0.2.0 con sensori solo dalla release ufficiale `LibreHardwareMonitor_v0.9.6` (prima la cartella con nome più
  alto, oggi la `-mi50` di prova); README con Android 7.1, "Cerca il PC in rete", tre modi di collegamento.
- **Prove** (✅): pacchetto 0.2.0 estratto, porta 8190, `adb: off`, `discovery: false`: `/api/info`, `/apk`
  (61 982 byte), `/config`, dashboard, sensori `lib`, `adb_ips` = `[]`, log nella cartella dati e nessuna riga
  nel log del server vero; "TAB2MON?" al server vero su 127.0.0.1:8091 → risposta v0.4.3; Setup Install
  `-DryRun` con `Tab2MonitorTest` → regole TCP 8090 e UDP 8091; parser PowerShell 0 errori.
  ⏳ Setup reale con UAC, pacchetto su un altro PC con tablet in Wi‑Fi, install_tablet con APK v0.12.0.
- Documenti: `PIANO_INSTALLER_v0.3.0_20261119-0900.md`, `RUNBOOK_INSTALLER_v0.2.0_20261119-0900.md` (nuove
  versioni complete), CONTEXT e MANUAL.
- **Rollback**: il branch principale non cambia. Nel worktree del branch installer `git reset --hard 2d2fc0b`
  (poi `git push --force-with-lease`) torna al pacchetto 0.1.0; i file v0.1.0 degli script restano comunque.

## 43. Release pubblica v0.12.0 — 2026-11-19
- **Pubblicata** su GitHub (repository pubblico `chicco83/Tab2revamp`): https://github.com/chicco83/Tab2revamp/releases/tag/v0.12.0, tag `v0.12.0` sul commit `77d0053`.
- **Contenuto:** `Tab2Monitor_v0.12.0.apk` (SHA-256 `023a5aa1...786e5`), `Tab2Monitor_portable_Windows_v0.2.0.zip` (pacchetto portabile 0.2.0: Python incluso, server v0.4.4, sensori LHM 0.9.6, APK; SHA-256 `ba6133a9...074ee`), `SHA256SUMS.txt`. Il pacchetto e' stato ricostruito dal repository unito prima della pubblicazione (`build_portable_v0.2.0_20261119-0900.ps1`).
- **Controllo privacy prima di pubblicare:** nessun nome utente, chiave o password nel pacchetto ne' nell'APK; solo indirizzi di rete locale `192.168.1.x` in commenti, esempi e come suggerimento nel campo URL (gia' presenti nel repository pubblico).
- **Non provato (scritto nelle note della release):** Setup con amministratore e pacchetto su un altro PC con tablet in Wi-Fi.
- **Rollback:** `gh release delete v0.12.0 --cleanup-tag` (toglie release e tag).

## 42. Ricerca automatica del server: APK v0.12.0 + server v0.4.3 — 2026-11-19
- **Problema:** l'app non trovava il server dopo un cambio di IP del DHCP (PC passato da `192.168.1.237` a `.239` e di nuovo a `.237`; tablet da `.234` a `.208`), perche' l'URL Wi-Fi era scritto a mano.
- **Origine:** un'altra IA (fork in `Desktop	ab pc monitor`, documento `CONTEXT_REVISIONE_v0.1.0_20261112-2045.md`) ha proposto la ricerca UDP.
  Revisione del fork (verificata leggendo i file): il server `v0.5.0` del fork funzionava ma era basato sulla v0.4.1 (senza le correzioni successive), calcolava l'IP una volta sola all'avvio (resta vecchio dopo un cambio DHCP)
  e usava `SO_REUSEADDR`; il lato tablet **non era implementato** (`SettingsActivity_v0.12.0.java` conteneva solo tre campi dichiarati, nessun metodo di ricerca, nessun pulsante, e con quel nome file la classe non compila).
  Gli installer PowerShell del fork non sono stati usati ne' controllati: restano un'idea da valutare a parte (il piano installer e' della sessione dedicata).
- **Server v0.4.3** (`tab2monitor_server_v0.4.3_20261119-1000.py`, su base v0.4.2): thread UDP sulla porta 8091; alla richiesta `TAB2MON?` risponde in unicast `{"app":"tab2monitor","name":<PC>,"port":<porta HTTP>,"version":...}`.
  Nessun IP nella risposta: lo ricava l'app dal mittente del pacchetto. Niente `SO_REUSEADDR`; se il socket cade riparte dopo 5 s.
  ✅ Provato in isolamento (senza toccare il servizio attivo): risposta corretta sia al broadcast (`255.255.255.255`) sia in unicast, pacchetti estranei ignorati. Il firewall ha gia' regole `python.exe` per UDP.
- **App v0.12.0** (`MainActivity.Poller`): se nessuna sorgente risponde per 3 cicli (~9 s) invia `TAB2MON?` a `255.255.255.255` e al broadcast di ogni interfaccia, aspetta fino a 2,5 s, aggiorna `wifi_url` col nuovo indirizzo, salva e riprova subito; poi al massimo una ricerca ogni 10 s. Il thread parte anche con URL Wi-Fi vuoto se la sorgente Wi-Fi e' accesa.
  Impostazioni: pulsante **«Cerca il PC in rete»** sotto l'URL Wi-Fi, che riempie il campo. Build `build_tab2monitor_v0.12.0_20261119-1000.sh` (VERSION_CODE 30); installata sul tablet `192.168.1.208`.
- ✅ **Server v0.4.3 in servizio** (messo in servizio dalla sessione «Sorgente dati Windows»: log «ricerca automatica UDP in ascolto sulla porta 8091», `/api/metrics` con `version` v0.4.3).
- ✅ **Prova completa sul tablet (2026-11-19 08:20):** impostato di proposito un URL sbagliato (`http://192.168.1.99:8090`); l'app mostrava «In attesa del server Tab2Monitor»; dopo ~25 s ha trovato da sola il PC (`192.168.1.237`) e la dashboard e' tornata con i dati. Connessione verificata con `netstat`: `192.168.1.237:8090` <- `192.168.1.208`. L'indirizzo trovato viene salvato in `wifi_url`.
- **Limiti noti:** non funziona con router con «isolamento client» o reti ospiti; con piu' PC con il server nella stessa rete l'app prende il primo che risponde.
- **Rollback:** reinstallare `dist/Tab2Monitor_v0.11.4.apk`; sul server tornare a `tab2monitor_server_v0.4.2_20261117-1500.py` (i file vecchi restano nella cartella).

## 41. APK v0.11.4 — 2026-11-12 19:00: colore dei grafici delle temperature proporzionale alla temperatura
- **Richiesta utente:** il colore del grafico deve cambiare nel tempo in proporzione alla temperatura.
- **Modifica (`MonitorView.tSpark()`):** ogni punto ha il colore della sua temperatura; linea e area usano una sfumatura **orizzontale** che passa da un punto all'altro (linea piena, area con alfa 0x60).
  Scala continua `tCol()`: <=35 °C blu, 55 verde, 70 giallo, >=85 rosso, interpolata in RGB (`mix()`).
  Prima (v0.11.3): linea nel colore fisso del riquadro e area con sfumatura verticale alfa 0x90 -> 0x18.
- Build `build_tab2monitor_v0.11.4_20261112-1900.sh` (VERSION_CODE 29).
- ✅ Verificato con screenshot sul GT-P5100 (`192.168.1.208`): GPU Memory 68 °C giallo-verde, le altre (46-51 °C) verde-azzurro.
- **Rollback:** reinstallare `dist/Tab2Monitor_v0.11.3.apk` oppure `git checkout 9824c7f -- android/tab2monitor_app/src/it/tab2revamp/monitor/MonitorView.java` e ricompilare con lo script v0.11.3.

## 40. APK v0.11.3 — 2026-11-12 18:30: ombra piena sotto i grafici delle temperature
- **Segnalazione utente:** i grafici delle GPU avevano solo la linea, mentre quelli di CPU/RAM (e dei box della pagina 2) hanno l'ombra colorata sotto.
- **Causa:** l'ombra c'era, ma in `tSpark()` la scala automatica lo..hi usava tutta l'altezza (18u): con temperature stabili la linea stava in basso e sotto restavano pochi pixel, con sfumatura che partiva da alfa 0x70 e arrivava a 0.
- **Modifica:** scala abbassata (`lo -= (hi - lo) * 1.5`), cosi' la linea sta nel 40% alto e sotto c'e' l'area; sfumatura da alfa 0x90 a 0x18 (prima 0x70 -> 0x00). Build `build_tab2monitor_v0.11.3_20261112-1830.sh` (VERSION_CODE 28).
- ✅ Verificato con screenshot sul GT-P5100 (`192.168.1.208`): area colorata visibile sotto le linee delle due GPU.
- **Rollback:** reinstallare `dist/Tab2Monitor_v0.11.2.apk` oppure `git checkout cbca403 -- android/tab2monitor_app/src/it/tab2revamp/monitor/MonitorView.java` e ricompilare con lo script v0.11.2.

## 39. APK v0.11.2 — 2026-11-12 18:00: grafico che scorre accanto a ogni temperatura
- **Richiesta utente:** nello spazio tra il nome della temperatura e il suo valore, un grafico che scorre come quello della RAM.
- **Modifica (`MonitorView.java`):** storico per sensore `tHist` (chiave `G<nome GPU>|<sensore>` o `B<titolo box>|<sensore>`, 60 campioni come CPU/RAM, NaN dove il sensore mancava), riempito in `update()` da `tHistAdd()`.
  Nuovo `tSpark()`: linea + area sfumata nel colore del riquadro, scorrimento continuo come `spark()`, ma scala **automatica** (min..max dei valori visibili, almeno 10 °C) perche' con 0..100 le temperature sembrerebbero piatte.
  Disegnato in `sensorRows()` per le righe temperatura (riquadri GPU e box sensori della pagina 2): colonna da meta' riquadro (o dopo il nome se piu' lungo) fino a prima del valore; se lo spazio e' meno di 30u non si disegna. Le ventole non hanno grafico.
- Build: `build_tab2monitor_v0.11.2_20261112-1800.sh` (VERSION_CODE 27).
- ✅ Verificato con screenshot sul GT-P5100 (`192.168.1.208`): grafici presenti sulle righe Core / Memory / Hot Spot delle due GPU, che si riempiono da destra. ⏳ Box sensori della pagina 2 non ancora controllati a schermo.
- **Rollback:** reinstallare `dist/Tab2Monitor_v0.11.1.apk` oppure `git checkout 7b5102a -- android/tab2monitor_app/src/it/tab2revamp/monitor/MonitorView.java` e ricompilare con lo script v0.11.1.

## 38. APK v0.11.1 — 2026-11-12 17:25: tolta la temperatura «GPU VR VDDC» della MI50
- **Richiesta utente:** sul tablet non si vedeva l'Hot Spot della MI50 (Radeon Pro VII); togliere «GPU VR VDDC».
- **Causa:** il server manda 4 temperature per la MI50 (Core, Memory, VR VDDC, Hot Spot); il riquadro della GPU ha posto per 3 righe, quindi l'Hot Spot (quarta) restava fuori.
- **Modifica:** `MainActivity.isTemp()` scarta anche i nomi che contengono `vr vddc` (prima scartava solo limit / resolution / warning / critical). Script di build `build_tab2monitor_v0.11.1_20261112-1000.sh` (VERSION_CODE 26).
- ✅ Verificato con screenshot sul GT-P5100 (ora `192.168.1.208`): GPU 2 mostra GPU Core, GPU Memory, GPU Hot Spot.
- **Rollback:** reinstallare `dist/Tab2Monitor_v0.11.0.apk` oppure `git checkout 07a6c10 -- android/tab2monitor_app/src/it/tab2revamp/monitor/MainActivity.java` e ricompilare con lo script v0.11.0.

## 41. v0.4.6 server Windows — 2026-11-19 10:41 (sessione «Sorgente dati Windows», su richiesta della sessione APK): annuncio «server acceso»
- **Richiesta (APK v0.14.0):** a PC spento il tablet spegne schermo e rilevamento movimento; deve riaccendersi quando il server riparte. L'APK ascolta UDP 8092.
- **v0.4.6 = v0.4.5 + annuncio:** appena la porta HTTP e' in ascolto (oggetto server creato, prima di `serve_forever`) un thread manda
  `{"app":"tab2monitor-up","name":<PC>,"port":<porta HTTP>,"version":<versione>}` a `255.255.255.255:8092` e al broadcast di ogni interfaccia IPv4 (esclusi 127.x e 169.254.x),
  a 0, 2, 5, 10 e 20 s dall'avvio; elenco delle interfacce riletto a ogni invio. Socket di invio separato con `SO_BROADCAST`; il socket di ascolto 8091 non cambia (senza `SO_REUSEADDR`).
  Disattivato insieme alla ricerca con `--no-discovery` o `"discovery": false`. Nessun IP nel pacchetto.
- ✅ Verificato con un ricevitore sulla porta 8092 del PC durante il riavvio del servizio: 5 invii a 6,7 / 8,7 / 11,7 / 16,7 / 26,7 s dall'avvio del ricevitore (intervalli 2, 3, 5, 10 s),
  ognuno a `255.255.255.255`, `192.168.1.255` e all'interfaccia Tailscale (`100.114.77.65/32`, inutile ma innocuo); log «annuncio di avvio inviato 5 volte su UDP 8092».
  Firewall: nessuna regola in uscita necessaria (l'uscita e' permessa). ⏳ Ricezione sul tablet da provare (sessione APK).
- Dopo il riavvio: IP del PC ora **`192.168.1.234`** (cambiato di nuovo dal DHCP; il 12/11 era `.239`, stamattina `.237`); adb del tablet `192.168.1.208:5555` = `rete: unauthorized` (sul tablet va accettata la richiesta di debug).
- Rollback: `git rm windows/agent/tab2monitor_server_v0.4.6_20261119-1200.py` e riavvio del servizio (parte la v0.4.5).

## 40. v0.4.5 server Windows — 2026-11-19 09:10 (sessione «Sorgente dati Windows»)
- **Chiarimento dell'utente sulla voce 39:** Fan #4 «MI 50» oggi non e' usata; la ventola della MI50 e' su **Fan #3**, collegata **senza filo del contagiri**: i 0 giri sono normali.
  Le temperature alte erano dovute al carico: alle 09:07 la MI50 era al 100% di carico con Hot Spot 84 °C e Fan #3 al 94% secondo la sua curva (45:0, 60:45, 75:75, 80:90, 90:100 su «GPU Hot Spot» della MI50).
- **Controllo a freddo della v0.4.4** (sessione APK, pacchetto portabile): diff letta; avviata a parte su porta 8095 senza sensori/adb/UDP: senza `--data` usa la stessa cartella e lo stesso `fan_config.json`
  (`adb_ips` `["192.168.1.208"]`, 7 voci ventole), `/api/info` e `/api/metrics` rispondono, nessun errore all'avvio.
- **v0.4.5 = v0.4.4 + correzione:** prima del rilancio programmato di Tab2Sensors (GPU non vista da LHM, aggiunto nella v0.4.2) il server manda `AUTOALL`, aspetta 1 s e poi chiude il lettore;
  il nuovo lettore legge cosi' il registro del BIOS e non l'ultimo valore manuale, che altrimenti diventerebbe il «default» rimesso a server fermo. Non copre crash o blocco del lettore.
- ✅ In servizio e verificata: `v0.4.5`, sensori `lib`, MI50 con 4 sensori, 2 ventole controllate, tablet `192.168.1.208` rete ok, UDP 8091 risponde. ⏳ Il percorso AUTOALL→rilancio non e' stato visto scattare dal vivo.
- ⚠️ Registri all'avvio uguali in due avvii (08:19 e 09:10): Fan #3 17,6%, Fan #4 34,5%. Valori fissi: probabilmente valori manuali rimasti dalla catena di rilanci, non la curva del BIOS.
  ⏳ Consigliato all'utente: riavvio del PC (il BIOS riscrive i registri) e **header Fan #3 a piena velocita' nel BIOS**, come fatto il 2026-11-06 per Fan #4, perche' ora la MI50 dipende da Fan #3.
- Correzione alla voce 39: «Fan #4 era stata impostata a piena velocita' nel BIOS» resta vero, ma la ventola della MI50 oggi e' su Fan #3.
- Rollback: `git rm windows/agent/tab2monitor_server_v0.4.5_20261119-1100.py` e riavvio del servizio (parte la v0.4.4).

## 39. v0.4.3 in servizio — 2026-11-19 08:20 (sessione «Sorgente dati Windows», su richiesta della sessione APK)
- File `windows/agent/tab2monitor_server_v0.4.3_20261119-1000.py` scritto dalla sessione APK (commit b03acdd): la v0.4.2 piu' un thread UDP sulla porta 8091 che risponde a `TAB2MON?`
  con `{"app":"tab2monitor","name","port","version"}`. Differenza con la v0.4.2 letta prima del riavvio: solo quel thread e la versione.
- ✅ Verificato: log «ricerca automatica UDP in ascolto sulla porta 8091»; `/api/metrics` con `v0.4.3`; risposta UDP in unicast (127.0.0.1) e in broadcast (`192.168.1.255` → risposta da `192.168.1.237`);
  MI50 con 4 sensori in LHM; tablet `192.168.1.208` collegato via Wi-Fi alla porta 8090; `srv.adb` = rete ok. IP del PC oggi `192.168.1.237`.
- ⚠️ **Trovato al riavvio (da verificare a mano dall'utente):** le due ventole in curva sulla MI50, Fan #3 (curva 45:0 → 90:100) e Fan #4 «MI 50» (40:5 → 75:100), sono comandate al 100% ma leggono **0 giri**;
  la MI50 e' a 88–90 °C di Hot Spot quasi a vuoto (il 2026-11-17 Fan #4 leggeva 1262 giri e la MI50 65 °C). Le altre ventole leggono normalmente.
- ⚠️ **Registro trovato all'avvio:** Fan #3 17,6% e Fan #4 34,5% in modo `bios`, mentre il BIOS di Fan #4 era stato impostato dall'utente a piena velocita' (verificato al 100% il 2026-11-06).
  Spiegazione probabile (gia' provata il 2026-11-06 su Fan #6): un Tab2Sensors rilanciato mentre la ventola e' in manuale salva quel valore come «default» del BIOS e lo rimette alla chiusura;
  con la v0.4.2 i rilanci automatici sono piu' frequenti. Quindi a server fermo la ventola della MI50 puo' restare a un valore basso invece di andare al 100% del BIOS.

## 38. v0.4.2 server Windows — 2026-11-17 15:00 (sessione «Sorgente dati Windows»): MI50 con la sola temperatura «GPU»
- **Sintomo (utente):** per la MI50 si vedeva di nuovo solo la temperatura della GPU.
- **Causa (misurata):** il Tab2Sensors del servizio, avviato alle 14:43 mentre l'utente era collegato in Desktop remoto (sessione `rdp-tcp#0`; Windows elencava una
  seconda «AMD Radeon RX 9070 XT» virtuale e il «Microsoft Remote Display Adapter»), non aveva la MI50 nell'elenco di LHM. LHM elenca le schede solo all'avvio.
  Il server mostrava quindi la MI50 solo da Windows (`win/0x0805B2F0/temp`, nome «GPU», 60 °C). Lo stesso Tab2Sensors lanciato a mano alle 15:00 vedeva `/gpu-amd/5` con tutti i sensori.
- La curva di Fan #4 «MI 50» non si e' persa: con il riferimento per nome (`AMD Radeon Pro VII|GPU Hot Spot`, dalla v0.3.8) si e' agganciata alla temperatura principale della stessa scheda letta da Windows.
- **v0.4.2:** se una GPU vista da Windows (con temperatura) manca a LHM da 120 s, il server chiude Tab2Sensors e lo rilancia, al massimo ogni 10 minuti; esclusi gli adattatori «Microsoft»/«Remote».
- ✅ Verificato dopo il riavvio del servizio: MI50 con GPU Core, GPU Memory, GPU VR VDDC, GPU Hot Spot; curva di nuovo su `/gpu-amd/5/temperature/7` (id aggiornato da solo), ventola al 58% a 65 °C.
  ⏳ Il rilancio automatico non e' stato visto scattare dal vivo (il riavvio del servizio ha risolto prima).
- `adb_ips` era tornato `["192.168.1.234"]` col salvataggio del 2026-11-16 18:53 (probabilmente una pagina `/config` aperta prima della correzione del 12/11): rimesso `["192.168.1.208"]`.
- Rollback: `git rm windows/agent/tab2monitor_server_v0.4.2_20261117-1500.py` e riavvio del servizio (torna la v0.4.1).

## 37. Tablet senza dati dopo un cambio di indirizzi IP — 2026-11-12 16:20 (sessione «Sorgente dati Windows»)
- **Sintomo:** dopo il riavvio del servizio il GT-P5100 non riceveva dati, anche dopo un riavvio del tablet.
- **Causa (misurata):** il router (DHCP) ha cambiato gli indirizzi. Il **GT-P5100** e' passato da `192.168.1.234` a **`192.168.1.208`**
  (adb: `model:Galaxy_Tab_2_3G device:espresso3g`; su `.234` ora risponde un altro dispositivo, TTL 255, MAC `48-E1-E9-1E-E4-D4`, porta 5555 rifiutata).
  Il **PC** e' passato da `192.168.1.237` (URL Wi-Fi salvato nell'app) a **`192.168.1.239`**. L'app prova `127.0.0.1:8090` (adb reverse via USB) e poi l'URL Wi-Fi: nessuno dei due funzionava.
  Sulla rete la porta 5555 era aperta anche su `.206` (Mi Box) e `.212` (SM-T530, l'altro tablet, collegato per identificarlo e poi scollegato).
- **Correzioni:** `adb_ips` in `/config` da `["192.168.1.234"]` a `["192.168.1.208"]`; URL Wi-Fi dell'app impostato da PC con
  `adb -s 192.168.1.208:5555 shell am start -n it.tab2revamp.monitor/.MainActivity --es url http://192.168.1.239:8090`.
- ✅ Verificato: connessioni stabilite da `192.168.1.208` alla porta 8090; `srv.adb` = `{"192.168.1.208:5555": "rete ok"}`.
- ⚠️ `adb reverse` su questo tablet via Wi-Fi risponde «more than one device/emulator» anche con `-s` (adb del PC con Android 4): la via USB/127.0.0.1 in Wi-Fi non e' disponibile.
- ⏳ Consigliato (utente, sul router): prenotazione DHCP per PC (`192.168.1.239`) e tablet (`192.168.1.208`), altrimenti al prossimo cambio si ripete.

## 36. v0.4.1 server Windows + installer v0.2.1 — 2026-11-12 15:10 (sessione «Sorgente dati Windows»): servizio bloccato dalla CPU piena
- **Sintomo (utente):** il servizio non parte anche se l'attività "Tab2Monitor" risulta in esecuzione.
- **Misure 14:42:** server vivo (porta 8090 in ascolto) ma 0% di CPU in 5 s; HTTP in timeout; `Tab2Sensors` chiuso come "muto da 60 s" ogni 1–2 minuti
  e ripartito con 9 MB di memoria invece di 59 (non finiva nemmeno di caricare); la scansione dei log di Claude Code ha impiegato 3215 s (di solito 1,5 s);
  il server, avviato alle 13:08, ha scritto la prima riga di log alle 13:22. Google Drive risponde normalmente (letture in 0,5 s).
- **Causa (misurata):** Citrix Workspace `wfcrun32.exe` usa 1202% di un core, cioè tutti i 12 thread (177969 s di CPU dall'avvio delle 09:43), a priorità normale (8).
  Task Scheduler avvia supervisore e server con la priorità 7 predefinita = base 6, «sotto la norma»: non ricevono CPU.
- **v0.4.1:** il server si mette «sopra la norma» appena arriva a `main()` e lancia `Tab2Sensors` con `ABOVE_NORMAL_PRIORITY_CLASS`. Consuma circa 5% di un core.
  Da solo **non basta**: a CPU satura Python impiega oltre 10 minuti a partire, prima di arrivare a quella riga (provato: server avviato alle 14:58, ancora a priorità 6 e senza risposta alle 15:08).
- **Installer v0.2.1:** `-Priority 4` (normale). ⏳ Sull'attività esistente la priorità va cambiata a mano come amministratore (comando nel MANUAL); da utente normale Windows nega la modifica.
- ✅ Verificato 15:52 dopo il comando dell'utente (amministratore): attività a priorità 4; supervisore base 8, server e Tab2Sensors base 10 («sopra la norma»); HTTP 200 in 17–18 ms;
  sensori da `lib` con età 0 s e 1 solo avvio di Tab2Sensors; scansione log di Claude Code in 2,0 s; ventola MI50 controllata. Citrix `wfcrun32` non era piu' in esecuzione: la prova sotto CPU satura non e' stata ripetuta.
- ✅ Stesso giorno, attività `Claude - Import transcript cloud` (archivio sessioni, la finestra cmd vuota della voce 34) cambiata dall'utente come amministratore: ora `conhost.exe --headless powershell.exe …` (prima `powershell.exe -WindowStyle Hidden …`, che mostrava un lampo di finestra ogni ora). Backup della vecchia definizione: `scratchpad/attivita_import_transcript_prima.xml`. ⏳ Da confermare che all'esecuzione delle 16:19:40 non compaia la finestra.
- Rollback: `git rm windows/agent/tab2monitor_server_v0.4.1_20261112-1500.py` e riavvio del servizio (torna la v0.4.0); attività: `$s.Priority=7`.

## 35. v0.3.8 – v0.4.0 server Windows, /config v0.2.0, Tab2Sensors v0.2.1 — 2026-11-06 (sessione «Sorgente dati Windows»)
- **Incidente:** la MI50 (passiva, ventola sull'header Fan #4 della scheda madre) si e' surriscaldata con il server fermo: la ventola tornava alla curva Q-Fan, che non conosce la temperatura della scheda.
  Scheda disattivata in Gestione dispositivi (errore 22); ⏳ riattivazione dell'utente. Il design «server fermo = BIOS» (voce 28) non proteggeva una scheda passiva.
- ✅ **Soluzione adottata (utente):** header della ventola MI50 a piena velocita' nel BIOS: server fermo o non ancora partito → 100%. Verificato: dopo un ritorno al BIOS il registro di Fan #4 e' 100% (`sw` false).
- **Segnalazione «tutte su Temperature #1», due cause:** (1) difetto di `/config` da v0.1.4: se la temperatura salvata non e' nell'elenco, o non c'e', il browser seleziona la prima voce e Salva la scrive;
  (2) gli id delle GPU cambiano tra gli avvii (`/gpu-amd/5`, `/gpu-amd/7`, `win/<luid>`). Nel file c'erano 5 ventole in `bios` con il valore predefinito (nessun effetto sulle ventole): tolte. Backup: `scratchpad/fan_config_prima_v0.3.8.json`.
- **v0.3.8:** `fan_ctl[].ref` e `map_ref{}` = «hardware|sensore»: si cerca per nome e l'id si aggiorna da solo; scheda assente → sensore perso, mai un'altra scheda con lo stesso id. `fans[].ctl.lost` = curva senza temperatura (ventola al 100%). Curva senza temperatura = `bios`.
  `/config`: temperatura mancante mostrata come «non disponibile» e conservata; voce iniziale «- scegli -». ✅ Logica provata (id cambiato, scheda assente, solo Windows) e abbinamenti migrati dal vivo.
- **v0.3.9 (ritirata):** FAILSAFE: a server fermo canale in manuale al 100%. Il valore resta davvero (✅ provato su Fan #6: 50% → 100% a server fermo), ma il Tab2Sensors rilanciato lo salva come «default»:
  il ritorno a `bios` resta al 100% fino al riavvio del PC. E' il rischio ⏳ della voce 33, ora **provato**: vale anche per un crash di Tab2Sensors con una ventola controllata.
- **v0.4.0:** FAILSAFE disattivato (`FAN_FAILSAFE_PCT = None`), comando lasciato in Tab2Sensors v0.2.1. Decisione: basta il BIOS a piena velocita'; niente scritture dirette nei registri del chip.
- ⏳ Fan #6 resta al 100% fino al prossimo riavvio del PC, per la prova qui sopra (poi torna a Q-Fan). ⏳ Curva di Fan #4 oggi su «GPU Hot Spot» della RX 9070 XT: riattivata la MI50, va riscelta in `/config`.
- Rollback: `git rm` dei file server v0.3.8–v0.4.0 e pagine v0.1.8–v0.2.0, riavvio del servizio; la configurazione precedente e' nel backup sopra.

## 34. Finestra cmd vuota che compare e scompare — 2026-11-03 00:00 (sessione «Sorgente dati Windows»)
- Segnalazione utente: ogni tanto compare un cmd vuoto che sparisce. Due ascolti: 25 min su tutti i nuovi `cmd/conhost/powershell/...` (con catena dei genitori) e 12 min sulle sole finestre di console **visibili**.
- Legato al progetto: ogni 60 s il server lancia `adb connect` verso il tablet spento → un `conhost.exe` (catena `adb <= python <= pythonw`). Provato con lo stesso flag `CREATE_NO_WINDOW`: **nessuna finestra visibile**.
  Tutte le chiamate a programmi del progetto (adb, Tab2Sensors, server dal supervisore) usano `CREATE_NO_WINDOW`.
- Non nostri: Unsloth Studio lancia ogni 90 s `powershell … Get-CimInstance Win32_VideoController` (+ `Get-Counter` GPU); l'app Claude apre `cmd.exe /d /s /c` per i server MCP, `chrome-native-host` e i comandi delle sessioni.
- ✅ **Causa trovata il 2026-11-06 (NON e' questo progetto):** l'ascolto ha catturato la finestra alle 09:19:41, stesso secondo dell'attivita' pianificata `\Claude - Import transcript cloud` (ogni ora, archivio sessioni): `powershell.exe -NoProfile -WindowStyle Hidden -File ...Import-CloudTranscripts_v1.1_2026-10-26_1630.ps1`. `-WindowStyle Hidden` nasconde la finestra solo dopo che PowerShell e' partito, quindi per un attimo si vede.
- Nei primi 12 min di ascolto (2026-11-02) la finestra non era comparsa.
- Per catturarlo: `python -I windows/agent/diagnostica/watch_finestre_console_v0.1.0_20261103-0000.py 120` (minuti) lasciato in un terminale; al primo lampo il log `watch_visible.log` accanto allo script riporta ora, finestra e processi appena creati.
- Decisione: nessuna modifica al server (ridurre i tentativi `adb connect` a tablet spento non serve: non mostrano finestre).
 di Tab2Sensors — 2026-11-02 23:10 (sessione «Sorgente dati Windows»)
- **Crash registrati da Windows (Application log, minidump in `%LOCALAPPDATA%\CrashDumps`):** 2026-10-26 22:59 (build LHM v0.9.6, exe v0.1.0): `0xc00000fd` stack overflow in `clr.dll`;
  2026-11-01 21:36 (build `-mi50`, exe v0.2.0, dopo 4 h 27 min di esecuzione): `0xc0000005` lettura all'indirizzo `0x4000000` in `clr.dll+0x185a9`, thread principale.
- **Evidenze dai dump** (analizzati con `windows/agent/sensors/minidump_lettore_v0.1.0_20261102-2310.py`): in entrambi l'errore e' DENTRO il runtime .NET (frame `clr.dll` e `mscorlib.ni.dll`, nessun frame di LHM
  sul thread in errore); l'unico modulo nativo di hardware caricato e' `atiadlxx.dll` (AMD ADL, usata da LHM per le GPU); un indirizzo non valido letto dal CLR e uno stack overflow nel CLR sono
  compatibili con memoria gestita danneggiata, ma **la causa esatta non e' stata trovata**: mancano i simboli di `clr.dll` e un dump completo. Nessun evento di sistema vicino (nessun reset/TDR della GPU).
  Non e' specifico della build `-mi50` (il primo crash e' della v0.9.6) ne' del codice dei comandi ventola (il primo crash e' della v0.1.0 di Tab2Sensors, senza comandi).
- ✅ **Provato dal vivo (prima solo nel codice):** kill del figlio → rilancio dopo 10 s con dati di nuovo disponibili (11 s); figlio sospeso (bloccato) → il controllo «muto da 60 s» lo chiude e lo rilancia (76 s in totale, dati dopo 2 s).
- ⏳ **Rischio ragionato, NON provato:** se Tab2Sensors muore mentre una ventola e' in modo software, la ventola resta all'ultima percentuale (fino al rilancio, ~12 s) e il nuovo processo potrebbe
  considerare quel valore come «predefinito» per il ritorno al BIOS. Da verificare con un crash vero (ventola di test, a mano).
- Decisione: nessun riavvio preventivo periodico di Tab2Sensors (non c'e' una scadenza nota: 4 h 27 min e un tempo non rilevato); si lascia il rilancio automatico e si guardano `srv.sensors.restarts` e i nuovi minidump.

## 32. v0.3.7 server Windows — 2026-11-02 23:05 (sessione «Sorgente dati Windows»): robustezza dopo un guasto
- **Guasto 2026-11-01/02:** server vivo ma «a metà»: `srv.lhm` vuoto (solo sensori da Windows), `srv.adb` vuoto, log fermo alle 17:10.
  `Tab2Sensors.exe` (cartella `windows/lhm/LibreHardwareMonitor_v0.9.6-mi50`, non creata da questa sessione: il server sceglie la cartella LHM con il nome piu' alto)
  era andato in crash il 01/11 alle 21:36 (0xc0000005 in `clr.dll`) e non era stato rilanciato. `schtasks /End` non ha chiuso il vecchio server
  (processo elevato orfano, chiuso dall'utente come amministratore), quindi la copia nuova falliva con 10048.
- **Causa probabile (NON provata):** il server scriveva il log direttamente su un file su Google Drive; una scrittura appesa blocca il thread che logga
  (lettore sensori / adb). Alle 22:47 Drive segnalava molti eventi di errore.
- v0.3.7: `log()` con coda (500) e thread scrittore: scrive su stdout (log del supervisore su Drive) e su `%LOCALAPPDATA%\Tab2Monitor\server.log` (fuori da Drive, ruotato a 1 MB);
  se il lettore sensori e' vivo ma muto da 60 s viene chiuso e rilanciato; `srv.sensors` = `{age_s, restarts}`, `srv.logq`.
- ✅ In servizio e verificato: sensori da `lib`, `age_s` 1, ventole (Fan "MI 50" in curva). ⏳ Non provato dal vivo il controllo "muto da 60 s" ne' un nuovo crash di Tab2Sensors.
- ⏳ Causa del crash di Tab2Sensors (0xc0000005 nella build `-mi50`) non indagata.
- Se `schtasks /End` lascia un server orfano: Esegui come amministratore `Stop-Process -Id <PID del python.exe vecchio> -Force`; la copia nuova parte da sola entro 10 s.
- Rollback: `git rm` del file v0.3.7 e riavvio del servizio (torna la v0.3.6).

## 31. v0.3.6 server Windows + /config v0.1.7 — 2026-10-29 (sessione «Sorgente dati Windows»)
- Segnalazione utente: in `/config` la tendina "automatico" accanto alla ventola non si capiva. E' solo **visualizzazione** (quale temperatura
  mostrare sul tablet accanto alla ventola); la temperatura che **pilota** la ventola e' "curva su" nella riga "Controllo".
  Con una curva attiva `automatico` mostrava pero' la CPU (`cpu_default`), facendo credere che la ventola seguisse la CPU.
- v0.3.6: con controllo "curva" e senza abbinamento scelto a mano, `sensors.pairs` usa la temperatura della curva (`how` = "user").
  Pagina v0.1.7: intestazione "Mostrata sul tablet (solo visualizzazione)", "automatico (come la curva, se attiva)", "la curva segue".
- ✅ Verificato dal vivo: Fan #4 ("MI 50") in curva → pair con la temperatura della MI50.
- Nota: gli id LHM delle schede (`/gpu-amd/N`) possono cambiare tra avvii/driver (la MI50 e' passata da solo-Windows a `/gpu-amd/5`);
  se un id salvato sparisce la curva mette la ventola al 100% (sicurezza), va riscelto in `/config`.
- Rollback: `git rm` dei file v0.3.6 / v0.1.7 e riavvio del servizio.

## 30. v0.3.5 server Windows — 2026-10-28 (sessione «Sorgente dati Windows»)
- Campo **`procs_top`** (richiesto dalla sessione APK, `procs` invariato): `{ram:[{n,mb}], gpu:[{luid, list:[{n,pct,mb}]}], disk:[{n,r,w}]}`, 5 voci ciascuno,
  aggiornato ogni 3 s. Fonti PDH: Working Set; GPU Engine (% = massimo tra i motori della scheda per processo) e GPU Process Memory (VRAM dedicata);
  Process IO Read/Write Bytes/sec. ✅ Verificato dal vivo (RAM, entrambe le GPU, disco).
- Limite: l'I/O per processo di Windows conta anche rete e dispositivi, non solo il disco (es. `svchost` 17 MB/s in lettura); non esiste un
  contatore per processo del solo disco né per volume, quindi niente `vol`.
- **Risorse del programma (misura 2026-10-28, servizio con admin, 60 s):** python (server) 3,3% di un core, Tab2Sensors 1,3%, supervisore 0%, adb 0,05% →
  ≈ 4,6% di un core = 0,4% dei 12 thread; memoria ≈ 130 MB (60 + 59 + 13). Nessun intervento: il margine di riduzione e' ~1-2% di un core.

## 29. v0.3.2 – v0.3.4 server Windows — 2026-10-28 (sessione «Sorgente dati Windows»)
- **v0.3.2**: ventole fino a **0%** (richiesta utente; `FAN_MIN_PCT` 20 → 0; restano il 100% con temperatura non letta e CPU ≥ 90 °C);
  `/config` v0.1.5 chiede conferma se una pompa/AIO va sotto il 30%.
- **v0.3.2**: `claude_plan` dall'**ultimo account usato** in Claude Desktop. Causa del problema: i campioni dell'account aziendale
  hanno solo `xu` (utilizzo extra %), prima scartati → si vedeva l'account personale (ultimo campione utile del 26/10). Ora vale
  anche `xu` (→ `claude_plan.extra.pct`) e un campione recente (< 30 min) vince sul login della CLI (che e' ancora l'account personale,
  token scaduto: 401).
- **v0.3.3**: `claude_plan.accounts[]` = tutti gli account del file (id di 8 caratteri dell'org, `ts`, `current`, `session?`, `weekly?`, `extra?`).
  Il file non contiene nomi ne' e-mail. Oggi: `d2102832` (in uso, solo extra 55,9%) e `1b6515cb` (sessione 12% scaduta, settimana 96%).
- **v0.3.4**: `cpu.mhz_lo` / `cpu.mhz_hi` (min di `mhz_now` e max di `mhz_max` dell'ultima ora) per dare una scala al gauge della frequenza.
  Causa della lancetta "ferma" sull'APK: la scala era `mhz_now / mhz_max` ≈ 85–89% sempre (CPU a riposo a 4,4–4,6 GHz). Dati del server verificati variabili.
- `/config` **v0.1.6**: pulsante Salva fisso in basso a destra (prima era in alto e spariva scorrendo: l'utente non lo trovava mentre impostava la curva di Fan #4 sulla MI50).
- ⏳ APK (sessione dell'APK): usare `mhz_lo..mhz_hi` come scala, togliere la % duplicata nel box CPU, mostrare `claude_plan.accounts[]`.
- Rollback: `git rm` dei file server v0.3.2–v0.3.4 e riavvio del servizio (torna la v0.3.1).

## 28. v0.3.1 server Windows — 2026-10-28 11:15 (sessione «Sorgente dati Windows»): controllo ventole
- Richiesta utente: FanControl non vede alcune ventole, il nostro server sì → controllo nel nostro progetto.
- `Tab2Sensors.cs` **v0.2.0** (build `windows/agent/sensors/build_tab2sensors_v0.2.0_20261028-1200.sh`, che rinomina l'exe in uso
  in `Tab2Sensors.old-<data>.exe`): comandi su stdin `SET <id controllo> <%>` / `AUTO <id>` / `AUTOALL`; `"Mode"` sui sensori Control.
  Sicurezze: stdin chiuso (server fermo) → ventole al BIOS e uscita; watchdog: nessun `SET` per 20 s → BIOS.
- Server **v0.3.1** (`tab2monitor_server_v0.3.1_20261028-1200.py`): `FanControl` a ogni campione (1 s). Modi per ventola: `bios` (default) /
  `fixed` / `curve` (punti gradi:% su una temperatura qualsiasi, interpolazione lineare). Minimo 20%, temperatura non letta → 100%,
  CPU ≥ 90 °C → 100% su tutte, discesa max 2 punti %/s. `fan_ctl` in `fan_config.json`; `POST /api/fan` per l'APK
  (da 127.0.0.1 e dagli IP fissi dei tablet). Pagina `/config` **v0.1.4**: riga "Controllo" sotto ogni ventola.
- Solo ventole della scheda madre (NCT6799D, 7 canali): il controllo GPU di LHM su RX 9070 XT (RDNA4) non è provato. ⛔ per ora.
- ✅ Prova dal vivo (servizio, admin): Fan #6 `fixed 30` → registro 64,3% → 29,8% (`sw: true`), poi `bios` → 64,7% (`sw: false`).
  I giri di Fan #6 sono scesi solo per pochi secondi (921 → 703 → 869): la ventola reagisce poco al PWM (forse 3 pin). ⏳ Non provati dal vivo:
  watchdog e ritorno al BIOS alla chiusura del server (provati solo nel codice).
- Q-Fan: con `fixed`/`curve` il canale passa in manuale e la curva Q-Fan di quel canale è ignorata finché il server gira; con `bios`
  o a server fermo LHM rimette i registri letti all'avvio. Nessuna scrittura nelle impostazioni del BIOS (al riavvio vale Q-Fan).
- Rollback: rimettere tutte le ventole su BIOS in `/config`, poi `git rm windows/agent/tab2monitor_server_v0.3.1_20261028-1200.py` (il supervisore
  torna alla v0.3.0) e riavviare il servizio; exe: rinominare `Tab2Sensors.old-*.exe` in `Tab2Sensors.exe`.

## 30. v0.1.20 — 2026-10-30 09:00 (sessione locale, APK v0.11.0)
- **Pagine riorganizzate:** le **GPU** passano nella pagina 1 (colonna centrale, sotto la RAM) che si chiama "Sistema e GPU"; **Claude (account)** passa nella pagina 2 insieme ai sensori ("Claude e sensori").
  Le etichette dei pannelli nelle impostazioni mostrano la pagina giusta.
- **Tolte le due opzioni "Pagina GPU"** (soglia di carico e secondi di permanenza) e la logica relativa: la pagina dura sempre `page_sec`. Rimossi anche gli extra `gpu_busy_pct` / `gpu_busy_sec` dell'intent.
  Perche': la pagina GPU non esiste piu' separata, la regola "resta piu' a lungo sotto carico" non ha piu' senso.
- ✅ Installata sul GT-P5100 (192.168.1.234:5555) e verificata con screenshot di entrambe le pagine e delle impostazioni.
- ⚠️ adb vede ora anche un secondo dispositivo, `192.168.1.212:5555`: non l'ho toccato; con piu' dispositivi servono `adb -s <indirizzo>` nei comandi.
- Rollback: `git checkout 02e2602 -- android/tab2monitor_app/src`, ricostruire con `build_tab2monitor_v0.10.3_20261029-0900.sh`.

## 29. v0.1.19 — 2026-10-29 09:00 (sessione locale, APK v0.10.3)
- **CPU: il gauge della frequenza e' ora un anello identico a quello della temperatura** (stessa grafica a gradiente e stesso raggio 54u), affiancato a destra;
  al centro i GHz (es. 4.3) e "GHz" sotto; scala sempre `mhz_lo`..`mhz_hi`. Tolta la lancetta (era nel gauge piccolo v0.9.9-v0.10.2, la funzione `mhzGauge` resta nel codice, non usata).
- ⚠️ La richiesta diceva "usa l'agente locale unsloth": `llama-server` di Unsloth Studio e' attivo su 127.0.0.1:50075 ma risponde 401 (serve una chiave API che non ho;
  non l'ho cercata). La modifica e' stata fatta direttamente.
- ✅ Installata sul GT-P5100 e verificata con screenshot.
- Rollback: `git checkout 7fd00e8 -- android/tab2monitor_app/src`, ricostruire con `build_tab2monitor_v0.10.2_20261028-1600.sh`.

## 28. (4) v0.1.19 — 2026-10-28 16:00 (sessione locale, APK v0.10.2)
- **Dischi: una "torta" (ciambella) per disco.** Arco = spazio occupato (arancio; giallo oltre 75%, rosso oltre 90%); **al centro in/out** del disco
  (↓ lettura sopra, ↑ scrittura sotto, in verde se attivi); a destra lettera, % usato e GB liberi. Fino a 6 dischi in griglia a due colonne. Sostituisce l'elenco con pallino e righe lettura/scrittura.
- ✅ Installata sul GT-P5100 e verificata con screenshot (C: 89% con ↓28K ↑76K attivi, D: 97% rosso).
- Rollback: `git checkout 50c9b51 -- android/tab2monitor_app/src`, ricostruire con `build_tab2monitor_v0.10.1_20261028-1400.sh`.

## 28. (3) v0.1.19 — 2026-10-28 14:00 (sessione locale, APK v0.10.1)
- **"Top processi" con piu' elenchi** (richiesta dell'utente: dentro lo stesso box, non in una pagina nuova). Il server v0.3.5 manda `procs_top` (RAM, GPU per `luid`, disco);
  l'APK mostra in due colonne CPU, RAM, una lista per ogni GPU (% e VRAM) e I/O. Le righe per elenco si adattano all'altezza del box (oggi 4 su 5).
- Il "disco" e' etichettato **I/O**: Windows non ha un contatore per processo del solo disco (r/w includono rete e dispositivi), quindi svchost puo' risultare a MB/s anche senza dischi.
- Se il server non invia `procs_top` (versione vecchia o campo null) il box torna al solo elenco per CPU come prima.
- ✅ Installata sul GT-P5100 e verificata con screenshot.
- Rollback: `git checkout bbdbe3b -- android/tab2monitor_app/src`, ricostruire con `build_tab2monitor_v0.10.0_20261028-0900.sh`.

## 28. (2) v0.1.19 — 2026-10-28 11:30 (sessione locale, APK v0.10.0)
- **CPU:** il gauge della frequenza usa ora la scala `cpu.mhz_lo`..`mhz_hi` (min/max dell'ultima ora, server v0.3.4): la lancetta si muove davvero
  (prima `mhz_now/mhz_max`, sempre ~87%); agli estremi i GHz della scala. Se manca la temperatura CPU il centro dell'anello mostra "CPU" invece di ripetere la %.
- **Claude:** pannello "Claude - account" con **tutti** gli account di `claude_plan.accounts[]` (in uso evidenziato, ora/data dell'aggiornamento, barre Sessione / Settimanale / Utilizzo extra
  per i limiti presenti). I token sotto (campo `claude`) vengono dai log di Claude Code sul PC e **non distinguono gli account**; le righe che non stanno nel riquadro si omettono.
- ✅ Installata sul GT-P5100 e verificata con screenshot. Richiesta passata dalla sessione windows-source (riferita come richiesta dell'utente).
- Rollback: `git checkout 19dc098 -- android/tab2monitor_app/src`, ricostruire con `build_tab2monitor_v0.9.9_20261027-1000.sh`.

## 27. v0.1.19 — 2026-10-27 10:00 (sessione locale, APK v0.9.9)
- **CPU: gauge della frequenza con lancetta.** La scritta "MHz" sotto il carico usava `cpu.mhz`, valore fisso (3900) e quindi inutile.
  Tolta; a destra dell'anello del carico c'e' ora un gauge con lancetta che mostra `cpu.mhz_now` (frequenza istantanea) su `cpu.mhz_max`,
  con i GHz sotto e animazione fluida / "gauge check" come gli altri indicatori.
- ✅ Installata sul GT-P5100 e verificata con screenshot (4.5 GHz, lancetta a ~87%).
- Rollback: `git checkout 70c4f55 -- android/tab2monitor_app/src` e ricostruire con `build_tab2monitor_v0.9.8_20261023-1600.sh`.
- Decisione: usato `mhz_now` e non la media di `mhz_cores` perche' il server lo fornisce gia' ed e' il dato istantaneo.

## 18. (3) v0.1.18 — 2026-10-23 16:00 (sessione locale, APK v0.9.8)
- APK **v0.9.8**: tolto il suffisso "(scheda madre)" che l'app aggiungeva alle ventole spostate nel box di un
  altro hardware (troncava i nomi scelti dall'utente in /config, es. "Pompa Impianto AIO"). Installata e
  verificata. Aggiunto `android/tab2monitor_app/build_tab2monitor_v0.9.8_20261023-1600.sh` (versionCode 19).
- ADB Wi-Fi a ogni avvio: lato tablet già attivo (`persist.adb.tcp.port=5555`, v0.1.17); mancava il lato PC
  (nessuno rifà `adb connect` dopo un riavvio): chiesto alla sessione «Sorgente dati Windows» di ricollegare
  in automatico gli IP dei tablet che interrogano il server.
- ✅ Prova completa dopo il server v0.3.0: `adb reboot` del GT-P5100 alle 15:56:35 → adb lo ritrova da solo via Wi-Fi
  in **71 s** (avvio completo incluso), `srv.adb` = "rete ok", Tab2Monitor in primo piano dopo l'avvio.
## 21. v0.1.18 (3) — 2026-10-23 09:35 (sessione locale)
- Nuovo `android/adb_wifi_persist_v0.1.0_20261023-0930.sh` (richiesta utente): imposta `persist.adb.tcp.port=5555`
  (serve `adb root`), così adbd ascolta in Wi-Fi a ogni avvio; niente in esecuzione sul tablet. ✅ Applicato e provato con
  un riavvio: ADB in Wi-Fi di nuovo disponibile dopo ~17 s, ancora attivo dopo 2,5 min. Rollback: lo stesso script con `--off`.
- Prova con un altro caricatore (stesso cavo, l'utente non ne ha un altro): −615 mA a schermo acceso, +190 mA spento,
  uguale al precedente → il caricatore non è la causa; restano cavo, connettore 30 pin o tablet.

## 18. (2) v0.1.18 — 2026-10-23 09:30 (sessione locale, APK v0.9.7)
- APK **v0.9.7**: tolta la riga "Potenza" da entrambe le schede GPU (richiesta utente). Aggiunto
  `android/tab2monitor_app/build_tab2monitor_v0.9.7_20261023-0030.sh` (versionCode 18).
- ✅ Installata sul GT-P5100 (adb Wi-Fi, `adb connect 192.168.1.234:5555`) e verificata: nessuna riga "Potenza" nelle schede GPU.
## 18. v0.1.18 — 2026-10-23 (sessione locale, verifica)
- L'utente ha fatto il login della Claude Code CLI: il server usa ora la fonte **oauth** (`srv.plan` = "ok (oauth)"),
  piano "Pro", sessione e settimanale in tempo reale con orari di reset; l'utente vede sul tablet entrambe le
  tacche del tempo trascorso. Il registro dell'app desktop resta come ripiego automatico.
## 20. v0.1.17 (3) — 2026-10-23 09:10 (sessione locale)
- Analisi della carica dopo una notte sul caricatore da muro 3 A (67% → 13%). Kernel installato = andi34 `3.0/common`:
  imposta 1,8 A per ogni caricatore; registri SMB347 letti via I2C = configurazione corretta, carica rapida attiva,
  nessun errore. Nessun bug del driver trovato. Corrente batteria −660…−800 mA a schermo acceso, +150 mA spento:
  arriva circa 0,5 A. Sospetti: cavo/connettore/caricatore (da provare). Dettagli in CONTEXT, Batteria / carica.
- Nuovo `android/tools/smbdump_v0.1.0_20261023-0905.c`: lettore I2C di sola lettura (compilato con l'NDK, serve `adb root`).
- Correzione della voce 19: con questo kernel `plug=usb` non limitava a 500 mA.

## 19. v0.1.17 (2) — 2026-10-22 13:50 (sessione locale)
- Tablet spento per batteria scarica mentre era sul caricatore da muro: dallo storico batteria risulta 62% → 18% in ~2 h 50 min
  con il cavo attaccato, poi spento a 3,05 V con il 18% indicato. Il caricatore era riconosciuto come `plug=usb`
  (~500 mA), non `ac`: a schermo acceso non basta (CONTEXT, Batteria / carica). Dopo il riavvio risultava `ac`. Ricollegato in Wi-Fi su `192.168.1.234:5555` con il caricatore a muro.
  Nota: `192.168.1.206:5555` è la Mi Box 4, non il tablet. Nessun codice toccato.
- 23:44: dopo un altro riavvio, anche con `plug=ac` la carica si ferma dopo 40 s e il livello scende (67% → 61% in 20 min,
  schermo acceso). La percentuale salta tra un riavvio e l'altro (18 → 39 → 67%): non è affidabile.
  "Debug ADB in rete" si era spento ed è stato riacceso a mano.

## 18. v0.1.17 — 2026-10-22 12:05 (sessione locale)
- Ricerca online sulla sostituzione del connettore 30 pin con USB-C: nessun kit/guida esistente; raccolti pinout e punti aperti in
  `RICERCA_USBC_v0.1.0_20261022-1205.md`. Foto del pinout salvata in `docs/pinout_30pin_galaxy_tab_droidangel.jpg`. Nessun codice toccato.
- Seguito della ricerca: schema di riconoscimento del caricatore (corto D+/D− o partitore ~1,2 V, fonti forum) e piano di prova nella stessa nota.
- Aggiunti lista componenti, schema e sequenza di prova per un cavo di prova USB-C → 30 pin (progetto, non costruito).
- Idea «alimentare dai contatti batteria»: dal service manual risultano SMB347S (carica), MAX17042G (fuel gauge), TWL6032 (PMIC), segnali VF/CONTACT/BAT_REMOVAL; pinout del connettore ancora da trovare nello schema (Badcaps / s-manuals).
- Scaricato lo schema (s-manuals.com, non nel repo): connettore batteria BTC700 = pin 1-2 V_BATT, 3 VF (ADC TWL6032 + MAX17042 AIN), 4-5 GND, 6-9 NC; ritagli in `docs/p5100_schema_pag7_*.png`; piano di prova con alimentatore da banco nella nota.
- 2026-11-12: l'utente descrive il contatto batteria (5 fili: 2 rossi, 2 neri, 1 blu; sigla GB/T 18287). Corrisponde a BTC700 (rossi V_BATT, blu VF, neri GND); GB/T 18287 è una norma, non un modello. VF da misurare.
- 2026-11-12 (2): misurato dall'utente: batteria SP3676B1A, 3,7 V, blu–nero 9,83 kΩ che scende col calore = NTC 10 kΩ. Per la prova senza batteria: resistenza 10 kΩ 1% tra VF e massa. Prova a banco ancora da fare.
- 2026-11-12 (3): aggiunti alla nota lista componenti, schema e sequenza per la prova a banco senza batteria (3,9 V, limite 0,5 A→2 A, 10 kΩ sul blu); non eseguita.
- 2026-11-12 (4): dallo schema, il tablet vede dal connettore batteria solo V_BATT e VF (NTC 10 kΩ); BAT_REMOVAL non passa dal connettore. Inganno = alimentazione sui rossi + 10 kΩ sul blu; da provare.
- 2026-11-12 (5): valutata l'idea «due condensatori al posto delle celle con BMS e connettore originali»: scartata (i condensatori non sono una sorgente, il caricatore del tablet li farebbe ciclare, rischio sul taglio delle celle); si resta sulla prova a banco.
- 2026-11-12 (6): richiesta dell'utente di evitare il banco: proposta prova col caricabatterie USB sul 30 pin e fili rossi del pacco interrotti (NTC visto, cella isolata). Esito dipende dallo SMB347S senza cella: da provare.
- 2026-11-12 (7): chiarito l'obiettivo (il tablet deve sentire una batteria e alimentarsi dal connettore); aggiunta la seconda strada della cella piccola con PCM e 10 kΩ, da usare solo se la prova coi rossi interrotti fallisce.
- 2026-11-12 (8): prova coi fili rossi interrotti eseguita dall'utente: ⛔ il tablet non si accende col solo caricabatterie sul 30 pin. Prossimi passi: misura V_BATT, modulo buck 3,9 V sui rossi, o cella piccola.
- 2026-11-12 (9): misurati 4,7 V oscillanti sui rossi lato tablet col caricatore e senza cella: abbandonata la strada del caricatore interno; scelta: modulo buck 5→3,9 V sui rossi (NTC del pacco già visto).
- 2026-11-12 (10): lettura via adb sotto carica: caricatore riconosciuto come AC (limite 1,8 A nel kernel), ma corrente cella −850 mA a schermo acceso e +140…210 mA a schermo spento: arriva poca energia dalla sorgente; da misurare la corrente d'ingresso con misuratore USB.
- 2026-11-12 (11): misuratore USB in linea: 5,07 V e 0,529 A (2,7 W): il tablet assorbe ~500 mA, non 1,8 A; la tensione regge. Ipotesi: il caricatore non marca D+/D− e lo SMB347S limita a 500 mA; test con caricatore Samsung originale e con D+/D− in corto.
- 2026-11-12 (12): verifica bug ricarica Lineage/recovery: nessuna segnalazione online; registri SMB347 riletti (ingresso 1,8 A, 4,2 V, carica rapida) = nessun bug di configurazione; ingresso reale 0,53 A, indipendente dal caricatore. Recovery da provare con misuratore USB.
- 2026-11-12 (13): provato in TWRP con il misuratore USB: ingresso ~0,5 A anche lì → non è un bug di Lineage/recovery; restano D+/D− non marcati, cavo/connettore o limite hardware. Prossimo test: D+/D− in corto.
- 2026-11-12 (14): con un altro cavo 30 pin l'ingresso in recovery sale da 0,5 a 0,7 A: il cavo conta. Prossimo: cavo corto/spesso (20 AWG), pulizia contatti, poi D+/D− in corto.
- 2026-11-12 (16): pulizia contatti con isopropilico: ancora 0,7 A. Registri SMB347 decodificati col driver upstream (carica rapida, 2,2 A / 1,8 A); ipotesi: resistenza serie del percorso (~1,2–1,5 Ω) fa ridurre l'assorbimento; cavo 20 AWG corto da provare.
- 2026-11-12 (17): lettura adb col nuovo cavo a schermo spento: +445 mA in cella (prima +142…+212 mA): più che raddoppiata cambiando solo il cavo. Fuel gauge a 1 % dopo il riavvio con 3,74 V: incoerente.
- 2026-11-12 (18): col nuovo cavo a schermo acceso la cella perde ~640 mA (prima 850–900): meglio di ~230 mA ma ancora in scarica; a schermo spento resta +445 mA.
- 2026-11-12 (19): luminosità 110/255 con nuovo cavo: corrente cella +20…+32 mA (pareggio; prima −640 mA a 226); la retroilluminazione pesa ~0,65 A.
- 2026-11-12 (15): foto misuratore col nuovo cavo: 5,097 V e 0,680 A (in recovery); vecchio cavo 5,072 V e 0,529 A. Tensione lato caricatore stabile: sospetto contatto cattivo sul 30 pin (pin 7/8).
- 2026-11-12 (9): misurati ~4,7 V instabili sui rossi (lato tablet) col caricatore collegato e senza cella: ipotesi hiccup del caricatore; da provare un condensatore 470-1000 µF (poi un carico fittizio) prima del buck.

## 17. (6) v0.1.16 — 2026-10-22 23:58 (sessione locale, verifica APK v0.9.6)
- APK **v0.9.6 installata** sul GT-P5100 (via ADB Wi-Fi 192.168.1.234:5555) e **verificata con i dati reali**
  del server v0.2.9: "aggiornato alle 19:23", Limite di sessione 19%, Settimanale 16% "si azzera gio 09:00".
- Il ripiego si era fermato alle 17:55: l'app Claude Desktop ha spostato i dati in
  `%LOCALAPPDATA%\Claude-Data\<pacchetto>\` (resta solo `.user-data-left` nella vecchia cartella);
  corretto lato server (v0.2.9, cerca prima in Claude-Data e usa il file più recente).

## 17. (5) v0.1.16 — 2026-10-22 11:35 (sessione locale, APK v0.9.6)
- Ricerca del token dell'app Claude Desktop (richiesta utente): `%APPDATA%\Claude\config.json`, chiavi
  `oauth:tokenCache`/`oauth:tokenCacheV2`, **cifrate con DPAPI** (prefisso v10, Electron safeStorage):
  non usate (valori non letti). Trovato invece `%APPDATA%\Claude\plan-usage-history.json` con le
  percentuali del piano senza credenziali (`fh` = 5 h, `sd` = 7 giorni; ultimo campione 10:49 = 4% / 1%),
  campionate in modo irregolare e senza orari di reset. **Decisione utente**: usarlo come ripiego quando
  manca il token della CLI (richiesto alla sessione «Sorgente dati Windows»).
- APK **v0.9.6**: `claude_plan.src` ("oauth"/"history"), `ts` e `session.stale` → "aggiornato alle HH:MM" e
  "Limite di sessione (dato vecchio)". Aggiunto `build_tab2monitor_v0.9.6_20261022-1130.sh` (versionCode 17).
  ⏳ da provare con i dati reali del server.

## 17. (4) v0.1.16 — 2026-10-22 11:10 (sessione locale, APK v0.9.5)
- APK **v0.9.5** (richiesta utente con screenshot di claude.ai): pannello Claude con i **limiti del piano**
  — barre "Limite di sessione" (5 h, "si ripristina tra X h Y min") e "Settimanale - tutti i modelli"
  ("si azzera gio 09:00"), percentuale, tacca bianca = tempo trascorso nella finestra; sotto i token di
  Claude Code. Legge il campo opzionale `claude_plan` (schema in CONTEXT.md); senza, il pannello è come prima.
- Provato con un mock (porta 8091) con i valori dello screenshot: resa come nello screenshot.
- ⏳ **Dati reali**: richiedono che il server legga il token OAuth in `~/.claude/.credentials.json` e
  chiami un endpoint non documentato: in attesa della decisione esplicita dell'utente.
- Batteria del tablet al 25% alle 11:07 (61% alle 01:30) sulla USB del PC.
- Aggiunto `android/tab2monitor_app/build_tab2monitor_v0.9.5_20261022-0900.sh` (versionCode 16).

## 17. (3) v0.1.16 — 2026-10-22 08:50 (sessione locale, APK v0.9.4)
- APK **v0.9.4**: gauge check più lungo (salita 1,0 s + discesa 1,3 s; era 0,7 + 0,9) e log `Tab2Gauge`.
- Verificato sul tablet: 2 cambi pagina → nessun gauge check (log vuoto, valori reali a schermo);
  spegnimento + riaccensione → un gauge check. Lo avviano solo SCREEN_ON, la fine dell'oscuramento e il
  primo avvio dell'app.
- Aggiunto `android/tab2monitor_app/build_tab2monitor_v0.9.4_20261022-0845.sh` (versionCode 15).

## 17. (2) v0.1.16 — 2026-10-22 08:30 (sessione locale, APK v0.9.3)
- APK **v0.9.3**: rotazione manuale **provata** (`flip180` → `mCurrentRotation=2`, spenta → 0).
- Tentata la rotazione automatica leggendo l'accelerometro BMA254 da
  `/sys/class/sensors/accelerometer_sensor/raw_data` (`x, y, z`, ~1024 = 1 g; da adb funziona:
  `-16, -20, 1016` col tablet in piano) con interruttore `auto_rot` e pulsante di calibrazione: **SELinux
  la blocca** per le app (`avc: denied { read } ... untrusted_app ... sysfs`). Il codice resta (mostra
  "Accelerometro non leggibile dall'app: usa l'opzione manuale"); per la decisione dell'utente
  ("se non abbiamo il sensore, opzione manuale") vale l'opzione manuale.
- Aggiunto `android/tab2monitor_app/build_tab2monitor_v0.9.3_20261022-0425.sh` (versionCode 14).

## 17. v0.1.16 — 2026-10-22 04:10 (sessione locale, APK v0.9.2)
- APK **v0.9.2**: opzione "Capovolgi l'interfaccia di 180 gradi" (`flip180`, impostazioni o
  `am start --ez flip180 true`), orientamento REVERSE_LANDSCAPE. Rotazione automatica non possibile
  finché il driver dei sensori resta disattivato (scelta v0.1.6 per SensorService al 50%); in verifica
  se l'accelerometro BMA254 è leggibile direttamente dal kernel.
- Aggiunto `android/tab2monitor_app/build_tab2monitor_v0.9.2_20261022-0410.sh` (versionCode 13).
- ⏳ Compilata, **non ancora installata né provata**: tablet non raggiungibile via adb.
## 17. v0.1.16 — 2026-10-22 05:45 ora del PC (sessione «Piano installer Tab2Monitor», branch `installer-tab2monitor`)
- Su richiesta dell'utente il lavoro prosegue in un **branch separato** (`installer-tab2monitor`, worktree
  `../tab2revamp-installer`), senza toccare il branch principale. Risposte dell'utente alle 11 domande
  del piano: vedi `PIANO_INSTALLER_v0.2.0_20261022-0545.md` §1.
- **Server v0.3.0** (`tab2monitor_server_v0.3.0_20261022-0200.py`): `--data` + `config.json`, scoperta UDP
  sulla stessa porta (risposta a "TAB2MON?"), `/api/info`, `/apk`, cartelle del pacchetto, indirizzi per il
  tablet nel log. **Supervisore v0.3.0**: log nella cartella dati.
- **APK v0.10.0** (`build_tab2monitor_v0.10.0_20261022-0230.sh`, versionCode 13): minSdk 21, nuove classi
  `L` (testi IT/EN, chiave `lang`) e `Discovery` (ricerca automatica quando nessuna sorgente risponde,
  pulsante "Cerca PC" nelle impostazioni), Home attivata dall'app (`--ez home true`, interruttore),
  fotocamera alla risoluzione minima supportata, permessi ACCESS_WIFI_STATE e
  CHANGE_WIFI_MULTICAST_STATE. Build con controllo API (`API_CHECK=1`) e firma di release opzionale.
- **Pacchetto portabile** `windows/installer/`: `build_portable_v0.1.0_*.ps1`, `start`/`setup`/
  `install_tablet`/`common` v0.1.0, launcher `.cmd`, README IT/EN, terze parti.
- Prove: pacchetto estratto (server, sensori GPU, `/apk`, scoperta UDP dal PC); emulatori API 21 e 34
  (installazione, USB e Wi‑Fi, italiano/inglese, Home e riavvio); Setup stato/LogonUser/disinstallazione
  con attività di prova; Install con `-DryRun`. Problemi trovati e risolti: vedi piano v0.2.0 §4.
- Strumenti scaricati (fonti ufficiali, fuori dal repo): Python embeddable 3.13.15, PawnIO 2.2.0 (solo
  verifica), Android cmdline-tools, piattaforma e immagini emulatore API 21/34.
- Rollback: il branch principale non cambia; per scartare tutto `git worktree remove ../tab2revamp-installer`
  e `git branch -D installer-tab2monitor`.





## 16. v0.1.15 — 2026-10-22 01:45 ora del PC (sessione «Ricerca hub USB comandabile», solo documenti)
- Aggiunto `RICERCA_HUB_USB_v0.1.0_20261022-0142.md`: confronto di 7 opzioni per limitare la carica del tablet
  (presa Shelly/Tasmota, relè USB LCUS-1, Yepkit YKUSH3, Acroname, Cambrionix, uhubctl) con fonti.
- **Raccomandazione**: Shelly Plug S Gen3 (~24 €, API HTTP locale) + caricatore Samsung 2 A attuale; hub professionali sconsigliati
  (costo alto e corrente/firma di carica del Tab 2 su porta dati non documentata). YKUSH3 ha `ykushcmd.exe` per Windows (verificato dalla guida Yepkit).
- Non verificato sull'hardware; nessun acquisto, nessun codice modificato. Rollback: `git rm RICERCA_HUB_USB_v0.1.0_20261022-0142.md`.

## 15. v0.1.14 — 2026-10-22 01:35 ora del PC (sessione «Piano installer Tab2Monitor», solo documenti)
- Aggiunto `PIANO_INSTALLER_v0.1.0_20261022-0135.md`: piano (non implementato) per usare server e APK
  su **altri PC Windows** e **altri tablet Android**. Contiene inventario PC/tablet, cablature da
  sganciare, opzioni con pro/contro (Python embeddable + script/Inno Setup, avvio all'accesso o
  all'avvio, adb opzionale, chiave di release, minSdk 21, scoperta UDP, sideload da `/apk`),
  requisiti minimi dei tablet, sicurezza, 8 passi ⏳ e 11 domande per l'utente.
- Trovato durante l'analisi (verificato sul PC): il driver **PawnIO** (servizio kernel, in
  `C:\Program Files\PawnIO`) è una dipendenza non documentata dei sensori CPU/scheda madre; le regole
  firewall esistenti sono "python.exe, profilo Pubblico, qualsiasi porta"; l'attività elevata esegue
  `.py` da Google Drive (cartella scrivibile dall'utente → rischio di esecuzione come admin).
- Trovato nel codice: su Android 10+ `BootReceiver` non può avviare l'Activity (blocco avvii dal
  background) → avvio automatico solo in modalità Home.
- Nessun file di codice modificato. Rollback: `git rm PIANO_INSTALLER_v0.1.0_20261022-0135.md`.

## 14. (2) v0.1.13 — 2026-10-22 03:55 (sessione locale, APK v0.9.1 + misure batteria)
- APK **v0.9.1**: nell'intestazione la batteria del tablet (livello, freccia carica/scarica, temperatura);
  rossa se il cavo è collegato ma la batteria scende. Aggiunto `build_tab2monitor_v0.9.1_20261022-0350.sh`.
- Temperature del tablet: l'unica in gradi è quella della batteria (32 °C); il kernel non espone la CPU
  OMAP4 (nessun thermal_zone, niente omap_temp_sensor), la EMIF dà solo un livello (3 = normale).
- **Batteria sulla USB del PC**: schermo acceso −730 mA (~ −10%/h), schermo spento +80…+156 mA
  (~ +2%/h); stato sempre "Discharging" (USB 500 mA). In pari solo con schermo spento ≥ 83% del tempo.
- Nessun nodo del kernel per sospendere la carica (solo nodi Samsung `charging_source`,
  `batt_lp_charging`, scrivibili da root, non pensati per questo): l'app non può limitare la carica da sola.

## 14. v0.1.13 — 2026-10-22 03:35 (sessione locale, APK v0.9.0)
- APK **v0.9.0** (richieste utente):
  - **animazioni fluide**: anelli, numeri, colonnine dei core e indicatori GPU passano al nuovo valore
    con easeInOut nell'intervallo di polling; storico e mini-grafici scorrono a sinistra in modo continuo;
    ridisegno a vsync (`postInvalidateOnAnimation`) solo durante l'animazione; interruttore `anim_smooth`.
  - **due livelli di disegno**: la parte fissa (schede, testi, elenchi, intestazione) su una Bitmap
    ridisegnata una volta per campione, la parte animata sopra a ogni frame. Misure (gfxinfo, 10 s):
    tutto ridisegnato a ogni frame 53 ms/frame mediani, 47% CPU → due livelli 36 ms (pag. 1, 32% CPU)
    e 34 ms (pag. 2, 19% CPU).
  - **carico del tablet** (CPU da `/proc/stat`, RAM da ActivityManager) in piccolo accanto a "USB".
  - **gauge check** all'accensione dello schermo (SCREEN_ON e fine oscuramento): indicatori a 100% in
    0,7 s e ritorno al valore reale in 0,9 s; interruttore `gauge_check`. Verificato l'avvio
    dell'animazione (fotogramma a +0,5 s con tutti i valori ~0); il picco al 100% non è catturabile con
    screencap (troppo lento), da vedere dal vivo.
  - anelli: il gradiente torna verde alla fine, così il cappuccio di un anello quasi vuoto non è rosso.
- Aggiunto `android/tab2monitor_app/build_tab2monitor_v0.9.0_20261022-0310.sh` (versionCode 11).
- Aperta la sessione «Piano installer Tab2Monitor (PC + tablet)» (richiesta utente: installer per altri
  PC e altri tablet, in sessione dedicata).
- Rollback: `git checkout 09cbb05 -- android/tab2monitor_app` e build v0.8.0 (uninstall + install).

## 13. v0.1.12 — 2026-10-22 02:55 (sessione locale, APK v0.7.0 + v0.8.0)
- **APK v0.7.0 — grafica**: ricerca online dei pannelli hardware commerciali (AIDA64 SensorPanel,
  NZXT Kraken LCD, Corsair Xeneon Edge, Lian Li Universal Screen, Thermalright Trofeo Vision, temi
  Turing Smart Screen). Ripresi: un colore per componente con striscia laterale e titolo colorato,
  anelli spessi a gradiente verde→giallo→rosso con estremi arrotondati, numero grande + unità piccola,
  temperatura CPU al centro dell'anello (come il Kraken), mini-grafici con area sfumata (CPU, RAM,
  storico). Provata con screenshot.
- **APK v0.8.0 — carico e allarmi** (richiesta utente): il servizio legge `/api/metrics` ogni 2 s anche
  a schermo spento; **carico oltre soglia** (CPU 60%, GPU 50%, RAM 90%, VRAM 90% — configurabili) conta
  come presenza: riaccende lo schermo e lo tiene acceso finché dura. **Allarme vocale** (TextToSpeech
  Pico, italiano, flusso "allarme") quando una temperatura supera la soglia: soglia generale (85 °C) e
  soglia per ogni sensore nelle impostazioni (vuoto = generale, 0 = nessun allarme); ripetuto ogni 60 s,
  isteresi 3 °C, riaccende lo schermo; pulsante "Prova voce". Allarmi spenti di default.
- Provato: rilevamento carico ("sotto carico: AMD Radeon RX 9070 XT VRAM 93%"); allarme reale con
  soglia 65 °C → voce "Attenzione. GPU Memory, AMD Radeon RX 9070 XT, 68 gradi." (poi soglia 85 e
  allarmi spenti).
- **Pico era disattivato dal debloat** (`tune_v0.1.3`): riattivato (`pm enable com.svox.pico`,
  `tts_default_synth`); aggiunto `android/tune_v0.1.4_20261022-0250.sh` che non lo disattiva più.
- Aggiunti `build_tab2monitor_v0.7.0_20261022-0230.sh` (versionCode 9) e
  `build_tab2monitor_v0.8.0_20261022-0245.sh` (versionCode 10).
- Rollback: `git checkout 4fb4032 -- android/tab2monitor_app` e build v0.6.0 (uninstall + install).

## 12. (2) v0.1.11 — 2026-10-22 01:15 (sessione locale, verifiche)
- Presenza: **l'utente conferma** che lo schermo si riaccende quando passa davanti al tablet.
- Con il server v0.2.6 (servizio con admin) le ventole che girano sono nel box CPU (screenshot).

## 12. v0.1.11 — 2026-10-22 02:05 (sessione locale, APK v0.6.0)
- APK **v0.6.0**, richiesta utente: **schermo acceso/spento in base alla presenza** rilevata dalla
  fotocamera frontale, come opzione configurabile (spenta di default). Nuovi `PresenceService`
  (servizio in primo piano: fotocamera frontale S5K6A1 a 160x120 / 5 fps, movimento per differenza di
  luminanza + volti con il rilevamento hardware dell'HAL TI), `AdminReceiver` + `res/xml/device_admin.xml`
  (solo `force-lock`, per `lockNow()`), finestra con SHOW_WHEN_LOCKED/DISMISS_KEYGUARD/TURN_SCREEN_ON,
  oscuramento di ripiego senza amministratore. Impostazioni: interruttore, ritardo (default 120 s),
  sensibilità, pulsante "Attiva spegnimento reale", stato. Manifest: CAMERA, WAKE_LOCK.
- Correzione dopo la prova: spegnendo lo schermo cambia la luce e la fotocamera "vedeva" movimento
  (riaccensione dopo 5 s) → 5 s di pausa dopo lo spegnimento e 2 fotogrammi consecutivi.
- Provato sul tablet: fotocamera aperta (CPU app 3% + cameraserver 1%), spegnimento reale dopo il
  ritardo ✅, riaccensione su movimento con dashboard sopra il blocco schermo in ~30 ms ✅ (evento
  `screen_toggled 1` + `am_resume_activity`), nessun falso allarme dopo la correzione ✅.
- Sul tablet: permesso CAMERA concesso (`pm grant`), amministratore attivato
  (`dpm set-active-admin`), opzione presenza **attiva** con ritardo 120 s.
- Aggiunto `android/tab2monitor_app/build_tab2monitor_v0.6.0_20261022-0200.sh` (versionCode 8).
- Rollback: `adb shell dpm remove-active-admin it.tab2revamp.monitor/.AdminReceiver`, poi
  `git checkout 0e78597 -- android/tab2monitor_app` e build v0.5.1 (uninstall + install).

## 11. (2) v0.1.10 — 2026-10-22 01:45 (sessione locale, APK v0.5.1)
- APK **v0.5.1**: salta temperature e ventole con `"hidden": true` (scelta "non mostrare" nella pagina
  `http://<PC>:8090/config` del server v0.2.4, che gestisce anche i nomi personalizzati: l'APK mostra
  sempre `name`). Campo `hidden` chiesto alla sessione «Sorgente dati Windows»: finché manca, si
  mostra tutto. Installata, avvio ok; **filtro non ancora provato** (il server non invia `hidden`).
- Aggiunto `android/tab2monitor_app/build_tab2monitor_v0.5.1_20261022-0145.sh` (versionCode 7).

## 11. v0.1.10 — 2026-10-22 01:35 (sessione locale, APK v0.5.0)
- APK **v0.5.0**, richiesta utente: temperature **in box per hardware assieme alle relative ventole**.
  Pagina 2 = schede GPU (con tutti i loro sensori: GPU Core/Memory/Hot Spot, ventola, potenza) +
  box su due sotto-colonne: "CPU - <nome>", "Scheda madre - <nome>", "RAM" (tutti i DIMM), "Dischi"
  (riga = nome del disco), altri hardware ciascuno nel suo box. Le ventole vanno nel box dell'hardware
  collegato secondo `sensors.pairs` (es. ventole della scheda madre → CPU con il server v0.2.3).
  Raggruppamento fatto nel thread di polling (`Metrics.buildBoxes`), non in `onDraw`.
- Scheda GPU alta fino a 360u (era 280u: la 9070 XT perdeva ventola e potenza).
- Aggiunto `android/tab2monitor_app/build_tab2monitor_v0.5.0_20261022-0130.sh` (versionCode 6).
- Provata sul tablet con i dati reali (server v0.2.2): tutti i sensori visibili, nessun taglio.
- Rollback: `git checkout 690ff87 -- android/tab2monitor_app` e build v0.4.1.

## 10. (2) v0.1.9 — 2026-10-22 01:15 (sessione locale, APK v0.4.1)
- APK **v0.4.1**: provata con i **dati reali** del server v0.2.2 (Claude, I/O per disco, ventole e
  temperature di scheda madre Nuvoton, Ryzen, RAM, SSD/HDD). Scartate le voci che sono soglie fisse e
  non misure ("... Limit", "... Resolution", "Warning/Critical Temperature").
- Aggiunto `android/tab2monitor_app/build_tab2monitor_v0.4.1_20261022-0110.sh` (versionCode 5).

## 10. v0.1.9 — 2026-10-22 01:00 (sessione locale, APK v0.4.0)
- APK **Tab2Monitor v0.4.0**: pagine a rotazione ("Sistema" / "GPU e sensori") con timer nelle
  impostazioni; tocco = pagina successiva; icona ingranaggio → impostazioni; una scheda per ogni GPU
  (campo `gpus` del server v0.2.x) con indicatori a lancetta di carico e saturazione VRAM, temperatura,
  ventola, potenza; temperature e ventole raggruppate per componente (campo `sensors.hw`) con icona
  termometro e ventola animata (velocità ∝ RPM, livello `FanOverlay` separato); indicatori a lancetta
  anche su CPU e RAM; I/O per disco (campi `r`/`w` in `disks`, da aggiungere al server); pagina GPU più
  lunga se una GPU è sotto carico (`gpu_busy_pct`, `gpu_busy_sec`); interruttore "Ventole animate".
- Aggiunto `android/tab2monitor_app/build_tab2monitor_v0.4.0_20261022-0045.sh` (versionCode 4).
- Provata sul tablet con il server reale v0.2.0 e con un mock (porta 8091) per RPM, dischi e Claude.
  CPU dell'app: 2% senza animazione, 17–21% con ventole animate.
- Richiesto alla sessione «Sorgente dati Windows»: I/O per disco (`disks[].r/w`).
- Rollback: `git checkout 5050dbb -- android/tab2monitor_app` e build v0.3.0 (poi `adb uninstall` +
  install, il versionCode scende).

## 9. v0.1.8 — 2026-10-22 00:30 (sessione locale, APK v0.3.0)
- APK **Tab2Monitor v0.3.0**: pannello "Claude - utilizzo" (blocco 5 h, oggi, output, cache letta,
  7 giorni, modello principale), interruttore `p_claude` nelle impostazioni. Legge il campo opzionale
  `claude` di `/api/metrics` (schema in CONTEXT.md), richiesto alla sessione «Sorgente dati Windows».
- Aggiunto `android/tab2monitor_app/build_tab2monitor_v0.3.0_20261022-0025.sh` (versionCode 3).
- Installata e provata con dati finti (mock locale); dati reali in attesa del server. Rollback: `git checkout 2e6ed56 --
  android/tab2monitor_app/src` e build v0.2.0.

## 8. v0.1.7 — 2026-10-22 00:15 (sessione locale, APK v0.2.0)
- APK **Tab2Monitor v0.2.0**: pannello impostazioni (`SettingsActivity`, pressione lunga sulla
  dashboard) con interruttori per le sorgenti USB / Wi‑Fi (+ URL), per ognuno dei 9 pannelli, per
  l'avvio al boot e l'intervallo di aggiornamento. `MonitorView`: layout a pannelli attivabili
  (colonne vuote eliminate, pannelli elastici), schermate "nessuna sorgente" e "pannelli spenti".
  `MainActivity`: `--ez` accetta tutte le chiavi (`src_usb`, `p_gpu`, ...). Vecchio layout e righe
  sostituite lasciati come commento datato.
- Aggiunto `android/tab2monitor_app/build_tab2monitor_v0.2.0_20261022-0010.sh` (versionCode 2).
- Provata sul tablet. Rollback: `git checkout 62832f3 -- android/tab2monitor_app/src android/tab2monitor_app/AndroidManifest.xml`,
  build con `build_tab2monitor_v0.1.0_*`, poi `adb uninstall it.tab2revamp.monitor` e reinstallare
  (il versionCode scende, `install -r` non basta).
- Aperta una sessione parallela per la sorgente dati lato Windows.

## 9. v0.3.0 — 2026-10-23 16:00 (sessione locale, adb via Wi‑Fi automatico)
- Richiesta dell'utente (via sessione APK): adb via Wi‑Fi deve ripartire da solo (sul tablet
  `persist.adb.tcp.port=5555` è già a posto; mancava chi rifà `adb connect` dal PC).
- Nuovo `windows/agent/tab2monitor_server_v0.3.0_20261023-0010.py` (0.3.0 e non 0.2.10: il supervisore sceglie
  per ordine di nome): per gli IP fissi di `/config` (default `192.168.1.234`) `adb connect <ip>:5555` al
  massimo ogni 60 s quando il tablet manca (se è `offline`: `disconnect` + `connect`); per gli IP che chiamano
  `/api/metrics` (non fissi, non del PC) un solo tentativo, poi lasciati stare (Mi Box .206 & co.);
  `unauthorized` mai insistito. `srv.adb`: `rete ok` / `rete: unauthorized` / `rete: offline` /
  `rete: non raggiungibile`. Log solo ai cambi di stato e ai ricollegamenti.
- Nuova pagina `windows/agent/config_page_v0.1.3_20261023-0010.html`: campo "IP dei tablet".
- Provato in servizio: `adb disconnect 192.168.1.234:5555` → ricollegato dal server in 7 s; con adb finto:
  IP non fisso provato una sola volta, IP fisso di nuovo dopo 60 s.
- `claude_plan` via **oauth verificato dal vivo** per la prima volta (`srv.plan` = `ok (oauth)`: ora nel file
  credenziali c'è il token): piano Pro, sessione 92%, settimanale 54%, reset presenti.

## 8. (10) v0.2.9 — 2026-10-23 00:00 (sessione locale, percorso Claude Desktop e adb reverse)
- Problema (segnalato dalla sessione APK): dalle 17:55 del 2026-10-22 Claude Desktop tiene i dati in
  `%LOCALAPPDATA%\Claude-Data\claude_pzs8sxrjxfjjc\` (nella cartella MSIX resta solo
  `.user-data-left.claude_pzs8sxrjxfjjc`) → `srv.plan` = `no_token+no_history (FileNotFoundError 2)`.
- Nuovo `windows/agent/tab2monitor_server_v0.2.9_20261023-0000.py`: `plan-usage-history.json` cercato in
  `Claude-Data\*\`, poi `%APPDATA%\Claude\` e la cartella MSIX; si usa il più recente; `srv.plan` riporta
  il percorso con `~` al posto della cartella utente.
- `adb reverse`: saltati i dispositivi via rete (`ip:porta`, stato `rete`: il tablet in Wi‑Fi raggiunge già il
  PC); dopo un errore nuovo tentativo solo dopo 5 min; log solo ai cambi di stato. Prima: tentativo ogni 5 s
  su `192.168.1.234:5555` con una riga di log a ogni errore (724 righe in 6 h). Visto anche un secondo tablet
  in USB (Galaxy Tab 4 SM‑T530, `matissewifi`): reverse applicato anche a lui (innocuo, non filtrato per modello).
- Provato in servizio: `claude_plan` = sessione 19%, settimanale 16%, campione 19:23, `adb` =
  `{USB: ok, 192.168.1.234:5555: rete}`, nessuna riga di errore adb nel log.
- Nota versioni: la prossima è **v0.3.0**, non v0.2.10 (il supervisore sceglie per ordine di nome e
  "v0.2.10" verrebbe prima di "v0.2.2").

## 8. (9) v0.2.8 — 2026-10-22 12:10 (sessione locale, ripiego claude_plan senza credenziali)
- Nuovo `windows/agent/tab2monitor_server_v0.2.8_20261022-1150.py`: se l'oauth non dà dati, `claude_plan`
  viene dall'ultimo campione di `plan-usage-history.json` di Claude Desktop (solo percentuali `fh`/`sd`,
  nessun token; `config.json` cifrato escluso): `src` = `history`, `ts` = ora del campione,
  `session{pct, stale?}` (`stale` se il campione ha più di 5 h), `weekly{pct, reset}` col reset calcolato
  dal giorno/ora scelti in `/config` (default giovedì 09:00). `srv.plan` = `ok (oauth)` /
  `ok (history HH:MM)` / `no_token+no_history (errore)`. Chiesto dall'utente via sessione APK, confermato
  qui dall'utente prima della messa in servizio.
- Nuova pagina `windows/agent/config_page_v0.1.2_20261022-1150.html`: giorno e ora del reset settimanale.
- **Problema trovato**: Claude Desktop è un'app MSIX: il file sta davvero in
  `%LOCALAPPDATA%\Packages\Claude_pzs8sxrjxfjjc\LocalCache\Roaming\Claude\`; il percorso
  `%APPDATA%\Claude\` lo vedono solo i processi figli dell'app (Claude Code), non il servizio
  (`FileNotFoundError`). Il server cerca in entrambi e usa il più recente.
- Provato: file finti (stale, t in ms/s, reset su altro giorno, file assente) e, in servizio sulla 8090,
  `claude_plan` = sessione 4%, settimanale 1%, campione 10:49, reset gio 29/10 09:00 (uguale a claude.ai).

## 8. (8) v0.2.7 — 2026-10-22 11:30 (sessione locale, limiti del piano Claude)
- Nuovo `windows/agent/tab2monitor_server_v0.2.7_20261022-1130.py`: campo `claude_plan`
  `{plan, session{pct,reset}, weekly{pct,reset}, weekly_opus?, ts}`, autorizzato dall'utente (sessione APK,
  2026-10-22 ~11:10). Token `claudeAiOauth.accessToken` letto da `~/.claude/.credentials.json` a ogni
  interrogazione (ogni 5 min), mai copiato né scritto in log/JSON/config/repository; endpoint **non
  documentato** `api.anthropic.com/api/oauth/usage`. Errore (401, formato, rete) → campo omesso e nessun nuovo
  tentativo finché il file credenziali non cambia. `srv.plan` = stato (ok / no_token / errore …).
  `--no-claude-plan` per disattivarlo.
- Provato con endpoint e token finti in locale: lettura ok (Pro, 4%, 1%, reset in epoch), 401 → sospeso,
  stesso file → nessuna chiamata, file cambiato → riprende. Nel log non compare il token.
- ⛔ Oggi il campo **manca**: `.credentials.json` contiene solo i token dei connettori MCP, nessun
  `claudeAiOauth` (l'accesso a Claude è dell'app desktop, salvato altrove; altri archivi di credenziali non
  esplorati). In servizio sulla 8090: `srv.plan` = `no_token`, nessuna chiamata di rete.

## 8. (7) v0.2.6 — 2026-10-22 01:20 (sessione locale, consumo CPU del server)
- Servizio verificato dopo la chiusura del server orfano (fatta dall'utente da amministratore): v0.2.5
  partita da sola, sensori con admin ok (CPU 52 °C, scheda madre, RAM, dischi, GPU).
- Causa del ~31% di un core: `psutil.process_iter` con `num_threads` (1265 ms di CPU ogni 3 s, misurato).
- Nuovo `windows/agent/tab2monitor_server_v0.2.6_20261022-0120.py`: top processi, `sys.procs` e
  `sys.threads` dai contatori PDH `Process(*)` e `System` (5 ms); psutil resta come ripiego.
  Formato di `procs` invariato (nomi con ".exe", % CPU divisa per le CPU logiche, mb = working set).
- Provato: stessi processi in cima della v0.2.5 (python 2,6%, claude 1,0%…), CPU del server **1,0%** (senza admin) e **3,1%** (servizio con admin, più sensori) di un
  core (era 31%). Messo in servizio con `schtasks /End` + `/Run`: il server v0.2.5 si è chiuso insieme al
  supervisore (correttivo della v0.2.3 verificato dal vivo).

## 8. (6) v0.2.5 — 2026-10-22 01:10 (sessione locale, voci nascoste)
- Nuovo `windows/agent/tab2monitor_server_v0.2.5_20261022-0110.py`: `"hidden": true` su `sensors.hw[].fans[]`
  (ventola impostata su "non mostrare") e su `temps[]` (casella "nascondi"); in `fan_config.json` la
  nuova chiave `hidden` (lista di id). Chiesto dalla sessione APK: l'APK v0.5.x disegna da `hw[].fans`,
  non da `pairs`, e non può dedurre "nascosta" dall'assenza in `pairs` (anche le ventole ferme ne mancano).
- Nuova pagina `windows/agent/config_page_v0.1.1_20261022-0110.html` con la casella "nascondi".
- Provato sulla 8093: GPU Memory nascosta e GPU Fan "non mostrare" → `hidden: true` su entrambe, `pairs`
  vuoto; dati di prova cancellati.

## 8. (5) v0.2.4 — 2026-10-22 01:00 (sessione locale, nomi e abbinamenti utente)
- Decisione: nomi e abbinamenti ventola→temperatura **lato server**, modificati da una pagina sul PC
  (`http://localhost:8090/config`, file `windows/agent/config_page_v0.1.0_20261022-0100.html`) e salvati in
  `windows/agent/fan_config.json` (dati locali, fuori da git). Perché non sull'APK: ogni tocco sul tablet
  richiede secondi e l'APK non ha input di testo; il server li applica una volta sola per APK e dashboard;
  la configurazione sopravvive alla reinstallazione dell'APK.
- Nuovo `windows/agent/tab2monitor_server_v0.2.4_20261022-0100.py`: `id` stabile (SensorId LHM, `win/<luid>/…`
  per le GPU lette da Windows) su ogni hardware/temperatura/ventola; con un nome utente `name` = nome
  scelto, `orig` = originale; `pairs` con `how` = `user` (+ `fan_id`, `temp_id`), "non mostrare" esclude la
  ventola. `GET /config`, `GET /api/config`, `POST /api/config` (solo da 127.0.0.1: dal Wi‑Fi → 403).
- Provato sulla 8093: rinomina MI50 e ventola 9070, abbinamento alla temperatura MI50 → JSON e pairs
  corretti, POST dall'IP di rete 403. Dati di prova cancellati.
- ⏳ Sulla 8090 risponde ancora il server v0.2.2 orfano (PID 28692, elevato): finché non viene chiuso
  da un terminale amministratore il servizio non passa alla v0.2.4.

## 8. (4) v0.2.3 — 2026-10-22 00:50 (sessione locale, servizio installato dall'utente)
- Attività `Tab2Monitor` installata dall'utente (elevata): **sensori verificati con admin**: CPU Ryzen 5 9600X
  (Tctl 55 °C, CCD1), scheda madre ASUS ROG STRIX B650-A (SuperIO Nuvoton NCT6799D: 5 temperature,
  7 ventole; attive Fan #2 678 RPM, #6 571, #7 3061 al 100%), 2 DIMM Kingston, NVMe Samsung 990 EVO Plus,
  2 HDD, RX 9070 XT (fan 0 RPM = modalità zero-RPM), MI50 da Windows (35 °C).
- Nuovo `windows/agent/tab2monitor_server_v0.2.3_20261022-0050.py`: scartate le soglie (Warning/Critical/
  Limit/Resolution) dalle temperature; RAM come kind `ram`; `fans[].on`; ventole della scheda madre a 0 RPM
  escluse da `pairs`, le altre abbinate di default alla CPU (`how` = `cpu_default`, curva ASUS predefinita);
  niente SO_REUSEADDR; il server esce quando si chiude lo stdin del supervisore.
- Problema trovato: con SO_REUSEADDR (default di Python) su Windows il servizio e il server avviato a mano
  ascoltavano **entrambi** sulla 8090; e `schtasks /End` chiude il supervisore ma lascia il server orfano.
  Entrambi corretti nella v0.2.3 (provato: 10048 "indirizzo già in uso" invece del doppio ascolto; stdin
  chiuso → uscita in < 1 s, Tab2Sensors compreso).
- Account Claude: `~/.claude/.credentials.json` letto con l'autorizzazione dell'utente (solo i nomi delle
  chiavi): contiene solo token OAuth dei connettori MCP, **nessun `claudeAiOauth`** → i limiti di piano non
  si leggono da lì (accesso fatto dall'app desktop). Non cercati altri archivi di credenziali.
- Riavvio senza admin: `schtasks /End /TN Tab2Monitor` poi `schtasks /Run /TN Tab2Monitor`.

## 8. (3) v0.2.2 — 2026-10-22 00:40 (sessione locale, server Windows)
- Nuovo `windows/agent/tab2monitor_server_v0.2.2_20261022-0040.py`: `disks[].r`, `disks[].w` (byte/s) e
  `disks[].busy` (% tempo attivo = 100 − % Idle Time) per volume, contatori PDH `LogicalDisk`
  (chiesto dalla sessione APK per l'APK v0.4.0). Volumi senza contatori (G: Google Drive): campi omessi.
- Provato: 4 s di scritture su C: → `C:\ r 143 MB/s w 338 MB/s busy 15,9%`, coerente con `disk_io`
  totale; 8090 riavviata sulla v0.2.2 dal supervisore.
- Rollback: spostare `tab2monitor_server_v0.2.2_*.py` fuori dalla cartella e chiudere il server.

## 8. (2) v0.2.1 — 2026-10-22 00:30 (sessione locale, server Windows)
- Nuovo `windows/agent/tab2monitor_server_v0.2.1_20261022-0130.py`: campo `claude` (token di Claude Code
  di oggi, del blocco di 5 h e degli ultimi 7 giorni, modelli) contato dai log locali
  `%USERPROFILE%\.claude\projects\**\*.jsonl`, scansione incrementale ogni 45 s, dedup per
  message.id+requestId. Si leggono solo usage/model/timestamp; niente testo, niente credenziali.
  Chiesto dalla sessione APK, approvato dall'utente.
- Provato: `curl` sulla 8093 e poi sulla 8090 (riavvio fatto dal supervisore), prima scansione 1,5 s.
- ⏳ Dati dell'account (limiti di piano): l'utente li vuole, ma leggere `.credentials.json` è stato
  bloccato dal controllo dei permessi → decide l'utente (permesso esplicito o rinuncia).
- Rollback: chiudere il server; il supervisore riparte con la versione più alta, quindi spostare
  `tab2monitor_server_v0.2.1_*.py` fuori dalla cartella per tornare alla v0.2.0.

## 8. v0.2.0 — 2026-10-22 00:20 (sessione locale, server Windows)
- Nuovo `windows/agent/tab2monitor_server_v0.2.0_20261022-0015.py`: HTTP/1.1 keep-alive, `adb reverse`
  automatico ogni 5 s, frequenza reale per core e coda CPU (PDH), carico/VRAM/temperatura per GPU
  (PDH + DXGI + D3DKMT, anche la MI50 "Radeon Pro VII" a 35 °C, senza admin), tutte le temperature e
  ventole raggruppate per hardware con abbinamento ventola→temperatura (`sensors.pairs`, `fan_map_*.json`).
- Sensori via `Tab2Sensors.exe` (`windows/agent/sensors/Tab2Sensors.cs`, compilato con csc di Windows)
  che usa `LibreHardwareMonitorLib.dll` v0.9.6 in `windows/lhm/` (scaricata da GitHub, SHA256
  `086d9f1b…c001` verificato, esclusa da git): nessuna app LHM da tenere aperta.
- Avvio automatico: `install_tab2monitor_service_v0.2.0_20261022-0055.cmd` (attività pianificata
  all'accesso, privilegi elevati, supervisore `tab2monitor_service_v0.2.0_*.py`). **Non ancora installata.**
- Provato dal vivo: `/api/metrics` v0.2.0 sulla 8090, keep-alive (curl "Reusing existing connection"),
  `adb reverse --remove-all` → rifatto da solo in ≤5 s, tablet connesso. Campi v0.1.0 invariati.
- FanControl valutato e scartato: closed source, interfaccia sopra la stessa LibreHardwareMonitorLib,
  i plugin aggiungono sensori a FanControl ma non li esportano; servirebbe un altro client sempre aperto.
- Rollback: `start_tab2monitor_v0.1.0_20261021-1845.cmd` (il server v0.1.0 resta nella cartella;
  per farlo scegliere dal .cmd v0.2.0 spostare il file v0.2.0).

## 7. v0.1.6 — 2026-10-22 00:10 (sessione locale, modifica /system approvata dall'utente)
- HAL sensori disattivato: `/system/lib/hw/sensors.omap4.so` → `sensors.omap4.so.off`
  (backup `backup/lineage14.1_20200623/sensors.omap4.so.orig`, MD5 `b46bfa9921fa7a8ccf09a29d7b251539`).
- Verificato dopo il riavvio: "No Sensors on the device", nessun crash, SensorService non più in `top`,
  Tab2Monitor avviata al boot via Wi‑Fi.
- Rollback: `adb root; adb remount; adb shell mv /system/lib/hw/sensors.omap4.so.off /system/lib/hw/sensors.omap4.so; adb reboot` (oppure `adb push backup/lineage14.1_20200623/sensors.omap4.so.orig /system/lib/hw/sensors.omap4.so`, MD5 `b46bfa99…1539`).

## 6. (2) v0.1.5 — 2026-10-22 00:05 (sessione locale)
- Avvio al boot dell'APK **verificato**: dopo il riavvio Tab2Monitor è in primo piano e legge i dati
  via Wi‑Fi. adb era solo lento a ricomparire (~3–4 min dal riavvio), non un guasto.
- SensorService a 0% in questo boot (il bug dell'HAL dipende da memoria non inizializzata).

## 6. v0.1.5 — 2026-10-21 23:55 (sessione locale, APK nativa)
- Aggiunta APK nativa **Tab2Monitor v0.1.0** in `android/tab2monitor_app/` (package
  `it.tab2revamp.monitor`, minSdk 25): `MainActivity` (schermo intero immersive, schermo sempre
  acceso, polling `/api/metrics` USB → Wi‑Fi), `MonitorView` (Canvas, stesso layout della dashboard
  web), `BootReceiver` (avvio al boot), `HomeAlias` opzionale (kiosk, disattivato).
- Aggiunti `android/tab2monitor_app/build_tab2monitor_v0.1.0_20261021-2350.sh` (build senza Gradle,
  JDK di Android Studio, nessun download) e `android/install_tab2monitor_v0.1.0_20261021-2350.sh`.
- Provata sul tablet: USB ✅, ripiego Wi‑Fi ✅, PSS 14,5 MB (Jelly 64 MB). Avvio al boot: richieste
  dal tablet viste sul PC dopo il riavvio, ma adb non ha più visto il tablet (da verificare).
- Wi‑Fi del tablet riacceso (`svc wifi enable`), IP 192.168.1.234.
- SensorService al 50%: causa trovata con strace (pollfd non inizializzata nell'HAL
  `sensors.omap4.so` → `ppoll` in loop con POLLNVAL); fix proposto, non eseguito.
- `.gitignore`: esclusi `android/tab2monitor_app/build/`, `dist/`, `*.apk`.

## 5. v0.1.4 — 2026-10-21 23:45 UTC (sessione locale, flash eseguito)
- Backup completo stock (EFS incluso, MD5 verificati) in `backup/` (fuori da git).
- TWRP 3.4.0-0 flashato dall'utente con Odin; LineageOS 14.1 andi34 installata
  (1° tentativo E1001 per `/cache` non montata, poi OK). Tablet avviato, adb ok.
- Aggiunto `android/tune_v0.1.3_20261021-2315.sh`: Jelly non piu' disattivato (era l'unico
  browser senza GApps), apertura esplicita in Jelly, lista debloat LineageOS (21 app).
- `/system/etc/init/rild.rc`: servizio `ril-daemon` disattivato (loop al 50% CPU).
  Originale salvato in `backup/lineage14.1_20200623/rild.rc.orig`.
- Aperto: SensorService al 50% dopo il boot. Proposta APK nativa da valutare.

## 4. v0.1.3 — 2026-10-21 22:15 UTC (sessione locale)
- Decisione utente: niente root dello stock, si passa direttamente alla ROM custom.
- Scelta ROM: LineageOS 14.1 unofficial andi34 `lineage-14.1_espresso3g-7.1.2-20200623-1945.zip`
  (motivi e alternative scartate in CONTEXT.md). Nessun flash eseguito.
- TWRP 3.4.0-0 fornito dall'utente: SHA256 verificato contro twrp.me. Odin 3.14.4 non firmato.
- Aggiunto `.gitignore` di radice: binari di flash (`*.tar`, `*.img`, `*.zip`, `Odin3*/`, `backup/`) fuori dal repo.

## 3. v0.1.2 — 2026-10-21 21:50 UTC (sessione locale, tablet su adb)
- Prima prova reale sul tablet: GT-P5100 stock **4.2.2 JDQ39.P5100XXDMJ2** (SDK 17), senza root.
  Server + dashboard via Wi-Fi (`http://192.168.1.237:8090`) **funzionanti** in Chrome 71.
- Aggiunto `android/diagnose_v0.1.2_20261021-2150.sh`: `MSYS_NO_PATHCONV=1` (Git Bash
  riscriveva `/sys/...` in `C:/Program Files/Git/...`), `head`/`which` spostati sul PC
  (assenti sullo stock), aggiunti CID eMMC, kernel, pacchetti disattivati.
- Aggiunto `android/tune_v0.1.2_20261021-2150.sh`: `user_rotation 0` (con 1 lo schermo
  andava in verticale), timeout su ogni `adb shell` (su 4.2.2 `pm disable-user` si blocca
  senza errore), debloat saltato senza root su SDK < 18 e via `su -c pm disable` se c'e'
  root, lista debloat allargata ai pacchetti Samsung trovati, apertura dashboard in Chrome.
- I file v0.1.0 restano come versione precedente. Rollback: usare gli script v0.1.0
  (oppure `git revert <commit>`).

## 2. v0.1.1 — 2026-10-21 19:05 UTC (sessione cloud)
- CONTEXT.md: aggiunte istruzioni e prompt di handoff per la sessione locale con adb
  (la sessione cloud non puo' avviare sessioni sul PC dell'utente).

## 1. v0.1.0 — 2026-10-21 18:45 UTC (sessione cloud)
- Analisi: scartati spacedesk e postmarketOS, scelta Android leggero + dashboard web.
- Aggiunto `windows/agent/tab2monitor_server_v0.1.0_20261021-1845.py`
  (CPU/core/RAM/swap/dischi/I-O/rete/uptime/top processi; GPU e temperature da LibreHardwareMonitor).
- Corretto in sviluppo: euristica GPU che scambiava CPU AMD Ryzen per GPU (ora usa icona LHM).
- Aggiunto `windows/agent/start_tab2monitor_v0.1.0_20261021-1845.cmd`, `requirements.txt`.
- Aggiunto `dashboard/dashboard_v0.1.0_20261021-1845.html` (ES5, 1280x800, tema scuro).
- Aggiunti `android/diagnose_v0.1.0_20261021-1845.sh` e `android/tune_v0.1.0_20261021-1845.sh`.
- Aggiunti CLAUDE.md, CONTEXT.md, CHANGELOG.md, MANUAL.md.
