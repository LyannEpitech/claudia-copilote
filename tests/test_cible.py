import unittest

from claudia.journal.cible import juger
from claudia.voix.parle import court


def cible(ship, rang, prime=0, pilote='$npc_name_decorate:#name=X;', stage=3):
    return dict(event='ShipTargeted', TargetLocked=True, Ship=ship, ScanStage=stage, PilotName=pilote, PilotRank=rang, GlobalBounty=prime)


class Cible(unittest.TestCase):
    def test_verdicts(self):
        self.assertEqual(juger(cible('eagle', 'Novice', 40000))[1], 0)
        self.assertEqual(juger(cible('vulture', 'Competent', 90000))[1], 1)
        self.assertEqual(juger(cible('krait_mkii', 'Novice', 500000))[1], 2)
        self.assertEqual(juger(cible('eagle', 'Deadly', 40000))[1], 2)

    def test_police_et_sans_prime(self):
        self.assertIsNone(juger(cible('viper', 'Expert', pilote='$ShipName_Police_Independent;'))[1])
        self.assertIsNone(juger(cible('eagle', 'Novice', 0))[1])

    def test_scan_pas_fini(self):
        self.assertIsNone(juger(cible('eagle', 'Novice', 1000, stage=1)))

    def test_phrase_courte(self):
        self.assertEqual(court('Fuis. Puis recharge les boucliers.'), 'Fuis.')
        self.assertLessEqual(len(court('mot ' * 60)), 110)


if __name__ == '__main__':
    unittest.main()
