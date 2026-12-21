# Affichage par-dessus Elite : lit seulement les fichiers officiels du jeu. "python -m claudia.affichage.overlay demo" montre des valeurs fictives.
import calendar,ctypes,json,os,sys,time,tkinter as tk,tkinter.font as tkf
from math import radians as R,degrees as D,sin,cos,atan2,acos
from claudia import config
from claudia.config import tr
from claudia.affichage import fiche,objectif,pointeur
from claudia.journal.cible import juger
from claudia.journal.especes import COL,VAL
from claudia.navigation import itin
sys.stdout.reconfigure(encoding='utf-8')
DEMO='demo' in sys.argv
def lire_status():
    try: return json.load(open(config.jeu('Status.json'),encoding='utf8'))
    except Exception: return None
def vers(s,p):
    a,o,r=s['Latitude'],s['Longitude'],s['PlanetRadius']; la,lo=p; dl=R(lo-o)
    d=r*acos(max(-1,min(1,sin(R(a))*sin(R(la))+cos(R(a))*cos(R(la))*cos(dl))))
    return d,D(atan2(sin(dl)*cos(R(la)),cos(R(a))*sin(R(la))-sin(R(a))*cos(R(la))*cos(dl)))%360
class Etat:
    def __init__(s): s.genres={}; s.faits={}; s.corps={}; s.vente=0.; s.inconnus=0; s.navire=None; s.esp=None; s.genre=None; s.n=0; s.pts=[]; s.f=None; s.chemin=None; s.direct=False; s.sys=None; s.sta=None; s.pad=None; s.pop=None; s.bio={}; s.grav={}; s.scan=False; s.pied=None; s.parti=False; s.ventes=[]; s.cible=None; s.plein=32.; s.interd=0; s.attaque=0; s.vista=False; s.niveau=0; s.sur=[]; s.marche={}; s.jug=None
    def event(s,e):
        k=e.get('event')
        t0=calendar.timegm(time.strptime(e['timestamp'],'%Y-%m-%dT%H:%M:%SZ'))
        if k in('FSDJump','CarrierJump') or k=='Location' and e.get('StarSystem')!=s.sys: s.bio={}; s.scan=False
        if k in('FSDJump','Location','CarrierJump'): s.pop=e.get('Population')
        if k=='Scan' and e.get('Landable') and 'WasFootfalled' in e: s.marche[e['BodyName']]=e['WasFootfalled']
        if k in('FSSBodySignals','SAASignalsFound'):
            c=sum(q['Count'] for q in e.get('Signals',[]) if 'Biological' in q['Type'])
            if c: s.bio[e['BodyName']]=c
        elif k=='FSSDiscoveryScan': s.scan=True
        elif k=='Scan' and e.get('SurfaceGravity'): s.grav[e['BodyName']]=e['SurfaceGravity']/9.80665
        elif k=='ReservoirReplenished': s.sur=(s.sur+[t0])[-4:]
        elif k=='Disembark': s.pied=t0 if e.get('OnPlanet') else None
        elif k=='Embark': s.pied=None; s.parti=False
        elif k=='FSDTarget': s.cible=e
        elif k=='ShipTargeted': s.jug=(juger(e),t0) if e.get('TargetLocked') else None
        elif k=='Loadout': s.plein=e.get('FuelCapacity',{}).get('Main',32.)
        elif k=='Interdicted': s.interd=t0
        elif k=='UnderAttack' and e.get('Target')=='You': s.attaque=t0
        if k in('Embark','Disembark') and e.get('OnStation'): s.sta=e.get('StationName')
        if k=='SellOrganicData': s.ventes.append((t0,sum(b['Value']+b['Bonus'] for b in e['BioData'])/1e6))
        if k=='Docked': s.vista='vistagenomics' in e.get('StationServices',[])
        if k=='Liftoff': s.parti=not e.get('PlayerControlled') and s.pied is not None
        if k=='Touchdown': s.parti=False
        if k in('FSDJump','Location','CarrierJump'): s.sys=e.get('StarSystem'); s.pad=None; s.sta=e.get('StationName') if e.get('Docked') else None
        elif k=='Docked': s.sys=e['StarSystem']; s.sta=e['StationName']; s.pad=None
        elif k=='Undocked': s.sta=None; s.pad=None
        elif k=='DockingGranted': s.pad=e['LandingPad']
        elif k in('DockingCancelled','DockingTimeout','SupercruiseEntry'): s.pad=None
        if k=='SAASignalsFound' and e.get('Genuses'):
            b=(e['SystemAddress'],e['BodyID']); s.genres[b]=[g.get('Genus_Localised') or g['Genus'] for g in e['Genuses']]; s.corps[e['BodyName']]=b
        elif k=='ScanOrganic':
            t=e['ScanType']; st=(lire_status() or {}) if s.direct else {}
            if t=='Analyse':
                s.faits.setdefault((e['SystemAddress'],e['Body']),set()).add(e.get('Genus_Localised')); v=VAL.get(e.get('Species_Localised'))
                if v: s.vente+=v
                else: s.inconnus+=1
                s.n=0; s.pts=[]; s.esp=None
            else:
                if t=='Log': s.pts=[]; s.n=0
                s.n+=1; s.esp=e.get('Species_Localised'); s.genre=e.get('Genus_Localised')
                if st.get('Latitude') is not None: s.pts.append((st['Latitude'],st['Longitude']))
        elif k in('SellOrganicData','Died'): s.vente=0; s.inconnus=0; s.n=0; s.pts=[]; s.esp=None
        elif k=='Touchdown' and e.get('Latitude') is not None: s.navire=(e['Latitude'],e['Longitude'])
        elif k in('Liftoff','SupercruiseEntry','FSDJump','Docked'): s.navire=None
    def suivre(s):
        L=config.journaux()
        if s.f is None:
            for p in L[-6:]:
                s.chemin=p; s.f=open(p,encoding='utf8'); s.vider()
            s.direct=True
        else:
            s.vider()
            if L[-1]!=s.chemin: s.chemin=L[-1]; s.f.close(); s.f=open(s.chemin,encoding='utf8'); s.vider()
    def vider(s):
        while True:
            pos=s.f.tell(); l=s.f.readline()
            if not l: return
            if not l.endswith('\n'): s.f.seek(pos); return
            try: s.event(json.loads(l))
            except (ValueError,KeyError) as x: print('ignore',repr(x),flush=True)
