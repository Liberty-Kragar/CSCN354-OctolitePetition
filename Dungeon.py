"""
Dungeon.py - Builds the whole dungeon when the game starts and tracks which
room the player is in.

Rooms sit on a grid of (x, y) coordinates. The starting room is at (0, 0);
going through a room's east door leads to (x + 1, y), north to (x, y - 1),
and so on (through a long bridge, two cells on: see through()). Every room is
made up front and kept for the whole run, so walking back through a door
always returns the player to the same room.

The whole floor is also one world (see layout_world): every room has an
`origin`, where its top-left corner sits in floor pixels, so rooms that share
a door share the wall between them: they overlap by one tile, so one room's
edge wall is the other's, and their doorways are the same tiles. A grid cell
is one screen (a normal room), and neighboring cells overlap by that tile.
Rooms bigger than a screen cover more cells, and those cells are reserved so
nothing else is placed there: a long bridge covers two cells in a row
(`extensions` maps its second cell to it; it's two screens long less the
shared tile, so it fits exactly), a boss room two each way.

The dungeon is:
    - One starting room using Room.START_LAYOUT: no enemy spawns and exactly
      one exit. It does not count toward the room total.
    - ROOMS_BY_TIER other rooms (more each tier, and leaning toward the top
      of the range on a tier's later floors: room_range), using random
      layouts from Room.LAYOUTS, all reachable from the starting room. Every
      special room, the shop, trap and reward rooms, the portal room and
      each Arena are among them (an Arena standing in for several), so the
      floor never has more than the range's top; bridges, the start and the
      boss's own room don't count.
    - Biome extras (see Biome.FEATURES):
        water_chance    -- each normal room may get pockets of slowing water
        hallway_chance  -- a new connection may become room -> outdoor bridge
                           hallway -> room. Hallways sit on the grid like
                           rooms, have exactly two opposite doors, no
                           enemies, and don't count toward the room total.
                           The cells either side of a bridge (above and
                           below an east-west one, left and right of a
                           north-south one) are kept empty (`bridge_flanks`):
                           a bridge stands out over open air, and only the
                           rooms at its ends show their walls over it.
        dark_chance     -- each normal room may be dark (room.dark = True)
        min_hallways    -- at least this many bridge hallways (the map is
                           re-planned until there are)
        long_hallway_chance -- each bridge may be twice as long as a room,
                           covering two cells (decided while planning, so
                           the room beyond lands three cells away)
        miniboss_chance -- one long east-west bridge may hold the miniboss
        boss_room       -- the floor's boss room: off the room farthest from
                           the start, through a long bridge, a room twice as
                           big each way (centered on the bridge) with only
                           that one door. On the grid it takes one coord, but
                           the cells its full size would cover are kept empty
                           so nothing sits where it would be
        trap rooms      -- (every biome) TRAP_ROOMS_BY_TIER normal rooms
                           become trap rooms: their trap's own layout (see
                           Room.TRAP_LAYOUTS), no enemies, and a trap (see
                           Traps.py); waiting it out earns a chest
        reward rooms    -- (every biome) REWARD_ROOMS_PER_DUNGEON other normal
                           rooms give a reward chest (gold or a weapon) when
                           their enemies are cleared
        shop room       -- (every biome but ???) SHOP_CHANCE of dungeons have one shop
                           room: a normal room with no west or east door (or
                           neither) becomes the merchant's room, his booth
                           against that wall (see Shop.py). Its stock is
                           picked now and kept for the whole dungeon
        portal room     -- (every floor but the Castle's last, where the boss
                           room is the way on) one room becomes the "Portal
                           Chamber", its portal leading on to a new dungeon:
                           the normal room farthest from the start, a dead
                           end if there is one (see Room.generate_portal_room).
                           On a biome's last floor its boss's big room
                           usually takes its place (below)
        guardian_room   -- True (the Graveyard's last floor): the Guardian of
                           the Tainted Flame's cliff room ("Tainted Overlook",
                           see Room.generate_cliff_room) always takes the
                           portal room's place, placed like Sail's room
                           (below); beating the Guardian opens the portal on.
                           lucian_room, ridico_room, scourge_room,
                           devourer_room, plague_room and void_room do the
                           same for the other biomes' bosses (`big_boss`;
                           the rooms are made in _build)
        demon_room_chance -- the portal room may instead be Demon Lord
                           Sail's room ("Fallen Abyss", see
                           Room.generate_demon_room): twice as big each way,
                           its one door on its west or east side. It goes
                           where the portal room would (the farthest dead
                           end) if that room's door faces west or east and
                           the cells its full size would cover are free;
                           otherwise it's added off the farthest room it
                           fits beside. Beating Sail opens the portal on
        sea_room_chance -- one room may be the sea room: a normal room with
                           no door on its west or east side and at least two
                           doors becomes the "Drowned Hall" (deep water on
                           that side), where the Scourge of the Sea waits
        duel_room_chance -- one room may be the duel room: a normal room
                           with no north door becomes the "Swordmaster's
                           Hall" (a raised platform against its north
                           wall), where Swordmaster Comatus waits
        special rooms   -- the sea and duel rooms are two of SPECIAL_KINDS:
                           each floor gets SPECIAL_ROOMS_BY_TIER of the kinds
                           it can have (_choose_specials; see SpecialRooms.py)
        arena_chance   -- the floor may have an Arena (see Arena.py; on the
                           third tier, ARENA_TWO_CHANCE of those floors have
                           two, apart from each other): a
                           room two cells big each way, lined up on the
                           grid (its anchor, `arena_coord`, the top-left
                           cell; the other three in `extensions`), in place
                           of Arena.ROOMS_REPLACED normal rooms. It can have
                           a doorway on each cell's outer walls, eight in
                           all ("north:0", "north:1"...: Room.door_side),
                           each linked (`links`) to the room beyond, and
                           that room's door back into it to the right one
                           (`arena_entries`, see entry_door)

Usage:
    import Dungeon
    dungeon = Dungeon.Dungeon()
    room = dungeon.current_room
    room, entry_side = dungeon.go_through("east")
    player_pos = room.entry_point(entry_side)
"""

import random

import pygame

import Arena
import Room
import Shop
import SpecialRooms

# The full bosses (not minibosses), by their rooms' `miniboss` id: each is
# marked on the debug map as a boss room (MAP_SYMBOLS["boss"]).
BOSS_ROOMS = ("angel", "sail", "guardian", "lucian", "ridico", "devourer", "plague_doctor",
              "glitch_double")
# Debug boss-only floors (Dungeon(boss_only=...), Main's F3 boss menu and
# DEBUG_BOSS_TESTS): boss id -> the method planning that floor's map.
BOSS_ONLY_LAYOUTS = {
    "angel": "_plan_boss_only",     # Start room -> long bridge -> the angel's room
    "sail": "_plan_sail_only",      # Start room -> Sail's room
    "guardian": "_plan_guardian_only",  # Start room -> the Guardian's cliff room
    "lucian": "_plan_lucian_only",  # Start room -> Lucian's room
    "ridico": "_plan_ridico_only",  # Start room -> Ridico's cliff outcrop
    "scourge": "_plan_scourge_only",    # Start room -> the Aquatic Scourge's room
    "devourer": "_plan_devourer_only",  # Start room -> the Devourer of Gods' room
    "plague_doctor": "_plan_plague_only",   # Start room -> the Plague Doctor's laboratory
    "glitch_double": "_plan_glitch_only",   # Start room -> the ??? floor's boss room
}

ARENA_CELLS = ((0, 0), (1, 0), (0, 1), (1, 1))     # The Arena's cells, from its anchor

# How far one step through a door moves you on the dungeon grid.
SIDE_OFFSETS = {
    "north": (0, -1),
    "south": (0, 1),
    "east":  (1, 0),
    "west":  (-1, 0),
}

# Rooms besides the starting room (and bridges, and a boss's own room), by
# the floor's tier: (fewest, most). On a tier's first floor any number in the
# range; on its last, only the top half (room_range): floors grow as you go.
ROOMS_BY_TIER = {1: (8, 12), 2: (14, 20), 3: (22, 30)}
MIN_ROOMS, MAX_ROOMS = ROOMS_BY_TIER[1]     # (Without a tier given)

# Chance (0-100) that two rooms sitting next to each other on the map, but not
# already joined, get a door between them: each such pair that rolls under it
# is joined, turning dead ends into loops and shortcuts. The starting room and
# bridges never get extra doors (rooms beside an Arena roll for a doorway into
# it the same way).
NEIGHBOR_DOOR_CHANCE = 50

