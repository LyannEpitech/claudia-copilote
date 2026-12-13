# Claudia, copilote vocal pour Elite Dangerous

Claudia parle, écoute et affiche des informations pendant une partie d'Elite Dangerous, en français. Elle lit les fichiers que le jeu écrit lui-même (journaux, état du vaisseau) et ne touche ni à la mémoire ni aux fichiers du jeu.

Projet de joueurs, **non affilié à Frontier Developments**. Elite Dangerous est une marque de Frontier Developments plc.

> **Vérifie les règles du jeu.** Les ordres vocaux envoient des touches au jeu. C'est à toi de vérifier que les conditions d'utilisation de Frontier permettent ce type d'outil. Cette partie est coupée par défaut.

> **Version d'essai (0.1.0).** Utilisée en jeu sur un seul PC Windows 11 : voix, mot d'appel, ordres, affichage, annonces et lien avec Claude. **Pas encore testés : l'installation complète sur un PC neuf** (téléchargements compris) et l'installation par le plugin. Les problèmes rencontrés sont les bienvenus dans les « Issues ».

## Ce que ça fait

| Fonction | Sans Claude Code | Avec Claude Code |
| --- | --- | --- |
| Annonces : arrivée, plantes, distance entre prélèvements, oxygène, attaque, carburant | oui | oui |
| Affichage par-dessus le jeu | oui | oui |
| Ordres vocaux simples (une touche du jeu) | oui | oui |
| Itinéraire copié étape par étape dans le presse-papiers | oui | oui |
| Questions libres, recherches, réponses parlées | **non** | oui |

La conversation repose sur une session Claude Code ouverte, qui lit les messages vocaux et répond. Sans elle, une question libre est transcrite et reste sans réponse.

## Matériel et logiciels

