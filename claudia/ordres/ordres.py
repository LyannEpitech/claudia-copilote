# Ordres vocaux simples : un ordre = une touche du jeu. Raccourcis lus en direct, jamais modifies.
# Rien n'est envoye si le jeu n'est pas devant, si un menu est ouvert, ou si l'etat est deja le bon.
import ctypes,json,re,time,unicodedata,xml.etree.ElementTree as X
from ctypes import wintypes as w
from claudia import config
u=ctypes.WinDLL('user32'); ESSAI=None
u.GetForegroundWindow.restype=w.HWND; u.GetWindowTextW.argtypes=[w.HWND,w.LPWSTR,ctypes.c_int]
u.GetWindowThreadProcessId.argtypes=[w.HWND,ctypes.c_void_p]; u.GetKeyboardLayout.restype=ctypes.c_void_p; u.GetKeyboardLayout.argtypes=[w.DWORD]
u.VkKeyScanExW.argtypes=[w.WCHAR,ctypes.c_void_p]; u.VkKeyScanExW.restype=ctypes.c_short; u.MapVirtualKeyExW.argtypes=[w.UINT,w.UINT,ctypes.c_void_p]
class KI(ctypes.Structure): _fields_=[('vk',w.WORD),('sc',w.WORD),('fl',w.DWORD),('t',w.DWORD),('x',ctypes.c_size_t)]
class MI(ctypes.Structure): _fields_=[('dx',w.LONG),('dy',w.LONG),('d',w.DWORD),('fl',w.DWORD),('t',w.DWORD),('x',ctypes.c_size_t)]
class U(ctypes.Union): _fields_=[('k',KI),('m',MI)]
class IN(ctypes.Structure): _fields_=[('type',w.DWORD),('u',U)]
def envoi(i):
    if u.SendInput(1,ctypes.byref(i),ctypes.sizeof(IN))!=1: raise OSError('envoi refuse')
FIXE={'UpArrow':(0x48,1),'LeftArrow':(0x4B,1),'RightArrow':(0x4D,1),'DownArrow':(0x50,1),'Home':(0x47,1),'Delete':(0x53,1),'Tab':(0x0F,0),'Space':(0x39,0),'Backspace':(0x0E,0),**{f'F{i}':(0x3A+i,0) for i in range(1,11)},'F11':(0x57,0),'F12':(0x58,0)}
CAR={'LessThan':'<','Comma':',','Equals':'='}
def devant():
    h=u.GetForegroundWindow(); b=ctypes.create_unicode_buffer(200); u.GetWindowTextW(h,b,200)
    return h if 'Elite' in b.value and 'Dangerous' in b.value else None
def raccourci(nom):
    r=X.parse(config.fichier_raccourcis()).getroot().find(nom)
    for c in (r if r is not None else []):
        if c.get('Device') in ('Keyboard','Mouse') and not len(c): return c.get('Device'),c.get('Key')
def touche(nom,fois=1):
    r=raccourci(nom)
    if not r: return False
    h=devant()
    if not h and ESSAI is None: raise OSError('jeu pas devant')
    k=r[1].split('_',1)[1]
    if r[0]=='Mouse':
        if k not in '45': return False
        mk=lambda on: IN(0,U(m=MI(0,0,int(k)-3,0x80 if on else 0x100,0,0)))
    else:
        if k in FIXE: sc,ext=FIXE[k]
        else:
            c=CAR.get(k,k.lower())
            if len(c)!=1: return False
            L=u.GetKeyboardLayout(u.GetWindowThreadProcessId(h,None) if h else 0); v=u.VkKeyScanExW(c,L)
            if v==-1: return False
            sc,ext=u.MapVirtualKeyExW(v&255,0,L),0
        mk=lambda on: IN(1,U(k=KI(0,sc,8|ext|(0 if on else 2),0,0)))
        r=(*r,hex(sc))
    if ESSAI is not None: ESSAI.append((nom,r,fois)); return True
    for _ in range(fois): 
        envoi(mk(1))
        try: time.sleep(.08)
        finally: envoi(mk(0))
        time.sleep(.07)
    return True
