# Transcription locale rapide : Whisper calcule d'habitude sur 30 s de son ; ici la fenetre suit la duree reelle.
import re,numpy as np
import faster_whisper.transcribe as fwt
from faster_whisper import WhisperModel
from claudia import config
from claudia.config import tr
_pad=fwt.pad_or_trim; _f=3000
fwt.pad_or_trim=lambda x,length=3000,**k:_pad(x,_f,**k)
M=WhisperModel('Systran/faster-whisper-small',device='cpu',compute_type='int8',cpu_threads=8,local_files_only=True)
BASE=tr('Elite Dangerous : ','Elite Dangerous: ')+(config.VOCABULAIRE+', ' if config.VOCABULAIRE else '')+tr('Vista Genomics, Osseus, Touradon, Frutexa, Stratum, Cactoida, supercroisière, FSD, cap, vaisseau, saut suivant, prochain saut','Vista Genomics, Osseus, Tussock, Frutexa, Stratum, Cactoida, supercruise, FSD, heading, ship, next jump')
JEU=tr(', Kestrel Mk II, Krait, Chieftain, Crusader, Corsair, Anaconda, Python, Cobra, Viper, Eagle, Sidewinder, Mandalay, Felicity Farseer, Deciat, multicanon, laser à impulsion, processeurs chimiques, négociant, prime, balise de navigation, pips, ingénieur.',', Kestrel Mk II, Krait, Chieftain, Crusader, Corsair, Anaconda, Python, Cobra, Viper, Eagle, Sidewinder, Mandalay, Felicity Farseer, Deciat, multicannon, pulse laser, chemical processors, material trader, bounty, nav beacon, pips, engineer.')
PREFIXE=''   # mots ajoutes devant pour une transcription (ex. les ordres vocaux)
def hint():
    """Mots a reconnaitre : la base, le vocabulaire du jeu, ceux de etat/vocabulaire.txt et l'objectif en cours."""
    x=BASE+JEU
    try: x+=' '+open(config.etat('vocabulaire.txt'),encoding='utf8').read().replace('\n',', ').strip()
    except OSError: pass
    try:
        import json; o=json.load(open(config.etat('objectif.json'),encoding='utf8')); x+=f" {o['systeme']}, {o['station']}."
    except (OSError,ValueError,KeyError): pass
    return (PREFIXE+x)[:900]
FIX=[(r'\b(?:fruit ?t?exas?|frutxa|frut exa)\b','Frutexa'),(r'\b(?:osseux|oseus|oseux)\b','Osseus'),(r'\btouradon\b','Touradon'),
     (r'\bfar ?(?:sir|sire|seer|sière|cyr)\b','Farseer'),(r'\b(?:stieftain|chef ?tain|chieftaine)\b','Chieftain'),
     (r"\b(?:l'?orchestre|kestrelle|kestrel)\s*(?:l?mk ?2|mark ?(?:2|deux)|mk ?ii)\b",'Kestrel Mk II'),(r'\bstarr?\s?(?:steak|stick|sitis)\w*\b','Star Citizen'),
     (r'\bprocess(?:ur|eurs?) chimiques?\b','processeurs chimiques'),(r'\b(?:décia|dessia|déciate)\b','Deciat')]
if config.LANGUE=='en': FIX=FIX[:2]+[(r'\b(?:tussocks?|tusock|tossock)\b','Tussock')]+FIX[3:4]+FIX[5:7]
def _go(a,f):
    global _f
    _f=f; s=list(M.transcribe(a,language=config.LANGUE,beam_size=1,temperature=0,max_new_tokens=120,vad_filter=True,initial_prompt=hint(),condition_on_previous_text=False)[0])
    return ' '.join(x.text.strip() for x in s).strip(),any(x.compression_ratio>2.2 or x.avg_logprob<-1 for x in s)
def transcrire(a):
    f=max(1000,a.size//160+300); r,douteux=_go(a,min(3000,f)); refait=douteux and f<3000
    if refait: r,_=_go(a,3000)
    for p,q in FIX: r=re.sub(p,q,r,flags=re.I)
    return r,refait
