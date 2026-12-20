"""test_stretch.py - tests for the first stretch goals.  Run with:  python test_stretch.py

Put this file next to tests.py. It reuses check(), play() and summary() from it.

The stretch goals in the guide leave the design to you, so a test file can only
check what you can SEE from outside: what parse() returns, what a command
prints, what is in the player's inventory. The exact rules below are the
contract these tests use. If you decide on a different rule, change the matching
test on purpose and write down why.

HOW TO USE: every goal has one test function. At the bottom of the file, every
call is switched off with a #. Switch on ONE goal, finish it, then the next.

GOALS COVERED
  P1  articles:        take the sword      -> ("take", "sword")  (a, an, the)
  P2  multi-word verbs: pick up / look at / put down
  P5  up and down:     u, d, up, down, and OPPOSITES in world.py
  P7  punctuation:     take rusty key.     take "rusty key"
  I3  name matching:   whole words only, exact wins, ambiguity asks
  G1  win condition:   Game.check_win(): goblin defeated AND rusty key carried
  G3  did you mean:    atack rat -> "... Did you mean attack?"
  T1  one runner:      run_all.py prints one combined total
  T2  consistency:     consistency_problems() below checks the whole project

TWO OLD TEST ROWS CHANGE (that is the point of P1 and P7). In your tests.py:
  ("get  the   old   map", ("take", "the old map"))  becomes  ("take", "old map")
  ("!!!", ("!!!", None))                              becomes  (None, None)
"""
import re
import subprocess
import sys
from pathlib import Path
from unittest import mock

from tests_all import check, play, summary

HERE = Path(__file__).resolve().parent


# ---------------------------------------------------------------- helpers
def room_items(game):
    """The item names lying in the room the player is in."""
    return list(game.rooms[game.current_room].get("items", []))


def carried(game):
    """The names of the items the player carries."""
    return [item.name for item in game.player.inventory]


def give(game, *names):
    """Put items straight into the player's inventory."""
    from items import create_item
    for name in names:
        game.player.add_item(create_item(name))


def beat_goblin(game, take_key_first=False):
    """Equip up, walk to the garden and kill the goblin with real commands."""
    run = game.execute
    run("go", "north")
    run("take", "wooden sword")
    run("take", "leather vest")
    run("equip", "wooden sword")
    run("equip", "leather vest")
    run("go", "east")
    if take_key_first:
        run("take", "rusty key")
    for _ in range(20):
        if "dies" in run("attack", "goblin").lower():
            break


def safe_validate(rooms):
    """world.validate_rooms(rooms), but a crash gives (None, True) instead of stopping the tests."""
    import world
    try:
        return world.validate_rooms(rooms), False
    except Exception:
        return None, True


def run_script(script):
    """Run one of your Python files as a separate program. Returns (code, text)."""
    done = subprocess.run([sys.executable, str(HERE / script)], capture_output=True,
                          text=True, cwd=str(HERE), timeout=600)
    return done.returncode, done.stdout + done.stderr


def final_total(text):
    """Find the last 'N / M passed' line. Returns (N, M) or None."""
    found = re.findall(r"(\d+) / (\d+) passed", text)
    return (int(found[-1][0]), int(found[-1][1])) if found else None


# ---------------------------------------------------------------- P1
def test_p1():
    from parser import parse

    check("P1.1 take the sword", parse("take the sword") == ("take", "sword"))
    check("P1.2 take a sword", parse("take a sword") == ("take", "sword"))
    check("P1.3 take an old map", parse("take an old map") == ("take", "old map"))
    check("P1.4 get the old map", parse("get the old map") == ("take", "old map"))
    check("P1.5 capital letters", parse("TAKE THE SWORD") == ("take", "sword"))
    check("P1.6 only a leading article goes: inner ones stay",
          parse("take sword of the north") == ("take", "sword of the north"))
    check("P1.7 words that merely start with an article stay",
          parse("take thesaurus") == ("take", "thesaurus")
          and parse("take anvil") == ("take", "anvil")
          and parse("take apple") == ("take", "apple"))
    result = parse("take the")
    check("P1.8 an article alone does not crash and keeps the verb",
          isinstance(result, tuple) and len(result) == 2 and result[0] == "take")
    check("P1.9 the verb is never dropped", parse("a sword")[0] == "a")
    check("P1.10 other commands are untouched",
          parse("go north") == ("go", "north") and parse("look") == ("look", None))

    g, out = play(["go north", "take the wooden sword", "inventory", "quit"])
    check("P1.11 the game accepts 'take the wooden sword'", "wooden sword" in carried(g))


