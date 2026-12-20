
"""tests.py - run with:  python tests.py"""
import contextlib
import io
from unittest import mock

results = []


def check(label, condition):
    """Record a test result and print its pass or fail status."""
    results.append(bool(condition))
    print("PASS" if condition else "FAIL", label)


def play(inputs, game=None):
    """Run a whole game with fake typing. Returns (game, everything printed)."""
    from game import Game
    game = game or Game()
    screen = io.StringIO()
    with mock.patch("builtins.input", side_effect=inputs):
        with contextlib.redirect_stdout(screen):
            game.run()
    return game, screen.getvalue()


def summary():
    """Print the total number of passed tests."""
    print(f"\n{sum(results)} / {len(results)} passed")

def test_part0():
    """Carry-over tests for the game you already have."""
    from game import Game, INTRO
    from parser import parse

    g = Game()
    check("0.1 do_go returns the new room text", "Hall" in g.do_go("north"))

    g, out = play(["look", "go north", "go east", "quit"])
    check("0.2 run() plays a whole session",
          g.running is False and g.current_room == "garden" and "Goodbye." in out)

    g, out = play(EOFError)
    check("0.3 end of input ends the game", g.running is False and "Goodbye." in out)

    g, out = play(KeyboardInterrupt)
    check("0.4 Ctrl+C ends the game", g.running is False and "Goodbye." in out)

    g, out = play(["", "   ", "dance", "quit"])
    check("0.5 blank and unknown lines are handled",
          "Type a command" in out and "I don't know how to dance." in out)

    broken = Game()
    broken.rooms["hall"]["exits"]["east"] = "gardn"
    g, out = play(["quit"], broken)
    check("0.6 a broken world is reported and the game does not start",
          "gardn" in out and INTRO not in out)

    g = Game()
    check("0.7 where at the start", g.do_where() == "cellar")
    g.do_go("north")
    check("0.8 where after moving", g.do_where() == "hall")

    g = Game()
    check("0.9 moves at the start", g.do_moves() == "0")
    g.do_go("north")
    g.do_go("south")
    check("0.10 moves after two moves", g.do_moves() == "2")

    g = Game()
    g.do_go("up")
    check("0.11 a failed move is not counted", g.do_moves() == "0")

    g = Game()
    first = g.do_map()
    g.do_go("north")
    g.do_go("south")
    g.do_go("north")
    check("0.12 map has no duplicates", first == "cellar" and g.do_map() == "cellar hall")

    a, b = Game(), Game()
    check("0.13 exit and q are aliases of quit",
          a.execute(*parse("exit")) == "Goodbye." and not a.running
          and b.execute(*parse("q")) == "Goodbye." and not b.running)

def test_items():
    """Test item creation and item types."""
    from items import (Item, Weapon, Armor, Consumable, Key, create_item)

    key = create_item("rusty key")
    sword = create_item("wooden sword")
    vest = create_item("leather vest")
    potion = create_item("healing potion")

    check("1.1 rusty key is a Key", isinstance(key, Key))
    check("1.2 wooden sword is a Weapon with damage 3",
          isinstance(sword, Weapon) and sword.damage == 3)
    check("1.3 leather vest is Armor with defense 1",
          isinstance(vest, Armor) and vest.defense == 1)
    check("1.4 healing potion is a Consumable that heals 20",
          isinstance(potion, Consumable) and potion.heal_amount == 20)
    check("1.5 every kind is also an Item",
          all(isinstance(x, Item) for x in (key, sword, vest, potion)))
    check("1.6 unknown name gives None", create_item("unicorn") is None)

    spaced = create_item("  Rusty KEY ")
    check("1.7 case and spaces are ignored; name is stored lowercase",
          isinstance(spaced, Key) and spaced.name == "rusty key")
    check("1.8 each call makes a new object",
          create_item("rusty key") is not create_item("rusty key"))
    check("1.9 str(item) is its name", str(sword) == sword.name == "wooden sword")
    check("1.10 None and empty string give None",
          create_item("") is None and create_item(None) is None)

