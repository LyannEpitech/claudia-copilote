# Apres chaque detecteur D (FSSDiscoveryScan) : dit vite si le systeme vaut un scan.
# Regarde les corps deja connus sur EDSM (nom du systeme seulement), sinon juge sur l'etoile et le nombre de corps.
# "python -m claudia.journal.verdict test Nom du systeme" donne le verdict sans parler.
import json
import sys
import time
import urllib.parse
import urllib.request

from claudia import config
from claudia.config import tr
from claudia.voix.parle import dire

CHERS = {  # sous-types EDSM qui rapportent
    'Earth-like world': ('monde de type Terre', 'Earth-like world'),
    'Water world': ('monde aquatique', 'water world'),
    'Ammonia world': ('monde à ammoniac', 'ammonia world'),
}
PAUVRES = ('M', 'L', 'T', 'Y', 'TTS', 'AeBe', 'MS', 'S', 'C', 'CN', 'CJ', 'N', 'H', 'D', 'DA', 'DB', 'DC')


def corps_edsm(nom):
    url = 'https://www.edsm.net/api-system-v1/bodies?systemName=' + urllib.parse.quote(nom)
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'claudia-copilote'}), timeout=5) as r:
            d = json.load(r)
    except Exception:
        return None
    return d.get('bodies') if isinstance(d, dict) else None


def verdict(nom, etoile, nb, decouvert):
    b = corps_edsm(nom)
    neuf = '' if decouvert else tr('Système jamais découvert. ', 'Undiscovered system. ')
    if b:
        bons = []
        for x in b:
            t = x.get('subType') or ''
            if t in CHERS:
                bons.append(tr(*CHERS[t]))
            elif 'Candidate for terraforming' in (x.get('terraformingState') or ''):
                bons.append(tr('planète terraformable', 'terraformable planet'))
        connus = len(b)
        if bons:
            return neuf + tr(f"À scanner : {', '.join(sorted(set(bons)))}.", f"Worth scanning: {', '.join(sorted(set(bons)))}.")
        if connus >= nb:
            return neuf + tr('Rien de valeur ici, on continue.', 'Nothing valuable here, moving on.')
        return neuf + tr(f'Rien de valeur parmi {connus} corps connus sur {nb}. Coup d’œil rapide si tu veux.',
                         f'Nothing valuable among {connus} known bodies of {nb}. Quick look if you like.')
    if etoile in PAUVRES or nb <= 3:
        return neuf + tr(f'Corps pas répertoriés, {nb} corps, petite étoile : peu probable. On continue.', f'Unknown, {nb} bodies, small star: unlikely. Moving on.')
    if nb >= 10:
        return neuf + tr(f'Corps pas répertoriés, {nb} corps autour d’une belle étoile : ça vaut un coup d’œil.', f'Unknown, {nb} bodies around a good star: worth a look.')
    return neuf + tr(f'Corps pas répertoriés, {nb} corps. Coup d’œil rapide à l’analyseur.', f'Unknown, {nb} bodies. Quick look in the F S S.')


def veille():
    dernier = config.dernier_journal
    f = dernier(); h = open(f, encoding='utf8'); h.seek(0, 2); buf = ''
    etoile, decouvert, fait = None, True, set()
    while True:
        l = h.readline()
        if not l:
            time.sleep(.5); g = dernier()
            if g != f: f = g; h = open(f, encoding='utf8'); buf = ''
            continue
        buf += l
        if not buf.endswith('\n'): continue
        l, buf = buf, ''
        try: e = json.loads(l)
        except ValueError: continue
        if e['event'] == 'FSDJump':
            etoile, decouvert = None, True
        if e['event'] == 'Scan' and e.get('StarType') and e.get('DistanceFromArrivalLS', 1) == 0:
            etoile, decouvert = e['StarType'], e.get('WasDiscovered', True)
        if e['event'] == 'FSSDiscoveryScan' and e['SystemName'] not in fait:
            fait.add(e['SystemName'])
            v = verdict(e['SystemName'], etoile, e.get('BodyCount', 0), decouvert)
            print(time.strftime('%T'), e['SystemName'], '->', v, flush=True)
            dire(v)


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'test':
        print(verdict(' '.join(sys.argv[2:]), 'K', 8, True))
    else:
        veille()