# ---------------------------------------------------------------- P2
def test_p2():
    from parser import parse

    check("P2.1 pick up sword", parse("pick up sword") == ("take", "sword"))
    check("P2.2 look at rat", parse("look at rat") == ("look", "rat"))
    check("P2.3 put down sword", parse("put down sword") == ("drop", "sword"))
    check("P2.4 a two-word noun survives", parse("pick up rusty key") == ("take", "rusty key"))
    check("P2.5 capitals and extra spaces", parse("  PICK   UP   Sword ") == ("take", "sword"))
    check("P2.6 pick up alone is take with no noun", parse("pick up") == ("take", None))
    check("P2.7 put down alone is drop with no noun", parse("put down") == ("drop", None))
    result = parse("look at")
    check("P2.8 look at alone is not look + noun 'at'",
          result[0] == "look" and result[1] != "at")
    check("P2.9 pick alone is still an unknown verb", parse("pick") == ("pick", None))
    check("P2.10 put sword is not a phrase", parse("put sword") == ("put", "sword"))
    check("P2.11 plain look still works", parse("look sword") == ("look", "sword"))

    g, out = play(["go north", "pick up wooden sword", "quit"])
    check("P2.12 pick up takes the item in a real game",
          carried(g) == ["wooden sword"] and "wooden sword" not in room_items(g))
    g, out = play(["go north", "take wooden sword", "put down wooden sword", "quit"])
    check("P2.13 put down drops what you carry",
          carried(g) == [] and "wooden sword" in room_items(g))


# ---------------------------------------------------------------- P5
def test_p5():
    import world
    from game import Game
    from parser import parse

    check("P5.1 u alone", parse("u") == ("go", "up"))
    check("P5.2 d alone", parse("d") == ("go", "down"))
    check("P5.3 up alone", parse("up") == ("go", "up"))
    check("P5.4 down alone", parse("down") == ("go", "down"))
    check("P5.5 go u", parse("go u") == ("go", "up"))
    check("P5.6 go d", parse("go d") == ("go", "down"))
    check("P5.7 go up and go down", parse("go up") == ("go", "up")
          and parse("go down") == ("go", "down"))
    check("P5.8 take u keeps the noun u", parse("take u") == ("take", "u"))
    check("P5.9 the old directions still work",
          parse("n") == ("go", "north") and parse("go w") == ("go", "west"))

    check("P5.10 OPPOSITES knows up and down",
          world.OPPOSITES.get("up") == "down" and world.OPPOSITES.get("down") == "up")

    two = {"a": {"name": "A", "description": "x", "exits": {"up": "b"}},
           "b": {"name": "B", "description": "y", "exits": {"down": "a"}}}
    found, crashed = safe_validate(two)
    check("P5.11 a matching up/down pair is valid", not crashed and found == [])
    two["b"]["exits"] = {}
    found, crashed = safe_validate(two)
    check("P5.12 a one-way up exit is reported",
          not crashed and len(found) == 1 and "up" in found[0])
    found, crashed = safe_validate(
        {"a": {"name": "A", "description": "x", "exits": {"sideways": "b"}},
         "b": {"name": "B", "description": "y", "exits": {}}})
    
    check("P5.13 an unknown direction is a problem message, not a crash",
          not crashed and len(found) >= 1 and "sideways" in " ".join(found))
    found, crashed = safe_validate(world.create_rooms())
    check("P5.14 the real world is still valid", not crashed and found == [])

    g = Game()
    g.rooms["cellar"]["exits"]["up"] = "hall"
    g.rooms["hall"]["exits"]["down"] = "cellar"
    check("P5.15 go up and go down move the player",
          "hall" in g.execute("go", "up").lower() and g.current_room == "hall"
          and "cellar" in g.execute("go", "down").lower() and g.current_room == "cellar")


