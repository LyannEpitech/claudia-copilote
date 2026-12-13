"""Interrupteurs, coupes par defaut : python -m claudia.options eveil|ordres on|off"""
import os
import sys

from claudia import config

if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) != 2 or a[0] not in ('eveil', 'ordres') or a[1] not in ('on', 'off'):
        raise SystemExit('usage : eveil|ordres on|off')
    f = config.etat(a[0] + '_on')
    if a[1] == 'on':
        open(f, 'a').close()
    elif os.path.exists(f):
        os.remove(f)
    print(a[0], a[1])
