# Objectif station : python -m claudia.affichage.objectif set "Systeme" "Station" "quoi faire" | stop | voir
import json,os,sys,time
from claudia import config
from claudia.config import tr
F=config.etat('objectif.json')
def lire():
    try: return json.load(open(F,encoding='utf8'))
    except (FileNotFoundError,ValueError): return None
def etape(o,sysn,station,pad,s):
    """Prochaine action, d'apres l'etat du jeu."""
    f=s.get('Flags',0); f2=s.get('Flags2',0); dest=s.get('Destination') or {}; n=dest.get('Name_Localised') or dest.get('Name') or ''
    la=(sysn or '').casefold()==o['systeme'].casefold(); q=station and station.casefold()==o['station'].casefold() and la
    if q: return tr('Arrivé ! ','Arrived! ')+o.get('faire','')
    if station or f&1: return tr('Rejoins ton vaisseau','Get back to your ship') if f2&1 else tr('Décolle','Take off')
    if f2&1: return tr('Rejoins ton vaisseau','Get back to your ship')
    if f>>17&1: return tr('Saut en charge, reste aligné','Jump charging, stay aligned')
    if not la: return tr(f"Saute vers {o['systeme']}",f"Jump to {o['systeme']}")
    if f>>4&1: return tr('Vise la station, gaz en zone bleue à 0:07','Aim at the station, throttle in the blue at 0:07') if n.casefold()==o['station'].casefold() else tr('Cible la station (panneau gauche)','Target the station (left panel)')
    if pad: return tr(f'Pose-toi : plateforme {pad}',f'Land: pad {pad}')
    if n.casefold()==o['station'].casefold(): return tr("Demande l'accostage à moins de 7,5 km",'Request docking within 7.5 km')
    return tr('Cible la station (panneau gauche)','Target the station (left panel)')
def suivre(station,docke):
    """Objectif atteint (a quai a la bonne station) : garde 2 minutes l'affichage 'Arrive', puis l'efface tout seul."""
    o=lire()
    if not o or not station or station.casefold()!=o['station'].casefold() or not docke: return
    if 'atteint' not in o: o['atteint']=time.time(); json.dump(o,open(F,'w',encoding='utf8'),ensure_ascii=False)
    elif time.time()-o['atteint']>120 and os.path.exists(F): os.remove(F)
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8'); a=sys.argv[1:]; c=a[0] if a else 'voir'
    if c=='set':
        json.dump(dict(systeme=a[1],station=a[2],faire=a[3] if len(a)>3 else ''),open(F,'w',encoding='utf8'),ensure_ascii=False)
        from claudia.navigation import itin; itin.copier(a[1])
    elif c=='stop' and os.path.exists(F): os.remove(F)
    print(lire())