u=ctypes.windll.user32; u.SetProcessDPIAware(); u.GetForegroundWindow.restype=ctypes.c_void_p
u.GetWindowTextW.argtypes=[ctypes.c_void_p,ctypes.c_wchar_p,ctypes.c_int]
for n in('GetWindowLongW','SetWindowLongW','GetParent'): getattr(u,n).argtypes=[ctypes.c_void_p]+([ctypes.c_int] if n!='GetParent' else [])+([ctypes.c_long] if n[0]=='S' else [])
u.GetParent.restype=ctypes.c_void_p
class RECT(ctypes.Structure): _fields_=[(n,ctypes.c_long) for n in('l','t','r','b')]
class PT(ctypes.Structure): _fields_=[('x',ctypes.c_long),('y',ctypes.c_long)]
u.GetClientRect.argtypes=[ctypes.c_void_p,ctypes.POINTER(RECT)]; u.ClientToScreen.argtypes=[ctypes.c_void_p,ctypes.POINTER(PT)]
def jeu():
    h=u.GetForegroundWindow(); b=ctypes.create_unicode_buffer(200); u.GetWindowTextW(h,b,200)
    if not('Elite' in b.value and 'Dangerous' in b.value): return None
    r=RECT(); p=PT(); u.GetClientRect(h,ctypes.byref(r)); u.ClientToScreen(h,ctypes.byref(p)); return p.x,p.y,r.r,r.b
FOND='#06131b'; BORD='#1d4c60'; TRAIT='#143341'; TRAME='#0a1c26'; ACC='#5fd8ff'; CLE='#010203'; OR='#ff9a3c'; BL='#8fe3ff'; GR='#79a6b8'; VERT='#4be37a'; ROUGE='#ff5a4d'; BLANC='#e2f6ff'   # style hologramme bleu clair, comme les boucliers du cockpit
def fenetre(root):
    w=tk.Toplevel(root); w.withdraw(); w.overrideredirect(True); w.configure(bg=CLE); w.attributes('-topmost',True,'-transparentcolor',CLE,'-alpha',.86)
    c=tk.Canvas(w,bg=CLE,highlightthickness=0); c.pack(fill='both',expand=True); w.update_idletasks()
    h=u.GetParent(w.winfo_id()) or w.winfo_id()
    u.SetWindowLongW(h,-20,u.GetWindowLongW(h,-20)|0x80000|0x20|0x80|0x8000000)   # clics traversants, jamais active
    return w,c
