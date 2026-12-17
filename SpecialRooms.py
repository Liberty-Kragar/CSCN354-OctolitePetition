"""
SpecialRooms.py - The special rooms: rooms with no ordinary enemies, each
built around one thing. Every floor has some of them, how many by its tier
(Dungeon.SPECIAL_ROOMS_BY_TIER: one or two on the first, two or three on the
second, three to five on the third), of the kinds its biome and tier allow
(see Dungeon._choose_specials). This file
builds their layouts (generate_*_room, given to Dungeon.py) and what stands
in them (put in their room by Main.py the first time the player walks in).

    sea room      -- (the Sea) the "Drowned Hall": the west or east part of
                     the room is deep water (no door, nor any room beyond, on
                     that side); the Scourge of the Sea rises out of it (see
                     Enemy.SeaMiniboss and Main.py).
    duel room     -- (the Cave) "Swordmaster's Hall": a raised platform
                     against its north wall (no door there), where
                     Swordmaster Comatus waits to be challenged.
    Profaned Altar -- (the first tier) a great altar of dark stone, a stone
                     bowl of blood before it (ProfanedAltar). Using it asks
                     the player whether to pray, and what it will cost them
                     (see Main.pray_at_altar): each prayer takes PRAYER_COST
                     of their most health times how many times they've
                     prayed (the first 10%, then 20%, then 30%...), and can
                     kill them. An altar can be prayed at only once; its bowl
                     is dry after. The third prayer of a run brings the
                     Blasphemed Icon (QuestItems.ICON), which opens a red
                     portal to the Graveyard out of the first tier.
    Slot Machine  -- (any biome) a
                     slot machine in the middle of the room
                     (SlotMachine). Each pull costs SLOT_BASE_PRICE gold, then
                     SLOT_PRICE_STEP more each time (raised in deeper dungeons
                     like any price), for a random prize (see
                     Main.use_slot_machine); after SLOT_MAX_PULLS it's done.

    Bone Mender   -- (any biome) a masked healer standing on a bloodied white
                     tarp against the room's west or east wall (no door on
                     that side, like the merchant's), his back to the room
                     (BoneMender; the tarp: paint_tarp). Talk
                     to him and he turns and offers two of his four services
                     (MENDER_SERVICES, picked when the floor is made, cheapest
                     first), each bought once, at prices raised in deeper
                     dungeons like any other (see Main.mender_service).
                     Warned about him by the Apothecary, the player can ask
                     him about it: he panics and teleports away, and isn't
                     seen again that run (Player.mender_fled).

    Apothecary    -- (any biome; never on the same floor as the Bone Mender)
                     a young woman grinding a poultice on a clean tarp in the
                     middle of the room (Apothecary; the tarp:
                     paint_clean_tarp). She helps once, for free: heals
                     APOTHECARY_HEAL of the player's most health, or gives
                     what she can spare (none or one Healing Potion). If
                     they've met the Bone Mender earlier in the run, she asks
                     about him first, and may warn them off him. Met again
                     after he's fled, she asks whether they've seen him since:
                     told he ran, she's sure he's Trousseau, and gives them
                     the Bloodied Key to his lab (QuestItems.BLOODIED_KEY);
                     too deep for the key to be of use (the third tier), she
                     keeps it and laments that his lab is out of reach.

    Witch Hunter  -- (the Library and the Graveyard) "Hunter's Vigil": a small altar in the
                     middle of the room (HunterAltar), the Witch Hunter
                     standing before it (WitchHunter). He asks the player to
                     hunt the Junior Witches and gives them the
                     Witch Bounty (QuestItems.WITCH_BOUNTY: BOUNTY_WITCHES of
                     them, counting down as they fall). Brought back
                     complete (the Completed Bounty), he pays HUNTER_GOLD and
                     a melee weapon (HUNTER_WEAPONS, by rarity). A floor's
                     odds of his room: Dungeon.HUNTER_CHANCE, much better
                     (HUNTER_BOOSTED_CHANCE) after a bounty's finished on a
                     floor without him. Once a bounty's handed in, his room
                     doesn't come up again that run (nor, once the Blasphemed
                     Icon's been got, does the Profaned Altar's).

    Maid's room   -- (the Library and the Castle) "Untidy Hall": rubbish all
                     over the floor (paint_clutter), and a maid in the middle
                     beside her broom and bucket (SakuyaNPC). Agree to let her
                     "cut loose" and she vanishes, the doors lock, and a circle
                     of cutting lines sweeps the room; then she returns as the
                     boss Sakuya (Enemy.SakuyaBoss; see Main.start_maid_event).

    Gambler's Den -- (the biomes with "gambler_room" in Biome.FEATURES: the
                     Library, the Castle, the Crossroads and Hell) a room with
                     at least one wall without a door; against one of them, a
                     card table (GamblerTable) with the Gambler behind it
                     (Gambler), looking into the room. He always offers a hand
                     of blackjack (Blackjack.py: a wager, then the hand;
                     GAMES_PER_SPAWN of them a room, or until the player
                     has won WINS_PER_SPAWN) and sells Golden Dice
                     (die_price; DICE_PER_SPAWN of them a room), kept
                     (Player.golden_dice) to reroll the Boons offered on a
                     loading screen or by the Old Master's Retrain.

    Crystal Hollow -- (the Cave) a great geode in the middle of a room
                     broken up by a few clumps of rock wall
                     (Enemy.Geode, put there by Main.py). Strike it: every
                     Enemy.Geode.QUAKE_EVERY damage it takes, the cave shakes
                     and stalactites fall all round the room (rubble flying
                     from some); broken, it spills a spray of coins.

    Saint's Memorial -- (the Graveyard: every floor but its last, besides its
                     other special rooms) a weathered angel statue near the
                     middle (AngelStatue), memorializing the saint sealed away
                     in the Graveyard (Ceraphina), and the Cursed Soul
                     (Enemy.CursedSoul) standing before it, facing it. He
                     asks the player to pray to her: each prayer (one a floor)
                     purifies the Blasphemed Icon a little
                     (Player.statue_prayers). The fourth turns him hostile: a
                     miniboss fight.

    grave room    -- (the Graveyard) "Forgotten Graves": GRAVE_COUNT graves
                     (Grave: a headstone, a stone cross, a cracked slab or a
                     wooden cross, over a mound of earth), each of which the
                     player can dig up (see Main.dig_grave) for what's buried
                     there (GRAVE_ODDS): nothing, gold, a consumable, or the
                     dead (zombies, or an Armored Zombie).

    Old Master    -- (any biome) training gear in the middle of the room (a
                     rack of practice swords, a straw dummy, weights:
                     TrainingGear), the Old Master standing before it
                     (OldMaster). Talk to him and he offers two of his
                     services (MASTER_SERVICES, cheapest first), each bought
                     once, at prices raised in deeper dungeons: always Retrain
                     (swap one of the player's Boons for one of three new
                     ones, rerollable with a Golden Die: RetrainUI), and one
                     of Spar (a Melee, Lunge, Cleaving or Reach Boon), Old
                     Weapon (a melee weapon, by rarity) or Master's Weapon
                     (the Unique Master Blade: Weapons.SwordBeam). See
                     Main.master_service.

    Collapsed Traveler -- (Hell, but never its last floor, where he waits as
                     Demon Lord Sail; once a run) an empty room but for Sail,
                     collapsed in the middle of it (CollapsedTraveler). He
                     weakly asks for a Healing Potion; given one, he gets up,
                     tells the player why he's come to Hell, introduces
                     himself and asks to come along. Accepted, he fights at
                     their side for the rest of the floor (Allies.SailAlly).

    Infernal Forge -- (Hell) a great lava pit, forge machinery round it
                     (ForgeMachine), and an iron bridge out over it. At the
                     bridge's end the player can throw one of their two
                     weapons into the lava (ForgeLava): the slot's left empty,
                     and the lava churns, then spits back a weapon of the same
                     class (by rarity) or gold worth what the merchant would
                     charge for the one thrown, on this floor. See
                     Main.forge_sacrifice and Main.forge_reward.

    Dark Tablet   -- (any biome) a lectern of dark stone in the middle of the
                     room, blood dripping down it, a carved slab atop it
                     (DarkTablet). Read, it offers knowledge for life:
                     TABLET_COST of the player's max health, for good, for a
                     random Boon of any kind (Main.tablet_deal). Once; and it
                     won't take the last of anyone's life.

    Pilgrim's Rest -- (Heaven, once a run) a cleric kneeling in prayer in a
                     pool of light (Cleric). She came on a pilgrimage, found
                     Heaven overrun, and stays to help travelers: a Priest she
                     gladly joins; anyone at half health or less she offers
                     to; others she must turn away. Joined, she's Ophelia, an
                     ally who stays with the player from floor to floor till
                     she's beaten: she heals them now and then, and sends
                     seeking orbs of light from her staff (Allies.OpheliaAlly).

    Thieves' Cache -- (any biome, until he's joined the player) a rogue leaning
                     by his stash of stolen goods (Rogue). He offers to work
                     together: a Thief he takes on gladly; anyone else only
                     while they hold ROGUE_JOIN_GOLD (a price). Joined, he's
                     Therion, an ally who stays with the player from floor to
                     floor till he's beaten (Allies.TherionAlly).

    Specimen Vault -- (the Lab) a great vat of green liquid, something
                     floating in it (VatTank), and its console (VatConsole):
                     a four-digit password (VatConsoleUI; VAT_TRIES wrong and
                     it locks for good). Its digits come on four Torn Slips
                     from the floor's reward and trap rooms' chests (see
                     Dungeon._plan_vat_password). Opened, the vat drains and
                     gives its reward (Main.open_vat, Main.vat_reward).

Each special room's parts: its layout and generate_*_room here (marking where
its centerpiece stands, e.g. room.altar_spot), its centerpiece's class here,
its kind in Dungeon (SPECIAL_KINDS, _choose_specials, and where it's placed in
_build), and Main.enter_current_room putting its centerpiece in the first time
the player walks in.

Usage:
    room = SpecialRooms.generate_altar_room(doors, palette)
    altar = SpecialRooms.ProfanedAltar(room.altar_spot)
    objects.add(altar)              # Drawn and used like a chest
"""

import math
import random

import pygame

import Assets
import Dialogue
import Progression
import QuestItems
import Room

# --------------------------------------------------------------------------- #
# The sea room
# --------------------------------------------------------------------------- #
SEA_ROOM_NAME = "Drowned Hall"
# The sea room's shoreline is random: each row of deep water reaches a
# random number of columns in from the outer wall, wandering by at most one
# column from the row above.
SEA_DEPTH_RANGE = (6, 11)       # Columns of water in a row (of 23 inside the
                                # walls, so never more than half is flooded)
SEA_BOSS_ROWS = range(5, 14)    # Rows the Scourge rises in: at least
SEA_BOSS_MIN_DEPTH = 8          # this deep, so it's in the water
SEA_DOOR_MAX_DEPTH = 10         # Rows by the north/south doorways stop short
                                # of the doorway columns, so those stay dry


def sea_depths(rng=random):
    """How many columns of water each inside row (1..GRID_ROWS-2) gets: a
    random wander within SEA_DEPTH_RANGE, kept SEA_BOSS_MIN_DEPTH deep where
    the boss rises and clear of the north/south doorway columns at the
    top and bottom. Returns {row: depth}."""
    low, high = SEA_DEPTH_RANGE
    door_cols, _ = Room.door_lines(Room.GRID_COLS, Room.GRID_ROWS)
    # Water in a top/bottom row must stop before the doorway columns
    # (counted from either wall, since the doorways are centered).
    door_limit = min(SEA_DOOR_MAX_DEPTH, min(door_cols) - 1)
    near_doors = {r for t in (Room.APPROACH_TILES["north"] + Room.APPROACH_TILES["south"])
                  for r in (t[1] - 1, t[1], t[1] + 1)}
    depths = {}
    depth = rng.randint(low + 2, high - 1)
    for row in range(1, Room.GRID_ROWS - 1):
        depth += rng.choice((-1, 0, 0, 1))
        top = door_limit if row in near_doors else high
        bottom = SEA_BOSS_MIN_DEPTH if row in SEA_BOSS_ROWS else low
        depth = max(bottom, min(top, depth))
        depths[row] = depth
    return depths


