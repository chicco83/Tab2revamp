@echo off
REM ==========================================================================
REM Tab2Monitor - Aggiorna (scarica l'ultimo pacchetto da GitHub e lo installa)
REM Versione: v0.1.0 - 2026-12-06 10:00 (ora locale)   (nel pacchetto: Aggiorna.cmd)
REM Un'unica riga di comando che termina con exit: il file viene sovrascritto
REM durante l'aggiornamento e cmd non deve rileggerlo.
REM ==========================================================================
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\update.ps1" %* & exit /b
