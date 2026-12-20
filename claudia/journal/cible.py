"""Juge un vaisseau cible d'apres l'evenement ShipTargeted : type, rang du pilote, prime, police.
"python -m claudia.journal.cible" juge les dernieres cibles du journal du jour, sans parler.

Le statut legal du journal (LegalStatus) n'est pas fiable : on se fie a la prime (Bounty) quand elle est donnee."""
import json
import sys

from claudia import config
from claudia.config import tr

# Taille de combat : 1 = petite proie, 2 = prudence, 3 = trop gros pour un chasseur leger.
TAILLE = {
    'sidewinder': 1, 'eagle': 1, 'empire_eagle': 1, 'hauler': 1, 'adder': 1, 'viper': 1, 'viper_mkiv': 1,
    'cobramkiii': 1, 'cobramkiv': 1, 'diamondback': 1, 'diamondbackxl': 1, 'independant_trader': 1, 'dolphin': 1,
    'empire_trader': 2, 'vulture': 2, 'asp': 2, 'asp_scout': 2, 'type6': 2, 'type7': 2, 'empire_courier': 2, 'mamba': 2,
    'cobramkv': 2, 'smallcombat01_nx': 2, 'mandalay': 2, 'krait_light': 2, 'type8': 2,
    'krait_mkii': 3, 'python': 3, 'python_nx': 3, 'federation_dropship': 3, 'federation_dropship_mkii': 3,
    'federation_gunship': 3, 'anaconda': 3, 'ferdelance': 3, 'typex': 3, 'typex_2': 3, 'typex_3': 3, 'corsair': 3,
    'federation_corvette': 3, 'cutter': 3, 'type9': 3, 'type9_military': 3, 'type10': 3, 'orca': 2, 'belugaliner': 3,
}
NOM = {
    'sidewinder': 'Sidewinder', 'eagle': 'Eagle', 'empire_eagle': 'Imperial Eagle', 'hauler': 'Hauler', 'adder': 'Adder',
    'viper': 'Viper', 'viper_mkiv': 'Viper Mk IV', 'cobramkiii': 'Cobra', 'cobramkiv': 'Cobra Mk IV', 'cobramkv': 'Cobra Mk V',
    'diamondback': 'Diamondback', 'diamondbackxl': 'Diamondback Explorer', 'independant_trader': 'Keelback',
    'empire_trader': 'Imperial Clipper', 'vulture': 'Vulture', 'asp': 'Asp', 'asp_scout': 'Asp Scout', 'type6': 'Type-6',
    'type7': 'Type-7', 'type8': 'Type-8', 'empire_courier': 'Imperial Courier', 'mamba': 'Mamba', 'krait_light': 'Krait Phantom',
    'krait_mkii': 'Krait Mk II', 'python': 'Python', 'python_nx': 'Python Mk II', 'federation_dropship': 'Federal Dropship',
    'federation_dropship_mkii': 'Federal Assault Ship', 'federation_gunship': 'Federal Gunship', 'anaconda': 'Anaconda',
    'ferdelance': 'Fer-de-Lance', 'typex': 'Chieftain', 'typex_2': 'Crusader', 'typex_3': 'Challenger', 'corsair': 'Corsair',
    'federation_corvette': 'Corvette', 'cutter': 'Cutter', 'type9': 'Type-9', 'type10': 'Type-10', 'dolphin': 'Dolphin',
    'smallcombat01_nx': 'Kestrel', 'mandalay': 'Mandalay', 'orca': 'Orca', 'belugaliner': 'Beluga',
}
RANGS = ['Harmless', 'Mostly Harmless', 'Novice', 'Competent', 'Expert', 'Master', 'Dangerous', 'Deadly', 'Elite']
RANG_FR = ['Inoffensif', 'Presque inoffensif', 'Novice', 'Compétent', 'Expert', 'Maître', 'Dangereux', 'Mortel', 'Élite']
VERDICT = (tr('vas-y', 'go for it'), tr('prudence', 'careful'), tr('on passe', 'skip it'))


def juger(e):
    """Renvoie (phrase, niveau 0 vas-y / 1 prudence / 2 on passe / None police), ou None si rien a dire."""
    if not e.get('TargetLocked') or 'Ship' not in e:
        return None
    sym = e['Ship'].lower()
    nom = e.get('Ship_Localised') or NOM.get(sym) or sym
    pilote = e.get('PilotName', '')
    if 'Police' in pilote or 'Military' in pilote:
        return tr(f'{nom} de la police : ne tire pas.', f'Police {nom}: do not fire.'), None
    if pilote.startswith('$cmdr') or (pilote and not pilote.startswith('$')):
        joueur = True
    else:
        joueur = False
    rang = e.get('PilotRank')
    if e.get('ScanStage', 0) < 3 or rang is None and not joueur:
        return None   # scan pas fini : on attend le rang et la prime
    r = RANGS.index(rang) if rang in RANGS else 3
    t = TAILLE.get(sym, 2)
    niveau = 0 if t == 1 and r <= 3 else 2 if t == 3 or r >= 6 else 1
    if t == 2 and r <= 2:
        niveau = 0
    if t == 1 and r in (4, 5):
        niveau = 1
    prime = e.get('Bounty') or sum(e.get(k, 0) or 0 for k in ('GlobalBounty', 'LocalUnconfirmedFactionBounty', 'LocalUnconfirmedPowerBounty'))
    rang_txt = (RANG_FR[r] if config.LANGUE == 'fr' else RANGS[r]) if rang else tr('joueur', 'player')
    p = f'{nom}, {rang_txt}'
    if prime:
        p += tr(f', prime {prime // 1000} mille', f', bounty {prime // 1000} thousand')
    elif e.get('ScanStage', 0) >= 3:
        return p + tr(' : pas de prime, ne tire pas.', ': no bounty, do not fire.'), None
    return p + ' : ' + VERDICT[niveau] + '.', niveau


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    vus = set()
    for l in open(config.dernier_journal(), encoding='utf8'):
        e = json.loads(l)
        if e.get('event') == 'ShipTargeted':
            j = juger(e)
            if j and (e.get('PilotName'), e.get('Ship')) not in vus:
                vus.add((e.get('PilotName'), e.get('Ship')))
                print(e['timestamp'][11:19], j[0])
