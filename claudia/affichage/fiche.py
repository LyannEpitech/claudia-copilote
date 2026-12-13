# Fiche a l'ecran : python -m claudia.affichage.fiche "Titre" duree_s "libelle|texte" ... (duree 0 = jusqu'a "fiche stop")
import json,os,sys,time
from claudia import config
F=config.etat('fiche.json')
def lire():
    try: r=json.load(open(F,encoding='utf8'))
    except (OSError,ValueError): return None
    return r if not r['fin'] or time.time()<r['fin'] else None
if __name__=='__main__':
    a=sys.argv[1:]
    if a==['stop']: os.path.exists(F) and os.remove(F)
    else:
        d=float(a[1]); json.dump(dict(titre=a[0],fin=time.time()+d if d else 0,lignes=[x.split('|',1) if '|' in x else ['',x] for x in a[2:]]),open(F+'.tmp','w',encoding='utf8'),ensure_ascii=False); os.replace(F+'.tmp',F)