def etat():
    for _ in range(5):
        try: return json.load(open(config.jeu('Status.json'),encoding='utf8'))
        except Exception: time.sleep(.05)
    return {}
QUAI,POSE,TRAIN,SUPER,ARMES,PHARES,MASSE,SAUT,NAVIRE=1,2,4,16,64,256,1<<16,1<<30,1<<24
# (motif, raccourci, bit d'etat, valeur voulue, interdit si, phrase de reussite, deja fait)
BASC=[
 (r'(?:sor[st]?\w*|deploie|descen\w+|baisse) (?:le |les |mon |ton )?(?:train|trains)','LandingGearToggle',TRAIN,1,QUAI|POSE|SUPER,'Train sorti.','Le train est déjà sorti.'),
 (r'(?:rentr\w+|ranger?|remont\w+|lever?|retract\w+) (?:le |les |mon |ton )?(?:train|trains)','LandingGearToggle',TRAIN,0,QUAI|POSE|SUPER,'Train rentré.','Le train est déjà rentré.'),
 (r'(?:allum\w+|mets?) (?:les |tes |mes |la |des )?(?:phares?|lumieres?)','ShipSpotLightToggle',PHARES,1,0,'Phares allumés.','Les phares sont déjà allumés.'),
 (r'(?:eteins?|eteindre|coupe\w*) (?:les |tes |mes |la )?(?:phares?|lumieres?)','ShipSpotLightToggle',PHARES,0,0,'Phares éteints.','Les phares sont déjà éteints.'),
 (r'(?:sor[st]?\w*|deploie) (?:les |mes |tes )?(?:armes?|points? d.emports?)','DeployHardpointToggle',ARMES,1,QUAI|POSE|SUPER,'Armes sorties.','Les armes sont déjà sorties.'),
 (r'(?:rentr\w+|ranger?|retract\w+) (?:les |mes |tes )?(?:armes?|points? d.emports?)','DeployHardpointToggle',ARMES,0,QUAI|POSE|SUPER,'Armes rentrées.','Les armes sont déjà rentrées.'),
 (r'(?:passe|lance|entre|va|active|mets)\w* (?:en |la |toi en )*super ?(?:navigation|croisiere)','Supercruise',SUPER,1,QUAI|POSE|MASSE|TRAIN|ARMES,None,'Tu es déjà en super-navigation.'),
 (r'(?:sor[st]?\w*|quitte\w*|arrete) (?:de |la |de la )*super ?(?:navigation|croisiere)','Supercruise',SUPER,0,0,None,"Tu n'es pas en super-navigation."),
]
ENERGIE=[(r'moteurs?','IncreaseEnginesPower','Énergie aux moteurs.'),(r'boucliers?|systemes?|defenses?','IncreaseSystemsPower','Énergie aux boucliers.'),(r'armes?|armement','IncreaseWeaponsPower','Énergie aux armes.')]
def plat(t):
    t=re.sub(r'\b0\b',' zero ',t)
    for x,y in (('%',' pour cent '),('100',' cent '),('75',' soixante quinze '),('50',' cinquante ')): t=t.replace(x,y)
    return re.sub(' +',' ',_plat(t))
