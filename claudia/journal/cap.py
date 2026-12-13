# python -m claudia.journal.cap lat lon : distance et cap vers un point depuis la position actuelle (grand cercle)
import json,math,sys
from claudia import config
from claudia.config import tr
s=json.load(open(config.jeu('Status.json'),encoding='utf8'))
if 'Latitude' not in s: print(tr('pas pres d une planete','not near a planet')); sys.exit()
a,b,c,d=map(math.radians,(s['Latitude'],s['Longitude'],float(sys.argv[1]),float(sys.argv[2])))
h=math.acos(max(-1,min(1,math.sin(a)*math.sin(c)+math.cos(a)*math.cos(c)*math.cos(d-b))))
z=math.degrees(math.atan2(math.sin(d-b)*math.cos(c),math.cos(a)*math.sin(c)-math.sin(a)*math.cos(c)*math.cos(d-b)))%360
print(f"distance {h*s['PlanetRadius']/1000:.1f} km, {tr('cap','heading')} {z:.0f}, {tr('cap actuel','current heading')} {s.get('Heading',0)%360}, altitude {s.get('Altitude')}")
