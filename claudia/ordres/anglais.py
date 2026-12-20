"""English voice orders. Each one is turned into its French equivalent, so both languages share the same safety checks in ordres.py."""
import re
import unicodedata

AMORCE = ('Claudia, next jump. Claudia, gear down. Claudia, gear up. Claudia, lights on. Claudia, lights off. Claudia, power to engines. '
          'Claudia, power to shields. Claudia, launch a heat sink. Claudia, throttle to 75%. ')  # examples given to Whisper
QUESTION = re.compile(r'\b(how|why|what|whats|when|where|which|who|should|shall|is|are|am|do i|do you|does|did|would|will|if|not|don t|dont|never|have|has|i)\b')
POLI = re.compile(r'^(?:(?:can|could|would|will) you |please |ok |okay |go ahead and |now )+|(?: please| thanks| thank you| now| right now)+$')
TRAIN = r'(?:landing )?gears?'
ARMES = r'(?:weapons?|hard ?points?|guns?)'
PHARES = r'(?:(?:ship |head ?|flood ?)?lights?)'
SUPER = r'super ?cruise'
_ = r'(?:the |my |your |our )?'
# (English pattern, French order)
REGLES = [(re.compile(a), b) for a, b in (
    (rf'{_}{TRAIN} (?:down|out)|(?:lower|deploy|extend|drop|put down) {_}{TRAIN}(?: down)?|put {_}{TRAIN} down', 'sors le train'),
    (rf'{_}{TRAIN} (?:up|in)|(?:raise|retract|lift|put up|pull up) {_}{TRAIN}(?: up)?|(?:put|pull) {_}{TRAIN} up', 'rentre le train'),
    (rf'{_}{PHARES} on|(?:turn|switch|put) on {_}{PHARES}|(?:turn|switch|put) {_}{PHARES} on', 'allume les phares'),
    (rf'{_}{PHARES} off|(?:turn|switch|put) off {_}{PHARES}|(?:turn|switch|put) {_}{PHARES} off|kill {_}{PHARES}', 'eteins les phares'),
    (rf'{_}night ?vision(?: on)?|(?:activate|enable|turn on|switch on) {_}night ?vision|(?:turn|switch) {_}night ?vision on', 'active la vision nocturne'),
    (rf'{_}night ?vision off|(?:deactivate|disable|turn off|switch off) {_}night ?vision|(?:turn|switch) {_}night ?vision off', 'desactive la vision nocturne'),
    (r'(?:target|select|lock|lock on) (?:to )?(?:the )?(?:ship |enemy )?(?:ahead|in front)(?: of (?:me|us))?', 'cible le vaisseau devant moi'),
    (r'(?:(?:target|select|lock|lock on) (?:to )?)?(?:the )?next (?:enemy|hostile|hostile ship|enemy ship)', 'cible l ennemi suivant'),
    (r'(?:(?:target|select) (?:the )?next ship|next target|(?:switch|change) targets?)', 'cible le vaisseau suivant'),
    (r'(?:target|select|lock|lock on) (?:to )?(?:the )?(?:highest|biggest|main|greatest) threat', 'cible la plus grosse menace'),
    (rf'(?:deploy|extend|draw) {_}{ARMES}|{_}{ARMES} (?:out|deployed)', 'sors les armes'),
    (rf'(?:retract|stow|put away|withdraw) {_}{ARMES}|put {_}{ARMES} away|{_}{ARMES} (?:in|away|retracted)', 'rentre les armes'),
    (rf'(?:enter|engage|start|activate|go (?:in)?to|go in|jump (?:in)?to) {SUPER}', 'passe en super navigation'),
    (rf'(?:exit|leave|quit|stop|disengage|drop (?:out )?(?:of|from)|get out of|drop out) ?{SUPER}', 'sors de super navigation'),
    (r'(?:balance|reset|equali[sz]e|even out) (?:the |my )?(?:power|energy|pips|distributor|power distribution)', 'equilibre l energie'),
    (r'(?:(?:launch|deploy|drop|fire|eject|release|use|pop) )?(?:a |the |one )?heat ?sinks?', 'lance un dissipateur'),
    (r'(?:(?:take|do|make|start|engage|begin|initiate) )?(?:the )?(?:next )?(?:hyperspace |hyper )?jump|hyperspace|jump to (?:the )?next(?: system| star)?|jump to hyperspace'
     r'|(?:engage|charge|start) (?:the )?(?:fsd|frame ?shift(?: drive)?|hyperdrive|hyperspace)', 'saut suivant'),
    (r'(?:cut|kill|stop) (?:the )?(?:throttle|engines?|thrust|thrusters|ship)|(?:full |all )?stop|come to a (?:full )?stop', 'vitesse a zero'),
    (r'(?:(?:switch|change|cycle|go) (?:to )?)?(?:the )?(?:next )?fire ?groups?|next group', 'groupe suivant'),
    (r'(?:target|select|lock|lock on) (?:to )?(?:the )?next (?:system|star|destination|waypoint|jump|stop)(?: (?:in|on) (?:the |my )?route)?', 'cible le systeme suivant'),
)]
ENERGIE = re.compile(r'(?:(?:put|send|give|set|divert|transfer) )?(?:(?:all|full|max|maximum|four) )?(?:the |my )?(?:(?:power|energy|pips|everything) )?(?:in ?to|to) (?:the |my )?(engines?|shields?|systems?|weapons?|guns?)')
CIBLE = {'e': 'tout aux moteurs', 's': 'tout aux boucliers', 'w': 'tout aux armes', 'g': 'tout aux armes'}
VITESSE = re.compile(r'(?:(?:set|go|put|change|reduce|increase|bring) )?(?:the |my )?(?:(?:throttle|speed|thrust|thrusters) )?(?:to |at )?(one hundred|a hundred|hundred|seventy five|fifty|full|max|maximum|half|three quarters?|zero)(?: percent)?(?: (?:throttle|speed|thrust))?')
NIVEAU = {'one hundred': 'cent', 'a hundred': 'cent', 'hundred': 'cent', 'full': 'cent', 'max': 'cent', 'maximum': 'cent', 'seventy five': 'soixante quinze',
          'three quarter': 'soixante quinze', 'three quarters': 'soixante quinze', 'fifty': 'cinquante', 'half': 'cinquante'}
