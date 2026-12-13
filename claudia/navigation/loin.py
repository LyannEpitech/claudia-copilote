# densite de systemes connus selon la direction et la distance, depuis la position actuelle
import math,sys
sys.stdout.reconfigure(encoding='utf-8')
from claudia.navigation.spansh import position,req
nom,ici=position()
print(nom,ici)
h=math.hypot(ici[0],ici[2]); u=(ici[0]/h,ici[2]/h)
for D in (600,1000,1500):
    for a in (-60,0,60):
        for y in (-250,0,250):
            t=math.radians(a); v=(u[0]*math.cos(t)-u[1]*math.sin(t),u[0]*math.sin(t)+u[1]*math.cos(t))
            c=[ici[0]+D*v[0],y,ici[2]+D*v[1]]; r=dict(zip('xyz',c))
            n=req("https://spansh.co.uk/api/systems/search",{"filters":{"distance":{"min":"0","max":"40"}},"size":1,"page":0,"reference_coords":r}).get('count')
            p=req("https://spansh.co.uk/api/bodies/search",{"filters":{"distance":{"min":"0","max":"100"},"signals":[{"name":"Biological","comparison":"<=>","count":[1,15]}]},"size":1,"page":0,"reference_coords":r}).get('count')
            print(D,a,y,[round(x) for x in c],'systemes connus 40 al',n,'| planetes bio connues 100 al',p)
