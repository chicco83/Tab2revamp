# =============================================================================
# Tab2Monitor - server metriche Windows
# Versione: v0.5.0 - 2026-12-07 10:00 (ora locale)
# v0.5.0: scheda video DISATTIVATA in Windows (Gestione dispositivi, problema 22 CM_PROB_DISABLED)
#         -> le ventole la cui curva segue quella scheda si fermano (0%), invece del 100% da
#         "temperatura non letta" (richiesta utente 2026-12-07). Si guarda lo stato Plug and Play
#         (cfgmgr32, ogni 3 s) e il nome della scheda nel ref della curva ("hardware|sensore").
#         Vale SOLO per "disattivata": scheda in errore (es. codice 43), rimossa, o presente ma
#         non letta dal lettore sensori -> 100% come prima. Con due schede dello stesso nome serve
#         che siano disattivate tutte. CPU >= FAN_EMERG_C resta 100% su tutte. Nuovo
#         fans[].ctl.gpu_off = true. (Numero 0.5.0 e non 0.4.10: si sceglie per ordine di nome.)
# Versione: v0.4.9 (precedente) - 2026-12-06 10:00 (ora locale)
# v0.4.9: avviso di aggiornamento (richiesta utente 2026-12-06). Una volta al giorno il server legge
#         le release pubbliche di GitHub (UPDATE_REPO) e cerca il pacchetto piu' alto
#         "Tab2Monitor_v<x.y.z>.zip"; GET /api/update = {current, latest, newer, url, checked, error}.
#         La pagina /config mostra l'avviso. Il server NON scarica e NON installa nulla: gira come
#         SYSTEM ed e' raggiungibile dalla rete senza password, quindi l'aggiornamento si lancia a
#         mano (Aggiorna.cmd, con UAC). La versione corrente viene da ..\VERSION.txt del pacchetto:
#         dal repository (sviluppo) non c'e' e il controllo non parte. Spegnibile con
#         "update_check": false in config.json. Unico dato inviato: la richiesta HTTPS con
#         User-Agent "Tab2Monitor".
# Versione: v0.4.8 (precedente) - 2026-11-22 10:00 (ora locale)
# v0.4.8: reattivita' alle fluttuazioni della temperatura (richiesta utente 2026-11-22). Nuovo campo
#         per ventola fan_ctl[id].smooth = secondi (0-120, default 0 = come prima): la temperatura
#         della curva e' una media mobile esponenziale con costante di tempo "smooth" (alpha =
#         1 - exp(-SAMPLE_INTERVAL/smooth)); piu' e' alto, meno la ventola insegue i picchi. Vale
#         solo in modo curva. Sensore perso, cambio di modo o emergenza CPU >= FAN_EMERG_C: nessun
#         ritardo (100% subito, e il filtro riparte dal valore letto). fans[].ctl.temp resta la
#         temperatura USATA dalla curva (filtrata), nuovi ctl.temp_raw (letta) e ctl.smooth.
#         Si imposta in /config e con POST /api/fan {"id","mode","smooth"}. Limite noto: con
#         smooth alto la salita e' in ritardo (a 60 s ci vogliono circa 2 minuti per arrivare
#         al 90% di un salto), per le ventole senza altra protezione tenerlo basso.
# Versione: v0.4.7 (precedente) - 2026-11-19 14:00 (ora locale)
# v0.4.7: srv.display_on (richiesta della sessione APK, APK v0.14.1: "se lo schermo del PC si
#         spegne deve spegnersi anche il tablet"). Un thread dedicato crea una finestra
#         message-only e si registra con RegisterPowerSettingNotification su
#         GUID_CONSOLE_DISPLAY_STATE: Windows manda WM_POWERBROADCAST/PBT_POWERSETTINGCHANGE con
#         0 = schermo spento, 1 = acceso, 2 = attenuato (vale come acceso). Valore iniziale true
#         (Windows manda comunque lo stato attuale subito dopo la registrazione). Se l'API non e'
#         disponibile il campo viene omesso (l'APK lo tratta come acceso). Riguarda solo lo
#         spegnimento dei monitor per risparmio energia, non il blocco della sessione.
# Versione: v0.4.6 (precedente) - 2026-11-19 12:00 (ora locale)
# v0.4.6: annuncio di avvio (richiesta della sessione APK, APK v0.14.0): appena la porta HTTP e'
#         in ascolto il server manda in broadcast UDP, porta ANNOUNCE_PORT 8092, a 255.255.255.255
#         e al broadcast di ogni interfaccia IPv4, {"app":"tab2monitor-up","name","port","version"}
#         a 0, 2, 5, 10 e 20 s (il Wi-Fi del tablet puo' non essere ancora riassociato). Il tablet,
#         spento a PC spento, si riaccende. Nessun IP nel pacchetto: l'app lo prende dal mittente.
#         Socket di invio separato con SO_BROADCAST; il socket di ascolto 8091 non cambia.
# Versione: v0.4.5 (precedente) - 2026-11-19 11:00 (ora locale)
# v0.4.5: rilancio programmato di Tab2Sensors (GPU non vista da LHM, v0.4.2) senza falsare il
#         «default» delle ventole: prima del kill si manda AUTOALL (le ventole controllate tornano
#         al valore del BIOS letto dal Tab2Sensors attuale), si aspetta 1 s e solo dopo si chiude.
#         Il nuovo Tab2Sensors legge cosi' il registro del BIOS e non l'ultimo valore manuale
#         (il problema provato il 2026-11-06 su Fan #6: a server fermo la ventola restava al
#         valore manuale invece di tornare al BIOS). Non copre il crash o il blocco del lettore.
# Versione: v0.4.4 (precedente) - 2026-11-19 09:00 (ora locale)
# v0.4.4: (branch installer-tab2monitor) pacchetto portabile / installabile su altri PC, sopra la v0.4.3:
#         - --data <cartella>: config.json, fan_config.json e fan_map_*.json fuori dalla cartella dei
#           programmi (default = cartella dello script, come la v0.4.3);
#         - config.json (facoltativo, nella cartella dati) con port, bind, gpu, claude, claude_dir, adb
#           (auto/off/percorso), sensors, discovery, name; la riga di comando ha la precedenza;
#         - con --data e senza fan_config.json la lista adb_ips parte vuota (la v0.4.3 metteva
#           192.168.1.234, il tablet di questo PC: su un altro PC farebbe adb connect a caso);
#         - GET /api/info (nome, porta, versione) e GET /apk (APK da installare dal browser del tablet);
#         - pagine, sensori e APK cercati sia nel repository (../../dashboard, ../lhm, dist dell'APK) sia
#           nel pacchetto (../web, ../sensors, ../apk);
#         - ricerca UDP 8091 della v0.4.3 invariata nel protocollo; nome da config.json "name",
#           spegnibile con "discovery": false o --no-discovery; indirizzi per il tablet nel log.
#         - con --data il log locale va in <dati>\logs\server.log (non in %LOCALAPPDATA%\Tab2Monitor);
#         Senza --data e senza config.json si comporta come la v0.4.3.
# Versione: v0.4.3 (precedente) - 2026-11-19 10:00 (ora locale)
# v0.4.3: ricerca automatica UDP (porta 8091): l'app sul tablet manda "TAB2MON?" in broadcast e il server
#         risponde {"app":"tab2monitor","name":<PC>,"port":<porta HTTP>,"version":...}. L'IP lo ricava
#         l'app dal pacchetto di risposta (niente IP scritto qui: resta giusto anche dopo un cambio DHCP).
#         Idea e prima stesura del listener: fork di un'altra IA (CONTEXT_REVISIONE_v0.1.0_20261112-2045),
#         rifatta: nessun IP calcolato all'avvio, nessun SO_REUSEADDR, il thread si riavvia da solo.
# Versione: v0.4.2 (precedente) - 2026-11-17 15:00 (ora locale)
# v0.4.2: LHM elenca le schede video solo all'avvio di Tab2Sensors. Il 2026-11-17 il lettore
#         era partito alle 14:43 mentre Windows riconfigurava le GPU per una sessione Desktop
#         remoto e la MI50 ("AMD Radeon Pro VII") mancava: solo la temperatura "GPU" di Windows,
#         niente Hot Spot/Memoria/VRM. Ora, se una GPU vista da Windows manca a LHM da
#         GPU_MISSING_S secondi, Tab2Sensors viene rilanciato (al massimo ogni GPU_RESTART_S).
# v0.4.1: priorita'. L'attivita' pianificata avvia supervisore e server "sotto la norma"
#         (priorita' 7 di Task Scheduler, base 6): il 2026-11-12 Citrix Workspace (wfcrun32)
#         usava tutti i 12 core e il server riceveva 0% di CPU (avvio in 37 min, HTTP in
#         timeout, Tab2Sensors chiuso come "muto" ogni minuto). Ora il server si mette
#         "sopra la norma" all'avvio e lancia Tab2Sensors con la stessa priorita'.
#         Consuma ~5% di un core: non toglie nulla agli altri, e il monitor deve funzionare
#         proprio quando il PC e' carico.
# v0.4.0: FAILSAFE della v0.3.9 DISATTIVATO (FAN_FAILSAFE_PCT = None): lasciando il canale in
#         manuale al 100%, il Tab2Sensors rilanciato legge quel valore come "default" e un
#         ritorno al BIOS resta al 100% fino al riavvio del PC (provato su Fan #6). La
#         sicurezza della ventola della MI50 e' il BIOS impostato a piena velocita' dall'utente:
#         server fermo -> BIOS -> 100%. Il comando resta in Tab2Sensors v0.2.1, non usato.
# v0.3.9: server fermo -> le ventole CONTROLLATE vanno a FAN_FAILSAFE_PCT e ci restano, non
#         piu' al BIOS (la MI50 passiva si e' surriscaldata con il server fermo). Il server
#         manda a Tab2Sensors v0.2.1 "FAILSAFE <id> 100" insieme a ogni SET. Log alla prima
#         lettura di ogni ventola controllata: mostra il registro trovato all'avvio.
# v0.3.8: abbinamenti ventola->temperatura stabili. Gli id delle GPU cambiano tra un avvio e
#         l'altro (/gpu-amd/5, /gpu-amd/7, win/<luid>), quindi accanto all'id si salva "ref"
#         = "nome hardware|nome sensore" (originali) e si cerca prima per ref: se il sensore
#         cambia id l'abbinamento lo segue. Scheda assente -> sensore perso, mai un'altra
#         scheda con lo stesso id. fan_ctl[].ref, map_ref{}; fans[].ctl.lost = true quando la
#         curva non trova la temperatura (ventola al 100%). Curva senza temperatura = bios.
# v0.3.7: robustezza dopo il guasto del 2026-11-01/02 (server vivo ma senza sensori ne' adb:
#         log fermo alle 17:10, Tab2Sensors andato in crash alle 21:36 e mai rilanciato).
#         Ipotesi: il server scriveva il log direttamente su un file di Google Drive (G:) e
#         una scrittura appesa bloccava il thread che stava loggando. Ora: (1) log() mette le
#         righe in una coda (max 500) e un thread dedicato le scrive su stdout (log del
#         supervisore) E su %LOCALAPPDATA%\Tab2Monitor\server.log, fuori da Drive: nessun altro
#         thread aspetta piu' il disco; (2) controllo del lettore sensori: se il figlio e' vivo
#         ma non scrive da 60 s viene ucciso e rilanciato (dopo 10 s come per un crash);
#         (3) srv.sensors = {age_s, restarts} e srv.logq (righe di log in coda).
# v0.3.6: una ventola con controllo "curva" mostra sul tablet (pairs) la stessa temperatura
#         su cui e' agganciata la curva (how = "user"), non quella "automatica" (CPU) che
#         faceva credere che la ventola seguisse la CPU. Vale se non c'e' un abbinamento
#         scelto a mano per la visualizzazione.
# v0.3.5: campo "procs_top" (richiesto dalla sessione APK): primi TOP_N processi per RAM
#         (Working Set), per GPU (una lista per ogni scheda: % del processo = massimo tra
#         i motori della scheda, VRAM dedicata) e per disco (byte/s letti e scritti).
#         "procs" (top CPU) resta identico. Dai contatori PDH Process(*) e GPU Engine /
#         GPU Process Memory, raccolti ogni PROC_INTERVAL s insieme a "procs".
#         Attenzione: "IO Read/Write Bytes/sec" di Windows conta TUTTO l'I/O del processo
#         (file, rete, dispositivi): non esiste un contatore per processo del solo disco
#         ne' del volume, quindi "vol" non c'e'.
# v0.3.4: cpu.mhz_lo / cpu.mhz_hi = frequenza minima e massima di mhz_now viste dall'avvio
#         del server (finestra scorrevole di 1 ora). Serve a dare una scala al gauge della
#         frequenza: mhz_now / mhz_max cade sempre intorno all'85-90% (la CPU a bassa
#         attivita' resta a 4,4-4,6 GHz) e la lancetta sembra ferma.
# v0.3.3: claude_plan.accounts[] = TUTTI gli account di Claude Desktop (uno per "org" del
#         file history) con l'ultima lettura di ciascuno: {id (8 caratteri), ts, current,
#         session?, weekly?, extra?}; current = ultimo account usato. Il file non contiene
#         nomi ne' e-mail: l'id e' l'inizio dell'identificativo dell'organizzazione.
# v0.3.2: (1) ventole fino a 0% (richiesta utente): FAN_MIN_PCT 20 -> 0; restano il 100%
#         con temperatura non letta e con CPU >= 90 °C. (2) claude_plan dall'ULTIMO account
#         usato in Claude Desktop: i campioni dell'account aziendale hanno solo "xu"
#         (utilizzo extra, %) e prima venivano scartati, cosi' si mostrava l'account
#         personale del 26/10. Nuovo claude_plan.extra = {pct}. Se il campione history
#         e' recente (< HIST_FRESH_S) vince su oauth (il login della CLI puo' essere un
#         altro account).
# v0.3.1: CONTROLLO VENTOLE della scheda madre (chip SuperIO, via Tab2Sensors v0.2.0).
#         Per ogni ventola: "bios" (default, nessun intervento) | "fixed" (% fissa) |
#         "curve" (punti temperatura->%, su una temperatura qualsiasi). Si imposta in
#         /config (fan_ctl in fan_config.json) o con POST /api/fan (APK). Sicurezze:
#         minimo FAN_MIN_PCT, temperatura della curva non letta -> 100%, CPU >=
#         FAN_EMERG_C -> 100% su tutte, in discesa al massimo FAN_DOWN_STEP %/s;
#         se il server si ferma Tab2Sensors rimette le ventole al BIOS (EOF stdin o
#         watchdog 20 s). Nel JSON: fans[].ctl = {id, mode, target, sw}.
#         Solo ventole della scheda madre: il controllo GPU di LHM su RDNA4 non e' provato.
# v0.3.0: adb via Wi-Fi automatico: il server rifa' "adb connect <ip>:5555" per gli IP
#         fissi di /config (default 192.168.1.234, ogni 60 s se il tablet manca) e, UNA
#         sola volta, per gli IP che chiamano /api/metrics. Unauthorized / non Android:
#         lasciati stare. srv.adb: "rete ok" / "rete: unauthorized" / "rete: offline" /
#         "rete: non raggiungibile". (Versione 0.3.0 e non 0.2.10: il supervisore sceglie
#         il server per ordine di nome.)
# v0.2.9: (1) plan-usage-history.json cercato anche in %LOCALAPPDATA%\Claude-Data\*\
#         (Claude Desktop vi ha spostato i dati il 2026-10-22 alle 17:55); si usa il piu'
#         recente e srv.plan riporta il percorso (senza nome utente).
#         (2) adb reverse: saltati i dispositivi collegati via rete (seriale ip:porta:
#         il tablet raggiunge gia' il PC in Wi-Fi) e, dopo un errore, nuovo tentativo
#         solo dopo ADB_RETRY_S; log solo ai cambi di stato (prima: una riga ogni 5 s).
# v0.2.8: ripiego per claude_plan senza credenziali: ultimo campione di
#         %APPDATA%\Claude\plan-usage-history.json (scritto da Claude Desktop; solo
#         percentuali, nessun token). Reset settimanale configurabile in /config
#         (default giovedi' 09:00). src = "oauth" | "history"; session.stale se il
#         campione ha piu' di 5 h. Il file config.json di Claude Desktop NON si legge.
# v0.2.7: campo "claude_plan" (limiti del piano dell'account Claude), autorizzato
#         dall'utente il 2026-10-22: token letto da ~/.claude/.credentials.json
#         (claudeAiOauth.accessToken) a ogni interrogazione, mai copiato/loggato;
#         endpoint NON documentato usato da /usage; ogni 5 min; errore -> campo omesso
#         e nessun nuovo tentativo finche' il file credenziali non cambia.
# v0.2.6: top processi, numero processi e thread dai contatori PDH Process(*)/System
#         invece di psutil.process_iter: CPU del server da ~31% di un core a pochi %
#         (misura 2026-10-22: process_iter con num_threads 1265 ms CPU, PDH 5 ms).
# v0.2.5: "hidden": true su ventole/temperature che l'utente ha nascosto in /config
#         (ventola: "non mostrare"; temperatura: casella "nascondi"), chiesto
#         dall'APK che disegna da hw[].fans/temps e non da pairs.
# v0.2.4: nomi e abbinamenti scelti dall'utente. Pagina http://localhost:8090/config
#         (file config_page_v*.html) -> POST /api/config -> fan_config.json (dati
#         utente, fuori da git). Ogni temperatura/ventola/hardware ha un "id" stabile
#         (SensorId di LHM); con un nome utente "name" diventa il nome scelto e
#         "orig" conserva quello originale; pairs con how = "user".
# v0.2.3: (verificato con admin) scartate le soglie (Warning/Critical/High Limit/
#         Resolution) dalle temperature; RAM come kind "ram"; fans[].on (rpm > 0);
#         le ventole della scheda madre ferme (header vuoti) escluse da pairs e le
#         altre abbinate di default alla CPU (curva predefinita ASUS); niente
#         SO_REUSEADDR (su Windows due server potevano ascoltare sulla stessa porta).
# v0.2.2: disks[].r / disks[].w (byte/s) e disks[].busy (% tempo attivo) per ogni
#         volume, dai contatori PDH LogicalDisk (stessa lettera di disks[].m).
# v0.2.1: campo "claude" = token usati con Claude Code, contati dai log locali
#         %USERPROFILE%\.claude\projects\**\*.jsonl (solo i contatori "usage":
#         nessun testo delle conversazioni, nessuna credenziale). Vedi ClaudeUsage.
# Progetto: Tab2revamp (Galaxy Tab 2 10.1 GT-P5100 come display risorse)
# =============================================================================
# Cosa fa:
#   - CPU / RAM / dischi / rete / uptime / top processi con psutil (come v0.1.0).
#   - NUOVO v0.2.0, senza admin e senza librerie extra (solo ctypes):
#       * contatori di Windows (PDH): frequenza reale per core, coda CPU,
#         carico GPU per scheda (stesso calcolo di Gestione attivita'), VRAM usata;
#       * DXGI: nome e VRAM totale di ogni GPU (anche la MI50 / "Radeon Pro VII");
#       * D3DKMT (la fonte di Gestione attivita'): temperatura GPU, ventola, potenza.
#   - LibreHardwareMonitor (LHM, web server 127.0.0.1:8085, richiede admin):
#     TUTTE le temperature e TUTTE le ventole, raggruppate per hardware, con
#     l'abbinamento ventola -> temperatura ("pairs") per mostrarle affiancate.
#   - Se LHM non c'e', l'oggetto "lhm" (letto da APK e dashboard v0.1.0) viene
#     riempito con i dati GPU di Windows (lhm.src = "win") invece di restare null.
#   - Sensori: 1) Tab2Sensors.exe (windows/agent/sensors/Tab2Sensors.cs), processo
#     figlio che usa LibreHardwareMonitorLib.dll della cartella windows/lhm/ del
#     progetto: nessuna app LHM da tenere aperta; 2) in alternativa l'app LHM
#     con web server su 127.0.0.1:8085. CPU/scheda madre richiedono admin (PawnIO).
#   - fan_map_*.json (facoltativo, accanto allo script): abbina a mano una ventola
#     alla temperatura che la governa (es. ventola su header scheda madre che
#     raffredda la MI50) -> "pairs" con how = "map".
#   - HTTP/1.1 keep-alive: il tablet riusa una sola connessione TCP.
#   - adb reverse automatico: ogni ADB_INTERVAL secondi controlla i dispositivi
#     adb e rifa' "adb reverse tcp:PORT tcp:PORT" quando il tablet ricompare.
#
# Schema JSON: i campi della v0.1.0 restano identici (li leggono l'APK, classe
# Metrics in MainActivity.java, e la dashboard web). Campi AGGIUNTI: vedi CONTEXT.md
# sezione "API /api/metrics".
#
# Dipendenze: Python 3.8+, psutil. Avvio:
#   python tab2monitor_server_v0.2.0_20261022-0015.py [--port 8090] [--adb <percorso adb.exe>]
#                                                     [--gpu <parte del nome>] [--no-adb]
# =============================================================================