# How many normal rooms (random, inclusive), by the floor's tier, become trap
# rooms: no enemies, a trap instead (a kind from TRAP_KINDS), and a chest for
# getting through it. Never the start, a special, shop, portal or boss room,
# or a bridge. (TRAP_ROOMS_PER_DUNGEON: the count for a tier not listed.)
TRAP_ROOMS_BY_TIER = {1: (1, 2), 2: (1, 3), 3: (2, 4)}
TRAP_ROOMS_PER_DUNGEON = TRAP_ROOMS_BY_TIER[1]
# Special rooms (see SpecialRooms.py): every floor gets this many of them
# (random, inclusive) by its tier (SPECIAL_ROOMS: for a tier not listed), at
# random and never the same kind twice, of the SPECIAL_KINDS it can have
# (_can_have). A floor with fewer kinds than its count tops up from the
# any-biome kinds that missed their chance roll (`spare_specials`), and one
# left with none (its sea or duel room had nowhere to go) gets one of the
# other kinds it can have instead (_build). The kinds: the sea room (the Sea), the duel room (the Cave), the
# Profaned Altar's (the first tier, until the Blasphemed Icon is got), the
# Slot Machine's (any biome, SLOTS_CHANCE), the grave room (the Graveyard),
# the Bone Mender's (any biome, MENDER_CHANCE: a normal room missing its west
# or east door), the Apothecary's (any biome, APOTHECARY_CHANCE; never on the
# same floor as the Bone Mender), the Witch Hunter's (HUNTER_CHANCE), the
# Maid's (MAID_CHANCE), and those noted beside them below.
SPECIAL_ROOMS_BY_TIER = {1: (1, 2), 2: (2, 3), 3: (3, 5)}
SPECIAL_ROOMS = SPECIAL_ROOMS_BY_TIER[1]
ARENA_TWO_CHANCE = 0.4  # Third tier: chance (0-1) a floor with an Arena has a second
SPECIAL_KINDS = ("sea", "duel", "altar", "slots", "graves", "mender", "apothecary", "hunter", "maid",
                 "gambler",     # (The Gambler's Den: the biomes with "gambler_room"; a room missing a door)
                 "geode",       # (The Crystal Hollow: the biomes with "geode_room")
                 "master",      # (The Old Master's: any biome)
                 "traveler",    # (The Collapsed Traveler: Hell, not its last floor, once a run)
                 "forge",       # (The Infernal Forge: Hell)
                 "tablet",      # (The Dark Tablet: any biome)
                 "cleric",      # (The Cleric, Ophelia: Heaven, once a run)
                 "rogue",       # (The Rogue, Therion: any biome, until he's joined the player)
                 "vat")         # (The Specimen Vault: the Lab)
MAID_CHANCE = 0.35      # Chance (0-1) a floor can have the Maid's room (biomes with "maid_room")
MENDER_CHANCE = 0.3     # Chance (0-1) a floor can have the Bone Mender at all (then he's
                        # one of its special room kinds, picked from like the others)
APOTHECARY_CHANCE = 0.3 # The same for the Apothecary (if a floor rolls both, it gets one of
                        # the two, at random: never both)
TABLET_CHANCE = 0.3     # Chance (0-1) a floor can have the Dark Tablet's room (any biome; then
                        # it's one of its special room kinds, picked from like the others)
SLOTS_CHANCE = 0.3      # Chance (0-1) a floor can have the Slot Machine's room (any biome; then
                        # it's one of its special room kinds, picked from like the others)
ROGUE_CHANCE = 0.3      # Chance (0-1) a floor can have the Rogue's room (any biome; then
                        # it's one of its special room kinds, picked from like the others)
MASTER_CHANCE = 0.3     # Chance (0-1) a floor can have the Old Master's room (any biome; then
                        # it's one of its special room kinds, picked from like the others)
HUNTER_CHANCE = 0.4     # The same for the Witch Hunter (biomes with "hunter_room": the Library, the Graveyard)...
HUNTER_BOOSTED_CHANCE = 0.85    # ...but after a bounty's finished on a floor without him,
                                # the next floor is this likely to have his room for sure
# The traps a trap room picks from (Room.generate_trap_room; see Traps.py).
# (The ??? biome's Endless Crossing, "endless_crossing", is placed apart.)
TRAP_KINDS = ["laser_turret", "spike_grid", "spike_ball", "tesla_tower", "spike_maze"]
# How many other normal rooms (random, inclusive) make a reward chest appear
# when their enemies are cleared.
REWARD_ROOMS_PER_DUNGEON = (3, 4)
# Chance (0-1) a dungeon has the merchant's shop room (never more than one)
SHOP_CHANCE = 0.6

# When a planned map falls short of its minimum number of bridge hallways, or
# has no space for its boss room or big boss room, it is re-planned, up to
# this many times (the last plan is kept either way).
MAX_PLAN_ATTEMPTS = 200


def room_range(tier, floor_in_tier=1):
    """(fewest, most) rooms for a floor `floor_in_tier` (1-5) into tier
    `tier`: its tier's ROOMS_BY_TIER, the fewest rising toward the middle of
    the range by the tier's last floor."""
    low, high = ROOMS_BY_TIER.get(tier, ROOMS_BY_TIER[max(ROOMS_BY_TIER)])
    share = (min(max(floor_in_tier, 1), 5) - 1) / 4
    return round(low + (high - low) / 2 * share), high


