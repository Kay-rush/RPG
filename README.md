# Text-Based RPG

A small, terminal-based adventure game written in Python. Explore a connected
world, collect and equip gear, fight enemies, and track your character's stats
using simple text commands.

## Requirements

- Python 3.10 or later
- No third-party packages required

## Run the game

From the project directory, start a terminal and run:

```bash
python main.py
```

On some systems, use `python3 main.py` instead. Enter `help` in the game to
see the available commands. Enter `quit` (or `q`) to leave.

## Commands

| Command | What it does |
| --- | --- |
| `look` | Describe the current room; `look <item or enemy>` examines something |
| `go <direction>` | Move through an exit (`north`, `south`, `east`, or `west`) |
| `<direction>` | Move directly, for example `north` or `n` |
| `take <item>` | Pick up an item in the room |
| `inventory` | Show carried items (`inv` or `i` also work) |
| `equip <item>` | Equip a weapon or armor from your inventory |
| `unequip <weapon or armor>` | Unequip your weapon or armor |
| `use <item>` | Use an item in your inventory |
| `attack <enemy>` | Attack an enemy in the current room |
| `drop <item>` | Drop an item in the current room |
| `stats` | Show health, attack, defense, and equipped gear |
| `where` | Show the current room |
| `map` | List rooms visited so far |
| `moves` | Show the number of successful moves |
| `help` | Display in-game help |
| `quit` | End the game (`exit` and `q` also work) |

Commands are case-insensitive. You can enter multiple commands on one line by
separating them with semicolons, for example:

```text
look; go north; inventory
```

## The project

The adventure begins in the cellar and currently spans the cellar, hall, and
garden. Search rooms for items, prepare for encounters, and manage your
equipment and health as you explore.

Key files:

- `main.py` — starts the game
- `game.py` — game loop, commands, movement, and combat
- `parser.py` — interprets player commands and aliases
- `world.py` — rooms, exits, and room descriptions
- `player.py` — player health, inventory, and equipment
- `items.py` and `enemies.py` — item and enemy definitions
- `data/` — JSON data files and `dataio.py` — JSON loading and validation helpers
- `guides/` — project and feature guides

## Run the tests

Run the main test suite from the project directory:

```bash
python tests_all.py
```