import argparse
import ctypes
import glob
import json
import math
import os
import platform
import re
import shutil
import subprocess
import sys
import threading
import time
import urllib.request
import uuid
from ctypes import wintypes as W
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import psutil

VERSION = "v0.5.0"

# --- Configurazione ----------------------------------------------------------
DEFAULT_PORT = 8090
LHM_URL = "http://127.0.0.1:8085/data.json"   # LibreHardwareMonitor web server
SAMPLE_INTERVAL = 1.0                          # secondi tra due campionamenti
PROC_INTERVAL = 3.0                            # top processi: costoso, ogni 3 s
LHM_INTERVAL = 2.0                             # LHM / sensori GPU ogni 2 s
ADB_INTERVAL = 5.0                             # controllo adb reverse ogni 5 s
ADB_RETRY_S = 300.0                            # v0.2.9: dopo un errore si riprova dopo 5 min
ADB_CONNECT_S = 60.0                           # v0.3.0: IP fissi assenti: adb connect ogni 60 s
ADB_TCP_PORT = 5555                            # porta di adbd sul tablet (persist.adb.tcp.port)
TOP_N = 5
GPU_MISSING_S = 120.0                          # v0.4.2: GPU di Windows assente da LHM per 2 min...
GPU_RESTART_S = 600.0                          # ...-> rilancio di Tab2Sensors, al massimo ogni 10 min
FAN_MIN_PCT = 0.0                              # v0.3.2: 0% permesso (richiesta utente 2026-10-28)
# 2026-10-28 v0.3.1 (sostituito): FAN_MIN_PCT = 20.0  (mai sotto il 20%: pompe AIO, ventole CPU)
FAN_EMERG_C = 90.0                             # v0.3.1: CPU >= 90 °C -> tutte le ventole controllate al 100%
FAN_FAILSAFE_PCT = None                        # v0.4.0: disattivato (vedi testata); v0.3.9: 100.0
FAN_SMOOTH_MAX = 120                           # v0.4.8: secondi massimi della media della temperatura
FAN_DOWN_STEP = 2.0                            # v0.3.1: in discesa al massimo 2 punti % al secondo
HTTP_IDLE_TIMEOUT = 30                         # s: chiude le connessioni keep-alive ferme

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# 2026-11-19 v0.4.3: DASHBOARD_DIR = os.path.normpath(os.path.join(BASE_DIR, "..", "..", "dashboard"))
# v0.4.4: cartella dati (--data) e cartelle del repository + del pacchetto portabile
DATA_DIR = BASE_DIR
WEB_DIRS = [os.path.normpath(os.path.join(BASE_DIR, "..", "..", "dashboard")),
            os.path.normpath(os.path.join(BASE_DIR, "..", "web")), BASE_DIR]
APK_DIRS = [os.path.normpath(os.path.join(BASE_DIR, "..", "apk")),
            os.path.normpath(os.path.join(BASE_DIR, "..", "..", "android", "tab2monitor_app", "dist"))]
SERVER_NAME = None                             # v0.4.4: "name" di config.json
HTTP_PORT = 8090                               # v0.4.4: porta effettiva (per /api/info)
CREATE_NO_WINDOW = 0x08000000                  # adb senza finestra console
ABOVE_NORMAL_PRIORITY_CLASS = 0x00008000       # v0.4.1: Tab2Sensors come il server


# 2026-11-02 v0.3.6 (sostituito): def log(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
# v0.3.7: log tramite coda + thread scrittore (vedi sopra).
import queue
LOG_Q = queue.Queue(maxsize=500)
LOCAL_LOG_DIR = os.path.join(os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"), "Tab2Monitor")
LOCAL_LOG = os.path.join(LOCAL_LOG_DIR, "server.log")


def log(*a):
    line = time.strftime("%H:%M:%S ") + " ".join(str(x) for x in a)
    try:
        LOG_Q.put_nowait(line)
    except queue.Full:                              # scrittore bloccato: si scarta, mai aspettare
        pass


def _log_writer():
    try:
        os.makedirs(LOCAL_LOG_DIR, exist_ok=True)
        if os.path.isfile(LOCAL_LOG) and os.path.getsize(LOCAL_LOG) > 1048576:
            os.replace(LOCAL_LOG, LOCAL_LOG + ".1")
    except OSError:
        pass
    while True:
        line = LOG_Q.get()
        try:
            with open(LOCAL_LOG, "a", encoding="utf-8") as fh:
                fh.write(time.strftime("%Y-%m-%d ") + line + "\n")
        except OSError:
            pass
        try:
            print(line, flush=True)                  # log del supervisore (puo' stare su Drive)
        except Exception:
            pass


threading.Thread(target=_log_writer, daemon=True).start()


# --- Utility -----------------------------------------------------------------
def latest_dashboard():
    """Restituisce il file dashboard_*.html con nome (versione/data) piu' alto."""
    files = []
    for d in WEB_DIRS:                         # v0.4.4: repository o pacchetto
        files += glob.glob(os.path.join(d, "dashboard_*.html"))
    files.sort(key=os.path.basename)
    return files[-1] if files else None


def latest_apk():
    """v0.4.4: APK Tab2Monitor con versione piu' alta (pacchetto apk/ o dist/ del repo)."""
    def ver(f):
        m = os.path.basename(f)[len("Tab2Monitor_v"):-len(".apk")]
        try:
            return tuple(int(x) for x in m.split("."))
        except ValueError:
            return (0,)
    files = []
    for d in APK_DIRS:
        files += glob.glob(os.path.join(d, "Tab2Monitor_v*.apk"))
    return max(files, key=ver) if files else None


def server_info(port):
    """v0.4.4: chi sono (stessi campi della risposta UDP). Nessun dato sensibile."""
    import socket
    return {"app": "tab2monitor", "name": SERVER_NAME or socket.gethostname(),
            "port": port, "version": VERSION}


def parse_num(text):
    """'45,3 %' / '62.0 °C' / '1234 RPM' -> float (None se non numerico)."""
    if isinstance(text, (int, float)):
        return float(text)
    if not isinstance(text, str):
        return None
    t = text.replace(",", ".").strip().split(" ")[0]
    try:
        return float(t)
    except ValueError:
        return None


def r1(x):
    return None if x is None else round(x, 1)


# =============================================================================
# Contatori di Windows (PDH) via ctypes
# =============================================================================
# Un'unica query PDH con contatori "wildcard" (*): a ogni PdhCollectQueryData
# Windows riespande le istanze (processi che compaiono/spariscono sulla GPU).
# I contatori "rate" (percentuali) richiedono due raccolte: la prima e' a vuoto.
PDH_FMT_DOUBLE = 0x00000200
PDH_FMT_NOCAP100 = 0x00008000
PDH_MORE_DATA = 0x800007D2


class _PdhValue(ctypes.Structure):
    _fields_ = [("CStatus", W.DWORD), ("doubleValue", ctypes.c_double)]


class _PdhItem(ctypes.Structure):
    _fields_ = [("szName", W.LPWSTR), ("FmtValue", _PdhValue)]


class Pdh:
    COUNTERS = {
        "perf": r"\Processor Information(*)\% Processor Performance",
        "basefreq": r"\Processor Information(*)\Processor Frequency",
        "queue": r"\System\Processor Queue Length",
        "gpu_eng": r"\GPU Engine(*)\Utilization Percentage",
        "gpu_ded": r"\GPU Adapter Memory(*)\Dedicated Usage",
        # v0.2.2: I/O per volume (istanze "C:", "D:", ...); busy = 100 - % Idle Time
        # (% Disk Time puo' superare 100 con code lunghe, % Idle Time no)
        "ld_r": r"\LogicalDisk(*)\Disk Read Bytes/sec",
        "ld_w": r"\LogicalDisk(*)\Disk Write Bytes/sec",
        "ld_idle": r"\LogicalDisk(*)\% Idle Time",
    }

    def __init__(self, counters=None):
        self.ok = False
        self.h = {}
        self.counters = counters or self.COUNTERS
        try:
            self.pdh = ctypes.WinDLL("pdh")
            self.q = ctypes.c_void_p()
            if self.pdh.PdhOpenQueryW(None, 0, ctypes.byref(self.q)) != 0:
                return
            for k, path in self.counters.items():
                hc = ctypes.c_void_p()
                if self.pdh.PdhAddEnglishCounterW(self.q, path, 0, ctypes.byref(hc)) == 0:
                    self.h[k] = hc
            self.pdh.PdhCollectQueryData(self.q)       # prima raccolta a vuoto
            self.ok = True
        except Exception as e:
            log("PDH non disponibile:", e)

    def collect(self):
        if self.ok:
            self.pdh.PdhCollectQueryData(self.q)

    def array(self, key):
        """{istanza: valore} del contatore wildcard (vuoto se non disponibile)."""
        hc = self.h.get(key)
        if hc is None:
            return {}
        size, count = W.DWORD(0), W.DWORD(0)
        fmt = PDH_FMT_DOUBLE | PDH_FMT_NOCAP100
        rc = self.pdh.PdhGetFormattedCounterArrayW(hc, fmt, ctypes.byref(size), ctypes.byref(count), None)
        if (rc & 0xFFFFFFFF) != PDH_MORE_DATA or size.value == 0:
            return {}
        buf = ctypes.create_string_buffer(size.value)
        rc = self.pdh.PdhGetFormattedCounterArrayW(hc, fmt, ctypes.byref(size), ctypes.byref(count), buf)
        if rc != 0:
            return {}
        items = ctypes.cast(buf, ctypes.POINTER(_PdhItem))
        out = {}
        for i in range(count.value):
            it = items[i]
            if it.FmtValue.CStatus in (0, 1):          # PDH_CSTATUS_VALID_DATA / NEW_DATA
                out[it.szName] = it.FmtValue.doubleValue
        return out

    def array_list(self, key):
        """[(istanza, valore o None)] nell'ordine di PDH, duplicati compresi
        (Process(*) ha piu' istanze con lo stesso nome, es. svchost)."""
        hc = self.h.get(key)
        if hc is None:
            return []
        size, count = W.DWORD(0), W.DWORD(0)
        fmt = PDH_FMT_DOUBLE | PDH_FMT_NOCAP100
        rc = self.pdh.PdhGetFormattedCounterArrayW(hc, fmt, ctypes.byref(size), ctypes.byref(count), None)
        if (rc & 0xFFFFFFFF) != PDH_MORE_DATA or size.value == 0:
            return []
        buf = ctypes.create_string_buffer(size.value)
        if self.pdh.PdhGetFormattedCounterArrayW(hc, fmt, ctypes.byref(size), ctypes.byref(count), buf) != 0:
            return []
        items = ctypes.cast(buf, ctypes.POINTER(_PdhItem))
        return [(items[i].szName, items[i].FmtValue.doubleValue if items[i].FmtValue.CStatus in (0, 1) else None)
                for i in range(count.value)]

    def single(self, key):
        hc = self.h.get(key)
        if hc is None:
            return None
        v = _PdhValue()
        if self.pdh.PdhGetFormattedCounterValue(hc, PDH_FMT_DOUBLE | PDH_FMT_NOCAP100, None, ctypes.byref(v)) != 0:
            return None
        return v.doubleValue if v.CStatus in (0, 1) else None


def luid_of(instance):
    """'pid_12_luid_0x00000000_0x0001058D_phys_0_eng_3_engtype_3D' -> '0x0001058D'
    (si usa la sola LowPart: la HighPart e' 0 su tutte le schede viste)."""
    p = instance.split("_")
    try:
        i = p.index("luid")
        return p[i + 2].upper().replace("0X", "0x")
    except (ValueError, IndexError):
        return None


# =============================================================================
# GPU: nomi e VRAM da DXGI, temperatura/ventola/potenza da D3DKMT
# =============================================================================
class _LUID(ctypes.Structure):
    _fields_ = [("LowPart", W.DWORD), ("HighPart", W.LONG)]


class _GUID(ctypes.Structure):
    _fields_ = [("d1", ctypes.c_ulong), ("d2", ctypes.c_ushort), ("d3", ctypes.c_ushort),
                ("d4", ctypes.c_ubyte * 8)]


class _DXGI_DESC1(ctypes.Structure):
    _fields_ = [("Description", ctypes.c_wchar * 128), ("VendorId", ctypes.c_uint),
                ("DeviceId", ctypes.c_uint), ("SubSysId", ctypes.c_uint), ("Revision", ctypes.c_uint),
                ("DedicatedVideoMemory", ctypes.c_size_t), ("DedicatedSystemMemory", ctypes.c_size_t),
                ("SharedSystemMemory", ctypes.c_size_t), ("AdapterLuid", _LUID), ("Flags", ctypes.c_uint)]


class _OPENLUID(ctypes.Structure):
    _fields_ = [("AdapterLuid", _LUID), ("hAdapter", ctypes.c_uint)]


class _QAI(ctypes.Structure):
    _fields_ = [("hAdapter", ctypes.c_uint), ("Type", ctypes.c_int),
                ("pData", ctypes.c_void_p), ("Size", ctypes.c_uint)]


class _PERFDATA(ctypes.Structure):
    # D3DKMT_ADAPTER_PERFDATA (Windows 10 1809+): Temperature in decimi di °C,
    # Power in decimi di % del limite di scheda, FanRPM (0 se il driver non lo fornisce)
    _fields_ = [("PhysicalAdapterIndex", ctypes.c_uint32), ("MemoryFrequency", ctypes.c_ulonglong),
                ("MaxMemoryFrequency", ctypes.c_ulonglong), ("MaxMemoryFrequencyOC", ctypes.c_ulonglong),
                ("MemoryBandwidth", ctypes.c_ulonglong), ("PCIEBandwidth", ctypes.c_ulonglong),
                ("FanRPM", ctypes.c_ulong), ("Power", ctypes.c_ulong), ("Temperature", ctypes.c_ulong),
                ("PowerStateOverride", ctypes.c_ubyte)]


KMTQAITYPE_ADAPTERPERFDATA = 62
DXGI_ADAPTER_FLAG_SOFTWARE = 2


def _com_call(obj, index, restype, argtypes, *args):
    """Chiama il metodo n. index della vtable di un oggetto COM."""
    vt = ctypes.cast(obj, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p)))[0]
    fn = ctypes.WINFUNCTYPE(restype, ctypes.c_void_p, *argtypes)(vt[index])
    return fn(obj, *args)


