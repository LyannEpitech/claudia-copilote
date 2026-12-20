"""Version anglaise : memes garanties que la version francaise."""
import tests  # noqa: F401
import ast
import os
import re
import subprocess
import sys
import unittest
from unittest import mock

from claudia import config
from claudia.ordres import anglais
from claudia.ordres import ordres as o
from claudia.voix.eveil import reveil
from tests import test_ordres
from tests.test_journal import S, ecrire_journal


def en_anglais(*a):
    return subprocess.run([sys.executable, '-m', *a], cwd=config.RACINE, capture_output=True, text=True, encoding='utf8', timeout=60,
                          env={**os.environ, 'CLAUDIA_LANGUE': 'en', 'PYTHONIOENCODING': 'utf8'})


class OrdresAnglais(unittest.TestCase):
    dit = test_ordres.Ordres.dit

    def setUp(self):
        test_ordres.Ordres.setUp(self)
        p = mock.patch.object(config, 'LANGUE', 'en')
        p.start()
        self.addCleanup(p.stop)

    def test_reconnus(self):
        for phrase, touche, etat in [
                ('Gear down.', 'LandingGearToggle', 0), ('Lower the landing gear', 'LandingGearToggle', 0),
                ('Raise the landing gear, please', 'LandingGearToggle', o.TRAIN),
                ('Lights on', 'ShipSpotLightToggle', 0), ('Turn off the lights', 'ShipSpotLightToggle', o.PHARES),
                ('Can you turn the lights on?', 'ShipSpotLightToggle', 0),
                ('Target the ship ahead', 'SelectTarget', 0), ('Next enemy', 'CycleNextHostileTarget', 0), ('Next target', 'CycleNextTarget', 0), ('Target the highest threat', 'SelectHighestThreat', 0),
                ('Night vision on', 'NightVisionToggle', 0), ('Turn off night vision', 'NightVisionToggle', o.NUIT),
                ('Deploy hardpoints', 'DeployHardpointToggle', 0), ('Put away the weapons', 'DeployHardpointToggle', o.ARMES),
                ('Launch a heat sink', 'DeployHeatSink', 0), ('Heatsink!', 'DeployHeatSink', 0),
                ('Next jump', 'HyperSuperCombination', 0), ('Jump', 'HyperSuperCombination', 0),
                ('Engage the frame shift drive', 'HyperSuperCombination', 0),
                ('Enter supercruise', 'Supercruise', 0), ('Exit super cruise', 'Supercruise', o.SUPER),
                ('Drop out of supercruise', 'Supercruise', o.SUPER),
                ('Power to engines', 'IncreaseEnginesPower', 0), ('All power to shields', 'IncreaseSystemsPower', 0),
                ('Pips to weapons', 'IncreaseWeaponsPower', 0), ('Balance power', 'ResetPowerDistribution', 0),
                ('Throttle to 75%', 'SetSpeed75', 0), ('Set speed to 50 percent', 'SetSpeed50', 0), ('Full throttle', 'SetSpeed100', 0),
                ('Cut the throttle', 'SetSpeedZero', 0), ('Full stop', 'SetSpeedZero', 0), ('Speed zero', 'SetSpeedZero', 0),
                ('Next fire group', 'CycleFireGroupNext', 0), ('Target the next system', 'TargetNextRouteSystem', 0),
                ('Open the galaxy map', 'GalaxyMapOpen', 0), ('Show me the system map', 'SystemMapOpen', 0)]:
            with self.subTest(phrase):
                self.assertEqual(self.dit(phrase, etat)[1], [touche])

    def test_cartes(self):
        self.assertEqual(self.dit('Close the galaxy map', menu=6)[1], ['GalaxyMapOpen'])
        self.assertEqual(self.dit('Close the galaxy map', menu=0)[1], [])

    def test_transcription_approximative(self):
        for phrase, touche in {'landing geer down': 'LandingGearToggle', 'launch a heat sing': 'DeployHeatSink',
                               'open the galaxi map': 'GalaxyMapOpen'}.items():
            with self.subTest(phrase):
                self.assertEqual(self.dit(phrase)[1], [touche])

    def test_sens_jamais_inverse(self):
        for phrase, sens in {'landing geer up': 'rentre', 'turn of the lights': 'eteins', 'retrac weapons': 'rentre',
                             'lower the landing geer': 'sors'}.items():
            with self.subTest(phrase):
                p = anglais.canonique(phrase)
                self.assertTrue(p is None or p.startswith(sens), p)

    def test_phrases_pour_claudia(self):
        for phrase in ['how do I lower the landing gear?', 'where is the next star', 'how much is a heat sink', "don't deploy the weapons",
                       'should I jump', 'what is the next jump', 'stop the music', 'have a good trip', 'is the gear down',
                       'find a station nearby', 'I like the lights on']:
            with self.subTest(phrase):
                self.assertEqual(self.dit(phrase), (None, []))

    def test_jamais_de_tir_ni_de_pilotage(self):
        for phrase in ['fire', 'shoot', 'fire at the target', 'fire the weapons', 'open fire', 'autopilot', 'land the ship', 'attack', 'dock for me']:
            with self.subTest(phrase):
                self.assertEqual(self.dit(phrase), (None, []))

    def test_chaque_forme_type_est_un_ordre(self):
        for x in anglais.TYPES:
            with self.subTest(x):
                self.assertIsNotNone(o._ordre(anglais.exact(x)))


