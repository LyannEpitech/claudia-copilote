"""Acces a la base publique Spansh. Seuls des noms de systemes, des coordonnees et des filtres sont envoyes."""
import json
import urllib.request

from claudia import config
from claudia.config import tr


def req(u, q):
    r = urllib.request.Request(u, json.dumps(q).encode(), {'Content-Type': 'application/json', 'User-Agent': 'python'})
    return json.load(urllib.request.urlopen(r, timeout=90))


def position():
    "(nom, [x, y, z]) du dernier systeme visite, d'apres le journal le plus recent."
    e = None
    for l in open(config.dernier_journal(), encoding='utf8'):
        if '"StarPos"' in l:
            try:
                e = json.loads(l)
            except ValueError:
                pass
    if not e:
        raise SystemExit(tr('Position inconnue : lance le jeu, puis recommence.','Unknown position: start the game, then try again.'))
    return e['StarSystem'], e['StarPos']
