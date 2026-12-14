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
        sys.modules.pop('claudia.voix.stt', None)


if __name__ == '__main__':
    unittest.main()
