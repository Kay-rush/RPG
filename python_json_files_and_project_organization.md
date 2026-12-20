# Working with JSON Files and Organizing Python Projects

# A practical offline reference

This guide uses `mytasks.json` as an example. It covers file paths,
reading and writing JSON, reusable functions, separate modules, project
packages, external data folders, error handling, and good project
organization.

## 1. Understand what JSON becomes in Python

JSON is a text format for storing data. Python's built-in `json` module
converts JSON into ordinary Python objects.

Example file: `mytasks.json`

``` json
{
    "tasks": [
        {
            "id": 1,
            "title": "Learn Python",
            "completed": false
        },
        {
            "id": 2,
            "title": "Practice networking",
            "completed": true
        }
    ]
}
```

When Python loads this file:

-   A JSON object becomes a Python dictionary.
-   A JSON array becomes a Python list.
-   JSON strings become Python strings.
-   JSON numbers become Python numbers.
-   `true` and `false` become `True` and `False`.
-   `null` becomes `None`.

The main functions are:

``` python
import json

data = json.load(file)       # Read JSON from an open file
json.dump(data, file)        # Write Python data to an open file

text = json.dumps(data)      # Convert Python data into a JSON string
data = json.loads(text)      # Convert a JSON string into Python data
```

Important distinction: `load` and `dump` work with file objects. `loads`
and `dumps` work with strings.

## 2. Method one: a relative file path

Project:

``` text
MyProject/
├── main.py
└── mytasks.json
```

In `main.py`:

``` python
import json

with open("mytasks.json", "r", encoding="utf-8") as file:
    data = json.load(file)

print(data)
```

A relative path is interpreted from the process's current working
directory, not necessarily from the directory containing `main.py`.

Check the current working directory with:

``` python
from pathlib import Path

print(Path.cwd())
```

This method is convenient for small projects, but can fail if you launch
the script from another directory.

## 3. Method two: an absolute file path

An absolute path gives the full location of the file.

``` python
import json

file_path = r"C:\Users\Kay\Documents\MyProject\mytasks.json"

with open(file_path, "r", encoding="utf-8") as file:
    data = json.load(file)

print(data)
```

On Windows, a raw string (`r"..."`) avoids treating backslashes as
escape characters. You can also use forward slashes:

``` python
file_path = "C:/Users/Kay/Documents/MyProject/mytasks.json"
```

Advantages: - The script can access a file outside its project folder. -
The location is explicit.

Disadvantages: - Moving the file means changing the path. - A path tied
to one computer may not work on another computer.

## 4. Method three: use pathlib and the script's location

`pathlib` is a modern, convenient way to work with paths.

``` python
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_FILE = BASE_DIR / "mytasks.json"

with JSON_FILE.open("r", encoding="utf-8") as file:
    data = json.load(file)

print(data)
```

Understand the parts:

-   `__file__` is the path of the current Python file.
-   `.resolve()` produces a resolved path.
-   `.parent` gets the directory containing that file.
-   The `/` operator joins path components.

This approach is usually more reliable than a plain relative path
because it is based on the script's location.

## 5. Method four: reusable load and save functions

If several parts of your program need to read or write the same file,
avoid repeating the file-handling code.

``` python
import json
from pathlib import Path

JSON_FILE = Path(__file__).resolve().parent / "mytasks.json"


def load_tasks():
    with JSON_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_tasks(data):
    with JSON_FILE.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


tasks_data = load_tasks()
print(tasks_data)

tasks_data["tasks"][0]["completed"] = True
save_tasks(tasks_data)
```

`indent=4` makes the JSON easier to read. `ensure_ascii=False` preserves
readable non-English characters.

Be aware that opening a file in `"w"` mode replaces its previous
contents. Only call `save_tasks` when you intend to write the updated
data.

## 6. Method five: put file operations in a separate module

A module is simply a Python file that can be imported by another Python
file.

Project:

``` text
MyProject/
├── main.py
├── storage.py
└── mytasks.json
```

`storage.py`:

``` python
import json
from pathlib import Path

JSON_FILE = Path(__file__).resolve().parent / "mytasks.json"


def load_data():
    with JSON_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_data(data):
    with JSON_FILE.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)
```

`main.py`:

``` python
from storage import load_data, save_data

data = load_data()

data["tasks"].append({
    "id": 3,
    "title": "Learn JSON",
    "completed": False
})

save_data(data)
```

Why organize it this way?

-   `main.py` controls the program.
-   `storage.py` handles reading and writing.
-   `mytasks.json` stores the data.

This separation makes the project easier to maintain and test.

## 7. Method six: keep data in a separate folder

You do not have to store JSON beside your Python files.

Project:

``` text
MyProject/
├── main.py
├── storage.py
└── data/
    └── mytasks.json
```

Build the path using `pathlib`:

``` python
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_FILE = BASE_DIR / "data" / "mytasks.json"
```