def test_player():
    """Test player health and inventory behavior."""
    from items import create_item
    from player import Player

    p = Player()
    check("2.1 starts with 30/30 hp and nothing carried",
          p.hp == 30 and p.max_hp == 30 and p.inventory == [])

    a, b = Player(), Player()
    a.add_item(create_item("rusty key"))
    check("2.2 two players do not share an inventory", b.inventory == [])

    p = Player()
    p.add_item(create_item("rusty key"))
    check("2.3 has_item is True for a carried item", p.has_item("rusty key") is True)
    check("2.4 has_item is False otherwise", p.has_item("wooden sword") is False)
    check("2.5 has_item ignores case", p.has_item("RUSTY KEY") is True)

    removed = p.remove_item("rusty key")
    check("2.6 remove_item returns the item and empties the list",
          removed is not None and removed.name == "rusty key" and p.inventory == [])

    p = Player()
    p.add_item(create_item("rusty key"))
    check("2.7 removing something you do not have gives None",
          p.remove_item("wooden sword") is None and len(p.inventory) == 1)

    p = Player()
    p.add_item(create_item("healing potion"))
    p.add_item(create_item("healing potion"))
    p.remove_item("healing potion")
    check("2.8 removing one of two duplicates leaves one",
          len(p.inventory) == 1 and p.has_item("healing potion"))

    p = Player()
    p.add_item(create_item("rusty key"))
    check("2.9 find_item returns the very same object",
          p.find_item("rusty key") is p.inventory[0] and p.find_item("nope") is None)

    p = Player()
    p.hp = 10
    got = p.heal(20)
    check("2.10 heal below the cap", got == 20 and p.hp == 30)

    p = Player()
    p.hp = 25
    got = p.heal(20)
    check("2.11 heal is capped at max_hp and returns what was healed",
          got == 5 and p.hp == 30)

    p = Player()
    got = p.heal(20)
    check("2.12 heal at full health does nothing", got == 0 and p.hp == 30)

    p = Player()
    check("2.13 empty inventory text",
          p.describe_inventory() == "You are not carrying anything.")
    p.add_item(create_item("rusty key"))
    p.add_item(create_item("wooden sword"))
    check("2.14 inventory text lists items in pickup order",
          p.describe_inventory() == "You are carrying: rusty key, wooden sword")

def test_use():
    """Test using all catalog item types."""
    from items import create_item
    from player import Player

    p = Player()
    p.hp = 10
    p.add_item(create_item("healing potion"))
    text = p.find_item("healing potion").use(p)
    check("3.1 potion heals and says how much",
          text == "You use the healing potion and recover 20 HP." and p.hp == 30)

    p = Player()
    p.hp = 25
    p.add_item(create_item("healing potion"))
    text = p.find_item("healing potion").use(p)
    check("3.2 potion reports only what was really healed",
          text == "You use the healing potion and recover 5 HP." and p.hp == 30)

    p = Player()
    p.hp = 10
    p.add_item(create_item("healing potion"))
    p.find_item("healing potion").use(p)
    check("3.3 a used potion is gone", p.has_item("healing potion") is False)

    p = Player()
    p.add_item(create_item("healing potion"))
    text = p.find_item("healing potion").use(p)
    check("3.4 at full health the potion is kept",
          text == "You are already at full health." and p.has_item("healing potion"))

    p = Player()
    p.hp = 12
    key = create_item("rusty key")
    p.add_item(key)
    check("3.5 a key does nothing yet and stays",
          key.use(p) == "There is nothing to unlock here."
          and p.hp == 12 and p.has_item("rusty key"))

    p = Player()
    check("3.6 a weapon cannot be used",
          create_item("wooden sword").use(p) == "You can't use the wooden sword.")
    check("3.7 armor cannot be used",
          create_item("leather vest").use(p) == "You can't use the leather vest.")

    from items import ITEM_CATALOG
    check("3.8 use returns a string for every catalog item",
          all(isinstance(create_item(n).use(Player()), str) for n in ITEM_CATALOG))