CARTE = re.compile(r'(?:(open|show|display|bring up|pull up|go to|close|exit|leave|hide) )?(?:me )?(?:the |my )?(galaxy|galactic|system) map')
# well-formed orders, used to catch a slightly wrong transcription
TYPES = ['landing gear down', 'landing gear up', 'lower the landing gear', 'raise the landing gear', 'turn on the lights', 'turn off the lights', 'night vision on', 'night vision off', 'target the ship ahead', 'target the next enemy', 'target the highest threat', 'deploy weapons', 'retract weapons',
         'deploy hardpoints', 'retract hardpoints', 'power to engines', 'power to shields', 'power to weapons', 'balance power', 'launch a heat sink', 'heat sink', 'next jump',
         'enter supercruise', 'exit supercruise', 'cut the throttle', 'next fire group', 'open the galaxy map', 'open the system map', 'close the galaxy map', 'close the system map',
         'full throttle', 'throttle to one hundred percent', 'throttle to seventy five percent', 'throttle to fifty percent', 'target the next system']


def plat(t):
    t = re.sub(r'\b0\b', ' zero ', t.lower())
    for x, y in (('%', ' percent '), ('per cent', ' percent '), ('100', ' one hundred '), ('75', ' seventy five '), ('50', ' fifty '), ('fsd', ' fsd ')):
        t = t.replace(x, y)
    t = unicodedata.normalize('NFD', t).encode('ascii', 'ignore').decode()
    return re.sub(' +', ' ', re.sub('[^a-z ]+', ' ', t)).strip()


def exact(p):
    "French order for an already cleaned English sentence, or None."
    for r, fr in REGLES:
        if r.fullmatch(p):
            return fr
    if m := ENERGIE.fullmatch(p):
        return CIBLE[m[1][0]]
    if (m := VITESSE.fullmatch(p)) and re.search('throttle|speed|thrust|percent', p):
        return 'vitesse a zero' if m[1] == 'zero' else f'vitesse a {NIVEAU[m[1]]} pour cent'
    if m := CARTE.fullmatch(p):
        return f"{'ferme' if m[1] in ('close', 'exit', 'leave', 'hide') else 'ouvre'} la carte {'du systeme' if m[2] == 'system' else 'de la galaxie'}"
    return None


def canonique(t):
    "French order meant by an English sentence, or None when it is not an order."
    p = POLI.sub('', plat(t)).strip()
    if not p or len(p.split()) > 8 or QUESTION.search(p):
        return None
    if (r := exact(p)) or len(p) < 6:
        return r
    from difflib import SequenceMatcher as S
    L = sorted(((S(None, p.replace(' ', ''), x.replace(' ', '')).ratio(), x) for x in TYPES), reverse=True)
    other = next(s for s, x in L if exact(x) != exact(L[0][1]))  # best score among orders with a different effect
    return exact(L[0][1]) if L[0][0] >= .86 and L[0][0] - other >= .08 else None
