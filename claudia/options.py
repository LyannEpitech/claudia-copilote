"""Interrupteurs, coupes par defaut : python -m claudia.options eveil|ordres on|off, langue fr|en
Switches, off by default: python -m claudia.options wake|orders on|off, language fr|en"""
import os
import sys

from claudia import config

NOMS = {'wake': 'eveil', 'orders': 'ordres', 'language': 'langue'}

if __name__ == '__main__':
    a = sys.argv[1:]
    if a:
        a[0] = NOMS.get(a[0], a[0])
    if len(a) == 2 and a[0] == 'langue' and a[1] in ('fr', 'en'):
        with open(config.etat('langue'), 'w', encoding='utf8') as f:
            f.write(a[1])
        raise SystemExit(print('Langue : français. Redémarre les services.' if a[1] == 'fr' else 'Language: English. Restart the services.'))
    if len(a) != 2 or a[0] not in ('eveil', 'ordres') or a[1] not in ('on', 'off'):
        raise SystemExit(config.tr('usage : eveil|ordres on|off, langue fr|en', 'usage: wake|orders on|off, language fr|en'))
    f = config.etat(a[0] + '_on')
    if a[1] == 'on':
        open(f, 'a').close()
    elif os.path.exists(f):
        os.remove(f)
    print(config.tr(a[0], {'eveil': 'wake', 'ordres': 'orders'}[a[0]]), a[1])
