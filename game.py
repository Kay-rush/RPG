
"""
Text-Based RPG Engine

A simple text adventure game where players explore rooms,
move between locations, and interact with the game using
text-based commands.
"""

from parser import parse, parse_line, parse_with_target
from world import (
            START_ROOM, create_rooms, 
            describe_room, get_exit, 
            validate_rooms, add_room_item,
            remove_room_item, get_room_items,
            get_room_enemies
            )

from items import create_item, _item_match, has_many_items
from player import Player
from enemies import create_enemy


INTRO = 'WELCOME TO TEXT-BASED RPG ENGINE'

HELP_TEXT = '''Commands to use:
    look/l
    examine/x       Look around your current room
    
    attack/fight/ 
    kill/hit        Attack an enemy
    
    equip/wield/ 
    wear            Equips a weapon or armor 
    
    go/move         Move around to the next room
    quit/exit/q     End the game
    where           The room the player is
    map             All the rooms visited
    moves           Numbers of moves taken
    use             Use an item (weapon, key, armor, or consumables)
    get/take        Take an item from the current room
    drop            Drops an item in your current room
    stats           get you stats
    
    inv, i, or
       inventory    Checks the inventory 
    
    directions 
        north/n     Move north.
        south/s     Move south.
        east/e      Move east.
        west/w      Move west.
'''


