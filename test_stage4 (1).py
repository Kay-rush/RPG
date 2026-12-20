
"""test_stage4.py - run with:  python test_stage4.py

Reuses the check() and play() helpers from your tests.py.
"""
from tests_all import check, play, summary, test_game, test_items, test_parser, test_part0,    test_player, test_use,   test_world

def test_fixes():
    """Part 0: the Stage 3 problems must stay fixed."""
    import contextlib
    import importlib
    import io
    from game import Game
    from items import create_item
    from player import Player

    g = Game()
    check("F.1 take on something that does not exist",
          g.do_take("unicorn") == "You don't see a unicorn here.")
    check("F.2 the failed take changed nothing",
          g.rooms["cellar"]["items"] == ["healing potion"] and g.player.inventory == [])
    check("F.3 look at something that does not exist",
          Game().do_look("unicorn") == "You don't see a unicorn here.")

    # Rule used below: a potion keeps its unused power (your design).
    p = Player()
    p.hp = 25
    potion = create_item("healing potion")
    p.add_item(potion)
    text = potion.use(p)
    check("F.4 partial heal: recovers 5, potion is kept with 15 left",
          text == "You use the healing potion and recover 5 HP."
          and p.has_item("healing potion") and potion.heal_amount == 15)

    g = Game()
    g.do_take("healing potion")
    left = []
    for _ in range(3):
        g.player.hp = 25
        g.do_use("healing potion")
        left.append(g.player.find_item("healing potion").heal_amount)
    check("F.5 do_use weakens the CARRIED potion: 15, 10, 5", left == [15, 10, 5])

    p = Player()
    p.hp = 10
    potion = create_item("healing potion")
    p.add_item(potion)
    text = potion.use(p)
    check("F.6 a potion that is fully spent disappears",
          text == "You use the healing potion and recover 20 HP."
          and not p.has_item("healing potion"))

    import world
    bare = {"name": "X", "description": "d", "exits": {}}
    world.add_room_item(bare, "rusty key")
    check("F.7 add_room_item works on a room with no items key",
          world.get_room_items(bare) == ["rusty key"])

    p = Player()
    p.add_item(create_item("rusty key"))
    removed = p.remove_item("  Rusty Key ")
    check("F.8 remove_item ignores spaces and case",
          removed is not None and not p.has_item("rusty key"))

    check("F.9 world.py no longer imports create_item", not hasattr(world, "create_item"))

    import items
    screen = io.StringIO()
    with contextlib.redirect_stdout(screen):
        importlib.reload(items)
    check("F.10 importing items.py prints nothing", screen.getvalue() == "")

    broken = Game()
    broken.rooms["hall"]["items"].append("unicorn")
    g, out = play(["quit"], broken)
    check("F.11 an unknown item name is reported at startup",
          "unicorn" in out and "WELCOME" not in out)

    check("F.12 help text spelling", "consumbles" not in Game().do_help())

def test_enemies():
    from enemies import create_enemy, ENEMY_CATALOG

    rat = create_enemy("rat")
    goblin = create_enemy("goblin")
    check("E.1 rat stats",
          (rat.hp, rat.attack, rat.defense, rat.loot) == (8, 2, 0, []))
    check("E.2 goblin stats",
          (goblin.hp, goblin.attack, goblin.defense, goblin.loot)
          == (15, 4, 1, ["healing potion"]))
    check("E.3 unknown name gives None", create_enemy("dragon") is None)
    check("E.4 case and spaces are ignored",
          create_enemy("  RaT ") is not None and create_enemy("  RaT ").name == "rat")
    check("E.5 None and empty string give None",
          create_enemy(None) is None and create_enemy("") is None)
    check("E.6 every call makes a new enemy", create_enemy("rat") is not create_enemy("rat"))
    check("E.7 str(enemy) is its name", str(rat) == "rat")

    r = create_enemy("rat")
    check("E.8 a new enemy is alive", r.is_alive() is True)
    check("E.9 take_damage returns the damage dealt and lowers hp",
          r.take_damage(3) == 3 and r.hp == 5)
    check("E.10 take_damage cannot go below zero and returns what was really dealt",
          r.take_damage(100) == 5 and r.hp == 0 and r.is_alive() is False)
    check("E.11 take_damage(0) does nothing", create_enemy("rat").take_damage(0) == 0)

    g1 = create_enemy("goblin")
    g1.loot.append("junk")
    check("E.12 changing one enemy's loot never changes the catalog",
          create_enemy("goblin").loot == ["healing potion"]
          and ENEMY_CATALOG["goblin"]["loot"] == ["healing potion"])

