# =============================================================================
# Tab2Monitor - aggiornamento della copia installata (tools\update.ps1, da Aggiorna.cmd)
# Versione: v0.1.0 - 2026-12-06 10:00 (ora locale)
# =============================================================================
# Cosa fa: 1) chiede l'amministratore (una conferma UAC)  2) cerca nelle release pubbliche di
# GitHub il pacchetto piu' alto Tab2Monitor_v<x.y.z>.zip  3) mostra versione e note e CHIEDE
# conferma  4) scarica in una cartella scrivibile solo dagli amministratori (sotto Program Files:
# in %TEMP% un programma senza privilegi potrebbe sostituire i file prima dell'esecuzione)
# 5) controlla lo SHA256 (digest dell'asset dato da GitHub, oppure l'asset <zip>.sha256; senza
# nessuno dei due non installa)  6) salva la copia installata  7) lancia il setup del pacchetto
# nuovo con la stessa modalita' di avvio automatico  8) se il server non risponde, ripristina.
# Lo SHA256 protegge da download rovinati, NON da chi controllasse l'account GitHub: per questo
# la versione si conferma a mano e il server non aggiorna mai da solo.
# Sensori: se quelli installati sono una build di prova (VERSION.txt "sensors: ...-mi50") e il
# pacchetto nuovo ha quelli ufficiali, restano quelli installati (-NewSensors per sostituirli).
#
# Uso: Aggiorna.cmd                 controlla, chiede conferma, installa
#      update.ps1 -CheckOnly        solo controllo (senza amministratore)
#      update.ps1 -Rollback         rimette la copia salvata dall'ultimo aggiornamento
#      update.ps1 -ZipFile <zip> -Sha256 <hash> [-Yes]   pacchetto gia' scaricato (senza GitHub)
# =============================================================================
param(
    [switch]$CheckOnly,
    [switch]$Rollback,
    [string]$ZipFile = '',
    [string]$Sha256 = '',
    [switch]$NewSensors,
    [switch]$Yes
)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\common.ps1"