class ResteAnglais(unittest.TestCase):
    def test_mot_appel(self):
        for t, q in {'Claudia, next jump.': 'next jump', 'Hey Claudia, gear down': 'gear down', 'Clawdia, lights on': 'lights on',
                     'Cloudia, where am I?': 'where am I'}.items():
            with self.subTest(t):
                self.assertEqual(reveil(t), q)
        for t in ['It is cloudy today.', 'The clouds are nice.', 'Load the cargo now.', 'I really think that Claudia is coming tomorrow.', 'Could you open the door?']:
            with self.subTest(t):
                self.assertIsNone(reveil(t))

    def test_arrets_dans_les_deux_langues(self):
        # lit les deux motifs sans importer le service, qui ouvrirait le micro
        arbre = ast.parse((config.RACINE / 'claudia/voix/service.py').read_text(encoding='utf8'))
        m = {n.targets[0].id: re.compile(ast.literal_eval(n.value.args[0]), re.I) for n in ast.walk(arbre)
             if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') in ('SILENCE', 'SANS_ORDRES')}
        for x in ('stop listening', 'turn off the microphone', 'mute the mic', "arrête d'écouter", 'coupe le micro'):
            self.assertRegex(x, m['SILENCE'])
        for x in ('turn off the orders', 'stop the orders', 'disable voice commands', 'coupe les ordres'):
            self.assertRegex(x, m['SANS_ORDRES'])
        for x in ('gear down', 'sors le train', 'turn off the lights', 'stop'):
            self.assertNotRegex(x, m['SILENCE'])
            self.assertNotRegex(x, m['SANS_ORDRES'])

    def test_annonces(self):
        ecrire_journal()
        r = en_anglais('claudia.journal.auto', 'test')
        self.assertEqual(r.returncode, 0, r.stderr)
        for x in (f'Arrived at {S}.', '2 biological signals on 3 e.', 'Mapping complete. 2 species: Stratum, Osseus.',
                  'Stratum Tectonicas, 19 million.', 'Still to find: Osseus.'):
            self.assertIn(x, r.stdout)

    def test_langue(self):
        for v, attendu in {'en': 'en', 'English': 'en', 'fr': 'fr', 'FR-fr': 'fr', 'de': 'en'}.items():
            with self.subTest(v), mock.patch.dict(os.environ, CLAUDIA_LANGUE=v):
                self.assertEqual(config._langue(), attendu)

    def test_services(self):
        r = en_anglais('claudia.services', 'status')
        self.assertIn('stopped', r.stdout, r.stderr)


if __name__ == '__main__':
    unittest.main()