def list_gpus():
    """[{luid, name, vram_mb, h}] delle GPU hardware (esclude 'Basic Render Driver')."""
    gpus = []
    try:
        dxgi = ctypes.WinDLL("dxgi")
        gdi = ctypes.WinDLL("gdi32")
        u = uuid.UUID("770aae78-f26f-4dba-a829-253c83d1b387")   # IID_IDXGIFactory1
        iid = _GUID(u.fields[0], u.fields[1], u.fields[2], (ctypes.c_ubyte * 8)(*u.bytes[8:]))
        fac = ctypes.c_void_p()
        if dxgi.CreateDXGIFactory1(ctypes.byref(iid), ctypes.byref(fac)) != 0:
            return gpus
        i = 0
        while True:
            ad = ctypes.c_void_p()
            # IDXGIFactory1::EnumAdapters1 = slot 12
            if _com_call(fac, 12, ctypes.c_long, [ctypes.c_uint, ctypes.POINTER(ctypes.c_void_p)],
                         i, ctypes.byref(ad)) != 0:
                break
            d = _DXGI_DESC1()
            _com_call(ad, 10, ctypes.c_long, [ctypes.POINTER(_DXGI_DESC1)], ctypes.byref(d))  # GetDesc1
            _com_call(ad, 2, ctypes.c_ulong, [])                                                # Release
            i += 1
            if d.Flags & DXGI_ADAPTER_FLAG_SOFTWARE:
                continue
            o = _OPENLUID(d.AdapterLuid, 0)
            h = o.hAdapter if gdi.D3DKMTOpenAdapterFromLuid(ctypes.byref(o)) == 0 else None
            gpus.append({"luid": "0x%08X" % d.AdapterLuid.LowPart, "name": d.Description,
                         "vram_mb": round(d.DedicatedVideoMemory / 1048576), "h": o.hAdapter if h else None})
        _com_call(fac, 2, ctypes.c_ulong, [])
    except Exception as e:
        log("DXGI/D3DKMT non disponibile:", e)
    return gpus


def gpu_perfdata(h):
    """(temperatura °C, ventola RPM, potenza %) da D3DKMT; None dove non fornito."""
    if h is None:
        return None, None, None
    try:
        p = _PERFDATA()
        q = _QAI(h, KMTQAITYPE_ADAPTERPERFDATA, ctypes.cast(ctypes.byref(p), ctypes.c_void_p),
                 ctypes.sizeof(p))
        if ctypes.WinDLL("gdi32").D3DKMTQueryAdapterInfo(ctypes.byref(q)) != 0:
            return None, None, None
        t = p.Temperature / 10.0 if p.Temperature else None
        return t, (p.FanRPM or None), (p.Power / 10.0 if p.Power else None)
    except Exception:
        return None, None, None


# =============================================================================
# LibreHardwareMonitor
# =============================================================================
# data.json e' un albero: {Text, Value, Children:[...], ImageURL, Type?, SensorId?}
# Livelli: root -> PC -> Hardware (CPU/GPU/Scheda madre) -> [sotto-hardware, es.
# chip SuperIO] -> Gruppo (Temperatures/Fans/Controls/Load) -> Sensore.
GPU_HINTS = ("nvidia", "geforce", "radeon", "intel arc", "gpu", "iris", "uhd graphics")
CPU_HINTS = ("ryzen", "threadripper", "epyc", "core i", "core ultra", "xeon", "processor", "cpu")
# 2026-10-21 v0.1.0 (prima stesura, sostituita): "amd" tra i GPU_HINTS faceva
# riconoscere una CPU Ryzen come GPU; ora si usa anche l'icona LHM (ImageURL).
# GPU_HINTS = ("nvidia", "geforce", "radeon", "amd", "intel arc", "gpu", "iris", "uhd")


# v0.2.3: nomi di "temperature" che sono soglie fisse (NVMe, DIMM), non letture
TEMP_LIMIT_WORDS = ("warning", "critical", "limit", "resolution")


def walk_lhm(node, path, out, hw_img=""):
    """Foglie -> (path, testo, valore, icona dell'hardware al livello 2, nodo)."""
    children = node.get("Children") or []
    if len(path) == 2:                     # questo nodo e' un hardware
        hw_img = (node.get("ImageURL") or "").lower()
    if not children:
        out.append((path, node.get("Text", ""), node.get("Value", ""), hw_img, node))
        return
    for c in children:
        walk_lhm(c, path + [node.get("Text", "")], out, hw_img)


def hw_is_gpu(name_l, img):
    if "cpu" in img:
        return False
    if any(k in img for k in ("nvidia", "ati", "gpu")):
        return True
    return any(h in name_l for h in GPU_HINTS) and not any(h in name_l for h in CPU_HINTS)


def hw_kind(hw_l, img, sensor_id):
    sid = (sensor_id or "").lower()
    if sid.startswith("/gpu") or hw_is_gpu(hw_l, img):
        return "gpu"
    if "cpu" in sid.split("/")[1:2] or sid.startswith(("/amdcpu", "/intelcpu")) or "cpu" in img:
        return "cpu"
    if sid.startswith(("/lpc", "/mainboard", "/motherboard")) or "mainboard" in img:
        return "mb"
    if sid.startswith(("/nvme", "/hdd", "/ssd", "/storage")) or "hdd" in img:
        return "disk"
    if sid.startswith(("/ram", "/memory")) or "ram" in img or "memory" in img:
        return "ram"
    return "other"


def sensor_type(node, path, value):
    """Temperature / Fan / Control / Load / ... dal campo Type (LHM recente),
    altrimenti dall'unita' del valore o dal nome del gruppo."""
    t = node.get("Type")
    if t:
        return t
    v = (value or "").lower()
    grp = (path[-1] if path else "").lower()
    if "°c" in v or grp.startswith("temperature"):
        return "Temperature"
    if "rpm" in v or grp.startswith("fan"):
        return "Fan"
    if grp.startswith("control"):
        return "Control"
    if "%" in v and grp.startswith("load"):
        return "Load"
    return grp


def read_lhm_raw():
    """data.json dal web server di LibreHardwareMonitor (solo se l'app LHM e' aperta)."""
    try:
        with urllib.request.urlopen(LHM_URL, timeout=0.8) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except Exception:
        return None


def find_tab2sensors():
    """Tab2Sensors.exe (windows/agent/sensors/Tab2Sensors.cs compilato) accanto a
    LibreHardwareMonitorLib.dll nella cartella LHM del progetto (versione piu' alta)."""
    # v0.4.4: prima il pacchetto (../sensors), poi il repository (../lhm/LibreHardwareMonitor_v*)
    f = os.path.join(BASE_DIR, "..", "sensors", "Tab2Sensors.exe")
    if os.path.isfile(f):
        return os.path.normpath(f)
    dirs = sorted(glob.glob(os.path.join(BASE_DIR, "..", "lhm", "LibreHardwareMonitor_v*")))
    for d in reversed(dirs):
        f = os.path.join(d, "Tab2Sensors.exe")
        if os.path.isfile(f):
            return os.path.normpath(f)
    return None


class SensorReader(threading.Thread):
    """Fonte sensori preferita (v0.2.0): processo figlio Tab2Sensors.exe che usa
    LibreHardwareMonitorLib.dll del progetto e scrive una riga JSON ogni LHM_INTERVAL.
    Nessuna app LHM aperta, nessuna porta 8085. Se il figlio muore viene rilanciato
    dopo 10 s. Con admin legge anche CPU e scheda madre (driver PawnIO)."""

    def __init__(self, exe):
        super().__init__(daemon=True)
        self.exe = exe
        self.data, self.t = None, 0
        self.proc = None                           # v0.3.1: per inviare i comandi ventole
        self.wlock = threading.Lock()
        self.restarts = 0                          # v0.3.7
        self.started = 0                           # istante dell'ultimo avvio del figlio
        threading.Thread(target=self.watchdog, daemon=True).start()

    def run(self):
        while True:
            try:
                p = subprocess.Popen([self.exe, str(int(LHM_INTERVAL * 1000))], stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                     cwd=os.path.dirname(self.exe),
                                     creationflags=CREATE_NO_WINDOW | ABOVE_NORMAL_PRIORITY_CLASS)
                log("Tab2Sensors avviato (pid %d)" % p.pid)
                self.proc, self.started = p, time.time()
                self.restarts += 1
                for line in p.stdout:              # stdin resta aperto: se il server muore il figlio esce
                    try:
                        self.data, self.t = json.loads(line.decode("utf-8", "replace")), time.time()
                    except ValueError:
                        pass
                log("Tab2Sensors terminato (rc %s), rilancio tra 10 s" % p.wait())
            except Exception as e:
                log("Tab2Sensors errore:", e)
            self.data = None
            time.sleep(10)

    def get(self):
        return self.data if time.time() - self.t < 3 * LHM_INTERVAL + 2 else None

    def watchdog(self):
        """v0.3.7: figlio vivo ma muto da 60 s (bloccato) -> kill; run() lo rilancia."""
        while True:
            time.sleep(10)
            p = self.proc
            if p is not None and p.poll() is None and time.time() - max(self.t, self.started) > 60:
                log("Tab2Sensors muto da 60 s: lo chiudo")
                try:
                    p.kill()
                except Exception:
                    pass

    def send(self, line):
        """v0.3.1: comando a Tab2Sensors (SET <id> <pct> / AUTO <id>); errori ignorati
        (se il figlio e' morto viene rilanciato e il ciclo successivo ripete il comando)."""
        p = self.proc
        if p is None or p.poll() is not None:
            return False
        try:
            with self.wlock:
                p.stdin.write((line + "\n").encode("utf-8"))
                p.stdin.flush()
            return True
        except Exception:
            return False


# --- v0.5.0: schede video disattivate in Windows ---
DISPLAY_CLASS = "{4d36e968-e325-11ce-bfc1-08002be10318}"
GPU_OFF = {"t": 0.0, "names": set()}


def read_disabled_gpus():
    """Nomi (minuscoli) delle schede video TUTTE disattivate (problema 22). Solo lettura, senza admin."""
    cm = ctypes.WinDLL("cfgmgr32")
    flt = 0x200                                    # CM_GETIDLIST_FILTER_CLASS
    n = W.ULONG(0)
    if cm.CM_Get_Device_ID_List_SizeW(ctypes.byref(n), DISPLAY_CLASS, flt) or not n.value:
        return set()
    buf = ctypes.create_unicode_buffer(n.value)
    if cm.CM_Get_Device_ID_ListW(DISPLAY_CLASS, buf, n, flt):
        return set()
    off, on = set(), set()
    for dev_id in ctypes.wstring_at(buf, n.value).split(chr(0)):
        if not dev_id:
            continue
        inst = W.DWORD(0)
        if cm.CM_Locate_DevNodeW(ctypes.byref(inst), dev_id, 0):     # non presente: ignorata
            continue
        name = ""
        for prop in (0x0D, 0x01):                  # FRIENDLYNAME, DEVICEDESC
            val, size = ctypes.create_unicode_buffer(512), W.ULONG(1024)
            if not cm.CM_Get_DevNode_Registry_PropertyW(inst, prop, None, val, ctypes.byref(size), 0):
                name = val.value.strip().lower()
                break
        status, problem = W.ULONG(0), W.ULONG(0)
        if not name or cm.CM_Get_DevNode_Status(ctypes.byref(status), ctypes.byref(problem), inst, 0):
            continue
        (off if status.value & 0x400 and problem.value == 22 else on).add(name)
    return off - on


def disabled_gpus():
    now = time.time()
    if now - GPU_OFF["t"] >= 3:
        GPU_OFF["t"] = now
        try:
            names = read_disabled_gpus()
        except Exception as e:                     # nel dubbio nessuna scheda "spenta"
            names = set()
            log("stato schede video non letto:", e)
        if names != GPU_OFF["names"]:
            log("schede video disattivate:", ", ".join(sorted(names)) or "nessuna")
        GPU_OFF["names"] = names
    return GPU_OFF["names"]


class FanControl:
    """v0.3.1: a ogni campione calcola la % di ogni ventola controllata e la manda a
    Tab2Sensors. Le ventole senza voce in fan_ctl restano al BIOS (si manda AUTO una
    volta sola quando una voce viene tolta)."""

    def __init__(self, reader):
        self.reader = reader
        self.last = {}                             # fan_id -> % inviata
        self.ctl_of = {}                           # fan_id -> id del controllo
        self.tsm = {}                              # v0.4.8: fan_id -> temperatura filtrata (media mobile)
        self.state = "pronto"

    def step(self, hw_list):
        cfg = USER_CFG.get("fan_ctl") or {}
        cpu = next((g for g in hw_list if g["kind"] == "cpu"), None)
        cpu_t = _main_temp(cpu) if cpu else None
        emerg = bool(cpu_t and cpu_t["c"] is not None and cpu_t["c"] >= FAN_EMERG_C)
        active = 0
        for g in hw_list:
            for f in g["fans"]:
                ctl = f.get("ctl")
                if not ctl:
                    continue
                fid = f.get("id")
                self.ctl_of[fid] = ctl["id"]
                c = cfg.get(fid)
                if not c or c["mode"] == "bios":
                    continue
                if c["mode"] != "curve":
                    self.tsm.pop(fid, None)
                if c["mode"] == "fixed":
                    want = float(c["pct"])
                elif (c.get("ref") or "").partition("|")[0].strip().lower() in disabled_gpus():
                    want = 0.0                       # v0.5.0: scheda della curva disattivata
                    self.tsm.pop(fid, None)
                    ctl["gpu_off"] = True
                else:
                    hit = resolve_temp(hw_list, c["temp"], c.get("ref"))
                    t = hit[2]["c"] if hit else None
                    # v0.4.8: media mobile esponenziale (smooth secondi); sensore perso = niente filtro
                    sm = float(c.get("smooth") or 0)
                    if t is not None and sm > 0:
                        pv = self.tsm.get(fid)
                        a = 1.0 - math.exp(-SAMPLE_INTERVAL / sm)
                        tf = t if pv is None else pv + a * (t - pv)
                        self.tsm[fid] = tf
                        ctl["temp_raw"], ctl["smooth"] = t, sm
                        t_use = tf
                    else:
                        self.tsm.pop(fid, None)
                        t_use = t
                    # 2026-11-22 v0.4.7 (sostituito): la curva usava direttamente t
                    want = curve_pct(c["pts"], t_use) if t_use is not None else 100.0   # sensore perso: 100%
                    ctl["temp"] = round(t_use, 1) if (t_use is not None and sm > 0) else t_use
                    if t is None:
                        ctl["lost"] = True           # v0.3.8: la pagina e l'APK lo possono dire
                if emerg:
                    want = 100.0
                want = max(FAN_MIN_PCT, min(100.0, want))
                prev = self.last.get(fid)
                if prev is not None and want < prev:               # discesa graduale
                    want = max(want, prev - FAN_DOWN_STEP * SAMPLE_INTERVAL)
                want = round(want, 1)
                if fid not in self.last:             # v0.3.9: prima volta da quando il server gira
                    log("ventola %s all'avvio: registro %s%% (sw=%s)" % (f["name"], f.get("pct"), ctl.get("sw")))
                if FAN_FAILSAFE_PCT is not None:
                    self.reader.send("FAILSAFE %s %.0f" % (ctl["id"], FAN_FAILSAFE_PCT))
                if self.reader.send("SET %s %.1f" % (ctl["id"], want)):
                    self.last[fid] = want
                ctl["mode"], ctl["target"] = c["mode"], want
                active += 1
        for fid in [k for k in self.last if (cfg.get(k) or {}).get("mode", "bios") == "bios"]:         # voce tolta: torna al BIOS
            if fid in self.ctl_of and self.reader.send("AUTO " + self.ctl_of[fid]):
                log("ventola %s: BIOS" % fid)
            self.last.pop(fid, None)
        self.state = ("EMERGENZA CPU >= %d °C: 100%%" % FAN_EMERG_C if emerg else
                      "%d ventole controllate" % active if active else "tutte al BIOS")


