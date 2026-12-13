import tests  # noqa: F401
import unittest

import numpy as np

from claudia.voix.eveil import N, Decoupe, Eveil, reveil


class MotAppel(unittest.TestCase):
    def test_reconnu(self):
        for t, q in {'Claudia, où est la prochaine plante ?': 'où est la prochaine plante', 'Dis Claudia, saut suivant.': 'saut suivant',
                     'Clodia sors le train': 'sors le train', 'Claudia !': '', 'Je reviens. Claudia, saut suivant': 'saut suivant'}.items():
            with self.subTest(t):
                self.assertEqual(reveil(t), q)

    def test_ignore(self):
        for t in ['Combien vaut le Stratum ?', 'Attends, je vais chercher à boire.', "J'ai cloué la planche dans le jardin.",
                  'Oui oui, je suis là.', 'Je crois que Claudia arrive demain.']:
            with self.subTest(t):
                self.assertIsNone(reveil(t))

    def test_mot_seul_puis_question(self):
        textes = iter(['Claudia !', 'Combien de carburant ?', 'Combien de carburant ?'])
        e = Eveil(lambda a: next(textes))
        son = np.ones(N, np.float32) * .1
        self.assertEqual(e.phrase(son, 100), ('appel', ''))
        self.assertEqual(e.phrase(son, 103), ('question', 'Combien de carburant ?'))
        self.assertIsNone(e.phrase(son, 104))


class DecoupePhrases(unittest.TestCase):
    def test_une_phrase(self):
        rng = np.random.default_rng(0)
        silence = lambda n: [rng.normal(0, .0005, N).astype(np.float32) for _ in range(n)]
        voix = [rng.normal(0, .08, N).astype(np.float32) for _ in range(20)]
        d = Decoupe()
        phrases = [p for p in map(d.ajoute, silence(20) + voix + silence(30)) if p is not None]
        self.assertEqual(len(phrases), 1)
        self.assertGreaterEqual(phrases[0].size, 20 * N)

    def test_bruit_bref(self):
        d = Decoupe()
        trames = [np.zeros(N, np.float32)] * 10 + [np.full(N, .2, np.float32)] * 2 + [np.zeros(N, np.float32)] * 30
        self.assertTrue(all(d.ajoute(x) is None for x in trames))


if __name__ == '__main__':
    unittest.main()
