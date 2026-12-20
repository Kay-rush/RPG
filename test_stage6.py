
"""test_stage6.py - run with:  python test_stage6.py

Reuses the check() and play() helpers from your tests.py.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest import mock

from tests_all import check, play, summary

HERE = Path(__file__).resolve().parent


def write(folder, name, content):
    """Write text (or any Python data, as JSON) to folder/name. Returns the path."""
    path = Path(folder) / name
    if not isinstance(content, str):
        content = json.dumps(content)
    path.write_text(content, encoding="utf-8")
    return path


def copy_real_data(folder):
    """Copy your three real JSON files into folder, so a test can break one of them."""
    from dataio import data_dir
    for name in ("rooms.json", "items.json", "enemies.json"):
        shutil.copy(data_dir() / name, Path(folder) / name)


def run_python(code, data_folder=None, cwd=None, stdin=""):
    """Run `python -c code` as a separate program. Optionally point it at other data."""
    env = dict(os.environ)
    if data_folder is not None:
        env["RPG_DATA_DIR"] = str(data_folder)
    env["PYTHONPATH"] = str(HERE)
    return subprocess.run([sys.executable, "-c", code], input=stdin, capture_output=True,
                          text=True, env=env, cwd=str(cwd or HERE), timeout=60)


def run_main(data_folder=None, cwd=None, stdin="quit\n"):
    """Run main.py as a separate program, with fake typing."""
    env = dict(os.environ)
    if data_folder is not None:
        env["RPG_DATA_DIR"] = str(data_folder)
    return subprocess.run([sys.executable, str(HERE / "main.py")], input=stdin,
                          capture_output=True, text=True, env=env,
                          cwd=str(cwd or HERE), timeout=60)

def test_dataio():
    from dataio import (DataError, check_entry, data_dir, is_int, raise_if_problems,
                        read_json)

    folder = data_dir()
    check("D.1 the data folder holds the three files",
          all((folder / n).is_file() for n in ("rooms.json", "items.json", "enemies.json")))

    with tempfile.TemporaryDirectory() as tmp:
        path = write(tmp, "ok.json", {"a": 1})
        check("D.2 read_json returns the data inside", read_json(path) == {"a": 1})

        try:
            read_json(Path(tmp) / "nothing.json")
            raised, text = False, ""
        except DataError as error:
            raised, text = True, str(error)
        check("D.3 a missing file raises DataError that names the file",
              raised and "nothing.json" in text)

        path = write(tmp, "bad.json", '{\n  "a": 1\n  "b": 2\n}\n')
        try:
            read_json(path)
            raised, text = False, ""
        except DataError as error:
            raised, text = True, str(error)
        check("D.4 invalid JSON raises DataError with the file name and the line",
              raised and "bad.json" in text and "line 3" in text)

        path = write(tmp, "empty.json", "")
        try:
            read_json(path)
            raised = False
        except DataError:
            raised = True
        check("D.5 an empty file raises DataError", raised)

        path = Path(tmp) / "bom.json"
        path.write_bytes(b'\xef\xbb\xbf{"a": 1}')
        check("D.6 a file saved with a BOM still loads", read_json(path) == {"a": 1})

        path = write(tmp, "single.json", "{'a': 1}")
        try:
            read_json(path)
            raised = False
        except DataError:
            raised = True
        check("D.7 single quotes are not JSON", raised)

        with mock.patch.dict(os.environ, {"RPG_DATA_DIR": tmp}):
            check("D.8 RPG_DATA_DIR overrides the data folder", data_dir() == Path(tmp))

    check("D.9 DataError is an ordinary Exception", issubclass(DataError, Exception))
    check("D.10 is_int: whole numbers only, never True or False",
          is_int(3) is True and is_int(True) is False
          and is_int("3") is False and is_int(3.0) is False)

    spec = {"hp": int, "description": str}
    check("D.11 a good entry has no problems",
          check_entry("rat", {"hp": 5, "description": "x"}, spec) == [])
    found = check_entry("rat", {"description": "x"}, spec)
    check("D.12 a missing field is reported by name",
          len(found) == 1 and "hp" in found[0] and "rat" in found[0])
    found = check_entry("rat", {"hp": "5", "description": "x"}, spec)
    check("D.13 a wrong type is reported", len(found) == 1 and "hp" in found[0])
    found = check_entry("rat", {"hp": True, "description": "x"}, spec)
    check("D.14 True is not a whole number", len(found) == 1 and "hp" in found[0])
    found = check_entry("rat", {"hp": 5, "description": "x", "dammage": 2}, spec)
    check("D.15 an unknown field (a typo) is reported",
          len(found) == 1 and "dammage" in found[0])
    found = check_entry("rat", {"hp": 5, "description": "   "}, spec)
    check("D.16 empty text is reported", len(found) == 1 and "description" in found[0])
    found = check_entry("rat", {"hp": 0, "description": "x"}, spec, minimums={"hp": 1})
    check("D.17 a number below its minimum is reported",
          len(found) == 1 and "hp" in found[0])
    check("D.18 a number at its minimum is fine",
          check_entry("rat", {"hp": 1, "description": "x"}, spec, minimums={"hp": 1}) == [])
    found = check_entry("rat", ["not", "an", "object"], spec)
    check("D.19 an entry that is not an object gives one problem, no crash",
          len(found) == 1)
    found = check_entry("rat", {"hp": "5", "dammage": 2}, spec)
    check("D.20 every problem is collected, not only the first", len(found) == 3)
    found = check_entry("rat", {"hp": 5, "description": "x", "tag": "a"}, spec,
                        optional={"tag": str})
    check("D.21 optional fields are allowed", found == [])

    check("D.22 raise_if_problems does nothing for an empty list",
          raise_if_problems("x.json", []) is None)
    try:
        raise_if_problems("x.json", ["first problem", "second problem"])
        raised, text = False, ""
    except DataError as error:
        raised, text = True, str(error)
    check("D.23 raise_if_problems lists every problem and counts them",
          raised and "x.json" in text and "first problem" in text
          and "second problem" in text and "2 problems" in text)

def test_item_data():
    from dataio import DataError
    from items import (ITEM_CATALOG, ITEM_FIELDS, Armor, Consumable, Key, Weapon,
                       create_item, load_item_catalog, validate_item_catalog)

    check("J.1 the four items load from items.json",
          set(ITEM_CATALOG)
          == {"wooden sword", "leather vest", "healing potion", "rusty key"})
    check("J.2 the numbers did not change in the move",
          ITEM_CATALOG["wooden sword"]["damage"] == 3
          and ITEM_CATALOG["leather vest"]["defense"] == 1
          and ITEM_CATALOG["healing potion"]["heal_amount"] == 20
          and ITEM_CATALOG["rusty key"]["unlocks"] == "cellar door")
    check("J.3 the real data has no problems", validate_item_catalog(ITEM_CATALOG) == [])
    check("J.4 create_item still builds the right classes from loaded data",
          isinstance(create_item("wooden sword"), Weapon)
          and isinstance(create_item("leather vest"), Armor)
          and isinstance(create_item("healing potion"), Consumable)
          and isinstance(create_item("rusty key"), Key))
    check("J.5 the kinds the code knows about",
          set(ITEM_FIELDS) == {"weapon", "armor", "consumable", "key"})

    good = {"kind": "weapon", "description": "A stick.", "damage": 1}

    found = validate_item_catalog({"stick": {"description": "A stick.", "damage": 1}})
    check("J.6 a missing kind is reported", len(found) == 1 and "kind" in found[0])
    found = validate_item_catalog({"stick": {**good, "kind": "shield"}})
    check("J.7 an unknown kind is reported and the allowed kinds are listed",
          len(found) == 1 and "kind" in found[0] and "weapon" in found[0])
    found = validate_item_catalog({"stick": {"kind": "weapon", "description": "x"}})
    check("J.8 a missing kind-specific field is reported",
          len(found) == 1 and "damage" in found[0])
    found = validate_item_catalog({"stick": {**good, "damage": "3"}})
    check("J.9 damage as text is reported", len(found) == 1 and "damage" in found[0])
    found = validate_item_catalog({"stick": {**good, "damage": True}})
    check("J.10 damage as true is reported", len(found) == 1 and "damage" in found[0])
    found = validate_item_catalog({"stick": {**good, "damage": 0}})
    check("J.11 damage must be at least 1", len(found) == 1 and "damage" in found[0])
    check("J.12 armor with 0 defense is allowed",
          validate_item_catalog({"cloth": {"kind": "armor", "description": "x",
                                           "defense": 0}}) == [])
    found = validate_item_catalog({"stick": {"kind": "weapon", "description": "x",
                                             "dammage": 1}})
    check("J.13 a typo gives two problems: unknown field and missing field",
          len(found) == 2 and any("dammage" in p for p in found)
          and any("damage" in p and "missing" in p for p in found))
    found = validate_item_catalog({"Stick": good})
    check("J.14 names must be lowercase", len(found) == 1 and "Stick" in found[0])
    found = validate_item_catalog({"stick": {**good, "description": ""}})
    check("J.15 an empty description is reported",
          len(found) == 1 and "description" in found[0])
    found = validate_item_catalog({"a": "oops", "b": {**good, "damage": "x"}})
    check("J.16 one broken entry does not stop the others being checked", len(found) == 2)
    found = validate_item_catalog(["not", "an", "object"])
    check("J.17 a top level that is not an object gives one problem", len(found) == 1)

    with tempfile.TemporaryDirectory() as tmp:
        path = write(tmp, "items.json", {"stick": good})
        check("J.18 load_item_catalog reads any path you give it",
              load_item_catalog(path) == {"stick": good})
        path = write(tmp, "bad_items.json", {"a": {}, "b": {}, "c": {}})
        try:
            load_item_catalog(path)
            raised, text = False, ""
        except DataError as error:
            raised, text = True, str(error)
        check("J.19 a bad file raises one DataError that names every broken item",
              raised and "'a'" in text and "'b'" in text and "'c'" in text)
        try:
            load_item_catalog(Path(tmp) / "nothing.json")
            raised = False
        except DataError:
            raised = True
        check("J.20 a missing items file raises DataError", raised)

    first = load_item_catalog()
    first["wooden sword"]["damage"] = 999
    check("J.21 every load gives fresh data",
          load_item_catalog()["wooden sword"]["damage"] == 3)

def test_enemy_data():
    from dataio import DataError
    from enemies import (ENEMY_CATALOG, create_enemy, load_enemy_catalog,
                         validate_enemy_catalog)

    check("N.1 the two enemies load from enemies.json",
          set(ENEMY_CATALOG) == {"rat", "goblin"})
    check("N.2 the numbers did not change in the move",
          (ENEMY_CATALOG["rat"]["hp"], ENEMY_CATALOG["rat"]["attack"],
           ENEMY_CATALOG["rat"]["defense"]) == (8, 2, 0)
          and (ENEMY_CATALOG["goblin"]["hp"], ENEMY_CATALOG["goblin"]["attack"],
               ENEMY_CATALOG["goblin"]["defense"]) == (15, 4, 1)
          and ENEMY_CATALOG["goblin"]["loot"] == ["healing potion"]
          and ENEMY_CATALOG["rat"]["loot"] == [])
    check("N.3 the real data has no problems", validate_enemy_catalog(ENEMY_CATALOG) == [])
    check("N.4 create_enemy still works from loaded data",
          create_enemy("goblin").hp == 15 and create_enemy("rat").name == "rat")

    good = {"description": "A bat.", "hp": 3, "attack": 1, "defense": 0, "loot": []}

    found = validate_enemy_catalog({"bat": {k: v for k, v in good.items() if k != "hp"}})
    check("N.5 a missing field is reported", len(found) == 1 and "hp" in found[0])
    found = validate_enemy_catalog({"bat": {**good, "hp": 0}})
    check("N.6 hp must be at least 1", len(found) == 1 and "hp" in found[0])
    check("N.7 attack 0 and defense 0 are allowed",
          validate_enemy_catalog({"bat": {**good, "attack": 0, "defense": 0}}) == [])
    found = validate_enemy_catalog({"bat": {**good, "defense": -1}})
    check("N.8 negative defense is reported", len(found) == 1 and "defense" in found[0])
    found = validate_enemy_catalog({"bat": {**good, "loot": "healing potion"}})
    check("N.9 loot must be a list", len(found) == 1 and "loot" in found[0])
    found = validate_enemy_catalog({"bat": {**good, "loot": [123]}})
    check("N.10 every loot entry must be text", len(found) == 1 and "loot" in found[0])
    check("N.11 an empty loot list is fine",
          validate_enemy_catalog({"bat": {**good, "loot": []}}) == [])
    found = validate_enemy_catalog({"bat": {**good, "speed": 3}})
    check("N.12 an unknown field is reported", len(found) == 1 and "speed" in found[0])
    found = validate_enemy_catalog({"Bat": good})
    check("N.13 names must be lowercase", len(found) == 1 and "Bat" in found[0])
    found = validate_enemy_catalog({"a": {}, "b": 5})
    check("N.14 several broken enemies are all reported", len(found) >= 3)

    with tempfile.TemporaryDirectory() as tmp:
        path = write(tmp, "enemies.json", {"bat": good})
        check("N.15 load_enemy_catalog reads any path",
              load_enemy_catalog(path) == {"bat": good})
        path = write(tmp, "bad.json", {"a": {}, "b": {}})
        try:
            load_enemy_catalog(path)
            raised, text = False, ""
        except DataError as error:
            raised, text = True, str(error)
        check("N.16 a bad file raises DataError naming every broken enemy",
              raised and "'a'" in text and "'b'" in text)

def test_room_data():
    import world
    from dataio import DataError
    from world import (START_ROOM, create_rooms, load_rooms, validate_room_shapes,
                       validate_rooms)

    rooms = create_rooms()
    check("R.1 the three rooms load from rooms.json",
          set(rooms) == {"cellar", "hall", "garden"})
    check("R.2 exits did not change in the move",
          rooms["cellar"]["exits"] == {"north": "hall"}
          and rooms["hall"]["exits"] == {"south": "cellar", "east": "garden"}
          and rooms["garden"]["exits"] == {"west": "hall"})
    check("R.3 items and enemies did not change in the move",
          rooms["cellar"]["items"] == ["healing potion"]
          and rooms["hall"]["items"] == ["wooden sword", "leather vest"]
          and rooms["garden"]["items"] == ["rusty key"]
          and rooms["hall"]["enemies"] == ["rat"]
          and rooms["garden"]["enemies"] == ["goblin"]
          and "enemies" not in rooms["cellar"])
    check("R.4 the loaded world is consistent", validate_rooms(rooms) == [])
    check("R.5 the start room exists", START_ROOM in rooms)
    check("R.6 the real data has no shape problems", validate_room_shapes(rooms) == [])

    one, two = create_rooms(), create_rooms()
    one["hall"]["items"].clear()
    check("R.7 every call gives a separate world", two["hall"]["items"] != [])

    good = {"name": "Lab", "description": "Shiny.", "exits": {}}

    found = validate_room_shapes({"lab": {k: v for k, v in good.items() if k != "name"}})
    check("R.8 a missing name is reported", len(found) == 1 and "name" in found[0])
    found = validate_room_shapes({"lab": {**good, "exits": ["north"]}})
    check("R.9 exits must be an object", len(found) == 1 and "exits" in found[0])
    found = validate_room_shapes({"lab": {**good, "exits": {"up": "roof"}}})
    check("R.10 an unknown direction is reported, not a crash",
          len(found) == 1 and "up" in found[0])
    found = validate_room_shapes({"lab": {**good, "exits": {"north": 5}}})
    check("R.11 an exit must lead to a room id (text)",
          len(found) == 1 and "north" in found[0])
    found = validate_room_shapes({"lab": {**good, "items": ["rusty key", 7]}})
    check("R.12 every entry in items must be text", len(found) == 1 and "items" in found[0])
    found = validate_room_shapes({"lab": {**good, "enemies": "rat"}})
    check("R.13 enemies must be a list", len(found) == 1 and "enemies" in found[0])
    found = validate_room_shapes({"lab": {**good, "monsters": ["rat"]}})
    check("R.14 an unknown field is reported", len(found) == 1 and "monsters" in found[0])
    found = validate_room_shapes(["not", "an", "object"])
    check("R.15 a top level that is not an object gives one problem", len(found) == 1)

    with tempfile.TemporaryDirectory() as tmp:
        path = write(tmp, "rooms.json", {"lab": good})
        check("R.16 a room without items or enemies keys is fine",
              load_rooms(path) == {"lab": good})

        path = write(tmp, "bad.json", {"a": {}, "b": {}})
        try:
            load_rooms(path)
            raised, text = False, ""
        except DataError as error:
            raised, text = True, str(error)
        check("R.17 a bad file raises DataError naming every broken room",
              raised and "'a'" in text and "'b'" in text)

        one_way = {
            "a": {"name": "A", "description": "x", "exits": {"north": "b"}},
            "b": {"name": "B", "description": "y", "exits": {}},
        }
        path = write(tmp, "oneway.json", one_way)
        loaded = load_rooms(path)
        check("R.18 loading checks the SHAPE; validate_rooms checks the MEANING",
              loaded == one_way and validate_rooms(loaded) != [])

        path = Path(tmp) / "bom.json"
        path.write_bytes(b"\xef\xbb\xbf" + json.dumps({"lab": good}).encode("utf-8"))
        check("R.19 a rooms file saved with a BOM still loads",
              load_rooms(path) == {"lab": good})

        try:
            load_rooms(Path(tmp) / "nothing.json")
            raised = False
        except DataError:
            raised = True
        check("R.20 a missing rooms file raises DataError", raised)

def test_cross_checks():
    from unittest import mock
    import enemies
    from game import Game

    g, out = play(["quit"])
    check("X.1 the real data starts the game", "WELCOME" in out and "unknown" not in out)

    broken = Game()
    broken.rooms["hall"]["items"].append("unicorn")
    g, out = play(["quit"], broken)
    check("X.2 an unknown item in a room is reported and the game does not start",
          "unicorn" in out and "WELCOME" not in out)

    broken = Game()
    broken.rooms["hall"]["enemies"].append("dragon")
    g, out = play(["quit"], broken)
    check("X.3 an unknown enemy in a room is reported",
          "dragon" in out and "WELCOME" not in out)

    ogre = {"description": "Big.", "hp": 20, "attack": 5, "defense": 1,
            "loot": ["unicorn tooth"]}
    with mock.patch.dict(enemies.ENEMY_CATALOG, {"ogre": ogre}):
        g, out = play(["quit"], Game())
    check("X.4 an enemy that drops an unknown item is reported",
          "unicorn tooth" in out and "WELCOME" not in out)

    ogre = {**ogre, "loot": ["potion"]}
    with mock.patch.dict(enemies.ENEMY_CATALOG, {"ogre": ogre}):
        g, out = play(["quit"], Game())
    check("X.5 loot must be an EXACT catalog name ('potion' is not enough)",
          "potion" in out and "WELCOME" not in out)

    broken = Game()
    broken.rooms["cellar"]["items"].append("sword")
    g, out = play(["quit"], broken)
    check("X.6 room items must be EXACT catalog names too",
          "'sword'" in out and "WELCOME" not in out)

    broken = Game()
    broken.rooms["hall"]["items"].append("unicorn")
    broken.rooms["garden"]["enemies"].append("dragon")
    g, out = play(["quit"], broken)
    check("X.7 all problems are reported together", "unicorn" in out and "dragon" in out)

def test_main_program():
    with tempfile.TemporaryDirectory() as tmp:
        result = run_main()
        check("M.1 the real game starts and quits cleanly",
              result.returncode == 0 and "Goodbye." in result.stdout)

        result = run_main(cwd=tmp)
        check("M.2 it works from any working folder",
              result.returncode == 0 and "Goodbye." in result.stdout)

    with tempfile.TemporaryDirectory() as tmp:
        copy_real_data(tmp)
        write(tmp, "items.json", {"stick": {"kind": "weapon", "description": "x"}})
        result = run_main(tmp)
        check("M.3 broken data stops the game politely: exit code 1, no traceback",
              result.returncode == 1 and "items.json" in result.stdout
              and "damage" in result.stdout and "Traceback" not in result.stderr)

    with tempfile.TemporaryDirectory() as tmp:
        copy_real_data(tmp)
        write(tmp, "rooms.json", '{\n  "cellar": {\n}\n')
        result = run_main(tmp)
        check("M.4 a JSON syntax error is shown with its line",
              result.returncode == 1 and "rooms.json" in result.stdout
              and "line" in result.stdout and "Traceback" not in result.stderr)

    with tempfile.TemporaryDirectory() as tmp:
        result = run_main(tmp)
        check("M.5 an empty data folder is reported as missing files",
              result.returncode == 1 and "not found" in result.stdout.lower()
              and "Traceback" not in result.stderr)

    with tempfile.TemporaryDirectory() as tmp:
        copy_real_data(tmp)
        items = json.loads((Path(tmp) / "items.json").read_text(encoding="utf-8"))
        items["wooden sword"]["damage"] = 7
        write(tmp, "items.json", items)
        code = "import items; print(items.ITEM_CATALOG['wooden sword']['damage'])"
        result = run_python(code, tmp)
        check("M.6 items.json is the only source of item data",
              result.stdout.strip() == "7")

        enemies = json.loads((Path(tmp) / "enemies.json").read_text(encoding="utf-8"))
        enemies["rat"]["hp"] = 99
        write(tmp, "enemies.json", enemies)
        result = run_python("import enemies; print(enemies.create_enemy('rat').hp)", tmp)
        check("M.7 enemies.json is the only source of enemy data",
              result.stdout.strip() == "99")

        rooms = json.loads((Path(tmp) / "rooms.json").read_text(encoding="utf-8"))
        rooms["cellar"]["name"] = "Wine Store"
        write(tmp, "rooms.json", rooms)
        code = "import world; print(world.create_rooms()['cellar']['name'])"
        result = run_python(code, tmp)
        check("M.8 rooms.json is the only source of room data",
              result.stdout.strip() == "Wine Store")

        result = run_python("print('ok')", tmp, stdin="")
        check("M.9 the helper itself works", result.stdout.strip() == "ok")

if __name__ == "__main__":
    test_dataio()
    # Add each line below as you finish that part:
    test_item_data()
    test_enemy_data()
    test_room_data()
    test_cross_checks()
    test_main_program()
    summary()