def parse_lhm(data):
    """-> (res compatibile v0.1.0, sensors: {hw:[...], pairs:[...]})."""
    leaves = []
    walk_lhm(data, [], leaves)
    res = {"gpu_name": None, "gpu_load": None, "gpu_temp": None,
           "gpu_mem_load": None, "cpu_temp": None, "temps": [], "src": "lhm"}
    groups = {}                                   # id hardware -> gruppo
    for path, text, value, img, node in leaves:
        hw = path[2] if len(path) > 2 else ""          # hardware di primo livello
        sub = path[-2] if len(path) >= 4 else hw       # hardware o sotto-hardware (SuperIO)
        hw_l = hw.lower()
        txt_l = text.lower()
        num = parse_num(value)
        if num is None:
            continue
        stype = sensor_type(node, path, value)
        is_temp = stype == "Temperature"
        if is_temp and num <= 0:                       # 0 °C = non leggibile (es. CPU senza admin)
            continue
        is_gpu = hw_is_gpu(hw_l, img)
        # --- campi v0.1.0 (stessa logica) ---
        if is_gpu:
            res["gpu_name"] = res["gpu_name"] or hw
            if "%" in value and txt_l in ("gpu core", "d3d 3d", "gpu"):
                res["gpu_load"] = num if res["gpu_load"] is None else max(res["gpu_load"], num)
            elif "%" in value and "memory" in txt_l and res["gpu_mem_load"] is None:
                res["gpu_mem_load"] = num
            elif is_temp and ("core" in txt_l or txt_l == "gpu") and res["gpu_temp"] is None:
                res["gpu_temp"] = num
        if is_temp:
            if res["cpu_temp"] is None and ("package" in txt_l or "tctl" in txt_l or "core (tctl/tdie)" in txt_l):
                res["cpu_temp"] = num
            if len(res["temps"]) < 8:
                res["temps"].append({"hw": hw, "name": text, "c": num})
        # --- v0.2.0: tutte le temperature / ventole / controlli per hardware ---
        if stype not in ("Temperature", "Fan", "Control"):
            continue
        sid = node.get("SensorId") or ""
        gid = sid.rsplit("/", 2)[0] if sid.count("/") >= 3 else hw + "|" + sub
        g = groups.get(gid)
        if g is None:
            g = groups[gid] = {"id": gid, "name": sub or hw, "kind": hw_kind(hw_l, img, sid),
                               "temps": [], "fans": [], "_ctl": {}}
        if stype == "Temperature":
            if any(k in txt_l for k in TEMP_LIMIT_WORDS):    # soglie, non letture
                continue
            g["temps"].append({"id": sid or gid + "/" + text, "name": text, "c": r1(num)})
        elif stype == "Fan":
            g["fans"].append({"id": sid or gid + "/" + text, "name": text, "rpm": round(num), "on": num > 0})
        else:
            g["_ctl"][txt_l] = num
            g.setdefault("_ctlid", {})[txt_l] = (sid, node.get("Mode"))
    hw_list = []
    for g in groups.values():
        for f in g["fans"]:                       # % di controllo con lo stesso nome della ventola
            pct = g["_ctl"].get(f["name"].lower())
            f["pct"] = r1(pct)
            cid = g.get("_ctlid", {}).get(f["name"].lower())
            if cid and cid[0] and g["kind"] == "mb":  # v0.3.1: controllabile (solo scheda madre)
                f["ctl"] = {"id": cid[0], "mode": "bios", "sw": cid[1] == "Software"}
        del g["_ctl"]
        g.pop("_ctlid", None)
        if g["temps"] or g["fans"]:
            hw_list.append(g)
    return res, {"src": "lhm", "hw": hw_list, "pairs": make_pairs(hw_list)}


def _main_temp(g):
    """Temperatura rappresentativa di un hardware (core/package/edge/hot spot)."""
    best = None
    for pref in ("package", "tctl", "core (tctl", "gpu core", "core", "edge", "hot spot", "junction"):
        for t in g["temps"]:
            if pref in t["name"].lower():
                return t
    for t in g["temps"]:
        best = t if best is None or (t["c"] or 0) > (best["c"] or 0) else best
    return best


FAN_MAP = {}          # "nome ventola" o "hardware|nome ventola" -> "hardware|nome temperatura"


def load_fan_map():
    """Legge il fan_map_*.json piu' recente accanto allo script (chiavi che iniziano
    con '_' = commenti). Esempio: {"Fan #3": "AMD Radeon Pro VII|GPU"}."""
    # v0.4.4: cartella dati, poi cartella dello script
    files = sorted(glob.glob(os.path.join(DATA_DIR, "fan_map_*.json"))) or \
        sorted(glob.glob(os.path.join(BASE_DIR, "fan_map_*.json")))
    if not files:
        return {}
    try:
        with open(files[-1], encoding="utf-8") as fh:
            m = json.load(fh)
        m = {k.lower(): v for k, v in m.items() if not k.startswith("_") and isinstance(v, str)}
        log("fan map:", os.path.basename(files[-1]), "(%d voci)" % len(m))
        return m
    except Exception as e:
        log("fan map non valida:", e)
        return {}


def _find_temp(hw_list, target):
    """'hardware|temperatura' -> (indice, gruppo, temperatura) oppure (None, None, None)."""
    hwn, _, tn = target.partition("|")
    for gi, g in enumerate(hw_list):
        if g["name"].lower() == hwn.lower():
            for t in g["temps"]:
                if not tn or t["name"].lower() == tn.lower():
                    return gi, g, t
    return None, None, None


# --- v0.2.4: configurazione utente (nomi e abbinamenti) -----------------------
USER_CFG_FILE = os.path.join(BASE_DIR, "fan_config.json")
USER_CFG = {"names": {}, "map": {}, "hidden": [], "plan_reset": {"dow": 3, "hm": "09:00"},
            "adb_ips": ["192.168.1.234"], "fan_ctl": {}, "map_ref": {}}
USER_CFG_LOCK = threading.Lock()
NAME_MAX = 40


def load_user_cfg():
    try:
        with open(USER_CFG_FILE, encoding="utf-8") as fh:
            c = json.load(fh)
        USER_CFG["names"] = {k: v for k, v in (c.get("names") or {}).items() if isinstance(v, str) and v.strip()}
        USER_CFG["map"] = {k: v for k, v in (c.get("map") or {}).items() if isinstance(v, str) and v}
        USER_CFG["hidden"] = [k for k in (c.get("hidden") or []) if isinstance(k, str)]
        USER_CFG["plan_reset"] = _valid_reset(c.get("plan_reset"))
        if "adb_ips" in c:
            USER_CFG["adb_ips"] = _valid_ips(c.get("adb_ips"))
        USER_CFG["fan_ctl"] = _valid_fanctl(c.get("fan_ctl"))
        USER_CFG["map_ref"] = {k: v for k, v in (c.get("map_ref") or {}).items() if isinstance(v, str)}
        log("config utente: %d nomi, %d abbinamenti" % (len(USER_CFG["names"]), len(USER_CFG["map"])))
    except FileNotFoundError:
        pass
    except Exception as e:
        log("fan_config.json non valido:", e)


def _valid_reset(r):
    """{"dow": 0-6 (lunedi'=0), "hm": "HH:MM"}; default giovedi' 09:00."""
    try:
        dow = int(r["dow"])
        hh, mm = [int(x) for x in str(r["hm"]).split(":")]
        if 0 <= dow <= 6 and 0 <= hh <= 23 and 0 <= mm <= 59:
            return {"dow": dow, "hm": "%02d:%02d" % (hh, mm)}
    except Exception:
        pass
    return {"dow": 3, "hm": "09:00"}


def _valid_ips(v):
    """Lista di IPv4 (anche "a, b" come testo); massimo 8."""
    import ipaddress
    if isinstance(v, str):
        v = v.replace(";", ",").split(",")
    out = []
    for x in v or []:
        try:
            ip = str(ipaddress.IPv4Address(str(x).strip()))
        except ValueError:
            continue
        if ip not in out and not ip.startswith("127."):
            out.append(ip)
    return out[:8]


def _valid_fanctl(v):
    """v0.3.1: {fan_id: {"mode": "bios"|"fixed"|"curve", "pct": 0-100, "temp": temp_id,
    "pts": [[gradi, %], ...]}}. pct/curva restano salvati anche con un altro modo (cosi'
    l'APK puo' tornare alla curva). Modo non utilizzabile (es. curve senza punti) = bios."""
    out = {}
    for k, c in (v or {}).items() if isinstance(v, dict) else []:
        if not isinstance(k, str) or len(k) > 200 or not isinstance(c, dict):
            continue
        e = {"mode": "bios"}
        try:
            if c.get("pct") is not None:
                e["pct"] = max(0, min(100, int(round(float(c["pct"])))))
            if c.get("smooth") is not None:                  # v0.4.8: secondi della media della temperatura
                sm = max(0, min(FAN_SMOOTH_MAX, int(round(float(c["smooth"])))))
                if sm:
                    e["smooth"] = sm
            pts = sorted([max(0.0, min(120.0, float(a))), max(0.0, min(100.0, float(b)))]
                         for a, b in (c.get("pts") or [])[:8])
            # 2026-10-28 v0.3.1 (sostituito): pts salvati solo insieme alla temperatura
            if pts:
                e["pts"] = pts
            if isinstance(c.get("temp"), str) and c["temp"] and len(c["temp"]) < 200:
                e["temp"] = c["temp"]
                if isinstance(c.get("ref"), str) and len(c["ref"]) < 300:
                    e["ref"] = c["ref"]
        except (TypeError, ValueError):
            continue
        mode = c.get("mode")
        if (mode == "fixed" and "pct" in e) or (mode == "curve" and "pts" in e and "temp" in e):
            e["mode"] = mode
        if e["mode"] != "bios" or len(e) > 1:
            out[k] = e
    return out


def curve_pct(pts, t):
    """Interpolazione lineare sui punti [gradi, %]; fuori dai punti = primo/ultimo valore."""
    if t <= pts[0][0]:
        return pts[0][1]
    for (t0, p0), (t1, p1) in zip(pts, pts[1:]):
        if t <= t1:
            return p0 + (p1 - p0) * (t - t0) / (t1 - t0) if t1 > t0 else p1
    return pts[-1][1]


def next_weekly_reset(now=None):
    """Prossimo istante (epoch, ora locale) del giorno/ora di plan_reset."""
    import datetime as _dt
    r = USER_CFG.get("plan_reset") or {"dow": 3, "hm": "09:00"}
    hh, mm = [int(x) for x in r["hm"].split(":")]
    t = _dt.datetime.fromtimestamp(now or time.time())
    cand = t.replace(hour=hh, minute=mm, second=0, microsecond=0) + _dt.timedelta(days=(r["dow"] - t.weekday()) % 7)
    if cand <= t:
        cand += _dt.timedelta(days=7)
    return int(cand.timestamp())


def save_user_cfg(c):
    """Valida e salva (scrittura atomica: file temporaneo + os.replace)."""
    names = {}
    for k, v in (c.get("names") or {}).items():
        if isinstance(k, str) and isinstance(v, str) and v.strip() and len(k) < 200:
            names[k] = v.strip()[:NAME_MAX]
    mp = {}
    for k, v in (c.get("map") or {}).items():
        if isinstance(k, str) and isinstance(v, str) and v and len(k) < 200 and len(v) < 200:
            mp[k] = v
    hidden = [k for k in (c.get("hidden") or []) if isinstance(k, str) and len(k) < 200][:500]
    preset = _valid_reset(c.get("plan_reset"))
    ips = _valid_ips(c.get("adb_ips")) if "adb_ips" in c else list(USER_CFG["adb_ips"])
    fctl = _valid_fanctl(c.get("fan_ctl")) if "fan_ctl" in c else dict(USER_CFG["fan_ctl"])
    # v0.3.8: stessa scelta -> si tiene il ref gia' noto; scelta nuova -> ref dal sensore attuale
    hw = _current_hw()
    for k, e in fctl.items():
        e.pop("ref", None)
        old = USER_CFG["fan_ctl"].get(k) or {}
        if e.get("temp"):
            r = old.get("ref") if old.get("temp") == e["temp"] else None
            r = r or _ref_of(hw, e["temp"])
            if r:
                e["ref"] = r
    mref = {}
    for k, v in mp.items():
        if v != "none":
            r = USER_CFG["map_ref"].get(k) if USER_CFG["map"].get(k) == v else None
            r = r or _ref_of(hw, v)
            if r:
                mref[k] = r
    data = {"_cosa": "nomi e abbinamenti ventola->temperatura scelti in http://localhost:8090/config",
            "names": names, "map": mp, "hidden": hidden, "plan_reset": preset, "adb_ips": ips,
            "fan_ctl": fctl, "map_ref": mref}
    tmp = USER_CFG_FILE + ".tmp"
    with USER_CFG_LOCK:
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=1)
        os.replace(tmp, USER_CFG_FILE)
        USER_CFG["names"], USER_CFG["map"], USER_CFG["hidden"] = names, mp, hidden
        USER_CFG["plan_reset"] = preset
        USER_CFG["adb_ips"] = ips
        USER_CFG["fan_ctl"] = fctl
        USER_CFG["map_ref"] = mref
    log("config utente salvata: %d nomi, %d abbinamenti" % (len(names), len(mp)))


def apply_user_names(hw_list):
    """name -> nome utente (orig = nome originale) per hardware, temperature, ventole."""
    nm = USER_CFG["names"]
    hid = set(USER_CFG["hidden"])
    hid.update(k for k, v in USER_CFG["map"].items() if v == "none")   # ventola "non mostrare"
    if not nm and not hid:
        return
    for g in hw_list:
        for o in [g] + g["temps"] + g["fans"]:
            oid = o.get("id") or ""
            lab = nm.get(oid)
            if lab:
                o["orig"], o["name"] = o["name"], lab
            if oid in hid:
                o["hidden"] = True                  # v0.2.5: l'APK salta queste voci


def _find_temp_id(hw_list, tid):
    for gi, g in enumerate(hw_list):
        for t in g["temps"]:
            if t.get("id") == tid:
                return gi, g, t
    return None


def _ref_of(hw_list, tid):
    """v0.3.8: id temperatura -> "nome hardware|nome sensore" (nomi originali)."""
    hit = _find_temp_id(hw_list, tid)
    if not hit:
        return None
    return "%s|%s" % (hit[1].get("orig") or hit[1]["name"], hit[2].get("orig") or hit[2]["name"])


def resolve_temp(hw_list, tid, ref):
    """v0.3.8: con ref cerca hardware e sensore per nome (l'id delle GPU cambia tra gli avvii);
    stesso hardware ma sensore diverso (LHM/solo Windows) -> la sua temperatura principale;
    hardware assente -> None, mai un altro hardware che ha preso lo stesso id. Senza ref: id."""
    if not ref:
        return _find_temp_id(hw_list, tid)
    hn, _, tn = ref.partition("|")
    for gi, g in enumerate(hw_list):
        if (g.get("orig") or g["name"]).lower() != hn.lower():
            continue
        for t in g["temps"]:
            if (t.get("orig") or t["name"]).lower() == tn.lower():
                return gi, g, t
        t = _main_temp(g)
        return (gi, g, t) if t else None
    return None


def _current_hw():
    try:
        return ((SAMPLER.get().get("sensors") or {}).get("hw") or []) if SAMPLER is not None else []
    except Exception:
        return []


def fill_refs(hw_list):
    """v0.3.8, a ogni campione: aggiunge il ref alle voci che non l'hanno, aggiorna l'id se il
    sensore lo ha cambiato, segna "miss" (solo in memoria) se non si trova. Salva in un thread
    a parte: il file sta su Google Drive e il campionamento non deve aspettarlo."""
    changed = False
    for e in list(USER_CFG["fan_ctl"].values()):
        tid = e.get("temp")
        if not tid:
            continue
        if not e.get("ref"):
            r = _ref_of(hw_list, tid)
            if r:
                e["ref"] = r
                changed = True
            continue
        hit = resolve_temp(hw_list, tid, e["ref"])
        if hit is None:
            e["miss"] = True
        else:
            e.pop("miss", None)
            if hit[2].get("id") != tid:
                e["temp"] = hit[2].get("id")
                changed = True
    mp = USER_CFG["map"]
    for k, tid in list(mp.items()):
        if tid == "none":
            continue
        ref = USER_CFG["map_ref"].get(k)
        if not ref:
            r = _ref_of(hw_list, tid)
            if r:
                USER_CFG["map_ref"][k] = r
                changed = True
        else:
            hit = resolve_temp(hw_list, tid, ref)
            if hit and hit[2].get("id") != tid:
                mp[k] = hit[2].get("id")
                changed = True
    if changed:
        threading.Thread(target=_save_quiet, daemon=True).start()


def _save_quiet():
    try:
        save_user_cfg(dict(USER_CFG))
    except Exception as e:
        log("salvataggio ref non riuscito:", e)


# --- v0.4.9: avviso di aggiornamento (sola lettura) ---
UPDATE_REPO = "chicco83/Tab2revamp"
UPDATE_EVERY_S, UPDATE_RETRY_S = 24 * 3600, 3600
UPDATE = {"current": None, "latest": None, "newer": False, "url": None, "checked": None, "error": None}


