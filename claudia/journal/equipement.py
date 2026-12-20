"""Modules en vente a la station, d'apres Outfitting.json (ecrit quand le joueur ouvre l'equipement).
python -m claudia.journal.equipement [mot ...]   ex. : equipement generateur   /   equipement laser rotatif

Attention : un prix a 0 veut dire « payable en butin de mercenaire », pas en credits.
Le fichier peut oublier des modules : en cas de doute, se fier a l'ecran du joueur."""
import json
import re
import sys

from claudia import config

NOTE = {1: 'E', 2: 'D', 3: 'C', 4: 'B', 5: 'A'}
TAILLE = {'tiny': 0, 'small': 1, 'medium': 2, 'large': 3, 'huge': 4}
MONTAGE = {'fixed': 'fixe', 'gimbal': 'rotatif', 'turret': 'tourelle'}
NOMS = {
    'powerplant': 'générateur', 'engine': 'propulseurs', 'hyperdrive_overcharge': 'réacteur FSD (SCO)', 'hyperdrive': 'réacteur FSD',
    'lifesupport': 'support vital', 'powerdistributor': 'distributeur', 'sensors': 'capteurs', 'fueltank': 'réservoir',
    'shieldgenerator': 'générateur de bouclier', 'shieldcellbank': 'cellules de bouclier', 'hullreinforcement': 'renfort de coque',
    'modulereinforcement': 'renfort de modules', 'cargorack': 'soute', 'fuelscoop': 'récupérateur de carburant',
    'fsdinterdictor': "inhibiteur d'interdiction", 'buggybay': 'hangar SRV', 'refinery': 'raffinerie', 'dockingcomputer': "ordinateur d'appontage",
    'supercruiseassist': 'super-navigation assistée', 'detailedsurfacescanner': 'sonde de surface', 'pulselaserburst': 'laser à rafales',
    'pulselaser': 'laser à impulsion', 'beamlaser': 'laser à rayon', 'multicannon': 'multicanon', 'cannon': 'canon',
    'slugshot': 'canon à fragmentation', 'railgun': 'canon électrique', 'plasmaaccelerator': 'accélérateur plasma',
    'basicmissilerack': 'lance-missiles', 'dumbfiremissilerack': 'lance-missiles non guidés', 'mininglaser': 'laser minier',
    'shieldbooster': 'survolteur de bouclier', 'heatsinklauncher': 'éjecteur de dissipateur', 'chafflauncher': 'lanceur de paillettes',
    'electroniccountermeasure': 'CME', 'crimescanner': 'scanner de mandats', 'cloudscanner': 'analyseur de sillage',
    'cargoscanner': 'scanner de cargaison', 'pointdefence': 'défense ponctuelle', 'detailedsurfacescanner': 'sonde de cartographie détaillée',
}


def lisible(sym, prix):
    s = sym.lower()
    m = re.match(r'int_(\w+?)_size(\d)_class(\d)', s)
    if m:
        nom = NOMS.get(m[1]) or next((v for k, v in NOMS.items() if m[1].startswith(k)), m[1])
        code = f'{m[2]}{NOTE.get(int(m[3]), "?")}'
    else:
        m = re.match(r'hpt_(\w+?)_(fixed|gimbal|turret)_(tiny|small|medium|large|huge)', s) or re.match(r'hpt_(\w+?)_(size)(\d)_class(\d)', s)
        if m and m[2] in MONTAGE:
            nom = f'{NOMS.get(m[1], m[1])} {MONTAGE[m[2]]}'
            code = f'taille {TAILLE[m[3]]}'
        elif m:
            nom = NOMS.get(m[1], m[1])
            code = f'{m[3]}{NOTE.get(int(m[4]), "?")}'
        else:
            m = re.match(r'(?:int|hpt)_(\w+?)(?:_(tiny|small|medium|large|huge|size\d))?$', s)
            nom = NOMS.get(m[1], m[1]) if m else s
            code = ''
    p = 'butin de mercenaire (pas en crédits)' if not prix else f'{prix:,} cr'.replace(',', ' ')
    return f'{code:9} {nom:38} {p}'


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    d = json.load(open(config.jeu('Outfitting.json'), encoding='utf8'))
    mots = [w.lower() for w in sys.argv[1:]]
    print(d.get('StationName'), d.get('timestamp'))
    vus = set()
    for i in sorted(d.get('Items', []), key=lambda i: i['Name']):
        x = lisible(i['Name'], i.get('BuyPrice', 0))
        if x not in vus and all(w in x.lower() for w in mots):
            vus.add(x)
            print(x)
