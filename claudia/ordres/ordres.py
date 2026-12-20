# Ordres vocaux simples : un ordre = une touche du jeu. Raccourcis lus en direct, jamais modifies.
# Rien n'est envoye si le jeu n'est pas devant, si un menu est ouvert, ou si l'etat est deja le bon.
import ctypes,json,re,time,unicodedata,xml.etree.ElementTree as X
from ctypes import wintypes as w
from claudia import config
from claudia.config import tr
from claudia.ordres import anglais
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
def touche(nom):
    "Un seul appui : un ordre ne doit jamais declencher plus d'une action dans le jeu (regles de Frontier, voir README)."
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
    if ESSAI is not None: ESSAI.append((nom,r)); return True
    envoi(mk(1))
    try: time.sleep(.08)
    finally: envoi(mk(0))
    return True
def etat():
    for _ in range(5):
        try: return json.load(open(config.jeu('Status.json'),encoding='utf8'))
        except Exception: time.sleep(.05)
    return {}
QUAI,POSE,TRAIN,SUPER,ARMES,PHARES,MASSE,SAUT,NAVIRE,NUIT=1,2,4,16,64,256,1<<16,1<<30,1<<24,1<<28
# (motif, raccourci, bit d'etat, valeur voulue, interdit si, phrase de reussite, deja fait)
BASC=[
 (r'(?:sor[st]?\w*|deploie|descen\w+|baisse) (?:le |les |mon |ton )?(?:train|trains)','LandingGearToggle',TRAIN,1,QUAI|POSE|SUPER,tr('Train sorti.','Gear down.'),tr('Le train est déjà sorti.','The gear is already down.')),
 (r'(?:rentr\w+|ranger?|remont\w+|lever?|retract\w+) (?:le |les |mon |ton )?(?:train|trains)','LandingGearToggle',TRAIN,0,QUAI|POSE|SUPER,tr('Train rentré.','Gear up.'),tr('Le train est déjà rentré.','The gear is already up.')),
 (r'(?:allum\w+|mets?) (?:les |tes |mes |la |des )?(?:phares?|lumieres?)','ShipSpotLightToggle',PHARES,1,0,tr('Phares allumés.','Lights on.'),tr('Les phares sont déjà allumés.','The lights are already on.')),
 (r'(?:eteins?|eteindre|coupe\w*) (?:les |tes |mes |la )?(?:phares?|lumieres?)','ShipSpotLightToggle',PHARES,0,0,tr('Phares éteints.','Lights off.'),tr('Les phares sont déjà éteints.','The lights are already off.')),
 (r'(?:(?:active|allume|mets?|met|lance|passe en) )?(?:la |ma |ta )?(?:vision|vue) (?:nocturne|de nuit|option|auction)','NightVisionToggle',NUIT,1,0,tr('Vision nocturne activée.','Night vision on.'),tr('La vision nocturne est déjà active.','Night vision is already on.')),
 (r'(?:desactive|coupe|eteins?|arrete|enleve|retire) (?:la |ma |ta )?(?:vision|vue) (?:nocturne|de nuit|option|auction)','NightVisionToggle',NUIT,0,0,tr('Vision nocturne coupée.','Night vision off.'),tr('La vision nocturne est déjà coupée.','Night vision is already off.')),
 (r'(?:sor[st]?\w*|deploie) (?:les |mes |tes )?(?:armes?|points? d.emports?)','DeployHardpointToggle',ARMES,1,QUAI|POSE|SUPER,tr('Armes sorties.','Weapons deployed.'),tr('Les armes sont déjà sorties.','The weapons are already deployed.')),
 (r'(?:rentr\w+|ranger?|retract\w+) (?:les |mes |tes )?(?:armes?|points? d.emports?)','DeployHardpointToggle',ARMES,0,QUAI|POSE|SUPER,tr('Armes rentrées.','Weapons retracted.'),tr('Les armes sont déjà rentrées.','The weapons are already retracted.')),
 (r'(?:passe|lance|entre|va|active|mets)\w* (?:en |la |toi en )*super ?(?:navigation|croisiere)','Supercruise',SUPER,1,QUAI|POSE|MASSE|TRAIN|ARMES,None,tr('Tu es déjà en super-navigation.','You are already in supercruise.')),
 (r'(?:sor[st]?\w*|quitte\w*|arrete) (?:de |la |de la )*super ?(?:navigation|croisiere)','Supercruise',SUPER,0,0,None,tr("Tu n'es pas en super-navigation.",'You are not in supercruise.')),
]
ENERGIE=[(r'moteurs?','IncreaseEnginesPower',tr('Un cran aux moteurs.','One pip to engines.')),(r'boucliers?|systemes?|defenses?','IncreaseSystemsPower',tr('Un cran aux boucliers.','One pip to shields.')),(r'armes?|armement','IncreaseWeaponsPower',tr('Un cran aux armes.','One pip to weapons.'))]
def plat(t):
    t=re.sub(r'\b0\b',' zero ',t)
    for x,y in (('%',' pour cent '),('100',' cent '),('75',' soixante quinze '),('50',' cinquante ')): t=t.replace(x,y)
    return re.sub(' +',' ',_plat(t))
