# mondes a Stratum deja connus autour de la position actuelle (base Spansh)
import sys,collections
sys.stdout.reconfigure(encoding='utf-8')
from claudia.navigation.spansh import position,req
ici=position()[1]
S=collections.defaultdict(list)
for flt in ({"genuses":{"value":["Stratum"]}},{"landmarks":[{"type":"Stratum","subtype":["Stratum Tectonicas"]}]}):
    try:
        d=req("https://spansh.co.uk/api/bodies/search",{"filters":{"distance":{"min":"0","max":"110"},**flt},"sort":[{"distance":{"direction":"asc"}}],"size":200,"page":0,"reference_coords":dict(zip('xyz',ici))})
        print(list(flt),d['count'])
        for b in d['results']:
            g=[x if isinstance(x,str) else x.get('name') for x in b.get('genuses') or []]; lm=sorted({x.get('subtype') for x in b.get('landmarks') or []})
            if ('Stratum' in g or any('Stratum' in str(x) for x in lm)) and b['name'] not in [z[0] for z in S[b['system_name']]]: S[b['system_name']].append((b['name'],round(b['distance'],1),b.get('subtype'),b.get('atmosphere'),round(b.get('surface_temperature') or 0),round(b.get('gravity') or 0,2),round(b['distance_to_arrival']),g,lm))
    except Exception as x: print(list(flt),x)
for n,v in sorted(S.items(),key=lambda k:k[1][0][1])[:14]:
    for b in v: print(b)