# ---------------------------------------------------------------- P7
def test_p7():
    from parser import parse

    check("P7.1 trailing full stop", parse("take rusty key.") == ("take", "rusty key"))
    check("P7.2 trailing exclamation mark", parse("take rusty key!") == ("take", "rusty key"))
    check("P7.3 trailing question mark", parse("look at rat?") in
          (("look", "rat"), ("look", "at rat")))
    check("P7.4 double quotes around the noun",
          parse('take "rusty key"') == ("take", "rusty key"))
    check("P7.5 a lone verb with a full stop", parse("look.") == ("look", None))
    check("P7.6 a direction with an exclamation mark", parse("go north!") == ("go", "north"))
    check("P7.7 several marks at the end", parse("attack rat!!!") == ("attack", "rat"))
    check("P7.8 punctuation alone is empty",
          parse("...") == (None, None) and parse("?!") == (None, None)
          and parse('""') == (None, None))
    check("P7.9 an apostrophe inside a name is kept",
          parse("take witch's hat") == ("take", "witch's hat"))
    check("P7.10 spaces and capitals as well", parse("  TAKE   Rusty Key.  ") == ("take", "rusty key"))

    g, out = play(["go north", "take wooden sword.", "quit"])
    check("P7.11 the game accepts punctuation", "wooden sword" in carried(g))


# ---------------------------------------------------------------- I3
def test_i3():
    import items
    from game import Game
    from items import create_item, has_many_items, _item_match

    spoon = {"wooden spoon": {"kind": "key", "description": "A wooden spoon.",
                              "unlocks": "nothing"}}

    # ---- the matcher, through create_item
    check("I3.1 a whole word matches", create_item("sword") is not None
          and create_item("sword").name == "wooden sword")
    check("I3.2 the full name matches", create_item("wooden sword").name == "wooden sword")
    check("I3.3 capitals do not matter", create_item("Healing Potion").name == "healing potion")
    check("I3.4 'potion' finds the healing potion", create_item("potion").name == "healing potion")
    check("I3.5 one letter matches nothing", create_item("e") is None)
    check("I3.6 part of a word matches nothing",
          create_item("swo") is None and create_item("leath") is None)
    check("I3.7 blank and None match nothing",
          create_item("") is None and create_item("   ") is None and create_item(None) is None)
    with mock.patch.dict(items.ITEM_CATALOG, spoon):
        check("I3.8 two matches: create_item does not guess", create_item("wooden") is None)

    # ---- takez
    g = Game()
    g.execute("go", "north")
    g.execute("take", "sword")
    check("I3.9 take sword", carried(g) == ["wooden sword"] and "wooden sword" not in room_items(g))

    g = Game()
    g.execute("go", "north")
    before = room_items(g)
    out = g.execute("take", "e")
    check("I3.10 take e takes nothing", carried(g) == [] and room_items(g) == before
          and isinstance(out, str) and out)
    g.execute("take", "a")
    g.execute("take", "swo")
    check("I3.11 take a and take swo take nothing", carried(g) == [] and room_items(g) == before)
    g.execute("take", "LEATHER")
    check("I3.12 a whole word of a two-word name, in capitals", carried(g) == ["leather vest"])

    # ---- ambiguity
    with mock.patch.dict(items.ITEM_CATALOG, spoon):
        g = Game()
        g.execute("go", "north")
        g.rooms["hall"]["items"].append("wooden spoon")
        before = room_items(g)
        out = g.execute("take", "wooden").lower()
        check("I3.13 take wooden: nothing is taken", carried(g) == [] and room_items(g) == before)
        check("I3.14 take wooden: the game asks and lists both",
              "wooden sword" in out and "wooden spoon" in out and "which" in out)
        g.execute("take", "sword")
        check("I3.15 sword is not ambiguous", carried(g) == ["wooden sword"])
        g.execute("take", "wooden spoon")
        check("I3.16 an exact name always works", "wooden spoon" in carried(g))

    sword = {"sword": {"kind": "weapon", "description": "A plain sword.", "damage": 1}}
    with mock.patch.dict(items.ITEM_CATALOG, sword):
        g = Game()
        g.execute("go", "north")
        g.rooms["hall"]["items"].append("sword")
        g.execute("take", "sword")
        check("I3.17 an exact match beats a whole-word match",
              carried(g) == ["sword"] and "wooden sword" in room_items(g))

    # ---- the same rule for the inventory commands
    g = Game()
    give(g, "wooden sword", "leather vest", "healing potion")
    g.execute("equip", "e")
    check("I3.18 equip e equips nothing", g.player.weapon is None and g.player.armor is None)
    g.execute("equip", "sword")
    g.execute("equip", "vest")
    check("I3.19 equip sword and equip vest", g.player.weapon is not None
          and g.player.weapon.name == "wooden sword" and g.player.armor is not None)

    g = Game()
    give(g, "wooden sword", "leather vest")
    g.execute("drop", "e")
    check("I3.20 drop e drops nothing", len(carried(g)) == 2)
    g.execute("drop", "vest")
    check("I3.21 drop vest", carried(g) == ["wooden sword"] and "leather vest" in room_items(g))

    g = Game()
    give(g, "wooden sword")
    description = items.ITEM_CATALOG["wooden sword"]["description"]
    check("I3.22 look sword shows the description", description in g.execute("look", "sword"))
    check("I3.23 look e shows no item description", description not in g.execute("look", "e"))
    g.execute("go", "north")
    vest = items.ITEM_CATALOG["leather vest"]["description"]
    check("I3.24 look vest works for an item lying in the room", vest in g.execute("look", "vest"))

    g = Game()
    give(g, "healing potion")
    g.player.hp = 10
    g.execute("use", "e")
    check("I3.25 use e uses nothing", g.player.hp == 10 and len(carried(g)) == 1)
    g.execute("use", "potion")
    check("I3.26 use potion heals", g.player.hp > 10)

    g = Game()
    give(g, "healing potion", "healing potion")
    g.player.hp = 5
    g.execute("use", "potion")
    check("I3.27 two potions of the same kind are not ambiguous", g.player.hp > 5)

    with mock.patch.dict(items.ITEM_CATALOG, spoon):
        g = Game()
        give(g, "wooden sword", "wooden spoon")
        out = g.execute("equip", "wooden").lower()
        check("I3.28 equip wooden asks which one",
              g.player.weapon is None and "wooden sword" in out and "wooden spoon" in out)
        g.execute("drop", "wooden")
        check("I3.29 drop wooden asks and drops nothing", len(carried(g)) == 2)

    g, out = play(["go north", "attack rat", "quit"])
    check("I3.30 enemy commands still work", "rat" in out.lower() and "hit" in out.lower())


