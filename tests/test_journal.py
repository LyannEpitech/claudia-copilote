import tests
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from claudia import config
from claudia.affichage import fiche, objectif
from claudia.journal.especes import COL, VAL
from claudia.navigation import itin, spansh
from claudia.voix import parle

S = 'Exemple AB-C d1-2'
JOURNAL = [
    dict(event='FSDJump', StarSystem=S, StarPos=[1.0, 2.0, 3.0], SystemAddress=1),
    dict(event='FSSBodySignals', BodyName=S + ' 3 e', BodyID=1, SystemAddress=1, Signals=[dict(Type='$SAA_SignalType_Biological;', Count=2)]),
    dict(event='SAASignalsFound', BodyName=S + ' 3 e', BodyID=1, SystemAddress=1, Signals=[], Genuses=[dict(Genus='a', Genus_Localised='Stratum'), dict(Genus='b', Genus_Localised='Osseus')]),
    *[dict(event='ScanOrganic', ScanType=t, SystemAddress=1, Body=1, Genus_Localised='Stratum', Species_Localised='Stratum Tectonicas') for t in ('Log', 'Sample', 'Sample', 'Analyse')],
]


def ecrire_journal():
    with open(os.path.join(tests.JEU, 'Journal.2000-01-01T000000.01.log'), 'w', encoding='utf8') as f:
        for e in JOURNAL:
            f.write(json.dumps(dict(timestamp='2000-01-01T00:00:00Z', **e)) + '\n')


class Journal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ecrire_journal()

    def lance(self, *a):
        r = subprocess.run([sys.executable, '-m', *a], cwd=config.RACINE, capture_output=True, text=True, encoding='utf8', timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_annonces(self):
        t = self.lance('claudia.journal.auto', 'test')
        for x in (f'Arrivé à {S}.', '2 signaux biologiques sur 3 e.', 'Cartographie finie. 2 espèces : Stratum, Osseus.', 'Stratum Tectonicas, 19 millions.', 'Il reste Osseus.'):
            self.assertIn(x, t)
        self.assertFalse(os.listdir(config.etat('out')) if os.path.isdir(config.etat('out')) else [])

    def test_bilan(self):
        self.assertIn(S, self.lance('claudia.journal.bilan'))

    def test_position(self):
        self.assertEqual(spansh.position(), (S, [1.0, 2.0, 3.0]))

    def test_donnees(self):
        self.assertTrue(all(k.split()[0] in COL for k in VAL))


class Fichiers(unittest.TestCase):
    def test_itineraire(self):
        with mock.patch.object(itin, 'copier') as c:
            itin.creer(['Alpha', 'alpha', 'Beta', 'Gamma'])
            self.assertIsNone(itin.arrive('Ailleurs'))
            self.assertIn('Étape 1 sur 3', itin.arrive('ALPHA'))
            self.assertIn('finale', itin.arrive('Gamma'))
        self.assertEqual([x.args[0] for x in c.call_args_list], ['Alpha', 'Beta'])

    def test_parole(self):
        parle.dire('Bonjour, été.')
        L = list(Path(config.etat('out')).glob('*'))
        self.assertEqual([p.suffix for p in L], ['.txt'])
        self.assertEqual(L[0].read_text(encoding='utf8'), 'Bonjour, été.')
        L[0].unlink()

    def test_fiche_expiree(self):
        for fin, visible in ((0, True), (1, False)):
            json.dump(dict(titre='T', fin=fin, lignes=[]), open(fiche.F, 'w', encoding='utf8'))
            self.assertEqual(fiche.lire() is not None, visible)

    def test_objectif(self):
        o = dict(systeme='Alpha', station='Port Exemple', faire='Vends.')
        self.assertEqual(objectif.etape(o, 'Beta', None, None, {}), 'Saute vers Alpha')
        self.assertEqual(objectif.etape(o, 'Alpha', None, 12, {}), 'Pose-toi : plateforme 12')
        self.assertEqual(objectif.etape(o, 'Alpha', 'Port Exemple', None, {}), 'Arrivé ! Vends.')
        self.assertEqual(objectif.etape(o, 'Alpha', None, None, {}), 'Cible Port Exemple (panneau gauche)')

    def test_objectif_planete(self):
        o = dict(systeme='Alpha', station='Alpha 1 c', faire='Phosphore.')
        pres = {'BodyName': 'Alpha 1 c', 'Flags': 0}
        self.assertEqual(objectif.etape(o, 'Alpha', None, None, pres), 'Pose-toi sur un coin plat')
        self.assertEqual(objectif.etape(o, 'Alpha', None, None, dict(pres, Flags=1 << 1)), 'Arrivé ! Phosphore.')
        self.assertEqual(objectif.etape(o, 'Alpha', None, None, dict(pres, Flags=1 << 26)), 'Arrivé ! Phosphore.')
        self.assertEqual(objectif.etape(o, 'Beta', None, None, pres), 'Saute vers Alpha')

    def test_objectif_planete_efface(self):
        json.dump(dict(systeme='Alpha', station='Alpha 1 c', faire=''), open(objectif.F, 'w', encoding='utf8'))
        objectif.suivre(None, False, 'Alpha 1 c', False)
        self.assertNotIn('atteint', objectif.lire())
        objectif.suivre(None, False, 'Alpha 1 c', True)
        self.assertIn('atteint', objectif.lire())


class Config(unittest.TestCase):
    def test_raccourcis_les_plus_recents(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(config, 'RACCOURCIS', Path(d)):
            with self.assertRaises(FileNotFoundError):
                config.fichier_raccourcis()
            for i, n in enumerate(('ancien.binds', 'recent.binds')):
                Path(d, n).write_text('x')
                os.utime(Path(d, n), (1000 + i, 1000 + i))
            self.assertTrue(config.fichier_raccourcis().endswith('recent.binds'))

    def test_aucun_chemin_personnel(self):
        interdit = 'C:/' + 'Users/'
        for p in (config.RACINE / 'claudia').rglob('*.py'):
            self.assertNotIn(interdit, p.read_text(encoding='utf8').replace('\\', '/'), p.name)


if __name__ == '__main__':
    unittest.main()
