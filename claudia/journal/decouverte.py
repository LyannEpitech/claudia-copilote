# annonce, a l'arrivee, si le systeme n'a jamais ete decouvert (WasDiscovered du scan de l'etoile)
import json,time
from claudia import config
from claudia.config import tr
from claudia.voix.parle import dire
dernier=config.dernier_journal
f=dernier(); h=open(f,encoding='utf8'); h.seek(0,2); sysn=None; dit=set(); buf=''
while True:
    l=h.readline()
    if not l:
        time.sleep(.5); g=dernier()
        if g!=f: f=g; h=open(f,encoding='utf8'); buf=''
        continue
    buf+=l
    if not buf.endswith('\n'): continue
    l,buf=buf,''
    try: e=json.loads(l)
    except ValueError: continue
    if e['event']=='FSDJump': sysn=e['StarSystem']
    if e['event']=='Scan' and e.get('StarType') and e.get('WasDiscovered') is True and e.get('ScanType')=='AutoScan' and e['StarSystem'] not in dit:
        dit.add(e['StarSystem']); print(time.strftime('%T'),'deja decouvert',e['StarSystem'],flush=True)
        dire(tr('Étoile déjà découverte.','Star already discovered.'))
    if e['event']=='Scan' and e.get('StarType') and e.get('WasDiscovered') is False and e['StarSystem'] not in dit:
        dit.add(e['StarSystem']); print(time.strftime('%T'),'JAMAIS DECOUVERT',e['StarSystem'],flush=True)
        dire(tr("Système jamais découvert ! Détecteur D, puis scanne tout dans l'A C S.",'Undiscovered system! Honk, then scan everything in the F S S.'))