def package_version():
    """"x.y.z" da ..\\VERSION.txt del pacchetto ("Tab2Monitor 0.3.2 - ..."), None dal repository."""
    try:
        with open(os.path.join(BASE_DIR, "..", "VERSION.txt"), encoding="utf-8", errors="replace") as fh:
            p = fh.readline().split()
        if len(p) >= 2 and p[0] == "Tab2Monitor" and all(x.isdigit() for x in p[1].split(".")):
            return p[1]
    except OSError:
        pass
    return None


def newest_package(releases):
    """Lista di release GitHub -> (versione, url della pagina) del pacchetto piu' alto, o None."""
    best = None
    for r in releases if isinstance(releases, list) else []:
        if not isinstance(r, dict) or r.get("draft") or r.get("prerelease"):
            continue
        for a in r.get("assets") or []:
            m = re.match(r"^Tab2Monitor_v(\d+)\.(\d+)\.(\d+)\.zip$", str(a.get("name")))
            url = str(r.get("html_url"))
            if m and url.startswith("https://github.com/%s/" % UPDATE_REPO):
                v = tuple(int(x) for x in m.groups())
                if best is None or v > best[0]:
                    best = (v, url)
    return (".".join(map(str, best[0])), best[1]) if best else None


def update_loop():
    cur = tuple(int(x) for x in UPDATE["current"].split("."))
    time.sleep(30)
    while True:
        wait = UPDATE_EVERY_S
        try:
            rq = urllib.request.Request("https://api.github.com/repos/%s/releases?per_page=30" % UPDATE_REPO,
                                        headers={"User-Agent": "Tab2Monitor", "Accept": "application/vnd.github+json"})
            with urllib.request.urlopen(rq, timeout=15) as r:
                found = newest_package(json.loads(r.read(2000000).decode("utf-8")))
            newer = bool(found) and tuple(int(x) for x in found[0].split(".")) > cur
            if newer and found[0] != UPDATE["latest"]:
                log("aggiornamento disponibile: pacchetto %s (in uso %s)" % (found[0], UPDATE["current"]))
            UPDATE.update(latest=found[0] if found else None, url=found[1] if found else None,
                          newer=newer, checked=int(time.time()), error=None)
        except Exception as e:
            UPDATE["error"], wait = str(e)[:200], UPDATE_RETRY_S
            log("controllo aggiornamenti non riuscito:", e)
        time.sleep(wait)


def latest_config_page():
    files = []
    for d in [BASE_DIR] + WEB_DIRS:             # v0.4.4: anche ../web del pacchetto
        files += glob.glob(os.path.join(d, "config_page_v*.html"))
    files.sort(key=os.path.basename)
    return files[-1] if files else None


def make_pairs(hw_list):
    """Abbina ogni ventola alla temperatura che la governa, per mostrarle affiancate:
      - ventola elencata in fan_map_*.json -> la temperatura indicata ("map")
      - ventola della GPU          -> temperatura della stessa GPU ("same_hw")
      - ventola con 'cpu'/'pump'/'aio' nel nome (scheda madre) -> temperatura CPU ("cpu")
      - altre ventole della scheda madre -> temperatura piu' alta del chip SuperIO
        ("mb", stima: Windows/LHM non sanno a quale sensore e' legata una ventola)
    'g' e' un indice di gruppo: stesso g = stesso colore sull'APK."""
    cpu = next((g for g in hw_list if g["kind"] == "cpu"), None)
    cpu_t = _main_temp(cpu) if cpu else None
    pairs = []
    for gi, g in enumerate(hw_list):
        for f in g["fans"]:
            n = f["name"].lower()
            # v0.2.4: abbinamento scelto nella pagina /config (per id), ha la precedenza
            uid = USER_CFG["map"].get(f.get("id") or "")
            if uid == "none":                      # l'utente ha scelto "non mostrare"
                continue
            if uid:
                hit = resolve_temp(hw_list, uid, USER_CFG["map_ref"].get(f.get("id") or ""))
                if hit:
                    ugi, ug, ut = hit
                    pairs.append({"fan": f["name"], "rpm": f["rpm"], "pct": f.get("pct"), "fan_hw": g["name"],
                                  "temp": ut["name"], "c": ut["c"], "temp_hw": ug["name"], "how": "user", "g": ugi,
                                  "fan_id": f.get("id"), "temp_id": ut.get("id")})
                    continue
            # v0.3.6: curva attiva -> la temperatura mostrata e' quella che pilota la ventola
            cc = (USER_CFG.get("fan_ctl") or {}).get(f.get("id") or "")
            if cc and cc.get("mode") == "curve" and cc.get("temp") and f.get("ctl"):
                hit = resolve_temp(hw_list, cc["temp"], cc.get("ref"))
                if hit:
                    ugi, ug, ut = hit
                    pairs.append({"fan": f["name"], "rpm": f["rpm"], "pct": f.get("pct"), "fan_hw": g["name"],
                                  "temp": ut["name"], "c": ut["c"], "temp_hw": ug["name"], "how": "user", "g": ugi,
                                  "fan_id": f.get("id"), "temp_id": ut.get("id")})
                    continue
            target = FAN_MAP.get((g["name"] + "|" + f["name"]).lower()) or FAN_MAP.get(n)
            mgi, mg, mt = _find_temp(hw_list, target) if target else (None, None, None)
            if mt is not None:
                pairs.append({"fan": f["name"], "rpm": f["rpm"], "pct": f.get("pct"), "fan_hw": g["name"],
                              "temp": mt["name"], "c": mt["c"], "temp_hw": mg["name"], "how": "map", "g": mgi})
                continue
            if g["kind"] == "gpu":
                t, how, src = _main_temp(g), "same_hw", g
            elif not f["rpm"]:
                continue                            # v0.2.3: header vuoto o ventola ferma
            elif cpu_t and any(k in n for k in ("cpu", "pump", "aio")):
                t, how, src = cpu_t, "cpu", cpu
            elif cpu_t:
                # v0.2.3: sulle schede ASUS le ventole del case seguono di default la CPU
                t, how, src = cpu_t, "cpu_default", cpu
            elif g["temps"]:
                t, how, src = _main_temp(g), "mb", g
            else:
                continue
            # 2026-10-22 v0.2.0 (sostituito): ventole scheda madre -> temperatura piu'
            # alta del SuperIO ("mb"), anche se ferme; tutte finivano su "Temperature #3".
            pairs.append({"fan": f["name"], "rpm": f["rpm"], "pct": f.get("pct"), "fan_hw": g["name"],
                          "temp": t["name"] if t else None, "c": t["c"] if t else None,
                          "temp_hw": src["name"] if (t and src) else None, "how": how, "g": gi})
    return pairs


# =============================================================================
# adb reverse automatico
# =============================================================================
def find_adb(explicit=None):
    cands = [explicit, shutil.which("adb"),
             os.path.join(os.environ.get("LOCALAPPDATA", ""), "Android", "Sdk", "platform-tools", "adb.exe"),
             os.path.join(os.environ.get("ANDROID_HOME", ""), "platform-tools", "adb.exe")]
    for c in cands:
        if c and os.path.isfile(c):
            return c
    return None


class AdbReverse(threading.Thread):
    """Ogni ADB_INTERVAL s: per ogni dispositivo in stato 'device' senza la regola
    tcp:PORT la (ri)crea. Cosi' dopo un riavvio del tablet l'APK torna da sola
    sulla via USB, senza rilanciare lo script .cmd."""

    def __init__(self, adb, port):
        super().__init__(daemon=True)
        self.adb, self.port = adb, port
        self.state = {}                           # seriale -> "ok" / "errore" / "rete"
        self.retry_at = {}                        # v0.2.9: seriale -> istante del prossimo tentativo
        self.seen_clients = set()                 # v0.3.0: IP che hanno chiamato /api/metrics
        self.tried_once = set()                   # IP non fissi gia' provati (una volta sola)
        self.connect_at = {}                      # IP fisso -> prossimo adb connect
        self.local_ips = set()
        try:
            for addrs in psutil.net_if_addrs().values():
                self.local_ips.update(a.address for a in addrs if a.family == 2)
        except Exception:
            pass

    def run_adb(self, *args):
        try:
            r = subprocess.run([self.adb] + list(args), capture_output=True, text=True,
                               timeout=10, creationflags=CREATE_NO_WINDOW)
            return r.returncode, (r.stdout or "") + (r.stderr or "")
        except Exception as e:
            return -1, str(e)

    def check(self):
        rc, out = self.run_adb("devices")
        if rc != 0:
            self.state = {}
            return
        rule = "tcp:%d" % self.port
        seen = {}
        devs = {}
        for line in out.splitlines()[1:]:
            parts = line.split()
            if len(parts) >= 2:
                devs[parts[0]] = parts[1]         # device / unauthorized / offline
        self.connect_wifi(devs, seen)
        for s, st in devs.items():
            if st != "device":
                continue
            if ":" in s:                          # adb via rete (ip:porta): reverse inutile
                continue
            if time.time() < self.retry_at.get(s, 0):
                seen[s] = self.state.get(s, "errore")
                continue
            rc, lst = self.run_adb("-s", s, "reverse", "--list")
            if rc == 0 and rule in lst:
                seen[s] = "ok"
                continue
            rc, msg = self.run_adb("-s", s, "reverse", rule, rule)
            seen[s] = "ok" if rc == 0 else "errore"
            if rc != 0:
                self.retry_at[s] = time.time() + ADB_RETRY_S
            if self.state.get(s) != seen[s] or rc == 0:   # log ai cambi di stato / reverse rifatto
                log("adb reverse %s su %s: %s" % (rule, s, seen[s] if rc == 0 else (msg.strip() or "errore")))
        # 2026-10-22 v0.2.0-v0.2.8 (sostituito): reverse tentato su ogni dispositivo ogni 5 s,
        # anche via rete, con una riga di log a ogni errore (724 righe in 6 h).
        self.state = seen

    def connect_wifi(self, devs, seen):
        """v0.3.0: adb via Wi-Fi. Per ogni IP fisso (da /config) e per gli IP dei client
        di /api/metrics: se <ip>:5555 non e' tra i dispositivi -> adb connect.
        IP fissi: al massimo ogni ADB_CONNECT_S. IP non fissi: una sola volta; se non
        diventano 'device' non si riprova piu' (Mi Box, telefoni, PC...)."""
        fixed = list(USER_CFG.get("adb_ips") or [])
        now = time.time()
        extra = [ip for ip in sorted(self.seen_clients)
                 if ip not in fixed and ip not in self.local_ips and ip not in self.tried_once]
        for ip in fixed + extra:
            serial = "%s:%d" % (ip, ADB_TCP_PORT)
            st = devs.get(serial)
            if st == "device":
                seen[serial] = "rete ok"
            elif st == "unauthorized":
                seen[serial] = "rete: unauthorized"   # serve il consenso sul tablet: non si insiste
            elif st == "offline" and ip in fixed and now >= self.connect_at.get(ip, 0):
                self.connect_at[ip] = now + ADB_CONNECT_S
                self.run_adb("disconnect", serial)        # dopo un riavvio del tablet resta "offline"
                seen[serial] = self._connect(serial)
            elif st == "offline":
                seen[serial] = "rete: offline"
            elif ip in fixed and now < self.connect_at.get(ip, 0):
                seen[serial] = self.state.get(serial, "rete: non raggiungibile")
            else:
                if ip in fixed:
                    self.connect_at[ip] = now + ADB_CONNECT_S
                else:
                    self.tried_once.add(ip)
                seen[serial] = self._connect(serial)
            if self.state.get(serial) != seen[serial]:
                log("adb %s: %s" % (serial, seen[serial]))
            elif st is None and seen[serial] == "rete ok":
                log("adb %s: ricollegato (adb connect)" % serial)

    def _connect(self, serial):
        rc, msg = self.run_adb("connect", serial)
        m = msg.lower()
        if "connected to" in m and "cannot" not in m and "failed" not in m:
            rc2, out = self.run_adb("devices")
            for line in out.splitlines()[1:]:
                parts = line.split()
                if len(parts) >= 2 and parts[0] == serial:
                    return {"device": "rete ok", "unauthorized": "rete: unauthorized"}.get(parts[1], "rete: " + parts[1])
            return "rete ok"
        return "rete: non raggiungibile"

    def run(self):
        while True:
            try:
                self.check()
            except Exception as e:
                log("adb error:", e)
            time.sleep(ADB_INTERVAL)


# =============================================================================
# Campionatore in background
# =============================================================================
# Processi di sistema senza ".exe" nel nome (come li riporta psutil)
SYS_PROCS = ("System", "Registry", "Memory Compression", "Secure System", "vmmem", "vmmemWSL")