def sea_layout(water_side, rng=random):
    """The sea room: an open room with deep water along its `water_side`
    ("west" or "east"), with a random, uneven shoreline (see sea_depths).
    There's no wall on that side: the sea runs on out of the room (and no
    room lies beyond it: see Dungeon._build). The player spawn marker sits
    on the dry side (the layout needs one; it isn't used)."""
    cols, rows = Room.GRID_COLS, Room.GRID_ROWS
    grid = [[Room.FLOOR] * cols for _ in range(rows)]
    for r in range(rows):
        grid[r][0] = grid[r][cols - 1] = Room.WALL
    for c in range(cols):
        grid[0][c] = grid[rows - 1][c] = Room.WALL
    for r, depth in sea_depths(rng).items():
        # (Counted from where the wall would be, out to the room's edge)
        span = range(0, 1 + depth) if water_side == "west" else range(cols - 1 - depth, cols)
        for c in span:
            grid[r][c] = Room.DEEP_WATER
    spawn_col = cols - 6 if water_side == "west" else 5
    grid[rows // 2][spawn_col] = Room.PLAYER_SPAWN
    return ["".join(row) for row in grid]


def generate_sea_room(doors, water_side, palette=None, rng=random):
    """Build the sea room. `water_side` is "west" or "east" and must not be
    one of `doors` (the deep water fills that side). The room has no enemy
    spawns; Dungeon.py marks it as the Scourge of the Sea's (room.miniboss).
    `rng` shapes the shore."""
    if water_side not in ("west", "east"):
        raise ValueError(f"The sea must be on the west or east, got {water_side!r}")
    if water_side in doors:
        raise ValueError(f"A sea room can't have a {water_side} door")
    room = Room.Room(SEA_ROOM_NAME, sea_layout(water_side, rng), doors, palette,
                     open_sides=[s for s in Room.SIDES if s != water_side])
    room.sea_side = water_side
    return room


# --------------------------------------------------------------------------- #
# The duel room
# --------------------------------------------------------------------------- #
DUEL_ROOM_NAME = "Swordmaster's Hall"
# Open floor, and against the north wall a small raised platform (^) with a
# ledge (=) round it and stairs (s) up the front middle. Comatus stands on
# it (see DUEL_NPC_TILE). It never gets a north door.
DUEL_LAYOUT = [
    "#########################",
    "#.......=^^^^^^^=.......#",
    "#.......=^^^^^^^=.......#",
    "#.......=^^^^^^^=.......#",
    "#.......=^^^^^^^=.......#",
    "#.......=^^^^^^^=.......#",
    "#.......===sss===.......#",
    "#.......................#",
    "#.......................#",
    "#.......................#",
    "#.......................#",
    "#.......................#",
    "#...........P...........#",
    "#.......................#",
    "#.......................#",
    "#.......................#",
    "#.......................#",
    "#.......................#",
    "#########################",
]
DUEL_NPC_TILE = (12, 4)         # Comatus's feet are at the bottom of this tile


def generate_duel_room(doors, palette=None):
    """Build the duel room (the Cave). It must not have a north
    door (the platform is there). No enemy spawns; Dungeon.py marks it as
    Swordmaster Comatus's (room.miniboss), and Main.enter_current_room puts
    him on the platform (npc_spot)."""
    if "north" in doors:
        raise ValueError("The duel room can't have a north door")
    room = Room.Room(DUEL_ROOM_NAME, DUEL_LAYOUT, doors, palette,
                     open_sides=[s for s in Room.SIDES if s != "north"])
    room.npc_spot = Room.tile_rect(*DUEL_NPC_TILE).midbottom
    return room


# --------------------------------------------------------------------------- #
# The Profaned Altar's room
# --------------------------------------------------------------------------- #
ALTAR_ROOM_NAME = "Profaned Altar"


def generate_altar_room(doors, palette=None):
    """A Profaned Altar's room: empty floor, but for the altar (and its bowl
    of blood) standing a little above its middle (altar_spot; the altar
    itself, ProfanedAltar, is put there by Main.py). No enemies."""
    room = Room.Room(ALTAR_ROOM_NAME, Room.spike_hall_layout(), doors, palette)
    room.altar_spot = (room.rect.centerx, room.rect.centery - Room.TILE_SIZE)
    return room


# --- The Profaned Altar ------------------------------------------------------ #
INTERACT_RANGE = 100            # Pixels from the bowl it can be used from
SIZE = (132, 104)               # Pixels: the drawing (altar and bowl), before SCALE...
HITBOX = (120, 74)              # ...and the solid part of it
SCALE = 1.5                     # Drawn this many times that size (a great altar)

PROFANED_STONE = (62, 56, 62)
STONE_TOP = (92, 84, 90)
PROFANED_STONE_DARK = (34, 30, 36)
PROFANED_STONE_LIGHT = (122, 112, 118)
PROFANED_CLOTH = (118, 20, 30)
CLOTH_DARK = (72, 10, 18)
GOLD = (196, 160, 80)
CANDLE = (226, 214, 180)
FLAME = (255, 200, 90)
FLAME_CORE = (255, 246, 210)
PROFANED_BLOOD = (128, 8, 18)
PROFANED_BLOOD_DARK = (70, 4, 10)
BLOOD_SHINE = (214, 70, 70)
DRY = (44, 32, 34)


class ProfanedAltar(pygame.sprite.Sprite):
    """The altar and its bowl (see the module docstring). Solid; used with E."""

    INTERACT_RANGE = INTERACT_RANGE
    INTERACT_PROMPT = "Approach"
    solid = True

    def __init__(self, spot):
        super().__init__()
        self.hitbox = pygame.Rect((0, 0), (round(HITBOX[0] * SCALE), round(HITBOX[1] * SCALE)))
        self.hitbox.center = (round(spot[0]), round(spot[1]))
        self.used = False               # Prayed at already (its bowl's dry)
        self.time = random.uniform(0, 10)
        self.image = None
        self.rect = None
        self._draw()

    # --- Using it ----------------------------------------------------------- #
    def interact_point(self):
        return self.hitbox.centerx, self.hitbox.bottom

    def prompt_anchor(self):
        return self.hitbox.centerx, self.hitbox.top - round(26 * SCALE)

    def can_interact(self):
        return not self.used

    def interact(self, game):
        return game.pray_at_altar(self)

    def drain(self):
        """It's been prayed at: its bowl runs dry."""
        self.used = True
        self._draw()

    def update(self, dt, *_):
        self.time += dt
        if int(self.time * 8) != int((self.time - dt) * 8):
            self._draw()                # (Its candles flicker; its blood shimmers)

    # --- Drawing ------------------------------------------------------------ #
    def _draw(self):
        w, h = SIZE
        image = pygame.Surface(SIZE, pygame.SRCALPHA)
        flick = 0.5 + 0.5 * math.sin(self.time * 11)
        # Blood spattered on the floor about it
        rng = random.Random(7)
        for _ in range(9):
            x, y = rng.randint(6, w - 12), rng.randint(h - 30, h - 6)
            pygame.draw.ellipse(image, (*PROFANED_BLOOD_DARK, 170), (x, y, rng.randint(5, 12), rng.randint(3, 6)))
        # The altar: a great block of stone, its top slab lighter, a red
        # runner hanging down its front, blood running down from the top
        body = pygame.Rect(8, 14, w - 16, 52)
        pygame.draw.rect(image, PROFANED_STONE_DARK, body.inflate(4, 4), border_radius=4)
        pygame.draw.rect(image, PROFANED_STONE, body, border_radius=3)
        top = pygame.Rect(body.left - 4, body.top - 6, body.width + 8, 14)
        pygame.draw.rect(image, PROFANED_STONE_DARK, top.inflate(2, 2), border_radius=3)
        pygame.draw.rect(image, STONE_TOP, top, border_radius=3)
        pygame.draw.line(image, PROFANED_STONE_LIGHT, (top.left + 3, top.top + 2), (top.right - 4, top.top + 2), 2)
        for x in (body.left + 10, body.right - 18):         # Carved panels
            panel = pygame.Rect(x, body.top + 16, 8, body.height - 22)
            pygame.draw.rect(image, PROFANED_STONE_DARK, panel, 1, border_radius=2)
        runner = pygame.Rect(w // 2 - 13, top.top + 2, 26, body.bottom - top.top - 4)
        pygame.draw.rect(image, PROFANED_CLOTH, runner)
        pygame.draw.rect(image, CLOTH_DARK, runner, 2)
        pygame.draw.polygon(image, PROFANED_CLOTH, [(runner.left, runner.bottom), (runner.centerx, runner.bottom + 7),
                                           (runner.right, runner.bottom)])
        pygame.draw.line(image, GOLD, (runner.left + 4, runner.top + 10), (runner.right - 4, runner.top + 10), 1)
        cx, cy = runner.centerx, runner.top + 22             # A small inverted cross, in gold thread
        pygame.draw.line(image, GOLD, (cx, cy - 8), (cx, cy + 8), 2)
        pygame.draw.line(image, GOLD, (cx - 5, cy + 3), (cx + 5, cy + 3), 2)
        for x, length in ((body.left + 26, 22), (body.left + 34, 14), (body.right - 30, 26), (body.right - 38, 12)):
            pygame.draw.line(image, PROFANED_BLOOD, (x, top.bottom), (x, top.bottom + length), 2)
            pygame.draw.circle(image, PROFANED_BLOOD, (x, top.bottom + length), 2)
        # Candles at its corners, guttering
        for x in (top.left + 8, top.right - 12):
            pygame.draw.rect(image, CANDLE, (x, top.top - 12, 5, 13))
            pygame.draw.rect(image, (180, 168, 140), (x, top.top - 12, 5, 13), 1)
            fh = 5 + round(3 * flick)
            pygame.draw.ellipse(image, FLAME, (x - 1, top.top - 13 - fh, 7, fh + 2))
            pygame.draw.ellipse(image, FLAME_CORE, (x + 1, top.top - 11 - fh // 2, 3, fh // 2 + 1))
        # The bowl, in front: a stone basin brimming with blood (or dry)
        bowl = pygame.Rect(w // 2 - 24, body.bottom - 6, 48, 26)
        pygame.draw.ellipse(image, PROFANED_STONE_DARK, bowl.move(0, 4))
        pygame.draw.ellipse(image, STONE_TOP, bowl)
        pygame.draw.ellipse(image, PROFANED_STONE_DARK, bowl, 2)
        inner = bowl.inflate(-10, -9)
        if self.used:
            pygame.draw.ellipse(image, DRY, inner)
            pygame.draw.ellipse(image, PROFANED_BLOOD_DARK, inner, 1)          # (A dried ring)
        else:
            pygame.draw.ellipse(image, PROFANED_BLOOD, inner)
            pygame.draw.ellipse(image, PROFANED_BLOOD_DARK, inner, 2)
            shine = 3 + round(2 * flick)
            pygame.draw.ellipse(image, BLOOD_SHINE, (inner.left + 6, inner.top + 3, 9 + shine, 3))
        self.image = pygame.transform.scale_by(image, SCALE)     # (Nearest: stays crisp)
        self.rect = self.image.get_rect(midbottom=(self.hitbox.centerx, self.hitbox.bottom + round(16 * SCALE)))


# --------------------------------------------------------------------------- #
# The Slot Machine's room
# --------------------------------------------------------------------------- #
SLOT_ROOM_NAME = "Slot Machine"
SLOT_BASE_PRICE = 10            # Gold for the first pull (raised in deeper dungeons)...
SLOT_PRICE_STEP = 10            # ...and this much more for each pull after
SLOT_MAX_PULLS = 10             # Pulls a machine has in it
# What a pull wins, and how often: nothing, a little gold (SLOT_GOLD), a
# jackpot (SLOT_JACKPOT_GOLD: three sevens), a weapon, a consumable or a Boon
# (see Main.slot_payout). Gold is scaled like any gold.
SLOT_ODDS = {"nothing": 0.30, "gold": 0.25, "jackpot": 0.10, "weapon": 0.20, "consumable": 0.10,
             "boon": 0.05}
SLOT_GOLD = (10, 100)
SLOT_JACKPOT_GOLD = (100, 500)
SLOT_SPIN_TIME = 1.3            # Seconds its reels spin before they stop on the result
SLOT_INTERACT_RANGE = 80
SLOT_SIZE = (84, 116)           # Pixels: the machine as drawn, before SLOT_SCALE...
SLOT_HITBOX = (72, 56)          # ...and the solid part of it (its foot)
SLOT_SCALE = 1.25
SLOT_SHADOW = 104               # Pixels across the shadow on the floor under it (Main.render_world)

CABINET = (168, 28, 40)
CABINET_DARK = (96, 14, 22)
TRIM = (230, 186, 80)
TRIM_DARK = (150, 110, 40)
REEL_BG = (246, 242, 232)
LIGHT_ON = (255, 230, 120)
LIGHT_OFF = (90, 70, 40)
# The symbols on its reels; three of a kind for a prize (SLOT_PRIZE_SYMBOL)
SLOT_SYMBOLS = ("cherry", "bell", "seven", "coin", "sword", "potion", "star")
SLOT_PRIZE_SYMBOL = {"gold": "coin", "jackpot": "seven", "weapon": "sword", "consumable": "potion",
                     "boon": "star"}


def generate_slot_room(doors, palette=None):
    """The Slot Machine's room: empty floor, but for the machine in the
    middle (slot_spot; the machine itself, SlotMachine, is put there by
    Main.py). No enemies."""
    room = Room.Room(SLOT_ROOM_NAME, Room.spike_hall_layout(), doors, palette)
    room.slot_spot = (room.rect.centerx, room.rect.centery - Room.TILE_SIZE // 2)
    return room


def _draw_symbol(surface, kind, center, size):
    """One of the reels' symbols, `size` pixels across, at `center`."""
    x, y = center
    h = size // 2
    if kind == "cherry":
        pygame.draw.line(surface, (60, 120, 50), (x - 3, y - 1), (x + 2, y - h + 1), 2)
        pygame.draw.line(surface, (60, 120, 50), (x + 4, y), (x + 2, y - h + 1), 2)
        pygame.draw.circle(surface, (200, 20, 40), (x - 4, y + 3), h // 2 + 1)
        pygame.draw.circle(surface, (200, 20, 40), (x + 4, y + 4), h // 2 + 1)
    elif kind == "bell":
        pygame.draw.polygon(surface, (230, 180, 40), [(x - h + 2, y + h - 3), (x - h // 2, y - h + 3),
                                                      (x + h // 2, y - h + 3), (x + h - 2, y + h - 3)])
        pygame.draw.circle(surface, (150, 110, 20), (x, y + h - 2), 2)
    elif kind == "seven":
        pygame.draw.lines(surface, (210, 20, 30), False, [(x - h + 3, y - h + 3), (x + h - 3, y - h + 3),
                                                          (x - 1, y + h - 2)], 3)
    elif kind == "coin":
        pygame.draw.circle(surface, (240, 200, 60), center, h - 1)
        pygame.draw.circle(surface, (180, 130, 30), center, h - 1, 2)
        pygame.draw.line(surface, (180, 130, 30), (x, y - h // 2), (x, y + h // 2), 2)
    elif kind == "sword":
        pygame.draw.line(surface, (150, 160, 180), (x - h + 3, y + h - 3), (x + h - 2, y - h + 2), 3)
        pygame.draw.line(surface, (120, 80, 40), (x - h + 2, y + h - 6), (x - h + 7, y + h - 1), 3)
    elif kind == "potion":
        pygame.draw.circle(surface, (200, 40, 70), (x, y + 2), h - 2)
        pygame.draw.rect(surface, (180, 170, 160), (x - 2, y - h + 1, 5, 5))
    elif kind == "star":
        points = [pygame.math.Vector2(0, -(h - 1) if k % 2 == 0 else -(h - 1) * 0.45).rotate(36 * k) + center
                  for k in range(10)]
        pygame.draw.polygon(surface, (250, 210, 60), points)


class SlotMachine(pygame.sprite.Sprite):
    """A slot machine (see the module docstring): solid, used with E (see
    Main.use_slot_machine). A pull spins its reels for SLOT_SPIN_TIME; then
    they stop on the result (three of a kind for a prize) and Main pays out
    (pull's `on_done`). After SLOT_MAX_PULLS it's done: its lights go out."""

    INTERACT_RANGE = SLOT_INTERACT_RANGE
    INTERACT_PROMPT = "Play"
    solid = True

    def __init__(self, spot):
        super().__init__()
        self.hitbox = pygame.Rect((0, 0), (round(SLOT_HITBOX[0] * SLOT_SCALE),
                                           round(SLOT_HITBOX[1] * SLOT_SCALE)))
        self.hitbox.center = (round(spot[0]), round(spot[1]))
        self.pulls = 0
        self.spin = None                # Seconds into a spin, while it's spinning
        self.on_done = None             # (Main's payout, once the reels stop)
        self.reels = [random.choice(SLOT_SYMBOLS[:3]) for _ in range(3)]
        self.result = None
        self.time = 0.0
        self.image = None
        self.rect = None
        self._draw()

    @property
    def spent(self):
        """True once all its pulls are used up."""
        return self.pulls >= SLOT_MAX_PULLS

    # --- Using it ----------------------------------------------------------- #
    def interact_point(self):
        return self.hitbox.centerx, self.hitbox.bottom

    def prompt_anchor(self):
        return self.hitbox.centerx, self.rect.top - 4

    def can_interact(self):
        return not self.spent and self.spin is None

    def interact(self, game):
        return game.use_slot_machine(self)

    FOOT_SHADOW = SLOT_SHADOW

    def shadow_point(self):
        """Where its shadow goes: under the foot of its cabinet."""
        return self.hitbox.centerx, self.hitbox.bottom - 2

    def pull(self, outcome, on_done):
        """A pull: its reels spin, then stop on `outcome`'s symbols (three of
        a kind for a prize, a mismatch for nothing), and `on_done()` is called."""
        self.pulls += 1
        self.spin = 0.0
        self.on_done = on_done
        if outcome in SLOT_PRIZE_SYMBOL:
            self.result = [SLOT_PRIZE_SYMBOL[outcome]] * 3
        else:
            while True:
                self.result = [random.choice(SLOT_SYMBOLS[:4]) for _ in range(3)]
                if len(set(self.result)) > 1:
                    break

    def update(self, dt, *_):
        self.time += dt
        if self.spin is not None:
            self.spin += dt
            for i in range(3):          # Each reel stops a little after the one before
                if self.spin < SLOT_SPIN_TIME * (0.6 + 0.2 * i):
                    if int(self.spin * 14 + i) != int((self.spin - dt) * 14 + i):
                        self.reels[i] = random.choice(SLOT_SYMBOLS)
                else:
                    self.reels[i] = self.result[i]
            if self.spin >= SLOT_SPIN_TIME:
                self.spin = None
                done, self.on_done = self.on_done, None
                if done is not None:
                    done()
        self._draw()

    # --- Drawing ------------------------------------------------------------ #
    def _draw(self):
        w, h = SLOT_SIZE
        image = pygame.Surface(SLOT_SIZE, pygame.SRCALPHA)
        lit = not self.spent
        blink = int(self.time * (10 if self.spin is not None else 3))
        # Its marquee on top, ringed with lights
        top = pygame.Rect(6, 2, w - 12, 22)
        pygame.draw.rect(image, TRIM_DARK, top.inflate(2, 2), border_radius=6)
        pygame.draw.rect(image, CABINET_DARK, top, border_radius=6)
        for k in range(8):
            spot = (top.left + 5 + k * (top.width - 10) // 7, top.top + 4 if k % 2 else top.bottom - 4)
            on = lit and (k + blink) % 2 == 0
            pygame.draw.circle(image, LIGHT_ON if on else LIGHT_OFF, spot, 2)
        pygame.draw.rect(image, TRIM, (top.centerx - 14, top.centery - 4, 28, 8), border_radius=3)
        pygame.draw.line(image, CABINET_DARK, (top.centerx - 9, top.centery), (top.centerx + 9, top.centery), 2)
        # The cabinet
        body = pygame.Rect(8, top.bottom, w - 16, h - top.bottom - 8)
        pygame.draw.rect(image, CABINET_DARK, body.inflate(4, 2), border_radius=4)
        pygame.draw.rect(image, CABINET, body, border_radius=4)
        pygame.draw.line(image, (210, 70, 80), (body.left + 3, body.top + 3), (body.left + 3, body.bottom - 4), 2)
        # Its window: three reels
        window = pygame.Rect(body.left + 6, body.top + 10, body.width - 12, 26)
        pygame.draw.rect(image, TRIM, window.inflate(6, 6), border_radius=4)
        pygame.draw.rect(image, REEL_BG if lit else (150, 146, 138), window)
        for i in range(3):
            cell = pygame.Rect(window.left + i * window.width // 3, window.top, window.width // 3, window.height)
            if i:
                pygame.draw.line(image, TRIM_DARK, cell.topleft, cell.bottomleft, 1)
            _draw_symbol(image, self.reels[i], cell.center, 18)
        pygame.draw.line(image, (220, 60, 60, 160), (window.left, window.centery),
                         (window.right, window.centery), 1)       # The pay line
        # Its button and coin slot, and the tray below
        pygame.draw.circle(image, LIGHT_ON if lit else LIGHT_OFF, (body.left + 14, window.bottom + 16), 5)
        pygame.draw.rect(image, (30, 20, 20), (body.right - 22, window.bottom + 12, 10, 4))
        tray = pygame.Rect(body.left + 8, body.bottom - 20, body.width - 16, 12)
        pygame.draw.rect(image, TRIM_DARK, tray, border_radius=3)
        pygame.draw.rect(image, (40, 26, 22), tray.inflate(-4, -4), border_radius=2)
        # Its lever, on the right: pulled down while it spins
        pulled = self.spin is not None and self.spin < 0.35
        base = (body.right + 1, window.centery + 6)
        knob = (body.right + 6, window.bottom + 18) if pulled else (body.right + 6, top.bottom - 2)
        pygame.draw.line(image, (190, 190, 200), base, knob, 3)
        pygame.draw.circle(image, (210, 30, 40), knob, 5)
        pygame.draw.circle(image, (255, 140, 140), (knob[0] - 1, knob[1] - 2), 2)
        if not lit:                     # Done: a sign across its window
            sign = pygame.Rect(window.left - 2, window.centery - 6, window.width + 4, 12)
            pygame.draw.rect(image, (40, 30, 30), sign)
            pygame.draw.rect(image, TRIM_DARK, sign, 1)
            for k in range(5):
                pygame.draw.line(image, (190, 170, 120), (sign.left + 6 + k * 12, sign.centery),
                                 (sign.left + 12 + k * 12, sign.centery), 2)
        self.image = pygame.transform.scale_by(image, SLOT_SCALE)
        self.rect = self.image.get_rect(midbottom=(self.hitbox.centerx, self.hitbox.bottom + 4))


# --------------------------------------------------------------------------- #
# The grave room (the Graveyard)
# --------------------------------------------------------------------------- #
GRAVE_ROOM_NAME = "Forgotten Graves"
GRAVE_COUNT = (1, 3)
GRAVE_GAP = 4                   # Tiles apart (across the room's middle)
GRAVE_STYLES = ("headstone", "cross", "slab", "wooden")
# What digging one up turns up, and how often (see Main.dig_grave)
GRAVE_ODDS = {"nothing": 0.40, "gold": 0.20, "consumable": 0.10,
              "zombies": 0.20, "armored": 0.10}
GRAVE_GOLD = (100, 300)         # (Scaled like any gold)
GRAVE_ZOMBIES = (1, 3)
GRAVE_INTERACT_RANGE = 70
GRAVE_SIZE = (56, 76)           # Pixels: a grave as drawn, before GRAVE_SCALE...
GRAVE_HITBOX = (34, 20)         # ...and its stone (solid)
GRAVE_SCALE = 1.4

GRAVE_STONE = (118, 120, 128)
GRAVE_STONE_DARK = (66, 68, 76)
GRAVE_STONE_LIGHT = (160, 162, 170)
GRAVE_WOOD = (110, 78, 48)
GRAVE_WOOD_DARK = (64, 44, 28)
GRAVE_MOSS = (78, 104, 64)
EARTH = (70, 56, 42)
EARTH_DARK = (44, 34, 26)
EARTH_LIGHT = (96, 78, 58)
PIT = (16, 12, 10)


def generate_grave_room(doors, palette=None, rng=random):
    """The grave room: open floor, with GRAVE_COUNT graves (each a random
    style) in a row across its middle, a little out of line (grave_spots:
    [(x, y, style)], pixels; the graves themselves, Grave, are put there by
    Main.py). No enemies, until some are dug up."""
    room = Room.Room(GRAVE_ROOM_NAME, Room.spike_hall_layout(), doors, palette)
    T = Room.TILE_SIZE
    count = rng.randint(*GRAVE_COUNT)
    first = room.rect.centerx - (count - 1) * GRAVE_GAP * T / 2
    room.grave_spots = [(round(first + i * GRAVE_GAP * T + rng.uniform(-0.4, 0.4) * T),
                         round(room.rect.centery - T + rng.uniform(-0.8, 0.8) * T),
                         rng.choice(GRAVE_STYLES)) for i in range(count)]
    return room


class Grave(pygame.sprite.Sprite):
    """A grave (see the module docstring): its marker (`style`), solid, over
    a mound of earth in front. Used with E to dig it up (Main.dig_grave);
    once dug, the mound is an open pit, and it can't be dug again."""

    INTERACT_RANGE = GRAVE_INTERACT_RANGE
    INTERACT_PROMPT = "Dig"
    solid = True

    def __init__(self, spot, style):
        super().__init__()
        self.style = style
        self.hitbox = pygame.Rect((0, 0), (round(GRAVE_HITBOX[0] * GRAVE_SCALE),
                                           round(GRAVE_HITBOX[1] * GRAVE_SCALE)))
        self.hitbox.center = (round(spot[0]), round(spot[1]))
        self.dug = False
        self.seed = (spot[0] * 7919 + spot[1] * 104729) % 100000
        self.image = None
        self.rect = None
        self._draw()

    def plot(self):
        """Where the grave's earth is (pixels): in front of (below) its marker."""
        w = round(30 * GRAVE_SCALE)
        h = round(36 * GRAVE_SCALE)
        rect = pygame.Rect(0, 0, w, h)
        rect.midtop = (self.hitbox.centerx, self.hitbox.bottom - 2)
        return rect

    # --- Using it ----------------------------------------------------------- #
    def interact_point(self):
        return self.plot().center

    def prompt_anchor(self):
        return self.hitbox.centerx, self.rect.top - 4

    def can_interact(self):
        return not self.dug

    def interact(self, game):
        return game.dig_grave(self)

    def dig(self):
        """Dug up: its earth is thrown aside, leaving a pit."""
        self.dug = True
        self._draw()

    def update(self, dt, *_):
        pass

    # --- Drawing ------------------------------------------------------------ #
    def _draw(self):
        w, h = GRAVE_SIZE
        image = pygame.Surface(GRAVE_SIZE, pygame.SRCALPHA)
        rng = random.Random(self.seed)
        cx = w // 2
        base = 30                       # Where its marker meets the ground
        # The earth in front: a mound (grassy at the edges), or the open pit
        plot = pygame.Rect(cx - 15, base - 2, 30, 36)
        if self.dug:
            pile = pygame.Rect(plot.right - 6, plot.top + 4, 16, 22)     # (Thrown aside)
            pygame.draw.ellipse(image, EARTH_DARK, pile.move(1, 2))
            pygame.draw.ellipse(image, EARTH_LIGHT, pile)
            pygame.draw.rect(image, EARTH_DARK, plot.inflate(-2, -2), border_radius=3)
            pygame.draw.rect(image, PIT, plot.inflate(-6, -6), border_radius=2)
            pygame.draw.line(image, (40, 32, 24), (plot.left + 4, plot.top + 6),
                             (plot.right - 5, plot.top + 6), 2)
            for _ in range(5):          # (Clods by its edge)
                x, y = rng.randint(plot.left, plot.right), rng.randint(plot.bottom - 3, plot.bottom + 2)
                pygame.draw.circle(image, EARTH_LIGHT, (x, y), 2)
        else:
            pygame.draw.ellipse(image, EARTH_DARK, plot.move(0, 2))
            pygame.draw.ellipse(image, EARTH, plot)
            pygame.draw.ellipse(image, EARTH_LIGHT, plot.inflate(-14, -16).move(-2, -4))
            for _ in range(7):          # Tufts of dead grass
                x, y = rng.randint(plot.left + 2, plot.right - 2), rng.randint(plot.top + 2, plot.bottom - 2)
                pygame.draw.line(image, (120, 110, 70), (x, y), (x + rng.randint(-2, 2), y - 3), 1)
        # Its marker
        if self.style == "headstone":
            stone = pygame.Rect(cx - 14, 4, 28, base - 2)
            pygame.draw.rect(image, GRAVE_STONE_DARK, stone.inflate(2, 2), border_top_left_radius=13,
                             border_top_right_radius=13)
            pygame.draw.rect(image, GRAVE_STONE, stone, border_top_left_radius=13, border_top_right_radius=13)
            pygame.draw.line(image, GRAVE_STONE_LIGHT, (stone.left + 3, stone.top + 8), (stone.left + 3, stone.bottom - 3), 2)
            pygame.draw.line(image, GRAVE_STONE_DARK, (cx, stone.top + 7), (cx, stone.top + 17), 2)       # Carved cross
            pygame.draw.line(image, GRAVE_STONE_DARK, (cx - 4, stone.top + 10), (cx + 4, stone.top + 10), 2)
            for y in (stone.top + 20, stone.top + 23):                                                # Worn letters
                pygame.draw.line(image, GRAVE_STONE_DARK, (cx - 7, y), (cx + 7, y), 1)
            pygame.draw.circle(image, GRAVE_MOSS, (stone.right - 5, stone.bottom - 4), 4)
        elif self.style == "cross":
            pygame.draw.rect(image, GRAVE_STONE_DARK, (cx - 5, 2, 10, base))
            pygame.draw.rect(image, GRAVE_STONE, (cx - 4, 3, 8, base - 2))
            pygame.draw.rect(image, GRAVE_STONE_DARK, (cx - 15, 9, 30, 9))
            pygame.draw.rect(image, GRAVE_STONE, (cx - 14, 10, 28, 7))
            pygame.draw.line(image, GRAVE_STONE_LIGHT, (cx - 13, 11), (cx + 13, 11), 1)
            pygame.draw.rect(image, GRAVE_STONE_DARK, (cx - 9, base - 4, 18, 6))                     # Its plinth
            pygame.draw.circle(image, GRAVE_MOSS, (cx + 3, base - 6), 3)
        elif self.style == "slab":
            stone = pygame.Rect(cx - 15, 8, 30, base - 6)
            pygame.draw.rect(image, GRAVE_STONE_DARK, stone.inflate(2, 2), border_radius=2)
            pygame.draw.rect(image, (106, 108, 116), stone, border_radius=2)
            pygame.draw.lines(image, GRAVE_STONE_DARK, False, [(stone.left + 6, stone.top), (stone.left + 11, stone.top + 8),
                                                               (stone.left + 8, stone.top + 13), (stone.left + 14, stone.bottom)], 2)  # A crack
            chip = [(stone.right - 9, stone.top), (stone.right, stone.top), (stone.right, stone.top + 7)]
            pygame.draw.polygon(image, (0, 0, 0, 0), chip)                                           # A corner broken off
            for y in (stone.top + 6, stone.top + 10, stone.top + 14):
                pygame.draw.line(image, GRAVE_STONE_DARK, (stone.centerx - 4, y), (stone.right - 6, y), 1)
            pygame.draw.circle(image, GRAVE_MOSS, (stone.left + 4, stone.bottom - 3), 3)
        else:                           # A wooden cross, leaning
            post = [(cx - 2, 4), (cx + 3, 3), (cx + 5, base), (cx, base + 1)]
            pygame.draw.polygon(image, GRAVE_WOOD_DARK, [(x + 1, y + 1) for x, y in post])
            pygame.draw.polygon(image, GRAVE_WOOD, post)
            bar = [(cx - 12, 12), (cx + 13, 10), (cx + 13, 15), (cx - 12, 17)]
            pygame.draw.polygon(image, GRAVE_WOOD_DARK, [(x + 1, y + 1) for x, y in bar])
            pygame.draw.polygon(image, GRAVE_WOOD, bar)
            pygame.draw.line(image, (60, 60, 64), (cx - 3, 12), (cx + 3, 15), 2)                     # Twine
        self.image = pygame.transform.scale_by(image, GRAVE_SCALE)
        self.rect = self.image.get_rect(midtop=(self.hitbox.centerx,
                                                self.hitbox.bottom - round(base * GRAVE_SCALE)))



# --------------------------------------------------------------------------- #
# The Bone Mender
# --------------------------------------------------------------------------- #
MENDER_ROOM_NAME = "Bone Mender"
MENDER_NPC_TILE = (2, 9)        # (A west-side room's; mirrored for the east) His feet: this tile's bottom
MENDER_TARP_TILES = (1, 6, 4, 6)    # (A west-side room's) His tarp: col, row, width, height in tiles
TARP = (232, 228, 218)              # The tarp's white...
TARP_SHADE = (196, 190, 180)        # ...its folds and creases...
TARP_EDGE = (150, 144, 136)         # ...and its hem
BLOOD = (128, 10, 18)               # Fresh blood (on the tarp)...
BLOOD_DARK = (84, 6, 12)            # ...its darker middles...
BLOOD_DRY = (96, 14, 18, 170)       # ...and older, soaked-in stains on the floor around it
TARP_SPLATS = (9, 14)               # Splatters on the tarp (random, inclusive)...
FLOOR_SPLATS = (6, 10)              # ...and on the floor around it
# id: (name, base price in gold, what he says it does). Main.mender_service
# does them.
MENDER_SERVICES = {
    "tend": ("Tend Wounds", 50, "I clean and close your wounds, set what's broken. "
                                "You'll walk out with half your health back."),
    "vapors": ("Purifying Vapors", 200,
               "Breathe in my vapors, and for the next five minutes every ailment - burns, "
               "poison, frost, the rest - leaves you 30% sooner."),
    "supplies": ("Sell Excess Supplies", 300, "I've more Healing Potions than I need. "
                                              "You'll get one to three of them - however many I can spare."),
    "surgery": ("Surgery", 500, "A little cutting, a little stitching, and you'll be hardier "
                                "for good: the same as a Health Boon, for the rest of your journey."),
}
MENDER_SERVICES_OFFERED = 2     # Of the four, each time one turns up
TEND_HEAL = 0.50                # Tend Wounds: this share of the player's most health
SUPPLY_POTIONS = (1, 3)         # Sell Excess Supplies: this many Healing Potions (random)
VAPORS_TIME = 300.0             # Purifying Vapors: seconds it lasts (Player: "purifying_vapors")


def mender_layout(side):
    """An open room (the Bone Mender stands against the `side` wall, on his
    tarp: painted on, see paint_tarp)."""
    grid = [[Room.FLOOR] * Room.GRID_COLS for _ in range(Room.GRID_ROWS)]
    for r in range(Room.GRID_ROWS):
        grid[r][0] = grid[r][Room.GRID_COLS - 1] = Room.WALL
    for c in range(Room.GRID_COLS):
        grid[0][c] = grid[Room.GRID_ROWS - 1][c] = Room.WALL
    grid[Room.GRID_ROWS // 2][Room.GRID_COLS // 2] = Room.PLAYER_SPAWN
    return ["".join(row) for row in grid]


def _splat(surface, center, size, rng, colors):
    """One splatter of blood: a blot with smaller drops flung out round it."""
    x, y = center
    main, dark = colors
    pygame.draw.circle(surface, main, (round(x), round(y)), max(2, round(size)))
    for _ in range(rng.randint(2, 4)):          # (A lumpy outline)
        a = rng.uniform(0, 2 * math.pi)
        d = size * rng.uniform(0.3, 0.8)
        pygame.draw.circle(surface, main, (round(x + d * math.cos(a)), round(y + d * math.sin(a))),
                           max(1, round(size * rng.uniform(0.4, 0.75))))
    if dark is not None and size >= 4:
        pygame.draw.circle(surface, dark, (round(x), round(y)), max(1, round(size * 0.45)))
    for _ in range(rng.randint(2, 6)):          # Drops flung further out
        a = rng.uniform(0, 2 * math.pi)
        d = size * rng.uniform(1.3, 2.6)
        pygame.draw.circle(surface, main, (round(x + d * math.cos(a)), round(y + d * math.sin(a))),
                           max(1, round(size * rng.uniform(0.12, 0.3))))


def paint_tarp(room, rng):
    """A floor_decor painter for the Bone Mender's room: his white tarp
    (rumpled, creased), blood spattered over it, and older stains on the
    floor around it. Where each goes is decided now (from `rng`), so the
    room looks the same every time it's drawn."""
    T = Room.TILE_SIZE
    col, row, width, height = MENDER_TARP_TILES
    if room.mender_side == "east":
        col = Room.GRID_COLS - col - width
    tarp = pygame.Rect(col * T + 4, row * T + 6, width * T - 10, height * T - 12)
    wobble = lambda: rng.randint(-5, 5)
    corners = [(tarp.left + wobble(), tarp.top + wobble()), (tarp.right + wobble(), tarp.top + wobble()),
               (tarp.right + wobble(), tarp.bottom + wobble()), (tarp.left + wobble(), tarp.bottom + wobble())]
    creases = [((tarp.left + rng.randint(10, tarp.width - 10), tarp.top + 4),
                (tarp.left + rng.randint(10, tarp.width - 10), tarp.bottom - 4)) for _ in range(2)]
    creases += [((tarp.left + 4, tarp.top + rng.randint(20, tarp.height - 20)),
                 (tarp.right - 4, tarp.top + rng.randint(20, tarp.height - 20)))]
    on_tarp = [((rng.uniform(tarp.left + 12, tarp.right - 12), rng.uniform(tarp.top + 12, tarp.bottom - 12)),
                rng.uniform(3, 10), rng.random())
               for _ in range(rng.randint(*TARP_SPLATS))]
    # On the floor: within a couple of tiles of the tarp, never on the wall
    around = tarp.inflate(4 * T, 4 * T)
    on_floor = []
    while len(on_floor) < rng.randint(*FLOOR_SPLATS):
        x, y = rng.uniform(around.left, around.right), rng.uniform(around.top, around.bottom)
        c, r = int(x // T), int(y // T)
        if (not tarp.inflate(-10, -10).collidepoint(x, y) and 0 <= c < room.cols and 0 <= r < room.rows
                and not room.is_solid(c, r)):
            on_floor.append(((x, y), rng.uniform(3, 8), rng.random()))
    seed = rng.randrange(1 << 30)

    def paint(surface):
        drops = random.Random(seed)
        # Old stains first, on the bare floor (soaked in: see-through)
        stains = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        for spot, size, _ in on_floor:
            _splat(stains, spot, size, drops, (BLOOD_DRY, None))
        surface.blit(stains, (0, 0))
        # The tarp: a shadow, the sheet, its hem, creases
        shade = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        pygame.draw.polygon(shade, (0, 0, 0, 80), [(x + 3, y + 4) for x, y in corners])
        surface.blit(shade, (0, 0))
        pygame.draw.polygon(surface, TARP, corners)
        for a, b in creases:
            pygame.draw.line(surface, TARP_SHADE, a, b, 2)
        pygame.draw.polygon(surface, TARP_EDGE, corners, 2)
        for x, y in corners:                    # Grommets at the corners
            pygame.draw.circle(surface, TARP_EDGE, (x + (6 if x < tarp.centerx else -6),
                                                    y + (6 if y < tarp.centery else -6)), 2)
        # Blood on it, fresh; the bigger splats run a little (a smear)
        for spot, size, smear in on_tarp:
            _splat(surface, spot, size, drops, (BLOOD, BLOOD_DARK))
            if size > 7 and smear > 0.5:
                x, y = spot
                pygame.draw.line(surface, BLOOD, (round(x), round(y)),
                                 (round(x + drops.uniform(-14, 14)), round(y + drops.uniform(8, 20))),
                                 max(2, round(size * 0.4)))
    return paint


def mender_prices_order(services):
    """`services` (ids) cheapest first."""
    return sorted(services, key=lambda s: MENDER_SERVICES[s][1])


def generate_mender_room(doors, side, palette=None, rng=random):
    """The Bone Mender's room, his nook against the `side` ("west" or
    "east") wall, which must not have a door. He offers
    MENDER_SERVICES_OFFERED of his services, picked now, cheapest first."""
    if side not in ("west", "east") or side in doors:
        raise ValueError(f"The Bone Mender needs a west or east wall with no door, got {side!r}")
    room = Room.Room(MENDER_ROOM_NAME, mender_layout(side), doors, palette,
                     open_sides=[s for s in Room.SIDES if s != side])
    room.mender_side = side
    room.npc_spot = Room.tile_rect(*Room.mirror_tile(MENDER_NPC_TILE, side)).midbottom
    room.floor_decor.append(paint_tarp(room, rng))
    room.mender_services = mender_prices_order(
        rng.sample(sorted(MENDER_SERVICES), MENDER_SERVICES_OFFERED))
    return room


def mender_price(service):
    """What a service costs now: raised in deeper dungeons like any price,
    but to the nearest whole gold (Progression.exact_price)."""
    return Progression.exact_price(MENDER_SERVICES[service][1])


class BoneMender(pygame.sprite.Sprite):
    """The Bone Mender: stands in his nook with his back to the room, facing
    his wall (frame 1 of his sheet, which faces left: mirrored for an east
    wall). Talked to, he turns to the player, a hand held out (frame 2),
    and offers his services; when they're done he turns back to his work.
    (His sheet: four 40 x 40 frames, drawn at twice size: facing left, left
    with a hand held out, away, and toward the viewer, the last his portrait.)"""

    SHEET = "trousseau_masked_sheet.png"
    FRAME_SIZE = (40, 40)
    SCALE = 2
    FEET = (40, 76)                 # Where his feet are in a frame (scaled)
    HITBOX_SIZE = (40, 26)
    FOOT_SHADOW = 38                # Pixels across the small shadow under his feet (Main.render_world)
    INTERACT_RANGE = 120
    INTERACT_PROMPT = "Talk"
    NAME = "Bone Mender"
    GREETING = ["...Hm? Ah. A patient.",
                "Bones set, wounds closed, ailments drawn out. For a price, of course."]
    AGAIN = ["Back again? What will it be?"]
    MORE = "Anything else?"
    BACK = ["Something else, then?"]
    NO_GOLD = ["You haven't the coin for that. Something else, perhaps?"]
    FAREWELL = ["Mind how you go. I'd rather not see you on my table."]
    DONE = ["I've nothing more to offer you. Go on, now."]
    DONE_FOR_NOW = ["That's all I can do for you."]
    ASK_WARNING = "Ask about the Apothecary's warning"
    PANIC = ["...The Apothecary? She spoke to you? About me?",
             "No. No, no, no. If she knows where I am, then-",
             "I- I have to go. Now."]
    PANIC_TIME = 0.9                # Seconds he panics (shaking) after saying so...
    VANISH_TIME = 0.35              # ...then vanishes (squeezed to a line and gone)
    _frames = None

    def __init__(self, feet, room, group):
        super().__init__(group)
        self.room = room
        self.hitbox = pygame.Rect((0, 0), self.HITBOX_SIZE)
        self.hitbox.midbottom = (round(feet[0]), round(feet[1]))
        self.game = None
        self.greeted = False
        self.fleeing = None             # Seconds since he started to panic (asked about the warning)
        self.animate()

    @classmethod
    def frames(cls):
        if cls._frames is None:
            try:
                sheet = pygame.image.load(Assets.sprite(cls.SHEET)).convert_alpha()
                w, h = cls.FRAME_SIZE
                cls._frames = [pygame.transform.scale_by(sheet.subsurface((i * w, 0, w, h)), cls.SCALE)
                               for i in range(sheet.get_width() // w)]
            except (pygame.error, FileNotFoundError, ValueError) as error:
                print(f"Bone Mender sprite missing, using placeholder: {error}")
                placeholder = pygame.Surface((80, 80), pygame.SRCALPHA)
                pygame.draw.ellipse(placeholder, (70, 110, 70), (20, 10, 40, 66))
                cls._frames = [placeholder, placeholder]
        return cls._frames

    def portrait(self):
        frames = self.frames()
        return frames[3] if len(frames) > 3 else frames[0]     # (Facing the viewer)

    def talking(self):
        game = self.game
        return game is not None and game.dialogue is not None

    def update(self, dt, *_):
        if self.fleeing is not None:
            self.fleeing += dt
            if self.fleeing >= self.PANIC_TIME and not getattr(self, "vanish_sound", False):
                self.vanish_sound = True
                import Sound
                Sound.play("lucian_teleport")
            if self.fleeing >= self.PANIC_TIME + self.VANISH_TIME:
                print("The Bone Mender teleported away.")
                self.kill()
                return
        self.animate()

    def animate(self):
        """Facing his wall (his back to the room), or, while talking, turned
        to the room with a hand held out. Fleeing: turned round, shaking,
        then squeezed thin and gone."""
        frames = self.frames()
        talking = self.talking() or self.fleeing is not None
        image = frames[1 if talking and len(frames) > 1 else 0]
        toward_wall_is_left = self.room.mender_side == "west"
        facing_left = toward_wall_is_left != talking        # (Turned around while talking)
        if not facing_left:                                 # (The art faces left)
            image = pygame.transform.flip(image, True, False)
        fx = self.FEET[0] if facing_left else image.get_width() - self.FEET[0]
        shake = 0
        if self.fleeing is not None:
            shake = random.choice((-3, -2, 2, 3))
            gone = (self.fleeing - self.PANIC_TIME) / self.VANISH_TIME
            if gone > 0:                                # Squeezed to a bright line, and gone
                k = max(0.0, 1 - gone)
                w = max(1, round(image.get_width() * k * k))
                h = round(image.get_height() * (1 + 0.4 * (1 - k)))
                image = pygame.transform.scale(image, (w, h))
                image.fill((180 + round(75 * (1 - k)),) * 3 + (0,), special_flags=pygame.BLEND_RGBA_ADD)
                self.image = image
                self.rect = image.get_rect(midbottom=self.hitbox.midbottom)
                return
        self.image = image
        self.rect = image.get_rect(topleft=(round(self.hitbox.centerx - fx + shake),
                                            round(self.hitbox.bottom - self.FEET[1])))

    # --- Talking (see Interact.py) ---------------------------------------- #
    def interact_point(self):
        return self.hitbox.center

    def prompt_anchor(self):
        return self.rect.centerx, self.rect.top + 2

    def can_interact(self):
        return self.fleeing is None

    def can_ask(self, game):
        """Warned about him by the Apothecary: the player can ask him about it."""
        return bool(getattr(game.player, "apothecary_warned", False))

    def ask_warning(self, game):
        """Asked about the Apothecary's warning: he panics, and flees (for
        the rest of the run: Player.mender_fled)."""
        def gone(_):
            self.fleeing = 0.0
            game.player.mender_fled = True
            return None
        return Dialogue.Dialogue(self.NAME, self.PANIC, on_close=gone, portrait=self.portrait())

    def offered(self):
        """The services he still offers here, cheapest first."""
        return [s for s in self.room.mender_services if s not in self.room.mender_used]

    def interact(self, game):
        self.game = game
        game.player.met_mender = True       # (The Apothecary may ask about him)
        if not self.offered():
            if self.can_ask(game):
                return Dialogue.Dialogue(self.NAME, self.DONE, choices=[self.ASK_WARNING, "Leave"],
                                         on_close=lambda c: self.ask_warning(game) if c == 0 else None,
                                         portrait=self.portrait())
            return Dialogue.Dialogue(self.NAME, self.DONE, portrait=self.portrait())
        pages = self.AGAIN if self.greeted else self.GREETING
        self.greeted = True
        return self.menu(game, pages)

    def menu(self, game, pages):
        """`pages`, then his services (names and prices only, cheapest first)
        to pick from. Picking one has him explain it (explain)."""
        services = self.offered()
        ask = self.can_ask(game)
        choices = ([f"{MENDER_SERVICES[s][0]} ({mender_price(s)}g)" for s in services]
                   + ([self.ASK_WARNING] if ask else []) + ["Leave"])

        def answered(choice):
            if ask and choice == len(services):
                return self.ask_warning(game)
            if choice is None or choice >= len(services):
                return Dialogue.Dialogue(self.NAME, self.FAREWELL, portrait=self.portrait())
            return self.explain(game, services[choice])
        return Dialogue.Dialogue(self.NAME, list(pages), choices=choices,
                                 on_close=answered, portrait=self.portrait())

    def explain(self, game, service):
        """What `service` does, then: confirm (pay, and he does it) or go
        back to his other services."""
        name, _, what = MENDER_SERVICES[service]
        price = mender_price(service)

        def answered(choice):
            if choice is None:
                return None                         # (Esc: the conversation's over)
            if choice != 0:
                return self.menu(game, self.BACK)
            if game.player.gold < price:
                return self.menu(game, self.NO_GOLD)
            game.player.gold -= price
            self.room.mender_used.add(service)
            said = game.mender_service(service)
            if self.offered():
                return self.menu(game, said + [self.MORE])
            return Dialogue.Dialogue(self.NAME, said + self.DONE_FOR_NOW, portrait=self.portrait())
        return Dialogue.Dialogue(self.NAME, [what], choices=[f"Confirm ({price}g)", "Back"],
                                 on_close=answered, portrait=self.portrait())


# --------------------------------------------------------------------------- #
# The Apothecary
# --------------------------------------------------------------------------- #
APOTHECARY_ROOM_NAME = "Apothecary"
APOTHECARY_TARP = (150, 96)         # Her tarp's size (pixels), round her feet...
APOTHECARY_TARP_DROP = 10           # ...its middle this far above them
APOTHECARY_HEAL = 0.30              # "Tend my wounds": this share of the player's most health, free
APOTHECARY_POTIONS = (0, 1)         # "Spare what you can": this many Healing Potions (random, decided
                                    # when the floor's made: she may have none to spare)
VIAL_COLORS = ((200, 60, 70), (80, 170, 220), (110, 190, 90), (220, 180, 70))
HERB = (88, 140, 70)
HERB_DARK = (58, 100, 50)
CLOTH = (180, 200, 220)


def paint_clean_tarp(room, rng):
    """A floor_decor painter for the Apothecary's room: a clean white tarp
    in the middle (no blood: she keeps it spotless), her things laid out
    neatly on it: a few stoppered vials, bundled herbs, a folded cloth."""
    feet = room.npc_spot
    tarp = pygame.Rect((0, 0), APOTHECARY_TARP)
    tarp.center = (round(feet[0]), round(feet[1]) - APOTHECARY_TARP_DROP)
    wobble = lambda: rng.randint(-3, 3)
    corners = [(tarp.left + wobble(), tarp.top + wobble()), (tarp.right + wobble(), tarp.top + wobble()),
               (tarp.right + wobble(), tarp.bottom + wobble()), (tarp.left + wobble(), tarp.bottom + wobble())]
    crease = tarp.top + rng.randint(30, tarp.height - 30)
    # Her things: vials to one side, herbs and the cloth to the other
    vials = [((tarp.left + 14 + 9 * i, tarp.top + 16 + rng.randint(-2, 2)), VIAL_COLORS[i % len(VIAL_COLORS)])
             for i in range(rng.randint(3, 4))]
    herbs = [(tarp.right - 30 + rng.randint(-4, 4), tarp.top + 18 + 7 * i) for i in range(2)]
    cloth = pygame.Rect(tarp.right - 38, tarp.bottom - 30, 26, 18)

    def paint(surface):
        shade = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        pygame.draw.polygon(shade, (0, 0, 0, 70), [(x + 3, y + 4) for x, y in corners])
        surface.blit(shade, (0, 0))
        pygame.draw.polygon(surface, TARP, corners)
        pygame.draw.line(surface, TARP_SHADE, (tarp.left + 6, crease), (tarp.right - 6, crease + 2), 2)
        pygame.draw.polygon(surface, TARP_EDGE, corners, 2)
        for x, y in corners:                    # Grommets at the corners
            pygame.draw.circle(surface, TARP_EDGE, (x + (6 if x < tarp.centerx else -6),
                                                    y + (6 if y < tarp.centery else -6)), 2)
        for (x, y), color in vials:             # Stoppered vials
            pygame.draw.rect(surface, (60, 50, 50), (x - 3, y - 7, 7, 15), border_radius=2)
            pygame.draw.rect(surface, color, (x - 2, y - 2, 5, 9), border_radius=2)
            pygame.draw.rect(surface, (230, 240, 250), (x - 2, y - 6, 5, 4))
            pygame.draw.rect(surface, (140, 100, 60), (x - 1, y - 9, 3, 3))
        for x, y in herbs:                      # Bundled herbs, tied in the middle
            for k in range(-2, 3):
                pygame.draw.line(surface, HERB_DARK if k % 2 else HERB, (x - 10, y + k), (x + 10, y + k * 2), 2)
            pygame.draw.ellipse(surface, HERB, (x + 6, y - 4, 10, 8))
            pygame.draw.line(surface, (150, 110, 70), (x, y - 4), (x, y + 5), 2)
        pygame.draw.rect(surface, CLOTH, cloth, border_radius=2)        # A folded cloth
        pygame.draw.line(surface, (140, 160, 185), (cloth.left + 2, cloth.centery), (cloth.right - 2, cloth.centery))
        pygame.draw.rect(surface, (140, 160, 185), cloth, 1, border_radius=2)
    return paint


def generate_apothecary_room(doors, palette=None, rng=random):
    """The Apothecary's room: open floor, her clean tarp in the middle, and
    her (npc_spot, her feet; Apothecary, put there by Main.py) standing on
    it. How many Healing Potions she can spare is decided now."""
    room = Room.Room(APOTHECARY_ROOM_NAME, Room.spike_hall_layout(), doors, palette)
    room.apothecary_spot = (room.rect.centerx, room.rect.centery)
    room.npc_spot = (room.rect.centerx, room.rect.centery + Room.TILE_SIZE // 2)
    room.apothecary_potions = rng.randint(*APOTHECARY_POTIONS)
    room.floor_decor.append(paint_clean_tarp(room, rng))
    return room


# --------------------------------------------------------------------------- #
# The Crystal Hollow (the Cave)
# --------------------------------------------------------------------------- #
GEODE_ROOM_NAME = "Crystal Hollow"
GEODE_CLUSTERS = (2, 4)         # Clusters of rock wall round the room (random, inclusive)...
GEODE_CLUSTER_TILES = (4, 9)    # ...each this many tiles


def geode_room_layout(rng=random):
    """The Crystal Hollow's floor: open, with GEODE_CLUSTERS clumps of rock
    wall, each in a different quarter of the room. They keep clear of the
    middle (the geode), the lanes in from the doorways and the walls (no
    sealed-off pockets: every floor tile can still be reached)."""
    cols, rows = Room.GRID_COLS, Room.GRID_ROWS
    mid_c, mid_r = cols // 2, rows // 2
    # The quarters (inclusive tile bounds), clear of the outer walls' first
    # row of floor, the doorway lanes (5 wide) and the middle
    quarters = [(2, mid_c - 4, 2, mid_r - 3), (mid_c + 4, cols - 3, 2, mid_r - 3),
                (2, mid_c - 4, mid_r + 3, rows - 3), (mid_c + 4, cols - 3, mid_r + 3, rows - 3)]
    for _ in range(50):
        grid = [list(line) for line in Room.spike_hall_layout()]
        for c0, c1, r0, r1 in rng.sample(quarters, rng.randint(*GEODE_CLUSTERS)):
            start = (rng.randint(c0 + 1, c1 - 1), rng.randint(r0 + 1, r1 - 1))
            blob = {start}
            want = rng.randint(*GEODE_CLUSTER_TILES)
            while len(blob) < want:
                c, r = rng.choice(sorted(blob))
                dc, dr = rng.choice(((1, 0), (-1, 0), (0, 1), (0, -1)))
                if c0 <= c + dc <= c1 and r0 <= r + dr <= r1:
                    blob.add((c + dc, r + dr))
            for c, r in blob:
                grid[r][c] = Room.WALL
        layout = ["".join(line) for line in grid]
        floor = {(c, r) for r in range(rows) for c in range(cols) if layout[r][c] != Room.WALL}
        seen, stack = {(mid_c, mid_r)}, [(mid_c, mid_r)]
        while stack:                            # (Every floor tile reachable from the middle?)
            c, r = stack.pop()
            for nxt in ((c + 1, r), (c - 1, r), (c, r + 1), (c, r - 1)):
                if nxt in floor and nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
        if seen == floor:
            return layout
    return Room.spike_hall_layout()             # (Never yet: an open room, then)


def generate_geode_room(doors, palette=None, rng=random):
    """The Crystal Hollow: open floor broken up by clumps of rock wall
    (geode_room_layout), and the great geode in the middle (geode_spot:
    Enemy.Geode, put there by Main.py the first time the player comes in).
    No other enemies."""
    room = Room.Room(GEODE_ROOM_NAME, geode_room_layout(rng), doors, palette)
    room.geode_spot = (room.rect.centerx, room.rect.centery)
    return room


class Apothecary(pygame.sprite.Sprite):
    """The Apothecary (npc_apothecary_sheet.png: five 40 x 40 frames). She
    stands on her tarp grinding a poultice (frames 2-5, looping); talked
    to, she looks up (frame 1, turned to the player). She helps once, for
    free: heals APOTHECARY_HEAL of the player's most health, or gives what
    she can spare (the room's apothecary_potions: none or one Healing
    Potion). See Main.apothecary_help.

    If the player has talked to the Bone Mender earlier in the run, she
    first asks whether they've met "a doctor wearing a bird mask"; told
    yes, she warns them about him (Player.apothecary_warned), which lets
    them ask him about it the next time they meet (BoneMender)."""

    SHEET = "npc_apothecary_sheet.png"
    FRAME_SIZE = (40, 40)
    SCALE = 2
    FEET = (19, 38)                 # Where her feet are in a frame (sheet pixels)
    GRIND_FRAMES = (1, 2, 3, 4)     # Frames 2-5: grinding
    GRIND_FPS = 6
    HITBOX_SIZE = (32, 22)
    FOOT_SHADOW = 30
    INTERACT_RANGE = 120
    INTERACT_PROMPT = "Talk"
    NAME = "Apothecary"
    HELLO = "Oh! Hello there. Sorry, you caught me in the middle of something - I was just preparing some medicine."
    OFFER = ("You look a little worse for wear. Do you need any assistance? I can tend to your wounds, "
             "or give you whatever I can spare.")
    CHOICES = [f"Tend my wounds (heal {round(APOTHECARY_HEAL * 100)}%)", "Spare what you can", "I'm alright"]
    AGAIN = ["Back again? The offer still stands."]
    BIRD_MASK = ["...", "Actually - before that. Have you, by any chance, come across a doctor wearing a bird mask?"]
    BIRD_CHOICES = ["Yes, I have", "No"]
    WARNING = ["...I was afraid of that.",
               "Listen to me. That man is dangerous. Whatever he's offered you, whatever he's done "
               "for you - don't meddle with him. Please."]
    DROPPED = ["Oh. Good. Never mind, then - forget I asked."]
    DECLINE = ["Alright. I'll be here if you change your mind."]
    DONE = ["Take care of yourself out there. And try to keep out of trouble, would you?"]
    # Met again after the Bone Mender's fled (he's Trousseau, she's sure)
    HELLO_AGAIN = "Oh! It's you again. I was just making up some more medicine."
    SINCE = ["...", "Have you crossed paths with that doctor again, since we last spoke? The one in the bird mask?"]
    SINCE_CHOICES = ["Yes - and he ran away", "No"]
    NOT_SINCE = ["No? Good. Keep it that way."]
    TROUSSEAU = [
        "He ran? The moment you mentioned me?",
        "...Then it's him. It has to be. Trousseau.",
        "He's a plague doctor - or calls himself one. He peddles his medicine to anyone desperate "
        "enough to pay for it, and every coin of it goes to his \"research\".",
        "Fiendish experiments. On things - and people - that never should have been touched. "
        "I've seen what's left of them afterward.",
        "If he's fled, he's fled to his lab. I'm sure of it.",
        "I can't go myself... but you could. Would you look into it? Please - take this.",
    ]
    KEY_GIVEN = ["The key to his lab. I took it from one of his... patients. I'd rather not say how it "
                 "got that way.",
                 "Once you're through the depths below this place, it should show you the way. "
                 "Be careful in there."]
    # (The same, met in the third tier: too deep for the key to be any use)
    LAB_LOST = ["If he's fled, he's fled to his lab. I'm sure of it.",
                "...But we're far too deep now. His lab lies well behind us - wherever he's hidden "
                "it, we'll never find it from here.",
                "All those poor souls... and he simply walks away. Again.",
                "...I'm sorry. I shouldn't burden you with it. Just - be careful."]
    _frames = None

    def __init__(self, feet, room, group):
        super().__init__(group)
        self.room = room
        self.hitbox = pygame.Rect((0, 0), self.HITBOX_SIZE)
        self.hitbox.midbottom = (round(feet[0]), round(feet[1]))
        self.game = None
        self.time = random.uniform(0, 1)
        self.animate()

    @classmethod
    def frames(cls):
        if cls._frames is None:
            try:
                sheet = pygame.image.load(Assets.sprite(cls.SHEET)).convert_alpha()
                w, h = cls.FRAME_SIZE
                cls._frames = [pygame.transform.scale_by(sheet.subsurface((i * w, 0, w, h)), cls.SCALE)
                               for i in range(sheet.get_width() // w)]
            except (pygame.error, FileNotFoundError) as error:
                print(f"Apothecary sprite missing, using placeholder: {error}")
                placeholder = pygame.Surface((80, 80), pygame.SRCALPHA)
                pygame.draw.ellipse(placeholder, (70, 100, 160), (24, 10, 32, 66))
                cls._frames = [placeholder] * 5
        return cls._frames

    def portrait(self):
        return self.frames()[0]

    def talking(self):
        game = self.game
        return game is not None and game.dialogue is not None

    def update(self, dt, *_):
        self.time += dt
        self.animate()

    def animate(self):
        """Grinding (frames 2-5); while talking, looking up (frame 1),
        turned to the player."""
        frames = self.frames()
        talking = self.talking()
        if talking or len(frames) < 5:
            image = frames[0]
        else:
            image = frames[self.GRIND_FRAMES[int(self.time * self.GRIND_FPS) % len(self.GRIND_FRAMES)]]
        facing_left = True                              # (The art faces left)
        if talking and self.game.player.pos.x > self.hitbox.centerx:
            facing_left = False
            image = pygame.transform.flip(image, True, False)
        fx = self.FEET[0] * self.SCALE
        if not facing_left:
            fx = image.get_width() - fx
        self.image = image
        self.rect = image.get_rect(topleft=(round(self.hitbox.centerx - fx),
                                            round(self.hitbox.bottom - self.FEET[1] * self.SCALE)))

    # --- Talking (see Interact.py) ---------------------------------------- #
    def interact_point(self):
        return self.hitbox.center

    def prompt_anchor(self):
        return self.rect.centerx, self.rect.top + 6

    def can_interact(self):
        return True

    def say(self, pages, choices=(), on_close=None):
        return Dialogue.Dialogue(self.NAME, list(pages), choices=choices, on_close=on_close,
                                 portrait=self.portrait())

    def interact(self, game):
        self.game = game
        room = self.room
        if room.apothecary_helped:
            return self.say(self.DONE)
        if room.apothecary_greeted:
            return self.offer(game, self.AGAIN)
        room.apothecary_greeted = True
        player = game.player
        if game.lab_quest_due() and not room.apothecary_asked:
            # He's fled: has the player seen him since? Then she's sure who he is
            room.apothecary_asked = True

            def answered_since(choice):
                if choice is None:
                    return None
                if choice == 1:
                    return self.offer(game, self.NOT_SINCE + ["Now then. " + self.OFFER])
                if not game.lab_key_useful():
                    # Too deep for his lab now: she laments it, and keeps the key
                    player.lab_lost = True
                    print("The Apothecary named Trousseau, too late for the Lab.")
                    return self.say(self.TROUSSEAU[:-2] + self.LAB_LOST,
                                    on_close=lambda _: self.offer(game, ["Now then. " + self.OFFER]))

                def given(_):
                    game.give_quest_item(QuestItems.BLOODIED_KEY)
                    return self.offer(game, self.KEY_GIVEN + ["Now - before you go. " + self.OFFER])
                return self.say(self.TROUSSEAU, on_close=given)
            return self.say([self.HELLO_AGAIN] + self.SINCE, self.SINCE_CHOICES, answered_since)
        if player.met_mender and not player.apothecary_warned and not room.apothecary_asked:
            # She's heard of him: she asks about him before she offers to help
            room.apothecary_asked = True

            def answered(choice):
                if choice is None:
                    return None
                if choice == 0:
                    player.apothecary_warned = True
                    print("The Apothecary warned the player about the Bone Mender.")
                    return self.offer(game, self.WARNING + ["Anyway... " + self.OFFER], intro=False)
                return self.offer(game, self.DROPPED + ["Now then. " + self.OFFER], intro=False)
            return self.say([self.HELLO] + self.BIRD_MASK, self.BIRD_CHOICES, answered)
        hello = self.HELLO_AGAIN if player.apothecary_warned else self.HELLO     # (Met her before)
        return self.offer(game, [hello, self.OFFER], intro=False)

    def offer(self, game, pages, intro=True):
        """`pages`, then her two offers (and saying no). Either is free, and
        she helps only once."""
        def answered(choice):
            if choice is None or choice >= 2:
                return self.say(self.DECLINE) if choice is not None else None
            self.room.apothecary_helped = True
            said = game.apothecary_help("heal" if choice == 0 else "spare", self)
            return self.say(said)
        return self.say(pages, self.CHOICES, answered)


# --------------------------------------------------------------------------- #
# The Witch Hunter's room
# --------------------------------------------------------------------------- #
HUNTER_ROOM_NAME = "Hunter's Vigil"
HUNTER_GOLD = (300, 500)        # His reward's gold (random; raised in deeper dungeons like any gold)...
HUNTER_WEAPONS = ("longsword", "dagger", "spear", "rapier", "greatsword")     # ...and a melee weapon from these
                                # (weighed by rarity, like any found weapon: Weapons.random_weapon)
HUNTER_STAND = 1.9              # Tiles in front of (below) his altar he stands

HUNTER_ALTAR_SIZE = (60, 52)    # Pixels: his altar as drawn, before HUNTER_ALTAR_SCALE...
HUNTER_ALTAR_HITBOX = (52, 26)  # ...and its solid foot
HUNTER_ALTAR_SCALE = 1.5
HUNTER_ALTAR_SHADOW = 84
ALTAR_CLOTH = (226, 222, 210)
ALTAR_TRIM = (54, 68, 150)      # (His coat's blue)
SILVER = (196, 200, 210)
SILVER_DARK = (120, 124, 136)


def generate_hunter_room(doors, palette=None):
    """The Witch Hunter's room: empty floor, but for a small altar in the
    middle (hunter_spot; HunterAltar) and him standing before it (npc_spot,
    his feet; WitchHunter), both put there by Main.py. No enemies."""
    room = Room.Room(HUNTER_ROOM_NAME, Room.spike_hall_layout(), doors, palette)
    room.hunter_spot = (room.rect.centerx, room.rect.centery - Room.TILE_SIZE // 2)
    foot = room.hunter_spot[1] + round(HUNTER_ALTAR_HITBOX[1] * HUNTER_ALTAR_SCALE / 2)
    room.npc_spot = (room.hunter_spot[0], foot + round(HUNTER_STAND * Room.TILE_SIZE))
    return room


class HunterAltar(pygame.sprite.Sprite):
    """A small stone altar: a white cloth trimmed in blue over its top, a
    silver sigil (two crossed stakes in a ring) on its front, two candles,
    and the hunter's open ledger. Solid; not used."""

    solid = True
    FOOT_SHADOW = HUNTER_ALTAR_SHADOW

    def __init__(self, spot):
        super().__init__()
        self.hitbox = pygame.Rect((0, 0), (round(HUNTER_ALTAR_HITBOX[0] * HUNTER_ALTAR_SCALE),
                                           round(HUNTER_ALTAR_HITBOX[1] * HUNTER_ALTAR_SCALE)))
        self.hitbox.center = (round(spot[0]), round(spot[1]))
        self.time = random.uniform(0, 10)
        self.image = None
        self.rect = None
        self._draw()

    def can_interact(self):
        return False

    def shadow_point(self):
        return self.hitbox.centerx, self.hitbox.bottom - 2

    def update(self, dt, *_):
        self.time += dt
        if int(self.time * 8) != int((self.time - dt) * 8):
            self._draw()                # (Its candles flicker)

    def _draw(self):
        w, h = HUNTER_ALTAR_SIZE
        image = pygame.Surface(HUNTER_ALTAR_SIZE, pygame.SRCALPHA)
        flick = 0.5 + 0.5 * math.sin(self.time * 11)
        body = pygame.Rect(8, 18, w - 16, h - 22)
        pygame.draw.rect(image, PROFANED_STONE_DARK, body.inflate(4, 4), border_radius=3)
        pygame.draw.rect(image, PROFANED_STONE, body, border_radius=2)
        top = pygame.Rect(body.left - 3, body.top - 5, body.width + 6, 9)
        pygame.draw.rect(image, PROFANED_STONE_DARK, top.inflate(2, 2), border_radius=2)
        pygame.draw.rect(image, STONE_TOP, top, border_radius=2)
        # The cloth over its top, hanging down the front, trimmed in blue
        cloth = pygame.Rect(top.left + 4, top.top + 1, top.width - 8, 16)
        pygame.draw.rect(image, ALTAR_CLOTH, cloth)
        pygame.draw.line(image, ALTAR_TRIM, (cloth.left, cloth.bottom - 2), (cloth.right - 1, cloth.bottom - 2), 2)
        for x in range(cloth.left + 2, cloth.right - 1, 5):        # Its fringe
            pygame.draw.line(image, ALTAR_TRIM, (x, cloth.bottom), (x, cloth.bottom + 2), 1)
        # The silver sigil on its front: two crossed stakes in a ring
        sigil = (w // 2, body.bottom - 9)
        pygame.draw.circle(image, SILVER_DARK, sigil, 7, 2)
        pygame.draw.circle(image, SILVER, sigil, 6, 1)
        for d in (-1, 1):
            pygame.draw.line(image, SILVER, (sigil[0] - 4 * d, sigil[1] - 4), (sigil[0] + 4 * d, sigil[1] + 4), 2)
        # His ledger, open on top
        book = pygame.Rect(w // 2 - 9, top.top - 5, 18, 7)
        pygame.draw.rect(image, (70, 40, 30), book.inflate(2, 2))
        pygame.draw.rect(image, (236, 228, 204), book)
        pygame.draw.line(image, (150, 136, 110), (book.centerx, book.top), (book.centerx, book.bottom - 1), 1)
        for y in (book.top + 2, book.top + 4):
            pygame.draw.line(image, (90, 80, 70), (book.left + 2, y), (book.centerx - 2, y), 1)
            pygame.draw.line(image, (90, 80, 70), (book.centerx + 2, y), (book.right - 3, y), 1)
        # Candles at its ends
        for x in (top.left + 3, top.right - 7):
            pygame.draw.rect(image, CANDLE, (x, top.top - 10, 4, 11))
            pygame.draw.rect(image, (180, 168, 140), (x, top.top - 10, 4, 11), 1)
            fh = 4 + round(2 * flick)
            pygame.draw.ellipse(image, FLAME, (x - 1, top.top - 11 - fh, 6, fh + 2))
            pygame.draw.ellipse(image, FLAME_CORE, (x + 1, top.top - 9 - fh // 2, 2, fh // 2 + 1))
        self.image = pygame.transform.scale_by(image, HUNTER_ALTAR_SCALE)
        self.rect = self.image.get_rect(midbottom=(self.hitbox.centerx, self.hitbox.bottom + 3))


class WitchHunter(pygame.sprite.Sprite):
    """The Witch Hunter (npc_witch_hunter_sheet.png: three 40 x 40 frames,
    facing left). He stands before his altar (frame 1); talked to, he
    turns to the player (frame 2), and holds out their reward as he gives
    it (frame 3). He hands out the Witch Bounty (QuestItems.WITCH_BOUNTY)
    and takes back the Completed Bounty for gold and a melee weapon (see
    Main.give_witch_bounty and Main.hand_in_bounty)."""

    SHEET = "npc_witch_hunter_sheet.png"
    FRAME_SIZE = (40, 40)
    SCALE = 2
    FEET = (20, 38)                 # Where his feet are in a frame (sheet pixels)
    HITBOX_SIZE = (36, 24)
    FOOT_SHADOW = 36
    INTERACT_RANGE = 120
    INTERACT_PROMPT = "Talk"
    NAME = "Witch Hunter"
    GREETING = ["Hold there. You've the look of someone who can handle themselves.",
                "I hunt witches. {place} crawling with them: apprentices, with more "
                "spite than sense and more spells than either. Too many for one man.",
                "Help me thin them out, and I'll make it worth your while."]
    DONE = ["That's the hunt done, thanks to you. I've nothing more for you; go on."]
    CHOICES = ["I'll help", "Not now"]
    DECLINE = ["Suit yourself. They'll still be here, I'm sure."]
    ASK = ["You again. Is it done?"]
    ASK_CHOICES = ["Hand over the Completed Bounty", "Not yet"]
    NOT_YET = ["Then get back to it. They won't hunt themselves."]
    REWARD = ["Every last one. Fine work.",
              "Here: your pay, and a blade from my own stock. You've earned both."]
    _frames = None

    def __init__(self, feet, room, group):
        super().__init__(group)
        self.room = room
        self.hitbox = pygame.Rect((0, 0), self.HITBOX_SIZE)
        self.hitbox.midbottom = (round(feet[0]), round(feet[1]))
        self.game = None
        self.giving = False             # Holding out the reward (frame 3), until the talk's over
        self.animate()

    @classmethod
    def frames(cls):
        if cls._frames is None:
            try:
                sheet = pygame.image.load(Assets.sprite(cls.SHEET)).convert_alpha()
                w, h = cls.FRAME_SIZE
                cls._frames = [pygame.transform.scale_by(sheet.subsurface((i * w, 0, w, h)), cls.SCALE)
                               for i in range(sheet.get_width() // w)]
            except (pygame.error, FileNotFoundError) as error:
                print(f"Witch Hunter sprite missing, using placeholder: {error}")
                placeholder = pygame.Surface((80, 80), pygame.SRCALPHA)
                pygame.draw.ellipse(placeholder, (50, 60, 140), (24, 10, 32, 66))
                cls._frames = [placeholder] * 3
        return cls._frames

    def portrait(self):
        return self.frames()[0]

    def talking(self):
        game = self.game
        return game is not None and game.dialogue is not None

    def update(self, dt, *_):
        self.animate()

    def animate(self):
        """Frame 1 standing; turned to the player while talking (frame 2),
        or holding out their reward (frame 3)."""
        frames = self.frames()
        talking = self.talking()
        if not talking:
            self.giving = False
        image = frames[min(len(frames) - 1, 2 if self.giving else 1 if talking else 0)]
        facing_left = True                              # (The art faces left)
        if talking and self.game.player.pos.x > self.hitbox.centerx:
            facing_left = False
            image = pygame.transform.flip(image, True, False)
        fx = self.FEET[0] * self.SCALE
        if not facing_left:
            fx = image.get_width() - fx
        self.image = image
        self.rect = image.get_rect(topleft=(round(self.hitbox.centerx - fx),
                                            round(self.hitbox.bottom - self.FEET[1] * self.SCALE)))

    # --- Talking (see Interact.py) ---------------------------------------- #
    def interact_point(self):
        return self.hitbox.center

    def prompt_anchor(self):
        return self.rect.centerx, self.rect.top + 4

    def can_interact(self):
        return True

    def interact(self, game):
        import QuestItems
        self.game = game
        player = game.player
        if QuestItems.WITCH_BOUNTY in player.quest_items or QuestItems.COMPLETED_BOUNTY in player.quest_items:
            def answered(choice):
                if choice != 0:
                    return Dialogue.Dialogue(self.NAME, self.NOT_YET, portrait=self.portrait())
                if QuestItems.COMPLETED_BOUNTY not in player.quest_items:
                    left = player.bounty_left
                    more = "one more of them still walks" if left == 1 else f"{left} more of them still walk"
                    return Dialogue.Dialogue(self.NAME, [f"That bounty isn't finished. {more.capitalize()} "
                                                         f"these halls."], portrait=self.portrait())
                self.giving = True
                game.hand_in_bounty(self)
                return Dialogue.Dialogue(self.NAME, self.REWARD, portrait=self.portrait())
            return Dialogue.Dialogue(self.NAME, self.ASK, choices=self.ASK_CHOICES,
                                     on_close=answered, portrait=self.portrait())

        def offered(choice):
            if choice != 0:
                return Dialogue.Dialogue(self.NAME, self.DECLINE, portrait=self.portrait())
            count = game.give_witch_bounty()
            return Dialogue.Dialogue(self.NAME, [
                f"Good. Here's the bounty: {count} of them. Strike them down, and bring it back to me.",
                "I keep to these halls. You'll find me again, one vigil or another."],
                portrait=self.portrait())
        if player.bounties_done:            # (One bounty a run: it's done)
            return Dialogue.Dialogue(self.NAME, self.DONE, portrait=self.portrait())
        place = {"Library": "This library is", "Graveyard": "These graves are"}.get(
            getattr(game.biome, "name", ""), "This place is")
        greeting = [page.format(place=place) for page in self.GREETING]
        return Dialogue.Dialogue(self.NAME, greeting, choices=self.CHOICES,
                                 on_close=offered, portrait=self.portrait())


# --------------------------------------------------------------------------- #
# The Maid's room (Sakuya)
# --------------------------------------------------------------------------- #
MAID_ROOM_NAME = "Untidy Hall"
MAID_CLUTTER = (38, 52)         # Bits of rubbish strewn over the floor (random, inclusive)
MAID_SHEET = "sakuya_sheet.png"


def generate_maid_room(doors, palette=None, rng=random):
    """The Maid's room: a hall gone to ruin, rubbish all over the floor
    (paint_clutter), and in the middle a maid (SakuyaNPC, at npc_spot)
    beside her broom and bucket (MaidBroom, MaidBucket). No enemies until
    she asks to "cut loose" (see Main.start_maid_event)."""
    room = Room.Room(MAID_ROOM_NAME, Room.spike_hall_layout(), doors, palette)
    cx, cy = room.rect.center
    room.maid_spot = (cx, cy)
    room.npc_spot = (cx, cy + 20)
    room.maid_broom = (cx + 34, cy + 16)
    room.maid_bucket = (cx - 36, cy + 18)
    room.floor_decor.append(paint_clutter(room, rng))
    return room


def paint_clutter(room, rng):
    """A floor_decor painter for the Maid's room: rubbish all over the floor
    (crumpled papers, broken crockery, dust heaps, rags, apple cores, bits
    of straw and wood), placed now (from `rng`) so it's the same each time."""
    T = Room.TILE_SIZE
    keep_clear = {t for tiles in room.approach_tiles.values() for t in tiles}
    floor = [(c, r) for r in range(1, room.rows - 1) for c in range(1, room.cols - 1)
             if not room.is_solid(c, r) and (c, r) not in keep_clear]
    items = []
    for _ in range(rng.randint(*MAID_CLUTTER)):
        if not floor:
            break
        c, r = rng.choice(floor)
        items.append((rng.choice(("paper", "paper", "shards", "dust", "rag", "core", "sticks", "dust")),
                      c * T + rng.randint(6, T - 6), r * T + rng.randint(6, T - 6),
                      rng.uniform(0, 360), rng.randrange(1 << 30)))

    def paint(surface):
        for kind, x, y, angle, seed in items:
            pick = random.Random(seed)
            if kind == "dust":                          # A grey heap of dust and fluff
                for _ in range(5):
                    rx, ry = pick.randint(4, 9), pick.randint(2, 5)
                    pygame.draw.ellipse(surface, (110, 104, 98),
                                        (x - rx + pick.randint(-4, 4), y - ry + pick.randint(-2, 2), 2 * rx, 2 * ry))
                pygame.draw.ellipse(surface, (140, 134, 126), (x - 4, y - 2, 8, 3))
                continue
            image = pygame.Surface((24, 24), pygame.SRCALPHA)
            if kind == "paper":                         # A crumpled ball of paper
                pygame.draw.circle(image, (214, 206, 186), (12, 12), 5)
                for _ in range(4):
                    a = pick.uniform(0, 6.28)
                    pygame.draw.line(image, (150, 142, 124), (12, 12),
                                     (12 + 4 * math.cos(a), 12 + 4 * math.sin(a)), 1)
            elif kind == "shards":                      # A broken plate
                for _ in range(3):
                    cx, cy = 12 + pick.randint(-5, 5), 12 + pick.randint(-4, 4)
                    pts = [(cx + pick.randint(-4, 4), cy + pick.randint(-3, 3)) for _ in range(3)]
                    pygame.draw.polygon(image, (232, 232, 236), pts)
                    pygame.draw.polygon(image, (90, 110, 170), pts, 1)
            elif kind == "rag":                         # A dirty rag
                pygame.draw.polygon(image, (150, 128, 100), [(4, 9), (17, 6), (20, 14), (8, 18)])
                pygame.draw.line(image, (110, 92, 70), (7, 12), (17, 10), 1)
            elif kind == "core":                        # An apple core
                pygame.draw.ellipse(image, (232, 220, 170), (9, 8, 6, 9))
                pygame.draw.ellipse(image, (170, 40, 40), (8, 6, 8, 3))
                pygame.draw.ellipse(image, (170, 40, 40), (8, 15, 8, 3))
                pygame.draw.line(image, (90, 60, 30), (12, 6), (13, 3), 1)
            else:                                       # Bits of straw and splintered wood
                for _ in range(4):
                    a = pick.uniform(0, 3.14)
                    l = pick.randint(4, 9)
                    pygame.draw.line(image, (190, 160, 90) if pick.random() < 0.5 else (120, 84, 50),
                                     (12 - l * math.cos(a), 12 - l * math.sin(a)),
                                     (12 + l * math.cos(a), 12 + l * math.sin(a)), 1)
            image = pygame.transform.rotate(image, angle)
            surface.blit(image, image.get_rect(center=(x, y)))
    return paint


class MaidBroom(pygame.sprite.Sprite):
    """Her broom, leaning by her (decoration; not solid: walked through)."""

    solid = False
    FOOT_SHADOW = 16

    def __init__(self, spot):
        super().__init__()
        self.hitbox = pygame.Rect(0, 0, 10, 8)
        self.hitbox.midbottom = (round(spot[0]), round(spot[1]))
        image = pygame.Surface((30, 70), pygame.SRCALPHA)
        pygame.draw.line(image, (120, 80, 44), (21, 2), (12, 50), 3)        # The handle, leaning
        pygame.draw.line(image, (160, 116, 70), (21, 2), (12, 50), 1)
        pygame.draw.rect(image, (110, 70, 40), (8, 48, 9, 4))               # Its binding
        pygame.draw.polygon(image, (206, 172, 96), [(7, 52), (18, 52), (24, 69), (2, 69)])  # Its straw
        for x in range(4, 24, 3):
            pygame.draw.line(image, (168, 134, 66), (12, 53), (x, 68), 1)
        self.image = image
        self.rect = image.get_rect(midbottom=(self.hitbox.centerx, self.hitbox.bottom + 1))

    def can_interact(self):
        return False

    def shadow_point(self):
        return self.hitbox.centerx, self.hitbox.bottom - 1


class MaidBucket(pygame.sprite.Sprite):
    """Her wooden bucket of grey water (decoration; not solid: walked through)."""

    solid = False
    FOOT_SHADOW = 26

    def __init__(self, spot):
        super().__init__()
        self.hitbox = pygame.Rect(0, 0, 22, 10)
        self.hitbox.midbottom = (round(spot[0]), round(spot[1]))
        image = pygame.Surface((30, 30), pygame.SRCALPHA)
        pygame.draw.polygon(image, (120, 84, 50), [(4, 10), (26, 10), (23, 28), (7, 28)])
        for x in (9, 15, 21):
            pygame.draw.line(image, (96, 64, 36), (x, 11), (x - (x - 15) // 6, 27), 1)
        for y in (14, 24):
            pygame.draw.line(image, (150, 150, 160), (5, y), (25, y), 2)       # Its iron hoops
        pygame.draw.ellipse(image, (60, 46, 30), (4, 6, 22, 8))
        pygame.draw.ellipse(image, (120, 130, 136), (6, 8, 18, 5))            # The water
        pygame.draw.arc(image, (150, 150, 160), (4, 0, 22, 18), 0.2, 2.9, 1)   # Its handle
        self.image = image
        self.rect = image.get_rect(midbottom=(self.hitbox.centerx, self.hitbox.bottom + 1))

    def can_interact(self):
        return False

    def shadow_point(self):
        return self.hitbox.centerx, self.hitbox.bottom - 1


class SakuyaNPC(pygame.sprite.Sprite):
    """The maid in the middle of the room (sakuya_sheet.png's first frame,
    facing left; turned to the player while talking). She complains about
    her work and asks to "cut loose" for a moment; agreed to, she thanks
    the player, and the moment that's closed, Main.start_maid_event begins
    (she blinks away: see `vanish`)."""

    FRAME = 40
    SCALE = 2
    FEET = (20, 38)
    HITBOX_SIZE = (30, 22)
    FOOT_SHADOW = 34
    INTERACT_RANGE = 120
    INTERACT_PROMPT = "Talk"
    NAME = "Maid"
    NAME_BEATEN = "Sakuya"          # (Her name's known, once she's fought)
    VANISH_TIME = 0.55              # Seconds she flickers before she's gone
    GREETING = ["Sweep the halls. Polish the silver. Dust every last book in this wretched "
                "library... and the moment I turn my back, someone knocks over another vase.",
                "There's no end to it. Some days I'd give anything to simply stop the clock and "
                "catch my breath.",
                "...You. You look like you can handle yourself. Would you mind terribly if I "
                "cut loose for a moment? Just a little break."]
    AGAIN = ["Changed your mind? I could really use that break..."]
    CHOICES = ["Sure, cut loose", "Not now"]
    THANKS = ["Thank you. I'll try not to take too long."]
    DECLINE = ["I see. The dust waits for no one, I suppose."]
    # Met again, after she's been beaten
    MET_AGAIN = ["Honestly, the dust in this place breeds faster than I can sweep it. And the "
                 "silver! Who keeps tarnishing the silver?",
                 "...Oh? Why, it's you! I'd know that face anywhere.",
                 "Thank you again for last time. I haven't felt so light on my feet in years."]
    STILL_CARRYING = ["And you're still carrying my gift, I see. I'm flattered.",
                      "...Say. Would you be willing to go again? I promise I won't hold back "
                      "this time."]
    REMATCH_CHOICES = ["Let's go again", "Not now"]
    REMATCH_YES = ["Splendid. Do try to keep up."]
    REMATCH_NO = ["Another time, then. I'll be here. I'm always here."]
    STILL_BLOOMING = ["And the Knife of Knives suits you beautifully. Do take care of it."]
    _frame = None

    def __init__(self, feet, room, group):
        super().__init__(group)
        self.room = room
        self.hitbox = pygame.Rect((0, 0), self.HITBOX_SIZE)
        self.hitbox.midbottom = (round(feet[0]), round(feet[1]))
        self.game = None
        self.asked = False
        self.vanish = None              # Seconds into blinking away, once she goes
        self.appear = None              # Seconds into flickering in (after her fight)
        self.animate()

    @classmethod
    def frame(cls):
        if cls._frame is None:
            try:
                sheet = pygame.image.load(Assets.sprite(MAID_SHEET)).convert_alpha()
                cls._frame = pygame.transform.scale_by(sheet.subsurface((0, 0, cls.FRAME, cls.FRAME)), cls.SCALE)
            except (pygame.error, FileNotFoundError) as error:
                print(f"Maid sprite missing, using placeholder: {error}")
                cls._frame = pygame.Surface((80, 80), pygame.SRCALPHA)
                pygame.draw.ellipse(cls._frame, (90, 110, 130), (24, 10, 32, 66))
        return cls._frame

    def portrait(self):
        return self.frame()

    def talking(self):
        return self.game is not None and self.game.dialogue is not None

    def update(self, dt, *_):
        if self.vanish is not None:
            self.vanish += dt
        if self.appear is not None:
            self.appear += dt
        self.animate()

    def animate(self):
        image = self.frame()
        if self.talking() and self.game.player.pos.x > self.hitbox.centerx:
            image = pygame.transform.flip(image, True, False)
        if self.vanish is not None:                     # Flickering out of existence
            image = image.copy()
            on = int(self.vanish * 30) % 2 == 0
            image.set_alpha(round((230 if on else 40) * max(0.0, 1 - self.vanish / self.VANISH_TIME)))
        elif self.appear is not None and self.appear < self.VANISH_TIME:     # Flickering in
            image = image.copy()
            on = int(self.appear * 30) % 2 == 0
            image.set_alpha(round((255 if on else 60) * min(1.0, 0.3 + self.appear / self.VANISH_TIME)))
        fx = self.FEET[0] * self.SCALE
        self.image = image
        self.rect = image.get_rect(topleft=(round(self.hitbox.centerx - fx),
                                            round(self.hitbox.bottom - self.FEET[1] * self.SCALE)))

    @property
    def gone(self):
        return self.vanish is not None and self.vanish >= self.VANISH_TIME

    def interact_point(self):
        return self.hitbox.center

    def prompt_anchor(self):
        return self.rect.centerx, self.rect.top + 8

    def can_interact(self):
        return self.vanish is None and self.appear is None

    @property
    def appeared(self):
        return self.appear is not None and self.appear >= self.VANISH_TIME

    def interact(self, game):
        self.game = game
        if game.player.sakuya_beaten:
            return self.interact_again(game)

        def answered(choice):
            if choice != 0:
                return Dialogue.Dialogue(self.NAME, self.DECLINE, portrait=self.portrait())
            return Dialogue.Dialogue(self.NAME, self.THANKS, portrait=self.portrait(),
                                     on_close=lambda _: game.start_maid_event(self))
        pages = self.AGAIN if self.asked else self.GREETING
        self.asked = True
        return Dialogue.Dialogue(self.NAME, pages, choices=self.CHOICES,
                                 on_close=answered, portrait=self.portrait())

    def interact_again(self, game):
        """Met again after she's been beaten: her complaints, then she knows
        them and thanks them. Holding the Flowering Knife, she asks for a
        rematch (Main.start_maid_rematch)."""
        player, name = game.player, self.NAME_BEATEN
        pages = self.REMATCH_NO[-1:] if self.asked else list(self.MET_AGAIN)
        if player.holds_weapon("flowering_knife"):
            if self.asked:
                pages = ["Changed your mind? I'm more than ready to go again."]
            self.asked = True

            def answered(choice):
                if choice != 0:
                    return Dialogue.Dialogue(name, self.REMATCH_NO, portrait=self.portrait())
                return Dialogue.Dialogue(name, self.REMATCH_YES, portrait=self.portrait(),
                                         on_close=lambda _: game.start_maid_rematch(self))
            return Dialogue.Dialogue(name, pages + ([] if pages[0].startswith("Changed") else self.STILL_CARRYING),
                                     choices=self.REMATCH_CHOICES, on_close=answered, portrait=self.portrait())
        if player.holds_weapon("blossom_knife") and not self.asked:
            pages = pages + self.STILL_BLOOMING
        self.asked = True
        return Dialogue.Dialogue(name, pages, portrait=self.portrait())


# --------------------------------------------------------------------------- #
# The Gambler's Den
# --------------------------------------------------------------------------- #
GAMBLER_ROOM_NAME = "Gambler's Den"
GAMES_PER_SPAWN = 7             # Hands of blackjack he'll play in one room (Blackjack.py)...
WINS_PER_SPAWN = 3              # ...unless the player wins this many first (hands_left)
DIE_PRICE = 100                 # A Golden Die (raised in deeper dungeons: die_price)
DICE_PER_SPAWN = 3              # Golden Dice he'll sell in one room
FELT = (30, 96, 62)             # His table: its felt...
FELT_DARK = (20, 66, 44)
TABLE_WOOD = (110, 66, 34)            # ...its frame...
TABLE_WOOD_DARK = (70, 40, 20)
RUG = (96, 26, 34)              # ...and the rug under it
RUG_TRIM = (196, 150, 70)
CHIP_COLORS = ((200, 40, 50), (40, 90, 190), (235, 235, 235), (30, 30, 30), (230, 190, 60))


def hands_left(room):
    """Hands of blackjack the Gambler will still play in `room`: none once
    the player's won WINS_PER_SPAWN there, else what's left of GAMES_PER_SPAWN."""
    return 0 if room.gambler_wins_left <= 0 else max(0, room.gambler_games_left)


def die_price():
    """A Golden Die's price now: DIE_PRICE, raised in deeper dungeons like a price."""
    return Progression.exact_price(DIE_PRICE)


def gambler_layout():
    """An open room: walls round the edge, nothing inside."""
    grid = [[Room.FLOOR] * Room.GRID_COLS for _ in range(Room.GRID_ROWS)]
    for r in range(Room.GRID_ROWS):
        grid[r][0] = grid[r][Room.GRID_COLS - 1] = Room.WALL
    for c in range(Room.GRID_COLS):
        grid[0][c] = grid[Room.GRID_ROWS - 1][c] = Room.WALL
    grid[Room.GRID_ROWS // 2][Room.GRID_COLS // 2] = Room.PLAYER_SPAWN
    return ["".join(row) for row in grid]


def table_spot(side):
    """(the table's rect, the Gambler's feet) for a table against the `side`
    wall, in the middle of it: he stands between it and the wall."""
    T = Room.TILE_SIZE
    cc, rc = Room.GRID_COLS // 2, Room.GRID_ROWS // 2
    if side == "north":
        table = Room.tile_rect(cc - 1, 3).union(Room.tile_rect(cc + 1, 3))
        feet = Room.tile_rect(cc, 2).midbottom
    elif side == "south":
        table = Room.tile_rect(cc - 1, Room.GRID_ROWS - 4).union(Room.tile_rect(cc + 1, Room.GRID_ROWS - 4))
        feet = Room.tile_rect(cc, Room.GRID_ROWS - 3).midbottom
    elif side == "west":
        table = Room.tile_rect(3, rc - 1).union(Room.tile_rect(3, rc + 1))
        feet = Room.tile_rect(2, rc).midbottom
    else:
        table = Room.tile_rect(Room.GRID_COLS - 4, rc - 1).union(Room.tile_rect(Room.GRID_COLS - 4, rc + 1))
        feet = Room.tile_rect(Room.GRID_COLS - 3, rc).midbottom
    return table, feet


def paint_rug(room, rng):
    """A floor_decor painter: a red rug with a gold trim under the table and
    the Gambler, a few chips dropped about it."""
    T = Room.TILE_SIZE
    rug = room.gambler_table.inflate(2 * T, 2 * T)
    dropped = [((rng.uniform(rug.left - T, rug.right + T), rng.uniform(rug.top - T, rug.bottom + T)),
                rng.choice(CHIP_COLORS)) for _ in range(rng.randint(3, 6))]
    dropped = [(spot, color) for spot, color in dropped
               if not room.is_solid(int(spot[0] // T), int(spot[1] // T))]

    def paint(surface):
        shade = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        pygame.draw.rect(shade, (0, 0, 0, 70), rug.move(3, 4), border_radius=6)
        surface.blit(shade, (0, 0))
        pygame.draw.rect(surface, RUG, rug, border_radius=6)
        pygame.draw.rect(surface, RUG_TRIM, rug.inflate(-10, -10), 2, border_radius=4)
        pygame.draw.rect(surface, RUG_TRIM, rug, 3, border_radius=6)
        for (x, y), color in dropped:
            pygame.draw.circle(surface, (20, 20, 20), (round(x) + 1, round(y) + 2), 5)
            pygame.draw.circle(surface, color, (round(x), round(y)), 5)
            pygame.draw.circle(surface, (250, 250, 250), (round(x), round(y)), 5, 1)
    return paint


def generate_gambler_room(doors, side, palette=None, rng=random):
    """The Gambler's Den: his table against the `side` wall (which must
    have no door), him behind it (npc_spot: his feet). No enemies."""
    if side in doors:
        raise ValueError(f"The Gambler's table needs a wall with no door, got {side!r}")
    room = Room.Room(GAMBLER_ROOM_NAME, gambler_layout(), doors, palette,
                     open_sides=[s for s in Room.SIDES if s != side])
    room.gambler_side = side
    room.gambler_table, room.npc_spot = table_spot(side)
    room.gambler_games_left = GAMES_PER_SPAWN
    room.gambler_wins_left = WINS_PER_SPAWN
    room.gambler_dice_left = DICE_PER_SPAWN
    room.floor_decor.append(paint_rug(room, rng))
    return room


# --------------------------------------------------------------------------- #
# His table
# --------------------------------------------------------------------------- #
class GamblerTable(pygame.sprite.Sprite):
    """The card table: solid, green felt in a wooden frame, a few cards and
    stacks of chips on it. (Nothing to use: the Gambler's talked to across it.)"""

    solid = True
    INTERACT_RANGE = 0

    def __init__(self, room):
        super().__init__()
        self.hitbox = room.gambler_table.copy()
        across = room.gambler_side in ("north", "south")
        w, h = self.hitbox.size
        lift = 14                                   # (Its top drawn a little above its footprint)
        image = pygame.Surface((w, h + lift), pygame.SRCALPHA)
        top = pygame.Rect(0, 0, w, h)
        pygame.draw.rect(image, TABLE_WOOD_DARK, (4, lift + 4, w - 8, h - 4), border_radius=4)    # (Its legs' side)
        pygame.draw.rect(image, TABLE_WOOD, top, border_radius=6)
        felt = top.inflate(-10, -10)
        pygame.draw.rect(image, FELT, felt, border_radius=4)
        pygame.draw.rect(image, FELT_DARK, felt, 2, border_radius=4)
        pygame.draw.rect(image, TABLE_WOOD_DARK, top, 2, border_radius=6)
        rng = random.Random(room.gambler_table.x * 31 + room.gambler_table.y)
        cards = [(felt.centerx + d * 14, felt.centery - 2) for d in (-1, 0, 1)] if across else \
                [(felt.centerx - 2, felt.centery + d * 14) for d in (-1, 0, 1)]
        for i, (x, y) in enumerate(cards):          # Three cards, fanned
            card = pygame.Surface((12, 17), pygame.SRCALPHA)
            card.fill((245, 240, 230))
            pygame.draw.rect(card, (150, 30, 40) if i == 1 else (40, 40, 60), card.get_rect().inflate(-6, -8))
            pygame.draw.rect(card, (90, 90, 90), card.get_rect(), 1)
            card = pygame.transform.rotate(card, (i - 1) * 14)
            image.blit(card, card.get_rect(center=(x, y)))
        for corner in ((felt.left + 9, felt.top + 9), (felt.right - 9, felt.bottom - 9)):
            for k in range(rng.randint(2, 4)):      # Stacks of chips
                color = CHIP_COLORS[(k + corner[0]) % len(CHIP_COLORS)]
                pygame.draw.ellipse(image, (20, 20, 20), (corner[0] - 6, corner[1] - 3 - 2 * k + 1, 12, 6))
                pygame.draw.ellipse(image, color, (corner[0] - 6, corner[1] - 3 - 2 * k, 12, 6))
        self.image = image
        self.rect = image.get_rect(bottomleft=(self.hitbox.left, self.hitbox.bottom))

    def interact_point(self):
        return self.hitbox.center

    def can_interact(self):
        return False

    def update(self, dt, *_):
        pass


# --------------------------------------------------------------------------- #
# The Gambler
# --------------------------------------------------------------------------- #
class Gambler(pygame.sprite.Sprite):
    """The Gambler (npc_gambler_sheet.png: three 40 x 40 frames, drawn at
    twice size: looking left, facing the viewer, and from behind). He faces
    into the room across his table, whichever wall it's against (animate).
    Talked to (across the table: interact_point is in front of it), he deals
    a hand of blackjack (Blackjack.TableUI) or sells a Golden Die."""

    SHEET = "npc_gambler_sheet.png"
    FRAME_SIZE = (40, 40)
    SCALE = 2
    HITBOX_SIZE = (40, 26)
    FOOT_SHADOW = 36
    INTERACT_RANGE = 90
    INTERACT_PROMPT = "Talk"
    NAME = "Gambler"
    GREETING = ["Well, well. Care to try your luck against the house?",
                "Cards, or perhaps a little something to change your fortunes. A Golden Die, "
                "say. Roll it when the road offers you a blessing you don't care for."]
    AGAIN = ["Back for more? The table's still warm."]
    LEAVE = ["Fortune favors the bold. Come back when you're feeling bolder."]
    NO_GAMES = ["I've dealt my last hand for you. Even I know when to stop."]
    NO_WINS = ["Three times you've beaten me. I'd be a fool to deal you another. The table's closed."]
    NO_GOLD = ["You can't pay for that, friend. Not with what's in your purse."]
    NO_DICE = ["That was my last die, friend. Fortune only stretches so far."]
    DIE_BOUGHT = ["A Golden Die. When the road's blessings disappoint, roll it, and see what else it offers."]
    MORE = "Anything else?"
    _frames = None

    def __init__(self, feet, room, group):
        super().__init__(group)
        self.room = room
        self.hitbox = pygame.Rect((0, 0), self.HITBOX_SIZE)
        self.hitbox.midbottom = (round(feet[0]), round(feet[1]))
        self.game = None
        self.greeted = False
        self.animate()

    @classmethod
    def frames(cls):
        if cls._frames is None:
            try:
                sheet = pygame.image.load(Assets.sprite(cls.SHEET)).convert_alpha()
                w, h = cls.FRAME_SIZE
                cls._frames = [pygame.transform.scale_by(sheet.subsurface((i * w, 0, w, h)), cls.SCALE)
                               for i in range(sheet.get_width() // w)]
            except (pygame.error, FileNotFoundError, ValueError) as error:
                print(f"Gambler sprite missing, using placeholder: {error}")
                placeholder = pygame.Surface((80, 80), pygame.SRCALPHA)
                pygame.draw.ellipse(placeholder, (90, 40, 50), (20, 10, 40, 66))
                cls._frames = [placeholder] * 3
        return cls._frames

    def portrait(self):
        return self.frames()[0]

    def update(self, dt, *_):
        self.animate()

    def animate(self):
        """Looking into the room from his wall: at the top (north), facing
        the viewer (frame 2); at the bottom (south), from behind (frame 3);
        at the left or right (west/east), frame 1, which looks left
        (mirrored against the west wall, to look right)."""
        frames = self.frames()
        side = self.room.gambler_side
        if side == "north":
            image = frames[min(1, len(frames) - 1)]
        elif side == "south":
            image = frames[min(2, len(frames) - 1)]
        else:
            image = frames[0]
            if side == "west":
                image = pygame.transform.flip(image, True, False)
        self.image = image
        self.rect = image.get_rect(midbottom=(self.hitbox.centerx, self.hitbox.bottom + 4))

    # --- Talking (see Interact.py) ------------------------------------------ #
    def interact_point(self):
        """In front of his table (the side facing the room), so he's talked
        to across it."""
        table = self.room.gambler_table
        side = self.room.gambler_side
        return {"north": table.midbottom, "south": table.midtop,
                "west": table.midright, "east": table.midleft}[side]

    def prompt_anchor(self):
        return self.rect.centerx, self.rect.top + 2

    def interact(self, game):
        self.game = game
        pages = self.AGAIN if self.greeted else self.GREETING
        self.greeted = True
        return self.menu(game, pages)

    def menu(self, game, pages):
        """`pages`, then: a hand of blackjack (while he's any left to play),
        a Golden Die (while he's any left to sell: DICE_PER_SPAWN), or leave."""
        self.game = game
        left = hands_left(self.room)
        dice_left = self.room.gambler_dice_left
        dice = game.player.golden_dice
        actions, choices = [], []
        if left > 0:
            actions.append("play")
            choices.append(f"Play blackjack ({left} hand{'s' if left != 1 else ''} left)")
        if dice_left > 0:
            actions.append("die")
            choices.append(f"Buy a Golden Die ({die_price()}g; {dice_left} left; you have {dice})")
        actions.append("leave")
        choices.append("Leave")

        def answered(choice):
            if choice is None:
                return None
            action = actions[choice]
            if action == "play":
                game.open_table(self)               # The wager, then the hand (TableUI)
                return None
            if action == "die":
                return self.sell_die(game)
            return Dialogue.Dialogue(self.NAME, self.LEAVE, portrait=self.portrait())
        return Dialogue.Dialogue(self.NAME, list(pages), choices=choices, on_close=answered,
                                 portrait=self.portrait())

    def sell_die(self, game):
        player = game.player
        price = die_price()
        if player.gold < price:
            return self.menu(game, self.NO_GOLD)
        player.gold -= price
        player.golden_dice += 1
        self.room.gambler_dice_left -= 1
        import Sound                        # (As the rest of this file does)
        Sound.play("skill_unlock")
        game.announce(f"+1 Golden Die ({player.golden_dice})")
        print(f"Bought a Golden Die for {price}g ({player.golden_dice} now; he has {self.room.gambler_dice_left} left).")
        said = self.DIE_BOUGHT if self.room.gambler_dice_left > 0 else self.NO_DICE
        return self.menu(game, said + [self.MORE])

    def after_hand(self, game, said):
        """Back to talking once a hand's done: what he says, then his menu."""
        if self.room.gambler_wins_left <= 0:
            said = said + self.NO_WINS
        elif self.room.gambler_games_left <= 0:
            said = said + self.NO_GAMES
        return self.menu(game, said + [self.MORE])


# --------------------------------------------------------------------------- #
# The Saint's Memorial (the Graveyard)
# --------------------------------------------------------------------------- #
STATUE_ROOM_NAME = "Saint's Memorial"
STATUE_STAND = 1.6              # Tiles in front of (below) the statue's foot the Cursed Soul stands
STATUE_SIZE = (104, 156)        # The statue as drawn (pixels)...
STATUE_HITBOX = (64, 30)        # ...and its solid foot (its pedestal's base)
STONE = (150, 150, 158)
STONE_LIGHT = (188, 188, 196)
STONE_DARK = (98, 98, 108)
STONE_DEEP = (66, 66, 76)
MOSS = (82, 104, 70)


def generate_statue_room(doors, palette=None):
    """The Saint's Memorial: open floor, an angel statue near the middle
    (statue_spot: its foot; AngelStatue), and the Cursed Soul standing before
    it (npc_spot: his feet; Enemy.CursedSoul), both put there by Main.py. On
    every Graveyard floor but its last, as well as the floor's other special
    rooms (see Dungeon). No enemies."""
    room = Room.Room(STATUE_ROOM_NAME, Room.spike_hall_layout(), doors, palette)
    room.statue_spot = (room.rect.centerx, room.rect.centery - Room.TILE_SIZE // 2)
    room.npc_spot = (room.statue_spot[0], room.statue_spot[1] + round(STATUE_STAND * Room.TILE_SIZE))
    return room


def _draw_angel_statue():
    """The statue: a weathered stone angel on a pedestal, wings half
    spread, hands together in prayer, a halo of stone over her bowed head;
    cracks, chips and a little moss."""
    w, h = STATUE_SIZE
    image = pygame.Surface((w, h), pygame.SRCALPHA)
    cx = w // 2
    # The pedestal: a stepped block
    base = pygame.Rect(0, 0, 76, 26)
    base.midbottom = (cx, h - 2)
    step = pygame.Rect(0, 0, 62, 14)
    step.midbottom = (cx, base.top + 2)
    for rect, color in ((base, STONE_DARK), (step, STONE)):
        pygame.draw.rect(image, color, rect, border_radius=3)
        pygame.draw.rect(image, STONE_DEEP, rect, 2, border_radius=3)
    pygame.draw.line(image, STONE_LIGHT, (base.left + 4, base.top + 4), (base.right - 4, base.top + 4), 1)
    plaque = pygame.Rect(0, 0, 30, 9)
    plaque.center = (cx, base.centery + 2)
    pygame.draw.rect(image, STONE_DEEP, plaque, border_radius=2)
    for i in range(4):                                  # (Its worn lettering)
        pygame.draw.line(image, STONE, (plaque.left + 4 + i * 6, plaque.centery), (plaque.left + 7 + i * 6, plaque.centery), 1)
    feet = step.top + 2
    # The wings: behind her, feathered, reaching up and out
    for side in (-1, 1):
        wing = [(cx + side * 8, feet - 70), (cx + side * 46, feet - 104), (cx + side * 50, feet - 84),
                (cx + side * 44, feet - 56), (cx + side * 34, feet - 34), (cx + side * 14, feet - 30)]
        pygame.draw.polygon(image, STONE_DARK, wing)
        pygame.draw.polygon(image, STONE_DEEP, wing, 2)
        for k in range(4):                              # Feathers
            y = feet - 92 + k * 15
            pygame.draw.line(image, STONE, (cx + side * 16, y + 8), (cx + side * (44 - k * 4), y), 2)
    # Her robe: long, falling to the pedestal in folds
    robe = [(cx - 12, feet - 76), (cx + 12, feet - 76), (cx + 22, feet), (cx - 22, feet)]
    pygame.draw.polygon(image, STONE, robe)
    for dx in (-10, -3, 5, 12):                         # Folds
        pygame.draw.line(image, STONE_DARK, (cx + dx * 0.5, feet - 56), (cx + dx, feet - 2), 2)
    pygame.draw.polygon(image, STONE_DEEP, robe, 2)
    # Hands together in prayer, before her chest
    pygame.draw.polygon(image, STONE_LIGHT, [(cx, feet - 74), (cx + 5, feet - 60), (cx - 5, feet - 60)])
    pygame.draw.line(image, STONE_DARK, (cx, feet - 73), (cx, feet - 61), 1)
    # Her head, bowed, hair falling round it; her halo
    pygame.draw.circle(image, STONE_DARK, (cx, feet - 84), 10)
    pygame.draw.circle(image, STONE, (cx, feet - 82), 8)
    pygame.draw.ellipse(image, STONE_LIGHT, (cx - 13, feet - 104, 26, 9), 3)
    # Weathering: a crack down her robe, chips, moss at her feet and on the pedestal
    pygame.draw.lines(image, STONE_DEEP, False, [(cx + 6, feet - 50), (cx + 3, feet - 38), (cx + 8, feet - 26),
                                                 (cx + 4, feet - 12)], 1)
    pygame.draw.line(image, STONE_DEEP, (cx - 38, feet - 70), (cx - 33, feet - 62), 1)
    for x, y, r in ((cx - 20, feet + 2, 5), (cx - 30, base.top + 6, 4), (cx + 26, base.top + 3, 3),
                    (cx + 18, feet, 3), (cx - 44, feet - 46, 3)):
        pygame.draw.circle(image, MOSS, (x, y), r)
    return image


class AngelStatue(pygame.sprite.Sprite):
    """The angel statue (see generate_statue_room): solid at its foot, drawn
    among the characters (it's tall), so whoever's behind it is hidden by it.
    It memorializes the saint sealed away in the Graveyard (Ceraphina)."""

    solid = True
    INTERACT_RANGE = 0
    FOOT_SHADOW = 80
    _image = None

    def __init__(self, foot):
        super().__init__()
        if AngelStatue._image is None:
            AngelStatue._image = _draw_angel_statue()
        self.image = AngelStatue._image
        self.hitbox = pygame.Rect((0, 0), STATUE_HITBOX)
        self.hitbox.midbottom = (round(foot[0]), round(foot[1]))
        self.rect = self.image.get_rect(midbottom=(self.hitbox.centerx, self.hitbox.bottom + 2))

    def interact_point(self):
        return self.hitbox.center

    def can_interact(self):
        return False

    def update(self, dt, *_):
        pass


# --------------------------------------------------------------------------- #
# The Old Master (any biome)
# --------------------------------------------------------------------------- #
MASTER_ROOM_NAME = "Old Master"
MASTER_STAND = 1.6              # Tiles in front of (below) his training gear he stands
# id: (name, base price in gold, what he says it does). Main.master_service
# does them (Retrain: Main.open_retrain, then RetrainUI).
MASTER_SERVICES = {
    "retrain": ("Retrain", 150, "Habits can be unlearned. Pick one of your boons, and I'll train it out of "
                                "you, and something new in. You choose what, from what I see in you."),
    "spar": ("Spar", 300, "Cross blades with me a while. You'll come away a better fighter: a Melee, "
                          "Lunge, Cleaving or Reach Boon - whichever the bout teaches you."),
    "old_weapon": ("Old Weapon", 400, "I've a few old blades I no longer need. One of them is yours, "
                                      "whichever comes to hand."),
    "masters_weapon": ("Master's Weapon", 800,
                       "My own sword, the Master Blade. Longer and keener than any longsword - "
                       "and while you're unhurt, every cut sends a beam of light out from it."),
}
MASTER_FIXED_SERVICE = "retrain"    # He always offers this one...
MASTER_SERVICES_OFFERED = 2     # ...and one of the others (the ones that vary): two in all
SPAR_BOONS = ("melee_boon", "lunge_boon", "cleaving_boon", "reach_boon")    # (By rarity: Boons.random_boon)
RETRAIN_CHOICES = 3             # New Boons offered for the one retrained

GEAR_SIZE = (120, 64)           # Pixels: his training gear as drawn, before GEAR_SCALE...
GEAR_HITBOX = (110, 20)         # ...and its solid foot
GEAR_SCALE = 1.5
GEAR_SHADOW = 150
WOOD = (128, 88, 52)
WOOD_DARK = (78, 52, 30)
WOOD_LIGHT = (168, 122, 76)
STRAW = (214, 186, 110)
STRAW_DARK = (160, 132, 70)
STEEL = (196, 200, 212)
STEEL_DARK = (110, 114, 128)
GEAR_IRON = (62, 62, 70)
GEAR_IRON_LIGHT = (104, 104, 116)
GRIP = (96, 40, 36)


def master_layout():
    """The Old Master's room: open floor (Room.spike_hall_layout)."""
    return Room.spike_hall_layout()


def master_prices_order(services):
    """`services` (ids) cheapest first."""
    return sorted(services, key=lambda s: MASTER_SERVICES[s][1])


def generate_master_room(doors, palette=None, rng=random, master_blade=True):
    """The Old Master's room: empty floor, but for his training gear in the
    middle (master_spot; TrainingGear) and him standing before it (npc_spot,
    his feet; OldMaster), both put there by Main.py. He offers
    MASTER_SERVICES_OFFERED of his services, cheapest first: always Retrain
    (MASTER_FIXED_SERVICE), and the rest picked now from the others (not
    Master's Weapon if `master_blade` is False: it's been bought this run)."""
    room = Room.Room(MASTER_ROOM_NAME, master_layout(), doors, palette)
    room.master_spot = (room.rect.centerx, room.rect.centery - Room.TILE_SIZE // 2)
    foot = room.master_spot[1] + round(GEAR_HITBOX[1] * GEAR_SCALE / 2)
    room.npc_spot = (room.master_spot[0], foot + round(MASTER_STAND * Room.TILE_SIZE))
    varying = sorted(s for s in MASTER_SERVICES if s != MASTER_FIXED_SERVICE
                     and (master_blade or s != "masters_weapon"))
    room.master_services = master_prices_order(
        [MASTER_FIXED_SERVICE] + rng.sample(varying, MASTER_SERVICES_OFFERED - 1))
    room.master_used = set()
    return room


def master_price(service):
    """What a service costs now: raised in deeper dungeons like any price,
    to the nearest whole gold (Progression.exact_price, as the Bone Mender's)."""
    return Progression.exact_price(MASTER_SERVICES[service][1])


class TrainingGear(pygame.sprite.Sprite):
    """The Old Master's training gear: a wooden rack of practice swords and a
    spear, a straw training dummy, and weights on the floor before them (a
    barbell and a kettlebell). Solid; not used."""

    solid = True
    FOOT_SHADOW = GEAR_SHADOW

    def __init__(self, spot):
        super().__init__()
        self.hitbox = pygame.Rect((0, 0), (round(GEAR_HITBOX[0] * GEAR_SCALE), round(GEAR_HITBOX[1] * GEAR_SCALE)))
        self.hitbox.center = (round(spot[0]), round(spot[1]))
        self.image = pygame.transform.scale_by(self.draw_gear(), GEAR_SCALE)
        self.rect = self.image.get_rect(midbottom=(self.hitbox.centerx, self.hitbox.bottom + 3))

    def can_interact(self):
        return False

    def shadow_point(self):
        return self.hitbox.centerx, self.hitbox.bottom - 2

    def update(self, dt, *_):
        pass

    @staticmethod
    def draw_gear():
        w, h = GEAR_SIZE
        image = pygame.Surface(GEAR_SIZE, pygame.SRCALPHA)
        ground = h - 4
        # The rack (left): two posts on feet, two cross bars
        rack_l, rack_r = 6, 58
        for x in (rack_l, rack_r):
            pygame.draw.rect(image, WOOD_DARK, (x - 1, 10, 6, ground - 9))
            pygame.draw.rect(image, WOOD, (x, 11, 4, ground - 11))
            pygame.draw.rect(image, WOOD_DARK, (x - 4, ground - 3, 12, 4))
        for y in (16, ground - 16):
            pygame.draw.rect(image, WOOD_DARK, (rack_l, y - 1, rack_r - rack_l + 4, 5))
            pygame.draw.rect(image, WOOD_LIGHT, (rack_l, y, rack_r - rack_l + 4, 2))
        # Its practice swords, standing point down behind the bars
        for x in (16, 26, 36):
            pygame.draw.polygon(image, STEEL_DARK, [(x - 2, 8), (x + 2, 8), (x + 2, ground - 8), (x, ground - 4),
                                                    (x - 2, ground - 8)])
            pygame.draw.line(image, STEEL, (x - 1, 9), (x - 1, ground - 8), 1)
            pygame.draw.rect(image, (176, 140, 60), (x - 5, 7, 11, 3))     # Guard
            pygame.draw.rect(image, GRIP, (x - 1, 0, 3, 7))                 # Grip
            pygame.draw.circle(image, (176, 140, 60), (x, 0), 2)            # Pommel
        # A spear
        pygame.draw.line(image, WOOD_DARK, (47, 2), (47, ground - 4), 3)
        pygame.draw.line(image, WOOD_LIGHT, (46, 4), (46, ground - 6), 1)
        pygame.draw.polygon(image, STEEL, [(44, 4), (47, -4), (50, 4), (47, 8)])
        # The training dummy (right): a post, a straw body and head, cross arm
        cx = 94
        pygame.draw.rect(image, WOOD_DARK, (cx - 3, 24, 6, ground - 24))
        pygame.draw.rect(image, WOOD_DARK, (cx - 9, ground - 3, 18, 4))
        pygame.draw.rect(image, WOOD_DARK, (cx - 18, 26, 36, 5), border_radius=2)
        pygame.draw.rect(image, WOOD, (cx - 17, 27, 34, 2))
        body = pygame.Rect(cx - 9, 22, 18, 26)
        pygame.draw.ellipse(image, STRAW_DARK, body.inflate(2, 2))
        pygame.draw.ellipse(image, STRAW, body)
        for y in (28, 36, 42):                                              # Rope bindings
            pygame.draw.line(image, WOOD_DARK, (body.left + 2, y), (body.right - 3, y), 1)
        pygame.draw.circle(image, STRAW_DARK, (cx, 14), 8)
        pygame.draw.circle(image, STRAW, (cx, 14), 7)
        pygame.draw.line(image, (150, 40, 40), (cx - 3, 12), (cx + 3, 18), 2)    # A cut across its face
        for dx in (-5, -1, 3):                                              # Straw sticking out
            pygame.draw.line(image, STRAW, (cx + dx, 7), (cx + dx - 1, 4), 1)
        # The weights, on the floor in front: a barbell and a kettlebell
        bar_y = ground - 2
        pygame.draw.line(image, STEEL_DARK, (20, bar_y), (62, bar_y), 2)
        for x in (24, 58):
            pygame.draw.rect(image, GEAR_IRON, (x - 3, bar_y - 7, 6, 14), border_radius=2)
            pygame.draw.rect(image, GEAR_IRON_LIGHT, (x - 2, bar_y - 6, 1, 12))
        pygame.draw.circle(image, GEAR_IRON, (74, ground - 4), 6)
        pygame.draw.circle(image, GEAR_IRON_LIGHT, (72, ground - 6), 2)
        pygame.draw.arc(image, GEAR_IRON, (69, ground - 16, 10, 10), 0, math.pi, 2)
        return image


class OldMaster(pygame.sprite.Sprite):
    """The Old Master (npc_old_master_sheet.png: two 40 x 40 frames). He
    stands before his training gear (frame 1); talked to, he turns to the
    player, arms folded (frame 2), and offers two of his services
    (MASTER_SERVICES: always Retrain, and one of the others picked when the
    floor is made; cheapest first), each bought once, at prices raised in
    deeper dungeons (see Main.master_service)."""

    SHEET = "npc_old_master_sheet.png"
    FRAME_SIZE = (40, 40)
    SCALE = 2
    FEET = (20, 38)                 # Where his feet are in a frame (sheet pixels)
    HITBOX_SIZE = (36, 24)
    FOOT_SHADOW = 36
    INTERACT_RANGE = 120
    INTERACT_PROMPT = "Talk"
    NAME = "Old Master"
    GREETING = ["Hm. Light on your feet, heavy in your swing. I've seen worse.",
                "I've taught more fighters than I can count. For a little coin, I'll teach you."]
    AGAIN = ["Back for more? Good. What will it be?"]
    MORE = "Anything else?"
    BACK = ["Something else, then?"]
    NO_GOLD = ["Lessons aren't free, and you haven't the coin. Something else?"]
    NO_BOONS = ["You've nothing for me to retrain yet. Come back once you've learned something."]
    FAREWELL = ["Keep your guard up."]
    DONE = ["I've taught you all I can for now. Go and use it."]
    DONE_FOR_NOW = ["That's all I've time for. Go on."]
    CHANGED_MIND = ["Changed your mind? Keep your coin, then."]
    _frames = None

    def __init__(self, feet, room, group):
        super().__init__(group)
        self.room = room
        self.hitbox = pygame.Rect((0, 0), self.HITBOX_SIZE)
        self.hitbox.midbottom = (round(feet[0]), round(feet[1]))
        self.game = None
        self.greeted = False
        self.animate()

    @classmethod
    def frames(cls):
        if cls._frames is None:
            try:
                sheet = pygame.image.load(Assets.sprite(cls.SHEET)).convert_alpha()
                w, h = cls.FRAME_SIZE
                cls._frames = [pygame.transform.scale_by(sheet.subsurface((i * w, 0, w, h)), cls.SCALE)
                               for i in range(sheet.get_width() // w)]
            except (pygame.error, FileNotFoundError, ValueError) as error:
                print(f"Old Master sprite missing, using placeholder: {error}")
                placeholder = pygame.Surface((80, 80), pygame.SRCALPHA)
                pygame.draw.ellipse(placeholder, (60, 90, 150), (24, 10, 32, 66))
                cls._frames = [placeholder] * 2
        return cls._frames

    def portrait(self):
        return self.frames()[0]

    def talking(self):
        game = self.game
        return game is not None and (game.dialogue is not None or isinstance(game.shop_ui, RetrainUI))

    def update(self, dt, *_):
        self.animate()

    def animate(self):
        """Frame 1 standing; frame 2 (arms folded) while talking, turned
        toward the player."""
        frames = self.frames()
        talking = self.talking()
        image = frames[min(len(frames) - 1, 1 if talking else 0)]
        flipped = talking and self.game.player.pos.x > self.hitbox.centerx
        if flipped:
            image = pygame.transform.flip(image, True, False)
        fx = self.FEET[0] * self.SCALE
        if flipped:
            fx = image.get_width() - fx
        self.image = image
        self.rect = image.get_rect(topleft=(round(self.hitbox.centerx - fx),
                                            round(self.hitbox.bottom - self.FEET[1] * self.SCALE)))

    # --- Talking (see Interact.py) ---------------------------------------- #
    def interact_point(self):
        return self.hitbox.center

    def prompt_anchor(self):
        return self.rect.centerx, self.rect.top + 6

    def can_interact(self):
        return True

    def offered(self):
        """The services he still offers here, cheapest first (never Master's
        Weapon once the Master Blade's been bought this run)."""
        sold = bool(self.game is not None and getattr(self.game.player, "master_blade_bought", False))
        return [s for s in self.room.master_services
                if s not in self.room.master_used and not (sold and s == "masters_weapon")]

    def interact(self, game):
        self.game = game
        if not self.offered():
            return Dialogue.Dialogue(self.NAME, self.DONE, portrait=self.portrait())
        pages = self.AGAIN if self.greeted else self.GREETING
        self.greeted = True
        return self.menu(game, pages)

    def menu(self, game, pages):
        """`pages`, then his services (names and prices, cheapest first) to
        pick from. Picking one has him explain it (explain)."""
        services = self.offered()
        if not services:
            return Dialogue.Dialogue(self.NAME, list(pages) + self.DONE_FOR_NOW, portrait=self.portrait())
        choices = [f"{MASTER_SERVICES[s][0]} ({master_price(s)}g)" for s in services] + ["Leave"]

        def answered(choice):
            if choice is None or choice >= len(services):
                return Dialogue.Dialogue(self.NAME, self.FAREWELL, portrait=self.portrait())
            return self.explain(game, services[choice])
        return Dialogue.Dialogue(self.NAME, list(pages), choices=choices,
                                 on_close=answered, portrait=self.portrait())

    def explain(self, game, service):
        """What `service` does, then: confirm (pay, and he does it) or go
        back to his other services."""
        _, _, what = MASTER_SERVICES[service]
        price = master_price(service)

        def answered(choice):
            if choice is None:
                return None                         # (Esc: the conversation's over)
            if choice != 0:
                return self.menu(game, self.BACK)
            if game.player.gold < price:
                return self.menu(game, self.NO_GOLD)
            if service == "retrain" and not retrainable_boons(game.player):
                return self.menu(game, self.NO_BOONS)
            game.player.gold -= price
            self.room.master_used.add(service)
            if service == "retrain":
                game.open_retrain(self, price)      # (His window; he speaks again once it closes)
                return None
            return self.after_service(game, game.master_service(service, self))
        return Dialogue.Dialogue(self.NAME, [what], choices=[f"Confirm ({price}g)", "Back"],
                                 on_close=answered, portrait=self.portrait())

    def after_service(self, game, said):
        """What he says once a service is done: `said`, then his other
        services if he's any left."""
        if self.offered():
            return self.menu(game, said + [self.MORE])
        return Dialogue.Dialogue(self.NAME, said + self.DONE_FOR_NOW, portrait=self.portrait())

    def retrain_cancelled(self, game, price):
        """The player backed out of the Retrain window: their gold back, and
        the service still on offer."""
        game.player.gold += price
        self.room.master_used.discard("retrain")
        return self.menu(game, self.CHANGED_MIND)


def retrainable_boons(player):
    """The player's Boons the Old Master can retrain (ids, in Boons.BOONS'
    order): any they have, but a Skill Boon only while its skill point is
    still unspent (see Boons.can_revoke)."""
    import Boons
    return [b for b in Boons.BOONS if player.boons.get(b, 0) > 0 and Boons.can_revoke(player, b)]


# --- The Retrain window ------------------------------------------------------- #
RETRAIN_PANEL = (820, 560)
RETRAIN_COLUMNS = 3
RETRAIN_CARD = (250, 190)
RETRAIN_GAP = 22
RETRAIN_BG = (14, 14, 20, 235)
RETRAIN_BORDER = (190, 190, 205)
RETRAIN_TITLE = (230, 195, 110)
RETRAIN_TEXT = (235, 235, 245)
RETRAIN_DIM = (150, 150, 165)
RETRAIN_VALUE = (255, 205, 80)
RETRAIN_CELL = (28, 28, 38)
RETRAIN_HOVER = (48, 44, 66)
DIE_GOLD = (230, 190, 80)
_retrain_fonts = {}


def _rfont(size):
    if size not in _retrain_fonts:
        _retrain_fonts[size] = pygame.font.Font(None, size)
    return _retrain_fonts[size]


def wrap_rich(text, font, width):
    """`text` wrapped to `width` in `font`, as lines of (piece, style): the
    parts between [[ and ]] gold, between << and >> green (RichText)."""
    import RichText
    words = []
    joined = False
    for piece, style in RichText.pieces(text):
        for j, word in enumerate(piece.split()):
            if j == 0 and joined and words and not piece[:1].isspace():
                words[-1].append((word, style))
            else:
                words.append([(word, style)])
        joined = bool(piece) and not piece[-1:].isspace()
    lines, line, used = [], [], 0
    space = font.size(" ")[0]
    for word in words:
        w = sum(font.size(part)[0] for part, _ in word)
        if line and used + space + w > width:
            lines.append(line)
            line, used = [], 0
        if line:
            line.append((" ", None))
            used += space
        line.extend(word)
        used += w
    if line:
        lines.append(line)
    return lines


class RetrainUI:
    """The Old Master's Retrain (in the shop screen's place: the game waits).

        pick  -- the player's Boons, each a card (icon, name, how many):
                 W/A/S/D, the arrows or the mouse to choose, E / Enter /
                 Space / click to pick one. Esc: they change their mind (their gold
                 back: OldMaster.retrain_cancelled).
        offer -- RETRAIN_CHOICES new Boons (never the one being retrained)
                 as the loading screen's cards: 1-3 or a click takes one in
                 the old one's place. R (or its button) rerolls them with a
                 Golden Die (Player.golden_dice). Esc: back to the pick.

    Once one's taken, one of the old Boon is gone (Boons.revoke) and one of
    the new is gained (Boons.grant), and the Old Master speaks again
    (after_close)."""

    def __init__(self, game, master, price):
        self.game = game
        self.master = master
        self.price = price
        self.closed = False
        self.stage = "pick"
        self.boons = retrainable_boons(game.player)
        self.selected = 0
        self.old = None                 # The Boon being retrained...
        self.choices = []               # ...and the new ones offered for it
        self.hovered = None
        self.rects = []                 # [(Rect, index)] as last drawn
        self.reroll_rect = None
        self.result = None              # (old id, new id) once done
        self.time = 0.0

    def update(self, dt):
        self.time += dt

    # --- Stages -------------------------------------------------------------- #
    def pick(self, index):
        import Boons
        if not 0 <= index < len(self.boons):
            return
        self.old = self.boons[index]
        self.choices = Boons.random_boons(RETRAIN_CHOICES, pool=[b for b in Boons.BOONS if b != self.old])
        self.stage, self.hovered = "offer", None
        import Sound
        Sound.play("menu_select")

    def reroll(self):
        import Boons
        import Sound
        player = self.game.player
        if self.stage != "offer" or player.golden_dice <= 0:
            return
        player.golden_dice -= 1
        self.choices = Boons.random_boons(RETRAIN_CHOICES, pool=[b for b in Boons.BOONS if b != self.old])
        self.hovered = None
        Sound.play("coin_pickup")
        print(f"Rerolled the Retrain's Boons with a Golden Die ({player.golden_dice} left).")

    def take(self, index):
        import Boons
        import Sound
        if not 0 <= index < len(self.choices):
            return
        new = self.choices[index]
        player = self.game.player
        Boons.revoke(player, self.old)
        Boons.grant(player, new)
        self.result = (self.old, new)
        self.closed = True
        Sound.play("skill_unlock")
        self.game.announce(f"{Boons.get(self.old).name} -> {Boons.get(new).name}", Boons.get(new).rarity.color)
        print(f"Retrained: {Boons.get(self.old).name} into {Boons.get(new).name}.")

    def after_close(self):
        """What the Old Master says once the window's closed (Main.close_shop)."""
        import Boons
        if self.result is None:
            return self.master.retrain_cancelled(self.game, self.price)
        old, new = self.result
        said = [f"There. The {Boons.get(old).name} is gone from you, and the "
                f"{Boons.get(new).name} in its place. Practice it."]
        return self.master.after_service(self.game, said)

    # --- Input --------------------------------------------------------------- #
    def handle_event(self, event):
        count = len(self.boons) if self.stage == "pick" else len(self.choices)
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if self.stage == "offer":
                    self.stage, self.hovered = "pick", None
                else:
                    self.closed = True
            elif self.stage == "pick":
                cols = RETRAIN_COLUMNS
                if event.key in (pygame.K_RIGHT, pygame.K_d):
                    self.selected = (self.selected + 1) % count
                elif event.key in (pygame.K_LEFT, pygame.K_a):
                    self.selected = (self.selected - 1) % count
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    self.selected = min(count - 1, self.selected + cols)
                elif event.key in (pygame.K_UP, pygame.K_w):
                    self.selected = max(0, self.selected - cols)
                elif event.key in (pygame.K_e, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    self.pick(self.selected)
            else:
                keys = {pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2,
                        pygame.K_KP1: 0, pygame.K_KP2: 1, pygame.K_KP3: 2}
                if event.key == pygame.K_r:
                    self.reroll()
                elif event.key in keys:
                    self.take(keys[event.key])
            return True
        if event.type == pygame.MOUSEMOTION:
            index = self._at(event.pos)
            if self.stage == "pick" and index is not None:
                self.selected = index
            self.hovered = index
            return True
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.stage == "offer" and self.reroll_rect is not None and self.reroll_rect.collidepoint(event.pos):
                self.reroll()
                return True
            index = self._at(event.pos)
            if index is not None:
                (self.pick if self.stage == "pick" else self.take)(index)
            return True
        return event.type in (pygame.MOUSEBUTTONUP, pygame.MOUSEWHEEL)

    def _at(self, pos):
        for rect, index in self.rects:
            if rect.collidepoint(pos):
                return index
        return None

    # --- Drawing ------------------------------------------------------------- #
    def draw(self, screen, area):
        shade = pygame.Surface(area.size, pygame.SRCALPHA)
        shade.fill((0, 0, 0, 110))
        screen.blit(shade, area)
        panel = pygame.Rect((0, 0), (min(RETRAIN_PANEL[0], area.width - 20), min(RETRAIN_PANEL[1], area.height - 20)))
        panel.center = area.center
        body = pygame.Surface(panel.size, pygame.SRCALPHA)
        pygame.draw.rect(body, RETRAIN_BG, body.get_rect(), border_radius=10)
        screen.blit(body, panel)
        pygame.draw.rect(screen, RETRAIN_BORDER, panel, 2, border_radius=10)
        self.rects = []
        self.reroll_rect = None
        if self.stage == "pick":
            self.draw_pick(screen, panel)
        else:
            self.draw_offer(screen, panel)

    def draw_header(self, screen, panel, title, sub):
        text = _rfont(40).render(title, True, RETRAIN_TITLE)
        screen.blit(text, text.get_rect(midtop=(panel.centerx, panel.top + 16)))
        line = _rfont(24).render(sub, True, RETRAIN_DIM)
        screen.blit(line, line.get_rect(midtop=(panel.centerx, panel.top + 52)))
        pygame.draw.line(screen, (70, 70, 85), (panel.left + 14, panel.top + 80), (panel.right - 14, panel.top + 80))

    def draw_pick(self, screen, panel):
        """The player's Boons in a grid; the selected one's description below."""
        import Boons
        player = self.game.player
        self.draw_header(screen, panel, "Retrain", "Choose a Boon to retrain")
        cols, gap = RETRAIN_COLUMNS, 12
        cell_w = (panel.width - 40 - gap * (cols - 1)) // cols
        cell_h = 58
        top = panel.top + 94
        for i, boon_id in enumerate(self.boons):
            boon = Boons.get(boon_id)
            box = pygame.Rect(panel.left + 20 + (i % cols) * (cell_w + gap), top + (i // cols) * (cell_h + gap),
                              cell_w, cell_h)
            self.rects.append((box, i))
            selected = i == self.selected
            pygame.draw.rect(screen, RETRAIN_HOVER if selected else RETRAIN_CELL, box, border_radius=6)
            pygame.draw.rect(screen, RETRAIN_TITLE if selected else (70, 70, 90), box, 2, border_radius=6)
            screen.blit(boon.icon(40), (box.left + 9, box.centery - 20))
            name = _rfont(28).render(boon.name, True, boon.rarity.color)
            screen.blit(name, (box.left + 58, box.top + 10))
            count = _rfont(22).render(f"x{player.boons.get(boon_id, 0)}", True, RETRAIN_VALUE)
            screen.blit(count, (box.left + 58, box.top + 34))
        rows = (len(self.boons) + cols - 1) // cols
        info_top = top + rows * (cell_h + gap) + 4
        if self.boons and info_top < panel.bottom - 70:
            boon = Boons.get(self.boons[self.selected])
            have = player.boons.get(boon.id, 0)
            text = f"You have {have}: {boon.summary(have)}. Retraining takes one away."
            self.draw_rich(screen, text, _rfont(24), pygame.Rect(panel.left + 24, info_top, panel.width - 48, 50))
        hint = _rfont(22).render("Arrows / mouse: choose    E / Enter / click: retrain    Esc: never mind",
                                 True, RETRAIN_DIM)
        screen.blit(hint, hint.get_rect(midbottom=(panel.centerx, panel.bottom - 12)))

    def draw_offer(self, screen, panel):
        """The new Boons as cards, and the Golden Die's reroll button."""
        import Boons
        player = self.game.player
        old = Boons.get(self.old)
        self.draw_header(screen, panel, "Retrain", f"Replace one {old.name} with:")
        w, h = RETRAIN_CARD
        w = min(w, (panel.width - 40 - RETRAIN_GAP * (len(self.choices) - 1)) // max(1, len(self.choices)))
        total = len(self.choices) * w + (len(self.choices) - 1) * RETRAIN_GAP
        top = panel.top + 104
        small = _rfont(22)
        for i, boon_id in enumerate(self.choices):
            boon = Boons.get(boon_id)
            rect = pygame.Rect(panel.centerx - total // 2 + i * (w + RETRAIN_GAP), top, w, h)
            self.rects.append((rect, i))
            pygame.draw.rect(screen, RETRAIN_HOVER if i == self.hovered else RETRAIN_CELL, rect, border_radius=8)
            pygame.draw.rect(screen, RETRAIN_TITLE if i == self.hovered else (90, 82, 110), rect,
                             2 if i == self.hovered else 1, border_radius=8)
            icon = boon.icon(56)
            screen.blit(icon, icon.get_rect(midtop=(rect.centerx, rect.top + 12)))
            name = _rfont(30).render(boon.name, True, boon.rarity.color)
            screen.blit(name, name.get_rect(midtop=(rect.centerx, rect.top + 74)))
            have = player.boons.get(boon_id, 0)
            self.draw_rich(screen, boon.shop_text(have), small,
                           pygame.Rect(rect.left + 12, rect.top + 102, rect.width - 24, rect.height - 108), center=True)
            key = small.render(str(i + 1), True, RETRAIN_DIM)
            screen.blit(key, (rect.left + 10, rect.top + 8))
        dice = player.golden_dice
        label = small.render(f"R: Reroll with a Golden Die ({dice} left)" if dice else "No Golden Dice to reroll with",
                             True, RETRAIN_TITLE if dice else RETRAIN_DIM)
        button = label.get_rect().inflate(28, 16)
        button.midtop = (panel.centerx, top + h + 22)
        pygame.draw.rect(screen, RETRAIN_CELL, button, border_radius=8)
        pygame.draw.rect(screen, DIE_GOLD if dice else (70, 70, 90), button, 2, border_radius=8)
        screen.blit(label, label.get_rect(center=button.center))
        if dice:
            self.reroll_rect = button
        hint = small.render("1-3 / click: take it    R: reroll    Esc: back", True, RETRAIN_DIM)
        screen.blit(hint, hint.get_rect(midbottom=(panel.centerx, panel.bottom - 12)))

    @staticmethod
    def draw_rich(screen, text, font, box, center=False):
        import RichText
        y = box.top
        for line in wrap_rich(text, font, box.width):
            if y + font.get_linesize() > box.bottom + 2:
                break
            width = sum(font.size(part)[0] for part, _ in line)
            x = box.centerx - width // 2 if center else box.left
            for part, style in line:
                piece = font.render(part, True, RichText.color(style, RETRAIN_TEXT, RETRAIN_VALUE))
                screen.blit(piece, (x, y))
                x += piece.get_width()
            y += font.get_linesize()


# --------------------------------------------------------------------------- #
# The Collapsed Traveler (Hell; Sail, before his curse)
# --------------------------------------------------------------------------- #
TRAVELER_ROOM_NAME = "Collapsed Traveler"


def generate_traveler_room(doors, palette=None):
    """Hell's Collapsed Traveler: an empty room but for Sail lying unconscious
    in the middle (traveler_spot: his feet; CollapsedTraveler, put there by
    Main.py). No enemies."""
    room = Room.Room(TRAVELER_ROOM_NAME, Room.spike_hall_layout(), doors, palette)
    room.traveler_spot = (room.rect.centerx, room.rect.centery + Room.TILE_SIZE // 2)
    room.npc_spot = room.traveler_spot
    room.traveler_state = "collapsed"       # "collapsed", "standing" (helped up), then "joined"
    return room


class CollapsedTraveler(pygame.sprite.Sprite):
    """Sail, before his curse took him (Allies.sail_frames: player_cursed_sheet.png).
    He lies collapsed in the middle of the room (row 4, frame 4) and weakly
    asks whoever passes for a Healing Potion. Given one (from the player's
    own), he gets up (row 1, frame 1), thanks them, tells them why he's come
    down to Hell (to rid himself of the curse that binds him; wounds felled
    him on the way), introduces himself (until then he's only the "Collapsed
    Traveler") and asks to come along. Accepted, he joins the player as an
    ally for the rest of the floor (Main.recruit_sail; Allies.SailAlly).
    Turned down, he waits, standing, and asks again if they talk to him."""

    HITBOX_SIZE = (60, 18)          # (Lying down: wide and flat)
    STANDING_HITBOX = (30, 26)
    FOOT_SHADOW = 0
    INTERACT_RANGE = 110
    INTERACT_PROMPT = "Talk"
    STRANGER = "Collapsed Traveler"
    NAME = "Sail"
    PLEA = ["...You there... please...",
            "...A healing potion... if you have one... I'm begging you..."]
    PLEA_AGAIN = ["...please... a potion..."]
    GIVE = "Give him a Healing Potion"
    NO_POTION = ["...You have none...? Then... I'll just... rest here a while..."]
    LEAVE_HIM = ["...I understand... go on..."]
    THANKS = ["...!",
              "Thank you. Thank you, truly - I thought I was finished down here. "
              "I owe you my life.",
              "I came down to Hell to rid myself of a curse. It binds me... it's been "
              "eating away at me for longer than I care to say.",
              "But the things down here don't care why you've come. I took a few wounds "
              "too many, and... well. You found me.",
              "Listen - you're headed the same way I am, aren't you? Down. Together, the "
              "two of us would stand a far better chance than either alone.",
              "I'm Sail. Will you let me come with you?"]
    ASK_AGAIN = ["Have you thought it over? I'd fight better with someone at my back. "
                 "Will you let me come along?"]
    JOIN_CHOICES = ["Let him join you", "Not now"]
    JOINED = ["Then it's settled. Lead the way - I'll keep up."]
    DECLINED = ["I see. If you change your mind, I'll be here a while yet, catching my breath."]

    def __init__(self, feet, room, group):
        super().__init__(group)
        self.room = room
        self.feet = (round(feet[0]), round(feet[1]))
        self.game = None
        self.hitbox = pygame.Rect((0, 0), self.HITBOX_SIZE)
        self.set_standing(room.traveler_state != "collapsed")

    @property
    def standing(self):
        return self.room.traveler_state != "collapsed"

    def set_standing(self, standing):
        if standing and self.room.traveler_state == "collapsed":
            self.room.traveler_state = "standing"
        self.hitbox = pygame.Rect((0, 0), self.STANDING_HITBOX if standing else self.HITBOX_SIZE)
        self.hitbox.midbottom = self.feet
        self.animate()

    def portrait(self):
        import Allies
        return Allies.sail_frames()["down"][0].subsurface(
            (Allies.CELL * Allies.SCALE, 0, Allies.CELL * Allies.SCALE, Allies.CELL * Allies.SCALE))

    def update(self, dt, *_):
        self.animate()

    def animate(self):
        import Allies
        frames = Allies.sail_frames()
        image = frames["down"][0] if self.standing else frames["collapsed"]
        self.image = image
        self.rect = image.get_rect(midbottom=(self.feet[0], self.feet[1] + 4))

    # --- Talking (see Interact.py) ---------------------------------------- #
    def interact_point(self):
        return self.hitbox.center

    def prompt_anchor(self):
        top = self.feet[1] - (76 if self.standing else 34)
        return self.feet[0], top

    def can_interact(self):
        return self.room.traveler_state != "joined"

    def interact(self, game):
        self.game = game
        if self.standing:
            return self.ask_to_join(game, self.ASK_AGAIN)
        potions = game.player.consumables.get("healing_potion", 0)
        pages = self.PLEA_AGAIN if getattr(self, "pleaded", False) else self.PLEA
        self.pleaded = True
        choices = [f"{self.GIVE} (you have {potions})", "Leave"]

        def answered(choice):
            if choice != 0:
                return Dialogue.Dialogue(self.STRANGER, self.LEAVE_HIM, portrait=self.portrait())
            if game.player.consumables.get("healing_potion", 0) <= 0:
                return Dialogue.Dialogue(self.STRANGER, self.NO_POTION, portrait=self.portrait())
            game.player.consumables["healing_potion"] -= 1
            game.player.sail_helped = True          # (Once a run: he isn't found collapsed again)
            self.set_standing(True)
            import Sound
            Sound.play("small_heal")
            print("Gave the Collapsed Traveler a Healing Potion: it's Sail.")
            # His thanks and his story still as the stranger; he gives his name on the last page
            return Dialogue.Dialogue(self.STRANGER, self.THANKS[:-1], portrait=self.portrait(),
                                     on_close=lambda _: self.ask_to_join(game, self.THANKS[-1:]))
        return Dialogue.Dialogue(self.STRANGER, list(pages), choices=choices,
                                 on_close=answered, portrait=self.portrait())

    def ask_to_join(self, game, pages):
        """`pages` (his thanks and his story, or asking again), then: join, or not."""
        def answered(choice):
            if choice == 0:
                game.recruit_sail(self)
                return Dialogue.Dialogue(self.NAME, self.JOINED, portrait=self.portrait())
            return Dialogue.Dialogue(self.NAME, self.DECLINED, portrait=self.portrait())
        return Dialogue.Dialogue(self.NAME, list(pages), choices=self.JOIN_CHOICES,
                                 on_close=answered, portrait=self.portrait())


# --------------------------------------------------------------------------- #
# The Infernal Forge (Hell)
# --------------------------------------------------------------------------- #
FORGE_ROOM_NAME = "Infernal Forge"
FORGE_PIT_CENTER = (12, 8)      # (col, row) the lava pit is centered on...
FORGE_PIT_RADII = (7.6, 4.7)    # ...and its half-width and half-height (tiles)
FORGE_BRIDGE_COLS = (11, 13)    # The bridge's columns (inclusive)...
FORGE_BRIDGE_END = 8            # ...from the pit's near (south) rim up to this row
FORGE_SPIT_TILES = 2            # The lava swallows and spits this many tiles out past the bridge's end
FORGE_OFFERINGS = 1             # Weapons one forge takes (then it's cooled: done)
FORGE_WEAPON_CHANCE = 0.5       # A weapon back (when its class has another); else gold
FORGE_SINK_TIME = 0.5           # Seconds the thrown weapon takes to arc into the lava...
FORGE_CHURN_TIME = 1.4          # ...then the lava churns this long before it spits
# A weapon's class, for what the lava gives back: every melee weapon (one with
# a slash or a thrust: swords, the spear, the rapier...) is one class, "melee";
# any other, its Weapon.kind ("gun", "staff", "laser", "bow"): see forge_class
# What a weapon the merchant never sells is worth to the lava (by rarity;
# raised in deeper dungeons like a price)
FORGE_FALLBACK_PRICES = {"common": 250, "rare": 450, "legendary": 650, "unique": 800}
# Its machinery round the pit: (style, feet in tiles: col, row)
FORGE_MACHINES = [("bellows", (2.6, 6.2)), ("anvil", (2.6, 13.6)), ("crucible", (6.4, 3.6)),
                  ("gears", (18.4, 3.6)), ("trough", (22.4, 6.4)), ("grindstone", (22.4, 13.6))]
LAVA_DARK = (120, 20, 8)
LAVA = (226, 72, 18)
LAVA_HOT = (255, 168, 52)
LAVA_WHITE = (255, 236, 170)
CRUST = (58, 22, 16)
BASALT = (38, 30, 32)
BASALT_LIGHT = (74, 60, 60)
IRON = (70, 70, 80)
IRON_DARK = (34, 34, 42)
IRON_LIGHT = (128, 128, 142)
RIVET = (160, 150, 140)


def forge_class(weapon):
    """`weapon`'s class, for the lava's weapon back: "melee" for any melee
    weapon, else its Weapon.kind."""
    return "melee" if getattr(weapon, "melee", None) is not None else weapon.kind


def forge_layout():
    """The Infernal Forge: an open room with a great oval lava pit in it
    (VOID tiles: solid, painted as lava: paint_forge), a ring of floor round
    it (for the doors, and the forge's machinery), and an iron bridge out
    over it from its south rim to its middle."""
    grid = [[Room.FLOOR] * Room.GRID_COLS for _ in range(Room.GRID_ROWS)]
    for r in range(Room.GRID_ROWS):
        grid[r][0] = grid[r][Room.GRID_COLS - 1] = Room.WALL
    for c in range(Room.GRID_COLS):
        grid[0][c] = grid[Room.GRID_ROWS - 1][c] = Room.WALL
    cx, cy = FORGE_PIT_CENTER
    rx, ry = FORGE_PIT_RADII
    for r in range(1, Room.GRID_ROWS - 1):
        for c in range(1, Room.GRID_COLS - 1):
            if ((c - cx) / rx) ** 2 + ((r - cy) / ry) ** 2 <= 1.0:
                grid[r][c] = Room.VOID
    first, last = FORGE_BRIDGE_COLS
    for r in range(FORGE_BRIDGE_END, Room.GRID_ROWS - 1):
        for c in range(first, last + 1):
            if grid[r][c] == Room.VOID:
                grid[r][c] = Room.FLOOR
    grid[Room.GRID_ROWS - 4][cx] = Room.PLAYER_SPAWN
    return ["".join(row) for row in grid]


def generate_forge_room(doors, palette=None, rng=random):
    """Hell's Infernal Forge (forge_layout). Its lava (ForgeLava: where the
    player offers it a weapon, at the bridge's end) and machinery
    (ForgeMachine) are put there by Main.py. No enemies."""
    room = Room.Room(FORGE_ROOM_NAME, forge_layout(), doors, palette)
    T = Room.TILE_SIZE
    room.forge_pit = [(c, r) for r in range(room.rows) for c in range(room.cols) if room.tile(c, r) == Room.VOID]
    first, last = FORGE_BRIDGE_COLS
    room.forge_bridge = [(c, r) for c in range(first, last + 1) for r in range(FORGE_BRIDGE_END, room.rows - 1)
                         if ((c - FORGE_PIT_CENTER[0]) / FORGE_PIT_RADII[0]) ** 2
                         + ((r - FORGE_PIT_CENTER[1]) / FORGE_PIT_RADII[1]) ** 2 <= 1.0]
    mid = (first + last + 1) / 2 * T
    room.forge_spot = (mid, FORGE_BRIDGE_END * T + T // 2)          # The bridge's end (where to stand)
    room.forge_spit = (mid, FORGE_BRIDGE_END * T - FORGE_SPIT_TILES * T + T // 2)  # Where the lava spits from
    room.forge_offerings = 0
    room.floor_decor.append(paint_forge(room, rng))
    return room


def paint_forge(room, rng):
    """A floor_decor painter for the Infernal Forge: the lava in the pit
    (hotter toward its middle, with crusted plates drifting on it), a lip of
    dark basalt round its rim, the floor scorched and glowing near it, and
    the iron bridge out over it (girders, a riveted plate deck, rails, and a
    grated landing at its end)."""
    T = Room.TILE_SIZE
    pit = set(room.forge_pit)
    bridge = set(room.forge_bridge)
    cx, cy = (FORGE_PIT_CENTER[0] + 0.5) * T, (FORGE_PIT_CENTER[1] + 0.5) * T
    rx, ry = FORGE_PIT_RADII[0] * T, FORGE_PIT_RADII[1] * T
    plates = [((rng.uniform(cx - rx * 0.8, cx + rx * 0.8), rng.uniform(cy - ry * 0.8, cy + ry * 0.8)),
               rng.uniform(8, 20), rng.uniform(0, 360)) for _ in range(26)]
    seed = rng.randrange(1 << 30)

    def heat(x, y):
        """0 at the rim, 1 in the very middle."""
        d = math.hypot((x - cx) / rx, (y - cy) / ry)
        return max(0.0, min(1.0, 1 - d))

    def paint(surface):
        sprinkle = random.Random(seed)
        lava_tiles = pit | bridge
        # The lava: shaded tile by tile, hotter toward the middle
        for c, r in lava_tiles:
            rect = Room.tile_rect(c, r)
            for i in range(4):
                for j in range(4):
                    x, y = rect.x + i * 10 + 5, rect.y + j * 10 + 5
                    t = heat(x, y) + sprinkle.uniform(-0.08, 0.08)
                    t = max(0.0, min(1.0, t))
                    color = [round(a + (b - a) * min(1, t * 1.6)) for a, b in zip(LAVA_DARK, LAVA)]
                    if t > 0.55:
                        color = [round(a + (b - a) * (t - 0.55) / 0.45) for a, b in zip(LAVA, LAVA_HOT)]
                    surface.fill(color, (rect.x + i * 10, rect.y + j * 10, 10, 10))
        # Crusted plates drifting on it
        clip = surface.get_clip()
        for (x, y), size, turn in plates:
            col, row = int(x // T), int(y // T)
            if (col, row) not in pit:
                continue
            points = [(x + math.cos(math.radians(turn + a)) * size * sprinkle.uniform(0.6, 1.0),
                       y + math.sin(math.radians(turn + a)) * size * 0.7 * sprinkle.uniform(0.6, 1.0))
                      for a in range(0, 360, 60)]
            pygame.draw.polygon(surface, CRUST, points)
            pygame.draw.polygon(surface, LAVA_HOT, points, 1)
        surface.set_clip(clip)
        # Scorch and glow on the floor round the rim, then the basalt lip
        glow = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        rim = [(c, r) for c, r in pit
               for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1))
               if (c + dc, r + dr) not in pit and (c + dc, r + dr) not in bridge
               and not room.is_wall(c + dc, r + dr)]
        for c, r in rim:
            pygame.draw.circle(glow, (255, 90, 30, 34), Room.tile_rect(c, r).center, 46)
        surface.blit(glow, (0, 0))
        for c, r in pit:
            rect = Room.tile_rect(c, r)
            for dc, dr, edge in ((0, -1, "top"), (0, 1, "bottom"), (-1, 0, "left"), (1, 0, "right")):
                if (c + dc, r + dr) in pit or (c + dc, r + dr) in bridge:
                    continue
                lip = {"top": (rect.x - 2, rect.y - 4, rect.width + 4, 8),
                       "bottom": (rect.x - 2, rect.bottom - 4, rect.width + 4, 8),
                       "left": (rect.x - 4, rect.y - 2, 8, rect.height + 4),
                       "right": (rect.right - 4, rect.y - 2, 8, rect.height + 4)}[edge]
                pygame.draw.rect(surface, BASALT, lip, border_radius=3)
                inner = pygame.Rect(lip).inflate(-3, -3)
                pygame.draw.rect(surface, BASALT_LIGHT, inner, 1, border_radius=2)
        # The bridge: girders under it, a riveted deck, rails, and a grated landing at its end
        cols = sorted({c for c, _ in bridge})
        rows = sorted({r for _, r in bridge})
        if not cols:
            return
        deck = pygame.Rect(cols[0] * T + 6, rows[0] * T, (cols[-1] - cols[0] + 1) * T - 12, (rows[-1] - rows[0] + 1) * T + 6)
        shade = pygame.Surface(deck.size, pygame.SRCALPHA)
        shade.fill((0, 0, 0, 90))
        surface.blit(shade, deck.move(4, 6))
        pygame.draw.rect(surface, IRON_DARK, deck)
        for y in range(deck.top + 2, deck.bottom, 14):              # Plates
            plate = pygame.Rect(deck.left + 4, y, deck.width - 8, 12)
            pygame.draw.rect(surface, IRON, plate)
            pygame.draw.line(surface, IRON_LIGHT, plate.topleft, plate.topright, 1)
            for x in (plate.left + 4, plate.centerx, plate.right - 5):
                surface.fill(RIVET, (x, y + 5, 2, 2))
        landing = pygame.Rect(deck.left, deck.top, deck.width, T)
        pygame.draw.rect(surface, IRON_DARK, landing)
        for x in range(landing.left + 6, landing.right - 4, 8):     # The grate
            pygame.draw.line(surface, IRON_LIGHT, (x, landing.top + 6), (x, landing.bottom - 6), 2)
        pygame.draw.rect(surface, IRON_LIGHT, landing, 2)
        for x in (deck.left - 3, deck.right - 3):                   # Rails
            pygame.draw.rect(surface, IRON_DARK, (x, deck.top + T, 6, deck.height - T))
            pygame.draw.line(surface, IRON_LIGHT, (x + 2, deck.top + T), (x + 2, deck.bottom - 2), 1)
            for y in range(deck.top + T, deck.bottom - 4, 24):
                pygame.draw.rect(surface, IRON_LIGHT, (x - 1, y, 8, 5))
    return paint


class ForgeLava(pygame.sprite.Sprite):
    """The Infernal Forge's lava, alive (over the lava painted into the room:
    paint_forge): glints shifting on it and bubbles welling up and bursting.
    At the end of the bridge (interact_point) the player can throw one of
    their weapons in (they need both slots full: they keep the other); it
    arcs into the lava, which churns, then spits back either a weapon of the
    same class (FORGE_WEAPON_CHANCE, if the class has another; by rarity) or
    gold worth what the merchant would charge for the one thrown, on this
    floor (see Main.forge_sacrifice and Main.forge_reward). A forge takes
    FORGE_OFFERINGS weapons; then it's cooled."""

    solid = False
    INTERACT_RANGE = 70
    INTERACT_PROMPT = "Offer a weapon"
    NAME = "Infernal Forge"
    ASK = ["The lava below seethes and spits, hungry. Whatever it swallows, it gives back... changed."]
    ONE_WEAPON = ["The lava hungers for steel - but you've only the one weapon. Offer it, and you'd be left "
                  "with nothing to fight with."]
    COOLED = ["The lava's surface has dulled and crusted over. Whatever lived in it is sated."]
    BUBBLES = 3.0                   # Bubbles a second, on average (many more while it churns)

    def __init__(self, room):
        super().__init__()
        self.room = room
        T = Room.TILE_SIZE
        self.pit = list(room.forge_pit)
        rects = [Room.tile_rect(c, r) for c, r in self.pit]
        self.box = rects[0].unionall(rects[1:])
        self.rect = self.box.copy()
        self.hitbox = pygame.Rect(0, 0, 4, 4)
        self.hitbox.center = (round(room.forge_spit[0]), round(room.forge_spit[1]))
        self.spot = pygame.math.Vector2(room.forge_spot)
        self.spit = pygame.math.Vector2(room.forge_spit)
        # Lava away from the rim and the bridge, for bubbles and glints
        bridge = set(room.forge_bridge)
        pit = set(self.pit)
        self.inner = [(c, r) for c, r in self.pit
                      if all((c + dc, r + dr) in pit and (c + dc, r + dr) not in bridge
                             for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)))] or self.pit
        self.bubbles = []           # [x, y, age, size]
        self.glints = [[random.choice(self.inner), random.uniform(0, 6)] for _ in range(16)]
        self.time = 0.0
        self.game = None
        self.phase = "idle"         # "idle", "sink" (a weapon arcing in), "churn", then "idle"
        self.phase_time = 0.0
        self.thrown = None          # (The weapon thrown, and where it was thrown from)
        self.thrown_from = None
        self.image = pygame.Surface(self.box.size, pygame.SRCALPHA)

    # --- Interacting (see Interact.py) --------------------------------------- #
    def interact_point(self):
        return self.spot

    def prompt_anchor(self):
        return round(self.spot.x), round(self.spot.y - 34)

    def can_interact(self):
        """Only while it's idle and still hungry: once it's cooled (spat back
        what it was given) it's done, and its prompt mustn't stand in the way
        of picking up the weapon it spat onto the bridge."""
        return self.phase == "idle" and not self.cooled

    @property
    def cooled(self):
        return self.room.forge_offerings >= FORGE_OFFERINGS

    def interact(self, game):
        self.game = game
        player = game.player
        if self.cooled:
            return Dialogue.Dialogue(self.NAME, self.COOLED)
        held = [(i, w) for i, w in enumerate(player.weapons) if w is not None]
        if len(held) < 2:
            return Dialogue.Dialogue(self.NAME, self.ONE_WEAPON)
        choices = [f"Throw in the {w.name}" for _, w in held] + ["Step back"]

        def answered(choice):
            if choice is None or choice >= len(held):
                return None
            game.forge_sacrifice(held[choice][0], self)
            return None
        return Dialogue.Dialogue(self.NAME, list(self.ASK), choices=choices, on_close=answered)

    def take(self, weapon, thrown_from):
        """A weapon's thrown in: it arcs into the lava, which churns, then spits."""
        self.room.forge_offerings += 1
        self.thrown, self.thrown_from = weapon, pygame.math.Vector2(thrown_from)
        self.phase, self.phase_time = "sink", 0.0
        import Sound
        Sound.play("orb_throw")

    # --- Each frame ------------------------------------------------------------ #
    def update(self, dt, *_):
        import Sound
        self.time += dt
        self.phase_time += dt
        if self.phase == "sink" and self.phase_time >= FORGE_SINK_TIME:
            self.phase, self.phase_time = "churn", 0.0
            self.splash(self.spit, 10)
            Sound.play("impact")
            Sound.play("roar")
        elif self.phase == "churn":
            if random.random() < dt * 14:
                self.splash(self.spit + (random.uniform(-40, 40), random.uniform(-26, 26)), 1)
            if self.phase_time >= FORGE_CHURN_TIME:
                self.phase, self.phase_time = "idle", 0.0
                self.splash(self.spit, 12)
                Sound.play("orb_burst")
                if self.game is not None:
                    self.game.forge_reward(self.thrown, self)
                self.thrown = None
        rate = self.BUBBLES * (0.3 if self.cooled and self.phase == "idle" else 1.0)
        if random.random() < dt * rate:
            c, r = random.choice(self.inner)
            rect = Room.tile_rect(c, r)
            self.bubbles.append([rect.x + random.uniform(6, 34), rect.y + random.uniform(6, 34), 0.0,
                                 random.uniform(4, 9)])
        for bubble in self.bubbles:
            bubble[2] += dt
        self.bubbles = [b for b in self.bubbles if b[2] < 1.1]
        for glint in self.glints:
            glint[1] -= dt
            if glint[1] <= 0:
                glint[0], glint[1] = random.choice(self.inner), random.uniform(2, 6)
        self.redraw()

    def splash(self, at, count):
        for _ in range(count):
            self.bubbles.append([at[0] + random.uniform(-18, 18), at[1] + random.uniform(-14, 14),
                                 random.uniform(0.2, 0.6), random.uniform(6, 13)])

    def redraw(self):
        image = self.image
        image.fill((0, 0, 0, 0))
        ox, oy = self.box.topleft
        # Glints: slow bright streaks shifting over the lava
        for (c, r), left in self.glints:
            rect = Room.tile_rect(c, r).move(-ox, -oy)
            alpha = round(90 * math.sin(min(math.pi, left / 6 * math.pi)) + 20)
            y = rect.y + 12 + 10 * math.sin(self.time + c)
            pygame.draw.line(image, (*LAVA_WHITE, max(0, min(255, alpha))), (rect.x + 6, y), (rect.right - 8, y + 3), 2)
        # Bubbles: swelling, then bursting into a ring
        for x, y, age, size in self.bubbles:
            p = (round(x - ox), round(y - oy))
            if age < 0.7:
                r = max(1, round(size * (0.4 + age / 0.7 * 0.6)))
                pygame.draw.circle(image, (*LAVA_HOT, 230), p, r)
                pygame.draw.circle(image, (*LAVA_WHITE, 200), (p[0] - r // 3, p[1] - r // 3), max(1, r // 3))
                pygame.draw.circle(image, (*LAVA_DARK, 200), p, r, 1)
            else:
                share = (age - 0.7) / 0.4
                pygame.draw.circle(image, (*LAVA_HOT, round(200 * (1 - share))), p, round(size * (1 + share)), 2)
        # The lava swelling where it'll spit, while it churns
        if self.phase == "churn":
            share = self.phase_time / FORGE_CHURN_TIME
            p = (round(self.spit.x - ox), round(self.spit.y - oy))
            pygame.draw.circle(image, (*LAVA_HOT, round(120 + 100 * share)), p, round(14 + 16 * share))
            pygame.draw.circle(image, (*LAVA_WHITE, round(100 + 120 * share)), p, round(6 + 8 * share))
        # The thrown weapon, arcing in (its icon, turning)
        if self.phase == "sink" and self.thrown is not None:
            share = min(1.0, self.phase_time / FORGE_SINK_TIME)
            at = self.thrown_from.lerp(self.spit, share) - (0, math.sin(share * math.pi) * 60)
            icon = pygame.transform.rotate(self.thrown.icon(36) if hasattr(self.thrown, "icon") else
                                           pygame.Surface((1, 1)), -share * 540)
            image.blit(icon, icon.get_rect(center=(round(at.x - ox), round(at.y - oy))))


class ForgeMachine(pygame.sprite.Sprite):
    """A piece of the Infernal Forge's machinery round its pit, solid (drawn
    with the characters, so it stands in front of or behind them):
        bellows    -- a great leather bellows, pumping, its nozzle glowing
        anvil      -- an anvil on a stump, a hammer and tongs leaning on it
        crucible   -- a crucible of molten metal hung from a chain hoist
        gears      -- a frame of turning gears under a smokestack
        trough     -- a quenching trough, steaming, blades cooling in it
        grindstone -- a grinding wheel on a frame, turning, sparks off it"""

    FOOT_SHADOW = 0
    SCALE = 1.5
    SIZE = (64, 64)                 # Drawn this big (before SCALE)...
    HITBOX = (50, 18)               # ...with this solid foot (before SCALE)

    def __init__(self, style, feet, group):
        super().__init__(group)
        self.style = style
        self.feet = (round(feet[0]), round(feet[1]))
        self.hitbox = pygame.Rect((0, 0), (round(self.HITBOX[0] * self.SCALE), round(self.HITBOX[1] * self.SCALE)))
        self.hitbox.midbottom = self.feet
        self.time = random.uniform(0, 10)
        self.drawn_at = None
        self.redraw()

    def can_interact(self):
        return False

    def update(self, dt, *_):
        self.time += dt
        if self.style in ("bellows", "gears", "trough", "grindstone", "crucible"):
            step = int(self.time * 12)
            if step != self.drawn_at:
                self.redraw()

    def redraw(self):
        self.drawn_at = int(self.time * 12)
        image = pygame.Surface(self.SIZE, pygame.SRCALPHA)
        getattr(self, "draw_" + self.style)(image)
        self.image = pygame.transform.scale_by(image, self.SCALE)
        self.rect = self.image.get_rect(midbottom=(self.feet[0], self.feet[1] + 2))

    def draw_bellows(self, s):
        squeeze = 0.5 + 0.5 * math.sin(self.time * 3)
        top = 22 + round(10 * squeeze)
        pygame.draw.rect(s, IRON_DARK, (8, 52, 48, 10), border_radius=2)          # Base
        body = [(12, 50), (44, 50), (54, 44), (44, top), (12, top - 4)]
        pygame.draw.polygon(s, (96, 58, 34), body)                               # Leather
        for i in range(1, 4):
            y = 50 - (50 - top) * i / 4
            pygame.draw.line(s, (70, 40, 24), (12, y), (46, y), 1)               # Folds
        pygame.draw.polygon(s, (60, 34, 20), body, 2)
        pygame.draw.rect(s, (120, 80, 46), (8, top - 8, 40, 5), border_radius=2)  # Top board
        pygame.draw.line(s, (120, 80, 46), (8, top - 6), (2, top - 16), 3)        # Handle
        pygame.draw.polygon(s, IRON, [(52, 44), (62, 40), (62, 46)])             # Nozzle
        pygame.draw.circle(s, (*LAVA_HOT, 160 + round(80 * (1 - squeeze))), (62, 43), 3)

    def draw_anvil(self, s):
        pygame.draw.rect(s, (86, 58, 36), (20, 44, 24, 18), border_radius=3)     # Stump
        pygame.draw.ellipse(s, (120, 86, 56), (20, 40, 24, 8))
        pygame.draw.polygon(s, IRON_DARK, [(10, 30), (50, 30), (56, 26), (60, 30), (50, 34), (44, 34),
                                           (40, 42), (24, 42), (20, 34), (14, 34)])
        pygame.draw.polygon(s, IRON_LIGHT, [(10, 30), (50, 30), (56, 26), (60, 30)], 0)
        pygame.draw.line(s, (200, 200, 210), (12, 30), (56, 28), 1)
        pygame.draw.line(s, (96, 66, 40), (6, 60), (14, 34), 3)                   # Hammer handle
        pygame.draw.rect(s, IRON, (8, 28, 12, 7), border_radius=1)               # Its head
        pygame.draw.line(s, IRON, (50, 60), (58, 38), 2)                         # Tongs
        pygame.draw.line(s, IRON, (54, 60), (60, 40), 2)
        pygame.draw.rect(s, LAVA_HOT, (30, 27, 12, 3))                           # A glowing blank on it

    def draw_crucible(self, s):
        sway = math.sin(self.time * 1.5) * 1.5
        pygame.draw.rect(s, IRON_DARK, (6, 4, 4, 58))                           # Hoist frame
        pygame.draw.rect(s, IRON_DARK, (54, 4, 4, 58))
        pygame.draw.rect(s, IRON, (4, 2, 56, 5))
        for y in range(8, 28, 4):                                               # Chain
            pygame.draw.ellipse(s, IRON_LIGHT, (30 + sway, y, 4, 5), 1)
        pot = pygame.Rect(18 + sway, 28, 28, 22)
        pygame.draw.polygon(s, IRON_DARK, [pot.topleft, pot.topright, (pot.right - 4, pot.bottom),
                                           (pot.left + 4, pot.bottom)])
        pygame.draw.ellipse(s, (*LAVA_HOT, 255), (pot.left + 2, pot.top - 3, pot.width - 4, 7))
        glow = 0.5 + 0.5 * math.sin(self.time * 5)
        pygame.draw.ellipse(s, (*LAVA_WHITE, round(120 + 100 * glow)), (pot.left + 8, pot.top - 2, 10, 4))
        pygame.draw.rect(s, IRON_DARK, (0, 58, 64, 6))

    def draw_gears(self, s):
        pygame.draw.rect(s, BASALT, (40, 0, 14, 30))                            # Smokestack
        pygame.draw.rect(s, BASALT_LIGHT, (38, 0, 18, 4))
        pygame.draw.circle(s, (*LAVA_HOT, 120), (47, 2), 4)                     # (Its mouth glowing)
        pygame.draw.rect(s, IRON_DARK, (4, 26, 56, 34), border_radius=3)        # Housing
        pygame.draw.rect(s, IRON, (4, 26, 56, 34), 2, border_radius=3)

        def gear(center, radius, teeth, turn, color):
            points = []
            for i in range(teeth * 2):
                a = math.radians(turn + i * 180 / teeth)
                r = radius if i % 2 == 0 else radius - 3
                points.append((center[0] + math.cos(a) * r, center[1] + math.sin(a) * r))
            pygame.draw.polygon(s, color, points)
            pygame.draw.circle(s, IRON_DARK, center, max(2, radius // 3))
        gear((22, 42), 12, 8, self.time * 60, (176, 136, 70))
        gear((42, 48), 8, 6, -self.time * 90, (150, 112, 60))
        pygame.draw.circle(s, (*LAVA_HOT, 200), (52, 32), 3)                    # A furnace light

    def draw_trough(self, s):
        pygame.draw.rect(s, IRON_DARK, (4, 34, 56, 26), border_radius=3)
        pygame.draw.rect(s, (44, 70, 90), (8, 36, 48, 10))                      # Water
        pygame.draw.rect(s, IRON, (4, 34, 56, 26), 2, border_radius=3)
        for x in (18, 34):                                                      # Blades cooling in it
            pygame.draw.line(s, IRON_LIGHT, (x, 20), (x + 6, 42), 3)
            pygame.draw.line(s, (96, 66, 40), (x - 1, 16), (x, 22), 3)
        for i in range(3):                                                      # Steam
            t = (self.time * 0.8 + i / 3) % 1.0
            pygame.draw.circle(s, (220, 220, 230, round(120 * (1 - t))),
                               (14 + i * 16 + round(4 * math.sin(self.time * 2 + i)), round(34 - 30 * t)),
                               round(3 + 5 * t))

    def draw_grindstone(self, s):
        pygame.draw.rect(s, (96, 66, 40), (10, 40, 44, 6))                      # Frame
        pygame.draw.line(s, (96, 66, 40), (14, 46), (10, 62), 4)
        pygame.draw.line(s, (96, 66, 40), (50, 46), (54, 62), 4)
        wheel = (32, 28)
        pygame.draw.circle(s, (130, 120, 110), wheel, 16)
        pygame.draw.circle(s, (100, 92, 86), wheel, 16, 2)
        a = math.radians(self.time * 240)
        pygame.draw.line(s, (90, 82, 78), (wheel[0] - math.cos(a) * 14, wheel[1] - math.sin(a) * 14),
                         (wheel[0] + math.cos(a) * 14, wheel[1] + math.sin(a) * 14), 2)
        pygame.draw.circle(s, IRON_DARK, wheel, 3)
        for i in range(4):                                                      # Sparks
            t = (self.time * 3 + i / 4) % 1.0
            pygame.draw.circle(s, (255, 210, 120, round(255 * (1 - t))),
                               (round(46 + 14 * t + i), round(30 - 10 * t + 16 * t * t)), 1)


# --------------------------------------------------------------------------- #
# The Dark Tablet (any biome)
# --------------------------------------------------------------------------- #
TABLET_ROOM_NAME = "Dark Tablet"
TABLET_COST = 5                 # Max health the deal takes, for good
TABLET_SIZE = (56, 64)          # Pixels: the lectern as drawn, before TABLET_SCALE...
TABLET_HITBOX = (40, 20)        # ...and its solid foot
TABLET_SCALE = 1.5
TABLET_SHADOW = 70
TABLET_RANGE = 90               # Pixels from its foot it can be read from
TABLET_STONE = (46, 40, 48)
TABLET_STONE_LIGHT = (84, 74, 86)
TABLET_STONE_DARK = (22, 18, 24)
TABLET_SLAB = (30, 26, 34)
TABLET_RUNE = (220, 40, 52)     # Its carving's glow (dim once the deal's done)
TABLET_RUNE_DIM = (90, 30, 36)


def generate_tablet_room(doors, palette=None, rng=random):
    """The Dark Tablet's room: empty floor but for a lectern in the middle
    (tablet_spot: its foot; DarkTablet, put there by Main.py), blood soaked
    into the floor round it. No enemies."""
    room = Room.Room(TABLET_ROOM_NAME, Room.spike_hall_layout(), doors, palette)
    room.tablet_spot = (room.rect.centerx, room.rect.centery + Room.TILE_SIZE // 2)
    room.tablet_used = False
    room.floor_decor.append(paint_tablet_blood(room, rng))
    return room


def paint_tablet_blood(room, rng):
    """A floor_decor painter: a pool of blood under the lectern, where its
    drips gather, and older stains soaked into the floor round it."""
    x, y = room.tablet_spot
    pool = [((x + rng.uniform(-22, 22), y + rng.uniform(-4, 10)), rng.uniform(6, 12)) for _ in range(5)]
    stains = []
    while len(stains) < rng.randint(6, 10):
        sx, sy = x + rng.uniform(-150, 150), y + rng.uniform(-110, 110)
        if math.hypot(sx - x, sy - y) > 50:
            stains.append(((sx, sy), rng.uniform(3, 8)))
    seed = rng.randrange(1 << 30)

    def paint(surface):
        drops = random.Random(seed)
        soaked = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        for spot, size in stains:
            _splat(soaked, spot, size, drops, (BLOOD_DRY, None))
        surface.blit(soaked, (0, 0))
        for spot, size in pool:
            _splat(surface, spot, size, drops, (BLOOD, BLOOD_DARK))
    return paint


class DarkTablet(pygame.sprite.Sprite):
    """The Dark Tablet: a lectern of dark stone, blood dripping down its
    front into a pool at its foot, and a carved slab propped on it, its runes
    glowing red. Read (E), it offers knowledge for life: TABLET_COST of the
    player's max health, for good, for a random Boon of any kind
    (Main.tablet_deal). Once taken, its runes go dark. It won't take the last
    of anyone's life: with TABLET_COST max health or less, it refuses."""

    solid = True
    FOOT_SHADOW = TABLET_SHADOW
    INTERACT_RANGE = TABLET_RANGE
    INTERACT_PROMPT = "Read"
    NAME = "Dark Tablet"
    OFFER = ["The slab's carving glistens wet and red. The words shift as you read them.",
             "KNOWLEDGE IS NOT GIVEN. IT IS PAID FOR.",
             f"GIVE {TABLET_COST} OF YOUR LIFE - NOT FOR NOW, BUT FOR ALL TIME - AND LEARN WHAT YOU DO NOT KNOW."]
    CHOICES = [f"Offer your life ({TABLET_COST} max health, for good)", "Step away"]
    REFUSED = ["THERE IS TOO LITTLE OF YOU LEFT TO TAKE.",
               "The carving stills. It wants nothing so small."]
    PAID = ["The carving drinks. Something cold settles in you, and with it - understanding."]
    SPENT = ["The carving is dark and dry now. Whatever it had to teach, it has taught."]
    DRIP_GAP = (0.35, 0.9)          # Seconds between drips (random)

    def __init__(self, spot, room):
        super().__init__()
        self.room = room
        self.hitbox = pygame.Rect((0, 0), (round(TABLET_HITBOX[0] * TABLET_SCALE),
                                           round(TABLET_HITBOX[1] * TABLET_SCALE)))
        self.hitbox.midbottom = (round(spot[0]), round(spot[1]))
        self.time = random.uniform(0, 10)
        self.drips = []             # [x (in the drawing), y, speed]
        self.drip_wait = random.uniform(*self.DRIP_GAP)
        self.image = None
        self.rect = None
        self._draw()

    @property
    def used(self):
        return self.room.tablet_used

    def interact_point(self):
        return self.hitbox.midbottom

    def prompt_anchor(self):
        return self.rect.centerx, self.rect.top + 4

    def can_interact(self):
        return True

    def shadow_point(self):
        return self.hitbox.centerx, self.hitbox.bottom - 2

    def interact(self, game):
        if self.used:
            return Dialogue.Dialogue(self.NAME, self.SPENT)
        player = game.player

        def answered(choice):
            if choice != 0:
                return None
            if player.max_health <= TABLET_COST:
                return Dialogue.Dialogue(self.NAME, self.REFUSED)
            boon = game.tablet_deal(self)
            return Dialogue.Dialogue(self.NAME, self.PAID + [f"You learned: {boon.name} ({boon.summary(1)})."])
        return Dialogue.Dialogue(self.NAME, list(self.OFFER), choices=self.CHOICES, on_close=answered)

    def update(self, dt, *_):
        self.time += dt
        if not self.used:
            self.drip_wait -= dt
            if self.drip_wait <= 0:
                self.drip_wait = random.uniform(*self.DRIP_GAP)
                self.drips.append([random.choice((22, 26, 31, 35)), 24.0, 0.0])
        for drip in self.drips:
            drip[2] += 60 * dt
            drip[1] += drip[2] * dt
        self.drips = [d for d in self.drips if d[1] < TABLET_SIZE[1] - 4]
        self._draw()

    def _draw(self):
        w, h = TABLET_SIZE
        s = pygame.Surface(TABLET_SIZE, pygame.SRCALPHA)
        # The column and its base
        pygame.draw.rect(s, TABLET_STONE_DARK, (12, h - 8, w - 24, 8), border_radius=2)
        pygame.draw.rect(s, TABLET_STONE, (14, h - 7, w - 28, 5), border_radius=2)
        column = pygame.Rect(19, 24, w - 38, h - 31)
        pygame.draw.rect(s, TABLET_STONE_DARK, column.inflate(2, 0))
        pygame.draw.rect(s, TABLET_STONE, column)
        pygame.draw.line(s, TABLET_STONE_LIGHT, (column.left + 2, column.top + 2), (column.left + 2, column.bottom - 2), 1)
        # The sloped top it rests on
        top = [(6, 26), (w - 6, 26), (w - 10, 14), (10, 14)]
        pygame.draw.polygon(s, TABLET_STONE_DARK, [(x, y + 2) for x, y in top])
        pygame.draw.polygon(s, TABLET_STONE, top)
        pygame.draw.line(s, TABLET_STONE_LIGHT, (10, 14), (w - 10, 14), 1)
        # The carved slab, propped on it, its runes glowing (pulsing) until it's spent
        slab = pygame.Rect(14, 0, w - 28, 22)
        pulse = 0.5 + 0.5 * math.sin(self.time * 2.4)
        if not self.used:                       # (A faint red light round it, behind it)
            glow = pygame.Surface((slab.width + 12, slab.height + 8), pygame.SRCALPHA)
            pygame.draw.ellipse(glow, (*TABLET_RUNE, round(25 + 30 * pulse)), glow.get_rect())
            s.blit(glow, (slab.left - 6, slab.top - 4))
        pygame.draw.rect(s, TABLET_STONE_DARK, slab.inflate(2, 2), border_radius=3)
        pygame.draw.rect(s, TABLET_SLAB, slab, border_radius=3)
        rune = TABLET_RUNE_DIM if self.used else [round(a + (b - a) * pulse) for a, b in zip(TABLET_RUNE_DIM, TABLET_RUNE)]
        rng = random.Random(7)                  # (The same carving every frame)
        for row in range(3):
            x = slab.left + 4
            y = slab.top + 4 + row * 6
            while x < slab.right - 5:
                kind = rng.randrange(4)
                if kind == 0:
                    pygame.draw.line(s, rune, (x, y), (x, y + 4), 1)
                elif kind == 1:
                    pygame.draw.lines(s, rune, False, [(x, y + 4), (x + 2, y), (x + 4, y + 4)], 1)
                elif kind == 2:
                    pygame.draw.circle(s, rune, (x + 2, y + 2), 2, 1)
                else:
                    pygame.draw.lines(s, rune, False, [(x, y), (x + 3, y + 2), (x, y + 4)], 1)
                x += 6
        # Blood: over the slab's lip and down the front, in runnels
        for x, length in ((22, 16), (26, 24), (31, 12), (35, 20)):
            pygame.draw.line(s, BLOOD, (x, 22), (x, 22 + length), 2)
            pygame.draw.circle(s, BLOOD, (x, 23 + length), 2)
        pygame.draw.line(s, BLOOD_DARK, (16, 22), (w - 16, 22), 2)
        for x, y, _ in self.drips:                # Drips falling to the pool
            pygame.draw.circle(s, BLOOD, (round(x), round(y)), 1)
        self.image = pygame.transform.scale_by(s, TABLET_SCALE)
        self.rect = self.image.get_rect(midbottom=(self.hitbox.centerx, self.hitbox.bottom + 4))


# --------------------------------------------------------------------------- #
# The Cleric (Heaven; Ophelia)
# --------------------------------------------------------------------------- #
CLERIC_ROOM_NAME = "Pilgrim's Rest"
CLERIC_JOIN_HEALTH = 0.5        # She offers to come along to someone at this share of health or less
CLERIC_GLOW = (255, 238, 180)


def generate_cleric_room(doors, palette=None):
    """Heaven's Cleric: an open room, a soft pool of light on the floor in
    the middle where she kneels in prayer (cleric_spot: her feet; Cleric,
    put there by Main.py). No enemies."""
    room = Room.Room(CLERIC_ROOM_NAME, Room.spike_hall_layout(), doors, palette)
    room.cleric_spot = (room.rect.centerx, room.rect.centery + Room.TILE_SIZE // 2)
    room.npc_spot = room.cleric_spot
    room.cleric_state = "praying"
    room.floor_decor.append(paint_cleric_light(room))
    return room


def paint_cleric_light(room):
    """A floor_decor painter: a soft pool of warm light round where she prays,
    a ring of small candles at its edge."""
    x, y = room.cleric_spot

    def paint(surface):
        glow = pygame.Surface((300, 200), pygame.SRCALPHA)
        for i, alpha in enumerate((18, 26, 34, 44)):
            shrink = i * 22
            pygame.draw.ellipse(glow, (*CLERIC_GLOW, alpha), glow.get_rect().inflate(-shrink * 1.5, -shrink))
        surface.blit(glow, glow.get_rect(center=(x, y - 6)))
        for i in range(8):
            a = math.radians(22.5 + 45 * i)
            cx, cy = x + math.cos(a) * 110, y - 6 + math.sin(a) * 70
            pygame.draw.rect(surface, (238, 230, 210), (round(cx) - 2, round(cy) - 8, 5, 9))
            pygame.draw.rect(surface, (170, 160, 140), (round(cx) - 2, round(cy) - 8, 5, 9), 1)
            pygame.draw.ellipse(surface, (255, 210, 110), (round(cx) - 2, round(cy) - 13, 5, 6))
    return paint


class Cleric(pygame.sprite.Sprite):
    """A cleric kneeling in prayer (Allies.cleric_frames:
    player_cleric_sheet.png, row 4, frame 4), known only as the "Cleric"
    until she joins the player and gives her name: Ophelia. Talked to, she
    finishes her prayer, notices them, and tells them she came to Heaven on
    a pilgrimage, found it overrun with monsters, and stays to help weary
    travelers. Then:
        a Priest       -- asked to come along, she gladly does: a fellow of
                          the cloth.
        CLERIC_JOIN_HEALTH of their health or less
                       -- she offers to come along herself.
        anyone else    -- asked, she must stay: someone more hurt may come.
    Joined, she's the player's ally, floor to floor, until she's beaten
    (Main.recruit_ophelia; Allies.OpheliaAlly)."""

    HITBOX_SIZE = (30, 24)
    FOOT_SHADOW = 34
    INTERACT_RANGE = 110
    INTERACT_PROMPT = "Talk"
    TITLE = "Cleric"
    NAME = "Ophelia"
    PRAYER = ["...and keep them from harm, all who walk these halls. Grant them strength, and let them rest...",
              "...Oh! Forgive me - I didn't hear you come in.",
              "I came here on a pilgrimage. Heaven, I thought - the holiest place there could be.",
              "But it's overrun. Monsters, everywhere. I can't drive them out on my own...",
              "...but I can help the ones who have to face them. Weary travelers, like you."]
    AGAIN = ["You're back! Are you alright?"]
    ASK = "Ask her to come with you"
    FELLOW = ["A fellow of the cloth? Then of course - I'd gladly help you! How could I say no?",
              "I'm Ophelia. Lead the way; I'll stay close and keep you on your feet."]
    OFFER = ["You're hurt - badly. Please, let me come with you. I can keep you on your feet."]
    OFFER_CHOICES = ["Accept her help", "Not now"]
    ACCEPTED = ["Thank you. I'm Ophelia, by the way. Stay close - I'll do what I can."]
    DECLINED = ["Then please be careful. I'll be here if you change your mind."]
    WAIT = ["You seem well enough, thank the light. I should stay here - someone more hurt than you may "
            "still come along, and they'll need me more.",
            "...I'm sorry. Come back if things get worse."]
    _sitting = None

    def __init__(self, feet, room, group):
        super().__init__(group)
        self.room = room
        self.feet = (round(feet[0]), round(feet[1]))
        self.hitbox = pygame.Rect((0, 0), self.HITBOX_SIZE)
        self.hitbox.midbottom = self.feet
        self.game = None
        self.animate()

    @staticmethod
    def frames():
        import Allies
        return Allies.cleric_frames()

    def portrait(self):
        import Allies
        return Allies.portrait_of(self.frames())

    def talking(self):
        return self.game is not None and self.game.dialogue is not None

    def update(self, dt, *_):
        self.animate()

    def animate(self):
        """Praying (row 4, frame 4); while talking, standing and facing the
        viewer (row 1, frame 1)."""
        frames = self.frames()
        image = frames["down"][0] if self.talking() else frames["row4"][3]
        self.image = image
        self.rect = image.get_rect(midbottom=(self.feet[0], self.feet[1] + 4))

    # --- Talking (see Interact.py) ---------------------------------------- #
    def interact_point(self):
        return self.hitbox.center

    def prompt_anchor(self):
        return self.feet[0], self.feet[1] - 72

    def can_interact(self):
        return self.room.cleric_state != "joined"

    def interact(self, game):
        self.game = game
        first = self.room.cleric_state == "praying"
        self.room.cleric_state = "met"
        return self.offer(game, list(self.PRAYER if first else self.AGAIN))

    def offer(self, game, pages):
        """`pages`, then whether she'll come along (see the class docstring)."""
        player = game.player
        portrait = self.portrait()
        if player.player_class == "Priest":
            def asked(choice):
                if choice != 0:
                    return None
                game.recruit_ophelia(self)
                return Dialogue.Dialogue(self.NAME, self.FELLOW, portrait=portrait)
            return Dialogue.Dialogue(self.TITLE, pages, choices=[self.ASK, "Leave"], on_close=asked, portrait=portrait)
        if player.health <= player.max_health * CLERIC_JOIN_HEALTH:
            def answered(choice):
                if choice != 0:
                    return Dialogue.Dialogue(self.TITLE, self.DECLINED, portrait=portrait)
                game.recruit_ophelia(self)
                return Dialogue.Dialogue(self.NAME, self.ACCEPTED, portrait=portrait)
            return Dialogue.Dialogue(self.TITLE, pages + self.OFFER, choices=self.OFFER_CHOICES,
                                     on_close=answered, portrait=portrait)

        def asked(choice):
            if choice != 0:
                return None
            return Dialogue.Dialogue(self.TITLE, self.WAIT, portrait=portrait)
        return Dialogue.Dialogue(self.TITLE, pages, choices=[self.ASK, "Leave"], on_close=asked, portrait=portrait)


# --------------------------------------------------------------------------- #
# The Rogue (any biome; Therion)
# --------------------------------------------------------------------------- #
ROGUE_ROOM_NAME = "Thieves' Cache"
ROGUE_JOIN_GOLD = 200           # He joins only a player holding this much (a price: raised deeper down)


def generate_rogue_room(doors, palette=None):
    """The Rogue's room: open floor, a stash of stolen goods (sacks, an open
    chest, scattered coins) on a rug in the middle, and him leaning by it,
    arms crossed (rogue_spot: his feet; Rogue, put there by Main.py). No
    enemies."""
    room = Room.Room(ROGUE_ROOM_NAME, Room.spike_hall_layout(), doors, palette)
    room.rogue_spot = (room.rect.centerx + Room.TILE_SIZE, room.rect.centery + Room.TILE_SIZE // 2)
    room.npc_spot = room.rogue_spot
    room.rogue_state = "waiting"
    room.floor_decor.append(paint_rogue_stash(room))
    return room


def paint_rogue_stash(room):
    """A floor_decor painter: a worn rug, and on it his stash: two tied
    sacks, a small open chest glinting with gold, and coins strewn about."""
    x, y = room.rogue_spot

    def paint(surface):
        rug = pygame.Rect(0, 0, 210, 120)
        rug.center = (x - 70, y - 20)
        pygame.draw.rect(surface, (92, 40, 52), rug, border_radius=6)
        pygame.draw.rect(surface, (140, 84, 60), rug.inflate(-14, -14), 3, border_radius=4)
        pygame.draw.rect(surface, (60, 26, 34), rug, 2, border_radius=6)
        for sx, sy in ((-130, -40), (-108, -28)):               # Two tied sacks
            sack = pygame.Rect(0, 0, 26, 30)
            sack.midbottom = (x + sx, y + sy + 14)
            pygame.draw.ellipse(surface, (150, 120, 80), sack)
            pygame.draw.ellipse(surface, (96, 74, 46), sack, 2)
            pygame.draw.line(surface, (90, 60, 40), (sack.centerx - 5, sack.top + 6), (sack.centerx + 5, sack.top + 6), 2)
        chest = pygame.Rect(0, 0, 34, 20)                       # A small open chest, full of gold
        chest.midbottom = (x - 60, y - 6)
        pygame.draw.rect(surface, (110, 70, 40), chest, border_radius=2)
        pygame.draw.rect(surface, (70, 44, 24), chest, 2, border_radius=2)
        pygame.draw.ellipse(surface, (240, 200, 80), (chest.left + 4, chest.top - 5, chest.width - 8, 10))
        lid = [(chest.left, chest.top), (chest.right, chest.top), (chest.right - 3, chest.top - 14), (chest.left + 3, chest.top - 14)]
        pygame.draw.polygon(surface, (96, 60, 34), lid)
        pygame.draw.polygon(surface, (70, 44, 24), lid, 2)
        for cx, cy in ((-20, -2), (-34, 10), (-92, 8), (-140, -2), (-8, -26), (-118, 14)):   # Strewn coins
            pygame.draw.circle(surface, (240, 200, 80), (x + cx, y + cy), 4)
            pygame.draw.circle(surface, (170, 130, 40), (x + cx, y + cy), 4, 1)
    return paint


class Rogue(pygame.sprite.Sprite):
    """A rogue leaning by his stash, arms crossed (Allies.rogue_frames:
    player_rogue_sheet.png, row 4, frame 4), known only as the "Rogue" until
    he joins the player and gives his name: Therion. Talked to, he says the
    dungeon has no shortage of valuables to steal, and that working together
    would be more profitable for both. Then:
        a Thief        -- he joins: there's no honor among thieves, they
                          say, but he's above betraying a fellow criminal in
                          a place this dangerous.
        ROGUE_JOIN_GOLD held (a price: Progression.exact_price)
                       -- he joins: they can afford the company.
        anyone else    -- he won't: they're too poor to be worth it.
    Joined, he's the player's ally, floor to floor, until he's beaten
    (Main.recruit_therion; Allies.TherionAlly)."""

    HITBOX_SIZE = (30, 24)
    FOOT_SHADOW = 34
    INTERACT_RANGE = 110
    INTERACT_PROMPT = "Talk"
    TITLE = "Rogue"
    NAME = "Therion"
    INTRO = ["Well, well. Didn't expect company down here.",
             "Relax - I'm not here for you. This place is crawling with monsters, sure... but it's crawling "
             "with valuables too. No shortage of things worth stealing.",
             "Trouble is, the best of it's guarded by the nastiest brutes. Two of us could clear them out and "
             "split the take. More profitable for the both of us, I'd say."]
    AGAIN = ["Back again? The offer's still on the table."]
    ASK = "Work together"
    THIEF = ["Hm? ...You've got light fingers too. I can always tell.",
             "They say there's no honor among thieves. Maybe so - but I'm above betraying a fellow criminal "
             "in a place as dangerous as this.",
             "Name's Therion. Let's go make ourselves rich."]
    PAID = ["Let's see... that purse of yours says you know how to turn a profit. You can afford the company.",
            "Name's Therion. Try to keep up."]

    @staticmethod
    def poor(need):
        return ["...On second look, no. You're too poor to be worth partnering with.",
                f"Come back when you've got at least {need} gold to your name. Then we'll talk."]

    def __init__(self, feet, room, group):
        super().__init__(group)
        self.room = room
        self.feet = (round(feet[0]), round(feet[1]))
        self.hitbox = pygame.Rect((0, 0), self.HITBOX_SIZE)
        self.hitbox.midbottom = self.feet
        self.game = None
        self.animate()

    @staticmethod
    def frames():
        import Allies
        return Allies.rogue_frames()

    def portrait(self):
        import Allies
        return Allies.portrait_of(self.frames())

    def talking(self):
        return self.game is not None and self.game.dialogue is not None

    def update(self, dt, *_):
        self.animate()

    def animate(self):
        """Arms crossed (row 4, frame 4), turned to the player while talking."""
        image = self.frames()["row4"][3]
        if self.talking() and self.game.player.pos.x > self.feet[0]:
            image = pygame.transform.flip(image, True, False)
        self.image = image
        self.rect = image.get_rect(midbottom=(self.feet[0], self.feet[1] + 4))

    # --- Talking (see Interact.py) ---------------------------------------- #
    def interact_point(self):
        return self.hitbox.center

    def prompt_anchor(self):
        return self.feet[0], self.feet[1] - 72

    def can_interact(self):
        return self.room.rogue_state != "joined"

    @staticmethod
    def join_gold():
        """The gold the player must hold for him to join (a price: raised deeper down)."""
        return Progression.exact_price(ROGUE_JOIN_GOLD)

    def interact(self, game):
        self.game = game
        first = self.room.rogue_state == "waiting"
        self.room.rogue_state = "met"
        pages = list(self.INTRO if first else self.AGAIN)
        portrait = self.portrait()

        def asked(choice):
            if choice != 0:
                return None
            player = game.player
            if player.player_class == "Thief":
                game.recruit_therion(self)
                return Dialogue.Dialogue(self.NAME, self.THIEF, portrait=portrait)
            need = self.join_gold()
            if player.gold >= need:
                game.recruit_therion(self)
                return Dialogue.Dialogue(self.NAME, self.PAID, portrait=portrait)
            return Dialogue.Dialogue(self.TITLE, self.poor(need), portrait=portrait)
        return Dialogue.Dialogue(self.TITLE, pages, choices=[self.ASK, "Leave"], on_close=asked, portrait=portrait)


# --------------------------------------------------------------------------- #
# The Specimen Vault (the Lab)
# --------------------------------------------------------------------------- #
VAT_ROOM_NAME = "Specimen Vault"
VAT_TRIES = 3                   # Wrong passwords before the console locks for good
VAT_DRAIN_TIME = 1.2            # Seconds the vat takes to drain once it opens
VAT_LIQUID = (70, 235, 110)     # (The Lab's vat liquid: Biome.PALETTES["Lab"])
VAT_LIQUID_DARK = (24, 120, 52)
VAT_GLASS = (170, 230, 190)
VAT_METAL = (66, 72, 80)
VAT_METAL_DARK = (30, 33, 37)
VAT_METAL_LIGHT = (110, 118, 128)
CONSOLE_SCREEN = {"sealed": (60, 220, 120), "locked": (230, 60, 60), "open": (120, 200, 255)}


def generate_vat_room(doors, palette=None):
    """The Lab's Specimen Vault: open floor, the great vat in the middle
    (vat_spot: its base's middle; VatTank) with something floating in it, and
    its console just in front of it (VatConsole). No enemies. The password
    is the floor's (Dungeon.vat_password); its digits are on four Torn Slips
    that chests in some of the floor's reward and trap rooms give
    (Dungeon.slip_rooms; Main.give_vat_slips)."""
    room = Room.Room(VAT_ROOM_NAME, Room.spike_hall_layout(), doors, palette)
    room.vat_spot = (room.rect.centerx, room.rect.centery + Room.TILE_SIZE // 2)
    room.vat_state = "sealed"       # "sealed", "locked" (the console's locked: never opened), "open"
    room.vat_tries = VAT_TRIES
    return room


class VatTank(pygame.sprite.Sprite):
    """The great vat: a tall glass cylinder of glowing green liquid on a
    steel base, pipes running up out of its cap, bubbles rising and a dark
    shape floating inside, turning slowly. Solid (its base). Opened
    (VatConsole's password), it drains (VAT_DRAIN_TIME), gives what was in
    it (Main.vat_reward) and stands empty."""

    W, H = 128, 196                 # Drawn this big
    HITBOX = (112, 44)              # Its solid base

    def __init__(self, room, group):
        super().__init__(group)
        self.room = room
        self.feet = (round(room.vat_spot[0]), round(room.vat_spot[1]))
        self.hitbox = pygame.Rect((0, 0), self.HITBOX)
        self.hitbox.midbottom = self.feet
        self.time = random.uniform(0, 5)
        self.drain = 0.0 if room.vat_state != "open" else 1.0     # (How far drained: 0-1)
        self.bubbles = []           # [x, y, size] (in the glass's own space)
        self.redraw()

    def can_interact(self):
        return False

    def update(self, dt, *_):
        self.time += dt
        if self.room.vat_state == "open" and self.drain < 1.0:
            self.drain = min(1.0, self.drain + dt / VAT_DRAIN_TIME)
        level = 1.0 - self.drain
        if level > 0.05 and random.random() < dt * 6:
            self.bubbles.append([random.uniform(14, self.W - 30), 150.0, random.uniform(2, 5)])
        top = 32 + (150 - 32) * (1 - level)
        for b in self.bubbles:
            b[1] -= dt * (40 + b[2] * 8)
        self.bubbles = [b for b in self.bubbles if b[1] > top]
        self.redraw()

    def redraw(self):
        w, h = self.W, self.H
        image = pygame.Surface((w, h), pygame.SRCALPHA)
        glass = pygame.Rect(10, 30, w - 20, 132)            # The glass cylinder
        level = 1.0 - self.drain
        # The liquid (falling as it drains)
        if level > 0:
            top = glass.bottom - round(glass.height * level)
            liquid = pygame.Rect(glass.left, top, glass.width, glass.bottom - top)
            body = pygame.Surface(liquid.size, pygame.SRCALPHA)
            for y in range(liquid.height):
                share = y / max(1, liquid.height)
                color = [round(a + (b - a) * share) for a, b in zip(VAT_LIQUID, VAT_LIQUID_DARK)]
                pygame.draw.line(body, (*color, 200), (0, y), (liquid.width, y))
            image.blit(body, liquid)
            pygame.draw.line(image, (200, 255, 210), (liquid.left + 2, liquid.top), (liquid.right - 3, liquid.top), 2)
        # The thing floating inside (until it's drained out): a dark, curled shape, bobbing and turning
        if self.room.vat_state != "open":
            bob = math.sin(self.time * 1.3) * 5
            tilt = math.sin(self.time * 0.6) * 10
            shape = pygame.Surface((56, 76), pygame.SRCALPHA)
            ink = (14, 40, 24, 210)
            pygame.draw.ellipse(shape, ink, (16, 6, 24, 22))                 # A head...
            pygame.draw.ellipse(shape, ink, (10, 24, 36, 34))                # ...a hunched body...
            pygame.draw.ellipse(shape, ink, (4, 30, 14, 30))                 # ...arms drawn in...
            pygame.draw.ellipse(shape, ink, (38, 30, 14, 30))
            pygame.draw.ellipse(shape, ink, (14, 52, 12, 22))                # ...legs curled
            pygame.draw.ellipse(shape, ink, (30, 52, 12, 22))
            pygame.draw.circle(shape, (190, 255, 120, 160), (24, 16), 2)     # A pale eye
            shape = pygame.transform.rotate(shape, tilt)
            image.blit(shape, shape.get_rect(center=(glass.centerx, glass.centery + bob)))
        for x, y, size in self.bubbles:
            pygame.draw.circle(image, (210, 255, 220, 170), (round(x + glass.left), round(y)), round(size), 1)
        # The glass: edges and a long highlight
        lift = 0
        g = glass
        # (On a layer of its own, blended over: drawn straight on, its see-through
        # fill would replace the liquid and the shape under it instead of tinting them)
        layer = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(layer, (*VAT_GLASS, 40), g, border_radius=10)
        pygame.draw.rect(layer, (*VAT_GLASS, 200), g, 2, border_radius=10)
        pygame.draw.line(layer, (240, 255, 245, 150), (g.left + 10, g.top + 10), (g.left + 10, g.bottom - 12), 3)
        pygame.draw.line(layer, (240, 255, 245, 90), (g.left + 18, g.top + 16), (g.left + 18, g.top + 60), 2)
        image.blit(layer, (0, 0))
        # The cap, its pipes, and the base
        cap = pygame.Rect(4, 18 - lift, w - 8, 18)
        for x in (24, w // 2, w - 24):                      # Pipes up out of the cap
            pygame.draw.rect(image, VAT_METAL_DARK, (x - 5, 0, 10, cap.top + 4))
            pygame.draw.rect(image, VAT_METAL, (x - 3, 0, 6, cap.top + 4))
        pygame.draw.rect(image, VAT_METAL, cap, border_radius=4)
        pygame.draw.rect(image, VAT_METAL_DARK, cap, 2, border_radius=4)
        pygame.draw.line(image, VAT_METAL_LIGHT, (cap.left + 6, cap.top + 3), (cap.right - 6, cap.top + 3), 2)
        base = pygame.Rect(0, glass.bottom - 4, w, h - glass.bottom + 4)
        pygame.draw.rect(image, VAT_METAL, base, border_radius=6)
        pygame.draw.rect(image, VAT_METAL_DARK, base, 2, border_radius=6)
        pygame.draw.line(image, VAT_METAL_LIGHT, (base.left + 8, base.top + 5), (base.right - 8, base.top + 5), 2)
        for x in range(14, w - 10, 20):                     # Rivets
            pygame.draw.circle(image, VAT_METAL_DARK, (x, base.centery + 6), 3)
        if self.room.vat_state != "open":                   # A glowing strip round the base
            glow = round(150 + 80 * math.sin(self.time * 2))
            pygame.draw.line(image, (*VAT_LIQUID, glow), (base.left + 10, base.top + 14), (base.right - 10, base.top + 14), 3)
        self.image = image
        self.rect = image.get_rect(midbottom=(self.feet[0], self.feet[1] + 4))


class VatConsole(pygame.sprite.Sprite):
    """The vat's console, just in front of it: a terminal asking for a
    four-digit password (VatConsoleUI). Its screen glows green while it
    waits, red once it's locked (VAT_TRIES wrong), blue once the vat's open."""

    INTERACT_RANGE = 70
    INTERACT_PROMPT = "Use console"
    HITBOX = (46, 20)
    LOCKED = ["The console's screen flashes red: LOCKED. It won't take another password."]

    def __init__(self, room, group):
        super().__init__(group)
        self.room = room
        x, y = room.vat_spot
        self.feet = (round(x), round(y + Room.TILE_SIZE * 1.6))
        self.hitbox = pygame.Rect((0, 0), self.HITBOX)
        self.hitbox.midbottom = self.feet
        self.time = 0.0
        self.redraw()

    def interact_point(self):
        return (self.hitbox.centerx, self.hitbox.bottom + 12)

    def prompt_anchor(self):
        return self.feet[0], self.feet[1] - 52

    def can_interact(self):
        return self.room.vat_state == "sealed"

    def interact(self, game):
        game.open_vat_console(self)
        return None

    def update(self, dt, *_):
        self.time += dt
        self.redraw()

    def redraw(self):
        w, h = 56, 52
        image = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(image, VAT_METAL_DARK, (8, 20, w - 16, h - 20), border_radius=3)      # Its stand
        pygame.draw.rect(image, VAT_METAL, (10, 22, w - 20, h - 24), border_radius=3)
        top = [(2, 22), (w - 2, 22), (w - 8, 2), (8, 2)]                                       # The sloped top
        pygame.draw.polygon(image, VAT_METAL, top)
        pygame.draw.polygon(image, VAT_METAL_DARK, top, 2)
        color = CONSOLE_SCREEN[self.room.vat_state]
        pulse = 0.75 + 0.25 * math.sin(self.time * 4)
        screen = [(10, 18), (w - 10, 18), (w - 14, 6), (14, 6)]
        pygame.draw.polygon(image, [round(c * pulse) for c in color], screen)
        for i in range(3):                                                                     # Lines of text
            y = 9 + i * 3
            pygame.draw.line(image, (230, 255, 235), (17 + i, y), (w - 20 - i * 4, y), 1)
        for i, key in enumerate(((16, 28), (26, 28), (36, 28), (16, 36), (26, 36), (36, 36))):  # Keys
            pygame.draw.rect(image, VAT_METAL_LIGHT, (*key, 7, 5), border_radius=1)
        self.image = image
        self.rect = image.get_rect(midbottom=(self.feet[0], self.feet[1] + 2))


VAT_KEYS = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "clear", "0", "enter"]


class VatConsoleUI:
    """The console's screen (in the shop screen's place: the game waits):
    four digit boxes and a keypad. Type the digits (or click the keys),
    Backspace to take one back, Enter to try it, Esc to step away. A wrong
    password uses up one of the room's tries (vat_tries); with none left
    the console locks for good. The right one opens the vat
    (Main.open_vat)."""

    PANEL = (420, 470)
    BG = (14, 22, 18, 240)
    BORDER = (70, 200, 120)
    TEXT = (200, 255, 215)
    DIM = (110, 160, 125)
    BAD = (255, 90, 90)
    GOOD = (130, 220, 255)

    def __init__(self, game, console):
        self.game = game
        self.console = console
        self.room = console.room
        self.entry = ""
        self.closed = False
        self.message = "ENTER PASSWORD"
        self.message_color = self.TEXT
        self.result = None          # "granted" or "locked", once it's decided
        self.wait = 0.0             # Seconds before it closes itself (after the result)
        self.flash = 0.0            # A wrong password: the boxes flash red this long
        self.key_rects = []
        self.hovered = None

    def update(self, dt):
        self.flash = max(0.0, self.flash - dt)
        if self.result is not None:
            self.wait -= dt
            if self.wait <= 0:
                self.closed = True

    def press(self, key):
        import Sound
        if self.result is not None:
            return
        if key == "clear":
            self.entry = self.entry[:-1]
            Sound.play("menu_select")
        elif key == "enter":
            self.submit()
        elif len(self.entry) < 4:
            self.entry += key
            Sound.play("menu_select")

    def submit(self):
        import Sound
        if len(self.entry) < 4:
            self.message, self.message_color = "FOUR DIGITS", self.BAD
            return
        password = self.game.dungeon.vat_password
        if self.entry == password:
            self.result, self.wait = "granted", 0.9
            self.message, self.message_color = "ACCESS GRANTED", self.GOOD
            Sound.play("skill_unlock")
            return
        self.room.vat_tries -= 1
        self.entry = ""
        self.flash = 0.5
        Sound.play("player_hurt")
        if self.room.vat_tries <= 0:
            self.result, self.wait = "locked", 1.4
            self.room.vat_state = "locked"
            self.message, self.message_color = "LOCKED", self.BAD
            print("The vat's console locks.")
            return
        tries = self.room.vat_tries
        self.message = f"ACCESS DENIED - {tries} {'TRY' if tries == 1 else 'TRIES'} LEFT"
        self.message_color = self.BAD

    def after_close(self):
        """Once the screen's closed (Main.close_shop): the right password
        opens the vat (Main.open_vat)."""
        if self.result == "granted":
            self.game.open_vat(self.console)
        return None

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.closed = True
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.press("enter")
            elif event.key == pygame.K_BACKSPACE:
                self.press("clear")
            elif event.unicode and event.unicode in "0123456789":
                self.press(event.unicode)
            return True
        if event.type == pygame.MOUSEMOTION:
            self.hovered = next((k for r, k in self.key_rects if r.collidepoint(event.pos)), None)
            return True
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            key = next((k for r, k in self.key_rects if r.collidepoint(event.pos)), None)
            if key is not None:
                self.press(key)
            return True
        return True

    def draw(self, screen, area):
        shade = pygame.Surface(area.size, pygame.SRCALPHA)
        shade.fill((0, 0, 0, 120))
        screen.blit(shade, area)
        panel = pygame.Rect((0, 0), self.PANEL)
        panel.center = area.center
        body = pygame.Surface(panel.size, pygame.SRCALPHA)
        pygame.draw.rect(body, self.BG, body.get_rect(), border_radius=10)
        screen.blit(body, panel)
        pygame.draw.rect(screen, self.BORDER, panel, 2, border_radius=10)
        title = _rfont(36).render("SPECIMEN VAT", True, self.TEXT)
        screen.blit(title, title.get_rect(midtop=(panel.centerx, panel.top + 14)))
        line = _rfont(24).render(self.message, True, self.message_color)
        screen.blit(line, line.get_rect(midtop=(panel.centerx, panel.top + 50)))
        # The four digit boxes
        box_w, gap = 58, 14
        left = panel.centerx - (4 * box_w + 3 * gap) // 2
        edge = self.BAD if self.flash > 0 else (self.GOOD if self.result == "granted" else self.BORDER)
        for i in range(4):
            box = pygame.Rect(left + i * (box_w + gap), panel.top + 84, box_w, 70)
            pygame.draw.rect(screen, (6, 12, 9), box, border_radius=6)
            pygame.draw.rect(screen, edge, box, 2, border_radius=6)
            if i < len(self.entry):
                digit = _rfont(56).render(self.entry[i], True, self.TEXT)
                screen.blit(digit, digit.get_rect(center=box.center))
            elif i == len(self.entry) and self.result is None and (pygame.time.get_ticks() // 400) % 2:
                pygame.draw.line(screen, self.DIM, (box.left + 14, box.bottom - 14), (box.right - 14, box.bottom - 14), 3)
        # The keypad
        self.key_rects = []
        kw, kh, kgap = 82, 52, 10
        kleft = panel.centerx - (3 * kw + 2 * kgap) // 2
        ktop = panel.top + 172
        for i, key in enumerate(VAT_KEYS):
            rect = pygame.Rect(kleft + (i % 3) * (kw + kgap), ktop + (i // 3) * (kh + kgap), kw, kh)
            self.key_rects.append((rect, key))
            hot = key == self.hovered and self.result is None
            pygame.draw.rect(screen, (34, 56, 42) if hot else (22, 36, 28), rect, border_radius=6)
            pygame.draw.rect(screen, self.BORDER if hot else (50, 110, 70), rect, 2, border_radius=6)
            label = {"clear": "DEL", "enter": "ENTER"}.get(key, key)
            text = _rfont(30 if len(label) == 1 else 22).render(label, True, self.TEXT)
            screen.blit(text, text.get_rect(center=rect.center))
        tries = max(0, self.room.vat_tries)
        hint = _rfont(20).render(f"Tries left: {tries}   -   Esc to step away", True, self.DIM)
        screen.blit(hint, hint.get_rect(midbottom=(panel.centerx, panel.bottom - 10)))