Then read it:

``` python
import json

with JSON_FILE.open("r", encoding="utf-8") as file:
    data = json.load(file)
```

If the data folder or file might not exist yet, create the folder and
initialise the file:

``` python
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
JSON_FILE = DATA_DIR / "mytasks.json"

DATA_DIR.mkdir(parents=True, exist_ok=True)

if not JSON_FILE.exists():
    initial_data = {"tasks": []}
    with JSON_FILE.open("w", encoding="utf-8") as file:
        json.dump(initial_data, file, indent=4)
```

## 8. Method seven: access a JSON file outside the project

Example:

``` text
Documents/
├── MyProject/
│   └── main.py
└── Storage/
    └── mytasks.json
```

From `main.py`:

``` python
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
JSON_FILE = PROJECT_DIR.parent / "Storage" / "mytasks.json"
```

`PROJECT_DIR.parent` moves up one directory. The remaining path
components locate the JSON file.

Use this when several projects need to use a shared data file. Be
careful if multiple programs might write to it at the same time; JSON
files do not automatically provide database-style locking or
transactions.

## 9. Method eight: use json.dumps and json.loads for JSON text

Sometimes the JSON data is already in a Python string rather than a
file.

``` python
import json

json_text = '{"name": "Kay", "active": true}'

data = json.loads(json_text)
print(data["name"])
```

To turn a Python dictionary into JSON text:

``` python
import json

data = {
    "name": "Kay",
    "active": True
}

json_text = json.dumps(data, indent=4)
print(json_text)
```

This is useful when receiving JSON text from another part of a program,
a message, or an API. It does not itself connect to or save a file.

## 10. Method nine: make a small storage class

For an application with more storage behaviour, you can group the file
path and operations in a class.

``` python
import json
from pathlib import Path


class JSONStorage:
    def __init__(self, file_path):
        self.file_path = Path(file_path)

    def load(self):
        with self.file_path.open("r", encoding="utf-8") as file:
            return json.load(file)

    def save(self, data):
        with self.file_path.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)


storage = JSONStorage(Path(__file__).parent / "mytasks.json")

data = storage.load()
print(data)
```

This can be useful if your application works with more than one JSON
file. It is not necessary for every small script; functions are often
simpler.

## 11. Reading, changing, and saving data

Loading JSON does not create a permanent live connection. It reads the
file at that moment and creates Python objects in memory.

Example:

``` python
data = load_tasks()
```

If another program changes the JSON file afterwards, the `data` variable
does not update automatically. Call `load_tasks()` again to read the
latest file contents.

A basic set of operations (CRUD) looks like this:

``` python
# READ
data = load_tasks()

# CREATE
data["tasks"].append({
    "id": 3,
    "title": "Study pathlib",
    "completed": False
})

# UPDATE
data["tasks"][0]["completed"] = True

# DELETE
data["tasks"] = [
    task for task in data["tasks"]
    if task["id"] != 2
]

# SAVE the changes
save_tasks(data)
```

The example assumes `load_tasks()` and `save_tasks()` have already been
defined.

## 12. Handle common file and JSON errors

A file may be missing, inaccessible, or contain invalid JSON. Handle
expected problems rather than letting the application crash without a
useful explanation.

``` python
import json
from pathlib import Path

JSON_FILE = Path(__file__).resolve().parent / "mytasks.json"


def load_tasks():
    try:
        with JSON_FILE.open("r", encoding="utf-8") as file:
            return json.load(file)

    except FileNotFoundError:
        print("The tasks file does not exist.")
        return {"tasks": []}

    except json.JSONDecodeError:
        print("The tasks file contains invalid JSON.")
        return {"tasks": []}

    except OSError as error:
        print(f"Could not read the file: {error}")
        return {"tasks": []}
```

Important: returning an empty structure after invalid JSON is a recovery
choice, not a repair. Do not automatically save that empty structure
over the damaged file, or you could destroy recoverable data. Consider
making a backup before repairing it.

## 13. Safer saving with a temporary file

If a program is interrupted while writing, a JSON file could be left
incomplete. One improvement is to write to a temporary file first, then
replace the original.

``` python
import json
from pathlib import Path

JSON_FILE = Path(__file__).resolve().parent / "mytasks.json"


def save_tasks(data):
    temporary_file = JSON_FILE.with_suffix(".tmp")

    with temporary_file.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)
        file.flush()

    temporary_file.replace(JSON_FILE)
```

This reduces the chance of leaving a half-written destination file. It
is not a substitute for backups or database transactions, and the
temporary file should be on the same filesystem as the destination.

## 14. Detecting changes made to the JSON file

A normal `json.load()` call does not watch a file. A simple approach is
to compare its modification time periodically:

``` python
from pathlib import Path

JSON_FILE = Path(__file__).resolve().parent / "mytasks.json"

last_modified = JSON_FILE.stat().st_mtime


def file_changed():
    global last_modified

    current_modified = JSON_FILE.stat().st_mtime

    if current_modified != last_modified:
        last_modified = current_modified
        return True

    return False
```

