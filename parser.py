from string import punctuation

DIRECTIONS = ['north', 'south', 'east', 'west', 'up', 'down']
DIRECTIONS_ALIASES = {
          'n': 'north',
          's': 'south',
          'e': 'east',
          'w': 'west',
          'u': 'up',
          'd': 'down'
}
VERBS_ALIASES = {
     'l': 'look',
     'i': 'inventory',
     'h': 'help',
     'get': 'take',
     'move': 'go',
     'exit': 'quit',
     'q': 'quit',
     'inv': 'inventory',
     'examine': 'look',
     'x': 'look',
     'fight': 'attack',
     'hit': 'attack',
     'kill': 'attack',
     'wield': 'equip',
     'wear': 'equip',
}
ARTICALS = ('a', 'an', 'the')
VERB_PHRASES = {
    'pick up': 'take',
    'look at': 'look',
    'put down': 'drop'
}


def replacing(word):
    if word is None: return None
    for punct in punctuation:
        if punct in word:
            word = word.strip(punct)
    return word


def parse(text: str | None = None):
    """Return a tuple of verb and noun or None if the text is empty."""
    text = replacing(text)
    if text is None or not text.strip(): 
        return (None, None)

    text = text.lower().strip()
    texts = " ".join(text.split()) #Incase of any extra whitespace inside the command
    
    for phrase in VERB_PHRASES:
        if texts.startswith(phrase):
            text = texts.replace(phrase, VERB_PHRASES[phrase])
        
    words = text.split()

    verb = replacing(words[0])
    noun_lst = words[1:] 
    if noun_lst:
        if noun_lst[0]  in ARTICALS:
            noun_lst.remove(noun_lst[0])
            
    noun = replacing(" ".join(noun_lst)) or None

    if noun is None and (verb in DIRECTIONS or verb in DIRECTIONS_ALIASES):
        noun = DIRECTIONS_ALIASES.get(verb, verb)
        return ('go', noun)
    if verb is not None:
        verb = VERBS_ALIASES.get(verb, verb)
    if verb == "go" and noun:
        noun = DIRECTIONS_ALIASES.get(noun, noun)

    return (verb, noun)

def parse_line(text: str | None = None):
    """Returns a list of commands."""
    if text is None or not text.strip():
        return None

    commands = text.split(";")
    return commands


def parse_with_target(text: str | None = None):
    """Returns a tuple with verb, noun, and target."""
    if text is None or not text.strip():
        return (None, None, None)
    
    text = text.strip().lower()
    command = []
    
    if ' on ' in text:
        command = text.split(" on ")
    elif  ' with ' in text:
        command = text.split(" with ")
        
    verb, noun = parse(command[0])
    target = command[-1] 
    
    return (verb, noun, target)



