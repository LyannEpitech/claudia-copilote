# mondes riches en metaux avec signaux biologiques CONFIRMES : genre connu -> statistiques ; genre inconnu (jamais cartographie) -> cibles
import collections,json,sys
from claudia import config
from claudia.navigation.spansh import position,req
sys.stdout.reconfigure(encoding='utf-8')
c=dict(zip('xyz',position()[1]))
A=["Thin Carbon dioxide","Thin Sulphur dioxide","Thin Ammonia","Thin Water","Thin Carbon dioxide-rich","Thin Argon","Thin Oxygen"]
B=[]
for a in A:
    for p in range(8):
        d=req("https://spansh.co.uk/api/bodies/search",{"filters":{"distance":{"min":"0","max":"700"},"subtype":{"value":["High metal content world"]},"atmosphere":{"value":[a]},"signals":[{"name":"Biological","count":{"value":["1","20"],"comparison":"<=>"}}]},"sort":[{"distance":{"direction":"asc"}}],"size":500,"page":p,"reference_coords":c})
        r=d.get('results') or []; B+=r
        if p==0: print(a,d.get('count'),d.get('error'))
        if len(r)<500: break
n=lambda b:sum(s['count'] for s in b.get('signals') or [] if s['name']=='Biological')
g=lambda b:{x['name'] for x in b.get('genuses') or []}
T=lambda b:(b.get('surface_temperature') or 0)
cl=lambda b:(b['atmosphere'],min(n(b),4),'<165' if T(b)<165 else '165-190' if T(b)<190 else '190-250' if T(b)<250 else '>250')
S=collections.defaultdict(lambda:[0,0])
for b in B:
    if g(b): S[cl(b)][0]+=1; S[cl(b)][1]+='Stratum' in g(b)
for k,v in sorted(S.items()): print(k,v)
print('genre inconnu:'); R=[]
for b in B:
    if n(b) and not g(b) and 165<=T(b)<=450 and (b.get('gravity') or 9)<.62:
        s=S.get(cl(b),[0,0]); R.append((s[1]/s[0] if s[0]>=5 else -1,b))
R.sort(key=lambda r:(-r[0],r[1]['distance']))
print(len(R)); json.dump([(p,b['name'],b['system_name'],b['distance'],n(b)) for p,b in R],open(config.etat('sur.json'),'w'))
for p,b in R[:45]: print(f"{p:.2f}",round(b['distance']),b['name'],n(b),b['atmosphere'][5:],round(T(b)),round(b['gravity'],2),round(b['distance_to_arrival']),b['updated_at'][:10])
print('Stratum CONFIRME proche:')
for b in sorted(B,key=lambda b:b['distance']):
    if 'Stratum' in g(b) and 165<=T(b)<=450 and b['distance']<200: print(round(b['distance']),b['name'],n(b),round(T(b)),round(b['gravity'],2),round(b['distance_to_arrival']),b['updated_at'][:10])
