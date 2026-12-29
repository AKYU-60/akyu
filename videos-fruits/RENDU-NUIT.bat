@echo off
title Videos fruits - ne pas fermer cette fenetre
cd /d "%~dp0"
set "B=%LOCALAPPDATA%\Microsoft\WindowsApps\blender-launcher.exe"
if not defined FILMS set "FILMS=1 2 3"
if not defined IMAGES set "IMAGES=0-99999:2"
echo Rendu en cours. Laisse le PC branche, ouvert, et cette fenetre ouverte.
echo Si ca s'arrete, double-clique encore : ca reprend au meme endroit.
for %%n in (%FILMS%) do call :film %%n
echo.
echo TERMINE. Les videos partie-1, partie-2 et partie-3 sont dans ce dossier.
if not defined TEST pause
exit /b
:film
for %%t in (1 2 3) do "%B%" --background --factory-startup --python "%~dp0film.py" -- p%1 1080 1920 48 %IMAGES%
"%B%" --background --factory-startup --python "%~dp0monter.py" -- p%1 1080 partie-%1.mp4
exit /b