def _plat(t): return re.sub(r'[^a-z ]+',' ',unicodedata.normalize('NFD',t.lower().replace("'",' ').replace('’',' ')).encode('ascii','ignore').decode()).strip()
QUESTION=re.compile(r'\b(est ce|comment|pourquoi|combien|quand|quel\w*|ou est|peut on|tu penses|faut il|je dois|c est quoi|si je|ne|pas)\b')
POLI=re.compile(r'^(?:tu peux |peux tu |est ce que tu peux |vas y |allez |ok |s il te plait )+|(?: s il te plait| stp| merci)+$')
AMORCE=anglais.AMORCE if config.LANGUE=='en' else 'Claudia, saut suivant. Claudia, prochain saut. Claudia, sors le train. Claudia, rentre le train. Claudia, allume les phares. Claudia, éteins les phares. Claudia, active la vision nocturne. Claudia, cible l\'ennemi suivant. Claudia, tout aux moteurs. Claudia, tout aux boucliers. Claudia, lance un dissipateur. Claudia, propulseurs à 75%. '  # exemples donnes a Whisper : il ecrit alors les ordres correctement
TYPES=['sors le train','rentre le train','allume les phares','eteins les phares','active la vision nocturne','desactive la vision nocturne','cible le vaisseau devant moi','cible l ennemi suivant','cible la plus grosse menace','sors les armes','rentre les armes','tout aux moteurs','tout aux boucliers','tout aux armes','equilibre l energie','lance un dissipateur','dissipateur','saut suivant','prochain saut','lance le saut','passe en super navigation','sors de super navigation','coupe les gaz','groupe suivant','ouvre la carte de la galaxie','ouvre la carte du systeme','ferme la carte de la galaxie','ferme la carte du systeme','vitesse a cent pour cent','vitesse a soixante quinze pour cent','vitesse a cinquante pour cent','vitesse a zero']
def recolle(p):
    "Rattrape une transcription un peu fausse ou collee (sautsuivant) ; l'ecart avec le 2e choix evite les contresens."
    from difflib import SequenceMatcher as S
    from claudia.voix.eveil import son
    k=son(p); L=sorted(((S(None,k,son(x)).ratio(),x) for x in TYPES),reverse=True)
    return L[0][1] if L[0][0]>=.84 and L[0][0]-L[1][0]>=.06 else p
def ordre(t):
    "Phrase a dire si c'etait un ordre (execute ou refuse), sinon None : la phrase part alors a Claudia."
    if config.LANGUE=='en': p=anglais.canonique(t); return _ordre(p) if p else None
    p=re.sub(r' +',' ',plat(t)); p=POLI.sub('',p).strip().replace('d emport','d.emport')
    p=re.sub(r'^proch[ea]i?n ?(?:s+[ou]\w*|c?eau)$','prochain saut',p)
    if not p or len(p.split())>8 or QUESTION.search(p): return None
    r=_ordre(p)
    if r is None and (q:=recolle(p))!=p: r=_ordre(q.replace('d emport','d.emport'))
    return r
