# annonces automatiques ; "python -m claudia.journal.auto test" rejoue le journal du jour sans parler
import json,os,sys,time,math
from math import radians as R,degrees as D,sin,cos,atan2
from claudia import config
from claudia.config import tr
from claudia.journal.especes import VAL
from claudia.journal.cible import juger
from claudia.navigation import itin
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
os.makedirs(config.etat('out'),exist_ok=True); TEST='test' in sys.argv
live=False; n=0; genres={}; faits={}; grav={}; invendu=0.; inconnus=0; cours=None; navire=None; coque=1.; scoop=False
def fr(x): x=f'{x:.1f}'.replace('.0',''); return tr(x.replace('.',' virgule '),x)
nbio={}; verdict=set(); jugees=set()   # jugees : cibles deja annoncees (pilote, vaisseau)
PRIS={'n':0}
def dire(x):
    global n
    if TEST: print('   >>',x); return
    if not live: return
    n+=1; p=config.etat(f'out/a{n:05d}'); open(p+'.tmp','w',encoding='utf8').write(x); os.rename(p+'.tmp',p+'.txt'); print(time.strftime('%H:%M:%S'),x,flush=True)
def etape(g,*a):
    if not live: return None
    try: return g(*a)
    except Exception as x: print('erreur itineraire',repr(x),flush=True); return tr("Itinéraire : la copie a échoué.",'Route: the copy failed.')
def status():
    for _ in range(10):
        try: return json.load(open(config.jeu('Status.json'),encoding='utf8'))
        except Exception: time.sleep(.05)
    return {}
def vers(s,p):
    a,o,r=s['Latitude'],s['Longitude'],s['PlanetRadius']; la,lo=p; dl=R(lo-o)
    d=r*math.acos(max(-1,min(1,sin(R(a))*sin(R(la))+cos(R(a))*cos(R(la))*cos(dl))))
    return d,D(atan2(sin(dl)*cos(R(la)),cos(R(a))*sin(R(la))-sin(R(a))*cos(R(la))*cos(dl)))%360
