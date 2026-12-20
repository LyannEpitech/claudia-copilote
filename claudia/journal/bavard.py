# De temps en temps (toutes les 12 a 25 minutes, au hasard), signale un bon moment pour une remarque : ecrit une ligne MOMENT avec le contexte.
# Aucune phrase toute faite : Claude lit la ligne et invente la remarque. Rien hors supercroisiere/station, rien en danger.
import json
import random
import sys
import time

from claudia import config

DANGER = (1 << 22) | (1 << 23) | (1 << 20) | (1 << 19)   # en danger, interdiction, surchauffe, carburant bas
SUPERCROISIERE, DOCKE, SOL = 1 << 4, 1 << 0, 1 << 1


def lire(nom):
    try:
        return json.load(open(config.jeu(nom), encoding='utf8'))
    except (OSError, ValueError):
        return {}


def contexte():
    s = lire('Status.json')
    route = lire('NavRoute.json').get('Route') or []
    sauts = max(len(route) - 1, 0)
    return s.get('Flags', 0), s.get('Fuel', {}).get('FuelMain'), sauts, (route[-1]['StarSystem'] if route else None)


PROCHAIN = config.etat('bavard_prochain')   # garde l'heure du prochain moment d'une relance a l'autre


def _prochain(t=None):
    t = t or time.time() + random.uniform(12, 25) * 60
    open(PROCHAIN, 'w').write(str(t))
    return t


def pas():
    "Un tour de veille : ecrit une ligne MOMENT si c'est le moment. Appele toutes les 20 s environ."
    try:
        prochain = float(open(PROCHAIN).read())
    except (OSError, ValueError):
        prochain = _prochain()
    if time.time() < prochain:
        return False
    flags, carbu, sauts, but = contexte()
    if not flags or flags & DANGER or flags & SOL or not (flags & (SUPERCROISIERE | DOCKE)):
        _prochain(time.time() + 120)   # pas le moment, on reessaie dans 2 minutes
        return False
    print(time.strftime('%T'), 'MOMENT', json.dumps({'sauts': sauts, 'but': but, 'carburant': carbu}), flush=True)
    _prochain()
    return True


def veille():
    while True:
        pas()
        time.sleep(20)


if __name__ == '__main__':
    veille()
