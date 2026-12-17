"""
Room.py - Builds a room from a layout picked at random from a predefined list.

Usage:
    import Room
    room = Room.generate_room()          # random layout
    room = Room.generate_room("Ring")    # a specific layout, by name
    room = Room.generate_room(doors={"north", "east"})   # with doorways
    room = Room.generate_start_room(doors={"west"})      # the starting room

    room.walls              -> list of pygame.Rect the player collides with
    room.spawn_point        -> (x, y) pixel center where the player starts
    room.enemy_spawns       -> list of (x, y) pixel centers marked for enemies
    room.doors              -> set of sides that have a doorway
    room.door_at(rect)      -> side of the doorway `rect` is touching, or None
    room.entry_point(side)  -> (x, y) just inside the doorway on `side`
    room.locked_walls       -> walls plus the doorways, for while it's locked
    room.draw(surface, locked=False)
                            -> draw the floor, walls and doorways (with bars
                               across the doorways when locked)

Rooms are drawn in a palette of colors (DEFAULT_PALETTE, or one passed in).

Doorways sit in the middle of a side: "north", "south", "east" or "west".
Which rooms get which doors is decided by Dungeon.py. A room two cells big
each way (the Arena: split_doors) has two doorways a side instead, one in
the middle of each cell's stretch of wall, named "north:0" (the left one)
and "north:1" (the right), "west:0" (the upper) and "west:1", and so on:
door_side() gives the side any doorway's name is on.

Layouts are plain text grids. Each character is one tile:
    #   wall (solid)
    .   floor
    P   player spawn (floor)        -- exactly one per layout
    E   enemy spawn marker (floor)  -- an enemy spawns here (type picked
                                       using Main.spawn_weights: the
                                       ENEMY_SPAWN_WEIGHTS plus the biome's)
   ' '  void (solid, but not a wall: shots fly over it) -- open air beside
        bridge hallways (the outdoor background shows), and indoors a hole
        or drop (the boss room's hole, the demon room's chasm, the cliff
        room's valley, Ridico's gorge, the fall arena's sky)
    ~   deep water (solid: nobody can wade in, but shots fly over it) --
        the sea room's, a coastal room's flooded edges (flood_edges) and
        the Aquatic Scourge's room
    ^   raised floor (walkable, drawn lighter: the top of a platform)
    =   platform ledge (solid like a wall, but low: shots fly over it)
    s   stairs (walkable: the way up onto a platform)
    c   shop counter (solid like a wall, but low: shots fly over it)

Biome extras (chosen by Dungeon.py from the dungeon's biome):
    boss room -- generate_boss_room() builds the Castle boss arena: twice
                 a normal room's size each way, with a single door and a
                 great hole in the middle through which the animated
                 exalted_four_background shows (see Main.py for the fight).
    angel's arena -- generate_boss_arena() builds the "Exalted Sky", the
                 angel's second arena (see Main.py): a ring of floor round
                 the same hole, open sky all about it, drawn in cloudy
                 BOSS_ARENA_PALETTE colors.
    special rooms -- the sea room, the duel room and the rest (the Profaned
                 Altar's, the Slot Machine's, the NPCs' rooms...) are built in
                 SpecialRooms.py (with what stands in them).
    shop room -- generate_shop_room() builds the merchant's room: a booth
                 against the west or east wall (that side never has a door),
                 closed off by a wooden counter, with the merchant inside it
                 (see Shop.py). shop_stock holds what he sells.
    demon room -- generate_demon_room() builds Hell's "Fallen
                 Abyss": the boss room's size, with one door on its west or
                 east side, and the far side of the room a huge chasm
                 (void, drawn as a dark, red-lit drop; see draw_chasm).
                 Demon Lord Sail rises out of it (see Main.py); once he's
                 beaten a portal opens on the floor (after_portal_spot).
    fall arena -- generate_fall_arena() builds the "Endless Fall", where Sail's
                 true form is fought: a normal room's height and twice its
                 width, all void but a rough, round floating platform in the
                 right half (rock hanging beneath it). Behind it a black-to-
                 red gradient with rocks streaming upward past it, so it
                 seems to be falling (see draw_falling). Sail fills the left
                 half (see Main.py).
    other boss rooms -- each the boss room's size, with one door on its
                 west or east side, built for the biome whose (boss) floor
                 ends in it (in the portal room's place): the Graveyard's
                 cliff room (generate_cliff_room: a valley beyond an
                 overlook), the Crossroads' outcrop over a gorge
                 (generate_outcrop_room), the Library's columned hall
                 (generate_lucian_room), Heaven's sanctum
                 (generate_devourer_room), the Lab's laboratory with its great
                 vat (generate_plague_room), the Sea's island amid deep water
                 (generate_scourge_room) and the ??? biome's bare hall
                 (generate_void_boss_room). Each opens a portal on once its
                 boss is beaten (after_portal_spot).
    portal room -- generate_portal_room() builds the "Portal Chamber": an
                 open room with four pillars around a portal in the middle
                 (portal_spot) that leads on to a new dungeon (see Main.py).
                 No enemies. generate_void_portal_room() is the same room
                 behind the start room's hidden door, its portal black.
    trap room -- generate_trap_room() builds a room shaped for its trap (see
                 TRAP_LAYOUTS and RANDOM_TRAP_LAYOUTS), e.g. the laser
                 turret's round "Laser Chamber": the corners filled in so the
                 room is a blocky circle, with the turret in the middle, the
                 spike grid's plain open "Spike Hall", or a Rolling Gauntlet
                 or Spike Maze laid out fresh each time (see Traps.py).
    duel room -- SpecialRooms.generate_duel_room() builds the Cave's
                 "Swordmaster's Hall": never a north door, and a small
                 raised platform against the north wall where Swordmaster
                 Comatus waits (see Main.py). The platform goes away when
                 his fight begins (remove_platform).
    water     -- floor tiles drawn as shallow water. They slow walking (see
                 WATER_SPEED_FACTOR / speed_factor_at) but don't block
                 movement, shots or line of sight.
    hallways  -- generate_hallway() builds an outdoor "Bridge" room: a stone
                 bridge between two opposite doors over the sunset
                 background (east-west bridges stand on columns rising from
                 below). The bridge, player and enemies are drawn as dark,
                 rim-lit silhouettes (apply_silhouette), with a sunset
                 gradient over everything.

A normal room's layout is GRID_COLS x GRID_ROWS tiles; the room's size in
pixels (one screen's) is that times TILE_SIZE. LAYOUTS holds the normal
rooms' layouts, one picked at random for each room (generate_room). Long
bridges, the boss rooms and the Arena are bigger, and the view scrolls in
them (is_long).

The layouts are drawn with roomy gaps: most passages are 3+ tiles (120 px)
wide, far more than the player's 34 x 34 hitbox (Player.HITBOX_SIZE), so
neither the player nor enemies scrape along walls.

validate_layout checks every layout as its room is built:
    - The P tile has floor on all 8 sides, so the player never starts in a
      wall.
    - The tiles just inside each doorway the room may have (APPROACH_TILES)
      are floor, because that is where the player appears when entering.
"""

import math
import random
import zlib
import pygame

import Assets

# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #
TILE_SIZE = 40
GRID_COLS = 25                  # 25 * 40 = 1000 px
GRID_ROWS = 19                  # 19 * 40 = 760 px

WALL = "#"
FLOOR = "."
PLAYER_SPAWN = "P"
ENEMY_SPAWN = "E"
VOID = " "                      # Solid, shows the outdoor background
DEEP_WATER = "~"                # Solid (can't wade in), shots fly over it
RAISED = "^"                    # Floor on top of a platform (walkable)
LEDGE = "="                     # A platform's edge: solid, but shots fly over it
STAIRS = "s"                    # Steps up onto a platform (walkable)
COUNTER = "c"                   # A shop counter: solid, but shots fly over it
SOLID = (WALL, VOID, DEEP_WATER, LEDGE, COUNTER)

# --- Water ------------------------------------------------------------------ #
WATER_SPEED_FACTOR = 0.5        # Walking speed in water (1.0 = no slowdown)
WATER_POCKETS = (1, 3)          # Pockets per watery room (random, inclusive)
WATER_POCKET_SIZE = (4, 10)     # Tiles per pocket (random, inclusive)

# --- Named rooms, the boss rooms' scenery, decoration, outdoor bridges ------ #
HALLWAY_NAME = "Bridge"
BOSS_ROOM_NAME = "Exalted Hall"
RAISED_LIGHTEN = 16             # How much lighter platform tops are than the floor
SHOP_ROOM_NAME = "Merchant's Corner"
PORTAL_ROOM_NAME = "Portal Chamber"
# Demon Lord Sail's room (Hell; see generate_demon_room): the boss
# room's size, its far side (from the door) a chasm
DEMON_ROOM_NAME = "Fallen Abyss"
DEMON_CHASM_SHARE = 0.42        # Of the room's width that's chasm (on average)
DEMON_CHASM_WOBBLE = 2          # Tiles its edge wanders either way, row to row
# The Guardian of the Tainted Flame's room (the Graveyard; see
# generate_cliff_room): the boss room's size, its far side a cliff over a
# valley, with an overlook jutting out over it where the Guardian stands
CLIFF_ROOM_NAME = "Tainted Overlook"
# Lucian's room (the Library's boss room; see generate_lucian_room): the boss
# room's size, one door on its west or east side, and four stone columns
# (each standing on a COLUMN_SIZE-tile square, its hitbox, and rising another
# COLUMN_RISE tiles, drawn over everything) set COLUMN_OFFSET tiles from its
# middle each way (the COLUMN_* values follow the Plague Doctor's, below)
LUCIAN_ROOM_NAME = "Hall of Whispers"
# The Devourer of Gods' room (Heaven's boss room; see generate_devourer_room):
# the boss room's size, fully enclosed (one door, on its west or east side),
# open floor, and a small summoning circle in its middle (boss_spot) that
# becomes the rift he bursts out of (Main.start_devourer_summon)
DEVOURER_ROOM_NAME = "Sanctum of the Devourer"
# The Plague Doctor's laboratory (the Lab's boss room; see generate_plague_room):
# the boss room's size, one door (west or east), open floor, and at its far
# end, against the far wall, the great vat (PLAGUE_VAT_TILES across and down:
# solid), its glowing green liquid bubbling (Room._draw_great_vat). He stands
# PLAGUE_STAND tiles in front of it, his back to the room.
PLAGUE_ROOM_NAME = "The Laboratory"
PLAGUE_VAT_TILES = (5, 8)
PLAGUE_STAND = 2.5
COLUMN_SIZE = 2
COLUMN_OFFSET = 8
COLUMN_RISE = 4                 # Tiles each column rises above its footprint (drawn
                                # over everything: see Room.draw_overhead)
# Ridico's room (the Crossroads' boss room; see generate_outcrop_room): the
# boss room's size, one door on its west or east side, and nothing but a long
# outcrop of cliff reaching from that door right across to the other end,
# over a gorge far below (drawn by gorge_surface; its rock face hangs under
# the outcrop's south edge, see Room._draw_cliff_face). Its edges wander
# (OUTCROP_WOBBLE) around a profile that's widest by the door
# (OUTCROP_DOOR_HALF rows either side of the middle) and at the far end, where
# Ridico waits (OUTCROP_END_HALF), and narrowest in between (OUTCROP_WAIST_HALF);
# never more than OUTCROP_MAX_WIDTH tiles across. Its far end is rounded
# (OUTCROP_TIP_ROUND tiles of it), OUTCROP_TIP_GAP tiles short of the far side.
OUTCROP_ROOM_NAME = "Unchosen Precipice"
OUTCROP_MAX_WIDTH = 30
OUTCROP_DOOR_HALF = 12
OUTCROP_WAIST_HALF = 6
OUTCROP_END_HALF = 12
OUTCROP_WOBBLE = 2
OUTCROP_TIP_ROUND = 9
OUTCROP_TIP_GAP = 3
OUTCROP_BOSS_IN = 8             # Ridico stands this many tiles in from the tip
GORGE_DEEP = (10, 12, 16)       # The gorge far below: darkest...
GORGE_FLOOR = (24, 28, 32)      # ...its floor...
GORGE_ROCKS = ((34, 36, 38), (28, 30, 33), (40, 42, 44))     # ...boulders and spires...
GORGE_STREAM = (38, 52, 62)     # ...a stream winding along it...
GORGE_MIST = (110, 120, 130)    # ...and mist drifting over it
CLIFF_FACE_DEPTH = (70, 120)    # Pixels of rock face hanging under the outcrop's south edge
VALLEY_SHARE = 0.36             # Of the room's width that's valley, beyond the cliff (on average)
VALLEY_WOBBLE = 2               # Tiles the cliff's edge wanders either way, row to row
OVERLOOK_HALF_ROWS = 6          # The overlook is this many rows either side of the middle...
OVERLOOK_DEPTH = 11             # ...and juts this many tiles out past the cliff's edge
OVERLOOK_MIN_DROP = 6           # Tiles of valley always left beyond its tip
VALLEY_FLOOR = (22, 34, 24)     # The valley far below: grass...
VALLEY_TREES = ((26, 44, 28), (20, 36, 24), (32, 52, 32), (16, 30, 20))   # ...treetops...
VALLEY_RIVER = (44, 60, 72)     # ...a river winding through...
CLIFF_FACE = (62, 60, 56)       # ...and the cliff's rock face dropping down to it
CLIFF_FACE_DARK = (34, 34, 32)
VALLEY_MIST = (150, 165, 170)   # Mist over the valley (thicker the further out)
# Cobblestone floors (a palette with "cobble"; the Graveyard): worn
# through to dirt in patches
COBBLE_PATCH_SCALE = 4          # Tiles across the patch noise's features...
COBBLE_DIRT_FROM = 0.6          # ...dirt shows through where it's above this...
COBBLE_DIRT_SPREAD = 0.16       # ...the stones fully gone this much higher
# Dead grass (a palette with "dead_grass", the Crossroads; see
# Room._draw_dead_grass): bare dirt shows where a second patch noise is above
# GRASS_DIRT_FROM (fully bare GRASS_DIRT_SPREAD higher), and a little along
# the edges of the stone paths (GRASS_PATH_WEAR)
GRASS_DIRT_FROM = 0.66
GRASS_DIRT_SPREAD = 0.14
GRASS_PATH_WEAR = 0.3
PATH_WEAR_MOST = 0.55            # The stone paths themselves are never worn more than this
CHASM_DEEP = (5, 2, 4)          # The bottom of the chasm (far from the edge)...
CHASM_WALL = (34, 16, 18)       # ...its rock face just over the edge...
CHASM_GLOW = (150, 26, 16)      # ...and the red glow from far below
CHASM_EMBERS = 70               # Specks of ember light down in it
COUNTER_TOP = (150, 104, 62)    # Shop counters
COUNTER_PLANK = (124, 84, 48)
COUNTER_FRONT = (98, 64, 36)
COUNTER_EDGE = (58, 38, 20)
LEDGE_FACE_DARKEN = 0.72        # A platform's front face: the wall color, this dark
STAIR_STEPS = 4                 # Steps drawn on each stairs tile
BOSS_ROOM_SCALE = 2             # Twice a normal room's width and height
BOSS_HOLE_RADII = (12, 9)       # Tiles: the hole is an ellipse this big
                                # (across, down) around the room's center
BOSS_BACKGROUND = "exalted_four_background_sheet.png"   # Seen through the hole
BOSS_BACKGROUND_FRAMES = 6      # Frames side by side in the sheet, looped
BOSS_BACKGROUND_FPS = 8
HOLE_PARALLAX = 0.25            # The background in the hole is far below: as the
                                # view moves, it slides this fraction of the way
                                # with it, so the part seen through the hole pans
HOLE_LIP_COLOR_ALPHA = 120      # Shadow just inside the hole's top edge
# Sail's true form's arena (see generate_fall_arena)
FALL_ARENA_NAME = "Endless Fall"
FALL_ARENA_SIZE = (2, 1)        # Normal rooms wide, tall
FALL_UNDERSIDE_PER_TILE = 12    # Pixels of rock under a column of floor per tile of it (to the
                                # most, FALL_UNDERSIDE_DEPTH)
FALL_PLATFORM_CENTER = (30, 9)  # Tiles: the platform's middle (before it's slid, below)
FALL_PLATFORM_RADII = (16.5, 7.2)   # Tiles across, down (before its rough edge)
FALL_PLATFORM_ROUGHNESS = 0.1   # How much its edge wanders in and out (share of the radius;
                                # a different, random shape every time)
# The whole platform is slid sideways so its left tip, in the rows beside
# Sail's body (FALL_PLATFORM_REACH_ROWS), reaches exactly this column:
# standing there, the player just touches his hitbox (its right edge is at
# 488 px, see SailTrueBoss.LEFT; this column starts at 480)
FALL_PLATFORM_LEFT_COL = 12
FALL_PLATFORM_REACH_ROWS = (4, 13)
FALL_UNDERSIDE_DEPTH = 150      # Pixels of rock hanging under its middle
FALL_ROCK_FACE = ((86, 58, 58), (24, 12, 14))   # The rock under it: top, bottom
FALL_GRADIENT = ((0, 0, 0), (130, 14, 18))      # The background: top, bottom
FALL_ROCKS = 46                 # Rocks streaming upward past it...
FALL_ROCK_SIZE = (6, 46)        # ...pixels across (random; bigger ones are nearer...)
FALL_ROCK_SPEED = (160, 620)    # ...and faster, pixels/second)
FALL_ROCK_COLOR = (44, 26, 28)
FALL_ROCK_RIM = (190, 50, 40)   # Lit from below by the red glow
# The angel's second arena (see generate_boss_arena): a ring of floor around
# the same hole, the vortex below on every side.
BOSS_ARENA_NAME = "Exalted Sky"
BOSS_ARENA_OUTER_RADII = (20, 15)   # Tiles: the ring's outer edge (an ellipse)
# The arena floats in the sky, so it's drawn in soft gray-whites, like
# clouds, whatever the dungeon's biome (these replace the biome's colors).
BOSS_ARENA_PALETTE = {
    "floor_a":     (206, 210, 218),
    "floor_b":     (194, 199, 208),
    "wall":        (168, 174, 186),
    "wall_top":    (226, 230, 236),
    "wall_shadow": (140, 146, 160),
    "door":        (120, 126, 140),
    "door_frame":  (236, 238, 242),
}
LONG_BRIDGE_SCALE = 2           # Long bridges are this many rooms long
# Parallax: the sunset backdrop is bigger than the screen and slides as the
# player crosses an outdoor room, more slowly than the bridge scrolls.
PARALLAX_MARGIN = 120           # Extra backdrop (px) in a normal-size room
PARALLAX_FACTOR = 0.35          # Backdrop speed relative to the bridge when
                                # the view scrolls (1 = same speed)
OUTDOOR_BACKGROUND = "Sand Wilderness BG.png"   # In assets/Sprites
# Stone bridge
BRICK_LONG = 24                 # Brick size in pixels (long side runs along
BRICK_SHORT = 12                # the bridge), mortar lines included
MORTAR = 2
PARAPET_THICKNESS = 8           # Low stone walls along both edges
# Columns under east-west bridges, dropping out of sight below
COLUMN_SPACING = 200            # Pixels between column centers
COLUMN_WIDTH = 56
CAPITAL_OVERHANG = 8            # The wider block where a column meets the deck
CAPITAL_HEIGHT = 14
COLUMN_FADE_ALPHA = 230         # How dark the columns get at the bottom

# Everything in front of the sunset (bridge, columns, player, enemies) is
# drawn as a dark silhouette, with a warm rim where the light catches it.
SILHOUETTE_TINT = (88, 56, 64)  # Multiplied into the colors (255 = unchanged)
RIM_COLOR = (255, 168, 96)
RIM_THICKNESS = 2               # Pixels of rim along sunlit (top) edges
# Sunset tint laid over outdoor rooms: (fraction down the screen, RGBA)
SUNSET_GRADIENT = [
    (0.0, (255, 170, 90, 70)),      # Warm orange glow at the top
    (0.5, (255, 100, 70, 45)),      # Red-orange through the middle
    (1.0, (110, 50, 120, 95)),      # Dusky purple at the bottom
]

# Colors. A room is drawn with a palette (a dict with these keys); the
# dungeon's biome picks one (see Biome.py). This is the fallback.
DEFAULT_PALETTE = {
    "floor_a":     (44, 44, 56),
    "floor_b":     (40, 40, 51),    # Alternating tiles: a subtle checkerboard
    "wall":        (92, 88, 110),
    "wall_top":    (128, 122, 150), # Lighter top edge to fake some depth
    "wall_shadow": (28, 28, 36),    # Shadow cast onto the floor below a wall
    "door":        (14, 14, 20),    # The dark opening of a doorway
    "door_frame":  (160, 140, 100), # Strip along the inner edge of a doorway
    "water":       (46, 84, 130),   # Shallow water pockets
    "water_light": (96, 146, 196),  # Ripples on the water
    "stone_a":     (176, 124, 96),  # Bridge bricks (two shades, mixed)
    "stone_b":     (156, 106, 82),
    "mortar":      (96, 64, 52),
    "parapet":     (198, 146, 112), # Low walls along the bridge edges
    "deep_water":  (14, 30, 66),    # Deep water (the sea room)
    "deep_water_light": (44, 80, 132),  # Its waves
    "shore":       (150, 190, 230), # Foam where deep water meets the floor
}
WALL_TOP_HEIGHT = 8
SHADOW_HEIGHT = 6
# Wooden floors (a palette with "plank_a"; the Library): boards running
# left-right, this many per tile, each this many tiles long (their ends
# staggered from board to board)
WOOD_PLANKS = 4
WOOD_BOARD_TILES = 2
MARBLE_SLAB = 2                 # Marble walls: slabs this many tiles square, veins running across them
SAND_REACH = (2, 3)             # Sea floors: sand this many tiles out from any water (by spot)
CARPET_DEPTH = 3                # Library floors: a carpet this many tiles in from each door
MUD_FROM = 0.6                 # Graveyard floors: muddy grass where the (separate) patch noise is above this
MUSHROOM_CLUSTERS = (3, 6)      # Cave floors: clusters of glowing mushrooms in a room (random, inclusive)...
MUSHROOM_LIGHT = 74             # ...each lighting this far round it in the dark (pixels)...
MUSHROOM_PULSE = 5              # ...its light swelling and shrinking by this much
STREWN_BOOKS = (8, 15)          # Library floors: books and loose pages lying about (random, inclusive)
PUDDLES = (2, 5)                # Rainy floors: puddles in a room (random, inclusive)...
PUDDLE_RIPPLE = 1.3             # ...each with a raindrop's ripple spreading in it about this often (seconds)
CLOUD_SPACING = 42              # Cloud floors: a billow (maybe) every this many pixels each way
LAVA_CRACKS = (2, 4)            # Lava floors: cracks across a room's floor (random, inclusive)...
LAVA_CRACK_STEPS = (14, 30)     # ...each this many steps long...
LAVA_CRACK_STEP = 12            # ...of about this many pixels
STUMP_CHANCE = 0.07             # Cobbled walls: chance an outer wall tile is a tree stump instead...
TREE_CHANCE = 0.45              # ...and that a stump (on a side or the bottom wall) still has its tree...
TREE_HEIGHT = (3, 5)            # ...rising this many tiles above it (random, inclusive; at most a
                                # tile less than the stump's row, so its crown stays in the room)
TREE_HEADROOM = 2               # (Tiles of room left in a tree's picture above its crown, and...
TREE_WIDTH = 9                  # ...how many tiles wide it is: so no leaf is ever cut off)
BRICK_HEIGHT = 10               # Brick walls: each course of bricks this many pixels high...
BRICK_LENGTH = 20               # ...each brick this long, every other course shifted half a brick
WALL_BOARDS = 3                 # Wooden walls: boards across each tile (running up and down)...
WALL_BOARD_TILES = 3            # ...each this many tiles long, their ends staggered
# Bookcases (a palette with "bookcase_frame"; the Library's central blocks):
# shelves of books on the side facing the viewer, a frame this thick at the
# case's ends
BOOKCASE_SHELVES = 2
BOOKCASE_SIDE = 4
DOOR_FRAME_THICKNESS = 4

# Locked doors (while enemies are left in the room) get bars across them.
LOCKED_DOOR_COLOR = (60, 18, 22)
LOCKED_BAR_COLOR = (200, 70, 70)
LOCKED_BAR_SPACING = 12
LOCKED_BAR_WIDTH = 4

# --- Doors ------------------------------------------------------------------ #
SIDES = ("north", "south", "east", "west")
OPPOSITE = {"north": "south", "south": "north", "east": "west", "west": "east"}

# Doorways are DOOR_WIDTH tiles wide, centered on each wall.
DOOR_WIDTH = 3