def _ordre(p):
    act=None
    for b in BASC:
        if re.fullmatch(b[0]+r'(?: (?:d |a |de l )?(?:atterrissage|aterrissage|terrissage)| du vaisseau| maintenant| tout de suite)*',p): act=b; break
    en=None
    if not act:
        if re.fullmatch(r'(?:equilibre|repartis?|remets?|reinitialise)\w*(?: (?:l |les |la |en )*(?:energie|puissance|pips|equilibre))?',p): en=('ResetPowerDistribution',tr('Énergie équilibrée.','Power balanced.'))
        for m,n,d in ENERGIE:
            if re.fullmatch(r'(?:(?:mets?|met|envoie|donne) )?(?:tout(?:e)? )?(?:(?:l |la )?(?:energie|puissance) )?(?:aux|dans les|sur les|au|vers les) (?:'+m+')',p): en=(n,d)
    simple=None
    if re.fullmatch(r'(?:(?:lance|lache|envoie|ejecte|active|largue)\w* )?(?:un |le |les )?dissipateurs?(?: thermiques?)?',p): simple=('DeployHeatSink',QUAI|POSE,tr('Dissipateur lancé.','Heat sink launched.'))
    elif re.fullmatch(r'(?:on |vas y )?(?:sautes?|saut|lance (?:le |un )?saut|engage le saut|fais (?:le |un )?saut|saut hyperespace|hyperespace|(?:saut|saute|sot|so|se|ce) suivant|(?:le )?prochain saut|saute au (?:systeme )?suivant)(?: maintenant)?',p): simple=('HyperSuperCombination',QUAI|POSE|MASSE|TRAIN|ARMES,tr('Saut engagé.','Jump engaged.'))
    elif re.fullmatch(r'(?:coupe|arrete|stoppe)\w* (?:les |le )?(?:gaz|moteurs?|vaisseau)|vitesse (?:a )?zero',p): simple=('SetSpeedZero',QUAI|POSE,tr('Gaz coupés.','Throttle cut.'))
    elif (c:=re.fullmatch(r'(?:(?:mets?|passe|regle|pousse|va|vas|mettre)\w* )?(?:toi )?(?:(?:les |la |le |en )?(?:propulseurs?|propulsions?|pulseurs?|moteurs?|vitesse|gaz|poussee|puissance) )?(?:a |au |aux )?(cent|soixante quinze|cinquante|fond|maximum|max|moitie|trois quarts|zero|l arret)(?: pour cent)?(?: de (?:la )?(?:vitesse|puissance|poussee))?',p)) and len(p)>4:
        n={'soixante quinze':75,'trois quarts':75,'cinquante':50,'moitie':50,'zero':0,'l arret':0}.get(c[1],100)
        simple=('SetSpeedZero' if n==0 else f'SetSpeed{n}',QUAI|POSE,tr(f'Vitesse à {n} pour cent.',f'Throttle at {n} percent.') if n else tr("Vaisseau à l'arrêt.",'Ship stopped.'))
    elif re.fullmatch(r'(?:mets? )?(?:plein gaz|les gaz|arrete toi|stop|arret total|arrete le vaisseau)',p): simple=(('SetSpeed100',QUAI|POSE,tr('Plein gaz.','Full throttle.')) if 'gaz' in p else ('SetSpeedZero',QUAI|POSE,tr("Vaisseau à l'arrêt.",'Ship stopped.')))
    elif re.fullmatch(r'(?:change de groupe|groupe)(?: (?:d armes? |d.armes? |de tir )?(?:suivant)?)?',p): simple=('CycleFireGroupNext',QUAI,tr('Groupe suivant.','Next fire group.'))
    elif (c:=re.fullmatch(r'(?:ouvr\w*|affiche|montre|va sur|ferm\w*|quitte|sors de)? ?(?:moi )?(?:la |le )?(?:(?:carte|map) ?)(?:de |du |de la |la )?(galaxie|galactique|galaxy|systeme)',p)): simple=('GalaxyMapOpen' if c[1][0]=='g' else 'SystemMapOpen',0,tr('Carte ouverte.','Map opened.'))
    elif re.fullmatch(r'(?:cible|vise|selectionne) (?:le |la )?(?:systeme |etape )?(?:suivant|prochaine?|suivante)(?: systeme| etape)?',p): simple=('TargetNextRouteSystem',QUAI,tr('Système suivant ciblé.','Next system targeted.'))
    elif re.fullmatch(r'(?:cibler?|vise[rz]?|selectionner?|verrouiller?) (?:le |un |au |l )?(?:(?:vaisseau |ennemi |celui )?(?:qui est )?(?:juste )?(?:devant|en face)(?: de)?(?: moi| nous)?)',p): simple=('SelectTarget',QUAI,tr('Cible devant.','Target ahead.'))
    elif re.fullmatch(r'(?:(?:cibler?|vise[rz]?|selectionner?|verrouiller?) )?(?:l |un |le |au )?(?:(?:prochain |autre )(?:ennemi|hostile)|(?:ennemi|hostile|vaisseau ennemi) suivant)|(?:cibler?|vise[rz]?|selectionner?|verrouiller?) (?:l |un |le )(?:ennemi|hostile|vaisseau ennemi)',p): simple=('CycleNextHostileTarget',QUAI,tr('Ennemi suivant.','Next hostile.')) if raccourci('CycleNextHostileTarget') else ('CycleNextTarget',QUAI,tr('Cible suivante.','Next target.'))  # sans touche dediee : cible suivante, hostile ou non
    elif re.fullmatch(r'(?:change de cible|(?:cible )?(?:le )?(?:vaisseau suivant|prochain vaisseau))',p): simple=('CycleNextTarget',QUAI,tr('Cible suivante.','Next target.'))
    elif re.fullmatch(r'(?:(?:cibler?|vise[rz]?|selectionner?|verrouiller?) )?(?:la |le )?(?:(?:plus )?(?:gros|grosse|grand|grande) (?:menace|danger)|menace principale)|(?:cibler?|vise[rz]?|selectionner?|verrouiller?) (?:la |le |l )?(?:menace|danger|attaquant)',p): simple=('SelectHighestThreat',QUAI,tr('Menace ciblée.','Threat targeted.'))
    if not(act or en or simple): return None
    s=etat(); f=s.get('Flags',0)
    if ESSAI is None and not devant(): return tr("Le jeu n'est pas au premier plan.",'The game is not in front.')
    if not f&NAVIRE: return tr("Cet ordre ne marche que dans le vaisseau.",'That order only works in the ship.')
    if f&SAUT: return tr('Pas pendant un saut.','Not during a jump.')
    g=s.get('GuiFocus',0)
    if simple and simple[0] in ('GalaxyMapOpen','SystemMapOpen'):
        moi=6 if simple[0]=='GalaxyMapOpen' else 7; ferme=bool(re.match('ferm|quitt|sor',p))
        if ferme and g!=moi: return tr("Cette carte n'est pas ouverte.",'That map is not open.')
        if not ferme and g==moi: return tr('La carte est déjà ouverte.','The map is already open.')
        if g not in (0,6,7): return tr("Ferme d'abord le menu ouvert.",'Close the open menu first.')
        if not touche(simple[0]): return tr("Tu n'as pas de touche pour ça. Ajoute-la dans les options du jeu, et ça marchera.",'You have no key for that. Add one in the game options and it will work.')
        return tr('Carte fermée.','Map closed.') if ferme else tr('Carte ouverte.','Map opened.')
    if s.get('GuiFocus'): return tr("Ferme d'abord le menu ouvert.",'Close the open menu first.')
    non=tr("Tu n'as pas de touche pour ça. Ajoute-la dans les options du jeu, et ça marchera.",'You have no key for that. Add one in the game options and it will work.')
    if en: return en[1] if touche(en[0]) else non
    def gene(x):
        g=f&x
        if f&SUPER: g&=~(ARMES|TRAIN)  # en super-navigation le jeu signale parfois des armes 'sorties' : sans effet sur le saut
        for b,m in ((QUAI|POSE,tr('Impossible, tu es posé.','Not while landed.')),(MASSE,tr("Trop près d'un astre ou d'une station.",'Too close to a body or a station.')),(TRAIN,tr("Rentre d'abord le train.",'Raise the gear first.')),(ARMES,tr("Rentre d'abord les armes.",'Retract the weapons first.')),(SUPER,tr('Impossible en super-navigation.','Not in supercruise.'))):
            if g&b: return m
    if simple: return gene(simple[1]) or (simple[2] if touche(simple[0]) else non)
    _,n,bit,veut,interdit,fait,deja=act
    if bit==NUIT and f&QUAI: return tr('Vision nocturne basculée.','Night vision toggled.') if touche(n) else non  # a quai, le jeu ne donne pas l'etat
    if bool(f&bit)==bool(veut): return deja
    r=gene(interdit)
    if r: return r
    if not touche(n): return non
    if not fait: return tr("C'est parti.",'Here we go.') if veut else tr('Sortie demandée.','Dropping out.')
    if ESSAI is not None: return fait
    for _ in range(25):
        time.sleep(.1)
        if bool(etat().get('Flags',0)&bit)==bool(veut): return fait
    return tr("Touche envoyée, mais je ne vois pas le changement.","Key sent, but I can't see the change.")