def _plat(t): return re.sub(r'[^a-z ]+',' ',unicodedata.normalize('NFD',t.lower().replace("'",' ').replace('’',' ')).encode('ascii','ignore').decode()).strip()
QUESTION=re.compile(r'\b(est ce|comment|pourquoi|combien|quand|quel\w*|ou est|peut on|tu penses|faut il|je dois|c est quoi|si je|ne|pas)\b')
POLI=re.compile(r'^(?:tu peux |peux tu |est ce que tu peux |vas y |allez |ok |s il te plait )+|(?: s il te plait| stp| merci)+$')
AMORCE='Claudia, saut suivant. Claudia, prochain saut. Claudia, sors le train. Claudia, rentre le train. Claudia, allume les phares. Claudia, éteins les phares. Claudia, tout aux moteurs. Claudia, tout aux boucliers. Claudia, lance un dissipateur. Claudia, propulseurs à 75%. '  # exemples donnes a Whisper : il ecrit alors les ordres correctement
TYPES=['sors le train','rentre le train','allume les phares','eteins les phares','sors les armes','rentre les armes','tout aux moteurs','tout aux boucliers','tout aux armes','equilibre l energie','lance un dissipateur','dissipateur','saut suivant','prochain saut','lance le saut','passe en super navigation','sors de super navigation','coupe les gaz','groupe suivant','ouvre la carte de la galaxie','ouvre la carte du systeme','ferme la carte de la galaxie','ferme la carte du systeme','vitesse a cent pour cent','vitesse a soixante quinze pour cent','vitesse a cinquante pour cent','vitesse a zero']
def recolle(p):
    "Rattrape une transcription un peu fausse ou collee (sautsuivant) ; l'ecart avec le 2e choix evite les contresens."
    from difflib import SequenceMatcher as S
    from claudia.voix.eveil import son
    k=son(p); L=sorted(((S(None,k,son(x)).ratio(),x) for x in TYPES),reverse=True)
    return L[0][1] if L[0][0]>=.84 and L[0][0]-L[1][0]>=.06 else p
def ordre(t):
    "Phrase a dire si c'etait un ordre (execute ou refuse), sinon None : la phrase part alors a Claudia."
    p=re.sub(r' +',' ',plat(t)); p=POLI.sub('',p).strip().replace('d emport','d.emport')
    p=re.sub(r'^proch[ea]i?n ?(?:s+[ou]\w*|c?eau)$','prochain saut',p)
    if not p or len(p.split())>8 or QUESTION.search(p): return None
    r=_ordre(p)
    if r is None and (q:=recolle(p))!=p: r=_ordre(q.replace('d emport','d.emport'))
    return r
