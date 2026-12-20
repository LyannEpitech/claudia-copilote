# etat du jeu en une ligne, puis les derniers evenements du journal
import json,sys,time
from claudia import config
sys.stdout.reconfigure(encoding='utf-8')
for _ in range(20):
    try: s=json.load(open(config.jeu('Status.json'),encoding='utf8')); break
    except ValueError: time.sleep(.05)
f=s.get('Flags',0); f2=s.get('Flags2',0)
N={0:'docked',1:'pose',2:'train sorti',4:'supercroisiere',16:'mass lock',17:'FSD charge',18:'FSD cooldown',19:'carburant bas',22:'danger',23:'interdiction',26:'SRV',27:'analyse'}
print('ETAT',s['timestamp'][11:19],[v for k,v in N.items() if f>>k&1],'A PIED' if f2&1 else '','focus',s.get('GuiFocus'),'fuel',round((s.get('Fuel') or {}).get('FuelMain',0),1),'solde',s.get('Balance'),'dest',(s.get('Destination') or {}).get('Name_Localised') or (s.get('Destination') or {}).get('Name'),{k:s[k] for k in ('BodyName','Latitude','Longitude','Heading','Altitude') if k in s})
L=[json.loads(l) for l in open(config.dernier_journal(),encoding='utf8') if l.endswith('\n')]
if f&1:   # a quai : services utiles de la station, pour ne pas envoyer le joueur chercher ce qui n'y est pas
    d=next((e for e in reversed(L) if e['event'] in('Docked','Location') and e.get('StationServices')),None)
    if d:
        S={'rearm':'réarmement','repair':'réparation','refuel':'carburant','outfitting':'équipement','shipyard':'chantier','materialtrader':'négociant matériaux','facilitator':'Interstellar Factors','techBroker':'courtier','searchrescue':'recherche et sauvetage'}
        print('STATION',d.get('StationName'),': a',[v for k,v in S.items() if k in d['StationServices']],'; pas de',[v for k,v in S.items() if k not in d['StationServices']])
sk={'Music','ShipLocker','ReceiveText','FSSSignalDiscovered','ScanBaryCentre','ModuleInfo','Backpack','NavRoute','Loadout'}
for e in [e for e in L if e['event'] not in sk and 'Belt' not in e.get('BodyName','')][-8:]:
    t=e.pop('timestamp')[11:19]; n=e.pop('event'); print(t,n,{k:v for k,v in e.items() if not isinstance(v,(dict,list)) or k in('Signals','Genuses')and v} if n!='Scan' else (e['BodyName'],e.get('PlanetClass') or e.get('StarType'),round(e['DistanceFromArrivalLS'])))
