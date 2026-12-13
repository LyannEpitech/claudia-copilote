"""Demarre et arrete les services : python -m claudia.services demarrer|arreter|etat [service ...]

Chaque service est un processus separe. L'arret ne vise que les processus lances ici."""
import json
import os
import subprocess
import sys
from pathlib import Path

from claudia import config

SERVICES = {
    'voix': ['claudia.voix.service'],
    'annonces': ['claudia.journal.auto'],
    'affichage': ['claudia.affichage.overlay'],
    'decouverte': ['claudia.journal.decouverte'],
    'route': ['claudia.navigation.connu', 'veille'],  # envoie les noms des systemes de la route a EDSM et Spansh
}
DEFAUT = ['voix', 'annonces', 'affichage', 'decouverte']
PIDS = config.etat('services.json')
SANS_FENETRE = 0x08000000


def lire():
    try:
        return json.load(open(PIDS, encoding='utf8'))
    except (OSError, ValueError):
        return {}


def ecrire(r):
    json.dump(r, open(PIDS, 'w', encoding='utf8'))


def vivant(pid, module):
    "Vrai si ce numero de processus est toujours le notre (Windows reutilise les numeros)."
    r = subprocess.run(['powershell', '-NoProfile', '-Command', f'(Get-CimInstance Win32_Process -Filter "ProcessId={int(pid)}").CommandLine'],
                       capture_output=True, text=True, errors='replace', creationflags=SANS_FENETRE)
    return module in (r.stdout or '')


def demarrer(noms):
    r = lire()
    py = Path(sys.executable).with_name('pythonw.exe')
    env = {**os.environ, 'PYTHONIOENCODING': 'utf-8', 'PYTHONUNBUFFERED': '1'}
    for n in noms:
        if n in r and vivant(r[n], SERVICES[n][0]):
            print(n, ': deja en marche')
            continue
        with open(config.etat(n + '.log'), 'w', encoding='utf8') as f:
            p = subprocess.Popen([str(py), '-m', *SERVICES[n]], cwd=config.RACINE, env=env, stdin=subprocess.DEVNULL,
                                 stdout=f, stderr=f, creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
        r[n] = p.pid
        ecrire(r)
        print(n, ': lance')


def arreter(noms):
    r = lire()
    for n in noms:
        if n not in r:
            continue
        if vivant(r[n], SERVICES[n][0]):
            subprocess.run(['taskkill', '/PID', str(r[n]), '/T', '/F'], capture_output=True, creationflags=SANS_FENETRE)
            print(n, ': arrete')
        else:
            print(n, ': ne tournait plus')
        del r[n]
    ecrire(r)


def etat():
    r = lire()
    for n, m in SERVICES.items():
        print(f"{n:11}", 'en marche' if n in r and vivant(r[n], m[0]) else 'arrete')
    for n, f in (('mot Claudia', 'eveil_on'), ('ordres', 'ordres_on')):
        print(f"{n:11}", 'active' if os.path.exists(config.etat(f)) else 'coupe')


if __name__ == '__main__':
    a = sys.argv[1:]
    c, noms = (a[0] if a else 'etat'), a[1:]
    faux = [n for n in noms if n not in SERVICES]
    if c not in ('demarrer', 'arreter', 'etat') or faux:
        raise SystemExit(f"usage : demarrer|arreter|etat [{' '.join(SERVICES)}]")
    if c == 'demarrer':
        demarrer(noms or DEFAUT)
    elif c == 'arreter':
        arreter(noms or list(SERVICES))
    else:
        etat()
