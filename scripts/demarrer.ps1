# .\scripts\demarrer.ps1 [voix] [annonces] [affichage] [decouverte] [route]
$racine = Split-Path $PSScriptRoot -Parent
$py = Join-Path $racine '.venv\Scripts\python.exe'
if (-not (Test-Path $py)) { throw 'Environnement absent : lance d''abord scripts\installer.ps1 / Not installed: run scripts\installer.ps1 first' }
Push-Location $racine
try { & $py -m claudia.services demarrer @args } finally { Pop-Location }