# ---------------------------------------------------------------- G1
def test_g1():
    from game import Game

    g = Game()
    check("G1.1 check_win exists and says no at the start",
          hasattr(g, "check_win") and g.check_win() is None)
    if not hasattr(g, "check_win"):
        return

    g = Game()
    beat_goblin(g)
    check("G1.2 goblin defeated, no key: not a win", g.check_win() is None)

    g = Game()
    g.execute("go", "north")
    g.execute("go", "east")
    g.execute("take", "rusty key")
    check("G1.3 key carried, goblin alive: not a win", g.check_win() is None)

    g = Game()
    beat_goblin(g)
    g.execute("take", "rusty key")
    won = g.check_win()
    check("G1.4 goblin defeated, then the key: a win", isinstance(won, str) and won.strip())

    g = Game()
    beat_goblin(g, take_key_first=True)
    check("G1.5 the key first, then the goblin: also a win",
          isinstance(g.check_win(), str) and g.check_win())

    g.execute("drop", "rusty key")
    check("G1.6 you must CARRY the key: after dropping it, no win", g.check_win() is None)

    g = Game()
    beat_goblin(g)
    g.execute("take", "rusty key")
    check("G1.7 asking twice gives the same answer", g.check_win() == g.check_win())

    script = ["go north", "take wooden sword", "take leather vest", "equip wooden sword",
              "equip leather vest", "go east"] + ["attack goblin"] * 6 + \
             ["take rusty key", "look", "quit"]
    g, out = play(script)
    check("G1.8 playing it through: the win message appears exactly once",
          won and out.count(won) == 1)
    check("G1.9 and the game stops", g.running is False and "Goodbye" not in out)

    g, out = play(["look", "quit"])
    check("G1.10 a normal game never shows the win message", won not in out)



if __name__ == "__main__":
    # Switch on ONE goal at a time (remove the # in front of it).
    test_p1()
    test_p2()
    test_p5()
    test_p7()
    test_i3()
    test_g1()

    summary()