def avant():
    """Fenetre active avant le demarrage ; si c'etait un ancien affichage (titre 'tk') ou rien, le jeu."""
    h=u.GetForegroundWindow(); b=ctypes.create_unicode_buffer(200); u.GetWindowTextW(ctypes.c_void_p(h),b,200)
    return h if h and b.value not in('','tk') else u.FindWindowW('FrontierDevelopmentsAppWinClass',None)
u.FindWindowW.restype=ctypes.c_void_p; AVANT=avant()
root=tk.Tk(); root.withdraw(); P,pc=fenetre(root); T,tc=fenetre(root); B,bc=fenetre(root); C,cc=fenetre(root); G,gc=fenetre(root); Q,qc=fenetre(root); vis={P:False,T:False,B:False,C:False,G:False,Q:False}; der={}
F=lambda t,g='normal': ('Segoe UI',-t,g)
FK=('Bahnschrift SemiBold',-11); FT=('Bahnschrift SemiBold',-19); FL=('Bahnschrift',-12); FV=('Segoe UI',-15); FD=('Bahnschrift SemiBold',-36)   # polices : titres, libelles, valeurs, grands chiffres
gc.create_polygon(24,4,45,41,3,41,fill=FOND,outline=BL,width=3); gc.create_text(24,28,text='!',fill=BL,font=F(22,'bold'))   # froid extreme : petit triangle, sans voix
def montre(w,geo):
    if geo is None:
        if vis[w]: w.withdraw(); vis[w]=False
        return
    if der.get(w)!=geo: w.geometry(geo); der[w]=geo
    if not vis[w]: w.deiconify(); w.attributes('-topmost',True); vis[w]=True
E=Etat(); open(config.etat('ptt.log'),'a').close(); LOG=open(config.etat('ptt.log'),encoding='utf8'); LOG.seek(0,2); texte=None; fin=0; dessin=None
def sous_titres():
    global texte,fin
    for l in LOG.readlines():
        x=l.strip()[9:]
        if x.startswith('dit: '): texte=('',x[5:]); fin=time.time()+max(4,len(x)/13)
    if time.time()>fin: texte=None
def vir(x,n=1): x=f'{x:.{n}f}'; return tr(x.replace('.',','),x)
def court(n): return n[len(E.sys)+1:] if E.sys and n.startswith(E.sys+' ') else n
def alertes(s):
    """Bandeau rouge : seulement l'urgence la plus grave."""
    f=s.get('Flags',0); f2=s.get('Flags2',0); t=time.time(); ox=s.get('Oxygen'); pied=f2&1
    if f>>23&1: return tr('INTERCEPTION — gaz à zéro pour te soumettre, puis accélère et fuis','INTERDICTION — zero throttle to submit, then boost and run')
    if pied and ox is not None and ox<=.3: return tr(f'OXYGÈNE {ox*100:.0f} % — rentre ou recharge ta batterie',f'OXYGEN {ox*100:.0f}% — head back or recharge your battery')
    if f2>>7&1: return tr('SANTÉ BASSE — utilise un médikit','HEALTH LOW — use a medkit')
    if not pied and len(E.sur)==4 and E.sur[3]-E.sur[0]<8 and t-E.sur[3]<4: return tr(f"COUPE LA SURCHARGE — elle chauffe et vide le réservoir : {(s.get('Fuel') or {}).get('FuelMain',0):.0f} t",f"STOP THE OVERCHARGE — it heats up and drains the tank: {(s.get('Fuel') or {}).get('FuelMain',0):.0f} t")
    if not pied and f>>20&1: return tr('SURCHAUFFE — éloigne-toi de la source de chaleur','OVERHEATING — move away from the heat source')
    if not pied and t-E.attaque<15 and not f>>0&1: return tr('TU ES ATTAQUÉ — accélère et saute','UNDER ATTACK — boost and jump') if f>>3&1 else tr('BOUCLIERS TOMBÉS — fuis maintenant','SHIELDS DOWN — run now')
    if not pied and f>>19&1 and not f&1: return tr('CARBURANT BAS — recharge sur une étoile K G B F O A M','FUEL LOW — scoop from a K G B F O A M star')
    if f2>>11&1 and pied: return tr('CHALEUR EXTRÊME — rentre vite','EXTREME HEAT — head back fast')