def test_player_combat():
    from items import create_item
    from player import Player

    p = Player()
    check("P.1 new combat attributes",
          (p.base_attack, p.base_defense, p.weapon, p.armor) == (2, 0, None, None))
    check("P.2 attack_power with nothing equipped", p.attack_power() == 2)
    p.weapon = create_item("wooden sword")
    check("P.3 attack_power adds the weapon's damage", p.attack_power() == 5)
    q = Player()
    check("P.4 defense_power with nothing equipped", q.defense_power() == 0)
    q.armor = create_item("leather vest")
    check("P.5 defense_power adds the armor's defense", q.defense_power() == 1)

    p = Player()
    check("P.6 take_damage returns the damage taken and lowers hp",
          p.take_damage(4) == 4 and p.hp == 26)
    check("P.7 hp never goes below 0, and the return value is what was really lost",
          p.take_damage(100) == 26 and p.hp == 0)
    check("P.8 is_alive", Player().is_alive() is True and p.is_alive() is False)

    p = Player()
    check("P.9 describe_stats with nothing equipped",
          p.describe_stats()
          == "HP: 30/30\nAttack: 2\nDefense: 0\nWeapon: none\nArmor: none")
    p.weapon = create_item("wooden sword")
    p.armor = create_item("leather vest")
    p.hp = 21
    check("P.10 describe_stats with gear",
          p.describe_stats()
          == "HP: 21/30\nAttack: 5\nDefense: 1\nWeapon: wooden sword\nArmor: leather vest")

    p = Player()
    sword = create_item("wooden sword")
    p.weapon = sword
    back = p.unequip("weapon")
    check("P.11 unequip returns the item and puts it in the inventory",
          back is sword and p.weapon is None and p.inventory == [sword])
    check("P.12 unequip with an empty slot gives None", Player().unequip("armor") is None)
    check("P.13 unequip with a bad slot name gives None", Player().unequip("helmet") is None)

    a, b = Player(), Player()
    a.weapon = create_item("wooden sword")
    check("P.14 players do not share equipment", b.weapon is None)

def test_equip():
    from items import create_item, Weapon
    from player import Player

    p = Player()
    sword = create_item("wooden sword")
    p.add_item(sword)
    text = sword.equip(p)
    #print(p.weapon)
    check("Q.1 equipping a weapon",
          text == "You equip the wooden sword." and p.weapon is sword
          and sword not in p.inventory)

    p = Player()
    vest = create_item("leather vest")
    p.add_item(vest)
    text = vest.equip(p)
    check("Q.2 equipping armor",
          text == "You equip the leather vest." and p.armor is vest
          and vest not in p.inventory)

    p = Player()
    sword = create_item("wooden sword")
    big = Weapon("big sword", "Huge.", 9)
    p.add_item(sword)
    p.add_item(big)
    sword.equip(p)
    big.equip(p)
    check("Q.3 swapping weapons puts the old one back in the inventory",
          p.weapon is big and p.inventory == [sword] and p.attack_power() == 11)

    p = Player()
    key = create_item("rusty key")
    potion = create_item("healing potion")
    p.add_item(key)
    p.add_item(potion)
    check("Q.4 a key cannot be equipped",
          key.equip(p) == "You can't equip the rusty key." and key in p.inventory)
    check("Q.5 a potion cannot be equipped",
          potion.equip(p) == "You can't equip the healing potion."
          and potion in p.inventory and p.weapon is None and p.armor is None)

    p = Player()
    sword = create_item("wooden sword")
    p.add_item(sword)
    sword.equip(p)
    check("Q.6 equipping does not change hp", p.hp == 30)

def test_world_enemies():
    import world

    rooms = world.create_rooms()
    check("W.1 enemy names per room",
          world.get_room_enemies(rooms["hall"]) == ["rat"]
          and world.get_room_enemies(rooms["garden"]) == ["goblin"]
          and world.get_room_enemies(rooms["cellar"]) == [])

    got = world.get_room_enemies(rooms["hall"])
    got.append("junk")
    check("W.2 get_room_enemies returns a copy", rooms["hall"]["enemies"] == ["rat"])

    bare = {"name": "X", "description": "d", "exits": {}}
    check("W.3 a room with no enemies key gives []", world.get_room_enemies(bare) == [])

    check("W.4 describe_room does not mention enemies (that is game.py's job)",
          "rat" not in world.describe_room(rooms["hall"])
          and "Enemies" not in world.describe_room(rooms["hall"]))
    check("W.5 the world is still valid", world.validate_rooms(world.create_rooms()) == [])
    one, two = world.create_rooms(), world.create_rooms()
    one["hall"]["enemies"].clear()
    check("W.6 each create_rooms() call has its own lists", two["hall"]["enemies"] == ["rat"])

