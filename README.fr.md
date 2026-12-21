# Claudia, copilote vocal pour Elite Dangerous

[English](README.md) · **Français**

Claudia parle, écoute et affiche des informations pendant une partie d'Elite Dangerous, en français ou en anglais. Elle lit les fichiers que le jeu écrit lui-même (journaux, état du vaisseau) et ne touche ni à la mémoire ni aux fichiers du jeu.

Projet de joueurs, **non affilié à Frontier Developments**. Elite Dangerous est une marque de Frontier Developments plc.

> **Règles du jeu : lis ceci avant d'activer les ordres.** Les ordres vocaux envoient des touches au jeu. Frontier n'a pas validé Claudia. Le contrat du jeu interdit les « logiciels d'automatisation » sans définir la limite exacte. Voir [Ce que disent les règles de Frontier](#ce-que-disent-les-règles-de-frontier). Cette partie est coupée par défaut et le reste fonctionne sans elle.

> **Version d'essai (0.1.0).** Utilisée en jeu sur un seul PC Windows 11 : voix, mot d'appel, ordres, affichage, annonces et lien avec Claude. **Pas encore testés : l'installation complète sur un PC neuf** (téléchargements compris) et l'installation par le plugin. **La version anglaise** n'a été vérifiée que par des tests automatiques : ni la voix, ni un vrai micro, ni le jeu en anglais n'ont été essayés. Les problèmes rencontrés sont les bienvenus dans les « Issues ».

## Ce que ça fait