- Windows 10 ou 11, Elite Dangerous en mode fenêtré sans bordure (l'affichage ne passe pas devant un plein écran exclusif)
- Python 3.12 et Git
- Un micro
- Environ 2 Go de disque. Tout le calcul se fait sur le processeur.
- Claude Code pour la conversation

## Installation avec Claude

Dans Claude Code, sur le PC où tourne le jeu :

```
/plugin marketplace add LyannEpitech/claudia-copilote
/plugin install claudia-copilote@claudia-copilote
```

Puis demande « installe Claudia », ou tape `/claudia-copilote:claudia installer`. Claude récupère le projet, annonce chaque téléchargement et attend ton accord écrit. Les mises à jour du projet ne sont jamais automatiques : Claude propose un `git pull`, tu décides.

## Installation à la main

Clone le dépôt, puis dans son dossier :

```powershell
.\scripts\installer.ps1
```

Le script pose une question avant chaque étape. Les modèles ne sont pas dans le dépôt : la voix Piper (environ 63 Mo) et Whisper small (environ 465 Mo) sont téléchargés depuis huggingface.co.

## Utilisation

```powershell
.\scripts\demarrer.ps1
.\scripts\arreter.ps1
```

Maintiens la touche `²` (en haut à gauche d'un clavier AZERTY), parle, relâche.

Deux options sont coupées au départ :

```powershell
.\.venv\Scripts\python.exe -m claudia.options eveil on
.\.venv\Scripts\python.exe -m claudia.options ordres on
```

- `eveil` : le micro reste ouvert et réagit quand une phrase contient « Claudia ». Dis « Claudia, arrête d'écouter » pour le couper.
- `ordres` : active les ordres ci-dessous. Dis « Claudia, coupe les ordres » pour les couper ; il faut pour cela que `eveil` soit actif. Sinon, utilise `ordres off`.

Aperçu de l'affichage avec des valeurs fictives, jeu ouvert au premier plan :

```powershell
.\.venv\Scripts\python.exe -m claudia.affichage.overlay demo
```

### Ordres vocaux

Avec la touche, l'ordre seul suffit. Avec le mot d'appel : « Claudia, sors le train ». Plusieurs formulations sont comprises.

| Ordre | Effet |
| --- | --- |
| sors / rentre le train | train d'atterrissage |
| allume / éteins les phares | phares |
| sors / rentre les armes | points d'emport, sans tirer |
| tout aux moteurs / boucliers / armes | répartition de l'énergie |
| équilibre l'énergie | répartition égale |
| lance un dissipateur | dissipateur thermique |
| saut suivant, prochain saut, lance le saut | charge le saut vers la cible |
| passe en / sors de super-navigation | super-navigation |
| vitesse à 100, 75, 50 %, coupe les gaz | vitesse |
| cible le système suivant | étape suivante de la route |
| groupe suivant | groupe de tir suivant |
| ouvre / ferme la carte de la galaxie, du système | cartes |

Chaque action doit avoir une touche clavier (ou un bouton latéral de souris) dans les options du jeu.

### Outils

Tous se lancent avec `.\.venv\Scripts\python.exe -m …` depuis le dossier du projet.

| Module | Rôle |
| --- | --- |
| `claudia.services etat` | ce qui tourne |
| `claudia.navigation.itin` | itinéraire par étapes (`set`, `csv`, `voir`, `passer`, `stop`) |
| `claudia.affichage.objectif` | station à rejoindre, avec l'action suivante |
| `claudia.affichage.fiche` | texte libre à l'écran |
| `claudia.journal.bilan` | corps et signaux du système actuel |
| `claudia.journal.cap` | distance et cap vers un point |
| `claudia.navigation.connu` | systèmes de la route absents d'EDSM et de Spansh |
| `claudia.navigation.stratum`, `sur`, `loin` | recherches de planètes autour de toi |

## Réglages

Les dossiers du jeu et le fichier de touches le plus récent sont trouvés automatiquement. Ces variables d'environnement les remplacent :

| Variable | Rôle | Par défaut |
| --- | --- | --- |
| `CLAUDIA_JOURNAUX` | dossier des journaux du jeu | `Saved Games\Frontier Developments\Elite Dangerous` |
| `CLAUDIA_RACCOURCIS` | dossier des fichiers `.binds` | `%LOCALAPPDATA%\Frontier Developments\Elite Dangerous\Options\Bindings` |
| `CLAUDIA_MICRO` | partie du nom du micro | micro par défaut de Windows |
| `CLAUDIA_TOUCHE` | code virtuel Windows de la touche « parler » | `0xDE`, touche `²` |
| `CLAUDIA_VOIX` | fichier de voix Piper | `modeles\fr_FR-siwis-medium.onnx` |
| `CLAUDIA_VOCABULAIRE` | noms à mieux reconnaître, séparés par des virgules | vide |
| `CLAUDIA_ETAT` | dossier des données d'utilisation | `etat` |

## Vie privée

- **Micro** : le son est transcrit sur ton PC et n'est pas enregistré sur disque. En écoute continue, une phrase sans « Claudia » est oubliée sans être écrite.
- **Sur ton disque** : le dossier `etat`, ignoré par Git, garde le texte des messages adressés à Claudia, ses réponses et la dernière capture. Tu peux le vider quand tout est arrêté.
- **Vers Claude** : seulement si une session écoute. Chaque message part avec l'état du jeu (position, solde, derniers événements du journal). Une capture de la zone du jeu est faite s'il est au premier plan, avec ce qui s'affiche par-dessus, et Claude peut l'ouvrir.
- **Vers Spansh et EDSM** : seulement si tu lances une recherche ou le service `route`. Sont envoyés des noms de systèmes, des coordonnées et des filtres de recherche, jamais ton nom de commandant. Comme pour tout site, ils voient ton adresse IP.
- **Vers huggingface.co, pypi.org et GitHub** : à l'installation et aux mises à jour.

## Limites

- Un ordre fait une seule action. Pas de pilotage automatique, pas de tir, pas de boucle. La répartition d'énergie remet d'abord à égalité puis appuie trois fois : c'est la seule action à plusieurs appuis.
- Rien n'est envoyé si le jeu n'est pas au premier plan, pendant un saut, ou si un menu est ouvert (sauf pour les cartes).
- Le fichier de touches est lu, jamais modifié.
- La reconnaissance vocale se trompe parfois. Relis les noms de systèmes.
- Le jeu n'écrit pas la batterie de la combinaison : les rappels à pied sont basés sur le temps, l'oxygène et la distance.
- Un système absent d'EDSM et de Spansh peut déjà avoir été visité.
- Les valeurs des plantes sont des valeurs de base et peuvent changer avec le jeu.

## Organisation

```
claudia/config.py       chemins et réglages
claudia/services.py     démarrage et arrêt
claudia/voix/           micro, mot d'appel, transcription, parole, lien avec Claude
claudia/ordres/         phrase -> touche du jeu
claudia/affichage/      fenêtre par-dessus le jeu
claudia/journal/        lecture du journal, annonces, bilans
claudia/navigation/     itinéraire, Spansh, EDSM
skills/claudia/         mode d'emploi pour Claude
tests/                  tests sans micro, sans touche et sans jeu
```

Les services sont des processus séparés qui se parlent par des fichiers du dossier `etat` :

```
micro -> voix.service -> ordre reconnu -> touche du jeu
                      -> autre phrase  -> inbox.txt -> voix.ecoute -> Claude Code
journal du jeu -> annonces, affichage
annonces, Claude -> out/*.txt -> voix.service -> haut-parleurs
```

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

Ils n'ouvrent pas le micro, n'envoient aucune touche et n'utilisent ni le réseau ni les modèles.

## Composants tiers

Rien de ce qui suit n'est copié dans le dépôt.

- [Piper](https://github.com/OHF-Voice/piper1-gpl) (`piper-tts`) : GPL-3.0-or-later
- Voix `fr_FR-siwis-medium` : jeu de données SIWIS, CC BY 4.0, d'après sa fiche
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper) et le modèle `Systran/faster-whisper-small` : MIT
- [Spansh](https://spansh.co.uk) et [EDSM](https://www.edsm.net) : services publics tenus par des joueurs, à utiliser avec modération

## Licence

Copyright (C) 2026 les contributeurs de claudia-copilote.

Logiciel libre sous licence GNU GPL, version 3 ou ultérieure (`GPL-3.0-or-later`), fourni sans aucune garantie. Texte complet : [LICENSE](LICENSE).