def test_parser_combat():
    from parser import parse

    rows = [
        ("attack rat", ("attack", "rat")),
        ("fight rat", ("attack", "rat")),
        ("hit goblin", ("attack", "goblin")),
        ("kill rat", ("attack", "rat")),
        ("wield wooden sword", ("equip", "wooden sword")),
        ("wear leather vest", ("equip", "leather vest")),
        ("stats", ("stats", None)),
        ("unequip weapon", ("unequip", "weapon")),
        ("attack", ("attack", None)),
    ]
    for text, expected in rows:
        check(f"R. parse({text!r})", parse(text) == expected)

def kit(game):
    """Test helper: give the player a sword and a vest and equip both."""
    from items import create_item
    game.player.add_item(create_item("wooden sword"))
    game.player.add_item(create_item("leather vest"))
    game.do_equip("wooden sword")
    game.do_equip("leather vest")


def test_game_combat():
    from game import Game

    g = Game()
    check("G.1 enemies are created when the game starts",
          [e.name for e in g.enemies["hall"]] == ["rat"]
          and [e.name for e in g.enemies["garden"]] == ["goblin"]
          and g.enemies["cellar"] == [])

    g = Game()
    cellar_text = g.do_look()
    g.do_go("north")
    check("G.2 look shows an Enemies line only where there are enemies",
          "Enemies:" not in cellar_text and g.do_look().splitlines()[-1] == "Enemies: rat")

    g = Game()
    g.do_go("north")
    check("G.3 look at an enemy shows its description",
          g.do_look("rat") == g.enemies["hall"][0].description)
    check("G.4 look at an enemy that is in another room",
          Game().do_look("rat") == "You don't see a rat here.")

    check("G.5 attack with no noun", Game().do_attack(None) == "Attack what?")
    check("G.6 attack something that is not here",
          Game().do_attack("rat") == "You don't see a rat here.")

    g = Game()
    g.do_go("north")
    text = g.do_attack("rat")
    check("G.7 unarmed attack: you hit for 2, the rat hits back for 2",
          text == "You hit the rat for 2 damage.\nThe rat hits you for 2 damage. (HP 28/30)"
          and g.enemies["hall"][0].hp == 6 and g.player.hp == 28)

    g = Game()
    g.do_go("north")
    kit(g)
    text = g.do_attack("rat")
    check("G.8 armed attack: damage 5, and the vest cuts the rat's hit to 1",
          text == "You hit the rat for 5 damage.\nThe rat hits you for 1 damage. (HP 29/30)")

    g = Game()
    g.do_go("north")
    g.do_go("east")
    text = g.do_attack("goblin")
    check("G.9 damage is never less than 1 (2 attack against 1 defense)",
          text.startswith("You hit the goblin for 1 damage."))

    g = Game()
    g.do_go("north")
    g.enemies["hall"][0].defense = 10
    g.player.base_defense = 10
    text = g.do_attack("rat")
    check("G.9b even with huge defense on both sides, every hit does 1 damage",
          text == "You hit the rat for 1 damage.\nThe rat hits you for 1 damage. (HP 29/30)")

    g = Game()
    g.do_go("north")
    kit(g)
    g.do_attack("rat")
    text = g.do_attack("rat")
    check("G.10 killing blow: only the damage actually dealt, no counter-attack",
          text == "You hit the rat for 3 damage.\nThe rat dies." and g.player.hp == 29)
    check("G.11 a dead enemy leaves the room",
          g.enemies["hall"] == [] and "Enemies:" not in g.do_look())
    check("G.12 a dead enemy cannot be attacked again",
          g.do_attack("rat") == "You don't see a rat here.")

    g = Game()
    g.do_go("north")
    g.do_go("east")
    kit(g)
    for _ in range(3):
        g.do_attack("goblin")
    text = g.do_attack("goblin")
    check("G.13 killing the goblin drops its loot into the room",
          text == ("You hit the goblin for 3 damage.\nThe goblin dies.\nIt drops: healing potion.")
          and "healing potion" in g.rooms["garden"]["items"])

    g = Game()
    g.do_go("north")
    g.do_go("east")
    last = ""
    for _ in range(30):
        if not g.running:
            break
        last = g.do_attack("goblin")
    check("G.14 dying ends the game and hp stops at 0",
          g.running is False and g.player.hp == 0
          and last.endswith("You have died. Game over."))

    a, b = Game(), Game()
    a.do_go("north")
    kit(a)
    a.do_attack("rat")
    a.do_attack("rat")
    check("G.15 two games do not share enemies",
          a.enemies["hall"] == [] and len(b.enemies["hall"]) == 1)

    check("G.16 equip with no noun", Game().do_equip(None) == "Equip what?")
    check("G.17 equip something you do not carry",
          Game().do_equip("wooden sword") == "You aren't carrying a wooden sword.")

    g = Game()
    g.do_go("north")
    g.do_take("wooden sword")
    text = g.do_equip("wooden sword")
    check("G.18 equip through the game, and stats show it",
          text == "You equip the wooden sword."
          and g.do_stats().splitlines()[-2] == "Weapon: wooden sword")

    g = Game()
    g.do_take("healing potion")
    check("G.19 equip a potion",
          g.do_equip("healing potion") == "You can't equip the healing potion.")

    g = Game()
    g.do_go("north")
    g.do_take("wooden sword")
    g.do_equip("wooden sword")
    check("G.20 unequip with no noun", g.do_unequip(None) == "Unequip what?")
    check("G.21 unequip with a bad slot",
          g.do_unequip("helmet") == "You can only unequip your weapon or armor.")
    check("G.22 unequip an empty slot",
          g.do_unequip("armor") == "You have no armor equipped.")
    check("G.23 unequip a weapon",
          g.do_unequip("weapon") == "You unequip the wooden sword."
          and g.player.has_item("wooden sword") and g.player.weapon is None)

    g = Game()
    check("G.24 stats through execute, and any extra word is ignored",
          g.execute("stats", None) == g.player.describe_stats()
          and g.execute("stats", "now") == g.player.describe_stats())

    g = Game()
    g.do_go("north")
    g.do_go("east")
    kit(g)
    text = g.do_attack("goblin")
    check("G.25 the vest reduces the goblin's hit from 4 to 3",
          text.endswith("The goblin hits you for 3 damage. (HP 27/30)"))

    g = Game()
    g.do_go("north")
    g.do_take("wooden sword")
    g.do_equip("wooden sword")
    check("G.26 an equipped item is not 'carried': it cannot be dropped",
          g.do_drop("wooden sword") == "You aren't carrying a wooden sword.")