def test_parser():
    """Test command parsing, aliases, and empty input."""
    from parser import parse

    rows = [
        ("inv", ("inventory", None)),
        ("examine key", ("look", "key")),
        ("x key", ("look", "key")),
        ("drop rusty key", ("drop", "rusty key")),
        ("use healing potion", ("use", "healing potion")),
        ("north", ("go", "north")),
        ("n", ("go", "north")),
        ("South", ("go", "south")),
        ("  E  ", ("go", "east")),
        ("w", ("go", "west")),
        # go and move
        ("go north", ("go", "north")),
        ("go n", ("go", "north")),
        ("GO   North", ("go", "north")),
        ("move north", ("go", "north")),
        ("move w", ("go", "west")),
        # look
        ("look", ("look", None)),
        ("l", ("look", None)),
        ("  LOOK  ", ("look", None)),
        # take and get
        ("take rusty key", ("take", "rusty key")),
        ("get key", ("take", "key")),
        ("get  the   old   map", ("take", "old map")), #remove articals
        # other known words
        ("i", ("inventory", None)),
        ("inventory", ("inventory", None)),
        ("h", ("help", None)),
        ("help", ("help", None)),
        ("quit", ("quit", None)),
        # unknown verbs pass through
        ("dance", ("dance", None)),
        ("dance wildly", ("dance", "wildly")),
        # empty and odd input
        ("", (None, None)),
        ("     ", (None, None)),
        (None, (None, None)),
        ("go", ("go", None)),
        ("take", ("take", None)),
        ("\tgo\tn\n", ("go", "north")),
        # shortcuts must NOT be expanded where they should not be
        ("look n", ("look", "n")),
        ("take e", ("take", "e")),
        ("go up", ("go", "up")),
        ("n n", ("n", "n")),
        ("123", ("123", None)),
        ("!!!", (None, None)),
    ]
    for text, expected in rows:
        check(f"4. parse({text!r})", parse(text) == expected)

def test_world():
    """Test room creation, exits, items, and world validation."""
    import world
    from world import create_rooms, START_ROOM, get_exit, describe_room,  validate_rooms

    rooms = world.create_rooms()
    check("5.1 hall holds a sword and a vest",
          world.get_room_items(rooms["hall"]) == ["wooden sword", "leather vest"])

    got = world.get_room_items(rooms["hall"])
    got.append("junk")
    check("5.2 get_room_items returns a copy", "junk" not in rooms["hall"]["items"])

    plain = {"name": "X", "description": "d", "exits": {}}
    check("5.3 a room with no 'items' key gives []", world.get_room_items(plain) == [])

    world.add_room_item(rooms["cellar"], "rusty key")
    check("5.4 add_room_item adds", "rusty key" in rooms["cellar"]["items"])

    rooms = world.create_rooms()
    ok = world.remove_room_item(rooms["hall"], "wooden sword")
    check("5.5 remove_room_item removes and returns True",
          ok is True and "wooden sword" not in rooms["hall"]["items"])

    before = list(rooms["hall"]["items"])
    ok = world.remove_room_item(rooms["hall"], "unicorn")
    check("5.6 removing a missing item returns False and changes nothing",
          ok is False and rooms["hall"]["items"] == before)

    rooms = world.create_rooms()
    check("5.7 describe_room shows an Items line",
          "Items: wooden sword, leather vest" in world.describe_room(rooms["hall"]))

    bare = {"name": "Bare", "description": "Nothing.", "exits": {"north": "x"}}
    check("5.8 no Items line when the room is empty",
          "Items:" not in world.describe_room(bare))
    check("5.9 Exits is still the last line",
          world.describe_room(rooms["hall"]).splitlines()[-1] == "Exits: east, south")

    one, two = world.create_rooms(), world.create_rooms()
    world.remove_room_item(one["hall"], "wooden sword")
    check("5.10 each create_rooms() call has its own lists",
          "wooden sword" in two["hall"]["items"])

    check("5.11 the world is still valid", world.validate_rooms(world.create_rooms()) == [])

    rooms = create_rooms()

    # 1-7: the real world, room by room
    check("1 start room exists", START_ROOM in rooms)
    check("2 cellar north -> hall", get_exit(rooms["cellar"], "north") == "hall")
    check("3 hall south -> cellar", get_exit(rooms["hall"], "south") == "cellar")
    check("4 hall east -> garden", get_exit(rooms["hall"], "east") == "garden")
    check("5 garden west -> hall", get_exit(rooms["garden"], "west") == "hall")
    check("6 cellar up -> None", get_exit(rooms["cellar"], "up") is None)
    check("7 cellar south -> None", get_exit(rooms["cellar"], "south") is None)

    # 8-9: describe_room
    text = describe_room(rooms["hall"])
    check("8 exits line is sorted", "Exits: east, south" in text)
    check("9 name and description appear",
          rooms["hall"]["name"] in text and rooms["hall"]["description"] in text)

    # 10: the real world is consistent
    check("10 validate_rooms finds no problems", validate_rooms(create_rooms()) == [])

    # 11: create_rooms gives a fresh copy every time
    first = create_rooms()
    second = create_rooms()
    first["hall"]["exits"].pop("south")
    check("11 two calls give separate worlds", "south" in second["hall"]["exits"])

    # 12-14: hand-made worlds, so the real one stays correct
    typo_world = {
        "a": {"name": "A", "description": "x", "exits": {"north": "nowhere"}},
    }
    check("12 unknown room is reported", validate_rooms(typo_world) != [])

    one_way = {
        "a": {"name": "A", "description": "x", "exits": {"north": "b"}},
        "b": {"name": "B", "description": "y", "exits": {}},
    }
    check("13 one-way door is reported", validate_rooms(one_way) != [])

    empty_room = {"name": "Empty", "description": "Nothing here.", "exits": {}}
    check("14 room with no exits says none",
          describe_room(empty_room).endswith("Exits: none"))

    # 15: every problem is reported, not just the first one in a room
    two_typos = {
        "a": {"name": "A", "description": "x",
              "exits": {"north": "nowhere", "east": "also_nowhere"}},
    }
    check("15 both typos in one room are reported", len(validate_rooms(two_typos)) == 2)