def reste(b): return [g for g in genres.get(b,[]) if g not in faits.get(b,set())]
def event(e):
    global invendu,inconnus,cours,navire,coque,scoop
    k=e['event']
    if k=='FSSBodySignals':
        q=sum(x['Count'] for x in e['Signals'] if 'Biological' in x['Type'])
        if q: nbio[e['BodyName']]=q
    if k=='Scan' and e.get('Landable') and nbio.get(e['BodyName']):
        c=e['BodyName'][len(e['StarSystem'])+1:]; q=nbio[e['BodyName']]
        if e['BodyName'] not in verdict: verdict.add(e['BodyName']); dire(tr(f"{c} : {q} plante{'s' if q>1 else ''}, ",f"{c}: {q} plant{'s' if q>1 else ''}, ")+(tr('déjà visitée, bonus peu probable.','already walked on, bonus unlikely.') if e.get('WasFootfalled') else tr('jamais visitée ! Bonus possible.','never walked on! Bonus possible.')))
    if k=='ScanOrganic': PRIS['n']={'Log':1,'Sample':PRIS['n']+1}.get(e['ScanType'],0)
    elif k=='Embark' and PRIS['n']>=3: alerte(tr("Attention, l'analyse finale n'est pas faite. Redescends et garde l'échantillonneur en main.",'Careful, the final analysis is not done. Get back out and keep the sampler in hand.'))
    if k=='SAASignalsFound' and e.get('Genuses') and (e['SystemAddress'],e['BodyID']) not in genres:
        b=(e['SystemAddress'],e['BodyID']); genres[b]=[g.get('Genus_Localised') or g['Genus'] for g in e['Genuses']]
        dire(tr(f"Cartographie finie. {len(genres[b])} espèces : {', '.join(genres[b])}.",f"Mapping complete. {len(genres[b])} species: {', '.join(genres[b])}."))
    elif k=='ScanOrganic':
        b=(e['SystemAddress'],e['Body']); sp=e.get('Species_Localised','?'); v=VAL.get(sp); g=e.get('Genus_Localised')
        if e['ScanType']=='Log':
            if cours and cours!=sp: dire(tr(f'Attention, échantillons de {cours} perdus.',f'Careful, {cours} samples lost.'))
            cours=sp; dire(sp+(tr(f', {fr(v)} millions.',f', {fr(v)} million.') if v else '.'))
        elif e['ScanType']=='Analyse':
            cours=None; faits.setdefault(b,set()).add(g)
            if v: invendu+=v
            else: inconnus+=1
            m=tr(f'Total à vendre, environ {fr(invendu)} millions.',f'Total to sell, about {fr(invendu)} million.') if invendu else ''
            q=reste(b)
            if q: m+=tr(f" Il reste {', '.join(q)}.",f" Still to find: {', '.join(q)}.")
            s=status() if live else {}
            if navire and s.get('Latitude') is not None:
                d,c=vers(s,navire); m+=tr(f' Vaisseau à {round(d,-1):.0f} mètres, cap {round(c)%360}.',f' Ship {round(d,-1):.0f} meters away, heading {round(c)%360}.')
            dire(m.strip())
    elif k=='SellOrganicData' or k=='Died':
        if k=='Died' and (invendu or inconnus): dire(tr('Données biologiques perdues.','Biological data lost.'))
        invendu=0; inconnus=0; cours=None
    elif k=='Touchdown' and e.get('Latitude') is not None: navire=(e['Latitude'],e['Longitude'])
    elif k=='Liftoff':
        navire=None
        if not e.get('PlayerControlled'): alerte(tr('Ton vaisseau a redécollé. Rappelle-le avant de rentrer.','Your ship took off. Recall it before heading back.'))
    elif k=='Docked':
        if (invendu or inconnus) and 'vistagenomics' in e.get('StationServices',[]): dire(tr('Vista Genomics est ici. Pense à vendre tes échantillons.','Vista Genomics is here. Remember to sell your samples.'))
    elif k=='Scan' and e.get('SurfaceGravity'): grav[e['BodyID'],e['SystemAddress']]=e['SurfaceGravity']/9.80665
    elif k=='ApproachBody':
        x=grav.get((e['BodyID'],e['SystemAddress']))
        if x and x>=1: dire(tr(f'Attention, gravité forte : {fr(x)} g. Descends doucement.',f'Careful, high gravity: {fr(x)} g. Descend slowly.'))
    elif k=='FSSBodySignals':
        for q in e['Signals']:
            if 'Biological' in q['Type']: x=' '.join(e['BodyName'].split('-')[-1].split()[1:]) or tr('ce corps','this body'); dire(tr(f"{q['Count']} signaux biologiques sur {x}.",f"{q['Count']} biological signals on {x}."))
    elif k=='FSDJump': dire(tr(f"Arrivé à {e['StarSystem']}. ",f"Arrived at {e['StarSystem']}. ")+(etape(itin.arrive,e['StarSystem']) or ''))
    elif k=='LoadGame':
        m=etape(itin.reprise)
        if m: dire(m)
    elif k=='FuelScoop' and e['Total']>=cap-.1: dire(tr('Plein terminé.','Tank full.'))
    elif k=='ShipTargeted':
        j=juger(e); c=(e.get('PilotName'),e.get('Ship'))
        if j and c not in jugees: jugees.add(c); dire(j[0])
    elif k=='UnderAttack' and e.get('Target')=='You': alerte(tr('Tu es attaqué !','You are under attack!'))
    elif k=='ShieldState' and not e['ShieldsUp']: alerte(tr('Boucliers tombés !','Shields down!'))
    elif k=='HullDamage' and e.get('PlayerPilot') and e['Health']<coque-.1: coque=e['Health']; dire(tr(f'Coque à {round(coque*100)} pour cent.',f'Hull at {round(coque*100)} percent.'))
    elif k in('Repair','RepairAll'): coque=1.
    if k=='Loadout': globals().update(cap=e.get('FuelCapacity',{}).get('Main',1e9),coque=e.get('HullHealth',1))