def _ordre(p):
    act=None
    for b in BASC:
        if re.fullmatch(b[0]+r'(?: d atterrissage| du vaisseau| maintenant| tout de suite)*',p): act=b; break
    en=None
    if not act:
        if re.fullmatch(r'(?:equilibre|repartis?|remets?|reinitialise)\w*(?: (?:l |les |la |en )*(?:energie|puissance|pips|equilibre))?',p): en=('ResetPowerDistribution',None,'Énergie équilibrée.')
        for m,n,d in ENERGIE:
            if re.fullmatch(r'(?:(?:mets?|met|envoie|donne) )?(?:tout(?:e)? )?(?:(?:l |la )?(?:energie|puissance) )?(?:aux|dans les|sur les|au|vers les) (?:'+m+')',p): en=('ResetPowerDistribution',n,d)
    simple=None
    if re.fullmatch(r'(?:(?:lance|lache|envoie|ejecte|active|largue)\w* )?(?:un |le |les )?dissipateurs?(?: thermiques?)?',p): simple=('DeployHeatSink',QUAI|POSE,'Dissipateur lancé.')
    elif re.fullmatch(r'(?:on |vas y )?(?:sautes?|saut|lance (?:le |un )?saut|engage le saut|fais (?:le |un )?saut|saut hyperespace|hyperespace|(?:saut|saute|sot|so|se|ce) suivant|(?:le )?prochain saut|saute au (?:systeme )?suivant)(?: maintenant)?',p): simple=('HyperSuperCombination',QUAI|POSE|MASSE|TRAIN|ARMES,'Saut engagé.')
    elif re.fullmatch(r'(?:coupe|arrete|stoppe)\w* (?:les |le )?(?:gaz|moteurs?|vaisseau)|vitesse (?:a )?zero',p): simple=('SetSpeedZero',QUAI|POSE,'Gaz coupés.')
    elif (c:=re.fullmatch(r'(?:(?:mets?|passe|regle|pousse|va|vas|mettre)\w* )?(?:toi )?(?:(?:les |la |le |en )?(?:propulseurs?|propulsions?|pulseurs?|moteurs?|vitesse|gaz|poussee|puissance) )?(?:a |au |aux )?(cent|soixante quinze|cinquante|fond|maximum|max|moitie|trois quarts|zero|l arret)(?: pour cent)?(?: de (?:la )?(?:vitesse|puissance|poussee))?',p)) and len(p)>4:
        n={'soixante quinze':75,'trois quarts':75,'cinquante':50,'moitie':50,'zero':0,'l arret':0}.get(c[1],100)
        simple=('SetSpeedZero' if n==0 else f'SetSpeed{n}',QUAI|POSE,f'Vitesse à {n} pour cent.' if n else "Vaisseau à l'arrêt.")
    elif re.fullmatch(r'(?:mets? )?(?:plein gaz|les gaz|arrete toi|stop|arret total|arrete le vaisseau)',p): simple=(('SetSpeed100',QUAI|POSE,'Plein gaz.') if 'gaz' in p else ('SetSpeedZero',QUAI|POSE,"Vaisseau à l'arrêt."))
    elif re.fullmatch(r'(?:change de groupe|groupe)(?: (?:d armes? |d.armes? |de tir )?(?:suivant)?)?',p): simple=('CycleFireGroupNext',QUAI,'Groupe suivant.')
    elif (c:=re.fullmatch(r'(?:ouvr\w*|affiche|montre|va sur|ferm\w*|quitte|sors de)? ?(?:moi )?(?:la |le )?(?:(?:carte|map) ?)(?:de |du |de la |la )?(galaxie|galactique|galaxy|systeme)',p)): simple=('GalaxyMapOpen' if c[1][0]=='g' else 'SystemMapOpen',0,'Carte ouverte.')
    elif re.fullmatch(r'(?:cible|vise|selectionne) (?:le |la )?(?:systeme |etape )?(?:suivant|prochaine?|suivante)(?: systeme| etape)?',p): simple=('TargetNextRouteSystem',QUAI,'Système suivant ciblé.')
    if not(act or en or simple): return None
    s=etat(); f=s.get('Flags',0)
    if ESSAI is None and not devant(): return "Le jeu n'est pas au premier plan."
    if not f&NAVIRE: return "Cet ordre ne marche que dans le vaisseau."
    if f&SAUT: return 'Pas pendant un saut.'
    g=s.get('GuiFocus',0)
    if simple and simple[0] in ('GalaxyMapOpen','SystemMapOpen'):
        moi=6 if simple[0]=='GalaxyMapOpen' else 7; ferme=bool(re.match('ferm|quitt|sor',p))
        if ferme and g!=moi: return "Cette carte n'est pas ouverte."
        if not ferme and g==moi: return 'La carte est déjà ouverte.'
        if g not in (0,6,7): return "Ferme d'abord le menu ouvert."
        if not touche(simple[0]): return "Tu n'as pas de touche pour ça. Ajoute-la dans les options du jeu, et ça marchera."
        return 'Carte fermée.' if ferme else 'Carte ouverte.'
    if s.get('GuiFocus'): return "Ferme d'abord le menu ouvert."
    non="Tu n'as pas de touche pour ça. Ajoute-la dans les options du jeu, et ça marchera."
    if en: 
        if not touche(en[0]): return non
        return en[2] if not en[1] or touche(en[1],3) else non
    def gene(x):
        g=f&x
        if f&SUPER: g&=~(ARMES|TRAIN)  # en super-navigation le jeu signale parfois des armes 'sorties' : sans effet sur le saut
        for b,m in ((QUAI|POSE,'Impossible, tu es posé.'),(MASSE,"Trop près d'un astre ou d'une station."),(TRAIN,"Rentre d'abord le train."),(ARMES,"Rentre d'abord les armes."),(SUPER,'Impossible en super-navigation.')):
            if g&b: return m
    if simple: return gene(simple[1]) or (simple[2] if touche(simple[0]) else non)
    _,n,bit,veut,interdit,fait,deja=act
    if bool(f&bit)==bool(veut): return deja
    r=gene(interdit)
    if r: return r
    if not touche(n): return non
    if not fait: return "C'est parti." if veut else 'Sortie demandée.'
    if ESSAI is not None: return fait
    for _ in range(25):
        time.sleep(.1)
        if bool(etat().get('Flags',0)&bit)==bool(veut): return fait
    return "Touche envoyée, mais je ne vois pas le changement."
