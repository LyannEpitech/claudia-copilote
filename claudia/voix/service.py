# Service vocal : touche « parler », mot d'appel « Claudia », synthese Piper, alertes et distance entre prelevements.
# Ecrit les messages recus dans etat/inbox.txt et lit a voix haute les fichiers etat/out/*.txt.
import ctypes, time, sys, winsound, datetime
from ctypes import wintypes as w
import numpy as np
from claudia import config
from claudia.config import tr
sys.stdout.reconfigure(encoding='utf-8')
mm, u = ctypes.windll.winmm, ctypes.windll.user32
class FMT(ctypes.Structure):
    _pack_=1; _fields_=[('tag',w.WORD),('ch',w.WORD),('rate',w.DWORD),('bps',w.DWORD),('align',w.WORD),('bits',w.WORD),('cb',w.WORD)]
class HDR(ctypes.Structure):
    _fields_=[('data',ctypes.c_void_p),('len',w.DWORD),('rec',w.DWORD),('user',ctypes.c_void_p),('flags',w.DWORD),('loops',w.DWORD),('next',ctypes.c_void_p),('res',ctypes.c_void_p)]
class CAPS(ctypes.Structure):
    _fields_=[('mid',w.WORD),('pid',w.WORD),('ver',w.DWORD),('name',w.WCHAR*32),('formats',w.DWORD),('ch',w.WORD),('r',w.WORD)]
H=ctypes.c_void_p
mm.waveInOpen.argtypes=[ctypes.POINTER(H),w.UINT,ctypes.POINTER(FMT),ctypes.c_void_p,ctypes.c_void_p,w.DWORD]
mm.waveInGetDevCapsW.argtypes=[ctypes.c_size_t,ctypes.POINTER(CAPS),w.UINT]
for n in ('waveInPrepareHeader','waveInAddBuffer','waveInUnprepareHeader'): getattr(mm,n).argtypes=[H,ctypes.POINTER(HDR),w.UINT]
for n in ('waveInStart','waveInReset','waveInClose'): getattr(mm,n).argtypes=[H]
down=lambda: bool(u.GetAsyncKeyState(config.TOUCHE)&0x8000)
def log(m):
    with open(config.etat('ptt.log'),'a',encoding='utf8') as f: f.write(f'{datetime.datetime.now():%H:%M:%S} {m}\n')
def dev():
    for i in range(mm.waveInGetNumDevs()):
        c=CAPS(); mm.waveInGetDevCapsW(i,ctypes.byref(c),ctypes.sizeof(c))
        if config.MICRO and config.MICRO.lower() in c.name.lower(): return i
    return 0xFFFFFFFF
def rec(go):
    h=H(); r=mm.waveInOpen(ctypes.byref(h),dev(),ctypes.byref(FMT(1,1,16000,32000,2,16,0)),None,None,0)
    if r: log(f'erreur micro {r}'); return np.zeros(0,np.float32)
    b=ctypes.create_string_buffer(32000*60); d=HDR(data=ctypes.addressof(b),len=len(b)); z=ctypes.sizeof(d)
    mm.waveInPrepareHeader(h,ctypes.byref(d),z); mm.waveInAddBuffer(h,ctypes.byref(d),z); mm.waveInStart(h)
    winsound.Beep(880,80); t=time.time()
    while go() and time.time()-t<59: time.sleep(.02)
    time.sleep(.15); mm.waveInReset(h); winsound.Beep(1200,50); a=np.frombuffer(b.raw[:d.rec],np.int16).astype(np.float32)/32768
    mm.waveInUnprepareHeader(h,ctypes.byref(d),z); mm.waveInClose(h); return a
from claudia.voix.stt import transcrire
import threading as _th; VT=_th.Lock()
def text(a):
    a=a[4800:]; p=float(np.abs(a).max()) if a.size else 0
    if a.size<6400 or p<.004: log(f'trop court ou silence, pic {p:.4f}'); return ''
    t=time.time()
    with VT: r,refait=transcrire(a*min(20,.8/p))
    log(f'{a.size/16000:.1f} s, pic {p:.3f}, calcul {time.time()-t:.1f} s{" (refait)" if refait else ""} : {r}'); return r

