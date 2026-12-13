# pour chaque etape de la route tracee dans le jeu : le systeme est-il deja connu des joueurs (EDSM + Spansh) ?
# usage : python -m claudia.navigation.connu         -> verifie la route en cours une fois
#         python -m claudia.navigation.connu veille  -> verifie a chaque nouvelle route et l'annonce
import json,sys,time,urllib.request,urllib.parse
from claudia import config
from claudia.config import tr
from claudia.navigation.spansh import req
from claudia.voix.parle import dire
D=config.jeu('NavRoute.json')
def route(): return json.load(open(D,encoding='utf8')).get('Route') or []
def connus(N):
    K=set()
    for i in range(0,len(N),40):
        q=urllib.parse.urlencode([('systemName[]',n) for n in N[i:i+40]])
        r=urllib.request.Request('https://www.edsm.net/api-v1/systems?'+q,headers={'User-Agent':'python'})
        K|={s['name'].lower() for s in json.load(urllib.request.urlopen(r,timeout=30)) or []}
    for n in [n for n in N if n.lower() not in K][:40]:
        if any(x['name'].lower()==n.lower() for x in req('https://spansh.co.uk/api/systems/search',{"filters":{"name":{"value":n}},"size":5,"page":0}).get('results') or []): K.add(n.lower())
    return K
def verifie():
    R=route()[1:]
    if not R: return None
    N=[s['StarSystem'] for s in R]; K=connus(N)
    for s in R: print(tr('connu  ','known  ') if s['StarSystem'].lower() in K else tr('INCONNU','UNKNOWN'),s['StarSystem'],s.get('StarClass'))
    return [n for n in N if n.lower() not in K],len(N)
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if sys.argv[1:]!=['veille']: print(verifie()); sys.exit()
    vu=json.dumps([s['StarSystem'] for s in route()])
    while True:
        time.sleep(2)
        try:
            c=json.dumps([s['StarSystem'] for s in route()])
            if c==vu: continue
            vu=c; r=verifie()
            if not r: continue
            I,n=r
            t=(tr(f"Route vérifiée : {len(I)} système{'s' if len(I)>1 else ''} inconnu{'s' if len(I)>1 else ''} sur {n}.",f"Route checked: {len(I)} unknown system{'s' if len(I)>1 else ''} out of {n}.") if I else None)
            print(time.strftime('%T'),r,flush=True)
            if t: dire(t)
        except Exception as e: print('erreur',type(e).__name__,e,flush=True)
