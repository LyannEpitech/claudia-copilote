"""Chemins et reglages, detectes automatiquement. Chaque valeur peut etre forcee par une variable d'environnement."""
import glob
import os
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
_LOCAL = Path(os.environ.get('LOCALAPPDATA') or Path.home() / 'AppData' / 'Local')
_JEU = Path('Frontier Developments') / 'Elite Dangerous'


def _dossier(variable, defaut):
    return Path(os.environ.get(variable) or defaut).expanduser().resolve()


# Donnees ecrites par le jeu (journaux, Status.json, NavRoute.json) : lecture seule.
JEU = _dossier('CLAUDIA_JOURNAUX', Path.home() / 'Saved Games' / _JEU)
# Raccourcis clavier du jeu : lecture seule, jamais modifies.
RACCOURCIS = _dossier('CLAUDIA_RACCOURCIS', _LOCAL / _JEU / 'Options' / 'Bindings')
# Fichiers produits pendant l'utilisation (messages, journal, captures) : ignores par git.
ETAT = _dossier('CLAUDIA_ETAT', RACINE / 'etat')
# Voix Piper (.onnx, avec son .onnx.json a cote).
VOIX = _dossier('CLAUDIA_VOIX', RACINE / 'modeles' / 'fr_FR-siwis-medium.onnx')
# Partie du nom du micro voulu ; vide = micro par defaut de Windows.
MICRO = os.environ.get('CLAUDIA_MICRO', '')
# Touche « parler », code virtuel Windows ; 0xDE = touche carre d'un clavier AZERTY francais.
TOUCHE = int(os.environ.get('CLAUDIA_TOUCHE', '0xDE'), 0)
# Noms propres a faire reconnaitre (stations, systemes), separes par des virgules.
VOCABULAIRE = os.environ.get('CLAUDIA_VOCABULAIRE', '')

ETAT.mkdir(parents=True, exist_ok=True)


def etat(nom):
    "Chemin d'un fichier d'execution."
    return str(ETAT / nom)


def jeu(nom):
    "Chemin d'un fichier ecrit par le jeu."
    return str(JEU / nom)


def journaux():
    "Journaux du jeu, du plus ancien au plus recent."
    return sorted(glob.glob(jeu('Journal*.log')), key=os.path.getmtime)


def dernier_journal():
    L = journaux()
    if not L:
        raise FileNotFoundError(f'Aucun journal du jeu dans {JEU} (voir CLAUDIA_JOURNAUX)')
    return L[-1]


def fichier_raccourcis():
    "Fichier .binds le plus recent."
    L = glob.glob(str(RACCOURCIS / '*.binds'))
    if not L:
        raise FileNotFoundError(f'Aucun fichier .binds dans {RACCOURCIS} (voir CLAUDIA_RACCOURCIS)')
    return max(L, key=os.path.getmtime)
