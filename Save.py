"""
Save.py - The saved run: written when a new run starts and whenever the
player reaches a new dungeon floor, read back by the main menu's Continue,
and deleted when the run ends (defeat, victory, beating the glitched double)
or a new run replaces it (see Main.py).

The save is one JSON file, SAVE_PATH, holding a dict (see
Main.Game.run_save_data for what's in it). Writing goes through a temporary
file first, so a crash mid-save can't leave a broken one behind.

Beside it, the profile (PROFILE_PATH) keeps what lasts between runs: the
unlocked classes, and Main's records of the glitched double's defeat.

Usage:
    import Save
    Save.write(data)            # data: a JSON-friendly dict
    data = Save.read()          # the dict, or None if there's no (good) save
    Save.exists()
    Save.delete()
"""

import json
import os
import sys

# Where the save and profile live: beside the .exe in a PyInstaller build
# (its bundled files are read-only and replaced on every update), else beside
# this file.
DATA_DIR = (os.path.dirname(sys.executable) if getattr(sys, "frozen", False)
            else os.path.dirname(os.path.abspath(__file__)))
SAVE_PATH = os.path.join(DATA_DIR, "savegame.json")
VERSION = 1                     # Saves from another version aren't loaded


def exists():
    """True if there's a save the game can load."""
    return read() is not None


def write(data):
    """Save `data` (a JSON-friendly dict), replacing any old save."""
    data = dict(data, version=VERSION)
    temp = SAVE_PATH + ".tmp"
    try:
        with open(temp, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2)
        os.replace(temp, SAVE_PATH)
        return True
    except OSError as error:
        print(f"Couldn't save the game: {error}")
        return False


def read():
    """The saved dict, or None if there isn't one (or it can't be read)."""
    try:
        with open(SAVE_PATH, encoding="utf-8") as file:
            data = json.load(file)
    except (OSError, ValueError):
        return None
    if not isinstance(data, dict) or data.get("version") != VERSION:
        return None
    return data


# What's unlocked for good (not one run's): PROFILE_PATH, a dict
PROFILE_PATH = os.path.join(DATA_DIR, "profile.json")


def read_profile():
    """The profile dict (empty if there's none, or it can't be read)."""
    try:
        with open(PROFILE_PATH, encoding="utf-8") as file:
            data = json.load(file)
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def write_profile(data):
    """Save the profile dict `data`, replacing the old one (through a
    temporary file, as write does)."""
    temp = PROFILE_PATH + ".tmp"
    try:
        with open(temp, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2)
        os.replace(temp, PROFILE_PATH)
        return True
    except OSError as error:
        print(f"Couldn't save the profile: {error}")
        return False


def class_unlocked(name):
    """True if the class `name` has been unlocked (for every new game)."""
    return name in read_profile().get("unlocked_classes", [])


def unlock_class(name):
    """Unlock the class `name` for good."""
    profile = read_profile()
    unlocked = profile.get("unlocked_classes", [])
    if name not in unlocked:
        profile["unlocked_classes"] = unlocked + [name]
        write_profile(profile)


def lock_class(name):
    """Lock the class `name` again (debug: Main.Game.debug_toggle_merchant, F11)."""
    profile = read_profile()
    profile["unlocked_classes"] = [c for c in profile.get("unlocked_classes", []) if c != name]
    write_profile(profile)


def delete():
    """Remove the save (nothing happens if there isn't one)."""
    try:
        os.remove(SAVE_PATH)
    except FileNotFoundError:
        pass
    except OSError as error:
        print(f"Couldn't delete the save: {error}")
