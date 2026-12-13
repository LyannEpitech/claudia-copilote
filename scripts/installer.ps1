# Installation par etapes. Chaque telechargement est annonce et demande un "oui".
# Step by step setup. Every download is announced and needs a "yes".
#   .\scripts\installer.ps1 [-Langue fr|en]              toutes les etapes / all steps
#   .\scripts\installer.ps1 -Etape voix [-Langue fr|en]  une etape, sans question (accord deja donne) / one step, no question (already approved)
param([ValidateSet('tout','venv','dependances','voix','whisper')][Alias('Step')][string]$Etape = 'tout',
      [ValidateSet('','fr','en')][Alias('Language')][string]$Langue = '')
$ErrorActionPreference = 'Stop'
$racine = Split-Path $PSScriptRoot -Parent
$py = Join-Path $racine '.venv\Scripts\python.exe'
$etat = if ($env:CLAUDIA_ETAT) { $env:CLAUDIA_ETAT } else { Join-Path $racine 'etat' }
$choix = Join-Path $etat 'langue'
if ($Langue) {
    # Le choix est garde pour les services / the choice is kept for the services
    New-Item -ItemType Directory -Force $etat | Out-Null
    [IO.File]::WriteAllText($choix, $Langue)
}
elseif ($env:CLAUDIA_LANGUE) { $Langue = $env:CLAUDIA_LANGUE }
elseif ($env:CLAUDIA_LANGUAGE) { $Langue = $env:CLAUDIA_LANGUAGE }
elseif (Test-Path $choix) { $Langue = [IO.File]::ReadAllText($choix).Trim() }
else { $Langue = (Get-UICulture).TwoLetterISOLanguageName }
$fr = $Langue -like 'fr*'
function Get-Texte([string]$f, [string]$e) { if ($fr) { $f } else { $e } }
$voix = Get-Texte 'fr_FR-siwis-medium' 'en_US-ljspeech-medium'
function Invoke-Natif([string]$exe, [string[]]$arguments) {
    & $exe @arguments
    if ($LASTEXITCODE -ne 0) { throw "$(Get-Texte 'Echec' 'Failed') : $exe $arguments" }
}
$etapes = [ordered]@{
    venv        = @((Get-Texte 'Creer un environnement Python dans .venv (aucun telechargement)' 'Create a Python environment in .venv (no download)'), {
        Invoke-Natif 'py' @('-3.12','-m','venv',(Join-Path $racine '.venv')) })
    dependances = @((Get-Texte 'Telecharger les bibliotheques Python depuis pypi.org (quelques centaines de Mo)' 'Download the Python libraries from pypi.org (a few hundred MB)'), {
        Invoke-Natif $py @('-m','pip','install','-r',(Join-Path $racine 'requirements.txt')) })
    voix        = @((Get-Texte "Telecharger la voix Piper $voix depuis huggingface.co (environ 63 Mo)" "Download the Piper voice $voix from huggingface.co (about 63 MB)"), {
        $d = Join-Path $racine 'modeles'; New-Item -ItemType Directory -Force $d | Out-Null
        Invoke-Natif $py @('-m','piper_tts.download_voices',$voix,'--download-dir',$d) })
    whisper     = @((Get-Texte 'Telecharger le modele Whisper small depuis huggingface.co (environ 465 Mo, dans le cache Hugging Face)' 'Download the Whisper small model from huggingface.co (about 465 MB, into the Hugging Face cache)'), {
        Invoke-Natif $py @('-c',"from faster_whisper import download_model; download_model('small')") })
}
foreach ($n in $etapes.Keys) {
    if ($Etape -ne 'tout' -and $Etape -ne $n) { continue }
    Write-Host $etapes[$n][0]
    if ($Etape -eq 'tout' -and (Read-Host (Get-Texte 'Continuer ? (oui/non)' 'Continue? (yes/no)')) -notin 'oui','yes') { Write-Host (Get-Texte 'Etape passee.' 'Step skipped.'); continue }
    & $etapes[$n][1]
}
Write-Host (Get-Texte 'Termine.' 'Done.')