class Sampler(threading.Thread):
    """Campiona periodicamente e tiene l'ultimo snapshot pronto per l'HTTP."""

    def __init__(self, gpu_pref=None):
        super().__init__(daemon=True)
        self.lock = threading.Lock()
        self.snapshot = {}
        self._last_net = psutil.net_io_counters()
        self._last_disk = psutil.disk_io_counters()
        self._last_t = time.time()
        self._procs = []
        self._procs_top = None                    # v0.3.5
        self._procs_t = 0
        self._lhm_raw = None
        self._lhm_src = None
        self._lhm_t = 0
        self.sensors = None                       # SensorReader, impostato da main()
        self._gpu_sens = {}
        self._sys = {"procs": None, "threads": None}
        self.gpu_pref = (gpu_pref or "").lower()
        self.pdh = Pdh()
        # v0.2.6: query separata per i processi, raccolta ogni PROC_INTERVAL s
        # (cosi' la % CPU e' la media sugli ultimi 3 s, come con psutil)
        self.pdh_proc = Pdh({"cpu": r"\Process(*)\% Processor Time",
                             "ws": r"\Process(*)\Working Set",
                             "pid": r"\Process(*)\ID Process",
                             "ior": r"\Process(*)\IO Read Bytes/sec",
                             "iow": r"\Process(*)\IO Write Bytes/sec",
                             "geng": r"\GPU Engine(*)\Utilization Percentage",
                             "gmem": r"\GPU Process Memory(*)\Dedicated Usage",
                             "thr": r"\System\Threads",
                             "prc": r"\System\Processes"})
        self.gpus = list_gpus()
        self._gpus_t = time.time()
        self.adb = None                           # AdbReverse, impostato da main()
        self.fanctl = None                        # v0.3.1: FanControl, impostato da main()
        log("GPU:", ", ".join("%s (%s, %d MB)" % (g["name"], g["luid"], g["vram_mb"]) for g in self.gpus) or "nessuna")
        psutil.cpu_percent(percpu=True)               # prima lettura "a vuoto"

    def top_procs(self):
        """v0.2.6: dai contatori PDH. Nomi con ".exe" come psutil (tranne i processi
        di sistema); % CPU divisa per il numero di CPU logiche come nella v0.1.0;
        mb = Working Set (= RSS di psutil)."""
        P = self.pdh_proc
        if not P.ok:
            return self.top_procs_psutil()
        P.collect()
        cpu, ws = P.array_list("cpu"), P.array_list("ws")
        if not cpu or len(cpu) != len(ws):
            return self.top_procs_psutil()
        ncpu = psutil.cpu_count() or 1
        rows = []
        for (n, c), (n2, m) in zip(cpu, ws):
            if n != n2 or n in ("_Total", "Idle") or c is None:
                continue
            name = n if n in SYS_PROCS else n + ".exe"
            rows.append((c / ncpu, m or 0, name))
        thr, prc = P.single("thr"), P.single("prc")
        self._sys = {"procs": int(prc) if prc is not None else len(rows),
                     "threads": int(thr) if thr is not None else None}
        try:
            self._procs_top = self.top_extra(P, cpu, ws)
        except Exception as e:                        # mai far fallire "procs" per il campo nuovo
            self._procs_top = None
            log("procs_top errore:", e)
        rows.sort(key=lambda r: r[0], reverse=True)
        return [{"n": n, "cpu": round(c, 1), "mb": round(m / 1048576)} for c, m, n in rows[:TOP_N]]

    def top_extra(self, P, cpu, ws):
        """v0.3.5: primi TOP_N per RAM, per GPU e per disco (stesse istanze PDH di top_procs)."""
        pid_l, ior, iow = P.array_list("pid"), P.array_list("ior"), P.array_list("iow")
        if not (len(pid_l) == len(cpu) == len(ior) == len(iow)):
            return None
        ram, disk, name_of = [], [], {}
        for i, (n, _) in enumerate(cpu):
            if n in ("_Total", "Idle") or not (n == pid_l[i][0] == ior[i][0] == iow[i][0] == ws[i][0]):
                continue
            name = n if n in SYS_PROCS else n + ".exe"
            if pid_l[i][1] is not None:
                name_of[int(pid_l[i][1])] = name
            ram.append((ws[i][1] or 0, name))
            r, w = ior[i][1] or 0, iow[i][1] or 0
            if r + w >= 1024:                          # sotto 1 KB/s non e' attivita'
                disk.append((r + w, name, r, w))
        ram.sort(reverse=True)
        disk.sort(reverse=True)
        # GPU: % per (pid, scheda) = massimo tra i motori (ognuno somma delle sue istanze)
        eng = {}
        for inst, v in P.array("geng").items():
            lu = luid_of(inst)
            try:
                pid = int(inst.split("_")[1])
            except (ValueError, IndexError):
                continue
            if lu is None or not v:
                continue
            k = (pid, lu, inst.split("_eng_")[-1].split("_engtype_")[0] if "_eng_" in inst else "?")
            eng[k] = eng.get(k, 0.0) + v
        per = {}                                       # (pid, luid) -> [pct, byte]
        for (pid, lu, _), v in eng.items():
            e = per.setdefault((pid, lu), [0.0, 0.0])
            e[0] = max(e[0], v)
        for inst, v in P.array("gmem").items():
            lu = luid_of(inst)
            try:
                pid = int(inst.split("_")[1])
            except (ValueError, IndexError):
                continue
            if lu is not None and v and v >= 1048576:
                per.setdefault((pid, lu), [0.0, 0.0])[1] += v
        gpu = []
        for g in self.gpus:
            lst = [(pct, b, pid) for (pid, lu), (pct, b) in per.items() if lu == g["luid"] and (pct >= 0.1 or b)]
            lst.sort(reverse=True)
            gpu.append({"luid": g["luid"], "list": [
                {"n": name_of.get(pid, "pid %d" % pid), "pct": round(min(pct, 100.0), 1), "mb": round(b / 1048576)}
                for pct, b, pid in lst[:TOP_N]]})
        return {"ram": [{"n": n, "mb": round(m / 1048576)} for m, n in ram[:TOP_N]],
                "gpu": gpu,
                "disk": [{"n": n, "r": round(r), "w": round(w)} for _, n, r, w in disk[:TOP_N]]}

    def top_procs_psutil(self):
        # 2026-10-22 v0.2.5 (sostituito, resta come ripiego se PDH non e' disponibile):
        # psutil.process_iter con num_threads costava ~1,3 s di CPU ogni 3 s.
        # cpu_percent per processo richiede due letture: usiamo il valore
        # accumulato dall'ultima chiamata (ogni PROC_INTERVAL secondi).
        # v0.2.0: nello stesso giro si contano processi e thread (num_threads).
        ncpu = psutil.cpu_count() or 1
        rows = []
        nthr = 0
        for p in psutil.process_iter(["name", "memory_info", "num_threads"]):
            try:
                c = p.cpu_percent(None) / ncpu
                m = p.info["memory_info"].rss if p.info["memory_info"] else 0
                nthr += p.info["num_threads"] or 0
                rows.append((c, m, p.info["name"] or "?"))
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        self._sys = {"procs": len(rows), "threads": nthr}
        rows = [r for r in rows if r[2].lower() not in ("system idle process", "idle")]
        rows.sort(key=lambda r: r[0], reverse=True)
        return [{"n": n, "cpu": round(c, 1), "mb": round(m / 1048576)} for c, m, n in rows[:TOP_N]]

    def cpu_extra(self):
        """Frequenza reale per core (MHz) = frequenza base x % Processor Performance."""
        perf = self.pdh.array("perf")
        base = self.pdh.array("basefreq")
        cores = []
        for name, v in perf.items():
            if "_Total" in name:
                continue
            try:
                grp, idx = name.split(",")
                key = (int(grp), int(idx))
            except ValueError:
                continue
            b = base.get(name)
            if b:
                cores.append((key, b * v / 100.0))
        cores.sort()
        mhz = [round(x) for _, x in cores]
        tot = perf.get("_Total")
        btot = base.get("_Total") or (base and max(base.values()))
        q = self.pdh.single("queue")
        now_mhz = round(btot * tot / 100.0) if (tot and btot) else None
        out = {"mhz_cores": mhz, "mhz_now": now_mhz, "mhz_max": max(mhz) if mhz else None,
               "queue": None if q is None else int(q)}
        if now_mhz:                                   # v0.3.4: scala del gauge (ultima ora)
            t = time.time()
            hist = getattr(self, "_mhz_hist", None)
            if hist is None:
                hist = self._mhz_hist = []
            hist.append((t, now_mhz, out["mhz_max"] or now_mhz))
            while hist and t - hist[0][0] > 3600:
                hist.pop(0)
            out["mhz_lo"] = min(h[1] for h in hist)
            out["mhz_hi"] = max(h[2] for h in hist)
        return out

    def gpu_list(self, now):
        """Una voce per GPU: carico (PDH, come Gestione attivita': massimo tra i motori,
        ognuno somma dei processi), VRAM, temperatura/ventola/potenza (D3DKMT)."""
        if now - self._gpus_t > 60:                # nuove schede / driver riavviato
            self.gpus, self._gpus_t = list_gpus(), now
        eng = {}
        for inst, v in self.pdh.array("gpu_eng").items():
            lu = luid_of(inst)
            if lu is None:
                continue
            k = (lu, inst.split("_eng_")[-1].split("_engtype_")[0] if "_eng_" in inst else "?")
            eng[k] = eng.get(k, 0.0) + v
        load = {}
        for (lu, _), v in eng.items():
            load[lu] = max(load.get(lu, 0.0), v)
        ded = {}
        for inst, v in self.pdh.array("gpu_ded").items():
            lu = luid_of(inst)
            if lu:
                ded[lu] = ded.get(lu, 0.0) + v
        out = []
        for g in self.gpus:
            if now - self._lhm_t < 0.01 or g["luid"] not in self._gpu_sens:
                self._gpu_sens[g["luid"]] = gpu_perfdata(g["h"])
            t, fan, pw = self._gpu_sens[g["luid"]]
            used = ded.get(g["luid"])
            used_mb = round(used / 1048576) if used is not None else None
            out.append({"name": g["name"], "luid": g["luid"],
                        "load": r1(min(load.get(g["luid"], 0.0), 100.0)),
                        "mem_mb": used_mb, "mem_tot_mb": g["vram_mb"],
                        "mem_pct": r1(100.0 * used_mb / g["vram_mb"]) if (used_mb is not None and g["vram_mb"]) else None,
                        "temp": r1(t), "fan_rpm": fan, "power_pct": r1(pw), "src": "win"})
        return out

    def check_missing_gpus(self, gpus, known, now):
        """v0.4.2: GPU che Windows vede e LHM no (elencate solo all'avvio del lettore):
        dopo GPU_MISSING_S secondi si chiude Tab2Sensors, che SensorReader rilancia."""
        # solo GPU con temperatura da Windows: senza sensori nemmeno LHM le mette nell'elenco
        miss = sorted(set(g["name"] for g in gpus if g["name"].lower() not in known and g.get("temp") is not None
                          and "remote" not in g["name"].lower() and "microsoft" not in g["name"].lower()))
        if not miss:
            self._gpu_miss_t = None
            return
        if getattr(self, "_gpu_miss_t", None) is None:
            self._gpu_miss_t = now
            return
        r = self.sensors
        if (r is None or now - self._gpu_miss_t < GPU_MISSING_S or now - getattr(self, "_gpu_restart_t", 0) < GPU_RESTART_S
                or r.proc is None or r.proc.poll() is not None or now - r.started < GPU_MISSING_S):
            return
        self._gpu_restart_t, self._gpu_miss_t = now, None
        log("GPU non viste da LHM (%s): rilancio Tab2Sensors" % ", ".join(miss))
        try:
            # v0.4.5: ventole al BIOS prima del kill (vedi testata); il FanControl le riprende
            # al primo campione del nuovo Tab2Sensors
            if r.send("AUTOALL"):
                time.sleep(1.0)
            if self.fanctl is not None:
                self.fanctl.last.clear()
            r.proc.kill()
        except Exception:
            pass

    def primary_gpu(self, gpus):
        """GPU mostrata nei campi lhm.gpu_* : --gpu <nome> se dato, altrimenti la prima
        elencata da DXGI (= la scheda che pilota il monitor principale)."""
        if not gpus:
            return None
        if self.gpu_pref:
            for g in gpus:
                if self.gpu_pref in g["name"].lower():
                    return g
        return gpus[0]

    def sample(self):
        now = time.time()
        dt = max(now - self._last_t, 0.001)
        per = psutil.cpu_percent(percpu=True)
        vm = psutil.virtual_memory()
        sw = psutil.swap_memory()
        freq = psutil.cpu_freq()
        self.pdh.collect()

        net = psutil.net_io_counters()
        dio = psutil.disk_io_counters()
        net_rx = (net.bytes_recv - self._last_net.bytes_recv) / dt
        net_tx = (net.bytes_sent - self._last_net.bytes_sent) / dt
        d_r = d_w = 0
        if dio and self._last_disk:
            d_r = (dio.read_bytes - self._last_disk.read_bytes) / dt
            d_w = (dio.write_bytes - self._last_disk.write_bytes) / dt
        self._last_net, self._last_disk, self._last_t = net, dio, now

        disks = []
        ld_r, ld_w, ld_idle = self.pdh.array("ld_r"), self.pdh.array("ld_w"), self.pdh.array("ld_idle")
        for part in psutil.disk_partitions(all=False):
            if "cdrom" in part.opts or not part.fstype:
                continue
            try:
                u = psutil.disk_usage(part.mountpoint)
            except (PermissionError, OSError):
                continue
            dk = {"m": part.mountpoint, "pct": u.percent,
                  "used_gb": round(u.used / 1e9, 1), "tot_gb": round(u.total / 1e9, 1)}
            inst = part.mountpoint.rstrip("\\")          # "C:\\" -> "C:" (istanza PDH)
            if inst in ld_r and inst in ld_w:             # volumi senza contatori (es. G: Drive): r/w omessi
                dk["r"], dk["w"] = round(ld_r[inst]), round(ld_w[inst])
                if inst in ld_idle:
                    dk["busy"] = r1(max(0.0, min(100.0, 100.0 - ld_idle[inst])))
            disks.append(dk)

        if now - self._procs_t >= PROC_INTERVAL:
            self._procs = self.top_procs()
            self._procs_t = now
        if now - self._lhm_t >= LHM_INTERVAL:
            # 1) Tab2Sensors (libreria LHM nel progetto)  2) app LHM con web server
            self._lhm_raw = self.sensors.get() if self.sensors else None
            self._lhm_src = "lib" if self._lhm_raw else None
            if self._lhm_raw is None:
                self._lhm_raw = read_lhm_raw()
                self._lhm_src = "lhm" if self._lhm_raw else None
            self._lhm_t = now

        gpus = self.gpu_list(now)
        lhm, sensors = None, None
        if self._lhm_raw:
            try:
                lhm, sensors = parse_lhm(self._lhm_raw)
            except Exception as e:
                log("LHM parse error:", e)
        pg = self.primary_gpu(gpus)
        if lhm is None and pg:
            # Senza LHM: campi v0.1.0 riempiti con i dati di Windows della GPU principale
            temps = [{"hw": g["name"], "name": "GPU", "c": g["temp"]} for g in gpus if g["temp"] is not None]
            lhm = {"gpu_name": pg["name"], "gpu_load": pg["load"], "gpu_temp": pg["temp"],
                   "gpu_mem_load": pg["mem_pct"], "cpu_temp": None, "temps": temps[:8], "src": "win"}
        elif lhm is not None and pg and lhm["gpu_load"] is None:
            lhm["gpu_name"], lhm["gpu_load"] = pg["name"], pg["load"]
        if sensors is None:
            # Senza LHM: solo le GPU (temperatura e ventola da D3DKMT)
            hw = [{"id": g["luid"], "name": g["name"], "kind": "gpu",
                   "temps": [{"id": "win/" + g["luid"] + "/temp", "name": "GPU", "c": g["temp"]}] if g["temp"] is not None else [],
                   "fans": [{"id": "win/" + g["luid"] + "/fan", "name": "GPU Fan", "rpm": g["fan_rpm"], "pct": None, "on": True}] if g["fan_rpm"] else []}
                  for g in gpus]
            hw = [h for h in hw if h["temps"] or h["fans"]]
            sensors = {"src": "win", "hw": hw}
        else:
            # GPU che LHM non vede (es. MI50 / "Radeon Pro VII" con driver Pro): da Windows
            known = set(h["name"].lower() for h in sensors["hw"])
            self.check_missing_gpus(gpus, known, now)          # v0.4.2
            for g in gpus:
                if g["name"].lower() not in known and (g["temp"] is not None or g["fan_rpm"]):
                    sensors["hw"].append({"id": g["luid"], "name": g["name"], "kind": "gpu", "src": "win",
                                          "temps": [{"id": "win/" + g["luid"] + "/temp", "name": "GPU", "c": g["temp"]}] if g["temp"] is not None else [],
                                          "fans": [{"id": "win/" + g["luid"] + "/fan", "name": "GPU Fan", "rpm": g["fan_rpm"], "pct": None, "on": True}] if g["fan_rpm"] else []})
            sensors["src"] = self._lhm_src
            if lhm is not None:
                lhm["src"] = self._lhm_src
                if pg and not lhm["gpu_mem_load"] and pg["mem_pct"] is not None:
                    lhm["gpu_mem_load"] = pg["mem_pct"]     # LHM a volte da' 0: uso Windows

        apply_user_names(sensors["hw"])              # v0.2.4: nomi scelti dall'utente
        if self._lhm_src == "lib":
            fill_refs(sensors["hw"])                 # v0.3.8: abbinamenti legati al sensore, non all'id
        if self.fanctl is not None and self._lhm_src == "lib":
            try:
                self.fanctl.step(sensors["hw"])      # v0.3.1: controllo ventole
            except Exception as e:
                log("fan control error:", e)
        sensors["pairs"] = make_pairs(sensors["hw"])

        snap = {
            "v": VERSION,
            "ts": int(now),
            "host": platform.node(),
            "cpu": dict({"pct": round(sum(per) / len(per), 1) if per else 0,
                         "cores": [round(x) for x in per],
                         "mhz": round(freq.current) if freq else None},
                        **self.cpu_extra()),
            "ram": {"pct": vm.percent, "used_gb": round((vm.total - vm.available) / 1e9, 1),
                    "tot_gb": round(vm.total / 1e9, 1)},
            "swap": {"pct": sw.percent},
            "disk_io": {"r": round(d_r), "w": round(d_w)},
            "disks": disks,
            "net": {"rx": round(net_rx), "tx": round(net_tx)},
            "uptime_s": int(now - psutil.boot_time()),
            "procs": self._procs,
            "procs_top": self._procs_top,             # v0.3.5
            "lhm": lhm,
            # --- campi aggiunti in v0.2.0 ---
            "sys": self._sys,
            "gpus": gpus,
            "sensors": sensors,
            "claude": CLAUDE.result if CLAUDE else None,      # v0.2.1
            "srv": {"lhm": self._lhm_src,
                    "adb": dict(self.adb.state) if self.adb else None,
                    "http": "1.1",
                    "fanctl": self.fanctl.state if self.fanctl else None,
                    "sensors": ({"age_s": round(now - self.sensors.t) if self.sensors.t else None,
                                 "restarts": self.sensors.restarts} if self.sensors else None),
                    "logq": LOG_Q.qsize()},
        }
        if DISPLAY["ok"]:                             # v0.4.7: omesso se l'API non funziona
            snap["srv"]["display_on"] = DISPLAY["on"]
        if PLAN is not None and PLAN.result:          # v0.2.7: omesso se non disponibile
            snap["claude_plan"] = PLAN.result
        if PLAN is not None:
            snap["srv"]["plan"] = PLAN.state
        with self.lock:
            self.snapshot = snap

    def run(self):
        while True:
            t0 = time.time()
            try:
                self.sample()
            except Exception as e:                    # mai far morire il thread
                log("sample error:", e)
            time.sleep(max(0.05, SAMPLE_INTERVAL - (time.time() - t0)))

    def get(self):
        with self.lock:
            return self.snapshot


SAMPLER = None


# =============================================================================
# v0.2.1 - Utilizzo Claude Code dai log locali
# =============================================================================
CLAUDE_DIR = os.path.join(os.path.expanduser("~"), ".claude", "projects")
CLAUDE_INTERVAL = 45.0                         # s tra due scansioni (mai nel ciclo da 1 s)
CLAUDE_KEEP_S = 8 * 86400                      # si tengono in memoria solo 8 giorni
BLOCK_S = 5 * 3600                             # finestra di utilizzo di 5 ore