class Dungeon:
    def __init__(self, rng=None, room_count=None, palette=None,
                 water_chance=0.0, hallway_chance=0.0, dark_chance=0.0,
                 min_hallways=0, long_hallway_chance=0.0, miniboss_chance=0.0,
                 sea_room_chance=0.0, duel_room_chance=0.0, boss_room=False,
                 boss_only=False, shop_chance=SHOP_CHANCE, portal_room=False,
                 demon_room_chance=0.0, guardian_room=False, lucian_room=False, devourer_room=False,
                 plague_room=False, void_room=False,
                 ridico_room=False, coast=False, scourge_room=False, altar_chance=0.0,
                 slot_room=False, grave_room=False, arena_chance=0.0,
                 hunter_chance=0.0, hunter_boosted=False, maid_chance=0.0, maid_test=False,
                 gambler_room=False, geode_room=False, statue_room=False, statue_count=1, vat_room=False,
                 loop_trap=False,
                 mender_allowed=True, master_blade_sold=False, traveler_room=False, forge_room=False,
                 cleric_room=False, rogue_allowed=True,
                 tier=1, floor_in_tier=1):
        """
        rng             -- random source; pass random.Random(seed) for a
                           repeatable dungeon
        room_count      -- rooms besides the start room (and hallways);
                           random in room_range(tier, floor_in_tier) if not given
        tier, floor_in_tier -- which tier the floor is in (1-3), and which of
                           its floors (1-5): how big it is, and how many
                           special and trap rooms (and Arenas) it can have
        palette         -- colors every room is drawn with (see
                           Room.DEFAULT_PALETTE); the biome picks this
        water_chance    -- chance (0-1) a normal room gets water pockets
        sea_room_chance, duel_room_chance, altar_chance -- above 0: the floor
                           can have that special room (the sea room, the duel
                           room, the Profaned Altar's); 1: it's sure to (and
                           it counts toward its SPECIAL_ROOMS)
        slot_room       -- True: the floor can have the Slot Machine's room
        grave_room      -- True: the floor can have the grave room
        hunter_chance   -- chance (0-1) the floor can have the Witch Hunter's
                           room (0: never, as outside the Library and the
                           Graveyard, or once a bounty's handed in)
        mender_allowed  -- False: no Bone Mender (he's fled, this run)
        master_blade_sold -- True: the Old Master's Master Blade has been
                           bought this run, so he never offers it again
        hunter_boosted  -- True: a bounty was finished on the floor before
                           with no Witch Hunter; HUNTER_BOOSTED_CHANCE that
                           this one has his room for sure
        coast           -- True: rooms on the edge of the dungeon get deep
                           water in place of their outward walls (the Sea)
        hallway_chance  -- chance (0-1) a new connection gets a bridge
                           hallway in the middle
        dark_chance     -- chance (0-1) a normal room is dark
        min_hallways    -- re-plan the map until it has at least this many
                           bridge hallways (only meaningful with
                           hallway_chance > 0)
        long_hallway_chance -- chance (0-1) a bridge is twice as long as a
                           room (the view scrolls along it)
        miniboss_chance -- chance (0-1) that one long east-west bridge on this
                           floor has the Black Knight miniboss waiting on it
                           (never more than one per floor)
        sea_room_chance -- chance (0-1) that one room on this floor is the
                           sea room, with the Scourge of the Sea miniboss
        duel_room_chance -- chance (0-1) that one room on this floor is the
                           duel room, with Swordmaster Comatus waiting
        boss_room       -- True to add the boss room (the angel's)
        portal_room     -- True to add the portal room (a way on to a new
                           dungeon)
        demon_room_chance -- chance (0-1) that Demon Lord Sail's room takes
                           the portal room's place
        guardian_room, lucian_room, ridico_room, scourge_room, devourer_room,
        plague_room, void_room -- True: that boss's big room takes the
                           portal room's place (sets `big_boss`)
        maid_chance     -- chance (0-1) the floor can have the Maid's room
        gambler_room, geode_room, vat_room, traveler_room, forge_room,
        cleric_room     -- True: the floor can have that special room
        rogue_allowed   -- False: no Rogue's room (Therion has joined the
                           player on another floor)
        statue_room     -- True: statue_count Saint's Memorials, besides the
                           special rooms (the Graveyard)
        loop_trap       -- True: the first trap room is the Endless Crossing
        maid_test       -- debug: the Maid's room (if the floor can have it)
                           is sure to be chosen, and a second one goes beside it
        arena_chance    -- chance (0-1) the floor has an Arena (see Arena.py)
        boss_only      -- debug: a boss's id (a key of BOSS_ONLY_LAYOUTS)
                           for a floor of nothing but the start room and the
                           way to that boss's room (to get straight to it);
                           False for a normal floor
        """
        self.rng = rng if rng is not None else random.Random()
        self.palette = palette
        self.tier = tier
        self.floor_in_tier = floor_in_tier
        # The Arenas (one, or on the third tier perhaps two), decided once per dungeon
        self.arena = bool(not boss_only and arena_chance > 0 and self.rng.random() < arena_chance)
        self.arena_count = (0 if not self.arena
                            else 2 if tier >= 3 and self.rng.random() < ARENA_TWO_CHANCE else 1)
        self.arena_coords = []          # Each one's anchor (top-left cell), once placed
        self.arena_entries = {}         # (coord, side) -> the Arena doorway that door leads in by
        self.arena_replaced = 0         # Normal rooms they took the place of (in all)...
        self.arena_replacing = []       # ...and each one's
        self.water_chance = water_chance
        self.coast = coast
        self.altar_chance = altar_chance
        self.altar_coord = None         # The Profaned Altar's room, if there is one
        self.slot_room = slot_room
        self.slots_coord = None         # The Slot Machine's room, if there is one
        self.grave_room = grave_room
        self.graves_coord = None        # The grave room, if there is one
        self.mender_coord = None        # The Bone Mender's room, if there is one
        self.gambler_room = gambler_room
        self.geode_room = geode_room
        self.vat_room = vat_room
        self.vat_coord = None           # The Specimen Vault, if there is one...
        self.vat_password = None        # ...its four-digit password (e.g. "0472")...
        self.slip_rooms = {}            # ...and the rooms whose reward chest gives a Torn Slip: coord -> [slots]
        self.loop_trap = loop_trap      # (The ??? biome: one of its trap rooms is always the Endless Crossing)
        self.geode_coord = None         # The Crystal Hollow, if there is one
        # The Saint's Memorial (the Graveyard, every floor but its last): as
        # well as the floor's special rooms (it doesn't count toward them)
        self.statue_room = statue_room
        self.statue_count = statue_count    # (Debug, F5: four, one for each prayer)
        self.statue_coord = None            # (The first of them)
        self.statue_coords = []
        self.gambler_coord = None       # The Gambler's Den, if there is one
        self.mender_room = self.rng.random() < MENDER_CHANCE    # Can this floor have him?
        if not mender_allowed:
            self.mender_room = False
        self.apothecary_coord = None    # The Apothecary's room, if there is one
        self.apothecary_room = self.rng.random() < APOTHECARY_CHANCE    # ...or her (never both)
        if self.mender_room and self.apothecary_room:
            if self.rng.random() < 0.5:
                self.mender_room = False
            else:
                self.apothecary_room = False
        self.maid_coord = None          # The Maid's room, if there is one
        self.maid_test = maid_test      # (Debug, F5: two Maid's rooms, side by side)
        self.maid_coord2 = None         # (...the second)
        self.maid_room = maid_chance > 0 and self.rng.random() < maid_chance
        self.hunter_coord = None        # The Witch Hunter's room, if there is one
        self.hunter_room = self.hunter_sure = False
        if hunter_chance > 0:           # (Rolled only where he can be, so other floors come out as before)
            self.hunter_sure = hunter_boosted and self.rng.random() < HUNTER_BOOSTED_CHANCE
            self.hunter_room = self.hunter_sure or self.rng.random() < hunter_chance
        self.master_coord = None        # The Old Master's room, if there is one
        self.master_blade_sold = master_blade_sold
        self.traveler_room = traveler_room
        self.traveler_coord = None      # The Collapsed Traveler's room, if there is one
        self.forge_room = forge_room
        self.forge_coord = None         # The Infernal Forge, if there is one
        self.tablet_coord = None        # The Dark Tablet's room, if there is one
        self.cleric_room = cleric_room
        self.cleric_coord = None        # The Cleric's room, if there is one
        self.tablet_room = self.rng.random() < TABLET_CHANCE     # Can this floor have it?
        self.master_room = self.rng.random() < MASTER_CHANCE     # Can this floor have him?
        self.rogue_coord = None         # The Rogue's room, if there is one
        rogue_roll = self.rng.random()  # (Rolled either way, so the rest of the floor comes out the same)
        self.rogue_room = rogue_allowed and rogue_roll < ROGUE_CHANCE
        slots_allowed = self.slot_room
        self.slot_room = slots_allowed and self.rng.random() < SLOTS_CHANCE     # (Can this floor have it?)
        # The any-biome rooms that missed their chance roll but could be here:
        # a floor short of its tier's special rooms tops up from these
        # (_choose_specials), so a biome with few rooms of its own (the Lab)
        # gets as many as Heaven and Hell do
        self.spare_specials = [k for k, have, can in (
            ("mender", self.mender_room, mender_allowed and not self.apothecary_room),
            ("apothecary", self.apothecary_room, not self.mender_room),
            ("tablet", self.tablet_room, True),
            ("master", self.master_room, True),
            ("rogue", self.rogue_room, rogue_allowed),
            ("slots", self.slot_room, slots_allowed)) if can and not have]
        self.specials = []              # The special rooms' kinds this floor gets (_choose_specials)
        self.hallway_chance = hallway_chance
        self.dark_chance = dark_chance
        self.min_hallways = min_hallways if hallway_chance else 0
        self.long_hallway_chance = long_hallway_chance
        self.miniboss_chance = miniboss_chance
        self.sea_room_chance = sea_room_chance
        self.duel_room_chance = duel_room_chance
        self.shop_chance = shop_chance
        self.shop_coord = None          # The shop room, if there is one
        self.portal_room = portal_room and not boss_only
        self.portal_coord = None        # The portal room, if there is one
        # Sail's room instead of the portal room (decided once per dungeon)
        self.demon_room = (self.portal_room and demon_room_chance > 0
                           and self.rng.random() < demon_room_chance)
        # Whose big room that is: "sail" (Hell), unless one of the flags below
        # gives the biome's own boss ("guardian", "lucian", ...), whose room
        # then always takes the portal room's place
        self.big_boss = "sail"
        if guardian_room and self.portal_room:
            # The Graveyard: the Guardian's cliff room takes the portal room's place
            self.demon_room, self.big_boss = True, "guardian"
        if lucian_room and self.portal_room:
            # The Library: Lucian's room takes the portal room's place
            self.demon_room, self.big_boss = True, "lucian"
        if ridico_room and self.portal_room:
            # The Crossroads: Ridico's cliff outcrop takes the portal room's place
            self.demon_room, self.big_boss = True, "ridico"
        if scourge_room and self.portal_room:
            # The Sea: the Aquatic Scourge's island room takes the portal room's place
            self.demon_room, self.big_boss = True, "scourge"
        if devourer_room and self.portal_room:
            # Heaven: the Devourer of Gods' room takes the portal room's place
            self.demon_room, self.big_boss = True, "devourer"
        if plague_room and self.portal_room:
            # The Lab: the Plague Doctor's laboratory takes the portal room's place
            self.demon_room, self.big_boss = True, "plague_doctor"
        if void_room and self.portal_room:
            # ???: the player's glitched double's room takes the portal room's place
            self.demon_room, self.big_boss = True, "glitch_double"
        if boss_only is True:
            boss_only = "angel"             # (The first boss-only floor there was)
        if boss_only and boss_only not in BOSS_ONLY_LAYOUTS:
            raise ValueError(f"No boss-only floor for '{boss_only}'")
        self.demon_coord = None         # The big boss's room (Sail's...), if there is one...
        self.demon_door = None          # ...and its one door ("west"/"east")
        self.miniboss_coord = None      # Where the miniboss waits, if anywhere
        self.sea_coord = None           # The sea room, if there is one
        self.duel_coord = None          # The duel room, if there is one
        self.boss_room = (boss_room and not boss_only) or boss_only == "angel"
        self.boss_only = boss_only
        self.boss_coord = None          # The (angel's) boss room, if there is one...
        self.boss_bridge = None         # ...and the long bridge leading to it
        self.boss_door = None           # The boss room's one door
        self.hallways = set()           # Coords of bridge hallways
        self.long_halls = set()         # ...the long ones among them (two cells)
        self.extensions = {}            # A long bridge's second cell -> the bridge's coord
        self.bridge_flanks = set()      # Cells beside a bridge, kept empty (see _flanks)
        self.links = {}                 # (coord, side) -> coord through that door, where
                                        # it isn't the next cell (a long bridge's far end)
        if boss_only:
            room_count = 0
        elif room_count is None:
            room_count = self.rng.randint(*room_range(tier, floor_in_tier))
        if self.arena and room_count:
            # Each Arena stands in for a few normal rooms (and counts as one itself)
            self.arena_replacing = [self.rng.randint(*Arena.ROOMS_REPLACED)
                                    for _ in range(self.arena_count)]
            self.arena_replaced = sum(self.arena_replacing)
            room_count = max(3, room_count - self.arena_replaced)
        self.room_count = room_count

        self.start_coord = (0, 0)
        self.current_coord = self.start_coord
        self.rooms = {}                 # (x, y) -> Room
        self._generate()

    # --- Queries ----------------------------------------------------------- #
    @property
    def current_room(self):
        return self.rooms[self.current_coord]

    @staticmethod
    def neighbor_coord(coord, side):
        dx, dy = SIDE_OFFSETS[side]
        return coord[0] + dx, coord[1] + dy

    def through(self, coord, side):
        """The coord of the room through `coord`'s door on `side`: the next
        cell, or for a long bridge's far end, the cell past its second one."""
        link = self.links.get((coord, side))
        return link if link is not None else self.neighbor_coord(coord, Room.door_side(side))

    def go_through(self, side):
        """
        Walk through the current room's door on `side`.

        Returns (room, entry_side): the room now entered and the side of it the
        player came in through (the opposite of `side`).
        """
        if side not in self.current_room.doors:
            raise ValueError(f"The current room has no {side} door")
        entry = self.entry_door(self.current_coord, side)
        self.current_coord = self.through(self.current_coord, side)
        return self.current_room, entry

    def entry_door(self, coord, side):
        """The doorway of the room through `coord`'s door on `side` that
        leads back: the opposite side, or (into the Arena) the one of its
        eight that door lines up with."""
        return self.arena_entries.get((coord, side), Room.OPPOSITE[Room.door_side(side)])

    # --- The Arena --------------------------------------------------------- #
    @property
    def arena_coord(self):
        """The (first) Arena's anchor, or None."""
        return self.arena_coords[0] if self.arena_coords else None

    def arena_cells(self, anchor=None):
        """The four cells an Arena covers (anchored at `anchor`, or the first's)."""
        x, y = anchor if anchor is not None else self.arena_coord
        return [(x + dx, y + dy) for dx, dy in ARENA_CELLS]

    def _arena_edges(self, anchor=None):
        """(cell, side) for each of an Arena's eight outer walls (the one at
        `anchor`; every Arena's, if None)."""
        edges = []
        for a in ([anchor] if anchor is not None else self.arena_coords):
            cells = self.arena_cells(a)
            edges += [(c, s) for c in cells for s in Room.SIDES
                      if self.neighbor_coord(c, s) not in cells]
        return edges

    def _arena_of(self, cell):
        """The anchor of the Arena covering `cell`."""
        return next(a for a in self.arena_coords if cell in self.arena_cells(a))

    def _link_arena(self, doors, outside, side):
        """A door on `outside`'s `side`, into the Arena there, and that
        Arena's doorway on that cell's wall back out to it."""
        cell = self.neighbor_coord(outside, side)
        anchor = self._arena_of(cell)
        inward = Room.OPPOSITE[side]
        ax, ay = anchor
        index = cell[0] - ax if inward in ("north", "south") else cell[1] - ay
        door = f"{inward}:{index}"
        doors[anchor].add(door)
        doors.setdefault(outside, set()).add(side)
        self.links[(anchor, door)] = outside
        self.links[(outside, side)] = anchor
        self.arena_entries[(outside, side)] = door

    def _place_arena(self, doors, placed):
        """Put an Arena beside a room already placed, its four cells free
        (and, for a second one, apart from the first: never sharing a wall),
        with a door between them. Returns True if it found a spot."""
        near_other = set()
        for other in self.arena_coords:
            for c in self.arena_cells(other):
                near_other.update(self.neighbor_coord(c, s) for s in Room.SIDES)
        order = list(placed)
        self.rng.shuffle(order)
        for coord in order:
            sides = list(Room.SIDES)
            self.rng.shuffle(sides)
            for side in sides:
                x, y = self.neighbor_coord(coord, side)
                # Anchors with that cell on the Arena's wall facing `coord`
                anchors = {"east": [(x, y), (x, y - 1)], "west": [(x - 1, y), (x - 1, y - 1)],
                           "south": [(x, y), (x - 1, y)], "north": [(x, y - 1), (x - 1, y - 1)]}[side]
                self.rng.shuffle(anchors)
                for anchor in anchors:
                    cells = self.arena_cells(anchor)
                    if any(self.taken(c, doors) or c in near_other for c in cells):
                        continue
                    self.arena_coords.append(anchor)
                    doors[anchor] = set()
                    for c in cells[1:]:
                        self.extensions[c] = anchor
                    self._link_arena(doors, coord, side)
                    return True
        return False

    def taken(self, coord, doors):
        """True if a room (in `doors`) or a long bridge's second cell is at
        `coord`, or it's beside a bridge (kept empty)."""
        return coord in doors or coord in self.extensions or coord in self.bridge_flanks

    def _flanks(self, cells, side):
        """The cells either side of a bridge covering `cells`, running
        `side`-ward: above and below an east-west one, left and right of a
        north-south one."""
        across = ("north", "south") if side in ("east", "west") else ("east", "west")
        return [self.neighbor_coord(c, a) for c in cells for a in across]

    # --- Generation -------------------------------------------------------- #
    def _generate(self):
        """Plan the map, then build its rooms. If the map has fewer than
        `min_hallways` bridges, or its boss room or big boss room found no
        space, it is re-planned (up to MAX_PLAN_ATTEMPTS times; planning is
        cheap, and rooms are only built once). Then the rooms are laid out
        in the world, the coast flooded and the stumps planned (where the
        biome has them), and every room drawn."""
        if self.boss_only:
            doors, placed = getattr(self, BOSS_ONLY_LAYOUTS[self.boss_only])()
        else:
            for _ in range(MAX_PLAN_ATTEMPTS):
                doors, placed = self._plan()
                if (len(self.hallways) >= self.min_hallways
                        and (not self.boss_room or self.boss_coord is not None)
                        and (not self.demon_room or self.demon_coord is not None)):
                    break
        self._build(doors, placed)
        self.layout_world()
        if self.coast:
            self._flood_coast()
        if self.palette and "wall_stone" in self.palette:
            self._plan_stumps()
        for room in self.rooms.values():
            room.image                  # (Each drawn now, while the floor loads)

    def _plan_stumps(self):
        """(Cobbled walls: the Crossroads) Which outer wall tiles are tree
        stumps, and which still have their tree, decided for the floor as a
        whole by where each tile lies in the world: rooms side by side share
        the wall between them, so a stump (and its tree: the same height,
        lean and shape) shows from both, or neither. A tile can be a stump
        only if every room it's part of allows it (Room.stump_spots) and at
        least one has open floor in front of it; a tree's height is kept
        low enough that its crown stays inside each room it's seen from."""
        T = Room.TILE_SIZE
        tiles = {}                          # World tile -> [(room, col, row, inward open)]
        rooms = [r for r in self.rooms.values() if not r.outdoor]
        for room in rooms:
            room.stump_plan = {}
            ox, oy = room.origin[0] // T, room.origin[1] // T
            spots = room.stump_spots()
            for row in range(room.rows):
                for col in range(room.cols):
                    if col in (0, room.cols - 1) or row in (0, room.rows - 1):
                        tiles.setdefault((ox + col, oy + row), []).append(
                            (room, col, row, spots.get((col, row))))
        chosen = set()
        rng = random.Random(self.rng.randrange(1 << 30))
        for world in sorted(tiles):
            entries = tiles[world]
            if any(open_ is None for _, _, _, open_ in entries) or not any(o for *_, o in entries):
                continue                    # (Not allowed in one of its rooms, or nowhere open)
            if rng.random() >= Room.STUMP_CHANCE:
                continue
            if any((world[0] + dc, world[1] + dr) in chosen for dc in (-1, 0, 1) for dr in (-1, 0, 1)):
                continue
            chosen.add(world)
            tree = None
            seen = [(room, col, row) for room, col, row, _ in entries if row != 0]   # (Not rising out of view)
            if seen and rng.random() < Room.TREE_CHANCE:
                height = min([rng.randint(*Room.TREE_HEIGHT)] + [row - 1 for _, _, row in seen])
                leans = [1 if col == 0 else -1 for room, col, row in seen if col in (0, room.cols - 1)]
                lean = rng.choice(leans) if leans else 0
                if height >= 2:
                    tree = (height, lean, rng.randrange(1 << 30))
            for room, col, row, _ in entries:
                room.stump_plan[(col, row)] = tree

    def _flood_coast(self):
        """(The Sea) Every indoor room on the edge of the dungeon: each side
        with nothing at all beyond it (no room or bridge anywhere further
        out that way, across the room's span: worked out from where the
        rooms lie in the world) has its outermost wall turned to a row of
        deep water (Room.flood_edges)."""
        T = Room.TILE_SIZE
        far = 100000
        others = [(c, r.world_rect) for c, r in self.rooms.items()]
        for coord, room in self.rooms.items():
            if room.outdoor:
                continue
            w = room.world_rect
            # (Not the rooms above/below or either side: they share its
            # corner wall tiles, so leave a tile off each end)
            beyond = {"north": pygame.Rect(w.left + T, w.top - far, w.width - 2 * T, far),
                      "south": pygame.Rect(w.left + T, w.bottom, w.width - 2 * T, far),
                      "west": pygame.Rect(w.left - far, w.top + T, far, w.height - 2 * T),
                      "east": pygame.Rect(w.right, w.top + T, far, w.height - 2 * T)}
            door_sides = {Room.door_side(d) for d in room.doors}
            sides = [side for side, strip in beyond.items()
                     if side not in door_sides
                     and not any(c != coord and rect.colliderect(strip) for c, rect in others)]
            if sides:
                room.flood_edges(sides, rng=self.rng)

    def layout_world(self):
        """Give every room its `origin` in the floor's world (pixels): the
        start room's top-left at (0, 0), and each other room placed against
        the room it was reached from, sharing the wall between them (one
        tile of overlap) with their doorways on the same tiles. Normal rooms
        land exactly on their grid cells, one screen each, overlapping their
        neighbors by that wall."""
        T = Room.TILE_SIZE
        start = self.rooms[self.start_coord]
        start.origin = (0, 0)
        placed = {self.start_coord}
        frontier = [self.start_coord]
        while frontier:
            coord = frontier.pop(0)
            room = self.rooms[coord]
            for side in sorted(room.doors):
                nxt = self.through(coord, side)
                if nxt in placed or nxt not in self.rooms:
                    continue
                other = self.rooms[nxt]
                back = self.entry_door(coord, side)
                here = room.door_rects[side].center
                there = other.door_rects[back].center if back in other.door_rects else (
                    other.size[0] // 2, other.size[1] // 2)
                ox, oy = room.origin
                way = Room.door_side(side)
                if way == "east":
                    x, y = ox + room.size[0] - T, oy + here[1] - there[1]
                elif way == "west":
                    x, y = ox - other.size[0] + T, oy + here[1] - there[1]
                elif way == "south":
                    x, y = ox + here[0] - there[0], oy + room.size[1] - T
                else:
                    x, y = ox + here[0] - there[0], oy - other.size[1] + T
                other.origin = (x, y)
                placed.add(nxt)
                frontier.append(nxt)

    @property
    def world_rect(self):
        """The rect (floor pixels) every room fits in."""
        rects = [room.world_rect for room in self.rooms.values()]
        return rects[0].unionall(rects[1:])

    def _plan(self):
        """
        Lay out the map as a tree: start with the starting room and its one
        exit, then repeatedly pick a room already placed and branch off it in a
        random free direction until there are enough rooms. Because nothing
        ever branches off the starting room after the first step, it keeps a
        single exit, and because every room is attached to an earlier one,
        every room can be reached. Finally, neighboring rooms that aren't
        joined yet get a door between them NEIGHBOR_DOOR_CHANCE% of the time.
        Any Arenas are placed partway through, and some rooms branch off
        them; the boss room and big boss room are added at the end.

        Returns (doors, placed): coord -> door sides, and the normal rooms'
        coords. Hallway coords go in self.hallways.
        """
        self.hallways = set()
        self.long_halls = set()
        self.extensions = {}
        self.bridge_flanks = set()
        self.links = {}
        self.arena_coords = []
        self.arena_entries = {}
        doors = {self.start_coord: set()}   # coord -> set of door sides
        parent = {}                         # coord -> coord it branched from

        def connect(coord, side, new=None):
            new = self.neighbor_coord(coord, side) if new is None else new
            doors.setdefault(new, set()).add(Room.OPPOSITE[side])
            doors[coord].add(side)
            parent[new] = coord
            return new

        def branch(coord, side):
            """Add a new room off `coord` on `side`. Sometimes (if the biome
            has hallways and there's room) put a bridge hallway in between,
            so the new room lands two cells away, or three past a long one
            (whose second cell is reserved)."""
            hall = self.neighbor_coord(coord, side)
            if self.hallway_chance and self.rng.random() < self.hallway_chance:
                long = bool(self.long_hallway_chance
                            and self.rng.random() < self.long_hallway_chance)
                cells = [hall, self.neighbor_coord(hall, side)] if long else [hall]
                beyond = self.neighbor_coord(cells[-1], side)
                if not any(self.taken(c, doors)
                           for c in cells + [beyond] + self._flanks(cells, side)):
                    return self._add_bridge(doors, coord, side, long, connect)
            return connect(coord, side)

        # The starting room's single exit
        placed = [branch(self.start_coord, self.rng.choice(Room.SIDES))]
        # Each Arena goes in once this many rooms are down (so rooms branch
        # off it too, and it isn't always at the end of the map): the first in
        # the first half, a second (the third tier) in the second
        arena_at = []
        if self.arena:
            arena_at.append(self.rng.randint(1, max(1, self.room_count // 2)))
            if self.arena_count > 1:
                arena_at.append(self.rng.randint(max(arena_at[0] + 1, self.room_count // 2),
                                                 max(arena_at[0] + 1, self.room_count - 1)))

        target = self.room_count
        while len(placed) < target:
            if arena_at and len(placed) >= arena_at[0]:
                arena_at.pop(0)
                if not self._place_arena(doors, placed):
                    # (Nowhere it fits: no more Arenas this time, and the rooms set
                    # aside for those left over go back to being ordinary rooms)
                    target += sum(self.arena_replacing[len(self.arena_coords):])
                    arena_at = []
            if self.arena_coords and self.rng.random() < 0.25:
                # Branching off an Arena: a room beyond one of its eight walls
                edges = [(c, s) for c, s in self._arena_edges()
                         if not self.taken(self.neighbor_coord(c, s), doors)]
                if edges:
                    cell, side = self.rng.choice(edges)
                    new = self.neighbor_coord(cell, side)
                    self._link_arena(doors, new, Room.OPPOSITE[side])
                    placed.append(new)
                    continue
            coord = self.rng.choice(placed)
            # `doors` holds every coord used so far (the start room and
            # hallways too), so this never connects into any of them.
            free = [s for s in Room.SIDES
                    if not self.taken(self.neighbor_coord(coord, s), doors)]
            if free:
                placed.append(branch(coord, self.rng.choice(free)))

        # Rooms that ended up side by side without a door get a chance at one,
        # turning some dead ends into loops. Checking only east and south
        # visits each pair of neighbors once. The start room and hallways
        # keep the doors they have (Arenas get theirs just below).
        for coord in placed:
            for side in ("east", "south"):
                other = self.neighbor_coord(coord, side)
                if (other in doors and other != self.start_coord
                        and other not in self.hallways and other not in self.arena_coords
                        and side not in doors[coord]
                        and self.rng.random() * 100 < NEIGHBOR_DOOR_CHANCE):
                    doors[coord].add(side)
                    doors[other].add(Room.OPPOSITE[side])
        # ...and so do rooms beside an Arena, for more ways in
        if self.arena_coords:
            for cell, side in self._arena_edges():
                outside = self.neighbor_coord(cell, side)
                back = Room.OPPOSITE[side]
                if (outside in placed and back not in doors[outside]
                        and self.rng.random() * 100 < NEIGHBOR_DOOR_CHANCE):
                    self._link_arena(doors, outside, back)

        self.boss_coord = self.boss_bridge = self.boss_door = None
        if self.boss_room:
            self._place_boss_room(doors, placed)
        self.demon_coord = self.demon_door = None
        if self.demon_room:
            self._place_demon_room(doors, placed)
        return doors, placed

    def _add_bridge(self, doors, coord, side, long, connect):
        """Put a bridge hallway off `coord` on `side` and a room past it;
        a long one also reserves the next cell and links its far door past
        it. Returns the room's coord."""
        hall = connect(coord, side)
        self.hallways.add(hall)
        cells = [hall, self.neighbor_coord(hall, side)] if long else [hall]
        self.bridge_flanks.update(self._flanks(cells, side))    # (Nothing beside it)
        if not long:
            return connect(hall, side)
        extension = self.neighbor_coord(hall, side)
        self.long_halls.add(hall)
        self.extensions[extension] = hall
        new = self.neighbor_coord(extension, side)
        self.links[(hall, side)] = new
        self.links[(new, Room.OPPOSITE[side])] = hall
        return connect(hall, side, new)

    def _place_demon_room(self, doors, placed):
        """Put the big boss's room (Sail's, or whoever's `big_boss` names)
        where the portal room would go: the farthest
        dead end, if its door is on its west or east side and every cell
        the room's full size covers (going away from the door) is free.
        Otherwise add it off the farthest room with space beside it to the
        west or east. Returns True if it was placed (it's taken out of
        `placed`: it isn't a normal room)."""
        steps = self._steps_from_start(doors)
        order = sorted(placed, key=lambda c: (len(doors[c]) == 1, steps.get(c, 0)),
                       reverse=True)
        for coord in order:
            if len(doors[coord]) != 1:
                break                       # (Dead ends come first)
            door = next(iter(doors[coord]))
            if door not in ("west", "east"):
                continue
            inward = Room.OPPOSITE[door]
            if any(self.taken(c, doors) for c in self._boss_footprint(coord, inward)
                   if c != coord):
                continue
            placed.remove(coord)
            self.demon_coord, self.demon_door = coord, door
            return True
        for coord in order:
            sides = ["west", "east"]
            self.rng.shuffle(sides)
            for side in sides:
                new = self.neighbor_coord(coord, side)
                if any(self.taken(c, doors) for c in self._boss_footprint(new, side)):
                    continue
                doors[coord].add(side)
                doors[new] = {Room.OPPOSITE[side]}
                self.demon_coord, self.demon_door = new, Room.OPPOSITE[side]
                return True
        return False

    def _plan_sail_only(self):
        """Debug map: start room -> Sail's room (east of it, its door west).
        The other big bosses' debug maps are this one with `big_boss` changed."""
        coord = self.neighbor_coord(self.start_coord, "east")
        doors = {self.start_coord: {"east"}, coord: {"west"}}
        self.hallways, self.long_halls, self.extensions, self.links = set(), set(), {}, {}
        self.demon_room = True
        self.demon_coord, self.demon_door = coord, "west"
        return doors, []

    def _plan_guardian_only(self):
        """Debug map: start room -> the Guardian's cliff room (east of it,
        its door west)."""
        doors, placed = self._plan_sail_only()
        self.big_boss = "guardian"
        return doors, placed

    def _plan_lucian_only(self):
        """Debug map: start room -> Lucian's room (east of it, its door west)."""
        doors, placed = self._plan_sail_only()
        self.big_boss = "lucian"
        return doors, placed

    def _plan_ridico_only(self):
        """Debug map: start room -> Ridico's cliff outcrop (east of it, its door west)."""
        doors, placed = self._plan_sail_only()
        self.big_boss = "ridico"
        return doors, placed

    def _plan_devourer_only(self):
        """Debug map: start room -> the Devourer of Gods' room (east of it, its door west)."""
        doors, placed = self._plan_sail_only()
        self.big_boss = "devourer"
        return doors, placed

    def _plan_plague_only(self):
        """Debug map: start room -> the Plague Doctor's laboratory (east of it, its door west)."""
        doors, placed = self._plan_sail_only()
        self.big_boss = "plague_doctor"
        return doors, placed

    def _plan_glitch_only(self):
        """Debug map: start room -> the ??? floor's boss room (east of it, its door west)."""
        doors, placed = self._plan_sail_only()
        self.big_boss = "glitch_double"
        return doors, placed

    def _plan_scourge_only(self):
        """Debug map: start room -> the Aquatic Scourge's room (east of it, its door west)."""
        doors, placed = self._plan_sail_only()
        self.big_boss = "scourge"
        return doors, placed

    def _plan_boss_only(self):
        """Debug map: start room -> long bridge (east) -> boss room."""
        self.hallways, self.long_halls, self.extensions, self.links = set(), set(), {}, {}
        self.bridge_flanks = set()
        doors = {self.start_coord: set()}

        def connect(coord, side, new=None):
            new = self.neighbor_coord(coord, side) if new is None else new
            doors.setdefault(new, set()).add(Room.OPPOSITE[side])
            doors[coord].add(side)
            return new

        hall = self._add_bridge(doors, self.start_coord, "east", True, connect)
        self.boss_bridge = self.neighbor_coord(self.start_coord, "east")
        self.boss_coord, self.boss_door = hall, "west"
        return doors, []

    def _boss_footprint(self, coord, side):
        """Grid cells a boss room at `coord`, entered from `side`'s opposite,
        would cover at its real size: two cells deep (going `side`), and,
        since it's centered on its door, half a cell more on each side across
        (so the cells either side of both are kept free too). Since rooms
        share their walls (cells overlap by a tile), its two screens reach a
        little past two cells, so the cells behind those are kept free too."""
        far = self.neighbor_coord(coord, side)
        behind = self.neighbor_coord(far, side)
        across = ("north", "south") if side in ("east", "west") else ("east", "west")
        cells = [coord, far, behind]
        cells += [self.neighbor_coord(c, a) for c in (coord, far, behind) for a in across]
        return cells

    def _place_boss_room(self, doors, placed):
        """Add the boss room: off the room furthest (in doors walked) from
        the start, a long bridge, then the boss room, with every cell it
        would cover free. Tries the next-furthest rooms if there's no space.
        Returns True if it was placed."""
        steps = self._steps_from_start(doors)
        for coord in sorted(placed, key=lambda c: -steps.get(c, 0)):
            sides = list(Room.SIDES)
            self.rng.shuffle(sides)
            for side in sides:
                # A long bridge (two cells), then the boss room
                bridge = self.neighbor_coord(coord, side)
                extension = self.neighbor_coord(bridge, side)
                hall = self.neighbor_coord(extension, side)
                if any(self.taken(c, doors)
                       for c in ([bridge, extension] + self._boss_footprint(hall, side)
                                 + self._flanks([bridge, extension], side))):
                    continue
                self.bridge_flanks.update(self._flanks([bridge, extension], side))
                doors[coord].add(side)
                doors[bridge] = {Room.OPPOSITE[side], side}
                doors[hall] = {Room.OPPOSITE[side]}
                self.hallways.add(bridge)
                self.long_halls.add(bridge)
                self.extensions[extension] = bridge
                self.links[(bridge, side)] = hall
                self.links[(hall, Room.OPPOSITE[side])] = bridge
                self.boss_bridge, self.boss_coord = bridge, hall
                self.boss_door = Room.OPPOSITE[side]
                return True
        return False

    def _build(self, doors, placed):
        """Make the Room for every coord in the planned map: the start room,
        bridges, boss and big boss rooms, Arenas and normal rooms; then pick
        the miniboss's bridge, and turn normal rooms into the floor's special
        rooms, shop, portal room, Saint's Memorials, trap and reward rooms."""
        self.rooms = {}
        self.rooms[self.start_coord] = Room.generate_start_room(
            doors[self.start_coord], palette=self.palette)
        for coord in sorted(self.hallways):
            self.rooms[coord] = Room.generate_hallway(doors[coord],
                                                      palette=self.palette,
                                                      long=coord in self.long_halls)
        if self.boss_coord is not None:
            room = Room.generate_boss_room(self.boss_door, palette=self.palette)
            room.miniboss = "angel"
            self.rooms[self.boss_coord] = room
        if self.demon_coord is not None and self.big_boss == "scourge":
            room = Room.generate_scourge_room(self.demon_door, palette=self.palette, rng=self.rng)
            room.miniboss = "scourge"
            self.rooms[self.demon_coord] = room
        elif self.demon_coord is not None and self.big_boss == "ridico":
            room = Room.generate_outcrop_room(self.demon_door, palette=self.palette, rng=self.rng)
            room.miniboss = "ridico"
            self.rooms[self.demon_coord] = room
        elif self.demon_coord is not None and self.big_boss == "devourer":
            room = Room.generate_devourer_room(self.demon_door, palette=self.palette)
            room.miniboss = "devourer"
            self.rooms[self.demon_coord] = room
        elif self.demon_coord is not None and self.big_boss == "plague_doctor":
            room = Room.generate_plague_room(self.demon_door, palette=self.palette)
            room.miniboss = "plague_doctor"
            self.rooms[self.demon_coord] = room
        elif self.demon_coord is not None and self.big_boss == "glitch_double":
            room = Room.generate_void_boss_room(self.demon_door, palette=self.palette)
            room.miniboss = "glitch_double"
            self.rooms[self.demon_coord] = room
        elif self.demon_coord is not None and self.big_boss == "lucian":
            room = Room.generate_lucian_room(self.demon_door, palette=self.palette)
            room.miniboss = "lucian"
            self.rooms[self.demon_coord] = room
        elif self.demon_coord is not None and self.big_boss == "guardian":
            room = Room.generate_cliff_room(self.demon_door, palette=self.palette, rng=self.rng)
            room.miniboss = "guardian"
            self.rooms[self.demon_coord] = room
        elif self.demon_coord is not None:
            room = Room.generate_demon_room(self.demon_door, palette=self.palette, rng=self.rng)
            room.miniboss = "sail"
            self.rooms[self.demon_coord] = room
        for anchor in self.arena_coords:
            self.rooms[anchor] = Arena.generate_arena_room(
                doors[anchor], palette=self.palette, rng=self.rng)
        for coord in placed:
            name = self._pick_layout(coord)
            water = None
            if self.water_chance and self.rng.random() < self.water_chance:
                water = Room.generate_water(Room.LAYOUTS[name], self.rng)
            self.rooms[coord] = Room.generate_room(name, doors=doors[coord],
                                                   palette=self.palette,
                                                   water=water)
            if self.dark_chance and self.rng.random() < self.dark_chance:
                self.rooms[coord].dark = True

        # The miniboss: at most one per floor, waiting on a long east-west
        # bridge.
        long_bridges = [c for c in sorted(self.hallways)
                        if self.rooms[c].is_long and "east" in self.rooms[c].doors
                        and c != self.boss_bridge]     # Not the way to the boss
        self.miniboss_coord = None
        if (self.miniboss_chance and long_bridges
                and self.rng.random() < self.miniboss_chance):
            self.miniboss_coord = self.rng.choice(long_bridges)
            self.rooms[self.miniboss_coord].miniboss = "knight"

        self.specials = self._choose_specials()
        # The sea room: a normal room missing its west or east door (that's
        # where the water goes) with at least two doors, so there's always
        # another way out besides the one the player came in by. The sea
        # side has no wall (the water runs on out of the room), so nothing
        # may lie beyond it: no room, bridge, or big room's footprint.
        self.sea_coord = None
        if "sea" in self.specials:
            big = set()
            if self.boss_coord is not None:
                big.update(self._boss_footprint(self.boss_coord, Room.OPPOSITE[self.boss_door]))
            if self.demon_coord is not None:
                big.update(self._boss_footprint(self.demon_coord, Room.OPPOSITE[self.demon_door]))

            def open_sides(c):
                return [s for s in ("west", "east") if s not in doors[c]
                        and not self.taken(self.neighbor_coord(c, s), doors)
                        and self.neighbor_coord(c, s) not in big]

            candidates = [c for c in placed if len(doors[c]) >= 2 and open_sides(c)]
            if candidates:
                coord = self.rng.choice(candidates)
                sides = open_sides(coord)
                room = SpecialRooms.generate_sea_room(doors[coord], self.rng.choice(sides),
                                                      palette=self.palette, rng=self.rng)
                room.miniboss = "sea"
                self.rooms[coord] = room
                self.sea_coord = coord

        # The duel room: a normal room with no north door (the platform
        # Comatus stands on goes there).
        self.duel_coord = None
        if "duel" in self.specials:
            candidates = [c for c in placed
                          if "north" not in doors[c] and c != self.sea_coord]
            if candidates:
                coord = self.rng.choice(candidates)
                room = SpecialRooms.generate_duel_room(doors[coord], palette=self.palette)
                room.miniboss = "comatus"
                self.rooms[coord] = room
                self.duel_coord = coord

        # The shop room: a normal room missing its west or east door (the
        # merchant's booth goes against that wall)
        self.shop_coord = None
        if self.shop_chance and self.rng.random() < self.shop_chance:
            candidates = [c for c in placed if c not in (self.sea_coord, self.duel_coord)
                          and not {"west", "east"} <= doors[c]]
            if candidates:
                coord = self.rng.choice(candidates)
                side = self.rng.choice([s for s in ("west", "east") if s not in doors[coord]])
                room = Room.generate_shop_room(doors[coord], side, palette=self.palette)
                room.shop_stock = Shop.make_stock(self.rng)
                self.rooms[coord] = room
                self.shop_coord = coord

        # The portal room: the normal room farthest (in steps) from the
        # start, preferring dead ends, so it's the last place reached.
        self.portal_coord = None
        if self.portal_room and self.demon_coord is None:    # (Else a big boss's room took its place)
            candidates = [c for c in placed
                          if c not in (self.sea_coord, self.duel_coord, self.shop_coord)]
            if candidates:
                steps = self._steps_from_start(doors)
                coord = max(candidates, key=lambda c: (len(doors[c]) == 1, steps.get(c, 0)))
                self.rooms[coord] = Room.generate_portal_room(doors[coord],
                                                              palette=self.palette)
                self.portal_coord = coord

        # Every other special room kind (`anywhere`): any other normal room.
        # (And if the floor has no sea or duel room and none of these, one it
        # can have is picked, so the floor still has a special room)
        # (The Bone Mender's: one missing its west or east door, where his nook goes)
        # (The Gambler's: one missing a door, at least, where his table goes)
        anywhere = ("altar", "slots", "graves", "mender", "apothecary", "hunter", "maid", "gambler", "geode",
                    "master", "traveler", "forge", "tablet", "cleric", "rogue", "vat")

        def free_rooms():
            return [c for c in placed if c not in (self.sea_coord, self.duel_coord, self.shop_coord,
                                                   self.portal_coord, self.altar_coord, self.slots_coord,
                                                   self.graves_coord, self.mender_coord,
                                                   self.apothecary_coord, self.gambler_coord, *self.statue_coords,
                                                   self.geode_coord, self.hunter_coord, self.maid_coord, self.maid_coord2,
                                                   self.master_coord, self.traveler_coord, self.forge_coord,
                                                   self.tablet_coord, self.cleric_coord, self.rogue_coord,
                                                   self.vat_coord)]

        wanted = [k for k in self.specials if k in anywhere]
        if not self.sea_coord and not self.duel_coord and not wanted:
            spare = [k for k in anywhere if self._can_have(k)]
            wanted = [self.rng.choice(spare)] if spare else []
        for kind in wanted:
            candidates = free_rooms()
            if kind == "mender":
                candidates = [c for c in candidates if not {"west", "east"} <= doors[c]]
            if kind == "gambler":
                candidates = [c for c in candidates if len(doors[c]) < len(Room.SIDES)]
            if not candidates:
                continue
            coord = self.rng.choice(candidates)
            if kind == "gambler":
                # His table against a wall with no door: the north if it can be
                # (he faces the room), else any of them
                missing = [s for s in Room.SIDES if s not in doors[coord]]
                side = "north" if "north" in missing else self.rng.choice(missing)
                self.rooms[coord] = SpecialRooms.generate_gambler_room(doors[coord], side, palette=self.palette,
                                                                  rng=self.rng)
                self.gambler_coord = coord
                continue
            if kind == "geode":
                self.rooms[coord] = SpecialRooms.generate_geode_room(doors[coord], palette=self.palette, rng=self.rng)
                self.geode_coord = coord
                continue
            if kind == "mender":
                side = self.rng.choice([s for s in ("west", "east") if s not in doors[coord]])
                self.rooms[coord] = SpecialRooms.generate_mender_room(doors[coord], side,
                                                                      palette=self.palette,
                                                                      rng=self.rng)
                self.mender_coord = coord
            elif kind == "apothecary":
                self.rooms[coord] = SpecialRooms.generate_apothecary_room(doors[coord], palette=self.palette,
                                                                          rng=self.rng)
                self.apothecary_coord = coord
            elif kind == "cleric":
                self.rooms[coord] = SpecialRooms.generate_cleric_room(doors[coord], palette=self.palette)
                self.cleric_coord = coord
            elif kind == "rogue":
                self.rooms[coord] = SpecialRooms.generate_rogue_room(doors[coord], palette=self.palette)
                self.rogue_coord = coord
            elif kind == "vat":
                self.rooms[coord] = SpecialRooms.generate_vat_room(doors[coord], palette=self.palette)
                self.vat_coord = coord
            elif kind == "tablet":
                self.rooms[coord] = SpecialRooms.generate_tablet_room(doors[coord], palette=self.palette,
                                                                      rng=self.rng)
                self.tablet_coord = coord
            elif kind == "forge":
                self.rooms[coord] = SpecialRooms.generate_forge_room(doors[coord], palette=self.palette,
                                                                     rng=self.rng)
                self.forge_coord = coord
            elif kind == "traveler":
                self.rooms[coord] = SpecialRooms.generate_traveler_room(doors[coord], palette=self.palette)
                self.traveler_coord = coord
            elif kind == "master":
                self.rooms[coord] = SpecialRooms.generate_master_room(doors[coord], palette=self.palette,
                                                                      rng=self.rng,
                                                                      master_blade=not self.master_blade_sold)
                self.master_coord = coord
            elif kind == "hunter":
                self.rooms[coord] = SpecialRooms.generate_hunter_room(doors[coord], palette=self.palette)
                self.hunter_coord = coord
            elif kind == "maid":
                self.rooms[coord] = SpecialRooms.generate_maid_room(doors[coord], palette=self.palette,
                                                                    rng=self.rng)
                self.maid_coord = coord
                if self.maid_test:
                    # (Debug: a second one next door, if it can be; anywhere free if not)
                    free = free_rooms()
                    beside = [self.through(coord, side) for side in doors[coord]]
                    beside = [c for c in beside if c in free] or free
                    if beside:
                        second = self.rng.choice(beside)
                        self.rooms[second] = SpecialRooms.generate_maid_room(doors[second], palette=self.palette,
                                                                             rng=self.rng)
                        self.maid_coord2 = second
            elif kind == "altar":
                self.rooms[coord] = SpecialRooms.generate_altar_room(doors[coord], palette=self.palette)
                self.altar_coord = coord
            elif kind == "graves":
                self.rooms[coord] = SpecialRooms.generate_grave_room(doors[coord], palette=self.palette,
                                                                     rng=self.rng)
                self.graves_coord = coord
            else:
                self.rooms[coord] = SpecialRooms.generate_slot_room(doors[coord], palette=self.palette)
                self.slots_coord = coord

        for _ in range(self.statue_count if self.statue_room else 0):   # (Saint's Memorials: besides the others, always here)
            candidates = free_rooms()
            if candidates:
                coord = self.rng.choice(candidates)
                self.rooms[coord] = SpecialRooms.generate_statue_room(doors[coord], palette=self.palette)
                self.statue_coords.append(coord)
                self.statue_coord = self.statue_coord or coord

        self._place_traps_and_rewards(placed, doors)

    def _can_have(self, kind):
        """True if this floor can have the special room `kind`."""
        return {"sea": self.sea_room_chance > 0, "duel": self.duel_room_chance > 0,
                "altar": self.altar_chance > 0, "slots": self.slot_room,
                "graves": self.grave_room, "mender": self.mender_room,
                "apothecary": self.apothecary_room, "gambler": self.gambler_room, "geode": self.geode_room,
                "hunter": self.hunter_room, "maid": self.maid_room, "master": self.master_room,
                "traveler": self.traveler_room, "forge": self.forge_room,
                "tablet": self.tablet_room, "cleric": self.cleric_room, "rogue": self.rogue_room,
                "vat": self.vat_room}[kind]

    def _choose_specials(self):
        """Which special rooms this floor gets: SPECIAL_ROOMS_BY_TIER of them (as many
        as it can have, if fewer, after topping up from `spare_specials`), of
        the kinds it can have, picked at random (any it's sure to have first:
        chance 1, the Witch Hunter's when `hunter_sure`, the Maid's under
        `maid_test`)."""
        kinds = [k for k in SPECIAL_KINDS if self._can_have(k)]
        count = self.rng.randint(*SPECIAL_ROOMS_BY_TIER.get(self.tier, SPECIAL_ROOMS))
        if len(kinds) < count and self.spare_specials:
            # Too few kinds for this tier's count: any-biome rooms that missed
            # their roll make up the difference (never the Bone Mender and the
            # Apothecary both)
            spare = list(self.spare_specials)
            self.rng.shuffle(spare)
            for kind in spare:
                if len(kinds) >= count:
                    break
                if kind == "mender" and "apothecary" in kinds or kind == "apothecary" and "mender" in kinds:
                    continue
                setattr(self, "slot_room" if kind == "slots" else f"{kind}_room", True)
                kinds.append(kind)
        if not kinds:
            return []
        count = min(len(kinds), count)
        sure = [k for k in kinds if {"sea": self.sea_room_chance, "duel": self.duel_room_chance,
                                     "altar": self.altar_chance}.get(k, 0) >= 1.0
                or (k == "hunter" and self.hunter_sure) or (k == "maid" and self.maid_test)]
        rest = [k for k in kinds if k not in sure]
        self.rng.shuffle(rest)
        return (sure + rest)[:max(count, len(sure))]

    def _steps_from_start(self, doors):
        """How many doors it takes to walk from the start to each coord."""
        steps = {self.start_coord: 0}
        frontier = [self.start_coord]
        while frontier:
            coord = frontier.pop(0)
            for side in doors.get(coord, ()):
                nxt = self.through(coord, side)
                if nxt in doors and nxt not in steps:
                    steps[nxt] = steps[coord] + 1
                    frontier.append(nxt)
        return steps

    def _place_traps_and_rewards(self, placed, doors):
        """Turn TRAP_ROOMS_BY_TIER normal rooms into trap rooms (rebuilt
        with their trap's own layout and no enemies; never dark, so the trap
        can be seen; under `loop_trap` the first is the Endless Crossing),
        then mark REWARD_ROOMS_PER_DUNGEON of the others as reward rooms, and
        plan the Specimen Vault's password if the floor has it."""
        special = {self.sea_coord, self.duel_coord, self.portal_coord, self.altar_coord,
                   self.mender_coord, self.apothecary_coord, self.hunter_coord, self.maid_coord, self.maid_coord2,
                   self.slots_coord, self.graves_coord, self.gambler_coord, self.geode_coord, self.master_coord,
                   self.traveler_coord, self.forge_coord, self.tablet_coord,
                   self.cleric_coord, self.rogue_coord, self.vat_coord, *self.statue_coords}
        normal = [c for c in placed if c not in special and self.rooms[c].enemy_spawns]
        self.rng.shuffle(normal)
        count = self.rng.randint(*TRAP_ROOMS_BY_TIER.get(self.tier, TRAP_ROOMS_PER_DUNGEON))
        self.trap_coords = normal[:max(count, 1 if self.loop_trap else 0)]
        for i, coord in enumerate(self.trap_coords):
            kind = "endless_crossing" if self.loop_trap and i == 0 else self.rng.choice(TRAP_KINDS)
            self.rooms[coord] = Room.generate_trap_room(kind, doors[coord], palette=self.palette,
                                                        rng=self.rng)
        # Reward rooms: a few of the other normal rooms (ones with enemies)
        others = [c for c in normal if c not in self.trap_coords]
        self.rng.shuffle(others)
        self.reward_coords = others[:self.rng.randint(*REWARD_ROOMS_PER_DUNGEON)]
        for coord in self.reward_coords:
            self.rooms[coord].reward_chest = True
        if self.vat_coord is not None:
            self._plan_vat_password()

    def _plan_vat_password(self):
        """The Specimen Vault's password (four random digits), and which
        rooms' reward chests give its four Torn Slips: four of the reward
        rooms and trap rooms (each gives a chest), at random (if there are
        fewer than four, some give more than one slip)."""
        self.vat_password = "".join(str(self.rng.randint(0, 9)) for _ in range(4))
        sources = list(self.reward_coords) + list(self.trap_coords)
        self.rng.shuffle(sources)
        self.slip_rooms = {}
        for slot in range(1, 5):
            if sources:
                self.slip_rooms.setdefault(sources[(slot - 1) % len(sources)], []).append(slot)

    def _pick_layout(self, coord):
        """
        Choose a layout for the room at `coord`: never the same as a room
        next to it, and favoring layouts used the fewest times so far, so
        a dungeon of 10+ rooms uses every layout before repeating any.
        """
        adjacent = {self.rooms[n].name
                    for n in (self.neighbor_coord(coord, s) for s in Room.SIDES)
                    if n in self.rooms}
        choices = [n for n in Room.LAYOUTS if n not in adjacent]

        used = {}
        for room in self.rooms.values():
            used[room.name] = used.get(room.name, 0) + 1
        fewest = min(used.get(n, 0) for n in choices)
        return self.rng.choice([n for n in choices if used.get(n, 0) == fewest])

    # --- Debug ------------------------------------------------------------- #
    MAP_SYMBOLS = {
        "player":        "@",
        "start":         "S",
        "room":          "#",
        "bridge_ew":     "-",       # Normal-size bridge, east-west
        "bridge_ns":     "|",       # Normal-size bridge, north-south
        "long_ew":       "=",       # Double-length bridge, east-west
        "long_ns":       "H",       # Double-length bridge, north-south
        "miniboss":      "K",       # The bridge the Black Knight waits on
        "sea":           "~",       # The sea room (Scourge of the Sea)
        "boss":          "B",       # A boss's room (any of BOSS_ROOMS: the angel, Sail...)
        "duel":          "C",       # The duel room (Swordmaster Comatus)
        "trap":          "T",       # A trap room
        "reward":        "+",       # A room that gives a chest when cleared
        "shop":          "M",       # The merchant's shop room
        "portal":        "O",       # The portal room (on to a new dungeon)
        "arena":         "A",       # An Arena (all four of its cells)
    }

    def map_symbol(self, coord):
        """The map character for one grid cell (see MAP_SYMBOLS)."""
        sym = self.MAP_SYMBOLS
        if coord == self.current_coord:
            return sym["player"]
        if coord == self.start_coord:
            return sym["start"]
        if coord in self.extensions:             # A long bridge's second cell
            coord = self.extensions[coord]
        room = self.rooms.get(coord)
        if room is None:
            return " "
        if room.arena:
            return sym["arena"]
        if coord in self.hallways:
            if room.miniboss and not room.miniboss_triggered:
                return sym["miniboss"]
            east_west = "east" in room.doors
            if room.is_long:
                return sym["long_ew"] if east_west else sym["long_ns"]
            return sym["bridge_ew"] if east_west else sym["bridge_ns"]
        if room.miniboss == "sea":
            return sym["sea"]
        if room.miniboss in BOSS_ROOMS:
            return sym["boss"]
        if room.miniboss == "comatus":
            return sym["duel"]
        if room.trap is not None:
            return sym["trap"]
        if room.shop_stock is not None:
            return sym["shop"]
        if room.portal_spot is not None:
            return sym["portal"]
        if room.reward_chest:
            return sym["reward"]
        return sym["room"]

    def map_string(self, legend=True):
        """A text map of the dungeon, one character per grid cell (see
        MAP_SYMBOLS): rooms, the start, the player, bridges (long ones and
        the miniboss's marked apart) and the special kinds of room. Adds a
        legend and a count of what's on the floor unless legend=False."""
        xs = [x for x, _ in list(self.rooms) + list(self.extensions)]
        ys = [y for _, y in list(self.rooms) + list(self.extensions)]
        lines = []
        for y in range(min(ys), max(ys) + 1):
            line = "".join(self.map_symbol((x, y)) for x in range(min(xs), max(xs) + 1))
            lines.append(line.rstrip())
        if legend:
            s = self.MAP_SYMBOLS
            lines.append(f"  {s['player']} you  {s['start']} start  {s['room']} room  "
                         f"{s['bridge_ew']}{s['bridge_ns']} bridge  "
                         f"{s['long_ew']}{s['long_ns']} LONG bridge  "
                         f"{s['miniboss']} miniboss bridge  {s['sea']} sea room  "
                         f"{s['boss']} boss room  {s['duel']} duel room  "
                         f"{s['trap']} trap room  {s['reward']} reward room  "
                         f"{s['shop']} shop  {s['portal']} portal")
            hallways = [self.rooms[c] for c in self.hallways]
            long_bridges = [r for r in hallways if r.is_long]
            long_spots = ", ".join(
                f"{c} {'E-W' if 'east' in self.rooms[c].doors else 'N-S'}"
                for c in sorted(self.hallways) if self.rooms[c].is_long)
            lines.append(f"  bridges: {len(hallways)}, long: {len(long_bridges)}"
                         + (f" at {long_spots}" if long_spots else "")
                         + (f"; miniboss at {self.miniboss_coord}"
                            if self.miniboss_coord else "")
                         + (f"; boss room at {self.boss_coord} (door {self.boss_door})"
                            if self.boss_coord else "")
                         + (f"; sea room at {self.sea_coord} "
                            f"({self.rooms[self.sea_coord].sea_side} side)"
                            if self.sea_coord else "")
                         + (f"; duel room at {self.duel_coord}"
                            if self.duel_coord else "")
                         + (f"; {dict(guardian='the Guardian', lucian='Lucian', ridico='Ridico', scourge='the Aquatic Scourge', devourer='the Devourer of Gods', plague_doctor='the Plague Doctor', glitch_double='the glitched double').get(self.big_boss, 'Sail')}'s room"
                            f" at {self.demon_coord} (door {self.demon_door})"
                            if self.demon_coord else ""))
        return "\n".join(lines)
