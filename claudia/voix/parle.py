# Faire parler le copilote : python -m claudia.voix.parle "texte". Le service vocal lit le fichier puis l'efface.
import os,sys,time
from claudia import config
def dire(x):
    os.makedirs(config.etat('out'),exist_ok=True); p=config.etat(f'out/z{time.time_ns()}')
    open(p+'.tmp','w',encoding='utf8').write(x); os.rename(p+'.tmp',p+'.txt')
if __name__=='__main__': dire(' '.join(sys.argv[1:]))