def _iso_epoch(ts):
    """'2026-10-21T22:05:39.292Z' (UTC) -> epoch float, None se non valido."""
    try:
        from datetime import datetime, timezone
        return datetime.strptime(ts[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc).timestamp()
    except Exception:
        return None


class ClaudeUsage(threading.Thread):
    """Scansione incrementale dei .jsonl di Claude Code: per ogni file ricorda
    l'offset gia' letto e legge solo le righe complete aggiunte dopo. Per ogni riga
    "type":"assistant" tiene (ora, token, output, cache_read, modello), deduplicando
    per message.id + requestId (lo stesso messaggio compare piu' volte nei log).
    Del contenuto si usano SOLO i campi usage/model/timestamp/id."""

    def __init__(self, root=CLAUDE_DIR):
        super().__init__(daemon=True)
        self.root = root
        self.offsets = {}                          # file -> byte gia' letti
        self.recs = {}                             # chiave -> (ts, tok, out, cache_r, model)
        self.result = None

    def scan_file(self, f):
        try:
            size = os.path.getsize(f)
        except OSError:
            return
        off = self.offsets.get(f, 0)
        if size < off:                             # file riscritto: si rilegge da capo
            off = 0
        if size == off:
            return
        with open(f, "rb") as fh:
            fh.seek(off)
            data = fh.read(size - off)
        end = data.rfind(b"\n")                   # solo righe complete
        if end < 0:
            return
        self.offsets[f] = off + end + 1
        cutoff = time.time() - CLAUDE_KEEP_S
        for line in data[:end].split(b"\n"):
            if b'"assistant"' not in line or b'"usage"' not in line:
                continue
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if d.get("type") != "assistant":
                continue
            m = d.get("message") or {}
            u = m.get("usage") or {}
            ts = _iso_epoch(d.get("timestamp") or "")
            if ts is None or ts < cutoff:
                continue
            key = (m.get("id") or "") + "|" + (d.get("requestId") or "")
            if key == "|":
                key = "%s|%s" % (f, ts)
            tok = (u.get("input_tokens") or 0) + (u.get("output_tokens") or 0) + \
                  (u.get("cache_creation_input_tokens") or 0)
            self.recs[key] = (ts, tok, u.get("output_tokens") or 0,
                              u.get("cache_read_input_tokens") or 0, m.get("model") or "?")

    def compute(self):
        now = time.time()
        lt = time.localtime(now)
        midnight = time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday, 0, 0, 0, 0, 0, -1))
        cutoff = now - CLAUDE_KEEP_S
        self.recs = {k: v for k, v in self.recs.items() if v[0] >= cutoff}
        rows = sorted(self.recs.values())
        res = {"today_tok": 0, "today_out": 0, "today_cache_r": 0, "today_msgs": 0,
               "block_tok": 0, "week_tok": 0, "models": [], "scan_ts": int(now)}
        models = {}
        for ts, tok, out, cr, mdl in rows:
            if ts >= now - 7 * 86400:
                res["week_tok"] += tok
            if ts >= midnight:
                res["today_tok"] += tok
                res["today_out"] += out
                res["today_cache_r"] += cr
                res["today_msgs"] += 1
                if not mdl.startswith("<"):        # es. "<synthetic>": non e' un modello
                    models[mdl] = models.get(mdl, 0) + tok
        # Finestra di 5 h (logica tipo ccusage): un blocco inizia all'ora intera del
        # primo messaggio e dura 5 h; si apre un blocco nuovo se un messaggio cade
        # oltre la fine del blocco o dopo una pausa >= 5 h dall'ultimo messaggio.
        bstart, bend, btok, last = None, None, 0, None
        for ts, tok, out, cr, mdl in rows:
            if bstart is None or ts >= bend or (last is not None and ts - last >= BLOCK_S):
                bstart = ts - (ts % 3600)
                bend, btok = bstart + BLOCK_S, 0
            btok += tok
            last = ts
        if bstart is not None and now < bend:
            res["block_tok"], res["block_start"], res["block_end"] = btok, int(bstart), int(bend)
        res["models"] = [{"m": m, "tok": t} for m, t in
                         sorted(models.items(), key=lambda kv: kv[1], reverse=True)[:3]]
        return res

    def run(self):
        while True:
            t0 = time.time()
            try:
                if os.path.isdir(self.root):
                    for f in glob.glob(os.path.join(self.root, "**", "*.jsonl"), recursive=True):
                        self.scan_file(f)
                    self.result = self.compute()
                else:
                    self.result = None
            except Exception as e:
                log("claude usage error:", e)
            if t0 and not getattr(self, "_logged", False) and self.result is not None:
                log("Claude usage: prima scansione in %.1f s, %d risposte" % (time.time() - t0, len(self.recs)))
                self._logged = True
            time.sleep(CLAUDE_INTERVAL)


CLAUDE = None


# =============================================================================
# v0.2.7 - Limiti del piano Claude (account collegato al PC)
# =============================================================================
CRED_FILE = os.path.join(os.path.expanduser("~"), ".claude", ".credentials.json")
PLAN_URL = "https://api.anthropic.com/api/oauth/usage"      # non documentato: puo' cambiare
PLAN_INTERVAL = 300.0                                        # 5 minuti, cache in mezzo
HIST_FILE = os.path.join(os.environ.get("APPDATA") or os.path.join(os.path.expanduser("~"), "AppData", "Roaming"),
                         "Claude", "plan-usage-history.json")
# Claude Desktop e' un'app MSIX: cio' che scrive in Roaming finisce nella cartella
# virtualizzata del pacchetto. Lo vedono solo i processi figli dell'app (es. Claude Code);
# il servizio no (FileNotFoundError, verificato 2026-10-22) -> si cerca anche li'.
HIST_GLOB = os.path.join(os.environ.get("LOCALAPPDATA") or os.path.join(os.path.expanduser("~"), "AppData", "Local"),
                         "Packages", "Claude_*", "LocalCache", "Roaming", "Claude", "plan-usage-history.json")


# v0.2.9: dal 2026-10-22 17:55 Claude Desktop tiene i dati in %LOCALAPPDATA%\Claude-Data\<pacchetto>\
# (nella vecchia cartella resta solo ".user-data-left.<pacchetto>"); cercata per prima.
HIST_DATA_GLOB = os.path.join(os.environ.get("LOCALAPPDATA") or os.path.join(os.path.expanduser("~"), "AppData", "Local"),
                              "Claude-Data", "*", "plan-usage-history.json")


def hist_file():
    """Il plan-usage-history.json aggiornato piu' di recente tra i percorsi possibili."""
    cands = [f for f in glob.glob(HIST_DATA_GLOB) + [HIST_FILE] + glob.glob(HIST_GLOB) if os.path.isfile(f)]
    return max(cands, key=os.path.getmtime) if cands else HIST_FILE


def short_path(f):
    """Percorso senza la cartella dell'utente (per srv.plan): la home diventa ~."""
    home = os.path.expanduser("~")
    return "~" + f[len(home):] if f.lower().startswith(home.lower()) else f
HIST_INTERVAL = 60.0                                         # il file locale si rilegge ogni minuto
HIST_STALE_S = 5 * 3600                                      # campione piu' vecchio della finestra di 5 h
HIST_FRESH_S = 30 * 60                                       # v0.3.2: campione recente = account in uso


def _reset_epoch(v):
    """'2026-10-22T15:00:00.123+00:00' / '...Z' / epoch -> epoch int (None se non valido)."""
    if isinstance(v, (int, float)):
        return int(v)
    if not isinstance(v, str):
        return None
    try:
        from datetime import datetime, timezone
        d = datetime.fromisoformat(v.replace("Z", "+00:00"))   # Python 3.11+: frazioni ok
        if d.tzinfo is None:
            d = d.replace(tzinfo=timezone.utc)
        return int(d.timestamp())
    except Exception:
        return None


class ClaudePlan(threading.Thread):
    """Ogni PLAN_INTERVAL s: legge il token dal file credenziali (solo in memoria,
    variabile locale), chiama l'endpoint e tiene il risultato. Il token non viene
    mai scritto in log, JSON, config o repository. Se manca il token: nessuna
    chiamata. Se la chiamata fallisce (401, formato cambiato, rete): campo omesso
    e stop finche' il file credenziali non cambia (data di modifica)."""

    def __init__(self):
        super().__init__(daemon=True)
        self.result = None
        self.blocked_mtime = None                  # mtime del file al momento dell'errore
        self.state = "init"
        self.oauth, self.oauth_state, self.oauth_t = None, "init", 0

    def _token(self):
        with open(CRED_FILE, encoding="utf-8") as fh:
            c = (json.load(fh) or {}).get("claudeAiOauth") or {}
        return c.get("accessToken"), c.get("subscriptionType")

    def poll(self):
        """v0.2.8: oauth ogni PLAN_INTERVAL s; se non da' dati, ripiego sul file history."""
        if time.time() - self.oauth_t >= PLAN_INTERVAL:
            self.oauth_t = time.time()
            self.poll_oauth()
            self.oauth, self.oauth_state = self.result, self.state
        h = self.read_history()
        # v0.3.2: l'account in uso e' quello dell'ultimo campione di Claude Desktop; oauth
        # (login della CLI) vince solo se il campione history non e' recente.
        fresh = h is not None and time.time() - h["ts"] < HIST_FRESH_S
        if self.oauth and not fresh:
            self.result, self.state = dict(self.oauth, src="oauth"), "ok (oauth)"
            if h and h.get("accounts"):
                self.result["accounts"] = h["accounts"]
            return
        # 2026-10-22 v0.2.8 (sostituito): oauth sempre prima di history.
        if h:
            self.result = h
            self.state = "ok (history %s, %s)" % (time.strftime("%H:%M", time.localtime(h["ts"])),
                                                  short_path(getattr(self, "hist_path", "")))
        else:
            self.result = None
            self.state = ("no_token" if self.oauth_state in ("no_token", "no_file") else self.oauth_state) + "+no_history"
            if getattr(self, "hist_err", None):
                self.state += " (%s)" % self.hist_err.strip()

    def read_history(self):
        """Campione piu' recente di plan-usage-history.json (Claude Desktop):
        {"version":2,"samples":[{"t":ms|s,"org":..,"u":{"fh":%5h,"sd":%7gg}}]}.
        Si usano solo t e u; l'org serve solo a scegliere l'ultimo account usato."""
        try:
            self.hist_path = hist_file()
            with open(self.hist_path, encoding="utf-8") as fh:
                d = json.load(fh)
            best = None
            per_org = {}                                       # v0.3.3: ultimo campione utile per account
            for smp in d.get("samples") or []:
                t = smp.get("t")
                u = smp.get("u") or {}
                # v0.3.2: valgono anche i campioni con solo "xu" (account aziendale)
                # 2026-10-22 v0.2.8: ... or ("fh" not in u and "sd" not in u): continue
                if not isinstance(t, (int, float)) or not any(k in u for k in ("fh", "sd", "xu")):
                    continue
                t = t / 1000.0 if t > 1e12 else float(t)       # millisecondi -> secondi
                o = str(smp.get("org") or "")[:8]
                if o not in per_org or t > per_org[o][0]:
                    per_org[o] = (t, u)
                if best is None or t > best[0]:
                    best = (t, u)
            if best is None:
                self.hist_err = "nessun campione"
                return None
            t, u = best
            res = {"src": "history", "ts": int(t)}
            if u.get("fh") is not None:
                res["session"] = {"pct": round(float(u["fh"]))}
                if time.time() - t > HIST_STALE_S:
                    res["session"]["stale"] = True
            if u.get("sd") is not None:
                res["weekly"] = {"pct": round(float(u["sd"])), "reset": next_weekly_reset()}
            if u.get("xu") is not None:                       # v0.3.2: utilizzo extra (%)
                res["extra"] = {"pct": round(float(u["xu"]), 1)}
            accs = []
            for o, (ot, ou) in sorted(per_org.items(), key=lambda kv: -kv[1][0]):
                a = {"id": o, "ts": int(ot), "current": ot == t}
                if ou.get("fh") is not None:
                    a["session"] = {"pct": round(float(ou["fh"]))}
                    if time.time() - ot > HIST_STALE_S:
                        a["session"]["stale"] = True
                if ou.get("sd") is not None:
                    a["weekly"] = {"pct": round(float(ou["sd"]))}
                if ou.get("xu") is not None:
                    a["extra"] = {"pct": round(float(ou["xu"]), 1)}
                accs.append(a)
            res["accounts"] = accs
            self.hist_err = None
            return res
        except Exception as e:
            self.hist_err = "%s %s" % (type(e).__name__, getattr(e, "errno", "") or "")
            return None

    def poll_oauth(self):
        try:
            mtime = os.path.getmtime(CRED_FILE)
        except OSError:
            self.result, self.state = None, "no_file"
            return
        if self.blocked_mtime is not None and mtime == self.blocked_mtime:
            self.result = None                       # errore precedente: niente tentativi
            return
        self.blocked_mtime = None
        try:
            tok, sub = self._token()
        except Exception:
            self.result, self.state = None, "file_illeggibile"
            return
        if not tok:
            self.result, self.state = None, "no_token"
            return
        req = urllib.request.Request(PLAN_URL, headers={
            "Authorization": "Bearer " + tok, "anthropic-beta": "oauth-2025-04-20",
            "Accept": "application/json", "User-Agent": "tab2monitor/" + VERSION})
        tok = None
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                d = json.loads(r.read().decode("utf-8"))
            res = {"ts": int(time.time())}
            if sub:
                res["plan"] = str(sub).capitalize()
            for src, dst in (("five_hour", "session"), ("seven_day", "weekly"),
                             ("seven_day_opus", "weekly_opus")):
                w = d.get(src)
                if isinstance(w, dict) and w.get("utilization") is not None:
                    res[dst] = {"pct": round(float(w["utilization"])), "reset": _reset_epoch(w.get("resets_at"))}
            if "session" not in res and "weekly" not in res:
                raise ValueError("formato inatteso")
            self.result, self.state = res, "ok"
        except Exception as e:
            # niente dettagli della richiesta nel log (contiene l'intestazione col token)
            code = getattr(e, "code", None)
            self.result, self.state = None, "errore %s" % (code or type(e).__name__)
            self.blocked_mtime = mtime
            log("claude_plan: %s, sospeso finche' le credenziali non cambiano" % self.state)

    def run(self):
        while True:
            try:
                self.poll()
            except Exception as e:
                log("claude_plan errore:", type(e).__name__)
            time.sleep(HIST_INTERVAL)


PLAN = None