def mode(s):
    f=s.get('Flags',0); f2=s.get('Flags2',0); sol=s.get('Latitude') is not None; pied=bool(f2&1)
    if pied: return 'pied' if sol else 'station'
    if f&1: return 'station'
    if f>>17&1 and E.cible and not sol: return 'saut'
    if sol: return 'planete'
    return 'croisiere' if f>>4&1 else 'espace'
def plantes(nom,L):
    if nom in E.marche: L.append(('texte',tr('Déjà visitée','Footfall'),tr('oui : bonus peu probable','yes: bonus unlikely') if E.marche[nom] else tr('non : bonus ×5 possible','none: ×5 bonus possible'),ROUGE if E.marche[nom] else VERT))
    b=E.corps.get(nom)
    if b:
        q=[g for g in E.genres[b] if g not in E.faits.get(b,set())]
        mx=lambda g: max([v for k,v in VAL.items() if k.split()[0]==g],default=0)
        q.sort(key=lambda g:-mx(g)); L.append(('texte',tr('Reste','Left'),', '.join(q) if q else tr('tout est fait !','all done!'),BLANC if q else VERT))
    elif E.bio.get(nom): L.append(('texte',tr('Plantes','Plants'),tr(f'{E.bio[nom]} signaux : cartographie pour les connaître',f'{E.bio[nom]} signals: map it to identify them'),BL))
