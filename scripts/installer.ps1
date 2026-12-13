# Installation par etapes. Chaque telechargement est annonce et demande un "oui".
#   .\scripts\installer.ps1                 toutes les etapes, avec une question avant chacune
#   .\scripts\installer.ps1 -Etape voix     une seule etape, sans question (l'accord a deja ete donne)
param([ValidateSet('tout','venv','dependances','voix','whisper')][string]$Etape = 'tout')
$ErrorActionPreference = 'Stop'
$racine = Split-Path $PSScriptRoot -Parent
$py = Join-Path $racine '.venv\Scripts\python.exe'
function Invoke-Natif([string]$exe, [string[]]$arguments) {
    & $exe @arguments
    if ($LASTEXITCODE -ne 0) { throw "Echec : $exe $arguments" }
}
$etapes = [ordered]@{
    venv        = @('Creer un environnement Python dans .venv (aucun telechargement)', { Invoke-Natif 'py' @('-3.12','-m','venv',(Join-Path $racine '.venv')) })
    dependances = @('Telecharger les bibliotheques Python depuis pypi.org (quelques centaines de Mo)', { Invoke-Natif $py @('-m','pip','install','-r',(Join-Path $racine 'requirements.txt')) })
    voix        = @('Telecharger la voix Piper fr_FR-siwis-medium depuis huggingface.co (environ 63 Mo)', {
        $d = Join-Path $racine 'modeles'; New-Item -ItemType Directory -Force $d | Out-Null
        Invoke-Natif $py @('-m','piper_tts.download_voices','fr_FR-siwis-medium','--download-dir',$d) })
    whisper     = @('Telecharger le modele Whisper small depuis huggingface.co (environ 465 Mo, dans le cache Hugging Face)', {
        Invoke-Natif $py @('-c',"from faster_whisper import download_model; download_model('small')") })
}
foreach ($n in $etapes.Keys) {
    if ($Etape -ne 'tout' -and $Etape -ne $n) { continue }
    Write-Host $etapes[$n][0]
    if ($Etape -eq 'tout' -and (Read-Host 'Continuer ? (oui/non)') -ne 'oui') { Write-Host 'Etape passee.'; continue }
    & $etapes[$n][1]
}
Write-Host 'Termine.'