| Fonction | Sans Claude Code | Avec Claude Code |
| --- | --- | --- |
| Annonces : arrivée, plantes, distance entre prélèvements, oxygène, attaque, carburant | oui | oui |
| Affichage par-dessus le jeu | oui | oui |
| Ordres vocaux simples (une touche du jeu) | oui | oui |
| Itinéraire copié étape par étape dans le presse-papiers | oui | oui |
| Questions libres, recherches, réponses parlées | **non** | oui |
| Boucles commerciales, équipement, ingénieurs, matériaux | **non** | avec [ed-mcp](#en-option--plus-doutils-avec-ed-mcp) |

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

Le script pose une question avant chaque étape. Ajoute `-Langue fr` ou `-Langue en` pour choisir la langue. Les modèles ne sont pas dans le dépôt : la voix Piper (environ 63 Mo) et Whisper small (environ 465 Mo) sont téléchargés depuis huggingface.co.

## En option : plus d'outils avec ed-mcp

[ed-mcp](https://github.com/pilotso11/ed-mcp) est un projet indépendant de Seth Osher (licence MIT). Il donne à Claude des outils en plus : stations et services, boucles commerciales, équipement du vaisseau, ingénieurs et matériaux. Claudia marche sans lui, avec ses propres scripts.

Il faut Claude Code et Node.js 22 ou plus récent. La skill le propose et attend ton accord écrit. À la main, dans PowerShell :

```powershell
claude mcp add ed-mcp -s user '--' cmd /c npx -y ed-mcp@0.12.0
```

Ouvre ensuite une nouvelle session Claude Code. La version est fixe, exprès : c'est celle que nous utilisons. npm la télécharge depuis npmjs.org. Pour le retirer : `claude mcp remove ed-mcp -s user`.

Les comptes Inara, EDSM et Frontier sont facultatifs. Entre tes propres clés dans la page de réglages qu'il ouvre, jamais dans la conversation.

## Utilisation

```powershell
.\scripts\demarrer.ps1
.\scripts\arreter.ps1
```

Maintiens la touche à gauche du `1`, sous Échap (`²` sur un clavier AZERTY), parle, relâche.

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

### Langue

Au départ, Claudia suit la langue de Windows : français si Windows est en français, anglais sinon. Pour changer :

```powershell
.\.venv\Scripts\python.exe -m claudia.options langue en
```

Relance ensuite les services. Chaque langue a sa voix : télécharge celle qui manque avec `.\scripts\installer.ps1 -Etape voix -Langue en`.

### Ordres vocaux

Avec la touche, l'ordre seul suffit. Avec le mot d'appel : « Claudia, sors le train ». Plusieurs formulations sont comprises.

| Ordre | Effet |
| --- | --- |
| sors / rentre le train | train d'atterrissage |
| allume / éteins les phares | phares |
| active / désactive la vision nocturne | vision nocturne |
| cible le vaisseau devant moi / l'ennemi suivant / la plus grosse menace | sélection d'une cible, sans tirer |
| sors / rentre les armes | points d'emport, sans tirer |
| énergie aux moteurs / boucliers / armes | un cran d'énergie, à répéter au besoin |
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
| `claudia.affichage.objectif` | station ou planète à rejoindre, avec l'action suivante |
| `claudia.affichage.fiche` | texte libre à l'écran |
| `claudia.affichage.pointeur` | cercle et étiquette sur un endroit de la fenêtre du jeu, en % de sa taille (`pointeur 70 40 "texte" [s]`, `stop`) |
| `claudia.journal.cible` | verdict sur les vaisseaux ciblés aujourd'hui (Claudia le dit aussi en direct, une fois par vaisseau, après le scan) |
| `claudia.journal.equipement` | modules en vente à la station ; prix 0 = butin de mercenaire, pas des crédits |
| `claudia.veille` | une seule écoute pour Claude : messages vocaux et moments de discussion, dans le même flux |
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
| `CLAUDIA_LANGUE` | `fr` ou `en` | choix enregistré, sinon langue de Windows |
| `CLAUDIA_TOUCHE` | code virtuel Windows de la touche « parler » | touche à gauche du `1` |
| `CLAUDIA_VOIX` | fichier de voix Piper | `modeles\fr_FR-siwis-medium.onnx`, ou `en_US-ljspeech-medium.onnx` en anglais |
| `CLAUDIA_VOCABULAIRE` | noms à mieux reconnaître, séparés par des virgules | vide |
| `CLAUDIA_ETAT` | dossier des données d'utilisation | `etat` |

## Ce que disent les règles de Frontier

Vérifié le 13 décembre 2026. Ce n'est pas un avis juridique, et les règles peuvent changer.

- **Le contrat du jeu** ([version publiée sur Steam](https://store.steampowered.com/eula/359320_eula_0), articles 3(c) à 3(e)) interdit les triches, les logiciels d'automatisation et les logiciels non autorisés faits pour modifier ou contourner l'expérience du jeu. Il interdit aussi les logiciels non autorisés qui récoltent des informations sur le jeu, et les robots. Il ne cite ni les commandes vocales, ni les outils qui lisent le journal. L'article 8.1 permet à Frontier de mettre fin à la licence en cas de non-respect.
- **Sur le forum officiel**, une réponse présentée comme venant de Frontier définit l'automatisation comme [plus d'une action dans le jeu par appui](https://forums.frontier.co.uk/threads/automating-multiple-fleet-carrier-jumps.627374/). Nous n'avons vu ce texte que par un moteur de recherche, sans pouvoir confirmer son auteur.
- **En 2015**, un joueur a recopié [une réponse du support](https://steamcommunity.com/app/359320/discussions/0/615086038682588277/?ctp=2) disant que les macros vocales étaient acceptées. Elle est ancienne et rapportée par un tiers : ne t'appuie pas dessus.

Ce que Claudia en tire : une phrase envoie **au plus un appui**, jamais de suite de touches, de tir ni de pilotage, et seulement quand tu le demandes. Cela nous semble respecter cette définition, sans garantie. Les annonces et l'affichage n'envoient aucune touche, mais Frontier ne les a pas validés non plus. Pour une réponse sûre, écris au [support de Frontier](https://customersupport.frontier.co.uk/).

## Vie privée

- **Micro** : le son est transcrit sur ton PC et n'est pas enregistré sur disque. En écoute continue, une phrase sans « Claudia » est oubliée sans être écrite.
- **Sur ton disque** : le dossier `etat`, ignoré par Git, garde le texte des messages adressés à Claudia, ses réponses et la dernière capture. Tu peux le vider quand tout est arrêté ; cela efface aussi la langue et les options choisies.
- **Vers Claude** : seulement si une session écoute. Chaque message part avec l'état du jeu (position, solde, derniers événements du journal). Une capture de la zone du jeu est faite s'il est au premier plan, avec ce qui s'affiche par-dessus, et Claude peut l'ouvrir.
- **Vers Spansh et EDSM** : seulement si tu lances une recherche ou le service `route`. Les scripts de Claudia envoient des noms de systèmes, des coordonnées et des filtres de recherche, jamais ton nom de commandant. Comme pour tout site, ils voient ton adresse IP.
- **Si tu ajoutes ed-mcp** : il lit le journal, envoie à Spansh des noms de systèmes et de stations et des réglages de recherche, et contacte npmjs.org et GitHub. Si tu relies un compte, il envoie aussi ta clé ou ta connexion et ton nom de commandant à ce service. Voir [sa page de confidentialité](https://github.com/pilotso11/ed-mcp/blob/main/PRIVACY.md).
- **Vers huggingface.co, pypi.org et GitHub** : à l'installation et aux mises à jour.

## Limites

- Un ordre envoie un seul appui de touche. Pas de pilotage automatique, pas de tir, pas de boucle, pas de suite de touches.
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
claudia/ordres/         phrase -> touche du jeu (anglais.py : phrases anglaises)
claudia/affichage/      fenêtre par-dessus le jeu
claudia/journal/        lecture du journal, annonces, bilans
claudia/navigation/     itinéraire, Spansh, EDSM
skills/claudia/         mode d'emploi pour Claude
tests/                  tests sans micro, sans touche et sans jeu
```

Les services sont des processus séparés qui se parlent par des fichiers du dossier `etat` :

```
micro -> voix.service -> ordre reconnu -> touche du jeu
                      -> autre phrase  -> inbox.txt -> veille (voix.ecoute + journal.bavard) -> Claude Code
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
- Voix `en_US-ljspeech-medium` : jeu de données LJ Speech, domaine public, d'après sa fiche
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper) et le modèle `Systran/faster-whisper-small` : MIT
- [ed-mcp](https://github.com/pilotso11/ed-mcp) de Seth Osher (facultatif) : MIT
- [Spansh](https://spansh.co.uk) et [EDSM](https://www.edsm.net) : services publics tenus par des joueurs, à utiliser avec modération

## Licence

Copyright (C) 2026 les contributeurs de claudia-copilote.

Logiciel libre sous licence GNU GPL, version 3 ou ultérieure (`GPL-3.0-or-later`), fourni sans aucune garantie. Texte complet : [LICENSE](LICENSE).