def contenu(s):
    """Lignes a afficher selon la situation."""
    L=[]; m=mode(s); f=s.get('Flags',0); nom=s.get('BodyName'); carb=(s.get('Fuel') or {}).get('FuelMain'); t=lambda a,b,c=BLANC:L.append(('texte',a,b,c))
    if f>>11&1 and carb is not None:
        q=carb/E.plein
        return [('titre',tr('Recharge en cours','Fuel scooping'),f'{q*100:.0f} %'),('texte',tr('Carburant','Fuel'),f'{carb:.0f} / {E.plein:.0f} t',VERT if q>.98 else BLANC),('texte',tr('Chaleur','Heat'),tr('éloigne-toi un peu !','back off a little!') if f>>20&1 else tr('reste sous 60 %','stay below 60%'),ROUGE if f>>20&1 else GR),('texte',tr('Ensuite','Then'),tr('plein fait : saute','tank full: jump') if q>.98 else tr('ne bouge pas','hold still'),VERT if q>.98 else GR)]
    if m=='pied':
        if E.n and E.esp:
            d=None; need=COL.get(E.genre,0)
            if len(E.pts)==E.n: d=min(vers(s,p)[0] for p in E.pts)
            L.append(('titre',E.esp,f'{E.n}/3')); L.append(('dist',d,need)); L.append(('code',))
        if E.navire:
            d,c=vers(s,E.navire)
            if d>25: L.append(('fleche',tr('Vaisseau','Ship'),d,(c-s.get('Heading',0))%360))
        elif E.parti: t(tr('Vaisseau','Ship'),tr('reparti en orbite : A, puis « Rappeler vaisseau »','back in orbit: use "Recall ship"'),ROUGE)
        if E.pied:
            n=int((time.time()-E.pied)/60)
            if 0<=n<600: t(tr('À pied','On foot'),f'{n} min'+(tr(' : regarde ta batterie',': check your battery') if n>=10 else ''),OR if n>=10 else GR)
        ox=s.get('Oxygen')
        if ox is not None and ox<.95: t(tr('Oxygène','Oxygen'),f'{ox*100:.0f} %',ROUGE if ox<=.3 else OR if ox<=.6 else BLANC)
        plantes(nom,L)
    elif m=='planete':
        L.append(('titre',court(nom or tr('Planète','Planet')),''))
        g=E.grav.get(nom); a=s.get('Altitude')
        if g: t(tr('Gravité','Gravity'),vir(g,2)+' g'+(tr(' : descends doucement !',': descend slowly!') if g>=1 else ''),ROUGE if g>=1 else BLANC)
        plantes(nom,L)
        if a is not None and a<500 and not f>>2&1 and not f>>4&1: t(tr('Atterrir','Landing'),tr("sors le train d'atterrissage",'lower the landing gear'),OR)
        elif f>>1&1: t(tr('Posé','Landed'),tr('prêt à débarquer','ready to disembark'),VERT)
    elif m=='saut':
        c=E.cible; ok=(c.get('StarClass') or '?')[0] in 'KGBFOAM' and c.get('StarClass') not in('AeBe','MS'); n=c.get('RemainingJumpsInRoute')
        L.append(('titre',c['Name'],'')); t(tr('Étoile','Star'),f"{c.get('StarClass','?')}"+tr(' : ',': ')+(tr('tu pourras recharger','you can scoop') if ok else tr('pas de recharge','no scooping')),VERT if ok else ROUGE)
        if n: t('Route',tr(f'{n} saut{"s" if n>1 else ""} restant{"s" if n>1 else ""}',f'{n} jump{"s" if n>1 else ""} left'))
    elif m=='croisiere':
        L.append(('titre',E.sys or '',''))
        v=[court(n) for n,x in E.marche.items() if not x and E.bio.get(n) and n.startswith(E.sys or '?')]
        if v: t(tr('Intactes','Untouched'),' · '.join(v[:4]),VERT)
        if E.pop is not None: t(tr('Bonus ×5','×5 bonus'),tr('possible, système sans population','possible, unpopulated system') if not E.pop else tr('peu probable, système habité','unlikely, populated system'),VERT if not E.pop else GR)
        if not E.pop and not E.scan: t(tr('À faire','To do'),tr('balaye le système (honk)','scan the system (honk)'),OR)
        q=[(n,c) for n,c in sorted(E.bio.items(),key=lambda x:-x[1]) if not(E.corps.get(n) and set(E.genres[E.corps[n]])<=E.faits.get(E.corps[n],set()))]
        if q: t(tr('Plantes','Plants'),' · '.join(f'{court(n)} ({c})' for n,c in q[:4]),BL)
    elif m=='station':
        if E.vente or E.inconnus: t(tr('À faire','To do'),tr('vends tes plantes chez Vista Genomics','sell your samples at Vista Genomics') if E.vista else tr('pas de Vista Genomics ici, garde tes plantes','no Vista Genomics here, keep your samples'),VERT if E.vista else OR)
        g=sum(v for a,v in E.ventes if time.time()-a<43200)
        if g: t(tr('Gagné','Earned'),tr(f'{vir(g)} M cr en 12 h',f'{vir(g)} M cr in 12 h'),VERT)
    if m=='espace' and E.jug and E.jug[0] and time.time()-E.jug[1]<90:
        p,nv=E.jug[0]; t(tr('Cible','Target'),p,ROUGE if nv in(2,None) else OR if nv==1 else VERT)
    if m!='pied' and carb is not None and carb/E.plein<.5 and carb>0: t(tr('Carburant','Fuel'),f'{carb/E.plein*100:.0f} %',ROUGE if carb/E.plein<.25 else OR)
    if E.pad and not f&1:
        if not objectif.lire(): t(tr('Plateforme','Pad'),str(E.pad),VERT)
        if not f>>2&1: t(tr('Atterrir','Landing'),tr("sors le train d'atterrissage",'lower the landing gear'),OR)
    if E.vente or E.inconnus: t(tr('À vendre','To sell'),f'{vir(E.vente)} M cr'+(tr(f' + {E.inconnus} autre(s)',f' + {E.inconnus} more') if E.inconnus else ''),OR)
    if m!='pied':
        o=objectif.lire()
        if o: t(tr('Objectif','Goal'),o['station'],OR); t(tr('Étape','Step'),objectif.etape(o,E.sys,E.sta,E.pad,s))
    r=itin.lire()
    if r and r['i']<len(r['etapes']) and m!='pied': t(tr(f"Étape {r['i']+1}/{len(r['etapes'])}",f"Stop {r['i']+1}/{len(r['etapes'])}"),r['etapes'][r['i']],BL)
    return L if len(L)>1 or L and L[0][0]!='titre' else []
def arrondi(c,x1,y1,x2,y2,r,**kw):
    """Rectangle aux coins arrondis."""
    p=[x1+r,y1,x2-r,y1,x2,y1,x2,y1+r,x2,y2-r,x2,y2,x2-r,y2,x1+r,y2,x1,y2,x1,y2-r,x1,y1+r,x1,y1]
    return c.create_polygon(p,smooth=True,splinesteps=16,**kw)
