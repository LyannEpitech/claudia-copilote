"""Demarre et arrete les services : python -m claudia.services demarrer|arreter|etat [service ...]
In English: start|stop|status [voice announcements overlay discovery route]

Chaque service est un processus separe. L'arret ne vise que les processus lances ici."""
import json
import os
import subprocess
import sys
from pathlib import Path

from claudia import config
from claudia.config import tr

SERVICES = {
    'voix': ['claudia.voix.service'],
    'annonces': ['claudia.journal.auto'],
    'affichage': ['claudia.affichage.overlay'],
    'decouverte': ['claudia.journal.decouverte'],
    'route': ['claudia.navigation.connu', 'veille'],  # envoie les noms des systemes de la route a EDSM et Spansh
    'verdict': ['claudia.journal.verdict'],  # apres le detecteur D, dit si le systeme vaut un scan (nom envoye a EDSM)
}
ANGLAIS = {'voice': 'voix', 'announcements': 'annonces', 'overlay': 'affichage', 'discovery': 'decouverte', 'start': 'demarrer', 'stop': 'arreter', 'status': 'etat'}
DEFAUT = ['voix', 'annonces', 'affichage', 'decouverte', 'verdict']
PIDS = config.etat('services.json')
SANS_FENETRE = 0x08000000


def nom(n):
    return tr(n, next((e for e, f in ANGLAIS.items() if f == n), n))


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
            print(nom(n), tr(': deja en marche', ': already running'))
            continue
        with open(config.etat(n + '.log'), 'w', encoding='utf8') as f:
            p = subprocess.Popen([str(py), '-m', *SERVICES[n]], cwd=config.RACINE, env=env, stdin=subprocess.DEVNULL,
                                 stdout=f, stderr=f, creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
        r[n] = p.pid
        ecrire(r)
        print(nom(n), tr(': lance', ': started'))


def arreter(noms):
    r = lire()
    for n in noms:
        if n not in r:
            continue
        if vivant(r[n], SERVICES[n][0]):
            subprocess.run(['taskkill', '/PID', str(r[n]), '/T', '/F'], capture_output=True, creationflags=SANS_FENETRE)
            print(nom(n), tr(': arrete', ': stopped'))
        else:
            print(nom(n), tr(': ne tournait plus', ': was not running'))
        del r[n]
    ecrire(r)


def etat():
    r = lire()
    for n, m in SERVICES.items():
        print(f"{nom(n):14}", tr('en marche', 'running') if n in r and vivant(r[n], m[0]) else tr('arrete', 'stopped'))
    for n, f in ((tr('mot Claudia', 'wake word'), 'eveil_on'), (tr('ordres', 'orders'), 'ordres_on')):
        print(f"{n:14}", tr('active', 'on') if os.path.exists(config.etat(f)) else tr('coupe', 'off'))
    print(f"{tr('langue', 'language'):14}", config.LANGUE)


if __name__ == '__main__':
    a = [ANGLAIS.get(x, x) for x in sys.argv[1:]]
    c, noms = (a[0] if a else 'etat'), a[1:]
    faux = [n for n in noms if n not in SERVICES]
    if c not in ('demarrer', 'arreter', 'etat') or faux:
        raise SystemExit(tr('usage : demarrer|arreter|etat', 'usage: start|stop|status') + f" [{' '.join(map(nom, SERVICES))}]")
    if c == 'demarrer':
        demarrer(noms or DEFAUT)
    elif c == 'arreter':
        arreter(noms or list(SERVICES))
    else:
        etat()
