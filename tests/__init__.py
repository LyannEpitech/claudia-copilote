"""Tests sans micro, sans touche, sans jeu et sans reseau. Les donnees sont fictives."""
import os
import tempfile

_T = tempfile.mkdtemp(prefix='claudia-test-')
JEU = os.path.join(_T, 'jeu')
os.makedirs(JEU)
os.environ.update(CLAUDIA_LANGUE='fr', CLAUDIA_ETAT=os.path.join(_T, 'etat'), CLAUDIA_JOURNAUX=JEU, CLAUDIA_RACCOURCIS=os.path.join(_T, 'raccourcis'))