def holo(c,W,h,r=10):
    """Fond hologramme : trame de lignes fines, liseré, coins lumineux."""
    for z in range(5,h-3,4): c.tag_lower(c.create_line(4,z,W-5,z,fill=TRAME))
    c.tag_lower(arrondi(c,1,1,W-2,h,r,fill=FOND,outline=BORD))
    for x,y,dx,dy in((1,1,1,1),(W-2,1,-1,1),(1,h,1,-1),(W-2,h,-1,-1)): c.create_line(x+dx*16,y,x,y,x,y+dy*16,fill=ACC,width=2)
def panneau(L,W,c=None):
    c=c or pc; c.delete('all'); y=14
    lib=[l[1] for l in L if l[0]=='texte' and l[1] and not l[1].isdigit()]
    col=min(118,max([c.bbox(c.create_text(0,0,text=x.upper(),font=FL,anchor='nw'))[2] for x in lib],default=0)+30); c.delete('all')
    for l in L:
        if l[0]=='titre':
            c.create_text(18,y,text='◢ CLAUDIA',anchor='nw',fill=ACC,font=FK); y+=16
            d=c.create_text(W-16,y,text=l[2],anchor='ne',fill=ACC,font=FT) if l[2] else None; dx=c.bbox(d)[0]-10 if d else W-16
            i=c.create_text(18,y,text=l[1],anchor='nw',fill=BLANC,font=FT,width=dx-18); y=c.bbox(i)[3]+8
            c.create_line(18,y,W-16,y,fill=TRAIT); c.create_line(18,y,62,y,fill=ACC,width=2); y+=12
        elif l[0]=='dist':
            d,n=l[1:]
            if d is None: c.create_text(18,y,text=tr(f'Écart à respecter : {n} m',f'Distance to keep: {n} m'),anchor='nw',fill=GR,font=FV); y+=26; continue
            ok=d>=n; k=VERT if ok else ROUGE
            c.create_text(18,y,text=f'{d:.0f} m',anchor='nw',fill=k,font=FD); c.create_text(W-16,y+18,text=tr('prélève !','sample!') if ok else tr(f'encore {n-d:.0f} m',f'{n-d:.0f} m to go'),anchor='ne',fill=k,font=FV); y+=48
            arrondi(c,18,y,W-16,y+6,3,fill=TRAIT,outline=''); p=(W-34)*min(1,d/n if n else 1)
            if p>6: arrondi(c,18,y,18+p,y+6,3,fill=k,outline='')
            y+=18
        elif l[0]=='code':
            x=18
            for k,w in ((VERT,tr('à prélever','sample')),('#5b7dff',tr('trop près','too close')),('#b06bff',tr('autre','other'))):
                c.create_oval(x,y+5,x+9,y+14,fill=k,outline=''); i=c.create_text(x+14,y+1,text=w,anchor='nw',fill=GR,font=FL); x=c.bbox(i)[2]+14
            y+=24
        elif l[0]=='fleche':
            a=R(l[3]); x0,y0=38,y+21; q=lambda r,t:(x0+r*sin(a+R(t)),y0-r*cos(a+R(t)))
            c.create_oval(x0-21,y0-21,x0+21,y0+21,outline=TRAIT,width=2); c.create_polygon(*q(17,0),*q(15,145),*q(6,180),*q(15,-145),fill=BL,outline='')
            c.create_text(70,y+3,text=l[1].upper(),anchor='nw',fill=GR,font=FL); t=vir(l[2]/1000)+' km' if l[2]>=1000 else f'{l[2]:.0f} m'
            c.create_text(70,y+18,text=f'{t}  ·  {max(1,round(l[2]/300))} min',anchor='nw',fill=ROUGE if l[2]>1500 else BLANC,font=FT); y+=52
        elif l[1].isdigit():  # etape numerotee : pastille
            i=c.create_text(50,y,text=l[2],anchor='nw',fill=l[3],font=FV,width=W-16-50); b=c.bbox(i)
            c.create_oval(18,y+1,38,y+21,outline=ACC,width=2); c.create_text(28,y+11,text=l[1],fill=ACC,font=FK); y=max(b[3],y+22)+8
        else:
            c.create_text(18,y+3,text=(l[1] or '').upper(),anchor='nw',fill=GR,font=FL); i=c.create_text(col,y,text=l[2],anchor='nw',fill=l[3],font=FV,width=W-16-col); y=c.bbox(i)[3]+8
    y+=6; holo(c,W,y)
    return y+2
