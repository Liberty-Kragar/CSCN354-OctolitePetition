"""
Arena.py - The Arena: a big room (two cells each way: the size of a boss
room, but lined up on the dungeon's grid, so it can have up to eight
doorways, two a side; see Room.split_door_tiles_for) where the player fights
WAVES waves of enemies back to back.

ARENA_CHANCE of floors have an Arena (none on a boss-test floor; on the
third tier, some of those have two: Dungeon.ARENA_TWO_CHANCE), each taking
the place of ROOMS_REPLACED normal ("Encounter") rooms (see
Dungeon._place_arena).
Nothing waits in it when the player walks in: once the doors have shut behind
them, the biome's music fades out for the Arena's (arena_music; if that's
already playing, it plays on: Main.start_arena_music), and the first wave comes
(Main.update_arena). Each wave is WAVE_SIZE enemies (picked like any room's:
Main.spawn_weights), appearing at some of the layout's E marks (a warning
glow there first, WAVE_WARN_TIME); once every one of them is down, the next
wave comes WAVE_GAP later. When the last wave is beaten the doors open, a
reward chest appears, and the biome's music fades back in where it left off.

LAYOUTS holds the Arena's layouts, each 2 * Room.GRID_COLS - 1 by
2 * Room.GRID_ROWS - 1 tiles (two cells sharing the wall between them), drawn
up by the functions below: the same every time.

Usage (Dungeon.py):
    room = Arena.generate_arena_room({"west:1", "north:0"}, palette, rng)
"""

import os
import random

import Assets
import Room

COLS = 2 * Room.GRID_COLS - 1          # 49
ROWS = 2 * Room.GRID_ROWS - 1          # 37

ARENA_CHANCE = 0.5              # Chance (0-1) a floor has an Arena
ROOMS_REPLACED = (3, 4)         # Normal rooms an Arena takes the place of (random, inclusive)
WAVES = 3                       # Waves in an Arena...
WAVE_SIZE = (4, 8)              # ...each this many enemies (random, inclusive)
FIRST_WAVE_DELAY = 1.2          # Seconds after the doors shut before the first wave's warning
WAVE_GAP = 1.5                  # Seconds between clearing a wave and the next one's warning
WAVE_WARN_TIME = 0.9            # Seconds the spots glow before a wave's enemies appear there
MIN_SPAWN_DISTANCE = 5 * Room.TILE_SIZE     # A wave never appears closer than this to the player
ARENA_MUSIC = os.path.join(Assets.MUSIC_DIR, "Other Themes", "Look Outside - Tension.wav")
# Biomes with an Arena theme of their own (by biome name), in ARENA_MUSIC's
# place. Each may have an intro beside it ("<name> (Intro)", see
# Biome.intro_for), played once before the track loops.
BIOME_ARENA_MUSIC = {
    "Library": os.path.join(Assets.MUSIC_DIR, "Other Themes", "Octopath Traveler 2 - Normal Battle 2.wav"),
    "Hell": os.path.join(Assets.MUSIC_DIR, "Other Themes", "DMC5 - Devil Trigger.wav"),
    "Lab": os.path.join(Assets.MUSIC_DIR, "Other Themes", "FFVII Remake - Mako Reactor 1 - Battle Edit.wav"),
    "Sea": os.path.join(Assets.MUSIC_DIR, "Other Themes", "Octopath Traveler 2 - Battle on the Sea!.wav"),
    "Heaven": os.path.join(Assets.MUSIC_DIR, "Other Themes", "Octopath Traveler CotC - The Heavens Battle.wav"),
}


def arena_music(biome_name):
    """The (looping) track for an Arena in the biome named `biome_name`."""
    return BIOME_ARENA_MUSIC.get(biome_name, ARENA_MUSIC)


# --------------------------------------------------------------------------- #
# Layouts
# --------------------------------------------------------------------------- #
def _blank():
    """A COLS x ROWS grid (a list of rows of tile characters): walls all
    round, floor inside."""
    grid = [[Room.WALL if c in (0, COLS - 1) or r in (0, ROWS - 1) else Room.FLOOR
             for c in range(COLS)] for r in range(ROWS)]
    return grid