import json,glob,os,threading,base64,subprocess,ctypes
from math import radians,cos,hypot
import queue,wave,re,importlib
Q=queue.Queue(); gen=0; prio_en_cours=False
def say(x,prio=False): log('dit: '+x); Q.put((gen,x,prio))
def mci(c):  # lecture par MCI (winmm) : on sait vraiment quand le son se termine
    b=ctypes.create_unicode_buffer(128); ctypes.windll.winmm.mciSendStringW(c,b,128,None); return b.value
def hush():
    global gen
    gen+=1; mci('stop claudia')
def speaker():
    from piper_tts import PiperVoice,SynthesisConfig
    v=PiperVoice.load(str(config.VOIX)); cfg=SynthesisConfig(length_scale=.9); k=0
    b''.join(c.audio_int16_bytes for c in v.synthesize(tr('Prêt.','Ready.'),cfg))
    log('piper pret'); ready.set()
    while True:
        global prio_en_cours
        g,x,pr=Q.get()
        if g!=gen: continue
        try:
            t=time.time(); pcm=b''.join(c.audio_int16_bytes for c in v.synthesize(x,cfg)); k^=1; fn=os.path.join(os.environ.get('TEMP','.'),f'claudia_voix{k}.wav')  # chemin court : MCI refuse les chemins trop longs
            with wave.open(fn,'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(v.config.sample_rate); f.writeframes(pcm)
            log(f'voix calculee en {time.time()-t:.2f} s')
            if g!=gen: continue
            prio_en_cours=pr; mci('close claudia'); mci(f'open "{fn}" type waveaudio alias claudia'); mci('play claudia')
            # attend la vraie fin du son (et pas une duree estimee) : une annonce ne peut plus couper une phrase
            while g==gen and mci('status claudia mode')=='playing': time.sleep(.03)
            mci('close claudia'); prio_en_cours=False; time.sleep(.2)
        except Exception as e: log(f'erreur voix {e!r}'); winsound.Beep(300,150)
ready=threading.Event()
def status():
    try: return json.load(open(config.jeu('Status.json'),encoding='utf8'))
    except Exception: return {}
from claudia.journal.especes import COL
pts=[]; need=0; told=True
def event(e):
    global pts,need,told
    n=e.get('event')
    if n=='DockingGranted': say(tr(f"Appontage accordé, plateforme {e['LandingPad']}.",f"Docking granted, pad {e['LandingPad']}."))
    elif n=='DockingDenied': say(tr('Appontage refusé.','Docking denied.'))
    elif n=='EscapeInterdiction': say(tr('Interception évitée.','Interdiction evaded.'))
    elif n=='SellOrganicData': gain=round(sum(b['Value']+b['Bonus'] for b in e['BioData'])/1e6,1); say(tr(f'Vendu pour {gain} millions.'.replace('.',' virgule ',1),f'Sold for {gain} million.'))
    elif n=='ScanOrganic':
        s=status(); p=(s.get('Latitude'),s.get('Longitude'),s.get('PlanetRadius')); k=e['ScanType']
        if k=='Analyse': pts=[]; told=True; say(tr(f"{e['Species_Localised']} terminé. Trois sur trois.",f"{e['Species_Localised']} complete. Three out of three."))
        else:
            if k=='Log': pts=[]
            pts.append(p); need=COL.get(e.get('Genus_Localised'),0); told=not need or len(pts)>=3
            if len(pts)<3: say(tr(f"Échantillon {len(pts)} sur trois. Éloigne-toi de {need} mètres.",f'Sample {len(pts)} of three. Move {need} meters away.'))
def watch():
    global told
    f=None; path=None; old=0
    while True:
        try:
            new=config.dernier_journal()
            if new!=path:
                first=path is None; path=new; f=open(path,encoding='utf8')
                if first: f.seek(0,2)
            while True:
                pos=f.tell(); l=f.readline()
                if not l: break
                if not l.endswith('\n'): f.seek(pos); break
                event(json.loads(l))
            s=status(); fl=s.get('Flags',0); f2=s.get('Flags2',0)
            cur=((fl>>23)&1)|((fl>>19)&1)<<1|((f2>>6)&1)<<2|((f2>>7)&1)<<3
            for b,m in ((1,tr('Alerte, interception !','Warning, interdiction!')),(2,tr('Carburant bas.','Fuel low.')),(4,tr('Oxygène bas.','Oxygen low.')),(8,tr('Santé basse.','Health low.'))):
                if s and cur&b and not old&b: say(m)
            if s: old=cur
            if 0<len(pts)<3 and s.get('Latitude') is not None and all(q[0] is not None for q in pts):
                d=min(hypot(radians(s['Latitude']-q[0]),radians(s['Longitude']-q[1])*cos(radians(q[0])))*q[2] for q in pts)
                if not told and d>=need+10: told=True; say(tr('Distance suffisante, tu peux prélever.','Far enough, you can sample.'))
                elif told and d<need-20: told=False; say(tr('Trop près, ne prélève pas encore.',"Too close, don't sample yet."))
        except Exception as x: log(f'erreur suivi {x!r}')
        time.sleep(.4)
def outbox():
    while True:
        for p in sorted(glob.glob(config.etat('out/*.txt'))):
            try:
                x=open(p,encoding='utf8').read().strip(); os.remove(p)
                if not x: continue
                if os.path.basename(p).startswith('p'):  # reponse de Claude : passe avant les annonces, qui sont abandonnees
                    if not prio_en_cours: hush()
                    say(x,True)
                else: say(x)
            except OSError: pass
        time.sleep(.1)
from claudia.ordres import ordres
from claudia.voix import eveil,stt
EVEIL,ORDRES=config.etat('eveil_on'),config.etat('ordres_on')  # interrupteurs : actifs seulement si le fichier existe
# arrets reconnus dans les deux langues, quel que soit le reglage
SILENCE=re.compile(r"(arr[êe]te|coupe|stoppe)\w*.{0,12}([ée]cout|micro)|(stop|quit) listening|(turn|switch) off (the |your )?mic|(turn|switch) (the |your )?mic\w* off|mute (the |your )?mic",re.I)
SANS_ORDRES=re.compile(r"(coupe|arr[êe]te|d[ée]sactive)\w* (les |tes )?(ordres|commandes|touches)|(stop|disable|turn off|switch off|cut) (the |your |all )?(voice )?(orders|commands|keys)|(turn|switch) (the |your )?(voice )?(orders|commands|keys) off",re.I)
def ecrit(r):
    with open(config.etat('inbox.txt'),'a',encoding='utf8') as f: f.write('VOIX: '+r+'\n')
def stt1(a):
    with VT:
        h=stt.HINT; stt.HINT=ordres.AMORCE+h
        try: return transcrire(a)[0]
        finally: stt.HINT=h
def traite(FQ):
    E=eveil.Eveil(stt1); fait=-1
    while True:
        genre,no,a=FQ.get()
        if no==fait: continue
        try:
            if genre=='essai':  # ordre court : tente des 0,35 s de silence, sans attendre la fin de phrase
                if not FQ.empty() or not os.path.exists(EVEIL): continue
                x=stt1(a*min(20,.8/max(float(np.abs(a).max()),1e-4))); q=eveil.reveil(x)
                if q is None and time.time()<E.attend: q=x
                if q and ordonne(q): fait=no; E.attend=0; log(f'ordre rapide : {q}')
                continue
            r=E.phrase(a)
            if not r: log(f'phrase sans appel, {a.size/16000:.1f} s, pic {np.abs(a).max():.3f}')  # jamais le texte
            if not r or not os.path.exists(EVEIL): continue
            hush(); log(f'eveil {r[0]} : {r[1]}')
            if r[0]=='appel': winsound.Beep(1200,90); continue
            winsound.Beep(1600,60)
            if SILENCE.search(r[1]): os.remove(EVEIL); say(tr("J'arrête d'écouter. La touche pour parler marche toujours.",'I stopped listening. The talk key still works.')); continue
            if SANS_ORDRES.search(r[1]):
                os.path.exists(ORDRES) and os.remove(ORDRES); say(tr("Ordres coupés. Je n'envoie plus aucune touche.",'Orders off. I no longer send any key.')); continue
            if ordonne(r[1]): continue
            ecrit(r[1])
        except Exception as x: log(f'erreur eveil {x!r}')
def ordonne(x):
    "Vrai si la phrase etait un ordre, deja traite."
    if not os.path.exists(ORDRES): return False
    try:
        if os.path.getmtime(ordres.__file__)>ordres.__dict__.setdefault('vu',time.time()): importlib.reload(ordres); ordres.vu=time.time()
        d=ordres.ordre(x)
    except Exception as e: log(f'erreur ordre {e!r}'); d=tr("Je n'ai pas pu envoyer la touche.",'I could not send the key.')
    if d: say(d)
    return bool(d)
NO=[0]
def veille():
    "Micro ouvert seulement si le fichier eveil_on existe ; rien n'est enregistre sur disque."
    FQ=queue.Queue(3); threading.Thread(target=traite,args=(FQ,),daemon=True).start(); z=ctypes.sizeof(HDR)
    while True:
        if not os.path.exists(EVEIL): time.sleep(.5); continue
        h=H(); r=mm.waveInOpen(ctypes.byref(h),dev(),ctypes.byref(FMT(1,1,16000,32000,2,16,0)),None,None,0)
        if r: log(f'erreur micro veille {r}'); time.sleep(10); continue
        B=[]
        for _ in range(12):
            b=ctypes.create_string_buffer(eveil.N*2); d=HDR(data=ctypes.addressof(b),len=len(b)); B.append((b,d))
            mm.waveInPrepareHeader(h,ctypes.byref(d),z); mm.waveInAddBuffer(h,ctypes.byref(d),z)
        mm.waveInStart(h); D=eveil.Decoupe(); i=0; no=0; vu=time.time(); log('veille active')
        while os.path.exists(EVEIL) and time.time()-vu<5:
            b,d=B[i]
            if not d.flags&1: time.sleep(.02); continue
            x=np.frombuffer(b.raw[:d.rec],np.int16).astype(np.float32)/32768; d.flags&=~1; mm.waveInAddBuffer(h,ctypes.byref(d),z); i=(i+1)%12; vu=time.time()
            if down() or x.size<eveil.N: D.raz(); continue
            f=D.ajoute(x); envoi=None
            if f is not None: envoi=('fin',NO[0],f); NO[0]+=1
            elif D.p and D.muet==7 and D.voix>=6 and len(D.p)<=80: envoi=('essai',NO[0],np.concatenate(D.p))
            if envoi:
                try: FQ.put_nowait(envoi)
                except queue.Full: pass
        mm.waveInReset(h)
        for b,d in B: mm.waveInUnprepareHeader(h,ctypes.byref(d),z)
        mm.waveInClose(h); log('veille arretee'); time.sleep(.5)
def main():
    if not config.VOIX.exists(): raise SystemExit(tr(f'Voix Piper introuvable : {config.VOIX} (voir README, installation)',f'Piper voice not found: {config.VOIX} (see README, installation)'))
    os.makedirs(config.etat('out'),exist_ok=True)
    threading.Thread(target=speaker,daemon=True).start()
    if not ready.wait(60): log('piper indisponible')
    for f in (watch,outbox,veille): threading.Thread(target=f,daemon=True).start()
    print('pret',flush=True)
    while True:
        while not down(): time.sleep(.02)
        hush(); r=text(rec(down))
        if not r: winsound.Beep(220,250); continue
        winsound.Beep(1600,60)
        if not ordonne(eveil.reveil(r) or r): ecrit(r)
if __name__=='__main__': main()
