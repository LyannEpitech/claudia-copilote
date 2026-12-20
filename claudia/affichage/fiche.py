# Fiche a l'ecran : python -m claudia.affichage.fiche "Titre" duree_s "libelle|texte" ... (duree 0 = jusqu'a "fiche stop")
import json,os,sys,time
from claudia import config
F=config.etat('fiche.json')
def lire():
    try:
        with open(F,encoding='utf8') as f: r=json.load(f)
    except (OSError,ValueError): return None
    return r if not r['fin'] or time.time()<r['fin'] else None
def efface():
    """L'affichage peut lire le fichier au meme instant : on reessaie un peu."""
    for _ in range(20):
        try: os.remove(F); return
        except FileNotFoundError: return
        except PermissionError: time.sleep(.05)
if __name__=='__main__':
    a=sys.argv[1:]
    if a==['stop']: efface()
    else:
        d=float(a[1]); json.dump(dict(titre=a[0],fin=time.time()+d if d else 0,lignes=[x.split('|',1) if '|' in x else ['',x] for x in a[2:]]),open(F+'.tmp','w',encoding='utf8'),ensure_ascii=False); os.replace(F+'.tmp',F)