def tic():
    global dessin
    try:
        E.suivre(); s=lire_status(); z=jeu(); sous_titres(); fi=fiche.lire()
        if s and not DEMO: objectif.suivre(E.sta,s.get('Flags',0)&1,s.get('BodyName'),bool(s.get('Flags',0)>>1&1 or s.get('Flags',0)>>26&1))
        if fi and s and s.get('Flags',0)>>11&1: fi=None  # recharge en cours : la jauge passe devant
        if fi and E.n and s and s.get('Flags2',0)&1 and s.get('Latitude') is not None: fi=None  # prelevement en cours : la distance passe devant
        if DEMO and s is not None: demo(s)
        if z and s is not None and s.get('GuiFocus',0) in(0,None):
            X,Y,W,H=z; k=contenu(s)
            if k:  # panneau de situation : a droite, entre l'arc des armes et le bord
                if k!=dessin: dessin=k; demande=panneau(k,280); der['h']=demande
                montre(P,f"280x{der['h']}+{X+W-296}+{Y+int(H*.30)}")
            else: montre(P,None); dessin=None
        elif s is not None: montre(P,None); dessin=None
        if fi and s and s.get('GuiFocus',0)>=6: fi=None  # cartes et autres ecrans pleins : la fiche cacherait tout ; services de station (5) : fiche a droite
        if fi and z:
            menu=bool(s and s.get('GuiFocus')); fw=230 if menu else 264
            k=[('titre',fi['titre'],'')]+[('texte',a,b,BLANC) for a,b in fi['lignes']]
            if (k,fw)!=der.get('f'): der['f']=(k,fw); der['fh']=panneau(k,fw,cc)
            # fiche d'etapes : a gauche, sous la fenetre de discussion et au-dessus des indicateurs d'armes ;
            # dans un menu du jeu, plus etroite, en bas a droite, sous les statistiques des modules
            montre(C,f"{fw}x{der['fh']}+{z[0]+z[2]-fw-12 if menu else z[0]+16}+{z[1]+(max(int(z[3]*.12),min(int(z[3]*.60),z[3]-der['fh']-24)) if menu else int(z[3]*.285))}")
        else: montre(C,None)
        po=pointeur.lire() if z else None
        if po:   # pointeur : cercle qui pulse sur l'element montre, etiquette dessous (dessus en bas d'ecran)
            qc.delete('all'); W2,H2=340,170; cx,cy=W2//2,(118 if po['y']>.75 else 52); r=26+6*abs((time.time()*2)%2-1)
            for k,w in((r+10,1),(r,4)): qc.create_oval(cx-k,cy-k,cx+k,cy+k,outline=OR if w>1 else ACC,width=w)
            if po['texte']:
                ty=8 if po['y']>.75 else 96; i=qc.create_text(cx,ty+6,text=po['texte'],anchor='n',fill=BLANC,font=FV,width=W2-30,justify='center'); b=qc.bbox(i)
                arrondi(qc,b[0]-10,b[1]-6,b[2]+10,b[3]+6,8,fill=FOND,outline=OR,width=2); qc.tag_raise(i)
            montre(Q,f"{W2}x{H2}+{z[0]+int(z[2]*po['x'])-cx}+{z[1]+int(z[3]*po['y'])-cy}")
        else: montre(Q,None)
        al=alertes(s) if z and s is not None else None
        if al:
            bc.delete('all'); i=bc.create_text(412,11,text=al,anchor='n',fill='white',font=('Bahnschrift SemiBold',-20),width=740,justify='center'); b=bc.bbox(i); h=b[3]+11
            arrondi(bc,b[0]-46,1,b[2]+20,h,10,fill='#a8211b',outline='#ff6b5e',width=2); bc.create_text(b[0]-24,(h+1)//2,text='⚠',fill='white',font=F(18,'bold')); bc.tag_raise(i); montre(B,f'824x{h+2}+{z[0]+z[2]//2-412}+{z[1]+int(z[3]*.27)}')
        else: montre(B,None)
        froid=z and s is not None and s.get('Flags2',0)&1 and s.get('Flags2',0)>>10&1
        montre(G,f'48x46+{z[0]+z[2]-64}+{z[1]+int(z[3]*.29)}' if froid else None)
        if z and texte:
            tc.delete('all'); i=tc.create_text(380,11,text=texte[0]+texte[1],anchor='n',justify='center',fill=GR if texte[0] else BLANC,font=F(18),width=700); b=tc.bbox(i)
            h=b[3]+11; w=b[2]-b[0]+44; tc.move(i,w//2-380,0); holo(tc,w,h); tc.tag_raise(i); montre(T,f'{w}x{h+2}+{z[0]+z[2]//2-w//2}+{z[1]+int(z[3]*.185)}')
        else: montre(T,None)
    except Exception as x: print('erreur',repr(x),flush=True)
    root.after(250,tic)
t0=time.time()
def scenes():
    S='Exemple AB-C d1'; b=S+' 3 e'; t=time.time(); base=dict(Flags=0,Flags2=0,GuiFocus=0,Fuel={'FuelMain':28})
    E.sys=S; E.sta=None; E.pad=None; E.pop=0; E.scan=True; E.n=0; E.esp=None; E.vente=0; E.inconnus=0; E.navire=None; E.parti=False; E.pied=None; E.bio={b:7,S+' 2 a':4,S+' 5 c':2}; E.grav={b:.22,S+' 2 a':1.3}; E.corps={b:('d',1)}; E.genres={('d',1):['Bacterium','Cactoida','Stratum','Touradon','Osseus']}; E.faits={('d',1):{'Osseus'}}; E.cible=dict(Name='Exemple suivant',StarClass='K',RemainingJumpsInRoute=3); E.plein=32.; E.attaque=0; E.ventes=[(t,52.7)]; E.vista=True
    sol=dict(Latitude=12.0,Longitude=30.0,PlanetRadius=1800000,Heading=40,BodyName=b)
    def pied(d):
        E.n=2; E.esp='Touradon Triticum'; E.genre='Touradon'; E.pts=[(12.00+d/31416,30.0),(12.02,30.0)]; E.navire=(12.015,30.015); E.pied=t-720; E.vente=20.0
    return [(tr('Système sans population','Unpopulated system'),lambda:base|dict(Flags=16)),(tr('Saut en cours','Jumping'),lambda:base|dict(Flags=16|1<<17)),(tr('Descente sur une planète','Approaching a planet'),lambda:base|sol|dict(Altitude=400)),
     (tr('À pied, trop près','On foot, too close'),lambda:(pied(90),base|sol|dict(Flags2=1,Oxygen=1))[1]),(tr('À pied, bonne distance','On foot, far enough'),lambda:(pied(230),base|sol|dict(Flags2=1,Oxygen=.55))[1]),
     (tr('Vaisseau reparti, oxygène bas','Ship gone, oxygen low'),lambda:(pied(230),setattr(E,'navire',None),setattr(E,'parti',True),base|sol|dict(Flags2=1,Oxygen=.22))[3]),
     (tr('Interception','Interdiction'),lambda:(setattr(E,'vente',30.0),base|dict(Flags=16|1<<23))[1]),(tr('Accostage','Docking'),lambda:(setattr(E,'vente',30.0),setattr(E,'pad',12),base|dict(Fuel={'FuelMain':7}))[2]),
     (tr('En station','At a station'),lambda:(setattr(E,'vente',30.0),setattr(E,'sta','Station test'),base|dict(Flags=1))[2])]
def demo(s):
    global texte
    k=int((time.time()-t0)/7); n=len(scenes())
    if k>=n: root.destroy(); os._exit(0)
    s.clear(); nom,g=scenes()[k]; s.update(g()); texte=('',tr(f'Démonstration {k+1}/{n} : {nom}',f'Demo {k+1}/{n}: {nom}'))
def rendre():
    """Tk prend le premier plan au demarrage : on le rend a la fenetre d'avant, sinon le jeu perd le clavier."""
    h=u.GetForegroundWindow(); p=ctypes.c_ulong(); u.GetWindowThreadProcessId(ctypes.c_void_p(h),ctypes.byref(p))
    if AVANT and p.value==os.getpid(): u.SetForegroundWindow(ctypes.c_void_p(AVANT))
for d in(100,500,1500): root.after(d,rendre)
print('pret',flush=True); tic(); root.mainloop()
