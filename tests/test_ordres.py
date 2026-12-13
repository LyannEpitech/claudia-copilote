import tests  # noqa: F401  (dossiers temporaires, a importer en premier)
import unittest
from unittest import mock

from claudia.ordres import ordres as o


class Ordres(unittest.TestCase):
    def setUp(self):
        for p in (mock.patch.object(o, 'ESSAI', []), mock.patch.object(o, 'raccourci', lambda n: ('Keyboard', 'Key_F6')),
                  mock.patch.object(o, 'envoi', side_effect=AssertionError('une touche allait partir'))):
            p.start()
            self.addCleanup(p.stop)

    def dit(self, phrase, etat=0, menu=0):
        o.ESSAI.clear()
        with mock.patch.object(o, 'etat', lambda: dict(Flags=etat | o.NAVIRE, GuiFocus=menu)):
            r = o.ordre(phrase)
        return r, [x[0] for x in o.ESSAI]

    def test_reconnus(self):
        for phrase, touche in {
            'Sors le train.': 'LandingGearToggle', "sort le train d'atterrissage": 'LandingGearToggle',
            'Allume les phares': 'ShipSpotLightToggle', 'sors les armes': 'DeployHardpointToggle',
            'lance un dissipateur': 'DeployHeatSink', 'saut suivant': 'HyperSuperCombination',
            'lance le saut': 'HyperSuperCombination', 'passe en super-navigation': 'Supercruise',
            'groupe suivant': 'CycleFireGroupNext', 'coupe les gaz': 'SetSpeedZero', 'vitesse à 75%': 'SetSpeed75',
            'vitesse à 0': 'SetSpeedZero', 'cible le système suivant': 'TargetNextRouteSystem',
            'ouvre la carte de la galaxie': 'GalaxyMapOpen', 'ouvre la carte du système': 'SystemMapOpen'}.items():
            with self.subTest(phrase):
                self.assertEqual(self.dit(phrase)[1], [touche])

    def test_transcription_approximative(self):
        for phrase, touche in {'Sautsuivant': 'HyperSuperCombination', 'alume les fares': 'ShipSpotLightToggle',
                               'sort le trin': 'LandingGearToggle', 'groupe suivent': 'CycleFireGroupNext'}.items():
            with self.subTest(phrase):
                self.assertEqual(self.dit(phrase)[1], [touche])

    def test_energie(self):
        self.assertEqual(self.dit('tout aux moteurs')[1], ['IncreaseEnginesPower'])
        self.assertEqual(self.dit("équilibre l'énergie")[1], ['ResetPowerDistribution'])

    def test_refus_sans_touche(self):
        for phrase, etat, menu in [('sors le train', o.TRAIN, 0), ('sors le train', o.SUPER, 0), ('saute', o.MASSE, 0),
                                   ('saute', o.TRAIN, 0), ('saute', o.QUAI, 0), ('lance un dissipateur', o.QUAI, 0),
                                   ('tout aux moteurs', 0, 6), ('sors le train', o.SAUT, 0)]:
            with self.subTest(phrase=phrase, etat=etat, menu=menu):
                r, touches = self.dit(phrase, etat, menu)
                self.assertTrue(r)
                self.assertEqual(touches, [])

    def test_saut_en_super_navigation(self):
        self.assertEqual(self.dit('saut suivant', o.SUPER | o.ARMES)[1], ['HyperSuperCombination'])

    def test_phrases_pour_claudia(self):
        for phrase in ['comment je sors le train ?', 'où est la prochaine étoile', 'combien coûte un dissipateur thermique',
                       'ne sors pas le train', 'est-ce que je dois sauter', 'arrête la musique', 'bon voyage', 'tu fais quoi']:
            with self.subTest(phrase):
                self.assertEqual(self.dit(phrase), (None, []))

    def test_jamais_de_tir_ni_de_pilotage(self):
        for phrase in ['tire', 'feu', 'tire sur la cible', 'pilote automatique', "pose-toi tout seul", 'attaque']:
            with self.subTest(phrase):
                self.assertEqual(self.dit(phrase), (None, []))

    def test_un_seul_appui_par_ordre(self):
        for langue, types in (('fr', o.TYPES), ('en', o.anglais.TYPES)):
            for phrase in types:
                with self.subTest(phrase), mock.patch.object(o, 'ESSAI', None), mock.patch.object(o, 'devant', lambda: 1), \
                        mock.patch.object(o.config, 'LANGUE', langue), mock.patch.object(o.time, 'sleep'), mock.patch.object(o, 'envoi') as envoi, \
                        mock.patch.object(o, 'etat', lambda: dict(Flags=o.NAVIRE, GuiFocus=0)):
                    o.ordre(phrase)
                    self.assertIn(envoi.call_count, (0, 2))  # une touche enfoncee puis relachee, ou rien

    def test_jeu_pas_devant(self):
        with mock.patch.object(o, 'ESSAI', None), mock.patch.object(o, 'devant', lambda: None), \
                mock.patch.object(o, 'etat', lambda: dict(Flags=o.NAVIRE)):
            self.assertEqual(o.ordre('sors le train'), "Le jeu n'est pas au premier plan.")

    def test_sans_raccourci(self):
        with mock.patch.object(o, 'raccourci', lambda n: None):
            r, touches = self.dit('saut suivant')
        self.assertIn('pas de touche', r)
        self.assertEqual(touches, [])


if __name__ == '__main__':
    unittest.main()
