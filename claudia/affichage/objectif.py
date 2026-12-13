# Objectif station : python -m claudia.affichage.objectif set "Systeme" "Station" "quoi faire" | stop | voir
import json,os,sys
from claudia import config
F=config.etat('objectif.json')
def lire():
    try: return json.load(open(F,encoding='utf8'))
    except (FileNotFoundError,ValueError): return None
def etape(o,sysn,station,pad,s):
    """Prochaine action, d'apres l'etat du jeu."""
    f=s.get('Flags',0); f2=s.get('Flags2',0); dest=s.get('Destination') or {}; n=dest.get('Name_Localised') or dest.get('Name') or ''
    la=(sysn or '').casefold()==o['systeme'].casefold(); q=station and station.casefold()==o['station'].casefold() and la
    if q: return 'Arrivé ! '+o.get('faire','')
    if station or f&1: return 'Rejoins ton vaisseau' if f2&1 else 'Décolle'
    if f2&1: return 'Rejoins ton vaisseau'
    if f>>17&1: return 'Saut en charge, reste aligné'
    if not la: return f"Saute vers {o['systeme']}"
    if f>>4&1: return 'Vise la station, gaz en zone bleue à 0:07' if n.casefold()==o['station'].casefold() else 'Cible la station (panneau gauche)'
    if pad: return f'Pose-toi : plateforme {pad}'
    return "Demande l'accostage à moins de 7,5 km"
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8'); a=sys.argv[1:]; c=a[0] if a else 'voir'
    if c=='set':
        json.dump(dict(systeme=a[1],station=a[2],faire=a[3] if len(a)>3 else ''),open(F,'w',encoding='utf8'),ensure_ascii=False)
        from claudia.navigation import itin; itin.copier(a[1])
    elif c=='stop' and os.path.exists(F): os.remove(F)
    print(lire())
