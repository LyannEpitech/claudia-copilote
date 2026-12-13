# bilan du systeme courant : corps, signaux, visites
import json,sys
from claudia import config
from claudia.config import tr
sys.stdout.reconfigure(encoding='utf-8')
f=config.dernier_journal()
E=[json.loads(l) for l in open(f,encoding='utf8') if l.strip().endswith('}')]
a=[e for e in E if e['event'] in('FSDJump','Location','CarrierJump')][-1]; sy=a['StarSystem']
S={};B={}
for e in E:
    n=str(e.get('BodyName'))
    if e.get('SystemAddress')!=a['SystemAddress']: continue
    if e['event'] in('FSSDiscoveryScan','FSSAllBodiesFound'): print(e['event'],e.get('BodyCount'),e.get('Count'))
    if 'Belt' in n or 'Ring' in n: continue
    if e['event']=='Scan': S[n[len(sy)+1:]]=e
    if e['event'] in('FSSBodySignals','SAASignalsFound'): B[n[len(sy)+1:]]=[s['Count'] for s in e['Signals'] if 'Bio' in s['Type']]+[g.get('Genus_Localised') for g in e.get('Genuses') or []]
print(sy)
for n,e in sorted(S.items()): print(n or '*','|',e.get('PlanetClass') or e.get('StarType'),'| land',e.get('Landable'),'|',e.get('Atmosphere'),'|',round(e.get('SurfaceTemperature',0)),'K',round(e.get('SurfaceGravity',0)/9.81,2),'g',round(e['DistanceFromArrivalLS']),'ls | '+tr('vu','discovered'),e['WasDiscovered'],tr('carto','mapped'),e['WasMapped'],tr('pied','footfall'),e.get('WasFootfalled'),'| bio',B.get(n))
