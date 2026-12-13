"""Chemins et reglages, detectes automatiquement. Chaque valeur peut etre forcee par une variable d'environnement."""
import ctypes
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


def _langue():
    "Langue / language : CLAUDIA_LANGUE, sinon le choix enregistre, sinon celle de Windows (tout sauf le francais -> anglais)."
    x = os.environ.get('CLAUDIA_LANGUE') or os.environ.get('CLAUDIA_LANGUAGE') or ''
    if not x:
        try:
            x = (ETAT / 'langue').read_text(encoding='utf8')
        except OSError:
            x = 'fr' if ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3ff == 0x0c else 'en'
    return 'fr' if x.strip().lower().startswith('fr') else 'en'


LANGUE = _langue()


def tr(fr, en):
    "Texte dans la langue choisie."
    return en if LANGUE == 'en' else fr


# Voix Piper (.onnx, avec son .onnx.json a cote).
VOIX = _dossier('CLAUDIA_VOIX', RACINE / 'modeles' / tr('fr_FR-siwis-medium.onnx', 'en_US-ljspeech-medium.onnx'))
# Partie du nom du micro voulu ; vide = micro par defaut de Windows.
MICRO = os.environ.get('CLAUDIA_MICRO', '')


def _touche():
    "Code virtuel de la touche a gauche du 1 (carre en AZERTY francais, ` en QWERTY), selon le clavier utilise."
    u = ctypes.windll.user32
    u.GetKeyboardLayout.restype = ctypes.c_void_p
    u.MapVirtualKeyExW.argtypes = [ctypes.c_uint, ctypes.c_uint, ctypes.c_void_p]
    return u.MapVirtualKeyExW(0x29, 3, u.GetKeyboardLayout(0)) or 0xDE


# Touche « parler », code virtuel Windows.
TOUCHE = int(os.environ['CLAUDIA_TOUCHE'], 0) if os.environ.get('CLAUDIA_TOUCHE') else _touche()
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
        raise FileNotFoundError(tr(f'Aucun journal du jeu dans {JEU} (voir CLAUDIA_JOURNAUX)', f'No game journal in {JEU} (see CLAUDIA_JOURNAUX)'))
    return L[-1]


def fichier_raccourcis():
    "Fichier .binds le plus recent."
    L = glob.glob(str(RACCOURCIS / '*.binds'))
    if not L:
        raise FileNotFoundError(tr(f'Aucun fichier .binds dans {RACCOURCIS} (voir CLAUDIA_RACCOURCIS)', f'No .binds file in {RACCOURCIS} (see CLAUDIA_RACCOURCIS)'))
    return max(L, key=os.path.getmtime)