def test_playthrough():
    """The whole game, typed by a fake player, through run()."""
    script = [
        "take healing potion", "go north", "take wooden sword", "take leather vest",
        "equip wooden sword", "equip leather vest", "attack rat", "ATTACK Rat",
        "go east", "attack goblin", "attack goblin", "attack goblin", "attack goblin",
        "use healing potion", "stats", "quit",
    ]
    g, out = play(script)
    check("T.1 the whole fight sequence plays out through run()",
          "The rat dies." in out and "The goblin dies." in out
          and "It drops: healing potion." in out)
    check("T.2 the player wins with 20 hp, then heals 10 with the carried potion",
          "You use the healing potion and recover 10 HP." in out
          and g.player.hp == 30 and g.running is False)
    check("T.3 the final stats are shown", "Weapon: wooden sword" in out)

    g, out = play(["go north", "go east"] + ["attack goblin"] * 40 + ["quit"])
    check("T.4 a reckless player dies and the loop stops",
          "You have died. Game over." in out and g.running is False)

if __name__ == "__main__":
    from test_stretch import test_g1, test_i3, test_p1,test_p2, test_p5,test_p7
    test_fixes()
    # Add each line below as you finish that part:
    test_enemies()
    test_player_combat()
    test_equip()
    test_world_enemies()
    test_parser_combat()
    test_game_combat()
    test_playthrough()
    test_part0()
    # Add each line below as you finish that part:
    test_items()
    test_player()
    test_use()
    test_parser()
    test_world()
    test_game()
    
    test_p1()
    test_p2()
    test_p5()
    test_p7()
    test_i3()
    test_g1()
    summary()