# Ecoute continue : chaque message vocal sort avec l'etat du jeu ; la capture est deja prete dans etat/ecran.jpg.
# Les messages s'accumulent dans etat/inbox.txt quand personne n'ecoute : rien n'est perdu entre deux relances.
import ctypes,os,subprocess,sys,time
from claudia import config
sys.stdout.reconfigure(encoding='utf-8')
INBOX,LU=config.etat('inbox.txt'),config.etat('lu.txt'); ECRAN=os.path.join(os.path.dirname(os.path.abspath(__file__)),'ecran.ps1'); u=ctypes.windll.user32
def jeu():
    b=ctypes.create_unicode_buffer(200); u.GetWindowTextW(ctypes.c_void_p(u.GetForegroundWindow()),b,200); return 'Elite' in b.value and 'Dangerous' in b.value
def lance(*a): return subprocess.Popen(a,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,cwd=str(config.RACINE),creationflags=0x08000000)
def lit(p):
    try: return p.communicate(timeout=5)[0].decode('utf-8','replace').strip()
    except subprocess.TimeoutExpired: p.kill(); return ''
def releve():
    """Sort les messages en attente avec l'etat du jeu et une capture. Renvoie Vrai si quelque chose est sorti."""
    if not(os.path.exists(INBOX) and os.path.getsize(INBOX)): return False
    try: os.replace(INBOX,LU)
    except OSError: return False
    L=open(LU,encoding='utf8').read().strip().splitlines()
    e=lance(sys.executable,'-m','claudia.journal.etat'); c=lance('powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',ECRAN,'-Sortie',config.etat('ecran.jpg')) if jeu() else None
    s=lit(e).splitlines(); cap=lit(c) if c else 'jeu pas devant'
    out=[x[:900] for x in L]+([s[0][:330]]+[x[:170] for x in s[-3:]] if s else ['etat indisponible'])+['CAPTURE '+cap]
    print('\n'.join(out),flush=True); return True
if __name__=='__main__':
    while True:
        releve(); time.sleep(.05)