def door_lines(cols, rows):
    """The columns used by north/south doorways and the rows used by
    east/west doorways, for a room `cols` x `rows` tiles."""
    mid_col, mid_row = cols // 2, rows // 2
    return ([mid_col - DOOR_WIDTH // 2 + i for i in range(DOOR_WIDTH)],
            [mid_row - DOOR_WIDTH // 2 + i for i in range(DOOR_WIDTH)])


def door_tiles_for(cols, rows):
    """Wall tiles (col, row) opened up for a doorway on each side."""
    door_cols, door_rows = door_lines(cols, rows)
    return {
        "north": [(c, 0) for c in door_cols],
        "south": [(c, rows - 1) for c in door_cols],
        "west":  [(0, r) for r in door_rows],
        "east":  [(cols - 1, r) for r in door_rows],
    }


def approach_tiles_for(cols, rows):
    """Floor tiles just inside each doorway (two tiles deep). The player
    appears in the middle of this area when entering through that door."""
    door_cols, door_rows = door_lines(cols, rows)
    return {
        "north": [(c, r) for c in door_cols for r in (1, 2)],
        "south": [(c, r) for c in door_cols for r in (rows - 3, rows - 2)],
        "west":  [(c, r) for c in (1, 2) for r in door_rows],
        "east":  [(c, r) for c in (cols - 3, cols - 2) for r in door_rows],
    }


def door_side(door):
    """The side a doorway is on: "north" for "north", or for a big room's
    "north:1" (see split_door_tiles_for)."""
    return door.split(":")[0]


def split_door_tiles_for(cols, rows):
    """For a room two cells big each way (the Arena): (doorway tiles, the
    floor tiles just inside them), each keyed "side:i" -- two doorways a
    side, each in the middle of one cell's stretch of that wall, so each
    lines up with the doorway of a normal room in the cell beside it."""
    half = DOOR_WIDTH // 2
    mid_cols = [GRID_COLS // 2, GRID_COLS - 1 + GRID_COLS // 2]
    mid_rows = [GRID_ROWS // 2, GRID_ROWS - 1 + GRID_ROWS // 2]
    doors, approach = {}, {}
    for i in range(2):
        across = [mid_cols[i] - half + k for k in range(DOOR_WIDTH)]
        down = [mid_rows[i] - half + k for k in range(DOOR_WIDTH)]
        doors[f"north:{i}"] = [(c, 0) for c in across]
        doors[f"south:{i}"] = [(c, rows - 1) for c in across]
        doors[f"west:{i}"] = [(0, r) for r in down]
        doors[f"east:{i}"] = [(cols - 1, r) for r in down]
        approach[f"north:{i}"] = [(c, r) for c in across for r in (1, 2)]
        approach[f"south:{i}"] = [(c, r) for c in across for r in (rows - 3, rows - 2)]
        approach[f"west:{i}"] = [(c, r) for c in (1, 2) for r in down]
        approach[f"east:{i}"] = [(c, r) for c in (cols - 3, cols - 2) for r in down]
    return doors, approach


SPLIT_DOORS = tuple(f"{side}:{i}" for side in SIDES for i in range(2))     # All eight

_DOOR_COLS, _DOOR_ROWS = door_lines(GRID_COLS, GRID_ROWS)
_MID_COL, _MID_ROW = GRID_COLS // 2, GRID_ROWS // 2

# For a normal-size room. Every layout must keep its APPROACH_TILES clear,
# whether or not that room ends up with a door there.
DOOR_TILES = door_tiles_for(GRID_COLS, GRID_ROWS)
APPROACH_TILES = approach_tiles_for(GRID_COLS, GRID_ROWS)

# --------------------------------------------------------------------------- #
# Layouts
# --------------------------------------------------------------------------- #
LAYOUTS = {
    "Open Arena": [
        "#########################",
        "#.......................#",
        "#.......................#",
        "#.......................#",
        "#...E...............E...#",
        "#.......................#",
        "#.......................#",
        "#.......................#",
        "#.......................#",
        "#...........P...........#",
        "#.......................#",
        "#.......................#",
        "#.......................#",
        "#.......................#",
        "#...E...............E...#",
        "#.......................#",
        "#.......................#",
        "#.......................#",
        "#########################",
    ],
    "Four Pillars": [
        "#########################",
        "#.......................#",
        "#.......................#",
        "#..E.................E..#",
        "#.....###.......###.....#",
        "#.....###.......###.....#",
        "#.....###.......###.....#",
        "#.......................#",
        "#.......................#",
        "#...........P...........#",
        "#.......................#",
        "#.......................#",
        "#.....###.......###.....#",
        "#.....###.......###.....#",
        "#.....###.......###.....#",
        "#..E.................E..#",
        "#.......................#",
        "#.......................#",
        "#########################",
    ],
    "Broken Cross": [
        "#########################",
        "#.......................#",
        "#.......................#",
        "#.......................#",
        "#...E......###......E...#",
        "#..........###..........#",
        "#..........###..........#",
        "#.......................#",
        "#.......................#",
        "#...#####...P...#####...#",
        "#.......................#",
        "#.......................#",
        "#..........###..........#",
        "#..........###..........#",
        "#...E......###......E...#",
        "#.......................#",
        "#.......................#",
        "#.......................#",
        "#########################",
    ],
    "Ring": [
        "#########################",
        "#.......................#",
        "#.......................#",
        "#..E.................E..#",
        "#.....#####...#####.....#",
        "#.....#####...#####.....#",
        "#.....##.........##.....#",
        "#.....##.........##.....#",
        "#.......................#",
        "#...........P...........#",
        "#.......................#",
        "#.....##.........##.....#",
        "#.....##.........##.....#",
        "#.....#####...#####.....#",
        "#.....#####...#####.....#",
        "#..E.................E..#",
        "#.......................#",
        "#.......................#",
        "#########################",
    ],
    "Columns": [
        "#########################",
        "#.......................#",
        "#.....E...........E.....#",
        "#.......................#",
        "#...#...#...#...#...#...#",
        "#.......................#",
        "#.......................#",
        "#.......................#",
        "#.......................#",
        "#...#...#...P...#...#...#",
        "#.......................#",
        "#.......................#",
        "#.......................#",
        "#.......................#",
        "#...#...#...#...#...#...#",
        "#.......................#",
        "#.....E...........E.....#",
        "#.......................#",
        "#########################",
    ],
    "Split Hall": [
        "#########################",
        "#.......................#",
        "#.......................#",
        "#.......................#",
        "#...E...............E...#",
        "#...........E...........#",
        "#.......................#",
        "#.......................#",
        "#.......................#",
        "#...######.....######...#",
        "#.......................#",
        "#.......................#",
        "#.......................#",
        "#...........P...........#",
        "#.......................#",
        "#.......................#",
        "#.......................#",
        "#.......................#",
        "#########################",
    ],
    "Corners": [
        "#########################",
        "#.......................#",
        "#.......................#",
        "#.......................#",
        "#...#####.......#####...#",
        "#...#...............#...#",
        "#...#.E...........E.#...#",
        "#...#...............#...#",
        "#.......................#",
        "#...........P...........#",
        "#.......................#",
        "#...#...............#...#",
        "#...#.E...........E.#...#",
        "#...#...............#...#",
        "#...#####.......#####...#",
        "#.......................#",
        "#.......................#",
        "#.......................#",
        "#########################",
    ],
    "Diamond": [
        "#########################",
        "#.......................#",
        "#.......................#",
        "#...E...............E...#",
        "#.......................#",
        "#...........#...........#",
        "#..........###..........#",
        "#.........#####.........#",
        "#........#######........#",
        "#....P..#########.......#",
        "#........#######........#",
        "#.........#####.........#",
        "#..........###..........#",
        "#...........#...........#",
        "#.......................#",
        "#...E...............E...#",
        "#.......................#",
        "#.......................#",
        "#########################",
    ],
    "Zigzag": [
        "#########################",
        "#.......................#",
        "#.......................#",
        "#...P...............E...#",
        "#.......................#",
        "#.......................#",
        "################........#",
        "#.......................#",
        "#.......................#",
        "#...........E...........#",
        "#.......................#",
        "#.......................#",
        "#........################",
        "#.......................#",
        "#.......................#",
        "#...E...............E...#",
        "#.......................#",
        "#.......................#",
        "#########################",
    ],
    "Bunker": [
        "#########################",
        "#.......................#",
        "#.......................#",
        "#..E.................E..#",
        "#....##...........##....#",
        "#....##....###....##....#",
        "#.......................#",
        "#.......................#",
        "#......##.......##......#",
        "#......##...P...##......#",
        "#......##.......##......#",
        "#.......................#",
        "#.......................#",
        "#....##....###....##....#",
        "#....##...........##....#",
        "#..E.................E..#",
        "#.......................#",
        "#.......................#",
        "#########################",
    ],
}


# The room the player starts in. It's kept out of LAYOUTS so random rooms
# never use it, and it has no enemy spawns.
START_LAYOUT_NAME = "Sanctum"
START_LAYOUT = [
    "#########################",
    "#.......................#",
    "#.......................#",
    "#.......................#",
    "#...##.............##...#",
    "#...##......#......##...#",
    "#.......................#",
    "#.......................#",
    "#.......................#",
    "#.......#...P...#.......#",
    "#.......................#",
    "#.......................#",
    "#.......................#",
    "#...##......#......##...#",
    "#...##.............##...#",
    "#.......................#",
    "#.......................#",
    "#.......................#",
    "#########################",
]


# The portal room: open, with four pillars set around the middle, where the
# portal stands (P). No enemy spawns.
PORTAL_LAYOUT = [
    "#########################",
    "#.......................#",
    "#.......................#",
    "#.......................#",
    "#.......................#",
    "#.......##.....##.......#",
    "#.......##.....##.......#",
    "#.......................#",
    "#.......................#",
    "#...........P...........#",
    "#.......................#",
    "#.......................#",
    "#.......##.....##.......#",
    "#.......##.....##.......#",
    "#.......................#",
    "#.......................#",
    "#.......................#",
    "#.......................#",
    "#########################",
]


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def tile_rect(col, row):
    """Pixel rect of the tile at (col, row)."""
    return pygame.Rect(col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE)


def tile_center(col, row):
    return tile_rect(col, row).center


def tiles_rect(tiles):
    """One pixel rect covering every (col, row) tile in `tiles`."""
    rects = [tile_rect(c, r) for c, r in tiles]
    return rects[0].unionall(rects[1:])


def rect_minus(rect, hole):
    """The parts of `rect` outside `hole`, as up to four rects (just `rect`
    if they don't overlap)."""
    hole = rect.clip(hole)
    if not hole.width or not hole.height:
        return [rect]
    pieces = [pygame.Rect(rect.left, rect.top, rect.width, hole.top - rect.top),           # Above
              pygame.Rect(rect.left, hole.bottom, rect.width, rect.bottom - hole.bottom),   # Below
              pygame.Rect(rect.left, hole.top, hole.left - rect.left, hole.height),         # Left
              pygame.Rect(hole.right, hole.top, rect.right - hole.right, hole.height)]      # Right
    return [piece for piece in pieces if piece.width > 0 and piece.height > 0]


def validate_layout(name, layout, door_sides=SIDES, cols=GRID_COLS, rows=GRID_ROWS,
                    approach=None):
    """Raise ValueError if a layout is the wrong size (normally GRID_COLS x
    GRID_ROWS), has a bad spawn, or blocks a doorway on any of `door_sides`
    (normally all four; `approach`: the tiles inside each, if not a normal
    room's)."""
    if len(layout) != rows:
        raise ValueError(f"Layout '{name}' has {len(layout)} rows, "
                         f"expected {rows}")
    for row, line in enumerate(layout):
        if len(line) != cols:
            raise ValueError(f"Layout '{name}' row {row} has {len(line)} "
                             f"columns, expected {cols}")
        bad = set(line) - {WALL, FLOOR, PLAYER_SPAWN, ENEMY_SPAWN, VOID, DEEP_WATER,
                           RAISED, LEDGE, STAIRS, COUNTER}
        if bad:
            raise ValueError(f"Layout '{name}' row {row} has unknown "
                             f"tile(s): {''.join(sorted(bad))}")

    spawns = [(c, r) for r, line in enumerate(layout)
              for c, ch in enumerate(line) if ch == PLAYER_SPAWN]
    if len(spawns) != 1:
        raise ValueError(f"Layout '{name}' needs exactly one '{PLAYER_SPAWN}', "
                         f"found {len(spawns)}")

    col, row = spawns[0]
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if layout[row + dr][col + dc] in SOLID:
                raise ValueError(f"Layout '{name}': the '{PLAYER_SPAWN}' tile "
                                 f"needs floor on all 8 sides")

    if approach is None:
        approach = approach_tiles_for(cols, rows)
    for side in door_sides:
        for c, r in approach[side]:
            if layout[r][c] in SOLID:
                raise ValueError(f"Layout '{name}': tile ({c}, {r}) must be "
                                 f"floor so the {side} doorway isn't blocked")


# --------------------------------------------------------------------------- #
# Room
# --------------------------------------------------------------------------- #
_background_cache = {}      # (filename, size) -> scaled Surface
_gradient_cache = {}        # (size, strength) -> Surface


def outdoor_background(size):
    """The sunset backdrop scaled (keeping its pixel look) to cover `size`.
    Falls back to a plain dusk color if the image is missing."""
    key = (OUTDOOR_BACKGROUND, size)
    if key not in _background_cache:
        surface = pygame.Surface(size)
        try:
            image = pygame.image.load(Assets.sprite(OUTDOOR_BACKGROUND))
            scale = max(size[0] / image.get_width(), size[1] / image.get_height())
            scaled = pygame.transform.scale(
                image, (round(image.get_width() * scale),
                        round(image.get_height() * scale)))
            surface.blit(scaled, scaled.get_rect(center=(size[0] // 2, size[1] // 2)))
        except (pygame.error, FileNotFoundError) as error:
            print(f"Couldn't load {OUTDOOR_BACKGROUND}: {error}")
            surface.fill((70, 40, 60))
        _background_cache[key] = surface
    return _background_cache[key]


def sunset_gradient(size, strength=1.0):
    """A see-through vertical sunset tint (SUNSET_GRADIENT) of `size`, its
    opacity times `strength` (e.g. Heaven's fainter one: Biome "sunset")."""
    key = (tuple(size), strength)
    if key not in _gradient_cache:
        width, height = size
        surface = pygame.Surface(size, pygame.SRCALPHA)
        stops = SUNSET_GRADIENT
        for y in range(height):
            t = y / max(1, height - 1)
            for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
                if t0 <= t <= t1:
                    f = (t - t0) / (t1 - t0) if t1 > t0 else 0
                    color = [round(a + (b - a) * f) for a, b in zip(c0, c1)]
                    break
            color[3] = round(color[3] * strength)
            pygame.draw.line(surface, color, (0, y), (width - 1, y))
        _gradient_cache[key] = surface
    return _gradient_cache[key]


_fade_cache = {}            # (width, height) -> Surface


def vertical_fade(width, height):
    """A gray ramp from black at the top to COLUMN_FADE_ALPHA at the bottom.
    Subtracted from something (BLEND_RGB_SUB), it darkens it downward."""
    key = (width, height)
    if key not in _fade_cache:
        surface = pygame.Surface(key)
        for y in range(height):
            v = round(COLUMN_FADE_ALPHA * y / max(1, height - 1))
            pygame.draw.line(surface, (v, v, v), (0, y), (width - 1, y))
        _fade_cache[key] = surface
    return _fade_cache[key]


def _tile_hash(a, b):
    """A steady pseudo-random number (0-65535) for a pair of numbers (e.g. a
    tile's column and row), so decoration looks random but never changes."""
    h = (a * 73856093) ^ (b * 19349663) ^ 0x5BD1E995
    h ^= h >> 13
    h = (h * 0x27D4EB2D) & 0xFFFFFFFF
    return (h ^ (h >> 15)) & 0xFFFF


def _draw_shell(surface, center, color, rng):
    """A little shell lying on the floor, turned any way: a scallop (a
    ribbed fan) or a spiral whelk."""
    x, y = center
    dark = _darken(color, 0.7)
    turn = rng.uniform(0, math.tau)

    def at(dx, dy):
        c, s = math.cos(turn), math.sin(turn)
        return (x + dx * c - dy * s, y + dx * s + dy * c)

    if rng.random() < 0.6:
        # A scallop: a fan of ribs from its hinge
        size = rng.randint(5, 7)
        fan = [at(0, size * 0.6)] + [at(math.cos(a) * size, -math.sin(a) * size + size * 0.4)
                                     for a in [math.pi * i / 6 for i in range(7)]]
        pygame.draw.polygon(surface, dark, [(px + 1, py + 1) for px, py in fan])
        pygame.draw.polygon(surface, color, fan)
        for i in (1, 3, 5):
            a = math.pi * i / 6
            pygame.draw.line(surface, dark, at(0, size * 0.6),
                             at(math.cos(a) * size * 0.9, -math.sin(a) * size * 0.9 + size * 0.4))
    else:
        # A whelk: a spiral coming to a point
        size = rng.randint(3, 4)
        body = [at(-size, 0), at(0, -size), at(size * 2.2, 0), at(0, size)]
        pygame.draw.polygon(surface, dark, [(px + 1, py + 1) for px, py in body])
        pygame.draw.polygon(surface, color, body)
        pygame.draw.circle(surface, dark, [round(v) for v in at(-size * 0.2, 0)], max(1, size - 1), 1)
        pygame.draw.line(surface, dark, at(size * 0.6, -size * 0.4), at(size * 1.6, 0))


# Light thrown up off the water, rippling across a coastal cavern (a palette
# with "caustics": that's the brightest it adds): two drifting nets of light
# (CAUSTIC_TILE pixels square, tiling), crossing over each other
CAUSTIC_TILE = (288, 360)               # Pixels square, for each of the two nets
CAUSTIC_CELLS = (9, 11)                 # Cells across each net's tile
CAUSTIC_DRIFT = ((14, 9), (-11, 13))    # Pixels/second each drifts...
CAUSTIC_SWAY = (18, 24)                 # ...swaying this many pixels...
CAUSTIC_SWAY_SPEED = (0.5, 0.37)        # ...this fast (radians/second)
_caustic_cache = {}


def caustic_net(which, color):
    """One of the nets of light (0 or 1): a tileable square of soft, bright
    lines meeting in a web (the edges of cells around random points), on
    black, so it can be added onto the scene."""
    key = (which, tuple(color))
    if key not in _caustic_cache:
        low = 96                            # Worked out small, then smoothed up
        rng = random.Random(4049 + which * 977)
        points = [(rng.uniform(0, low), rng.uniform(0, low)) for _ in range(CAUSTIC_CELLS[which])]
        phases = [rng.uniform(0, math.tau) for _ in range(4)]
        net = pygame.Surface((low, low))
        wave = math.tau / low
        for gy in range(low):
            for gx in range(low):
                # (Wobbled, so the lines ripple like light off water rather
                # than run straight: by whole waves across, so it still tiles)
                x = gx + 3.0 * math.sin(gy * wave * 2 + phases[0]) + 1.5 * math.sin(gy * wave * 5 + phases[1])
                y = gy + 3.0 * math.sin(gx * wave * 2 + phases[2]) + 1.5 * math.sin(gx * wave * 4 + phases[3])
                x, y = x % low, y % low
                d1 = d2 = 1e9
                for px, py in points:
                    dx = abs(x - px)
                    dy = abs(y - py)
                    dx, dy = min(dx, low - dx), min(dy, low - dy)     # (Wrapping round: it tiles)
                    d = dx * dx + dy * dy
                    if d < d1:
                        d1, d2 = d, d1
                    elif d < d2:
                        d2 = d
                edge = math.sqrt(d2) - math.sqrt(d1)
                glow = max(0.0, 1 - edge / 2.4) ** 1.8
                net.set_at((gx, gy), tuple(round(c * glow) for c in color))
        size = CAUSTIC_TILE[which]
        _caustic_cache[key] = pygame.transform.smoothscale(net, (size, size))
    return _caustic_cache[key]


def draw_caustics(surface, view, color, time_ms=None):
    """The rippling light off the water over `view` (room coordinates) of
    `surface`: the two nets, drifting and swaying different ways, added on."""
    t = (pygame.time.get_ticks() if time_ms is None else time_ms) / 1000
    clip = surface.get_clip()
    surface.set_clip(view.clip(surface.get_rect()))
    for which in (0, 1):
        net = caustic_net(which, color)
        size = net.get_width()
        vx, vy = CAUSTIC_DRIFT[which]
        sway = CAUSTIC_SWAY[which] * math.sin(t * CAUSTIC_SWAY_SPEED[which] + which)
        ox = (t * vx + sway) % size
        oy = (t * vy + CAUSTIC_SWAY[which] * math.cos(t * CAUSTIC_SWAY_SPEED[which] * 1.3)) % size
        left = view.left - (view.left - ox) % size
        top = view.top - (view.top - oy) % size
        y = top
        while y < view.bottom:
            x = left
            while x < view.right:
                surface.blit(net, (round(x), round(y)), special_flags=pygame.BLEND_RGB_ADD)
                x += size
            y += size
    surface.set_clip(clip)


def _lighten(color, amount):
    return tuple(max(0, min(255, c + amount)) for c in color)


def _mix(color, other, share):
    """`color` moved `share` (0-1) of the way to `other`."""
    return tuple(round(a + (b - a) * share) for a, b in zip(color, other))


def _darken(color, factor):
    return tuple(round(c * factor) for c in color)


def draw_bricks(surface, rect, colors, along_x=True):
    """Fill `rect` with bricks in a running bond (each row offset by half a
    brick). Bricks are laid lengthwise along x if `along_x`, else along y.
    Shades alternate between colors["stone_a"] and ["stone_b"] in a fixed
    pseudo-random pattern, with colors["mortar"] lines between."""
    surface.fill(colors["mortar"], rect)
    long_side, short_side = BRICK_LONG, BRICK_SHORT
    course_count = (rect.height if along_x else rect.width) // short_side + 1
    for course in range(course_count):
        offset = (long_side // 2) * (course % 2)
        span = rect.width if along_x else rect.height
        for i, start in enumerate(range(-offset, span, long_side)):
            shade = colors["stone_a"] if (course * 7 + i * 13) % 5 < 3 else colors["stone_b"]
            if along_x:
                brick = pygame.Rect(rect.left + start, rect.top + course * short_side,
                                    long_side - MORTAR, short_side - MORTAR)
            else:
                brick = pygame.Rect(rect.left + course * short_side, rect.top + start,
                                    short_side - MORTAR, long_side - MORTAR)
            surface.fill(shade, brick.clip(rect))


def silhouette_tint(strength=1.0):
    """SILHOUETTE_TINT at `strength` (0: no change, 1: the bridges' full one)."""
    return tuple(round(255 - (255 - c) * strength) for c in SILHOUETTE_TINT)


def apply_silhouette(layer, strength=1.0):
    """Turn a transparent layer's contents into a dark silhouette against
    the sunset: darken every pixel by SILHOUETTE_TINT, then add a RIM_COLOR
    line along every top edge, where the low sun catches it. A `strength`
    under 1 (Heaven's rooms: Biome "silhouette") darkens them only that
    much, the rim fainter too."""
    layer.fill((*silhouette_tint(strength), 255), special_flags=pygame.BLEND_RGBA_MULT)
    solid = pygame.mask.from_surface(layer)
    rim = solid.copy()
    rim.erase(solid, (0, RIM_THICKNESS))    # Keep pixels with nothing just above
    rim_alpha = 255 if strength >= 1 else round(min(255, 255 * strength * 1.5))
    layer.blit(rim.to_surface(setcolor=(*RIM_COLOR, rim_alpha), unsetcolor=(0, 0, 0, 0)),
               (0, 0))


class Room:
    """A single room built from a text layout, with doorways cut into its
    outer walls. Optionally has water pockets, or is outdoors (a bridge
    hallway over the sunset background)."""

    def __init__(self, name, layout, doors=(), palette=None, water=None,
                 outdoor=False, open_sides=None, any_size=False, split_doors=False):
        """
        name     -- layout name (a key of LAYOUTS, HALLWAY_NAME, or the
                    name of a special, trap or boss room)
        layout   -- list of strings, see the module docstring
        doors    -- sides to put a doorway on, e.g. {"north", "west"}
        palette  -- colors to draw with (see DEFAULT_PALETTE)
        water    -- set of (col, row) floor tiles that are shallow water
        outdoor  -- draw void tiles as the sunset background and tint the
                    room with a sunset gradient
        open_sides -- sides whose doorways the layout must keep reachable
                    (default: all four indoors, just `doors` outdoors)
        any_size -- allow an indoor room bigger than normal (the boss rooms,
                    the Arena);
                    void tiles indoors are a hole showing `hole_background`
        split_doors -- two cells big each way, with two doorways a side
                    ("north:0", "north:1"...: see split_door_tiles_for);
                    the Arena
        """
        unknown = {door_side(d) for d in doors} - set(SIDES)
        if unknown:
            raise ValueError(f"Unknown door side(s): {sorted(unknown)}")
        # Normal rooms are GRID_COLS x GRID_ROWS; long bridges can be bigger.
        self.cols, self.rows = len(layout[0]), len(layout)
        # Indoor rooms must keep every possible doorway clear; a hallway only
        # needs the two it actually has.
        if not (outdoor or any_size) and (self.cols, self.rows) != (GRID_COLS, GRID_ROWS):
            raise ValueError(f"Layout '{name}' must be {GRID_COLS} x {GRID_ROWS}")
        if split_doors:
            self.door_tiles, self.approach_tiles = split_door_tiles_for(self.cols, self.rows)
        else:
            self.door_tiles = door_tiles_for(self.cols, self.rows)
            self.approach_tiles = approach_tiles_for(self.cols, self.rows)
        if open_sides is None:
            open_sides = doors if outdoor else SPLIT_DOORS if split_doors else SIDES
        validate_layout(name, layout, door_sides=open_sides,
                        cols=self.cols, rows=self.rows, approach=self.approach_tiles)

        self.name = name
        self.layout = layout
        self.doors = set(doors)
        self.palette = {**DEFAULT_PALETTE, **(palette or {})}
        self.outdoor = outdoor
        self.is_hallway = name == HALLWAY_NAME
        self.dark = False           # Dark rooms are lit only by the player
                                    # and attacking enemies (see Lighting.py)
        # The miniboss or boss waiting in this room, e.g. "knight" (on a long
        # bridge), "comatus" (the duel room) or "sail" (the demon room), or
        # None. Set by Dungeon.py; Main.py triggers it once.
        self.miniboss = None
        self.miniboss_triggered = False
        self.sea_side = None        # "west"/"east": the deep-water side of a sea room
        self.coast_sides = []       # Sides whose outer wall is the sea instead (flood_edges)
        # A bridge of planks over the water (the Aquatic Scourge's room):
        # floor tiles drawn as water with planks laid over them (draw), and
        # how far each that's collapsing has sunk (0-1; see
        # Main.update_scourge_room and sink_tiles)
        self.bridge_tiles = set()
        self.bridge_sinking = {}
        self.island_tiles = set()   # (Its island: reaching it starts the fight)
        self.altar_spot = None      # A Profaned Altar's room: where the altar stands (pixels)
        self.slot_spot = None       # The Slot Machine's room: where the machine stands (pixels)
        self.hunter_spot = None     # The Witch Hunter's room: where his altar stands (pixels; he stands at npc_spot)
        self.maid_spot = None       # The Maid's room: its middle (pixels; she stands at npc_spot)
        self.grave_spots = []       # The grave room: [(x, y, style)] of its graves (pixels)
        # Where an NPC stands in this room (feet, pixels), e.g. Comatus on
        # the duel room's platform; None if nobody does.
        self.npc_spot = None
        # The Bone Mender's room (SpecialRooms.generate_mender_room): the
        # wall he stands against ("west"/"east"), the services he offers
        # (ids, cheapest first) and those already bought from him
        self.mender_side = None
        self.mender_services = None
        self.mender_used = set()
        self.statue_spot = None     # The Saint's Memorial (SpecialRooms.generate_statue_room): its statue's foot,
        self.statue_floor = None    # and which floor's prayer it takes (None: this floor's; F5's test sets them)
        # The Gambler's Den (SpecialRooms.generate_gambler_room): the wall his table
        # stands against, the table's rect, and how many hands he'll still play
        self.gambler_side = None
        self.gambler_table = None
        self.geode_spot = None      # The Crystal Hollow (SpecialRooms.generate_geode_room): where its geode sits
        self.gambler_games_left = 0
        self.gambler_wins_left = 0  # (He stops once the player's won this many more, too)
        self.gambler_dice_left = 0  # (And how many Golden Dice he'll still sell)
        # The Collapsed Traveler's room (SpecialRooms.generate_traveler_room):
        # where Sail lies (his feet), and how far helping him has got
        # ("collapsed", "standing", then "joined": he's the player's ally)
        self.traveler_spot = None
        self.traveler_state = None
        # The Dark Tablet (SpecialRooms.generate_tablet_room): its lectern's foot,
        # and whether its deal's been taken
        self.tablet_spot = None
        self.tablet_used = False
        # The Cleric's room (SpecialRooms.generate_cleric_room): where she
        # stands praying (her feet), and how far talking to her has got
        # ("praying", "met", then "joined": she's the player's ally)
        self.cleric_spot = None
        self.cleric_state = None
        # The Rogue's room (SpecialRooms.generate_rogue_room): where he stands
        # (his feet), and how far talking to him has got ("waiting", "met",
        # then "joined": he's the player's ally, Therion)
        self.rogue_spot = None
        self.rogue_state = None
        # The Lab's Specimen Vault (SpecialRooms.generate_vat_room): where the
        # vat stands (its base's middle), whether it's "sealed", "locked" or
        # "open", and how many wrong passwords its console will still take
        self.vat_spot = None
        self.vat_state = None
        self.vat_tries = 0
        # The Infernal Forge (SpecialRooms.generate_forge_room): where to
        # stand at its bridge's end, where the lava spits from, its lava pit's
        # tiles, its bridge's, and how many weapons it's taken
        self.forge_spot = None
        self.forge_spit = None
        self.forge_pit = []
        self.forge_bridge = []
        self.forge_offerings = 0
        # The Old Master's room (SpecialRooms.generate_master_room): where his
        # training gear stands (pixels; he stands at npc_spot), the services he
        # offers (ids, cheapest first) and those already bought from him
        self.master_spot = None
        self.master_services = None
        self.master_used = set()
        # The Apothecary's room (SpecialRooms.generate_apothecary_room): its
        # middle (pixels; she stands at npc_spot), the Healing Potions she can
        # spare, and how far talking to her has got
        self.apothecary_spot = None
        self.apothecary_potions = 0
        self.apothecary_greeted = False
        self.apothecary_asked = False
        self.apothecary_helped = False
        # Things painted onto the floor when the room is drawn (after the
        # floor, before the wall shadows): functions taking the surface,
        # e.g. the Bone Mender's tarp and blood
        self.floor_decor = []
        # The trap in this room, set by Dungeon.py: its kind (e.g.
        # "laser_turret", see Traps.py) or None. A trap room has no enemies;
        # getting through its trap earns a chest.
        self.trap = None
        self.trap_plan = None       # (A Rolling Gauntlet's: where its gate, buttons and chest are)
        # The shop room's goods (a list of Shop items, set by Dungeon.py and
        # kept for the whole dungeon), the side of the room the merchant's
        # booth is on, and where things he sells are set down; None elsewhere
        self.shop_stock = None
        self.shop_side = None
        self.shop_drop = None
        # The portal room's portal (pixels, its middle): stepping into it
        # goes on to a new dungeon. None in every other room.
        self.portal_spot = None
        self.void_portal = False    # (The hidden room's black portal, to the ??? floor: generate_void_portal_room)
        # True if clearing this room's enemies makes a reward chest appear
        # (set by Dungeon.py for a few rooms; see Main.spawn_reward_chest)
        self.reward_chest = False
        # The Arena (see Arena.py): its waves come in once the doors shut.
        # arena_spawns: where they may appear; arena_waves: how many enemies
        # in each; arena_cleared once the last is beaten
        self.arena = False
        self.arena_spawns = []
        self.arena_waves = []
        self.arena_cleared = False
        # The Rect around a big room's hole or drop (the boss room's, the
        # demon room's chasm, the cliff room's valley...) and the sprite sheet
        # seen through it, if it shows one (None for other rooms).
        self.hole_rect = None
        self.hole_background = None
        # Where the background shows (it's drawn there, under the floor):
        # the hole by default, or all of the room (the boss arena).
        self.background_rect = None
        # The demon room: the chasm's side ("west"/"east"; its void is
        # drawn as a drop, see draw_chasm, not a background)
        self.chasm_side = None
        # The cliff room: the valley's side ("west"/"east"; its void is drawn
        # as the valley far below, see valley_surface), and whether the
        # Guardian's statue still stands on the overlook (Main draws it)
        self.valley_side = None
        self.statue = False
        # Ridico's outcrop: its void is a gorge far below (gorge_surface),
        # with rock face hanging under the floor's south edges
        self.gorge = False
        # A boss room's: where its boss appears or stands (pixels), and where
        # the portal opens once he's beaten
        self.boss_spot = None
        self.great_vat = None           # The Plague Doctor's laboratory: its great vat (a Rect)
        self.after_portal_spot = None
        # The fall arena (Sail's true form): drawn over a falling background
        # (see draw_falling), with rock under its platform
        self.falling = False
        # Draw the central blocks as stone columns (Lucian's room), even
        # where the palette would make them bookcases
        self.columns = False
        # Parts of the room drawn over everything in it, characters included
        # (Lucian's columns rising above their footprints): [(image, topleft)]
        self.overhead = []
        self.stumps = set()         # Cobbled walls: outer wall tiles that are tree stumps (_pick_stumps)...
        self.tree_feet = set()      # ...and those of them where the tree still stands
        # The floor's own plan of them (Dungeon._plan_stumps), so rooms sharing
        # a wall agree: {(col, row): None (a stump) or (height, lean, seed)
        # (a tree)}; None until it's set (a room on its own picks its own)
        self.stump_plan = None
        # Real walls only (not open air): bullets stop at these, but fly
        # over the void beside a bridge.
        self.wall_rects = []
        self.walls = []             # Everything solid: walls and void
        self.enemy_spawns = []
        self.spawn_point = None

        # Work on a copy of the layout so doorways can be cut into it.
        door_tiles = {tile for side in self.doors for tile in self.door_tiles[side]}
        self.grid = [
            [FLOOR if (col, row) in door_tiles else ch
             for col, ch in enumerate(line)]
            for row, line in enumerate(layout)
        ]

        for row, line in enumerate(self.grid):
            for col, ch in enumerate(line):
                if ch in SOLID:
                    self.walls.append(tile_rect(col, row))
                    if ch == WALL:
                        self.wall_rects.append(tile_rect(col, row))
                elif ch == PLAYER_SPAWN:
                    self.spawn_point = tile_center(col, row)
                elif ch == ENEMY_SPAWN:
                    self.enemy_spawns.append(tile_center(col, row))

        self.water = {t for t in (water or ()) if not self.is_solid(*t)}

        # Touching one of these rects means walking through that doorway.
        self.door_rects = {side: tiles_rect(self.door_tiles[side])
                           for side in self.doors}
        # While the room is locked, its doorways are solid like walls.
        self.locked_walls = self.walls + list(self.door_rects.values())

        self.size = (self.cols * TILE_SIZE, self.rows * TILE_SIZE)
        self.rect = pygame.Rect((0, 0), self.size)
        # Where the room's top-left corner sits in the floor's world (pixels;
        # set by Dungeon.layout_world). Everything in the room still works in
        # room coordinates (0, 0 = this corner); only drawing the floor uses it.
        self.origin = (0, 0)
        # The room never changes, so draw it once and blit it every frame.
        # (Drawn the first time it's wanted, so a change made just after it's
        # built, like the Sea's coast, doesn't draw it twice)
        self._image = None

    @property
    def image(self):
        """The room drawn (see _render), worked out the first time it's wanted."""
        if self._image is None:
            self._image = self._render()
        return self._image

    @image.setter
    def image(self, surface):
        self._image = surface

    @property
    def world_rect(self):
        """Where the room is in the floor's world (pixels)."""
        return self.rect.move(self.origin)

    def add_floor(self, tiles):
        """Turn `tiles` ((col, row) pairs) into floor, e.g. a bridge growing
        out over the hole, and redraw the room."""
        for col, row in tiles:
            if 0 <= col < self.cols and 0 <= row < self.rows:
                self.grid[row][col] = FLOOR
        self.walls = [tile_rect(c, r) for r in range(self.rows) for c in range(self.cols)
                      if self.grid[r][c] in SOLID]
        self.wall_rects = [tile_rect(c, r) for r in range(self.rows) for c in range(self.cols)
                           if self.grid[r][c] == WALL]
        self.locked_walls = self.walls + list(self.door_rects.values())
        self.image = self._render()

    def flood_edges(self, sides, rng=None):
        """Turn this room's outermost wall on each of `sides` into deep water
        (a coastal room: the sea lapping at the edge of the dungeon), and
        redraw. A corner goes to water too where both walls beside it have.
        With `rng`, the shore is uneven: here and there (in short runs) the
        water reaches one tile further in, over plain floor (never by a
        doorway, on an enemy's spawn, or in a room whose layout is built for
        something: a trap, a miniboss, the shop, an NPC's room)."""
        last_col, last_row = self.cols - 1, self.rows - 1
        edges = {"north": [(c, 0) for c in range(1, last_col)],
                 "south": [(c, last_row) for c in range(1, last_col)],
                 "west": [(0, r) for r in range(1, last_row)],
                 "east": [(last_col, r) for r in range(1, last_row)]}
        for side in sides:
            for col, row in edges[side]:
                if self.grid[row][col] == WALL:
                    self.grid[row][col] = DEEP_WATER
        if rng is not None and not (self.trap or self.miniboss or self.shop_stock is not None
                                    or self.npc_spot is not None):
            self._roughen_shore(sides, edges, rng)
        for col, row, beside in ((0, 0, ((1, 0), (0, 1))), (last_col, 0, ((last_col - 1, 0), (last_col, 1))),
                                 (0, last_row, ((1, last_row), (0, last_row - 1))),
                                 (last_col, last_row, ((last_col - 1, last_row), (last_col, last_row - 1)))):
            if self.grid[row][col] == WALL and all(self.grid[r][c] == DEEP_WATER for c, r in beside):
                self.grid[row][col] = DEEP_WATER
        self.water -= {(c, r) for r in range(self.rows) for c in range(self.cols)
                       if self.grid[r][c] == DEEP_WATER}       # (Pockets it swallowed)
        self.coast_sides = list(sides)
        self.layout = ["".join(line) for line in self.grid]
        self.walls = [tile_rect(c, r) for r in range(self.rows) for c in range(self.cols)
                      if self.grid[r][c] in SOLID]
        self.wall_rects = [tile_rect(c, r) for r in range(self.rows) for c in range(self.cols)
                           if self.grid[r][c] == WALL]
        self.locked_walls = self.walls + list(self.door_rects.values())
        self._sea_depth_cache = None
        self._sea_shade_cache = None
        self._image = None              # (Drawn afresh when next wanted)

    def _roughen_shore(self, sides, edges, rng):
        """flood_edges' uneven shore: along each flooded edge, runs of the
        floor tiles just inside it become deep water too (a run goes on or
        stops at random, so the shore wanders in and out by a tile)."""
        inward = {"north": (0, 1), "south": (0, -1), "west": (1, 0), "east": (-1, 0)}
        keep = set()
        for tiles in self.door_tiles.values():
            keep.update(tiles)
        for tiles in self.approach_tiles.values():         # Doorways and the tiles around their pads
            for col, row in tiles:
                keep.update((col + dc, row + dr) for dc in (-1, 0, 1) for dr in (-1, 0, 1))
        keep.update((int(x) // TILE_SIZE, int(y) // TILE_SIZE) for x, y in self.enemy_spawns)
        before = self._reachable_floor()
        added = []
        for side in sides:
            dc, dr = inward[side]
            wet = rng.random() < 0.5
            for col, row in edges[side]:
                if rng.random() < 0.3:
                    wet = not wet                   # (A run starts or ends here)
                if not wet:
                    continue
                c, r = col + dc, row + dr
                if self.grid[row][col] != DEEP_WATER or (c, r) in keep or self.grid[r][c] != FLOOR:
                    continue
                self.grid[r][c] = DEEP_WATER
                added.append((c, r))
        # Never seal off floor that could be reached before: any water that
        # did (touching floor now cut off) goes back to floor, until none does
        for _ in range(8):
            lost = before - self._reachable_floor() - set(added)     # (Not the new water itself)
            if not lost:
                break
            near = {(c + dc, r + dr) for c, r in lost for dc in (-1, 0, 1) for dr in (-1, 0, 1)}
            for c, r in [t for t in added if t in near]:
                self.grid[r][c] = FLOOR
                added.remove((c, r))

    def _reachable_floor(self):
        """The open tiles that can be walked to from the room's doorways (or,
        with none, from its middle), going by its grid as it is now."""
        starts = [t for side in self.doors for t in self.approach_tiles[side]] or                  [(self.cols // 2, self.rows // 2)]
        seen, stack = set(), list(starts)
        while stack:
            c, r = stack.pop()
            if (c, r) in seen or not (0 <= c < self.cols and 0 <= r < self.rows)                     or self.grid[r][c] in SOLID:
                continue
            seen.add((c, r))
            stack += [(c + 1, r), (c - 1, r), (c, r + 1), (c, r - 1)]
        return seen

    def _draw_bridge(self, surface):
        """The bridge's planks over the water: boards laid across its way,
        each its own shade, with rope rails along both edges. A collapsing
        tile's planks drop, tilt and darken into the water as it sinks
        (bridge_sinking), with a ring of splash spreading round them."""
        rows = {r for _, r in self.bridge_tiles}
        top, bottom = min(rows), max(rows)
        for col, row in sorted(self.bridge_tiles):
            rect = tile_rect(col, row)
            sink = self.bridge_sinking.get((col, row), 0.0)
            rng = random.Random(col * 7919 + row * 104729)
            layer = pygame.Surface(rect.size, pygame.SRCALPHA)
            for i in range(4):                      # Four boards a tile, running across the bridge
                shade = rng.randint(-10, 10)
                wood = (118 + shade, 84 + shade, 52 + shade)
                board = pygame.Rect(i * 10 + 1, 0, 8, rect.height)
                pygame.draw.rect(layer, wood, board)
                pygame.draw.line(layer, (150 + shade, 110 + shade, 70 + shade), board.topleft, board.bottomleft)
                pygame.draw.line(layer, (70, 48, 30), board.topright, board.bottomright)
                for y in (6, rect.height - 7):      # Nails
                    layer.fill((60, 58, 56), (board.centerx, y, 1, 1))
            if row == top:                          # Rope rails along the edges
                pygame.draw.line(layer, (186, 160, 112), (0, 2), (rect.width, 2), 3)
            if row == bottom:
                pygame.draw.line(layer, (186, 160, 112), (0, rect.height - 3), (rect.width, rect.height - 3), 3)
            if sink > 0:
                layer.fill((255, 255, 255, round(255 * (1 - sink))), special_flags=pygame.BLEND_RGBA_MULT)
                layer = pygame.transform.rotate(layer, (8 if (col + row) % 2 else -8) * sink)
                spot = layer.get_rect(center=(rect.centerx, rect.centery + round(10 * sink)))
                surface.blit(layer, spot)
                ring = pygame.Surface((rect.width * 2, rect.height * 2), pygame.SRCALPHA)
                radius = round(rect.width * (0.4 + 0.6 * sink))
                pygame.draw.circle(ring, (200, 230, 245, round(160 * (1 - sink))),
                                   (rect.width, rect.height), radius, 2)
                surface.blit(ring, ring.get_rect(center=rect.center))
            else:
                surface.blit(layer, rect)

    def sink_tiles(self, tiles):
        """Turn `tiles` (a sunken bridge's) into deep water: solid now. (No
        redraw: the water's already drawn under the planks.)"""
        for col, row in tiles:
            self.grid[row][col] = DEEP_WATER
            self.bridge_tiles.discard((col, row))
            self.bridge_sinking.pop((col, row), None)
        self.layout = ["".join(line) for line in self.grid]
        self.walls = [tile_rect(c, r) for r in range(self.rows) for c in range(self.cols)
                      if self.grid[r][c] in SOLID]
        self.locked_walls = self.walls + list(self.door_rects.values())

    def on_island(self, point):
        """True if `point` (pixels) is on this room's island."""
        return (int(point[0]) // TILE_SIZE, int(point[1]) // TILE_SIZE) in self.island_tiles

    def tile_near(self, point, avoid=(), margin=1):
        """The walkable tile closest to `point` (pixels) with nothing solid
        within `margin` tiles, that isn't a doorway approach and whose rect
        touches none of the `avoid` rects (e.g. the player, so a chest never
        appears on top of them). None if there's nowhere at all."""
        approaches = {t for tiles in self.approach_tiles.values() for t in tiles}
        target = pygame.math.Vector2(point)
        best, best_distance = None, None
        for row in range(self.rows):
            for col in range(self.cols):
                if self.is_solid(col, row) or (col, row) in approaches:
                    continue
                if any(self.is_solid(c, r)
                       for c in range(col - margin, col + margin + 1)
                       for r in range(row - margin, row + margin + 1)):
                    continue
                rect = tile_rect(col, row)
                if rect.collidelist(list(avoid)) != -1:
                    continue
                distance = target.distance_squared_to(rect.center)
                if best is None or distance < best_distance:
                    best, best_distance = (col, row), distance
        return best

    def remove_platform(self):
        """Turn a raised platform (its top, ledges and stairs) into plain
        floor, e.g. when Comatus's duel begins. Returns (image, rect): how
        that part of the room looked before (shadow included), so it can be
        faded out, or None if there was no platform."""
        tiles = [(c, r) for r in range(self.rows) for c in range(self.cols)
                 if self.grid[r][c] in (RAISED, LEDGE, STAIRS)]
        if not tiles:
            return None
        area = tiles_rect(tiles)
        area.height += SHADOW_HEIGHT
        area = area.clip(self.rect)
        before = self.image.subsurface(area).copy()
        self.add_floor(tiles)
        return before, area

    # --- Queries ----------------------------------------------------------- #
    @property
    def is_long(self):
        """True for rooms bigger than the screen (long bridges, the boss
        rooms, the Arena); the view scrolls to follow the player in these."""
        return (self.cols, self.rows) != (GRID_COLS, GRID_ROWS)

    def tile(self, col, row):
        if not (0 <= col < self.cols and 0 <= row < self.rows):
            return WALL
        return self.grid[row][col]

    def is_wall(self, col, row):
        """True for wall tiles (what gets drawn as a wall)."""
        return self.tile(col, row) == WALL

    def glitch_tiles(self):
        """Every wall tile (col, row), for the glitches drawn over them
        (draw_glitches; the ??? biome). Worked out once."""
        tiles = getattr(self, "_glitch_tiles", None)
        if tiles is None:
            tiles = self._glitch_tiles = [(c, r) for r in range(self.rows) for c in range(self.cols)
                                          if self.is_wall(c, r)]
        return tiles

    def is_solid(self, col, row):
        """True for anything that blocks movement (SOLID): walls, void, deep
        water, ledges and counters."""
        return self.tile(col, row) in SOLID

    def is_water(self, col, row):
        return (col, row) in self.water

    def speed_factor_at(self, point):
        """Multiplier for walking speed at a pixel point (slower in water)."""
        col, row = int(point[0]) // TILE_SIZE, int(point[1]) // TILE_SIZE
        return WATER_SPEED_FACTOR if (col, row) in self.water else 1.0

    def door_at(self, rect):
        """Side of the doorway `rect` overlaps, or None."""
        for side, door_rect in self.door_rects.items():
            if rect.colliderect(door_rect):
                return side
        return None

    @staticmethod
    def entry_point(side):
        """Pixel point just inside the doorway on `side` of a normal-size room:
        where the player's hitbox center goes when entering through it."""
        return tiles_rect(APPROACH_TILES[side]).center

    def entry_at(self, side):
        """Like entry_point, but for this room's actual size (long bridges
        put their far doorway further away)."""
        return tiles_rect(self.approach_tiles[side]).center

    # --- Drawing ----------------------------------------------------------- #
    # --- Cobblestones (the Graveyard) ---------------------------------------- #
    def _decor_seed(self):
        """A number that's the same every time this room is drawn (from its
        layout and doors), so its decoration (dirt patches, cracks, props...)
        stays put but differs room to room."""
        if not hasattr(self, "_seed"):
            self._seed = zlib.crc32(("".join(self.layout) + "".join(sorted(self.doors))).encode())
        return self._seed

    def _patch_noise(self, x, y):
        """Smooth noise (0-1) over the floor at (x, y) in tiles (fractions
        allowed), changing over COBBLE_PATCH_SCALE tiles: where it's high, the
        cobbles are worn away to dirt (sampled further off, it also places
        mud, ash drifts and bare patches of dead grass)."""
        seed = self._decor_seed()
        if not hasattr(self, "_corners"):
            self._corners = {}              # (Each corner's value, worked out once)
        corners = self._corners

        def corner(cx, cy):
            if (cx, cy) not in corners:
                corners[(cx, cy)] = random.Random(seed * 7919 + cx * 104729 + cy * 1299709).random()
            return corners[(cx, cy)]

        size = COBBLE_PATCH_SCALE
        gx, gy = x / size, y / size
        x0, y0 = math.floor(gx), math.floor(gy)
        fx, fy = gx - x0, gy - y0
        fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)    # (Smoothly)
        top = corner(x0, y0) * (1 - fx) + corner(x0 + 1, y0) * fx
        bottom = corner(x0, y0 + 1) * (1 - fx) + corner(x0 + 1, y0 + 1) * fx
        return top * (1 - fy) + bottom * fy

    def _wear_at(self, x, y):
        """How worn the paving is at (x, y) in tiles: 0 (cobbles) to 1 (dirt)."""
        return max(0.0, min(1.0, (self._patch_noise(x, y) - COBBLE_DIRT_FROM) / COBBLE_DIRT_SPREAD))

    def _draw_cobble(self, surface, rect, col, row, raised=False, wear_most=1.0):
        """A floor tile of cobblestones: rough stones in dark mortar, each
        its own shade, lit along the top and shadowed below. Stone by stone,
        where the paving is worn (_wear_at) the stone is gone and its spot
        is bare dirt, with soft blotches of dirt spilling over the edges, so
        patches have ragged, uneven outlines. `wear_most`: the most worn any
        stone gets (below 1, the paving never wears right through)."""
        colors = self.palette
        rng = random.Random(self._decor_seed() * 31 + col * 7919 + row * 104729)
        lift = RAISED_LIGHTEN if raised else 0
        surface.fill(_lighten(colors["mortar"], lift), rect)
        half = rect.width // 2
        shift = half // 2 if row % 2 else 0     # Rows of stones offset like brickwork
        slots = []
        for gy in range(2):
            for gx in range(-1, 2):
                slot = pygame.Rect(rect.left + gx * half + shift, rect.top + gy * half, half, half).clip(rect)
                if slot.width < 4 or slot.height < 4:
                    continue
                cx = col + (slot.centerx - rect.left) / rect.width
                cy = row + (slot.centery - rect.top) / rect.height
                wear = 0.0 if raised else self._wear_at(cx, cy) * wear_most
                slots.append((slot, wear))
        # Dirt first, under everything: each worn spot, plus blotches
        for slot, wear in slots:
            if wear <= 0:
                continue
            if wear > 0.35:
                surface.fill(colors["dirt"], slot)
            for _ in range(1 + round(3 * wear)):
                r = rng.randint(4, 7 + round(5 * wear))
                spot = (slot.centerx + rng.randint(-8, 8), slot.centery + rng.randint(-8, 8))
                pygame.draw.circle(surface, colors["dirt"], spot, r)
        surface.set_clip(rect)                  # (Blotches stay in this tile)
        for slot, wear in slots:
            if wear > 0.2:                      # Specks and pebbles in the dirt
                for _ in range(round(5 * wear)):
                    x = slot.left + rng.randrange(slot.width)
                    y = slot.top + rng.randrange(slot.height)
                    surface.fill(colors["dirt_dark"] if rng.random() < 0.7 else colors["mortar"],
                                 (x, y, rng.choice((1, 2, 2, 3)), rng.choice((1, 2))))
        surface.set_clip(None)
        for slot, wear in slots:
            if wear > 0 and rng.random() < wear * 1.15:
                continue                        # Worn away
            stone = pygame.Rect(slot.left + 2, slot.top + 2,
                                slot.width - 3 + rng.randint(-1, 1), slot.height - 3 + rng.randint(-1, 1))
            stone = stone.clip(rect)
            if stone.width < 4 or stone.height < 4:
                continue
            shade = rng.randint(-7, 7) + lift - round(10 * wear)     # (Grubbier near the dirt)
            base = tuple(max(0, min(255, c + shade)) for c in colors["cobble"])
            pygame.draw.rect(surface, base, stone, border_radius=4)
            light = tuple(min(255, c + 12) for c in base)
            dark = tuple(max(0, c - 14) for c in base)
            pygame.draw.line(surface, light, (stone.left + 3, stone.top + 1), (stone.right - 4, stone.top + 1))
            pygame.draw.line(surface, dark, (stone.left + 3, stone.bottom - 2), (stone.right - 4, stone.bottom - 2))

    def _draw_rubble_floor(self, surface, rect, col, row, raised=False):
        """A floor tile of a cave: dark gray stone, mottled darker and
        lighter, strewn all over with bits of rubble: a handful of small
        stones (each its own shade and size, lit on top and shadowed
        underneath), grit and gravel, and now and then a little heap of
        broken rock."""
        colors = self.palette
        rng = random.Random(self._decor_seed() * 43 + col * 7919 + row * 104729)
        lift = RAISED_LIGHTEN if raised else 0
        base = _lighten(colors["floor_a"], lift)
        surface.fill(base, rect)
        surface.set_clip(rect)
        for _ in range(rng.randint(1, 3)):                  # Mottling
            spot = (rect.left + rng.randrange(rect.width), rect.top + rng.randrange(rect.height))
            shade = _lighten(base, rng.choice((-5, -4, 4, 5)))
            pygame.draw.circle(surface, shade, spot, rng.randint(6, 13))
        for _ in range(rng.randint(10, 16)):                # Grit and gravel
            x, y = rect.left + rng.randrange(rect.width), rect.top + rng.randrange(rect.height)
            shade = _lighten(colors["rubble"], rng.randint(-26, -6) + lift)
            surface.fill(shade, (x, y, rng.choice((1, 1, 2)), rng.choice((1, 1, 2))))
        stones = rng.randint(3, 6)
        if rng.random() < 0.12:                             # A little heap of broken rock
            stones += 5
            heap = (rect.left + rng.randint(10, rect.width - 10), rect.top + rng.randint(10, rect.height - 10))
        else:
            heap = None
        for i in range(stones):
            if heap is not None and i >= stones - 5:
                cx, cy = heap[0] + rng.randint(-7, 7), heap[1] + rng.randint(-5, 5)
            else:
                cx, cy = rect.left + rng.randint(3, rect.width - 3), rect.top + rng.randint(3, rect.height - 3)
            r = rng.choice((2, 2, 3, 3, 4, 5))
            points = []
            spin = rng.uniform(0, math.tau)
            for k in range(5):
                a = spin + k * math.tau / 5
                points.append((cx + math.cos(a) * r * rng.uniform(0.7, 1.15),
                               cy + math.sin(a) * r * rng.uniform(0.6, 0.95)))
            shade = _lighten(colors["rubble"], rng.randint(-12, 10) + lift)
            pygame.draw.polygon(surface, colors["rubble_dark"], [(x + 1, y + 1) for x, y in points])
            pygame.draw.polygon(surface, shade, points)
            if r >= 3:
                surface.fill(_lighten(shade, 22), (round(cx - r * 0.4), round(cy - r * 0.45), 2, 1))
        surface.set_clip(None)

    def _draw_stone_tiles(self, surface, rect, col, row, raised=False):
        """A floor tile of square stone tiles: one stone a tile, set in dark
        grout, each its own shade (the old checkerboard's two tones show
        through faintly), bevelled (lit along its top and left edges,
        shaded along its bottom and right), flecked, and now and then
        cracked, chipped at a corner, or worn smooth in the middle."""
        colors = self.palette
        lift = RAISED_LIGHTEN if raised else 0
        mark = _tile_hash(col * 7 + 13, row * 11 + 5)
        rng = random.Random(mark)
        surface.fill(_lighten(colors["grout"], lift), rect)
        stone = rect.inflate(-2, -2)
        checker = 3 if (row + col) % 2 == 0 else -3
        base = _lighten(colors["flagstone"], (mark % 9) - 4 + checker + lift)
        surface.fill(base, stone)
        light, dark = _lighten(base, 14), _darken(base, 0.78)
        surface.fill(light, (stone.left, stone.top, stone.width, 2))
        surface.fill(light, (stone.left, stone.top, 2, stone.height))
        surface.fill(dark, (stone.left, stone.bottom - 2, stone.width, 2))
        surface.fill(dark, (stone.right - 2, stone.top, 2, stone.height))
        for _ in range(rng.randint(4, 8)):                  # Flecks
            x, y = stone.left + rng.randint(3, stone.width - 4), stone.top + rng.randint(3, stone.height - 4)
            surface.fill(_lighten(base, rng.choice((-12, -8, 8, 12))), (x, y, rng.choice((1, 2)), 1))
        if mark % 17 == 0:                                  # Worn smooth in the middle
            worn = stone.inflate(-14, -14)
            pygame.draw.ellipse(surface, _lighten(base, 6), worn)
        if mark % 13 == 1:                                  # A crack
            x, y = stone.left + rng.randint(6, stone.width - 6), stone.top + 2
            points = [(x, y)]
            for _ in range(4):
                x += rng.randint(-5, 5)
                y += rng.randint(5, 9)
                points.append((x, min(y, stone.bottom - 3)))
            pygame.draw.lines(surface, colors["grout"], False, points, 1)
        if mark % 19 == 2:                                  # A chipped corner
            corner = rng.choice((stone.topright, stone.bottomleft, stone.bottomright))
            cx, cy = corner
            dx = -1 if cx == stone.right else 1
            dy = -1 if cy == stone.bottom else 1
            pygame.draw.polygon(surface, colors["grout"], [(cx, cy), (cx + dx * 7, cy), (cx, cy + dy * 6)])

    def _is_mud(self, col, row):
        """Whether the floor tile at (col, row) is muddy grass rather than
        cobbles (the Graveyard): where a patch noise, apart from the one
        that wears the cobbles to dirt, runs high (MUD_FROM)."""
        return self._patch_noise(col + 0.5 + 53.7, row + 0.5 + 29.3) > MUD_FROM

    def _draw_mud_grass(self, surface, rect, col, row):
        """A floor tile of muddy grass: dark wet mud, puddles shining here
        and there, and clumps of sickly grass growing up out of it."""
        colors = self.palette
        rng = random.Random(self._decor_seed() * 67 + col * 7919 + row * 104729)
        surface.fill(colors["mud"], rect)
        surface.set_clip(rect)
        for _ in range(rng.randint(0, 2)):                  # Darker, wetter hollows
            spot = (rect.left + rng.randrange(rect.width), rect.top + rng.randrange(rect.height))
            pygame.draw.ellipse(surface, colors["mud_dark"],
                                pygame.Rect(0, 0, rng.randint(12, 24), rng.randint(7, 13)).move(
                                    spot[0] - 8, spot[1] - 5))
        if rng.random() < 0.15:                             # A puddle, catching the light
            puddle = pygame.Rect(0, 0, rng.randint(12, 20), rng.randint(6, 9))
            puddle.center = (rect.left + rng.randint(10, rect.width - 10), rect.top + rng.randint(10, rect.height - 10))
            pygame.draw.ellipse(surface, _darken(colors["mud_dark"], 0.8), puddle)
            pygame.draw.line(surface, colors["mud_wet"], (puddle.left + 3, puddle.top + 2),
                             (puddle.centerx, puddle.top + 2), 1)
        for _ in range(rng.randint(3, 6)):                  # Clumps of grass
            cx, cy = rect.left + rng.randint(4, rect.width - 4), rect.top + rng.randint(6, rect.height - 2)
            for _ in range(rng.randint(3, 6)):
                lean = rng.uniform(-3, 3)
                tall = rng.randint(3, 7)
                color = colors["mud_grass"] if rng.random() < 0.6 else colors["mud_grass_dark"]
                pygame.draw.line(surface, color, (cx + rng.randint(-2, 2), cy),
                                 (round(cx + lean), cy - tall), 1)
        surface.set_clip(None)

    def _draw_mud_spill(self, surface, rect, col, row):
        """A cobbled tile beside muddy grass: mud spilling over its edge on
        that side, in soft blotches, with a blade or two of grass, so the
        patch's outline is ragged rather than a straight tile edge."""
        colors = self.palette
        sides = [(dc, dr) for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1))
                 if 0 <= col + dc < self.cols and 0 <= row + dr < self.rows
                 and not self.is_solid(col + dc, row + dr) and self._is_mud(col + dc, row + dr)]
        if not sides:
            return
        rng = random.Random(self._decor_seed() * 71 + col * 7919 + row * 104729)
        surface.set_clip(rect)
        for dc, dr in sides:
            for i in range(5):
                along = (i + rng.uniform(0.1, 0.9)) / 5 * TILE_SIZE
                depth = rng.uniform(4, 12)
                if dc:
                    point = ((rect.right if dc > 0 else rect.left) - dc * depth * 0.4, rect.top + along)
                else:
                    point = (rect.left + along, (rect.bottom if dr > 0 else rect.top) - dr * depth * 0.4)
                pygame.draw.circle(surface, colors["mud"], (round(point[0]), round(point[1])), round(depth))
            for _ in range(2):
                if dc:
                    x = (rect.right - rng.randint(2, 7)) if dc > 0 else (rect.left + rng.randint(2, 7))
                    y = rect.top + rng.randint(6, rect.height - 2)
                else:
                    y = (rect.bottom - rng.randint(2, 5)) if dr > 0 else (rect.top + rng.randint(6, 9))
                    x = rect.left + rng.randint(4, rect.width - 4)
                pygame.draw.line(surface, colors["mud_grass"], (x, y), (x + rng.randint(-2, 2), y - rng.randint(3, 6)), 1)
        surface.set_clip(None)

    def _draw_ash_floor(self, surface, rect, col, row, raised=False):
        """A floor tile of scorched ground: charred, nearly black earth
        under soft drifts of gray ash (thicker where a smooth noise runs
        high, so drifts spread over several tiles), flecked with ash and
        flakes of char, now and then a darker scorch mark, and here and
        there an ember still glowing."""
        colors = self.palette
        rng = random.Random(self._decor_seed() * 73 + col * 7919 + row * 104729)
        lift = RAISED_LIGHTEN if raised else 0
        surface.fill(_lighten(colors["ash"], lift), rect)
        layer = pygame.Surface(rect.size, pygame.SRCALPHA)
        # Drifts: soft heaps of ash on a grid over the whole floor (so one
        # is the same from every tile it reaches into), thicker where a
        # smooth noise runs high
        spacing = 24
        for gy in range(rect.top // spacing - 1, rect.bottom // spacing + 2):
            for gx in range(rect.left // spacing - 1, rect.right // spacing + 2):
                mark = _tile_hash(gx * 13 + 5, gy * 29 + 7)
                x = gx * spacing + (mark % 13) - 6
                y = gy * spacing + (mark // 13) % 13 - 6
                depth = self._patch_noise(x / TILE_SIZE + 11.3, y / TILE_SIZE + 71.9)
                if depth < 0.4:
                    continue
                alpha = round(min(1.0, (depth - 0.4) * 2.4) * 70)
                r = 12 + (mark // 169) % 8
                local = (x - rect.left, y - rect.top)
                pygame.draw.circle(layer, (*colors["ash_drift"], alpha), local, r)
                pygame.draw.circle(layer, (*colors["ash_drift"], alpha // 2), local, round(r * 0.6))
        if rng.random() < 0.09:                             # A scorch mark
            cx, cy = rng.randint(10, rect.width - 10), rng.randint(10, rect.height - 10)
            for _ in range(6):
                a = rng.uniform(0, math.tau)
                pygame.draw.line(layer, (6, 4, 4, 170), (cx, cy),
                                 (cx + math.cos(a) * rng.randint(6, 13), cy + math.sin(a) * rng.randint(5, 11)), 2)
            pygame.draw.circle(layer, (6, 4, 4, 200), (cx, cy), 5)
        surface.blit(layer, rect)
        for _ in range(rng.randint(8, 14)):                 # Flecks of ash
            shade = _lighten(colors["ash_drift"], rng.randint(-10, 22) + lift)
            surface.fill(shade, (rect.left + rng.randrange(rect.width), rect.top + rng.randrange(rect.height),
                                 rng.choice((1, 1, 2)), 1))
        for _ in range(rng.randint(2, 5)):                  # Flakes of char
            x, y = rect.left + rng.randint(2, rect.width - 4), rect.top + rng.randint(2, rect.height - 4)
            pygame.draw.polygon(surface, (8, 6, 6), [(x, y), (x + rng.randint(2, 4), y + rng.randint(-1, 1)),
                                                     (x + rng.randint(0, 2), y + rng.randint(2, 3))])
        if rng.random() < 0.08 and "ember" in colors:      # An ember, still glowing
            ex, ey = rect.left + rng.randint(5, rect.width - 5), rect.top + rng.randint(5, rect.height - 5)
            glow = pygame.Surface((10, 10), pygame.SRCALPHA)
            pygame.draw.circle(glow, (*colors["ember"], 60), (5, 5), 5)
            surface.blit(glow, (ex - 5, ey - 5))
            surface.fill(colors["ember"], (ex, ey, 2, 1))

    def _cloud_puffs(self, left, top, right, bottom):
        """The cloud billows near a stretch of floor (pixels): one (or none)
        at each point of a grid CLOUD_SPACING apart, nudged and sized by the
        point, so a billow is the same from every tile it reaches into."""
        s = CLOUD_SPACING
        puffs = []
        for gy in range(top // s - 1, bottom // s + 2):
            for gx in range(left // s - 1, right // s + 2):
                mark = _tile_hash(gx * 31 + 7, gy * 17 + 3)
                if mark % 4 == 0:
                    continue                                # (A gap)
                x = gx * s + (mark % 15) - 7 + (s // 2 if gy % 2 else 0)
                y = gy * s + (mark // 15) % 11 - 5
                puffs.append((x, y, 20 + (mark // 165) % 12))
        return puffs

    def _draw_cloud_floor(self, surface, rect, col, row):
        """A floor tile of cloud: soft billows heaped together (_cloud_puffs:
        running on from tile to tile), each shadowed underneath and lit on
        top, and now and then a glint of golden light on one."""
        colors = self.palette
        surface.fill(colors["floor_a"], rect)
        surface.set_clip(rect)
        puffs = self._cloud_puffs(rect.left, rect.top, rect.right, rect.bottom)
        for x, y, r in puffs:                               # Shadowed undersides first...
            pygame.draw.circle(surface, colors["cloud_shade"], (x + 2, y + 5), r)
        for x, y, r in puffs:                               # ...then the billows...
            pygame.draw.circle(surface, colors["clouds"], (x, y), r)
        for x, y, r in puffs:                               # ...and their sunlit tops
            pygame.draw.circle(surface, colors["cloud_light"], (x - r // 4, y - r // 3), max(3, round(r * 0.6)))
        mark = _tile_hash(col * 13 + 1, row * 7 + 5)
        if mark % 9 == 0:                                   # A glint of golden light
            gx, gy = rect.left + 6 + mark % (rect.width - 12), rect.top + 6 + (mark // 9) % (rect.height - 12)
            gold = colors.get("marble_gold", (230, 200, 120))
            surface.fill(gold, (gx - 2, gy, 5, 1))
            surface.fill(gold, (gx, gy - 2, 1, 5))
            surface.fill((255, 250, 230), (gx, gy, 1, 1))
        surface.set_clip(None)

    def _sand_tiles(self):
        """The floor tiles that are sand (the Sea): those within SAND_REACH
        tiles of any water (pools, deep water, the sea under a bridge), how
        far out it reaches changing from spot to spot so its edge wanders."""
        wet = set(self.water) | set(self.bridge_tiles) | {
            (c, r) for r in range(self.rows) for c in range(self.cols) if self.tile(c, r) == DEEP_WATER}
        if not wet:
            return set()
        low, high = SAND_REACH
        seed = self._decor_seed() % 97
        sand = set()
        floor = [(c, r) for r in range(self.rows) for c in range(self.cols)
                 if not self.is_solid(c, r) or self.tile(c, r) == DEEP_WATER]
        for col, row in floor:
            # How far out the sand reaches here: changing smoothly along the shore
            wave = 0.5 + 0.25 * math.sin(col * 0.8 + row * 0.35 + seed) + 0.25 * math.sin(row * 0.9 - col * 0.3 + seed * 0.7)
            reach = low + (high - low + 0.5) * wave
            if any(math.hypot(col - c, row - r) <= reach for c, r in wet):
                sand.add((col, row))
        # No lone spots of rock left in the sand (nor of sand out on the rock)
        for col, row in floor:
            near = sum((col + dc, row + dr) in sand for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if (col, row) not in sand and near >= 3:
                sand.add((col, row))
            elif (col, row) in sand and near == 0 and (col, row) not in wet:
                sand.discard((col, row))
        return sand

    def _draw_sand_spill(self, surface, rect, col, row, sand):
        """A rock tile beside sand: sand drifted over its edge on that side,
        in soft overlapping heaps, so the shore's sand fades raggedly into
        the rock instead of stopping at a straight line."""
        colors = self.palette
        sides = [(dc, dr) for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (col + dc, row + dr) in sand]
        if not sides:
            return
        rng = random.Random(self._decor_seed() * 59 + col * 7919 + row * 104729)
        surface.set_clip(rect)
        for dc, dr in sides:
            for i in range(5):
                t = (i + rng.uniform(0.1, 0.9)) / 5
                along = t * TILE_SIZE
                depth = rng.uniform(3, 11)
                if dc:
                    x = rect.right if dc > 0 else rect.left
                    point = (x - dc * depth * 0.4, rect.top + along)
                else:
                    y = rect.bottom if dr > 0 else rect.top
                    point = (rect.left + along, y - dr * depth * 0.4)
                pygame.draw.circle(surface, colors["sand"], (round(point[0]), round(point[1])), round(depth))
            for _ in range(5):                              # Grains blown a little further
                if dc:
                    x = (rect.right - rng.randint(1, 16)) if dc > 0 else (rect.left + rng.randint(1, 16))
                    y = rect.top + rng.randrange(rect.height)
                else:
                    y = (rect.bottom - rng.randint(1, 16)) if dr > 0 else (rect.top + rng.randint(1, 16))
                    x = rect.left + rng.randrange(rect.width)
                surface.fill(_lighten(colors["sand"], rng.randint(-14, 10)), (x, y, 1, 1))
        surface.set_clip(None)

    def _draw_strewn_books(self, surface):
        """Books and papers scattered over the floor (the Library): closed
        books (a cover in one of the shelves' colors, its pages showing
        along one side), books lying open, single loose pages with lines of
        writing, and little drifts of several pages; each turned any way,
        some in small heaps by the bookcases. Never in a doorway's way."""
        colors = self.palette
        rng = random.Random(self._decor_seed() * 89 + 7)
        keep_clear = {t for tiles in self.approach_tiles.values() for t in tiles}
        # (Nor under a special room's centerpiece, or whoever stands there)
        for spot in (self.altar_spot, self.slot_spot, self.hunter_spot, self.master_spot, self.npc_spot):
            if spot is not None:
                col, row = int(spot[0]) // TILE_SIZE, int(spot[1]) // TILE_SIZE
                keep_clear |= {(col + dc, row + dr) for dc in range(-2, 3) for dr in range(-2, 3)}
        floor = [(c, r) for r in range(1, self.rows - 1) for c in range(1, self.cols - 1)
                 if not self.is_solid(c, r) and (c, r) not in self.water and (c, r) not in keep_clear
                 and self.tile(c, r) != STAIRS]
        if not floor:
            return
        # (More of them by the bookcases, as if they'd fallen)
        by_shelf = [t for t in floor if any(self.is_wall(t[0] + dc, t[1] + dr)
                                            for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
        paper, ink = colors["paper"], colors["ink"]
        books = colors.get("books", ((128, 38, 34),))
        for _ in range(rng.randint(*STREWN_BOOKS)):
            col, row = rng.choice(by_shelf if by_shelf and rng.random() < 0.55 else floor)
            spot = (col * TILE_SIZE + rng.randint(8, TILE_SIZE - 8), row * TILE_SIZE + rng.randint(8, TILE_SIZE - 8))
            kind = rng.choices(("closed", "open", "page", "pages"), (4, 2, 4, 2))[0]
            for n in range(rng.randint(2, 3) if kind == "pages" else 1):
                item = pygame.Surface((30, 30), pygame.SRCALPHA)
                if kind == "closed":
                    cover = rng.choice(books)
                    w, h = rng.randint(10, 14), rng.randint(14, 18)
                    body = pygame.Rect(15 - w // 2, 15 - h // 2, w, h)
                    pygame.draw.rect(item, (0, 0, 0, 70), body.move(1, 2))
                    pygame.draw.rect(item, paper, body.move(2, 0))               # Its pages, along the side
                    for y in range(body.top + 2, body.bottom - 1, 2):
                        item.fill(_darken(paper, 0.85), (body.right, y, 2, 1))
                    pygame.draw.rect(item, cover, body)
                    pygame.draw.rect(item, _darken(cover, 0.65), body, 1)
                    item.fill(_lighten(cover, 30), (body.left + 2, body.top + 3, w - 4, 1))   # A band of gilt
                    item.fill(_lighten(cover, 30), (body.left + 2, body.bottom - 4, w - 4, 1))
                elif kind == "open":
                    cover = rng.choice(books)
                    spread = pygame.Rect(4, 9, 22, 13)
                    pygame.draw.rect(item, (0, 0, 0, 70), spread.move(1, 2))
                    pygame.draw.rect(item, cover, spread.inflate(2, 2))
                    pygame.draw.rect(item, paper, spread)
                    item.fill(_darken(paper, 0.75), (spread.centerx, spread.top, 1, spread.height))  # Its spine
                    for y in range(spread.top + 3, spread.bottom - 2, 2):               # Lines of writing
                        item.fill(ink, (spread.left + 2, y, rng.randint(5, 8), 1))
                        item.fill(ink, (spread.centerx + 2, y, rng.randint(5, 8), 1))
                else:
                    page = pygame.Rect(8, 6, rng.randint(11, 13), rng.randint(14, 17))
                    shade = _lighten(paper, rng.randint(-14, 4))
                    pygame.draw.rect(item, (0, 0, 0, 50), page.move(1, 1))
                    pygame.draw.rect(item, shade, page)
                    for y in range(page.top + 3, page.bottom - 2, 2):
                        item.fill(ink, (page.left + 2, y, rng.randint(4, page.width - 4), 1))
                    if rng.random() < 0.4:                                      # A dog-eared corner
                        pygame.draw.polygon(item, _darken(shade, 0.8),
                                            [(page.right - 4, page.top), (page.right, page.top + 4),
                                             (page.right - 4, page.top + 4)])
                item = pygame.transform.rotate(item, rng.uniform(0, 360))
                place = (spot[0] + rng.randint(-6, 6) * (n > 0), spot[1] + rng.randint(-5, 5) * (n > 0))
                surface.blit(item, item.get_rect(center=place))

    def puddles(self):
        """The room's rain puddles (a palette with "puddle": the
        Crossroads), picked once: [(blobs, seed)], each a few overlapping
        ellipses (pixel rects) lying wholly on open floor, clear of the
        doorways and of each other."""
        if hasattr(self, "_puddles"):
            return self._puddles
        self._puddles = []
        if "puddle" not in self.palette:
            return self._puddles
        rng = random.Random(self._decor_seed() * 83 + 41)
        keep_clear = {t for tiles in self.approach_tiles.values() for t in tiles}
        taken = []
        for _ in range(rng.randint(*PUDDLES)):
            for _attempt in range(30):
                w, h = rng.randint(34, 72), rng.randint(18, 32)
                x = rng.randint(TILE_SIZE + 4, self.rect.width - TILE_SIZE - w - 4)
                y = rng.randint(TILE_SIZE + 4, self.rect.height - TILE_SIZE - h - 4)
                main = pygame.Rect(x, y, w, h)
                blobs = [main]
                for _ in range(rng.randint(1, 3)):          # Lobes off it, so it's no plain oval
                    lw, lh = rng.randint(w // 3, w // 2 + 4), rng.randint(h // 2, h)
                    lobe = pygame.Rect(0, 0, lw, lh)
                    lobe.center = (main.centerx + rng.randint(-w // 2, w // 2), main.centery + rng.randint(-h // 3, h // 3))
                    blobs.append(lobe)
                area = blobs[0].unionall(blobs[1:]).inflate(6, 6)
                cols = range(area.left // TILE_SIZE, area.right // TILE_SIZE + 1)
                rows = range(area.top // TILE_SIZE, area.bottom // TILE_SIZE + 1)
                if any(self.is_solid(c, r) or (c, r) in self.water or (c, r) in keep_clear
                       for c in cols for r in rows):
                    continue
                if any(area.colliderect(other.inflate(24, 24)) for other in taken):
                    continue
                taken.append(area)
                self._puddles.append((blobs, rng.randrange(1 << 30)))
                break
        return self._puddles

    def _draw_puddles(self, surface):
        """Each puddle: a rim of wet mud, the murky water, and the gray sky
        reflected in it as a pale streak or two."""
        colors = self.palette
        for blobs, seed in self.puddles():
            rng = random.Random(seed)
            for blob in blobs:
                pygame.draw.ellipse(surface, colors["puddle_rim"], blob.inflate(6, 4))
            for blob in blobs:
                pygame.draw.ellipse(surface, colors["puddle"], blob)
            main = blobs[0]
            for _ in range(rng.randint(1, 2)):                  # The sky in it
                y = main.top + rng.randint(3, max(4, main.height // 2))
                x = main.left + rng.randint(4, max(5, main.width // 3))
                pygame.draw.line(surface, colors["puddle_sky"], (x, y), (x + rng.randint(8, main.width // 2), y), 1)
            pygame.draw.line(surface, _lighten(colors["puddle_sky"], 30),
                             (main.left + main.width // 4, main.top + 2), (main.left + main.width // 4 + 5, main.top + 2), 1)

    def draw_ripples(self, surface, time):
        """Raindrops landing in the puddles: in each, now and then
        (PUDDLE_RIPPLE), a ring spreading out from a spot in it and
        fading. (Drawn every frame, over the room.)"""
        for blobs, seed in self.puddles():
            main = blobs[0]
            for k in range(2):                                  # (Two drops' rings at a time, offset)
                period = PUDDLE_RIPPLE * (1 + 0.3 * k)
                phase = (time + (seed % 997) / 997 * period + k * 0.5) / period
                drop, t = int(phase), phase - int(phase)
                spot = random.Random(seed * 31 + drop * 7 + k)
                x = main.left + main.width * spot.uniform(0.25, 0.75)
                y = main.top + main.height * spot.uniform(0.3, 0.7)
                r = 1 + 7 * t
                ring = pygame.Rect(0, 0, round(r * 2.4), round(r * 1.2))
                ring.center = (round(x), round(y))
                alpha = round(150 * (1 - t))
                if alpha <= 0 or ring.width < 2 or ring.height < 2:
                    continue
                layer = pygame.Surface(ring.size, pygame.SRCALPHA)
                pygame.draw.ellipse(layer, (170, 180, 186, alpha), layer.get_rect(), 1)
                surface.blit(layer, ring)

    def mushroom_clusters(self):
        """The room's clusters of glowing mushrooms (a palette with
        "mushroom_glow": the Cave), picked once: [(center, color, seed)],
        MUSHROOM_CLUSTERS of them on open floor, mostly against a wall
        (where they like to grow), never in a doorway's way or in water."""
        if hasattr(self, "_mushrooms"):
            return self._mushrooms
        self._mushrooms = []
        colors = self.palette
        if "mushroom_glow" not in colors:
            return self._mushrooms
        rng = random.Random(self._decor_seed() * 79 + 31)
        keep_clear = {t for tiles in self.approach_tiles.values() for t in tiles}
        keep_clear |= {(c + dc, r + dr) for c, r in keep_clear for dc in (-1, 0, 1) for dr in (-1, 0, 1)}
        floor = [(c, r) for r in range(1, self.rows - 1) for c in range(1, self.cols - 1)
                 if not self.is_solid(c, r) and (c, r) not in self.water and (c, r) not in keep_clear
                 and self.tile(c, r) not in (STAIRS, RAISED)]
        by_wall = [t for t in floor if any(self.is_solid(t[0] + dc, t[1] + dr)
                                           for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
        taken = set()
        for _ in range(rng.randint(*MUSHROOM_CLUSTERS)):
            pool = [t for t in (by_wall if by_wall and rng.random() < 0.8 else floor)
                    if all(abs(t[0] - c) + abs(t[1] - r) > 3 for c, r in taken)]
            if not pool:
                break
            col, row = rng.choice(pool)
            taken.add((col, row))
            rect = tile_rect(col, row)
            center = (rect.left + rng.randint(12, rect.width - 12), rect.top + rng.randint(14, rect.height - 8))
            self._mushrooms.append((center, rng.choice(colors["mushroom_glow"]), rng.randrange(1 << 30)))
        return self._mushrooms

    def light_spots(self, time=0.0):
        """Lights in the room itself, for when it's dark (see Lighting):
        [(center, radius)], e.g. the Cave's glowing mushrooms, each gently
        pulsing (`time`: seconds, for the pulse)."""
        return [(center, MUSHROOM_LIGHT + MUSHROOM_PULSE * math.sin(time * 1.6 + seed % 7))
                for center, _, seed in self.mushroom_clusters()]

    def _draw_mushrooms(self, surface):
        """Each cluster of glowing mushrooms: a soft halo of its light on the
        floor round it, then three to six little mushrooms of different
        sizes (pale stems, glowing caps with brighter spots), the bigger
        ones toward the back."""
        colors = self.palette
        for center, glow, seed in self.mushroom_clusters():
            rng = random.Random(seed)
            halo = pygame.Surface((72, 72), pygame.SRCALPHA)
            for r in range(34, 4, -3):                     # (Fading out smoothly toward its edge)
                pygame.draw.circle(halo, (*glow, round(7 + 5 * (34 - r) / 3)), (36, 36), r)
            surface.blit(halo, (center[0] - 36, center[1] - 36))
            shrooms = []
            for _ in range(rng.randint(3, 6)):
                shrooms.append((center[0] + rng.randint(-11, 11), center[1] + rng.randint(-6, 6),
                                rng.randint(3, 6)))
            for x, y, size in sorted(shrooms, key=lambda m: m[1]):     # (Back ones first)
                stem = size + 2
                pygame.draw.line(surface, _darken(colors["mushroom_stem"], 0.7), (x + 1, y), (x + 1, y - stem), 2)
                pygame.draw.line(surface, colors["mushroom_stem"], (x, y), (x, y - stem), 2)
                cap = pygame.Rect(0, 0, size * 2 + 2, size + 2)
                cap.midbottom = (x, y - stem + 2)
                pygame.draw.ellipse(surface, _darken(glow, 0.6), cap.move(0, 1))
                pygame.draw.ellipse(surface, glow, cap)
                light = tuple(min(255, c + 70) for c in glow)
                pygame.draw.ellipse(surface, light, cap.inflate(-size, -size // 2 - 1).move(-1, -1))
                if size >= 5:
                    surface.fill((250, 255, 250), (cap.centerx + 2, cap.top + 2, 1, 1))

    def _draw_carpets(self, surface):
        """A carpet runner in from each doorway (the Library): as wide as the
        doorway, CARPET_DEPTH tiles in (stopping short of anything solid),
        deep red with a gold border down its sides and across its far end,
        a row of diamonds down its middle, and a fringe at the far end."""
        colors = self.palette
        T = TILE_SIZE
        for door, tiles in self.approach_tiles.items():
            if door not in self.doors:
                continue
            side = door_side(door)
            step = {"north": (0, 1), "south": (0, -1), "west": (1, 0), "east": (-1, 0)}[side]
            mouth = self.door_tiles[door]
            covered = []
            for depth in range(1, CARPET_DEPTH + 1):
                ring = [(c + step[0] * depth, r + step[1] * depth) for c, r in mouth]
                if any(self.is_solid(c, r) for c, r in ring):
                    break
                covered += ring
            if not covered:
                continue
            area = pygame.Rect(min(c for c, _ in covered) * T, min(r for _, r in covered) * T, 0, 0)
            area.width = (max(c for c, _ in covered) + 1) * T - area.left
            area.height = (max(r for _, r in covered) + 1) * T - area.top
            runner = area.inflate(-10, 0) if side in ("north", "south") else area.inflate(0, -10)
            pygame.draw.rect(surface, colors["carpet_dark"], runner.move(0, 2))
            surface.fill(colors["carpet"], runner)
            trim = colors["carpet_trim"]
            along = side in ("north", "south")              # (It runs up and down)
            inset = runner.inflate(-8, -8)
            if along:
                surface.fill(trim, (runner.left + 3, runner.top, 2, runner.height))
                surface.fill(trim, (runner.right - 5, runner.top, 2, runner.height))
            else:
                surface.fill(trim, (runner.left, runner.top + 3, runner.width, 2))
                surface.fill(trim, (runner.left, runner.bottom - 5, runner.width, 2))
            # The far end: a gold band and a fringe of tassels
            if side == "north":
                end = pygame.Rect(runner.left, runner.bottom - 4, runner.width, 2)
                fringe = [(x, runner.bottom, x, runner.bottom + 4) for x in range(runner.left + 2, runner.right - 1, 4)]
            elif side == "south":
                end = pygame.Rect(runner.left, runner.top + 2, runner.width, 2)
                fringe = [(x, runner.top - 4, x, runner.top) for x in range(runner.left + 2, runner.right - 1, 4)]
            elif side == "west":
                end = pygame.Rect(runner.right - 4, runner.top, 2, runner.height)
                fringe = [(runner.right, y, runner.right + 4, y) for y in range(runner.top + 2, runner.bottom - 1, 4)]
            else:
                end = pygame.Rect(runner.left + 2, runner.top, 2, runner.height)
                fringe = [(runner.left - 4, y, runner.left, y) for y in range(runner.top + 2, runner.bottom - 1, 4)]
            surface.fill(trim, end)
            for x0, y0, x1, y1 in fringe:
                pygame.draw.line(surface, trim, (x0, y0), (x1, y1), 1)
            # Diamonds down its middle
            length = runner.height if along else runner.width
            for k in range(1, length // 26 + 1):
                if along:
                    cx, cy = runner.centerx, runner.top + k * 26 - 8
                else:
                    cx, cy = runner.left + k * 26 - 8, runner.centery
                d = 8
                pygame.draw.polygon(surface, colors["carpet_motif"], [(cx, cy - d), (cx + d, cy), (cx, cy + d), (cx - d, cy)])
                pygame.draw.polygon(surface, trim, [(cx, cy - d), (cx + d, cy), (cx, cy + d), (cx - d, cy)], 1)
                surface.fill(trim, (cx - 1, cy - 1, 2, 2))
            # A little wear along the nap
            wear = random.Random(_tile_hash(area.left, area.top))
            for _ in range(area.width * area.height // 220):
                x, y = inset.left + wear.randrange(max(1, inset.width)), inset.top + wear.randrange(max(1, inset.height))
                surface.fill(colors["carpet_dark"], (x, y, 2, 1))

    def _draw_sand_floor(self, surface, rect, col, row):
        """A floor tile of damp sand: faint ripples running across it (wavy
        lines, lit on one side and shaded on the other, that run on from tile
        to tile), grains of sand, now and then a pebble, and often a shell."""
        colors = self.palette
        rng = random.Random(self._decor_seed() * 47 + col * 7919 + row * 104729)
        surface.fill(colors["sand"], rect)
        surface.set_clip(rect)
        spacing = 10                                        # Ripples: one every this many pixels
        first = rect.top - rect.top % spacing - spacing
        for y0 in range(first, rect.bottom + spacing, spacing):
            light, dark = [], []
            for x in range(rect.left - 4, rect.right + 5, 4):
                y = y0 + 3 * math.sin(x * 0.07 + y0 * 0.31) + 1.5 * math.sin(x * 0.19 + y0 * 0.9)
                light.append((x, y))
                dark.append((x, y + 1))
            pygame.draw.lines(surface, colors["sand_light"], False, light, 1)
            pygame.draw.lines(surface, colors["sand_dark"], False, dark, 1)
        for _ in range(rng.randint(8, 14)):                 # Grains
            shade = _lighten(colors["sand"], rng.choice((-22, -14, 14, 24)))
            surface.fill(shade, (rect.left + rng.randrange(rect.width), rect.top + rng.randrange(rect.height), 1, 1))
        if rng.random() < 0.15:                             # A pebble
            x, y = rect.left + rng.randint(5, rect.width - 9), rect.top + rng.randint(5, rect.height - 8)
            w = rng.randint(3, 5)
            pygame.draw.ellipse(surface, colors["pebble_dark"], (x, y + 1, w, w - 1))
            pygame.draw.ellipse(surface, _lighten(colors["pebble"], rng.randint(-8, 8)), (x, y, w, w - 1))
        if rng.random() < 0.18:                             # A shell
            x, y = rect.left + rng.randint(9, rect.width - 9), rect.top + rng.randint(9, rect.height - 9)
            _draw_shell(surface, (x, y), rng.choice(colors["shells"]), rng)
        surface.set_clip(None)

    def _draw_cave_floor(self, surface, rect, col, row, raised=False):
        """A floor tile of a coastal cavern: damp stone with darker blotches
        and pale grains of sand, and scattered about (not on every tile) a
        pebble or two, a little heap of rubble, or now and then a shell."""
        colors = self.palette
        rng = random.Random(self._decor_seed() * 37 + col * 7919 + row * 104729)
        lift = RAISED_LIGHTEN if raised else 0
        base = colors["floor_a"] if (row + col) % 2 == 0 else colors["floor_b"]
        base = _lighten(base, lift)
        surface.set_clip(rect)
        for _ in range(rng.randint(0, 2)):                 # Damp blotches
            spot = (rect.left + rng.randrange(rect.width), rect.top + rng.randrange(rect.height))
            pygame.draw.circle(surface, _darken(base, 0.9), spot, rng.randint(6, 13))
        for _ in range(rng.randint(3, 7)):                 # Grains of sand
            surface.fill(_lighten(base, rng.randint(8, 16)),
                         (rect.left + rng.randrange(rect.width), rect.top + rng.randrange(rect.height), 1, 1))
        if rng.random() < 0.3:                             # A pebble or two
            for _ in range(rng.randint(1, 2)):
                x, y = rect.left + rng.randint(5, rect.width - 9), rect.top + rng.randint(5, rect.height - 8)
                w = rng.randint(3, 5)
                h = max(3, w - rng.randint(0, 1))           # (Roundish, not a flat bar)
                pygame.draw.ellipse(surface, colors["pebble_dark"], (x, y + 1, w, h))
                pygame.draw.ellipse(surface, _lighten(colors["pebble"], rng.randint(-8, 8)), (x, y, w, h))
        if rng.random() < 0.12:                            # A little heap of rubble
            cx, cy = rect.left + rng.randint(10, rect.width - 10), rect.top + rng.randint(10, rect.height - 10)
            for _ in range(rng.randint(3, 6)):
                x, y = cx + rng.randint(-7, 7), cy + rng.randint(-5, 5)
                size = rng.randint(2, 4)
                shard = [(x + rng.randint(-1, 0), y - size), (x + size, y + rng.randint(-1, 1)),
                         (x + rng.randint(0, 1), y + size - 1), (x - size + 1, y + rng.randint(0, 1))]
                pygame.draw.polygon(surface, colors["pebble_dark"], [(px + 1, py + 1) for px, py in shard])
                pygame.draw.polygon(surface, _lighten(colors["pebble"], rng.randint(-10, 6)), shard)
        if not raised and rng.random() < 0.05:             # Now and then, a shell
            x, y = rect.left + rng.randint(9, rect.width - 9), rect.top + rng.randint(9, rect.height - 9)
            _draw_shell(surface, (x, y), rng.choice(colors["shells"]), rng)
        surface.set_clip(None)

    def _draw_rock_walls(self, surface, tiles):
        """The walls at `tiles` as rough cavern rock: lumps of rock in a few
        shades, overlapping across tile edges (but never out over the floor),
        each lit along its upper edge, with dark cracks between; and a
        ragged, lighter lip wherever the floor lies above."""
        if not tiles:
            return
        colors = self.palette
        walls = set(tiles)
        layer = pygame.Surface(self.size, pygame.SRCALPHA)
        for col, row in tiles:
            layer.fill(colors["rock_dark"], tile_rect(col, row))
        for col, row in tiles:
            rng = random.Random(self._decor_seed() * 41 + col * 7919 + row * 104729)
            rect = tile_rect(col, row)
            for _ in range(rng.randint(2, 3)):
                cx = rect.left + rng.randint(4, rect.width - 4)
                cy = rect.top + rng.randint(4, rect.height - 4)
                radius = rng.randint(11, 17)
                count = rng.randint(7, 9)
                spin = rng.uniform(0, math.tau)
                points = []
                for i in range(count):
                    a = spin + i * math.tau / count
                    r = radius * rng.uniform(0.7, 1.12)
                    points.append((cx + math.cos(a) * r, cy + math.sin(a) * r * 0.85))
                shade = _lighten(rng.choice((colors["rock_a"], colors["rock_b"])), rng.randint(-6, 6))
                pygame.draw.polygon(layer, shade, points)
                for i in range(count):                      # Lit along its upper edge
                    a, b = points[i], points[(i + 1) % count]
                    if (a[1] + b[1]) / 2 < cy - radius * 0.3:
                        pygame.draw.line(layer, colors["rock_light"], a, b, 2)
                pygame.draw.polygon(layer, colors["rock_dark"], points, 1)
            if rng.random() < 0.35:                         # A crack
                x, y = rect.left + rng.randint(6, rect.width - 6), rect.top + rng.randint(4, 14)
                for _ in range(3):
                    nx, ny = x + rng.randint(-6, 6), y + rng.randint(5, 9)
                    pygame.draw.line(layer, colors["rock_dark"], (x, y), (nx, ny), 2)
                    x, y = nx, ny
        for row in range(self.rows):                        # (Never out over the floor)
            for col in range(self.cols):
                if (col, row) not in walls:
                    layer.fill((0, 0, 0, 0), tile_rect(col, row))
        surface.blit(layer, (0, 0))
        # The lip: a ragged edge where the floor lies above (its height
        # runs on smoothly from tile to tile)
        seed = self._decor_seed() % 1000
        for col, row in tiles:
            if self.is_solid(col, row - 1):
                continue
            rect = tile_rect(col, row)
            points = [(rect.left, rect.top)]
            for x in range(rect.left, rect.right + 1, 4):
                h = WALL_TOP_HEIGHT - 1 + 2.5 * math.sin(x * 0.29 + seed) + 1.5 * math.sin(x * 0.83 + seed * 0.7)
                points.append((x, rect.top + h))
            points.append((rect.right, rect.top))
            pygame.draw.polygon(surface, colors["wall_top"], points)
            pygame.draw.lines(surface, colors["rock_dark"], False, points[1:-1], 1)

    def path_tiles(self):
        """Floor tiles (col, row) of the stone paths in a "dead_grass" room:
        a DOOR_WIDTH-wide path from each doorway straight to the middle of the
        room, meeting in a small paved square there (just the square if the
        room has no doors)."""
        if not hasattr(self, "_paths"):
            door_cols, door_rows = door_lines(self.cols, self.rows)
            mid_col, mid_row = self.cols // 2, self.rows // 2
            tiles = set()
            if "north" in self.doors:
                tiles |= {(c, r) for c in door_cols for r in range(0, mid_row + 1)}
            if "south" in self.doors:
                tiles |= {(c, r) for c in door_cols for r in range(mid_row, self.rows)}
            if "west" in self.doors:
                tiles |= {(c, r) for r in door_rows for c in range(0, mid_col + 1)}
            if "east" in self.doors:
                tiles |= {(c, r) for r in door_rows for c in range(mid_col, self.cols)}
            square = (mid_col, mid_row)
            if self.gorge and self.boss_spot is not None:
                # Ridico's outcrop: the path runs its whole length, to a
                # square where he waits
                tiles |= {(c, r) for r in door_rows for c in range(self.cols)}
                square = (int(self.boss_spot[0]) // TILE_SIZE, int(self.boss_spot[1]) // TILE_SIZE)
            reach = DOOR_WIDTH // 2 + 1         # The square, its corners cut off
            for dr in range(-reach, reach + 1):
                for dc in range(-reach, reach + 1):
                    if abs(dc) + abs(dr) < 2 * reach:
                        tiles.add((square[0] + dc, square[1] + dr))
            self._paths = tiles
        return self._paths

    def _bare_at(self, x, y, by_path=False):
        """How bare the ground is at (x, y) in tiles, in a dead grass room:
        0 (grass) to 1 (dirt). `by_path`: next to a stone path, which wears
        it a little more."""
        noise = self._patch_noise(x + 37.5, y + 91.25)      # (Not the paths' wear)
        bare = (noise - GRASS_DIRT_FROM) / GRASS_DIRT_SPREAD
        if by_path:
            bare = max(bare, GRASS_PATH_WEAR * (0.5 + noise))     # (Just blotches)
        return max(0.0, min(1.0, bare))

    def _draw_dead_grass(self, surface, rect, col, row, raised=False):
        """A floor tile of dead grass: a thatch of short, dry blades in
        straw, olive and dark brown on the muddy ground, worn through to bare
        dirt in patches (_bare_at) with ragged edges, specks and pebbles in
        the dirt and only a stray blade or two left there."""
        colors = self.palette
        rng = random.Random(self._decor_seed() * 17 + col * 7919 + row * 104729)
        lift = RAISED_LIGHTEN if raised else 0
        paths = self.path_tiles()
        by_path = any((col + dc, row + dr) in paths
                      for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        half = rect.width // 2
        quarters = []
        for qy in range(2):
            for qx in range(2):
                quarter = pygame.Rect(rect.left + qx * half, rect.top + qy * half, half, half)
                bare = 0.0 if raised else self._bare_at(col + (qx + 0.5) / 2, row + (qy + 0.5) / 2,
                                                        by_path)
                quarters.append((quarter, bare))
        surface.set_clip(rect)                  # (Blotches stay in this tile)
        dirt = _lighten(colors["dirt"], lift)
        for quarter, bare in quarters:
            if bare <= 0:
                continue
            if bare > 0.8:
                surface.fill(dirt, quarter.inflate(-4, -4))
            for _ in range(1 + round(4 * bare)):
                r = rng.randint(3, 5 + round(6 * bare))
                spot = (quarter.centerx + rng.randint(-7, 7), quarter.centery + rng.randint(-7, 7))
                pygame.draw.circle(surface, dirt, spot, r)
        for quarter, bare in quarters:
            if bare > 0.25:                     # Specks and pebbles in the dirt
                for _ in range(round(4 * bare)):
                    x = quarter.left + rng.randrange(quarter.width)
                    y = quarter.top + rng.randrange(quarter.height)
                    surface.fill(colors["dirt_dark"] if rng.random() < 0.7 else colors["cobble"],
                                 (x, y, rng.choice((1, 2, 2)), rng.choice((1, 2))))
        # Blades of dead grass: thick on the grass, a stray one on the dirt
        grass = colors["dead_grass"]
        shades = (_lighten(grass, lift), _lighten(tuple(max(0, c - 22) for c in grass), lift),
                  _lighten((grass[0] - 30, grass[1] - 22, grass[2] - 18), lift),
                  _lighten((grass[0] + 18, grass[1] + 14, grass[2] + 6), lift))
        for quarter, bare in quarters:
            for _ in range(round(rng.randint(2, 4) * (1 - bare) ** 2 + (rng.random() < 0.2))):
                x = quarter.left + rng.randint(1, quarter.width - 2)
                y = quarter.top + rng.randint(5, quarter.height)
                height = rng.randint(3, 6)
                shade = rng.choice(shades)
                lean = rng.choice((-2, -1, 1, 2))   # (Dry blades flop over)
                pygame.draw.line(surface, shade, (x, y), (x + lean, y - height))
                if rng.random() < 0.6:
                    pygame.draw.line(surface, shade, (x + 1, y), (x + 1 - lean, y - height + 2))
        surface.set_clip(None)

    def _draw_grass(self, surface, rect, col, row):
        """A few short blades of grass on a floor tile, in the palette's
        "grass" color (the same blades on the same tile every time)."""
        rng = random.Random(col * 7919 + row * 104729)
        color = self.palette["grass"]
        dark = tuple(max(0, c - 14) for c in color)
        for _ in range(rng.randint(2, 4)):
            x = rect.left + rng.randint(4, rect.width - 5)
            y = rect.top + rng.randint(8, rect.height - 3)
            height = rng.randint(3, 6)
            shade = color if rng.random() < 0.6 else dark
            pygame.draw.line(surface, shade, (x, y), (x - 2, y - height))
            pygame.draw.line(surface, shade, (x, y), (x + 1, y - height - 1))
            pygame.draw.line(surface, shade, (x, y), (x + 3, y - height + 1))

    def _render(self):
        """Draw the whole room onto a new surface (what `image` holds): the
        floor in the palette's style, water, holes, ledges and counters, floor
        decoration, wall shadows, the walls and central blocks, and the
        doorways. Outdoors, just the bridge (_render_bridge)."""
        colors = self.palette
        if self.outdoor:
            # Just the bridge (a rim-lit silhouette) on a transparent layer;
            # draw() puts the scrolling sunset behind it.
            return self._render_bridge()
        # Indoors, void tiles are a hole: left see-through so whatever is
        # drawn behind the room (the boss room's background) shows.
        has_hole = any(VOID in line for line in self.layout)
        surface = pygame.Surface(self.size, pygame.SRCALPHA if has_hole else 0)

        # (The Sea: sand only by the water; rock further off)
        sand = self._sand_tiles() if "sand" in colors else set()
        self._sand = sand

        # Floor: a checkerboard, with the palette's own floor (grass, boards,
        # cobbles, rubble, sand...) drawn over it, then stairs and shallow water
        for row in range(self.rows):
            for col in range(self.cols):
                if self.is_solid(col, row) or self.outdoor:
                    continue
                rect = tile_rect(col, row)
                color = colors["floor_a"] if (row + col) % 2 == 0 else colors["floor_b"]
                if self.tile(col, row) in (RAISED, STAIRS):
                    color = _lighten(color, RAISED_LIGHTEN)
                surface.fill(color, rect)
                if "grass" in colors and self.tile(col, row) not in (RAISED, STAIRS) \
                        and (col, row) not in self.water:
                    self._draw_grass(surface, rect, col, row)
                if "plank_a" in colors and self.tile(col, row) != STAIRS \
                        and (col, row) not in self.water:
                    self._draw_wood(surface, rect, col, row,
                                    raised=self.tile(col, row) == RAISED)
                if "dead_grass" in colors and self.tile(col, row) != STAIRS \
                        and (col, row) not in self.water:
                    # Stone paths through dead grass (path_tiles)
                    if (col, row) in self.path_tiles():
                        self._draw_cobble(surface, rect, col, row,
                                          raised=self.tile(col, row) == RAISED,
                                          wear_most=PATH_WEAR_MOST)
                    else:
                        self._draw_dead_grass(surface, rect, col, row,
                                              raised=self.tile(col, row) == RAISED)
                elif "mud" in colors and self._is_mud(col, row) and self.tile(col, row) != STAIRS \
                        and (col, row) not in self.water:
                    self._draw_mud_grass(surface, rect, col, row)
                elif "cobble" in colors and self.tile(col, row) not in (STAIRS,) \
                        and (col, row) not in self.water:
                    self._draw_cobble(surface, rect, col, row,
                                      raised=self.tile(col, row) == RAISED)
                    if "mud" in colors:
                        self._draw_mud_spill(surface, rect, col, row)
                elif "rubble" in colors and self.tile(col, row) != STAIRS \
                        and (col, row) not in self.water:
                    self._draw_rubble_floor(surface, rect, col, row,
                                            raised=self.tile(col, row) == RAISED)
                elif "flagstone" in colors and self.tile(col, row) != STAIRS \
                        and (col, row) not in self.water:
                    self._draw_stone_tiles(surface, rect, col, row,
                                           raised=self.tile(col, row) == RAISED)
                elif "ash" in colors and self.tile(col, row) != STAIRS \
                        and (col, row) not in self.water:
                    self._draw_ash_floor(surface, rect, col, row,
                                         raised=self.tile(col, row) == RAISED)
                elif "clouds" in colors and self.tile(col, row) != STAIRS:
                    self._draw_cloud_floor(surface, rect, col, row)
                elif "metal_tile" in colors and self.tile(col, row) != STAIRS \
                        and (col, row) not in self.water:
                    self._draw_metal_floor(surface, rect, col, row,
                                           raised=self.tile(col, row) == RAISED)
                elif (col, row) in sand and self.tile(col, row) != STAIRS \
                        and (col, row) not in self.water:
                    self._draw_sand_floor(surface, rect, col, row)
                elif "shells" in colors and self.tile(col, row) != STAIRS \
                        and (col, row) not in self.water:
                    if sand:
                        self._draw_cave_floor(surface, rect, col, row,
                                              raised=self.tile(col, row) == RAISED)
                        self._draw_sand_spill(surface, rect, col, row, sand)
                        continue
                    self._draw_cave_floor(surface, rect, col, row,
                                          raised=self.tile(col, row) == RAISED)
                if self.tile(col, row) == STAIRS:
                    self._draw_stairs(surface, rect)
                if (col, row) in self.water:
                    if "pool" in colors:
                        self._draw_rock_pool(surface, rect, col, row)
                    else:
                        self._draw_water(surface, rect, col, row)
        if "pool" in colors and self.water:
            self._draw_pool_rims(surface)       # (Over the floor around them too)
        for row in range(self.rows):
            for col in range(self.cols):
                if self.tile(col, row) == DEEP_WATER or (col, row) in self.bridge_tiles:
                    if "sea_deep" in colors:
                        self._draw_cave_sea(surface, tile_rect(col, row), col, row)
                    else:
                        self._draw_deep_water(surface, tile_rect(col, row), col, row)
        if "sea_deep" in colors:
            deep = {(c, r) for r in range(self.rows) for c in range(self.cols)
                    if self.tile(c, r) == DEEP_WATER} | self.bridge_tiles    # (Water under the bridge)
            if deep:
                self._draw_pool_rims(surface, deep, foam=True)      # (Its shore)
        if self.falling:
            self._draw_underside(surface)
        if self.gorge:
            self._draw_cliff_face(surface)
        if has_hole:
            self._draw_hole_edges(surface)
        self._draw_ledges(surface)
        self._draw_counters(surface)
        for paint in self.floor_decor:
            paint(surface)
        if "lava" in colors:
            self._draw_lava_cracks(surface)
        if "carpet" in colors:
            self._draw_carpets(surface)
        if "paper" in colors:
            self._draw_strewn_books(surface)
        if "mushroom_glow" in colors:
            self._draw_mushrooms(surface)
        if "puddle" in colors:
            self._draw_puddles(surface)

        # Shadows first, so walls drawn afterwards sit on top of them.
        # (Not under a boulder: it's round, and casts its own; nor a gravestone)
        boulders = set()
        if "crate_wood" in colors and not self.columns:
            central_tiles = self.central_blocks()
            for block in self._blocks(central_tiles):
                if not self._is_crates(block, central_tiles):
                    boulders |= {(c, r) for c in range(block.left // TILE_SIZE, block.right // TILE_SIZE)
                                 for r in range(block.top // TILE_SIZE, block.bottom // TILE_SIZE)}
        if ("grave_stone" in colors or "vat_liquid" in colors) and not self.columns:     # (Nor under a gravestone, or a vat)
            boulders |= {(b.left // TILE_SIZE, b.top // TILE_SIZE) for b in self._blocks(self.central_blocks())
                         if b.width == TILE_SIZE and b.height == TILE_SIZE}
        for row in range(self.rows):
            for col in range(self.cols):
                if (col, row) in boulders:
                    continue
                if self.is_wall(col, row) and not self.is_solid(col, row + 1):
                    below = tile_rect(col, row + 1)
                    surface.fill(colors["wall_shadow"],
                                 (below.x, below.y, TILE_SIZE, SHADOW_HEIGHT))

        # Walls, in the palette's style, with a lighter top edge wherever the
        # tile above is open. (Depending on the palette, the central blocks
        # are drawn instead as bookcases, crates and boulders, gravestones or
        # vats; in Lucian's room, as stone columns.)
        central = (self.central_blocks()
                   if ("bookcase_frame" in colors or "crate_wood" in colors or "grave_stone" in colors
                       or "vat_liquid" in colors or self.columns) else set())
        # (The Graveyard: lone single-tile blocks are gravestones; bigger ones stay walls)
        graves = set()
        if "grave_stone" in colors and not self.columns:
            graves = {(b.left // TILE_SIZE, b.top // TILE_SIZE) for b in self._blocks(central)
                      if b.width == TILE_SIZE and b.height == TILE_SIZE}
            central = set(graves)
        # (The Lab: lone single-tile blocks are vats; bigger ones stay walls)
        vats = set()
        if "vat_liquid" in colors and not self.columns:
            vats = {(b.left // TILE_SIZE, b.top // TILE_SIZE) for b in self._blocks(central)
                    if b.width == TILE_SIZE and b.height == TILE_SIZE}
            central = set(vats)
        self._vats = sorted(vats)
        if "glitch" in colors:
            central = set()                     # (The ??? biome: every block glitches, like the walls)
        props = central if "crate_wood" in colors and not self.columns else set()   # Crates and boulders
        stumps = self._pick_stumps() if "wall_stone" in colors else set()
        bookcases = central if not self.columns and not props and not graves and not vats else set()
        columns = central if self.columns else set()
        if "rock_a" in colors:
            # (Rough rock: the Sea's coastal cavern)
            self._draw_rock_walls(surface, [(col, row) for row in range(self.rows)
                                            for col in range(self.cols)
                                            if self.is_wall(col, row) and (col, row) not in central])
        for row in range(self.rows):
            for col in range(self.cols):
                if not self.is_wall(col, row) or (col, row) in central or "rock_a" in colors:
                    continue
                wall = tile_rect(col, row)
                if "glitch" in colors:                  # (Glitching static: the ??? biome's)
                    draw_glitch_wall(surface, wall, col, row, colors["wall"],
                                     top=not self.is_solid(col, row - 1))
                    continue
                if "wall_plank_a" in colors:            # (Wood paneling: the Library's)
                    self._draw_wood_wall(surface, wall, col, row,
                                         top=not self.is_solid(col, row - 1))
                    continue
                if "obsidian" in colors:                # (Charred obsidian: Hell's)
                    self._draw_obsidian_wall(surface, wall, col, row,
                                             top=not self.is_solid(col, row - 1))
                    continue
                if "stone_block" in colors:             # (Weathered stone: the Graveyard's)
                    self._draw_weathered_wall(surface, wall, col, row,
                                              top=not self.is_solid(col, row - 1))
                    continue
                if "marble" in colors:                  # (Marble: Heaven's)
                    self._draw_marble_wall(surface, wall, col, row,
                                           top=not self.is_solid(col, row - 1))
                    continue
                if "wall_stone" in colors:              # (Cobblestone: the Crossroads')
                    if (col, row) in stumps:
                        # A stump in place of the stones: the ground round it, then it
                        surface.fill(colors["floor_a"] if (row + col) % 2 == 0 else colors["floor_b"], wall)
                        if "dead_grass" in colors:
                            self._draw_dead_grass(surface, wall, col, row)
                        self._draw_stump(surface, wall, col, row, tree=(col, row) in self.tree_feet)
                        continue
                    self._draw_cobble_wall(surface, wall, col, row,
                                           top=not self.is_solid(col, row - 1))
                    continue
                if "steel" in colors:                   # (Riveted steel: the Lab's)
                    self._draw_steel_wall(surface, wall, col, row,
                                          top=not self.is_solid(col, row - 1))
                    continue
                if "brick_a" in colors:                 # (Stone bricks: the Castle's)
                    self._draw_brick_wall(surface, wall, col, row,
                                          top=not self.is_solid(col, row - 1))
                    continue
                surface.fill(colors["wall"], wall)
                if not self.is_solid(col, row - 1):
                    surface.fill(colors["wall_top"],
                                 (wall.x, wall.y, TILE_SIZE, WALL_TOP_HEIGHT))

        for col, row in bookcases:
            self._draw_bookcase(surface, col, row, bookcases)
        if columns:
            self._draw_columns(surface, columns)
        if props:
            self._draw_props(surface, props)
        for col, row in graves:
            self._draw_gravestone(surface, col, row)
        for col, row in vats:
            self._draw_vat(surface, col, row)
        if self.great_vat is not None:
            self._draw_great_vat(surface)

        # Doorways: a dark opening with a frame along the room-facing edge.
        t = DOOR_FRAME_THICKNESS
        for side, door in self.door_rects.items():
            surface.fill(colors["door"], door)
            frame = {
                "north": (door.left, door.bottom - t, door.width, t),
                "south": (door.left, door.top, door.width, t),
                "west":  (door.right - t, door.top, t, door.height),
                "east":  (door.left, door.top, t, door.height),
            }[door_side(side)]
            surface.fill(colors["door_frame"], frame)

        return surface

    def central_blocks(self):
        """Wall tiles of the room's central blocks: every group of wall
        tiles that doesn't touch the room's outer wall (so not the edge
        walls, nor anything jutting out of them)."""
        walls = {(c, r) for r in range(self.rows) for c in range(self.cols)
                 if self.is_wall(c, r)}
        outer = {(c, r) for c, r in walls
                 if c in (0, self.cols - 1) or r in (0, self.rows - 1)}
        reached, frontier = set(outer), list(outer)
        while frontier:                     # Everything joined to the outer wall
            c, r = frontier.pop()
            for nxt in ((c + 1, r), (c - 1, r), (c, r + 1), (c, r - 1)):
                if nxt in walls and nxt not in reached:
                    reached.add(nxt)
                    frontier.append(nxt)
        return walls - reached

    def _draw_wood(self, surface, rect, col, row, raised=False):
        """A floor tile of wooden boards: WOOD_PLANKS boards running
        left-right, each its own shade, with dark seams between them and
        their ends (staggered from board to board, WOOD_BOARD_TILES tiles
        long) and a faint grain line."""
        colors = self.palette
        height = rect.height // WOOD_PLANKS
        board_px = WOOD_BOARD_TILES * TILE_SIZE
        lift = RAISED_LIGHTEN if raised else 0
        for i in range(WOOD_PLANKS):
            board = row * WOOD_PLANKS + i               # Counted down the whole room
            mark = _tile_hash(board, 7)
            base = colors["plank_a"] if board % 2 == 0 else colors["plank_b"]
            shade = _lighten(base, (mark % 9) - 4 + lift)
            plank = pygame.Rect(rect.left, rect.top + i * height, rect.width, height)
            surface.fill(shade, plank)
            grain_y = plank.top + 3 + mark % max(1, height - 6)
            surface.fill(_darken(shade, 0.9), (plank.left, grain_y, plank.width, 1))
            surface.fill(_lighten(colors["plank_seam"], lift), (plank.left, plank.bottom - 1,
                                                                 plank.width, 1))
            # Board ends: each row of boards offset differently
            offset = (mark * 13) % board_px
            first = rect.left - (rect.left + offset) % board_px
            for x in range(first, rect.right, board_px):
                if x >= rect.left:
                    surface.fill(colors["plank_seam"], (x, plank.top, 2, height - 1))

    def _obsidian_point(self, x, y):
        """A corner of the obsidian's facets (a grid point every half tile,
        nudged a little), the same for every tile that shares it."""
        mark = _tile_hash(x * 17 + 5, y * 29 + 11)
        half = TILE_SIZE // 2
        if x % 2 == 0 and y % 2 == 0:
            return (x * half, y * half)             # (Tile corners stay put, so tiles meet)
        return (x * half + (mark % 9) - 4, y * half + (mark // 9) % 9 - 4)

    def _draw_obsidian_wall(self, surface, rect, col, row, top=False):
        """A wall tile of charred obsidian: glassy black facets (triangles
        between grid points every half tile, nudged so they're uneven, and
        shared with the tiles beside it), each its own near-black shade,
        some catching a cold glint along an edge; soot darkening its foot,
        and now and then an ember still glowing in it. With `top` (open
        floor above it), a dark cap with a faint glint along it."""
        colors = self.palette
        gx, gy = col * 2, row * 2
        for sx in range(2):
            for sy in range(2):
                a = self._obsidian_point(gx + sx, gy + sy)
                b = self._obsidian_point(gx + sx + 1, gy + sy)
                c = self._obsidian_point(gx + sx + 1, gy + sy + 1)
                d = self._obsidian_point(gx + sx, gy + sy + 1)
                mark = _tile_hash((gx + sx) * 3 + 1, (gy + sy) * 7 + 2)
                for i, tri in enumerate(((a, b, c), (a, c, d)) if mark % 2 else ((a, b, d), (b, c, d))):
                    shade = _lighten(colors["obsidian"], (_tile_hash(mark, i) % 11) - 5)
                    pygame.draw.polygon(surface, shade, tri)
                    if _tile_hash(mark, i + 5) % 4 == 0:      # A glint along one edge
                        pygame.draw.line(surface, colors["obsidian_glint"], tri[0], tri[1], 1)
                    pygame.draw.polygon(surface, colors["char"], tri, 1)
        # Soot toward its foot, and maybe an ember
        soot = pygame.Surface((rect.width, rect.height // 2), pygame.SRCALPHA)
        for i in range(soot.get_height()):
            soot.fill((*colors["char"], round(120 * i / soot.get_height())), (0, i, rect.width, 1))
        surface.blit(soot, (rect.left, rect.centery))
        mark = _tile_hash(col * 11 + 3, row * 5 + 9)
        if mark % 6 == 0:
            ex, ey = rect.left + 6 + mark % (rect.width - 12), rect.top + 10 + (mark // 7) % (rect.height - 16)
            glow = pygame.Surface((12, 12), pygame.SRCALPHA)
            pygame.draw.circle(glow, (*colors["ember"], 70), (6, 6), 5)
            surface.blit(glow, (ex - 6, ey - 6))
            surface.fill(colors["ember"], (ex, ey, 2, 2))
        if top:
            cap = pygame.Rect(rect.left, rect.top, rect.width, WALL_TOP_HEIGHT)
            surface.fill(colors["wall_top"], cap)
            surface.fill(colors["obsidian_glint"], (cap.left + (mark % 9), cap.top + 1, 10 + mark % 12, 1))
            surface.fill(colors["char"], (cap.left, cap.bottom, cap.width, 2))

    def _draw_lava_cracks(self, surface):
        """A few thin cracks snaking across the floor, lava glowing in them:
        each wanders from a random spot of open floor, turning a little at
        every step, now and then branching, and stops where it would run
        into anything solid (walls, a chasm). Drawn as a soft red glow
        around a bright, thin core."""
        colors = self.palette
        rng = random.Random(self._decor_seed() * 61 + 23)
        floor = [(c, r) for r in range(1, self.rows - 1) for c in range(1, self.cols - 1)
                 if not self.is_solid(c, r)]
        if not floor:
            return
        cracks = []

        def walk(start, angle, steps):
            points, (x, y) = [start], start
            for _ in range(steps):
                angle += rng.uniform(-35, 35)
                nx = x + math.cos(math.radians(angle)) * LAVA_CRACK_STEP * rng.uniform(0.6, 1.2)
                ny = y + math.sin(math.radians(angle)) * LAVA_CRACK_STEP * rng.uniform(0.6, 1.2)
                if self.is_solid(int(nx // TILE_SIZE), int(ny // TILE_SIZE)):
                    break
                x, y = nx, ny
                points.append((x, y))
                if rng.random() < 0.08 and steps > 6:               # A branch
                    cracks.append(walk((x, y), angle + rng.choice((-1, 1)) * rng.uniform(40, 80),
                                       rng.randint(3, 8)))
            return points

        for _ in range(rng.randint(*LAVA_CRACKS)):
            c, r = rng.choice(floor)
            start = (c * TILE_SIZE + rng.uniform(4, TILE_SIZE - 4), r * TILE_SIZE + rng.uniform(4, TILE_SIZE - 4))
            cracks.append(walk(start, rng.uniform(0, 360), rng.randint(*LAVA_CRACK_STEPS)))
        glow = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        for points in cracks:
            if len(points) > 1:
                pygame.draw.lines(glow, (*colors["lava_glow"], 70), False, points, 7)
                pygame.draw.lines(glow, (*colors["lava_glow"], 120), False, points, 4)
        surface.blit(glow, (0, 0))
        for points in cracks:
            if len(points) > 1:
                pygame.draw.lines(surface, colors["char"], False, [(x, y + 1) for x, y in points], 2)
                pygame.draw.lines(surface, colors["lava"], False, points, 1)
                for x, y in points[::4]:                            # Brighter where it's widest
                    surface.fill(_lighten(colors["lava"], 40), (round(x), round(y), 2, 1))

    def _draw_weathered_wall(self, surface, rect, col, row, top=False):
        """A wall tile of old, weathered stone: big blocks (two courses a
        tile, each a tile long, staggered, lined up across the wall) with
        worn, rounded corners, each its own shade, grimier toward its foot,
        pitted, and now and then cracked, chipped, or patched with lichen.
        With `top` (open floor above it), a worn cap along its top edge."""
        colors = self.palette
        T = TILE_SIZE
        half = T // 2
        surface.fill(colors["stone_seam"], rect)
        old_clip = surface.get_clip()
        surface.set_clip(rect.clip(old_clip) if old_clip else rect)
        for course in range(2):
            r = row * 2 + course
            y = rect.top + course * half
            shift = half if r % 2 else 0
            for n in range(-1, 2):
                x = rect.left + n * T + shift
                block = pygame.Rect(x + 1, y + 1, T - 2, half - 2)
                key = ((rect.left + n * T + shift) // half, r)      # (The same block from either tile)
                mark = _tile_hash(key[0] * 7 + 3, key[1] * 13 + 1)
                base = _lighten(colors["stone_block"], mark % 13 - 6)
                pygame.draw.rect(surface, base, block, border_radius=3)
                # Grime toward its foot, light along its top
                surface.fill(_darken(base, 0.84), (block.left + 2, block.bottom - 5, block.width - 4, 4))
                surface.fill(_lighten(base, 14), (block.left + 3, block.top + 1, block.width - 6, 1))
                spots = random.Random(mark)
                for _ in range(4):                              # Pits
                    px, py = block.left + spots.randrange(3, block.width - 3), block.top + spots.randrange(3, block.height - 3)
                    surface.fill(_darken(base, 0.7), (px, py, 1 + spots.randrange(2), 1))
                if mark % 7 == 0:                               # A crack
                    cx = block.left + spots.randrange(6, block.width - 6)
                    pygame.draw.lines(surface, colors["stone_seam"], False,
                                      [(cx, block.top), (cx + spots.randint(-3, 3), block.top + 6),
                                       (cx + spots.randint(-4, 4), block.bottom - 1)], 1)
                if mark % 9 == 1:                               # A chipped corner
                    surface.fill(colors["stone_seam"], (block.right - 5, block.top, 5, 4))
                if mark % 5 == 2:                               # A patch of lichen
                    lx = block.left + spots.randrange(4, block.width - 8)
                    ly = block.bottom - spots.randrange(4, 9)
                    for _ in range(3):
                        pygame.draw.circle(surface, colors["lichen"], (lx + spots.randint(-3, 5), ly + spots.randint(-2, 2)),
                                           spots.randint(2, 3))
                    surface.fill(colors["lichen_pale"], (lx, ly - 1, 2, 2))
        surface.set_clip(old_clip)
        if top:
            cap = pygame.Rect(rect.left, rect.top, rect.width, WALL_TOP_HEIGHT)
            surface.fill(colors["wall_top"], cap)
            wear = random.Random(_tile_hash(col, row * 3 + 1))
            for _ in range(3):                                  # (Worn dips along it)
                surface.fill(_darken(colors["wall_top"], 0.86),
                             (cap.left + wear.randrange(0, cap.width - 6), cap.top + 2, wear.randint(4, 9), 2))
            surface.fill(_lighten(colors["wall_top"], 12), (cap.left, cap.top, cap.width, 1))
            surface.fill(colors["stone_seam"], (cap.left, cap.bottom, cap.width, 2))

    def _draw_gravestone(self, surface, col, row):
        """A lone single-tile block in the Graveyard drawn as a gravestone:
        the floor round it, a low mound of earth, and a marker (fixed by
        where it is): a rounded headstone, a stone cross, or a cracked
        slab, worn and mossy."""
        colors = self.palette
        rect = tile_rect(col, row)
        surface.fill(colors["floor_a"] if (row + col) % 2 == 0 else colors["floor_b"], rect)
        if "cobble" in colors:
            self._draw_cobble(surface, rect, col, row)
        mark = _tile_hash(col * 5 + 2, row * 3 + 7)
        stone, dark, light = colors["grave_stone"], colors["grave_dark"], colors["grave_light"]
        moss = colors.get("lichen", dark)
        cx = rect.centerx
        mound = pygame.Rect(0, 0, rect.width - 6, 14)
        mound.midbottom = (cx, rect.bottom - 1)
        pygame.draw.ellipse(surface, colors["earth_dark"], mound.move(0, 1))
        pygame.draw.ellipse(surface, colors["earth"], mound)
        base = rect.bottom - 8                          # Where the marker meets the earth
        style = ("headstone", "cross", "slab")[mark % 3]
        if style == "headstone":
            body = pygame.Rect(cx - 12, rect.top + 2, 24, base - rect.top - 2)
            pygame.draw.rect(surface, dark, body.inflate(2, 2), border_top_left_radius=11, border_top_right_radius=11)
            pygame.draw.rect(surface, stone, body, border_top_left_radius=11, border_top_right_radius=11)
            pygame.draw.line(surface, light, (body.left + 3, body.top + 7), (body.left + 3, body.bottom - 3), 2)
            pygame.draw.line(surface, dark, (cx, body.top + 6), (cx, body.top + 15), 2)          # Carved cross
            pygame.draw.line(surface, dark, (cx - 4, body.top + 9), (cx + 4, body.top + 9), 2)
            for y in (body.top + 19, body.top + 22):                                        # Worn letters
                pygame.draw.line(surface, dark, (cx - 6, y), (cx + 6, y), 1)
            pygame.draw.circle(surface, moss, (body.right - 4, body.bottom - 3), 3)
        elif style == "cross":
            pygame.draw.rect(surface, dark, (cx - 4, rect.top + 1, 9, base - rect.top))
            pygame.draw.rect(surface, stone, (cx - 3, rect.top + 2, 7, base - rect.top - 2))
            pygame.draw.rect(surface, dark, (cx - 12, rect.top + 7, 25, 8))
            pygame.draw.rect(surface, stone, (cx - 11, rect.top + 8, 23, 6))
            pygame.draw.line(surface, light, (cx - 10, rect.top + 9), (cx + 10, rect.top + 9), 1)
            pygame.draw.rect(surface, dark, (cx - 8, base - 3, 17, 5))                           # Its plinth
            pygame.draw.circle(surface, moss, (cx + 3, base - 5), 2)
        else:
            body = pygame.Rect(cx - 13, rect.top + 7, 26, base - rect.top - 7)
            pygame.draw.rect(surface, dark, body.inflate(2, 2), border_radius=2)
            pygame.draw.rect(surface, _darken(stone, 0.94), body, border_radius=2)
            pygame.draw.lines(surface, dark, False, [(body.left + 6, body.top), (body.left + 10, body.top + 7),
                                                     (body.left + 7, body.top + 12), (body.left + 12, body.bottom)], 2)
            pygame.draw.polygon(surface, colors["floor_a"], [(body.right - 7, body.top - 1), (body.right + 1, body.top - 1),
                                                            (body.right + 1, body.top + 6)])         # A corner broken off
            for y in (body.top + 6, body.top + 10, body.top + 14):
                pygame.draw.line(surface, dark, (body.centerx, y), (body.right - 5, y), 1)
            pygame.draw.circle(surface, moss, (body.left + 4, body.bottom - 3), 3)

    def _pick_stumps(self):
        """Which outer wall tiles are tree stumps (cobbled walls): now and
        then (STUMP_CHANCE) one along the room's edge, never a corner, by a
        doorway or beside another, with open floor in front of it. Those on
        a side or the bottom wall may keep their tree (TREE_CHANCE), rising
        TREE_HEIGHT tiles above the stump: added to `overhead`, drawn over
        everything (only the stump is solid). Decided once per room."""
        if self.stumps or getattr(self, "_stumps_picked", False):
            return self.stumps
        self._stumps_picked = True
        if self.stump_plan is not None:             # (The floor's: shared with the rooms beside it)
            for (col, row), tree in sorted(self.stump_plan.items()):
                self.stumps.add((col, row))
                if tree is not None:
                    self._add_tree(col, row, *tree)
            return self.stumps
        rng = random.Random(self._decor_seed() * 53 + 17)
        for (col, row), inward_open in sorted(self.stump_spots().items()):
            if not inward_open or rng.random() >= STUMP_CHANCE:
                continue
            if any((col + dc, row + dr) in self.stumps for dc in (-1, 0, 1) for dr in (-1, 0, 1)):
                continue
            self.stumps.add((col, row))
            if row != 0 and rng.random() < TREE_CHANCE:
                height = min(rng.randint(*TREE_HEIGHT), row - 1)
                lean = 1 if col == 0 else -1 if col == self.cols - 1 else 0
                if height >= 2:
                    self._add_tree(col, row, height, lean, rng.randrange(1 << 30))
        return self.stumps

    def stump_spots(self):
        """The outer wall tiles that could be a stump: along the room's edge,
        not a corner, not within two tiles of a doorway. {(col, row): True
        if there's open floor just inside it}."""
        near_door = {(c + dc, r + dr) for tiles in self.door_tiles.values() for c, r in tiles
                     for dc in (-2, -1, 0, 1, 2) for dr in (-2, -1, 0, 1, 2)}
        spots = {}
        for row in range(self.rows):
            for col in range(self.cols):
                on_edge = col in (0, self.cols - 1) or row in (0, self.rows - 1)
                corner = col in (0, self.cols - 1) and row in (0, self.rows - 1)
                if not on_edge or corner or not self.is_wall(col, row) or (col, row) in near_door:
                    continue
                inward = ((col + (1 if col == 0 else -1 if col == self.cols - 1 else 0)),
                          (row + (1 if row == 0 else -1 if row == self.rows - 1 else 0)))
                spots[(col, row)] = not self.is_solid(*inward)
        return spots

    def _add_tree(self, col, row, height, lean, seed):
        """A tree still standing on the stump at (col, row): `height` tiles
        tall, leaning `lean` (+1 right, -1 left, 0 upright), its shape from
        `seed` (the same in every room that shows it), added to `overhead`
        with its foot on the floor at the bottom of the stump's tile."""
        self.tree_feet.add((col, row))
        image = self._tree_image(height, random.Random(seed), lean)
        stump = tile_rect(col, row)
        self.overhead.append((image, (stump.centerx - image.get_width() // 2,
                                      stump.bottom - image.get_height())))

    def _draw_cobble_wall(self, surface, rect, col, row, top=False):
        """A wall tile of cobbled fieldstones: rounded stones of uneven size
        in dark mortar, two courses a tile, offset like brickwork (and lined
        up across the wall), each its own shade, lit along the top and
        shaded underneath. With `top` (open floor above it), a cap of flat
        stones along its top edge."""
        colors = self.palette
        surface.fill(colors["wall_mortar"], rect)
        half = TILE_SIZE // 2
        for course in range(2):
            y = rect.top + course * half
            r = row * 2 + course
            shift = (half // 2) if r % 2 else 0
            for n in range(-1, 3):
                x = rect.left + n * half - shift
                mark = _tile_hash((col * 2 * 3 + n * 3 + r) * 7, r * 11 + 3)
                wobble = mark % 5 - 2
                stone = pygame.Rect(x + 2, y + 2 + (mark % 3) - 1, half - 3 + wobble, half - 4).clip(rect)
                if stone.width < 5 or stone.height < 5:
                    continue
                base = _lighten(colors["wall_stone"], (mark // 5) % 15 - 7)
                pygame.draw.rect(surface, base, stone, border_radius=6)
                pygame.draw.line(surface, _lighten(base, 18), (stone.left + 4, stone.top + 1),
                                 (stone.right - 5, stone.top + 1))
                pygame.draw.line(surface, _darken(base, 0.72), (stone.left + 4, stone.bottom - 2),
                                 (stone.right - 5, stone.bottom - 2))
                if mark % 13 == 0:                      # A speck of moss
                    surface.fill(colors.get("leaves_dark", base), (stone.left + 4, stone.bottom - 5, 4, 2))
        if top:
            cap = pygame.Rect(rect.left, rect.top, rect.width, WALL_TOP_HEIGHT)
            surface.fill(colors["wall_top"], cap)
            for x in range(rect.left - rect.left % 16 + 8 * (row % 2), rect.right, 16):
                if x > rect.left:
                    surface.fill(colors["wall_mortar"], (x, cap.top, 1, cap.height))
            surface.fill(_lighten(colors["wall_top"], 14), (cap.left, cap.top, cap.width, 1))
            surface.fill(colors["wall_mortar"], (cap.left, cap.bottom, cap.width, 2))

    def _draw_stump(self, surface, rect, col, row, tree=False):
        """A tree stump where a wall tile would be: a ring of bark round a
        pale cut top showing its growth rings, roots spreading at its foot.
        With `tree`, the foot of a standing tree instead (its trunk, drawn
        overhead, rises from it): bark all over, no cut top."""
        colors = self.palette
        bark, dark = colors["bark"], colors["bark_dark"]
        if tree:
            # The tree's foot: its flared base is part of the tree (drawn
            # overhead, so it runs on unbroken into the trunk); here, its
            # shadow and the roots spreading out over the ground from it
            foot = (rect.centerx, rect.bottom - 6)
            shade = pygame.Surface((rect.width, 14), pygame.SRCALPHA)
            pygame.draw.ellipse(shade, (0, 0, 0, 90), shade.get_rect())
            surface.blit(shade, (rect.left, rect.bottom - 13))
            roots = random.Random(_tile_hash(col * 9 + 4, row * 7 + 1))
            for side in (-1, 1):
                for k in range(2):
                    start = (foot[0] + side * (6 + k * 4), foot[1] - 2 - k * 2)
                    end = (start[0] + side * roots.randint(9, 15), start[1] + roots.randint(1, 5))
                    pygame.draw.line(surface, dark, (start[0], start[1] + 1), (end[0], end[1] + 1), 4)
                    pygame.draw.line(surface, bark, start, end, 3)
            return
        # (The ground shows at the corners; the stump fills the middle)
        body = rect.inflate(-6, -6)
        pygame.draw.ellipse(surface, dark, body.move(0, 3))                  # Its shadow side
        pygame.draw.ellipse(surface, bark, body)
        for i in range(5):                                                  # Furrows in the bark
            a = 2 * math.pi * i / 5 + col
            x = body.centerx + math.cos(a) * body.width * 0.42
            pygame.draw.line(surface, dark, (x, body.centery + 2), (x, body.bottom - 3), 1)
        top = pygame.Rect(0, 0, body.width - 6, body.height - 12)
        top.center = (body.centerx, body.centery - 3)
        pygame.draw.ellipse(surface, colors["stump_top"], top)
        for shrink in (6, 12, 18):                                          # Growth rings
            ring = top.inflate(-shrink, -shrink * top.height // max(1, top.width))
            if ring.width > 3 and ring.height > 2:
                pygame.draw.ellipse(surface, _darken(colors["stump_top"], 0.82), ring, 1)
        pygame.draw.ellipse(surface, dark, top, 1)
        for dx, dy in ((-1, 1), (1, 1)):                                    # Roots
            start = (body.centerx + dx * body.width * 0.3, body.bottom - 4)
            end = (start[0] + dx * 7, start[1] + dy * 3)
            pygame.draw.line(surface, bark, start, end, 3)

    def _tree_image(self, height, rng, lean=0):
        """A tree standing on a stump: a gnarled trunk rising `height` tiles,
        forking into a few crooked boughs with clumps of dull leaves (`lean`:
        +1 leaning right, -1 left, 0 upright). Drawn so its foot is at the
        bottom middle of the image (for `overhead`): the image covers the
        stump's tile too, its base flaring out on the ground there and
        narrowing into the trunk, so the tree rises out of its roots."""
        colors = self.palette
        T = TILE_SIZE
        width, tall = TREE_WIDTH * T, height * T + T + TREE_HEADROOM * T
        image = pygame.Surface((width, tall), pygame.SRCALPHA)
        bark, dark = colors["bark"], colors["bark_dark"]
        ground = pygame.math.Vector2(width / 2, tall - 6)
        # The flared base: wide on the ground, narrowing up into the trunk
        flare = [(ground.x - 15, ground.y), (ground.x - 9, ground.y - 9), (ground.x - 8, ground.y - 18),
                 (ground.x + 8, ground.y - 18), (ground.x + 10, ground.y - 9), (ground.x + 16, ground.y)]
        pygame.draw.polygon(image, dark, [(x + 2, y) for x, y in flare])
        pygame.draw.polygon(image, bark, flare)
        for dx in (-5, 1, 6):                                           # Furrows running up it
            pygame.draw.line(image, dark, (ground.x + dx * 1.6, ground.y - 1), (ground.x + dx, ground.y - 17), 1)
        foot = pygame.math.Vector2(ground.x, ground.y - 16)
        crown = pygame.math.Vector2(width / 2 + lean * T * 1.3 + rng.uniform(-8, 8), T * (1.0 + TREE_HEADROOM))
        # The trunk: a crooked line of thick segments, narrowing as it rises
        points, steps = [], 6
        for i in range(steps + 1):
            t = i / steps
            p = foot.lerp(crown, t)
            p.x += rng.uniform(-4, 4) * (1 if 0 < i < steps else 0)
            points.append(p)
        for i in range(steps):
            w = round(16 - 8 * i / steps)
            pygame.draw.line(image, dark, points[i] + (2, 0), points[i + 1] + (2, 0), w + 2)
            pygame.draw.line(image, bark, points[i], points[i + 1], w)
            pygame.draw.circle(image, bark, points[i + 1], w // 2)          # (No gaps at the bends)
        # Boughs from the top half, with leaves at their ends (and the crown's)
        ends = [crown]
        for i in range(3 + rng.randrange(2)):
            start = points[rng.randint(steps // 2, steps)]
            angle = rng.uniform(-150, -30)
            length = rng.uniform(0.8, 1.4) * T
            end = start + pygame.math.Vector2(length, 0).rotate(angle)
            pygame.draw.line(image, dark, start, end, 5)
            pygame.draw.line(image, bark, start, end, 3)
            ends.append(end)
        for end in ends:
            for _ in range(6):
                c = end + pygame.math.Vector2(rng.uniform(-20, 20), rng.uniform(-16, 10))
                r = rng.randint(12, 19)
                pygame.draw.circle(image, colors["leaves_dark"], c + (2, 3), r)
            for _ in range(6):
                c = end + pygame.math.Vector2(rng.uniform(-18, 18), rng.uniform(-18, 8))
                r = rng.randint(9, 15)
                pygame.draw.circle(image, colors["leaves"], c, r)
                pygame.draw.circle(image, _lighten(colors["leaves"], 16), c + (-2, -3), max(2, r // 3))
        return image

    def _draw_marble_wall(self, surface, rect, col, row, top=False):
        """A wall tile of marble: part of a slab MARBLE_SLAB tiles square
        (each slab its own faint tint), with soft veins wandering across the
        slab (they run on from tile to tile within it; now and then a
        golden one) and a faint joint along the slab's edges. With `top`
        (open floor above it), a pale cap trimmed in gold."""
        colors = self.palette
        T = TILE_SIZE
        sc, sr = col // MARBLE_SLAB, row // MARBLE_SLAB
        seed = _tile_hash(sc * 5 + 1, sr * 7 + 3)
        surface.fill(_lighten(colors["marble"], seed % 7 - 3), rect)
        slab = pygame.Rect(sc * MARBLE_SLAB * T, sr * MARBLE_SLAB * T, MARBLE_SLAB * T, MARBLE_SLAB * T)
        old_clip = surface.get_clip()
        surface.set_clip(rect.clip(old_clip) if old_clip else rect)
        veins = random.Random(seed)
        for v in range(2 + seed % 2):
            gold = v == 0 and seed % 4 == 0
            color = colors["marble_gold"] if gold else colors["marble_vein"]
            # From one edge of the slab to another, wandering
            x = slab.left + veins.uniform(0.1, 0.9) * slab.width
            drift = veins.uniform(-0.9, 0.9)
            points = []
            for k in range(13):
                y = slab.top + slab.height * k / 12
                x += drift * slab.height / 12 + veins.uniform(-3, 3)
                points.append((x, y))
            pygame.draw.lines(surface, _lighten(color, 18), False, [(px + 1, py) for px, py in points], 1)
            pygame.draw.lines(surface, color, False, points, 1)
            if veins.random() < 0.6:                    # A branch off it
                start = veins.randrange(2, 9)
                bx, by = points[start]
                side = veins.choice((-1, 1))
                branch = [(bx, by)]
                for k in range(5):
                    bx += side * veins.uniform(3, 7)
                    by += veins.uniform(2, 6)
                    branch.append((bx, by))
                pygame.draw.lines(surface, color, False, branch, 1)
        surface.set_clip(old_clip)
        if col % MARBLE_SLAB == 0:
            surface.fill(colors["marble_joint"], (rect.left, rect.top, 1, rect.height))
        if row % MARBLE_SLAB == 0:
            surface.fill(colors["marble_joint"], (rect.left, rect.top, rect.width, 1))
        if top:
            cap = pygame.Rect(rect.left, rect.top, rect.width, WALL_TOP_HEIGHT)
            surface.fill(colors["wall_top"], cap)
            surface.fill(colors["marble_gold"], (cap.left, cap.bottom - 2, cap.width, 2))
            surface.fill(_darken(colors["marble_gold"], 0.8), (cap.left, cap.bottom, cap.width, 1))

    def _draw_props(self, surface, tiles):
        """Crossroads: each lone block in the middle of the room drawn as
        either a stack of wooden crates (one a tile) or, if it's square, one
        great boulder (which it is fixed by where it is: see _is_crates)."""
        for block in self._blocks(tiles):
            if self._is_crates(block, tiles):
                for col in range(block.left // TILE_SIZE, block.right // TILE_SIZE):
                    for row in range(block.top // TILE_SIZE, block.bottom // TILE_SIZE):
                        if (col, row) in tiles:             # (Only where it's solid: not inside an L)
                            self._draw_crate(surface, tile_rect(col, row), col, row)
            else:
                self._draw_boulder(surface, block)

    @staticmethod
    def _is_crates(block, tiles):
        """True if the lone block `block` (its rect; `tiles`: the solid
        tiles it's made of) is crates, not a boulder. Only a square block
        with every tile of it solid (1x1, 2x2...) can be a boulder (half of
        them); any other shape (an L, a ring's corner) is always crates."""
        size = (block.width // TILE_SIZE) * (block.height // TILE_SIZE)
        if block.width != block.height or sum(1 for t in tiles if block.collidepoint(tile_rect(*t).center)) != size:
            return True
        return _tile_hash(block.left // TILE_SIZE, block.top // TILE_SIZE) % 2 == 1

    def _draw_crate(self, surface, rect, col, row):
        """A wooden crate filling a tile: boards running across, a frame
        round its edge, a brace corner to corner, and nails in the frame."""
        colors = self.palette
        mark = _tile_hash(col * 3 + 7, row * 5 + 2)
        wood = _lighten(colors["crate_wood"], mark % 11 - 5)
        dark = colors["crate_dark"]
        box = rect.inflate(-2, -2)
        surface.fill(dark, rect)
        surface.fill(wood, box)
        for y in range(box.top + 8, box.bottom - 4, 8):          # Boards
            surface.fill(_darken(wood, 0.8), (box.left, y, box.width, 1))
        f = 5                                                   # The frame
        for part in ((box.left, box.top, box.width, f), (box.left, box.bottom - f, box.width, f),
                     (box.left, box.top, f, box.height), (box.right - f, box.top, f, box.height)):
            surface.fill(_lighten(wood, 10), part)
        pygame.draw.rect(surface, dark, box, 1)
        pygame.draw.rect(surface, dark, box.inflate(-2 * f, -2 * f), 1)
        corner = (box.left + f, box.top + f) if mark % 2 else (box.right - f - 1, box.top + f)
        other = (box.right - f - 1, box.bottom - f - 1) if mark % 2 else (box.left + f, box.bottom - f - 1)
        pygame.draw.line(surface, _lighten(wood, 10), corner, other, 4)    # The brace
        pygame.draw.line(surface, dark, (corner[0], corner[1] + 2), (other[0], other[1] + 2), 1)
        for x, y in ((box.left + 2, box.top + 2), (box.right - 3, box.top + 2),
                     (box.left + 2, box.bottom - 3), (box.right - 3, box.bottom - 3)):
            surface.fill((60, 58, 54), (x, y, 2, 2))            # Nails

    def _draw_boulder(self, surface, block):
        """One great boulder over a lone block: the floor under it first
        (it doesn't fill the corners), then a lumpy rock, lit from the
        top-left and shaded to the bottom-right, with a few cracks."""
        colors = self.palette
        for col in range(block.left // TILE_SIZE, block.right // TILE_SIZE):
            for row in range(block.top // TILE_SIZE, block.bottom // TILE_SIZE):
                rect = tile_rect(col, row)
                surface.fill(colors["floor_a"] if (row + col) % 2 == 0 else colors["floor_b"], rect)
                if "dead_grass" in colors and (col, row) in self.path_tiles():
                    self._draw_cobble(surface, rect, col, row, wear_most=PATH_WEAR_MOST)
                elif "dead_grass" in colors:
                    self._draw_dead_grass(surface, rect, col, row)
        rocks = random.Random(_tile_hash(block.left, block.top))
        center = pygame.math.Vector2(block.center)
        rx, ry = block.width / 2 - 2, block.height / 2 - 2
        points = []
        for i in range(14):
            a = 2 * math.pi * i / 14
            r = rocks.uniform(0.86, 1.0)
            points.append((center.x + math.cos(a) * rx * r, center.y + math.sin(a) * ry * r))
        shade = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        pygame.draw.ellipse(shade, (0, 0, 0, 90), pygame.Rect(0, 0, block.width + 6, 16).move(
            block.left - 1, block.bottom - 12))
        surface.blit(shade, (0, 0))
        pygame.draw.polygon(surface, colors["boulder_dark"], points)
        inner = [(center.x + (x - center.x) * 0.9 - 2, center.y + (y - center.y) * 0.86 - 3)
                 for x, y in points]
        pygame.draw.polygon(surface, colors["boulder"], inner)
        lit = [(center.x + (x - center.x) * 0.55 - rx * 0.22, center.y + (y - center.y) * 0.5 - ry * 0.28)
               for x, y in points]
        pygame.draw.polygon(surface, colors["boulder_light"], lit)
        for _ in range(2 + rocks.randrange(2)):                 # Cracks
            x, y = (center.x + rocks.uniform(-rx * 0.5, rx * 0.5), center.y + rocks.uniform(-ry * 0.4, ry * 0.4))
            crack = [(x, y)]
            for _ in range(3):
                x += rocks.uniform(-7, 7)
                y += rocks.uniform(3, 8)
                crack.append((x, y))
            pygame.draw.lines(surface, colors["boulder_dark"], False, crack, 2)
        pygame.draw.polygon(surface, _darken(colors["boulder_dark"], 0.8), points, 2)

    def _draw_metal_floor(self, surface, rect, col, row, raised=False):
        """A floor tile of metal: one steel plate a tile, set in dark seams,
        each its own shade, bevelled (lit along its top and left edges,
        shaded along its bottom and right), a rivet in each corner. Some are
        tread plates (rows of small raised diamonds), now and then one's a
        vent grate, or has a faint green stain."""
        colors = self.palette
        lift = RAISED_LIGHTEN if raised else 0
        mark = _tile_hash(col * 5 + 3, row * 9 + 7)
        surface.fill(_lighten(colors["metal_seam"], lift), rect)
        plate = rect.inflate(-2, -2)
        checker = 2 if (row + col) % 2 == 0 else -2
        base = _lighten(colors["metal_tile"], (mark % 7) - 3 + checker + lift)
        if mark % 23 == 0:                                  # A vent grate
            surface.fill(_lighten(colors["metal_grate"], lift), plate)
            for y in range(plate.top + 4, plate.bottom - 3, 5):
                surface.fill(_lighten(base, -6), (plate.left + 4, y, plate.width - 8, 2))
                surface.fill(_lighten(base, 12), (plate.left + 4, y, plate.width - 8, 1))
            pygame.draw.rect(surface, _darken(base, 0.8), plate, 2)
        else:
            surface.fill(base, plate)
            if mark % 3 == 0:                               # A tread plate
                tread = _lighten(colors["metal_tread"], (mark % 7) - 3 + lift)
                for i, y in enumerate(range(plate.top + 5, plate.bottom - 4, 6)):
                    for x in range(plate.left + 5 + (i % 2) * 3, plate.right - 4, 6):
                        if i % 2:
                            surface.fill(tread, (x, y, 3, 1))
                        else:
                            surface.fill(tread, (x + 1, y - 1, 1, 3))
            if mark % 29 == 4:                              # A faint stain
                stain = pygame.Surface(plate.size, pygame.SRCALPHA)
                rng = random.Random(mark)
                for _ in range(3):
                    pygame.draw.circle(stain, (*colors["metal_stain"], 40),
                                       (rng.randint(8, plate.width - 8), rng.randint(8, plate.height - 8)),
                                       rng.randint(4, 9))
                surface.blit(stain, plate)
        light, dark = _lighten(base, 18), _darken(base, 0.72)
        surface.fill(light, (plate.left, plate.top, plate.width, 1))
        surface.fill(light, (plate.left, plate.top, 1, plate.height))
        surface.fill(dark, (plate.left, plate.bottom - 1, plate.width, 1))
        surface.fill(dark, (plate.right - 1, plate.top, 1, plate.height))
        for x, y in ((plate.left + 3, plate.top + 3), (plate.right - 4, plate.top + 3),
                     (plate.left + 3, plate.bottom - 4), (plate.right - 4, plate.bottom - 4)):
            surface.fill(_lighten(base, 26), (x, y, 1, 1))  # Rivets: lit...
            surface.fill(dark, (x + 1, y + 1, 1, 1))        # ...and shadowed
        if mark % 23 != 0:                                  # (Not on a grate)
            self._draw_etching(surface, rect, mark)

    def _draw_steel_wall(self, surface, rect, col, row, top=False):
        """A wall tile of steel: two panels a tile, one over the other (their
        upright seams staggered from row to row, so the walls read as a run
        of plating), each lit along its top and shaded along its bottom, a
        row of rivets along each seam. With `top` (open floor above it), a
        capping strip along its top edge."""
        colors = self.palette
        surface.fill(colors["steel_seam"], rect)
        half = rect.height // 2
        for i in range(2):
            band = pygame.Rect(rect.left, rect.top + i * half, rect.width, half)
            shift = (TILE_SIZE // 2) if (row * 2 + i) % 2 else 0
            first = (band.left - shift) // TILE_SIZE
            for n in (first, first + 1):
                panel = pygame.Rect(n * TILE_SIZE + shift + 1, band.top + 1, TILE_SIZE - 2, half - 2)
                part = panel.clip(band)
                if part.width <= 0 or part.height <= 0:
                    continue
                mark = _tile_hash(n * 3 + i, row * 7 + 1)
                shade = _lighten(colors["steel"], (mark % 9) - 4)
                surface.fill(shade, part)
                surface.fill(_lighten(shade, 22), (part.left, part.top, part.width, 1))
                surface.fill(_darken(shade, 0.7), (part.left, part.bottom - 1, part.width, 1))
                if mark % 13 == 0:                      # A scuff
                    surface.fill(_darken(shade, 0.85), (part.left + 6, part.centery, min(10, part.width - 8), 1))
            for x in range(band.left + 4, band.right - 2, 9):   # Rivets along the seam
                surface.fill(colors["rivet"], (x, band.top + 3, 2, 2))
                surface.fill(colors["steel_dark"], (x + 1, band.top + 4, 1, 1))
        self._draw_etching(surface, rect, _tile_hash(col * 17 + 6, row * 5 + 2), wall=True)
        if top:
            cap = pygame.Rect(rect.left, rect.top, rect.width, WALL_TOP_HEIGHT)
            surface.fill(colors["steel_cap"], cap)
            surface.fill(colors["steel_light"], (cap.left, cap.top, cap.width, 2))
            surface.fill(colors["steel_seam"], (cap.left, cap.bottom, cap.width, 1))
            for x in range(rect.left + 5, rect.right, 10):
                surface.fill(colors["rivet"], (x, cap.top + 4, 2, 2))

    def _draw_etching(self, surface, rect, mark, wall=False):
        """Now and then (by `mark`), a faint glowing green line etched into
        a floor or wall tile: a trace running in from one edge, turning
        once at 45 degrees, ending at a small node. Drawn soft (a wide, dim
        glow under a thin, brighter line)."""
        colors = self.palette
        if "etch" not in colors or mark % (11 if wall else 15) != 1:
            return
        rng = random.Random(mark * 31 + 9)
        w, h = rect.size
        layer = pygame.Surface((w, h), pygame.SRCALPHA)
        if wall:                                    # Along a panel, with a short branch off it
            y = rng.choice((h // 4 + 2, 3 * h // 4 - 2))
            x0, x1 = 0, rng.randint(w // 2, w)
            turn = rng.randint(x0 + 6, max(x0 + 7, x1 - 8))
            points = [(x0, y), (turn, y), (min(w - 3, turn + 6), y + rng.choice((-6, 6)))]
            if x1 > turn + 10:
                points = [(x0, y), (x1, y)]
                branch = [(turn, y), (turn + 5, y + rng.choice((-5, 5)))]
            else:
                branch = None
        else:                                       # In from an edge, then off at an angle
            side = rng.randrange(4)
            along = rng.randint(8, (w if side % 2 == 0 else h) - 8)
            start = [(along, 0), (w, along), (along, h), (0, along)][side]
            inward = [(0, 1), (-1, 0), (0, -1), (1, 0)][side]
            run = rng.randint(10, 20)
            mid = (start[0] + inward[0] * run, start[1] + inward[1] * run)
            bend = rng.choice((-1, 1))
            diag = (inward[0] + (bend if inward[0] == 0 else 0), inward[1] + (bend if inward[1] == 0 else 0))
            run2 = rng.randint(6, 12)
            end = (min(w - 4, max(4, mid[0] + diag[0] * run2)), min(h - 4, max(4, mid[1] + diag[1] * run2)))
            points = [start, mid, end]
            branch = None
        glow = colors["etch"]
        pygame.draw.lines(layer, (*glow, 18), False, points, 5)
        pygame.draw.lines(layer, (*glow, 34), False, points, 3)
        pygame.draw.lines(layer, (*glow, 95), False, points, 1)
        if branch:
            pygame.draw.lines(layer, (*glow, 26), False, branch, 3)
            pygame.draw.lines(layer, (*glow, 85), False, branch, 1)
        node = points[-1] if not branch else branch[-1]
        pygame.draw.circle(layer, (*glow, 28), node, 4)
        pygame.draw.circle(layer, (*glow, 130), node, 1)
        surface.blit(layer, rect)

    def _draw_vat(self, surface, col, row):
        """A lone single-tile block in the Lab drawn as a vat: the floor round
        it, a soft green glow spilling onto it, a steel base, a glass tank of
        glowing green liquid (now and then something dark suspended in it)
        with a highlight down the glass, and a steel cap with pipes. The
        bubbles rising in it are drawn as the room is (_draw_vat_bubbles)."""
        colors = self.palette
        rect = tile_rect(col, row)
        surface.fill(colors["floor_a"] if (row + col) % 2 == 0 else colors["floor_b"], rect)
        self._draw_metal_floor(surface, rect, col, row)
        mark = _tile_hash(col * 13 + 4, row * 7 + 3)
        liquid, deep = colors["vat_liquid"], colors["vat_liquid_dark"]
        metal, metal_dark = colors["vat_metal"], colors["vat_metal_dark"]
        # Its glow on the floor round it
        halo = pygame.Surface((72, 72), pygame.SRCALPHA)
        for r in range(34, 4, -3):
            pygame.draw.circle(halo, (*liquid, round(4 + 4 * (34 - r) / 3)), (36, 40), r)
        surface.blit(halo, (rect.centerx - 36, rect.centery - 36))
        # The base
        base = pygame.Rect(0, 0, 34, 10)
        base.midbottom = (rect.centerx, rect.bottom - 1)
        pygame.draw.ellipse(surface, metal_dark, base.move(0, 1))
        pygame.draw.ellipse(surface, metal, base)
        # The tank: glass, the liquid filling most of it
        tank = pygame.Rect(0, 0, 26, rect.height - 12)
        tank.midbottom = (rect.centerx, base.centery)
        pygame.draw.rect(surface, _darken(deep, 0.5), tank, border_radius=6)
        fill = tank.inflate(-4, -4)
        level = fill.top + 5 + mark % 4
        body = pygame.Rect(fill.left, level, fill.width, fill.bottom - level)
        for i in range(body.width):                     # Brighter in the middle, darker at the sides
            k = 1 - abs(i - body.width / 2) / (body.width / 2)
            color = tuple(round(d + (l - d) * (0.35 + 0.65 * k)) for d, l in zip(deep, liquid))
            surface.fill(color, (body.left + i, body.top, 1, body.height))
        surface.fill(tuple(min(255, c + 60) for c in liquid), (body.left + 1, body.top, body.width - 2, 1))
        if mark % 3 == 0:                               # Something suspended in it
            shape = pygame.Rect(0, 0, 10, 14)
            shape.center = (body.centerx, body.centery + 2)
            pygame.draw.ellipse(surface, _darken(deep, 0.55), shape)
            pygame.draw.circle(surface, _darken(deep, 0.55), (shape.centerx, shape.top - 2), 4)
        glass = colors["vat_glass"]
        pygame.draw.rect(surface, glass, tank, 1, border_radius=6)
        surface.fill(glass, (tank.left + 4, tank.top + 6, 2, tank.height - 14))   # A highlight
        surface.fill(_darken(glass, 0.8), (tank.right - 6, tank.top + 8, 1, tank.height - 18))
        # The cap, and pipes off it
        cap = pygame.Rect(0, 0, 30, 7)
        cap.midtop = (rect.centerx, tank.top - 2)
        pygame.draw.rect(surface, metal_dark, cap.move(0, 1), border_radius=2)
        pygame.draw.rect(surface, metal, cap, border_radius=2)
        surface.fill(_lighten(metal, 30), (cap.left + 2, cap.top, cap.width - 4, 1))
        pipe_x = cap.left + 5 if mark % 2 else cap.right - 7
        surface.fill(metal_dark, (pipe_x, rect.top, 3, cap.top - rect.top))
        surface.fill(metal, (pipe_x, rect.top, 2, cap.top - rect.top))
        band = pygame.Rect(tank.left - 1, base.top - 3, tank.width + 2, 4)
        pygame.draw.rect(surface, metal, band, border_radius=1)
        surface.fill(metal_dark, (band.left, band.bottom - 1, band.width, 1))

    def _draw_great_vat(self, surface):
        """The Plague Doctor's great vat (great_vat), filling its footprint:
        a soft green glow on the floor round it, a heavy steel plinth, a tall
        glass tank of glowing green liquid (something huge and dark curled up
        in it), steel bands up it, a cap, and thick pipes running from it into
        the wall behind. Its bubbles rise as the room is drawn
        (_draw_great_vat_bubbles)."""
        colors = self.palette
        vat = self.great_vat
        liquid = colors.get("vat_liquid", (70, 235, 110))
        deep = colors.get("vat_liquid_dark", (24, 120, 52))
        metal = colors.get("vat_metal", (66, 72, 80))
        metal_dark = colors.get("vat_metal_dark", (30, 33, 37))
        glass = colors.get("vat_glass", (170, 230, 190))
        # The floor under it (metal plates), and its glow spilling round it
        for col in range(vat.left // TILE_SIZE, vat.right // TILE_SIZE):
            for row in range(vat.top // TILE_SIZE, vat.bottom // TILE_SIZE):
                rect = tile_rect(col, row)
                surface.fill(colors["floor_a"], rect)
                if "metal_tile" in colors:
                    self._draw_metal_floor(surface, rect, col, row)
        halo = pygame.Surface(vat.inflate(200, 200).size, pygame.SRCALPHA)
        center = (halo.get_width() // 2, halo.get_height() // 2 + 20)
        for k in range(16, 0, -1):
            radius = (halo.get_width() // 2) * k / 16
            pygame.draw.ellipse(halo, (*liquid, round(3 + 2.2 * (16 - k))),
                                pygame.Rect(0, 0, radius * 2, radius * 2.2).move(
                                    center[0] - radius, center[1] - radius * 1.1))
        surface.blit(halo, halo.get_rect(center=(vat.centerx, vat.centery + 20)))
        # The plinth
        plinth = pygame.Rect(0, 0, vat.width - 8, 34)
        plinth.midbottom = (vat.centerx, vat.bottom - 4)
        pygame.draw.ellipse(surface, metal_dark, plinth.move(0, 4))
        pygame.draw.ellipse(surface, metal, plinth)
        pygame.draw.ellipse(surface, _lighten(metal, 24), plinth, 2)
        # The tank: glass, the liquid filling most of it
        tank = pygame.Rect(0, 0, vat.width - 28, vat.height - 54)
        tank.midbottom = (vat.centerx, plinth.centery + 2)
        pygame.draw.rect(surface, _darken(deep, 0.45), tank, border_radius=18)
        fill = tank.inflate(-8, -8)
        level = fill.top + 22
        body = pygame.Rect(fill.left, level, fill.width, fill.bottom - level)
        for i in range(body.width):                     # Brighter in the middle
            k = 1 - abs(i - body.width / 2) / (body.width / 2)
            color = tuple(round(d + (l - d) * (0.3 + 0.7 * k)) for d, l in zip(deep, liquid))
            surface.fill(color, (body.left + i, body.top, 1, body.height))
        surface.fill(tuple(min(255, c + 70) for c in liquid), (body.left + 2, body.top, body.width - 4, 2))
        # Something huge curled up inside
        shadow = _darken(deep, 0.5)
        torso = pygame.Rect(0, 0, 54, 74)
        torso.center = (body.centerx + 4, body.centery + 6)
        pygame.draw.ellipse(surface, shadow, torso)
        pygame.draw.circle(surface, shadow, (torso.centerx - 8, torso.top + 2), 17)
        pygame.draw.line(surface, shadow, (torso.left + 8, torso.centery), (torso.left - 14, torso.bottom - 6), 10)
        pygame.draw.line(surface, shadow, (torso.right - 6, torso.centery - 6), (torso.right + 12, torso.bottom), 9)
        pygame.draw.line(surface, shadow, (torso.centerx - 6, torso.bottom - 6), (torso.centerx - 20, body.bottom - 4), 11)
        pygame.draw.circle(surface, (150, 255, 170), (torso.centerx - 13, torso.top), 2)   # An eye, glinting
        # Steel bands up it, the glass's highlights, the cap
        for y in (tank.top + tank.height // 3, tank.top + 2 * tank.height // 3):
            band = pygame.Rect(tank.left - 3, y - 4, tank.width + 6, 8)
            pygame.draw.rect(surface, metal_dark, band.move(0, 2), border_radius=2)
            pygame.draw.rect(surface, metal, band, border_radius=2)
            surface.fill(_lighten(metal, 30), (band.left + 2, band.top, band.width - 4, 1))
            for x in range(band.left + 6, band.right - 4, 12):
                surface.fill(colors.get("rivet", (104, 110, 116)), (x, band.top + 3, 2, 2))
        pygame.draw.rect(surface, glass, tank, 2, border_radius=18)
        surface.fill(glass, (tank.left + 10, tank.top + 18, 4, tank.height - 40))
        surface.fill(_darken(glass, 0.8), (tank.left + 18, tank.top + 24, 2, tank.height - 70))
        surface.fill(_darken(glass, 0.75), (tank.right - 14, tank.top + 30, 2, tank.height - 70))
        cap = pygame.Rect(0, 0, tank.width + 14, 20)
        cap.midtop = (vat.centerx, vat.top + 4)
        pygame.draw.rect(surface, metal_dark, cap.move(0, 3), border_radius=5)
        pygame.draw.rect(surface, metal, cap, border_radius=5)
        surface.fill(_lighten(metal, 34), (cap.left + 4, cap.top + 1, cap.width - 8, 2))
        # Pipes from it into the wall behind
        back = 1 if getattr(self, "vat_side", "east") == "east" else -1
        wall_x = vat.right + 6 if back > 0 else vat.left - 6
        for y, thick in ((cap.centery, 10), (tank.top + tank.height // 2, 8), (plinth.top + 4, 12)):
            start = cap.right - 6 if back > 0 else cap.left + 6
            if y != cap.centery:
                start = tank.right if back > 0 else tank.left
            pipe = pygame.Rect(min(start, wall_x), y - thick // 2, abs(wall_x - start), thick)
            pygame.draw.rect(surface, metal_dark, pipe.move(0, 2))
            pygame.draw.rect(surface, metal, pipe)
            surface.fill(_lighten(metal, 28), (pipe.left, pipe.top, pipe.width, 1))
        glow = pygame.Surface(tank.size, pygame.SRCALPHA)
        pygame.draw.rect(glow, (*liquid, 40), glow.get_rect(), 6, border_radius=18)
        surface.blit(glow, tank)

    def _draw_great_vat_bubbles(self, surface):
        """Bubbles rising through the great vat's liquid (drawn every frame
        over the room's image)."""
        vat = self.great_vat.move(self.rect.topleft)
        now = pygame.time.get_ticks() / 1000
        light = tuple(min(255, c + 90) for c in self.palette.get("vat_liquid", (70, 235, 110)))
        top, bottom = vat.top + 50, vat.bottom - 48
        for k in range(12):
            speed = 22 + (k * 7) % 15
            t = (now * speed / (bottom - top) + k / 12) % 1.0
            y = bottom - t * (bottom - top)
            x = vat.centerx + ((k * 37) % (vat.width - 60)) - (vat.width - 60) // 2 \
                + round(4 * math.sin(now * 2 + k))
            size = 2 + k % 3
            surface.fill(light, (x, round(y), size, size))

    def _draw_vat_bubbles(self, surface):
        """Bubbles rising through each vat's liquid (drawn every frame over
        the room's image)."""
        vats = getattr(self, "_vats", None)
        if not vats:
            return
        colors = self.palette
        now = pygame.time.get_ticks() / 1000
        light = tuple(min(255, c + 90) for c in colors["vat_liquid"])
        for col, row in vats:
            rect = tile_rect(col, row).move(self.rect.topleft)
            mark = _tile_hash(col * 13 + 4, row * 7 + 3)
            top = rect.top + 15 + mark % 4                  # (The liquid's surface, as drawn)
            bottom = rect.bottom - 10
            for k in range(3):
                speed = 9 + (mark + k * 7) % 6
                t = (now * speed / (bottom - top) + k / 3 + (mark % 10) / 10) % 1.0
                y = bottom - t * (bottom - top)
                x = rect.centerx + round(5 * math.sin(now * 2.3 + k * 2.1 + mark)) + (k - 1) * 3
                surface.fill(light, (x, round(y), 2, 2))

    def _draw_brick_wall(self, surface, rect, col, row, top=False):
        """A wall tile of stone bricks, laid in courses BRICK_HEIGHT high,
        every other course shifted half a brick (lined up across the whole
        room, so a wall's bricks run on from tile to tile). Each brick is its
        own shade, lit along its top edge and shaded along its bottom, with
        mortar between; now and then one is chipped. With `top` (open
        floor above it), a row of lighter coping stones along its top."""
        colors = self.palette
        surface.fill(colors["brick_mortar"], rect)
        rows = range(rect.top // BRICK_HEIGHT, -(-rect.bottom // BRICK_HEIGHT))
        for course in rows:
            shift = (BRICK_LENGTH // 2) if course % 2 else 0
            y = course * BRICK_HEIGHT
            first = (rect.left - shift) // BRICK_LENGTH
            last = (rect.right - shift - 1) // BRICK_LENGTH
            for n in range(first, last + 1):
                brick = pygame.Rect(n * BRICK_LENGTH + shift + 1, y + 1, BRICK_LENGTH - 2, BRICK_HEIGHT - 2)
                part = brick.clip(rect)
                if not part.width or not part.height:
                    continue
                mark = _tile_hash(n * 7 + course, course * 13 + 5)
                base = colors["brick_a"] if mark % 3 else colors["brick_b"]
                shade = _lighten(base, (mark // 3) % 13 - 6)
                surface.fill(shade, part)
                lit = pygame.Rect(brick.left, brick.top, brick.width, 1).clip(rect)
                if lit.width and lit.height:
                    surface.fill(_lighten(shade, 16), lit)
                dim = pygame.Rect(brick.left, brick.bottom - 1, brick.width, 1).clip(rect)
                if dim.width and dim.height:
                    surface.fill(_darken(shade, 0.82), dim)
                if mark % 17 == 0:                      # A chip out of its corner
                    chip = pygame.Rect(brick.right - 4, brick.top, 3, 3).clip(rect)
                    if chip.width and chip.height:
                        surface.fill(colors["brick_mortar"], chip)
        if top:
            cap = pygame.Rect(rect.left, rect.top, rect.width, WALL_TOP_HEIGHT)
            surface.fill(colors["brick_cap"], cap)
            for x in range(rect.left - rect.left % BRICK_LENGTH, rect.right, BRICK_LENGTH):
                if x > rect.left:
                    surface.fill(colors["brick_mortar"], (x, cap.top, 1, cap.height))
            surface.fill(_lighten(colors["brick_cap"], 14), (cap.left, cap.top, cap.width, 1))
            surface.fill(colors["brick_mortar"], (cap.left, cap.bottom, cap.width, 1))

    def _draw_wood_wall(self, surface, rect, col, row, top=False):
        """A wall tile paneled in wood: WALL_BOARDS boards running up and
        down (the other way from the floor's), each its own shade, with
        dark gaps between them, a faint grain line down each, and their
        ends (every WALL_BOARD_TILES tiles, staggered from board to board).
        With `top` (open floor above it), a lighter cap rail along its top
        edge, shadowed underneath."""
        colors = self.palette
        width = rect.width // WALL_BOARDS
        for i in range(WALL_BOARDS):
            board = col * WALL_BOARDS + i               # Counted across the whole room
            mark = _tile_hash(board, 11)
            base = colors["wall_plank_a"] if board % 2 == 0 else colors["wall_plank_b"]
            # (A board's length: its shade changes where one board ends and the next begins)
            length = (row + mark % WALL_BOARD_TILES) // WALL_BOARD_TILES
            shade = _lighten(base, (_tile_hash(board, length) % 9) - 4)
            x = rect.left + i * width
            plank = pygame.Rect(x, rect.top, width if i < WALL_BOARDS - 1 else rect.right - x,
                                rect.height)
            surface.fill(shade, plank)
            grain = plank.left + 3 + mark % max(1, plank.width - 6)
            surface.fill(_darken(shade, 0.88), (grain, plank.top, 1, plank.height))
            surface.fill(colors["wall_plank_seam"], (plank.right - 1, plank.top, 1, plank.height))
            if (row + mark % WALL_BOARD_TILES) % WALL_BOARD_TILES == 0:
                surface.fill(colors["wall_plank_seam"], (plank.left, plank.top, plank.width - 1, 2))
        if top:
            rail = pygame.Rect(rect.left, rect.top, rect.width, WALL_TOP_HEIGHT)
            surface.fill(colors["wall_rail"], rail)
            surface.fill(_lighten(colors["wall_rail"], 14), (rail.left, rail.top, rail.width, 2))
            surface.fill(colors["wall_plank_seam"], (rail.left, rail.bottom, rail.width, 2))

    @staticmethod
    def _blocks(tiles):
        """`tiles` grouped into blocks (tiles touching side by side): a rect
        covering each."""
        left_over, blocks = set(tiles), []
        while left_over:
            block, frontier = set(), [left_over.pop()]
            while frontier:
                c, r = frontier.pop()
                block.add((c, r))
                for nxt in ((c + 1, r), (c - 1, r), (c, r + 1), (c, r - 1)):
                    if nxt in left_over:
                        left_over.discard(nxt)
                        frontier.append(nxt)
            blocks.append(tiles_rect(block))
        return sorted(blocks, key=lambda rect: (rect.top, rect.left))

    def _draw_columns(self, surface, tiles):
        """What's on the floor under each column: the floor itself over its
        footprint (the central block it stands on, solid), with a soft
        shadow where it meets the floor. The columns themselves rise from
        there over everything (column_overhead)."""
        colors = self.palette
        for col, row in tiles:
            rect = tile_rect(col, row)
            surface.fill(colors["floor_a"] if (row + col) % 2 == 0 else colors["floor_b"], rect)
            if "plank_a" in colors:
                self._draw_wood(surface, rect, col, row)
        for rect in self._blocks(tiles):
            shadow = pygame.Surface((rect.width + 16, 26), pygame.SRCALPHA)
            pygame.draw.ellipse(shadow, (0, 0, 0, 110), shadow.get_rect())
            surface.blit(shadow, shadow.get_rect(center=(rect.centerx + 4, rect.bottom - 6)))

    def column_overhead(self):
        """Each column as it rises: from its footprint (a central block,
        COLUMN_SIZE tiles square: its hitbox) up another COLUMN_RISE tiles,
        a broad plinth at the floor, a fluted shaft lit from the left, and a
        capital with a lighter top. Returns [(image, topleft)] for
        `overhead`: drawn over everything, so it hides whatever passes
        behind it."""
        colors = self.palette
        stone = colors["wall"]
        light, dark = _lighten(stone, 34), _darken(stone, 0.62)
        rise = COLUMN_RISE * TILE_SIZE
        parts = []
        for foot in self._blocks(self.central_blocks()):
            image = pygame.Surface((foot.width, foot.height + rise), pygame.SRCALPHA)
            full = image.get_rect()
            base = pygame.Rect(0, full.bottom - 14, full.width, 14)
            capital = pygame.Rect(0, 0, full.width, 26)
            shaft = pygame.Rect(10, capital.bottom, full.width - 20, base.top - capital.bottom)
            image.fill(stone, shaft)
            for x in range(shaft.left + 6, shaft.right - 2, 8):     # Fluting
                image.fill(dark, (x, shaft.top, 2, shaft.height))
            image.fill(light, (shaft.left + 3, shaft.top, 3, shaft.height))
            image.fill(dark, (shaft.right - 4, shaft.top, 4, shaft.height))
            image.fill(_darken(stone, 0.85), base)
            image.fill(light, (base.left, base.top, base.width, 3))
            image.fill(dark, (base.left, base.bottom - 2, base.width, 2))
            image.fill(stone, capital)
            image.fill(colors["wall_top"], (capital.left, capital.top, capital.width, 14))
            image.fill(light, (capital.left, capital.top, capital.width, 3))
            image.fill(dark, (capital.left, capital.bottom - 3, capital.width, 3))
            image.fill(dark, (capital.left + 6, capital.bottom, capital.width - 12, 3))
            parts.append((image, (foot.left, foot.top - rise)))
        return parts

    def draw_overhead(self, surface):
        """The parts of the room drawn over everything in it (`overhead`)."""
        for image, spot in self.overhead:
            surface.blit(image, spot)

    def _draw_bookcase(self, surface, col, row, cases):
        """One tile of a bookcase (a central block; `cases` is every tile of
        them). The row facing the viewer (nothing of it below) shows its
        shelves of books; tiles behind are its wooden top. Exposed sides get
        the frame, and the top edge a lighter rim where the floor's beyond."""
        colors = self.palette
        rect = tile_rect(col, row)
        left = (col - 1, row) not in cases
        right = (col + 1, row) not in cases
        top = (col, row - 1) not in cases
        front = (col, row + 1) not in cases
        frame = colors["bookcase_frame"]
        if not front:
            # The top of the case: boards running left-right (each its own
            # shade, a grain line along it, dark seams, staggered board
            # ends), framed at its edges
            top_color = colors["bookcase_top"]
            height = rect.height // WOOD_PLANKS
            for i in range(WOOD_PLANKS):
                board = row * WOOD_PLANKS + i
                mark = _tile_hash(board, 23)
                length = (col + mark % WOOD_BOARD_TILES) // WOOD_BOARD_TILES
                shade = _lighten(top_color, (_tile_hash(board, length) % 11) - 5)
                plank = pygame.Rect(rect.left, rect.top + i * height, rect.width, height)
                surface.fill(shade, plank)
                surface.fill(_darken(shade, 0.88), (plank.left, plank.top + 2 + mark % max(1, height - 4),
                                                    plank.width, 1))
                surface.fill(_darken(top_color, 0.7), (plank.left, plank.bottom - 1, plank.width, 1))
                if (col + mark % WOOD_BOARD_TILES) % WOOD_BOARD_TILES == 0:
                    surface.fill(_darken(top_color, 0.7), (plank.left, plank.top, 2, height - 1))
        else:
            surface.fill(frame, rect)
            inner = pygame.Rect(rect.left + (BOOKCASE_SIDE if left else 0), rect.top + 4,
                                rect.width - (BOOKCASE_SIDE if left else 0)
                                - (BOOKCASE_SIDE if right else 0), rect.height - 6)
            surface.fill(colors["bookcase_back"], inner)
            shelf_h = inner.height // BOOKCASE_SHELVES
            books = colors["books"]
            for s in range(BOOKCASE_SHELVES):
                bottom = inner.top + (s + 1) * shelf_h
                surface.fill(colors["bookcase_shelf"], (inner.left, bottom - 2, inner.width, 2))
                x, n = inner.left + 1, 0
                while x < inner.right - 1:
                    mark = _tile_hash(col * 31 + s, row * 17 + n)
                    width = min(3 + mark % 4, inner.right - 1 - x)
                    tall = shelf_h - 3 - (mark // 5) % 4
                    if mark % 11 == 0:              # Now and then a gap on the shelf
                        x += width + 1
                        n += 1
                        continue
                    spine = books[mark % len(books)]
                    surface.fill(spine, (x, bottom - 2 - tall, width, tall))
                    surface.fill(_lighten(spine, 26), (x, bottom - 2 - tall, 1, tall))
                    if tall > 8:                    # A band across the spine
                        surface.fill(_darken(spine, 0.7), (x, bottom - 2 - tall + 3, width, 1))
                    x += width
                    n += 1
            if not left:                            # A divider between bays of the case
                surface.fill(frame, (rect.left, inner.top, 2, inner.height))
            surface.fill(_darken(frame, 0.75), (rect.left, rect.bottom - 2, rect.width, 2))
        if left:
            surface.fill(frame, (rect.left, rect.top, BOOKCASE_SIDE, rect.height))
        if right:
            surface.fill(frame, (rect.right - BOOKCASE_SIDE, rect.top, BOOKCASE_SIDE, rect.height))
        if top:
            surface.fill(_lighten(colors["bookcase_top"], 28),
                         (rect.left, rect.top, rect.width, WALL_TOP_HEIGHT))

    def _draw_stairs(self, surface, rect):
        """Steps across a stairs tile: each a tread with a dark riser under
        it, getting darker further down (away from the platform's top)."""
        colors = self.palette
        step = rect.height // STAIR_STEPS
        for i in range(STAIR_STEPS):
            tread = pygame.Rect(rect.left, rect.top + i * step, rect.width, step)
            shade = _lighten(colors["floor_a"], RAISED_LIGHTEN - i * 6)
            surface.fill(shade, tread)
            surface.fill(colors["wall_shadow"], (tread.left, tread.bottom - 3,
                                                 tread.width, 3))

    def _draw_counters(self, surface):
        """Shop counters: a wooden top with planks, a darker front edge
        where the floor in front of it shows, and a shadow on that floor."""
        for row in range(self.rows):
            for col in range(self.cols):
                if self.tile(col, row) != COUNTER:
                    continue
                rect = tile_rect(col, row)
                surface.fill(COUNTER_TOP, rect)
                for y in range(rect.top + 9, rect.bottom, 10):
                    surface.fill(COUNTER_PLANK, (rect.left, y, rect.width, 2))
                if self.tile(col, row + 1) != COUNTER:     # The front, toward the viewer
                    surface.fill(COUNTER_FRONT, (rect.left, rect.bottom - 12, rect.width, 12))
                    surface.fill(COUNTER_EDGE, (rect.left, rect.bottom - 12, rect.width, 2))
                    if not self.is_solid(col, row + 1):
                        below = tile_rect(col, row + 1)
                        surface.fill(self.palette["wall_shadow"],
                                     (below.x, below.y, TILE_SIZE, SHADOW_HEIGHT))
                for dx, edge in ((-1, rect.left), (1, rect.right - 2)):
                    if self.tile(col + dx, row) != COUNTER:
                        surface.fill(COUNTER_EDGE, (edge, rect.top, 2, rect.height))
                if self.tile(col, row - 1) != COUNTER:
                    surface.fill(COUNTER_EDGE, (rect.left, rect.top, rect.width, 2))

    def _draw_ledges(self, surface):
        """A platform's edges: a stone face (the wall color, darker, with
        brick courses), with a light lip wherever the platform's top meets
        it, and a shadow on the floor in front."""
        colors = self.palette
        face = _darken(colors["wall"], LEDGE_FACE_DARKEN)
        for row in range(self.rows):
            for col in range(self.cols):
                if self.tile(col, row) != LEDGE:
                    continue
                rect = tile_rect(col, row)
                surface.fill(face, rect)
                # Brick courses, each offset by half a brick
                for i, y in enumerate(range(rect.top, rect.bottom, 10)):
                    surface.fill(colors["wall_shadow"], (rect.left, y + 8, rect.width, 2))
                    shift = 10 if (row * 4 + i) % 2 else 0
                    for x in range(rect.left + shift, rect.right, 20):
                        surface.fill(colors["wall_shadow"], (x, y, 2, 10))
                # A light lip where the platform's top is next to it
                if self.tile(col, row - 1) in (RAISED, STAIRS):
                    surface.fill(colors["wall_top"], (rect.left, rect.top, rect.width, 4))
                if self.tile(col - 1, row) == RAISED:
                    surface.fill(colors["wall_top"], (rect.left, rect.top, 4, rect.height))
                if self.tile(col + 1, row) == RAISED:
                    surface.fill(colors["wall_top"], (rect.right - 4, rect.top, 4, rect.height))
                # Shadow cast onto the floor in front
                if self.tile(col, row + 1) not in SOLID + (RAISED, STAIRS):
                    below = tile_rect(col, row + 1)
                    surface.fill(colors["wall_shadow"],
                                 (below.x, below.y, TILE_SIZE, SHADOW_HEIGHT))


    def _bridge_runs_east_west(self):
        return bool(self.doors & {"east", "west"})

    def _bridge_rect(self):
        """Pixel rect covering the whole walkable bridge (doorways included)."""
        floor = [tile_rect(c, r) for r in range(self.rows) for c in range(self.cols)
                 if not self.is_solid(c, r)]
        return floor[0].unionall(floor[1:])

    def _render_bridge(self):
        """The stone bridge (and, east-west, its columns) on a transparent
        layer, already turned into a rim-lit silhouette."""
        layer = pygame.Surface(self.size, pygame.SRCALPHA)
        deck = self._bridge_rect()
        east_west = self._bridge_runs_east_west()
        colors = self.palette

        columns = []
        if east_west:
            # Columns rise from far below to hold up the deck.
            for x in range(deck.left + COLUMN_SPACING // 2, deck.right, COLUMN_SPACING):
                column = pygame.Rect(0, 0, COLUMN_WIDTH, self.size[1] - deck.bottom)
                column.midtop = (x, deck.bottom)
                draw_bricks(layer, column, colors, along_x=False)
                capital = pygame.Rect(0, 0, COLUMN_WIDTH + 2 * CAPITAL_OVERHANG,
                                      CAPITAL_HEIGHT)
                capital.midtop = (x, deck.bottom)
                layer.fill(colors["parapet"], capital)
                layer.fill(colors["mortar"], (capital.left, capital.bottom - MORTAR,
                                              capital.width, MORTAR))
                columns.append(column)

        # The deck: bricks running along the bridge, parapets on both edges
        draw_bricks(layer, deck, colors, along_x=east_west)
        t = PARAPET_THICKNESS
        if east_west:
            edges = [(deck.left, deck.top, deck.width, t),
                     (deck.left, deck.bottom - t, deck.width, t)]
        else:
            edges = [(deck.left, deck.top, t, deck.height),
                     (deck.right - t, deck.top, t, deck.height)]
        for edge in edges:
            edge = pygame.Rect(edge)
            layer.fill(colors["parapet"], edge)
            layer.fill(colors["mortar"], edge.inflate(-MORTAR * 2, -MORTAR * 2))
            layer.fill(colors["parapet"], edge.inflate(-MORTAR * 4, -MORTAR * 4))

        apply_silhouette(layer)

        # Columns sink into darkness toward the bottom of the screen.
        for column in columns:
            fade = vertical_fade(column.width + 2 * CAPITAL_OVERHANG, column.height)
            layer.blit(fade, (column.left - CAPITAL_OVERHANG, column.top),
                       special_flags=pygame.BLEND_RGB_SUB)
        return layer

    def _draw_water(self, surface, rect, col, row):
        """Shallow water: a blue fill with a couple of light ripples. Edges
        that meet dry floor get a light rim."""
        colors = self.palette
        surface.fill(colors["water"], rect)
        light = colors["water_light"]
        # Ripples, offset per tile so they don't line up in a grid
        for i in range(2):
            y = rect.top + 10 + i * 16 + (col * 7 + row * 3) % 6
            x = rect.left + 6 + ((col * 5 + row * 11 + i * 13) % 14)
            surface.fill(light, (x, y, 14, 2))
        # Rim where the pocket meets dry floor
        for dc, dr, edge in ((0, -1, (rect.left, rect.top, rect.width, 2)),
                             (0, 1, (rect.left, rect.bottom - 2, rect.width, 2)),
                             (-1, 0, (rect.left, rect.top, 2, rect.height)),
                             (1, 0, (rect.right - 2, rect.top, 2, rect.height))):
            neighbor = (col + dc, row + dr)
            if neighbor not in self.water and not self.is_solid(*neighbor):
                surface.fill(light, edge)

    def _pool_dry_sides(self, col, row, water=None):
        """Which sides of water tile (col, row) meet dry floor (or wall):
        (dc, dr) steps. `water`: the water tiles (the water pockets if not
        given)."""
        water = self.water if water is None else water
        return [(dc, dr) for dc, dr in ((0, -1), (0, 1), (-1, 0), (1, 0))
                if (col + dc, row + dr) not in water]

    def _draw_rock_pool(self, surface, rect, col, row):
        """A cavern's water pocket, as a rock pool: clear blue-green water,
        deeper toward the middle, and a few stones lying on the bottom. (Its
        rocky rim: _draw_pool_rims; the light off it: draw_caustics.)"""
        colors = self.palette
        rng = random.Random(self._decor_seed() * 43 + col * 7919 + row * 104729)
        edge = bool(self._pool_dry_sides(col, row))
        surface.fill(colors["pool"] if edge else colors["pool_deep"], rect)
        surface.set_clip(rect)
        if edge:
            # Deepening toward the open water (a soft band in from the shore)
            for dc, dr in ((0, -1), (0, 1), (-1, 0), (1, 0)):
                if (col + dc, row + dr) in self.water:
                    band = rect.copy()
                    if dc:
                        band.width = rect.width // 2
                        band.left = rect.centerx if dc > 0 else rect.left
                    else:
                        band.height = rect.height // 2
                        band.top = rect.centery if dr > 0 else rect.top
                    surface.fill(_mix(colors["pool"], colors["pool_deep"], 0.5), band)
        for _ in range(rng.randint(0, 2)):          # Stones on the bottom
            x, y = rect.left + rng.randint(4, rect.width - 10), rect.top + rng.randint(4, rect.height - 8)
            w, h = rng.randint(4, 8), rng.randint(3, 5)
            pygame.draw.ellipse(surface, _mix(colors["pebble"], colors["pool_deep"], 0.6), (x, y, w, h))
        surface.set_clip(None)

    def _draw_pool_rims(self, surface, water=None, foam=False):
        """The rock pools' rims (or, given `water`, those tiles' shore): a
        dark wet margin just inside the water, then a ring of rounded stones
        along every shore (half in, half out: wet, so each catches a glint).
        With `foam`, flecks of pale foam lap at the stones too (the sea)."""
        colors = self.palette
        water = self.water if water is None else water
        for col, row in sorted(water):
            if foam and any(not self.is_solid(col + dc, row + dr)
                            for dc, dr in self._pool_dry_sides(col, row, water)):
                rng = random.Random(self._decor_seed() * 53 + col * 7919 + row * 104729)
                rect = tile_rect(col, row)
                for dc, dr in self._pool_dry_sides(col, row, water):
                    if self.is_solid(col + dc, row + dr):
                        continue
                    for _ in range(5):          # Foam lapping a little way out from the shore
                        share = rng.random()
                        reach = rng.randint(6, 12)
                        if dc:
                            x = (rect.right - reach) if dc > 0 else (rect.left + reach)
                            spot = (x, rect.top + share * rect.height)
                        else:
                            y = (rect.bottom - reach) if dr > 0 else (rect.top + reach)
                            spot = (rect.left + share * rect.width, y)
                        pygame.draw.circle(surface, _mix(colors["sea_foam"], colors["sea_shallow"], 0.45),
                                           (round(spot[0]), round(spot[1])), rng.randint(1, 2))
        for col, row in sorted(water):
            rect = tile_rect(col, row)
            dry = self._pool_dry_sides(col, row, water)
            for dc, dr in dry:
                if self.is_solid(col + dc, row + dr):
                    continue                    # (A wall's own edge)
                margin = {(0, -1): (rect.left, rect.top, rect.width, 5),
                          (0, 1): (rect.left, rect.bottom - 5, rect.width, 5),
                          (-1, 0): (rect.left, rect.top, 5, rect.height),
                          (1, 0): (rect.right - 5, rect.top, 5, rect.height)}[(dc, dr)]
                surface.fill(_mix(colors["pool"], colors["rock_dark"], 0.5), margin)
        for col, row in sorted(water):
            rect = tile_rect(col, row)
            rng = random.Random(self._decor_seed() * 47 + col * 7919 + row * 104729)
            spots = []
            for dc, dr in self._pool_dry_sides(col, row, water):
                if self.is_solid(col + dc, row + dr):
                    continue                        # (Against a wall: the wall is the edge)
                for i in range(4):
                    share = (i + 0.5) / 4 + rng.uniform(-0.08, 0.08)
                    if dc:
                        x = rect.right if dc > 0 else rect.left
                        spots.append((x + rng.randint(-2, 2), rect.top + share * rect.height))
                    else:
                        y = rect.bottom if dr > 0 else rect.top
                        spots.append((rect.left + share * rect.width, y + rng.randint(-2, 2)))
            for x, y in spots:
                w, h = rng.randint(8, 12), rng.randint(6, 9)
                stone = pygame.Rect(0, 0, w, h)
                stone.center = (round(x), round(y))
                shade = _lighten(rng.choice((colors["rock_a"], colors["rock_b"], colors["pebble"])),
                                 rng.randint(-6, 6))
                pygame.draw.ellipse(surface, colors["rock_dark"], stone.move(0, 1))
                pygame.draw.ellipse(surface, shade, stone)
                surface.fill(_lighten(shade, 40), (stone.left + 2, stone.top + 1, 2, 1))   # (Wet: a glint)

    def _sea_depths(self):
        """How far each deep water tile is from the shore (1 = touching the
        floor), worked out once."""
        if getattr(self, "_sea_depth_cache", None) is None:
            deep = {(c, r) for r in range(self.rows) for c in range(self.cols)
                    if self.tile(c, r) == DEEP_WATER} | self.bridge_tiles
            depths, frontier = {}, []
            for col, row in deep:
                if any((col + dc, row + dr) not in deep and not self.is_solid(col + dc, row + dr)
                       for dc, dr in ((0, -1), (0, 1), (-1, 0), (1, 0))):
                    depths[(col, row)] = 1
                    frontier.append((col, row))
            while frontier:
                col, row = frontier.pop(0)
                for nxt in ((col + 1, row), (col - 1, row), (col, row + 1), (col, row - 1)):
                    if nxt in deep and nxt not in depths:
                        depths[nxt] = depths[(col, row)] + 1
                        frontier.append(nxt)
            self._sea_depth_cache = depths
        return self._sea_depth_cache

    def _draw_cave_sea(self, surface, rect, col, row):
        """A sea cave's deep water: clear shallows by the shore darkening
        tile by tile out to the black depths (smoothly: each tile shades
        from its own depth toward its neighbors') and rocks showing on the
        bottom in the shallows. (Its rocky shore: _draw_pool_rims.)"""
        colors = self.palette
        depths = self._sea_depths()
        far = 5                                     # Tiles out before it's as dark as it gets

        def shade(depth):
            return _mix(colors["sea_shallow"], colors["sea_deep"], min(1.0, (depth - 1) / far))

        here = depths.get((col, row), far + 1)
        # (The depth shading, smooth across the whole room: see _sea_shading)
        surface.blit(self._sea_shading(shade, far), rect, area=rect)
        rng = random.Random(self._decor_seed() * 59 + col * 7919 + row * 104729)
        surface.set_clip(rect)
        if here <= 2:                               # Rocks on the bottom in the shallows
            for _ in range(rng.randint(0, 2)):
                x, y = rect.left + rng.randint(3, rect.width - 12), rect.top + rng.randint(3, rect.height - 9)
                w, h = rng.randint(6, 11), rng.randint(4, 7)
                pygame.draw.ellipse(surface, _mix(colors["pebble"], shade(here), 0.65), (x, y, w, h))
        surface.set_clip(None)

    def _sea_shading(self, shade, far):
        """The sea's depth shading for the whole room, worked out once: one
        shade per tile (shallow by the shore, dark far out; land counts as
        shallow, walls as the water beside them), smoothly scaled up to the
        room's size so it fades evenly from tile to tile."""
        if getattr(self, "_sea_shade_cache", None) is None:
            depths = self._sea_depths()
            small = pygame.Surface((self.cols, self.rows))
            for row in range(self.rows):
                for col in range(self.cols):
                    if (col, row) in depths:
                        depth = depths[(col, row)]
                    elif self.is_wall(col, row):
                        near = [depths[(col + dc, row + dr)] for dc in (-1, 0, 1) for dr in (-1, 0, 1)
                                if (col + dc, row + dr) in depths]
                        depth = min(near) if near else far + 1
                    elif self.tile(col, row) == DEEP_WATER:
                        depth = far + 1             # (Water no shore reaches: as deep as it gets)
                    else:
                        depth = 0                   # Land: the shallowest
                    small.set_at((col, row), shade(max(1, depth)))
            self._sea_shade_cache = pygame.transform.smoothscale(small, self.size)
        return self._sea_shade_cache

    def _draw_deep_water(self, surface, rect, col, row):
        """Deep water: dark blue with long wave streaks, and white foam
        where it meets the floor."""
        colors = self.palette
        surface.fill(colors["deep_water"], rect)
        light = colors["deep_water_light"]
        for i in range(2):
            y = rect.top + 8 + i * 18 + (col * 5 + row * 7) % 8
            x = rect.left + (col * 11 + row * 3 + i * 17) % 22
            surface.fill(light, (x, y, 18, 2))
        for dc, dr, edge in ((0, -1, (rect.left, rect.top, rect.width, 4)),
                             (0, 1, (rect.left, rect.bottom - 4, rect.width, 4)),
                             (-1, 0, (rect.left, rect.top, 4, rect.height)),
                             (1, 0, (rect.right - 4, rect.top, 4, rect.height))):
            if not self.is_solid(col + dc, row + dr):
                surface.fill(colors["shore"], edge)

    def _draw_hole_edges(self, surface):
        """A lit lip along the floor's edge around an indoor hole, and a
        shadow just inside its top edge, so it reads as a drop."""
        colors = self.palette
        lip = 6
        shade = pygame.Surface((TILE_SIZE, TILE_SIZE // 2), pygame.SRCALPHA)
        shade.fill((0, 0, 0, HOLE_LIP_COLOR_ALPHA))
        for row in range(self.rows):
            for col in range(self.cols):
                if self.tile(col, row) != VOID:
                    if self.is_solid(col, row):
                        continue
                    rect = tile_rect(col, row)
                    for dc, dr, edge in ((0, -1, (rect.left, rect.top, rect.width, lip)),
                                         (0, 1, (rect.left, rect.bottom - lip, rect.width, lip)),
                                         (-1, 0, (rect.left, rect.top, lip, rect.height)),
                                         (1, 0, (rect.right - lip, rect.top, lip, rect.height))):
                        if self.tile(col + dc, row + dr) == VOID:
                            surface.fill(colors["wall_top"], edge)
                elif self.tile(col, row - 1) != VOID:
                    surface.blit(shade, tile_rect(col, row).topleft)

    def hole_view_size(self):
        """How big the background must be to fill the hole wherever the
        view is: the hole plus the furthest the parallax can slide it."""
        hole = self.background_rect or self.hole_rect
        reach_x = HOLE_PARALLAX * max(hole.centerx, self.size[0] - hole.centerx)
        reach_y = HOLE_PARALLAX * max(hole.centery, self.size[1] - hole.centery)
        return (round(hole.width + 2 * reach_x), round(hole.height + 2 * reach_y))

    def draw_hole(self, surface, time_ms=None, view_center=None):
        """The animated background seen through the boss room's hole (or,
        in the boss arena, all round its ring: background_rect). It's
        bigger than the hole and lies far below it: as the view (centered
        on `view_center`) moves across the room, the background slides
        HOLE_PARALLAX of the way along with it, so it moves on screen more
        slowly than the floor and a different part of it shows through the
        hole."""
        hole = self.background_rect or self.hole_rect
        frames = hole_frames(self.hole_background, self.hole_view_size())
        if not frames:
            surface.fill((10, 10, 30), hole)
            return
        time_ms = pygame.time.get_ticks() if time_ms is None else time_ms
        frame = frames[int(time_ms * BOSS_BACKGROUND_FPS / 1000) % len(frames)]
        center = pygame.math.Vector2(self.hole_rect.center)
        if view_center is not None:
            center += (pygame.math.Vector2(view_center) - self.hole_rect.center) * HOLE_PARALLAX
        clip = surface.get_clip()
        surface.set_clip(hole.clip(clip) if clip else hole)
        surface.blit(frame, frame.get_rect(center=(round(center.x), round(center.y))))
        surface.set_clip(clip)

    def _draw_underside(self, surface):
        """The rock hanging under the fall arena's platforms: under each run
        of floor down a column, deeper the more floor there is above it (so
        deepest under a platform's middle), shading darker downward, and
        never down over another platform."""
        for col in range(self.cols):
            x = col * TILE_SIZE
            row = 0
            while row < self.rows:
                if self.is_solid(col, row):
                    row += 1
                    continue
                start = row
                while row < self.rows and not self.is_solid(col, row):
                    row += 1
                gap = 0                             # Void below it, before anything else
                while row + gap < self.rows and self.tile(col, row + gap) == VOID:
                    gap += 1
                jitter = (col * 7 + start * 13) % 9 + 2
                depth = min(FALL_UNDERSIDE_DEPTH, FALL_UNDERSIDE_PER_TILE * (row - start)) + jitter
                depth = min(depth, gap * TILE_SIZE if row + gap < self.rows else depth)
                if depth > 0:
                    surface.blit(underside_strip(depth), (x, row * TILE_SIZE))

    def _draw_cliff_face(self, surface):
        """The rock face dropping away under the outcrop's south edge: under
        every floor tile with the gorge below it, a strip of rock
        CLIFF_FACE_DEPTH pixels deep (varying column to column, never down
        past the next floor), shading darker downward in strata and fading
        out into the gorge."""
        rng = random.Random(self.cols * 7919 + self.rows)
        low, high = CLIFF_FACE_DEPTH
        for col in range(self.cols):
            for row in range(self.rows - 1):
                if self.is_solid(col, row) or self.tile(col, row + 1) != VOID:
                    continue
                gap = 0
                while row + 1 + gap < self.rows and self.tile(col, row + 1 + gap) == VOID:
                    gap += 1
                depth = min(gap * TILE_SIZE, rng.randint(low, high))
                top = (row + 1) * TILE_SIZE
                for i in range(depth):
                    t = i / max(1, depth - 1)
                    color = [round(a + (b - a) * t ** 0.8) for a, b in zip(CLIFF_FACE, CLIFF_FACE_DARK)]
                    if i < 4:
                        color = [round(c * 0.6) for c in color]     # (Shadow under the lip)
                    elif ((i + col * 3) // 9) % 3 == 0:
                        color = [round(c * 0.86) for c in color]    # Strata
                    alpha = 255 if t < 0.6 else round(255 * (1 - (t - 0.6) / 0.4))
                    surface.fill((*color, alpha), (col * TILE_SIZE, top + i, TILE_SIZE, 1))
                for _ in range(2):                  # A crack or two
                    x = col * TILE_SIZE + rng.randint(4, TILE_SIZE - 4)
                    y = top + rng.randint(6, max(7, depth // 2))
                    pygame.draw.line(surface, (*CLIFF_FACE_DARK, 255), (x, y),
                                     (x + rng.randint(-5, 5), y + rng.randint(6, 16)))

    def draw_falling(self, surface, view, time_ms=None):
        """The fall arena's background: a black-to-red gradient with rocks
        streaming upward past it (the nearer ones bigger and faster), as if
        the whole arena were falling."""
        time_ms = pygame.time.get_ticks() if time_ms is None else time_ms
        surface.blit(fall_gradient(self.size), view.topleft, area=view)
        t = time_ms / 1000
        span = self.size[1] + 2 * FALL_ROCK_SIZE[1]
        for x, start, speed, image in fall_rocks(self.size):
            y = (start - t * speed) % span - FALL_ROCK_SIZE[1]
            rect = image.get_rect(center=(round(x), round(y)))
            if rect.colliderect(view):
                surface.blit(image, rect)

    def draw_chasm(self, surface, time_ms=None):
        """The demon room's chasm: a drop into darkness, rock face just over
        the edge, a red glow far below that slowly breathes."""
        time_ms = pygame.time.get_ticks() if time_ms is None else time_ms
        surface.blit(chasm_surface(self.hole_rect.size, self.chasm_side), self.hole_rect)
        glow = chasm_glow(self.hole_rect.size)
        glow.set_alpha(round(170 + 60 * math.sin(time_ms / 900)))
        surface.blit(glow, self.hole_rect)

    def draw(self, surface, locked=False, view=None, focus=None, lock_flash=0.0, edges=()):
        """Draw the room onto a room-sized `surface`: whatever lies behind
        or below it (the fall arena's falling sky, the demon room's chasm, the
        cliff room's valley, Ridico's gorge, a hole's background, or the
        outdoor sunset), then its image, and over that the ??? biome's
        glitches, the vats' bubbles, the Scourge room's plank bridge, the
        neighbors' `edges` and the locked doors' bars.
        locked -- how shut the locked doors' bars are: 0 (or False) open,
                  1 (or True) shut, partway while they close
        view   -- the part of the room on screen (a Rect in room coordinates;
                  the whole room if not given)
        focus  -- the point the background parallax follows (the player)
        lock_flash -- 0-1: the bars glow this bright, just after clanking shut
        edges  -- parts of neighboring rooms that lie inside this one, drawn
                  over it: (room, area of that room's image, where it goes
                  here). A bridge's ends are its neighbors' walls (rooms
                  share the wall between them; see Dungeon.layout_world)."""
        if self.falling:
            self.draw_falling(surface, view or self.rect)
        elif self.chasm_side is not None:
            self.draw_chasm(surface)
        elif self.valley_side is not None:
            surface.blit(valley_surface(self.hole_rect.size, self.valley_side), self.hole_rect)
        elif self.gorge:
            surface.blit(gorge_surface(self.size), self.rect)
        elif self.hole_rect is not None:
            self.draw_hole(surface, view_center=(view or self.rect).center)
        if self.outdoor:
            self.draw_background(surface, view or self.rect, focus)
        surface.blit(self.image, self.rect)
        if "glitch" in self.palette and not self.outdoor:
            draw_glitches(surface, self, view or self.rect)     # (The ??? biome's walls)
        if getattr(self, "_vats", None):
            self._draw_vat_bubbles(surface)
        if self.great_vat is not None:
            self._draw_great_vat_bubbles(surface)
        if self.bridge_tiles:
            self._draw_bridge(surface)
        for room, area, spot in edges:
            surface.blit(room.image, spot, area=area)
        if locked:
            self.draw_locked_doors(surface, float(locked), lock_flash)

    def draw_background(self, surface, view, focus=None):
        """The sunset behind an outdoor room, scrolling in parallax: it's a
        little bigger than the view and slides the opposite way as the focus
        (the player) crosses the room, slower than the bridge itself moves
        on screen. Long rooms get a bigger, faster-sliding backdrop."""
        focus = focus if focus is not None else self.rect.center
        size = (round(view.width + PARALLAX_MARGIN
                      + PARALLAX_FACTOR * (self.size[0] - view.width)),
                round(view.height + PARALLAX_MARGIN
                      + PARALLAX_FACTOR * (self.size[1] - view.height)))
        backdrop = outdoor_background(size)
        progress_x = min(1.0, max(0.0, focus[0] / self.size[0]))
        progress_y = min(1.0, max(0.0, focus[1] / self.size[1]))
        surface.blit(backdrop, (view.left - round(progress_x * (size[0] - view.width)),
                                view.top - round(progress_y * (size[1] - view.height))))

    def draw_overlay(self, surface, view=None, edges=()):
        """Drawn over everything in the room (sprites included): the sunset
        tint for outdoor rooms, fixed to the screen (`view`). Neighbors' walls
        drawn at a bridge's ends (`edges`, as for draw) are left untinted:
        they're the indoor rooms' walls. Indoors, only a palette with
        "caustics" (the Sea) draws anything: the light off the water rippling
        over the view (draw_caustics), unless the room is dark."""
        if not self.outdoor:
            if "caustics" in self.palette and not self.dark:
                draw_caustics(surface, view or self.rect, self.palette["caustics"])
            return
        view = view or self.rect
        gradient = sunset_gradient(view.size)
        regions = [view]
        for _, area, spot in edges:
            regions = [piece for region in regions
                       for piece in rect_minus(region, pygame.Rect(spot, area.size))]
        for region in regions:
            surface.blit(gradient, region.topleft, area=region.move(-view.x, -view.y))

    def draw_locked_doors(self, surface, shut=1.0, flash=0.0):
        """Red bars across every doorway, drawn across the opening. `shut`
        (0-1) is how far they've slid in: two gates from either side of the
        opening, speeding up as they close, meeting in the middle at 1.
        `flash` (0-1) brightens the bars, just after they clank shut."""
        eased = shut * shut                     # Speeding up, to slam shut
        bar_color = [round(c + (255 - c) * 0.8 * flash) for c in LOCKED_BAR_COLOR]
        for side, door in self.door_rects.items():
            across = door_side(side) in ("north", "south")     # The opening runs left-right
            length = door.width if across else door.height
            reach = round(length / 2 * eased)       # How far each gate has come in
            if reach <= 0:
                continue
            if across:
                parts = [pygame.Rect(door.left, door.top, reach, door.height),
                         pygame.Rect(door.right - reach, door.top, reach, door.height)]
            else:
                parts = [pygame.Rect(door.left, door.top, door.width, reach),
                         pygame.Rect(door.left, door.bottom - reach, door.width, reach)]
            for part in parts:
                surface.fill(LOCKED_DOOR_COLOR, part)
            # The bars, fixed to the gates: they slide in with them
            for i, part in enumerate(parts):
                start = part.right if across and i == 0 else part.left if across else \
                    part.bottom if i == 0 else part.top
                step = -LOCKED_BAR_SPACING if i == 0 else LOCKED_BAR_SPACING
                spot = start + step // 2
                while (part.left <= spot < part.right) if across else (part.top <= spot < part.bottom):
                    if across:
                        bar = (spot - LOCKED_BAR_WIDTH // 2, door.top, LOCKED_BAR_WIDTH, door.height)
                    else:
                        bar = (door.left, spot - LOCKED_BAR_WIDTH // 2, door.width, LOCKED_BAR_WIDTH)
                    surface.fill(bar_color, pygame.Rect(bar).clip(part))
                    spot += step


# --------------------------------------------------------------------------- #
# Generation: random rooms, the shop, trap rooms, the boss rooms (and their
# backdrops) and the portal room
# --------------------------------------------------------------------------- #
def generate_room(name=None, exclude=None, rng=random, doors=(), palette=None,
                  water=None):
    """
    Build a Room from LAYOUTS.

    name     -- use this layout instead of picking one at random
    exclude  -- a layout name never picked (unless it's the only one)
    rng      -- random source for the pick (a seeded random.Random picks
                the same layout every time)
    doors    -- sides to put a doorway on
    palette  -- colors to draw with (see DEFAULT_PALETTE)
    water    -- set of water tiles (see generate_water)
    """
    if name is None:
        choices = [n for n in LAYOUTS if n != exclude] or list(LAYOUTS)
        name = rng.choice(choices)
    return Room(name, LAYOUTS[name], doors, palette, water=water)


# The merchant's booth (for a west-side shop; mirrored for the east): open
# floor inside cols 1-3, rows 6-12, closed off by a counter (c) down col 4
# and across rows 5 and 13. He stands in the middle of it (SHOP_NPC_TILE);
# things he sells are set down in front of the counter (SHOP_DROP_TILE).
SHOP_BOOTH = {"left": 1, "right": 3, "top": 6, "bottom": 12}
SHOP_NPC_TILE = (2, 9)
SHOP_DROP_TILE = (6, 9)


def shop_layout(side):
    """An open room with the merchant's booth against the `side` ("west"
    or "east") wall."""
    grid = [[FLOOR] * GRID_COLS for _ in range(GRID_ROWS)]
    for r in range(GRID_ROWS):
        grid[r][0] = grid[r][GRID_COLS - 1] = WALL
    for c in range(GRID_COLS):
        grid[0][c] = grid[GRID_ROWS - 1][c] = WALL
    b = SHOP_BOOTH
    front = b["right"] + 1
    for r in range(b["top"] - 1, b["bottom"] + 2):
        grid[r][front] = COUNTER                     # Down the front
    for c in range(b["left"], front):
        grid[b["top"] - 1][c] = grid[b["bottom"] + 1][c] = COUNTER   # Ends
    grid[GRID_ROWS // 2][GRID_COLS // 2] = PLAYER_SPAWN
    if side == "east":
        grid = [row[::-1] for row in grid]
    return ["".join(row) for row in grid]


def mirror_tile(tile, side):
    """A west-side shop's tile, moved to the other wall for an east one."""
    col, row = tile
    return (GRID_COLS - 1 - col, row) if side == "east" else (col, row)


def generate_shop_room(doors, side, palette=None):
    """Build the merchant's room, his booth against the `side` ("west" or
    "east") wall, which must not have a door. No enemies. Its stock and the
    merchant himself are set up by Dungeon.py and Main.py."""
    if side not in ("west", "east"):
        raise ValueError(f"The shop must be on the west or east, got {side!r}")
    if side in doors:
        raise ValueError(f"A shop room can't have a {side} door")
    room = Room(SHOP_ROOM_NAME, shop_layout(side), doors, palette,
                open_sides=[s for s in SIDES if s != side])
    room.shop_side = side
    room.npc_spot = tile_rect(*mirror_tile(SHOP_NPC_TILE, side)).midbottom
    room.shop_drop = tile_rect(*mirror_tile(SHOP_DROP_TILE, side)).center
    return room


def laser_chamber_layout():
    """A blocky circle: an open room with every tile outside an ellipse
    filling the room turned to wall, so the corners are filled in. The
    middle tile is left for the turret; the spawn marker (needed by every
    layout, unused here) sits below it."""
    rx, ry = GRID_COLS / 2 - 0.5, GRID_ROWS / 2 - 0.5
    grid = []
    for row in range(GRID_ROWS):
        line = ""
        for col in range(GRID_COLS):
            dx = (col + 0.5 - GRID_COLS / 2) / rx
            dy = (row + 0.5 - GRID_ROWS / 2) / ry
            edge = col in (0, GRID_COLS - 1) or row in (0, GRID_ROWS - 1)
            line += WALL if edge or dx * dx + dy * dy > 1 else FLOOR
        grid.append(line)
    spawn_row = GRID_ROWS // 2 + 4
    grid[spawn_row] = (grid[spawn_row][:GRID_COLS // 2] + PLAYER_SPAWN
                       + grid[spawn_row][GRID_COLS // 2 + 1:])
    return grid


def spike_hall_layout():
    """A plain open room: its whole floor is for the spike grid (see
    Traps.SpikeGrid). The spawn marker (needed by every layout, unused
    here) is in the middle."""
    grid = [WALL * GRID_COLS]
    for row in range(1, GRID_ROWS - 1):
        grid.append(WALL + FLOOR * (GRID_COLS - 2) + WALL)
    grid.append(WALL * GRID_COLS)
    mid = GRID_ROWS // 2
    grid[mid] = grid[mid][:GRID_COLS // 2] + PLAYER_SPAWN + grid[mid][GRID_COLS // 2 + 1:]
    return grid


# The Rolling Gauntlet (Traps.SpikeBall): a 3-tile corridor runs around the
# room's edge, around a solid block filling the middle. Inside the block is a
# treasure room (its chest); one side of the block has a gate in its middle
# leading in. Three alcoves cut into the block's sides (never more than two a
# side) each hold a button.
GAUNTLET_CORRIDOR = 3           # Tiles across the corridor
GAUNTLET_ALCOVES = 3            # Alcoves (buttons) around the block
GAUNTLET_ALCOVE_DEPTH = 2       # Tiles deep each alcove is cut into the block


def gauntlet_parts():
    """Where the Rolling Gauntlet's pieces can go (tile coordinates). The
    block fills cols/rows inside the corridor; the treasure room sits inside
    it, ringed by a wall one tile thick. Returns (block, treasure, slots,
    gates): `block` and `treasure` are (left, top, right, bottom), inclusive;
    `slots` maps each side to its two alcove spots, each (its tiles, its
    button's tile); `gates` maps each side to (the passage's tiles, the
    gate's tiles)."""
    c = GAUNTLET_CORRIDOR
    left, top, right, bottom = 1 + c, 1 + c, GRID_COLS - 2 - c, GRID_ROWS - 2 - c   # 4, 4, 20, 14
    d = GAUNTLET_ALCOVE_DEPTH
    treasure = (left + d + 1, top + d + 1, right - d - 1, bottom - d - 1)           # 7, 7, 17, 11
    mid_col, mid_row = GRID_COLS // 2, GRID_ROWS // 2
    top_rows, bottom_rows = range(top, top + d), range(bottom - d + 1, bottom + 1)
    left_cols, right_cols = range(left, left + d), range(right - d + 1, right + 1)

    def across(cols, rows):
        return [(col, row) for col in cols for row in rows]

    # Two spots a side, off its middle (the middle is where a gate goes)
    slot_cols = [range(treasure[0], treasure[0] + 3), range(treasure[2] - 2, treasure[2] + 1)]
    # (The east and west sides' are two tiles tall, so a wall always parts
    # them from the middle, where a gate's passage may be)
    slot_rows = [range(top + 1, top + 3), range(bottom - 2, bottom)]
    slots = {
        "north": [(across(cs, top_rows), (cs[1], top + d - 1)) for cs in slot_cols],
        "south": [(across(cs, bottom_rows), (cs[1], bottom - d + 1)) for cs in slot_cols],
        "west": [(across(left_cols, rs), (left + d - 1, rs[0])) for rs in slot_rows],
        "east": [(across(right_cols, rs), (right - d + 1, rs[0])) for rs in slot_rows],
    }
    middle_cols, middle_rows = range(mid_col - 1, mid_col + 2), range(mid_row - 1, mid_row + 2)
    gates = {
        "north": (across(middle_cols, top_rows), across(middle_cols, [top + d])),
        "south": (across(middle_cols, bottom_rows), across(middle_cols, [bottom - d])),
        "west": (across(left_cols, middle_rows), across([left + d], middle_rows)),
        "east": (across(right_cols, middle_rows), across([right - d], middle_rows)),
    }
    return (left, top, right, bottom), treasure, slots, gates


def rolling_gauntlet_layout(rng=random):
    """A Rolling Gauntlet room, its gate side and alcoves picked with `rng`.
    Returns (layout, plan): `plan` says where its gate (the side, and the
    gate's tiles: floor in the layout, held shut by the trap), the alcoves'
    buttons and the treasure room's middle are (see Traps.SpikeBall)."""
    block, treasure, slots, gates = gauntlet_parts()
    grid = [[WALL] * GRID_COLS for _ in range(GRID_ROWS)]
    for row in range(1, GRID_ROWS - 1):
        for col in range(1, GRID_COLS - 1):
            inside = block[0] <= col <= block[2] and block[1] <= row <= block[3]
            treasure_room = treasure[0] <= col <= treasure[2] and treasure[1] <= row <= treasure[3]
            if not inside or treasure_room:
                grid[row][col] = FLOOR
    gate_side = rng.choice(SIDES)
    passage, gate = gates[gate_side]
    for col, row in passage + gate:
        grid[row][col] = FLOOR
    spots = [spot for side in SIDES for spot in slots[side]]       # (Two a side at most)
    chosen = rng.sample(spots, GAUNTLET_ALCOVES)
    for tiles, _ in chosen:
        for col, row in tiles:
            grid[row][col] = FLOOR
    grid[GRID_ROWS - 3][GRID_COLS // 2] = PLAYER_SPAWN      # (Needed by every layout; unused)
    plan = {"gate_side": gate_side, "gate": gate,
            "buttons": [button for _, button in chosen],
            "treasure": ((treasure[0] + treasure[2]) // 2, (treasure[1] + treasure[3]) // 2)}
    return ["".join(line) for line in grid], plan


# The Spike Maze (Traps.SpikeMaze): a maze of corridors one tile across (cells
# on the odd tiles, a wall between each), with a few extra openings so there's
# more than one way round. Open landings just inside each doorway, and an open
# plaza in the middle where its chest appears. Spike blocks slide along some
# of its straight corridors; four buttons wait at dead ends, one a quarter.
MAZE_LOOPS = 0.12               # Chance each wall left between two cells is opened too (loops)
MAZE_BLOCKS = (6, 8)            # Spike blocks (random, inclusive)
MAZE_RUN_MIN = 4                # Tiles: the shortest straight corridor a block slides along
MAZE_PLAZA = 1                  # Tiles round the middle tile kept open (a 3x3 plaza)


def spike_maze_layout(rng=random):
    """A Spike Maze room, made with `rng`. Returns (layout, plan): `plan`
    holds its buttons' tiles, each spike block's run (the tiles of a straight
    stretch of corridor it slides along, end to end) and the middle tile."""
    grid = [[WALL] * GRID_COLS for _ in range(GRID_ROWS)]
    cells = [(c, r) for c in range(1, GRID_COLS - 1, 2) for r in range(1, GRID_ROWS - 1, 2)]
    cell_set = set(cells)
    for c, r in cells:
        grid[r][c] = FLOOR
    # A maze (a random depth-first walk), every cell reached
    start = rng.choice(cells)
    seen, stack = {start}, [start]
    while stack:
        c, r = stack[-1]
        nexts = [(c + dc, r + dr) for dc, dr in ((2, 0), (-2, 0), (0, 2), (0, -2))
                 if (c + dc, r + dr) in cell_set and (c + dc, r + dr) not in seen]
        if not nexts:
            stack.pop()
            continue
        nc, nr = rng.choice(nexts)
        grid[(r + nr) // 2][(c + nc) // 2] = FLOOR
        seen.add((nc, nr))
        stack.append((nc, nr))
    # A few loops: walls left between two cells, opened
    for c, r in cells:
        for dc, dr in ((2, 0), (0, 2)):
            if (c + dc, r + dr) in cell_set and grid[r + dr // 2][c + dc // 2] == WALL and rng.random() < MAZE_LOOPS:
                grid[r + dr // 2][c + dc // 2] = FLOOR
    # Open landings inside every doorway (every layout keeps them clear), and the middle plaza
    reserved = set()
    for tiles in APPROACH_TILES.values():
        reserved.update(tiles)
    mid = (GRID_COLS // 2, GRID_ROWS // 2)
    for c in range(mid[0] - MAZE_PLAZA, mid[0] + MAZE_PLAZA + 1):
        for r in range(mid[1] - MAZE_PLAZA, mid[1] + MAZE_PLAZA + 1):
            reserved.add((c, r))
    for c, r in reserved:
        grid[r][c] = FLOOR
    for tiles in DOOR_TILES.values():
        reserved.update(tiles)

    def floor(c, r):
        return 0 <= c < GRID_COLS and 0 <= r < GRID_ROWS and grid[r][c] != WALL

    # The buttons: a dead end in each quarter of the room, the one furthest from the middle
    buttons = []
    for qc, qr in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        quarter = [(c, r) for c, r in cells if (c - mid[0]) * qc > 0 and (r - mid[1]) * qr > 0
                   and (c, r) not in reserved]
        ends = [t for t in quarter if sum(floor(t[0] + dc, t[1] + dr)
                                          for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1))) == 1]
        pool = ends or quarter
        if pool:
            buttons.append(max(pool, key=lambda t: (abs(t[0] - mid[0]) + abs(t[1] - mid[1]), rng.random())))
    # The spike blocks' runs: straight stretches of corridor (clear of the
    # landings, the plaza and the buttons), no two sharing a tile
    blocked = reserved | set(buttons)
    runs = []
    for horizontal in (True, False):
        lines = range(GRID_ROWS) if horizontal else range(GRID_COLS)
        for line in lines:
            run = []
            for i in range(GRID_COLS if horizontal else GRID_ROWS):
                tile = (i, line) if horizontal else (line, i)
                if floor(*tile) and tile not in blocked:
                    run.append(tile)
                    continue
                if len(run) >= MAZE_RUN_MIN:
                    runs.append(run)
                run = []
            if len(run) >= MAZE_RUN_MIN:
                runs.append(run)
    rng.shuffle(runs)
    runs.sort(key=len, reverse=True)
    chosen, used = [], set()
    count = rng.randint(*MAZE_BLOCKS)
    for run in runs:
        if len(chosen) >= count:
            break
        if used.isdisjoint(run):
            chosen.append(run)
            used.update(run)
    grid[mid[1]][mid[0]] = PLAYER_SPAWN         # (Needed by every layout; unused)
    plan = {"buttons": buttons, "runs": chosen, "middle": mid}
    return ["".join(line) for line in grid], plan


def endless_crossing_layout():
    """The Endless Crossing (the ??? biome's trap room): its corners solid,
    leaving a crossroads in the middle and a path (five tiles wide) out to
    each of its four doorways."""
    mid_c, mid_r = GRID_COLS // 2, GRID_ROWS // 2
    grid = []
    for r in range(GRID_ROWS):
        line = ""
        for c in range(GRID_COLS):
            inside = 0 < c < GRID_COLS - 1 and 0 < r < GRID_ROWS - 1
            path = abs(c - mid_c) <= 2 or abs(r - mid_r) <= 2
            plaza = abs(c - mid_c) <= 4 and abs(r - mid_r) <= 4
            line += FLOOR if inside and (path or plaza) else WALL
        grid.append(line)
    grid[mid_r] = grid[mid_r][:mid_c] + PLAYER_SPAWN + grid[mid_r][mid_c + 1:]
    return grid


# Trap kind (see Traps.py) -> (room name, layout)
TRAP_LAYOUTS = {
    "endless_crossing": ("Endless Crossing", endless_crossing_layout()),
    "laser_turret": ("Laser Chamber", laser_chamber_layout()),
    "tesla_tower": ("Storm Spire", laser_chamber_layout()),    # (The same round room, its tower in the middle)
    "spike_grid": ("Spike Hall", spike_hall_layout()),
}
# Trap kinds whose layout is made fresh for each room: (room name, a
# function(rng) -> (layout, plan)); the plan is kept as room.trap_plan
RANDOM_TRAP_LAYOUTS = {
    "spike_ball": ("Rolling Gauntlet", rolling_gauntlet_layout),
    "spike_maze": ("Spike Maze", spike_maze_layout),
}


def generate_trap_room(kind, doors, palette=None, rng=random):
    """Build the room for a trap of `kind` (a key of TRAP_LAYOUTS or
    RANDOM_TRAP_LAYOUTS: those use `rng`). No enemy spawns: the trap is set
    up by Main.py when the player walks in."""
    plan = None
    if kind in RANDOM_TRAP_LAYOUTS:
        name, make_layout = RANDOM_TRAP_LAYOUTS[kind]
        layout, plan = make_layout(rng)
    else:
        name, layout = TRAP_LAYOUTS[kind]
    if kind == "endless_crossing":
        # (Always four doorways: the ones the floor doesn't join to anything
        # are phantoms, for the trap's looping, walled up once it's beaten)
        room = Room(name, layout, SIDES, palette)
        room.phantom_doors = set(SIDES) - set(doors)
        room.doors = set(doors)
    else:
        room = Room(name, layout, doors, palette)
    room.trap = kind
    room.trap_plan = plan
    return room


_hole_cache = {}            # (filename, size) -> list of frames


def hole_frames(filename, size):
    """The frames of a background sheet (BOSS_BACKGROUND_FRAMES side by
    side), each scaled to cover `size` (keeping its shape). Empty if the
    file is missing."""
    key = (filename, tuple(size))
    if key not in _hole_cache:
        frames = []
        try:
            sheet = pygame.image.load(Assets.sprite(filename)).convert()
            w = sheet.get_width() // BOSS_BACKGROUND_FRAMES
            h = sheet.get_height()
            scale = max(size[0] / w, size[1] / h)
            for i in range(BOSS_BACKGROUND_FRAMES):
                frame = sheet.subsurface((i * w, 0, w, h))
                frames.append(pygame.transform.smoothscale(
                    frame, (round(w * scale), round(h * scale))))
        except (pygame.error, FileNotFoundError) as error:
            print(f"Boss room background missing: {error}")
        _hole_cache[key] = frames
    return _hole_cache[key]


def boss_room_layout(door_side):
    """The boss room: BOSS_ROOM_SCALE times a normal room each way, walled,
    with an elliptical hole (void) in the middle. The player spawn marker
    sits just inside the door (the layout needs one; it isn't used)."""
    cols, rows = GRID_COLS * BOSS_ROOM_SCALE, GRID_ROWS * BOSS_ROOM_SCALE
    grid = [[FLOOR] * cols for _ in range(rows)]
    for r in range(rows):
        grid[r][0] = grid[r][cols - 1] = WALL
    for c in range(cols):
        grid[0][c] = grid[rows - 1][c] = WALL
    cx, cy = cols / 2, rows / 2
    rx, ry = BOSS_HOLE_RADII
    for r in range(rows):
        for c in range(cols):
            if ((c + 0.5 - cx) / rx) ** 2 + ((r + 0.5 - cy) / ry) ** 2 <= 1:
                grid[r][c] = VOID
    spawn = {"west": (5, rows // 2), "east": (cols - 6, rows // 2),
             "north": (cols // 2, 5), "south": (cols // 2, rows - 6)}[door_side]
    grid[spawn[1]][spawn[0]] = PLAYER_SPAWN
    return ["".join(row) for row in grid]


def generate_boss_room(door_side, palette=None):
    """Build the Castle boss room with its one door on `door_side`."""
    layout = boss_room_layout(door_side)
    room = Room(BOSS_ROOM_NAME, layout, {door_side}, palette,
                open_sides=[door_side], any_size=True)
    hole = [tile_rect(c, r) for r, line in enumerate(layout)
            for c, ch in enumerate(line) if ch == VOID]
    room.hole_rect = hole[0].unionall(hole[1:])
    room.hole_background = BOSS_BACKGROUND
    return room


def boss_arena_layout():
    """The angel's second arena: the boss room's size, with the same
    elliptical hole in the middle, but only a ring of floor around it (out
    to BOSS_ARENA_OUTER_RADII); everything else is open sky (void). The
    player spawn marker is just in front of (below) the hole."""
    cols, rows = GRID_COLS * BOSS_ROOM_SCALE, GRID_ROWS * BOSS_ROOM_SCALE
    cx, cy = cols / 2, rows / 2
    rx, ry = BOSS_HOLE_RADII
    ox, oy = BOSS_ARENA_OUTER_RADII
    grid = []
    for r in range(rows):
        line = []
        for c in range(cols):
            x, y = c + 0.5 - cx, r + 0.5 - cy
            inside_hole = (x / rx) ** 2 + (y / ry) ** 2 <= 1
            on_ring = (x / ox) ** 2 + (y / oy) ** 2 <= 1
            line.append(FLOOR if on_ring and not inside_hole else VOID)
        grid.append(line)
    spawn = (cols // 2, round(cy + ry + 2))
    grid[spawn[1]][spawn[0]] = PLAYER_SPAWN
    return ["".join(row) for row in grid]


def generate_boss_arena(palette=None):
    """Build the angel's second arena (see boss_arena_layout), drawn in
    BOSS_ARENA_PALETTE's cloudy colors: no doors, and the vortex
    (BOSS_BACKGROUND) showing through the hole and all around
    the ring."""
    layout = boss_arena_layout()
    room = Room(BOSS_ARENA_NAME, layout, set(), {**(palette or {}), **BOSS_ARENA_PALETTE},
                open_sides=[], any_size=True)
    cols, rows = len(layout[0]), len(layout)
    rx, ry = BOSS_HOLE_RADII
    hole = [tile_rect(c, r) for r in range(rows) for c in range(cols)
            if ((c + 0.5 - cols / 2) / rx) ** 2 + ((r + 0.5 - rows / 2) / ry) ** 2 <= 1]
    room.hole_rect = hole[0].unionall(hole[1:])
    room.background_rect = pygame.Rect(room.rect)
    room.hole_background = BOSS_BACKGROUND
    return room


_chasm_cache = {}           # (size, side) -> Surface, and (size, "glow") -> Surface


def chasm_surface(size, side):
    """The chasm seen from above: the rock face drops away from the edge
    (on the side away from `side`, where the floor is) into darkness, with
    specks of ember light down in it."""
    key = (tuple(size), side)
    if key not in _chasm_cache:
        w, h = size
        surface = pygame.Surface(size)
        surface.fill(CHASM_DEEP)
        # Darker the further from the edge, in bands (the rock face's strata)
        for x in range(w):
            from_edge = x if side == "east" else w - 1 - x
            t = min(1.0, from_edge / (w * 0.45))
            color = [round(a + (b - a) * t ** 0.6) for a, b in zip(CHASM_WALL, CHASM_DEEP)]
            if (from_edge // 14) % 3 == 0 and t < 0.6:
                color = [round(c * 0.8) for c in color]
            pygame.draw.line(surface, color, (x, 0), (x, h))
        rng = random.Random(w * 7919 + h)
        for _ in range(CHASM_EMBERS):
            x, y = rng.randrange(w), rng.randrange(h)
            from_edge = x if side == "east" else w - 1 - x
            if from_edge < w * 0.25:
                continue                            # Only deep down
            pygame.draw.circle(surface, (rng.randint(150, 230), rng.randint(40, 90), 20),
                               (x, y), rng.choice((1, 1, 2)))
        _chasm_cache[key] = surface
    return _chasm_cache[key]


def chasm_glow(size):
    """The red glow far down in the chasm (an ellipse fading out from its
    middle), drawn over chasm_surface with a slowly changing strength."""
    key = (tuple(size), "glow")
    if key not in _chasm_cache:
        w, h = size
        glow = pygame.Surface(size, pygame.SRCALPHA)
        steps = 24
        for i in range(steps):
            t = i / steps
            rect = pygame.Rect(0, 0, round(w * (1.1 - t) * 0.9), round(h * (1.1 - t) * 0.8))
            rect.center = (w // 2, h // 2)
            pygame.draw.ellipse(glow, (*CHASM_GLOW, round(14 * t)), rect)
        _chasm_cache[key] = glow
    return _chasm_cache[key]


def cliff_room_layout(door_side, rng=random):
    """The cliff room: BOSS_ROOM_SCALE times a normal room each way, walled,
    its one door on `door_side` ("west"/"east"); past a wandering edge on
    the other side, the valley (void, right out through the walls), with
    the overlook jutting out over it from the middle rows: rounded at its
    tip, and always OVERLOOK_MIN_DROP tiles short of the far side."""
    cols, rows = GRID_COLS * BOSS_ROOM_SCALE, GRID_ROWS * BOSS_ROOM_SCALE
    grid = [[FLOOR] * cols for _ in range(rows)]
    for r in range(rows):
        grid[r][0] = grid[r][cols - 1] = WALL
    for c in range(cols):
        grid[0][c] = grid[rows - 1][c] = WALL
    depth = round(cols * VALLEY_SHARE)          # Columns of valley, on average
    middle = rows // 2
    offset = 0
    for r in range(rows):
        offset = max(-VALLEY_WOBBLE, min(VALLEY_WOBBLE, offset + rng.choice((-1, 0, 0, 1))))
        width = depth + offset
        k = abs(r - middle)
        if k <= OVERLOOK_HALF_ROWS:
            # The overlook: a rounded tongue of rock out over the valley
            reach = OVERLOOK_DEPTH * math.sqrt(1 - (k / (OVERLOOK_HALF_ROWS + 1)) ** 2)
            width = min(width, max(OVERLOOK_MIN_DROP, round(depth - reach)))
        cut = range(cols - width, cols) if door_side == "west" else range(width)
        for c in cut:
            grid[r][c] = VOID
    spawn = (5, middle) if door_side == "west" else (cols - 6, middle)
    grid[spawn[1]][spawn[0]] = PLAYER_SPAWN
    return ["".join(row) for row in grid]


def generate_cliff_room(door_side, palette=None, rng=random):
    """Build the Guardian of the Tainted Flame's room with its one door on
    `door_side` ("west"/"east"); the valley is on the other side. Its
    statue stands in the middle of the overlook (boss_spot)."""
    layout = cliff_room_layout(door_side, rng)
    room = Room(CLIFF_ROOM_NAME, layout, {door_side}, palette,
                open_sides=[door_side], any_size=True)
    hole = [tile_rect(c, r) for r, line in enumerate(layout)
            for c, ch in enumerate(line) if ch == VOID]
    room.hole_rect = hole[0].unionall(hole[1:])
    room.valley_side = OPPOSITE[door_side]
    room.statue = True
    middle = room.rows // 2
    line = layout[middle]
    # The middle of the overlook: halfway along its middle row, from the
    # cliff's average edge out to its tip
    edge = room.cols - round(room.cols * VALLEY_SHARE)
    tip = max(c for c, ch in enumerate(line) if ch != VOID and c < room.cols - 1)
    if door_side == "east":
        edge = round(room.cols * VALLEY_SHARE) - 1
        tip = min(c for c, ch in enumerate(line) if ch != VOID and c > 0)
    room.boss_spot = tile_center((edge + tip) // 2, middle)
    floor = [c for c in range(1, room.cols - 1)
             if all(layout[r][c] != VOID for r in range(room.rows))]
    room.after_portal_spot = tile_center((floor[0] + floor[-1]) // 2, middle)
    return room


def outcrop_room_layout(door_side, rng=random):
    """Ridico's room: BOSS_ROOM_SCALE times a normal room each way, its one
    door on `door_side` ("west"/"east"), and nothing but a long outcrop of
    cliff reaching from that door to OUTCROP_TIP_GAP tiles short of the far
    side, everything around it void (the gorge, right out through the
    walls). Its top and bottom edges each wander on their own around a
    profile that's wide by the door and at the far end, narrower in
    between, and rounded at its tip (see OUTCROP_*). Built for "west",
    mirrored for "east"."""
    cols, rows = GRID_COLS * BOSS_ROOM_SCALE, GRID_ROWS * BOSS_ROOM_SCALE
    grid = [[VOID] * cols for _ in range(rows)]
    middle = rows // 2
    tip = cols - 1 - OUTCROP_TIP_GAP            # The last column of floor
    half_most = (OUTCROP_MAX_WIDTH - 1) // 2
    phases = [rng.uniform(0, math.tau) for _ in range(4)]

    def wobble(c, a, b):                        # (Smooth: it drifts, a tile at a time)
        return OUTCROP_WOBBLE * (0.6 * math.sin(c * 0.31 + a) + 0.4 * math.sin(c * 0.83 + b))

    for c in range(1, tip + 1):
        t = (c - 1) / max(1, tip - 1)
        # Wide by the door, narrowing to the waist, widening again at the far end
        dip = math.sin(math.pi * t)
        end = OUTCROP_DOOR_HALF + (OUTCROP_END_HALF - OUTCROP_DOOR_HALF) * t
        base = end - (end - OUTCROP_WAIST_HALF) * dip
        up = base + wobble(c, phases[0], phases[1])
        down = base + wobble(c, phases[2], phases[3])
        d = c - (tip - OUTCROP_TIP_ROUND)
        if d > 0:                               # The rounded tip
            round_off = math.sqrt(max(0.0, 1 - (d / (OUTCROP_TIP_ROUND + 1)) ** 2))
            up, down = up * round_off, down * round_off
        if c <= 2:
            up, down = max(up, DOOR_WIDTH), max(down, DOOR_WIDTH)   # (The doorway stays open)
        up = max(1, min(half_most, round(up)))
        down = max(1, min(OUTCROP_MAX_WIDTH - 1 - up, round(down)))
        for r in range(max(1, middle - up), min(rows - 1, middle + down + 1)):
            grid[r][c] = FLOOR
    for _ in range(3):                          # No stray tiles sticking out on their own
        for r in range(1, rows - 1):
            for c in range(2, tip + 1):
                if grid[r][c] == FLOOR and sum(grid[r + dr][c + dc] == FLOOR for dc, dr in
                                               ((1, 0), (-1, 0), (0, 1), (0, -1))) < 2:
                    grid[r][c] = VOID
    for r in range(rows):                       # The door's wall, beside the floor
        if grid[r][1] == FLOOR or (0 < r < rows - 1 and FLOOR in (grid[r - 1][1], grid[r + 1][1])):
            grid[r][0] = WALL
    grid[middle][5] = PLAYER_SPAWN
    if door_side == "east":
        grid = [row[::-1] for row in grid]
    return ["".join(row) for row in grid]


def generate_outcrop_room(door_side, palette=None, rng=random):
    """Build Ridico's room with its one door on `door_side` ("west"/"east"):
    he waits OUTCROP_BOSS_IN tiles in from the outcrop's tip (boss_spot), and
    once he's beaten the portal opens there too (after_portal_spot)."""
    layout = outcrop_room_layout(door_side, rng)
    room = Room(OUTCROP_ROOM_NAME, layout, {door_side}, palette,
                open_sides=[door_side], any_size=True)
    hole = [tile_rect(c, r) for r, line in enumerate(layout)
            for c, ch in enumerate(line) if ch == VOID]
    room.hole_rect = hole[0].unionall(hole[1:])
    room.gorge = True
    middle = room.rows // 2
    tip = room.cols - 1 - OUTCROP_TIP_GAP
    if door_side == "west":
        boss_col, portal_col = tip - OUTCROP_BOSS_IN, room.cols // 2
    else:
        boss_col, portal_col = room.cols - 1 - (tip - OUTCROP_BOSS_IN), room.cols // 2
    room.boss_spot = tile_center(boss_col, middle)
    room.after_portal_spot = room.boss_spot     # (Where he stood, once he's beaten)
    room.__dict__.pop("_paths", None)   # (Its path runs to him: worked out again)
    room.image = room._render()         # (Again, now with its rock face and path)
    return room


_gorge_cache = {}


def gorge_surface(size):
    """The gorge far below Ridico's outcrop: a dark floor between shadowed
    walls, strewn with boulders and spires (lit a little on top), a stream
    winding along it, under drifting mist (cached)."""
    key = tuple(size)
    if key in _gorge_cache:
        return _gorge_cache[key]
    w, h = size
    surface = pygame.Surface(size)
    rng = random.Random(w * 31 + h * 7919)
    for y in range(h):                          # Darker toward the gorge's walls (top and bottom)
        t = abs(y - h / 2) / (h / 2)
        color = [round(a + (b - a) * t ** 1.6) for a, b in zip(GORGE_FLOOR, GORGE_DEEP)]
        pygame.draw.line(surface, color, (0, y), (w, y))
    phase = rng.uniform(0, math.tau)            # A stream along its length
    points = [(x, h / 2 + h * 0.16 * math.sin(phase + x / w * 5.0)) for x in range(-10, w + 11, 10)]
    pygame.draw.lines(surface, GORGE_STREAM, False, points, 7)
    pygame.draw.lines(surface, tuple(min(255, c + 16) for c in GORGE_STREAM), False, points, 2)
    for _ in range(w * h // 5000):              # Boulders and spires: rough, lit on top
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        r = rng.uniform(6, 22)
        color = rng.choice(GORGE_ROCKS)
        corners = rng.randint(5, 8)
        shape = [(x + math.cos(a) * r * rng.uniform(0.6, 1.1), y + math.sin(a) * r * rng.uniform(0.5, 0.9))
                 for a in sorted(rng.uniform(0, math.tau) for _ in range(corners))]
        pygame.draw.polygon(surface, tuple(max(0, c - 12) for c in color),
                            [(px + 2, py + 4) for px, py in shape])        # (Its shadow)
        pygame.draw.polygon(surface, color, shape)
        lit = [(px, py) for px, py in shape if py < y]
        if len(lit) >= 2:
            pygame.draw.lines(surface, tuple(min(255, c + 14) for c in color), False, lit, 2)
    mist = pygame.Surface(size, pygame.SRCALPHA)
    mist.fill((*GORGE_MIST, 34))
    for _ in range(22):                         # (Each bank blended on, not stamped)
        band = pygame.Rect(0, 0, rng.randint(160, 420), rng.randint(30, 70))
        patch = pygame.Surface(band.size, pygame.SRCALPHA)
        pygame.draw.ellipse(patch, (*GORGE_MIST, rng.randint(20, 45)), patch.get_rect())
        band.center = (round(rng.uniform(0, w)), round(rng.uniform(0, h)))
        mist.blit(patch, band)
    surface.blit(mist, (0, 0))
    _gorge_cache[key] = surface
    return surface


_valley_cache = {}


def valley_surface(size, side):
    """The valley seen from the clifftop (on the `side` away from the floor):
    the cliff's rock face dropping away from the edge, then far below dark
    grass and treetops with a river winding through, under mist that grows
    thicker the further out it is (cached)."""
    key = (tuple(size), side)
    if key in _valley_cache:
        return _valley_cache[key]
    w, h = size
    surface = pygame.Surface(size)
    surface.fill(VALLEY_FLOOR)
    rng = random.Random(w * 7919 + h * 31)
    face = round(w * 0.22)                      # The rock face's width, from the edge

    def from_edge(x):
        return x if side == "east" else w - 1 - x

    def at(distance):
        return distance if side == "east" else w - 1 - distance

    # Treetops: clumps of dark green, smaller and denser further out
    for _ in range(w * h // 260):
        d = rng.uniform(face, w)
        x, y = at(d), rng.uniform(0, h)
        scale = 1.2 - 0.6 * (d - face) / max(1, w - face)
        r = max(2, round(rng.uniform(5, 11) * scale))
        pygame.draw.circle(surface, rng.choice(VALLEY_TREES), (round(x), round(y)), r)
    # A river winding down the valley
    phase = rng.uniform(0, math.tau)
    middle = face + (w - face) * 0.55
    points = [(at(middle + (w - face) * 0.18 * math.sin(phase + y / h * 4.2)), y)
              for y in range(-10, h + 11, 10)]
    pygame.draw.lines(surface, VALLEY_RIVER, False, points, 9)
    pygame.draw.lines(surface, tuple(min(255, c + 18) for c in VALLEY_RIVER), False, points, 3)
    # The rock face: lighter at the lip, darkening as it drops, in strata
    for d in range(face):
        t = d / face
        color = [round(a + (b - a) * t ** 0.8) for a, b in zip(CLIFF_FACE, CLIFF_FACE_DARK)]
        if (d // 9) % 3 == 0:
            color = [round(c * 0.85) for c in color]
        x = at(d)
        pygame.draw.line(surface, color, (x, 0), (x, h))
    for _ in range(h // 6):                     # Cracks and ledges in the face
        d = rng.uniform(0, face * 0.9)
        y = rng.uniform(0, h)
        length = rng.uniform(8, 26)
        pygame.draw.line(surface, CLIFF_FACE_DARK, (at(d), y), (at(min(face, d + length)), y + rng.uniform(-3, 3)))
    # The cliff's shadow falling onto the valley floor at its foot
    shadow = pygame.Surface(size, pygame.SRCALPHA)
    for d in range(face, min(w, face + 40)):
        alpha = round(120 * (1 - (d - face) / 40))
        pygame.draw.line(shadow, (0, 0, 0, alpha), (at(d), 0), (at(d), h))
    # Mist: thicker toward the far side, in soft drifting bands
    for d in range(face, w):
        t = (d - face) / max(1, w - face)
        alpha = round(20 + 70 * t)
        pygame.draw.line(shadow, (*VALLEY_MIST, alpha), (at(d), 0), (at(d), h))
    surface.blit(shadow, (0, 0))
    for _ in range(14):                         # (Each patch blended on, not stamped)
        band = pygame.Rect(0, 0, rng.randint(80, 220), rng.randint(18, 40))
        patch = pygame.Surface(band.size, pygame.SRCALPHA)
        pygame.draw.ellipse(patch, (*VALLEY_MIST, rng.randint(25, 55)), patch.get_rect())
        band.center = (round(at(rng.uniform(face, w))), round(rng.uniform(0, h)))
        surface.blit(patch, band)
    _valley_cache[key] = surface
    return surface


def demon_room_layout(door_side, rng=random):
    """The demon room: BOSS_ROOM_SCALE times a normal room each way, walled,
    its one door on `door_side` ("west"/"east") and everything past a
    wandering edge on the other side a chasm (void), right out through the
    walls."""
    cols, rows = GRID_COLS * BOSS_ROOM_SCALE, GRID_ROWS * BOSS_ROOM_SCALE
    grid = [[FLOOR] * cols for _ in range(rows)]
    for r in range(rows):
        grid[r][0] = grid[r][cols - 1] = WALL
    for c in range(cols):
        grid[0][c] = grid[rows - 1][c] = WALL
    depth = round(cols * DEMON_CHASM_SHARE)     # Columns of chasm, on average
    offset = 0
    for r in range(rows):
        offset = max(-DEMON_CHASM_WOBBLE,
                     min(DEMON_CHASM_WOBBLE, offset + rng.choice((-1, 0, 0, 1))))
        width = depth + offset
        cut = range(cols - width, cols) if door_side == "west" else range(width)
        for c in cut:
            grid[r][c] = VOID
    spawn = (5, rows // 2) if door_side == "west" else (cols - 6, rows // 2)
    grid[spawn[1]][spawn[0]] = PLAYER_SPAWN
    return ["".join(row) for row in grid]


def generate_demon_room(door_side, palette=None, rng=random):
    """Build Demon Lord Sail's room with its one door on `door_side`
    ("west"/"east"); the chasm is on the other side."""
    layout = demon_room_layout(door_side, rng)
    room = Room(DEMON_ROOM_NAME, layout, {door_side}, palette,
                open_sides=[door_side], any_size=True)
    hole = [tile_rect(c, r) for r, line in enumerate(layout)
            for c, ch in enumerate(line) if ch == VOID]
    room.hole_rect = hole[0].unionall(hole[1:])
    room.chasm_side = OPPOSITE[door_side]
    # Sail rises in the middle of the chasm; the portal (once he's beaten)
    # opens in the middle of the floor
    room.boss_spot = room.hole_rect.center
    floor = [c for c in range(1, room.cols - 1)
             if all(layout[r][c] != VOID for r in range(room.rows))]
    room.after_portal_spot = tile_center((floor[0] + floor[-1]) // 2, room.rows // 2)
    return room


_fall_cache = {}


def fall_gradient(size):
    """FALL_GRADIENT top to bottom over `size` (cached)."""
    key = ("gradient", tuple(size))
    if key not in _fall_cache:
        w, h = size
        surface = pygame.Surface(size)
        top, bottom = FALL_GRADIENT
        for y in range(h):
            t = (y / max(1, h - 1)) ** 1.6         # Dark for longer, red near the bottom
            surface.fill([round(a + (b - a) * t) for a, b in zip(top, bottom)], (0, y, w, 1))
        _fall_cache[key] = surface
    return _fall_cache[key]


def fall_rocks(size):
    """The rocks streaming past the fall arena: (x, starting y, speed,
    image) each, made once (rough polygons, lit red from below)."""
    key = ("rocks", tuple(size))
    if key not in _fall_cache:
        rng = random.Random(4242)
        rocks = []
        low, high = FALL_ROCK_SIZE
        for _ in range(FALL_ROCKS):
            near = rng.random() ** 2                # Mostly small, far-off ones
            across = round(low + (high - low) * near)
            speed = FALL_ROCK_SPEED[0] + (FALL_ROCK_SPEED[1] - FALL_ROCK_SPEED[0]) * near
            points = []
            sides = rng.randint(5, 8)
            for i in range(sides):
                angle = 2 * math.pi * i / sides + rng.uniform(-0.3, 0.3)
                radius = across / 2 * rng.uniform(0.65, 1.0)
                points.append((across / 2 + 1 + math.cos(angle) * radius,
                               across * 0.6 + 1 + math.sin(angle) * radius * 1.15))
            image = pygame.Surface((across + 3, round(across * 1.25) + 3), pygame.SRCALPHA)
            shade = 0.5 + 0.5 * near                # Far ones fade into the dark
            pygame.draw.polygon(image, [round(c * shade) for c in FALL_ROCK_COLOR], points)
            lower = [p for p in points if p[1] >= across * 0.6]
            if len(lower) >= 2:
                pygame.draw.lines(image, [round(c * shade) for c in FALL_ROCK_RIM], False,
                                  sorted(lower), max(1, across // 12))
            rocks.append((rng.uniform(0, size[0]), rng.uniform(0, size[1] + 2 * high),
                          speed, image))
        _fall_cache[key] = rocks
    return _fall_cache[key]


def fall_arena_layout(rng=random):
    """The fall arena: FALL_ARENA_SIZE rooms big, all void but a big,
    rough oval platform (floor; its edge wanders at random), slid sideways
    so its left tip just reaches Sail (FALL_PLATFORM_LEFT_COL), with the
    player spawn marker in its middle."""
    cols, rows = GRID_COLS * FALL_ARENA_SIZE[0], GRID_ROWS * FALL_ARENA_SIZE[1]
    cx, cy = FALL_PLATFORM_CENTER
    rx, ry = FALL_PLATFORM_RADII
    # Its edge wanders in and out: a few waves around it, at random
    waves = [(rng.randint(2, 6), rng.uniform(0, 2 * math.pi), rng.uniform(0.4, 1.0))
             for _ in range(4)]
    total = sum(w for _, _, w in waves)
    oval = [[VOID] * cols for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            x, y = (c - cx) / rx, (r - cy) / ry
            angle = math.atan2(y, x)
            edge = 1 + FALL_PLATFORM_ROUGHNESS * sum(
                w * math.sin(n * angle + phase) for n, phase, w in waves) / total
            if x * x + y * y <= edge * edge:
                oval[r][c] = FLOOR
    # Slide it so its left tip beside Sail's body is at FALL_PLATFORM_LEFT_COL
    low, high = FALL_PLATFORM_REACH_ROWS
    left = min(c for r in range(low, high + 1) for c in range(cols) if oval[r][c] == FLOOR)
    shift = FALL_PLATFORM_LEFT_COL - left
    grid = [[VOID] * cols for _ in range(rows)]
    for r in range(1, rows - 1):                # (A tile of void all round the arena's edge)
        for c in range(1, cols - 1):
            if 0 <= c - shift < cols:
                grid[r][c] = oval[r][c - shift]
    cx += shift
    grid[cy][cx] = PLAYER_SPAWN
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if (dr or dc) and grid[cy + dr][cx + dc] == VOID:
                grid[cy + dr][cx + dc] = FLOOR
    return ["".join(row) for row in grid]


def underside_strip(depth):
    """The rock hanging under one column of a platform, `depth` pixels
    deep: a shadow under the lip, then shading darker downward (cached)."""
    key = ("strip", depth)
    if key not in _fall_cache:
        top, bottom = FALL_ROCK_FACE
        strip = pygame.Surface((TILE_SIZE, depth))
        for i in range(depth):
            t = i / max(1, depth - 1)
            color = [round(a + (b - a) * t) for a, b in zip(top, bottom)]
            if i < 4:
                color = [round(c * 0.6) for c in color]
            strip.fill(color, (0, i, TILE_SIZE, 1))
        _fall_cache[key] = strip
    return _fall_cache[key]


def generate_fall_arena(palette=None, rng=random, sail_side="west"):
    """Build the fall arena (Sail's true form): no doors, the falling
    background behind it (draw_falling). Sail is at its `sail_side` end
    ("west"/"east"; the side his chasm was on in his room), the platform
    toward the other: built for "west", mirrored for "east"."""
    layout = fall_arena_layout(rng)
    if sail_side == "east":
        layout = [line[::-1] for line in layout]
    room = Room(FALL_ARENA_NAME, layout, set(), palette, open_sides=[], any_size=True)
    room.sail_side = sail_side
    room.falling = True
    room.image = room._render()         # (Again, now with the rock under the platform)
    room.after_portal_spot = room.spawn_point
    return room


def lucian_room_layout(door_side):
    """Lucian's room: BOSS_ROOM_SCALE times a normal room each way, walled,
    its one door on `door_side` ("west"/"east"), with four COLUMN_SIZE-tile
    columns set COLUMN_OFFSET tiles out from its middle each way (the
    corners of a square around him), and the player's spawn by the door."""
    cols, rows = GRID_COLS * BOSS_ROOM_SCALE, GRID_ROWS * BOSS_ROOM_SCALE
    grid = [[FLOOR] * cols for _ in range(rows)]
    for r in range(rows):
        grid[r][0] = grid[r][cols - 1] = WALL
    for c in range(cols):
        grid[0][c] = grid[rows - 1][c] = WALL
    middle_c, middle_r = cols // 2, rows // 2       # (The tile just past the middle)
    for dc in (-1, 1):
        for dr in (-1, 1):
            left = middle_c + dc * COLUMN_OFFSET - COLUMN_SIZE // 2
            top = middle_r + dr * COLUMN_OFFSET - COLUMN_SIZE // 2
            for c in range(left, left + COLUMN_SIZE):
                for r in range(top, top + COLUMN_SIZE):
                    grid[r][c] = WALL
    spawn = (5, rows // 2) if door_side == "west" else (cols - 6, rows // 2)
    grid[spawn[1]][spawn[0]] = PLAYER_SPAWN
    return ["".join(row) for row in grid]


SCOURGE_ROOM_NAME = "Sunken Basin"
SCOURGE_ISLAND_RADII = (9, 6)   # Tiles: the island's ellipse (across, down)...
SCOURGE_ISLAND_WOBBLE = 0.12        # ...its shore wandering in and out this much
SCOURGE_LANDING = 3                 # Tiles of land in from the door...
SCOURGE_LANDING_HALF = 3            # ...and this many above and below its middle
SCOURGE_BRIDGE_HALF = 1             # The bridge: this many tiles either side of the middle


def scourge_room_layout(door_side, rng=random):
    """The Aquatic Scourge's room: BOSS_ROOM_SCALE times a normal room each
    way, all deep water inside its walls but for a little landing inside its
    one door (on `door_side`, "west"/"east"), a bridge running from it to a
    large island in the middle (its shore uneven), and the player's spawn on
    the landing. Returns (layout, the island's tiles, the bridge's tiles)."""
    cols, rows = GRID_COLS * BOSS_ROOM_SCALE, GRID_ROWS * BOSS_ROOM_SCALE
    grid = [[DEEP_WATER] * cols for _ in range(rows)]
    for r in range(rows):
        grid[r][0] = grid[r][cols - 1] = WALL
    for c in range(cols):
        grid[0][c] = grid[rows - 1][c] = WALL
    mid_c, mid_r = cols / 2 - 0.5, rows / 2 - 0.5
    rx, ry = SCOURGE_ISLAND_RADII
    bumps = [(rng.uniform(0, math.tau), rng.uniform(0.4, 1.0)) for _ in range(3)]
    island = set()
    for r in range(1, rows - 1):
        for c in range(1, cols - 1):
            dx, dy = (c - mid_c) / rx, (r - mid_r) / ry
            angle = math.atan2(dy, dx)
            edge = 1 + SCOURGE_ISLAND_WOBBLE * sum(w * math.sin(angle * (k + 2) + p)
                                                   for k, (p, w) in enumerate(bumps)) / 2
            if dx * dx + dy * dy <= edge * edge:
                island.add((c, r))
                grid[r][c] = FLOOR
    middle = rows // 2
    landing = range(1, 1 + SCOURGE_LANDING)
    for c in landing:
        for r in range(middle - SCOURGE_LANDING_HALF, middle + SCOURGE_LANDING_HALF + 1):
            grid[r][c] = FLOOR
    bridge = set()
    for r in range(middle - SCOURGE_BRIDGE_HALF, middle + SCOURGE_BRIDGE_HALF + 1):
        c = 1 + SCOURGE_LANDING
        while grid[r][c] == DEEP_WATER:
            grid[r][c] = FLOOR
            bridge.add((c, r))
            c += 1
    grid[middle][2] = PLAYER_SPAWN
    if door_side == "east":
        grid = [row[::-1] for row in grid]
        island = {(cols - 1 - c, r) for c, r in island}
        bridge = {(cols - 1 - c, r) for c, r in bridge}
    return ["".join(row) for row in grid], island, bridge


def generate_scourge_room(door_side, palette=None, rng=random):
    """Build the Aquatic Scourge's room (the Sea's boss room) with its one
    door on `door_side` ("west"/"east"). Reaching the island brings the
    bridge down behind the player and the Scourge up (Main.py); once it's
    beaten the portal opens in the island's middle (after_portal_spot)."""
    layout, island, bridge = scourge_room_layout(door_side, rng)
    room = Room(SCOURGE_ROOM_NAME, layout, {door_side}, palette,
                open_sides=[door_side], any_size=True)
    room.island_tiles = island
    room.bridge_tiles = set(bridge)
    room.boss_spot = room.rect.center
    room.after_portal_spot = room.rect.center
    return room


def enlarge_room(room, pad_cols, pad_rows):
    """Grow `room` by `pad_cols` tiles on its left and right and `pad_rows`
    on its top and bottom (so it stays centered where it was): all floor
    inside a wall round its edge, with no doorways (the Devourer's arena,
    once it's shattered: the way out is the portal). Everything in it must
    be moved by (pad_cols, pad_rows) tiles to stay put (Main.enlarge_arena)."""
    T = TILE_SIZE
    room.cols += 2 * pad_cols
    room.rows += 2 * pad_rows
    cols, rows = room.cols, room.rows
    room.grid = [[WALL if c in (0, cols - 1) or r in (0, rows - 1) else FLOOR for c in range(cols)]
                 for r in range(rows)]
    room.walls = [tile_rect(c, r) for r in range(rows) for c in range(cols) if room.grid[r][c] == WALL]
    room.wall_rects = list(room.walls)
    room.doors = set()
    room.door_rects = {}
    room.locked_walls = list(room.walls)
    room.water = set()
    room.size = (cols * T, rows * T)
    room.rect = pygame.Rect((0, 0), room.size)
    room.origin = (room.origin[0] - pad_cols * T, room.origin[1] - pad_rows * T)
    room._image = None
    shift = (pad_cols * T, pad_rows * T)
    for name in ("boss_spot", "after_portal_spot", "spawn_point", "portal_spot"):
        spot = getattr(room, name, None)
        if spot is not None:
            setattr(room, name, (spot[0] + shift[0], spot[1] + shift[1]))


def devourer_room_layout(door_side):
    """The Devourer's room: BOSS_ROOM_SCALE times a normal room each way,
    walled all round, nothing inside, its one door on `door_side`
    ("west"/"east"), and the player's spawn by the door."""
    cols, rows = GRID_COLS * BOSS_ROOM_SCALE, GRID_ROWS * BOSS_ROOM_SCALE
    grid = [[WALL if c in (0, cols - 1) or r in (0, rows - 1) else FLOOR for c in range(cols)]
            for r in range(rows)]
    spawn = (5, rows // 2) if door_side == "west" else (cols - 6, rows // 2)
    grid[spawn[1]][spawn[0]] = PLAYER_SPAWN
    return ["".join(row) for row in grid]


def generate_devourer_room(door_side, palette=None):
    """Build the Devourer of Gods' room (Heaven's boss room) with its one
    door on `door_side`. The summoning circle (and later the rift) is in
    its middle (boss_spot; Main draws them), where the portal opens once
    he's beaten."""
    room = Room(DEVOURER_ROOM_NAME, devourer_room_layout(door_side), {door_side}, palette,
                open_sides=[door_side], any_size=True)
    room.boss_spot = room.rect.center
    room.after_portal_spot = room.rect.center
    room.summon_circle = True           # (Until it bursts into the rift)
    room.rift_open = 0.0                # The rift: 0 (none) to 1 (wide open)
    return room


VOID_BOSS_ROOM_NAME = "Unfinished"


def generate_void_boss_room(door_side, palette=None):
    """Build the ??? floor's boss room (in its portal room's place): the
    Devourer's room's shape (huge, open, walled all round, one door on
    `door_side`), the player's glitched double (Enemy.GlitchDouble) standing
    in its middle (boss_spot), where the portal opens once it's beaten."""
    room = Room(VOID_BOSS_ROOM_NAME, devourer_room_layout(door_side), {door_side}, palette,
                open_sides=[door_side], any_size=True)
    room.boss_spot = room.rect.center
    room.after_portal_spot = room.rect.center
    return room


def plague_room_layout(door_side):
    """The Plague Doctor's laboratory: BOSS_ROOM_SCALE times a normal room
    each way, walled all round, its one door on `door_side` ("west"/"east"),
    the player's spawn by the door, and at the far end, against the far wall
    and halfway down it, the great vat's footprint (PLAGUE_VAT_TILES: solid)."""
    cols, rows = GRID_COLS * BOSS_ROOM_SCALE, GRID_ROWS * BOSS_ROOM_SCALE
    grid = [[WALL if c in (0, cols - 1) or r in (0, rows - 1) else FLOOR for c in range(cols)]
            for r in range(rows)]
    for c, r in plague_vat_tiles(door_side, cols, rows):
        grid[r][c] = WALL
    spawn = (5, rows // 2) if door_side == "west" else (cols - 6, rows // 2)
    grid[spawn[1]][spawn[0]] = PLAYER_SPAWN
    return ["".join(row) for row in grid]


def plague_vat_tiles(door_side, cols, rows):
    """The great vat's tiles: PLAGUE_VAT_TILES (across, down) against the
    wall opposite `door_side`, centered down it."""
    width, height = PLAGUE_VAT_TILES
    left = cols - 1 - width if door_side == "west" else 1
    top = rows // 2 - height // 2 - 1
    return [(c, r) for c in range(left, left + width) for r in range(top, top + height)]


def generate_plague_room(door_side, palette=None):
    """Build the Plague Doctor's laboratory (the Lab's boss room) with its one
    door on `door_side`. The great vat (great_vat: its rect) stands at the far
    end; he stands before it (boss_spot: his feet), his back to the room.
    The portal opens in the middle once he's beaten."""
    layout = plague_room_layout(door_side)
    room = Room(PLAGUE_ROOM_NAME, layout, {door_side}, palette, open_sides=[door_side], any_size=True)
    tiles = plague_vat_tiles(door_side, room.cols, room.rows)
    left = min(c for c, _ in tiles) * TILE_SIZE
    top = min(r for _, r in tiles) * TILE_SIZE
    room.great_vat = pygame.Rect(left, top, PLAGUE_VAT_TILES[0] * TILE_SIZE, PLAGUE_VAT_TILES[1] * TILE_SIZE)
    room.vat_side = "east" if door_side == "west" else "west"      # (Which way he faces it)
    room._image = None                  # (Drawn again, with the vat: see _render)
    step = -1 if room.vat_side == "east" else 1
    edge = room.great_vat.left if room.vat_side == "east" else room.great_vat.right
    room.boss_spot = (edge + step * round(PLAGUE_STAND * TILE_SIZE),
                      room.great_vat.bottom - TILE_SIZE)
    room.after_portal_spot = room.rect.center
    return room


def generate_lucian_room(door_side, palette=None):
    """Build Lucian's room (the Library's boss room) with its one door on
    `door_side` ("west"/"east"). He stands in its middle (boss_spot), where
    the portal opens once he's beaten."""
    room = Room(LUCIAN_ROOM_NAME, lucian_room_layout(door_side), {door_side}, palette,
                open_sides=[door_side], any_size=True)
    room.columns = True
    room.image = room._render()         # (Again, now with its columns' footprints)
    room.overhead = room.column_overhead()      # ...and the columns rising from them
    room.boss_spot = room.rect.center
    room.after_portal_spot = room.rect.center
    return room


def generate_portal_room(doors, palette=None):
    """Build the portal room: open floor, four pillars, and the portal in
    the middle (portal_spot). No enemies."""
    room = Room(PORTAL_ROOM_NAME, PORTAL_LAYOUT, doors, palette)
    room.portal_spot = room.spawn_point
    return room


# --------------------------------------------------------------------------- #
# Glitching walls (the ??? biome: a palette with "glitch")
# --------------------------------------------------------------------------- #
GLITCH_STEP_MS = 70             # The glitches change this often (milliseconds)...
GLITCH_SHARE = 0.10             # ...this share of the walls on screen glitching at once
GLITCH_COLORS = ((255, 40, 200), (40, 235, 255), (235, 235, 245), (70, 255, 130), (150, 60, 255))
GLITCH_STATIC = ((22, 22, 28), (36, 36, 46), (52, 52, 66), (48, 20, 66), (18, 52, 66), (80, 80, 96))


def draw_glitch_wall(surface, rect, col, row, base, top=False):
    """A wall tile's still image: near-black, with ragged bands of dark
    static across it (the same every time for the same tile)."""
    surface.fill(base, rect)
    rng = random.Random(col * 92821 + row * 68917)
    for _ in range(rng.randint(3, 7)):
        h = rng.randint(1, 4)
        y = rect.y + rng.randrange(TILE_SIZE - h + 1)
        x = rect.x + rng.randrange(TILE_SIZE)
        w = rng.randint(6, 30)
        surface.fill(rng.choice(GLITCH_STATIC), (x, y, min(w, rect.right - x), h))
    for _ in range(rng.randint(2, 6)):          # A few stuck pixels
        s = rng.choice((1, 2, 2, 3))
        surface.fill(rng.choice(GLITCH_STATIC[2:]),
                     (rect.x + rng.randrange(TILE_SIZE - s), rect.y + rng.randrange(TILE_SIZE - s), s, s))
    if top:
        surface.fill((34, 24, 46), (rect.x, rect.y, TILE_SIZE, 2))


def draw_glitches(surface, room, view):
    """This moment's glitches over the walls on screen: strips of the wall
    torn sideways, bars of bright color, bursts of static; a different
    handful every GLITCH_STEP_MS."""
    tiles = room.glitch_tiles()
    visible = [t for t in tiles if view.colliderect(tile_rect(*t))]
    if not visible:
        return
    step = pygame.time.get_ticks() // GLITCH_STEP_MS
    rng = random.Random(step * 7919 + len(tiles))
    for _ in range(max(1, round(len(visible) * GLITCH_SHARE))):
        rect = tile_rect(*rng.choice(visible))
        kind = rng.random()
        if kind < 0.45:                         # A strip torn sideways
            h = rng.randint(2, 10)
            strip = pygame.Rect(rect.x - TILE_SIZE * rng.randint(0, 1), rect.y + rng.randrange(TILE_SIZE - h),
                                TILE_SIZE * rng.randint(1, 3), h).clip(room.rect)
            shift = rng.choice((-1, 1)) * rng.randint(4, 18)
            surface.blit(room.image, (strip.x + shift, strip.y),
                         area=strip.move(-room.rect.x, -room.rect.y))
            if rng.random() < 0.5:              # (Its edge split into color)
                surface.fill(rng.choice(GLITCH_COLORS), (strip.x + shift, strip.y, 2, strip.height))
        elif kind < 0.75:                       # A bar of color
            h = rng.randint(1, 3)
            w = rng.randint(8, TILE_SIZE + 24)
            surface.fill(rng.choice(GLITCH_COLORS),
                         (rect.x + rng.randint(-8, TILE_SIZE - 8), rect.y + rng.randrange(TILE_SIZE - h), w, h))
        else:                                   # A burst of static
            for _ in range(rng.randint(8, 18)):
                s = rng.choice((2, 2, 3, 4))
                shade = rng.randint(30, 210)
                surface.fill((shade, shade, shade + rng.randint(0, 30) if shade < 225 else shade),
                             (rect.x + rng.randrange(TILE_SIZE - s), rect.y + rng.randrange(TILE_SIZE - s), s, s))
    if rng.random() < 0.06:                     # Now and then, a tear right across the view
        h = rng.randint(3, 12)
        band = pygame.Rect(view.x, view.y + rng.randrange(max(1, view.height - h)), view.width, h).clip(room.rect)
        surface.blit(room.image, (band.x + rng.choice((-1, 1)) * rng.randint(6, 22), band.y),
                     area=band.move(-room.rect.x, -room.rect.y))


# --------------------------------------------------------------------------- #
# Generation: the hidden ??? portal room, the start room, water pockets and
# the outdoor bridge hallways
# --------------------------------------------------------------------------- #
def generate_void_portal_room(doors, palette=None):
    """The room behind the start room's hidden door (Main.open_secret_door):
    a portal room drawn in the ??? biome's colors, its portal black
    (void_portal), leading to the ??? floor."""
    room = generate_portal_room(doors, palette)
    room.void_portal = True
    return room


def generate_start_room(doors=(), palette=None):
    """Build the starting room (never picked at random, no enemy spawns)."""
    return Room(START_LAYOUT_NAME, START_LAYOUT, doors, palette)


def generate_water(layout, rng=random, pockets=WATER_POCKETS,
                   size=WATER_POCKET_SIZE):
    """
    Pick tiles for a few blob-shaped water pockets on a layout's floor.
    Doorway approach tiles and the area around the player spawn stay dry.
    Returns a set of (col, row).
    """
    dry = {t for tiles in APPROACH_TILES.values() for t in tiles}
    for r, line in enumerate(layout):
        for c, ch in enumerate(line):
            if ch == PLAYER_SPAWN:
                dry |= {(c + dc, r + dr) for dc in (-1, 0, 1) for dr in (-1, 0, 1)}
    floor = {(c, r) for r, line in enumerate(layout) for c, ch in enumerate(line)
             if ch in (FLOOR, ENEMY_SPAWN) and (c, r) not in dry}

    water = set()
    for _ in range(rng.randint(*pockets)):
        seeds = sorted(floor - water)
        if not seeds:
            break
        blob = {rng.choice(seeds)}
        edge = list(blob)
        target = rng.randint(*size)
        while len(blob) < target and edge:
            c, r = rng.choice(edge)
            grow = [n for n in ((c + 1, r), (c - 1, r), (c, r + 1), (c, r - 1))
                    if n in floor and n not in blob]
            if not grow:
                edge.remove((c, r))
                continue
            nxt = rng.choice(grow)
            blob.add(nxt)
            edge.append(nxt)
        water |= blob
    return water


def hallway_layout(east_west, long=False):
    """A bridge three tiles wide running between two opposite doorways, with
    void (open air) everywhere else. A long bridge is LONG_BRIDGE_SCALE times
    the usual length (wider for east-west, taller for north-south), less one
    tile for each shared wall between the screens it spans, so it covers
    exactly that many grid cells (see Dungeon.layout_world)."""
    span = LONG_BRIDGE_SCALE if long else 1
    cols = GRID_COLS * span - (span - 1) if east_west else GRID_COLS
    rows = GRID_ROWS * span - (span - 1) if not east_west else GRID_ROWS
    door_cols, door_rows = door_lines(cols, rows)
    grid = [[VOID] * cols for _ in range(rows)]
    if east_west:
        for r in door_rows:
            for c in range(1, cols - 1):
                grid[r][c] = FLOOR
    else:
        for c in door_cols:
            for r in range(1, rows - 1):
                grid[r][c] = FLOOR
    grid[rows // 2][cols // 2] = PLAYER_SPAWN
    return ["".join(row) for row in grid]


def generate_hallway(doors, palette=None, long=False):
    """Build an outdoor bridge hallway. `doors` must be two opposite sides:
    {"east", "west"} or {"north", "south"}. A long one runs twice as far, and
    the view scrolls along it."""
    doors = set(doors)
    if doors not in ({"east", "west"}, {"north", "south"}):
        raise ValueError(f"A hallway needs two opposite doors, got {sorted(doors)}")
    return Room(HALLWAY_NAME, hallway_layout("east" in doors, long), doors, palette,
                outdoor=True)
