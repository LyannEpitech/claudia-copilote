# Pointeur a l'ecran : un cercle lumineux pose sur un element du jeu, avec une etiquette.
# python -m claudia.affichage.pointeur X Y "texte" [duree_s]   (X, Y en pourcentage de la fenetre du jeu, 0 a 100 ; duree 12 s par defaut)
# python -m claudia.affichage.pointeur stop
# Sur une capture etat/ecran.jpg de largeur L et hauteur H, un element au pixel (x, y) donne X = 100*x/L, Y = 100*y/H.
import json,os,sys,time
from claudia import config
F=config.etat('pointeur.json')
def lire():
    try:
        with open(F,encoding='utf8') as f: r=json.load(f)
    except (OSError,ValueError): return None
    return r if time.time()<r['fin'] else None
def efface():
    """L'affichage peut lire le fichier au meme instant : on reessaie un peu."""
    for _ in range(20):
        try: os.remove(F); return
        except FileNotFoundError: return
        except PermissionError: time.sleep(.05)
if __name__=='__main__':
    a=sys.argv[1:]
    if a==['stop'] or not a:
        efface()
    else:
        x,y=float(a[0]),float(a[1]); d=float(a[3]) if len(a)>3 else 12
        if not(0<=x<=100 and 0<=y<=100): raise SystemExit('X et Y en pourcentage, de 0 a 100')
        json.dump(dict(x=x/100,y=y/100,texte=a[2] if len(a)>2 else '',fin=time.time()+d),open(F+'.tmp','w',encoding='utf8'),ensure_ascii=False); os.replace(F+'.tmp',F)