def _block(grid, col, row, width, height):
    """Wall in the `width` x `height` tiles whose top-left is (col, row)."""
    for r in range(row, row + height):
        for c in range(col, col + width):
            grid[r][c] = Room.WALL


def _finish(grid, spawns):
    """Mark each (col, row) of `spawns` with an E (a spot a wave may appear
    at), put the player's spawn in the middle, and return the grid as a
    layout: a list of row strings."""
    for c, r in spawns:
        grid[r][c] = Room.ENEMY_SPAWN
    grid[ROWS // 2][COLS // 2] = Room.PLAYER_SPAWN
    return ["".join(row) for row in grid]


def _colosseum():
    """A ring of eight stone pillars around an open middle."""
    grid = _blank()
    for col, row in ((10, 7), (22, 4), (36, 7), (5, 16), (41, 16), (10, 27), (22, 30), (36, 27)):
        _block(grid, col, row, 3, 3)
    spawns = [(4, 4), (16, 4), (32, 4), (44, 4), (4, 11), (44, 11), (4, 25), (44, 25),
              (4, 32), (16, 32), (32, 32), (44, 32), (16, 12), (32, 12), (16, 24), (32, 24)]
    return _finish(grid, spawns)


def _four_bastions():
    """A great square block in the middle of each quarter of the room, with
    wide lanes between them crossing at the middle."""
    grid = _blank()
    for col, row in ((8, 6), (34, 6), (8, 25), (34, 25)):
        _block(grid, col, row, 7, 6)
    spawns = [(3, 3), (24, 3), (45, 3), (3, 18), (45, 18), (3, 33), (24, 33), (45, 33),
              (18, 9), (30, 9), (18, 27), (30, 27), (11, 15), (37, 15), (11, 21), (37, 21)]
    return _finish(grid, spawns)


def _sundered_cross():
    """Two long walls crossing the room, broken in the middle (and short of
    the outer walls), splitting it into four quarters joined at the middle
    and around the ends."""
    grid = _blank()
    _block(grid, 7, 17, 14, 3)          # West arm
    _block(grid, 28, 17, 14, 3)         # East arm
    _block(grid, 23, 5, 3, 9)           # North arm
    _block(grid, 23, 23, 3, 9)          # South arm
    spawns = [(5, 5), (17, 9), (31, 9), (43, 5), (5, 31), (17, 27), (31, 27), (43, 31),
              (12, 13), (36, 13), (12, 23), (36, 23), (24, 3), (24, 33), (3, 18), (45, 18)]
    return _finish(grid, spawns)


def _pillar_forest():
    """Rows of small pillars all through the room, a clearing in the middle."""
    grid = _blank()
    for col in (6, 14, 33, 41):
        for row in (6, 13, 22, 29):
            _block(grid, col, row, 2, 2)
    for col in (20, 27):
        for row in (6, 29):
            _block(grid, col, row, 2, 2)
    spawns = [(3, 3), (10, 9), (18, 3), (30, 3), (38, 9), (45, 3), (3, 18), (10, 18),
              (38, 18), (45, 18), (3, 33), (10, 26), (18, 33), (30, 33), (38, 26), (45, 33)]
    return _finish(grid, spawns)


LAYOUTS = {
    "Colosseum": _colosseum(),
    "Four Bastions": _four_bastions(),
    "Sundered Cross": _sundered_cross(),
    "Pillar Forest": _pillar_forest(),
}


def generate_arena_room(doors, palette=None, rng=random, name=None):
    """An Arena with doorways `doors` (of Room.SPLIT_DOORS, e.g. "west:1"),
    in a random layout (or `name`'s). Its E marks are where waves may appear
    (room.arena_spawns), not enemies waiting on the way in."""
    name = name or rng.choice(sorted(LAYOUTS))
    room = Room.Room(name, LAYOUTS[name], doors, palette, any_size=True, split_doors=True)
    room.arena = True
    room.arena_spawns, room.enemy_spawns = room.enemy_spawns, []
    room.arena_waves = [rng.randint(*WAVE_SIZE) for _ in range(WAVES)]
    room.reward_chest = True        # (Beating every wave earns a chest)
    return room
