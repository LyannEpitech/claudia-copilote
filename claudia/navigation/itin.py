# Itineraire par etapes : copie le prochain systeme dans le presse-papiers.
#   python -m claudia.navigation.itin set "Systeme A" "Systeme B"   |  ... csv fichier.csv (export Spansh)  |  ... voir | passer | stop
import json,os,sys,subprocess,csv
from claudia import config
from claudia.config import tr
F=config.etat('itineraire.json')
def lire():
    try: return json.load(open(F,encoding='utf8'))
    except FileNotFoundError: return None
def ecrire(r):
    json.dump(r,open(F+'.tmp','w',encoding='utf8'),ensure_ascii=False); os.replace(F+'.tmp',F)
def copier(x):
    subprocess.run(['powershell','-NoProfile','-Command','Set-Clipboard -Value $env:ED_SYSTEME'],env={**os.environ,'ED_SYSTEME':x},creationflags=0x08000000,timeout=15,check=True)
def creer(noms):
    noms=[x.strip() for x in noms if x.strip()]; noms=[x for k,x in enumerate(noms) if not k or x.casefold()!=noms[k-1].casefold()]
    if not noms: raise SystemExit(tr('aucune etape','no stop given'))
    ecrire({'etapes':noms,'i':0}); copier(noms[0]); return noms
def arrive(systeme):
    """A l'arrivee dans un systeme : texte a dire, ou None si ce n'est pas une etape restante."""
    r=lire()
    if not r: return None
    for k in range(r['i'],len(r['etapes'])):   # une etape peut etre sautee
        if r['etapes'][k].casefold()==systeme.casefold():
            r['i']=k+1; ecrire(r)
            if k+1==len(r['etapes']): return tr('Destination finale atteinte. Itinéraire terminé.','Final destination reached. Route complete.')
            copier(r['etapes'][k+1]); return tr(f"Étape {k+1} sur {len(r['etapes'])}. La suivante est copiée, colle-la dans la carte.",f"Stop {k+1} of {len(r['etapes'])}. The next one is copied, paste it in the map.")
def reprise():
    """Au lancement du jeu : recopie l'etape en cours."""
    r=lire()
    if not r or r['i']>=len(r['etapes']): return None
    copier(r['etapes'][r['i']]); return tr(f"Itinéraire en cours, étape {r['i']+1} sur {len(r['etapes'])} copiée.",f"Route in progress, stop {r['i']+1} of {len(r['etapes'])} copied.")
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8'); a=sys.argv[1:]; c={'show':'voir','skip':'passer'}.get(*a[:1]*2) if a else 'voir'
    if c=='set': creer(a[1:])
    elif c=='csv':
        L=list(csv.DictReader(open(a[1],encoding='utf-8-sig'))); col=next(k for k in L[0] if k.strip().casefold() in('system name','system','name')); creer([l[col] for l in L])
    elif c=='passer':
        r=lire(); r['i']=min(r['i']+1,len(r['etapes'])); ecrire(r); print(reprise())
    elif c=='stop' and os.path.exists(F): os.remove(F)
    r=lire()
    if not r: print(tr('aucun itineraire','no route'))
    else:
        for k,x in enumerate(r['etapes']): print(tr('fait ','done ') if k<r['i'] else '-->  ' if k==r['i'] else '     ',x)
