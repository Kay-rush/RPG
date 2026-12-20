
START_ROOM = 'cellar'
OPPOSITES = {
    'north': 'south',
    'south': 'north',
    'east': 'west',
    'west': 'east',
    'up': 'down',
    'down': 'up'
}


def create_rooms() -> dict:
    '''Return a dict with all the three rooms every time its called'''
    world = {
        'cellar': {
            'name': 'Cellar',
            'description': 'A dark room with some wine in it and staircase leading up.',
            'items': ['healing potion'],
            'exits': {
                'north': 'hall'
            }
        },
        'hall': {
            'name': 'Hall',
            'description': 'A bright Hallway with a staircase leading down.',
            'items': ['wooden sword', 'leather vest'],
            'enemies': ['rat'],
            'exits': {
                'south': 'cellar',
                'east': 'garden'
            }
        },
        'garden': {
            'name': 'Garden',
            'description': 'Surrounded by plants.',
            'items': ['rusty key'],
            'enemies': ['goblin'],
            'exits': {
                'west': 'hall'
            }
        }
    }
    
    return world

def get_exit(room: dict, direction: str) -> (str | None):
    '''Returns the id of the room in the given direction or None if not found'''
    room_exit = room.get('exits')
    if room_exit is not None:
        return room_exit.get(direction)
    return None

def get_room_items(room: dict) -> list:
    """Return a copy of the room's item names."""
    return list(room.get('items', []))
    
def add_room_item(room: dict, name: str):
    """Add an item name to a room."""
    room.setdefault("items", [])
    room_items = room.get('items', [])
    room_items.append(name)

def remove_room_item(room: dict, name: str) -> bool:
    """Remove an item from a room and report whether it was removed."""
    if name in get_room_items(room):
        room['items'].remove(name)
        return  True
    return False

def get_room_enemies(room: dict) -> list:
    return list(room.get("enemies", []))

    
def describe_room(room: dict) -> str:
    '''Returns detailed description of room'''
    name = room.get('name')
    description = room.get('description')
    room_exit = room.get('exits')
    items =  get_room_items(room)
    exits = None
    
    if room_exit:
        exits = ", ".join(sorted(list(room_exit)))
    else:
        exits = 'none'
    
    if items:
        items = ", ".join(items)
        return f'{name}\n{description}\nItems: {items}\nExits: {exits}'
    return f'{name}\n{description}\nExits: {exits}'
    

def validate_rooms(rooms: dict)-> list:
    '''Returns list. Checks the whole world Collects every problem in list of readable strings'''
    problems = []
    
    for room_id, room in rooms.items():
        for exits in room.get("exits", []):
            lead_room = rooms[room_id]['exits'][exits]
            if lead_room not in rooms:
                problems.append(f"{room_id}: exit '{exits}' leads to unknown room '{lead_room}.'")
                continue
            
            if exits not in OPPOSITES:
                problems.append(f"{room_id}: unknown exit '{exits}'.")
            else:
                way_back = OPPOSITES.get(exits)
                target = rooms[lead_room]['exits'].get(way_back)
                if target != room_id:
                    problems.append(f"{room_id}: exit '{exits}' to '{lead_room}' has no way back.")
    return problems