# --- HTTP --------------------------------------------------------------------
class Handler(BaseHTTPRequestHandler):
    # v0.2.0: HTTP/1.1 = connessione persistente (keep-alive). Funziona perche'
    # ogni risposta ha Content-Length; il client riusa lo stesso socket.
    # 2026-10-21 v0.1.0: protocol_version di default "HTTP/1.0" (una connessione TCP
    # per richiesta).
    protocol_version = "HTTP/1.1"
    timeout = HTTP_IDLE_TIMEOUT                   # chiude i socket keep-alive inattivi

    def _send(self, code, body, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/api/metrics":
            ip = self.client_address[0]
            if SAMPLER is not None and SAMPLER.adb is not None and not ip.startswith("127."):
                SAMPLER.adb.seen_clients.add(ip)          # v0.3.0: candidati per adb connect
            body = json.dumps(SAMPLER.get(), separators=(",", ":")).encode("utf-8")
            self._send(200, body, "application/json; charset=utf-8")
        elif path == "/config":                    # v0.2.4: pagina nomi/abbinamenti
            f = latest_config_page()
            if not f:
                self._send(404, b"pagina config non trovata", "text/plain")
                return
            with open(f, "rb") as fh:
                self._send(200, fh.read(), "text/html; charset=utf-8")
        elif path == "/api/info":                  # v0.4.4
            self._send(200, json.dumps(server_info(HTTP_PORT)).encode("utf-8"),
                       "application/json; charset=utf-8")
        elif path == "/api/update":                # v0.4.9
            self._send(200, json.dumps(UPDATE).encode("utf-8"), "application/json; charset=utf-8")
        elif path == "/apk":                       # v0.4.4: installazione dal browser del tablet
            f = latest_apk()
            if not f:
                self._send(404, b"APK non presente / APK not available", "text/plain")
                return
            with open(f, "rb") as fh:
                body = fh.read()
            self.send_response(200)
            self.send_header("Content-Type", "application/vnd.android.package-archive")
            self.send_header("Content-Disposition", 'attachment; filename="%s"' % os.path.basename(f))
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif path == "/api/config":
            body = json.dumps(USER_CFG, ensure_ascii=False).encode("utf-8")
            self._send(200, body, "application/json; charset=utf-8")
        elif path in ("/", "/index.html"):
            f = latest_dashboard()
            if not f:
                self._send(404, b"dashboard non trovata", "text/plain")
                return
            with open(f, "rb") as fh:
                self._send(200, fh.read(), "text/html; charset=utf-8")
        else:
            self._send(404, b"not found", "text/plain")

    def do_POST(self):
        if self.path.split("?")[0] == "/api/fan":
            self.post_fan()
            return
        # v0.2.4: salva la configurazione; accettata solo da 127.0.0.1 (il PC stesso,
        # o il tablet via adb reverse), non dalla rete Wi-Fi
        if self.path.split("?")[0] != "/api/config":
            self._send(404, b"not found", "text/plain")
            return
        if self.client_address[0] != "127.0.0.1":
            self._send(403, b"solo da localhost", "text/plain")
            return
        try:
            n = int(self.headers.get("Content-Length") or 0)
            if n <= 0 or n > 65536:
                raise ValueError("dimensione")
            save_user_cfg(json.loads(self.rfile.read(n).decode("utf-8")))
            self._send(200, b'{"ok":true}', "application/json")
        except Exception as e:
            self._send(400, ('{"ok":false,"err":%s}' % json.dumps(str(e))).encode("utf-8"), "application/json")

    def post_fan(self):
        """v0.3.1: comando ventola dall'APK: {"id": fan_id, "mode": "bios"|"fixed"|"curve",
        "pct": N} (per "curve" si riusa la curva gia' salvata, se c'e', oppure "pts"/"temp").
        Accettato da 127.0.0.1 (PC, tablet via adb reverse) e dagli IP fissi di /config."""
        ip = self.client_address[0]
        if ip != "127.0.0.1" and ip not in (USER_CFG.get("adb_ips") or []):
            self._send(403, b"solo da localhost o dagli IP dei tablet", "text/plain")
            return
        try:
            n = int(self.headers.get("Content-Length") or 0)
            if n <= 0 or n > 4096:
                raise ValueError("dimensione")
            c = json.loads(self.rfile.read(n).decode("utf-8"))
            fid, mode = c.get("id"), c.get("mode")
            if not isinstance(fid, str) or mode not in ("bios", "fixed", "curve"):
                raise ValueError("id o mode non validi")
            fctl = dict(USER_CFG.get("fan_ctl") or {})
            e = dict(fctl.get(fid) or {})
            e.update({k: c[k] for k in ("pct", "pts", "temp", "smooth") if k in c})   # v0.4.8: smooth
            e["mode"] = mode
            if mode == "fixed" and e.get("pct") is None:
                e["pct"] = 50
            chk = _valid_fanctl({fid: e}).get(fid) or {"mode": "bios"}
            if chk["mode"] != mode:
                raise ValueError("curva non definita: impostala prima in /config" if mode == "curve" else "valori non validi")
            fctl[fid] = e
            new = dict(USER_CFG)
            new["fan_ctl"] = fctl
            save_user_cfg(new)
            self._send(200, json.dumps({"ok": True, "fan_ctl": USER_CFG["fan_ctl"].get(fid)}).encode("utf-8"),
                       "application/json")
        except Exception as e:
            self._send(400, ('{"ok":false,"err":%s}' % json.dumps(str(e))).encode("utf-8"), "application/json")

    def log_message(self, fmt, *args):            # silenzia il log per richiesta
        pass


# v0.4.3: ricerca automatica del server in rete (UDP). Il tablet manda "TAB2MON?" in broadcast sulla porta
# DISCOVERY_PORT, il server risponde in unicast al mittente. Nessun SO_REUSEADDR (come per la porta HTTP:
# su Windows permetterebbe a due istanze di ascoltare insieme). Se il socket cade, il thread riparte dopo 5 s.
DISCOVERY_PORT = 8091


ANNOUNCE_PORT = 8092                           # v0.4.6
ANNOUNCE_AT = (0, 2, 5, 10, 20)                 # secondi dall'avvio dell'HTTP


def broadcast_targets():
    """v0.4.6: 255.255.255.255 + broadcast di ogni interfaccia IPv4 (esclusi loopback e 169.254)."""
    import ipaddress
    out = ["255.255.255.255"]
    try:
        for addrs in psutil.net_if_addrs().values():
            for ad in addrs:
                if ad.family != 2 or not ad.netmask or ad.address.startswith(("127.", "169.254.")):
                    continue
                b = str(ipaddress.IPv4Network("%s/%s" % (ad.address, ad.netmask), strict=False).broadcast_address)
                if b not in out:
                    out.append(b)
    except Exception as e:
        log("annuncio: interfacce non lette:", e)
    return out


# --- v0.4.7: stato dello schermo del PC (srv.display_on) ---
DISPLAY = {"ok": False, "on": True}


def display_watch():
    """v0.4.7: finestra message-only + RegisterPowerSettingNotification(GUID_CONSOLE_DISPLAY_STATE).
    Data = 0 spento, 1 acceso, 2 attenuato (acceso). In caso di errore DISPLAY["ok"] resta False."""
    try:
        u32 = ctypes.WinDLL("user32", use_last_error=True)
        k32 = ctypes.WinDLL("kernel32", use_last_error=True)
        LRESULT = ctypes.c_ssize_t
        WNDPROC = ctypes.WINFUNCTYPE(LRESULT, W.HWND, W.UINT, W.WPARAM, W.LPARAM)

        class WNDCLASSW(ctypes.Structure):
            _fields_ = [("style", W.UINT), ("lpfnWndProc", WNDPROC), ("cbClsExtra", ctypes.c_int),
                        ("cbWndExtra", ctypes.c_int), ("hInstance", W.HINSTANCE), ("hIcon", W.HICON),
                        ("hCursor", W.HANDLE), ("hbrBackground", W.HBRUSH),
                        ("lpszMenuName", W.LPCWSTR), ("lpszClassName", W.LPCWSTR)]

        class GUID(ctypes.Structure):
            _fields_ = [("d1", W.DWORD), ("d2", W.WORD), ("d3", W.WORD), ("d4", ctypes.c_ubyte * 8)]

        class PBSETTING(ctypes.Structure):           # POWERBROADCAST_SETTING
            _fields_ = [("guid", GUID), ("len", W.DWORD), ("data", ctypes.c_ubyte * 4)]

        u32.DefWindowProcW.argtypes = [W.HWND, W.UINT, W.WPARAM, W.LPARAM]
        u32.DefWindowProcW.restype = LRESULT
        u32.CreateWindowExW.argtypes = [W.DWORD, W.LPCWSTR, W.LPCWSTR, W.DWORD, ctypes.c_int, ctypes.c_int,
                                        ctypes.c_int, ctypes.c_int, W.HWND, W.HMENU, W.HINSTANCE, W.LPVOID]
        u32.CreateWindowExW.restype = W.HWND
        u32.RegisterPowerSettingNotification.argtypes = [W.HANDLE, ctypes.POINTER(GUID), W.DWORD]
        u32.RegisterPowerSettingNotification.restype = W.HANDLE
        u32.GetMessageW.argtypes = [ctypes.POINTER(W.MSG), W.HWND, W.UINT, W.UINT]
        u32.DispatchMessageW.argtypes = [ctypes.POINTER(W.MSG)]
        k32.GetModuleHandleW.restype = W.HMODULE
        WM_POWERBROADCAST, PBT_POWERSETTINGCHANGE = 0x0218, 0x8013

        def proc(hwnd, msg, wp, lp):
            if msg == WM_POWERBROADCAST and wp == PBT_POWERSETTINGCHANGE and lp:
                try:
                    st = ctypes.cast(lp, ctypes.POINTER(PBSETTING)).contents
                    on = st.data[0] != 0
                    if on != DISPLAY["on"] or not DISPLAY["ok"]:
                        log("schermo del PC:", "acceso" if on else "spento", "(stato %d)" % st.data[0])
                    DISPLAY["on"], DISPLAY["ok"] = on, True
                except Exception as e:
                    log("schermo: messaggio non letto:", e)
                return 1
            return u32.DefWindowProcW(hwnd, msg, wp, lp)

        wproc = WNDPROC(proc)                          # riferimento tenuto vivo dal thread
        hinst = k32.GetModuleHandleW(None)
        wc = WNDCLASSW(lpfnWndProc=wproc, hInstance=hinst, lpszClassName="Tab2MonitorDisplay")
        if not u32.RegisterClassW(ctypes.byref(wc)):
            raise OSError("RegisterClassW %d" % ctypes.get_last_error())
        hwnd = u32.CreateWindowExW(0, "Tab2MonitorDisplay", "Tab2Monitor", 0, 0, 0, 0, 0,
                                   W.HWND(-3), None, hinst, None)      # HWND_MESSAGE
        if not hwnd:
            raise OSError("CreateWindowExW %d" % ctypes.get_last_error())
        g = GUID(0x6FE69556, 0x704A, 0x47A0, (ctypes.c_ubyte * 8)(0x8F, 0x24, 0xC2, 0x8D, 0x93, 0x6F, 0xDA, 0x47))
        if not u32.RegisterPowerSettingNotification(hwnd, ctypes.byref(g), 0):   # DEVICE_NOTIFY_WINDOW_HANDLE
            raise OSError("RegisterPowerSettingNotification %d" % ctypes.get_last_error())
        DISPLAY["ok"] = True                           # valore iniziale: acceso
        msg = W.MSG()
        while u32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            u32.TranslateMessage(ctypes.byref(msg))
            u32.DispatchMessageW(ctypes.byref(msg))
    except Exception as e:
        DISPLAY["ok"] = False
        log("stato schermo non disponibile:", e)


def announce_up(http_port):
    """v0.4.6: pacchetto "server acceso" ai tempi ANNOUNCE_AT; errori di invio ignorati."""
    import socket
    payload = json.dumps({"app": "tab2monitor-up", "name": SERVER_NAME or socket.gethostname(),
                          "port": http_port, "version": VERSION}).encode("utf-8")
    t0, sent = time.time(), 0
    for at in ANNOUNCE_AT:
        time.sleep(max(0.0, t0 + at - time.time()))
        targets = broadcast_targets()             # rilette ogni volta: il Wi-Fi puo' arrivare dopo
        sock = None
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            for ip in targets:
                try:
                    sock.sendto(payload, (ip, ANNOUNCE_PORT))
                    sent += 1
                except OSError:
                    pass
        except Exception as e:
            log("annuncio UDP: errore:", e)
        finally:
            if sock is not None:
                sock.close()
    log("annuncio di avvio inviato %d volte su UDP %d (%s)" % (len(ANNOUNCE_AT), ANNOUNCE_PORT, ", ".join(broadcast_targets())))


def discovery_loop(http_port):
    import socket
    name = SERVER_NAME or socket.gethostname()          # v0.4.4: "name" di config.json
    while True:
        sock = None
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.bind(("0.0.0.0", DISCOVERY_PORT))
            log("ricerca automatica UDP in ascolto sulla porta %d" % DISCOVERY_PORT)
            while True:
                data, addr = sock.recvfrom(256)
                if data.strip() != b"TAB2MON?":
                    continue
                reply = json.dumps({"app": "tab2monitor", "name": name, "port": http_port,
                                    "version": VERSION}).encode("utf-8")
                sock.sendto(reply, addr)
        except Exception as e:
            log("ricerca UDP: errore, riprovo tra 5 s:", e)
        finally:
            if sock is not None:
                try: sock.close()
                except Exception: pass
        time.sleep(5)


def load_config(data_dir):
    """v0.4.4: config.json nella cartella dati (facoltativo). Chiavi: port, bind, gpu, claude (bool),
    claude_dir, adb ("auto" / "off" / percorso), sensors (bool), discovery (bool), name."""
    f = os.path.join(data_dir, "config.json")
    try:
        with open(f, encoding="utf-8-sig") as fh:      # -sig: PowerShell 5.1 scrive il BOM
            c = json.load(fh)
        log("config:", f)
        return c if isinstance(c, dict) else {}
    except FileNotFoundError:
        return {}
    except Exception as e:
        log("config.json non valido (ignorato):", e)
        return {}


def main():
    global SAMPLER, CLAUDE, PLAN, DATA_DIR, USER_CFG_FILE, SERVER_NAME, HTTP_PORT, CLAUDE_DIR, LOCAL_LOG, LOCAL_LOG_DIR
    ap = argparse.ArgumentParser(description="Tab2Monitor server " + VERSION)
    # 2026-11-19 v0.4.3: --port default=DEFAULT_PORT, --bind default="0.0.0.0", nessun config.json
    # v0.4.4: default None = "da config.json, altrimenti il valore di sempre"
    ap.add_argument("--data", default=None, help="cartella dati (config.json, fan_config.json)")
    ap.add_argument("--port", type=int, default=None)
    ap.add_argument("--bind", default=None)
    ap.add_argument("--no-discovery", action="store_true", help="niente risposta UDP alla ricerca (8091)")
    ap.add_argument("--adb", default=None, help="percorso di adb.exe (default: PATH o Android SDK)")
    ap.add_argument("--no-adb", action="store_true", help="non gestire adb reverse")
    ap.add_argument("--no-sensors", action="store_true", help="non avviare Tab2Sensors.exe")
    ap.add_argument("--no-claude-plan", action="store_true", help="non leggere i limiti del piano Claude")
    ap.add_argument("--no-claude", action="store_true", help="non leggere i log di Claude Code")
    ap.add_argument("--gpu", default=None, help="parte del nome della GPU principale (es. 9070)")
    a = ap.parse_args()
    try:                                       # v0.4.1: vedi testata
        psutil.Process().nice(psutil.ABOVE_NORMAL_PRIORITY_CLASS)
    except Exception as e:
        log("priorita' non cambiata:", e)
    if a.data:                                 # v0.4.4: cartella dati separata
        DATA_DIR = os.path.abspath(a.data)
        os.makedirs(DATA_DIR, exist_ok=True)
        USER_CFG["adb_ips"] = []               # PC nuovo: nessun tablet adb via rete predefinito
        # log locale nella cartella dati (prima: sempre %LOCALAPPDATA%\Tab2Monitor\server.log, lo stesso
        # file di un'altra copia del server sullo stesso PC)
        LOCAL_LOG_DIR = os.path.join(DATA_DIR, "logs")
        os.makedirs(LOCAL_LOG_DIR, exist_ok=True)
        LOCAL_LOG = os.path.join(LOCAL_LOG_DIR, "server.log")
    USER_CFG_FILE = os.path.join(DATA_DIR, "fan_config.json")
    cfg = load_config(DATA_DIR)
    a.port = a.port or int(cfg.get("port") or DEFAULT_PORT)
    a.bind = a.bind or cfg.get("bind") or "0.0.0.0"
    a.gpu = a.gpu or cfg.get("gpu") or None
    adb_cfg = str(cfg.get("adb") or "auto")
    if adb_cfg.lower() == "off":
        a.no_adb = True
    elif adb_cfg.lower() != "auto" and not a.adb:
        a.adb = adb_cfg
    if cfg.get("sensors") is False:
        a.no_sensors = True
    if cfg.get("claude") is False:
        a.no_claude = True
        a.no_claude_plan = True
    if cfg.get("discovery") is False:
        a.no_discovery = True
    if cfg.get("claude_dir"):
        CLAUDE_DIR = cfg.get("claude_dir")
    SERVER_NAME = cfg.get("name") or None
    HTTP_PORT = a.port
    log("cartella dati:", DATA_DIR)
    FAN_MAP.update(load_fan_map())
    load_user_cfg()
    SAMPLER = Sampler(a.gpu)
    exe = None if a.no_sensors else find_tab2sensors()
    if exe:
        SAMPLER.sensors = SensorReader(exe)
        SAMPLER.sensors.start()
        SAMPLER.fanctl = FanControl(SAMPLER.sensors)   # v0.3.1
    else:
        log("Tab2Sensors.exe non trovato o disattivato: provo l'app LHM su", LHM_URL)
    if not a.no_adb:
        adb = find_adb(a.adb)
        if adb:
            SAMPLER.adb = AdbReverse(adb, a.port)
            SAMPLER.adb.start()
            log("adb reverse automatico con", adb)
        else:
            log("adb non trovato: adb reverse automatico disattivato")
    SAMPLER.start()
    if not a.no_claude:
        CLAUDE = ClaudeUsage(CLAUDE_DIR)            # v0.4.4: claude_dir di config.json
        CLAUDE.start()
    if not a.no_claude_plan:
        PLAN = ClaudePlan()
        PLAN.start()
    log("Tab2Monitor %s su http://%s:%d  (dashboard: %s)" % (VERSION, a.bind, a.port, latest_dashboard()))
    UPDATE["current"] = package_version()                    # v0.4.9
    if UPDATE["current"] and cfg.get("update_check") is not False:
        threading.Thread(target=update_loop, daemon=True).start()
    # v0.2.3: niente SO_REUSEADDR: su Windows permette a un secondo server di mettersi
    # in ascolto sulla stessa porta (successo il 2026-10-22 tra servizio e avvio a mano);
    # cosi' la seconda istanza fallisce e il supervisore riprova ogni 10 s.
    # 2026-10-22 v0.2.2: ThreadingHTTPServer((a.bind, a.port), Handler).serve_forever()
    # v0.2.3: avviato dal supervisore (stdin = pipe) -> se il supervisore termina
    # (es. "schtasks /End /TN Tab2Monitor") la pipe si chiude e il server esce,
    # invece di restare orfano sulla porta (successo il 2026-10-22 con la v0.2.2).
    if sys.stdin is not None and not sys.stdin.isatty():
        def _watch_parent():
            try:
                sys.stdin.read()
            except Exception:
                pass
            log("stdin chiuso (supervisore terminato): esco")
            os._exit(0)
        threading.Thread(target=_watch_parent, daemon=True).start()
    # 2026-11-19 v0.4.3: discovery sempre attiva
    if not a.no_discovery:
        threading.Thread(target=discovery_loop, args=(a.port,), daemon=True).start()   # v0.4.3
    try:                                       # v0.4.4: indirizzi da scrivere sul tablet a mano
        import socket
        ips = sorted({i[4][0] for i in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET)
                      if not i[4][0].startswith("127.")})
        log("indirizzi per il tablet / addresses for the tablet: " +
            ", ".join("http://%s:%d" % (ip, a.port) for ip in ips))
    except Exception:
        pass
    ThreadingHTTPServer.allow_reuse_address = False
    # 2026-11-19 v0.4.5: ThreadingHTTPServer((a.bind, a.port), Handler).serve_forever()
    httpd = ThreadingHTTPServer((a.bind, a.port), Handler)    # porta in ascolto da qui
    threading.Thread(target=display_watch, daemon=True).start()  # v0.4.7: srv.display_on
    if not a.no_discovery:                     # v0.4.6: annuncio "server acceso" al tablet
        threading.Thread(target=announce_up, args=(a.port,), daemon=True).start()
    httpd.serve_forever()


if __name__ == "__main__":
    main()