cap=1e9; last={}
def alerte(x):
    if time.time()-last.get(x,0)>20 or TEST: last[x]=time.time(); dire(x)
files=config.journaux()[-6:]
for p in files:
    f=open(p,encoding='utf8')
    for l in f:
        e=json.loads(l)
        if TEST and p==files[-1] and e['event'] not in('Music',): 
            print(e['timestamp'][11:19],e['event']) if e['event'] in('ScanOrganic','SAASignalsFound','FSDJump','Docked','FuelScoop','FSSBodySignals','SellOrganicData','UnderAttack','Touchdown') else None
        event(e)
if TEST: print('etat',invendu,inconnus,cours,navire,{k:reste(k) for k in genres}); sys.exit()
ox=1.; pied=None; rappel=0; palier=1
def retour(s):   # vitesse mesuree en course : environ 5 m/s
    if not navire or s.get('Latitude') is None: return ''
    d,c=vers(s,navire); return tr(f' Vaisseau à {round(d,-1):.0f} mètres, cap {round(c)%360}, environ {max(1,round(d/300))} minutes de retour.',f' Ship {round(d,-1):.0f} meters away, heading {round(c)%360}, about {max(1,round(d/300))} minutes back.')
def combi(s):
    # le jeu n'ecrit pas la batterie : oxygene, duree a pied et temperature servent d'alerte
    global ox,pied,rappel,palier
    if not s: return
    f2=s.get('Flags2',0)
    if not f2&1 or f2&(1<<1|1<<13|1<<14): pied=None; ox=1.; return
    if pied is None: pied=time.time(); rappel=0; palier=1
    m=int((time.time()-pied)/60)
    if m>=10 and m//5>rappel:
        rappel=m//5; dire(tr(f"{m} minutes à pied, vérifie ta batterie.",f'{m} minutes on foot, check your battery.')+retour(s))
    if navire and s.get('Latitude') is not None:
        k=int(vers(s,navire)[0]//500)
        if k>palier: dire((tr('Attention, à deux kilomètres le vaisseau repart tout seul. ','Careful, at two kilometers the ship leaves on its own. ') if k==3 else '')+tr('Tu t\'éloignes.','You are moving away.')+retour(s))
        palier=max(palier,k)
    o=s.get('Oxygen')
    if o is not None:
        for x in (.9,.6,.3,.15):
            if o<x<=ox: dire(tr(f"Oxygène à {round(o*100)} pour cent. Recharge ta batterie ou rentre.",f'Oxygen at {round(o*100)} percent. Recharge your battery or head back.')+retour(s)); break
        ox=o
    if f2>>11&1: alerte(tr('Chaleur extrême.','Extreme heat.'))
live=True; cible=None; vu=0
print('pret',invendu,cours,navire,flush=True)
while True:
    try:
        while True:
            pos=f.tell(); l=f.readline()
            if not l: break
            if not l.endswith('\n'): f.seek(pos); break
            event(json.loads(l))
        q=config.dernier_journal()
        if q!=p: p=q; f=open(p,encoding='utf8')
        s=status(); combi(s); d=s.get('Destination') or {}; c=(d.get('System'),d.get('Body'),d.get('Name'))
        if s and c!=cible and s.get('GuiFocus') in (0,None):   # annonce la cible une fois le panneau ferme
            if cible is not None and d.get('Name') and d.get('Body') and not (d.get('Name_Localised') or d['Name']).startswith('$'):
                x=d.get('Name_Localised') or d['Name']; dire(tr('Cible : ','Target: ')+(x.split('-')[-1].split(' ',1)[-1] if ' Sector ' in x else x)+'.')
            cible=c
    except Exception as x: print('erreur',repr(x),flush=True)
    time.sleep(.4)