class Game:
    """Manages the game state, player movement, room navigation, and execution of player commands."""
    def __init__(self) -> None:
        """Initializes a new game instance."""
        self.rooms = create_rooms()
        self.current_room = START_ROOM
        self.running = True
        self.player = Player()
        self.moves = 0
        self.visited_rooms = [self.current_room]
        self.enemies = {room_id: self.room_enemies(room) for room_id, room in self.rooms.items()}
        self.verbs = {
                    'look': self.do_look,
                    'go': self.do_go,
                    'help': self.do_help,
                    'quit': self.do_quit,
                    'where': self.do_where,
                    'moves': self.do_moves,
                    'map': self.do_map,
                    'take': self.do_take,
                    'drop': self.do_drop,
                    'use': self.do_use,
                    'inventory': self.do_inventory,
                    'attack': self.do_attack,
                    'stats': self.do_stats,
                    'equip': self.do_equip,
                    'unequip': self.do_unequip
                }

    def run(self) -> None:
        """Starts and manages the main game loop."""
        problems = validate_rooms(self.rooms)
        for room_id, room in self.rooms.items():
            for item in room.get("items", []):
                if create_item(item) is None:
                    problems.append(f"{room_id}: unknown item '{item}'.")
            for enemy in room.get("enemies", []):
                if create_enemy(enemy) is None:
                    problems.append(f"{room_id}: unknown enemy '{enemy}'.")
                    
        if problems:
            for problem in problems:
                print(problem)
            self.running = False
            return

        print(INTRO)
        print(self.do_look())

        while self.running:
            try:
                command = input('>>> ')
                if ";" in command:
                    command = parse_line(command)
                    if command is not None: 
                        for line in command:
                            if not line.strip():
                                continue
                            
                            if ' on ' in line or ' with ' in line: #Extra space to deal with items like onion
                                verb, noun, target = parse_with_target(line)
                                print(self.execute(verb, noun, target))
                            else:
                                verb, noun = parse(line)
                                print(self.execute(verb, noun))
                else:
                    if ' on ' in command or ' with ' in command:
                        verb, noun, target = parse_with_target(command)
                        print(self.execute(verb, noun, target))
                    else:
                        verb, noun = parse(command)
                        print(self.execute(verb, noun))

            except (EOFError, KeyboardInterrupt):
                print(self.do_quit())
            
            if self.check_win() is not None:
                print(self.check_win())
            
    
    def check_win(self):
        enemies = [enemy.name for enemy in self.enemies['garden']]
        if 'goblin' not in enemies and self.player.has_item("rusty key"):
            self.running = False
            return f"You Won"

    def execute(
        self,
        verb: str | None = None,
        noun: str | None = None,
        target: str | None = None
    ) -> str:
        """Executes a game command by dispatching it to the corresponding method."""
        if not verb:
            return "Type a command, or 'help'."

        if verb not in self.verbs:
            return f"I don't know how to {verb}."
        
        items_names, more_than = has_many_items(noun)
        if more_than:
            if noun not in items_names:
                return f"Which item {", ".join(items_names)}"

        return self.verbs[verb](noun, target)
    
    def room_enemies(self, room: dict) -> list:
        """Returns a list of live enemies in the current roon."""
        result = []
        for enemy in get_room_enemies(room):
            name = create_enemy(enemy)
            if name is not None:
                if name.is_alive():
                    result.append(name)
        return result
    
    def find_enemy(self, name: str | None = None):
        """find enemy in the current room and returns the enemy name."""
        if name is not None:
            for enemy in self.enemies[self.current_room]:
                if str(enemy) == name.lower().strip():
                    return enemy
        return None

    def do_look(self, name: str | None = None, target=None) -> str:
        """Returns a description of the player's current room."""
        if name is None:
            description = describe_room(self.rooms[self.current_room])
            if self.enemies[self.current_room]:
                enemies = [str(en) for en in self.enemies[self.current_room]]
                description += f"\nEnemies: {", ".join(enemies)}"
            return description

        item = create_item(name)
        enemy = create_enemy(name)
        
        if item is not None:
            if item.name in get_room_items(self.rooms[self.current_room]) or self.player.has_item(item.name):
                return item.description
        
        if enemy is not None:
            for enemy_name in self.enemies[self.current_room]:
                if enemy.name == enemy_name.name:
                    return enemy.description
            
        return f"You don't see a {name} here."
        

    def do_go(self, direction: str | None = None, target=None) -> str:
        """Moves the player in the specified direction if an exit exists."""
        if direction is None:
            return 'Go where?'

        room_id = get_exit(
            self.rooms[self.current_room],
            direction
        )

        if room_id is None:
            return "You can't go that way."
        
        self.current_room = room_id
        self.moves += 1

        if self.current_room not in self.visited_rooms:
            self.visited_rooms.append(self.current_room)

        return self.do_look()

    def do_help(self, noun=None, target=None) -> str:
        """Returns the help instructions containing available game commands and movement directions."""
        return HELP_TEXT.strip()

    def do_quit(self, noun=None, target=None) -> str:
        """Ends the current game session."""
        self.running = False
        return 'Goodbye.'

    def do_where(self, noun=None, target=None) -> str:
        """Returns the ID of the player's current room."""
        return self.current_room

    def do_moves(self, noun=None, target=None) -> str:
        """Returns the total number of successful movements made by the player."""
        return f'{self.moves}'

    def do_map(self, noun=None, target=None) -> str:
        """Returns all rooms visited during the game."""
        return " ".join(self.visited_rooms)
    
    def do_take(self, name: str | None = None, target=None) -> str:
        """Take a named item from the current room if it is available."""
        if name is None:
            return "Take what?"
        
        avail_items = get_room_items(self.rooms[self.current_room])
        
        item = create_item(name)
        if item is not None:
            if item.name in avail_items:
                remove_room_item(self.rooms[self.current_room], item.name)
                self.player.add_item(item)
            
                return f"You take the {item.name}."
        return f"You don't see a {name} here."

    def do_drop(self, name: str | None = None, target=None) -> str:
        """Drop a named carried item into the current room."""
        if name is None:
            return "Drop what?"
        
        name = _item_match(name)
        item = self.player.find_item(name)
        if item:
            add_room_item(self.rooms[self.current_room], item.name)
            self.player.remove_item(name)
            return f"You drop the {item.name}."
        return f"You aren't carrying a {name}."
        

    def do_inventory(self, noun=None, target=None):
        """Return a description of the player's inventory."""
        return self.player.describe_inventory()

    def do_use(self, name: str | None = None, target: str | None = None):
        """Use a named carried item and return the result."""
        if not name:
            return "Use what?"
        name = _item_match(name) #incase of  alias name (like the short  form of the name).
        item = self.player.find_item(name)
        if item:
            return item.use(self.player)
        return f"You aren't carrying a {name}."
    
    def do_attack(
        self, 
        enemy_name: str | None = None, 
        target: str | None = None
    ):
        """Attack the named enemy and return the result."""
        if enemy_name is None:
            return "Attack what?"
        
        enemy = self.find_enemy(enemy_name)
        
        result = []
        if enemy is not None:
            if target is not None:
                _weapon = create_item(target)
                if _weapon is not None:
                    if self.player.weapon == None and self.player.has_item(_weapon.name):
                        result.append(f"You have to equip {target} first to use.")
                    elif self.player.weapon == None and not self.player.has_item(_weapon.name):
                        result.append(f"You have to collect {_weapon.name} first.")
                    
            damage = max(1, self.player.attack_power() - enemy.defense)
            dealt = enemy.take_damage(damage)
        
            result.append(f"You hit the {enemy.name} for {dealt} damage.")
            
            if not enemy.is_alive():
                result.append(f"The {enemy.name} dies.")
                loot = enemy.loot
                if loot:
                    for item in loot:
                        add_room_item(self.rooms[self.current_room], item)
                    result.append(f"It drops: {", ".join(loot)}.")
                self.enemies[self.current_room].remove(enemy)
            else:
                damage_taken =  max(1, enemy.attack - self.player.defense_power())
                taken = self.player.take_damage(damage_taken)
                
                result.append(f"The {enemy.name} hits you for {taken} damage. (HP {self.player.hp}/{self.player.max_hp})")
                
            if not self.player.is_alive():
                result.append("You have died. Game over.")
                self.running = False
        
            return "\n".join(result)
        
        return f"You don't see a {enemy_name} here."


    def do_equip(self, noun: str | None = None, target=None):
        """Equip a weapon or a armor if in players inventory."""
        if noun is None or not noun:
            return "Equip what?"
        
        noun = _item_match(noun)
        item = self.player.find_item(noun)
        if item is None:
            return f"You aren't carrying a {noun}."
        
        return item.equip(self.player)

    def do_unequip(self, noun: str | None = None, target=None):
        """Unequip weapon or armor."""
        if noun is None or not noun.strip():
            return "Unequip what?"
        
        if noun not in ['weapon', 'armor']:
            return  f"You can only unequip your weapon or armor."   
        
        unequip = self.player.unequip(noun)
        if unequip is None:
            return f"You have no {noun} equipped."
        return f"You unequip the {unequip.name}."

    def do_stats(self, noun=None, target=None):
        return self.player.describe_stats()
    