$Repo = 'chicco83/Tab2revamp'
$TaskName = 'Tab2Monitor'
$InstallDir = $T2Root.TrimEnd('\')
$Stage = "$InstallDir-update"
$Backup = "$InstallDir-backup"

function Say([string]$it, [string]$en, [string]$color = '') {
    if ($color) { Write-Host (T $it $en) -ForegroundColor $color } else { Write-Host (T $it $en) }
}
function Pause-T2 { if (-not $Yes) { Read-Host (T 'Invio per chiudere' 'Press Enter to close') | Out-Null } }

# "Tab2Monitor 0.3.2 - data" -> [version]; riga "sensors: x" -> nome cartella dei sensori
function Get-PkgInfo([string]$root) {
    $f = Join-Path $root 'VERSION.txt'
    $i = @{ version = [version]'0.0.0'; sensors = '' }
    if (Test-Path $f) {
        foreach ($l in Get-Content $f) {
            if ($l -match '^Tab2Monitor (\d+\.\d+\.\d+)') { $i.version = [version]$Matches[1] }
            if ($l -match '^sensors:\s*(\S+)') { $i.sensors = $Matches[1] }
        }
    }
    return $i
}

function Find-Release {
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    $rs = Invoke-RestMethod "https://api.github.com/repos/$Repo/releases?per_page=30" -Headers @{ 'User-Agent' = 'Tab2Monitor' } -TimeoutSec 20
    $best = $null
    foreach ($r in $rs) {
        if ($r.draft -or $r.prerelease) { continue }
        foreach ($a in $r.assets) {
            if ($a.name -match '^Tab2Monitor_v(\d+\.\d+\.\d+)\.zip$') {
                $v = [version]$Matches[1]
                if (-not $best -or $v -gt $best.version) {
                    $best = @{ version = $v; name = $a.name; url = $a.browser_download_url; digest = [string]$a.digest
                        shaUrl = ($r.assets | Where-Object { $_.name -eq "$($a.name).sha256" } | Select-Object -First 1).browser_download_url
                        page = $r.html_url; notes = [string]$r.body }
                }
            }
        }
    }
    return $best
}

function Get-AutostartMode {
    $t = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
    if (-not $t) { return 'None' }
    if ($t.Principal.UserId -match '^(SYSTEM|S-1-5-18)$') { return 'Boot' }
    if ("$($t.Principal.RunLevel)" -eq 'Highest') { return 'Logon' }
    return 'LogonUser'
}

function Stop-T2Server {
    Stop-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
    Start-Sleep 2
    # solo i processi avviati dalla cartella installata
    Get-CimInstance Win32_Process | Where-Object { $_.ExecutablePath -and $_.ExecutablePath.StartsWith("$InstallDir\", 'OrdinalIgnoreCase') } |
        ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
    Start-Sleep 1
}

function Mirror([string]$from, [string]$to) {
    & robocopy.exe $from $to /MIR /NFL /NDL /NJH /NJS /NP /R:5 /W:2 | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "robocopy $from -> $to : $LASTEXITCODE" }
}

function Test-Server {
    $port = Get-T2Port
    foreach ($n in 1..12) {
        Start-Sleep 5
        try { $i = Invoke-RestMethod "http://127.0.0.1:$port/api/info" -TimeoutSec 3; return $i } catch { }
    }
    return $null
}

try {
    if (-not (Get-T2Installed)) {
        Say 'Aggiorna vale per la copia installata (Setup.cmd, voce 1). Per la copia portabile: scaricare il nuovo zip.' 'Update works on the installed copy (Setup.cmd, item 1). For a portable copy download the new zip.' Yellow
        Pause-T2; exit 1
    }
    if (-not $CheckOnly -and -not (Test-T2Admin)) {
        $args2 = @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', "`"$PSCommandPath`"")
        if ($Rollback) { $args2 += '-Rollback' }
        if ($NewSensors) { $args2 += '-NewSensors' }
        if ($ZipFile) { $args2 += @('-ZipFile', "`"$((Resolve-Path $ZipFile).Path)`"", '-Sha256', $Sha256) }
        if ($Yes) { $args2 += '-Yes' }
        Start-Process powershell -Verb RunAs -ArgumentList $args2 | Out-Null
        exit 0
    }
    $cur = Get-PkgInfo $InstallDir

    if ($Rollback) {
        if (-not (Test-Path $Backup)) { Say 'Nessuna copia salvata.' 'No saved copy.' Yellow; Pause-T2; exit 1 }
        $old = Get-PkgInfo $Backup
        if (-not $Yes -and -not (Ask-T2YesNo (T "Tornare dalla $($cur.version) alla $($old.version)?" "Go back from $($cur.version) to $($old.version)?") $false)) { exit 0 }
        Stop-T2Server; Mirror $Backup $InstallDir; Start-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
        Say "Ripristinata la versione $($old.version)." "Restored version $($old.version)." Green
        Pause-T2; exit 0
    }

    if ($ZipFile) {
        if ($Sha256 -notmatch '^[0-9a-fA-F]{64}$') { throw 'Con -ZipFile serve -Sha256 (64 cifre esadecimali).' }
        $rel = $null
    } else {
        $rel = Find-Release
        if (-not $rel) { Say 'Nessun pacchetto nelle release di GitHub.' 'No package in the GitHub releases.' Yellow; Pause-T2; exit 0 }
        Say "In uso: $($cur.version)   Ultima release: $($rel.version)" "Installed: $($cur.version)   Latest release: $($rel.version)"
        if ($rel.version -le $cur.version) { Say 'Tab2Monitor e'' aggiornato.' 'Tab2Monitor is up to date.' Green; Pause-T2; exit 0 }
        Write-Host "  $($rel.page)"
        if ($rel.notes) { Write-Host ''; Write-Host $rel.notes; Write-Host '' }
        if ($CheckOnly) { exit 0 }
        if (-not $Yes -and -not (Ask-T2YesNo (T "Installare la $($rel.version)?" "Install $($rel.version)?") $false)) { exit 0 }
    }

    if (Test-Path $Stage) { Remove-Item $Stage -Recurse -Force }
    New-Item -ItemType Directory -Force $Stage | Out-Null
    $zip = Join-Path $Stage 'pacchetto.zip'
    if ($rel) {
        $want = ''
        if ($rel.digest -match '^sha256:([0-9a-fA-F]{64})$') { $want = $Matches[1] }
        elseif ($rel.shaUrl) {
            $f = Join-Path $Stage 'pacchetto.sha256'
            Invoke-WebRequest $rel.shaUrl -OutFile $f -UseBasicParsing -Headers @{ 'User-Agent' = 'Tab2Monitor' }
            if ((Get-Content $f -Raw) -match '^\s*([0-9a-fA-F]{64})') { $want = $Matches[1] }
        }
        if (-not $want) { throw 'La release non ha uno SHA256 (digest o file .sha256): non installo.' }
        Say 'Scarico...' 'Downloading...'
        $ProgressPreference = 'SilentlyContinue'
        Invoke-WebRequest $rel.url -OutFile $zip -UseBasicParsing -Headers @{ 'User-Agent' = 'Tab2Monitor' }
    } else {
        $want = $Sha256
        Copy-Item $ZipFile $zip
    }
    $got = (Get-FileHash $zip -Algorithm SHA256).Hash
    if ($got -ne $want) { throw "SHA256 diverso: atteso $want, scaricato $got. Non installo." }
    Say 'SHA256 corretto.' 'SHA256 verified.' Green
    Expand-Archive $zip -DestinationPath (Join-Path $Stage 'x')
    $new = Get-ChildItem (Join-Path $Stage 'x') -Directory | Select-Object -First 1
    if (-not $new -or -not (Test-Path (Join-Path $new.FullName 'tools\setup.ps1'))) { throw 'Zip non riconosciuto: manca tools\setup.ps1.' }
    $new = $new.FullName
    $ni = Get-PkgInfo $new
    if ($ni.version -le $cur.version -and -not $Yes -and
        -not (Ask-T2YesNo (T "Il pacchetto ($($ni.version)) non e' piu' nuovo di quello installato ($($cur.version)). Continuare?" "The package ($($ni.version)) is not newer than the installed one ($($cur.version)). Continue?") $false)) { exit 0 }
    if (-not $NewSensors -and $cur.sensors -match '-' -and $ni.sensors -notmatch '-') {
        Say "Tengo i sensori installati ($($cur.sensors)) al posto di quelli del pacchetto ($($ni.sensors))." "Keeping the installed sensors ($($cur.sensors)) instead of the package ones ($($ni.sensors))."
        Mirror (Join-Path $InstallDir 'sensors') (Join-Path $new 'sensors')
        (Get-Content (Join-Path $new 'VERSION.txt')) -replace '^sensors:.*', "sensors: $($cur.sensors)" | Set-Content (Join-Path $new 'VERSION.txt') -Encoding ASCII
    }

    $mode = Get-AutostartMode
    $useClaude = [bool](Get-T2Config).claude
    Say "Salvo la versione $($cur.version) in $Backup ..." "Saving version $($cur.version) to $Backup ..."
    Mirror $InstallDir $Backup
    Stop-T2Server
    $sa = @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', "`"$new\tools\setup.ps1`"", '-Action', 'Install', '-Autostart', $mode,
        '-InstallDir', "`"$InstallDir`"", '-Yes')
    if ($useClaude) { $sa += '-Claude' }
    $p = Start-Process powershell -ArgumentList $sa -Wait -PassThru -NoNewWindow
    $info = if ($p.ExitCode -eq 0 -and $mode -ne 'None') { Test-Server } else { $null }
    if ($p.ExitCode -ne 0 -or ($mode -ne 'None' -and -not $info)) {
        Say 'Aggiornamento non riuscito: ripristino la versione precedente.' 'Update failed: restoring the previous version.' Red
        Stop-T2Server; Mirror $Backup $InstallDir; Start-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
        throw "setup: codice $($p.ExitCode); server non risponde"
    }
    Remove-Item $Stage -Recurse -Force -ErrorAction SilentlyContinue
    Say "Aggiornato alla versione $($ni.version). Per tornare indietro: Aggiorna.cmd -Rollback" "Updated to $($ni.version). To go back: Aggiorna.cmd -Rollback" Green
    Pause-T2
} catch {
    Write-Host $_ -ForegroundColor Red
    Pause-T2
    exit 1
}