Your program can call `file_changed()` when it is appropriate to check.
If it returns `True`, load the JSON again.

This is only a basic check. File timestamps can have limited precision,
and a file may be in the middle of being written when you read it. For a
robust watcher, a library such as `watchdog` can monitor filesystem
events, but it must be installed first. If you need a completely offline
setup, install it in advance or use a simple periodic check.

## 15. A larger Python project structure

As a project grows, divide it by responsibility.

``` text
MyTasks/
├── main.py
├── config.py
├── storage/
│   ├── __init__.py
│   └── json_storage.py
├── services/
│   ├── __init__.py
│   └── task_service.py
├── data/
│   └── mytasks.json
└── tests/
    └── test_storage.py
```

Possible responsibilities:

-   `main.py`: starts the application and coordinates its parts.
-   `config.py`: shared configuration, such as paths.
-   `storage/json_storage.py`: reads and writes JSON.
-   `services/task_service.py`: task-related rules, such as adding or
    completing tasks.
-   `data/mytasks.json`: saved task data.
-   `tests/`: automated tests.

Example `config.py`:

``` python
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
TASKS_FILE = DATA_DIR / "mytasks.json"
```

Example `storage/json_storage.py`:

``` python
import json
from config import TASKS_FILE


def load_tasks():
    with TASKS_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_tasks(data):
    TASKS_FILE.parent.mkdir(parents=True, exist_ok=True)

    with TASKS_FILE.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)
```

Example `main.py`:

``` python
from storage.json_storage import load_tasks, save_tasks


def main():
    data = load_tasks()
    print(data)


if __name__ == "__main__":
    main()
```

The `if __name__ == "__main__":` guard means `main()` runs when this
file is executed directly, not merely because another module imports it.

For a package layout, run the program from the project root, for
example:

``` bash
python main.py
```

## 16. Which method should you choose?

  -----------------------------------------------------------------------
  Situation                           Suggested approach
  ----------------------------------- -----------------------------------
  One small script and one JSON file  Relative path or `pathlib`

  File must be found regardless of    `pathlib` with `__file__`
  launch directory                    

  Many functions need the same file   Reusable load/save functions

  Application has several Python      Separate storage module
  files                               

  Data belongs in its own folder      `data/` directory and `pathlib`

  Several projects share a data file  External path, with care around
                                      simultaneous writes

  Need to process JSON text in memory `json.loads` and `json.dumps`

  Several files or storage behaviours A storage class

  Need to detect external edits       Periodic timestamp check or a
                                      file-watcher library
  -----------------------------------------------------------------------

## 17. Important JSON limitations

JSON is useful for small configuration files, local settings, simple
task lists, and portable data.

However:

-   JSON does not automatically update Python variables when the file
    changes.
-   JSON does not safely coordinate simultaneous writes from several
    programs.
-   A large JSON file usually has to be loaded and rewritten as a whole.
-   JSON does not provide SQL queries, indexes, or transactions.

If your application grows and needs frequent updates, multiple users, or
reliable concurrent access, consider SQLite. It is built into Python
through the `sqlite3` module and does not require a separate database
server.

## 18. Practice exercises

Try these without copying the solutions immediately.

1.  Create a folder named `JsonPractice`.
2.  Create `main.py` and `mytasks.json` inside it.
3.  Read the JSON file using `open()`.
4.  Read it again using `pathlib`.
5.  Print only the titles of the tasks.
6.  Add a new task to the list.
7.  Change one task's `completed` value.
8.  Save the updated data with `json.dump()`.
9.  Move the JSON file into a folder named `data` and update the path.
10. Move the load and save functions into `storage.py`, then import them
    into `main.py`.
11. Deliberately make the JSON invalid and handle
    `json.JSONDecodeError`.
12. Add a function that deletes a task by its ID.

## 19. Quick reference

``` python
# Imports
import json
from pathlib import Path

# Path beside this script
BASE_DIR = Path(__file__).resolve().parent
JSON_FILE = BASE_DIR / "mytasks.json"

# Read JSON
with JSON_FILE.open("r", encoding="utf-8") as file:
    data = json.load(file)

# Write JSON
with JSON_FILE.open("w", encoding="utf-8") as file:
    json.dump(data, file, indent=4, ensure_ascii=False)

# JSON text to Python objects
data = json.loads('{"tasks": []}')

# Python objects to JSON text
json_text = json.dumps(data, indent=4)

# Check whether a file exists
if JSON_FILE.exists():
    print("File exists")

# Create a directory
(BASE_DIR / "data").mkdir(parents=True, exist_ok=True)
```

**Final recommendation:** Learn `pathlib`, `json.load`, `json.dump`, and
how to separate storage functions into another module. Those four skills
will take you a long way when building Python applications.
