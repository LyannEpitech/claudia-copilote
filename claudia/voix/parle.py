# Faire parler le copilote : python -m claudia.voix.parle "texte". Le service vocal lit le fichier puis l'efface.
# En danger (le jeu signale un danger ou une interdiction), seule la premiere phrase est dite : le detail reste a l'ecrit.
import json,os,re,sys,time
from claudia import config
DANGER=(1<<22)|(1<<23)
def en_danger():
    try: return bool(json.load(open(config.jeu('Status.json'),encoding='utf8')).get('Flags',0)&DANGER)
    except (OSError,ValueError): return False
def court(x):
    """Premiere phrase seulement, 110 caracteres au plus."""
    p=re.split(r'(?<=[.!?])\s+',x.strip(),maxsplit=1)[0]
    return p if len(p)<=110 else p[:107].rsplit(' ',1)[0]+'…'
def dire(x,prio=False):  # prio : reponse a l'utilisateur, coupe les annonces automatiques
    if prio and en_danger(): x=court(x)
    os.makedirs(config.etat('out'),exist_ok=True); p=config.etat(f"out/{'p' if prio else 'z'}{time.time_ns()}")
    open(p+'.tmp','w',encoding='utf8').write(x); os.rename(p+'.tmp',p+'.txt')
if __name__=='__main__': dire(' '.join(sys.argv[1:]),prio=True)
