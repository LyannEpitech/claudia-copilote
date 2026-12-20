# La transcription se charge et reçoit bien son texte d'amorce (sans modèle ni micro).
import importlib, sys, types, unittest
from unittest import mock
import numpy as np


class Transcription(unittest.TestCase):
    def test_chargement_et_amorce(self):
        vus = {}

        class Modele:
            def __init__(self, *a, **k): pass
            def transcribe(self, a, **k):
                vus.update(k)
                return [types.SimpleNamespace(text=' du fruit exa', compression_ratio=1, avg_logprob=0)], None

        fwt = types.ModuleType('faster_whisper.transcribe'); fwt.pad_or_trim = lambda x, length=3000, **k: length
        fw = types.ModuleType('faster_whisper'); fw.WhisperModel = Modele; fw.transcribe = fwt
        with mock.patch.dict(sys.modules, {'faster_whisper': fw, 'faster_whisper.transcribe': fwt}):
            sys.modules.pop('claudia.voix.stt', None)
            stt = importlib.import_module('claudia.voix.stt')
            texte, _ = stt.transcrire(np.zeros(16000, dtype='float32'))
            self.assertEqual(texte, 'du Frutexa')
            self.assertIn('Osseus', vus['initial_prompt'])
            self.assertEqual(fwt.pad_or_trim(None), 1000)
            stt.PREFIXE = 'sors le train. '   # le service vocal ajoute ainsi les ordres devant le vocabulaire
            stt.transcrire(np.zeros(16000, dtype='float32'))
            self.assertTrue(vus['initial_prompt'].startswith('sors le train. '))
            stt.PREFIXE = ''
        sys.modules.pop('claudia.voix.stt', None)


    def test_service_utilise_des_noms_existants(self):
        # le 2026-12-20, service.py lisait stt.HINT qui n'existait plus : le mot d'appel ne marchait plus
        import re, pathlib
        racine = pathlib.Path(__file__).resolve().parent.parent / 'claudia' / 'voix'
        noms = set(re.findall(r'\bstt\.(\w+)', (racine / 'service.py').read_text(encoding='utf8')))
        source = (racine / 'stt.py').read_text(encoding='utf8')
        for n in noms:
            self.assertRegex(source, rf'(?m)^(def {n}\b|{n}\s*=)', f'stt.{n} manque dans stt.py')


if __name__ == '__main__':
    unittest.main()
