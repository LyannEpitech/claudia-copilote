# Une seule veille pour Claude : messages vocaux (VOIX) et moments de remarque (MOMENT), dans le meme flux.
# python -m claudia.veille   -- a relancer seulement si le surveillant s'arrete ; rien n'est perdu entre deux relances :
# les messages attendent dans etat/inbox.txt et l'heure du prochain moment est gardee dans etat/bavard_prochain.
import sys
import time

from claudia.journal import bavard
from claudia.voix import ecoute

sys.stdout.reconfigure(encoding='utf-8')
if __name__ == '__main__':
    t = 0
    while True:
        ecoute.releve()
        if time.time() - t > 20:
            t = time.time()
            bavard.pas()
        time.sleep(.05)