def test_game():
    """Test game commands and state behavior."""
    from game import Game, START_ROOM
    from items import create_item
    from parser import parse

    g = Game()
    check("6.1 a new game has an empty inventory", g.player.inventory == [])

    g = Game()
    text = g.do_take("rusty key")
    check("6.2 taking what is not here",
          text == "You don't see a rusty key here." and g.player.inventory == [])

    g = Game()
    text = g.do_take("healing potion")
    check("6.3 taking an item moves it from the room to the player",
          text == "You take the healing potion." and g.player.has_item("healing potion")
          and "healing potion" not in g.rooms["cellar"]["items"])

    check("6.4 take with no noun", Game().do_take(None) == "Take what?")

    g = Game()
    before = "Items: healing potion" in g.do_look()
    g.do_take("healing potion")
    check("6.5 look no longer lists a taken item",
          before and "Items:" not in g.do_look())

    g = Game()
    g.do_take("healing potion")
    text = g.do_drop("healing potion")
    check("6.6 dropping puts the item in the room",
          text == "You drop the healing potion."
          and "healing potion" in g.rooms["cellar"]["items"] and g.player.inventory == [])

    check("6.7 dropping what you do not carry",
          Game().do_drop("rusty key") == "You aren't carrying a rusty key.")
    check("6.8 drop with no noun", Game().do_drop(None) == "Drop what?")

    g = Game()
    empty = g.do_inventory()
    g.do_take("healing potion")
    check("6.9 inventory command",
          empty == "You are not carrying anything."
          and g.do_inventory() == "You are carrying: healing potion")

    g = Game()
    g.do_take("healing potion")
    text = g.do_use("healing potion")
    check("6.10 using a potion at full health keeps it",
          text == "You are already at full health." and g.player.has_item("healing potion"))

    g = Game()
    g.do_take("healing potion")
    g.player.hp = 10
    text = g.do_use("healing potion")
    check("6.11 using a potion heals and consumes it",
          text == "You use the healing potion and recover 20 HP."
          and g.player.hp == 30 and not g.player.has_item("healing potion"))

    check("6.12 using what you do not carry",
          Game().do_use("healing potion") == "You aren't carrying a healing potion.")
    check("6.13 use with no noun", Game().do_use(None) == "Use what?")

    g = Game()
    check("6.14 look at an item in the room shows its description",
          g.execute("look", "healing potion") == create_item("healing potion").description)

    g = Game()
    g.do_go("north")
    g.do_take("wooden sword")
    g.do_go("south")
    check("6.15 look at an item you carry (it is not in this room)",
          g.execute("look", "wooden sword") == create_item("wooden sword").description)

    check("6.16 look at something that is not here",
          Game().execute("look", "rusty key") == "You don't see a rusty key here.")

    g = Game()
    g.do_take("healing potion")
    g.do_go("north")
    g.do_drop("healing potion")
    check("6.17 an item dropped in another room stays there",
          "healing potion" in g.rooms["hall"]["items"]
          and "healing potion" not in g.rooms["cellar"]["items"])

    a, b = Game(), Game()
    a.do_take("healing potion")
    check("6.18 two games do not share rooms or players",
          "healing potion" in b.rooms["cellar"]["items"] and b.player.inventory == [])

    g, out = play(["take healing potion", "inventory", "quit"])
    check("6.19 take and inventory work through run()",
          "You take the healing potion." in out
          and "You are carrying: healing potion" in out)

    verb, noun = parse("get healing potion")
    check("6.20 'get' still works as an alias of take",
          Game().execute(verb, noun) == "You take the healing potion.")

    check("6.21 look at an unknown thing (replaces your old 'can't look' message)",
          Game().execute("look", "key") == "You don't see a key here.")

    # 1 Test initial game state
    game1 = Game()
    check(
        'Check current room:',
        game1.current_room == START_ROOM and game1.running is True
    )

    # 2 Test do_look in a new Game
    game2 = Game()
    check('Cellar in do_look:', 'Cellar' in game2.do_look())

    # 3 Test do_go
    game3 = Game()
    check(
        'Check do_go:',
        'Hall'  in game3.do_go('north')
        and game3.current_room == 'hall'
    )

    # 4 Test do_go('up')
    game4 = Game()
    test_4_result = game4.do_go('up')
    check(
        'Going up:',
        game4.current_room == START_ROOM
        and test_4_result == "You can't go that way."
    )

    # 5 Test two do_go calls
    game5 = Game()
    game5.do_go('north')
    game5.do_go('south')
    check(
        'Checking two movements:',
        'Cellar' in game5.do_look()
    )

    # 6 Test moving in an unknown direction
    game6 = Game()
    test_6_result = game6.do_go('east')
    check(
        'Going in an unknown direction:',
        game6.current_room == START_ROOM
        and test_6_result == "You can't go that way."
    )

    # 7 Test moving around
    game7 = Game()
    game7.do_go('north')
    game7.do_go('south')
    check(
        'Checking movement functions:',
        game7.current_room == START_ROOM
    )

    # 8-14 Test executing commands
    game8 = Game()
    test_8_result = game8.execute('go', None)
    check('Go with no direction:', test_8_result == 'Go where?')

    game9 = Game()
    test_9_result = game9.execute(None, None)
    check(
        'Testing None values:',
        test_9_result == "Type a command, or 'help'."
    )

    game10 = Game()
    test_10_result = game10.execute('dance', None)
    check(
        'Testing unknown action:',
        test_10_result == "I don't know how to dance."
    )

    game11 = Game()
    test_11_result = game11.execute('quit', None)
    check(
        'Testing game ending:',
        test_11_result == 'Goodbye.' and game11.running is False
    )

    game13 = Game()
    test_13_result = game13.execute('help', None)
    check(
        'Testing help command:',
        'look' in test_13_result
        and 'go' in test_13_result
        and 'quit' in test_13_result
    )

    # 14 Test two independent game instances
    game_a = Game()
    game_b = Game()

    game_a.do_go("north")

    check(
        'Testing two games:',
        game_a.current_room != START_ROOM
        and game_b.current_room == START_ROOM
    )

    # 15 Test loop inputs
    game15 = Game()
    test_15_result = []

    for command in ['look', 'go north', 'go east', 'quit']:
        verb, noun = parse(command)
        test_15_result.append(game15.execute(verb, noun))

    check(
        'Loop checking:',
        'Goodbye.' in test_15_result
        and game15.current_room == 'garden'
    )

    # Test blank inputs and unknown commands
    game17 = Game()
    test_17_result = ''

    for command in [' ', 'dance', 'quit']:
        verb, noun = parse(command)
        test_17_result += game17.execute(verb, noun)

    check(
        'Input with blank spaces and blank line:',
        'Type a command' in test_17_result
        and "I don't know how to dance." in test_17_result
    )

    # Display test results
if __name__ == "__main__":
    test_part0()
    # Add each line below as you finish that part:
    test_items()
    test_player()
    test_use()
    test_parser()
    test_world()
    test_game()
    summary()
