"""
Main.py - Main game file: the Game class (the main menu, the run, every
room, fight and boss scene, the side panel, pause menu and debug tools) and
the main loop.

Controls:
    Arrow keys or WASD  -> move the player (diagonals included)
    Mouse               -> aim (the arrow around the player indicates where they are aiming)
    Left click          -> attack with the weapon held, toward the mouse; hold it down to keep
                           firing (or, with an aimed Active Skill readied, use it there)
    Space               -> dash the way the player is moving (or facing, if standing
                           still); a tap dashes a short way, holding it the full length
    Z                   -> drink a Healing Potion (30-second cooldown)
    X                   -> drink a Cleansing Potion (60-second cooldown)
    C                   -> drink a Haste Potion (60-second cooldown)
    V                   -> drink a Shield Potion (5-minute cooldown; each
                           consumable has its own, see Consumables.py)
    E                   -> interact with what's nearby (e.g. talk to an NPC;
                           a prompt shows over it when in reach). In a
                           conversation: E / Enter / Space to go on or pick,
                           W / S or arrows (or the mouse) to choose, Esc to leave
    Q                   -> switch to the weapon in the other slot (two can be
                           carried: a weapon picked up goes into an empty
                           slot, or else replaces the one in hand)
    1, 2, ... 9         -> use Active Skills (from the skill tree; each new
                           one unlocked goes on the next number)
    R                   -> start a new run after dying (Esc goes back to the
                           main menu instead)
    F1                  -> toggle hitbox debug view (also shows enemy paths)
    F2                  -> open the biome menu: pick a biome for a new dungeon of it,
                           as its tier's first floor (??? as its floor -1) (debug)
    F3                  -> open the boss menu: every boss (DEBUG_BOSS_TESTS); pick
                           one for a boss-test dungeon of it (just the start room
                           and the way to its room, on its biome's floor) (debug;
                           with DEBUG_BOSS_TEST on, every game starts as the first one's)
    F4                  -> jump the player to level DEBUG_LEVEL (99) with all
                           the skill points that gives; press it again to
                           unlock every skill in the tree (taking the first
                           side of each either/or pair) (debug; works in the
                           pause menu too; with DEBUG_START_AT_LEVEL on, every
                           new game starts at that level)
    F5                  -> start a test dungeon, each press the next: a Cave
                           floor, always with Swordmaster Comatus's duel room;
                           then a Library floor with two Maid's rooms side by
                           side (Sakuya, then her rematch); then a Graveyard
                           floor with four Saint's Memorials (the Cursed
                           Soul's four prayers, and his fight), the player
                           given the Blasphemed Icon; then round again (debug)
    F6                  -> open the weapon menu: every weapon, by rarity then type
                           (gun, bow, staff, beam, melee); pick one to drop it
                           beside the player (debug)
    F7                  -> fill every consumable up to its most (debug)
    F8                  -> get DEBUG_GOLD (10,000) gold (debug; works while
                           paused or shopping too)
    F9                  -> finish this floor: on to the next, as if through
                           its portal (winning after the last) (debug)
    F10                 -> open (or close) the debug Boon menu: click a Boon (or pick
                           one with the arrow keys and press Enter) to gain one
                           more of it, as many times as you like (debug)
    Alt+Enter           -> switch between the window and full screen (black bars
                           at the sides if the screen's wider than the game; works
                           anywhere: see Display.py)
    M                   -> open the full map of the floor (pauses the game); M or
                           Esc closes it
    F11                 -> unlock the Merchant class (or lock it again), without
                           the New Contract (debug; works on the main menu
                           too, where the class is picked)
    F12                 -> fill in the whole floor's minimap (debug)
    ESC (or P)          -> pause menu (Esc or P again resumes): Resume, Main
                           Menu and Quit, and its tabs (click one, or Tab for
                           the next): the skill tree (hold a click on a skill
                           to spend skill points on it), Boons, Stats and
                           Quest Items

The F-keys work only while DEBUG is on (see the Debug section below).

Walk into a doorway to move to the room on the other side. A room's doors
stay locked (barred in red) until every enemy in it is destroyed. Clearing
one of the dungeon's few reward rooms (Dungeon.REWARD_ROOMS_PER_DUNGEON;
never a boss or miniboss room) makes a reward chest appear as near its middle
as there's space for, holding gold, a weapon or a consumable (see REWARD_*).
Clearing a floor earns a free Boon, picked on the loading screen before the
next (BOON_CHOICE_COUNT to choose from).

Each dungeon is a biome (see Biome.py): it plays that biome's track from
assets/Music/Dungeon Themes, and its rooms are colored to match. A run is
Biome.FINAL_FLOOR (15) floors: five in a tier 1 biome (the Sea or the
Library), then five in one tier 2 biome (the Castle or the Cave), then five
in one tier 3 biome (Heaven or Hell: always Heaven after the Castle, and
Hell after the Cave). The hidden biomes (Biome.HIDDEN_BIOMES) are reached
only through portals: the Crossroads (tier 2), the Graveyard (tier 2, where
a slight mist always hangs) and the Lab (tier 3) through the quest items'
colored portals (add_quest_portals), and ??? (floor -1) through the black
portal behind the first start room's hidden door. Finishing the last floor
wins the run (a victory screen, then the title screen). Sea dungeons have
pockets of water that slow walking; Castle dungeons have outdoor bridge
hallways between some rooms; Cave dungeons have dark rooms, where the player
only sees a small bubble around themselves and enemies show up only when
they attack.

Minibosses: on some Castle floors, one long east-west bridge has the Black
Knight waiting. The first time the player nears its far end, it drops in,
the doors lock, and a warning plays for BOSS_INTRO_TIME seconds (nobody can
move) while its health bar fills at the bottom of the screen. Then the boss
music plays and the fight starts; beating it unlocks the doors and brings the
dungeon's music back.

Weapons: the player carries up to two (Player.WEAPON_SLOTS; see Weapons.py),
starting with the Old Pistol (Weapons.STARTING_WEAPON), and Q switches
between them. Chests (from reward rooms and trap rooms) hold gold, a weapon
or a consumable; opening one (E) sets the weapon on top of it, and taking it
(E) puts it in an empty slot, or else swaps it for the one in hand, which is
left lying in its place. The weapons carried show in the side panel.

The merchant: some dungeons have a shop room (see Shop.py), his booth
against the west or east wall. Talk to him (E) to shop: his stock is random
per dungeon (a weapon, a Boon or two, and potions) and costs gold. Bought
weapons are set down by the counter; potions go straight into the player's
pack.

Trap rooms: a room or two per dungeon has its own layout and a trap instead
of enemies (see Traps.py): e.g. a laser turret or the Storm Spire to wait
out, or spikes (a spike grid, the Rolling Gauntlet, a spike maze) with
buttons to reach. Walking in starts the trap. The doors stay open, so the
player can just leave (a timed trap starts over if they come back; pressed
buttons stay pressed); beating it shuts it down and a reward chest appears.

Swordmaster Comatus: some Cave floors have a duel room (never
with a north door) where he sits on a raised platform. Walk up to him and
press E to talk; he challenges the player to a duel. Accepting locks the
doors and starts his fight (the usual warning first) with his own music; the
platform crumbles away as the fight begins.

Layout: the side panel is on the left and the room is drawn to its right.
Everything in the game (player, enemies, walls) uses room coordinates, where
(0, 0) is the room's top-left corner; to_room() converts mouse positions.
"""

import math
import os
import random
import re
import sys

import pygame

import Arena
import Blackjack
import Assets
import Dialogue
import Display
import Dungeon
import Enemy
import Insight
import Interact
import Minimap
import Menu
import Player
import Room
import Save
import SkillTree
import Sound
import Biome
import Traps
import Lighting
import Loading
import Pickups
import Progression
import Consumables
import Allies
import Boons
import QuestItems
import RichText
import Shop
import SpecialRooms
import Weapons
import Weather

# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #
ROOM_WIDTH = Room.GRID_COLS * Room.TILE_SIZE     # 25 * 40 = 1000
ROOM_HEIGHT = Room.GRID_ROWS * Room.TILE_SIZE    # 19 * 40 = 760
PANEL_WIDTH = 220                                # Side panel left of the room
ROOM_OFFSET = (PANEL_WIDTH, 0)                   # Where the room is drawn

SCREEN_WIDTH = PANEL_WIDTH + ROOM_WIDTH
SCREEN_HEIGHT = ROOM_HEIGHT
FPS = 60
TITLE = "Octolite"
BG_COLOR = (30, 30, 40)

# --- Side panel ------------------------------------------------------------- #
PANEL_BG = (22, 22, 30)
PANEL_BORDER = (60, 58, 76)
PANEL_PADDING = 20
PANEL_TEXT = (220, 220, 230)
QUEST_HIGHLIGHT = (235, 70, 70)     # Highlighted words in a quest item's description (e.g. the witches left)
PANEL_LABEL = (150, 150, 170)
PANEL_DIM = (120, 120, 135)       # Faded panel text (e.g. none of a consumable left)
HEAL_TEXT_COLOR = (120, 230, 140)  # "+80 HP" over the player on drinking a potion
CONSUMABLE_WAIT_COLOR = (255, 225, 140)   # "Wait 12s" (or why else it couldn't be used)
CONSUMABLE_BOX = 42                # Side panel: each consumable's box (pixels; four fit
CONSUMABLE_GAP = 6                 # in a row, with this gap between them)...
CONSUMABLE_BOX_BG = (32, 32, 44)
CONSUMABLE_BOX_EDGE = (150, 150, 170)
CONSUMABLE_KEY_BG = (215, 175, 60) # ...and the key cap in its corner
CONSUMABLE_KEY_TEXT = (25, 20, 10)
HEALTH_BAR_SIZE = (PANEL_WIDTH - 2 * PANEL_PADDING, 22)
HEALTH_BAR_BG = (45, 20, 25)
HEALTH_BAR_BORDER = (200, 200, 210)
SHIELD_BAR = (185, 185, 195, 215)       # Angelic Armor's shield, laid over the health bar...
SHIELD_BAR_EDGE = (245, 245, 250)       # ...its end...
SHIELD_TEXT = (200, 200, 210)           # ...and "+N" after the health numbers
HEALTH_COLORS = [               # (fraction at or above, color)
    (0.5, (90, 200, 110)),
    (0.25, (230, 190, 70)),
    (0.0, (220, 70, 70)),
]
XP_BAR_SIZE = (PANEL_WIDTH - 2 * PANEL_PADDING, 14)
XP_BAR_BG = (22, 34, 52)
XP_BAR_FILL = (110, 190, 255)
LEVEL_COLOR = (255, 240, 150)
GOLD_COLOR = Pickups.COIN_COLOR
SECTION_GAP = 26                # Space between panel sections
# Status effects in the panel: an icon whose colored part empties (like a
# clock) as the status wears off, its name and the seconds left.
# Active Skills in the panel: the key, the name, and a bar that fills as the
# cooldown runs out.
SKILL_BOXES = 4                 # Active Skill boxes in the side panel's row
SKILL_BAR_HEIGHT = 5            # The charge bar under a skill with more than one charge...
SKILL_BAR_GAP = 4               # ...this far below its box
SKILL_BAR_BG = (40, 40, 52)
TOOLTIP_WIDTH = 300             # Hovering a skill or consumable box: the info box beside it
TOOLTIP_BG = (14, 14, 20, 240)
TOOLTIP_BORDER = (150, 150, 170)
TOOLTIP_TITLE = (240, 225, 160)
TOOLTIP_UPGRADE = (255, 205, 80)   # Gold: what a skill's upgrades changed or added
SKILL_DETAIL_SIZES = (20, 18, 16)   # Smaller type the skill tree's details step down to, to fit
# What each status effect (and buff) does, for its tooltip
STATUS_INFO = {
    "frozen": (f"You walk at {round(Player.FROZEN_SPEED_FACTOR * 100)}% speed, and your "
               f"dash recharges {Player.FROZEN_DASH_COOLDOWN_FACTOR:g}x slower."),
    "burning": f"You take {Player.BURN_DAMAGE} damage every {Player.BURN_INTERVAL:g}s.",
    "poisoned": f"You take {Player.POISON_DAMAGE} damage every {Player.POISON_INTERVAL:g}s.",
    "electrified": (f"Now and then you stop dead for {Player.ELECTRIC_STALL_TIME:g}s "
                    "while walking."),
    "wreathed": f"You take {round(Player.WREATHED_DAMAGE * 100)}% more damage from every hit.",
    "enfeebled": f"You deal {round(Player.ENFEEBLED_DAMAGE * 100)}% less damage with everything.",
    "dazzled": f"Your crit rate is {round(Player.DAZZLED_CRIT * 100)}% lower.",
    "purging_prayer": f"You gain <<+{round(Player.PURGING_PRAYER_DAMAGE * 100)}% normal attack damage>>.",
    "counter_offensive": f"You gain <<+{round(SkillTree.COUNTER_OFFENSIVE_DAMAGE * 100)}% normal attack damage>>.",
    "predictive_counter": (f"You gain <<+{round(SkillTree.PREDICTIVE_COUNTER_REDUCTION * 100)}% damage reduction>> "
                           "against the next hit, and the Counter-Offensive it sets off has all its "
                           "bonuses doubled. Lost when the fight's over."),
    "flow_of_battle": f"You gain <<+{round(SkillTree.FLOW_OF_BATTLE_DAMAGE * 100)}% normal attack damage>>.",
    "combo_step": "Your next Flash Step costs no charge.",
    "final_focus": "You're immune to damage.",
    "cant_catch_me": (f"You gain <<+{round(SkillTree.CANT_CATCH_ME_SPEED * 100)}% movement speed>>. "
                      "Lost when you take damage or the fight's over."),
    "sixth_sense": (f"When a hit would land, {SkillTree.SIXTH_SENSE_COST} stacks are spent to ignore it. "
                    "Dashing through something that would have hurt you adds one."),
    "vanish": ("You're invisible: regular enemies (not bosses) can't detect you. Using an "
               "Active Skill or attacking ends it."),
    "intense_focus": (f"You gain <<+{round(SkillTree.INTENSE_FOCUS_REDUCTION * 100)}% damage reduction>> "
                      f"and <<+{round(SkillTree.INTENSE_FOCUS_DAMAGE * 100)}% damage>>."),
    "benediction": f"You gain <<+{round(SkillTree.BENEDICTION_AURA * 100)}% aura size>>.",
    "angelic_armor": (f"Your shield is lost before your health. While you have any, you gain "
                      f"<<+{round(SkillTree.ANGELIC_ARMOR_REDUCTION * 100)}% damage reduction>> and "
                      f"<<+{round(SkillTree.ANGELIC_ARMOR_DAMAGE * 100)}% damage>>."),
    "haste": f"You gain <<+{round(Consumables.HASTE_BONUS * 100)}% movement speed and attack speed>>.",
    "shield": "Your shield is lost before your health. (This shield gives no other bonus.)",
    "avoidance": f"You gain <<+{round(SkillTree.AVOIDANCE_SPEED_BONUS * 100)}% movement speed>>.",
    "miasmic": (f"Each stack lowers your max health by {round(Player.MIASMIC_SHARE * 100)}% "
                f"(up to {Player.MIASMIC_MAX} stacks). Nothing can cleanse it."),
    "distorted": (f"You gain <<+{round(Player.DISTORTED_SPEED * 100)}% movement speed>>, but your damage "
                  f"reduction is halved. Nothing can cleanse it."),
    "purifying_vapors": (f"You gain <<+{round(Player.PURIFYING_VAPORS_REDUCTION * 100)}% ailment duration "
                         "reduction>> (burning, poison, freezing, electrified, wreathed...)."),
}


# --- Active Skill icons (drawn, so no art is needed) -------------------------- #
def _icon_prayer(surface, size):
    """Prayer of Healing: a white cross in a soft golden glow."""
    c = size / 2
    for r, alpha in ((size * 0.48, 40), (size * 0.36, 70)):
        pygame.draw.circle(surface, (255, 220, 120, alpha), (c, c), r)
    arm, thick = size * 0.30, max(3, round(size * 0.16))
    for rect in (pygame.Rect(0, 0, thick, arm * 2), pygame.Rect(0, 0, arm * 2, thick)):
        rect.center = (round(c), round(c))
        pygame.draw.rect(surface, (255, 250, 235), rect, border_radius=2)
        pygame.draw.rect(surface, (200, 150, 50), rect, 1, border_radius=2)


def _icon_bolt(surface, size):
    """Judgement Bolt: a lightning bolt through a sight ring."""
    s = size / 32
    pygame.draw.circle(surface, (255, 215, 90, 90), (size / 2, size / 2), 12 * s, max(1, round(2 * s)))
    bolt = [(18 * s, 3 * s), (9 * s, 17 * s), (15 * s, 17 * s), (12 * s, 29 * s),
            (23 * s, 13 * s), (17 * s, 13 * s), (21 * s, 3 * s)]
    pygame.draw.polygon(surface, (255, 240, 150), bolt)
    pygame.draw.polygon(surface, (190, 130, 30), bolt, max(1, round(s)))


def _icon_windfall(surface, size):
    """Windfall: a stack of gold coins under a falling one."""
    s = size / 32
    for i, y in enumerate((26, 22, 18)):
        rect = pygame.Rect(0, 0, 18 * s, 7 * s)
        rect.center = (16 * s, y * s)
        pygame.draw.ellipse(surface, (180, 120, 20), rect.move(0, s))
        pygame.draw.ellipse(surface, (255, 205, 70), rect)
    pygame.draw.circle(surface, (180, 120, 20), (22 * s, 8 * s), 5 * s)
    pygame.draw.circle(surface, (255, 225, 110), (22 * s, 8 * s), 4 * s)
    pygame.draw.line(surface, (255, 245, 200), (13 * s, 4 * s), (17 * s, 8 * s), max(1, round(s)))


def _icon_pulse(surface, size):
    """Sanctified Pulse: rings spreading out from a bright center."""
    c = size / 2
    for r, width, alpha in ((size * 0.44, 2, 120), (size * 0.31, 2, 190), (size * 0.18, 3, 255)):
        pygame.draw.circle(surface, (170, 210, 255, alpha), (c, c), r, max(1, round(width * size / 32)))
    pygame.draw.circle(surface, (240, 250, 255), (c, c), max(2, size * 0.08))


def _icon_angelic_armor(surface, size):
    """Angelic Armor: a silver shield between two wings, a halo above."""
    s = size / 32
    for d in (-1, 1):                   # Wings: three feathers each side
        for i, (length, y) in enumerate(((11, 12), (9, 16), (7, 20))):
            x0 = 16 + d * 6
            pygame.draw.line(surface, (235, 235, 245), (x0 * s, y * s),
                             ((x0 + d * length) * s, (y - 4 + i) * s), max(2, round(3 * s)))
    shield = [(10 * s, 9 * s), (22 * s, 9 * s), (22 * s, 18 * s), (16 * s, 28 * s), (10 * s, 18 * s)]
    pygame.draw.polygon(surface, (175, 180, 195), shield)
    pygame.draw.polygon(surface, (90, 95, 110), shield, max(1, round(s)))
    pygame.draw.line(surface, (240, 240, 250), (16 * s, 11 * s), (16 * s, 24 * s), max(1, round(2 * s)))
    pygame.draw.ellipse(surface, (255, 225, 120), pygame.Rect(10 * s, 2 * s, 12 * s, 5 * s),
                        max(1, round(2 * s)))


def _icon_fireball(surface, size):
    """Fireball: a ball of fire with a tail streaming behind it."""
    s = size / 32
    for r, color, dx in ((11, (200, 50, 20, 150), -6), (9, (240, 110, 30), -2),
                         (7, (255, 180, 60), 1), (4, (255, 245, 200), 3)):
        pygame.draw.circle(surface, color, ((19 + dx * 0.4) * s, (13 - dx * 0.4) * s), r * s)
    for i in range(3):                  # The tail, down to the lower left
        pygame.draw.circle(surface, (240, 110, 30, 170 - 50 * i),
                           ((10 - 3 * i) * s, (22 + 3 * i) * s), (5 - i) * s)


def _icon_lightning(surface, size):
    """Lightning Bolt: a wide, jagged blue-white bolt."""
    s = size / 32
    bolt = [(20 * s, 2 * s), (7 * s, 18 * s), (14 * s, 18 * s), (9 * s, 30 * s),
            (26 * s, 12 * s), (18 * s, 12 * s), (24 * s, 2 * s)]
    pygame.draw.polygon(surface, (120, 170, 255, 120), [(x + s, y + s) for x, y in bolt])
    pygame.draw.polygon(surface, (220, 235, 255), bolt)
    pygame.draw.polygon(surface, (90, 130, 230), bolt, max(1, round(s)))


def _icon_frost(surface, size):
    """Frigid Wave: icy arcs fanning out from the lower left."""
    s = size / 32
    origin = (5 * s, 27 * s)
    for r, width, color in ((24, 3, (120, 180, 255, 140)), (18, 3, (170, 215, 255, 200)),
                            (12, 3, (225, 245, 255, 255))):
        rect = pygame.Rect(0, 0, 2 * r * s, 2 * r * s)
        rect.center = origin
        pygame.draw.arc(surface, color, rect, math.radians(5), math.radians(85), max(1, round(width * s)))
    for x, y in ((22, 8), (27, 15), (16, 5)):          # Ice glints
        pygame.draw.circle(surface, (240, 250, 255), (x * s, y * s), max(1, 1.5 * s))


def _icon_warp(surface, size):
    """Dimensional Warp: a violet portal swirl with a bright center."""
    c = size / 2
    for r, width, color in ((0.44, 3, (150, 90, 230, 150)), (0.32, 3, (190, 130, 255, 210)),
                            (0.2, 3, (230, 200, 255, 255))):
        rect = pygame.Rect(0, 0, 2 * r * size, 1.5 * r * size)
        rect.center = (c, c)
        pygame.draw.ellipse(surface, color, rect, max(1, round(width * size / 32)))
    pygame.draw.circle(surface, (250, 240, 255), (c, c), max(2, size * 0.07))


def _icon_flash_step(surface, size):
    """Flash Step: a blade slashing through, with speed lines behind it."""
    s = size / 32
    for i, y in enumerate((11, 16, 21)):
        pygame.draw.line(surface, (190, 200, 220, 150 + 30 * i), (3 * s, y * s), ((11 + 3 * i) * s, y * s),
                         max(1, round(2 * s)))
    pygame.draw.line(surface, (230, 236, 250), (12 * s, 25 * s), (28 * s, 6 * s), max(2, round(3 * s)))
    pygame.draw.line(surface, (255, 255, 255), (13 * s, 24 * s), (27 * s, 7 * s), max(1, round(s)))
    pygame.draw.line(surface, (200, 60, 50), (10 * s, 21 * s), (16 * s, 27 * s), max(2, round(3 * s)))


def _icon_shinjumonjigiri(surface, size):
    """Shinjumonjigiri: two slashes crossing, the long one glowing."""
    s = size / 32
    pygame.draw.line(surface, (150, 200, 255, 160), (5 * s, 26 * s), (27 * s, 5 * s), max(3, round(6 * s)))
    pygame.draw.line(surface, (240, 248, 255), (5 * s, 26 * s), (27 * s, 5 * s), max(1, round(2 * s)))
    pygame.draw.line(surface, (225, 232, 245), (8 * s, 8 * s), (22 * s, 24 * s), max(2, round(3 * s)))


def _icon_ultimate_parry(surface, size):
    """Ultimate Parry: a blade held across, a spark where something strikes it."""
    s = size / 32
    pygame.draw.line(surface, (225, 232, 245), (5 * s, 22 * s), (27 * s, 10 * s), max(2, round(3 * s)))
    pygame.draw.line(surface, (200, 60, 50), (5 * s, 22 * s), (10 * s, 19 * s), max(2, round(4 * s)))
    for angle in range(0, 360, 60):
        ray = pygame.math.Vector2(0, -1).rotate(angle)
        pygame.draw.line(surface, (255, 220, 120), (17 * s + ray.x * 3 * s, 15 * s + ray.y * 3 * s),
                         (17 * s + ray.x * 8 * s, 15 * s + ray.y * 8 * s), max(1, round(2 * s)))


def _icon_vanish(surface, size):
    """Vanish: a hooded figure fading into a cloud of smoke."""
    s = size / 32
    for x, y, r in ((9, 22, 5), (16, 24, 6), (23, 22, 5), (12, 18, 4), (20, 18, 4)):
        pygame.draw.circle(surface, (120, 110, 150), (round(x * s), round(y * s)), max(1, round(r * s)))
    hood = [(16 * s, 4 * s), (23 * s, 12 * s), (21 * s, 19 * s), (11 * s, 19 * s), (9 * s, 12 * s)]
    pygame.draw.polygon(surface, (60, 50, 85), hood)
    pygame.draw.polygon(surface, (190, 175, 235), hood, max(1, round(s)))
    for x in (13.5, 18.5):
        pygame.draw.circle(surface, (235, 225, 255), (round(x * s), round(13 * s)), max(1, round(1.4 * s)))


def _icon_bomb(surface, size):
    """Debilitating Bomb: a round dark bomb, its fuse sparking, a sickly haze about it."""
    s = size / 32
    for x, y, r in ((9, 24, 6), (23, 24, 6), (16, 27, 5)):
        pygame.draw.circle(surface, (120, 125, 140, 150), (round(x * s), round(y * s)), max(1, round(r * s)))
    pygame.draw.circle(surface, (50, 48, 62), (round(16 * s), round(18 * s)), round(9 * s))
    pygame.draw.circle(surface, (150, 145, 175), (round(16 * s), round(18 * s)), round(9 * s), max(1, round(s)))
    pygame.draw.circle(surface, (200, 195, 225), (round(12.5 * s), round(14.5 * s)), max(1, round(2 * s)))
    pygame.draw.line(surface, (190, 160, 110), (20 * s, 10 * s), (24 * s, 5 * s), max(1, round(2 * s)))
    for angle in range(0, 360, 60):                 # The spark
        ray = pygame.math.Vector2(0, -1).rotate(angle)
        pygame.draw.line(surface, (255, 220, 120), (24 * s, 5 * s),
                         (24 * s + ray.x * 3 * s, 5 * s + ray.y * 3 * s), max(1, round(s)))


def _icon_dark_night(surface, size):
    """Dark Night: a thin crescent moon over a starless dark, a violet glow round it."""
    s = size / 32
    c = (round(16 * s), round(16 * s))
    pygame.draw.circle(surface, (40, 25, 70, 200), c, round(14 * s))
    pygame.draw.circle(surface, (150, 110, 230), c, round(11 * s))
    pygame.draw.circle(surface, (40, 25, 70), (round(20 * s), round(13 * s)), round(10 * s))
    for x, y in ((24, 22), (9, 8)):
        pygame.draw.circle(surface, (210, 190, 255), (round(x * s), round(y * s)), max(1, round(1.2 * s)))


def _icon_assassinate(surface, size):
    """Assassinate: a dagger driven down, three slash marks crossing behind it."""
    s = size / 32
    for i in range(3):                      # The three slashes
        y = (9 + 6 * i) * s
        pygame.draw.line(surface, (230, 80, 110), (5 * s, y + 5 * s), (27 * s, y - 5 * s), max(1, round(2 * s)))
    blade = [(16 * s, 27 * s), (13 * s, 12 * s), (16 * s, 5 * s), (19 * s, 12 * s)]
    pygame.draw.polygon(surface, (215, 220, 235), blade)
    pygame.draw.polygon(surface, (90, 95, 115), blade, max(1, round(s)))
    pygame.draw.line(surface, (120, 80, 150), (10 * s, 12 * s), (22 * s, 12 * s), max(1, round(2.5 * s)))


def _icon_intense_focus(surface, size):
    """Intense Focus: a red eye, narrowed, with sharp rays round it."""
    s = size / 32
    c = (16 * s, 16 * s)
    for angle in range(0, 360, 45):
        ray = pygame.math.Vector2(0, -1).rotate(angle)
        pygame.draw.line(surface, (240, 150, 90), (c[0] + ray.x * 10 * s, c[1] + ray.y * 10 * s),
                         (c[0] + ray.x * 14 * s, c[1] + ray.y * 14 * s), max(1, round(2 * s)))
    eye = pygame.Rect(0, 0, 18 * s, 10 * s)
    eye.center = (round(c[0]), round(c[1]))
    pygame.draw.ellipse(surface, (245, 235, 225), eye)
    pygame.draw.circle(surface, (200, 40, 40), eye.center, max(2, round(4 * s)))
    pygame.draw.circle(surface, (20, 10, 10), eye.center, max(1, round(2 * s)))


SKILL_ICONS = {"prayer_of_healing": _icon_prayer, "judgement_bolt": _icon_bolt,
               "sanctified_pulse": _icon_pulse, "angelic_armor": _icon_angelic_armor,
               "fireball": _icon_fireball,
               "lightning_bolt": _icon_lightning, "frigid_wave": _icon_frost,
               "dimensional_warp": _icon_warp, "windfall": _icon_windfall,
               "flash_step": _icon_flash_step, "intense_focus": _icon_intense_focus,
               "shinjumonjigiri": _icon_shinjumonjigiri, "ultimate_parry": _icon_ultimate_parry,
               "vanish": _icon_vanish, "debilitating_bomb": _icon_bomb, "dark_night": _icon_dark_night,
               "assassinate": _icon_assassinate}
SHINJU_COLOR = (170, 215, 255)      # Shinjumonjigiri's cone, aim line and blade
# Skills aimed with a held channel, fired by the attack button
AIMED_SKILLS = ("judgement_bolt", "fireball", "lightning_bolt", "frigid_wave", "dimensional_warp",
                "windfall", "flash_step", "shinjumonjigiri", "debilitating_bomb", "dark_night",
                "assassinate")
# Flash Step (Warrior): its slash, as a weapon (for melee bonuses: Melee and
# Cleaving Boons, Reach Boons, and the rest that count for every weapon)
FLASH_STEP_WEAPON = Weapons.Weapon("flash_step", "Flash Step", "", cooldown=0, speed=0,
                                   damage=SkillTree.FLASH_STEP_DAMAGE, radius=0,
                                   color=Weapons.LONGSWORD_COLOR, kind="sword",
                                   melee=SkillTree.FLASH_STEP_SLASH)
DARK_NIGHT_COLOR = (165, 120, 240)      # Dark Night (Thief): its range band, the marked enemies...
DARK_NIGHT_FLASH = 0.5                  # ...and the dark burst on the one struck (seconds)
# Damage numbers: one pops up over an enemy for each hit the player lands (an
# ailment's ticks in its color), rising and fading. Hits on the same enemy close
# together (a beam's ticks, a shotgun's pellets) add up in one number instead.
DAMAGE_NUMBER_TIME = 0.8        # Seconds each shows
DAMAGE_NUMBER_RISE = 30         # Pixels it rises over that time
DAMAGE_NUMBER_MERGE = 0.25      # A hit this soon after the last on that enemy adds to its number
DAMAGE_NUMBER_BIG = 50          # Numbers this big or more are drawn larger
DAMAGE_NUMBER_COLORS = {"hit": (255, 255, 255), "burn": (255, 150, 60), "poison": (140, 230, 90),
                        "crit": (255, 205, 50)}     # (A critical hit's: gold, with a "!")
ASSASSINATE_COLOR = (235, 85, 115)      # Assassinate (Thief): the marks round the enemies it can strike
WINDFALL_HIGHLIGHT = (255, 205, 70)     # Windfall (Merchant): outline round each enemy it can pay out
WINDFALL_CLICK_SLACK = 12               # Pixels around an enemy a click still counts
ACTIVE_READY_COLOR = (120, 230, 140)
ACTIVE_COOLDOWN_COLOR = (110, 150, 220)
ACTIVE_TEXT_COLOR = (140, 255, 170)     # Floating text when one is used
ACTIVE_ARMED_COLOR = (255, 215, 90)     # An armed skill (Judgement Bolt) in the panel
# Judgement Bolt
BOLT_DAMAGE = SkillTree.JUDGEMENT_BOLT_DAMAGE     # (Kept in SkillTree so its description shows it)
BOLT_WIDTH = 10                 # Pixels: how thin the beam's path is
BOLT_EXECUTE = 0.5              # Non-boss enemies at/below this share of health die
BOLT_FLASH_TIME = 0.35          # The beam stays visible this long
BOLT_COLOR = (255, 225, 120)
BOLT_DIM = (0, 0, 0, 70)        # How much the view dims while it's ready
BOLT_SIGHT_COLOR = (255, 80, 60)
BOLT_HIGHLIGHT = (255, 225, 120)  # Outline drawn around every enemy while it's ready
# Fireball (Scholar)
FIREBALL_SPEED = 650            # Pixels per second along the ground
FIREBALL_ARC = 0.25             # How high it's lobbed: this share of the distance...
FIREBALL_MAX_ARC = 110          # ...up to this many pixels
FIREBALL_SIZE = 9               # Radius of the ball
FIREBALL_BLAST_TIME = 0.45      # The explosion grows and fades over this long
FIREBALL_TARGET_COLOR = (255, 120, 40)
FIREBALL_COLORS = ((200, 50, 20), (245, 120, 30), (255, 190, 70), (255, 245, 210))
BOMB_TARGET_COLOR = (175, 165, 205)    # Debilitating Bomb (Thief): its target...
BOMB_COLORS = ((40, 38, 52), (110, 105, 135), (165, 160, 190), (225, 220, 240))  # ...the bomb, its burst
BOMB_FUSE_COLOR = (255, 215, 110)
FIREBALL_TOXIC_COLORS = ((40, 120, 30), (80, 190, 60), (150, 235, 100), (225, 255, 210))  # Toxic Orb
FIREBALL_TOXIC_TARGET = (110, 220, 90)
# Lightning Bolt (Scholar): Judgement Bolt's path, wider and harder-hitting,
# without the highlighting or the execute
LIGHTNING_WIDTH = 26            # Pixels: how wide the bolt's path is
LIGHTNING_FLASH_TIME = 0.4
LIGHTNING_COLOR = (150, 190, 255)
LIGHTNING_CORE = (240, 245, 255)
LIGHTNING_SIGHT_COLOR = (140, 190, 255)
LIGHTNING_JAG = 14              # Pixels the drawn bolt zigzags to either side
# Frigid Wave (Scholar): a cone of ice sent out from the player
FRIGID_WAVE_TIME = 0.35         # Seconds the wave takes to reach the cone's far edge
FRIGID_WAVE_FADE = 0.2          # ...and to fade there
FRIGID_COLOR = (150, 205, 255)
FRIGID_CORE = (235, 248, 255)
FRIGID_SIGHT_COLOR = (150, 210, 255)
PROPEL_SPEED = 520              # Propelling Wave: pixels/second its thin wave travels
# Dimensional Warp (Scholar)
WARP_COLOR = (190, 130, 255)
WARP_BAD_COLOR = (255, 90, 90)  # The target where there's nowhere to land
WARP_FLASH_TIME = 0.35          # The swirl left where they vanished and appeared
# Awareness (Scholar)
HEALTH_VALUE_COLOR = (250, 250, 250)
HEALTH_VALUE_OUTLINE = (15, 10, 15)
# Sanctified Pulse's ring
PULSE_TIME = 0.4                # Seconds the ring takes to spread out
PULSE_COLORS = {"dark_vestments": (170, 110, 255), "light_vestments": (255, 235, 150)}
POP_TIME = 0.18                 # A bullet destroyed by Destructive Pulse: a quick puff
# Channeling (Prayer of Healing, Sanctified Pulse): a bar over the player's head
CHANNEL_BAR_SIZE = (44, 5)
CHANNEL_BAR_COLOR = (255, 215, 90)
STATUS_ICON_SIZE = 30
STATUS_RING_WIDTH = 4           # The timer ring around a status icon
STUN_ICON_FILE = "status_stun.png"  # Shown over a stunned enemy's head (Staggering Pulse)
# Sprites for the player's status effects in the panel (drawn over the
# round timer); a status without one gets a drawn symbol instead.
STATUS_SPRITES = {"burning": "status_burn.png", "poisoned": "status_poison.png",
                  "electrified": "status_electrified.png", "frozen": "status_frozen.png"}
ENEMY_STATUS_ICON_SIZE = 20         # Pixels tall status icons over enemies are drawn
STUN_ICON_BOB = 2                   # Pixels it bobs up and down
STATUS_STYLE = {                # name -> (label, color)
    "frozen":  ("Frozen", (150, 200, 255)),
    "burning": ("Burning", (255, 130, 50)),
    "poisoned": ("Poisoned", (110, 220, 90)),
    "purging_prayer": ("Purging Prayer", (255, 215, 90)),   # Buffs, shown with the statuses
    "counter_offensive": ("Counter-Offensive", (240, 120, 80)),
    "predictive_counter": ("Predictive Counter", (120, 200, 255)),
    "cant_catch_me": ("Can't Catch Me", (150, 235, 190)),   # (Can't Catch Me, Thief)
    "sixth_sense": ("Sixth Sense", (200, 170, 255)),        # (Sixth Sense, Thief)
    "flow_of_battle": ("Flow of Battle", (140, 220, 170)),
    "combo_step": ("Combo Step", (170, 215, 255)),
    "final_focus": ("Final Focus", (255, 200, 90)),
    "vanish": ("Vanish", (175, 160, 220)),          # (Vanish, Thief)
    "intense_focus": ("Intense Focus", (230, 70, 70)),
    "benediction": ("Benediction", (255, 235, 170)),
    "angelic_armor": ("Angelic Armor", (200, 200, 215)),   # (Its shield: Player.shield)
    "electrified": ("Electrified", (250, 220, 70)),
    "wreathed": ("Wreathed", (255, 240, 185)),
    "enfeebled": ("Enfeebled", (165, 165, 180)),      # (The Plague Doctor's slash)
    "dazzled": ("Dazzled", (235, 238, 245)),          # (The Ninja's pale bullets)
    "haste": ("Haste", (120, 210, 255)),            # (Haste Potion)
    "shield": ("Shield", (240, 200, 90)),           # (Shield Potion)
    "avoidance": ("Avoidance", (170, 240, 200)),    # (Avoidance, Scholar)
    "purifying_vapors": ("Purifying Vapors", (150, 230, 210)),  # (The Bone Mender)
    "distorted": ("Distorted", (190, 110, 255)),    # (The Devourer's void: Player.distorted)
    "miasmic": ("Miasmic", (170, 100, 220)),        # (The Plague Doctor's miasma: Player.miasmic)
}

# --- Pause menu ---------------------------------------------------------------- #
PAUSE_SHADE = (0, 0, 0, 170)    # Darkens the game behind the menu
PAUSE_BG = (24, 24, 34)
PAUSE_BORDER = (90, 86, 116)
PAUSE_MARGIN = 12               # Gap between the main (room) panel's edges and the menu
BUTTON_SIZE = (200, 50)
PAUSE_BUTTON_LABELS = {"resume": "Resume", "menu": "Main Menu", "quit": "Quit"}
# The pause menu's tabs (over the right side): the skill tree, and the Boons
# the player has bought (Boons.py). Click one, or press Tab to switch.
PAUSE_TABS = ("skills", "boons", "stats", "quest")     # (Stats: Player.stat_sheet; Quest Items: QuestItems.py)
STAT_HEADING = (240, 205, 110)  # The Stats tab: a section's name...
STAT_GOOD = (140, 225, 140)     # ...a stat with any bonus on it (else it's grey)...
STAT_ROW_GAP = 4                # ...and the space under each stat...
STAT_SECTION_GAP = 10           # ...and under each section
TAB_HEIGHT = 34
TAB_GAP = 8
TAB_BG = (36, 36, 50)
TAB_HOVER = (50, 50, 68)
TAB_ACTIVE = (64, 60, 90)
TAB_TEXT = (235, 235, 245)
BOON_CARD_HEIGHT = 96           # A Boon in the Boons tab: icon, name, count, effect
BOON_CARD_GAP = 12
BOON_ICON = 56
BOON_COUNT_COLOR = (255, 205, 80)
BUTTON_BG = (44, 44, 60)
BUTTON_HOVER = (70, 70, 96)
SKILL_RADIUS = 17              # Half a skill square's width
SKILL_FONT_SIZE = 18           # Skill names and costs in the tree
SKILL_HOLD_TIME = 0.8          # Seconds a click must be held on a skill to unlock it
SKILL_HOLD_COLOR = (150, 255, 180)  # The square fills with this as the hold goes on
QUIT_SOUND_DELAY = 250         # Milliseconds to let the Select sound play before quitting
SKILL_BEND_GAP = 14            # Branches turn this far above the skill they lead to
SKILL_BEND_MIN_STEP = 8        # Stacked branch bars are at least this far apart (however tight the tree)
SKILL_ENTRY_GAP = 12           # Branches into one skill from several come in this far apart
SKILL_BEND_STEP = 14           # When branches from different skills would run
                               # along the same line, they're stacked this far apart
SKILL_ROW_GAP = 130            # Most pixels between tiers of the tree
SKILL_COL_GAP = 200            # Most pixels between columns of the tree
# Each kind of skill has its own shape: passive square, active circle,
# aura hexagon, upgrade diamond (see SkillTree.Skill.kind)
SKILL_KIND_NAMES = {"passive": "Passive", "active": "Active", "aura": "Aura",
                    "upgrade": "Upgrade", "split": "Split"}
SPLIT_SLASH_COLOR = (230, 230, 240)    # The slash through a split pair
SKILL_LABEL_WIDTH = 70          # Skill names wider than this wrap onto two lines
SKILL_COLORS = {                # Node fill, by status (see SkillTree.status)
    "unlocked":     (215, 175, 60),
    "available":    (60, 150, 95),
    "unaffordable": (70, 70, 92),
    "locked":       (38, 38, 50),
    "excluded":     (30, 26, 30),       # The other half of a split was taken
}
SKILL_LINK_ON = (215, 175, 60)  # Branch between two unlocked skills
SKILL_LINK_OPEN = (120, 120, 150)   # Branch whose first skill is unlocked
SKILL_LINK_OFF = (55, 55, 70)
SKILL_POINTS_COLOR = (120, 220, 255)

# --- Debug -------------------------------------------------------------------- #
# DEBUG: the F-key debug tools (F1-F12; see the docstring) and the DEBUG_*
# start options work only while this is True. It's off in the built .exe
# (PyInstaller sets sys.frozen), and on when run from source; the
# PETITION_DEBUG environment variable ("1" or "0") overrides either.
DEBUG = os.environ.get("PETITION_DEBUG", "0" if getattr(sys, "frozen", False) else "1") == "1"
# The bosses F3's boss menu lists (sorted there by tier): (boss id, the
# biome of the floor it's fought on; see Biome.TRACK_BIOMES). Each id has
# its boss-test layout in Dungeon.BOSS_ONLY_LAYOUTS.
DEBUG_BOSS_TESTS = [
    ("angel", "Castle"),
    ("sail", "Hell"),
    ("guardian", "Graveyard"),
    ("lucian", "Library"),
    ("ridico", "Crossroads"),
    ("scourge", "Sea"),
    ("devourer", "Heaven"),
    ("plague_doctor", "Lab"),
    ("glitch_double", "???"),
]
# True: every game (and every retry) is a boss-test dungeon, as with F3,
# for the first of DEBUG_BOSS_TESTS (the angel).
DEBUG_BOSS_TEST = False
# The level F4 (and DEBUG_START_AT_LEVEL) puts the player at, with a skill
# point for each level
DEBUG_LEVEL = 99
DEBUG_GOLD = 10000              # F8 gives the player this much gold
# The main menu's music: its intro once, then the loop (split at the loop
# point: a 6.504 s intro, then a 77.219 s loop)
MENU_TRACK = Assets.menu_theme("Look Outside - The Window.wav")
MENU_TRACK_INTRO = Assets.menu_theme("Look Outside - The Window (Intro).wav")
# The victory screen (after the last floor)
VICTORY_TIME = 10.0             # Seconds it shows before going back to the title...
VICTORY_SKIP_AFTER = 1.5        # ...though after this long any key or click does it
VICTORY_FADE = 1.2              # Seconds it takes to fade in
VICTORY_BG = (8, 6, 12)
VICTORY_COLOR = (255, 215, 110)
# True: every new player (a new run, or a retry) starts at DEBUG_LEVEL (debug)
DEBUG_START_AT_LEVEL = False

# --- Bosses and minibosses -------------------------------------------------- #
BOSS_INTRO_TIME = 3.0           # Seconds of warning (player frozen, bar filling)
# The WARNING banner shown during the boss intro (sprites warning_w.png,
# warning_a.png ... and warning_bar.png in assets/Sprites). Times are seconds
# into the intro:
#   the letters fade in one at a time, left to right (W first)...
#   ...while the bar grows out from the middle of the word to its ends;
#   then the boss's name fades in under the bar. After a pause the letters
#   fade out left to right too (W first), the bar
#   shrinks back to the middle, and the name glides down to its place above
#   the health bar, where it stays for the fight.
WARNING_WORD = "WARNING"
WARNING_SCALE = 2               # Sprite pixels -> screen pixels
WARNING_LETTER_GAP = 5          # Sprite pixels between letters
WARNING_BAR_GAP = 6             # Sprite pixels between the letters and the bar
WARNING_CENTER_Y = 290          # Screen y the letters are centered on
WARNING_LETTER_STAGGER = 0.13   # Between one letter starting to appear and the next
WARNING_FADE = 0.25             # How long a letter takes to fade in or out
WARNING_BAR_START = 0.3         # The bar starts growing...
WARNING_BAR_TIME = 0.8          # ...and takes this long to reach both ends
WARNING_NAME_FADE = 0.3         # The name fades in under the full bar
WARNING_OUTRO = 0.85            # The last this-many seconds: letters leave, bar
                                # shrinks, name moves down to the health bar
WARNING_OUT_STAGGER = 0.1       # Between one letter starting to leave and the next
WARNING_NAME_SCALE = 1.6        # The name is drawn this much bigger under the bar
# Miniboss/boss kind -> (intro track, looping track). The intro starts with
# the warning and plays once; when it ends the looping track takes over.
# With no intro track, the music stops for the warning and the looping track
# starts when the fight does.
BOSS_TRACKS = {
    "knight": (None,
               Assets.boss_theme("Iconoclasts - Duel.wav")),
    "sea":    (None, Assets.boss_theme("Look Outside - Run Away.wav")),
    # Outside the Window: the song split at its loop point (4.003 s in; the
    # loop is 91.892 s long), so the intro plays once and the rest loops
    "angel":  (Assets.boss_theme("Look Outside - Outside The Window (Intro).wav"),
               Assets.boss_theme("Look Outside - Outside The Window.wav")),
    "comatus": (None, Assets.boss_theme("Look Outside - Comatus.wav")),
    # Sail, the Fallen: the song split at its loop point (12.499 s in; the
    # loop is 95.876 s long), so the intro plays once and the rest loops
    "sail":   (Assets.boss_theme("Octopath Traveler CotC - Sail, the Fallen (Intro).wav"),
               Assets.boss_theme("Octopath Traveler CotC - Sail, the Fallen.wav")),
}
# Sakuya (the Maid's room): Night of Nights, split at its loop point (26.75 s
# in; the loop is 117.333 s long), so the intro plays once and the rest loops
BOSS_TRACKS["sakuya"] = (Assets.boss_theme("Touhou - Night of Nights (Intro).wav"),
                         Assets.boss_theme("Touhou - Night of Nights.wav"))
# The Cursed Soul (the Saint's Memorial, the Graveyard): Look Outside - Aberrations
BOSS_TRACKS["cursed_soul"] = (None, Assets.boss_theme("Look Outside - Aberrations.wav"))
# Sakuya's rematch: NIGHT OF NIGHTS (no exact repeat in it: its 26.2 s intro, then looped from the hit
# its main section comes in on, 26.220 s, to the hit on its last phrase, 285.005 s; a 258.785 s loop).
# (Named "Rematch": "Touhou - NIGHT OF NIGHTS.wav" would be the first fight's file on Windows)
BOSS_TRACKS["sakuya_rematch"] = (Assets.boss_theme("Touhou - NIGHT OF NIGHTS (Rematch Intro).wav"),
                                 Assets.boss_theme("Touhou - NIGHT OF NIGHTS (Rematch).wav"))
# The Maid's room: her circle of cutting lines (Main.update_maid_event)
MAID_PAUSE = 0.8                # Seconds after she vanishes before the lines start
MAID_LINE_COUNT = 40            # Lines in the circle...
MAID_LINE_GAP = 0.035           # ...one appearing this often...
MAID_LINE_GROW = 0.1            # ...each drawing itself from wall to wall over this long
MAID_LINE_WAIT = 1.0            # Seconds after the last appears before the first is cut...
MAID_CUT_GAP = 0.045            # ...then one cut after another, this far apart
MAID_CUT_FLASH = 0.3            # How long a cut's flash lasts
MAID_LINE_HIT_WIDTH = 18        # Pixels across that a cut hurts
MAID_LINE_DAMAGE = 10
MAID_LINE_COLOR = (230, 40, 40)
MAID_DEFEAT_PAGES = ["Haah... Now that was a proper stretch of the legs.",
                     "Thank you. I haven't had a chance to move like that in ages, and I feel "
                     "ten years younger for it.",
                     "Here, take this. Consider it a tip for indulging a tired maid. Now, if "
                     "you'll excuse me... these floors won't sweep themselves."]
MAID_REWARD = "flowering_knife"     # What she gives once she's beaten...
MAID_REMATCH_REWARD = "blossom_knife"   # ...and what it becomes once she's beaten again
MAID_REMATCH_DEFEAT_PAGES = ["Haah... haah... Splendid. Truly splendid. You've grown sharper still.",
                             "Here, let me see that knife of mine for a moment...",
                             "There. It's in full bloom now, just like you. Until next time... "
                             "and do mind the floors on your way out."]
MAID_RETURN_PAGES = ["Well, well. Still standing? I'm impressed.",
                     "That was only stretching my legs. Now... the real break begins."]
# The Guardian of the Tainted Flame: The Dreadwrought Ones, split at its loop
# point (32.502 s in; the loop is 144.000 s long)
BOSS_TRACKS["guardian"] = (
    Assets.boss_theme("Octopath Traveler CotC - The Dreadwrought Ones (Intro).wav"),
    Assets.boss_theme("Octopath Traveler CotC - The Dreadwrought Ones.wav"))
# ...and its second phase, Ceraphina, Sealed Saint: The Dreadwrought One
# -Salvation-, split at its loop point (46.504 s in; the loop is 183.000 s long)
BOSS_TRACKS["ceraphina"] = (
    Assets.boss_theme("Octopath Traveler CotC - The Dreadwrought One -Salvation- (Intro).wav"),
    Assets.boss_theme("Octopath Traveler CotC - The Dreadwrought One -Salvation-.wav"))
# Before that, the song's opening plays under her dialogue: its first
# 11.745 s, then the part after that looping (36.000 s; the song itself plays
# it twice) for as long as she talks. Once the dialogue's over it fades out
# quickly (CERAPHINA_FADE) into the 6.386 s where the song breaks out of that
# loop (72.751-79.136 s), then the intro and the theme's loop follow on
# (see begin_ceraphina and update_ceraphina_music)
CERAPHINA_PRELUDE_INTRO = Assets.boss_theme(
    "Octopath Traveler CotC - The Dreadwrought One -Salvation- (Prelude Intro).wav")
CERAPHINA_PRELUDE = Assets.boss_theme(
    "Octopath Traveler CotC - The Dreadwrought One -Salvation- (Prelude).wav")
CERAPHINA_TRANSITION = Assets.boss_theme(
    "Octopath Traveler CotC - The Dreadwrought One -Salvation- (Transition).wav")
CERAPHINA_FADE = 0.35           # Seconds the prelude's loop fades out over...
CERAPHINA_FADE_IN = 0.12        # ...and the transition fades in over
# The Guardian's defeat (see update_guardian_end): the music fades and the
# camera glides to it ("pan"); light shines out of its chest for
# GUARDIAN_LIGHT_TIME ("light"); it explodes as the screen goes white
# ("white", GUARDIAN_WHITE_IN), stays white ("hold") and fades back ("fade")
# with Ceraphina floating where it stood; GUARDIAN_TALK_DELAY later she
# speaks (CERAPHINA_PAGES), then her fight begins (the warning, her theme).
GUARDIAN_FADE_MUSIC = 1.5
GUARDIAN_LIGHT_TIME = 2.6
GUARDIAN_WHITE_IN = 0.45
GUARDIAN_WHITE_HOLD = 0.5
GUARDIAN_WHITE_OUT = 1.4
GUARDIAN_TALK_DELAY = 0.7
CERAPHINA_PAGES = [
    "...The flame is quenched at last. That husk was my cage, and its fire was my seal.",
    "You have my thanks, wanderer. Yet salvation is never a gift freely given.",
    "Show me that the one who broke my seal is worthy of the light beyond it.",
]
WREATHED_GLOW_COLOR = (255, 238, 180)   # The light around a wreathed player
# Sail's phase 2 (see SailBoss): his theme fades out as he pauses and roars,
# and this one starts as he transforms (the screen at its whitest)
SAIL_PHASE2_TRACK = Assets.boss_theme("Octopath Traveler - Those Who Inherit the Black Flame.wav")
# His true form's theme, split at its loop point (7.248 s in; the loop is
# 225.877 s long): the intro plays under the warning, then the rest loops
BOSS_TRACKS["sail_true"] = (Assets.boss_theme("Octopath Traveler 0 - Returning All to Nil (Intro).wav"),
                            Assets.boss_theme("Octopath Traveler 0 - Returning All to Nil.wav"))
# Lucian (the Library's boss; see Enemy.LucianBoss). Walking into his room
# fades the music out (BOSS_ROOM_FADE_TIME); then the camera glides to him in
# the middle of the room and he speaks, Facing One's Past playing under it
# (its first 8.447 s, then the 29.280 s after that looping). Once he's done
# it fades out quickly (LUCIAN_FADE) into the song's last part, where it
# turns (from 1:04.47; LUCIAN_TRANSITION), and a black swipe crosses the
# screen (LUCIAN_SWIPE_TIME, with the Encounter Event sound): halfway, with
# the screen dark, he takes his true form; as it clears, the warning plays
# (the usual boss intro, BOSS_INTRO_TIME) and then the fight begins.
# Critical Clash 2 follows the transition the moment its last chord starts to
# ring out (its first 38.869 s, then the 166.829 s after that looping): the
# transition's music stops there (5.92 s in) and its reverb plays on as a
# sound over the new track (LUCIAN_TRANSITION_TAIL; see handle_events).
LUCIAN_PRELUDE_INTRO = Assets.boss_theme("Facing One's Past (Intro).wav")
LUCIAN_PRELUDE = Assets.boss_theme("Facing One's Past.wav")
LUCIAN_TRANSITION = Assets.boss_theme("Facing One's Past (Transition).wav")
LUCIAN_TRANSITION_TAIL = Assets.boss_theme("Facing One's Past (Transition Tail).wav")
BOSS_TRACKS["lucian"] = (Assets.boss_theme("Critical Clash 2 (Intro).wav"),
                         Assets.boss_theme("Critical Clash 2.wav"))
LUCIAN_FADE = 0.35              # Seconds the prelude's loop fades out over...
LUCIAN_FADE_IN = 0.12           # ...and the transition fades in over
LUCIAN_SWIPE_TIME = 1.4         # Seconds the swipe takes: covering the screen, then clearing
LUCIAN_SWIPE_SLANT = 180        # Pixels its edge leans over the height of the screen
LUCIAN_SWIPE_EDGE = (120, 70, 160)  # A thin glow along its moving edge
# Lucian's defeat (see Enemy.LucianBoss and start_lucian_defeat): everything
# freezes, the music fades (LUCIAN_END_MUSIC_FADE) and the camera glides to him;
# he explodes and shakes (LucianBoss.DEFEAT_TIME) and the screen fades to white
# (LUCIAN_END_WHITE_OUT). Behind it he's put back in his small form, kneeling
# LUCIAN_END_OFFSET tiles to one side of the middle of the room (where the
# portal will open): the side away from the door the player came in by if
# that was the west or east one, else either. It stays white a moment
# (LUCIAN_END_WHITE_HOLD), fades back (LUCIAN_END_FADE_IN) with the camera on
# the player, and LUCIAN_END_PAUSE later glides to him; he says his last
# (LUCIAN_PARTING_PAGES), collapses forward, the portal opens (his gold beside
# it) and the camera glides back to the player.
LUCIAN_END_MUSIC_FADE = 2.5
LUCIAN_END_WHITE_OUT = 1.0
LUCIAN_END_WHITE_HOLD = 0.6
LUCIAN_END_FADE_IN = 1.2
LUCIAN_END_PAUSE = 0.6
LUCIAN_END_OFFSET = 4
LUCIAN_PARTING_PAGES = [
    "...So this is how my story ends. Not with a final word, but with a page left turned.",
    "Go on, then. Beyond that portal waits a chapter I was never permitted to read.",
    "Write it well, seeker. I would hate for my ending to be wasted on a dull sequel.",
]
# The Plague Doctor (the Lab's boss; see Enemy.PlagueDoctorBoss). Walking into
# his laboratory fades the music out and, after the usual wait, the camera
# glides to him before his great vat, his back to the room. Embracing the
# Dreadborn Within starts (its first 33.882 s, looping: the song itself plays
# it twice and a bit) as he mutters to himself (PLAGUE_MUSE_PAGES); then he
# turns to the player (PLAGUE_TURN_TIME) and speaks (PLAGUE_PAGES). Once he's
# done it fades out quickly (as Lucian's prelude does: LUCIAN_FADE) into the
# song's last part, where it breaks out of that loop (from 1:20.54;
# PLAGUE_TRANSITION), and the black swipe crosses the screen (as for Lucian):
# at its middle he takes his boss form, and as it clears the warning plays and
# the fight begins. The Dreadwrought Ones follows the transition (its intro,
# then its loop).
PLAGUE_PRELUDE = Assets.boss_theme("Octopath Traveler CotC - Embracing the Dreadborn Within (Prelude).wav")
PLAGUE_TRANSITION = Assets.boss_theme("Octopath Traveler CotC - Embracing the Dreadborn Within (Transition).wav")
# (Its last 2.47 s are only its last chord's reverb dying away: the boss track
# starts as that chord does, 6.15 s in, and the reverb rings on under it as a
# sound, as Lucian's does: PLAGUE_TRANSITION_TAIL; see handle_events)
PLAGUE_TRANSITION_TAIL = Assets.boss_theme(
    "Octopath Traveler CotC - Embracing the Dreadborn Within (Transition Tail).wav")
BOSS_TRACKS["plague_doctor"] = BOSS_TRACKS["guardian"]     # (The Dreadwrought Ones)
PLAGUE_TURN_TIME = 0.8          # Seconds between his musing and his turning to speak
PLAGUE_MUSE_PAGES = [
    "...Seventeen parts reagent to one of the host. No... no, it curdles again. The blood rejects it.",
    "More of the serum, then. And more patience. Greatness has never once been rushed.",
    "Just a little longer, my dear. You're so very nearly ready.",
]
PLAGUE_PAGES = [
    "...Ah. A patient. I'd hoped it was only the pipes again.",
    "You've come a long way to find me. I suppose that meddlesome woman pointed you here.",
    "I'm afraid you've caught me at an inconvenient time. My grand experiment is not quite concluded.",
    "I need more time. And I'm sure you'll understand... if I take it from you.",
]
LUCIAN_PAGES = [
    "So, another seeker has found the heart of the stacks. Few ever walk this far among my shelves.",
    "Every volume in this hall is a life I have read to its final page. "
    "Yours has been waiting on my desk for some time.",
    "Do not mistake my courtesy for mercy. A story ends when its reader decides it is finished.",
    "Come, then. Let us see whether your last chapter is worth the ink.",
]
# Ridico (the Crossroads' boss; see Enemy.RidicoBoss), waiting near the far
# end of his cliff outcrop. Walking in fades the music out
# (BOSS_ROOM_FADE_TIME); then the camera glides toward him, stopping short
# (RIDICO_WATCH_TILES), the player walks up to face him from the other side of
# it, and he speaks (RIDICO_PAGES) in silence. Once he's done, his theme starts (The
# Dreadwrought Ones: its intro, then its loop) as the black swipe crosses the
# screen (as for Lucian, LUCIAN_SWIPE_TIME): at its middle he becomes Ridico
# the Unchosen; as it clears the warning plays and the fight begins.
# Brought to 0 health (see start_ridico_change), everything freezes, the music
# fades (RIDICO_END_MUSIC_FADE) and the screen fades to white
# (RIDICO_WHITE_OUT) as the camera goes to him. At its whitest he's back in his
# calm form where he stood; it stays white a moment (RIDICO_WHITE_HOLD), fades
# back (RIDICO_FADE_IN), and RIDICO_TALK_DELAY later he speaks again
# (RIDICO_PHASE2_PAGES) as The Dreadwrought One -Salvation- begins (its
# prelude, looping while he talks, as under Ceraphina's dialogue), and the
# Merchant walks on to talk him out of it (RIDICO_MERCHANT_TALK, below). Once
# they're done the prelude fades into the song's transition and on into its intro and
# loop (just as for Ceraphina; update_ceraphina_music), an aura of power
# gathers around him (RIDICO_AURA_TIME), and the swipe crosses the screen
# again: at its middle he becomes Ridico the Trader and the rain turns to a
# downpour; as it clears the Merchant, struck down, says his last; then the
# warning plays, the camera going to the Trader, and his second phase begins.
BOSS_TRACKS["ridico"] = BOSS_TRACKS["guardian"]
# The Aquatic Scourge: Outcast of the Sulphurous Seas (it begins with the
# warning, once the Scourge has dived again), split at its loop point so it
# never reaches the song's fade-out: a 15.000 s intro, then a 161.684 s loop
# (7,130,274 samples: where the song's section repeats)
BOSS_TRACKS["scourge"] = (
    Assets.boss_theme("Calamity Mod - Outcast of the Sulphurous Seas (Intro).wav"),
    Assets.boss_theme("Calamity Mod - Outcast of the Sulphurous Seas.wav"))
BOSS_TRACKS["ridico_trader"] = BOSS_TRACKS["ceraphina"]
# The Devourer of Gods (Heaven's boss; see Enemy.DevourerBoss): Scourge of the
# Universe, from the warning on (once, then looping)
DEVOURER_TRACK = Assets.boss_theme("Calamity Mod - Scourge of The Universe.wav")
BOSS_TRACKS["devourer"] = (DEVOURER_TRACK, DEVOURER_TRACK)
# The ??? floor's boss (the player's glitched double: Enemy.GlitchDouble):
# Last Voyage. The file is one pass of a song that loops end to start, its
# first 3.75 s a fade-in: that plays once (under the warning), then the rest
# loops, its end jumping back to just past the fade (191.726 s; the original
# kept as "(Full)")
BOSS_TRACKS["glitch_double"] = (Assets.boss_theme("Look Outside - Last Voyage (Intro).wav"),
                                Assets.boss_theme("Look Outside - Last Voyage.wav"))
# ...its loop ending where the song's transition begins (165.36 s in: it builds
# from there straight into Honko's Theme). Enraged (GlitchDouble.enrage), the
# music jumps to that transition (the rest of the song, 30.1 s), then Honko's
# Theme: its first pass once, then its second looping (113.684 s each)
GLITCH_ENRAGED_TRANSITION = Assets.boss_theme("Look Outside - Last Voyage (Transition).wav")
GLITCH_ENRAGED_TRACKS = [Assets.boss_theme("Look Outside - Honko's Theme (Intro).wav"),
                         Assets.boss_theme("Look Outside - Honko's Theme.wav")]
# The Devourer's second phase (DevourerBoss.start_shift): Universal Collapse, split where
# its intro breaks into the song proper (7.7997 s: DevourerBoss.INTRO_LENGTH)
DEVOURER_PHASE2_INTRO = Assets.boss_theme("Calamity Mod - UNIVERSAL COLLAPSE (Intro).wav")
DEVOURER_PHASE2_LOOP = Assets.boss_theme("Calamity Mod - UNIVERSAL COLLAPSE (Loop).wav")
# As he breaches in his second form the whole room shatters (start_shatter):
# the floor and walls break into shards (SHATTER_CELL pixels across, two
# triangles each) that fly out from the rift, a wave spreading at
# SHATTER_WAVE pixels/second, spinning and falling away into the void below
# (SHATTER_FALL); the player's left standing over a spatial void (draw_void:
# stars and nebulae), the floor's edge only a faint line (the walls still
# hold them in). The screen shakes (SHATTER_SHAKE) as it goes.
# As the big rift forms (DevourerBoss's "wait", through Universal Collapse's
# intro) the screen shakes violently, harder and harder till he breaches
DEVOURER_RIFT_QUAKE = (10, 20)      # Pixels: as it appears, and by the breach
SHATTER_CELL = 200
SHATTER_ANGLE_STEP = 12             # (A shard's turned image is remade only every this many degrees...
SHATTER_SIZE_STEP = 0.08            #  ...or this much smaller: the rest of the time it's reused)
# In the white flash as he breaches (SHATTER_FLASH: held, then fading) the
# arena grows (ARENA_GROW tiles each side: from 2x2 screens to about 3x3,
# centered where it was) and the view widens (ARENA_ZOOM: it shows that much
# more of the room each way, scaled down to fit the screen) so he can be seen
SHATTER_FLASH = (0.08, 0.45)
ARENA_GROW = (12, 9)                # Tiles added on each side: (left and right, top and bottom)
ARENA_ZOOM = 1.5
SHATTER_WAVE = 1800
SHATTER_FALL = 1.3
SHATTER_SPEED = (180, 520)
SHATTER_SHAKE = (14, 0.7)           # Pixels, easing off over this many seconds
VOID_STARS = 700
VOID_NEBULAE = 16
VOID_EDGE = (170, 120, 255)
VOID_BASE = (6, 3, 16)              # The void's own color (zoomed out, the world's clear here: draw)
# His entrance (start_devourer_summon): after the usual fade and silence, the
# camera glides to the summoning circle in the middle of his room. It crackles
# and sparks (DEVOURER_CRACKLE_TIME), the screen shaking harder and harder
# (up to DEVOURER_SHAKE) as cracks spread across it (DEVOURER_CRACKS of them);
# then it bursts (DEVOURER_BURST_TIME) into a rift in the floor, a swirling
# purple void, which churns a moment (DEVOURER_RIFT_TIME) before he erupts out
# of it. As he bursts out the screen goes white at once, his title and the
# warning over it; it holds (DEVOURER_WHITE_HOLD) and fades through the rest of
# the warning, and the camera glides back to the player as the fight begins.
# Once all of him is out, the rift closes (DEVOURER_RIFT_CLOSE).
DEVOURER_CRACKLE_TIME = 3.2
DEVOURER_BURST_TIME = 0.3
DEVOURER_RIFT_TIME = 0.8
DEVOURER_SHAKE = (1, 8)             # Pixels: as the crackling starts, and by its end...
DEVOURER_BURST_SHAKE = 16           # ...as it bursts...
DEVOURER_RIFT_SHAKE = 9             # ...and as the rift churns and he rises
DEVOURER_CRACKS = 8
DEVOURER_CRACK_GROW = 0.35          # Seconds each crack takes to spread
DEVOURER_WHITE_HOLD = 1.0
DEVOURER_RIFT_CLOSE = 1.5
DEVOURER_CIRCLE_RADIUS = 56         # Pixels: the summoning circle
DEVOURER_RIFT_RADII = (130, 84)     # Pixels: the rift (across, down)
DEVOURER_VIOLET = (190, 110, 255)
# The Plague Doctor's miasma (Enemy.PlagueDoctorBoss: forced every MIASMA_EVERY, 45 s):
# a purple fog over the room's view, drifting (MIASMA_DRIFT_MARGIN pixels
# each way), its alpha (first, more each time, most) thickening with each
# throw; and the Miasmic share of the player's health bar, grayed out
MIASMA_COLOR = (112, 56, 150)
MIASMA_LIGHT = (170, 110, 210)      # (Its billows: lighter...
MIASMA_DARK = (60, 24, 86)          # ...and darker)
MIASMA_ALPHA = (55, 20, 235)
MIASMA_DRIFT_MARGIN = 120
MIASMIC_BAR = (78, 78, 86)
MIASMIC_HATCH = (104, 104, 114)
# As the white fades from the Devourer's entrance, his taunt shows just above
# the boss bar (DEVOURER_TAUNT_TIME, fading in and out), purple-blue with a
# dark outline
DEVOURER_TAUNT ="You are no god... but I shall feast upon your essence regardless!"
DEVOURER_TAUNT_TIME = 6.0
DEVOURER_TAUNT_FADE = (0.5, 1.0)    # Seconds fading in, and out
DEVOURER_TAUNT_COLOR = (130, 120, 255)
DEVOURER_TAUNT_OUTLINE = (14, 8, 34)
DEVOURER_TAUNT_SIZE = 30
# His other lines (DevourerBoss.taunt_cue), shown the same way: entering his
# second form proper (as he breaches), and becoming frenzied (bold, shaking)
DEVOURER_LINES = {"phase2": ("It's not over yet, kid!", False),
                  "frenzy": ("A GOD DOES NOT FEAR DEATH!", True),
                  # His death (DevourerBoss.DEATH_LINES): defiant, then failing
                  "die1": ("I CANNOT DIE!", True),
                  "die2": ("I CANNOT...", False),
                  "die3": ("I...", False)}
DEVOURER_LIFTED = {"frenzy"}        # (Lines shown with the FRENZIED cue's word: lifted clear of it)
# Beaten, he dies to Scourge of the Universe's eulogy (from his defeat on, looping)
DEVOURER_EULOGY = Assets.boss_theme("Calamity Mod - Scourge of The Universe (Eulogy for The Ego).wav")
DEVOURER_LINE_RAISE = 58            # Pixels the frenzied line sits higher: over the FRENZIED cue's word
DEVOURER_LINE_SHAKE = 3             # Pixels the frenzied line shakes by
DEVOURER_PINK = (255, 150, 230)
# As the circle bursts, a player near the middle is shoved back from it
# (DEVOURER_SHOVE_TO tiles out, over the burst), clear of where he wheels
# about the rift (DevourerBoss.INTRO_ORBIT) when the fight begins
DEVOURER_SHOVE_TO = 11
# Through the fight, a faint vignette round the screen's edges tells his
# stance: blue while he chases passively, magenta while aggressive, dark
# purple through his laser grid (each its strongest at the very edge),
# blending from one to the next over DEVOURER_VIGNETTE_BLEND seconds
DEVOURER_VIGNETTES = {"passive": ((70, 120, 255), 70), "aggressive": ((255, 60, 200), 80),
                      "lasers": ((45, 0, 70), 150)}
DEVOURER_VIGNETTE_INNER = 0.55      # (Clear inside this share of the way to the edge)
DEVOURER_VIGNETTE_BLEND = 0.6
RIDICO_PAGES = [
    "Ah! A traveler at the crossroads! Left, right, onward, back... "
    "every road here ends at the edge, you know. I've walked them all.",
    "They call me the Fool of Madness. A fair name! Only a fool stays where "
    "no one chose him, and only a madman keeps smiling about it.",
    "But you, you were chosen, weren't you? I can smell it on you, like rain on a grave.",
    "Let's play a little game, you and I. Win, and the road goes on. "
    "Lose, and you'll keep me company out here forever!",
]
RIDICO_PHASE2_PAGES = [
    "Hah... ha ha! Marvelous! Do you know how long it's been since anyone made me bleed?",
    "Unchosen, they named me, and cast me out onto these cliffs. "
    "But a fool who's lost everything learns to bargain.",
    "So I struck a deal. My name, my face, my last scrap of sense... "
    "traded, every bit of it, for power that answers to no god.",
    "Shall I show you what I bought? Come, the price has already been paid!",
]
RIDICO_END_MUSIC_FADE = 1.2
RIDICO_WHITE_OUT = 1.0
RIDICO_WHITE_HOLD = 0.6
RIDICO_FADE_IN = 1.2
RIDICO_TALK_DELAY = 0.6
RIDICO_AURA_TIME = 2.2
# The intro's camera stops RIDICO_WATCH_TILES short of him (toward the door),
# and the player walks (RIDICO_APPROACH_SPEED of their speed) to the same
# distance on the other side of it: straight across to his row first, then
# along it (the outcrop's middle row is floor all the way along).
RIDICO_WATCH_TILES = 8
RIDICO_APPROACH_SPEED = 0.6
# At the white-out after the first phase, Ridico and the player are put back
# where they stood for his first speech, the camera between them (where the
# intro's stopped), and it stays there until the warning. Partway through his
# second speech the Merchant walks on (Shop.CutsceneMerchant) from just off the
# view on the door's side, stopping just ahead of the player
# (RIDICO_MERCHANT_AHEAD tiles toward Ridico, RIDICO_MERCHANT_DROP pixels lower),
# and they talk (RIDICO_MERCHANT_TALK). Then the aura and the swipe; behind it,
# the Trader, and the Merchant, struck down, kneels as a little more is said
# (RIDICO_MERCHANT_KNEEL_TALK). When that's over the Merchant collapses as the
# warning plays, the camera gliding to the Trader (then back to the player as
# the second phase begins).
RIDICO_MERCHANT_AHEAD = 1.6
RIDICO_MERCHANT_DROP = 18
RIDICO_MERCHANT_TALK = [
    ("merchant", ["Ridico, stop! So the rumors were true. I'd know that laugh anywhere, "
                  "even out here at the end of every road."]),
    ("ridico", ["Well, well! My old partner in coin. Come to watch the fool lose one last hand?"]),
    ("merchant", ["Come to talk you out of it. Whatever deal you've struck, walk away. "
                  "Nobody who sells power like that ever names the real price."]),
    ("ridico", ["Oh, but they did name it, friend. And I always pay my debts.",
                "Stand back. Or don't. Business is business."]),
]
# The Merchant's offer (see Game.offer_contract), and the blue portal the
# Unfulfilled Contract opens on the first tier's last floor, beside the usual
# one (CONTRACT_PORTAL_OFFSETS: the first of these, in tiles, that's floor),
# to the Crossroads (see Game.add_quest_portals)
CONTRACT_OFFER = [
    "Whoa, whoa, hold on a moment, friend! Over a thousand gold, and you didn't haggle once.",
    "You spend just like someone I used to know. A fellow with a ridiculous hat and an even more "
    "ridiculous laugh... It's been a long time.",
    "Truth is, I've a problem I can't settle on my own. An old contract, signed by two traders and "
    "never fulfilled. Would you carry it for me, and see it through?",
]
CONTRACT_ACCEPTED = [
    "Splendid! Here, take it. Keep it safe.",
    "When you leave these first depths behind, it'll show you the way. You'll know it when you see it.",
]
CONTRACT_DECLINED = ["I understand. The offer stands, should you change your mind."]
CONTRACT_PORTAL_OFFSETS = ((3, 0), (-3, 0), (0, 3), (0, -3), (3, 3), (-3, 3), (3, -3), (-3, -3))
CONTRACT_PORTAL_TINT = (110, 170, 255)      # The blue portal: its frames times this...
CONTRACT_PORTAL_GLOW = (0, 30, 70)          # ...plus this
ICON_PORTAL_TINT = (255, 90, 90)            # The Blasphemed Icon's red portal, the same way
ICON_PORTAL_GLOW = (70, 0, 0)
KEY_PORTAL_TINT = (120, 255, 150)           # The Bloodied Key's green portal (out of the second tier;
KEY_PORTAL_GLOW = (10, 70, 24)              # tinted from the frames' brightness: see draw_exit_portal)
QUEST_TRIANGLE = (3.2, 2.6, 2.0)            # Tiles from the middle to each of three portals
                                            # in a triangle (the first that's all floor)
# The Profaned Altar (see SpecialRooms.py and Game.pray_at_altar): one of the
# special rooms the first tier's floors can have (ALTAR_CHANCE above 0; each
# floor gets one or two of those it can have: see Dungeon._choose_specials). Each prayer costs PRAYER_COST of the player's most
# health times how many times they've prayed (it can kill them); the
# PRAYERS_FOR_ICON-th brings the Blasphemed Icon.
ALTAR_CHANCE = 0.6
PRAYER_COST = 0.10
PRAYERS_FOR_ICON = 3
ALTAR_SPEAKER = "Profaned Altar"
ALTAR_PAGES = ["A great altar of dark stone. The bowl before it brims with blood that has not dried.",
               "Something in the silence is waiting for an offering."]
ALTAR_ANSWERED = ["The blood drinks deep of you. The bowl runs dry.",
                  "Somewhere in the dark, something is not yet satisfied."]
ALTAR_GIFT = ["The blood drinks deep of you, and the bowl runs dry.",
              "Something lies at the bottom of it: a small icon, gilded and cracked. A saint long "
              "thought dead looks out from it, smeared with blood.",
              "You take the Blasphemed Icon."]
ALTAR_SILENT = ["The blood drinks deep of you. The bowl runs dry.",
                "Nothing more answers."]
# A grave (see SpecialRooms.Grave and Game.dig_grave)
GRAVE_SPEAKER = "Grave"
GRAVE_PAGES = ["An old grave, its name long worn away. The earth over it is loose."]
GRAVE_RISE_COLOR = (220, 70, 70)
# The Slot Machine (see SpecialRooms.SlotMachine and Game.use_slot_machine)
SLOT_SPEAKER = "Slot Machine"
BOUNTY_TEXT_COLOR = (235, 80, 80)       # "Bounty: N left" over a fallen Junior Witch
SLOT_NOTHING_COLOR = (170, 170, 180)

# Ridico's defeat (as the Trader; see start_ridico_finale): everything freezes,
# the music fades and the camera glides to him; he explodes and shakes
# (RidicoBoss.DEFEAT_TIME) and the screen fades to white (RIDICO_FINALE_WHITE).
# Behind it he's gone, the player's back where they stood for his speeches,
# the Merchant kneeling just ahead of them, the camera between where they
# stand and where Ridico stood. It stays white (RIDICO_FINALE_HOLD), fades back
# (RIDICO_FINALE_FADE), and RIDICO_FINALE_PAUSE later the Merchant speaks
# (RIDICO_MERCHANT_AFTER). Then he gets up, walks on a little toward where
# Ridico stood (RIDICO_MERCHANT_STEP tiles), turns back to the player and
# thanks them (RIDICO_MERCHANT_THANKS); then the portal opens where Ridico
# stood and the camera goes back to the player.
RIDICO_FINALE_WHITE = 1.0
RIDICO_FINALE_HOLD = 0.6
RIDICO_FINALE_FADE = 1.2
RIDICO_FINALE_PAUSE = 0.7
RIDICO_MERCHANT_STEP = 1.5
RIDICO_MERCHANT_TURN = 0.4          # Seconds he stands before turning, and after, before speaking
RIDICO_PORTAL_LINGER = 1.4          # Seconds the camera stays to watch the portal open
RIDICO_MERCHANT_PORTAL_DELAY = 0.6  # Seconds after it opens before the Merchant walks into it
RIDICO_MERCHANT_AFTER = [
    "Ngh... is it over? ...It is. Listen to that. The fool's finally gone quiet.",
    "He was my partner once, you know. Back when the only thing he ever traded was bad jokes for cheap wine.",
]
RIDICO_MERCHANT_THANKS = [
    "Thank you, traveler. You did what I couldn't. He'd have bargained this whole crossroads away, "
    "and every soul who walks it.",
    "The way onward's opening where he stood. Go on. And if you ever pass my stall again... "
    "I'll see that my prices are a little friendlier.",
]
RIDICO_MERCHANT_KNEEL_TALK = [
    ("merchant", ["Ngh... that power... it isn't yours, Ridico. It's eating you alive..."]),
    ("ridico", ["Silence. The Trader keeps no partners. Only customers."]),
    ("merchant", ["Traveler... don't let him... close the deal..."]),
]

# Sail's true form. Once Demon Lord Sail is beaten, walking to the edge of
# his chasm offers to leap in after him (AbyssEdge). Leaping: the player
# jumps out over the chasm ("jump"), drops into it as the screen fades to
# black ("drop"); then, in the fall arena (Room.generate_fall_arena), the
# screen fades back in as they come down onto the platform ("land"), the
# camera glides to him ("pan"), he roars ("roar") and SAIL_TRUE_ROAR_TIME
# later the warning plays (his theme: BOSS_TRACKS["sail_true"]).
ABYSS_EDGE_REACH = 70           # Pixels from the chasm's edge the offer shows
ABYSS_JUMP_TIME = 0.6           # Seconds of the leap out over the chasm...
ABYSS_JUMP_OUT = 100            # ...this many pixels out past the edge...
ABYSS_JUMP_HEIGHT = 50          # ...this high at its top
ABYSS_DROP_TIME = 1.2           # Seconds dropping as the screen goes black
ABYSS_DROP_DEPTH = 260          # Pixels they drop on screen meanwhile
ABYSS_BLACK_HOLD = 0.5          # Seconds of black before the arena fades in
ABYSS_LAND_TIME = 1.4           # Seconds coming down onto the platform (fading in)
ABYSS_LAND_HEIGHT = 700         # Pixels above the platform they start
SAIL_TRUE_PAN_DELAY = 0.6       # Seconds after landing before the camera glides to him
# His defeat (see SailTrueBoss): everything freezes, the camera glides to him,
# he explodes (SailTrueBoss.DEFEAT_TIME), the screen fades to white, and when it
# fades back in the way on is open: the portal in the middle of the platform,
# with his gold beside it.
SAIL_DEFEAT_WHITE_OUT = 1.0     # Seconds the screen takes to go white...
SAIL_DEFEAT_WHITE_HOLD = 0.5    # ...how long it stays white...
SAIL_DEFEAT_FADE_IN = 1.2       # ...and how long it takes to fade back
SAIL_CAMERA_SHOWING = 0.5       # In his arena the view follows the player, easing toward
                                # the point between them once this share of his body would
                                # show (see Game.fall_camera_target)...
SAIL_CAMERA_EASE = 2.5          # ...that lean catching up at this rate (per second: about
                                # 60% of the way in 0.4 s), so it drifts rather than snaps
SAIL_TRUE_ROAR_TIME = 1.8       # Seconds from his roar to the warning


# The first start room's secret (start_new_run: roll_secret_wall): in
# SECRET_WALL_CHANCE of new runs (every one, at 1.0), the middle of one of its
# walls with no door (one with nothing beyond it) offers an unexplained "Interact". Pressed SECRET_WALL_PRESSES times, a
# door opens there onto a room with a black portal: the ??? floor (Biome.VOID_BIOME),
# floor -1. Leaving the start room before then, it's gone for good.
SECRET_WALL_CHANCE = 1.00       # Chance (0-1) a new run's start room has it
SECRET_WALL_PRESSES = 10
SECRET_WALL_REACH = 46          # Pixels from the wall's middle the player must be
SECRET_GLITCH_TIME = 0.3        # Seconds the wall glitches after each press
LOOP_FLASH_TIME = 0.35          # Seconds the screen flickers dark as the Endless Crossing loops
MUSIC_GLITCH_TIME = 0.9         # As the door opens, the music skips and stutters this long...
MUSIC_GLITCH_STEP = 0.07        # ...jumping back (or on) every this many seconds...
MUSIC_GLITCH_JUMP = (-0.35, 0.12)   # ...by this much (seconds; random)...
                                # ...then cuts out: silent until the player leaves the start
                                # room for the run itself (resume_cut_music), or for good
                                # if they go through the black portal


# Beating the ??? floor's glitched double (Enemy.GlitchDouble) ends the game: it
# glitches apart (its DEATH_GLITCH_TIME, the music skipping faster and faster:
# CRASH_STUTTER_STEP), then the game freezes on that frame for CRASH_FREEZE_TIME
# (the music buzzing on one scrap of itself for CRASH_BUZZ_TIME, then silence),
# and "crashes": an error box, then an uncaught NihilityCrash closes it. The
# moment it's beaten, the win is kept in the profile ("nihility_pending") and
# the run's save is deleted. The next new run has no secret wall; the Shard of
# Nihility (Weapons) lies in its start room instead, NIHILITY_SPOT tiles from
# where the player starts (place_nihility).
CRASH_STUTTER_STEP = (0.3, 0.04)    # Seconds between skips as it starts coming apart -> at the end
CRASH_FREEZE_TIME = 2.6
CRASH_BUZZ_TIME = 0.9
CRASH_BUZZ_STEP = 0.035
NIHILITY_SPOT = (0, -2)


class NihilityCrash(RuntimeError):
    """The error the game "crashes" with once the glitched double is beaten
    (on purpose: Game.crash_out)."""


class SecretWall:
    """The start room's secret spot in a wall (see SECRET_WALL_CHANCE): it
    just says "Interact"."""

    INTERACT_RANGE = SECRET_WALL_REACH
    INTERACT_PROMPT = "Interact"

    def __init__(self, game, secret):
        self.game = game
        self.secret = secret

    def interact_point(self):
        return self.secret["point"]

    def prompt_anchor(self):
        player = self.game.player
        return player.hitbox.centerx, player.rect.top - 10

    def interact(self, game):
        game.press_secret_wall()
        return None


class AbyssEdge:
    """The edge of Demon Lord Sail's chasm, once he's beaten (see
    Interact.py): within ABYSS_EDGE_REACH of it, E offers to leap in after
    him and face his true form."""

    INTERACT_RANGE = ABYSS_EDGE_REACH
    INTERACT_PROMPT = "Leap into the abyss"
    INTERACT_DETAIL = "Challenge Sail's true form"

    def __init__(self, room, player):
        self.room = room
        self.player = player

    def edge_x(self, y):
        """Where the chasm starts (pixels) in the tile row at height `y`."""
        row = max(1, min(self.room.rows - 2, int(y // Room.TILE_SIZE)))
        cols = [c for c in range(self.room.cols) if self.room.tile(c, row) == Room.VOID]
        if not cols:
            return None
        if self.room.chasm_side == "east":
            return min(cols) * Room.TILE_SIZE
        return (max(cols) + 1) * Room.TILE_SIZE

    def interact_point(self):
        y = self.player.hitbox.centery
        x = self.edge_x(y)
        return (x, y) if x is not None else (-10 ** 6, -10 ** 6)

    def prompt_anchor(self):
        return self.player.hitbox.centerx, self.player.rect.top - 10

    def interact(self, game):
        def answered(choice):
            if choice == 0:
                game.start_abyss_fall()
        return Dialogue.Dialogue(
            "The Abyss",
            ["Far below, something stirs in the dark. Sail is not finished.",
             "Leap into the abyss and face his true form?"],
            choices=["Leap in", "Not yet"], on_close=answered)

# The boss room (Castle): walking in locks the door and fades the music
# out; after BOSS_ROOM_WAIT_TIME of silence the camera glides to the middle
# of the room and the boss comes down (then the usual warning and bar).
BOSS_ROOM_FADE_TIME = 3.0       # Seconds the music takes to fade out
PLAYER_SHADOW = 38                  # Pixels across the small shadow under the player
HEAL_TEXT_COLOR = (130, 230, 150)    # The Bone Mender's services: what they gave
ARENA_TEXT_COLOR = (255, 150, 70)   # "Wave 2/3", "Arena cleared!"
ARENA_MARK_COLOR = (255, 110, 50)   # The glow where a wave's enemies are about to appear
# The merchant's room has its own music: walking in fades the biome's
# track out, then the shop theme fades in; walking out does the reverse
# (the biome's track picks up where it left off).
SHOP_MUSIC =os.path.join(Assets.MUSIC_DIR, "Other Themes", "Guardian Tales - Shop.wav")
# While Sail fights at the player's side (Allies.SailAlly): this, in the
# biome's track's place (its intro once first), until he's gone; the shop's
# (and an Arena's) still takes over in their rooms
ALLY_MUSIC = os.path.join(Assets.MUSIC_DIR, "Other Themes", "DMC5 - Devil Trigger.wav")
ALLY_MUSIC_INTRO = os.path.join(Assets.MUSIC_DIR, "Other Themes", "DMC5 - Devil Trigger (Intro).wav")
# An enemy (not a boss) fights an ally instead of the player when the ally's
# this many tiles nearer it than the player is (Main.choose_enemy_target)
ALLY_AGGRO_TILES = 3
MUSIC_FADE_OUT_TIME = 2.0       # Seconds the old track takes to fade out...
MUSIC_FADE_IN_TIME = 2.0        # ...then the new one takes to fade in
BOSS_ROOM_WAIT_TIME = 2.5       # Seconds of silence after the boss room's fade-out
# Demon Lord Sail's room (Hell) goes the same way, but the camera
# glides to the middle of the chasm, where he rises (see SailBoss), then
# follows him as he glides out over the floor and roars; SAIL_ROAR_TIME
# later the warning plays.
SAIL_ROAR_TIME = 1.8
CAMERA_PAN_SPEED = 450          # Pixels/second the camera glides at
# The Aquatic Scourge's room (see update_boss_room): the music fades as the
# player comes in; once they set foot on the island everything freezes and
# the bridge behind them falls into the water, a column of planks at a time
# from the island's end (SCOURGE_COLLAPSE_GAP apart, each sinking over
# SCOURGE_SINK_TIME); SCOURGE_COLLAPSE_HOLD later the camera glides out over
# the water to where the Scourge breaches (SCOURGE_BREACH_ANGLE round the
# island from the side across from the door, radians), and follows it.
SCOURGE_COLLAPSE_GAP = 0.11
SCOURGE_SINK_TIME = 0.45
SCOURGE_COLLAPSE_HOLD = 0.5
SCOURGE_BREACH_ANGLE = -0.5
# The floor is one world (Dungeon.layout_world): each room sits where its
# doors meet its neighbors'. The camera stays locked to the room the player
# is in; walking through a door, play pauses while the camera slides across
# the world to the next room's view (ROOM_SLIDE_TIME, easing in and out) and
# the player walks across the doorway with it. See start_room_slide.
ROOM_SLIDE_TIME = 0.5           # Seconds
# Doors lock behind the player: open until they're all the way into the room,
# then the bars slide shut from both sides of each doorway (DOOR_CLOSE_TIME,
# speeding up) and clank, flashing bright for DOOR_FLASH_TIME. See update_doors.
DOOR_CLOSE_TIME = 0.35          # Seconds
DOOR_FLASH_TIME = 0.25          # Seconds
DOOR_OPEN_TIME = 0.45           # Seconds the bars take to slide back open once the room's cleared
MINIBOSS_TRIGGER_TILES = 9      # Ambush when the player gets this close to the
                                # far door of the bridge, the first time
MINIBOSS_SPAWN_TILES = 4        # It lands this far in front of the far door
SEA_TRIGGER_TILES = 4           # The Scourge of the Sea rises when the player
                                # gets this close to a way out of the sea room
                                # (any door but the one they came in by)
BOSS_BAR_SIZE = (560, 16)
BOSS_BAR_FILL = (200, 50, 60)
BOSS_BAR_FILL_LOW = (140, 60, 200)  # Purple at/below BOSS_BAR_LOW_HEALTH
BOSS_BAR_LOW_HEALTH = 0.5           # (a boss can set its own: BAR_LOW_HEALTH)
BOSS_BAR_FILL_FINAL = (60, 120, 235)  # Blue at/below a boss's BAR_FINAL_HEALTH, if it has one
# Enraged: whenever a boss's bar moves on to its next stage mid-fight (purple,
# then blue for a boss that has one), a cue in that stage's color: a roar, the
# screen shaking (ENRAGE_SHAKE pixels, easing off over ENRAGE_SHAKE_TIME), rings
# bursting out from the boss, the edges of the view glowing and pulsing, the bar
# flashing white, and "ENRAGED" popping in above the bar (see start_enrage_cue)
ENRAGE_TIME = 1.8               # Seconds the whole cue lasts
ENRAGE_SHAKE = 9
ENRAGE_SHAKE_TIME = 0.5
ENRAGE_RINGS = 2                # Rings bursting out from the boss...
ENRAGE_RING_GAP = 0.18          # ...this many seconds apart...
ENRAGE_RING_TIME = 0.8          # ...each spreading for this long...
ENRAGE_RING_RADIUS = 360        # ...to this many pixels
ENRAGE_GLOW_DEPTH = 110         # Pixels the glow reaches in from the view's edges
ENRAGE_PULSES = 2               # Times the glow pulses
ENRAGE_BAR_FLASH = 0.35         # Seconds the bar flashes white
ENRAGE_TEXT = "ENRAGED"
# Damage on a boss bar: the health just lost shows as a white section at the
# end of the fill. It stays while the boss keeps taking damage; once nothing's
# hit it for BAR_TRAIL_DELAY seconds, it empties out, BAR_TRAIL_DRAIN of the
# bar's length a second.
BAR_TRAIL_COLOR = (245, 245, 245)
BAR_TRAIL_DELAY = 0.6
BAR_TRAIL_DRAIN = 0.8
# The angel's ascension (at a third of its health; see AngelBoss): once it's
# in the middle of the vortex the camera pans to it, it waits, its eyes open
# with a roar, then it rises into the sky, carrying the player up with it,
# the screen fades to white, and they land in the second arena.
ASCEND_AWAKEN_DELAY = 1.2       # Seconds after the camera arrives before its eyes open
ASCEND_ROAR_TIME = 1.4          # Seconds between the roar and it rising
ASCEND_PLAYER_LIFT = 700        # Pixels the player is carried up
ASCEND_FADE = 0.45              # Last share of the rise that fades to white
ASCEND_LAND_TIME = 1.1          # Seconds the player takes to come down in the arena
ASCEND_CAMERA_BELOW = 220       # The camera then sits this far below the hole's middle
# After the angel falls into the vortex: a pause, then a bridge grows from
# the floor in front of the hole out to a platform in its middle, where a
# portal (portal_sheet.png) opens. Stepping in clears the player's statuses
# and readies every skill (all charges back) and the dash, then takes them (keeping
# their level, skills and gold) on into a freshly generated dungeon.
EXIT_BRIDGE_DELAY = 1.5         # Seconds after it's gone before the bridge starts
EXIT_BRIDGE_STEP = 0.08         # Seconds per row of bridge
EXIT_BRIDGE_WIDTH = 4           # Tiles across (the bridge and the platform)
EXIT_PLATFORM_ROWS = 4          # Tiles down: the platform in the middle
EXIT_PORTAL_SHEET = "portal_sheet.png"
EXIT_PORTAL_FRAMES = 4          # Side by side in the sheet
EXIT_PORTAL_FPS = 8
EXIT_PORTAL_SCALE = 2
EXIT_PORTAL_APPEAR = 0.6        # Seconds it takes to open
EXIT_PORTAL_REACH = 28          # Pixels from its middle the player must get to enter
EXIT_FADE_OUT = 0.8             # Seconds the screen takes to fade to white on entering
                                # (at least; longer if the teleport sound is longer,
                                # so it finishes first -- see EXIT_SOUND_TAIL)...
EXIT_SOUND_TAIL = 0.15          # Seconds of white after the teleport sound ends
EXIT_FADE_IN = 0.6              # ...and to fade back in on the new dungeon
BOSS_BAR_BG = (35, 12, 16)
BOSS_NAME_COLOR = (240, 225, 200)
WEAPON_TEXT_COLOR = (240, 225, 160)    # The name that floats up on taking a weapon
HEAT_BAR_SIZE = (40, 6)        # A beam weapon's heat, under the player
HEAT_BAR_BG = (20, 20, 25)
HEAT_BAR_BORDER = (200, 200, 210)
HEAT_BAR_COOL = (255, 200, 80)
WEAPON_ACTIVE_EDGE = (255, 205, 80)     # The weapon in hand's box, in the side panel
LUNGE_FACE_EXTRA = 0.1                  # Seconds a lunging player keeps facing it after the thrust fades
BOW_BAR_COLOR = (180, 200, 230)         # A bow's draw, under the player (like the heat bar)...
BOW_BAR_FULL = (255, 215, 90)           # ...gold and pulsing once fully drawn
BEAM_HOT_COLOR = (255, 70, 50)     # Full heat, and the "OVERHEATED" text
BEAM_TINT_ALPHA = 90               # How strongly an enemy in the laser glows (0-255)
GOLD_TEXT_MERGE_TIME = 0.6     # Coins picked up within this many seconds of the last
                                # add to the same "+gold" text

# Clearing a reward room (a few normal rooms per dungeon, picked by
# Dungeon.py; never a boss or miniboss room) makes a chest appear as close to the middle of the room as it fits, holding gold
# (REWARD_GOLD, random), a random chest weapon REWARD_WEAPON_CHANCE of the
# time, or a consumable (REWARD_CONSUMABLE_CHANCES: each one's chance, out of
# every chest). It never appears on top of the player or anything else lying there.
REWARD_GOLD = (50, 100)
# Clearing a floor (every one) earns a free Boon: on the loading screen
# before the next, BOON_CHOICE_COUNT random Boons to pick one of (see Loading.py)
BOON_CHOICE_COUNT = 3
BOON_CHOICE_ICON = 64
REWARD_WEAPON_CHANCE = 0.10
REWARD_CONSUMABLE_CHANCES = [("healing_potion", 0.10), ("cleansing_potion", 0.05),
                             ("haste_potion", 0.025), ("shield_potion", 0.025)]
REWARD_CLEARANCE = 30           # Pixels kept clear around the player (and other things)

# Each 'E' tile of a layout spawns one enemy, picked at random using these
# weights (higher = more common).
ENEMY_SPAWN_WEIGHTS = [
    (Enemy.BasicEnemy, 5),
    (Enemy.SpreaderEnemy, 3),
    (Enemy.BruteEnemy, 2),
]
# Extra enemy types (and their weights) that join ENEMY_SPAWN_WEIGHTS only in
# these biomes (keyed by Biome name).
BIOME_SPAWN_WEIGHTS = {
    "Sea": [(Enemy.Rusalka, 0.75),      # (About one Sea room in four; never more than one
                                        # a room: Rusalka.MAX_PER_ROOM)
            (Enemy.Sciser, 1.0)],       # (Scisers: the Sea and the Lab)
    # (Battle Maids: the Library and the Castle)
    "Library": [(Enemy.JuniorWitch, 1.5), (Enemy.BattleMaid, 1.2)],   # Junior Witches in the Library (and the Graveyard)
    "Castle": [(Enemy.KnightEnemy, 2), (Enemy.BattleMaid, 1.2),       # Knights only in the Castle...
               (Enemy.Ghost, 1.5)],
    "Crossroads": [(Enemy.KnightEnemy, 2),      # ...and the Crossroads
                   (Enemy.Ninja, 1.5)],         # (Ninjas: the Crossroads and Hell)
    "Graveyard": [(Enemy.Zombie, 4), (Enemy.ArmoredZombie, 0.3),     # (Armored: very rare...
                  (Enemy.JuniorWitch, 1.5), (Enemy.Ghost, 1.5)],    # (Junior Witches: the Library, and here)
    "Hell": [(Enemy.Zombie, 4), (Enemy.ArmoredZombie, 1.2),          # ...less so in Hell)
             (Enemy.Ghost, 1.5), (Enemy.Ninja, 1.2)],
    "Heaven": [(Enemy.HolyKnight, 1.2)],       # Holy Knights
    "Lab": [(Enemy.Sciser, 1.4), (Enemy.Parasite, 1.4)],     # (Parasites: only the Lab)
    "Cave": [(Enemy.Bat, 7), (Enemy.Ghost, 1.5)],   # Bats: only in its dark rooms (Bat.DARK_ONLY), so weighted
                                                    # heavily there (about 4 in 10 of a dark room's enemies)
    # (Ghosts: the Graveyard, the Cave, Hell and the Castle)
}
# The ??? biome: every enemy type of every biome (glitched: Enemy.glitch),
# each at GLITCH_TYPE_WEIGHT beside the basic three; Bats too, dark room or not
GLITCH_TYPE_WEIGHT = 1.2
BIOME_SPAWN_WEIGHTS[Biome.VOID_BIOME] = [
    (t, GLITCH_TYPE_WEIGHT) for t in dict.fromkeys(t for weights in BIOME_SPAWN_WEIGHTS.values() for t, _ in weights)]
# The most of a type one room can spawn in a biome, where it isn't the type's
# own MAX_PER_ROOM (keyed by Biome name, then enemy type)
BIOME_SPAWN_CAPS = {
    "Graveyard": {Enemy.ArmoredZombie: 1},
}


# A new floor is built behind a loading screen (Loading.py) instead of the game
# freezing for a moment (False would build it on the spot, the game freezing meanwhile).
LOADING_SCREENS = True
# What to load ahead (see Game.floor_prewarm_steps) for each boss or miniboss a
# floor can hold (Room.miniboss): its sprites and anything else it loads the
# first time it shows up.
BOSS_PREWARM = {
    "knight": [Enemy.KnightMiniboss._load_sprites],
    "sea": [Enemy.SeaMiniboss._load_frames],
    "angel": [Enemy.AngelBoss.frames, Enemy.PowerOrb.frames, Enemy.ThunderOrbs.frames],
    "comatus": [Enemy.ComatusMiniboss._load_frames, Enemy.ComatusMiniboss.portrait],
    "sail": [lambda: Enemy.SailBoss.frames(Enemy.SailBoss), Enemy.SailBoss.body_box],
    "guardian": [Enemy.GuardianBoss.frames, lambda: Enemy.GuardianBoss.stone_frame("left"),
                 lambda: Enemy.GuardianBoss.stone_frame("right"),
                 Enemy.CeraphinaBoss.frames, Enemy.CeraphinaBoss.portrait],
    "lucian": [Enemy.LucianBoss.calm_frames, Enemy.LucianBoss.frames, Enemy.LucianPortal.frames],
    "ridico": [Enemy.RidicoBoss.fool_frames, Enemy.RidicoBoss.unchosen_frames,
               Enemy.RidicoBoss.trader_frames],
    "scourge": [Enemy.AquaticScourge.frames],
    "devourer": [Enemy.DevourerBoss.frames],
    "plague_doctor": [Enemy.PlagueDoctorBoss.calm_frames, Enemy.PlagueDoctorBoss.frames],
    "glitch_double": [lambda: [Enemy.GlitchDouble.class_frames(c) for c in Enemy.GlitchDouble.NAMES]],
}


def spawn_weights(biome_name):
    """ENEMY_SPAWN_WEIGHTS plus the biome's own extras."""
    return ENEMY_SPAWN_WEIGHTS + BIOME_SPAWN_WEIGHTS.get(biome_name, [])


# --------------------------------------------------------------------------- #
# Game
# --------------------------------------------------------------------------- #
class Game:
    def __init__(self):
        pygame.init()
        Sound.init()
        self.screen = Display.open((SCREEN_WIDTH, SCREEN_HEIGHT), TITLE)     # (Alt+Enter: full screen)
        # The room and everything in it are drawn onto `world` (as big as the
        # current room), and the part the camera sees is copied onto the
        # screen beside the panel. Normal rooms fit exactly; long bridges
        # scroll.
        self.camera = pygame.Rect(0, 0, ROOM_WIDTH, ROOM_HEIGHT)
        self.zoom = 1.0                 # How much more of the room the view shows (the Devourer's
                                        #   grown arena: ARENA_ZOOM); the camera stays screen-sized
        self.world = None
        # Outdoors, characters are drawn on `silhouette_layer` first and
        # turned into silhouettes against the sunset. In dark rooms, attack
        # warnings are drawn on `warning_layer`, then laid over the darkness
        # with the characters cut out so they stay under them.
        self.silhouette_layer = None
        self.warning_layer = None
        self.fit_surfaces((ROOM_WIDTH, ROOM_HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 26)
        self.small_font = pygame.font.Font(None, 22)
        self.weapon_name_font = pygame.font.Font(None, 18)   # (A long weapon name, squeezed into the panel)
        self.skill_font = pygame.font.Font(None, SKILL_FONT_SIZE)
        self.big_font = pygame.font.Font(None, 72)
        self.warning_sprites = self.load_warning_sprites()
        self._skill_icons = {}          # (skill id, size) -> its side-panel icon
        self.panel_boxes = []           # Side panel skill/consumable boxes, for hovering
        self.running = True
        self.show_hitboxes = False
        self.paused = False             # The pause menu is open
        # After the menu closes, holding the left button doesn't fire until
        # it's been let go (so clicking Resume doesn't shoot)
        self.fire_held_back = False
        self.bolt_flashes = []          # Judgement Bolt beams fading: [start, end, time left]
        self.pulses = []                # Sanctified Pulse rings: [center, time left, color, inward, destroys]
        self.pops = []                  # Bullets a Destructive Pulse destroyed: [pos, color, time left]
        self.knife_bursts = []          # Flowering Knife bursts: [where, seconds left]
        self.slashes = []               # A melee weapon's slashes, swinging or fading (Weapons.Slash)
        self.fireballs = []             # Fireballs in the air: {"start", "target", "time", "length"}
        self.bombs = []                 # Debilitating Bombs in the air (the same)...
        self.bomb_bursts = []           # ...and their bursts: [center, seconds left]
        self.bomb_clouds = []           # Lingering Bomb's smoke clouds: [center, seconds left]
        self.dark_night_flashes = []    # Dark Night's bursts: [center, seconds left]
        self.damage_numbers = []        # Damage numbers: {"enemy", "kind", "amount", "pos", "age", "since"}
        self.damage_fonts = (pygame.font.Font(None, 26), pygame.font.Font(None, 34))
        Enemy.damage_listener = self.on_enemy_damaged
        self.lightning_flashes = []     # Lightning Bolts fading: [points, time left]
        self.frost_waves = []           # Frigid Waves spreading: [origin, direction, time, angle, reach]
        self.beam_blades = []           # Shinjumonjigiri's blades in flight (update_beam_blades)
        self.propel_waves = []          # Propelling Waves: {"origin", "direction", "angle", "front", "delay", "struck"}
        self.warp_flashes = []          # Dimensional Warp: [pos, time left, arriving]
        self.blasts = []                # Fireball explosions: [center, time left]
        self.health_value_font = pygame.font.Font(None, 18)    # Awareness
        self.victory_font = pygame.font.Font(None, 110)
        # A skill being held down to unlock: {"id": skill id, "time": seconds held}
        self.skill_hold = None
        self.selected_skill = None      # The skill clicked on: its details show below the tree
        self._detail_fonts = {}         # (Smaller type for long skill details: SKILL_DETAIL_SIZES)
        self.pause_tab = "skills"       # The pause menu's tab showing: see PAUSE_TABS
        self.game_over = False

        # Effects (afterimages) are drawn beneath everything else.
        self.effects = pygame.sprite.Group()
        self.all_sprites = pygame.sprite.Group()
        self.projectiles = pygame.sprite.Group()     # Enemy shots
        self.player_shots = pygame.sprite.Group()
        self.room_enemies = {}          # Dungeon coord -> Group of enemies
        self.room_coins = {}            # Dungeon coord -> Group of gold coins
        # Dungeon coord -> Group of NPCs (e.g. Comatus before his duel): not
        # enemies, so they don't lock the doors; they block the player and
        # can be talked to (see Interact.py)
        self.room_npcs = {}
        # Dungeon coord -> Group of things lying in that room that can be
        # used with E (chests, weapons on the floor; see Pickups.py)
        self.room_objects = {}
        self.room_traps = {}            # Dungeon coord -> the trap room's trap (Traps.py)
        self.shop_ui = None             # The merchant's shop screen while it's open (Shop.py)
        self.boon_menu = None           # The debug Boon menu while it's open (F10): {"selected", "boxes"}
        self.ally = None                # An ally at the player's side (Allies.Ally: Sail, Ophelia, Therion)
        self.departing_allies = []      # Allies sent away (add_ally), walking out of the room
        self.ally_choice = None         # (old, new): two allies at once, the player to pick who goes
        self.weapon_menu = None         # The debug weapon menu while it's open (F6): {"selected", "boxes"...}
        self.boss_menu = None           # The debug boss menu while it's open (F3): {"selected", "boxes"}
        self.biome_menu = None          # The debug biome menu while it's open (F2): {"selected", "boxes"}
        self.dialogue = None            # The conversation open now (Dialogue.py), if any
        self.texts = pygame.sprite.Group()   # Floating "+XP" / "+gold" text
        self.gold_text = None           # The "+gold" text coins add up in (see show_gold_pickup)
        self.beam = None                # A beam weapon's laser this frame: (start, end, enemy hit or None)
        self.beam_tick = 0.0            # Seconds to its next damage tick
        # Its ramp-up on one target (beam_ramp_factor): {"target", "time" (seconds
        # on it), "away" (seconds since it was last on it)}
        self.beam_ramp = {"target": None, "time": 0.0, "away": 0.0}
        self.gold_text_total = 0

        self.dungeon = None
        self.player = None
        self.biome = None
        self.boss = None                # The boss/miniboss being fought, if any
        self.boss_intro = 0.0           # Seconds of boss intro left
        self.maid_event = None          # The Maid's room's test, under way (update_maid_event)
        self.music_name = ""            # The track playing now (tests check it)
        self.shop_music = False         # Is the shop's music playing (or on its way)?
        self.ally_position = None       # Seconds into ALLY_MUSIC it was when the shop's (or an Arena's) took over
        self.arena_fight = None         # The Arena's waves, once its doors have shut (update_arena)
        self.music_switch = None        # {"path", "time", "start"}: a track to fade in once the old fades out
        self.biome_position = 0.0       # Seconds into the biome's track it was when the shop's took over
        self.entry_side = None          # Side the player came into this room by
        # A boss room's lead-in (update_boss_room): None, "fade", "wait",
        # "pan", then the boss's own steps (e.g. Sail's "rise" and "roar",
        # the Scourge's "collapse", "scourge_pan" and "breach", the Devourer's
        # "summon", Lucian's "swipe") and "fight"
        self.boss_room_phase = None
        self.rising_boss = None         # Sail, rising before his fight starts
        self.boss_room_timer = 0.0
        # Camera: where it's held (instead of following the player), and
        # whether it glides there rather than jumping.
        self.camera_hold = None
        self.camera_gliding = False
        self.fall_lean = pygame.math.Vector2()  # Sail's arena: the camera's lean toward him
        self.cutscene = None            # The angel's ascension: {"phase", "timer", "fade"}
        self.fall_scene = None          # Leaping after Sail: {"phase", "timer", "black", ...}
        self.true_defeat = None         # Sail's true form's defeat: {"phase", "t", "white"}
        self.scourge_end = None         # The Aquatic Scourge's defeat: {"phase", "t", "white"}
        self.devourer_scene = None      # The Devourer's entrance: {"phase", "t", "shake", "white", "cracks"...}
        self.devourer_taunt = None      # Seconds his taunt has shown (None: not showing)
        self.devourer_line = (DEVOURER_TAUNT, False)    # ...the line (and whether it's bold and shaking)
        self.devourer_line_lifted = False                   # ...(and lifted over the enrage cue's word)
        self.devourer_line_colors = (DEVOURER_TAUNT_COLOR, DEVOURER_TAUNT_OUTLINE)  # ...and its colors
        self.devourer_vignette = None   # {"from", "to": stance or None, "k": 0-1 of the way}
        self.shatter = None             # The room shattering: {"t", "shards"} (start_shatter)
        self.shove = None               # The burst's shove: (from, to) for the player
        self.minimap = Minimap.Minimap()    # The floor's map, filling in as it's explored
        self.map_open = False           # The full map (M): the game waits while it's open
        self.guardian_end = None        # The Guardian's defeat: {"phase", "t", "white"}
        self.ceraphina_music = None     # Seconds until the transition into her theme starts
        self.lucian_swipe = None        # Lucian's swipe: 0 -> 1 (see begin_lucian_swipe)
        self.enrage = None              # The enrage cue showing: {"t", "color", "boss"}
        self.enrage_boss = None         # The boss whose bar stage is being watched...
        self.enrage_stage = 0           # ...and the stage it's reached (see check_enrage)
        self.enrage_font = pygame.font.Font(None, 64)
        self.bar_boss = None            # The boss the bar's damage section belongs to...
        self.bar_trail = 1.0            # ...where that section ends (share of its health)...
        self.bar_health = 1.0           # ...its health last frame (share)...
        self.bar_wait = 0.0             # ...and seconds until the section starts emptying
        self.lucian_music = None        # Seconds until Lucian's transition starts
        self.lucian_end = None          # His defeat: {"phase", "t", "white"} (start_lucian_defeat)
        self.ridico_end = None          # Ridico's change: {"phase", "t", "white"} (start_ridico_change)
        self.ridico_spot = None         # Where the player walks to in his intro
        self.ridico_merchant = None     # The Merchant, in his second phase's lead-in
        self.ridico_finale = None       # His defeat: {"phase", "t", "white"} (start_ridico_finale)
        self.glitch_crash = None        # The glitched double beaten: {"phase", "t", ...} (start_glitch_crash)
        self.exit = None                # The way on (a portal) out of this floor: {"phase", "timer", "rows", "portal", ...}
        self.white_in = 0.0             # A new dungeon fading in from white (1 -> 0)
        self.slide = None               # Sliding to the next room (see start_room_slide)
        self.door_close = 0.0           # How shut the doors are (0 open -> 1 shut; update_doors)...
        self.door_flash = 0.0           # ...and seconds left of the flash as they clank shut
        self.door_opening = False       # The room's been cleared and they're sliding open
        self.room_edges = []            # Neighbors' walls drawn at a bridge's ends (see edge_strips)
        self.loading_cover = None       # The loading screen's last frame, faded out over the
        self.loading_fade = 0.0         # new floor (1 -> 0; see load_floor)
        self._prewarm_surfaces = {}     # Room size -> a scratch surface (see prewarm_room)
        self.floor_seed = None          # The current floor's random seed (saved with the run)
        self.defeat_handled = False     # The save has been deleted for this defeat
        self.menu = None                # The main menu, while it's showing (see open_main_menu)
        self.victory = None             # The victory screen, once a run is won (see win_run)
        self.rain = None                # Weather over the view (Weather.Rain, Mist, CloudShadows or Embers), if any
        self.open_main_menu()

    # --- Main menu and saved runs -------------------------------------------- #
    def open_main_menu(self):
        """Show the main menu (Menu.py): the game waits behind it, and the
        menu's music plays (MENU_TRACK, after its intro)."""
        self.menu = Menu.MainMenu(TITLE, can_continue=Save.exists())
        if os.path.exists(MENU_TRACK):
            intro = MENU_TRACK_INTRO if os.path.exists(MENU_TRACK_INTRO) else None
            self.play_music(intro or MENU_TRACK, then=MENU_TRACK if intro else None)
        else:
            Sound.stop_music()
            self.show_track(None)

    def run_menu(self, dt):
        """One frame of the main menu: its input, then its picture."""
        for event in pygame.event.get():
            if Display.handle(event):       # (Alt+Enter: full screen)
                continue
            if event.type == Sound.MUSIC_END:
                Sound.music_ended()         # The menu music's intro is done: loop it
                continue
            if DEBUG and event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
                self.debug_toggle_merchant()
                continue
            action = self.menu.handle_event(event)
            if action == "quit":
                self.running = False
                return
            if action == "continue":
                self.continue_run()
                return
            if isinstance(action, tuple) and action[0] == "new_game":
                self.start_new_run(action[1])
                return
        self.menu.update(dt)
        self.menu.draw(self.screen)
        pygame.display.flip()

    # --- Winning ------------------------------------------------------------- #
    def win_run(self):
        """The last floor is done: the run is won. Its save is deleted, and
        the victory screen shows (run_victory) before the title screen."""
        Save.delete()
        Sound.stop_music()
        self.show_track(None)
        self.paused = False
        self.victory = {"time": 0.0, "class": self.player.player_class if self.player else None,
                        "level": self.player.level if self.player else None}
        print(f"Victory! All {Biome.FINAL_FLOOR} floors cleared.")

    def run_victory(self, dt):
        """One frame of the victory screen: it fades in; after a moment any
        key or click (or VICTORY_TIME seconds) goes back to the title."""
        victory = self.victory
        victory["time"] += dt
        for event in pygame.event.get():
            if Display.handle(event):       # (Alt+Enter: full screen)
                continue
            if event.type == pygame.QUIT:
                self.running = False
                return
            if (event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN)
                    and victory["time"] >= VICTORY_SKIP_AFTER):
                victory["time"] = VICTORY_TIME
        if victory["time"] >= VICTORY_TIME:
            self.victory = None
            self.open_main_menu()
            return
        fade = min(1.0, victory["time"] / VICTORY_FADE)
        self.screen.fill(VICTORY_BG)
        title = self.victory_font.render("VICTORY", True, VICTORY_COLOR)
        title.set_alpha(round(255 * fade))
        center = self.screen.get_rect().center
        self.screen.blit(title, title.get_rect(center=(center[0], center[1] - 50)))
        who = f"as the {victory['class']}" if victory["class"] else ""
        lines = [f"All {Biome.FINAL_FLOOR} floors cleared {who}".strip() + "."]
        if victory["level"]:
            lines.append(f"Level {victory['level']}")
        y = center[1] + 10
        for line in lines:
            text = self.font.render(line, True, (230, 225, 210))
            text.set_alpha(round(255 * fade))
            self.screen.blit(text, text.get_rect(center=(center[0], y)))
            y += text.get_height() + 8
        if victory["time"] >= VICTORY_SKIP_AFTER:
            hint = self.small_font.render("Press any key to return to the title", True, PANEL_LABEL)
            self.screen.blit(hint, hint.get_rect(center=(center[0], y + 30)))
        pygame.display.flip()

    def start_new_run(self, player_class):
        """A new run as `player_class`: any saved run is abandoned (its save
        deleted), the first floor begins, and the new run is saved at its
        start."""
        Save.delete()
        self.menu = None
        self.paused = False
        self.new_dungeon(boss_test=False)
        self.player.set_class(player_class)
        if self.take_nihility_pending():
            # The run after the glitched double: no way back to ???, but the Shard
            self.secret_wall = None
            self.place_nihility()
        else:
            self.roll_secret_wall()
        self.save_run()
        print(f"New run: {player_class}.")

    # --- The first start room's secret (the way to ???) ------------------------- #
    def roll_secret_wall(self, chance=None):
        """A new run's start room: SECRET_WALL_CHANCE (or `chance`) that the
        middle of one of its doorless walls hides the way to ??? (one with
        an empty cell beyond it, where the hidden room fits). Returns the
        secret, or None."""
        self.secret_wall = None
        chance = SECRET_WALL_CHANCE if chance is None else chance
        if random.random() >= chance or not Biome.tracks_of(Biome.VOID_BIOME):
            return None
        dungeon = self.dungeon
        start = dungeon.rooms[dungeon.start_coord]
        sides = [side for side in Room.SIDES if side not in start.doors
                 and self.secret_room_origin(side) is not None]
        if not sides:
            return None
        side = random.choice(sides)
        T = Room.TILE_SIZE
        tiles = Room.door_tiles_for(start.cols, start.rows)[side]
        cx = sum(c for c, _ in tiles) / len(tiles) * T + T / 2
        cy = sum(r for _, r in tiles) / len(tiles) * T + T / 2
        inward = {"north": (0, T / 2), "south": (0, -T / 2), "west": (T / 2, 0), "east": (-T / 2, 0)}[side]
        self.secret_wall = {"side": side, "presses": 0, "opened": False, "glitch": 0.0,
                            "point": (cx + inward[0], cy + inward[1])}
        return self.secret_wall

    def secret_room_origin(self, side):
        """Where the hidden room behind the start room's `side` wall would
        go (its origin in the floor's world, as Dungeon.layout_world places
        rooms), or None if that cell's taken or it would overlap a room."""
        dungeon = self.dungeon
        start = dungeon.rooms[dungeon.start_coord]
        coord = dungeon.neighbor_coord(dungeon.start_coord, side)
        if coord in dungeon.rooms or coord in dungeon.extensions or coord in dungeon.bridge_flanks:
            return None
        T = Room.TILE_SIZE
        w, h = start.size               # (The hidden room's the same size as a normal room)
        ox, oy = start.origin
        origin = {"north": (ox, oy - h + T), "south": (ox, oy + h - T),
                  "west": (ox - w + T, oy), "east": (ox + w - T, oy)}[side]
        inner = pygame.Rect(origin, (w, h)).inflate(-2 * T, -2 * T)
        if any(inner.colliderect(room.world_rect) for room in dungeon.rooms.values()):
            return None
        return origin

    def press_secret_wall(self):
        """The secret spot pressed: the wall glitches; the SECRET_WALL_PRESSES-th
        time, it opens."""
        secret = self.secret_wall
        secret["presses"] += 1
        secret["glitch"] = SECRET_GLITCH_TIME
        Sound.play("menu_select")
        if secret["presses"] >= SECRET_WALL_PRESSES:
            self.open_secret_door()

    def open_secret_door(self):
        """A door opens in the start room's secret wall, onto a room with a
        black portal (Room.generate_void_portal_room) that leads to ???."""
        secret = self.secret_wall
        dungeon = self.dungeon
        side = secret["side"]
        origin = self.secret_room_origin(side)
        if origin is None:
            return
        old = dungeon.rooms[dungeon.start_coord]
        start = Room.generate_start_room(old.doors | {side}, palette=old.palette)
        start.origin = old.origin
        dungeon.rooms[dungeon.start_coord] = start
        hidden = Room.generate_void_portal_room({Room.OPPOSITE[side]},
                                                palette=Biome.PALETTES[Biome.VOID_BIOME])
        hidden.origin = origin
        dungeon.rooms[dungeon.neighbor_coord(dungeon.start_coord, side)] = hidden
        secret["opened"] = True
        secret["glitch"] = 1.0
        self.room_edges = self.edge_strips()
        self.prewarm_room(start)
        self.prewarm_room(hidden)
        Sound.play("door_close")
        Sound.play("lucian_teleport")
        self.start_music_glitch()
        print("A door opens where there was none.")

    def start_music_glitch(self):
        """The music skips and stutters (MUSIC_GLITCH_TIME), then cuts out.
        Where it was is kept, to pick up from (resume_cut_music)."""
        track = Sound.current_track()
        position = Sound.music_position() or 0.0
        follow = self.biome.path if (self.biome is not None and track == self.biome.intro) else None
        Sound.clear_follow_up()             # (Nothing starts when the stutter "ends" it)
        self.music_cut = {"track": track, "position": position, "then": follow,
                          "glitch": MUSIC_GLITCH_TIME, "step": 0.0}

    def update_music_glitch(self, dt):
        """The music's stutter as the secret door opens: a skip (and a random
        volume) every MUSIC_GLITCH_STEP, then silence once it's over."""
        cut =getattr(self, "music_cut", None)
        if cut is None or cut["glitch"] <= 0:
            return
        cut["glitch"] -= dt
        if cut["glitch"] <= 0:
            Sound.stop_music()              # Cut out
            self.show_track(None)
            return
        cut["step"] -= dt
        if cut["step"] <= 0:
            cut["step"] += MUSIC_GLITCH_STEP
            Sound.stutter_music(cut["position"] + random.uniform(*MUSIC_GLITCH_JUMP))
            Sound.set_music_level(random.choice((1.0, 0.85, 0.55, 0.3, 0.0)))

    def resume_cut_music(self):
        """Out of the start room into the run itself: the music the door cut
        off comes back, from where it was."""
        cut = getattr(self, "music_cut", None)
        self.music_cut = None
        if cut is None or cut["track"] is None:
            return
        Sound.play_music(cut["track"], then=cut["then"], start=cut["position"], fade_ms=600)
        self.show_track(cut["track"])

    def update_secret_wall(self, dt):
        """Runs down the secret wall's glitch, and the Endless Crossing's
        dark flicker (loop_flash)."""
        self.loop_flash = max(0.0, getattr(self, "loop_flash", 0.0) - dt)     # (The Endless Crossing's)
        secret = getattr(self, "secret_wall", None)
        if secret is not None:
            secret["glitch"] = max(0.0, secret["glitch"] - dt)

    def draw_secret_glitch(self, world):
        """The secret wall glitching, just after a press (and as it opens)."""
        secret = getattr(self, "secret_wall", None)
        if (secret is None or secret["glitch"] <= 0
                or self.dungeon.current_coord != self.dungeon.start_coord):
            return
        T = Room.TILE_SIZE
        x, y = secret["point"]
        rng = random.Random(pygame.time.get_ticks() // Room.GLITCH_STEP_MS)
        across = secret["side"] in ("north", "south")
        for _ in range(4 if not secret["opened"] else 10):
            if across:
                spot = (x + rng.uniform(-1.5, 1.5) * T, y + rng.uniform(-1.0, 0.2) * T * (1 if secret["side"] == "north" else -1))
            else:
                spot = (x + rng.uniform(-1.0, 0.2) * T * (1 if secret["side"] == "west" else -1), y + rng.uniform(-1.5, 1.5) * T)
            w, h = rng.randint(6, 34), rng.randint(1, 4)
            world.fill(rng.choice(Room.GLITCH_COLORS), (round(spot[0] - w / 2), round(spot[1]), w, h))


    def continue_run(self):
        """Load the saved run: the floor it was saved on (the same biome and
        layout), the player as they were when they reached it."""
        data = Save.read()
        if data is None:
            self.menu.can_continue = False
            return
        tracks = {os.path.basename(t): t for t in Biome.dungeon_tracks()}
        # (Older saves call it "theme")
        biome_path = tracks.get(data.get("biome", data.get("theme")))
        self.menu = None
        self.paused = False
        self.new_dungeon(boss_test=False, biome_path=biome_path, seed=data.get("seed"),
                         depth=data.get("depth", 1),
                         minibosses_seen=data.get("minibosses_before", []),
                         mender_fled=data.get("player", {}).get("mender_fled", False),
                         master_blade_sold=data.get("player", {}).get("master_blade_bought", False),
                         sail_helped=data.get("player", {}).get("sail_helped", False),
                         ophelia_floor=data.get("player", {}).get("ophelia_floor"),
                         therion_floor=data.get("player", {}).get("therion_floor"))
        Progression.depth = data.get("depth", 1)
        self.apply_run_save(data.get("player", {}))
        saved_ally = data.get("ally")
        if saved_ally and saved_ally.get("kind") in Allies.ALLY_KINDS:
            # (The ally was with them when it was saved: by them again)
            self.ally = Allies.ALLY_KINDS[saved_ally["kind"]](self, self.player.hitbox.midbottom)
            self.ally.health = min(self.ally.max_health, saved_ally.get("health", self.ally.max_health))
            self.entry_side = None
            self.ally.enter_room(self.room)
        vat = data.get("vat")
        if vat and self.dungeon.vat_coord is not None:
            room = self.dungeon.rooms[self.dungeon.vat_coord]
            room.vat_state = vat.get("state", room.vat_state)
            room.vat_tries = vat.get("tries", room.vat_tries)
        if data.get("nihility_waiting"):
            self.place_nihility()           # (Still lying in the start room when it was saved)
        print(f"Run continued: dungeon {Progression.depth}.")

    def run_save_data(self):
        """Everything a saved run needs: which floor (depth, biome track and
        layout seed, the minibosses already met), a staying ally, the
        Specimen Vault's and the Shard of Nihility's state, and the player as
        they are now (their level, skills, gold, health, weapons, consumables,
        Boons, quest items and quest progress). The floor itself is rebuilt
        from its seed on loading."""
        player = self.player
        return {
            "depth": Progression.depth,
            "biome": os.path.basename(self.biome.path) if self.biome.path else None,
            "seed": self.floor_seed,
            # The minibosses seen before this floor (so it's rebuilt the same,
            # and those it has are then counted as seen too)
            "minibosses_before": sorted(getattr(self, "minibosses_before", ())),
            # An ally who stays on from floor to floor (Ophelia, Therion), and how hurt
            "ally": ({"kind": self.ally.KIND, "health": self.ally.health}
                     if self.ally is not None and self.ally.PERSISTS and not self.ally.leaving else None),
            "nihility_waiting": self.nihility_waiting(),    # (The Shard, untaken in the start room)
            "vat": self.vat_save_data(),            # (The Specimen Vault's console: opened, locked, tries left)
            "player": {
                "class": player.player_class,
                "skill_tree": player.skill_tree_id,
                "level": player.level,
                "xp": player.xp,
                "skill_points": player.skill_points,
                "unlocked_skills": sorted(player.unlocked_skills),
                "active_skills": list(player.active_skills),
                "gold": player.gold,
                "max_health": player.max_health,
                "health": player.health,
                "weapon": player.weapon.id,
                "weapons": [w.id if w is not None else None for w in player.weapons],
                "active_slot": player.active_slot,
                "consumables": dict(player.consumables),
                "boons": dict(player.boons),
                "boons_version": 2,     # (2: "magic_boon" is the Active Skill one; the staff one is "wand_boon")
                "aged_wisdom_floors": player.aged_wisdom_floors,
                "merchant_spent": player.merchant_spent,
                "quest_items": sorted(player.quest_items),
                "prayers": player.prayers,
                "bounty_left": player.bounty_left,
                "bounties_done": player.bounties_done,
                "sakuya_beaten": player.sakuya_beaten,
                "hunter_boost": player.hunter_boost,
                "ridico_beaten": player.ridico_beaten,
                "contract_thanked": player.contract_thanked,
                "met_mender": player.met_mender,
                "golden_dice": player.golden_dice,
                "statue_prayers": list(player.statue_prayers),
                "cursed_soul_beaten": player.cursed_soul_beaten,
                "icon_purified": player.icon_purified,
                "apothecary_warned": player.apothecary_warned,
                "mender_fled": player.mender_fled,
                "lab_lost": player.lab_lost,
                "master_blade_bought": player.master_blade_bought,
                "sail_helped": player.sail_helped,
                "ophelia_floor": player.ophelia_floor,
                "therion_floor": player.therion_floor,
                "lab_slips": {str(k): v for k, v in player.lab_slips.items()},
            },
        }

    def apply_run_save(self, saved):
        """Put a saved player's state onto the new player (run_save_data).
        Skills and Boons are restored as they were, not gained again (their
        effects, like more max health, are already in what was saved)."""
        player = self.player
        player.set_class(saved.get("class", player.player_class))
        player.level = saved.get("level", player.level)
        player.xp = saved.get("xp", player.xp)
        player.skill_points = saved.get("skill_points", player.skill_points)
        player.unlocked_skills = set(saved.get("unlocked_skills", []))
        if "regenerative_shadows" in player.unlocked_skills:        # (Renamed: Shielded Shadows)
            player.unlocked_skills.discard("regenerative_shadows")
            player.unlocked_skills.add("shielded_shadows")
        player.active_skills = list(saved.get("active_skills", []))
        player.gold = saved.get("gold", player.gold)
        player.max_health = saved.get("max_health", player.max_health)
        player.health = min(player.max_health, saved.get("health", player.max_health))
        try:
            player.weapon = Weapons.get(saved.get("weapon", Weapons.STARTING_WEAPON))
        except (KeyError, ValueError):
            player.weapon = Weapons.get(Weapons.STARTING_WEAPON)
        slots = saved.get("weapons")
        if isinstance(slots, list) and any(slots):
            # Both slots (older saves had just the one weapon, kept above)
            player.weapons = [Weapons.WEAPONS.get(w) if w else None
                              for w in (slots + [None] * Player.WEAPON_SLOTS)[:Player.WEAPON_SLOTS]]
            player.active_slot = saved.get("active_slot", 0)
            if player.weapon is None and player.other_weapon is not None:
                player.active_slot = 1 - player.active_slot
            if player.weapon is None:
                player.weapons[player.active_slot] = Weapons.get(Weapons.STARTING_WEAPON)
        player.consumables = {k: v for k, v in saved.get("consumables", {}).items()
                              if k in Consumables.CONSUMABLES}
        boons = dict(saved.get("boons", {}))
        if saved.get("boons_version", 1) < 2 and "magic_boon" in boons:
            boons["wand_boon"] = boons.get("wand_boon", 0) + boons.pop("magic_boon")   # (Was the staff Boon)
        player.boons = {k: v for k, v in boons.items() if k in Boons.BOONS}
        player.aged_wisdom_floors = saved.get("aged_wisdom_floors", 0)
        player.merchant_spent = saved.get("merchant_spent", 0)
        player.quest_items = {q for q in saved.get("quest_items", []) if q in QuestItems.ITEMS}
        player.prayers = saved.get("prayers", 0)
        player.bounty_left = saved.get("bounty_left", 0)
        player.bounties_done = saved.get("bounties_done", 0)
        player.sakuya_beaten = saved.get("sakuya_beaten", 0)
        player.hunter_boost = saved.get("hunter_boost", False)
        player.ridico_beaten = saved.get("ridico_beaten", False)
        player.contract_thanked = saved.get("contract_thanked", False)
        player.met_mender = saved.get("met_mender", False)
        player.golden_dice = saved.get("golden_dice", 0)
        player.statue_prayers = list(saved.get("statue_prayers", []))
        player.cursed_soul_beaten = saved.get("cursed_soul_beaten", False)
        player.icon_purified = saved.get("icon_purified", False)
        player.apothecary_warned = saved.get("apothecary_warned", False)
        player.mender_fled = saved.get("mender_fled", False)
        player.lab_lost = saved.get("lab_lost", False)
        player.master_blade_bought = saved.get("master_blade_bought", False)
        player.sail_helped = saved.get("sail_helped", False)
        player.ophelia_floor = saved.get("ophelia_floor")
        player.therion_floor = saved.get("therion_floor")
        player.lab_slips = {int(k): v for k, v in saved.get("lab_slips", {}).items()}

    def save_run(self):
        if Save.write(self.run_save_data()):
            print(f"Run saved (dungeon {Progression.depth}).")

    def to_room(self, screen_pos):
        """Convert a window position (e.g. the mouse) to room coordinates,
        allowing for the panel, for how far the camera has scrolled, and
        for the view's zoom."""
        if self.zoom == 1.0:
            return (screen_pos[0] - ROOM_OFFSET[0] + self.camera.left,
                    screen_pos[1] - ROOM_OFFSET[1] + self.camera.top)
        view = self.view_rect()
        return (view.left + (screen_pos[0] - ROOM_OFFSET[0]) * self.zoom,
                view.top + (screen_pos[1] - ROOM_OFFSET[1]) * self.zoom)

    def view_rect(self, camera=None):
        """The part of the room on screen: the camera, or more of the room
        round its middle when zoomed out (self.zoom)."""
        camera = camera or self.camera
        if self.zoom == 1.0:
            return camera.copy()
        view = pygame.Rect(0, 0, round(camera.width * self.zoom), round(camera.height * self.zoom))
        view.center = camera.center
        return view

    def clamp_view(self, camera):
        """Keep what's shown (the zoomed view) inside the room."""
        view = self.view_rect(camera)
        view.clamp_ip(self.room.rect)
        camera.center = view.center

    # --- Camera ------------------------------------------------------------ #
    def fit_surfaces(self, size):
        """Make the room-sized drawing surfaces match a room of `size`."""
        if self.world is not None and self.world.get_size() == size:
            return
        self.world = pygame.Surface(size)
        self.silhouette_layer = pygame.Surface(size, pygame.SRCALPHA)
        self.warning_layer = pygame.Surface(size, pygame.SRCALPHA)

    def fall_camera_target(self, player, dt=0.0):
        """Sail's true form's arena: where the view centers. On the player,
        unless at least SAIL_CAMERA_SHOWING of his body (his hitbox) would be
        on screen with it there; from then on, the more of him that shows,
        the further it leans toward the point between them (all the way
        there once he'd be wholly on screen). The lean builds along an
        S-curve (gentle at both ends) and drifts to where it should be over
        time (SAIL_CAMERA_EASE) instead of moving in step with the player,
        so the camera's shift is gentle; it never jumps."""
        player = pygame.math.Vector2(player)
        want = pygame.math.Vector2()
        sail = next((e for e in self.enemies if isinstance(e, Enemy.SailTrueBoss)), None)
        if sail is not None:
            view = self.camera.copy()
            view.center = (round(player.x), round(player.y))
            view.clamp_ip(self.room.rect)
            body = sail.hitbox
            showing = max(0, min(view.right, body.right) - max(view.left, body.left)) / body.width
            weight = max(0.0, min(1.0, (showing - SAIL_CAMERA_SHOWING) / (1 - SAIL_CAMERA_SHOWING)))
            weight = weight * weight * (3 - 2 * weight)
            want = (player.lerp(body.center, 0.5) - player) * weight
        if dt > 0:
            self.fall_lean += (want - self.fall_lean) * (1 - math.exp(-SAIL_CAMERA_EASE * dt))
        else:
            self.fall_lean = want                   # (A jump, e.g. arriving: no easing)
        return player + self.fall_lean

    def update_camera(self, dt=0.0):
        """Center the view on the player (or on `camera_hold`, if set),
        without showing past the room's edges. In a normal-size room this
        never moves. While `camera_gliding`, it moves there at
        CAMERA_PAN_SPEED instead of jumping; gliding stops once it has
        caught up with the player. Returns True when it's where it's going."""
        target = self.camera_hold if self.camera_hold is not None else self.player.hitbox.center
        if self.camera_hold is None and self.room.falling:
            target = self.fall_camera_target(target, dt)
        goal = self.camera.copy()
        goal.center = (round(target[0]), round(target[1]))
        self.clamp_view(goal)
        if not self.camera_gliding:
            self.camera = goal
            return True
        here = pygame.math.Vector2(self.camera.center)
        there = pygame.math.Vector2(goal.center)
        step = CAMERA_PAN_SPEED * dt
        if here.distance_to(there) <= step:
            self.camera = goal
            if self.camera_hold is None:
                self.camera_gliding = False     # Back on the player
            return True
        here += (there - here).normalize() * step
        self.camera.center = (round(here.x), round(here.y))
        self.clamp_view(self.camera)
        return False

    # --- Rooms ------------------------------------------------------------- #
    @property
    def room(self):
        return self.dungeon.current_room

    @property
    def enemies(self):
        """Enemies in the current room (dead ones are already removed)."""
        return self.room_enemies[self.dungeon.current_coord]

    @property
    def coins(self):
        """Gold lying on the floor of the current room (kept per room)."""
        return self.room_coins.setdefault(self.dungeon.current_coord,
                                          pygame.sprite.Group())

    @property
    def npcs(self):
        """NPCs in the current room (e.g. Comatus before his duel)."""
        return self.room_npcs.setdefault(self.dungeon.current_coord,
                                         pygame.sprite.Group())

    @property
    def objects(self):
        """Chests and weapons lying in the current room (kept per room)."""
        return self.room_objects.setdefault(self.dungeon.current_coord,
                                            pygame.sprite.Group())

    def interactables(self):
        """Everything in the current room the player can use with E (see
        Interact.py)."""
        traps = self.trap.interactables() if self.trap is not None else []
        edge = ([AbyssEdge(self.room, self.player)]
                if getattr(self.room, "true_form_open", False) else [])
        secret = getattr(self, "secret_wall", None)
        hidden = ([SecretWall(self, secret)]
                  if secret is not None and not secret["opened"]
                  and self.dungeon.current_coord == self.dungeon.start_coord else [])
        return list(self.npcs) + list(self.objects) + list(traps) + edge + hidden

    @property
    def trap(self):
        """The current room's trap (a trap room), or None."""
        return self.room_traps.get(self.dungeon.current_coord)

    @property
    def room_locked(self):
        """Doors stay locked while any enemy in the room is alive (not
        defeated), from the moment the player walks into a boss room, through
        the Maid's test, and in an Arena until its last wave. (A trap room's
        doors never lock: the player can always walk out.)"""
        return (any(not getattr(enemy, "defeated", False) for enemy in self.enemies)
                or self.maid_event is not None         # (The Maid's test: from the moment she vanishes)
                or self.boss_room_phase is not None    # (A beaten boss lying there doesn't count)
                or (self.room.arena and not self.room.arena_cleared))   # The Arena: until its last wave

    @property
    def doors_locked(self):
        """True from when the doors start closing behind the player until
        they're all the way open again (see update_doors): the doorways are
        solid meanwhile. (Leaving is never allowed while room_locked, even
        before they start closing.)"""
        return self.door_close > 0

    def update_doors(self, dt):
        """Lock the doors behind the player. While the room wants them locked
        (room_locked), they stay open until the player is all the way in (the
        slide over and clear of every doorway); then the bars slide shut over
        DOOR_CLOSE_TIME and clank into place. Cleared, they rattle loose and
        slide back open over DOOR_OPEN_TIME (still solid until fully open)."""
        self.door_flash = max(0.0, self.door_flash - dt)
        if not self.room_locked:
            if self.door_close > 0:
                if not self.door_opening:
                    self.door_opening = True
                    Sound.play("spikes_up")     # Rattling loose
                self.door_close = max(0.0, self.door_close - dt / DOOR_OPEN_TIME)
            if self.door_close <= 0:
                self.door_opening = False
            return
        self.door_opening = False           # (Locked again before they'd opened: they close)
        if self.door_close <= 0:
            in_doorway = self.player.hitbox.collidelist(list(self.room.door_rects.values())) != -1
            if self.slide is not None or in_doorway:
                return
            self.door_close = 1e-6              # Started: the doorways are solid from now
        if self.door_close < 1.0:
            self.door_close = min(1.0, self.door_close + dt / DOOR_CLOSE_TIME)
            if self.door_close >= 1.0:
                Sound.play("door_close")        # Clank: shut
                self.door_flash = DOOR_FLASH_TIME

    def new_dungeon(self, boss_test=None, keep_player=False, duel_test=False, shop_test=False, maid_test=False,
                    statue_test=False,
                    biome_path=None, seed=None, any_biome=False, depth=None, minibosses_seen=None,
                    mender_fled=False, no_boon=False, master_blade_sold=False, sail_helped=False,
                    ophelia_floor=None, therion_floor=None):
        """Pick a biome, build a fresh dungeon colored to match, and put
        a new player at the starting room's spawn. `boss_test` (debug, see
        F3 / DEBUG_BOSS_TESTS) is a boss id: a floor of just the start room
        and the way to that boss (True: the first boss), built as the last
        floor of the boss's tier; by default a retry keeps whichever kind the
        last one was. With `keep_player` (through a portal) the same player
        carries on into the new dungeon, keeping their level, skills, gold
        and health. The debug F5 tests: `duel_test` makes a Cave floor that
        always has the duel room, `maid_test` a Library floor with the Maid's
        rooms, `statue_test` a Graveyard floor (the 9th) with four Saint's
        Memorials; `shop_test` makes sure the floor has the shop room.
        `biome_path` (also F2's biome menu) and `seed` rebuild a particular
        floor (a loaded run's); otherwise both are picked at random. Reaching
        a new floor this way with `keep_player` saves the run (Save.py).
        Biomes go by tier (Biome.TIERS): a new run starts in a tier 1 biome;
        through a portal the next floor keeps the same biome until a tier's
        last floor is done, then a biome of the next tier is picked.
        `any_biome`: a biome of any tier, the hidden ones
        (Biome.HIDDEN_BIOMES) included (no caller passes it now). `depth` (a
        loaded run's, or a debug floor's) is the floor number to build it as.
        The rest carry a run's once-only events over (a loaded run's).
        The floor is built behind the loading screen (see load_floor)."""
        if boss_test is None:
            boss_test = getattr(self, "boss_test", DEBUG_BOSS_TEST and DEBUG)
        if boss_test is True:
            boss_test = DEBUG_BOSS_TESTS[0][0]
        self.boss_test = boss_test
        if statue_test and depth is None:
            depth = 2 * Biome.FLOORS_PER_TIER - 1     # (F5's statue test: a Graveyard floor with them, the 9th)
        if boss_test and depth is None:
            # A boss-test floor is its tier's last (5, 10 or 15), so the boss is
            # as strong as it'd be there (Progression: its health and damage)
            tier = Biome.TIERS.get(dict(DEBUG_BOSS_TESTS).get(boss_test), 1)
            depth = tier * Biome.FLOORS_PER_TIER
        # Each dungeon reached through a portal is one deeper: tougher
        # enemies, more XP and gold, higher prices (see Progression.py)
        Progression.depth = Progression.depth + 1 if keep_player and self.player else 1
        if depth is not None:
            Progression.depth = depth
        # Every floor finished earns a free Boon, picked on the loading screen
        # (not the black portal to ???: `no_boon`; no floor was finished)
        self.boon_choice_due = bool(keep_player and self.player) and not no_boon
        print(f"Dungeon depth {Progression.depth}")
        floor = Progression.depth
        hunter_boosted = False
        # Once done, a special room's quest doesn't come up again this run: no
        # more Witch Hunter once a bounty's handed in, and no more Profaned
        # Altars once the Blasphemed Icon's been got
        bounty_done = bool(keep_player and self.player and self.player.bounties_done)
        icon_got = bool(keep_player and self.player and QuestItems.ICON in self.player.quest_items)
        # ...and no more Maid's rooms once Sakuya's been beaten in her rematch too
        maid_done = bool(keep_player and self.player and self.player.sakuya_beaten >= 2)
        # ...and no more Bone Mender once he's fled (asked about the Apothecary's warning)
        mender_fled = mender_fled or bool(keep_player and self.player and self.player.mender_fled)
        # ...and no Master's Weapon from the Old Master once his Master Blade's been bought
        master_blade_sold = master_blade_sold or bool(keep_player and self.player
                                                      and self.player.master_blade_bought)
        # ...and no Collapsed Traveler once Sail's been helped up (once a run)
        sail_helped = sail_helped or bool(keep_player and self.player and self.player.sail_helped)
        # ...and the Cleric's room comes up once a run (once a Heaven): on the
        # floor where it did (a loaded run's, rebuilt) but no other
        if keep_player and self.player and self.player.ophelia_floor is not None:
            ophelia_floor = self.player.ophelia_floor
        cleric_allowed = ophelia_floor is None or ophelia_floor == floor
        # ...and the Rogue's room till Therion's joined the player (and on the floor he did,
        # so a loaded run's floor is rebuilt the same)
        if keep_player and self.player and self.player.therion_floor is not None:
            therion_floor = self.player.therion_floor
        rogue_allowed = therion_floor is None or therion_floor == floor
        if keep_player and self.player and self.player.lab_slips:
            self.take_vat_slips()           # (The Torn Slips mean nothing off their floor)
        self.slips_given = set()            # Rooms whose reward chest has given its Torn Slips
        self.vat_reward_due = None          # (The Specimen Vault draining: seconds till it gives)
        if keep_player and self.player:
            hunter_boosted = self.player.hunter_boost       # (Used up on this floor)
            self.player.hunter_boost = False
        previous = getattr(self, "biome", None) if keep_player and self.player else None
        if any_biome:
            self.biome = Biome.pick(include_hidden=True)    # (Any biome at all: the hidden ones too)
        elif (previous is not None and previous.path and previous.name != Biome.VOID_BIOME
                and Biome.tier_of_floor(floor) == Biome.tier_of_floor(floor - 1)):
            self.biome = Biome.Biome(previous.path)     # The same biome, a new floor of it
        else:
            # A new tier: the Castle always leads on to Heaven and the
            # Cave to Hell (Biome.NEXT_BIOME)
            self.biome = Biome.pick(tier=Biome.tier_of_floor(floor),
                                    after=previous.name if previous is not None else None)
        if biome_path is not None:
            self.biome = Biome.Biome(biome_path)
        elif boss_test:
            tracks = Biome.tracks_of(dict(DEBUG_BOSS_TESTS).get(boss_test))
            if tracks:
                self.biome = Biome.Biome(tracks[0])
        elif duel_test:
            cave = Biome.tracks_of("Cave")
            if cave:
                self.biome = Biome.Biome(cave[0])
        elif maid_test:
            library = Biome.tracks_of("Library")
            if library:
                self.biome = Biome.Biome(library[0])
        elif statue_test:
            graveyard = Biome.tracks_of("Graveyard")
            if graveyard:
                self.biome = Biome.Biome(graveyard[0])
        if keep_player and self.player and not self.biome.hunter_room:
            # Somewhere the Witch Hunter can't be (e.g. the Library on to the
            # Crossroads, not on to the Graveyard): the Witch Bounty (done or not) is void
            held = {QuestItems.WITCH_BOUNTY, QuestItems.COMPLETED_BOUNTY} & self.player.quest_items
            if held:
                self.player.quest_items -= held
                self.player.bounty_left = 0
                print(f"The Witch Bounty is void now: no Witch Hunter in the {self.biome.name}.")
        self.music_cut = None               # (A new floor: its own music, whatever was cut before)
        self.play_biome_music()
        # Weather over the whole floor: mist on the Graveyard, rain on the
        # Crossroads, cloud shadows in Heaven, embers in Hell (see Weather.py)
        size = (ROOM_WIDTH, ROOM_HEIGHT)
        self.rain = (Weather.Rain(size) if self.biome.rain
                     else Weather.Mist(size) if self.biome.mist
                     else Weather.CloudShadows(size) if self.biome.clouds
                     else Weather.Embers(size) if self.biome.embers else None)
        self.shop_music = False
        self.music_switch = None
        self.biome_position = 0.0
        self.floor_seed = seed if seed is not None else random.randrange(2 ** 31)
        # A boss only on a biome's last floor (its fifth): one per tier.
        # Before that, the floor ends in a portal room instead.
        boss_floor = Biome.floor_in_tier(Progression.depth) == Biome.FLOORS_PER_TIER
        # Each miniboss's room comes up at most once a run (a new run starts
        # afresh; a continued one with those seen before its floor)
        if not keep_player or not hasattr(self, "minibosses_seen"):
            self.minibosses_seen = set(minibosses_seen or ())
        self.minibosses_before = set(self.minibosses_seen)
        seen = self.minibosses_seen
        self.minimap.reset()                # (A new floor: its map starts out blank)
        self.dungeon = self.load_floor(lambda: Dungeon.Dungeon(
                                       rng=random.Random(self.floor_seed),
                                       arena_chance=0.0 if boss_test else Arena.ARENA_CHANCE,
                                       palette=self.biome.palette,
                                       water_chance=self.biome.water_chance,
                                       coast=self.biome.coast,
                                       hallway_chance=self.biome.hallway_chance,
                                       dark_chance=self.biome.dark_chance,
                                       min_hallways=self.biome.min_hallways,
                                       long_hallway_chance=self.biome.long_hallway_chance,
                                       miniboss_chance=(0.0 if "knight" in seen
                                                        else self.biome.miniboss_chance),
                                       sea_room_chance=(0.0 if "sea" in seen
                                                        else self.biome.sea_room_chance),
                                       duel_room_chance=(1.0 if duel_test else
                                                         0.0 if "comatus" in seen else
                                                         self.biome.duel_room_chance),
                                       boss_room=self.biome.boss_room and boss_floor,
                                       boss_only=boss_test,
                                       shop_chance=(1.0 if shop_test else
                                                    Dungeon.SHOP_CHANCE if self.biome.shop else 0.0),
                                       # (The Castle's floors before its boss's end in a
                                       # portal room, like everywhere else's)
                                       portal_room=(self.biome.portal_room
                                                    or (self.biome.boss_room and not boss_floor)),
                                       demon_room_chance=(self.biome.demon_room_chance
                                                          if boss_floor else 0.0),
                                       guardian_room=self.biome.guardian_room and boss_floor,
                                       lucian_room=self.biome.lucian_room and boss_floor,
                                       ridico_room=self.biome.ridico_room and boss_floor,
                                       scourge_room=self.biome.scourge_room and boss_floor,
                                       devourer_room=self.biome.devourer_room and boss_floor,
                                       plague_room=self.biome.plague_room and boss_floor,
                                       void_room=self.biome.void_boss,     # (???: its one floor, always)
                                       altar_chance=(ALTAR_CHANCE if self.biome.tier == 1 and not icon_got
                                                     else 0.0),
                                       slot_room=self.biome.slot_room,
                                       gambler_room=self.biome.gambler_room,
                                       geode_room=self.biome.geode_room,
                                       vat_room=self.biome.vat_room,
                                       loop_trap=self.biome.loop_trap,
                                       statue_room=self.biome.name == "Graveyard" and not boss_floor,
                                       statue_count=4 if statue_test else 1,
                                       grave_room=self.biome.grave_room,
                                       hunter_chance=(Dungeon.HUNTER_CHANCE
                                                      if self.biome.hunter_room and not bounty_done
                                                      else 0.0),
                                       hunter_boosted=hunter_boosted,
                                       maid_chance=(1.0 if maid_test else
                                                    Dungeon.MAID_CHANCE if self.biome.maid_room and not maid_done
                                                    else 0.0),
                                       maid_test=maid_test,
                                       mender_allowed=not mender_fled,
                                       master_blade_sold=master_blade_sold,
                                       # (Never Hell's last floor: Demon Lord Sail's)
                                       traveler_room=(self.biome.traveler_room and not boss_floor
                                                      and not sail_helped),
                                       forge_room=self.biome.forge_room,
                                       cleric_room=self.biome.cleric_room and cleric_allowed,
                                       rogue_allowed=rogue_allowed,
                                       # (Bigger floors each tier, and later in each: Dungeon.room_range)
                                       tier=(self.biome.size_tier or Biome.tier_of_floor(Progression.depth)),
                                       floor_in_tier=Biome.floor_in_tier(Progression.depth)))
        dungeon = self.dungeon
        if statue_test:                     # (F5: its four statues stand for the Graveyard's four floors)
            first = Biome.FLOORS_PER_TIER + 1
            for i, coord in enumerate(dungeon.statue_coords):
                dungeon.rooms[coord].statue_floor = first + i
        for kind, coord in (("knight", dungeon.miniboss_coord), ("sea", dungeon.sea_coord),
                            ("comatus", dungeon.duel_coord)):
            if coord is not None:
                self.minibosses_seen.add(kind)      # (Not again this run)
        print(f"\nGenerated dungeon: start room + "
              f"{self.dungeon.room_count} rooms + "
              f"{len(self.dungeon.hallways)} hallways (biome: {self.biome.name})")
        print(self.dungeon.map_string())
        self.effects.empty()
        self.all_sprites.empty()
        self.projectiles.empty()
        self.player_shots.empty()
        self.room_enemies = {}
        self.room_coins = {}
        self.room_npcs = {}
        self.room_objects = {}
        self.room_traps = {}
        # (Sail comes along for one floor only; Ophelia and Therion stay on, floor to floor: PERSISTS)
        staying = (self.ally if keep_player and self.ally is not None and self.ally.PERSISTS
                   and not self.ally.leaving else None)
        self.ally = None
        self.departing_allies = []
        self.ally_choice = None
        self.arena_fight = None
        self.dialogue = None
        self.shop_ui = None
        self.texts.empty()
        self.game_over = False
        self.boss = None
        self.boss_intro = 0.0
        self.maid_event = None
        self.boss_track_after_intro = None
        self.boss_room_phase = None
        self.rising_boss = None
        self.devourer_scene = None
        self.devourer_taunt = None
        self.devourer_vignette = None
        self.shatter = None
        self.zoom = 1.0
        self.camera_hold = None
        self.camera_gliding = False
        self.cutscene = None
        self.fall_scene = None
        self.true_defeat = None
        self.guardian_end = None
        self.ceraphina_music = None
        self.lucian_swipe = None
        self.lucian_music = None
        self.lucian_end = None
        self.ridico_end = None
        self.ridico_merchant = None
        self.ridico_finale = None
        self.glitch_crash = None
        self.enrage = None
        self.enrage_boss = None
        self.exit = None
        self.entry_side = None
        self.slide = None
        if keep_player and self.player is not None:
            player = self.player
            if player.has_skill("aged_wisdom") and not no_boon:
                player.aged_wisdom_floors += 1      # Aged Wisdom: a floor cleared
            if player.has_skill("moment_of_peace") and player.is_alive and not no_boon:
                before = player.health              # Moment of Peace: a floor's end
                player.heal(round(player.max_health * SkillTree.MOMENT_OF_PEACE_HEAL))
                if player.health > before:
                    print(f"Moment of Peace: +{player.health - before} health.")
            player.channel = None           # Nothing carries on mid-cast or mid-dash
            player.dashing = False
            player.lift = 0.0
            player.enter_room(self.room.walls, self.room.spawn_point, self.room)
        else:
            self.player = Player.Player(
                pos=self.room.spawn_point,
                bounds=self.room.rect,
                effects_group=self.effects,
                walls=self.room.walls,
            )
            if DEBUG_START_AT_LEVEL and DEBUG:
                self.player.set_level(DEBUG_LEVEL)
        self.all_sprites.add(self.player)
        if self.dungeon.cleric_coord is not None:
            self.player.ophelia_floor = floor       # (The Cleric's here: not on another floor this run)
        if staying is not None:
            self.ally = staying                     # (By the player in the new floor's first room)
            self.entry_side = None
            staying.enter_room(self.room)
            staying.statuses = {}
            healed = staying.heal_floor_end()      # (10% of their max health back)
            print(f"{staying.NAME} comes along to the next floor (+{round(healed)} health).")
        self.defeat_handled = False
        self.enter_current_room()
        if keep_player:
            self.save_run()             # A new floor reached: the run is saved

    # --- Loading screen ------------------------------------------------------- #
    def load_floor(self, build):
        """Run `build()` (making the floor's Dungeon) behind the loading
        screen (Loading.LoadingScreen), then load ahead what the floor will
        want (floor_prewarm_steps); returns the Dungeon. The game then
        fades in over the loading screen's last frame (loading_cover).
        Without LOADING_SCREENS it's just built on the spot."""
        if not LOADING_SCREENS or pygame.display.get_surface() is None:
            return build()
        palette = self.biome.palette if self.biome is not None else Room.DEFAULT_PALETTE
        choices = self.boon_choices() if getattr(self, "boon_choice_due", False) else None
        self.boon_choice_due = False
        screen = Loading.LoadingScreen(
            self.screen, self.clock, self.biome.name if self.biome is not None else "",
            f"Floor {Biome.floor_label(Progression.depth)} of {Biome.FINAL_FLOOR}",
            accent=palette.get("door_frame"), choices=choices, on_choose=self.take_free_boon,
            dice=self.player.golden_dice if (choices and self.player is not None) else 0,
            on_reroll=self.boon_choices)
        dungeon, cover = screen.run(build, then=self.floor_prewarm_steps)
        if self.player is not None:
            self.player.golden_dice = screen.dice           # (Any spent rerolling)
        if screen.quit_requested:
            self.running = False        # (Closed while loading: the game ends after this frame)
        self.loading_cover, self.loading_fade = cover, 1.0
        self.clock.tick()               # (The loading time doesn't count as one long frame)
        return dungeon

    def boon_choices(self):
        """BOON_CHOICE_COUNT different Boons at random, for the loading
        screen's choice: (id, name, what it does with its value, icon, its
        rarity's color). Rarer ones come up less often (Boons.random_boons)."""
        player = self.player
        picks = Boons.random_boons(BOON_CHOICE_COUNT)
        return [(b, Boons.get(b).name, Boons.get(b).shop_text(player.boons.get(b, 0)),
                 Boons.get(b).icon(BOON_CHOICE_ICON), Boons.get(b).rarity.color) for b in picks]

    def take_free_boon(self, boon_id):
        """The Boon picked on the loading screen: the player gets it, free."""
        Boons.grant(self.player, boon_id)
        print(f"Free Boon: {Boons.get(boon_id).name} "
              f"({Boons.get(boon_id).summary(self.player.boons[boon_id])}).")

    def floor_prewarm_steps(self, dungeon):
        """Small jobs (each a callable) that load ahead whatever `dungeon`
        would otherwise load the first time it's seen, so it doesn't hitch
        then: every room's backgrounds and other drawing caches (a hole's
        animation, a chasm, a valley...), the biome's enemies' sprites, and
        the sprites of the bosses waiting on the floor."""
        steps = [lambda room=room: self.prewarm_room(room) for room in dungeon.rooms.values()]
        biome = self.biome.name if self.biome is not None else None
        steps += [enemy_type._get_animations for enemy_type, _ in spawn_weights(biome)]
        bosses = {room.miniboss for room in dungeon.rooms.values() if room.miniboss}
        for boss in sorted(bosses):
            steps += BOSS_PREWARM.get(boss, [])
        return [lambda step=step: self.safely(step) for step in steps]

    def prewarm_room(self, room):
        """Draw `room` once, off screen, so its drawing caches are made now."""
        scratch = self._prewarm_surfaces.get(room.size)
        if scratch is None:
            scratch = self._prewarm_surfaces[room.size] = pygame.Surface(room.size)
        view = pygame.Rect(0, 0, ROOM_WIDTH, ROOM_HEIGHT)
        view.center = room.rect.center
        view.clamp_ip(room.rect)
        room.draw(scratch, view=view, focus=view.center)

    @staticmethod
    def safely(step):
        """Run a loading-ahead step; if it fails, say so and carry on (the
        thing just loads the usual way, when it's first needed)."""
        try:
            step()
        except Exception as error:      # (Loading ahead is only ever a head start)
            print(f"Couldn't load ahead ({getattr(step, '__qualname__', step)}): {error}")

    # --- Moving between rooms on the floor ------------------------------------ #
    def start_room_slide(self, side):
        """Through the door on `side`: into the next room (change_room), with
        the camera sliding there across the floor's world from where it was,
        and the player walking across the doorway meanwhile. The room being
        left is kept as its last picture (without the player)."""
        old_room = self.room
        self.slide = {"t": 0.0}         # (Set first: the picture below leaves the player out)
        old_picture = self.render_world().copy()
        from_view = self.camera.move(old_room.origin)
        player_from = self.player.rect.move(old_room.origin)
        ally = self.ally if self.ally is not None and not self.ally.gone else None
        ally_from = ally.rect.move(old_room.origin) if ally is not None and ally.rect is not None else None
        self.change_room(side)
        room = self.room
        self.slide.update(old_room=old_room, old_picture=old_picture,
                          from_view=from_view, to_view=self.camera.move(room.origin),
                          player_from=player_from,
                          player_to=self.player.rect.move(room.origin))
        if ally_from is not None and self.ally is ally and not ally.gone:
            # (The ally crosses the doorway with them, not left behind in the
            # old room's picture nor already waiting in the new one)
            self.slide.update(ally_from=ally_from, ally_to=ally.rect.move(room.origin))

    def update_room_slide(self, dt):
        """Move the slide along; the player's walk cycle keeps going."""
        slide = self.slide
        slide["t"] = min(1.0, slide["t"] + dt / ROOM_SLIDE_TIME)
        self.player.moving = True
        self.player.animate(dt)
        self.player.sync_sprite_to_hitbox()
        self.texts.update(dt)
        if slide["t"] >= 1.0:
            self.slide = None
            self.player.moving = False

    def slide_view(self):
        """Where the camera is in the floor's world partway through the
        slide (easing in and out)."""
        slide = self.slide
        t = slide["t"]
        ease = t * t * (3 - 2 * t)
        a, b = slide["from_view"], slide["to_view"]
        view = a.copy()
        view.x = round(a.x + (b.x - a.x) * ease)
        view.y = round(a.y + (b.y - a.y) * ease)
        return view, ease

    def draw_slide(self, world):
        """The screen's room area mid-slide: the floor's world as the camera
        moves through it. The room being left shows as its last picture, the
        room being entered live (`world`), any other rooms the view passes
        over as they're drawn, and the player walking across the doorway."""
        slide = self.slide
        view, ease = self.slide_view()
        area = pygame.Rect(ROOM_OFFSET, (ROOM_WIDTH, ROOM_HEIGHT))
        clip = self.screen.get_clip()
        self.screen.set_clip(area)
        self.screen.fill(BG_COLOR, area)

        def place(picture, origin):
            part = view.move(-origin[0], -origin[1]).clip(picture.get_rect())
            if part.width and part.height:
                self.screen.blit(picture, (area.x + origin[0] + part.x - view.x,
                                           area.y + origin[1] + part.y - view.y), area=part)

        # (The Endless Crossing's loop: the same room again, a room over;
        # nothing else of the floor shows)
        new_origin = slide.get("new_origin", self.room.origin)
        if not slide.get("loop"):
            for room in self.dungeon.rooms.values():
                if room is not self.room and room is not slide["old_room"] \
                        and room.world_rect.colliderect(view):
                    place(room.image, room.origin)
        # The two rooms share the wall between them; an indoor room's wall
        # goes on top of an outdoor bridge's open air there
        pictures = [(slide["old_picture"], slide["old_room"], slide["old_room"].origin),
                    (world, self.room, new_origin)]
        for picture, room, origin in sorted(pictures, key=lambda entry: not entry[1].outdoor):
            place(picture, origin)
        movers = [(slide["player_from"], slide["player_to"], self.player.image)]
        ally = self.ally
        if slide.get("ally_from") is not None and ally is not None and not ally.gone:
            movers.append((slide["ally_from"], slide["ally_to"], ally.image))
        for a, b, image in sorted(movers, key=lambda m: m[1].bottom):     # (Nearer the bottom: in front)
            x = a.x + (b.x - a.x) * ease - view.x + area.x
            y = a.y + (b.y - a.y) * ease - view.y + area.y
            self.screen.blit(image, (round(x), round(y)))
        self.screen.set_clip(clip)

    def edge_strips(self):
        """For an outdoor bridge: the strips of its indoor neighbors that lie
        inside it. Rooms share the wall between them (they overlap by a
        tile), so a bridge's end is the next room's wall and doorway; it's
        drawn from that room's image (Room.draw's `edges`). None indoors:
        a room draws its own walls."""
        room = self.room
        if not room.outdoor:
            return []
        strips = []
        for side in sorted(room.doors):
            other = self.dungeon.rooms.get(self.dungeon.through(self.dungeon.current_coord, side))
            if other is None or other.outdoor:
                continue
            overlap = room.world_rect.clip(other.world_rect)
            if overlap.width and overlap.height:
                strips.append((other, overlap.move(-other.origin[0], -other.origin[1]),
                               (overlap.x - room.origin[0], overlap.y - room.origin[1])))
        return strips

    def change_room(self, side):
        """Send the player through the current room's door on `side`. They
        appear just inside the matching door of the next room."""
        if self.trap is not None:
            self.trap.reset()       # Walked out before beating it: it starts over
        secret = getattr(self, "secret_wall", None)
        if (secret is not None and not secret["opened"]
                and self.dungeon.current_coord == self.dungeon.start_coord):
            self.secret_wall = None     # (Left without finding it: it doesn't come back)
        room, entry_side = self.dungeon.go_through(side)
        self.entry_side = entry_side
        if (getattr(self, "music_cut", None) is not None and not room.void_portal
                and self.dungeon.current_coord != self.dungeon.start_coord):
            self.resume_cut_music()     # (Back to the run: the music the secret door cut off)
        if self.exit is not None and self.exit.get("room_portal"):
            self.exit = None        # The portal room's portal stays in its room
        self.effects.empty()        # Afterimages belong to the old room
        self.projectiles.empty()    # So do shots in flight
        self.player_shots.empty()
        self.texts.empty()          # (Uncollected gold stays in its room)
        self.player.enter_room(room.walls, room.entry_at(entry_side), room)
        self.departing_allies = []          # (Anyone sent away stays behind: gone)
        if self.ally is not None:
            self.ally.enter_room(room)      # (The ally comes too, just behind them)
        self.enter_current_room()

    def spawn_enemies(self, points, group):
        """An enemy at each of `points` (in the current room) into `group`,
        each of a type picked by the biome's spawn weights (spawn_weights).
        Types that have hit their cap (the biome's, else their own
        MAX_PER_ROOM) are left out, and so are those only for dark rooms
        (DARK_ONLY: the Cave's Bats) unless this room's dark."""
        spawned = {}                    # Enemy type -> how many so far
        biome_name = self.biome.name if self.biome is not None else None
        glitched = biome_name == Biome.VOID_BIOME          # (???: every enemy's glitched, anywhere)
        weights = [(t, w) for t, w in spawn_weights(biome_name)
                   if not getattr(t, "DARK_ONLY", False) or self.room.dark or glitched]
        caps = BIOME_SPAWN_CAPS.get(biome_name, {})
        made = []
        for point in points:
            options = [(t, w) for t, w in weights
                       if caps.get(t, t.MAX_PER_ROOM) is None
                       or spawned.get(t, 0) < caps.get(t, t.MAX_PER_ROOM)]
            enemy_type = random.choices([t for t, _ in options],
                                        [w for _, w in options])[0]
            spawned[enemy_type] = spawned.get(enemy_type, 0) + 1
            enemy = enemy_type(point, self.room, self.player, self.projectiles, group)
            if glitched:
                enemy.glitch()          # (Stats 50-150% of the usual; drawn glitching)
            made.append(enemy)
        return made

    # --- The Arena (see Arena.py) ------------------------------------------ #
    def update_arena(self, dt):
        """The Arena's waves. Once its doors have shut behind the player, the
        biome's music gives way to the Arena's and, a moment later, the
        first wave's spots glow ("warn"), then its enemies appear there
        ("fight"). Each wave beaten, the next follows ("wait"); after the
        last, the room is cleared: the doors open (room_locked), the reward
        chest appears, and the biome's music comes back."""
        room = self.room
        if not room.arena or room.arena_cleared:
            return
        fight = self.arena_fight
        if fight is None:
            if self.door_close < 1.0:
                return                      # (Not until the doors have shut)
            self.arena_fight = {"wave": 0, "phase": "wait", "timer": Arena.FIRST_WAVE_DELAY,
                                "marks": []}
            self.start_arena_music()
            print(f"The Arena: {len(room.arena_waves)} waves "
                  f"({', '.join(str(n) for n in room.arena_waves)} enemies).")
            return
        fight["timer"] -= dt
        if fight["phase"] == "wait" and fight["timer"] <= 0:
            count = room.arena_waves[fight["wave"]]
            fight["marks"] = self.arena_wave_spots(count)
            fight["phase"], fight["timer"] = "warn", Arena.WAVE_WARN_TIME
            Sound.play("skill_unlock")
            self.texts.add(Pickups.FloatingText(
                f"Wave {fight['wave'] + 1}/{len(room.arena_waves)}",
                (self.player.pos.x, self.player.rect.top - 10), ARENA_TEXT_COLOR, lifetime=1.6))
        elif fight["phase"] == "warn" and fight["timer"] <= 0:
            self.spawn_enemies(fight["marks"], self.enemies)
            fight["phase"], fight["marks"] = "fight", []
        elif fight["phase"] == "fight" and not any(
                not getattr(e, "defeated", False) for e in self.enemies):
            fight["wave"] += 1
            if fight["wave"] < len(room.arena_waves):
                fight["phase"], fight["timer"] = "wait", Arena.WAVE_GAP
                return
            room.arena_cleared = True       # (room_locked lets go: the doors open, the chest comes)
            self.arena_fight = None
            self.end_arena_music()
            self.texts.add(Pickups.FloatingText(
                "Arena cleared!", (self.player.pos.x, self.player.rect.top - 10),
                ARENA_TEXT_COLOR, lifetime=2.0))
            print("The Arena is cleared.")

    def arena_wave_spots(self, count):
        """`count` of the Arena's spots for a wave to appear at, none of them
        right by the player (unless there aren't enough others)."""
        player = pygame.math.Vector2(self.player.hitbox.center)
        spots = list(self.room.arena_spawns)
        random.shuffle(spots)
        spots.sort(key=lambda p: player.distance_to(p) < Arena.MIN_SPAWN_DISTANCE)
        return spots[:count]

    def draw_arena_marks(self, world):
        """A wave's spots glowing before its enemies appear there."""
        fight = self.arena_fight
        if fight is None or fight["phase"] != "warn":
            return
        grow = 1 - max(0.0, fight["timer"]) / Arena.WAVE_WARN_TIME
        pulse = 0.5 + 0.5 * math.sin(pygame.time.get_ticks() / 70)
        radius = round(10 + 18 * grow)
        for x, y in fight["marks"]:
            glow = pygame.Surface((radius * 4, radius * 4), pygame.SRCALPHA)
            middle = (radius * 2, radius * 2)
            pygame.draw.circle(glow, (*ARENA_MARK_COLOR, round(60 + 60 * pulse)), middle, radius * 2)
            pygame.draw.circle(glow, (*ARENA_MARK_COLOR, 200), middle, radius, 3)
            world.blit(glow, glow.get_rect(center=(round(x), round(y))))

    def start_arena_music(self):
        """The biome's track (or Devil Trigger) fades out (its place kept) for
        the Arena's, unless the Arena's is the one playing already (Hell's is
        Devil Trigger: with Sail along, it plays on, not started over)."""
        track = Arena.arena_music(self.biome.name)
        intro = Biome.intro_for(track)          # (Its intro once first, if it has one)
        playing = self.music_switch["path"] if self.music_switch is not None else Sound.current_track()
        self.arena_music_kept = playing in (track, intro)
        if self.arena_music_kept:
            return
        self.remember_field_position()
        Sound.fade_out_music(round(MUSIC_FADE_OUT_TIME * 1000))
        self.music_switch = {"path": intro or track, "then": track if intro else None,
                             "time": MUSIC_FADE_OUT_TIME, "start": 0.0}

    def end_arena_music(self):
        """The Arena's track fades out, and the biome's fades back in where it
        left off (as leaving the merchant's does). If the Arena kept what was
        playing (start_arena_music) and that's still what should play (Sail's
        still along), it just plays on."""
        kept = getattr(self, "arena_music_kept", False)
        self.arena_music_kept = False
        field = self.field_music()
        if kept and field["path"] in (ALLY_MUSIC, ALLY_MUSIC_INTRO):
            return
        if kept:
            self.ally_position = None           # (Not Devil Trigger's place now: the biome's to come back to)
        Sound.fade_out_music(round(MUSIC_FADE_OUT_TIME * 1000))
        self.music_switch = field           # (Devil Trigger again, if Sail's along)

    def enter_current_room(self):
        """Set up the room the player has just come into. The first time
        it's entered its enemies spawn (and any boss waiting there), and its
        NPCs and special-room fixtures are placed (the Merchant, the special
        rooms' characters and machines); enemies that were killed stay dead,
        survivors are where the player left them. Then its trap is made (and
        started), its music is settled, a boss room's lead-in is checked for
        (check_boss_room), its objects (altars, graves, slot machines...) are
        laid out once, and a portal room's portal opens."""
        coord = self.dungeon.current_coord
        self.minimap.visit(coord)           # (On the map now)
        self.door_close = 0.0               # Its doors start open (see update_doors)
        self.door_flash = 0.0
        self.door_opening = False
        self.room_edges = self.edge_strips()
        self.player.room = self.room        # For terrain like water
        self.player.bounds = self.room.rect
        self.fit_surfaces(self.room.size)
        self.zoom = getattr(self.room, "zoom", 1.0)    # (The Devourer's grown arena stays zoomed out)
        self.update_camera()
        if coord not in self.room_enemies:
            group = pygame.sprite.Group()
            self.spawn_enemies(self.room.enemy_spawns, group)
            if self.room.geode_spot is not None:
                # The Crystal Hollow's geode (it stays, broken open, once it's broken)
                Enemy.Geode(self.room.geode_spot, self.room, self.player, self.projectiles, group)
            if self.room.miniboss == "lucian" and not self.room.miniboss_triggered:
                # Lucian waits in the middle of his room (see update_boss_room)
                Enemy.LucianBoss(self.room.boss_spot, self.room, self.player,
                                 self.projectiles, group)
            if self.room.miniboss == "plague_doctor" and not self.room.miniboss_triggered:
                # The Plague Doctor waits before his great vat, his back to the room
                doctor = Enemy.PlagueDoctorBoss(self.room.boss_spot, self.room, self.player,
                                                self.projectiles, group)
                doctor.face = self.room.vat_side == "east" and "right" or "left"
                doctor.animate(0)
            if self.room.miniboss == "glitch_double" and not self.room.miniboss_triggered:
                # The player's glitched double waits in the middle of its room
                Enemy.GlitchDouble(self.room.boss_spot, self.room, self.player,
                                   self.projectiles, group)
            if self.room.miniboss == "ridico" and not self.room.miniboss_triggered:
                # Ridico waits near the far end of his outcrop (see update_boss_room)
                Enemy.RidicoBoss(self.room.boss_spot, self.room, self.player,
                                 self.projectiles, group)
            self.room_enemies[coord] = group
            if (self.room.miniboss == "comatus" and not self.room.miniboss_triggered
                    and self.room.npc_spot is not None):
                # Comatus waits on his platform until challenged
                Enemy.ComatusMiniboss(self.room.npc_spot, self.room, self.player,
                                      self.projectiles, self.npcs)
            if self.room.shop_stock is not None:
                self.maybe_stock_new_contract(self.room)
            if self.room.shop_stock is not None and self.room.npc_spot is not None:
                Shop.Merchant(self.room.npc_spot, self.room, self.npcs)
            if self.room.mender_side is not None and self.room.npc_spot is not None:
                SpecialRooms.BoneMender(self.room.npc_spot, self.room, self.npcs)
            if self.room.statue_spot is not None and self.room.npc_spot is not None:
                # The Saint's Memorial: the statue (among the NPCs: it's tall, and
                # hides whoever's behind it), and the Cursed Soul before it
                self.npcs.add(SpecialRooms.AngelStatue(self.room.statue_spot))
                if not self.player.cursed_soul_beaten:
                    Enemy.CursedSoul(self.room.npc_spot, self.room, self.player, self.projectiles, self.npcs)
            if self.room.gambler_side is not None and self.room.npc_spot is not None:
                # The Gambler's Den: his table (among the NPCs, so it's drawn in
                # front of or behind him as it should be), him behind it
                self.npcs.add(SpecialRooms.GamblerTable(self.room))
                SpecialRooms.Gambler(self.room.npc_spot, self.room, self.npcs)
            if self.room.apothecary_spot is not None and self.room.npc_spot is not None:
                SpecialRooms.Apothecary(self.room.npc_spot, self.room, self.npcs)
            if self.room.hunter_spot is not None and self.room.npc_spot is not None:
                SpecialRooms.WitchHunter(self.room.npc_spot, self.room, self.npcs)
            if self.room.forge_spot is not None:
                for style, (col, row) in SpecialRooms.FORGE_MACHINES:     # (Among the NPCs: drawn in depth order)
                    SpecialRooms.ForgeMachine(style, (col * Room.TILE_SIZE, row * Room.TILE_SIZE), self.npcs)
            if self.room.cleric_spot is not None and self.room.cleric_state != "joined":
                SpecialRooms.Cleric(self.room.cleric_spot, self.room, self.npcs)
            if self.room.vat_spot is not None:
                SpecialRooms.VatTank(self.room, self.npcs)
                SpecialRooms.VatConsole(self.room, self.npcs)
            if (self.room.rogue_spot is not None and self.room.rogue_state != "joined"
                    and self.player.therion_floor is None):
                SpecialRooms.Rogue(self.room.rogue_spot, self.room, self.npcs)
            if self.room.traveler_spot is not None and self.room.traveler_state != "joined":
                SpecialRooms.CollapsedTraveler(self.room.traveler_spot, self.room, self.npcs)
            if self.room.master_spot is not None and self.room.npc_spot is not None:
                SpecialRooms.OldMaster(self.room.npc_spot, self.room, self.npcs)
            if (self.room.maid_spot is not None and self.room.npc_spot is not None
                    and not getattr(self.room, "maid_started", False)):
                SpecialRooms.SakuyaNPC(self.room.npc_spot, self.room, self.npcs)
        if self.room.trap is not None and coord not in self.room_traps:
            tile = self.room.tile_near(self.room.rect.center)
            if tile is not None:
                self.room_traps[coord] = Traps.make(self.room.trap, self.room,
                                                    Room.tile_rect(*tile).center)
                trap = self.room_traps[coord]
                if getattr(trap, "chest_spot", None) is not None:
                    # (The Rolling Gauntlet: its chest waits in the treasure
                    # room, locked until the gate opens)
                    chest, inside = self.roll_chest(trap.chest_spot, appear=False)
                    chest.locked = True
                    chest.reward_coord = coord          # (Its Torn Slips, if any: give_vat_slips)
                    trap.chest = chest
                    self.objects.add(chest)
                    print(f"The treasure room's chest holds {inside}.")
        self.update_room_music()
        if self.trap is not None and self.trap.state == "idle":
            self.trap.start(self.player.hitbox.center)      # It begins
            print(f"Trap room: {self.room.trap}!")
        for enemy in self.enemies:
            enemy.on_room_entered()

        doors = ", ".join(s for s in Room.SIDES if s in self.room.doors)
        names = ", ".join(type(e).__name__ for e in self.enemies) or "none"
        print(f"Room {coord}: {self.room.name} (doors: {doors}; "
              f"enemies: {names})")
        self.check_boss_room()
        if self.room.altar_spot is not None and not getattr(self.room, "altar_placed", False):
            self.room.altar_placed = True       # (It stays in this room's objects after)
            self.objects.add(SpecialRooms.ProfanedAltar(self.room.altar_spot))
        if self.room.maid_spot is not None and not getattr(self.room, "maid_placed", False):
            self.room.maid_placed = True
            self.objects.add(SpecialRooms.MaidBroom(self.room.maid_broom))
            self.objects.add(SpecialRooms.MaidBucket(self.room.maid_bucket))
        if self.room.hunter_spot is not None and not getattr(self.room, "hunter_placed", False):
            self.room.hunter_placed = True
            self.objects.add(SpecialRooms.HunterAltar(self.room.hunter_spot))
        if self.room.tablet_spot is not None and not getattr(self.room, "tablet_placed", False):
            self.room.tablet_placed = True
            self.objects.add(SpecialRooms.DarkTablet(self.room.tablet_spot, self.room))
        if self.room.forge_spot is not None and not getattr(self.room, "forge_placed", False):
            self.room.forge_placed = True
            self.objects.add(SpecialRooms.ForgeLava(self.room))     # (Its lava, alive; where to offer a weapon)
        if self.room.master_spot is not None and not getattr(self.room, "master_placed", False):
            self.room.master_placed = True
            self.objects.add(SpecialRooms.TrainingGear(self.room.master_spot))
        if self.room.slot_spot is not None and not getattr(self.room, "slots_placed", False):
            self.room.slots_placed = True
            self.objects.add(SpecialRooms.SlotMachine(self.room.slot_spot))
        if self.room.grave_spots and not getattr(self.room, "graves_placed", False):
            self.room.graves_placed = True
            for x, y, style in self.room.grave_spots:
                self.objects.add(SpecialRooms.Grave((x, y), style))
        if self.room.portal_spot is not None and self.exit is None:
            # The portal room: its portal (the same as the one after the
            # angel, see update_exit) opens as the player comes in
            self.exit = {"phase": "portal", "portal": pygame.math.Vector2(self.room.portal_spot),
                         "opened": 0.0, "room_portal": True}
            if self.room.void_portal:       # (The hidden room's black one: to ???, floor -1)
                self.exit.update(dest=Biome.VOID_BIOME, black=True, secret=True)
            else:
                self.add_quest_portals()

    # --- Loop -------------------------------------------------------------- #
    def handle_events(self):
        """This frame's input during a run: the open menus, conversation, shop
        or map get it first; otherwise the keys and clicks listed in the
        module docstring."""
        if self.glitch_crash is not None:
            # The glitched double coming apart, then the freeze: nothing answers
            # (closing the window still does: the win's already kept)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
            return
        # No dashing or shooting while dead or during a boss's intro.
        frozen = (self.game_over or self.paused or self.boss_intro > 0 or self.time_stopped
                  or self.boss_room_phase in ("pan", "rise", "roar", "swipe", "approach",
                                             "collapse", "scourge_pan", "breach", "summon", "turn")
                  or self.cutscene is not None or self.fall_scene is not None
                  or self.true_defeat is not None or self.guardian_end is not None
                  or self.scourge_end is not None
                  or self.lucian_end is not None or self.ridico_end is not None
                  or self.ridico_finale is not None
                  or (self.exit is not None and self.exit["phase"] == "enter")
                  or self.dialogue is not None or self.shop_ui is not None
                  or self.slide is not None)
        # Grappled by a zombie: no attacking (Active Skills, clicks) or interacting
        # either (moving, dashing and shooting are stopped in Player)
        held = frozen or (self.player is not None and self.player.grappled)
        for event in pygame.event.get():
            if Display.handle(event):       # (Alt+Enter: full screen, from anywhere in a run)
                continue
            if (DEBUG and event.type == pygame.KEYDOWN and event.key == pygame.K_F8
                    and self.player is not None):
                self.debug_gold()               # (Before the shop or menu can take it)
                continue
            if self.paused and self.handle_pause_event(event):
                continue
            if self.dialogue is not None and event.type != pygame.QUIT:
                if self.dialogue.handle_event(event):
                    self.check_dialogue()
                    continue
            if self.boon_menu is not None and event.type not in (pygame.QUIT, Sound.MUSIC_END):
                self.handle_boon_menu_event(event)
                continue
            if self.weapon_menu is not None and event.type not in (pygame.QUIT, Sound.MUSIC_END):
                self.handle_weapon_menu_event(event)
                continue
            if self.biome_menu is not None and event.type not in (pygame.QUIT, Sound.MUSIC_END):
                self.handle_biome_menu_event(event)
                continue
            if self.boss_menu is not None and event.type not in (pygame.QUIT, Sound.MUSIC_END):
                self.handle_boss_menu_event(event)
                continue
            if self.shop_ui is not None and event.type != pygame.QUIT:
                if self.shop_ui.handle_event(event):
                    if self.shop_ui.closed:
                        self.close_shop()
                    continue
            if self.map_open and event.type != pygame.QUIT and event.type != Sound.MUSIC_END:
                # The full map is open: M or Esc closes it; nothing else does anything
                if event.type == pygame.KEYDOWN and event.key in (pygame.K_m, pygame.K_ESCAPE):
                    self.map_open = False
                continue
            if event.type == Sound.MUSIC_END:
                # A play-once track (e.g. a boss intro) ended: start whatever
                # was set to follow it. (Lucian's and the Plague Doctor's
                # transitions' reverb rings on under the track that follows.)
                if Sound.current_track() == LUCIAN_TRANSITION:
                    Sound.play_tail(LUCIAN_TRANSITION_TAIL)
                elif Sound.current_track() == PLAGUE_TRANSITION:
                    Sound.play_tail(PLAGUE_TRANSITION_TAIL)
                follow_up = Sound.music_ended()
                if follow_up:
                    self.show_track(follow_up)
            elif event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_p):
                    if self.game_over:
                        self.open_main_menu()   # (Back to the main menu)
                        return
                    else:
                        self.set_paused(True)
                elif pygame.K_1 <= event.key <= pygame.K_9 and not held:
                    self.use_active_skill(event.key - pygame.K_0)
                elif event.key == Player.DASH_KEY and not frozen:
                    self.player.try_dash()
                elif event.key == Interact.KEY and not held:
                    self.try_interact()
                elif event.key == pygame.K_q and not frozen:
                    self.switch_weapon()
                elif event.key == pygame.K_m and not frozen and self.dungeon is not None:
                    self.map_open = True        # (The game waits: see update)
                elif event.key == pygame.K_r and self.game_over:
                    self.start_new_run(self.player.player_class)     # (A new run: saved too)
                elif DEBUG and event.key == pygame.K_F1:
                    self.show_hitboxes = not self.show_hitboxes
                elif DEBUG and event.key == pygame.K_F2:
                    self.open_biome_menu()          # (Pick a biome: a new floor of it)
                elif DEBUG and event.key == pygame.K_F9:
                    self.debug_finish_floor()
                elif DEBUG and event.key == pygame.K_F11:
                    self.debug_toggle_merchant()
                elif DEBUG and event.key == pygame.K_F12:
                    self.minimap.reveal_all(self.dungeon)
                    print("Debug: the whole floor's minimap filled in.")
                elif DEBUG and event.key == pygame.K_F3:
                    self.open_boss_menu()
                elif DEBUG and event.key == pygame.K_F5:
                    self.debug_f5_test()
                elif DEBUG and event.key == pygame.K_F6:
                    self.open_weapon_menu()
                elif DEBUG and event.key == pygame.K_F7:
                    self.debug_consumables()
                elif DEBUG and event.key == pygame.K_F10:
                    self.open_boon_menu()
                elif any(event.key == c.key for c in Consumables.CONSUMABLES.values()) and not frozen:
                    item = next(c for c in Consumables.CONSUMABLES.values() if c.key == event.key)
                    self.use_consumable(item.id)
                elif DEBUG and event.key == pygame.K_F4:
                    self.debug_max_level()
            elif (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                    and not held):
                self.player.aim_at(self.to_room(event.pos))  # Exactly where clicked
                if self.player.armed_skill == "judgement_bolt":
                    self.fire_judgement_bolt()     # Instead of a normal shot
                elif self.player.armed_skill == "fireball":
                    self.throw_fireball(self.to_room(event.pos))
                elif self.player.armed_skill == "debilitating_bomb":
                    self.throw_bomb(self.to_room(event.pos))
                elif self.player.armed_skill == "dark_night":
                    self.use_dark_night(self.to_room(event.pos))
                elif self.player.armed_skill == "assassinate":
                    self.use_assassinate(self.to_room(event.pos))
                elif self.player.armed_skill == "lightning_bolt":
                    self.fire_lightning_bolt()
                elif self.player.armed_skill == "frigid_wave":
                    self.fire_frigid_wave()
                elif self.player.armed_skill == "dimensional_warp":
                    self.fire_dimensional_warp(self.to_room(event.pos))
                elif self.player.armed_skill == "windfall":
                    self.use_windfall(self.to_room(event.pos))
                elif self.player.armed_skill == "flash_step":
                    self.fire_flash_step()
                elif self.player.armed_skill == "shinjumonjigiri":
                    self.fire_shinjumonjigiri()
                elif self.player.casting:
                    pass                           # No attacking while channeling
                else:
                    self.player.try_fire(self.player_shots)

    def attack_damage(self, enemy, damage, death_shadow=False, crit_rate=0.0):
        """A normal attack's damage against `enemy`, as it lands, and
        whether it's a critical hit: Prey on the Weak's bonus (Thief) if it
        has an ailment; a critical hit (a `crit_rate` chance: the attack's,
        Player.crit_rate_for) deals Player.crit_damage more; then, for the
        attack that ended invisibility with Death Shadow, DEATH_SHADOW_FACTOR
        times that if so much would defeat it. Returns (damage, crit)."""
        damage *= self.player.prey_factor(enemy)
        crit = crit_rate > 0 and random.random() < crit_rate
        if crit:
            damage *= 1 + self.player.crit_damage
        if death_shadow and damage * SkillTree.DEATH_SHADOW_FACTOR >= enemy.health:
            damage *= SkillTree.DEATH_SHADOW_FACTOR
        return damage, crit

    def land_attack(self, enemy, damage, direction, crit):
        """`enemy`.take_damage, its damage number a critical hit's (gold) if
        `crit`. Returns True if it died."""
        Enemy.critical_hit = crit
        try:
            return enemy.take_damage(damage, direction)
        finally:
            Enemy.critical_hit = False

    def update_enemy(self, enemy, dt):
        """One enemy's turn, with its damage_scale (more while Buffed, less
        while Enfeebled) on everything it does: what it hits the player
        with directly meanwhile (Player.enemy_damage_scale), and any shots it
        fires. Bosses' attacks too: they act in update(), not think()."""
        scale = enemy.damage_scale
        if scale == 1.0:
            enemy.update(dt)
            if enemy.glitch_variant:
                enemy.glitch_look(dt)       # (The ??? biome's: drawn glitching)
            return
        before = set(self.projectiles)
        self.player.enemy_damage_scale = scale
        try:
            enemy.update(dt)
        finally:
            self.player.enemy_damage_scale = 1.0
            for shot in set(self.projectiles) - before:
                if getattr(shot, "damage", 0):
                    shot.damage = Enemy.scale_damage(shot.damage, scale)    # (Whole numbers)
        if enemy.glitch_variant:
            enemy.glitch_look(dt)           # (The ??? biome's: drawn glitching)

    def on_enemy_killed(self, enemy, hand_over_gold=False):
        """Rewards for a kill: XP every time (more for tougher enemies), and
        sometimes a drop of gold where it fell. With `hand_over_gold` (a
        boss that yields and rewards the player, like Comatus) the gold goes
        straight to the player instead of onto the floor. Also what a kill
        sets off: Frenzied Focus's extra time, the Witch Bounty's count, a
        broken geode's coins, and Mug's potion."""
        xp =Progression.xp(enemy.XP_REWARD)       # (More in later dungeons)
        levels = self.player.gain_xp(xp)
        if xp > 0:                                  # (Some give none: a boss's summons)
            self.texts.add(Pickups.FloatingText(
                f"+{xp} XP", (enemy.pos.x, enemy.rect.top),
                Pickups.XP_TEXT_COLOR))
        if levels:
            self.texts.add(Pickups.FloatingText(
                "LEVEL UP!", (self.player.pos.x, self.player.rect.top - 10),
                Pickups.LEVEL_UP_COLOR, lifetime=1.4))
            print(f"Level up! Now level {self.player.level}.")

        if self.player.buffs.get("intense_focus", 0) > 0 and self.player.has_skill("frenzied_focus"):
            self.player.buffs["intense_focus"] += SkillTree.FRENZIED_FOCUS_TIME  # Frenzied Focus
        if isinstance(enemy, Enemy.JuniorWitch) and QuestItems.WITCH_BOUNTY in self.player.quest_items:
            self.advance_bounty(enemy)

        gold = Progression.gold(enemy.roll_gold())
        if gold and hand_over_gold:
            self.player.add_gold(gold)
            Sound.play("coin_pickup")
            self.texts.add(Pickups.FloatingText(
                f"+{gold} gold", (self.player.pos.x, self.player.rect.top - 30),
                Pickups.GOLD_TEXT_COLOR, lifetime=1.4))
        elif gold:
            self.coins.add(Pickups.Coin(enemy.drop_point(), gold, self.room.walls))
        if isinstance(enemy, Enemy.Geode):
            self.spill_geode(enemy)
        if (self.player.has_skill("mug") and enemy.XP_REWARD > 0      # Mug (Thief): (not a boss's summons)
                and random.random() < SkillTree.MUG_CHANCE):
            self.drop_mugged_potion(enemy)

    def spill_geode(self, geode):
        """The Crystal Hollow's geode broken: a spray of coins bursting out
        of it, Enemy.Geode.GOLD in all (raised in deeper dungeons like any
        gold), split into Enemy.Geode.GOLD_COINS coins. Returns the total."""
        total = Progression.gold(random.randint(*geode.GOLD))
        count = min(total, random.randint(*geode.GOLD_COINS))
        center = pygame.math.Vector2(geode.hitbox.center)
        reach = (geode.hitbox.width / 2 + 10, geode.hitbox.height / 2 + 10)
        offset = random.uniform(0, 360)
        for i in range(count):
            share = total // count + (1 if i < total % count else 0)
            out = pygame.math.Vector2(1, 0).rotate(offset + 360 * i / count + random.uniform(-10, 10))
            spot = center + pygame.math.Vector2(out.x * reach[0], out.y * reach[1])     # (From its rim, outward)
            coin = Pickups.Coin(spot, share, self.room.walls)
            coin.velocity = out * random.uniform(1.5, 2.5) * Pickups.COIN_POP_SPEED[1]
            self.coins.add(coin)
        self.texts.add(Pickups.FloatingText(f"+{total} gold!", (geode.pos.x, geode.rect.top - 10),
                                            Pickups.GOLD_TEXT_COLOR, lifetime=1.6))
        print(f"The geode bursts open: {total} gold in {count} coins.")
        return total

    def drop_mugged_potion(self, enemy):
        """Mug (Thief): a random potion hops out of a beaten enemy, onto the
        floor near where it fell."""
        item = Consumables.get(random.choice(sorted(Consumables.CONSUMABLES)))
        start = pygame.math.Vector2(enemy.drop_point())
        avoid = [o.hitbox.inflate(10, 10) for o in self.objects]
        tile = self.room.tile_near(start, avoid, margin=0)
        spot = Room.tile_rect(*tile).center if tile is not None else tuple(start)
        self.objects.add(Pickups.ConsumablePickup(spot, item, hop_from=start))
        self.texts.add(Pickups.FloatingText(f"Mugged: {item.name}!", (start.x, enemy.rect.top - 14),
                                            Pickups.GOLD_TEXT_COLOR, lifetime=1.4))
        return item

    # --- The Witch Bounty (see SpecialRooms.WitchHunter) ---------------------- #
    def give_witch_bounty(self):
        """The Witch Hunter's bounty: QuestItems.BOUNTY_WITCHES (random) Junior
        Witches to defeat. Returns how many."""
        player = self.player
        player.quest_items.add(QuestItems.WITCH_BOUNTY)
        player.bounty_left = random.randint(*QuestItems.BOUNTY_WITCHES)
        Sound.play("skill_unlock")
        item = QuestItems.get(QuestItems.WITCH_BOUNTY)
        self.texts.add(Pickups.FloatingText(item.name, (player.pos.x, player.rect.top - 10),
                                            Pickups.GOLD_TEXT_COLOR, lifetime=1.8))
        print(f"Got the {item.name}: defeat {player.bounty_left} Junior Witches (see Quest Items).")
        return player.bounty_left

    def advance_bounty(self, witch):
        """A Junior Witch down with the Witch Bounty held: one fewer to go.
        The last makes it the Completed Bounty (and, if this floor has no
        Witch Hunter, makes his room likelier on the next)."""
        player = self.player
        player.bounty_left = max(0, player.bounty_left - 1)
        where = (witch.pos.x, witch.rect.top - 22)
        if player.bounty_left > 0:
            self.texts.add(Pickups.FloatingText(f"Bounty: {player.bounty_left} left", where,
                                                BOUNTY_TEXT_COLOR, lifetime=1.4))
            return
        player.quest_items.discard(QuestItems.WITCH_BOUNTY)
        player.quest_items.add(QuestItems.COMPLETED_BOUNTY)
        Sound.play("skill_unlock")
        self.texts.add(Pickups.FloatingText("Bounty complete!", (player.pos.x, player.rect.top - 30),
                                            Pickups.GOLD_TEXT_COLOR, lifetime=1.8))
        if self.dungeon is not None and self.dungeon.hunter_coord is None:
            player.hunter_boost = True
        print("Witch Bounty complete: take it back to the Witch Hunter.")

    def hand_in_bounty(self, hunter):
        """The Completed Bounty handed back: he pays SpecialRooms.HUNTER_GOLD
        (raised in deeper dungeons) and sets down a melee weapon (by rarity,
        like any found weapon) in front of him."""
        player = self.player
        player.quest_items.discard(QuestItems.COMPLETED_BOUNTY)
        player.bounty_left = 0
        player.bounties_done += 1
        gold = Progression.gold(player.roll_gold(*SpecialRooms.HUNTER_GOLD))
        player.add_gold(gold)
        Sound.play("coin_pickup")
        Sound.play("skill_unlock")
        self.texts.add(Pickups.FloatingText(f"+{gold} gold", (player.pos.x, player.rect.top - 30),
                                            Pickups.GOLD_TEXT_COLOR, lifetime=1.6))
        weapon = Weapons.get(Weapons.random_weapon(pool=SpecialRooms.HUNTER_WEAPONS))
        avoid = ([player.hitbox.inflate(2 * REWARD_CLEARANCE, 2 * REWARD_CLEARANCE), hunter.hitbox.inflate(10, 10)]
                 + [o.hitbox.inflate(10, 10) for o in self.objects if hasattr(o, "hitbox")])
        mouth = pygame.math.Vector2(hunter.hitbox.centerx, hunter.hitbox.bottom + Room.TILE_SIZE)
        tile = self.room.tile_near(mouth, avoid, margin=0)
        spot = Room.tile_rect(*tile).center if tile is not None else tuple(mouth)
        self.objects.add(Pickups.WeaponPickup(spot, weapon, hop_from=hunter.hitbox.center))
        print(f"Handed in the Witch Bounty: {gold} gold and the {weapon.name}.")

    # --- Interacting ----------------------------------------------------------- #
    def interact_target(self):
        """The interactable the player is in reach of (and would use with
        E), or None. Nothing while frozen, fighting a boss or dead."""
        if (self.game_over or self.dialogue is not None or self.shop_ui is not None
                or self.boss is not None
                or self.boss_intro > 0 or self.cutscene is not None
                or self.fall_scene is not None):
            return None
        return Interact.nearest(self.interactables(), self.player.hitbox.center)

    def try_interact(self):
        """E: use whatever is in reach. Anything it returns that's a
        Dialogue is opened."""
        target = self.interact_target()
        if target is None:
            return
        result = target.interact(self)
        if isinstance(result, Dialogue.Dialogue):
            self.open_dialogue(result)

    def open_dialogue(self, dialogue):
        """Freeze the game and show a conversation."""
        self.dialogue = dialogue
        self.player.moving = False
        self.player.channel = None
        self.player.knockback.update(0, 0)

    def check_dialogue(self):
        """After input: if the conversation closed, run what it leads to
        (the next part of the conversation, or e.g. the duel starting)."""
        while self.dialogue is not None and self.dialogue.closed:
            self.dialogue = self.dialogue.finish()
        if self.dialogue is None and self.ally_choice is not None:
            self.open_dialogue(self.ally_choice_dialogue())     # (Two allies at once: who goes?)
        if self.dialogue is None:
            # Holding the button that closed it shouldn't start firing
            self.fire_held_back = True

    def start_cursed_soul_fight(self, soul):
        """The fourth prayer: the Cursed Soul's dark power takes him, and he
        turns on the player (Enemy.CursedSoul): the room's miniboss."""
        soul.start_duel(self.enemies)
        soul.player_shots = self.player_shots   # (His slashes cut through them)
        self.start_miniboss(opponent=soul, kind="cursed_soul")
        return None

    def start_duel(self, npc):
        """An NPC accepted as an opponent (Comatus): it becomes the room's
        miniboss, the doors lock, and the fight's intro begins."""
        npc.start_duel(self.enemies)
        npc.player_shots = self.player_shots    # His cuts can destroy them too
        self.start_miniboss(opponent=npc)

    def spawn_reward_chest(self):
        """A cleared reward room's reward: a chest appears as near the
        middle of the room as it fits (never on the player or anything lying
        there), holding gold, a weapon or a consumable at random (roll_chest).
        Only in the rooms
        Dungeon.py marked as reward rooms, and never in boss or miniboss rooms."""
        room = self.room
        if (not room.reward_chest or room.miniboss or room.is_hallway
                or self.boss is not None):
            return
        self.place_reward_chest()

    def on_trap_beaten(self):
        """A trap room's trap is beaten (e.g. a timed trap waited out, or
        the buttons all pressed): the reward chest appears, and the Endless
        Crossing's doorways lead on again."""
        print("Trap beaten.")
        self.place_reward_chest()
        if getattr(self.trap, "loops", False):
            self.seal_phantom_doors()       # (The Endless Crossing: its doorways lead on again)

    # --- The Endless Crossing (the ??? biome's trap room) ---------------------- #
    def loop_through_door(self, side):
        """Out of the Endless Crossing's doorway on `side`: straight back in
        through the opposite one (Traps.EndlessCrossing.loop_through), the
        camera panning over as if into the next room (start_room_slide's
        slide), that room being this one again."""
        room = self.room
        self.slide = {"t": 0.0}         # (As start_room_slide: the camera pans over, as into a new room...)
        old_picture = self.render_world().copy()
        from_view = self.camera.move(room.origin)
        player_from = self.player.rect.move(room.origin)
        entry = self.trap.loop_through(side)
        self.projectiles.empty()
        self.player_shots.empty()
        self.player.enter_room(room.walls, room.entry_at(entry), room)
        self.entry_side = entry
        self.update_camera()
        # ...the "next" room being this one again, drawn a room over that way
        T = Room.TILE_SIZE
        w, h = room.size
        dx, dy = {"north": (0, -(h - T)), "south": (0, h - T),
                  "west": (-(w - T), 0), "east": (w - T, 0)}[Room.door_side(side)]
        new_origin = (room.origin[0] + dx, room.origin[1] + dy)
        self.slide.update(old_room=room, old_picture=old_picture, from_view=from_view,
                          to_view=self.camera.move(new_origin), player_from=player_from,
                          player_to=self.player.rect.move(new_origin),
                          new_origin=new_origin, loop=True)

    def seal_phantom_doors(self):
        """The Endless Crossing beaten: the room rebuilt with only the
        doorways the floor joins to anything (the phantoms walled up)."""
        old = self.room
        if not getattr(old, "phantom_doors", None):
            return
        room = Room.Room(old.name, old.layout, old.doors, old.palette)
        room.origin, room.trap, room.trap_plan = old.origin, old.trap, old.trap_plan
        room.reward_chest = getattr(old, "reward_chest", False)
        self.dungeon.rooms[self.dungeon.current_coord] = room
        self.trap.room = room
        self.prewarm_room(room)
        Sound.play("door_close")
        print("The crossing settles: its doorways lead where they should.")

    def draw_loop_flash(self, world):
        """The Endless Crossing's loop: the screen dark for a moment, torn by glitches."""
        flash = getattr(self, "loop_flash", 0.0)
        if flash <= 0:
            return
        view = self.camera
        share = flash / LOOP_FLASH_TIME
        veil = pygame.Surface(view.size, pygame.SRCALPHA)
        veil.fill((0, 0, 0, round(220 * share)))
        rng = random.Random(pygame.time.get_ticks() // Room.GLITCH_STEP_MS)
        for _ in range(round(14 * share)):
            w, h = rng.randint(20, 160), rng.randint(1, 4)
            color = rng.choice(Room.GLITCH_COLORS)
            veil.fill((*color, round(200 * share)),
                      (rng.randrange(view.width), rng.randrange(view.height), w, h))
        world.blit(veil, view.topleft)

    def place_reward_chest(self):
        """A chest appears as near the middle of the room as it fits (never
        on the player, a trap, or anything lying there), holding gold, a
        weapon or a consumable at random (roll_chest)."""
        room = self.room
        avoid = ([self.player.hitbox.inflate(2 * REWARD_CLEARANCE, 2 * REWARD_CLEARANCE)]
                 + [o.hitbox.inflate(2 * REWARD_CLEARANCE, 2 * REWARD_CLEARANCE)
                    for o in self.objects]
                 + [c.hitbox.inflate(REWARD_CLEARANCE, REWARD_CLEARANCE) for c in self.coins])
        if self.trap is not None:
            avoid += [r.inflate(2 * REWARD_CLEARANCE, 2 * REWARD_CLEARANCE)
                      for r in self.trap.avoid_rects()]
        tile = room.tile_near(room.rect.center, avoid)
        if tile is None:
            return
        chest, inside = self.roll_chest(Room.tile_rect(*tile).center)
        chest.reward_coord = self.dungeon.current_coord     # (Its Torn Slips, if any: give_vat_slips)
        self.objects.add(chest)
        Sound.play("skill_unlock")
        print(f"A chest appears ({inside}).")

    def roll_chest(self, where, appear=True):
        """A chest at `where` holding something random: a weapon, a
        consumable or gold (see REWARD_*). Returns (chest, what's inside)."""
        # (Wealth Aplenty: weapons and potions half as likely, twice the gold)
        wealthy = self.player.has_skill("wealth_aplenty")
        odds = SkillTree.WEALTH_APLENTY_ITEM_ODDS if wealthy else 1.0
        weapon_chance = REWARD_WEAPON_CHANCE * odds
        roll = random.random()
        consumable = None
        if roll >= weapon_chance:
            share = roll - weapon_chance
            for item_id, chance in REWARD_CONSUMABLE_CHANCES:
                chance *= odds
                if share < chance:
                    consumable = Consumables.get(item_id)
                    break
                share -= chance
        if roll < weapon_chance:
            chest = Pickups.Chest(where, weapon=Weapons.get(Weapons.random_weapon()),
                                  appear=appear)
            inside = chest.weapon.name
        elif consumable is not None:
            chest = Pickups.Chest(where, consumable=consumable, appear=appear)
            inside = consumable.name
        else:
            chest = Pickups.Chest(where,
                                  gold=(Progression.gold(self.player.roll_gold(*REWARD_GOLD))
                                        * (SkillTree.WEALTH_APLENTY_GOLD if wealthy else 1)),
                                  appear=appear)
            inside = f"{chest.gold} gold"
        return chest, inside

    def try_slash(self):
        """Swing the held melee weapon, if it's ready: a Slash in front of
        the player, toward the aim (its damage times the player's bonus),
        swinging the way slash_side says (then flipped for the next)."""
        player = self.player
        weapon = player.weapon
        if not player.shot_ready:
            return False
        player.shot_cooldown_left = weapon.cooldown / player.attack_speed
        damage = weapon.damage * player.damage_multiplier
        stun = player.stunning_attack           # (Stunning Shadows: ending invisibility)
        death = player.death_shadow_attack      # (Death Shadow: likewise)
        player.break_vanish()                   # (Vanish: attacking ends it, after Stealth Strike counts)
        melee = dict(weapon.melee, reach=weapon.melee["reach"] * Boons.reach_factor(player))   # (Reach Boons)
        if melee.get("shape") == "thrust":
            # A spear's thrust, lunging the player forward with it (a push
            # that dies away, so it's carried about `lunge` tiles; walls stop it)
            wide = Boons.thrust_width_factor(player)        # (Reach Boons: a wider arrow too)
            melee = dict(melee, shaft=melee["shaft"] * wide, head=melee["head"] * wide)
            thrust = Weapons.NihilityThrust if weapon.one_shot else Weapons.Thrust
            self.slashes.append(thrust(player.sprite_center, player.aim, melee, damage))
            self.slashes[-1].nihility = weapon.one_shot     # (The Shard of Nihility: nihility_strike)
            # The player turns to face the lunge (and keeps facing it through it)
            player.face_toward(player.aim, melee["time"] + Weapons.Thrust.FADE + LUNGE_FACE_EXTRA)
            lunge = melee.get("lunge", 0) * Room.TILE_SIZE * Boons.lunge_factor(player)
            player.knockback += player.aim * lunge * Enemy.KNOCKBACK_DECAY
        else:
            swept = dict(melee, arc=melee["arc"] * Boons.sweep_factor(player))     # (Reach Boons: wider)
            self.slashes.append(Weapons.Slash(player.sprite_center, player.aim, swept,
                                              damage, player.slash_side))
            player.slash_side = -player.slash_side
        self.slashes[-1].stealth_stun = stun
        self.slashes[-1].death_shadow = death
        crit = player.crit_rate_for()
        self.slashes[-1].crit_rate = crit       # (Its chance to be a critical hit: attack_damage)
        beam = weapon.sword_beam
        if beam is not None and player.health >= player.max_health:
            # The Master Blade at full health: a beam of light from the blade
            # too (a melee attack: the same damage multiplier as the slash)
            start = player.sprite_center + player.aim * (melee["inner"] + 18)
            self.slashes.append(Weapons.SwordBeam(start, player.aim, beam, beam["damage"] * player.damage_multiplier,
                                                  self.room.wall_rects, self.room.rect))
            self.slashes[-1].crit_rate = crit   # (The blade's beam crits as its slash does)
            Sound.play("sword_beam")
        Sound.play("sword_slash")
        return True

    def update_slashes(self, dt):
        """Each slash follows the player; while it's swinging it hurts each
        enemy it touches (once) and destroys enemy bullets that can be."""
        for slash in self.slashes:
            slash.update(dt, self.player.sprite_center)
            if not slash.active:
                continue
            for enemy in list(self.enemies):
                if enemy in slash.hit or not enemy.targetable or not slash.touches(enemy.hitbox):
                    continue
                slash.hit.add(enemy)
                if getattr(slash, "nihility", False):
                    if self.nihility_strike(enemy, slash):
                        self.spend_nihility()
                    continue
                damage, crit = slash.damage, False
                if getattr(slash, "skill", False):      # (Flash Step's: skill damage bonuses too)
                    damage = round(damage * self.skill_damage_factor(enemy))
                else:
                    damage, crit = self.attack_damage(enemy, damage, getattr(slash, "death_shadow", False),
                                                      getattr(slash, "crit_rate", 0.0))
                if self.land_attack(enemy, damage, slash.aim, crit):
                    self.on_enemy_killed(enemy)
                    if (getattr(slash, "flash", False) and not getattr(slash, "streaked", False)
                            and self.player.has_skill("kill_streak")):
                        self.kill_streak(slash)
                elif getattr(slash, "stealth_stun", False):
                    enemy.set_stunned(SkillTree.STUNNING_SHADOWS_TIME)     # Stunning Shadows
            for shot in list(self.projectiles):
                if getattr(shot, "destroyable", False) and slash.covers(shot.pos, getattr(shot, "radius", 6)):
                    self.pops.append([pygame.math.Vector2(shot.pos), Weapons.Slash.COLOR, POP_TIME])
                    shot.kill()
        self.slashes = [s for s in self.slashes if not s.done]

    def update_beam(self, dt, holding, was_firing):
        """A beam weapon (e.g. the Laser Rifle): while the button is held, a
        laser runs from the aim arrow to the first wall or enemy in reach,
        doing its weapon's damage every tick to whatever it touches (more the
        longer it stays on one target: beam_ramp_factor). Firing
        builds heat; at full heat it overheats, and won't fire again until
        it has cooled all the way down. Heat cools while not firing (with
        any weapon in hand)."""
        player = self.player
        spec = player.weapon.beam
        cool_time = spec["cool_time"] if spec else 2.0
        if player.overheated or spec is None or not holding or not player.is_alive:
            self.reset_beam_ramp()              # (Stopped firing: the ramp starts over)
        if player.overheated:
            player.heat -= dt / (spec["overheat_time"] if spec else cool_time)
            if player.heat <= 0:
                player.heat, player.overheated = 0.0, False
            return
        if spec is None or not holding or not player.is_alive:
            player.heat = max(0.0, player.heat - dt / cool_time)
            return
        player.heat += dt / player.beam_heat_time(spec)     # (Longer with Beam Cooling Boons)
        if player.heat >= 1.0:
            player.heat, player.overheated = 1.0, True
            self.reset_beam_ramp()
            Sound.play("rifle_overheat")
            self.texts.add(Pickups.FloatingText(
                "OVERHEATED", (player.pos.x, player.rect.top - 10), BEAM_HOT_COLOR))
            return
        if not was_firing:
            Sound.play("rifle_start")
            self.beam_tick = 0.0                # The first tick lands straight away
        start = player.sprite_center + player.aim * Player.AIM_ORBIT_RADIUS
        end, target = self.trace_beam(start, player.aim, spec["range"])
        self.beam = (start, end, target)
        self.track_beam_ramp(dt, target, spec)
        stun = player.stunning_attack           # (Stunning Shadows: this tick ends invisibility)
        death = player.death_shadow_attack      # (Death Shadow: likewise)
        self.beam_tick -= dt
        if self.beam_tick <= 0:
            self.beam_tick += spec["tick"] / player.attack_speed
            if target is not None:
                # (Fractions kept: the Laser Pistol's ticks are 3.1; times its ramp-up)
                damage, _ = self.attack_damage(target, player.weapon.damage * player.damage_multiplier
                                               * self.beam_ramp_factor(spec),
                                               death)          # (No crit rate: beams never crit)
                damage = max(1, damage)
                # No knockback: a constant beam would otherwise shove enemies away
                if target.take_damage(damage, None):
                    self.on_enemy_killed(target)
                else:
                    if stun:
                        target.set_stunned(SkillTree.STUNNING_SHADOWS_TIME)    # Stunning Shadows
                    # No full white hit flash every tick either: the enemy gets
                    # a soft glow in the beam's color instead (see draw_beam)
                    # (the enemy redraws later this frame, so this takes effect at once)
                    target.hit_flash = 0.0
        player.break_vanish()                   # (Vanish: attacking ends it, after the first tick's Stealth Strike)

    def reset_beam_ramp(self):
        """A beam's ramp-up starts over (it stopped firing)."""
        self.beam_ramp = {"target": None, "time": 0.0, "away": 0.0}

    def track_beam_ramp(self, dt, target, spec):
        """The beam's on `target` (an enemy, or None) this frame: time on the
        same one builds the ramp-up; another one starts it over; off every
        enemy for more than BEAM_RAMP_GRACE seconds, it starts over too. (A
        boss's body segments count as the boss.)"""
        ramp = self.beam_ramp
        owner = target.boss if isinstance(target, Enemy.ScourgeSegment) else target
        if owner is None:
            ramp["away"] += dt
            if ramp["away"] > Weapons.BEAM_RAMP_GRACE:
                self.reset_beam_ramp()
            return
        if owner is not ramp["target"]:
            ramp["target"], ramp["time"] = owner, 0.0
        else:
            ramp["time"] += dt
        ramp["away"] = 0.0

    def beam_ramp_factor(self, spec=None):
        """How many times its damage a beam's ticks deal now: from
        BEAM_RAMP_START, rising over its "ramp_time" on one target to
        BEAM_RAMP_MAX."""
        spec = spec or self.player.weapon.beam
        if not spec or not spec.get("ramp_time"):
            return 1.0
        share = min(1.0, self.beam_ramp["time"] / spec["ramp_time"])
        return Weapons.BEAM_RAMP_START + (Weapons.BEAM_RAMP_MAX - Weapons.BEAM_RAMP_START) * share

    def trace_beam(self, start, direction, reach, step=6):
        """Follow a laser from `start` along `direction` (a unit vector):
        where it stops (the first wall, enemy, or anything of an enemy's
        that stops shots, or `reach` pixels) and the enemy it hit, if any.
        Like shots, it passes over open air and water."""
        point = pygame.math.Vector2(start)
        room = self.room
        for _ in range(int(reach / step)):
            col, row = int(point.x) // Room.TILE_SIZE, int(point.y) // Room.TILE_SIZE
            if room.is_wall(col, row) or not room.rect.collidepoint(point):
                return point, None
            probe = pygame.Rect(0, 0, 4, 4)
            probe.center = (round(point.x), round(point.y))
            for enemy in self.enemies:
                if enemy.blocks_shot(probe):
                    return point, None
                if enemy.targetable and enemy.hitbox.collidepoint(point):
                    return point, enemy
            point += direction * step
        return point, None

    def draw_beam(self, surface):
        """A beam weapon's laser: a soft glow, a bright core and a white
        center that flickers, with a spark where it hits (thicker and brighter
        as it ramps up). An enemy it's on
        glows softly in the beam's color (instead of flashing white)."""
        if self.beam is None:
            return
        start, end, target = self.beam
        hit = target is not None
        color = self.player.weapon.color
        width = self.player.weapon.beam["width"] if self.player.weapon.beam else 4
        # Ramping up: thicker and brighter (up to twice as thick at full)
        ramp = 0.0
        if self.player.weapon.beam:
            low, high = Weapons.BEAM_RAMP_START, Weapons.BEAM_RAMP_MAX
            ramp = (self.beam_ramp_factor() - low) / (high - low) if high > low else 0.0
        width = round(width * (1 + ramp))
        flicker = 0.8 + 0.2 * math.sin(pygame.time.get_ticks() / (25 - 10 * ramp))
        layer = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        pygame.draw.line(layer, (*color, round((80 + 60 * ramp) * flicker)), start, end, width + 8)
        pygame.draw.line(layer, (*color, 230), start, end, width)
        pygame.draw.line(layer, (255, 245, 255, 255), start, end, max(1, width // 2))
        spark = round((7 if hit else 4) * flicker)
        pygame.draw.circle(layer, (*color, 160), end, spark + 4)
        pygame.draw.circle(layer, (255, 255, 255, 230), end, spark)
        if target is not None and target.alive():
            glow = pygame.mask.from_surface(target.image).to_surface(
                setcolor=(*color, round(BEAM_TINT_ALPHA * flicker)), unsetcolor=(0, 0, 0, 0))
            surface.blit(glow, target.rect)
        surface.blit(layer, (0, 0))

    def draw_heat_bar(self, surface):
        """Under the player while a beam weapon has any heat: filling up
        orange to red as it heats; flashing while overheated. (While a bow's
        drawn: its draw, filling, then gold and pulsing once full.)"""
        player = self.player
        if player.weapon.bow is not None and player.bow_charge is not None:
            bar = pygame.Rect((0, 0), HEAT_BAR_SIZE)
            bar.midtop = (player.rect.centerx, player.rect.bottom + 2)
            pygame.draw.rect(surface, HEAT_BAR_BG, bar)
            fill = bar.inflate(-2, -2)
            share = player.bow_share
            fill.width = round(fill.width * share)
            color = BOW_BAR_COLOR
            if share >= 1.0:
                color = BOW_BAR_FULL if (pygame.time.get_ticks() // 120) % 2 else (255, 245, 200)
            if fill.width > 0:
                pygame.draw.rect(surface, color, fill)
            pygame.draw.rect(surface, HEAT_BAR_BORDER, bar, width=1)
            return
        if player.weapon.beam is None or player.heat <= 0:
            return
        bar = pygame.Rect((0, 0), HEAT_BAR_SIZE)
        bar.midtop = (player.rect.centerx, player.rect.bottom + 2)
        pygame.draw.rect(surface, HEAT_BAR_BG, bar)
        fill = bar.inflate(-2, -2)
        fill.width = round(fill.width * min(1.0, player.heat))
        if player.overheated:
            color = BEAM_HOT_COLOR if (pygame.time.get_ticks() // 150) % 2 else HEAT_BAR_BG
        else:
            t = player.heat
            color = tuple(round(a + (b - a) * t) for a, b in zip(HEAT_BAR_COOL, BEAM_HOT_COLOR))
        if fill.width > 0:
            pygame.draw.rect(surface, color, fill)
        pygame.draw.rect(surface, HEAT_BAR_BORDER, bar, width=1)

    def show_gold_pickup(self, coin):
        """The "+N gold" over a coin just picked up. Coins collected close
        together (e.g. a chest's gold bursting out as several coins) add up
        in one text showing their total, rather than each showing only its
        own share on top of one another."""
        text = self.gold_text
        if text is not None and text.alive() and text.age < GOLD_TEXT_MERGE_TIME:
            self.gold_text_total += coin.amount
            text.set_text(f"+{self.gold_text_total} gold")
            return
        self.gold_text_total = coin.amount
        self.gold_text = Pickups.FloatingText(
            f"+{coin.amount} gold", (coin.pos.x, coin.pos.y - 16), Pickups.GOLD_TEXT_COLOR)
        self.texts.add(self.gold_text)

    def open_chest(self, chest):
        """E on a chest: it opens, and its weapon (or consumable) hops up and
        lands on top of it, or its gold bursts out as coins (which slide to
        the player)."""
        pickup = chest.open()
        coins = chest.take_gold(self.room.walls)
        self.give_vat_slips(chest)          # (A Lab floor with the Specimen Vault: a Torn Slip)
        if self.trap is not None and hasattr(self.trap, "chest_opened"):
            self.trap.chest_opened(chest)       # (The Rolling Gauntlet's ball stops)
        Sound.play("menu_select")
        if pickup is not None:
            self.objects.add(pickup)
            print(f"Opened a chest: {pickup.weapon.name}.")
        if coins:
            self.coins.add(*coins)
            print(f"Opened a chest: {sum(c.amount for c in coins)} gold.")

    def take_consumable(self, pickup):
        """E on a consumable on the floor (out of a chest): into the
        player's pack, unless they already carry as many as they can."""
        player, item = self.player, pickup.consumable
        have = player.consumables.get(item.id, 0)
        where = (player.pos.x, player.rect.top - 10)
        if have >= item.max_stack:
            self.texts.add(Pickups.FloatingText(f"Can't carry more {item.name}s", where,
                                                CONSUMABLE_WAIT_COLOR, lifetime=1.2))
            return None
        player.consumables[item.id] = have + 1
        pickup.kill()
        Sound.play("skill_unlock")
        self.texts.add(Pickups.FloatingText(f"+1 {item.name} ({item.key_name})", where,
                                            WEAPON_TEXT_COLOR, lifetime=1.4))
        print(f"Took a {item.name} ({have + 1} now).")
        return None

    def swap_weapon(self, pickup):
        """E on a weapon on the floor: take it, into the player's hand. Into
        the empty slot if there is one (switching to it: the one that was in
        hand stays in the other slot); otherwise it replaces the active
        slot's weapon, which is left lying in its place."""
        player = self.player
        slot = player.empty_slot()
        if slot is not None:
            player.weapons[slot] = pickup.weapon
            pickup.kill()
            player.switch_weapon()          # (To the new one)
            self.beam = None
            Sound.play("skill_unlock")
            self.texts.add(Pickups.FloatingText(
                f"{pickup.weapon.name} (Q to switch back)", (player.pos.x, player.rect.top - 10),
                Weapons.rarity_color(pickup.weapon), lifetime=1.6))
            print(f"Took the {pickup.weapon.name} (into the empty slot, in hand).")
            return None
        old, player.weapon = player.weapon, pickup.weapon
        pickup.set_weapon(old)
        # A slow weapon's cooldown doesn't carry over onto a quick one
        player.shot_cooldown_left = min(player.shot_cooldown_left, player.weapon.cooldown)
        Sound.play("skill_unlock")
        self.texts.add(Pickups.FloatingText(
            player.weapon.name, (player.pos.x, player.rect.top - 10),
            Weapons.rarity_color(player.weapon), lifetime=1.4))
        print(f"Equipped {player.weapon.name} (left {old.name} on the floor).")

    def switch_weapon(self):
        """Q: switch to the weapon in the other slot (nothing if it's empty)."""
        player = self.player
        if not player.switch_weapon():
            return
        self.beam = None                    # (A laser stops as it's put away)
        self.reset_beam_ramp()
        Sound.play("menu_select")
        self.texts.add(Pickups.FloatingText(
            player.weapon.name, (player.pos.x, player.rect.top - 10),
            Weapons.rarity_color(player.weapon), lifetime=1.0))

    def open_shop(self, merchant, free=False):
        """The merchant's "Let's shop": open his shop screen (the game waits).
        `free`: redeeming the Finished Contract (the next thing's free)."""
        self.shop_ui = Shop.ShopUI(self, self.room.shop_stock, free=free)
        if free:
            self.shop_ui.say("Pick any one thing: it's yours, free.", Shop.GOOD)

    def open_retrain(self, master, price):
        """The Old Master's Retrain (already paid for): his window, in the
        shop screen's place (the game waits). He speaks again once it closes
        (SpecialRooms.RetrainUI.after_close)."""
        self.shop_ui = SpecialRooms.RetrainUI(self, master, price)
        self.player.moving = False

    def master_service(self, service, master):
        """The Old Master does one of his services for the player (already
        paid for: see SpecialRooms.OldMaster): "masters_weapon" (his Master
        Blade, once a run), "spar" (a Boon of SpecialRooms.SPAR_BOONS, by
        rarity) or "old_weapon" (a melee weapon, by rarity like any found
        weapon); a weapon is set down in front of him. Returns
        what he says after. (Retrain: open_retrain.)"""
        player = self.player
        if service == "masters_weapon":
            weapon = Weapons.get("master_blade")
            player.master_blade_bought = True       # (Once a run: never offered again)
            self.set_down_weapon(weapon, master)
            Sound.play("skill_unlock")
            print("Bought the Master Blade from the Old Master.")
            return ["This was my own blade. I've no more use for it - but you do.",
                    "Fight unhurt, and it will answer you with light."]
        if service == "spar":
            boon_id = Boons.random_boon(pool=SpecialRooms.SPAR_BOONS)
            Boons.grant(player, boon_id)
            boon = Boons.get(boon_id)
            Sound.play("sword_slash")
            Sound.play("skill_unlock")
            self.announce(f"{boon.name}!", boon.rarity.color)
            print(f"Sparred with the Old Master: {boon.name} ({boon.summary(player.boons[boon_id])}).")
            return ["Not bad at all. You'll remember that bout.", f"You gained a {boon.name}."]
        melee = [w for w in Weapons.CHEST_WEAPONS if Weapons.WEAPONS[w].melee is not None]
        weapon = Weapons.get(Weapons.random_weapon(pool=melee))
        self.set_down_weapon(weapon, master)
        Sound.play("skill_unlock")
        print(f"Bought an old weapon from the Old Master: the {weapon.name}.")
        return [f"Here: the {weapon.name}. It served me well. Treat it better than I did."]

    # --- Allies (Allies.py): Sail, Ophelia, Therion -------------------------- #
    def recruit_ophelia(self, cleric):
        """The Cleric joins the player (as Ophelia), floor to floor, where
        she stood."""
        self.room.cleric_state = "joined"
        cleric.kill()
        self.add_ally(Allies.OpheliaAlly(self, cleric.feet))
        Sound.play("skill_unlock")
        self.announce("Ophelia joined you!", (255, 225, 140))
        print("Ophelia joins the player as an ally.")

    def recruit_sail(self, traveler):
        """The Collapsed Traveler's offer accepted: Sail joins the player
        for the rest of the floor, where he stood."""
        self.room.traveler_state = "joined"
        traveler.kill()
        self.add_ally(Allies.SailAlly(self, traveler.feet))
        self.start_ally_music()             # (Devil Trigger, while he's along)
        Sound.play("skill_unlock")
        self.announce("Sail joined you!", (230, 120, 110))
        print("Sail joins the player as an ally.")

    def recruit_therion(self, rogue):
        """The Rogue joins the player (as Therion), floor to floor, where he
        stood. (His room won't come up again this run: Player.therion_floor.)"""
        self.room.rogue_state = "joined"
        rogue.kill()
        self.player.therion_floor = Progression.depth
        self.add_ally(Allies.TherionAlly(self, rogue.feet))
        Sound.play("skill_unlock")
        self.announce("Therion joined you!", (200, 150, 255))
        print("Therion joins the player as an ally.")

    def add_ally(self, ally):
        """`ally` joins the player. Only one travels with them at a time: if
        another's already along, once this conversation's over the player
        picks which of the two leaves (ally_choice_dialogue)."""
        old = self.ally if self.ally is not None and not self.ally.leaving else None
        self.ally = ally
        if old is not None and old is not ally:
            self.ally_choice = (old, ally)

    def ally_choice_dialogue(self):
        """Two allies at once: who's sent away? (Leaving it unanswered asks again.)"""
        old, new = self.ally_choice
        self.ally_choice = None

        def chose(choice):
            if choice is None:
                self.ally_choice = (old, new)   # (Asked again: someone has to go)
                return None
            send, keep = (old, new) if choice == 0 else (new, old)
            self.ally = keep
            self.dismiss_ally(send)
            return None
        return Dialogue.Dialogue("Companions", [
            f"Only one companion can travel with you at a time. {old.NAME} and {new.NAME} "
            "can't both come along.", "Who should leave?"],
            choices=[f"Send {old.NAME} away", f"Send {new.NAME} away"], on_close=chose)

    def dismiss_ally(self, ally):
        """`ally` is sent away: a word, then they walk out of the room
        (departing_allies, till they're gone). Anyone fighting them turns back
        to the player; Devil Trigger fades if it was Sail."""
        ally.dismiss()
        self.departing_allies.append(ally)
        for enemy in self.enemies:
            if enemy.target is ally:
                enemy.target = self.player
        if ally.THEME and not (self.ally is not None and self.ally.THEME):
            self.end_ally_music()

    def hazard_zones(self):
        """Where attacks are about to land in this room (the enemies' and the
        trap's warnings: hazard_zones), for allies to keep out of."""
        zones = []
        for enemy in self.enemies:
            zones += enemy.hazard_zones()
        if self.trap is not None and hasattr(self.trap, "hazard_zones"):
            zones += self.trap.hazard_zones()
        return zones

    def choose_enemy_target(self, enemy):
        """Who `enemy` fights: the player, or (a regular enemy, not a boss)
        an ally that's more than ALLY_AGGRO_TILES nearer to it than the
        player is, as if they were the player. It only switches between
        attacks, and never lets go of a player it's grappling."""
        ally = self.ally
        player = self.player
        if ally is None or ally.leaving or enemy.IS_BOSS:
            if enemy.target is not player and isinstance(enemy.target, Allies.Ally):
                enemy.target = player
            return
        if enemy.attack_in_progress or getattr(player, "grappled_by", None) is enemy:
            return
        here = enemy.pos
        nearer = here.distance_to(player.pos) - here.distance_to(ally.pos)
        enemy.target = ally if nearer > ALLY_AGGRO_TILES * Room.TILE_SIZE else player

    def update_ally(self, dt):
        """The ally's turn: they follow, fight, or leave; brought near the
        floor's portal, they say goodbye (ally_farewell)."""
        for leaving in list(self.departing_allies):     # (Sent away: walking out)
            leaving.update(dt)
            if leaving.gone:
                self.departing_allies.remove(leaving)
        ally = self.ally
        if ally is None:
            return
        ally.update(dt)
        if ally.gone:
            self.ally = None
            self.end_ally_music()           # (Devil Trigger fades out; the biome's back)
            for enemy in self.enemies:      # (Anyone after them turns back to the player)
                if enemy.target is ally:
                    enemy.target = self.player
        elif ally.farewell_check():
            self.ally_farewell()

    def ally_farewell(self):
        """Near the portal: the ally says goodbye (their own words, and
        anything they give: Ally.farewell_dialogue), then leaves."""
        ally = self.ally
        ally.farewell_said = True
        self.open_dialogue(ally.farewell_dialogue(self))

    # --- The Specimen Vault (the Lab: SpecialRooms.VatTank / VatConsole) ------- #
    VAT_GOLD = (150, 250)               # Gold it may give (before Progression.gold), in a burst of coins
    VAT_POTIONS = (1, 3)                # ...or this many potions...
    VAT_POTION_WEIGHTS = [("healing_potion", 40), ("cleansing_potion", 30), ("haste_potion", 20),
                          ("shield_potion", 10)]
    VAT_STRENGTH = 2.0                  # ...or an enemy this many times as strong (health and damage),
                                        # worth this many times the XP and gold

    def give_vat_slips(self, chest):
        """A reward chest opened: if its room is one of the Specimen Vault's
        (Dungeon.slip_rooms) and hasn't given them yet, its Torn Slip(s): a
        password slot and that slot's digit (shown as "2-7"), into the
        player's Quest Items."""
        dungeon = self.dungeon
        coord = getattr(chest, "reward_coord", None)
        if (coord is None or dungeon is None or dungeon.vat_coord is None or coord in self.slips_given
                or coord not in dungeon.slip_rooms):
            return
        if dungeon.rooms[dungeon.vat_coord].vat_state == "open":
            return                          # (Opened already: no use for them now)
        self.slips_given.add(coord)
        player = self.player
        for slot in dungeon.slip_rooms[coord]:
            digit = int(dungeon.vat_password[slot - 1])
            player.lab_slips[slot] = digit
            player.quest_items.add(QuestItems.LAB_SLIPS[slot - 1])
            self.texts.add(Pickups.FloatingText(f"Torn Slip: {slot}-{digit}", (player.pos.x, player.rect.top - 44),
                                                (220, 210, 160), lifetime=2.2))
            print(f"A Torn Slip in the chest: {slot}-{digit}.")
        Sound.play("skill_unlock")

    def take_vat_slips(self):
        """The Torn Slips leave the player (the vat's opened, or they've left the floor)."""
        player = self.player
        player.lab_slips = {}
        player.quest_items -= set(QuestItems.LAB_SLIPS)

    def vat_save_data(self):
        """The Specimen Vault's state for the run's save ({"state", "tries"}),
        or None if this floor has none."""
        dungeon = self.dungeon
        if dungeon is None or dungeon.vat_coord is None:
            return None
        room = dungeon.rooms[dungeon.vat_coord]
        return {"state": room.vat_state, "tries": room.vat_tries}

    def open_vat_console(self, console):
        """The console's password screen (in the shop screen's place)."""
        self.shop_ui = SpecialRooms.VatConsoleUI(self, console)

    def open_vat(self, console):
        """The right password: the vat opens and drains (SpecialRooms.VAT_DRAIN_TIME),
        then gives (vat_reward). The Torn Slips are no use any more."""
        room = console.room
        room.vat_state = "open"
        self.take_vat_slips()
        self.vat_reward_due = SpecialRooms.VAT_DRAIN_TIME
        Sound.play("door_close")
        Sound.play("beam_charge")
        print("The vat opens.")

    def update_vat(self, dt):
        """The opened vat draining: once it's done, it gives (vat_reward)."""
        if self.vat_reward_due is None or self.room.vat_spot is None:
            return
        self.vat_reward_due -= dt
        if self.vat_reward_due <= 0:
            self.vat_reward_due = None
            self.vat_reward()

    def vat_reward(self):
        """What the drained vat gives, at random (each as likely): a burst of
        gold, 1-3 potions, a weapon, or one enemy of any type, out of it and
        VAT_STRENGTH times as strong (and as rewarding)."""
        room = self.room
        out = pygame.math.Vector2(room.vat_spot) - (0, 50)       # (Out of the vat's middle)
        avoid = ([self.player.hitbox.inflate(2 * REWARD_CLEARANCE, 2 * REWARD_CLEARANCE)]
                 + [n.hitbox.inflate(16, 16) for n in self.npcs]
                 + [o.hitbox.inflate(10, 10) for o in self.objects])
        landing = pygame.math.Vector2(room.vat_spot) + (0, Room.TILE_SIZE * 2.6)

        def spot():
            tile = room.tile_near(landing, avoid, margin=0)
            point = pygame.math.Vector2(Room.tile_rect(*tile).center) if tile is not None else landing
            avoid.append(pygame.Rect(point.x - 20, point.y - 20, 40, 40))
            return point
        kind = random.choice(("gold", "potions", "weapon", "enemy"))
        Sound.play("orb_burst")
        self.pops.append([out.copy(), SpecialRooms.VAT_LIQUID, 0.5])
        if kind == "gold":
            total = Progression.gold(random.randint(*self.VAT_GOLD))
            count = 8
            for i in range(count):
                share = total // count + (1 if i < total % count else 0)
                self.coins.add(Pickups.Coin(landing + (random.uniform(-30, 30), random.uniform(-10, 10)),
                                            share, room.walls))
            self.texts.add(Pickups.FloatingText(f"+{total} gold!", (landing.x, landing.y - 30),
                                                Pickups.GOLD_TEXT_COLOR, lifetime=1.8))
            Sound.play("coin_pickup")
            print(f"The vat gives {total} gold.")
        elif kind == "potions":
            names, weights = zip(*self.VAT_POTION_WEIGHTS)
            got = random.choices(names, weights=weights, k=random.randint(*self.VAT_POTIONS))
            for item_id in got:
                self.objects.add(Pickups.ConsumablePickup(spot(), Consumables.get(item_id), hop_from=out))
            Sound.play("skill_unlock")
            print(f"The vat gives {len(got)} potion(s): {', '.join(got)}.")
        elif kind == "weapon":
            weapon = Weapons.get(Weapons.random_weapon())
            self.objects.add(Pickups.WeaponPickup(spot(), weapon, hop_from=out))
            self.texts.add(Pickups.FloatingText(weapon.name, (landing.x, landing.y - 30),
                                                Weapons.rarity_color(weapon), lifetime=1.8))
            Sound.play("skill_unlock")
            print(f"The vat gives a {weapon.rarity.name} {weapon.name}.")
        else:
            self.release_vat_enemy(spot())

    def vat_enemy_types(self):
        """Every regular enemy type in the game (every biome's)."""
        return list(dict.fromkeys(t for t, _ in ENEMY_SPAWN_WEIGHTS + [w for ws in BIOME_SPAWN_WEIGHTS.values()
                                                                        for w in ws]))

    def release_vat_enemy(self, where):
        """One enemy of any type out of the vat: VAT_STRENGTH times the
        health and damage of its kind on this floor, and worth that many
        times the XP and gold."""
        kind = random.choice(self.vat_enemy_types())
        enemy = kind(where, self.room, self.player, self.projectiles, self.enemies)
        strength = self.VAT_STRENGTH
        enemy.vat_strength = strength
        enemy.max_health = max(1, round(enemy.max_health * strength))
        enemy.health = enemy.max_health
        enemy.XP_REWARD = round(type(enemy).XP_REWARD * strength)
        low, high = type(enemy).GOLD_RANGE
        enemy.GOLD_RANGE = (round(low * strength), round(high * strength))
        Sound.play("roar")
        self.announce(f"Something climbs out of the vat!", (230, 90, 90))
        print(f"The vat gives up a {kind.__name__}, twice as strong.")

    # --- The Dark Tablet (SpecialRooms.DarkTablet) ------------------------------ #
    def tablet_deal(self, tablet):
        """The Dark Tablet's deal taken: SpecialRooms.TABLET_COST of the
        player's max health, for good (never all of it: the tablet refuses
        first), for a random Boon of any kind. Returns the Boon."""
        player = self.player
        cost = SpecialRooms.TABLET_COST
        player.max_health -= cost
        player.health = min(player.health, player.max_health)
        boon_id = Boons.random_boon()
        Boons.grant(player, boon_id)
        boon = Boons.get(boon_id)
        tablet.room.tablet_used = True
        Sound.play("player_hurt")
        Sound.play("skill_unlock")
        self.texts.add(Pickups.FloatingText(f"-{cost} max health", (player.pos.x, player.rect.top - 10),
                                            (230, 50, 60), lifetime=1.6))
        self.texts.add(Pickups.FloatingText(boon.name, (player.pos.x, player.rect.top - 34),
                                            boon.rarity.color, lifetime=1.8))
        print(f"The Dark Tablet: -{cost} max health ({player.max_health} now), for a {boon.name}.")
        return boon

    # --- The Infernal Forge (SpecialRooms.ForgeLava) --------------------------- #
    def forge_sacrifice(self, slot, lava):
        """The player throws the weapon in `slot` into the forge's lava: the
        slot's left empty (if it was the one in hand, they switch to the
        other), and the lava takes it (then spits: forge_reward)."""
        player = self.player
        weapon = player.weapons[slot]
        if weapon is None:
            return
        if slot == player.active_slot:
            player.switch_weapon()          # (To the one they're keeping)
        player.weapons[slot] = None
        lava.take(weapon, player.sprite_center)
        print(f"Threw the {weapon.name} into the Infernal Forge.")

    def forge_value(self, weapon):
        """What the merchant would charge for `weapon` on this floor (one he
        never sells: by its rarity, SpecialRooms.FORGE_FALLBACK_PRICES)."""
        base = Shop.WEAPON_PRICES.get(weapon.id)
        if base is None:
            base = SpecialRooms.FORGE_FALLBACK_PRICES.get(weapon.rarity.id, 300)
        return Progression.price(base)

    def forge_reward(self, weapon, lava):
        """The lava spits back what it made of `weapon`: another weapon of
        its class (FORGE_WEAPON_CHANCE, if its class has another; picked by
        rarity), else gold worth what the merchant would charge for it here
        (forge_value), landing on the bridge's end."""
        player = self.player
        cls = SpecialRooms.forge_class(weapon)
        pool = [w for w in Weapons.CHEST_WEAPONS
                if w != weapon.id and SpecialRooms.forge_class(Weapons.WEAPONS[w]) == cls]
        landing = pygame.math.Vector2(lava.spot)
        if pool and random.random() < SpecialRooms.FORGE_WEAPON_CHANCE:
            new = Weapons.get(Weapons.random_weapon(pool=pool))
            self.objects.add(Pickups.WeaponPickup(landing, new, hop_from=lava.spit))
            self.texts.add(Pickups.FloatingText(new.name, (landing.x, landing.y - 40),
                                                Weapons.rarity_color(new), lifetime=1.8))
            Sound.play("skill_unlock")
            print(f"The forge spits out a {new.rarity.name} {new.name} for the {weapon.name}.")
            return
        total = self.forge_value(weapon)
        count = max(1, min(total, random.randint(5, 9)))
        for i in range(count):
            share = total // count + (1 if i < total % count else 0)
            coin = Pickups.Coin(landing + (random.uniform(-14, 14), random.uniform(-6, 10)), share, self.room.walls)
            out = pygame.math.Vector2(random.uniform(-0.8, 0.8), 1).normalize()     # (Out onto the bridge)
            coin.velocity = out * random.uniform(0.6, 1.2) * Pickups.COIN_POP_SPEED[1]
            self.coins.add(coin)
        self.texts.add(Pickups.FloatingText(f"+{total} gold!", (landing.x, landing.y - 40),
                                            Pickups.GOLD_TEXT_COLOR, lifetime=1.8))
        Sound.play("coin_pickup")
        print(f"The forge spits out {total} gold for the {weapon.name}.")

    def set_down_weapon(self, weapon, npc):
        """`weapon` hops out of `npc`'s hands onto the floor a tile in front
        of (below) them, clear of the player and anything else lying there."""
        player = self.player
        avoid = ([player.hitbox.inflate(2 * REWARD_CLEARANCE, 2 * REWARD_CLEARANCE), npc.hitbox.inflate(10, 10)]
                 + [o.hitbox.inflate(10, 10) for o in self.objects if hasattr(o, "hitbox")])
        mouth = pygame.math.Vector2(npc.hitbox.centerx, npc.hitbox.bottom + Room.TILE_SIZE)
        tile = self.room.tile_near(mouth, avoid, margin=0)
        spot = Room.tile_rect(*tile).center if tile is not None else tuple(mouth)
        self.objects.add(Pickups.WeaponPickup(spot, weapon, hop_from=npc.hitbox.center))

    def open_table(self, gambler):
        """The Gambler's table: the wager, then a hand of blackjack (in the
        shop screen's place: the game waits)."""
        self.shop_ui = Blackjack.TableUI(self, gambler)

    def announce(self, text, color=None, lifetime=1.6):
        """A line of text floating up over the player."""
        self.texts.add(Pickups.FloatingText(text, (self.player.pos.x, self.player.rect.top - 10),
                                            color or Pickups.GOLD_TEXT_COLOR, lifetime=lifetime))

    def close_shop(self):
        """The shop screen (or whatever window took its place) closed: the
        conversation it leads back to, if any, else the Merchant's contract
        offer if it's due."""
        after =getattr(self.shop_ui, "after_close", None)     # (The Gambler's table: back to him)
        self.shop_ui = None
        self.fire_held_back = True          # The click that closed it doesn't fire
        if after is not None:
            self.open_dialogue(after())
            return
        if self.contract_offer_due():
            self.offer_contract()

    def maybe_stock_new_contract(self, room):
        """Once Ridico's beaten (and the Merchant class isn't unlocked yet),
        a shop sometimes has the New Contract (decided once per shop)."""
        if getattr(room, "contract_rolled", False):
            return
        room.contract_rolled = True
        if (self.player.ridico_beaten and not Save.class_unlocked("Merchant")
                and random.random() < QuestItems.NEW_CONTRACT_CHANCE):
            room.shop_stock.append(Shop.ShopItem("contract", QuestItems.NEW_CONTRACT,
                                                 QuestItems.NEW_CONTRACT_PRICE))
            print("The merchant has something new in stock...")

    def contract_offer_due(self):
        """The Merchant's offer (the Unfulfilled Contract): in the first tier,
        once the player's spent QuestItems.CONTRACT_SPEND gold with him, if
        they don't have it yet. (Turned down, he asks again next time.)"""
        player = self.player
        return (Biome.tier_of_floor(Progression.depth) == 1
                and player.merchant_spent >= QuestItems.CONTRACT_SPEND
                and QuestItems.CONTRACT not in player.quest_items)

    def pray_at_altar(self, altar):
        """A Profaned Altar: would they pray, and lose how much health for it?
        (PRAYER_COST of their most health, times the prayer it would be. It
        can kill them.)"""
        player = self.player
        cost = round(player.max_health * PRAYER_COST * (player.prayers + 1))

        def answered(choice):
            if choice != 0:
                return None
            player.prayers += 1
            lost = min(cost, player.health)
            player.health -= lost               # (At 0, they die: see update)
            altar.drain()
            Sound.play("player_hurt")
            self.texts.add(Pickups.FloatingText(
                f"-{lost}", (player.pos.x, player.rect.top - 10), (230, 50, 60), lifetime=1.4))
            print(f"Prayed at the altar ({player.prayers} prayers): -{lost} health.")
            if not player.is_alive:
                return None                     # (The altar took all they had)
            if player.prayers >= PRAYERS_FOR_ICON and QuestItems.ICON not in player.quest_items:
                player.quest_items.add(QuestItems.ICON)
                Sound.play("skill_unlock")
                item = QuestItems.get(QuestItems.ICON)
                self.texts.add(Pickups.FloatingText(
                    item.name, (player.pos.x, player.rect.top - 30),
                    Pickups.GOLD_TEXT_COLOR, lifetime=1.8))
                print(f"Got the {item.name} (see Quest Items).")
                return Dialogue.Dialogue(ALTAR_SPEAKER, ALTAR_GIFT)
            pages = ALTAR_SILENT if QuestItems.ICON in player.quest_items else ALTAR_ANSWERED
            return Dialogue.Dialogue(ALTAR_SPEAKER, pages)

        return Dialogue.Dialogue(ALTAR_SPEAKER, ALTAR_PAGES,
                                 choices=[f"Pray (lose {cost} health)", "Leave"],
                                 on_close=answered)

    def dig_grave(self, grave):
        """A grave: dig it up? What's buried there (SpecialRooms.GRAVE_ODDS)
        comes up: nothing, gold, a consumable, or the dead."""
        def answered(choice):
            if choice != 0:
                return None
            grave.dig()
            Sound.play("dig")
            odds = SpecialRooms.GRAVE_ODDS
            outcome = random.choices(list(odds), list(odds.values()))[0]
            self.grave_outcome(grave, outcome)
            return None

        return Dialogue.Dialogue(GRAVE_SPEAKER, GRAVE_PAGES, choices=["Dig it up", "Leave"],
                                 on_close=answered)

    def grave_outcome(self, grave, outcome):
        """What a dug-up grave turns up: nothing; gold, bursting out of the
        pit as coins; a consumable, out onto the floor; or the dead, climbing
        out (GRAVE_ZOMBIES zombies, or an Armored Zombie: see spawn_armored_zombie)."""
        player = self.player
        pit = pygame.math.Vector2(grave.plot().center)
        where = (player.pos.x, player.rect.top - 10)
        if outcome == "nothing":
            self.texts.add(Pickups.FloatingText("Nothing but bones...", where,
                                                SLOT_NOTHING_COLOR, lifetime=1.4))
        elif outcome == "gold":
            gold = Progression.gold(player.roll_gold(*SpecialRooms.GRAVE_GOLD))
            count = min(Pickups.CHEST_GOLD_COINS, gold)
            for i in range(count):
                self.coins.add(Pickups.Coin(pit, gold // count + (1 if i < gold % count else 0),
                                            self.room.walls))
            Sound.play("coin_pickup")
            self.texts.add(Pickups.FloatingText(f"{gold} gold!", where, Pickups.GOLD_TEXT_COLOR, lifetime=1.6))
        elif outcome == "consumable":
            item = Consumables.get(random.choice(sorted(Consumables.CONSUMABLES)))
            avoid = [player.hitbox.inflate(20, 20)] + [o.hitbox.inflate(10, 10) for o in self.objects]
            tile = self.room.tile_near(pit + (0, Room.TILE_SIZE), avoid, margin=0)
            spot = Room.tile_rect(*tile).center if tile is not None else tuple(pit)
            self.objects.add(Pickups.ConsumablePickup(spot, item, hop_from=pit))
            Sound.play("skill_unlock")
            self.texts.add(Pickups.FloatingText(item.name + "!", where, Pickups.GOLD_TEXT_COLOR, lifetime=1.6))
        else:
            count = random.randint(*SpecialRooms.GRAVE_ZOMBIES) if outcome == "zombies" else 1
            for i in range(count):
                spot = pit + pygame.math.Vector2(random.uniform(-14, 14), 8 + i * 6)
                if outcome == "armored":
                    self.spawn_armored_zombie(spot)
                else:
                    Enemy.Zombie(spot, self.room, player, self.projectiles, self.enemies)
            Sound.play("roar")
            self.texts.add(Pickups.FloatingText("Something stirs!", where, GRAVE_RISE_COLOR, lifetime=1.6))
        print(f"Dug up a grave: {outcome}.")

    def spawn_armored_zombie(self, spot):
        """An Armored Zombie climbs out of a grave at `spot`."""
        return Enemy.ArmoredZombie(spot, self.room, self.player, self.projectiles, self.enemies)

    def slot_price(self, machine):
        """What `machine`'s next pull costs: SLOT_BASE_PRICE, SLOT_PRICE_STEP
        more for each pull already made, raised in deeper dungeons like any
        price, but to the nearest whole gold (Progression.exact_price)."""
        return Progression.exact_price(SpecialRooms.SLOT_BASE_PRICE
                                       + SpecialRooms.SLOT_PRICE_STEP * machine.pulls)

    def mender_service(self, service):
        """The Bone Mender does one of his services for the player (already
        paid for: see SpecialRooms.BoneMender). Returns what he says after."""
        player = self.player
        where = (player.pos.x, player.rect.top - 10)
        if service == "tend":
            amount = round(player.max_health * SpecialRooms.TEND_HEAL)
            before = player.health
            player.heal(amount)
            Sound.play("skill_unlock")
            self.texts.add(Pickups.FloatingText(f"+{player.health - before} health", where,
                                                HEAL_TEXT_COLOR, lifetime=1.6))
            return ["There. Stitched, splinted, and good as... well. Good enough."]
        if service == "surgery":
            Boons.grant(player, "health_boon")
            Sound.play("skill_unlock")
            self.texts.add(Pickups.FloatingText(f"+{Boons.HEALTH_BOON_HEALTH} max health", where,
                                                HEAL_TEXT_COLOR, lifetime=1.6))
            return ["Hold still... and done. You'll find yourself a good deal harder to kill."]
        if service == "supplies":
            count = random.randint(*SpecialRooms.SUPPLY_POTIONS)
            mender = next((n for n in self.npcs if isinstance(n, SpecialRooms.BoneMender)), None)
            kept = self.give_potions(count, mender)
            item = Consumables.get("healing_potion")
            return [f"{count} of my best. Drink them before you need them, not after."
                    + ("" if kept == count else " You can't carry them all; I've set the rest down.")]
        if service == "vapors":
            player.buffs["purifying_vapors"] = SpecialRooms.VAPORS_TIME
            Sound.play("skill_unlock")
            self.texts.add(Pickups.FloatingText("Purifying Vapors", where, HEAL_TEXT_COLOR,
                                                lifetime=1.6))
            return ["Breathe deep. Whatever festers in you will find it hard to linger, "
                    "for a while."]
        return []

    def lab_quest_due(self):
        """True if the Apothecary, met again, should ask after the Bone
        Mender: he's fled, the player hasn't her Bloodied Key yet, and she
        hasn't already told them it's too late for it (Player.lab_lost).
        Whether she gives the key: lab_key_useful."""
        player = self.player
        return (player.mender_fled and QuestItems.BLOODIED_KEY not in player.quest_items
                and not player.lab_lost and bool(Biome.tracks_of("Lab")))

    def lab_key_useful(self):
        """True while there's still a second tier's end ahead for the
        Bloodied Key to open the Lab's portal at. (In the third tier she
        doesn't give it: she laments they'll never find his lab now.)"""
        return Progression.depth <= 2 * Biome.FLOORS_PER_TIER

    def give_quest_item(self, item_id):
        """Give the player a quest item (with a sound and its name floating up)."""
        player = self.player
        player.quest_items.add(item_id)
        Sound.play("skill_unlock")
        item = QuestItems.get(item_id)
        self.texts.add(Pickups.FloatingText(item.name, (player.pos.x, player.rect.top - 30),
                                            Pickups.GOLD_TEXT_COLOR, lifetime=1.8))
        print(f"Got the {item.name} (see Quest Items).")

    def give_potions(self, count, giver=None):
        """Give the player `count` Healing Potions (from `giver`, an NPC):
        as many as they can carry, the rest set down by the giver. Returns
        how many they could carry."""
        player = self.player
        item = Consumables.get("healing_potion")
        have = player.consumables.get(item.id, 0)
        kept = max(0, min(count, item.max_stack - have))
        player.consumables[item.id] = have + kept
        for _ in range(count - kept):           # (Too many to carry: set down by them)
            avoid = ([player.hitbox.inflate(20, 20)]
                     + [o.hitbox.inflate(10, 10) for o in self.objects])
            start = giver.hitbox.center if giver else player.hitbox.center
            tile = self.room.tile_near(start, avoid, margin=0)
            spot = Room.tile_rect(*tile).center if tile is not None else start
            self.objects.add(Pickups.ConsumablePickup(spot, item, hop_from=start))
        if count:
            Sound.play("skill_unlock")
            self.texts.add(Pickups.FloatingText(f"+{count} {item.name}{'s' if count > 1 else ''}",
                                                (player.pos.x, player.rect.top - 10),
                                                HEAL_TEXT_COLOR, lifetime=1.6))
        return kept

    def apothecary_help(self, kind, apothecary):
        """The Apothecary helps the player, for free (see
        SpecialRooms.Apothecary): "heal" (APOTHECARY_HEAL of their most
        health) or "spare" (the Healing Potions she can spare: maybe none).
        Returns what she says after."""
        player = self.player
        if kind == "heal":
            before = player.health
            player.heal(round(player.max_health * SpecialRooms.APOTHECARY_HEAL))
            Sound.play("skill_unlock")
            self.texts.add(Pickups.FloatingText(f"+{player.health - before} health",
                                                (player.pos.x, player.rect.top - 10),
                                                HEAL_TEXT_COLOR, lifetime=1.6))
            return ["There, all cleaned and bandaged. Try not to reopen it too soon."]
        count = self.room.apothecary_potions
        if count <= 0:
            return ["Let me see... oh. I'm sorry - I've just used the last of it on this poultice.",
                    "I've nothing to spare after all. I really am sorry."]
        kept = self.give_potions(count, apothecary)
        return ["Here - it isn't much, but it should help in a pinch."
                + ("" if kept == count else " Your hands are full, so I'll leave it here.")]

    def use_slot_machine(self, machine):
        """A Slot Machine: pull it, for its price? Paid, its reels spin, and
        what they stop on is paid out (slot_payout)."""
        player = self.player
        price = self.slot_price(machine)
        left = SpecialRooms.SLOT_MAX_PULLS - machine.pulls

        def answered(choice):
            if choice != 0:
                return None
            if player.gold < price:
                return Dialogue.Dialogue(SLOT_SPEAKER, [f"You need {price} gold to pull it."])
            player.gold -= price
            Sound.play("coin_pickup")
            odds = SpecialRooms.SLOT_ODDS
            outcome = random.choices(list(odds), list(odds.values()))[0]
            machine.pull(outcome, lambda: self.slot_payout(machine, outcome))
            print(f"Pulled the slot machine for {price}g ({machine.pulls} pulls)...")
            return None

        pages = ["A gaudy machine, its lights winking. PULL TO WIN, says the sign on top.",
                 f"Each pull costs more than the last. ({left} pull{'s' if left != 1 else ''} left in it.)"]
        return Dialogue.Dialogue(SLOT_SPEAKER, pages, choices=[f"Pull ({price}g)", "Leave"],
                                 on_close=answered)

    def slot_payout(self, machine, outcome):
        """The reels have stopped: pay out `outcome` in front of the machine
        (gold bursting out as coins; a weapon or consumable hopping out onto
        the floor; a Boon given straight to the player), or nothing."""
        player = self.player
        mouth = pygame.math.Vector2(machine.hitbox.centerx, machine.hitbox.bottom + 16)
        where = (player.pos.x, player.rect.top - 10)
        if outcome == "nothing":
            Sound.play("menu_select")
            self.texts.add(Pickups.FloatingText("Nothing...", where, SLOT_NOTHING_COLOR, lifetime=1.3))
            print("...nothing.")
            return
        Sound.play("skill_unlock")
        avoid = [player.hitbox.inflate(20, 20)] + [o.hitbox.inflate(10, 10) for o in self.objects]
        tile = self.room.tile_near(mouth + (0, Room.TILE_SIZE), avoid, margin=0)
        spot = Room.tile_rect(*tile).center if tile is not None else tuple(mouth)
        if outcome in ("gold", "jackpot"):
            spread = SpecialRooms.SLOT_JACKPOT_GOLD if outcome == "jackpot" else SpecialRooms.SLOT_GOLD
            gold = Progression.gold(player.roll_gold(*spread))
            count = min(Pickups.CHEST_GOLD_COINS, gold)
            for i in range(count):
                amount = gold // count + (1 if i < gold % count else 0)
                self.coins.add(Pickups.Coin(mouth, amount, self.room.walls))
            text = f"Jackpot! {gold} gold!" if outcome == "jackpot" else f"{gold} gold!"
        elif outcome == "weapon":
            weapon = Weapons.get(Weapons.random_weapon())
            self.objects.add(Pickups.WeaponPickup(spot, weapon, hop_from=mouth))
            text = weapon.name + "!"
        elif outcome == "consumable":
            item = Consumables.get(random.choice(sorted(Consumables.CONSUMABLES)))
            self.objects.add(Pickups.ConsumablePickup(spot, item, hop_from=mouth))
            text = item.name + "!"
        else:
            boon_id = Boons.random_boon()          # (Rarer ones less likely)
            Boons.grant(player, boon_id)
            text = Boons.get(boon_id).name + "!"
        self.texts.add(Pickups.FloatingText(text, where, Pickups.GOLD_TEXT_COLOR, lifetime=1.6))
        print(f"...won: {text}")

    def offer_contract(self):
        """He stops them on their way out: what a spender they are, who it
        reminds him of, and would they help him with a problem?"""
        portrait = pygame.transform.scale_by(Shop.Merchant.frames()[0], 2)

        def answered(choice):
            if choice == 0:
                self.player.quest_items.add(QuestItems.CONTRACT)
                Sound.play("skill_unlock")
                item = QuestItems.get(QuestItems.CONTRACT)
                self.texts.add(Pickups.FloatingText(
                    item.name, (self.player.pos.x, self.player.rect.top - 10),
                    Pickups.GOLD_TEXT_COLOR, lifetime=1.8))
                print(f"Got the {item.name} (see Quest Items).")
                return Dialogue.Dialogue(Shop.Merchant.NAME, CONTRACT_ACCEPTED, portrait=portrait)
            return Dialogue.Dialogue(Shop.Merchant.NAME, CONTRACT_DECLINED, portrait=portrait)

        self.open_dialogue(Dialogue.Dialogue(Shop.Merchant.NAME, CONTRACT_OFFER,
                                             choices=["I'll help", "Not now"],
                                             on_close=answered, portrait=portrait))

    def place_bought_weapon(self, weapon):
        """A weapon just bought: the merchant sets it down on the floor in
        front of his counter (not on the player), hopping out from behind it."""
        room = self.room
        avoid = ([self.player.hitbox.inflate(2 * REWARD_CLEARANCE, 2 * REWARD_CLEARANCE)]
                 + [o.hitbox.inflate(10, 10) if hasattr(o, "hitbox") else o.rect.inflate(10, 10)
                    for o in self.objects])
        tile = room.tile_near(room.shop_drop, avoid, margin=0)
        where = Room.tile_rect(*tile).center if tile is not None else room.shop_drop
        merchant = next(iter(self.npcs), None)
        self.objects.add(Pickups.WeaponPickup(
            where, weapon, hop_from=merchant.hitbox.center if merchant else where))

    def use_consumable(self, item_id):
        """A consumable's key: use one, if there is one and its kind's
        cooldown is over. What happened floats up over the player."""
        used, message = Consumables.use(self.player, item_id)
        if message:
            self.texts.add(Pickups.FloatingText(
                message, (self.player.pos.x, self.player.rect.top - 10),
                HEAL_TEXT_COLOR if used else CONSUMABLE_WAIT_COLOR, lifetime=1.2))

    def debug_next_boss(self):
        """(Debug; no key calls it now: F3 opens the boss menu) A boss-test
        floor for the next boss in DEBUG_BOSS_TESTS after this floor's (the
        first one if this isn't a boss-test floor), with the player in its
        start room (a fresh one, but the same class)."""
        ids = [boss for boss, _ in DEBUG_BOSS_TESTS]
        current = self.boss_test if self.boss_test in ids else None
        boss = ids[(ids.index(current) + 1) % len(ids)] if current else ids[0]
        self.new_boss_test(boss)
        print(f"Debug: boss test ({boss}).")

    # --- Debug boss menu (F3) ---------------------------------------------- #
    BOSS_MENU_COLUMNS = 2
    # Each boss test's boss, for the menu (by its DEBUG_BOSS_TESTS id)
    BOSS_MENU_CLASSES = {"angel": "AngelBoss", "sail": "SailBoss", "guardian": "GuardianBoss",
                         "lucian": "LucianBoss", "ridico": "RidicoBoss", "scourge": "AquaticScourge",
                         "devourer": "DevourerBoss", "plague_doctor": "PlagueDoctorBoss",
                         "glitch_double": "GlitchDouble"}

    def boss_menu_entry(self, boss_id):
        """(name, biome, tier) of a boss test, for its card."""
        biome = dict(DEBUG_BOSS_TESTS)[boss_id]
        cls = getattr(Enemy, self.BOSS_MENU_CLASSES.get(boss_id, ""), None)
        name = getattr(cls, "BOSS_NAME", "") or boss_id.title()
        return name, biome, Biome.TIERS.get(biome)

    def boss_menu_ids(self):
        """The bosses in DEBUG_BOSS_TESTS, by the tier they're fought in."""
        order = [boss for boss, _ in DEBUG_BOSS_TESTS]
        return sorted(order, key=lambda b: (self.boss_menu_entry(b)[2] or 99, order.index(b)))

    def open_boss_menu(self):
        """F3 (debug): open the boss menu (or close it, if it's open)."""
        if self.boss_menu is not None:
            self.boss_menu = None
            return
        if (self.player is None or self.game_over or self.shop_ui is not None or self.dialogue is not None
                or self.boon_menu is not None or self.weapon_menu is not None or self.biome_menu is not None):
            return
        ids = self.boss_menu_ids()
        current = self.boss_test if self.boss_test in ids else None
        self.boss_menu = {"selected": ids.index(current) if current else 0, "boxes": []}

    def handle_boss_menu_event(self, event):
        """Clicks and keys while the boss menu's open: a click (or Enter, or
        Space) on a boss builds its boss-test floor; the arrows move the
        selection; Esc or F3 closes it."""
        menu = self.boss_menu
        ids = self.boss_menu_ids()
        cols = self.BOSS_MENU_COLUMNS
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_F3):
                self.boss_menu = None
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.pick_boss_test(ids[menu["selected"]])
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                menu["selected"] = (menu["selected"] + 1) % len(ids)
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                menu["selected"] = (menu["selected"] - 1) % len(ids)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                menu["selected"] = min(len(ids) - 1, menu["selected"] + cols)
            elif event.key in (pygame.K_UP, pygame.K_w):
                menu["selected"] = max(0, menu["selected"] - cols)
        elif event.type == pygame.MOUSEMOTION:
            for box, boss_id in menu["boxes"]:
                if box.collidepoint(event.pos):
                    menu["selected"] = ids.index(boss_id)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for box, boss_id in menu["boxes"]:
                if box.collidepoint(event.pos):
                    self.pick_boss_test(boss_id)
                    return

    def pick_boss_test(self, boss_id):
        """The menu closes and that boss's test floor is built."""
        self.boss_menu = None
        Sound.play("menu_select")
        self.new_boss_test(boss_id)
        print(f"Debug: boss test ({boss_id}).")

    def draw_boss_menu(self):
        """The debug boss menu over the room's view: a card for every boss
        (its name, and the biome and tier it's fought in), the one this
        floor tests marked."""
        menu = self.boss_menu
        view = pygame.Rect(ROOM_OFFSET, self.camera.size)
        shade = pygame.Surface(view.size, pygame.SRCALPHA)
        shade.fill((8, 8, 14, 205))
        self.screen.blit(shade, view)
        title = self.enrage_font.render("Bosses (debug)", True, (255, 215, 120))
        self.screen.blit(title, title.get_rect(midtop=(view.centerx, view.top + 22)))
        hint = self.small_font.render("Click or Enter: fight it   Arrows: move   Esc / F3: close",
                                      True, PANEL_DIM)
        self.screen.blit(hint, hint.get_rect(midtop=(view.centerx, view.top + 72)))
        ids = self.boss_menu_ids()
        cols = self.BOSS_MENU_COLUMNS
        gap = 12
        card_w = (view.width - 80 - gap * (cols - 1)) // cols
        card_h = 64
        left, top = view.left + 40, view.top + 104
        menu["boxes"] = []
        for i, boss_id in enumerate(ids):
            box = pygame.Rect(left + (i % cols) * (card_w + gap), top + (i // cols) * (card_h + gap),
                              card_w, card_h)
            menu["boxes"].append((box, boss_id))
            selected = i == menu["selected"]
            pygame.draw.rect(self.screen, (48, 44, 66) if selected else (28, 28, 38), box, border_radius=6)
            pygame.draw.rect(self.screen, (255, 215, 120) if selected else (70, 70, 90), box, 2, border_radius=6)
            name, biome, tier = self.boss_menu_entry(boss_id)
            names = self.fit_lines(name, box.width - 28, BOSS_NAME_COLOR)
            where = self.small_font.render(f"{biome}" + (f"  -  Tier {tier}" if tier else ""), True, PANEL_DIM)
            y = box.centery - (sum(n.get_height() for n in names) + 4 + where.get_height()) // 2
            for line in names:
                self.screen.blit(line, (box.left + 14, y))
                y += line.get_height()
            self.screen.blit(where, (box.left + 14, y + 4))
            if boss_id == self.boss_test:       # (The one this floor tests)
                tag = self.small_font.render("current", True, (255, 215, 120))
                self.screen.blit(tag, tag.get_rect(topright=(box.right - 12, box.top + 8)))

    # --- Debug biome menu (F2) ------------------------------------------------ #
    BIOME_MENU_COLUMNS = 2
    # Every biome, in tier order (??? last; the menu shows those with a track)
    BIOME_MENU_ORDER = ["Sea", "Library", "Castle", "Cave", "Graveyard", "Crossroads",
                        "Heaven", "Hell", "Lab", Biome.VOID_BIOME]

    def biome_menu_ids(self):
        """The biomes the menu offers: those with music to build them from."""
        return [b for b in self.BIOME_MENU_ORDER if Biome.tracks_of(b)]

    @staticmethod
    def biome_menu_depth(biome_name):
        """The floor a biome's test floor is built as: the first of its tier
        (1, 6 or 11); ??? its own floor -1 (depth 0, scaled as floor 1)."""
        if biome_name == Biome.VOID_BIOME:
            return 0
        return (Biome.TIERS.get(biome_name, 1) - 1) * Biome.FLOORS_PER_TIER + 1

    def open_biome_menu(self):
        """F2 (debug): open the biome menu (or close it, if it's open)."""
        if self.biome_menu is not None:
            self.biome_menu = None
            return
        if (self.player is None or self.game_over or self.shop_ui is not None or self.dialogue is not None
                or self.boon_menu is not None or self.weapon_menu is not None or self.boss_menu is not None):
            return
        ids = self.biome_menu_ids()
        if not ids:
            return
        current = self.biome.name if self.biome is not None and self.biome.name in ids else None
        self.biome_menu = {"selected": ids.index(current) if current else 0, "boxes": []}

    def handle_biome_menu_event(self, event):
        """Clicks and keys while the biome menu's open: a click (or Enter, or
        Space) on a biome builds a new floor of it; the arrows move the
        selection; Esc or F2 closes it."""
        menu = self.biome_menu
        ids = self.biome_menu_ids()
        cols = self.BIOME_MENU_COLUMNS
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_F2):
                self.biome_menu = None
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.pick_biome_test(ids[menu["selected"]])
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                menu["selected"] = (menu["selected"] + 1) % len(ids)
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                menu["selected"] = (menu["selected"] - 1) % len(ids)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                menu["selected"] = min(len(ids) - 1, menu["selected"] + cols)
            elif event.key in (pygame.K_UP, pygame.K_w):
                menu["selected"] = max(0, menu["selected"] - cols)
        elif event.type == pygame.MOUSEMOTION:
            for box, name in menu["boxes"]:
                if box.collidepoint(event.pos):
                    menu["selected"] = ids.index(name)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for box, name in menu["boxes"]:
                if box.collidepoint(event.pos):
                    self.pick_biome_test(name)
                    return

    def pick_biome_test(self, biome_name):
        """The menu closes and a new floor of that biome is built, as the
        first floor of its tier (biome_menu_depth), keeping the player's class."""
        self.biome_menu = None
        Sound.play("menu_select")
        tracks = Biome.tracks_of(biome_name)
        depth = self.biome_menu_depth(biome_name)
        self.debug_new_dungeon(boss_test=False, biome_path=random.choice(tracks), depth=depth)
        print(f"Debug: a new {biome_name} floor (floor {Biome.floor_label(depth)}).")

    def draw_biome_menu(self):
        """The debug biome menu over the room's view: a card for every biome
        (its name, its tier and the floor it's built as), this floor's marked."""
        menu = self.biome_menu
        view = pygame.Rect(ROOM_OFFSET, self.camera.size)
        shade = pygame.Surface(view.size, pygame.SRCALPHA)
        shade.fill((8, 8, 14, 205))
        self.screen.blit(shade, view)
        title = self.enrage_font.render("Biomes (debug)", True, (255, 215, 120))
        self.screen.blit(title, title.get_rect(midtop=(view.centerx, view.top + 22)))
        hint = self.small_font.render("Click or Enter: a new floor of it   Arrows: move   Esc / F2: close",
                                      True, PANEL_DIM)
        self.screen.blit(hint, hint.get_rect(midtop=(view.centerx, view.top + 72)))
        ids = self.biome_menu_ids()
        cols = self.BIOME_MENU_COLUMNS
        gap = 12
        card_w = (view.width - 80 - gap * (cols - 1)) // cols
        card_h = 64
        left, top = view.left + 40, view.top + 104
        menu["boxes"] = []
        for i, name in enumerate(ids):
            box = pygame.Rect(left + (i % cols) * (card_w + gap), top + (i // cols) * (card_h + gap),
                              card_w, card_h)
            menu["boxes"].append((box, name))
            selected = i == menu["selected"]
            pygame.draw.rect(self.screen, (48, 44, 66) if selected else (28, 28, 38), box, border_radius=6)
            pygame.draw.rect(self.screen, (255, 215, 120) if selected else (70, 70, 90), box, 2, border_radius=6)
            swatch = Biome.PALETTES.get(name, {}).get("door_frame")
            if swatch is not None:              # (A chip of the biome's colors)
                pygame.draw.rect(self.screen, swatch, (box.left + 12, box.top + 12, 8, box.height - 24),
                                 border_radius=3)
            label = self.font.render(name, True, PANEL_TEXT)
            depth = self.biome_menu_depth(name)
            tier = Biome.TIERS.get(name)
            where = self.small_font.render((f"Tier {tier}  -  " if tier else "Hidden  -  ")
                                           + f"Floor {Biome.floor_label(depth)}"
                                           + ("  (hidden)" if tier and name in Biome.HIDDEN_BIOMES else ""),
                                           True, PANEL_DIM)
            y = box.centery - (label.get_height() + 4 + where.get_height()) // 2
            self.screen.blit(label, (box.left + 30, y))
            self.screen.blit(where, (box.left + 30, y + label.get_height() + 4))
            if self.biome is not None and name == self.biome.name:     # (This floor's)
                tag = self.small_font.render("current", True, (255, 215, 120))
                self.screen.blit(tag, tag.get_rect(topright=(box.right - 12, box.top + 8)))

    def debug_f5_test(self):
        """(Debug, F5) Each press goes on to the next test floor: a Cave floor
        with Comatus's duel room, then a Library floor with two Maid's
        rooms side by side (to meet Sakuya, and meet her again), then a
        Graveyard floor with four Saint's Memorials (the Cursed Soul's
        quest: a prayer at each, the fourth turning him; the player given
        the Blasphemed Icon), then round again."""
        self.f5_test = (getattr(self, "f5_test", -1) + 1) % 3
        if self.f5_test == 0:
            self.debug_new_dungeon(boss_test=False, duel_test=True)
        elif self.f5_test == 1:
            self.debug_new_dungeon(boss_test=False, maid_test=True)
            print("Debug: a Library floor with two Maid's rooms.")
        else:
            self.debug_new_dungeon(boss_test=False, statue_test=True)
            self.player.quest_items.add(QuestItems.ICON)        # (Needed to pray)
            print(f"Debug: a Graveyard floor with {len(self.dungeon.statue_coords)} Saint's Memorials; "
                  "the Blasphemed Icon given.")

    def debug_new_dungeon(self, **options):
        """(Debug keys) A new floor (new_dungeon, with `options`) whose new
        player keeps the current player's class (and so its sprites and
        skill tree)."""
        player_class = self.player.player_class if self.player is not None else None
        self.new_dungeon(**options)
        if player_class is not None:
            self.player.set_class(player_class)

    def debug_finish_floor(self):
        """(Debug, F9) Finish this floor as if through its portal: on to the
        next floor (or, after the last, the victory screen)."""
        if Progression.depth >= Biome.FINAL_FLOOR:
            self.win_run()
            return
        self.player.clear_statuses()
        self.player.refresh_skills()
        self.new_dungeon(keep_player=True)
        print(f"Debug: on to floor {Progression.depth} ({self.biome.name}).")

    def new_boss_test(self, boss):
        """A boss-test floor for `boss`, keeping the player's class."""
        self.debug_new_dungeon(boss_test=boss)

    def debug_demon_room(self):
        """(Debug; used by debug_true_form) Go to Demon Lord Sail's room
        (making Sail's boss-test floor if this one has none)."""
        if self.dungeon.demon_coord is None:
            self.new_boss_test("sail")
        coord = self.dungeon.demon_coord
        room = self.dungeon.rooms[coord]
        self.dungeon.current_coord = coord
        self.entry_side = next(iter(room.doors))
        self.player.enter_room(room.walls, room.entry_at(self.entry_side), room)
        self.enter_current_room()

    # --- Debug Boon menu (F10) ---------------------------------------------- #
    BOON_MENU_COLUMNS = 3

    @staticmethod
    def boon_menu_order():
        """The Boon menu's Boons: by rarity (Common, Rare, Legendary), then by name."""
        order = list(Weapons.RARITIES)
        return sorted(Boons.BOONS, key=lambda b: (order.index(Boons.get(b).rarity.id), Boons.get(b).name))

    def open_boon_menu(self):
        """F10 (debug): open the Boon menu (or close it, if it's open)."""
        if self.boon_menu is not None:
            self.boon_menu = None
            return
        if self.player is None or self.game_over or self.shop_ui is not None or self.dialogue is not None:
            return
        self.boon_menu = {"selected": 0, "boxes": [], "flash": {}}

    def handle_boon_menu_event(self, event):
        """Clicks and keys while the Boon menu's open: a click (or Enter, or
        Space) on a Boon gains one more of it; the arrows move the
        selection; Esc or F10 closes it."""
        menu = self.boon_menu
        ids = self.boon_menu_order()
        cols = self.BOON_MENU_COLUMNS
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_F10):
                self.boon_menu = None
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.grant_debug_boon(ids[menu["selected"]])
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                menu["selected"] = (menu["selected"] + 1) % len(ids)
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                menu["selected"] = (menu["selected"] - 1) % len(ids)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                menu["selected"] = min(len(ids) - 1, menu["selected"] + cols)
            elif event.key in (pygame.K_UP, pygame.K_w):
                menu["selected"] = max(0, menu["selected"] - cols)
        elif event.type == pygame.MOUSEMOTION:
            for box, boon_id in menu["boxes"]:
                if box.collidepoint(event.pos):
                    menu["selected"] = ids.index(boon_id)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for box, boon_id in menu["boxes"]:
                if box.collidepoint(event.pos):
                    menu["selected"] = ids.index(boon_id)
                    self.grant_debug_boon(boon_id)

    def grant_debug_boon(self, boon_id):
        """One more of a Boon, for free (the debug menu)."""
        Boons.grant(self.player, boon_id)
        self.boon_menu["flash"][boon_id] = pygame.time.get_ticks()
        Sound.play("skill_unlock")
        print(f"Debug: {Boons.get(boon_id).name} x{self.player.boons[boon_id]}.")

    def draw_boon_menu(self):
        """The debug Boon menu over the room's view: every Boon in a grid
        (its icon, name and how many the player has), the selected one's
        description (with what theirs add up to) below."""
        menu = self.boon_menu
        view = pygame.Rect(ROOM_OFFSET, self.camera.size)
        shade = pygame.Surface(view.size, pygame.SRCALPHA)
        shade.fill((8, 8, 14, 205))
        self.screen.blit(shade, view)
        title = self.enrage_font.render("Boons (debug)", True, (255, 215, 120))
        self.screen.blit(title, title.get_rect(midtop=(view.centerx, view.top + 22)))
        hint = self.small_font.render("Click or Enter: gain one more   Arrows: move   Esc / F10: close",
                                      True, PANEL_DIM)
        self.screen.blit(hint, hint.get_rect(midtop=(view.centerx, view.top + 72)))
        ids = self.boon_menu_order()
        cols = self.BOON_MENU_COLUMNS
        gap = 12
        card_w = (view.width - 80 - gap * (cols - 1)) // cols
        card_h = 58
        left, top = view.left + 40, view.top + 104
        menu["boxes"] = []
        now = pygame.time.get_ticks()
        for i, boon_id in enumerate(ids):
            boon = Boons.get(boon_id)
            box = pygame.Rect(left + (i % cols) * (card_w + gap), top + (i // cols) * (card_h + gap),
                              card_w, card_h)
            menu["boxes"].append((box, boon_id))
            have = self.player.boons.get(boon_id, 0)
            selected = i == menu["selected"]
            flash = max(0.0, 1 - (now - menu["flash"].get(boon_id, -10000)) / 300)
            fill = [round(c + (120 - c) * flash) for c in ((48, 44, 66) if selected else (28, 28, 38))]
            pygame.draw.rect(self.screen, fill, box, border_radius=6)
            pygame.draw.rect(self.screen, (255, 215, 120) if selected else (70, 70, 90), box, 2, border_radius=6)
            self.screen.blit(boon.icon(40), (box.left + 9, box.centery - 20))
            name = self.font.render(boon.name, True, PANEL_TEXT)
            self.screen.blit(name, (box.left + 58, box.top + 10))
            count = self.small_font.render(f"x{have}" if have else "none yet", True,
                                           (255, 215, 120) if have else PANEL_DIM)
            self.screen.blit(count, (box.left + 58, box.top + 33))
        # The selected Boon: what it does, with what the player's add up to
        boon = Boons.get(ids[menu["selected"]])
        have = self.player.boons.get(boon.id, 0)
        rows = (len(ids) + cols - 1) // cols
        info_top = top + rows * (card_h + gap) + 8
        info = pygame.Rect(left, info_top, view.width - 80, view.bottom - info_top - 24)
        pygame.draw.rect(self.screen, (22, 22, 30), info, border_radius=6)
        pygame.draw.rect(self.screen, (70, 70, 90), info, 2, border_radius=6)
        heading = self.font.render(f"{boon.name}  (you have {have})", True, (255, 215, 120))
        self.screen.blit(heading, (info.left + 14, info.top + 12))
        y = info.top + 40
        for line in self.rich_lines(boon.shop_text(have), self.small_font, info.width - 28):
            x = info.left + 14
            for word in line:
                for part, style in word:
                    piece = self.small_font.render(part, True, RichText.color(style, PANEL_TEXT, (255, 215, 120)))
                    self.screen.blit(piece, (x, y))
                    x += piece.get_width()
                x += self.small_font.size(" ")[0]
            y += self.small_font.get_linesize()

    def debug_true_form(self):
        """(Debug; no key calls it now: F10 opens the Boon menu) Straight to
        Sail's true form: his room, him counted as beaten, and the leap."""
        self.debug_demon_room()
        room = self.room
        room.miniboss_triggered = True
        self.boss_room_phase = None
        self.boss = None
        for enemy in list(self.enemies):
            enemy.kill()
        room.true_form_open = True
        self.start_abyss_fall()

    def debug_toggle_merchant(self):
        """F11 (debug): unlock the Merchant class for every new game (as the
        New Contract does), or, if it's unlocked, lock it again."""
        if Save.class_unlocked("Merchant"):
            Save.lock_class("Merchant")
            print("Debug: the Merchant class is locked again.")
        else:
            Save.unlock_class("Merchant")
            print("Debug: the Merchant class is unlocked.")
        Sound.play("menu_select")
        menu = getattr(self, "menu", None)
        if menu is not None:                    # (The class list may have just shrunk)
            menu.selected = min(menu.selected, len(menu.items()) - 1)

    def debug_shop(self):
        """(Debug; no key calls it now: F7 fills the consumables) Go to this
        dungeon's shop room (making a dungeon that has one if needed), with
        1000 gold to spend."""
        if self.dungeon.shop_coord is None:
            self.debug_new_dungeon(boss_test=False, shop_test=True)
        coord = self.dungeon.shop_coord
        room = self.dungeon.rooms[coord]
        self.dungeon.current_coord = coord
        self.entry_side = next(iter(room.doors))
        self.player.enter_room(room.walls, room.entry_at(self.entry_side), room)
        self.enter_current_room()
        self.player.add_gold(1000)

    def debug_consumables(self):
        """F7 (debug): every consumable topped up to its max_stack."""
        for item in Consumables.CONSUMABLES.values():
            self.player.consumables[item.id] = item.max_stack
        Sound.play("coin_pickup")
        print("Debug: consumables filled up.")

    def debug_gold(self):
        """F8 (debug): DEBUG_GOLD more gold."""
        self.player.add_gold(DEBUG_GOLD)
        Sound.play("coin_pickup")
        print(f"Debug: +{DEBUG_GOLD} gold ({self.player.gold} now).")

    # --- Debug weapon menu (F6) -------------------------------------------- #
    WEAPON_MENU_COLUMNS = 3
    WEAPON_MENU_RARITIES = ("common", "rare", "legendary", "unique")
    WEAPON_MENU_TYPES = ("Gun", "Bow", "Staff", "Beam", "Melee")

    @staticmethod
    def weapon_type(weapon):
        """"Gun", "Bow", "Staff", "Beam" or "Melee" (the weapon menu's
        sort and label)."""
        if weapon.melee is not None:
            return "Melee"
        if weapon.beam is not None:
            return "Beam"
        if weapon.bow is not None:
            return "Bow"
        return "Staff" if weapon.kind == "staff" else "Gun"

    def weapon_menu_ids(self):
        """Every weapon, by rarity (common first), then type (gun, bow,
        staff, beam, melee), then name."""
        def key(weapon_id):
            weapon = Weapons.get(weapon_id)
            return (self.WEAPON_MENU_RARITIES.index(weapon.rarity.id)
                    if weapon.rarity.id in self.WEAPON_MENU_RARITIES else len(self.WEAPON_MENU_RARITIES),
                    self.WEAPON_MENU_TYPES.index(self.weapon_type(weapon)), weapon.name)
        return sorted(Weapons.WEAPONS, key=key)

    def open_weapon_menu(self):
        """F6 (debug): open the weapon menu (or close it, if it's open)."""
        if self.weapon_menu is not None:
            self.weapon_menu = None
            return
        if (self.player is None or self.game_over or self.shop_ui is not None or self.dialogue is not None
                or self.boon_menu is not None):
            return
        self.weapon_menu = {"selected": 0, "boxes": [], "flash": {}, "spawned": 0}

    def handle_weapon_menu_event(self, event):
        """Clicks and keys while the weapon menu's open: a click (or Enter,
        or Space) on a weapon drops it beside the player; the arrows move
        the selection; Esc or F6 closes it."""
        menu = self.weapon_menu
        ids = self.weapon_menu_ids()
        cols = self.WEAPON_MENU_COLUMNS
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_F6):
                self.weapon_menu = None
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.spawn_debug_weapon(ids[menu["selected"]])
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                menu["selected"] = (menu["selected"] + 1) % len(ids)
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                menu["selected"] = (menu["selected"] - 1) % len(ids)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                menu["selected"] = min(len(ids) - 1, menu["selected"] + cols)
            elif event.key in (pygame.K_UP, pygame.K_w):
                menu["selected"] = max(0, menu["selected"] - cols)
        elif event.type == pygame.MOUSEMOTION:
            for box, weapon_id in menu["boxes"]:
                if box.collidepoint(event.pos):
                    menu["selected"] = ids.index(weapon_id)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for box, weapon_id in menu["boxes"]:
                if box.collidepoint(event.pos):
                    menu["selected"] = ids.index(weapon_id)
                    self.spawn_debug_weapon(weapon_id)

    FIT_SIZES = (26, 24, 22, 20)        # fit_lines: the sizes a name steps down through

    def fit_lines(self, text, width, color):
        """`text` rendered to fit `width`: in the usual font if it fits,
        else the largest smaller size (FIT_SIZES) that fits on one line,
        else wrapped over two lines in the smallest. [surface per line]."""
        fonts = getattr(self, "_fit_fonts", None)
        if fonts is None:
            fonts = self._fit_fonts = {size: pygame.font.Font(None, size) for size in self.FIT_SIZES}
        for size in self.FIT_SIZES:
            font = self.font if size == self.FIT_SIZES[0] else fonts[size]
            if font.size(text)[0] <= width:
                return [font.render(text, True, color)]
        font = fonts[self.FIT_SIZES[-1]]
        return [font.render(line, True, color) for line in self.wrap_text(text, font, width)]

    def spawn_debug_weapon(self, weapon_id):
        """The weapon, on the floor beside the player (toward the room's
        middle), hopping out from them; each one after spread round that
        spot so they don't pile up."""
        menu = self.weapon_menu
        player = self.player.hitbox.center
        side = 1 if player[0] < self.room.rect.centerx else -1
        spot = pygame.math.Vector2(player[0] + side * 90, player[1])
        n = menu["spawned"]
        if n:
            ring = 1 + (n - 1) // 6                         # (Six round it, then a wider ring)
            spot += pygame.math.Vector2(36 * ring, 0).rotate(60 * ((n - 1) % 6) + 30 * (ring - 1))
        inner = self.room.rect.inflate(-2 * Room.TILE_SIZE - 32, -2 * Room.TILE_SIZE - 32)
        spot.x = min(max(spot.x, inner.left), inner.right)
        spot.y = min(max(spot.y, inner.top), inner.bottom)
        menu["spawned"] += 1
        self.objects.add(Pickups.WeaponPickup(spot, Weapons.get(weapon_id), hop_from=player))
        menu["flash"][weapon_id] = pygame.time.get_ticks()
        Sound.play("skill_unlock")
        print(f"Debug: {Weapons.get(weapon_id).name} dropped.")

    def draw_weapon_menu(self):
        """The debug weapon menu over the room's view: every weapon in a
        grid (its icon, name in its rarity's color, rarity and type), the
        selected one's description and numbers below."""
        menu = self.weapon_menu
        view = pygame.Rect(ROOM_OFFSET, self.camera.size)
        shade = pygame.Surface(view.size, pygame.SRCALPHA)
        shade.fill((8, 8, 14, 205))
        self.screen.blit(shade, view)
        title = self.enrage_font.render("Weapons (debug)", True, (255, 215, 120))
        self.screen.blit(title, title.get_rect(midtop=(view.centerx, view.top + 22)))
        hint = self.small_font.render("Click or Enter: drop it beside you   Arrows: move   Esc / F6: close",
                                      True, PANEL_DIM)
        self.screen.blit(hint, hint.get_rect(midtop=(view.centerx, view.top + 72)))
        ids = self.weapon_menu_ids()
        cols = self.WEAPON_MENU_COLUMNS
        gap = 10
        card_w = (view.width - 80 - gap * (cols - 1)) // cols
        card_h = 54
        left, top = view.left + 40, view.top + 100
        menu["boxes"] = []
        now = pygame.time.get_ticks()
        for i, weapon_id in enumerate(ids):
            weapon = Weapons.get(weapon_id)
            box = pygame.Rect(left + (i % cols) * (card_w + gap), top + (i // cols) * (card_h + gap),
                              card_w, card_h)
            menu["boxes"].append((box, weapon_id))
            selected = i == menu["selected"]
            flash = max(0.0, 1 - (now - menu["flash"].get(weapon_id, -10000)) / 300)
            fill = [round(c + (120 - c) * flash) for c in ((48, 44, 66) if selected else (28, 28, 38))]
            pygame.draw.rect(self.screen, fill, box, border_radius=6)
            pygame.draw.rect(self.screen, (255, 215, 120) if selected else (70, 70, 90), box, 2, border_radius=6)
            icon = weapon.icon(36)
            self.screen.blit(icon, icon.get_rect(center=(box.left + 27, box.centery)))
            # Its name (smaller, or over two lines, if it's too long for the card), then its kind
            room = box.right - 8 - (box.left + 54)
            names = self.fit_lines(weapon.name, room, Weapons.rarity_color(weapon))
            kind = self.small_font.render(f"{weapon.rarity.name} {self.weapon_type(weapon)}", True, PANEL_DIM)
            block = sum(n.get_height() for n in names) + 2 + kind.get_height()
            ny = box.centery - block // 2
            for name in names:
                self.screen.blit(name, (box.left + 54, ny))
                ny += name.get_height()
            self.screen.blit(kind, (box.left + 54, ny + 2))
        # The selected weapon: what it is, does, and its numbers (as its side-panel tooltip has them)
        weapon_id = ids[menu["selected"]]
        title, key, description, details = self.panel_tooltip_lines("weapon", weapon_id)
        rows = (len(ids) + cols - 1) // cols
        info_top = top + rows * (card_h + gap) + 6
        info = pygame.Rect(left, info_top, view.width - 80, view.bottom - info_top - 20)
        pygame.draw.rect(self.screen, (22, 22, 30), info, border_radius=6)
        pygame.draw.rect(self.screen, (70, 70, 90), info, 2, border_radius=6)
        heading = self.font.render(title, True, Weapons.rarity_color(Weapons.get(weapon_id)))
        self.screen.blit(heading, (info.left + 14, info.top + 10))
        sub = self.small_font.render(key, True, PANEL_DIM)
        y = info.top + 38
        if info.left + 20 + heading.get_width() + sub.get_width() <= info.right - 14:
            self.screen.blit(sub, (info.left + 20 + heading.get_width(), info.top + 14))
        else:                                   # (No room beside it: under it)
            self.screen.blit(sub, (info.left + 14, info.top + 10 + heading.get_height()))
            y += sub.get_height()
        space = self.small_font.size(" ")[0]
        lines = [(line, PANEL_TEXT) for line in self.rich_lines(description, self.small_font, info.width - 28)]
        lines += [(line, color) for text, color in details
                  for line in self.rich_lines(text, self.small_font, info.width - 28)]
        for line, color in lines:
            if y + self.small_font.get_linesize() > info.bottom - 6:
                break
            x = info.left + 14
            for word in line:
                for part, style in word:
                    piece = self.small_font.render(part, True, RichText.color(style, color, TOOLTIP_UPGRADE))
                    self.screen.blit(piece, (x, y))
                    x += piece.get_width()
                x += space
            y += self.small_font.get_linesize()

    def finish_duel(self, npc):
        """After Comatus's congratulations: the player gets his XP and gold,
        he sits back down as an NPC (leaving the enemies, so the doors
        unlock) and the dungeon's music returns."""
        self.on_enemy_killed(npc, hand_over_gold=True)
        npc.become_npc(self.npcs)
        if self.player.hitbox.colliderect(npc.hitbox):
            # He blocks the way again: don't leave the player stuck inside him
            self.player.hitbox.top = npc.hitbox.bottom + 2
            self.player.pos.update(self.player.hitbox.center)
            self.player.sync_sprite_to_hitbox()
        self.end_boss_fight()

    # --- Bosses ------------------------------------------------------------- #
    def check_boss_room(self):
        """Walking into a boss's room (the angel's, Sail's, the Guardian's,
        Lucian's, Ridico's, the Devourer's, the Plague Doctor's, the glitched
        double's or the Aquatic Scourge's) for the first time locks its door
        and starts fading the music out (see update_boss_room)."""
        room = self.room
        if room.miniboss == "scourge":
            # The Aquatic Scourge's room: the music fades and the door locks;
            # the rest waits until the player reaches the island
            if not room.miniboss_triggered and self.boss_room_phase is None:
                self.music_switch = None
                self.shop_music = False
                self.boss_room_phase = "scourge_wait"
                Sound.fade_out_music(round(BOSS_ROOM_FADE_TIME * 1000))
                print("The door locks behind you...")
            return
        if (room.miniboss not in ("angel", "sail", "guardian", "lucian", "ridico", "devourer",
                                  "plague_doctor", "glitch_double")
                or room.miniboss_triggered):
            return
        room.miniboss_triggered = True
        self.music_switch = None            # (No track coming back: the boss's is next)
        self.shop_music = False
        self.boss_room_phase = "fade"
        self.boss_room_timer = BOSS_ROOM_FADE_TIME
        Sound.fade_out_music(round(BOSS_ROOM_FADE_TIME * 1000))
        print("The door locks behind you...")

    def update_boss_room(self, dt):
        """The boss room's lead-in. The music fades out ("fade"), then
        there's silence for a few seconds ("wait") while the player can
        still move. Then the player is frozen while the camera glides to the
        middle of the room ("pan"), and once it's there the boss comes down
        and the usual boss intro takes over ("fight").

        In Sail's room the camera glides to the middle of the chasm instead,
        and once it's there he rises out of it and glides out over the floor
        ("rise", the camera following him), roars ("roar") and,
        SAIL_ROAR_TIME later, the usual boss intro takes over. In the
        Guardian's cliff room the camera glides to its statue on the
        overlook; there it wakes ("rise": shaking, then bursting free,
        GuardianBoss.awaken) and roars the same way.

        Bosses waiting in their rooms (waiting_boss) skip the "wait": the
        camera goes straight to Lucian or the glitched double, who speak
        first, or toward Ridico, whom the player walks up to ("approach").
        After the wait the camera glides to the Plague Doctor, who mutters,
        then turns ("turn") and speaks. Lucian's and Ridico's
        forms change behind the swipe ("swipe"). The Devourer's circle
        has its own entrance ("summon": update_devourer_summon), and the
        Aquatic Scourge's room its own steps (update_scourge_room)."""
        self.update_devourer_rift(dt)
        if self.boss_room_phase in ("scourge_wait", "collapse", "scourge_pan", "breach"):
            self.update_scourge_room(dt)
            return
        if self.boss_room_phase == "summon":
            self.update_devourer_summon(dt)
            return
        if self.boss_room_phase in ("fade", "wait"):
            self.boss_room_timer -= dt
            if self.boss_room_timer > 0:
                return
            if self.boss_room_phase == "fade" and self.waiting_boss() is not None:
                # Faded out: straight to Lucian, waiting in the middle of the
                # room (or Ridico, at the far end of his outcrop)
                self.show_track(None)
                self.boss_room_phase = "pan"
                self.camera_hold = (self.ridico_watch_point() if self.ridico_boss() is not None
                                    else self.waiting_boss().hitbox.center)
                self.camera_gliding = True
            elif self.boss_room_phase == "fade":
                self.show_track(None)       # Faded out
                self.boss_room_phase = "wait"
                self.boss_room_timer = BOSS_ROOM_WAIT_TIME
            else:
                self.boss_room_phase = "pan"
                sail = self.room.miniboss in ("sail", "guardian", "devourer")
                self.camera_hold = self.room.boss_spot if sail else self.room.rect.center
                doctor = self.plague_boss()
                if doctor is not None:          # (To the Plague Doctor, before his vat)
                    self.camera_hold = (doctor.hitbox.centerx, doctor.hitbox.bottom - 40)
                self.camera_gliding = True
        elif self.boss_room_phase == "pan":
            if self.update_camera(dt):
                if self.room.miniboss == "lucian":
                    self.start_lucian_talk()
                elif self.room.miniboss == "plague_doctor":
                    self.start_plague_muse()
                elif self.room.miniboss == "glitch_double":
                    self.start_glitch_talk()
                elif self.room.miniboss == "ridico":
                    self.start_ridico_approach()
                elif self.room.miniboss == "devourer":
                    self.start_devourer_summon()
                elif self.room.miniboss == "guardian":
                    # The statue comes to life where it stood
                    self.boss_room_phase = "rise"
                    self.rising_boss = Enemy.GuardianBoss(self.room.boss_spot, self.room,
                                                          self.player, self.projectiles,
                                                          self.enemies)
                    self.rising_boss.awaken()
                    self.room.statue = False
                elif self.room.miniboss == "sail":
                    self.boss_room_phase = "rise"
                    self.rising_boss = Enemy.SailBoss(self.room.boss_spot, self.room,
                                                      self.player, self.projectiles,
                                                      self.enemies)
                else:
                    self.boss_room_phase = "fight"
                    self.start_miniboss()
        elif self.boss_room_phase == "swipe":
            self.update_lucian_swipe(dt)
        elif self.boss_room_phase == "turn":
            self.update_plague_turn(dt)
        elif self.boss_room_phase == "approach":
            self.update_ridico_approach(dt)
        elif self.boss_room_phase in ("rise", "roar"):
            self.enemies.update(dt)
            sail = self.rising_boss
            self.camera_hold = sail.hitbox.center   # Following him out over the floor
            self.update_camera(dt)
            if self.boss_room_phase == "rise":
                if sail.risen:
                    sail.roar()
                    self.boss_room_phase = "roar"
                    self.boss_room_timer = SAIL_ROAR_TIME
            else:
                self.boss_room_timer -= dt
                if self.boss_room_timer <= 0:
                    self.boss_room_phase = "fight"
                    self.rising_boss = None
                    self.start_miniboss(opponent=sail)

    def update_scourge_room(self, dt):
        """The Aquatic Scourge's room (see SCOURGE_*): waiting for the player
        to reach the island ("scourge_wait"); the bridge falling into the
        water behind them ("collapse"); the camera gliding out to where it
        breaches ("scourge_pan"); it breaching, roaring and diving again,
        the camera following ("breach"); then the warning and its music, and
        the fight."""
        room = self.room
        phase = self.boss_room_phase
        if phase == "scourge_wait":
            if self.fully_on_island():
                room.miniboss_triggered = True
                self.show_track(None)
                self.boss_room_phase = "collapse"
                self.boss_room_timer = 0.0
                # The planks fall a column at a time, from the island's end back
                columns = sorted({c for c, _ in room.bridge_tiles},
                                 key=lambda c: abs(c * Room.TILE_SIZE - room.rect.centerx))
                self.collapse_order = columns
                self.collapse_started = 0
                self.player.knockback.update(0, 0)
                self.player.moving = False
                self.player.animate(0)
            return
        if phase == "collapse":
            self.boss_room_timer += dt
            due = min(len(self.collapse_order), int(self.boss_room_timer / SCOURGE_COLLAPSE_GAP) + 1)
            while self.collapse_started < due:
                col = self.collapse_order[self.collapse_started]
                for tile in room.bridge_tiles:
                    if tile[0] == col:
                        room.bridge_sinking[tile] = 0.0
                if self.collapse_started % 2 == 0:
                    Sound.play("impact")
                self.collapse_started += 1
            sunk = []
            for tile in list(room.bridge_sinking):
                room.bridge_sinking[tile] = min(1.0, room.bridge_sinking[tile] + dt / SCOURGE_SINK_TIME)
                if room.bridge_sinking[tile] >= 1.0:
                    sunk.append(tile)
            if sunk:
                room.sink_tiles(sunk)
            done = self.collapse_started >= len(self.collapse_order) and not room.bridge_tiles
            last = len(self.collapse_order) * SCOURGE_COLLAPSE_GAP + SCOURGE_SINK_TIME
            if done and self.boss_room_timer >= last + SCOURGE_COLLAPSE_HOLD:
                # Out over the water to where it'll breach
                self.boss_room_phase = "scourge_pan"
                door_west = "west" in room.doors
                self.scourge_angle = (0.0 if door_west else math.pi) + SCOURGE_BREACH_ANGLE
                probe = Enemy.AquaticScourge.path_point.__get__(self._scourge_probe())
                self.camera_hold = tuple(probe(self.scourge_angle, 0.0))
                self.camera_gliding = True
            return
        if phase == "scourge_pan":
            if self.update_camera(dt):
                self.boss_room_phase = "breach"
                # It breaches a little way back round from there, rising as it comes
                start = self.scourge_angle - 0.35
                self.rising_boss = Enemy.AquaticScourge(self.camera_hold, room, self.player,
                                                        self.projectiles, self.enemies,
                                                        start_angle=start)
            return
        if phase == "breach":
            scourge = self.rising_boss
            self.enemies.update(dt)
            self.camera_hold = scourge.hitbox.center
            self.update_camera(dt)
            if scourge.intro_done:
                self.boss_room_phase = "fight"
                self.rising_boss = None
                self.start_miniboss(opponent=scourge, kind="scourge")

    # --- The Devourer of Gods' entrance -------------------------------------- #
    def start_devourer_summon(self):
        """The camera's on the summoning circle: it begins to crackle (see
        DEVOURER_*), and cracks are planned across the screen."""
        self.boss_room_phase = "summon"
        view = pygame.Rect((0, 0), self.camera.size)
        cracks = []
        for i in range(DEVOURER_CRACKS):
            origin = pygame.math.Vector2(random.uniform(view.width * 0.1, view.width * 0.9),
                                         random.uniform(view.height * 0.1, view.height * 0.9))
            branches = []
            for k in range(random.randint(3, 5)):       # Lines spreading out from where it struck
                way = pygame.math.Vector2(1, 0).rotate(random.uniform(0, 360))
                line = [pygame.math.Vector2(origin)]
                for _ in range(random.randint(4, 9)):
                    way.rotate_ip(random.uniform(-35, 35))
                    line.append(line[-1] + way * random.uniform(18, 48))
                branches.append(line)
                if random.random() < 0.6 and len(line) > 3:     # ...and a twig off it
                    start = line[random.randint(1, len(line) - 2)]
                    twig = [pygame.math.Vector2(start)]
                    turn = way.rotate(random.choice((-1, 1)) * random.uniform(40, 80))
                    for _ in range(random.randint(2, 4)):
                        turn.rotate_ip(random.uniform(-30, 30))
                        twig.append(twig[-1] + turn * random.uniform(14, 30))
                    branches.append(twig)
            appear = DEVOURER_CRACKLE_TIME * (0.2 + 0.75 * i / max(1, DEVOURER_CRACKS - 1))
            cracks.append({"appear": appear, "branches": branches})
        self.devourer_scene = {"phase": "crackle", "t": 0.0, "time": 0.0, "shake": 0.0,
                               "white": 0.0, "cracks": cracks, "spark": 0.0}
        Sound.play("laser_charge")
        print("The summoning circle crackles...")

    def update_devourer_summon(self, dt):
        """His entrance, a phase at a time: "crackle", "burst" (into the
        rift), "rift" (churning), "emerge" (him bursting out), then the
        white-out and the warning (start_miniboss; update_boss_intro fades
        the white)."""
        scene = self.devourer_scene
        room = self.room
        scene["t"] += dt
        scene["time"] += dt
        phase = scene["phase"]
        if phase == "crackle":
            share = min(1.0, scene["t"] / DEVOURER_CRACKLE_TIME)
            low, high = DEVOURER_SHAKE
            scene["shake"] = low + (high - low) * share
            scene["spark"] -= dt
            if scene["spark"] <= 0:
                scene["spark"] = 0.35 - 0.25 * share
                Sound.play("lightning")
            if scene["t"] >= DEVOURER_CRACKLE_TIME:
                scene["phase"], scene["t"] = "burst", 0.0
                room.summon_circle = False
                self.shove = self.devourer_shove()
                Sound.stop("laser_charge")
                Sound.play("orb_burst")
                Sound.play("impact")
        elif phase == "burst":
            room.rift_open = min(1.0, scene["t"] / DEVOURER_BURST_TIME)
            if self.shove is not None:          # Thrown back from it, easing out
                start, end = self.shove
                k = min(1.0, scene["t"] / DEVOURER_BURST_TIME)
                where = start + (end - start) * (1 - (1 - k) ** 3)
                self.player.hitbox.center = (round(where.x), round(where.y))
                self.player.pos.update(self.player.hitbox.center)
                self.player.sync_sprite_to_hitbox()
                if k >= 1:
                    self.shove = None
            scene["shake"] = DEVOURER_BURST_SHAKE
            if scene["t"] >= DEVOURER_BURST_TIME:
                scene["phase"], scene["t"] = "rift", 0.0
        elif phase == "rift":
            room.rift_open = 1.0
            scene["shake"] = DEVOURER_RIFT_SHAKE
            if scene["t"] >= DEVOURER_RIFT_TIME:
                scene["phase"], scene["t"] = "emerge", 0.0
                self.rising_boss = Enemy.DevourerBoss(room.boss_spot, room, self.player,
                                                      self.projectiles, self.enemies)
                Sound.play("roar")
        elif phase == "emerge":
            devourer = self.rising_boss
            self.enemies.update(dt)
            scene["shake"] = DEVOURER_BURST_SHAKE
            if devourer.burst_out:
                # The screen goes white at once, his title and the warning over it
                scene.update(phase="white", t=0.0, white=1.0, shake=0.0, cracks=[])
                self.boss_room_phase = "fight"
                self.rising_boss = None
                self.start_miniboss(opponent=devourer, kind="devourer")
        self.update_camera(dt)
        self.player.animate(0)

    def take_devourer_line(self):
        """One of his lines (DevourerBoss.taunt_cue: DEVOURER_LINES), if he's
        just said one. (Another boss can speak the same way: its own
        TAUNT_LINES, in its own TAUNT_COLOR and TAUNT_OUTLINE: the Plague
        Doctor's dark green.)"""
        boss = self.boss
        line = getattr(boss, "taunt_cue", None) if boss is not None else None
        if line is not None:
            boss.taunt_cue = None
            lines = getattr(boss, "TAUNT_LINES", None) or DEVOURER_LINES
            self.devourer_line = lines[line]
            self.devourer_line_lifted = line in DEVOURER_LIFTED
            self.devourer_line_colors = (getattr(boss, "TAUNT_COLOR", DEVOURER_TAUNT_COLOR),
                                         getattr(boss, "TAUNT_OUTLINE", DEVOURER_TAUNT_OUTLINE))
            self.devourer_taunt = 0.0

    def tick_devourer_taunt(self, dt):
        """The line showing ages; after DEVOURER_TAUNT_TIME it's gone."""
        if self.devourer_taunt is not None:
            self.devourer_taunt += dt
            if self.devourer_taunt >= DEVOURER_TAUNT_TIME:
                self.devourer_taunt = None

    def draw_devourer_taunt(self):
        """The boss's line showing (the Devourer's taunt, or another of
        take_devourer_line's), centered just above the boss bar's name, outlined."""
        if self.devourer_taunt is None or self.boss is None:
            return
        t = self.devourer_taunt
        fade_in, fade_out = DEVOURER_TAUNT_FADE
        alpha = min(1.0, t / fade_in, (DEVOURER_TAUNT_TIME - t) / fade_out)
        if alpha <= 0:
            return
        words, fierce = self.devourer_line
        fonts = getattr(self, "_taunt_fonts", None)
        if fonts is None:
            bold = pygame.font.Font(None, DEVOURER_TAUNT_SIZE + 4)
            bold.set_bold(True)
            fonts = self._taunt_fonts = {False: pygame.font.Font(None, DEVOURER_TAUNT_SIZE), True: bold}
        font = fonts[fierce]
        color, outline = self.devourer_line_colors
        text = font.render(words, True, color)
        edge = font.render(words, True, outline)
        label = pygame.Surface((text.get_width() + 6, text.get_height() + 6), pygame.SRCALPHA)
        for dx in (-2, 0, 2):
            for dy in (-2, 0, 2):
                if dx or dy:
                    label.blit(edge, (3 + dx, 3 + dy))
        label.blit(text, (3, 3))
        label.set_alpha(round(255 * alpha))
        bar, _, name_rect = self.boss_bar_layout()
        jolt = ((random.randint(-DEVOURER_LINE_SHAKE, DEVOURER_LINE_SHAKE),
                 random.randint(-DEVOURER_LINE_SHAKE, DEVOURER_LINE_SHAKE)) if fierce else (0, 0))
        lift = DEVOURER_LINE_RAISE if self.devourer_line_lifted else 0  # (Clear of the FRENZIED word)
        self.screen.blit(label, label.get_rect(midbottom=(bar.centerx + jolt[0], name_rect.top - 12 - lift + jolt[1])))

    def devourer_shove(self):
        """(from, to) for the player shoved back from the bursting circle
        (to DEVOURER_SHOVE_TO tiles out, inside the walls), or None if
        they're far enough already."""
        room = self.room
        middle = pygame.math.Vector2(room.boss_spot)
        start = pygame.math.Vector2(self.player.hitbox.center)
        reach = DEVOURER_SHOVE_TO * Room.TILE_SIZE
        away = start - middle
        if away.length() >= reach:
            return None
        if away.length_squared() < 1:       # (Right on it: back toward the door)
            away = pygame.math.Vector2(-1 if "west" in room.doors else 1, 0)
        end = middle + away.normalize() * reach
        floor = room.rect.inflate(-2 * Room.TILE_SIZE - self.player.hitbox.width,
                                  -2 * Room.TILE_SIZE - self.player.hitbox.height)
        end.x = min(max(end.x, floor.left), floor.right)
        end.y = min(max(end.y, floor.top), floor.bottom)
        return start, end

    # --- The Devourer's vignette ------------------------------------------- #
    def devourer_stance(self):
        """His stance for the vignette ("passive", "aggressive", "lasers"),
        or None outside his fight."""
        boss = self.boss
        if isinstance(boss, Enemy.DevourerBoss) and boss.state == "shift" and boss.alive():
            return "lasers"                 # (His change: the dark purple)
        if (not isinstance(boss, Enemy.DevourerBoss) or self.boss_intro > 0
                or boss.state != "chase" or not boss.alive()):
            return None
        return boss.mode if boss.mode in DEVOURER_VIGNETTES else "passive"

    def update_devourer_vignette(self, dt):
        """Blend the vignette toward his stance."""
        want = self.devourer_stance()
        v = self.devourer_vignette
        if v is None:
            if want is None:
                return
            v = self.devourer_vignette = {"from": None, "to": want, "k": 0.0}
        if want != v["to"]:
            v["from"], v["to"], v["k"] = v["to"], want, 0.0
        v["k"] = min(1.0, v["k"] + dt / DEVOURER_VIGNETTE_BLEND)
        if v["to"] is None and v["k"] >= 1:
            self.devourer_vignette = None

    def vignette_surface(self, stance):
        """The screen-sized vignette for `stance` (made once): clear in the
        middle, its color thickening toward the edges."""
        cache = getattr(self, "_vignettes", None)
        if cache is None:
            cache = self._vignettes = {}
        key = (stance, self.camera.size)
        if key not in cache:
            color, strongest = DEVOURER_VIGNETTES[stance]
            w, h = self.camera.size
            surface = pygame.Surface((w, h), pygame.SRCALPHA)
            surface.fill((*color, strongest))
            steps = 40
            for i in range(steps + 1):          # Ellipses inward, each a little clearer
                share = i / steps
                scale = 1.45 - (1.45 - DEVOURER_VIGNETTE_INNER) * share
                alpha = round(strongest * (1 - share) ** 1.6)
                box = pygame.Rect(0, 0, w * scale, h * scale)
                box.center = (w // 2, h // 2)
                pygame.draw.ellipse(surface, (*color, alpha), box)
            cache[key] = surface
        return cache[key]

    def miasma_texture(self):
        """The miasma's fog (made once): soft purple billows, a little
        bigger than the room's view, so it can drift."""
        if getattr(self, "_miasma", None) is None:
            rng = random.Random(23)
            w, h = ROOM_WIDTH + MIASMA_DRIFT_MARGIN, ROOM_HEIGHT + MIASMA_DRIFT_MARGIN
            fog = pygame.Surface((w, h), pygame.SRCALPHA)
            fog.fill((*MIASMA_COLOR, 120))
            for _ in range(90):                 # Billows: soft, denser in their middles
                x, y, r = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(50, 150)
                light = rng.random() < 0.5
                color = MIASMA_LIGHT if light else MIASMA_DARK
                layer = pygame.Surface((round(r * 2), round(r * 2)), pygame.SRCALPHA)
                for k in range(10, 0, -1):
                    pygame.draw.circle(layer, (*color, 7), (r, r), r * k / 10)
                fog.blit(layer, (x - r, y - r))
            self._miasma = fog
        return self._miasma

    def draw_miasma(self):
        """The Plague Doctor's miasma over the room's view: a thin purple fog
        drifting, thicker each time he's thrown it (MIASMA_ALPHA)."""
        boss = self.boss
        level = getattr(boss, "miasma_level", 0) if isinstance(boss, Enemy.PlagueDoctorBoss) else 0
        if level <= 0:
            return
        start, step, most = MIASMA_ALPHA
        fog = self.miasma_texture()
        now = pygame.time.get_ticks() / 1000
        margin = MIASMA_DRIFT_MARGIN
        x = round((math.sin(now * 0.11) * 0.5 + 0.5) * margin)
        y = round((math.cos(now * 0.07) * 0.5 + 0.5) * margin)
        fog.set_alpha(min(most, start + step * (level - 1)))
        clip = self.screen.get_clip()
        self.screen.set_clip(pygame.Rect(ROOM_OFFSET, (ROOM_WIDTH, ROOM_HEIGHT)))
        self.screen.blit(fog, (ROOM_OFFSET[0] - x, ROOM_OFFSET[1] - y))
        self.screen.set_clip(clip)

    def draw_devourer_vignette(self):
        """The vignette over the room's view: the last stance's fading out
        as the new one's fades in."""
        v =self.devourer_vignette
        if v is None or self.devourer_stance() is None and v["to"] is not None:
            return
        for stance, weight in ((v["from"], 1 - v["k"]), (v["to"], v["k"])):
            if stance is None or weight <= 0:
                continue
            layer = self.vignette_surface(stance)
            layer.set_alpha(round(255 * weight))
            self.screen.blit(layer, ROOM_OFFSET)

    def update_devourer_rift(self, dt):
        """Each frame of a boss room, the bosses' extras: the player's
        Distorted (the Devourer's second form) and Miasmic (the Plague
        Doctor's fight) kept to their fights, the boss's lines and the
        Devourer's vignette, the Plague Doctor's slash wiping the player's
        shots, the room shattering (made ready, started, falling away); and,
        once all of the Devourer is out of it, his rift closes."""
        boss = self.boss
        if self.player is not None:             # Distorted: from his breach till he's beaten
            self.player.distorted = bool(isinstance(boss, Enemy.DevourerBoss) and boss.phase2
                                         and boss.state != "defeat" and boss.alive())
            if self.player.miasmic and not (isinstance(boss, Enemy.PlagueDoctorBoss) and boss.alive()):
                self.player.miasmic = 0         # Miasmic: only while the Plague Doctor's fight lasts
        self.tick_devourer_taunt(dt)
        self.update_devourer_vignette(dt)
        wipe = getattr(boss, "wipe_cue", None) if boss is not None else None
        if wipe is not None:                    # (The Plague Doctor's slash: the player's shots in it are gone)
            boss.wipe_cue = None
            for shot in list(self.player_shots):
                if wipe(shot.hitbox):
                    shot.kill()
        boss = self.boss
        if (isinstance(boss, Enemy.DevourerBoss) and boss.big_rift is not None and boss.shift is not None
                and boss.shift["phase"] == "wait" and boss.shift["t"] > 1.0):
            self.prepare_shatter(boss.big_rift["pos"])     # (Ready before he breaches)
        self.take_devourer_line()
        cue = getattr(self.boss, "shatter_cue", None) if self.boss is not None else None
        if cue is not None:
            self.boss.shatter_cue = None
            self.start_shatter(cue)
        if self.shatter is not None:
            self.shatter["t"] += dt
            hold, fade = SHATTER_FLASH
            self.shatter["white"] = max(0.0, 1 - max(0.0, self.shatter["t"] - hold) / fade)
            last = max((s["delay"] for s in self.shatter["shards"]), default=0)
            if self.shatter["t"] >= last + SHATTER_FALL:
                self.shatter = None             # (All gone: just the void)
        room = self.room
        if getattr(room, "rift_open", 0.0) <= 0 or self.devourer_scene is not None:
            return
        if self.boss is not None and not getattr(self.boss, "fully_out", True):
            return
        room.rift_open = max(0.0, room.rift_open - dt / DEVOURER_RIFT_CLOSE)

    def devourer_shake(self):
        """How far the screen's shaken this frame by the Devourer's coming
        (or by the room shattering)."""
        scene = self.devourer_scene
        amount = scene["shake"] if scene is not None else 0.0
        boss = self.boss
        if (isinstance(boss, Enemy.DevourerBoss) and boss.shift is not None
                and boss.shift["phase"] == "wait"):      # (The big rift forming: violently)
            low, high = DEVOURER_RIFT_QUAKE
            amount = max(amount, low + (high - low) * min(1.0, boss.shift["t"] / boss.INTRO_LENGTH))
        if self.shatter is not None:
            size, time = SHATTER_SHAKE
            amount = max(amount, size * max(0.0, 1 - self.shatter["t"] / time))
        if amount <= 0:
            return (0, 0)
        return (round(random.uniform(-amount, amount)), round(random.uniform(-amount, amount)))

    # --- The room shattering (his second form) ------------------------------ #
    def start_shatter(self, origin):
        """The whole room (floor and walls) breaks into shards that fly out
        from `origin` and fall away; from now on it's drawn as the void.
        (Its shards are cut beforehand if they can be: prepare_shatter.)"""
        room = self.room
        ready = getattr(self, "_shatter_ready", None)
        self._shatter_ready = None
        shards = (ready[2] if ready is not None and ready[0] is room
                  and pygame.math.Vector2(ready[1]).distance_to(origin) < 1 else self.cut_shards(origin))
        room.shattered = True
        self.shatter = {"t": 0.0, "shards": shards, "white": 1.0}
        Sound.play("orb_burst")
        Sound.play("impact")
        print(f"The arena shatters ({len(shards)} shards).")
        self.enlarge_arena()

    def enlarge_arena(self):
        """(In the flash) The arena grows ARENA_GROW tiles each side, all of
        it the void; everything in it moves with it (so nothing shifts on
        screen), and the view widens (ARENA_ZOOM)."""
        room = self.room
        pad_c, pad_r = ARENA_GROW
        offset = (pad_c * Room.TILE_SIZE, pad_r * Room.TILE_SIZE)
        d = pygame.math.Vector2(offset)
        Room.enlarge_room(room, pad_c, pad_r)
        player = self.player
        player.pos += d
        player.hitbox.move_ip(offset)
        player.sync_sprite_to_hitbox()
        # What they're held inside (and their shots: Player.bounds), and the walls they
        # meet, are the grown room's now (they were the old room's, taken as they came in)
        player.bounds = room.rect
        player.walls = room.locked_walls if self.doors_locked else room.walls
        if self.boss is not None and hasattr(self.boss, "shift_by"):
            self.boss.shift_by(offset)
        for group in (self.projectiles, self.player_shots, self.coins, self.objects, self.effects, self.texts):
            for sprite in group:
                if hasattr(sprite, "pos"):
                    sprite.pos = pygame.math.Vector2(sprite.pos) + d
                for name in ("hitbox", "rect"):
                    box = getattr(sprite, name, None)
                    if isinstance(box, pygame.Rect):
                        box.move_ip(offset)
                if hasattr(sprite, "bounds"):           # (Shots in flight: the grown room's edges)
                    sprite.bounds = room.rect
                if hasattr(sprite, "walls"):
                    sprite.walls = room.wall_rects
        if self.shatter is not None:
            for shard in self.shatter["shards"]:
                shard["pos"] = shard["pos"] + d
        if self.camera_hold is not None:
            self.camera_hold = (self.camera_hold[0] + d.x, self.camera_hold[1] + d.y)
        self.camera.move_ip(offset)
        self.fit_surfaces(room.size)
        room.zoom = self.zoom = ARENA_ZOOM
        self.clamp_view(self.camera)
        print(f"The arena grows to {room.cols}x{room.rows} tiles; the view widens x{ARENA_ZOOM}.")

    def prepare_shatter(self, origin):
        """(While the big rift forms) cut the shards, and make the void, now,
        so the breach itself doesn't stall."""
        ready = getattr(self, "_shatter_ready", None)
        if ready is not None and ready[0] is self.room:
            return
        self._shatter_ready = (self.room, pygame.math.Vector2(origin), self.cut_shards(origin))
        grow_c, grow_r = ARENA_GROW            # (The void at the size the arena's about to grow to)
        self.void_of_size(((self.room.cols + 2 * grow_c) * Room.TILE_SIZE,
                           (self.room.rows + 2 * grow_r) * Room.TILE_SIZE))

    def cut_shards(self, origin):
        """The room's image cut into shards (two triangles a SHATTER_CELL
        cell, their corners jittered), each set to fly out from `origin`."""
        room = self.room
        image = room.image
        w, h = image.get_size()
        cell = SHATTER_CELL
        cols, rows = w // cell + 1, h // cell + 1
        rng = random.Random(7)
        corners = {}
        for c in range(cols + 1):
            for r in range(rows + 1):
                jitter = 0 if c in (0, cols) or r in (0, rows) else cell * 0.3
                corners[c, r] = (min(w, max(0, c * cell + rng.uniform(-jitter, jitter))),
                                 min(h, max(0, r * cell + rng.uniform(-jitter, jitter))))
        origin = pygame.math.Vector2(origin) - room.rect.topleft
        shards = []
        for c in range(cols):
            for r in range(rows):
                a, b2, c2, d = corners[c, r], corners[c + 1, r], corners[c + 1, r + 1], corners[c, r + 1]
                for tri in ((a, b2, c2), (a, c2, d)) if rng.random() < 0.5 else ((a, b2, d), (b2, c2, d)):
                    box = pygame.Rect(min(p[0] for p in tri), min(p[1] for p in tri), 1, 1)
                    box.width = max(1, round(max(p[0] for p in tri) - box.left) + 1)
                    box.height = max(1, round(max(p[1] for p in tri) - box.top) + 1)
                    box = box.clip(image.get_rect())
                    if box.width < 2 or box.height < 2:
                        continue
                    piece = pygame.Surface(box.size, pygame.SRCALPHA)
                    piece.blit(image, (0, 0), area=box)
                    mask = pygame.Surface(box.size, pygame.SRCALPHA)
                    pygame.draw.polygon(mask, (255, 255, 255, 255), [(x - box.left, y - box.top) for x, y in tri])
                    piece.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
                    pygame.draw.polygon(piece, (235, 210, 255), [(x - box.left, y - box.top) for x, y in tri], 1)
                    middle = pygame.math.Vector2(box.center)
                    away = middle - origin
                    way = away.normalize() if away.length_squared() else pygame.math.Vector2(1, 0)
                    shards.append({"image": piece, "pos": middle + room.rect.topleft,
                                   "vel": way.rotate(rng.uniform(-25, 25)) * rng.uniform(*SHATTER_SPEED),
                                   "spin": rng.uniform(-260, 260), "delay": away.length() / SHATTER_WAVE})
        return shards

    def void_surface(self, room):
        """The spatial void under the shattered room (made once a room):
        dark space, soft nebulae, and stars."""
        return self.void_of_size(room.rect.size)

    def void_of_size(self, size):
        """The void (dark space, nebulae and stars) at `size`; the last one
        made is kept, so it's only made again for another size."""
        cache =getattr(self, "_void", None)
        if cache is not None and cache[0] == tuple(size):
            return cache[1]
        w, h = size
        rng = random.Random(11)
        void = pygame.Surface((w, h))
        void.fill(VOID_BASE)
        glow = pygame.Surface((w, h), pygame.SRCALPHA)
        for _ in range(VOID_NEBULAE):
            color = rng.choice(((120, 50, 200), (60, 70, 210), (200, 60, 170), (90, 40, 150)))
            cx, cy = rng.uniform(0, w), rng.uniform(0, h)
            radius = rng.uniform(150, 420)
            for k in range(12, 0, -1):          # (Soft: rings fading out)
                pygame.draw.circle(glow, (*color, round(5 + 2 * (12 - k))), (cx, cy), radius * k / 12)
        void.blit(glow, (0, 0))
        for _ in range(VOID_STARS):
            x, y = rng.randrange(w), rng.randrange(h)
            tint = rng.choice(((255, 255, 255), (200, 210, 255), (255, 200, 240), (180, 160, 255)))
            bright = rng.uniform(0.35, 1.0)
            color = tuple(round(c * bright) for c in tint)
            if rng.random() < 0.08:
                pygame.draw.circle(void, color, (x, y), 2)
            else:
                void.set_at((x, y), color)
        self._void = (tuple(size), void)
        return void

    def small_void(self):
        """The void shrunk to the zoomed view's scale (made once a size)."""
        void = self.void_surface(self.room)
        cache = getattr(self, "_small_void", None)
        key = (void.get_size(), self.zoom)
        if cache is None or cache[0] != key:
            w, h = void.get_size()
            cache = self._small_void = (key, pygame.transform.smoothscale(
                void, (round(w / self.zoom), round(h / self.zoom))))
        return cache[1]

    def draw_void(self, world):
        """The void where the room was: its stars twinkling, and a faint
        line where the floor's edge was (the walls still hold the player in)."""
        room = self.room
        view = self.view_rect().clip(room.rect)    # (Only what's on screen: the void's big)
        if self.zoom == 1.0:
            world.blit(self.void_surface(room), view.topleft, area=view.move(-room.rect.left, -room.rect.top))
        # (Zoomed out, the world's left clear here (render_world fills it VOID_BASE): the void
        # goes under it on the screen, already shrunk: see draw)
        now = pygame.time.get_ticks() / 1000
        rng = random.Random(5)
        for i in range(60):                     # A few stars twinkling
            x, y = room.rect.left + rng.randrange(room.rect.width), room.rect.top + rng.randrange(room.rect.height)
            k = 0.5 + 0.5 * math.sin(now * rng.uniform(1.5, 4) + i)
            if k > 0.6 and view.collidepoint(x, y):
                pygame.draw.circle(world, (230, 220, 255), (x, y), 1 + round(k))
        edge = room.rect.inflate(-2 * Room.TILE_SIZE, -2 * Room.TILE_SIZE)
        pulse = 0.6 + 0.4 * math.sin(now * 2)
        dim = 0.25 * pulse                      # (Faint: the void's color, a little of VOID_EDGE in it)
        color = tuple(round(6 + (c - 6) * dim) for c in VOID_EDGE)
        pygame.draw.rect(world, color, edge, 2)

    def draw_shatter(self, world):
        """The shards still falling: each, once the wave reaches it, flying
        out, spinning, and shrinking away into the void."""
        if self.shatter is None:
            return
        t = self.shatter["t"]
        view = self.view_rect().inflate(SHATTER_CELL * 2, SHATTER_CELL * 2)
        for shard in self.shatter["shards"]:
            age = t - shard["delay"]
            if age <= 0:                        # (Not reached yet: still in place)
                world.blit(shard["image"], shard["image"].get_rect(center=(round(shard["pos"].x), round(shard["pos"].y))))
                continue
            k = age / SHATTER_FALL
            if k >= 1:
                continue
            where = shard["pos"] + shard["vel"] * age
            if not view.collidepoint(where):
                continue
            angle = round(shard["spin"] * age / SHATTER_ANGLE_STEP) * SHATTER_ANGLE_STEP
            scale = max(0.05, round((1 - k) ** 1.4 / SHATTER_SIZE_STEP) * SHATTER_SIZE_STEP)
            if shard.get("look") != (angle, scale):     # (Only remade when it's changed enough to see)
                shard["look"] = (angle, scale)
                shard["turned"] = pygame.transform.rotozoom(shard["image"], angle, scale)
            image = shard["turned"]
            image.set_alpha(round(255 * (1 - k ** 2)))
            world.blit(image, image.get_rect(center=(round(where.x), round(where.y))))

    def draw_devourer_rift(self, world):
        """The Devourer's summoning circle (crackling and sparking as he
        comes, a flash as it bursts) and then his rift: a jagged tear in
        the floor onto a swirling purple void."""
        room = self.room
        circle = getattr(room, "summon_circle", False)
        rift = getattr(room, "rift_open", 0.0)
        if not circle and rift <= 0:
            return
        scene = self.devourer_scene
        now = pygame.time.get_ticks() / 1000
        cx, cy = room.boss_spot
        if circle:
            share = (min(1.0, scene["t"] / DEVOURER_CRACKLE_TIME)
                     if scene is not None and scene["phase"] == "crackle" else 0.0)
            R = DEVOURER_CIRCLE_RADIUS
            size = round(R * 4)
            layer = pygame.Surface((size, size), pygame.SRCALPHA)
            mid = pygame.math.Vector2(size / 2, size / 2)
            pulse = 0.5 + 0.5 * math.sin(now * (3 + 14 * share))
            pygame.draw.circle(layer, (*DEVOURER_VIOLET, round(40 + 80 * share + 30 * pulse)),
                               mid, round(R * (1.15 + 0.25 * share)))
            line = tuple(min(255, round(c + (255 - c) * share * pulse)) for c in DEVOURER_VIOLET)
            pygame.draw.circle(layer, line, mid, R, 2)
            pygame.draw.circle(layer, line, mid, round(R * 0.78), 1)
            spin = now * 25
            for start in (0, 60):                   # Two triangles: a six-pointed star
                points = [mid + pygame.math.Vector2(R * 0.78, 0).rotate(spin + start + 120 * k)
                          for k in range(3)]
                pygame.draw.polygon(layer, line, points, 1)
            for k in range(12):                     # Runes between the rings, turning the other way
                at = mid + pygame.math.Vector2(R * 0.89, 0).rotate(-spin * 1.5 + 30 * k)
                tick = pygame.math.Vector2(0, 5).rotate(-spin * 1.5 + 30 * k)
                pygame.draw.line(layer, DEVOURER_PINK, at - tick, at + tick, 2)
            if share > 0:                           # Sparks crackling off it, more and more
                for _ in range(round(2 + 12 * share)):
                    point = mid + pygame.math.Vector2(R, 0).rotate(random.uniform(0, 360))
                    way = (point - mid).normalize()
                    bolt = [pygame.math.Vector2(point)]
                    for _ in range(random.randint(2, 5)):
                        bolt.append(bolt[-1] + way.rotate(random.uniform(-60, 60)) * random.uniform(6, 16 + 18 * share))
                    color = random.choice(((255, 255, 255), DEVOURER_PINK, (170, 220, 255)))
                    pygame.draw.lines(layer, color, False, bolt, random.choice((1, 2)))
            world.blit(layer, layer.get_rect(center=(round(cx), round(cy))))
        if rift > 0:
            rx, ry = (r * rift for r in DEVOURER_RIFT_RADII)
            size = (round(rx * 2.6) + 4, round(ry * 2.6) + 4)
            layer = pygame.Surface(size, pygame.SRCALPHA)
            mid = pygame.math.Vector2(size[0] / 2, size[1] / 2)
            edge = []                               # (Jagged: the same jags every frame)
            for k in range(36):
                jag = 1 + 0.16 * math.sin(k * 2.7) + 0.1 * math.sin(k * 5.3 + 1)
                a = math.radians(k * 10)
                edge.append(mid + pygame.math.Vector2(math.cos(a) * rx * jag, math.sin(a) * ry * jag))
            pygame.draw.polygon(layer, (*DEVOURER_VIOLET, 70), [mid + (p - mid) * 1.15 for p in edge])
            pygame.draw.polygon(layer, (10, 2, 22), edge)
            for arm in range(5):                    # The void, swirling
                points = []
                for u in range(1, 19):
                    t = u / 18
                    a = math.radians(arm * 72 + t * 420 + now * 140)
                    points.append(mid + pygame.math.Vector2(math.cos(a) * rx * 0.92 * t,
                                                            math.sin(a) * ry * 0.92 * t))
                color = (150, 60, 230) if arm % 2 else (230, 120, 255)
                pygame.draw.lines(layer, (*color, 200), False, points, 3)
            core = 0.7 + 0.3 * math.sin(now * 6)
            pygame.draw.ellipse(layer, (*DEVOURER_PINK, round(150 * core)),
                                pygame.Rect(0, 0, rx * 0.35, ry * 0.35).move(mid.x - rx * 0.175, mid.y - ry * 0.175))
            pygame.draw.polygon(layer, (220, 160, 255), edge, 2)
            world.blit(layer, layer.get_rect(center=(round(cx), round(cy))))
            scene = self.devourer_scene
            if scene is not None and scene["phase"] == "burst":     # The burst's flash
                k = scene["t"] / DEVOURER_BURST_TIME
                r = round(40 + 260 * k)
                flash = pygame.Surface((r * 2 + 8, r * 2 + 8), pygame.SRCALPHA)
                pygame.draw.circle(flash, (255, 230, 255, round(220 * (1 - k))), (r + 4, r + 4), r)
                pygame.draw.circle(flash, (255, 255, 255, round(255 * (1 - k))), (r + 4, r + 4), r, 6)
                world.blit(flash, flash.get_rect(center=(round(cx), round(cy))))

    def draw_devourer_cracks(self):
        """Cracks spreading across the screen as the Devourer comes, each
        from where it struck (dark, with a bright edge, like broken glass)."""
        scene = self.devourer_scene
        if scene is None or not scene["cracks"]:
            return
        ox, oy = ROOM_OFFSET
        for crack in scene["cracks"]:
            grown = (scene["time"] - crack["appear"]) / DEVOURER_CRACK_GROW
            if grown <= 0:
                continue
            for line in crack["branches"]:
                shown = max(2, min(len(line), round(1 + grown * (len(line) - 1))))
                points = [(p.x + ox, p.y + oy) for p in line[:shown]]
                pygame.draw.lines(self.screen, (18, 10, 30), False, points, 3)
                pygame.draw.lines(self.screen, (235, 230, 255), False,
                                  [(x + 1, y - 1) for x, y in points], 1)

    def fully_on_island(self):
        """True once the player is all the way onto the Scourge's island,
        and a full tile past its shore (so the bridge can't fall away under
        them): their hitbox, stretched a tile back toward the door, is all on
        the island."""
        room = self.room
        box = self.player.hitbox
        back = -1 if "west" in room.doors else 1        # (Toward the door)
        reach = box.union(box.move(back * Room.TILE_SIZE, 0))
        corners = (reach.topleft, (reach.right - 1, reach.top),
                   (reach.left, reach.bottom - 1), (reach.right - 1, reach.bottom - 1))
        return all(room.on_island(corner) for corner in corners)

    def _scourge_probe(self):
        """A stand-in with just what AquaticScourge.path_point needs, to
        find where it will breach before it exists."""
        probe = type("ScourgeProbe", (), {})()
        rx, ry = Room.SCOURGE_ISLAND_RADII
        lane = Enemy.AquaticScourge.LANE
        probe.center = pygame.math.Vector2(self.room.rect.center)
        probe.radii = ((rx + lane) * Room.TILE_SIZE, (ry + lane) * Room.TILE_SIZE)
        probe.WEAVE, probe.WEAVE_LOBES = Enemy.AquaticScourge.WEAVE, Enemy.AquaticScourge.WEAVE_LOBES
        probe.WIGGLE, probe.WIGGLE_SPEED = Enemy.AquaticScourge.WIGGLE, Enemy.AquaticScourge.WIGGLE_SPEED
        return probe

    def check_miniboss_trigger(self):
        """Start the miniboss the first time the player nears the far end of
        a bridge it's waiting on, or (in the sea room) nears any way out
        other than the door they came in by."""
        room = self.room
        if (not room.miniboss or room.miniboss_triggered or self.boss
                or self.entry_side is None or room.miniboss in ("angel", "comatus")):
            return                          # (Comatus waits to be talked to)
        if room.miniboss == "sea":
            reach = SEA_TRIGGER_TILES * Room.TILE_SIZE
            player = pygame.math.Vector2(self.player.hitbox.center)
            for side, door in room.door_rects.items():
                if side != self.entry_side and player.distance_to(door.center) <= reach:
                    self.start_miniboss()
                    return
            return
        far_side = Room.OPPOSITE[self.entry_side]
        door = room.door_rects.get(far_side)
        if door is None:
            return
        reach = MINIBOSS_TRIGGER_TILES * Room.TILE_SIZE
        if abs(self.player.hitbox.centerx - door.centerx) <= reach:
            self.start_miniboss(far_side)

    def start_miniboss(self, far_side=None, opponent=None, kind=None, keep_music=False):
        """Start the room's miniboss (or boss) fight. The Black Knight drops
        in between the player and the far door (`far_side`); the Scourge of
        the Sea rises out of the sea room's water; the angel comes down into
        the middle of the hole; a boss already among the room's enemies
        (`opponent`: e.g. Comatus, Sail, the Devourer) takes up the fight.
        `kind` (default: the room's miniboss) picks its BOSS_TRACKS music;
        `keep_music` leaves what's playing on. The doors lock (it's an enemy
        in the room) and the intro begins: the warning plays and its bar
        fills while everyone is frozen."""
        room = self.room
        room.miniboss_triggered = True
        kind = kind or room.miniboss        # (A second phase brings its own: "ceraphina")
        if opponent is not None:
            self.boss = opponent
        elif room.miniboss == "sea":
            self.boss = Enemy.SeaMiniboss(room.rect.center, room, self.player,
                                          self.projectiles, self.enemies)
        elif room.miniboss == "angel":
            # It comes down into the middle of the hole
            self.boss = Enemy.AngelBoss(room.hole_rect.center, room, self.player,
                                        self.projectiles, self.enemies)
        else:
            door = room.door_rects[far_side]
            step = 1 if far_side == "east" else -1
            spot = (door.centerx - step * MINIBOSS_SPAWN_TILES * Room.TILE_SIZE, door.centery)
            self.boss = Enemy.KnightMiniboss(spot, room, self.player, self.projectiles,
                                             self.enemies)
        self.boss.kind = kind
        self.boss_intro = BOSS_INTRO_TIME
        self.projectiles.empty()
        self.player_shots.empty()
        self.player.knockback.update(0, 0)
        # The boss music's intro starts right away, under the warning; when
        # it finishes, the main boss track loops (see handle_events). A boss
        # with no intro track gets silence until the fight starts.
        intro, loop = BOSS_TRACKS.get(kind, (None, None))
        if keep_music:
            self.boss_track_after_intro = None      # (Its music is already under way)
        elif intro:
            self.boss_track_after_intro = None
            self.play_music(intro, then=loop)
        else:
            self.boss_track_after_intro = loop
            Sound.stop_music()
            self.show_track(None)
        Sound.play("warning")
        print(f"Miniboss: {self.boss.BOSS_NAME}!")

    def update_boss_music_cue(self):
        """A boss can ask for a change of music (its music_cue): ("fade",
        seconds) fades the current track out; "phase2" starts
        SAIL_PHASE2_TRACK (Sail's); "devourer_phase2" Universal Collapse (its
        intro, then its loop); "glitch_enraged" Last Voyage's transition, then
        Honko's Theme (GLITCH_ENRAGED_*)."""
        cue = getattr(self.boss, "music_cue", None) if self.boss is not None else None
        if cue is None:
            return
        self.boss.music_cue = None
        self.boss_track_after_intro = None
        if cue == "phase2":
            self.play_music(SAIL_PHASE2_TRACK)
        elif cue == "devourer_phase2":      # (Its intro once, then the loop: he breaches as it turns)
            self.play_music(DEVOURER_PHASE2_INTRO, then=DEVOURER_PHASE2_LOOP)
        elif cue == "glitch_enraged":       # (Last Voyage's transition, into Honko's Theme)
            Sound.play_music(GLITCH_ENRAGED_TRANSITION, then=list(GLITCH_ENRAGED_TRACKS), fade_ms=120)
            self.show_track(GLITCH_ENRAGED_TRANSITION)
        else:
            Sound.fade_out_music(round(cue[1] * 1000))
            self.show_track(None)

    def update_boss_intro(self, dt):
        """While the warning plays nobody acts; the boss only drops into
        place. Then the fight begins."""
        self.boss_intro -= dt
        self.enemies.update(dt)
        self.update_camera(dt)
        scene = self.devourer_scene
        if scene is not None:               # (The Devourer's white-out, holding, then fading)
            scene["t"] += dt
            fade_time = max(0.1, BOSS_INTRO_TIME - DEVOURER_WHITE_HOLD - 0.2)
            scene["white"] = max(0.0, min(1.0, 1 - (scene["t"] - DEVOURER_WHITE_HOLD) / fade_time))
            if scene["t"] >= DEVOURER_WHITE_HOLD and self.devourer_taunt is None:
                self.devourer_taunt = 0.0       # (As the white fades: his taunt)
                self.devourer_line = (DEVOURER_TAUNT, False)
                self.devourer_line_colors = (DEVOURER_TAUNT_COLOR, DEVOURER_TAUNT_OUTLINE)
        self.tick_devourer_taunt(dt)
        if self.boss_intro <= 0:
            self.boss_intro = 0.0
            self.devourer_scene = None
            self.boss.begin_fight()
            if self.camera_hold is not None:
                # The camera was held on the boss: glide back to the player
                self.camera_hold = None
                self.camera_gliding = True
            if self.boss_track_after_intro:
                self.play_music(self.boss_track_after_intro)
                self.boss_track_after_intro = None

    # --- Lucian ---------------------------------------------------------------- #
    def lucian_boss(self):
        """Lucian, if he's in this room (calm or not), else None."""
        return next((e for e in self.enemies if isinstance(e, Enemy.LucianBoss)), None)

    def start_lucian_talk(self):
        """The camera's on him: he speaks, Facing One's Past under it (its
        opening, then its loop for as long as he talks)."""
        self.boss_room_phase = "talk"
        lucian = self.lucian_boss()
        if os.path.exists(LUCIAN_PRELUDE):
            intro = LUCIAN_PRELUDE_INTRO if os.path.exists(LUCIAN_PRELUDE_INTRO) else None
            self.play_music(intro or LUCIAN_PRELUDE, then=LUCIAN_PRELUDE if intro else None)
        self.open_dialogue(Dialogue.Dialogue(
            lucian.SPEAKER, LUCIAN_PAGES, on_close=lambda _: self.begin_lucian_swipe(),
            portrait=Enemy.LucianBoss.portrait()))

    def begin_lucian_swipe(self):
        """He's done talking (Lucian, or the Plague Doctor): the music fades
        quickly into the transition (update_lucian_swipe) and the black swipe
        crosses the screen."""
        Sound.clear_follow_up()
        Sound.fade_out_music(round(LUCIAN_FADE * 1000))
        self.lucian_music = LUCIAN_FADE
        Sound.play("encounter")
        self.boss_room_phase = "swipe"
        self.lucian_swipe = 0.0
        return None

    def update_lucian_swipe(self, dt):
        """The swipe crosses the screen (Lucian's, Ridico's or the Plague
        Doctor's); with it covered (halfway) he takes his true form, and once
        it's cleared the fight begins. For Lucian and the Plague Doctor, his
        prelude's transition starts once the prelude has faded, his boss
        theme after it (its intro, then its loop: Critical Clash 2 for
        Lucian); Ridico's theme is already playing (begin_ridico_swipe)."""
        lucian = self.lucian_boss() or self.ridico_boss() or self.plague_boss()    # (Whoever it's for)
        doctor = isinstance(lucian, Enemy.PlagueDoctorBoss)
        if self.lucian_music is not None:
            self.lucian_music -= dt
            if self.lucian_music <= 0:
                self.lucian_music = None
                transition = PLAGUE_TRANSITION if doctor else LUCIAN_TRANSITION
                after = BOSS_TRACKS["plague_doctor" if doctor else "lucian"]
                Sound.play_music(transition, then=list(after), fade_ms=round(LUCIAN_FADE_IN * 1000))
                self.show_track(transition)
        self.lucian_swipe = min(1.0, self.lucian_swipe + dt / LUCIAN_SWIPE_TIME)
        if lucian is not None:
            if lucian.state == "calm" and self.lucian_swipe >= 0.5:
                lucian.transform()          # (Behind the swipe)
                if not isinstance(lucian, Enemy.RidicoBoss):    # (Ridico's stays put)
                    self.camera_hold = lucian.hitbox.center
            lucian.frame_time += dt
            lucian.animate(0)
        self.update_camera(dt)
        self.player.animate(0)
        if self.lucian_swipe >= 1.0:
            # Cleared: the usual boss intro (the warning sounds and his bar
            # fills while everyone waits), his music carrying on; then the
            # fight begins and the camera glides back to the player
            self.lucian_swipe = None
            self.boss_room_phase = "fight"
            if lucian is not None:
                kind = ("ridico" if isinstance(lucian, Enemy.RidicoBoss)
                        else "plague_doctor" if doctor else "lucian")
                self.start_miniboss(opponent=lucian, kind=kind, keep_music=True)
            else:
                self.camera_hold = None
                self.camera_gliding = True

    def draw_lucian_swipe(self):
        """The black swipe: a slanted band sweeping left to right across the
        room's view, first covering it, then (from halfway) clearing it, a
        thin glow along its moving edge."""
        if self.lucian_swipe is None:
            return
        area = pygame.Rect(ROOM_OFFSET, (ROOM_WIDTH, ROOM_HEIGHT))
        slant = LUCIAN_SWIPE_SLANT
        half = self.lucian_swipe * 2
        covering = half < 1.0
        t = half if covering else half - 1.0
        ease = t * t * (3 - 2 * t)
        sweep = area.left + (area.width + slant) * ease    # Where the moving edge is, at the top
        if covering:
            trail, lead = area.left - slant - 10, sweep
        else:
            trail, lead = sweep, area.right + slant + 10
        band = [(trail, area.top), (lead, area.top),
                (lead - slant, area.bottom), (trail - slant, area.bottom)]
        clip = self.screen.get_clip()
        self.screen.set_clip(area)
        pygame.draw.polygon(self.screen, (0, 0, 0), band)
        edge_x = lead if covering else trail
        pygame.draw.line(self.screen, LUCIAN_SWIPE_EDGE, (edge_x, area.top),
                         (edge_x - slant, area.bottom), 3)
        self.screen.set_clip(clip)

    # --- The Plague Doctor ------------------------------------------------------ #
    def plague_boss(self):
        """The Plague Doctor, if he's in this room (in either form), else None."""
        return next((e for e in self.enemies if isinstance(e, Enemy.PlagueDoctorBoss)), None)

    def start_plague_muse(self):
        """The camera's on him, his back to the room: Embracing the Dreadborn
        Within begins (its first part, looping), and he mutters to himself."""
        self.boss_room_phase = "talk"
        doctor = self.plague_boss()
        if os.path.exists(PLAGUE_PRELUDE):
            self.play_music(PLAGUE_PRELUDE, then=PLAGUE_PRELUDE)
        self.open_dialogue(Dialogue.Dialogue(
            Enemy.PlagueDoctorBoss.SPEAKER, PLAGUE_MUSE_PAGES,
            on_close=lambda _: self.begin_plague_turn(),
            portrait=Enemy.PlagueDoctorBoss.back_portrait()))
        if doctor is not None:
            print("The Plague Doctor mutters to himself...")

    def begin_plague_turn(self):
        """He's done musing: a moment's pause, and he turns to the player."""
        self.boss_room_phase = "turn"
        self.plague_turn = PLAGUE_TURN_TIME
        return None

    def update_plague_turn(self, dt):
        """Halfway through the pause he turns round to face the player (a
        hand held out); then he speaks, and the swipe follows."""
        doctor = self.plague_boss()
        self.plague_turn -= dt
        if doctor is not None:
            doctor.update(dt)
            if self.plague_turn <= PLAGUE_TURN_TIME / 2 and not doctor.talking:
                doctor.face_player()
                doctor.talking = True
                doctor.animate(0)
        self.update_camera(dt)
        self.player.animate(0)
        if self.plague_turn <= 0:
            self.boss_room_phase = "talk"
            self.open_dialogue(Dialogue.Dialogue(
                Enemy.PlagueDoctorBoss.SPEAKER, PLAGUE_PAGES,
                on_close=lambda _: self.begin_lucian_swipe(),
                portrait=Enemy.PlagueDoctorBoss.portrait()))

    # --- Ridico -------------------------------------------------------------------- #
    def ridico_boss(self):
        """Ridico, if he's in this room (in any form), else None."""
        return next((e for e in self.enemies if isinstance(e, Enemy.RidicoBoss)), None)

    def waiting_boss(self):
        """A boss waiting in his room for the camera to come to him (Lucian,
        Ridico or the ??? floor's glitched double), else None."""
        return self.lucian_boss() or self.ridico_boss() or self.glitch_boss()

    # --- The ??? floor's boss (the player's glitched double) ------------------- #
    def glitch_boss(self):
        """The player's glitched double, if it's in this room, else None."""
        return next((e for e in self.enemies if isinstance(e, Enemy.GlitchDouble)), None)

    def start_glitch_talk(self):
        """The camera's on it: it speaks to the player (in silence)."""
        self.boss_room_phase = "talk"
        double = self.glitch_boss()
        if double is None:
            self.boss_room_phase = "fight"
            return
        self.open_dialogue(Dialogue.Dialogue(
            double.SPEAKER, double.PAGES, on_close=lambda _: self.begin_glitch_fight(),
            portrait=double.portrait()))

    def begin_glitch_fight(self):
        """It's said its piece: the usual boss intro (the warning), then
        Last Voyage and the fight."""
        double = self.glitch_boss()
        self.boss_room_phase = "fight"
        if double is not None:
            self.start_miniboss(opponent=double, kind="glitch_double")
        return None

    # --- Beating it: the "crash" (see CRASH_FREEZE_TIME) --------------------- #
    def update_glitch_crash(self, dt):
        """Each frame: once the double starts coming apart, the music skips
        faster and faster; when it's done, the game freezes (the music
        buzzing, then silent), then crashes (crash_out). Returns True while
        frozen (nothing else moves)."""
        crash = self.glitch_crash
        if crash is None:
            boss = self.boss
            if isinstance(boss, Enemy.GlitchDouble) and boss.state == "dying":
                self.start_glitch_crash(boss)
            return False
        crash["t"] += dt
        crash["step"] -= dt
        if crash["phase"] == "dying":
            boss = crash["boss"]
            share = min(1.0, crash["t"] / boss.DEATH_GLITCH_TIME)
            if crash["step"] <= 0:
                slow, fast = CRASH_STUTTER_STEP
                crash["step"] = slow + (fast - slow) * share
                Sound.stutter_music(crash["position"] + random.uniform(-0.4, 0.4) * (0.3 + share))
                Sound.set_music_level(random.choice((1.0, 0.8, 0.5, 0.2)) if random.random() < share else 1.0)
            if boss.crash_ready:
                crash.update(phase="frozen", t=0.0, step=0.0, drawn=False, silent=False,
                             position=crash["position"] + random.uniform(0.0, 1.0))
                if pygame.mixer.get_init():
                    pygame.mixer.stop()     # (Every sound cut off mid-way...)
                Sound.set_music_level(1.0)
            return False
        if crash["t"] < CRASH_BUZZ_TIME:
            if crash["step"] <= 0:          # (...but the music, stuck on one scrap of itself)
                crash["step"] += CRASH_BUZZ_STEP
                Sound.stutter_music(crash["position"])
        elif not crash["silent"]:
            crash["silent"] = True
            Sound.stop_music()
        if crash["t"] >= CRASH_FREEZE_TIME:
            self.crash_out(crash)
        return True

    def start_glitch_crash(self, boss):
        """The double's beaten (it's begun coming apart): the win is kept
        and the run's save deleted, before anything else can happen."""
        self.glitch_crash = {"phase": "dying", "t": 0.0, "step": 0.0, "boss": boss,
                             "position": Sound.music_position() or 0.0}
        Sound.clear_follow_up()
        self.show_track(None)
        self.record_glitch_victory()

    def record_glitch_victory(self):
        """The profile keeps the win (the next run's Shard of Nihility:
        take_nihility_pending), and this run's save goes."""
        profile = Save.read_profile()
        profile["glitch_double_beaten"] = profile.get("glitch_double_beaten", 0) + 1
        profile["nihility_pending"] = True
        Save.write_profile(profile)
        Save.delete()
        print("The double is beaten: kept in the profile, the run's save deleted.")

    def draw_glitch_crash(self):
        """Over everything: the screen tearing as the double comes apart (more
        and more), and torn worst of all on the frame it freezes on."""
        crash = self.glitch_crash
        if crash is None:
            return
        if crash["phase"] == "frozen":
            share, crash["drawn"] = 1.6, True
        else:
            share = min(1.0, crash["t"] / crash["boss"].DEATH_GLITCH_TIME)
            if random.random() > 0.25 + 0.75 * share:
                return
        screen = self.screen
        w, h = screen.get_size()
        for _ in range(round(2 + 16 * share * share)):
            band = random.randint(2, round(6 + 30 * share))
            y = random.randrange(0, max(1, h - band))
            strip = screen.subsurface((0, y, w, band)).copy()
            screen.blit(strip, (random.choice((-1, 1)) * random.randint(4, round(10 + 70 * share)), y))
        for _ in range(round(1 + 8 * share)):
            screen.fill(random.choice(Room.GLITCH_COLORS),
                        (random.randrange(w), random.randrange(h), random.randint(8, 120), random.randint(1, 5)))

    def crash_out(self, crash):
        """The "crash": an error box (not when there's no real window), then
        an uncaught NihilityCrash that closes the game."""
        name = crash["boss"].BOSS_NAME
        message = (f"Unhandled exception at 0x{random.randrange(0x10000000, 0xFFFFFFFF):08X} "
                   f"in entity \"{name}\".\n\n{name} was not supposed to be back here.\n\n"
                   "Petition has stopped working and will now close.")
        print("FATAL: " + message.replace("\n\n", " "))
        if os.environ.get("SDL_VIDEODRIVER") != "dummy" and hasattr(pygame.display, "message_box"):
            try:
                pygame.display.message_box("Petition", message, message_type="error")
            except pygame.error:
                pass
        raise NihilityCrash(message)

    # --- The Shard of Nihility (the run after the double) --------------------- #
    def take_nihility_pending(self):
        """True (once) if the glitched double was beaten since the last new
        run: this run gets the Shard of Nihility."""
        profile = Save.read_profile()
        if not profile.get("nihility_pending"):
            return False
        profile["nihility_pending"] = False
        Save.write_profile(profile)
        return True

    def place_nihility(self):
        """The Shard of Nihility, lying in the start room (NIHILITY_SPOT
        tiles from the player)."""
        dungeon = self.dungeon
        if dungeon.current_coord != dungeon.start_coord:
            return None
        T = Room.TILE_SIZE
        spot = pygame.math.Vector2(self.player.hitbox.center) + pygame.math.Vector2(NIHILITY_SPOT) * T
        inner = self.room.rect.inflate(-2 * T - 32, -2 * T - 32)
        spot.x = min(max(spot.x, inner.left), inner.right)
        spot.y = min(max(spot.y, inner.top), inner.bottom)
        pickup = Pickups.WeaponPickup(spot, Weapons.get("nihility"))
        self.objects.add(pickup)
        print("The Shard of Nihility lies in the start room.")
        return pickup

    def nihility_waiting(self):
        """True if the Shard of Nihility is lying untaken in this floor's start room."""
        lying = self.room_objects.get(self.dungeon.start_coord, ()) if self.dungeon else ()
        return any(isinstance(o, Pickups.WeaponPickup) and o.weapon.id == "nihility" for o in lying)

    def nihility_floor(self, enemy):
        """The least health the Shard of Nihility's strike leaves `enemy`: 0,
        unless it's a boss with a stage still ahead (its bar's purple or blue
        mark, as boss_stage), which it's only brought down to."""
        if not getattr(enemy, "IS_BOSS", False):
            return 0
        marks = [getattr(enemy, "BAR_LOW_HEALTH", BOSS_BAR_LOW_HEALTH)]
        if getattr(enemy, "BAR_FINAL_HEALTH", None) is not None:
            marks.append(enemy.BAR_FINAL_HEALTH)
        below = [math.floor(enemy.max_health * m) for m in marks]
        below = [f for f in below if f < enemy.health - 0.5]
        return max(below) if below else 0

    def nihility_strike(self, enemy, slash):
        """The Shard of Nihility strikes `enemy`: it's defeated, or (a boss
        with a stage still ahead) brought down to that stage (nihility_floor).
        Whatever lessens hits (Blessed, a ghost's half) is made up for: it
        strikes again, harder, for the rest. Returns True if it landed."""
        owner = enemy.boss if isinstance(enemy, Enemy.ScourgeSegment) else enemy
        if getattr(enemy, "armored", False) and hasattr(enemy, "break_armor"):
            enemy.break_armor()             # (An armored zombie's plates first)
        floor = self.nihility_floor(owner)
        start = before = owner.health
        if before <= floor:
            return False
        asked = before - floor + (1 if floor == 0 else 0)
        died = enemy.take_damage(asked, slash.aim)
        for _ in range(3):
            if died or not owner.is_alive or owner.health <= floor:
                break
            dealt = before - owner.health
            if dealt <= 0:
                break                       # (None of it landed: guarding, untouchable...)
            asked = (owner.health - floor + (1 if floor == 0 else 0)) * asked / dealt
            before = owner.health
            died = enemy.take_damage(asked, slash.aim)
        if not died and floor > 0 and floor < owner.health < floor + 0.5:
            owner.health = floor
        landed = died or owner.health < start
        if landed:
            self.pops.append([pygame.math.Vector2(enemy.hitbox.center), random.choice(Room.GLITCH_COLORS), POP_TIME])
            Sound.play("lucian_teleport")
        if died:
            self.on_enemy_killed(enemy)
        return landed

    def spend_nihility(self):
        """The Shard of Nihility's struck: it's gone from the player's hand (to
        the other slot's weapon, or the Old Pistol if there's none)."""
        player = self.player
        slot = next((i for i, w in enumerate(player.weapons) if w is not None and w.one_shot), None)
        if slot is None:
            return
        player.weapons[slot] = None
        if player.weapon is None:
            if player.other_weapon is not None:
                player.switch_weapon()
            else:
                player.weapon = Weapons.get(Weapons.STARTING_WEAPON)
        self.texts.add(Pickups.FloatingText(
            "The Shard of Nihility shatters", (player.pos.x, player.rect.top - 10),
            (170, 80, 255), lifetime=1.6))
        print("The Shard of Nihility shatters.")

    def ridico_side(self):
        """1 if Ridico's room's door is on its west side (he's east of the
        player), else -1."""
        return 1 if "west" in self.room.doors else -1

    def ridico_watch_point(self):
        """Where the intro's camera stops: RIDICO_WATCH_TILES short of him."""
        ridico = self.ridico_boss()
        return (ridico.hitbox.centerx - self.ridico_side() * RIDICO_WATCH_TILES * Room.TILE_SIZE,
                ridico.hitbox.centery)

    def start_ridico_approach(self):
        """The camera's stopped short of him: the player walks to the same
        distance on the other side of it (update_ridico_approach), lined up
        with him."""
        self.boss_room_phase = "approach"
        self.ridico_spot = self.ridico_player_spot()

    def ridico_player_spot(self):
        """Where the player stands for his speeches (their middle): as far
        on the other side of the watch point as he is, their feet level with
        his."""
        ridico = self.ridico_boss()
        watch = self.ridico_watch_point()
        return pygame.math.Vector2(
            watch[0] - self.ridico_side() * RIDICO_WATCH_TILES * Room.TILE_SIZE,
            ridico.hitbox.bottom - self.player.hitbox.height / 2)

    def reset_ridico_scene(self):
        """Behind the white-out: Ridico (calm again) back on his spot and the
        player back where they stood for his first speech, facing him, the
        camera between them."""
        ridico, player = self.ridico_boss(), self.player
        ridico.hitbox.center = self.room.boss_spot
        ridico.pos.update(ridico.hitbox.center)
        ridico.path = []
        spot = self.ridico_player_spot()
        player.pos.update(spot)
        player.hitbox.center = (round(spot.x), round(spot.y))
        player.knockback.update(0, 0)
        player.moving = False
        player.facing = "right" if self.ridico_side() > 0 else "left"
        player.animate(0)
        player.sync_sprite_to_hitbox()
        ridico.face_player()
        ridico.animate(0)
        self.camera_hold = self.ridico_watch_point()
        self.camera_gliding = False
        self.update_camera()

    def update_ridico_approach(self, dt):
        """The player walks to their spot: across to his row, then along it.
        There, they face him and he speaks."""
        player = self.player
        target = self.ridico_spot
        step = player.speed * RIDICO_APPROACH_SPEED * dt
        if abs(player.pos.y - target.y) > 0.5:
            move = max(-step, min(step, target.y - player.pos.y))
            player.pos.y += move
            player.facing = "down" if move > 0 else "up"
        elif abs(player.pos.x - target.x) > 0.5:
            move = max(-step, min(step, target.x - player.pos.x))
            player.pos.x += move
            player.facing = "right" if move > 0 else "left"
        else:
            player.pos.update(target)
            player.hitbox.center = (round(player.pos.x), round(player.pos.y))
            player.moving = False
            player.facing = "right" if self.ridico_side() > 0 else "left"
            player.animate(0)
            player.sync_sprite_to_hitbox()
            self.start_ridico_talk()
            return
        player.hitbox.center = (round(player.pos.x), round(player.pos.y))
        player.moving = True
        player.animate(dt)
        player.sync_sprite_to_hitbox()
        self.update_camera(dt)

    def conversation(self, lines, then):
        """A conversation between Ridico and the Merchant: `lines` is
        [(speaker, pages)], speaker "ridico" or "merchant", one Dialogue after
        another; `then()` is called once the last closes."""
        speakers = {"ridico": (Enemy.RidicoBoss.SPEAKER, Enemy.RidicoBoss.portrait()),
                    "merchant": (Shop.CutsceneMerchant.NAME, Shop.CutsceneMerchant.portrait())}

        def part(i):
            who, pages = lines[i]
            name, face = speakers[who]
            nxt = (lambda _: part(i + 1)) if i + 1 < len(lines) else (lambda _: then())
            return Dialogue.Dialogue(name, pages, on_close=nxt, portrait=face)

        self.open_dialogue(part(0))

    def start_ridico_talk(self):
        """The camera's on him: he speaks (in silence, the music faded)."""
        self.boss_room_phase = "talk"
        self.open_dialogue(Dialogue.Dialogue(
            Enemy.RidicoBoss.SPEAKER, RIDICO_PAGES, on_close=lambda _: self.begin_ridico_swipe(),
            portrait=Enemy.RidicoBoss.portrait()))

    def begin_ridico_swipe(self):
        """He's done talking: his theme begins (its intro, then its loop) and
        the black swipe crosses the screen (update_lucian_swipe); at its
        middle he becomes the Unchosen."""
        intro, loop = BOSS_TRACKS["ridico"]
        self.play_music(intro, then=loop)
        Sound.play("encounter")
        self.boss_room_phase = "swipe"
        self.lucian_swipe = 0.0
        return None

    def check_ridico_defeat(self):
        """Ridico's felled as the Unchosen: his change begins."""
        boss = self.boss
        if (isinstance(boss, Enemy.RidicoBoss) and boss.state == "felled"
                and self.ridico_end is None):
            self.start_ridico_change()

    def start_ridico_change(self):
        """Everything freezes, the music fades and the screen starts going
        white as the camera glides to him (see update_ridico_change)."""
        player = self.player
        self.ridico_end = {"phase": "white", "t": 0.0, "white": 0.0}
        player.channel = None
        player.dashing = False
        player.moving = False
        player.throw_left = 0.0
        player.knockback.update(0, 0)
        self.projectiles.empty()
        self.player_shots.empty()
        self.pulses.clear()
        self.fireballs.clear()
        self.bombs.clear()
        self.bomb_bursts.clear()
        self.bomb_clouds.clear()
        self.dark_night_flashes.clear()
        self.damage_numbers.clear()
        self.lightning_flashes.clear()
        self.frost_waves.clear()
        self.propel_waves.clear()
        self.warp_flashes.clear()
        self.blasts.clear()
        Sound.clear_follow_up()
        Sound.fade_out_music(round(RIDICO_END_MUSIC_FADE * 1000))
        self.show_track(None)
        self.camera_hold = self.boss.hitbox.center
        self.camera_gliding = True
        print(f"{self.boss.BOSS_NAME} falls... but laughs.")

    def update_ridico_change(self, dt):
        """His change, one phase at a time: "white" (the screen going white;
        at its whitest he's back in his calm form, the camera on him);
        "hold"; "fade" back in; "pause", then he speaks (ridico_second_words);
        after that "aura" (the power gathering) and "swipe" (at its middle,
        the Trader; once it's cleared, his second phase begins)."""
        scene = self.ridico_end
        ridico = self.boss
        scene["t"] += dt
        if ridico is not None:
            ridico.update(dt)
        self.texts.update(dt)
        phase = scene["phase"]
        if phase == "white":
            self.update_camera(dt)
            scene["white"] = min(1.0, scene["t"] / RIDICO_WHITE_OUT)
            if scene["white"] >= 1.0:
                ridico.revert()                     # (Behind the white)
                self.reset_ridico_scene()
                scene["phase"], scene["t"] = "hold", 0.0
        elif phase == "hold":
            if scene["t"] >= RIDICO_WHITE_HOLD:
                scene["phase"], scene["t"] = "fade", 0.0
        elif phase == "fade":
            scene["white"] = max(0.0, 1 - scene["t"] / RIDICO_FADE_IN)
            if scene["white"] <= 0:
                scene["phase"], scene["t"] = "pause", 0.0
        elif phase == "pause":
            if scene["t"] >= RIDICO_TALK_DELAY:
                self.ridico_second_words()
        elif phase == "merchant":
            merchant = self.ridico_merchant
            merchant.update(dt)
            if merchant.arrived:
                self.ridico_end = None
                self.conversation(RIDICO_MERCHANT_TALK, self.begin_ridico_aura)
        elif phase == "aura":
            ridico.aura = min(1.0, scene["t"] / RIDICO_AURA_TIME)
            if scene["t"] >= RIDICO_AURA_TIME:
                Sound.play("encounter")
                self.lucian_swipe = 0.0
                scene["phase"], scene["t"] = "swipe", 0.0
        elif phase == "swipe":
            self.lucian_swipe = min(1.0, self.lucian_swipe + dt / LUCIAN_SWIPE_TIME)
            if ridico.state == "calm" and self.lucian_swipe >= 0.5:
                ridico.become_trader()              # (Behind the swipe)
                merchant = self.ridico_merchant
                if merchant is not None:
                    merchant.kneel()                # Struck down by it
                # (The camera stays between them until the warning)
                self.enrage_boss = None             # (His bar starts over: watched afresh)
                if self.rain is not None:
                    self.rain.set_heavy()           # The rain turns to a downpour
            self.update_camera(dt)
            if self.ridico_merchant is not None:
                self.ridico_merchant.update(dt)
            if self.lucian_swipe >= 1.0:
                # Cleared: the Merchant, kneeling, says a little more; then
                # he collapses, the warning plays (his bar filling, the music
                # carrying on) and the second phase begins
                self.lucian_swipe = None
                self.ridico_end = None
                if self.ridico_merchant is not None:
                    self.conversation(RIDICO_MERCHANT_KNEEL_TALK, self.ridico_phase2_begins)
                else:
                    self.ridico_phase2_begins()
        self.player.animate(0)
        self.player.sync_sprite_to_hitbox()

    # --- Ridico's defeat ------------------------------------------------------------ #
    def check_ridico_finale(self):
        """Ridico's beaten as the Trader (stopped, "defeat"): his defeat begins."""
        boss = self.boss
        if (isinstance(boss, Enemy.RidicoBoss) and boss.state == "defeat"
                and not boss.exploding and self.ridico_finale is None):
            self.start_ridico_finale()

    def start_ridico_finale(self):
        """Everything freezes, the music fades, and the camera glides to him."""
        player = self.player
        self.ridico_finale = {"phase": "pan", "t": 0.0, "white": 0.0}
        player.channel = None
        player.dashing = False
        player.moving = False
        player.throw_left = 0.0
        player.knockback.update(0, 0)
        self.projectiles.empty()
        self.player_shots.empty()
        self.pulses.clear()
        self.fireballs.clear()
        self.bombs.clear()
        self.bomb_bursts.clear()
        self.bomb_clouds.clear()
        self.dark_night_flashes.clear()
        self.damage_numbers.clear()
        self.lightning_flashes.clear()
        self.frost_waves.clear()
        self.propel_waves.clear()
        self.warp_flashes.clear()
        self.blasts.clear()
        Sound.clear_follow_up()
        Sound.fade_out_music(round(LUCIAN_END_MUSIC_FADE * 1000))
        self.show_track(None)
        self.camera_hold = self.boss.hitbox.center
        self.camera_gliding = True
        print(f"{self.boss.BOSS_NAME} is coming apart...")

    def ridico_finale_spots(self):
        """Where the camera and the player go after the white-out, worked out
        from where Ridico waited (he's gone by then): as for his speeches."""
        spot = pygame.math.Vector2(self.room.boss_spot)
        side = self.ridico_side()
        watch = (spot.x - side * RIDICO_WATCH_TILES * Room.TILE_SIZE, spot.y)
        feet = spot.y + Enemy.RidicoBoss.HITBOX_SIZE[1] / 2
        player = pygame.math.Vector2(watch[0] - side * RIDICO_WATCH_TILES * Room.TILE_SIZE,
                                     feet - self.player.hitbox.height / 2)
        return watch, player

    def update_ridico_finale(self, dt):
        """His defeat, one phase at a time: "pan" to him; "explode"; "white"
        (at its whitest he's gone, the player's back in their spot and the
        Merchant kneeling just ahead of them); "hold"; "fade" back in;
        "pause", then the Merchant speaks (ridico_merchant_rises); "walk" (he
        steps on a little), "turn" (he turns back to the player), then he
        thanks them (ridico_merchant_thanks), and the portal opens."""
        scene = self.ridico_finale
        ridico = self.boss
        scene["t"] += dt
        if ridico is not None and ridico.alive():
            ridico.update(dt)
        merchant = self.ridico_merchant
        if merchant is not None:
            merchant.update(dt)
        self.texts.update(dt)
        phase = scene["phase"]
        if phase == "pan":
            if self.update_camera(dt):
                ridico.begin_explosions()
                scene["phase"], scene["t"] = "explode", 0.0
        elif phase == "explode":
            self.update_camera(dt)
            if ridico.defeat_time >= ridico.DEFEAT_TIME:
                scene["phase"], scene["t"] = "white", 0.0
        elif phase == "white":
            scene["white"] = min(1.0, scene["t"] / RIDICO_FINALE_WHITE)
            if scene["white"] >= 1.0:
                self.reset_ridico_finale()
                scene["phase"], scene["t"] = "hold", 0.0
        elif phase == "hold":
            if scene["t"] >= RIDICO_FINALE_HOLD:
                scene["phase"], scene["t"] = "fade", 0.0
        elif phase == "fade":
            scene["white"] = max(0.0, 1 - scene["t"] / RIDICO_FINALE_FADE)
            if scene["white"] <= 0:
                scene["phase"], scene["t"] = "pause", 0.0
        elif phase == "pause":
            if scene["t"] >= RIDICO_FINALE_PAUSE:
                self.ridico_finale = None
                self.conversation([("merchant", RIDICO_MERCHANT_AFTER)], self.ridico_merchant_rises)
        elif phase == "walk":
            if merchant is None or merchant.arrived:
                scene["phase"], scene["t"] = "turn", 0.0
        elif phase == "turn":
            if scene["t"] >= RIDICO_MERCHANT_TURN and not scene.get("turned"):
                scene["turned"] = True
                if merchant is not None:
                    merchant.face(self.player.hitbox.centerx)   # Back round to the player
            if scene["t"] >= 2 * RIDICO_MERCHANT_TURN:
                self.ridico_finale = None
                self.conversation([("merchant", RIDICO_MERCHANT_THANKS)], self.ridico_merchant_thanks)
        elif phase == "portal":
            if self.exit is not None:
                self.update_exit(dt)            # (It opening)
            if (scene["t"] >= RIDICO_MERCHANT_PORTAL_DELAY and not scene.get("off")
                    and merchant is not None and merchant.alive() and self.exit is not None):
                # Off he goes, into the portal
                scene["off"] = True
                merchant.stand_up()
                merchant.walk_to(self.exit["portal"].x)
            if scene.get("off") and merchant is not None and merchant.alive():
                if merchant.state == "stand":       # (Reached it)
                    merchant.enter_portal()
                    Sound.play("teleport")
            gone = merchant is None or not merchant.alive()
            if scene["t"] >= RIDICO_PORTAL_LINGER and gone:
                self.ridico_finale = None
                self.camera_hold = None
                self.camera_gliding = True
        self.player.animate(0)
        self.player.sync_sprite_to_hitbox()

    def reset_ridico_finale(self):
        """Behind the white-out: Ridico's gone; the player's back where they
        stood for his speeches, facing where he stood; the Merchant kneels just
        ahead of them; the camera's between them and where Ridico stood."""
        ridico, player = self.boss, self.player
        watch, spot = self.ridico_finale_spots()
        # The Contract's deal is concluded
        player.ridico_beaten = True
        player.quest_items.discard(QuestItems.CONTRACT)
        player.quest_items.add(QuestItems.FINISHED)
        if ridico is not None:
            ridico.explosions = []
            ridico.kill()
        self.projectiles.empty()
        player.pos.update(spot)
        player.hitbox.center = (round(spot.x), round(spot.y))
        player.moving = False
        player.facing = "right" if self.ridico_side() > 0 else "left"
        player.animate(0)
        player.sync_sprite_to_hitbox()
        side = self.ridico_side()
        feet = (player.hitbox.centerx + side * RIDICO_MERCHANT_AHEAD * Room.TILE_SIZE,
                player.hitbox.bottom + RIDICO_MERCHANT_DROP)
        merchant = self.ridico_merchant
        if merchant is None or not merchant.alive():
            merchant = self.ridico_merchant = Shop.CutsceneMerchant(feet, self.npcs, face_right=side > 0)
        merchant.hitbox.midbottom = (round(feet[0]), round(feet[1]))
        merchant.x = float(merchant.hitbox.centerx)
        merchant.face_right = side > 0
        merchant.kneel()
        self.camera_hold = watch
        self.camera_gliding = False
        self.update_camera()

    def ridico_merchant_rises(self):
        """He's said his piece: he gets up and walks on a little toward
        where Ridico stood."""
        merchant = self.ridico_merchant
        if merchant is not None:
            merchant.stand_up()
            merchant.walk_to(merchant.x + self.ridico_side() * RIDICO_MERCHANT_STEP * Room.TILE_SIZE)
        self.ridico_finale = {"phase": "walk", "t": 0.0, "white": 0.0}
        return None

    def ridico_merchant_thanks(self):
        """He's thanked them: the portal opens where Ridico stood, the doors
        unlock, the music comes back (end_boss_fight); the camera stays a
        moment to watch it open ("portal"), then glides back to the player."""
        if self.boss is not None:
            self.end_boss_fight()               # (The portal opens at after_portal_spot)
        self.ridico_finale = {"phase": "portal", "t": 0.0, "white": 0.0}
        return None

    def ridico_second_words(self):
        """He speaks again, The Dreadwrought One -Salvation-'s prelude under
        it (its opening, then its loop for as long as he talks)."""
        self.ridico_end = None
        if os.path.exists(CERAPHINA_PRELUDE):
            intro = CERAPHINA_PRELUDE_INTRO if os.path.exists(CERAPHINA_PRELUDE_INTRO) else None
            self.play_music(intro or CERAPHINA_PRELUDE, then=CERAPHINA_PRELUDE if intro else None)
        self.open_dialogue(Dialogue.Dialogue(
            Enemy.RidicoBoss.SPEAKER, RIDICO_PHASE2_PAGES,
            on_close=lambda _: self.begin_merchant_entrance(),
            portrait=Enemy.RidicoBoss.portrait()))

    def begin_merchant_entrance(self):
        """Ridico's said his piece: the Merchant walks on from just off the
        view on the door's side, toward him (update_ridico_change)."""
        side = self.ridico_side()
        watch = self.ridico_watch_point()
        player = self.player
        feet = player.hitbox.bottom + RIDICO_MERCHANT_DROP
        start = (watch[0] - side * (self.camera.width // 2 + Room.TILE_SIZE), feet)
        self.ridico_merchant = Shop.CutsceneMerchant(start, self.npcs, face_right=side > 0)
        self.ridico_merchant.walk_to(player.hitbox.centerx
                                     + side * RIDICO_MERCHANT_AHEAD * Room.TILE_SIZE)
        self.ridico_end = {"phase": "merchant", "t": 0.0, "white": 0.0}
        return None

    def ridico_phase2_begins(self):
        """The Merchant's said his last: he collapses as the warning plays,
        and the Trader's fight begins (the camera gliding back to the player
        after it)."""
        merchant = self.ridico_merchant
        if merchant is not None:
            merchant.collapse()
            Sound.play("brute_slam")
        if self.boss is not None and self.boss.alive():
            # The camera goes to the Trader for the warning (and back to the
            # player as the fight begins; see update_boss_intro)
            self.camera_hold = self.boss.hitbox.center
            self.camera_gliding = True
            self.start_miniboss(opponent=self.boss, kind="ridico_trader", keep_music=True)
        return None

    def begin_ridico_aura(self):
        """He's done: the prelude fades quickly into the song's transition
        and on into its intro and loop (update_ceraphina_music), and the aura
        of power gathers around him."""
        if os.path.exists(CERAPHINA_PRELUDE) and os.path.exists(CERAPHINA_TRANSITION):
            Sound.clear_follow_up()
            Sound.fade_out_music(round(CERAPHINA_FADE * 1000))
            self.ceraphina_music = CERAPHINA_FADE
        else:
            intro, loop = BOSS_TRACKS["ridico_trader"]
            self.play_music(intro, then=loop)
        Sound.play("beam_charge")
        self.ridico_end = {"phase": "aura", "t": 0.0, "white": 0.0}
        return None

    # --- Lucian's defeat -------------------------------------------------------- #
    def check_lucian_defeat(self):
        """Lucian's beaten (he's stopped, "defeat"): his defeat begins. (The
        Plague Doctor's plays out the same way: Enemy.PlagueDoctorBoss.)"""
        boss = self.boss
        if (isinstance(boss, (Enemy.LucianBoss, Enemy.PlagueDoctorBoss)) and boss.state == "defeat"
                and not boss.exploding and self.lucian_end is None):
            self.start_lucian_defeat()

    def start_lucian_defeat(self):
        """Everything freezes, the music fades, and the camera glides to him."""
        player = self.player
        self.lucian_end = {"phase": "pan", "t": 0.0, "white": 0.0}
        self.devourer_taunt = None          # (No line of his left hanging over it)
        player.channel = None
        player.dashing = False
        player.moving = False
        player.throw_left = 0.0
        player.knockback.update(0, 0)
        self.projectiles.empty()
        self.player_shots.empty()
        self.pulses.clear()
        self.fireballs.clear()
        self.bombs.clear()
        self.bomb_bursts.clear()
        self.bomb_clouds.clear()
        self.dark_night_flashes.clear()
        self.damage_numbers.clear()
        self.lightning_flashes.clear()
        self.frost_waves.clear()
        self.propel_waves.clear()
        self.warp_flashes.clear()
        self.blasts.clear()
        Sound.clear_follow_up()
        Sound.fade_out_music(round(LUCIAN_END_MUSIC_FADE * 1000))
        self.camera_hold = self.boss.hitbox.center
        self.camera_gliding = True
        print(f"{self.boss.BOSS_NAME} is falling apart...")

    def lucian_kneel_spot(self):
        """Where he kneels (his feet), and whether he faces left: LUCIAN_END_OFFSET
        tiles to one side of where the portal opens - away from the door the
        player came in by if that was the west or east one, else either -
        facing it."""
        middle = pygame.math.Vector2(self.room.after_portal_spot or self.room.rect.center)
        if self.entry_side == "west":
            side = 1
        elif self.entry_side == "east":
            side = -1
        else:
            side = random.choice((1, -1))
        feet = middle + pygame.math.Vector2(side * LUCIAN_END_OFFSET * Room.TILE_SIZE,
                                            Room.TILE_SIZE // 2)
        return feet, side > 0               # (On the right, he faces left: toward it)

    def update_lucian_end(self, dt):
        """His defeat, one phase at a time: "pan" to him; "explode"; "white"
        (at its whitest he's put kneeling beside the middle, and the camera's
        back on the player); "hold"; "fade" back in; "pause"; "glide" to him;
        then he speaks (lucian_last_words), and the rest follows when he's
        done (lucian_collapse)."""
        scene = self.lucian_end
        lucian = self.boss
        scene["t"] += dt
        if lucian is not None:
            lucian.update(dt)
        self.texts.update(dt)
        phase = scene["phase"]
        if phase == "pan":
            if self.update_camera(dt):
                lucian.begin_explosions()
                scene["phase"], scene["t"] = "explode", 0.0
        elif phase == "explode":
            self.update_camera(dt)
            if lucian.defeat_time >= lucian.DEFEAT_TIME:
                scene["phase"], scene["t"] = "white", 0.0
        elif phase == "white":
            scene["white"] = min(1.0, scene["t"] / LUCIAN_END_WHITE_OUT)
            if scene["white"] >= 1.0:
                feet, face_left = self.lucian_kneel_spot()
                lucian.kneel_at(feet, face_left)
                self.camera_hold = None         # (Back on the player as it fades in)
                self.camera_gliding = False
                self.update_camera()
                scene["phase"], scene["t"] = "hold", 0.0
        elif phase == "hold":
            if scene["t"] >= LUCIAN_END_WHITE_HOLD:
                scene["phase"], scene["t"] = "fade", 0.0
        elif phase == "fade":
            scene["white"] = max(0.0, 1 - scene["t"] / LUCIAN_END_FADE_IN)
            if scene["white"] <= 0:
                scene["phase"], scene["t"] = "pause", 0.0
        elif phase == "pause":
            if scene["t"] >= LUCIAN_END_PAUSE:
                self.camera_hold = lucian.hitbox.center
                self.camera_gliding = True
                scene["phase"], scene["t"] = "glide", 0.0
        elif phase == "glide":
            if self.update_camera(dt):
                self.lucian_last_words()
        self.player.animate(0)
        self.player.sync_sprite_to_hitbox()

    def lucian_last_words(self):
        """The camera's on him: he says his last (the camera staying on him)."""
        self.lucian_end = None
        boss = self.boss
        pages = getattr(boss, "PARTING_PAGES", None) or LUCIAN_PARTING_PAGES   # (His, or the Plague Doctor's)
        self.open_dialogue(Dialogue.Dialogue(
            type(boss).SPEAKER, pages,
            on_close=lambda _: self.lucian_collapse(),
            portrait=type(boss).portrait()))

    def lucian_collapse(self):
        """He's done: he collapses forward, the portal opens in the middle of
        the room with his gold beside it, the doors open and the music comes
        back (end_boss_fight), and the camera glides back to the player."""
        lucian = self.boss
        if lucian is not None:
            lucian.collapse()
            Sound.play("brute_slam")
            spot = pygame.math.Vector2(self.room.after_portal_spot or self.room.rect.center)
            gold = Progression.gold(lucian.reward_gold)
            if gold:
                toward = 1 if lucian.hitbox.centerx > spot.x else -1    # (On his side of it)
                coin = (spot.x + toward * 2 * Room.TILE_SIZE, spot.y + Room.TILE_SIZE)
                self.coins.add(Pickups.Coin(coin, gold, self.room.walls))
            self.end_boss_fight()               # (The portal opens at after_portal_spot)
        self.camera_hold = None
        self.camera_gliding = True
        return None

    # --- The Guardian's defeat, and Ceraphina ----------------------------------- #
    def draw_wreathed_glow(self, world):
        """A soft, gently pulsing light around a wreathed player."""
        pulse = 0.5 + 0.5 * math.sin(pygame.time.get_ticks() / 260)
        radius = round(46 + 6 * pulse)
        glow = pygame.Surface((radius * 2, radius * 2))     # Added on, like light
        for r, strength in ((radius, 0.10), (round(radius * 0.7), 0.17), (round(radius * 0.4), 0.26)):
            color = tuple(round(c * strength * (0.85 + 0.3 * pulse)) for c in WREATHED_GLOW_COLOR)
            pygame.draw.circle(glow, color, (radius, radius), r)
        world.blit(glow, glow.get_rect(center=self.player.hitbox.center),
                   special_flags=pygame.BLEND_RGB_ADD)

    def start_guardian_end(self):
        """The Guardian is down: everything stops, the music fades and the
        camera glides to it (see update_guardian_end)."""
        player = self.player
        self.guardian_end = {"phase": "pan", "t": 0.0, "white": 0.0}
        self.projectiles.empty()
        self.player_shots.empty()
        player.channel = None
        player.dashing = False
        player.moving = False
        player.knockback.update(0, 0)
        Sound.fade_out_music(round(GUARDIAN_FADE_MUSIC * 1000))
        self.show_track(None)
        self.camera_hold = self.boss.hitbox.center
        self.camera_gliding = True
        print("The Guardian falters...")

    def update_guardian_end(self, dt):
        """The Guardian's defeat, one phase at a time (see GUARDIAN_*)."""
        scene = self.guardian_end
        scene["t"] += dt
        self.enemies.update(dt)
        self.player.animate(0)
        guardian = self.boss
        if scene["phase"] == "pan":
            if self.update_camera(dt):
                scene["phase"], scene["t"] = "light", 0.0
                Sound.play("beam_charge")
        elif scene["phase"] == "light":
            self.update_camera(dt)
            guardian.light = min(1.0, scene["t"] / GUARDIAN_LIGHT_TIME)
            if scene["t"] >= GUARDIAN_LIGHT_TIME:
                scene["phase"], scene["t"] = "white", 0.0
                guardian.explode()
        elif scene["phase"] == "white":
            scene["white"] = min(1.0, scene["t"] / GUARDIAN_WHITE_IN)
            if scene["white"] >= 1.0:
                # At its whitest: the Guardian is gone, and she's there
                spot = guardian.hitbox.center
                guardian.kill()
                self.boss = Enemy.CeraphinaBoss(spot, self.room, self.player,
                                                self.projectiles, self.enemies)
                self.camera_hold = self.boss.hitbox.center
                if self.rain is not None:
                    self.rain.set_heavy()   # The weather thickens for her...
                    if isinstance(self.rain, Weather.Mist):
                        self.rain.set_tint(Weather.MIST_CERAPHINA)   # ...the mist turning blue
                scene["phase"], scene["t"] = "hold", 0.0
        elif scene["phase"] == "hold":
            if scene["t"] >= GUARDIAN_WHITE_HOLD:
                scene["phase"], scene["t"] = "fade", 0.0
        elif scene["phase"] == "fade":
            scene["white"] = max(0.0, 1 - scene["t"] / GUARDIAN_WHITE_OUT)
            if scene["white"] <= 0:
                scene["phase"], scene["t"] = "pause", 0.0
        elif scene["phase"] == "pause":
            self.update_camera(dt)
            if scene["t"] >= GUARDIAN_TALK_DELAY:
                self.guardian_end = None
                ceraphina = self.boss
                if os.path.exists(CERAPHINA_PRELUDE):
                    # Her song's opening under the dialogue, looping until it's over
                    self.play_music(CERAPHINA_PRELUDE_INTRO, then=CERAPHINA_PRELUDE)
                self.open_dialogue(Dialogue.Dialogue(
                    ceraphina.BOSS_NAME, CERAPHINA_PAGES,
                    on_close=lambda _: self.begin_ceraphina(),
                    portrait=Enemy.CeraphinaBoss.portrait()))

    def begin_ceraphina(self):
        """She's spoken: her fight begins (the warning, then her theme)."""
        if self.boss is not None and self.boss.alive():
            self.boss.appear = 1.0
            keep = os.path.exists(CERAPHINA_PRELUDE) and os.path.exists(CERAPHINA_TRANSITION)
            if keep:
                # The prelude fades quickly into the transition (see
                # update_ceraphina_music), which leads into her theme
                Sound.clear_follow_up()
                Sound.fade_out_music(round(CERAPHINA_FADE * 1000))
                self.ceraphina_music = CERAPHINA_FADE
            self.start_miniboss(opponent=self.boss, kind="ceraphina", keep_music=keep)
        return None

    def update_ceraphina_music(self, dt):
        """Once the prelude has faded out: the transition, then her theme's
        intro and loop."""
        if self.ceraphina_music is None:
            return
        self.ceraphina_music -= dt
        if self.ceraphina_music <= 0:
            self.ceraphina_music = None
            Sound.play_music(CERAPHINA_TRANSITION, then=list(BOSS_TRACKS["ceraphina"]),
                             fade_ms=round(CERAPHINA_FADE_IN * 1000))
            self.show_track(CERAPHINA_TRANSITION)

    # --- Sail's true form -------------------------------------------------- #
    def start_abyss_fall(self):
        """The player leaps out over Sail's chasm (from where they stand on
        its edge) and drops in after him. The music fades away."""
        room, player = self.room, self.player
        edge = AbyssEdge(room, player).edge_x(player.hitbox.centery)
        if edge is None:
            return
        out = 1 if room.chasm_side == "east" else -1
        start = pygame.math.Vector2(player.hitbox.center)
        self.fall_scene = {"phase": "jump", "timer": 0.0, "black": 0.0, "from": start,
                           "to": pygame.math.Vector2(edge + out * ABYSS_JUMP_OUT, start.y)}
        room.true_form_open = False
        player.channel = None
        player.dashing = False
        player.moving = False
        player.knockback.update(0, 0)
        player.facing = "right" if out > 0 else "left"
        self.player_shots.empty()
        self.projectiles.empty()
        self.exit = None                        # (The portal stays in his room)
        for coin in list(self.coins):           # Gold he dropped isn't left behind
            player.add_gold(coin.amount)
            coin.kill()
        Sound.fade_out_music(round((ABYSS_JUMP_TIME + ABYSS_DROP_TIME) * 1000))
        self.show_track(None)
        self.camera_hold = None
        print("Into the abyss...")

    def update_abyss_fall(self, dt):
        """The leap and the fall, one phase at a time (see AbyssEdge)."""
        scene = self.fall_scene
        player = self.player
        scene["timer"] += dt
        t = scene["timer"]
        phase = scene["phase"]
        if phase == "jump":
            share = min(1.0, t / ABYSS_JUMP_TIME)
            spot = scene["from"].lerp(scene["to"], share)
            player.hitbox.center = (round(spot.x), round(spot.y))
            player.pos.update(player.hitbox.center)
            player.lift = ABYSS_JUMP_HEIGHT * math.sin(math.pi * share)
            if share >= 1.0:
                scene["phase"], scene["timer"] = "drop", 0.0
        elif phase == "drop":
            share = min(1.0, t / ABYSS_DROP_TIME)
            player.lift = -ABYSS_DROP_DEPTH * share * share
            scene["black"] = share
            if share >= 1.0:
                scene["phase"], scene["timer"] = "black", 0.0
        elif phase == "black":
            if t >= ABYSS_BLACK_HOLD:
                self.enter_fall_arena()
                scene["phase"], scene["timer"] = "land", 0.0
        elif phase == "land":
            share = min(1.0, t / ABYSS_LAND_TIME)
            player.lift = ABYSS_LAND_HEIGHT * (1 - share) ** 2
            scene["black"] = 1 - share
            self.enemies.update(dt)
            if share >= 1.0:
                player.lift = 0.0
                scene["black"] = 0.0
                scene["phase"], scene["timer"] = "settle", 0.0
        elif phase == "settle":
            self.enemies.update(dt)
            if t >= SAIL_TRUE_PAN_DELAY:
                scene["phase"], scene["timer"] = "pan", 0.0
                self.camera_hold = scene["boss"].hitbox.center
                self.camera_gliding = True
        elif phase == "pan":
            self.enemies.update(dt)
            if self.update_camera(dt):
                scene["boss"].roar()
                scene["phase"], scene["timer"] = "roar", 0.0
        elif phase == "roar":
            self.enemies.update(dt)
            self.update_camera(dt)
            if t >= SAIL_TRUE_ROAR_TIME:
                boss = scene["boss"]
                self.fall_scene = None
                self.start_miniboss(opponent=boss)     # The warning, then the fight
        if self.fall_scene is not None and phase in ("jump", "drop"):
            self.update_camera(dt)
        player.animate(0)
        player.sync_sprite_to_hitbox()

    def enter_fall_arena(self):
        """Swap Sail's room for the fall arena (same place in the dungeon):
        the player high above the middle of the platform, his true form
        waiting in the left half."""
        # The arena faces the same way as his room: he's on his chasm's side
        arena = Room.generate_fall_arena(self.biome.palette,
                                         sail_side=self.room.chasm_side or "west")
        arena.miniboss, arena.miniboss_triggered = "sail_true", True
        coord = self.dungeon.current_coord
        self.dungeon.rooms[coord] = arena
        self.room_coins[coord] = pygame.sprite.Group()
        self.fit_surfaces(arena.size)
        self.player.enter_room(arena.walls, arena.spawn_point, arena)
        self.player.lift = ABYSS_LAND_HEIGHT
        self.player.facing = "left" if arena.sail_side == "west" else "right"  # Toward him
        boss = Enemy.SailTrueBoss(arena, self.player, self.projectiles, self.enemies)
        self.fall_scene["boss"] = boss
        self.camera_hold = None
        self.camera_gliding = False
        self.update_camera()
        print(f"...into the {arena.name}, where {boss.BOSS_NAME} waits.")

    def check_true_defeat(self):
        """Sail's true form: once he's beaten, start his defeat."""
        boss = self.boss
        if (isinstance(boss, Enemy.SailTrueBoss) and boss.state == "defeat"
                and self.true_defeat is None):
            self.start_true_defeat()

    def start_true_defeat(self):
        """He's beaten: everything freezes and the camera glides to him."""
        boss = self.boss
        player = self.player
        self.true_defeat = {"phase": "pan", "t": 0.0, "white": 0.0}
        player.channel = None
        player.dashing = False
        player.moving = False
        player.throw_left = 0.0
        player.knockback.update(0, 0)
        self.projectiles.empty()
        self.player_shots.empty()
        self.pulses.clear()
        self.fireballs.clear()
        self.bombs.clear()
        self.bomb_bursts.clear()
        self.bomb_clouds.clear()
        self.dark_night_flashes.clear()
        self.damage_numbers.clear()
        self.lightning_flashes.clear()
        self.frost_waves.clear()
        self.propel_waves.clear()
        self.warp_flashes.clear()
        self.blasts.clear()
        self.camera_hold = boss.hitbox.center
        self.camera_gliding = True
        print(f"{boss.BOSS_NAME} is falling apart...")

    def update_true_defeat(self, dt):
        """The defeat, one phase at a time: "pan" to him; "explode"; "white"
        (the screen fades to white; at its whitest the way on is made);
        "hold"; "fade_in", and play goes on."""
        scene = self.true_defeat
        boss = self.boss
        scene["t"] += dt
        if boss is not None:
            boss.update(dt)
        self.texts.update(dt)
        phase = scene["phase"]
        if phase == "pan":
            if self.update_camera(dt):
                boss.begin_explosions()
                scene["phase"], scene["t"] = "explode", 0.0
        elif phase == "explode":
            self.update_camera(dt)
            if boss.defeat_time >= boss.DEFEAT_TIME:
                scene["phase"], scene["t"] = "white", 0.0
        elif phase == "white":
            scene["white"] = min(1.0, scene["t"] / SAIL_DEFEAT_WHITE_OUT)
            if scene["white"] >= 1.0:
                self.make_true_defeat_reward()
                scene["phase"], scene["t"] = "hold", 0.0
        elif phase == "hold":
            if scene["t"] >= SAIL_DEFEAT_WHITE_HOLD:
                scene["phase"], scene["t"] = "fade_in", 0.0
        elif phase == "fade_in":
            scene["white"] = max(0.0, 1 - scene["t"] / SAIL_DEFEAT_FADE_IN)
            if scene["white"] <= 0:
                self.true_defeat = None
        self.player.animate(0)
        self.player.sync_sprite_to_hitbox()

    def check_scourge_defeat(self):
        """The Aquatic Scourge is beaten (it's stopped, "defeat"): its
        defeat begins."""
        boss = self.boss
        if (isinstance(boss, Enemy.AquaticScourge) and boss.state == "defeat"
                and not boss.exploding and self.scourge_end is None):
            self.start_scourge_end()

    def start_scourge_end(self):
        """Everything freezes, the music fades, and the camera glides to its head."""
        player = self.player
        self.scourge_end = {"phase": "pan", "t": 0.0, "white": 0.0}
        player.channel = None
        player.dashing = False
        player.moving = False
        player.throw_left = 0.0
        player.knockback.update(0, 0)
        self.projectiles.empty()
        self.player_shots.empty()
        self.pulses.clear()
        self.fireballs.clear()
        self.bombs.clear()
        self.bomb_bursts.clear()
        self.bomb_clouds.clear()
        self.dark_night_flashes.clear()
        self.damage_numbers.clear()
        self.lightning_flashes.clear()
        self.frost_waves.clear()
        self.propel_waves.clear()
        self.warp_flashes.clear()
        self.blasts.clear()
        Sound.clear_follow_up()
        if isinstance(self.boss, Enemy.DevourerBoss):
            # The Devourer: his eulogy at once, and he starts coming apart straight
            # away (still moving: the camera follows him; see update_scourge_end)
            self.play_music(DEVOURER_EULOGY)
            self.boss.begin_explosions()
            self.scourge_end["phase"] = "explode"
        else:
            Sound.fade_out_music(round(LUCIAN_END_MUSIC_FADE * 1000))
        self.camera_hold = self.boss.hitbox.center
        self.camera_gliding = True
        print(f"{self.boss.BOSS_NAME} is falling apart...")

    def update_scourge_end(self, dt):
        """Its defeat, one phase at a time: "pan" to it; "explode" (as Sail's
        true form, Lucian and Ridico do); "white" (the screen fades to white,
        and at its whitest the Scourge is gone and the camera's back on the
        player); "hold"; "fade" back in; and only then does the portal open
        in the island's middle (end_boss_fight)."""
        scene = self.scourge_end
        scourge = self.boss
        scene["t"] += dt
        if scourge is not None and scourge.alive():
            scourge.update(dt)
        self.texts.update(dt)
        if isinstance(scourge, Enemy.DevourerBoss):
            self.take_devourer_line()           # (His last words...)
            self.tick_devourer_taunt(dt)
            if scourge.alive() and scene["phase"] == "explode":
                self.camera_hold = scourge.hitbox.center    # (...the camera following him as he writhes)
        phase = scene["phase"]
        if phase == "pan":
            if self.update_camera(dt):
                scourge.begin_explosions()
                scene["phase"], scene["t"] = "explode", 0.0
        elif phase == "explode":
            self.update_camera(dt)
            if scourge.defeat_time >= scourge.DEFEAT_TIME:
                scene["phase"], scene["t"] = "white", 0.0
        elif phase == "white":
            scene["white"] = min(1.0, scene["t"] / SAIL_DEFEAT_WHITE_OUT)
            if scene["white"] >= 1.0:
                scourge.die()                   # (Gone, behind the white)
                self.gather_scourge_gold()
                self.camera_hold = None
                self.camera_gliding = False
                self.update_camera()
                scene["phase"], scene["t"] = "hold", 0.0
        elif phase == "hold":
            if scene["t"] >= SAIL_DEFEAT_WHITE_HOLD:
                scene["phase"], scene["t"] = "fade", 0.0
        elif phase == "fade":
            scene["white"] = max(0.0, 1 - scene["t"] / SAIL_DEFEAT_FADE_IN)
            if scene["white"] <= 0:
                self.scourge_end = None
                self.end_boss_fight()           # (Now the portal opens, at after_portal_spot)
        self.player.animate(0)
        self.player.sync_sprite_to_hitbox()

    def gather_scourge_gold(self):
        """(Behind the white) Gold the Scourge dropped out over the water,
        where no one could reach it, is laid on the island instead, beside
        where the portal will open."""
        room = self.room
        middle = pygame.math.Vector2(room.after_portal_spot or room.rect.center)
        for i, coin in enumerate(self.coins):
            if room.on_island(coin.pos):
                continue
            spot = middle + pygame.math.Vector2(2 * Room.TILE_SIZE, 0).rotate(40 * i)
            coin.pos.update(spot)
            coin.hitbox.center = (round(spot.x), round(spot.y))

    def make_true_defeat_reward(self):
        """(The screen is white.) He's gone; his gold lies beside the middle
        of the platform, where the portal opens (after_portal_spot)."""
        room = self.room
        boss = self.boss
        middle = room.after_portal_spot
        gold = Progression.gold(boss.reward_gold) if boss is not None else 0
        if gold and middle is not None:
            toward_sail = -1 if room.sail_side == "west" else 1
            spot = (middle[0] + toward_sail * 2 * Room.TILE_SIZE, middle[1])
            self.coins.add(Pickups.Coin(spot, gold, room.walls))
        if boss is not None:
            boss.kill()
            self.end_boss_fight()               # (The portal opens at after_portal_spot)
        self.camera_hold = None
        self.camera_gliding = False
        self.update_camera()

    def start_ascension(self):
        """The angel waits in the middle of the vortex: freeze the player
        (dropping any skill being channeled) and pan the camera to it."""
        self.cutscene = {"phase": "pan", "timer": 0.0, "fade": 0.0}
        self.player.channel = None
        self.player.knockback.update(0, 0)
        self.player.moving = False
        self.player.dashing = False
        self.player_shots.empty()
        self.projectiles.empty()
        self.pulses.clear()
        self.fireballs.clear()
        self.bombs.clear()
        self.bomb_bursts.clear()
        self.bomb_clouds.clear()
        self.dark_night_flashes.clear()
        self.damage_numbers.clear()
        self.lightning_flashes.clear()
        self.frost_waves.clear()
        self.propel_waves.clear()
        self.warp_flashes.clear()
        self.blasts.clear()
        self.camera_hold = self.boss.hitbox.center
        self.camera_gliding = True

    def update_ascension(self, dt):
        """The ascension scene, one phase at a time: "pan" to the angel,
        "delay", "roar" (eyes open), "rise" (it and the player go up, fading
        to white), then the second arena: "land" (the player comes down in
        front of the hole) and "descend" (the angel comes down; the fight
        goes on)."""
        scene = self.cutscene
        boss = self.boss
        player = self.player
        phase = scene["phase"]
        if phase != "land":
            self.enemies.update(dt)
        player.animate(0)
        if phase == "pan":
            if self.update_camera(dt):
                scene["phase"], scene["timer"] = "delay", ASCEND_AWAKEN_DELAY
        elif phase == "delay":
            scene["timer"] -= dt
            if scene["timer"] <= 0:
                boss.awaken()
                scene["phase"], scene["timer"] = "roar", ASCEND_ROAR_TIME
                # Ease over to take in the player too, so they're seen being carried up
                self.camera_hold = pygame.math.Vector2(boss.home).lerp(player.hitbox.center, 0.5)
                self.camera_gliding = True
        elif phase == "roar":
            self.update_camera(dt)
            scene["timer"] -= dt
            if scene["timer"] <= 0:
                boss.start_rise()
                scene["phase"], scene["timer"] = "rise", boss.RISE_TIME
        elif phase == "rise":
            self.update_camera(dt)
            scene["timer"] -= dt
            progress = 1 - max(0.0, scene["timer"]) / boss.RISE_TIME
            # The player is pulled up a moment after the angel starts rising
            carried = max(0.0, (progress - 0.25) / 0.75)
            player.lift = ASCEND_PLAYER_LIFT * carried ** 2
            scene["fade"] = min(1.0, max(0.0, (progress - (1 - ASCEND_FADE)) / ASCEND_FADE))
            if scene["timer"] <= 0:
                self.enter_boss_arena()
                scene["phase"], scene["timer"] = "land", ASCEND_LAND_TIME
        elif phase == "land":
            scene["timer"] -= dt
            left = max(0.0, scene["timer"]) / ASCEND_LAND_TIME
            player.lift = ASCEND_PLAYER_LIFT * left ** 2
            scene["fade"] = left
            if scene["timer"] <= 0:
                player.lift = 0.0
                scene["fade"] = 0.0
                scene["phase"] = "descend"
        elif phase == "descend":
            if boss.descent >= boss.DESCENT_TIME:
                boss.begin_fight()
                self.cutscene = None
                self.camera_hold = None         # Glide back to the player
                self.camera_gliding = True
        player.sync_sprite_to_hitbox()

    def enter_boss_arena(self):
        """Swap the boss room for the angel's second arena (same place in
        the dungeon), the player standing in front of the hole and the angel
        high above it."""
        arena = Room.generate_boss_arena(self.biome.palette)
        arena.miniboss, arena.miniboss_triggered = "angel", True
        coord = self.dungeon.current_coord
        self.dungeon.rooms[coord] = arena
        self.room_coins[coord] = pygame.sprite.Group()
        self.fit_surfaces(arena.size)
        hole = arena.hole_rect
        spot = (hole.centerx, hole.bottom + 3 * Room.TILE_SIZE)
        self.player.enter_room(arena.walls, spot, arena)
        self.player.facing = "up"
        self.boss.enter_arena(arena)
        self.camera_hold = (hole.centerx, hole.centery + ASCEND_CAMERA_BELOW)
        self.camera_gliding = False
        self.update_camera()
        print(f"{self.boss.BOSS_NAME} rises... into the {arena.name}!")

    def start_exit(self):
        """Plan the bridge: EXIT_BRIDGE_WIDTH tiles wide, from the floor in
        front of (below) the hole up to a platform in its middle. It's built
        a row at a time, starting at the floor's edge."""
        room = self.room
        hole = room.hole_rect
        T = Room.TILE_SIZE
        first_col = round(hole.centerx / T) - EXIT_BRIDGE_WIDTH // 2
        cols = range(first_col, first_col + EXIT_BRIDGE_WIDTH)
        top = round(hole.centery / T) - EXIT_PLATFORM_ROWS // 2
        rows = list(range(top, top + EXIT_PLATFORM_ROWS))
        row = rows[-1] + 1
        while any(room.tile(c, row) == Room.VOID for c in cols) and row < room.rows:
            rows.append(row)
            row += 1
        self.exit = {"phase": "wait", "timer": EXIT_BRIDGE_DELAY,
                     "rows": [[(c, r) for c in cols] for r in reversed(rows)],
                     "portal": None, "opened": 0.0,
                     "center": (first_col * T + EXIT_BRIDGE_WIDTH * T / 2,
                                top * T + EXIT_PLATFORM_ROWS * T / 2)}

    def add_quest_portals(self):
        """On the first tier's last floor, quest items open more portals
        beside the way on (self.exit["extras"]): the Unfulfilled Contract a
        blue one to the Crossroads, the Blasphemed Icon a red one to the
        Graveyard. On the second tier's last, the Bloodied Key a green one
        to the Lab. One: side by side with the usual portal. Two: the three
        in a triangle round the middle."""
        ex = self.exit
        if ex is None or ex.get("portal") is None:
            return
        items = self.player.quest_items
        quests = []
        if Progression.depth == Biome.FLOORS_PER_TIER:
            if QuestItems.CONTRACT in items and Biome.tracks_of("Crossroads"):
                quests.append(("Crossroads", CONTRACT_PORTAL_TINT, CONTRACT_PORTAL_GLOW))
            if QuestItems.ICON in items and Biome.tracks_of("Graveyard"):
                quests.append(("Graveyard", ICON_PORTAL_TINT, ICON_PORTAL_GLOW))
        elif Progression.depth == 2 * Biome.FLOORS_PER_TIER:
            if QuestItems.BLOODIED_KEY in items and Biome.tracks_of("Lab"):
                quests.append(("Lab", KEY_PORTAL_TINT, KEY_PORTAL_GLOW))
        if not quests:
            return
        size = Room.TILE_SIZE
        middle = pygame.math.Vector2(ex["portal"])

        def floor(spot):
            col, row = int(spot.x) // size, int(spot.y) // size
            return (0 <= col < self.room.cols and 0 <= row < self.room.rows
                    and not self.room.is_solid(col, row))

        def place(spots):
            ex["portal"] = spots[0]
            ex["extras"] = [{"pos": spot, "dest": dest, "tint": tint, "glow": glow}
                            for spot, (dest, tint, glow) in zip(spots[1:], quests)]
            self.room.portal_spot = (round(spots[0].x), round(spots[0].y))
            print(f"{len(quests)} more portal(s) open beside it...")

        if len(quests) == 1:
            # The two side by side, the same distance either side of the
            # middle (the usual one moving over to make room)
            for dx, dy in CONTRACT_PORTAL_OFFSETS:
                offset = pygame.math.Vector2(dx * size, dy * size) / 2
                here, there = middle - offset, middle + offset
                if floor(here) and floor(there):
                    place([here, there])
                    return
            return
        # Three in a triangle: the usual one at its top, the others below
        # (or the other way up, if that fits instead)
        for flip in (1, -1):
            for reach in QUEST_TRIANGLE:
                spots = [middle + pygame.math.Vector2(0, -flip * reach * size).rotate(120 * k)
                         for k in range(3)]
                if all(floor(spot) for spot in spots):
                    place(spots)
                    return

    def update_exit(self, dt):
        """The bridge grows a row at a time; then the portal opens on the
        platform; stepping into it takes the player on into a new dungeon.
        Returns True then."""
        ex = self.exit
        if ex["phase"] == "wait":
            ex["timer"] -= dt
            if ex["timer"] <= 0:
                ex["phase"], ex["timer"] = "build", 0.0
        elif ex["phase"] == "build":
            ex["timer"] -= dt
            while ex["timer"] <= 0 and ex["rows"]:
                ex["timer"] += EXIT_BRIDGE_STEP
                self.room.add_floor(ex["rows"].pop(0))
            if not ex["rows"]:
                ex["phase"] = "portal"
                ex["portal"] = pygame.math.Vector2(ex["center"])
                Sound.play("skill_unlock")
                print("A portal opens in the heart of the vortex...")
                self.add_quest_portals()
        elif ex["phase"] == "portal":
            ex["opened"] = min(1.0, ex["opened"] + dt / EXIT_PORTAL_APPEAR)
            into_alt = False
            for extra in ex.get("extras", ()):      # (A quest's portal: see add_quest_portals)
                if (ex["opened"] >= 1.0 and not self.game_over
                        and extra["pos"].distance_to(self.player.hitbox.center) <= EXIT_PORTAL_REACH):
                    ex["dest"] = extra["dest"]
                    into_alt = True
                    break
            if into_alt or (ex["opened"] >= 1.0 and not self.game_over and
                            ex["portal"].distance_to(self.player.hitbox.center) <= EXIT_PORTAL_REACH):
                # Stepped in: stand still while the screen fades to white
                ex["phase"], ex["fade"] = "enter", 0.0
                ex["fade_time"] = max(EXIT_FADE_OUT, Sound.length("teleport") + EXIT_SOUND_TAIL)
                Sound.play("teleport")
                self.player.moving = False
                self.player.channel = None
                self.player.clear_statuses()    # A clean start for the next dungeon
                self.player.refresh_skills()
                print("Into the portal...")
        elif ex["phase"] == "enter":
            ex["fade"] = min(1.0, ex["fade"] + dt / ex["fade_time"])
            if ex["fade"] >= 1.0:
                if Progression.depth >= Biome.FINAL_FLOOR:
                    self.win_run()          # The last floor: the run is won
                    return True
                print("...and on into a new dungeon.")
                crossroads = Biome.tracks_of(ex["dest"]) if ex.get("dest") else []
                if ex.get("secret"):
                    # The black portal: ???, floor -1 (depth 0), and no Boon for it
                    self.secret_wall = None
                    self.new_dungeon(keep_player=True, biome_path=crossroads[0] if crossroads else None,
                                     depth=0, no_boon=True)
                else:
                    self.new_dungeon(keep_player=True, biome_path=crossroads[0] if crossroads else None)
                if self.loading_fade <= 0:
                    self.white_in = 1.0     # It fades in from white (no loading screen)
                return True
        return False

    _portal_frames = None

    @classmethod
    def exit_portal_frames(cls):
        """The portal's frames (EXIT_PORTAL_FRAMES side by side), scaled; a
        list of plain purple circles if the sheet is missing."""
        if cls._portal_frames is None:
            try:
                sheet = pygame.image.load(Assets.sprite(EXIT_PORTAL_SHEET)).convert_alpha()
                w = sheet.get_width() // EXIT_PORTAL_FRAMES
                cls._portal_frames = [pygame.transform.scale_by(
                    sheet.subsurface((i * w, 0, w, sheet.get_height())), EXIT_PORTAL_SCALE)
                    for i in range(EXIT_PORTAL_FRAMES)]
            except (pygame.error, FileNotFoundError) as error:
                print(f"Portal sprite missing, drawing a circle instead: {error}")
                circle = pygame.Surface((100, 120), pygame.SRCALPHA)
                pygame.draw.ellipse(circle, (170, 80, 230), circle.get_rect())
                cls._portal_frames = [circle]
        return cls._portal_frames

    def draw_exit_portal(self, world):
        """The portal on its platform, growing in as it opens."""
        ex = self.exit
        if ex is None or ex["portal"] is None:
            return
        frames = self.exit_portal_frames()
        frame = frames[(pygame.time.get_ticks() * EXIT_PORTAL_FPS // 1000) % len(frames)]
        if ex.get("black"):                 # (The hidden room's: black, glitching)
            frame = pygame.transform.grayscale(frame)
            frame.fill((72, 62, 88, 255), special_flags=pygame.BLEND_RGBA_MULT)
            rng = random.Random(pygame.time.get_ticks() // Room.GLITCH_STEP_MS)
            if rng.random() < 0.35:
                w, h = frame.get_size()
                for _ in range(rng.randint(1, 3)):
                    frame.fill(rng.choice(Room.GLITCH_COLORS),
                               (rng.randrange(w // 4, w * 3 // 4), rng.randrange(h), rng.randint(6, w // 2), rng.randint(1, 3)))
        if ex["opened"] < 1.0:
            frame = pygame.transform.smoothscale_by(frame, max(0.05, ex["opened"]))
        world.blit(frame, frame.get_rect(center=(round(ex["portal"].x), round(ex["portal"].y))))
        for extra in ex.get("extras", ()):          # Quest portals: the Contract's blue, the Icon's red
            # (The Key's green: the purple frames have next to no green in them,
            # so it's tinted from their brightness instead)
            tinted = pygame.transform.grayscale(frame) if extra["dest"] == "Lab" else frame.copy()
            tinted.fill((*extra["tint"], 255), special_flags=pygame.BLEND_RGBA_MULT)
            tinted.fill((*extra["glow"], 0), special_flags=pygame.BLEND_RGB_ADD)
            spot = extra["pos"]
            world.blit(tinted, tinted.get_rect(center=(round(spot.x), round(spot.y))))

    def end_boss_fight(self):
        """The boss is down: the doors unlock by themselves (no enemies
        left) and the dungeon's own music comes back."""
        print(f"{self.boss.BOSS_NAME} defeated!")
        if getattr(self.boss, "kind", None) == "angel" and self.room.hole_rect is not None:
            self.start_exit()
        kind = getattr(self.boss, "kind", None)
        if kind in ("sakuya", "sakuya_rematch"):
            self.start_maid_defeat(self.boss)
        if kind == "sail":
            self.room.true_form_open = True     # His chasm's edge offers the leap (AbyssEdge)
        if (kind in ("sail", "sail_true", "guardian", "ceraphina", "lucian", "ridico_trader",
                     "scourge", "devourer", "plague_doctor", "glitch_double")
                and self.room.after_portal_spot is not None):
            # The way on: the portal opens in the middle of the floor (it
            # stays, like the portal room's)
            self.room.portal_spot = self.room.after_portal_spot
            self.exit = {"phase": "portal",
                         "portal": pygame.math.Vector2(self.room.portal_spot),
                         "opened": 0.0, "room_portal": True}
            self.add_quest_portals()
        self.boss = None
        self.boss_room_phase = None         # Unlocks the boss room
        if kind != "devourer":              # (His eulogy plays on)
            self.play_biome_music()

    def field_music(self):
        """The music_switch back to what plays outside the shop (and an
        Arena): Devil Trigger while Sail's along (where it left off, or its
        intro first if it hadn't begun), else the biome's track where it was."""
        if self.ally is not None and not self.ally.gone and self.ally.THEME:
            if self.ally_position is not None:
                return {"path": ALLY_MUSIC, "time": MUSIC_FADE_OUT_TIME, "start": self.ally_position}
            return {"path": ALLY_MUSIC_INTRO, "then": ALLY_MUSIC, "time": MUSIC_FADE_OUT_TIME, "start": 0.0}
        return {"path": self.biome.path, "time": MUSIC_FADE_OUT_TIME, "start": self.biome_position}

    def remember_field_position(self):
        """Keep the place the biome's track (or Devil Trigger) is at, for
        coming back to it."""
        track = Sound.current_track()
        position = Sound.music_position()
        if position is None:
            return
        if track == self.biome.path:
            self.biome_position = position
        elif track == ALLY_MUSIC:
            self.ally_position = position

    def start_ally_music(self):
        """Sail's joined: the biome's track fades out (its place kept) for
        Devil Trigger, unless the shop's (or a fight's) is playing."""
        self.ally_position = None
        if self.shop_music or self.boss is not None or self.arena_fight is not None:
            return
        self.remember_field_position()
        Sound.fade_out_music(round(MUSIC_FADE_OUT_TIME * 1000))
        self.music_switch = self.field_music()

    def end_ally_music(self):
        """An ally's gone: if Devil Trigger (Sail's theme) is playing, it
        fades out and the biome's track fades back in where it left off
        (not during a boss fight, or an Arena that's taken it as its music)."""
        self.ally_position = None
        playing = (self.music_switch or {}).get("path") if self.music_switch else Sound.current_track()
        if playing not in (ALLY_MUSIC, ALLY_MUSIC_INTRO) or self.boss is not None:
            return
        if self.arena_fight is not None and getattr(self, "arena_music_kept", False):
            return                          # (It's the Arena's music now: it ends with the Arena)
        Sound.fade_out_music(round(MUSIC_FADE_OUT_TIME * 1000))
        self.music_switch = self.field_music()

    def update_room_music(self):
        """Entering a room: into the merchant's, the biome's track fades
        out and the shop theme fades in; out of it, the reverse, with the
        biome's track picking up where it was when it began fading out."""
        in_shop = self.room.shop_stock is not None
        if in_shop == self.shop_music or self.boss is not None:
            return
        self.shop_music = in_shop
        if in_shop:
            self.remember_field_position()
        Sound.fade_out_music(round(MUSIC_FADE_OUT_TIME * 1000))
        self.music_switch = ({"path": SHOP_MUSIC, "time": MUSIC_FADE_OUT_TIME, "start": 0.0} if in_shop
                             else self.field_music())     # (Devil Trigger again, if Sail's along)

    def update_music_switch(self, dt):
        """Once the old track has faded out, fade the new one in."""
        if self.music_switch is None:
            return
        self.music_switch["time"] -= dt
        if self.music_switch["time"] <= 0:
            path, start = self.music_switch["path"], self.music_switch["start"]
            then = self.music_switch.get("then")    # (Looped once `path`, an intro, is over)
            self.music_switch = None
            Sound.play_music(path, fade_ms=round(MUSIC_FADE_IN_TIME * 1000), start=start, then=then)
            self.show_track(then or path)

    def play_biome_music(self):
        """Start the biome's track: its intro once first, if it has one
        (Biome.intro), then the track looping."""
        if self.biome.intro:
            self.play_music(self.biome.intro, then=self.biome.path)
        else:
            self.play_music(self.biome.path)

    def play_music(self, path, then=None):
        """Loop a track (or play it once, then loop `then`) and show its name
        in the panel."""
        Sound.play_music(path, then=then)
        self.show_track(path)

    def show_track(self, path):
        self.music_name = (os.path.splitext(os.path.basename(path))[0]
                           if path else "No music")

    def update(self, dt):
        if self.loading_fade > 0:
            self.loading_fade = max(0.0, self.loading_fade - dt / Loading.FADE_OUT)
            if self.loading_fade <= 0:
                self.loading_cover = None
        if self.paused:
            self.update_pause_menu(dt)  # Everything else waits while the menu is open
            return
        if self.map_open:
            return                      # Everything waits while the full map is open
        if self.update_glitch_crash(dt):
            return                      # Frozen (the glitched double's "crash")
        self.update_enrage(dt)              # (The enrage cue fading)
        self.minimap.update(dt, not self.minimap_hidden(), self.behind_minimap())
        if self.slide is not None:
            self.update_room_slide(dt)  # Play waits while the camera moves to the next room
            return
        was_firing, self.beam = self.beam is not None, None   # Re-made below if still firing
        self.update_music_switch(dt)
        self.update_ceraphina_music(dt)
        if self.rain is not None:
            self.rain.update(dt)
        self.white_in = max(0.0, self.white_in - dt / EXIT_FADE_IN)
        self.effects.update(dt)
        self.texts.update(dt)
        self.update_damage_numbers(dt)
        if self.game_over:
            if not self.defeat_handled:
                self.defeat_handled = True
                Save.delete()           # The run's over: its save goes
                print("Run lost: save deleted.")
            return
        if self.boss_intro > 0:
            self.update_boss_intro(dt)
            return
        if self.cutscene is not None:
            self.update_ascension(dt)
            return
        if self.fall_scene is not None:
            self.update_abyss_fall(dt)
            return
        if self.scourge_end is not None:
            self.update_scourge_end(dt)
            return
        if self.true_defeat is not None:
            self.update_true_defeat(dt)
            return
        if self.lucian_end is not None:
            self.update_lucian_end(dt)
            return
        if self.ridico_end is not None:
            self.update_ridico_change(dt)
            return
        if self.ridico_finale is not None:
            self.update_ridico_finale(dt)
            return
        if self.guardian_end is not None:
            self.update_guardian_end(dt)
            return
        if self.exit is not None and self.exit["phase"] == "enter":
            self.player.animate(0)
            self.update_exit(dt)            # Frozen while the screen fades to white
            return
        if self.boss_room_phase in ("pan", "rise", "roar", "swipe", "approach",
                                    "collapse", "scourge_pan", "breach", "summon", "turn"):
            self.update_boss_room(dt)       # Frozen while the camera moves (and Sail rises)
            return
        self.npcs.update(dt)
        self.objects.update(dt)
        if (self.boon_menu is not None or self.weapon_menu is not None or self.boss_menu is not None
                or self.biome_menu is not None):
            self.player.moving = False      # (Everything waits while a debug menu's open)
            self.player.animate(dt)
            return
        if self.dialogue is not None or self.shop_ui is not None:
            # Everything else waits while talking or shopping
            (self.dialogue or self.shop_ui).update(dt)
            self.player.moving = False
            self.player.animate(dt)
            return
        if self.time_stopped:
            self.update_time_stop(dt)       # Only Sakuya moves
            return
        self.update_boss_room(dt)

        # The doors lock behind the player once they're all the way in (see
        # update_doors). Locked doorways are solid until the room is
        # cleared. NPCs block the way like walls do.
        locked = self.room_locked
        self.update_doors(dt)
        self.update_arena(dt)
        self.player.walls = self.room.locked_walls if self.doors_locked else self.room.walls
        blockers = ([npc.hitbox for npc in self.npcs if getattr(npc, "solid", True)]
                    + [o.hitbox for o in self.objects if o.solid]     # e.g. chests
                    + [e.hitbox for e in self.enemies if getattr(e, "solid", False)])     # e.g. the geode
        if self.trap is not None:
            blockers += self.trap.blockers(self.player.hitbox)        # e.g. a turret, raised spikes
        if blockers:
            self.player.walls = self.player.walls + blockers

        self.player.aim_at(self.to_room(pygame.mouse.get_pos()))
        self.player.slow_factor = self.slow_at(self.player.hitbox.center)     # (Sakuya's slow zones)
        self.all_sprites.update(dt)
        # Active Skills recharge slowly in rooms with no enemies left
        self.player.update_cooldowns(dt, room_cleared=not self.room_locked)
        finished = self.player.update_channel(dt, self)     # Channeled skills going off
        if finished and finished[1] is not None:
            self.show_active_result(self.player.skill_tree[finished[0]], finished[1])
        # How many enemies are within the player's aura (for aura skills)
        self.player.enemies_in_aura = sum(
            1 for e in self.enemies if e.targetable and self.player.in_aura(e.hitbox.center))
        self.player.aura_weight = sum(      # (A boss as several: No Matter the Odds)
            SkillTree.ODDS_BOSS_WEIGHT if e.IS_BOSS else 1
            for e in self.enemies if e.targetable and self.player.in_aura(e.hitbox.center))
        self.player.enemies_in_room = sum(1 for e in self.enemies if e.targetable)
        hindering = self.player.has_skill("aura_of_hindering")     # Aura of Hindering (Thief)
        weakening = self.player.has_skill("weakening_darkness")    # Weakening Darkness (Thief)
        for e in self.enemies:
            in_aura = e.targetable and self.player.in_aura(e.hitbox.center)
            inside = hindering and in_aura
            e.hinder_slow = SkillTree.AURA_OF_HINDERING_SLOW if inside else 0.0
            e.hinder_ailment = SkillTree.AURA_OF_HINDERING_AILMENT if inside else 0.0
            e.aura_time = getattr(e, "aura_time", 0.0) + dt if in_aura else 0.0   # (Without a break)
            if weakening and e.aura_time >= SkillTree.WEAKENING_DARKNESS_TIME:
                e.set_enfeebled(SkillTree.WEAKENING_DARKNESS_ENFEEBLE)      # (Topped up while it stays)
        # In a fight while any enemy's up, and between an Arena's waves too (once
        # the first has come), so "in combat" effects (Predictive Counter,
        # Can't Catch Me, Sixth Sense...) carry on from one wave to the next
        between_waves = self.arena_fight is not None and self.arena_fight["wave"] > 0
        self.player.in_combat = any(e.is_alive for e in self.enemies) or between_waves
        self.update_camera(dt)
        # Holding the left button fires again as soon as the cooldown ends
        # (or, with a bow, draws it; letting go looses the arrow).
        pressed = pygame.mouse.get_pressed()[0]
        player = self.player
        if player.weapon.bow is not None:
            if (pressed and not self.fire_held_back and not player.casting
                    and not player.grappled and not player.armed_skill):
                player.draw_bow(dt)
            elif player.bow_charge is not None:
                if pressed:
                    player.bow_charge = None    # (Interrupted: casting, held fast...)
                else:
                    player.release_bow(self.player_shots)
        elif player.bow_charge is not None:
            player.bow_charge = None            # (Swapped weapons mid-draw)
        if player.weapon.melee is not None:
            # A blade: slashes while the button's held, each swinging the
            # other way; let go and the next starts the first way again
            if not pressed:
                player.slash_side = 1
            elif (not self.fire_held_back and not player.casting and not player.grappled
                    and not player.armed_skill):
                self.try_slash()
        if player.flash_slash_pending:
            self.flash_step_slash()     # Flash Step's dash ran into an enemy
        self.update_slashes(dt)
        self.player.update_burst(dt, self.player_shots)     # (A burst weapon's burst, carrying on)
        if not pressed:
            self.fire_held_back = False
        elif not self.fire_held_back and not self.player.casting:
            self.player.try_fire(self.player_shots)
        holding = (pygame.mouse.get_pressed()[0] and not self.fire_held_back
                   and not self.player.casting and not self.player.grappled)
        self.update_beam(dt, holding, was_firing)
        for flash in self.bolt_flashes:
            flash[2] -= dt
        self.bolt_flashes = [f for f in self.bolt_flashes if f[2] > 0]
        for flash in self.lightning_flashes:
            flash[1] -= dt
        self.lightning_flashes = [f for f in self.lightning_flashes if f[1] > 0]
        for wave in self.frost_waves:
            wave[2] += dt
        self.frost_waves = [w for w in self.frost_waves if w[2] < FRIGID_WAVE_TIME + FRIGID_WAVE_FADE]
        self.update_beam_blades(dt)
        self.update_propel_waves(dt)
        for flash in self.warp_flashes:
            flash[1] -= dt
        self.warp_flashes = [f for f in self.warp_flashes if f[1] > 0]
        self.update_fireballs(dt)
        self.update_bombs(dt)
        for flash in self.dark_night_flashes:
            flash[1] -= dt
        self.dark_night_flashes = [f for f in self.dark_night_flashes if f[1] > 0]
        self.update_assassinate()
        for pulse in self.pulses:
            pulse[1] -= dt
            if pulse[4]:
                self.destroy_bullets(pulse)
        self.pulses = [p for p in self.pulses if p[1] > 0]
        for pop in self.pops:
            pop[2] -= dt
        self.pops = [p for p in self.pops if p[2] > 0]
        # Enemies act one at a time, so the player knows who hurt them, and
        # any shots one fires are marked if it was inside the aura then
        # (Hallowed Ground).
        hallowed = self.player.has_skill("hallowed_ground")
        for enemy in list(self.enemies):
            before = set(self.projectiles)
            self.player.damage_source = enemy
            self.choose_enemy_target(enemy)     # (The player, or the ally if they're much nearer)
            self.update_enemy(enemy, dt)
            enemy.update_bar_trail(dt)      # (Its health bar's white damage section)
            fired = set(self.projectiles) - before
            for shot in fired:
                shot.owner = enemy                  # (Ultimate Parry: who to strike back)
            if hallowed:
                in_aura = self.player.in_aura(enemy.hitbox.center)
                for shot in fired:
                    shot.hallowed = in_aura
        self.pin_assassinate_target()       # (Assassinate's target stays put)
        self.player.damage_source = None
        self.update_ally(dt)                # (The ally, if one's along: Sail, Ophelia or Therion)
        self.update_vat(dt)                 # (The Specimen Vault, opened: draining, then giving)
        if self.trap is not None:
            # The trap's hits, and any shots it fires, are marked as a trap's (Trap Disarm)
            before = set(self.projectiles)
            self.player.damage_source = self.trap
            beaten = self.trap.update(dt, self.player, self.projectiles)
            self.player.damage_source = None
            for shot in set(self.projectiles) - before:
                shot.is_trap = True
            if beaten:
                self.on_trap_beaten()
        for enemy in list(self.enemies):            # Burning enemies (Burning Judgement)
            if enemy.update_burning(dt):
                self.on_enemy_killed(enemy)
        before = set(self.projectiles)
        self.update_shots(self.projectiles, dt)
        if hallowed:
            for shot in set(self.projectiles) - before:     # e.g. ice shards from an orb
                shot.hallowed = self.player.in_aura(shot.pos)
        self.steer_seeking_shots(dt)        # (The Sunseeker Staff's bullets turn toward enemies)
        self.update_shots(self.player_shots, dt)
        self.update_stuck_knives(dt)        # (The Flowering Knife's, stuck in enemies: bursting)
        self.update_secret_wall(dt)         # (The start room's secret wall's glitching)
        self.update_music_glitch(dt)        # (...and the music, as its door opens)

        # Player shots damage (and knock back) the first enemy they touch.
        # (Enemies that can't be hit right now, like a boss mid-leap, are
        # passed through.) Some attacks stop shots outright, like the Scourge
        # of the Sea's roar rings.
        for shot in self.player_shots:
            if any(enemy.blocks_shot(shot.hitbox) for enemy in self.enemies):
                shot.hit()
                continue
            for enemy in self.enemies:
                if enemy in getattr(shot, "ignore", ()) or enemy in getattr(shot, "pierced", ()):
                    continue                # A split shot leaving the enemy it burst on (or
                                            # one a piercing arrow's already gone through)
                if enemy.targetable and shot.hitbox.colliderect(enemy.hitbox):
                    if getattr(shot, "wreathes", False):
                        enemy.apply_wreathed()      # (The Sunseeker Staff's: Wreathed before it lands)
                    damage, crit = self.attack_damage(enemy, shot.damage, getattr(shot, "death_shadow", False),
                                                      getattr(shot, "crit_rate", 0.0))
                    if self.land_attack(enemy, damage, shot.velocity, crit):
                        self.on_enemy_killed(enemy)
                    elif getattr(shot, "stealth_stun", False):
                        enemy.set_stunned(SkillTree.STUNNING_SHADOWS_TIME)     # Stunning Shadows
                    shot.last_hit = enemy   # (A Spreader Staff shot bursts past it)
                    shot.hit()
                    if shot.alive() and hasattr(shot, "pierced"):
                        shot.pierced.add(enemy)     # (An arrow with Pierce left flies on through)
                        continue
                    break
        if (self.boss is not None and getattr(self.boss, "state", None) == "await"
                and self.cutscene is None):
            self.start_ascension()          # The angel is waiting in the middle
        self.update_boss_music_cue()
        self.check_enrage()
        self.update_bar_trail(dt)
        self.check_true_defeat()
        self.check_scourge_defeat()
        if self.scourge_end is not None:
            return                          # (Its defeat has begun)
        self.check_lucian_defeat()
        self.check_ridico_defeat()
        if self.ridico_end is not None:
            return                          # (His change has begun)
        self.check_ridico_finale()
        if self.ridico_finale is not None:
            return                          # (His defeat has begun)
        if self.boss is not None and getattr(self.boss, "state", None) == "defeated":
            # A boss that yields instead of dying (Comatus): the music fades
            # while he walks back, then he speaks (see finish_duel)
            if not self.boss.music_faded:
                self.boss.music_faded = True
                Sound.fade_out_music(1500)
                self.show_track(None)
            if self.boss.ready_to_talk:
                self.boss.ready_to_talk = False
                self.open_dialogue(self.boss.defeat_dialogue(self))
                return
        if (self.boss is not None and getattr(self.boss, "kind", None) == "guardian"
                and getattr(self.boss, "state", None) == "felled" and self.guardian_end is None):
            self.start_guardian_end()       # Its second phase is coming
            return
        if self.boss is not None and not self.boss.alive():
            self.end_boss_fight()
        if self.exit is not None and self.update_exit(dt):
            return                          # Into the portal: a new dungeon has begun
        elif self.boss is not None:
            # If the player ran far enough that the boss is out of view, it
            # leaps back to them (see KnightMiniboss.off_camera).
            self.boss.off_camera = not self.boss.hitbox.colliderect(self.view_rect())

        # Gold on the floor slides to a nearby player and is picked up on touch.
        self.coins.update(dt, self.player)
        for coin in list(self.coins):
            if coin.hitbox.colliderect(self.player.hitbox):
                self.player.add_gold(coin.amount)
                Sound.play("coin_pickup")
                self.show_gold_pickup(coin)
                coin.kill()

        # Enemy shots that reach the player hurt them and knock them back,
        # unless they're dashing or still recovering from a hit, in which
        # case the shot flies past. (Splitting shots burst on a hit.)
        for shot in list(self.projectiles):
            self.player.damage_source = shot
            touching = (shot.touches(self.player.hitbox) if hasattr(shot, "touches")
                        else shot.hitbox.colliderect(self.player.hitbox))   # (A spear: its whole shaft)
            if (shot.alive() and touching
                    and self.player.take_damage(shot.damage, shot.velocity)):
                if shot.status:
                    self.player.apply_status(shot.status)     # e.g. frozen
                shot.hit()
        self.player.damage_source = None
        ally = self.ally
        if ally is not None and not ally.leaving:
            # The ally: enemy shots that reach them hurt them (and are spent),
            # as do enemies they're touching (traps don't hurt them)
            for shot in list(self.projectiles):
                touching = (shot.touches(ally.hitbox) if hasattr(shot, "touches")
                            else shot.hitbox.colliderect(ally.hitbox))
                if shot.alive() and touching and ally.take_damage(shot.damage, shot.velocity):
                    if shot.status:
                        ally.apply_status(shot.status)      # (Ailments take hold on them too)
                    shot.hit()
            for enemy in self.enemies:
                if enemy.CONTACT_DAMAGE and enemy.touches(ally.hitbox):
                    if ally.take_damage(Enemy.scale_damage(enemy.CONTACT_DAMAGE, enemy.damage_scale),
                                        ally.pos - enemy.pos):
                        break

        # Touching an enemy hurts too, and knocks the player away from it.
        # (Same rules as shots: no damage while dashing or just after a hit.)
        for enemy in self.enemies:
            if self.player.invisible and not enemy.IS_BOSS:
                continue                            # Vanish: it doesn't know the player's there
            if enemy.CONTACT_DAMAGE and enemy.touches(self.player.hitbox):
                push = self.player.pos - enemy.pos
                if push.length_squared() == 0:      # Dead center: push backward
                    push = -Player.Player.DIRECTIONS[self.player.facing]
                self.player.damage_source = enemy
                hurt = self.player.take_damage(Enemy.scale_damage(enemy.CONTACT_DAMAGE, enemy.damage_scale), push)
                self.player.damage_source = None
                if hurt:
                    break

        self.update_parry_and_focus()
        self.update_maid_event(dt)
        if not self.player.is_alive:
            self.game_over = True
            print("You died.")
            return

        if locked and not self.room_locked:
            print("Room cleared: doors opening.")
            self.spawn_reward_chest()
        if not self.room_locked and not self.doors_locked:     # (Open all the way)
            door = self.room.door_at(self.player.hitbox)
            if door is not None:
                trap = self.trap
                if trap is not None and getattr(trap, "loops", False) and trap.state == "active":
                    self.loop_through_door(door)       # (The Endless Crossing: back in again)
                    return
                if door in getattr(self.room, "phantom_doors", ()):
                    return                  # (A phantom doorway, its trap not yet set going: nowhere)
                self.start_room_slide(door)
                return
        self.check_miniboss_trigger()

    # --- Drawing ----------------------------------------------------------- #
    @property
    def time_stopped(self):
        """Sakuya's stopped time: no one but her moves (see update_time_stop)."""
        return self.boss is not None and getattr(self.boss, "time_stopped", False)

    KNIFE_BURST_TIME = 0.45             # Seconds a Flowering Knife burst's flash shows

    def update_stuck_knives(self, dt):
        """Knives stuck in enemies (Weapons.StickyKnife): each fades away
        after its spec's linger; once `count` are stuck in one enemy, they
        all burst at once, for `burst` times their damage together."""
        for burst in self.knife_bursts:
            burst[1] -= dt
        self.knife_bursts = [b for b in self.knife_bursts if b[1] > 0]
        for enemy in list(self.enemies):
            knives = getattr(enemy, "stuck_knives", None)
            if not knives:
                continue
            for knife in knives:
                knife["age"] += dt
            knives[:] = [k for k in knives if k["age"] < k["spec"]["linger"]]
            if not knives or len(knives) < knives[0]["spec"]["count"]:
                continue
            spec = knives[0]["spec"]
            damage = sum(k["damage"] for k in knives) * spec["burst"]
            where = pygame.math.Vector2(enemy.hitbox.center)
            knives.clear()
            self.knife_bursts.append([where, self.KNIFE_BURST_TIME])
            Sound.play("orb_burst")
            if enemy.is_alive and enemy.take_damage(damage):
                self.on_enemy_killed(enemy)

    def draw_stuck_knives(self, world):
        """The knives stuck in enemies (fading out at the end), and their bursts."""
        for enemy in self.enemies:
            for knife in getattr(enemy, "stuck_knives", ()):
                image = Weapons.knife_image(knife["heading"], knife["spec"].get("blossom", False))
                left = knife["spec"]["linger"] - knife["age"]
                if left < 1.0:
                    image = image.copy()
                    image.set_alpha(round(255 * max(0.0, left)))
                where = pygame.math.Vector2(enemy.hitbox.center) + knife["offset"]
                world.blit(image, image.get_rect(center=(round(where.x), round(where.y))))
        for where, left in self.knife_bursts:       # A burst of pink petals
            k = 1 - left / self.KNIFE_BURST_TIME
            radius = round(16 + 46 * k)
            glow = pygame.Surface((2 * radius + 4, 2 * radius + 4), pygame.SRCALPHA)
            middle = (radius + 2, radius + 2)
            pygame.draw.circle(glow, (255, 140, 195, round(120 * (1 - k))), middle, radius)
            pygame.draw.circle(glow, (255, 190, 225, round(255 * (1 - k))), middle, radius, max(1, round(5 * (1 - k))))
            world.blit(glow, (round(where.x) - middle[0], round(where.y) - middle[1]))
            for i in range(8):
                petal = where + pygame.math.Vector2(radius * 0.8, 0).rotate(i * 45 + 60 * k)
                pygame.draw.circle(world, (255, 150, 200), petal, max(1, round(5 * (1 - k)) + 1))

    def slow_at(self, point):
        """How fast things move at `point` (Sakuya's slow zones: slower)."""
        boss = self.boss
        return boss.slow_at(point) if boss is not None and hasattr(boss, "slow_at") else 1.0

    def steer_seeking_shots(self, dt):
        """Turn each seeking player shot (Weapons.SeekingShot) toward the
        nearest enemy it can hit."""
        for shot in self.player_shots:
            if isinstance(shot, Weapons.SeekingShot):
                shot.steer(self.enemies, dt)

    def update_shots(self, group, dt):
        """Move a group of shots on (those in a slow zone, slowly)."""
        boss = self.boss
        if boss is None or not getattr(boss, "slow_zones", None):
            group.update(dt)
            return
        for shot in list(group):
            shot.update(dt * boss.slow_at(shot.pos))

    def update_time_stop(self, dt):
        """Time's stopped: she alone acts. The player stands frozen, every
        shot hangs where it is, nothing else moves."""
        self.player.moving = False
        self.player.animate(0)
        self.player.damage_source = self.boss
        self.boss.update(dt)
        self.player.damage_source = None
        self.update_camera(dt)

    def gray_time_stop(self, world):
        """While Sakuya's stopped time (and as it starts and ends), the world
        goes gray, all but her."""
        boss = self.boss
        gray = getattr(boss, "time_gray", 0.0) if boss is not None else 0.0
        circles = boss.gray_circles() if gray <= 0 and hasattr(boss, "gray_circles") else []
        if gray <= 0 and not circles:
            return
        if gray > 0:
            view = self.camera.clip(world.get_rect())
            if view.width <= 0 or view.height <= 0:
                return
            shade = pygame.transform.grayscale(world.subsurface(view).copy())   # (A copy: grayscaling a subsurface shears it)
            shade.set_alpha(round(255 * gray))
            world.blit(shade, view)
        else:
            # Her pulse of stopped time, and her slow zones: gray inside circles
            for center, radius in circles:
                box = pygame.Rect(0, 0, 2 * radius, 2 * radius)
                box.center = center
                box = box.clip(world.get_rect())
                if box.width <= 0 or box.height <= 0:
                    continue
                shade = pygame.Surface(box.size, pygame.SRCALPHA)
                shade.blit(pygame.transform.grayscale(world.subsurface(box).copy()), (0, 0))
                mask = pygame.Surface(box.size, pygame.SRCALPHA)
                pygame.draw.circle(mask, (255, 255, 255, 255), (center[0] - box.x, center[1] - box.y), radius)
                shade.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
                world.blit(shade, box)
                pygame.draw.circle(world, (215, 215, 225), center, radius, 2)
        boss.draw_in_color(world)

    def draw(self):
        crash = self.glitch_crash
        if crash is not None and crash["phase"] == "frozen" and crash["drawn"]:
            return                      # Frozen: the last frame stays on screen
        world = self.render_world()
        self.gray_time_stop(world)
        self.screen.fill(BG_COLOR)
        if self.slide is not None:
            self.draw_slide(world)          # Between rooms: the camera moving across the floor
        else:
            shake = self.enrage_shake()          # (The enrage cue shakes the view)
            quake = self.devourer_shake()       # (...and the Devourer's coming)
            where = (ROOM_OFFSET[0] + shake[0] + quake[0], ROOM_OFFSET[1] + shake[1] + quake[1])
            if self.zoom == 1.0:
                self.screen.blit(world, where, area=self.camera)
            else:                               # (Zoomed out: more of the room, scaled to fit)
                view = self.view_rect().clip(world.get_rect())
                shown = pygame.transform.smoothscale(world.subsurface(view), self.camera.size)
                if getattr(self.room, "shattered", False):
                    # The void's drawn straight onto the screen, shrunk once beforehand, and the
                    # world over it with its clear parts (VOID_BASE) see-through: far cheaper than
                    # copying the whole void into the world every frame to scale it down with it
                    small = self.small_void()
                    self.screen.blit(small, where, area=pygame.Rect(round(view.x / self.zoom), round(view.y / self.zoom),
                                                                     *self.camera.size))
                    shown.set_colorkey(VOID_BASE)
                self.screen.blit(shown, where)
        self.draw_screen_overlays()

    def render_world(self):
        """Draw the current room and everything in it onto `world` (room
        coordinates) and return it. While sliding between rooms the player
        is left out (draw_slide draws them crossing the doorway)."""
        world = self.world
        # (Only the part on screen needs clearing: rooms can be much bigger than it)
        clear = VOID_BASE if getattr(self.room, "shattered", False) else BG_COLOR   # (The void: see draw)
        world.fill(clear, self.view_rect().inflate(64, 64).clip(world.get_rect()))
        show_player = not self.game_over and self.slide is None
        dark = self.room.dark
        shut = self.door_close              # (Bars partway while closing or opening)
        if isinstance(self.boss, Enemy.DevourerBoss):
            self.boss.view_hint = self.view_rect()     # (He draws only what's on screen)
        if getattr(self.room, "shattered", False):
            self.draw_void(world)               # (The Devourer's second form: the room's gone)
            self.draw_shatter(world)
        else:
            self.room.draw(world, locked=shut, view=self.camera,
                           lock_flash=self.door_flash / DOOR_FLASH_TIME,
                           focus=self.player.pos, edges=self.room_edges)
            shading = self.indoor_silhouette()
            if shading:                         # (Heaven: the room darkened a little, as on the bridges)
                world.fill(Room.silhouette_tint(shading), self.camera.clip(world.get_rect()),
                           special_flags=pygame.BLEND_RGB_MULT)
        if self.room.puddles():
            self.room.draw_ripples(world, pygame.time.get_ticks() / 1000)   # Rain falling in its puddles
        self.draw_devourer_rift(world)      # (The Devourer's summoning circle, then his rift)
        if getattr(self.room, "statue", False):
            # The Guardian of the Tainted Flame, still stone on its overlook
            Enemy.GuardianBoss.draw_statue(world, self.room.boss_spot,
                                           "left" if self.room.valley_side == "east" else "right")
        if not dark:
            for enemy in self.enemies:
                enemy.draw_ground(world)    # Attack warnings go on the floor
            if not self.room.outdoor:       # (Not on the bridges' silhouettes)
                for enemy in self.enemies:
                    enemy.draw_shadow(world)    # Small shadows under their feet...
                for thing in list(self.npcs) + list(self.objects):     # ...and the Merchant's, the
                    if isinstance(thing, Enemy.Enemy):                    # Bone Mender's, the Slot Machine's...
                        thing.draw_shadow(world)
                    elif getattr(thing, "FOOT_SHADOW", 0):
                        feet = thing.shadow_point() if hasattr(thing, "shadow_point") else thing.hitbox.midbottom
                        Enemy.draw_foot_shadow(world, feet, thing.FOOT_SHADOW)
            self.coins.draw(world)          # Gold lies on the floor
        if self.trap is not None:
            self.trap.draw_ground(world)    # e.g. the laser turret, the spike grid...
        self.draw_arena_marks(world)        # (The Arena: where its next wave will appear)
        self.objects.draw(world)            # ...under chests and weapons on the floor
        self.draw_exit_portal(world)        # The way on, after the angel
        self.draw_secret_glitch(world)      # (The start room's secret wall, glitching)
        self.draw_loop_flash(world)         # (The Endless Crossing's loop)
        self.effects.draw(world)
        if show_player and not self.room.outdoor:
            Enemy.draw_foot_shadow(world, self.player.hitbox.midbottom, PLAYER_SHADOW)
            if self.ally is not None:
                self.ally.draw_ground(world)        # (e.g. Ophelia's healing circle)
                self.ally.draw_shadow(world)
            for leaving in self.departing_allies:
                leaving.draw_shadow(world)
        if show_player:
            self.player.draw_aura(world)    # On the floor, under everyone
            if self.player.wreathed:
                self.draw_wreathed_glow(world)  # Wreathed: a soft light around them
        if self.room.outdoor:
            # Player and enemies become rim-lit silhouettes, like the bridge.
            layer = self.silhouette_layer
            layer.fill((0, 0, 0, 0))
            self.draw_characters(layer, show_player)
            # ...except in a bridge's end doorways (the neighbors' walls; see
            # edge_strips): that's indoors, so there they're drawn as they are
            indoors = [pygame.Rect(spot, area.size).clip(layer.get_rect())
                       for _, area, spot in self.room_edges]
            as_they_are = [(strip, layer.subsurface(strip).copy()) for strip in indoors
                           if strip.width and strip.height]
            Room.apply_silhouette(layer)
            for strip, picture in as_they_are:
                layer.fill((0, 0, 0, 0), strip)
                layer.blit(picture, strip)
            world.blit(layer, (0, 0))
        elif self.indoor_silhouette() and not dark:
            # (Heaven: everyone a little darker, a faint rim of sunlight on them)
            layer = self.silhouette_layer
            view = self.camera.clip(layer.get_rect())
            layer.fill((0, 0, 0, 0), view)
            self.draw_characters(layer, show_player)
            part = layer.subsurface(view)
            Room.apply_silhouette(part, self.indoor_silhouette())
            world.blit(part, view.topleft)
        else:
            self.draw_characters(world, show_player)
        for enemy in self.enemies:
            enemy.draw_overhead(world)      # e.g. lightning bolts
        if self.ally is not None and self.slide is None:
            self.ally.draw_overhead(world, self.small_font)     # (The ally: their attacks, health and words)
        for leaving in self.departing_allies:
            leaving.draw_overhead(world, self.small_font)       # (Sent away: their parting words)
        self.draw_stuck_knives(world)       # (The Flowering Knife's)
        for enemy in self.enemies:
            enemy.draw_health_bar(world)
            self.draw_enemy_health_value(world, enemy)
            self.draw_enemy_statuses(world, enemy)

        if dark:
            # Everything so far (room, enemies, their health bars) is hidden
            # except near the player, at doorways, and around enemies that
            # just attacked. Warnings and shots glow, so they show on top.
            Lighting.draw_darkness(world, self.light_sources())
            self.draw_warnings_under_characters(world)
            self.coins.draw(world)          # Gold glints in the dark

        for shot in self.player_shots:
            if isinstance(shot, Weapons.SeekingShot):
                shot.draw_trail(world)      # (The Sunseeker Staff's streaks, under them)
        self.player_shots.draw(world)       # Shots stay bright: they glow
        for slash in self.slashes:
            slash.draw(world)               # (A blade's swing)
        self.draw_beam(world)               # (so does the Laser Rifle's laser)
        self.projectiles.draw(world)
        if self.trap is not None:
            self.trap.draw_overhead(world)  # e.g. its laser
        self.draw_enrage_rings(world)       # (A boss just enraged)
        self.room.draw_overlay(world, self.camera, self.room_edges)   # Sunset tint outdoors
        if getattr(self.biome, "sunset", 0) and not self.room.outdoor:     # (Heaven: a fainter one indoors too)
            world.blit(Room.sunset_gradient(self.camera.size, self.biome.sunset), self.camera.topleft)
        self.draw_laser_sight(world)        # (The Sniper Rifle's)
        self.draw_bolt_effects(world)       # Judgement Bolt's sight and beam
        self.draw_fireballs(world)          # Fireball's target, flight and blast
        self.draw_bombs(world)              # Debilitating Bomb's likewise
        self.draw_dark_night(world)         # Dark Night's range and marks, and its bursts
        self.draw_assassinate(world)        # Assassinate's marks
        self.draw_lightning(world)          # Lightning Bolt's path and bolt
        self.draw_frigid_wave(world)        # Frigid Wave's cone and wave
        self.draw_shinjumonjigiri(world)    # Shinjumonjigiri's cone, line and blades
        self.draw_maid_event(world)         # The Maid's circle of cutting lines
        self.draw_dimensional_warp(world)   # Dimensional Warp's target and swirls
        self.draw_room_overhead(world, show_player)     # Tall things: Lucian's columns, trees on cobbled walls
        self.draw_damage_numbers(world)     # Damage dealt to enemies
        self.texts.draw(world)              # "+XP", "+gold", "LEVEL UP!"

        if (show_player and self.cutscene is None and self.dialogue is None
                and self.player.channeling_skill not in AIMED_SKILLS):
            self.player.draw_aim_arrow(world)   # (Aimed skills show their own sight)
        if (self.player.has_skill(Insight.SKILL_ID) and show_player
                and self.cutscene is None and self.dialogue is None):
            # Scholar's Insights: what's beyond the doors the player is near
            Insight.draw_door_icons(world, self.dungeon, self.room, self.player.hitbox,
                                    pygame.time.get_ticks() / 1000)
        target = self.interact_target() if show_player else None
        if target is not None:
            Interact.draw_prompt(world, self.small_font, target)   # "[E] Talk"
        if self.show_hitboxes:
            self.player.draw_hitbox(world)
            for enemy in self.enemies:
                enemy.draw_hitbox(world)
        if show_player:
            self.player.draw_cooldown_bar(world)
            self.draw_heat_bar(world)
        return world

    def behind_minimap(self):
        """True while the player's sprite is under the minimap's corner of
        the screen (it fades faint then, so they can see themselves)."""
        if self.player is None or self.dungeon is None:
            return False
        area = pygame.Rect(ROOM_OFFSET, self.camera.size)
        on_screen = self.player.rect.move(ROOM_OFFSET[0] - self.camera.x, ROOM_OFFSET[1] - self.camera.y)
        box = Minimap.Minimap.box_rect(area).inflate(2 * Minimap.DIM_REACH, 2 * Minimap.DIM_REACH)
        return on_screen.colliderect(box)

    def minimap_hidden(self):
        """True while the minimap would get in the way: a fight (the doors
        locked on live enemies, or a boss's room), an active trap, or any
        cutscene or scene that freezes play."""
        if self.player is None or self.dungeon is None:
            return True
        trap = self.trap
        return (self.room_locked or self.boss is not None or self.boss_intro > 0
                or (trap is not None and trap.state not in ("idle", "done"))     # (Running: warming up too)
                or self.cutscene is not None or self.fall_scene is not None
                or self.true_defeat is not None or self.scourge_end is not None
                or self.guardian_end is not None or self.lucian_end is not None
                or self.ridico_end is not None or self.ridico_finale is not None
                or self.game_over)

    def draw_screen_overlays(self):
        """Everything drawn over the room on the screen: weather, the minimap
        (or full map), fades, the boss bar, dialogue and the shop, the side
        panel, the debug and pause menus, the loading screen fading out and
        the glitched double's crash, then the flip."""
        if self.rain is not None and not getattr(self.room, "shattered", False):   # (No weather in the void)
            if hasattr(self.rain, "scroll"):
                self.rain.scroll = self.camera.topleft     # (Kept to the world, not the screen)
            self.rain.draw(self.screen, pygame.Rect(ROOM_OFFSET, self.camera.size))
        if self.dungeon is not None:
            area = pygame.Rect(ROOM_OFFSET, self.camera.size)
            if self.map_open:
                biome = self.biome.name if self.biome is not None else "the dungeon"
                self.minimap.draw_full(self.screen, self.dungeon, self.dungeon.current_coord, area,
                                       f"{biome} - Floor {Biome.floor_label(Progression.depth)}")
            else:
                self.minimap.draw(self.screen, self.dungeon, self.dungeon.current_coord, area)
        self.draw_devourer_vignette()       # (His stance, round the screen's edges)
        self.draw_miasma()                  # (The Plague Doctor's miasma, thickening)
        self.draw_devourer_cracks()         # (Cracks across the screen as the Devourer comes)
        # Fading to (or from) white: the Devourer's coming and the room
        # shattering, the angel's ascension, the portal (and fading in after
        # it), a boss's own white (Sail's change at half health), and the
        # bosses' defeat and change scenes
        fade = max(self.devourer_scene["white"] if self.devourer_scene else 0.0,
                   self.shatter["white"] if self.shatter else 0.0,
                   self.cutscene["fade"] if self.cutscene else 0.0,
                   self.exit.get("fade", 0.0) if self.exit else 0.0, self.white_in,
                   getattr(self.boss, "screen_white", 0.0) if self.boss else 0.0,
                   self.true_defeat["white"] if self.true_defeat else 0.0,
                   self.scourge_end["white"] if self.scourge_end else 0.0,
                   self.lucian_end["white"] if self.lucian_end else 0.0,
                   self.ridico_end["white"] if self.ridico_end else 0.0,
                   self.ridico_finale["white"] if self.ridico_finale else 0.0,
                   self.guardian_end["white"] if self.guardian_end else 0.0)
        if fade > 0:
            white = pygame.Surface(self.camera.size)
            white.fill((255, 255, 255))
            white.set_alpha(round(255 * fade))
            self.screen.blit(white, ROOM_OFFSET)
        black = self.fall_scene["black"] if self.fall_scene else 0.0   # Leaping into the abyss
        if black > 0:
            dark = pygame.Surface(self.camera.size)
            dark.set_alpha(round(255 * black))
            self.screen.blit(dark, ROOM_OFFSET)
        self.draw_lucian_swipe()            # (Lucian's, Ridico's or the Plague Doctor's lead-in)
        self.draw_enrage_overlay()          # (A boss just enraged)
        if self.game_over:
            self.draw_game_over(self.screen)
        self.draw_boss_bar()
        self.draw_devourer_taunt()          # (Over the boss bar's top: his taunt)
        self.draw_boss_warning()
        if self.dialogue is not None:
            self.dialogue.draw(self.screen, pygame.Rect(ROOM_OFFSET, self.camera.size))
        if self.shop_ui is not None:
            self.shop_ui.draw(self.screen, pygame.Rect(ROOM_OFFSET, self.camera.size))
        self.draw_side_panel()
        if self.boon_menu is not None:
            self.draw_boon_menu()
        if self.weapon_menu is not None:
            self.draw_weapon_menu()
        if self.boss_menu is not None:
            self.draw_boss_menu()
        if self.biome_menu is not None:
            self.draw_biome_menu()
        if self.paused:
            self.draw_pause_menu()
        else:
            self.draw_panel_tooltip()
        if self.loading_cover is not None and self.loading_fade > 0:
            # Fading in from the loading screen (see load_floor)
            self.loading_cover.set_alpha(round(255 * self.loading_fade))
            self.screen.blit(self.loading_cover, (0, 0))
        self.draw_glitch_crash()
        pygame.display.flip()

    # --- Enraged ----------------------------------------------------------------- #
    @staticmethod
    def boss_stage(boss):
        """Which stage a boss's bar is at: 0 (red), 1 (purple: at or below
        half health, or its own BAR_LOW_HEALTH) or 2 (blue: at or below its
        BAR_FINAL_HEALTH, for a boss that has one)."""
        share = boss.health / boss.max_health
        final = getattr(boss, "BAR_FINAL_HEALTH", None)
        if final is not None and share <= final:
            return 2
        if share <= getattr(boss, "BAR_LOW_HEALTH", BOSS_BAR_LOW_HEALTH):
            return 1
        return 0

    def check_enrage(self):
        """Each frame: if the boss's bar has moved on to a further stage
        mid-fight, the enrage cue plays. (A boss is first watched from the
        stage it starts the fight at, so nothing plays for that.)"""
        boss = self.boss
        if boss is None or not boss.is_alive or self.boss_intro > 0:
            return
        stage = self.boss_stage(boss)
        if boss is not self.enrage_boss:
            self.enrage_boss, self.enrage_stage = boss, stage
            return
        if stage > self.enrage_stage:
            self.enrage_stage = stage
            self.start_enrage_cue(boss, stage)

    def start_enrage_cue(self, boss, stage):
        color = (BOSS_BAR_FILL, BOSS_BAR_FILL_LOW, BOSS_BAR_FILL_FINAL)[stage]
        self.enrage = {"t": 0.0, "color": color, "boss": boss}
        Sound.play("roar")
        print(f"{boss.BOSS_NAME} is enraged!")

    def update_enrage(self, dt):
        if self.enrage is not None:
            self.enrage["t"] += dt
            if self.enrage["t"] >= ENRAGE_TIME:
                self.enrage = None

    def enrage_shake(self):
        """How far the screen's shaken this frame by the enrage cue."""
        if self.enrage is None or self.enrage["t"] >= ENRAGE_SHAKE_TIME:
            return (0, 0)
        amount = ENRAGE_SHAKE * (1 - self.enrage["t"] / ENRAGE_SHAKE_TIME)
        return (round(random.uniform(-amount, amount)), round(random.uniform(-amount, amount)))

    def draw_enrage_rings(self, world):
        """Rings bursting out from the enraged boss, one after another."""
        cue = self.enrage
        if cue is None or not cue["boss"].alive():
            return
        center = cue["boss"].hitbox.center
        for i in range(ENRAGE_RINGS):
            t = cue["t"] - i * ENRAGE_RING_GAP
            if not 0 <= t < ENRAGE_RING_TIME:
                continue
            share = t / ENRAGE_RING_TIME
            radius = max(4, round(ENRAGE_RING_RADIUS * (1 - (1 - share) ** 2)))
            fade = 1 - share
            ring = pygame.Surface((radius * 2 + 12, radius * 2 + 12), pygame.SRCALPHA)
            middle = (radius + 6, radius + 6)
            pygame.draw.circle(ring, (*cue["color"], round(90 * fade)), middle, radius, 12)
            pygame.draw.circle(ring, (255, 255, 255, round(220 * fade)), middle, radius, 3)
            world.blit(ring, ring.get_rect(center=center))

    def draw_enrage_overlay(self):
        """Over the room's view: its edges glowing in the cue's color,
        pulsing, and "ENRAGED" popping in above the boss bar, then fading."""
        cue = self.enrage
        if cue is None:
            return
        t, color = cue["t"], cue["color"]
        share = t / ENRAGE_TIME
        area = pygame.Rect(ROOM_OFFSET, (ROOM_WIDTH, ROOM_HEIGHT))
        pulse = 0.5 + 0.5 * math.cos(share * ENRAGE_PULSES * 2 * math.pi)
        strength = (1 - share) * (0.45 + 0.55 * pulse)
        glow = self._enrage_glow(color)
        glow.set_alpha(round(255 * strength))
        self.screen.blit(glow, area)
        # The word: popping in big, settling, then fading out
        grow = min(1.0, t / 0.18)
        scale = 1.6 - 0.6 * (grow * (2 - grow))
        alpha = 1.0 if share < 0.6 else max(0.0, 1 - (share - 0.6) / 0.4)
        label = getattr(cue["boss"], "enrage_label", ENRAGE_TEXT)     # (Sakuya's rematch: "FRENZIED")
        text = self.enrage_font.render(label, True, color)
        outline = self.enrage_font.render(label, True, (20, 10, 20))
        word = pygame.Surface((text.get_width() + 6, text.get_height() + 6), pygame.SRCALPHA)
        for dx, dy in ((0, 3), (6, 3), (3, 0), (3, 6), (0, 0), (6, 6), (0, 6), (6, 0)):
            word.blit(outline, (dx, dy))
        word.blit(text, (3, 3))
        word = pygame.transform.smoothscale_by(word, scale)
        word.set_alpha(round(255 * alpha))
        bar, _, name_rect = self.boss_bar_layout()
        self.screen.blit(word, word.get_rect(midbottom=(bar.centerx, name_rect.top - 10)))

    _glow_cache = {}

    def _enrage_glow(self, color):
        """The view-sized glow for the enrage cue: `color` strongest at the
        edges, fading to nothing ENRAGE_GLOW_DEPTH in (cached per color)."""
        if color not in self._glow_cache:
            glow = pygame.Surface((ROOM_WIDTH, ROOM_HEIGHT), pygame.SRCALPHA)
            for i in range(ENRAGE_GLOW_DEPTH):
                alpha = round(170 * (1 - i / ENRAGE_GLOW_DEPTH) ** 2)
                pygame.draw.rect(glow, (*color, alpha),
                                 (i, i, ROOM_WIDTH - 2 * i, ROOM_HEIGHT - 2 * i), 1)
            self._glow_cache[color] = glow
        return self._glow_cache[color]

    def update_bar_trail(self, dt):
        """The boss bar's white damage section: it reaches back to where the
        boss's health was before the hits it's taking; every hit holds it
        there BAR_TRAIL_DELAY longer, and once that's run out it empties
        toward the health left."""
        boss = self.boss
        if boss is None or not boss.is_alive:
            return
        share = boss.health / boss.max_health
        if boss is not self.bar_boss or self.boss_intro > 0:
            # A new boss (or its bar still filling in): nothing to show yet
            self.bar_boss, self.bar_trail, self.bar_health = boss, share, share
            self.bar_wait = 0.0
            return
        if share < self.bar_health:
            self.bar_wait = BAR_TRAIL_DELAY             # Hit: hold the section a while longer
        self.bar_health = share
        if share >= self.bar_trail:
            self.bar_trail = share                      # (Healed: no section)
            return
        if self.bar_wait > 0:
            self.bar_wait -= dt
            return
        self.bar_trail = max(share, self.bar_trail - BAR_TRAIL_DRAIN * dt)

    def draw_boss_bar(self):
        """A boss's name and health bar along the bottom of the screen. During
        the intro the bar fills up as the warning plays. It's gone once the
        boss is defeated (e.g. while the angel falls into the vortex)."""
        boss = self.boss
        if boss is None or not boss.is_alive:
            return
        if (self.guardian_end is not None or self.ridico_end is not None
                or getattr(boss, "state", None) in ("appear", "await")
                or (isinstance(boss, Enemy.RidicoBoss) and not boss.fighting
                    and self.boss_intro <= 0)):
            return                          # (Between the Guardian and Ceraphina, or Ridico's forms)
        # (Faded, for a boss that wants it: Sakuya's wall barrage, its knives along the bottom)
        alpha = getattr(boss, "bar_alpha", 1.0)
        surface = self.screen if alpha >= 1 else pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        fraction = boss.health / boss.max_health
        if self.boss_intro > 0:
            fraction *= 1 - self.boss_intro / BOSS_INTRO_TIME
        bar, name, name_rect = self.boss_bar_layout()
        backing = bar.union(name_rect).inflate(24, 18)
        shade = pygame.Surface(backing.size, pygame.SRCALPHA)
        shade.fill((0, 0, 0, 140))
        surface.blit(shade, backing)
        if self.boss_intro <= 0:
            # (During the intro the WARNING banner carries the name down here)
            surface.blit(name, name_rect)
        pygame.draw.rect(surface, BOSS_BAR_BG, bar)
        fill = bar.copy()
        fill.width = round(bar.width * fraction)
        if fill.width > 0:
            # Red, turning purple once the boss is down to half health (or
            # its own BAR_LOW_HEALTH), and blue at its BAR_FINAL_HEALTH;
            # flashing white as it turns (the enrage cue)
            color = (BOSS_BAR_FILL, BOSS_BAR_FILL_LOW, BOSS_BAR_FILL_FINAL)[self.boss_stage(boss)]
            if self.enrage is not None and self.enrage["t"] < ENRAGE_BAR_FLASH:
                flash = 1 - self.enrage["t"] / ENRAGE_BAR_FLASH
                color = [round(c + (255 - c) * flash) for c in color]
            pygame.draw.rect(surface, color, fill)
        if self.boss_intro <= 0 and boss is self.bar_boss and self.bar_trail > fraction:
            # The health just lost, in white, until it empties out (update_bar_trail)
            lost = pygame.Rect(bar.left + fill.width, bar.top,
                               round(bar.width * self.bar_trail) - fill.width, bar.height)
            if lost.width > 0:
                pygame.draw.rect(surface, BAR_TRAIL_COLOR, lost)
        pygame.draw.rect(surface, HEALTH_BAR_BORDER, bar, width=2)
        if self.player.has_skill("awareness") and self.boss_intro <= 0:
            # Awareness: a boss's health is always shown
            self.blit_outlined(surface, self.small_font, self.health_text(boss), bar.center)
        if surface is not self.screen:
            surface.set_alpha(round(255 * alpha))
            self.screen.blit(surface, (0, 0))

    def boss_bar_layout(self):
        """Where the boss bar goes: (bar Rect, name Surface, name Rect)."""
        bar = pygame.Rect((0, 0), BOSS_BAR_SIZE)
        bar.midbottom = (ROOM_OFFSET[0] + ROOM_WIDTH // 2, SCREEN_HEIGHT - 22)
        name = self.font.render(self.boss.BOSS_NAME, True, BOSS_NAME_COLOR)
        return bar, name, name.get_rect(bottomleft=(bar.left, bar.top - 6))

    @staticmethod
    def load_warning_sprites():
        """{letter: Surface} for the WARNING banner, plus "bar". Empty if
        any are missing (the banner is then skipped)."""
        sprites = {}
        try:
            for key in set(WARNING_WORD.lower()) | {"bar"}:
                image = pygame.image.load(Assets.sprite(f"warning_{key}.png")).convert_alpha()
                sprites[key] = pygame.transform.scale_by(image, WARNING_SCALE)
        except (pygame.error, FileNotFoundError) as error:
            print(f"Warning banner sprites missing: {error}")
            return {}
        return sprites

    def draw_boss_warning(self):
        """The WARNING banner over the room during a boss intro (see the
        WARNING_* settings for its timeline)."""
        if self.boss is None or self.boss_intro <= 0 or not self.warning_sprites:
            return
        t = BOSS_INTRO_TIME - self.boss_intro           # Seconds into the intro
        outro_start = BOSS_INTRO_TIME - WARNING_OUTRO
        sprites = self.warning_sprites
        letters = [sprites[ch.lower()] for ch in WARNING_WORD]
        gap = WARNING_LETTER_GAP * WARNING_SCALE
        word_width = sum(l.get_width() for l in letters) + gap * (len(letters) - 1)
        center_x = ROOM_OFFSET[0] + ROOM_WIDTH // 2
        top = WARNING_CENTER_Y - letters[0].get_height() // 2
        count = len(letters)

        # Letters: in left to right, and out left to right
        x = center_x - word_width // 2
        for i, letter in enumerate(letters):
            fade_in = (t - i * WARNING_LETTER_STAGGER) / WARNING_FADE
            fade_out = (t - outro_start - i * WARNING_OUT_STAGGER) / WARNING_FADE
            alpha = max(0.0, min(1.0, fade_in)) * (1 - max(0.0, min(1.0, fade_out)))
            if alpha > 0:
                image = letter.copy()
                image.set_alpha(round(255 * alpha))
                self.screen.blit(image, (x, top))
            x += letter.get_width() + gap

        # Bar: grows out from the middle to both ends, later shrinks back
        grow = (t - WARNING_BAR_START) / WARNING_BAR_TIME
        shrink = (t - outro_start) / (WARNING_OUTRO * 0.85)
        spread = max(0.0, min(1.0, grow)) * (1 - max(0.0, min(1.0, shrink)))
        bar_top = top + letters[0].get_height() + WARNING_BAR_GAP * WARNING_SCALE
        bar_image = sprites["bar"]
        width = round(word_width * spread)
        if width > 0:
            stretched = pygame.transform.scale(bar_image, (width, bar_image.get_height()))
            self.screen.blit(stretched, stretched.get_rect(midtop=(center_x, bar_top)))

        # The name: fades in under the full bar, then glides down to its
        # place above the health bar (shrinking to its normal size)
        name_from = WARNING_BAR_START + WARNING_BAR_TIME
        if t < name_from:
            return
        _, name, home = self.boss_bar_layout()
        move = max(0.0, min(1.0, (t - outro_start) / WARNING_OUTRO))
        move = move * move * (3 - 2 * move)                     # Ease in and out
        scale = WARNING_NAME_SCALE + (1 - WARNING_NAME_SCALE) * move
        image = pygame.transform.smoothscale_by(name, scale)
        start = pygame.math.Vector2(center_x, bar_top + bar_image.get_height()
                                    + 14 + image.get_height() / 2)
        end = pygame.math.Vector2(home.center)
        where = start + (end - start) * move
        image.set_alpha(round(255 * max(0.0, min(1.0, (t - name_from) / WARNING_NAME_FADE))))
        self.screen.blit(image, image.get_rect(center=(round(where.x), round(where.y))))

    def draw_warnings_under_characters(self, world):
        """Draw enemies' ground warnings on top of the darkness (so they're
        always visible) but with every character's shape cut out of them, so
        the warning still looks like it's on the floor underneath."""
        warners = [e for e in self.enemies if e.has_ground_effect()]
        if not warners:
            return
        layer = self.warning_layer
        layer.fill((0, 0, 0, 0))
        for enemy in warners:
            enemy.draw_ground(layer)
        characters = list(self.enemies)
        if not self.game_over:
            characters.append(self.player)
        for sprite in characters:
            # White everywhere except the sprite's shape, which is see-through;
            # multiplying by it clears the warning where the sprite stands.
            cutout = pygame.mask.from_surface(sprite.image).to_surface(
                setcolor=(255, 255, 255, 0), unsetcolor=(255, 255, 255, 255))
            layer.blit(cutout, sprite.rect, special_flags=pygame.BLEND_RGBA_MULT)
        world.blit(layer, (0, 0))

    def light_sources(self):
        """(center, radius) of every light in a dark room."""
        vision = getattr(self.boss, "vision_scale", 1.0) if self.boss is not None else 1.0  # (The Cursed Soul's)
        lights = [(self.player.hitbox.center, Lighting.PLAYER_LIGHT_RADIUS * vision)]
        lights += self.room.light_spots(pygame.time.get_ticks() / 1000)   # e.g. glowing mushrooms
        lights += [(door.center, Lighting.DOOR_LIGHT_RADIUS)
                   for door in self.room.door_rects.values()]
        lights += [(enemy.hitbox.center, enemy.light_radius)
                   for enemy in self.enemies if enemy.light_radius > 0]
        return lights

    def draw_room_overhead(self, world, show_player=True):
        """The room's tall parts (Room.overhead: Lucian's columns, the trees
        standing on cobbled walls), drawn by depth: each covers whatever's
        behind it (further up the screen than its base: feet, or a shot's
        middle, above the bottom of its footprint), and whatever's in front
        of it is drawn back over it, so someone standing just below a column
        isn't hidden by it."""
        room = self.room
        if not room.overhead:
            return
        room.draw_overhead(world)
        # Everything that can stand (or fly) in front of a column, and the
        # height on the floor it's at
        things = [(enemy, getattr(enemy, "floor_bottom", enemy.hitbox.bottom)) for enemy in self.enemies]
        things += [(npc, npc.hitbox.bottom) for npc in self.npcs]
        if show_player and not self.game_over:
            things += [(sprite, sprite.hitbox.bottom) for sprite in self.all_sprites]
        things += [(shot, shot.pos.y) for group in (self.projectiles, self.player_shots)
                   for shot in group]
        things.sort(key=lambda pair: pair[1])       # Further back first
        clip = world.get_clip()
        for image, spot in room.overhead:
            column = pygame.Rect(spot, image.get_size())
            base = column.bottom                    # The bottom of its footprint
            world.set_clip(column)
            for thing, floor_y in things:
                if floor_y >= base and thing.rect.colliderect(column):
                    world.blit(thing.image, thing.rect)
        world.set_clip(clip)

    def draw_characters(self, surface, show_player=True):
        self.enemies.draw(surface)
        # NPCs further up the screen than the player are drawn behind them,
        # the rest in front; and among themselves, further up first (so the
        # Gambler stands behind his table, not on it)
        shown_ally = self.ally is not None and not self.ally.gone and self.slide is None    # (Mid-slide: drawn crossing)
        leaving = [a for a in self.departing_allies if not a.gone]
        npcs = sorted(list(self.npcs) + ([self.ally] if shown_ally else []) + leaving,
                      key=lambda n: n.hitbox.bottom)      # (The ally, and any leaving, among them)
        behind = [n for n in npcs if n.hitbox.bottom <= self.player.hitbox.bottom]
        for npc in behind:
            surface.blit(npc.image, npc.rect)
        if show_player and not self.game_over:
            self.all_sprites.draw(surface)
        for npc in npcs:
            if npc not in behind:
                surface.blit(npc.image, npc.rect)

    def draw_side_panel(self):
        """The panel on the left of the window: health (with any shield or
        Miasmic share), level, XP and gold, the weapon, statuses, the Active
        Skills and the consumables."""
        panel = pygame.Rect(0, 0, PANEL_WIDTH, SCREEN_HEIGHT)
        pygame.draw.rect(self.screen, PANEL_BG, panel)
        self.panel_boxes = []           # (Rect, kind, id): filled in as hoverable things are drawn
        pygame.draw.line(self.screen, PANEL_BORDER,
                         (panel.right - 1, panel.top),
                         (panel.right - 1, panel.bottom), 2)
        left = panel.left + PANEL_PADDING

        label = self.font.render("HEALTH", True, PANEL_LABEL)
        label_rect = label.get_rect(topleft=(left, panel.top + PANEL_PADDING))
        self.screen.blit(label, label_rect)

        bar = pygame.Rect((0, 0), HEALTH_BAR_SIZE)
        bar.topleft = (left, label_rect.bottom + 8)
        pygame.draw.rect(self.screen, HEALTH_BAR_BG, bar)

        player = self.player
        fraction = player.health / player.max_health
        color = next(c for threshold, c in HEALTH_COLORS if fraction >= threshold)
        fill = bar.copy()
        fill.width = round(bar.width * fraction)
        if fill.width > 0:
            pygame.draw.rect(self.screen, color, fill)
        if player.miasmic:
            # Miasmic: the share of the bar out of reach, grayed and hatched
            blocked = bar.copy()
            blocked.left = bar.left + round(bar.width * player.health_cap / player.max_health)
            blocked.width = bar.right - blocked.left
            if blocked.width > 0:
                pygame.draw.rect(self.screen, MIASMIC_BAR, blocked)
                clip = self.screen.get_clip()
                self.screen.set_clip(blocked)
                for x in range(blocked.left - blocked.height, blocked.right, 6):
                    pygame.draw.line(self.screen, MIASMIC_HATCH, (x, blocked.bottom), (x + blocked.height, blocked.top), 2)
                self.screen.set_clip(clip)
                pygame.draw.line(self.screen, (40, 40, 48), blocked.topleft, blocked.bottomleft, 2)
        if player.shield > 0:
            # Angelic Armor's shield: a gray bar laid over the health bar from
            # the left, as long as the shield is (on max health's scale)
            cover = bar.copy()
            cover.width = max(2, round(bar.width * min(1.0, player.shield / player.max_health)))
            overlay = pygame.Surface(cover.size, pygame.SRCALPHA)
            overlay.fill(SHIELD_BAR)
            self.screen.blit(overlay, cover)
            pygame.draw.line(self.screen, SHIELD_BAR_EDGE, (cover.right - 1, cover.top),
                             (cover.right - 1, cover.bottom - 1), 2)
        pygame.draw.rect(self.screen, HEALTH_BAR_BORDER, bar, width=2)

        shown = math.ceil(player.health) if player.health > 0 else 0     # (Whole numbers only, always)
        numbers = self.font.render(
            f"{shown} / {player.health_cap}" if player.miasmic
            else f"{shown} / {math.ceil(player.max_health)}", True, PANEL_TEXT)
        numbers_rect = numbers.get_rect(topleft=(left, bar.bottom + 8))
        self.screen.blit(numbers, numbers_rect)
        if player.shield > 0:
            shield_text = self.font.render(f"+{player.shield}", True, SHIELD_TEXT)
            self.screen.blit(shield_text, shield_text.get_rect(midleft=(numbers_rect.right + 8,
                                                                         numbers_rect.centery)))

        y = self.draw_progress(left, numbers_rect.bottom + SECTION_GAP)
        y = self.draw_weapon(left, y + SECTION_GAP)
        self.draw_statuses(left, y + SECTION_GAP)
        self.draw_active_skills(panel)
        self.draw_consumables(panel)

    def use_active_skill(self, slot):
        """Number key `slot` was pressed: use that Active Skill if it's ready."""
        slots = self.player.active_skill_slots()
        result = self.player.use_active_skill(slot, self)
        if result is None:
            return
        if result == "":
            Sound.play("menu_select")               # A channel started
            return
        self.show_active_result(slots[slot - 1][1], result)

    def show_active_result(self, skill, result):
        """An Active Skill took effect: its sound and a floating line of text."""
        Sound.play(skill.active.sound)              # Each skill has its own
        if result:
            self.texts.add(Pickups.FloatingText(
                result, (self.player.pos.x, self.player.rect.top - 10), ACTIVE_TEXT_COLOR))

    def pulse_radius(self, pulse):
        """How far a pulse's ring is from its center right now."""
        center, left, color, inward, destroys = pulse
        progress = 1 - max(0.0, left) / PULSE_TIME
        spread = 1 - progress if inward else progress
        return SkillTree.PULSE_RADIUS_TILES * Room.TILE_SIZE * spread

    def destroy_bullets(self, pulse):
        """Destructive Pulse: every destroyable enemy bullet the ring has
        passed over so far is destroyed. A ring spreading out has covered
        everything inside it; one closing in (Dark), everything between it
        and the edge."""
        center = pulse[0]
        ring = self.pulse_radius(pulse)
        edge = SkillTree.PULSE_RADIUS_TILES * Room.TILE_SIZE
        for shot in list(self.projectiles):
            if not getattr(shot, "destroyable", False):
                continue
            distance = shot.pos.distance_to(center)
            reach = getattr(shot, "radius", 6)
            covered = (ring - reach <= distance <= edge + reach) if pulse[3] else (distance <= ring + reach)
            if covered:
                self.pops.append([pygame.math.Vector2(shot.pos), pulse[2], POP_TIME])
                shot.kill()

    def skill_damage_factor(self, enemy, from_stealth=False):
        """Extra damage an Active Skill does to `enemy`: Magic Boons',
        Malediction's bonus if it's inside the aura, Aura of Strategy's
        while no enemy is, and Stealth Strike's while invisible (or if
        `from_stealth`: the skill's use ended Vanish, Player.mark_stealth_cast).
        (Purging Prayer is for normal attacks only.)"""
        player = self.player
        factor = Boons.magic_factor(player)
        if player.has_skill("malediction") and player.in_aura(enemy.hitbox.center):
            factor *= 1 + SkillTree.MALEDICTION_DAMAGE
        if player.strategy_active:
            factor *= 1 + SkillTree.AURA_OF_STRATEGY_DAMAGE     # Aura of Strategy
        factor *= player.skill_damage_bonus_factor()        # Skill Counter, Intense Focus (Warrior)
        factor *= player.enfeebled_factor                   # Enfeebled (the Plague Doctor's)
        if player.has_skill("prey_on_the_weak") and enemy.has_ailment:
            factor *= 1 + SkillTree.PREY_ON_THE_WEAK_DAMAGE  # Prey on the Weak (Thief)
        factor *= 1 + player.stealth_skill_bonus(from_stealth)     # Stealth Strike (Thief)
        return factor

    def sanctified_pulse(self):
        """Sanctified Pulse goes off: every enemy within its radius takes
        damage and is pulled in (Dark Vestments) or shoved away (Light)."""
        player = self.player
        center = pygame.math.Vector2(player.hitbox.center)
        radius = SkillTree.PULSE_RADIUS_TILES * Room.TILE_SIZE
        pull = player.vestments_path == "dark_vestments"
        damage = SkillTree.PULSE_DAMAGE
        if player.has_skill("empowered_pulse"):
            damage *= SkillTree.EMPOWERED_PULSE_DAMAGE
        stagger = player.has_skill("staggering_pulse")
        hit = 0
        for enemy in list(self.enemies):
            offset = pygame.math.Vector2(enemy.hitbox.center) - center
            if not enemy.targetable or offset.length() > radius:
                continue
            away = offset.normalize() if offset.length_squared() else pygame.math.Vector2(0, -1)
            direction = -away if pull else away
            hit += 1
            # Dark's pull does all the moving (the hit itself doesn't knock back)
            amount = round(damage * self.skill_damage_factor(enemy))
            if enemy.take_damage(amount, None if pull else direction):
                self.on_enemy_killed(enemy)
                continue
            if stagger:
                enemy.set_stunned(SkillTree.STAGGER_TIME)      # Bosses shrug it off
            if enemy.ignores_knockback():
                continue                # Immovable (the Angel, the Sea), or braced mid-attack
            if pull:
                # Strong enough to slide it from where it is to about
                # PULSE_PULL_STOP_TILES from the player: farther ones are
                # pulled harder. Knockback resistance cuts it like any push.
                travel = max(0.0, offset.length() - SkillTree.PULSE_PULL_STOP_TILES * Room.TILE_SIZE)
                speed = travel * Enemy.KNOCKBACK_DECAY
            else:
                speed = SkillTree.PULSE_FORCE
            enemy.knockback += direction * speed * (1 - enemy.KNOCKBACK_RESIST)
        color = PULSE_COLORS.get(player.vestments_path, (255, 255, 255))
        # Dark's ring closes in from the edge (it pulls); Light's spreads out
        pulse = [center, PULSE_TIME, color, pull, player.has_skill("destructive_pulse")]
        self.pulses.append(pulse)
        if pulse[4]:
            self.destroy_bullets(pulse)     # Whatever's under it the moment it goes off
        return f"Pulse ({hit} hit)" if hit else "Pulse"

    def bolt_line(self):
        """Judgement Bolt's path: (start, end) from the player along their
        aim, stopping at the first wall (it crosses open air and holes)."""
        start = pygame.math.Vector2(self.player.sprite_center)
        far = start + self.player.aim * 4000
        line = self.room.rect.clipline(start, far)
        end = pygame.math.Vector2(line[1]) if line else far
        for wall in self.room.wall_rects:
            hit = wall.clipline(start, end)
            if hit and start.distance_to(hit[0]) < start.distance_to(end):
                end = pygame.math.Vector2(hit[0])
        return start, end

    def laser_sight_line(self):
        """The Sniper Rifle's laser sight: (start, end) from its muzzle (the
        aim arrow) along the aim, to the first enemy or wall in the way."""
        player = self.player
        start = player.sprite_center + player.aim * Player.AIM_ORBIT_RADIUS
        _, end = self.bolt_line()
        for enemy in self.enemies:
            if not enemy.targetable:
                continue
            hit = enemy.hitbox.clipline(start, end)
            if hit and start.distance_to(hit[0]) < start.distance_to(end):
                end = pygame.math.Vector2(hit[0])
        return start, end

    def draw_laser_sight(self, world):
        """While the Sniper Rifle's in hand: a thin red line from its muzzle
        to what it's aimed at, with a dot where it lands (as Judgement
        Bolt's sight, without the dimming)."""
        player = self.player
        if (not getattr(player.weapon, "laser_sight", False) or not player.is_alive or self.game_over
                or self.cutscene is not None or self.dialogue is not None):
            return
        start, end = self.laser_sight_line()
        if start.distance_to(end) < 2:
            return
        pygame.draw.line(world, BOLT_SIGHT_COLOR, start, end, 1)
        pygame.draw.circle(world, BOLT_SIGHT_COLOR, end, 3)

    def flash_line(self):
        """Flash Step's line of sight: (start, end) from the player along
        their aim, SkillTree.FLASH_STEP_RANGE_TILES long (further with Long
        Dash Boons, as a dash), or to the first wall before that."""
        start, end = self.bolt_line()
        reach = SkillTree.FLASH_STEP_RANGE_TILES * Room.TILE_SIZE * Boons.dash_range_factor(self.player)
        if start.distance_to(end) > reach:
            end = start + (end - start).normalize() * reach
        return start, end

    def fire_flash_step(self):
        """The armed Flash Step: dash along its line (Player.start_flash)."""
        player = self.player
        start, end = self.flash_line()
        player.armed_skill = None
        if player.flash_free:
            player.flash_free = False           # Combo Step: no charge spent
            player.skill_used()
        else:
            player.start_cooldown("flash_step")
        self.fire_held_back = True              # The click doesn't also attack
        if player.aim.length_squared() > 0:
            player.start_flash(player.aim.normalize(), start.distance_to(end), self.enemies)
        Sound.play("dash")

    def flash_step_slash(self):
        """Flash Step's dash ran into an enemy: a slash the way it was going
        (SkillTree.FLASH_STEP_SLASH: a little wider than a Longsword's),
        dealing FLASH_STEP_DAMAGE. It's a melee attack (melee bonuses count,
        and it cuts bullets out of the air: update_slashes) and skill damage
        (skill_damage_factor, per enemy)."""
        player = self.player
        player.flash_slash_pending = False
        if player.flash is None:
            return
        aim = player.flash["dir"]
        spec = FLASH_STEP_WEAPON.melee
        spec = dict(spec, reach=spec["reach"] * Boons.reach_factor(player),
                    arc=spec["arc"] * Boons.sweep_factor(player))
        damage = FLASH_STEP_WEAPON.damage * player.damage_multiplier_for(FLASH_STEP_WEAPON)
        if player.flash.get("dodged") and player.has_skill("through_the_fire_and_flames"):
            damage *= 1 + SkillTree.FIRE_AND_FLAMES_DAMAGE    # Its dash dodged an attack
            self.texts.add(Pickups.FloatingText("Through the Fire!", (player.pos.x, player.rect.top - 10),
                                                (255, 170, 70), lifetime=1.0))
        slash = Weapons.Slash(player.sprite_center, aim, spec, damage, 1)
        slash.skill = True
        slash.flash = True                      # (Flash Step's: for Kill Streak)
        self.slashes.append(slash)
        Sound.play("sword_slash")

    def update_parry_and_focus(self):
        """Ultimate Parry's riposte strikes the enemy whose hit was parried
        (Player.try_parry); and Final or Endless Focus going off says so."""
        player = self.player
        if player.parry_reflect is not None:
            enemy, damage = player.parry_reflect
            player.parry_reflect = None
            Sound.play("sword_slash")
            Sound.play("impact")
            self.texts.add(Pickups.FloatingText("Parried!", (player.pos.x, player.rect.top - 10),
                                                (150, 210, 255), lifetime=1.0))
            if enemy.is_alive and enemy.alive():
                away = pygame.math.Vector2(enemy.hitbox.center) - pygame.math.Vector2(player.hitbox.center)
                self.pops.append([pygame.math.Vector2(enemy.hitbox.center), (150, 210, 255), POP_TIME])
                if enemy.take_damage(damage, away if away.length_squared() else None):
                    self.on_enemy_killed(enemy)
        if player.focus_text:
            self.texts.add(Pickups.FloatingText(player.focus_text, (player.pos.x, player.rect.top - 26),
                                                (240, 110, 90), lifetime=1.4))
            if player.focus_text.startswith("Final"):
                Sound.play("skill_unlock")
            player.focus_text = None

    # --- The Maid's room (Sakuya) ----------------------------------------------- #
    def start_maid_event(self, npc):
        """She's been told to cut loose: she blinks away, the doors lock, and
        a moment later her circle of cutting lines sweeps the room (see
        update_maid_event). Returns None (the dialogue's over)."""
        npc.vanish = 0.0
        self.room.maid_started = True
        self.maid_event = {"phase": "vanish", "t": 0.0, "npc": npc, "lines": [], "boss": None}
        Sound.stop_music()                  # (Silence, till Night of Nights)
        Sound.play("lucian_teleport")
        return None

    def maid_lines(self):
        """MAID_LINE_COUNT cutting lines, wall to wall, sweeping round the
        room from a random angle: each a chord at the next angle, at a
        distance from the middle that keeps changing (so they cover it all)."""
        inner = self.room.rect.inflate(-2 * Room.TILE_SIZE, -2 * Room.TILE_SIZE)
        middle = pygame.math.Vector2(inner.center)
        reach = 0.42 * max(inner.width, inner.height)
        start = random.uniform(0, 360)
        lines = []
        for i in range(MAID_LINE_COUNT):
            angle = start + 360 * i / MAID_LINE_COUNT
            normal = pygame.math.Vector2(1, 0).rotate(angle)
            through = middle + normal * (reach * ((i * 0.618) % 1.0))
            along = normal.rotate(90) * 3000
            clipped = inner.clipline(through - along, through + along)
            if not clipped:
                continue
            a, b = (pygame.math.Vector2(p) for p in clipped)
            lines.append({"start": a, "end": b, "appear": i * MAID_LINE_GAP,
                          "cut": None, "done": False, "flash": 0.0})
        last = lines[-1]["appear"] if lines else 0.0
        for i, line in enumerate(lines):
            line["cut"] = last + MAID_LINE_WAIT + i * MAID_CUT_GAP
        return lines

    def update_maid_event(self, dt):
        """The Maid's test: vanish, a pause, the lines, the cuts, her return
        (and her words), then her dash back and the boss intro."""
        event = self.maid_event
        if event is None:
            return
        event["t"] += dt
        phase, t = event["phase"], event["t"]
        player = self.player
        if phase == "vanish":
            if event["npc"].gone:
                event["npc"].kill()
                event["phase"], event["t"] = "wait", 0.0
        elif phase == "wait":
            if t >= MAID_PAUSE:
                event["lines"] = self.maid_lines()
                event["phase"], event["t"] = "lines", 0.0
                Sound.play("beam_charge")
        elif phase == "lines":
            for i, line in enumerate(event["lines"]):
                if line["done"]:
                    line["flash"] += dt
                    continue
                if t >= line["cut"]:
                    line["done"] = True
                    self.maid_cut(line)
                    if i % 3 == 0:
                        Sound.play("sword_slash")
            if all(l["done"] and l["flash"] >= MAID_CUT_FLASH for l in event["lines"]):
                event["lines"] = []
                event["phase"], event["t"] = "return", 0.0
                boss = Enemy.SakuyaBoss(self.room.maid_spot, self.room, player, self.projectiles,
                                        self.enemies)
                event["boss"] = boss
                boss.player_shots = self.player_shots   # (Her cut destroys them too)
                Sound.play("lucian_teleport")
        elif phase == "return":
            if event["boss"].appeared:
                boss = event["boss"]
                boss.state = "wait"
                event["phase"] = "talk"
                portrait = SpecialRooms.SakuyaNPC.frame()
                self.open_dialogue(Dialogue.Dialogue(
                    SpecialRooms.SakuyaNPC.NAME, MAID_RETURN_PAGES, portrait=portrait,
                    on_close=lambda _: self.maid_dash(boss)))
        elif phase == "defeat_out":
            if event["npc"].gone:                  # Back in, in the middle of the room
                event["npc"].kill()
                npc = SpecialRooms.SakuyaNPC(self.room.npc_spot, self.room, self.npcs)
                npc.solid, npc.game, npc.appear = False, self, 0.0
                event["npc"], event["phase"], event["t"] = npc, "defeat_in", 0.0
                Sound.play("lucian_teleport")
        elif phase == "defeat_in":
            npc = event["npc"]
            if npc.appeared and t >= npc.VANISH_TIME + 0.3:
                event["phase"] = "defeat_talk"
                pages = MAID_REMATCH_DEFEAT_PAGES if event.get("rematch") else MAID_DEFEAT_PAGES
                self.open_dialogue(Dialogue.Dialogue(
                    SpecialRooms.SakuyaNPC.NAME_BEATEN, pages, portrait=npc.portrait(),
                    on_close=lambda _: self.maid_reward(npc)))
        elif phase == "defeat_leave":
            if event["npc"].gone:
                event["npc"].kill()
                self.maid_event = None              # (The doors unlock)
        elif phase == "dash":
            boss = event["boss"]
            if boss.state == "ready":
                self.maid_event = None
                boss.state = "intro"
                self.start_miniboss(opponent=boss, kind="sakuya_rematch" if boss.rematch else "sakuya")

    def start_maid_defeat(self, boss):
        """She's beaten: her knives drop, she blinks away from where she
        fell, and back in in the middle of the room to talk (see
        update_maid_event)."""
        self.projectiles.empty()
        self.player.sakuya_beaten += 1
        npc = SpecialRooms.SakuyaNPC(boss.hitbox.midbottom, self.room, self.npcs)
        npc.solid, npc.game, npc.vanish = False, self, 0.0
        self.maid_event = {"phase": "defeat_out", "t": 0.0, "npc": npc, "lines": [], "boss": None,
                           "rematch": boss.rematch}
        Sound.play("lucian_teleport")

    def maid_reward(self, npc):
        """Her thanks: the Flowering Knife, set down in front of her (after
        a rematch, the one they carry made the Knife of Knives, in its slot);
        then she blinks away, back to her cleaning."""
        player = self.player
        if self.maid_event is not None and self.maid_event.get("rematch"):
            self.upgrade_maid_knife(npc)
            npc.vanish = 0.0
            self.maid_event["phase"], self.maid_event["t"] = "defeat_leave", 0.0
            Sound.play("lucian_teleport")
            return None
        weapon = Weapons.get(MAID_REWARD)
        avoid = ([player.hitbox.inflate(2 * REWARD_CLEARANCE, 2 * REWARD_CLEARANCE), npc.hitbox.inflate(10, 10)]
                 + [o.hitbox.inflate(10, 10) for o in self.objects if hasattr(o, "hitbox")])
        mouth = pygame.math.Vector2(npc.hitbox.centerx, npc.hitbox.bottom + Room.TILE_SIZE)
        tile = self.room.tile_near(mouth, avoid, margin=0)
        spot = Room.tile_rect(*tile).center if tile is not None else tuple(mouth)
        self.objects.add(Pickups.WeaponPickup(spot, weapon, hop_from=npc.hitbox.center))
        Sound.play("skill_unlock")
        print(f"Sakuya gave the {weapon.name}.")
        npc.vanish = 0.0
        if self.maid_event is not None:
            self.maid_event["phase"], self.maid_event["t"] = "defeat_leave", 0.0
        Sound.play("lucian_teleport")
        return None

    def upgrade_maid_knife(self, npc):
        """The Flowering Knife in their hands becomes the Knife of Knives (if
        they've let go of it since, a Knife of Knives is set down instead)."""
        player = self.player
        blossom = Weapons.get(MAID_REMATCH_REWARD)
        for i, weapon in enumerate(player.weapons):
            if weapon is not None and weapon.id == MAID_REWARD:
                player.weapons[i] = blossom
                break
        else:
            avoid = [player.hitbox.inflate(2 * REWARD_CLEARANCE, 2 * REWARD_CLEARANCE), npc.hitbox.inflate(10, 10)]
            mouth = pygame.math.Vector2(npc.hitbox.centerx, npc.hitbox.bottom + Room.TILE_SIZE)
            tile = self.room.tile_near(mouth, avoid, margin=0)
            spot = Room.tile_rect(*tile).center if tile is not None else tuple(mouth)
            self.objects.add(Pickups.WeaponPickup(spot, blossom, hop_from=npc.hitbox.center))
        self.texts.add(Pickups.FloatingText(f"{Weapons.get(MAID_REWARD).name} -> {blossom.name}!",
                                            (player.pos.x, player.rect.top - 30),
                                            Weapons.rarity_color(blossom), lifetime=2.0))
        Sound.play("skill_unlock")
        print(f"Sakuya made the {Weapons.get(MAID_REWARD).name} into the {blossom.name}.")

    def start_maid_rematch(self, npc):
        """Again, then: no circle of cuts this time. The doors lock, the
        music stops, and she dashes straight back to the far wall; then the
        fight (stronger: SakuyaBoss.make_rematch)."""
        self.room.maid_started = True
        boss = Enemy.SakuyaBoss(npc.hitbox.center, self.room, self.player, self.projectiles, self.enemies)
        boss.pos = pygame.math.Vector2(npc.hitbox.midbottom[0], npc.hitbox.bottom - boss.hitbox.height / 2)
        boss.hitbox.center = (round(boss.pos.x), round(boss.pos.y))
        boss.player_shots = self.player_shots
        boss.make_rematch()
        npc.kill()
        Sound.stop_music()
        self.maid_event = {"phase": "dash", "t": 0.0, "npc": None, "lines": [], "boss": boss, "rematch": True}
        boss.start_dash()
        return None

    def maid_dash(self, boss):
        """Her words are over: she dashes back to the far wall."""
        if self.maid_event is not None:
            self.maid_event["phase"] = "dash"
        boss.start_dash()
        return None

    def maid_cut(self, line):
        """One of her lines is cut: anyone on it is hurt; enemy shots across
        it are cut down too."""
        grown = self.player.hitbox.inflate(MAID_LINE_HIT_WIDTH, MAID_LINE_HIT_WIDTH)
        if grown.clipline(line["start"], line["end"]):
            along = line["end"] - line["start"]
            push = along.rotate(90)
            if push.dot(pygame.math.Vector2(self.player.hitbox.center) - line["start"]) < 0:
                push = -push
            self.player.take_damage(MAID_LINE_DAMAGE, push)
        for shot in list(self.projectiles):
            if shot.hitbox.inflate(MAID_LINE_HIT_WIDTH, MAID_LINE_HIT_WIDTH).clipline(line["start"], line["end"]):
                shot.kill()

    def draw_maid_event(self, world):
        """Her lines: each drawing itself from wall to wall, then a red line
        thickening as its cut nears; cut, a bright flash, fading."""
        event = self.maid_event
        if event is None or not event["lines"]:
            return
        t = event["t"]
        layer = pygame.Surface(world.get_size(), pygame.SRCALPHA)
        for line in event["lines"]:
            if t < line["appear"]:
                continue
            if not line["done"]:
                grow = min(1.0, (t - line["appear"]) / MAID_LINE_GROW)
                end = line["start"] + (line["end"] - line["start"]) * grow
                near = 1 - max(0.0, line["cut"] - t) / max(0.01, line["cut"] - line["appear"])
                pygame.draw.line(layer, (*MAID_LINE_COLOR, round(110 + 140 * near)), line["start"], end,
                                 1 + round(2 * near))
            elif line["flash"] < MAID_CUT_FLASH:
                fade = 1 - line["flash"] / MAID_CUT_FLASH
                pygame.draw.line(layer, (*MAID_LINE_COLOR, round(160 * fade)), line["start"], line["end"],
                                 max(1, round(10 * fade)))
                pygame.draw.line(layer, (255, 255, 255, round(255 * fade)), line["start"], line["end"],
                                 max(1, round(4 * fade)))
        world.blit(layer, (0, 0))

    def kill_streak(self, slash):
        """Kill Streak: Flash Step's slash defeated an enemy, so Flash Step
        gets SkillTree.KILL_STREAK_CHARGE of a charge back (once a slash)."""
        slash.streaked = True
        player = self.player
        player.advance_recharge("flash_step",
                                SkillTree.KILL_STREAK_CHARGE * player.cooldown_for("flash_step"))
        self.texts.add(Pickups.FloatingText("Kill Streak!", (player.pos.x, player.rect.top - 10),
                                            ACTIVE_TEXT_COLOR, lifetime=1.0))

    # --- Shinjumonjigiri (Warrior) ---------------------------------------------- #
    def shinju_line(self):
        """Shinjumonjigiri's aim line: (start, end) from the player along
        their aim to the room's edge (its blade flies through walls)."""
        start = pygame.math.Vector2(self.player.sprite_center)
        far = start + self.player.aim * 4000
        line = self.room.rect.clipline(start, far)
        return start, (pygame.math.Vector2(line[1]) if line else far)

    def fire_shinjumonjigiri(self):
        """The armed Shinjumonjigiri: a slash through its cone (SkillTree.
        SHINJU_SLASH_DAMAGE, cutting bullets out of the air: update_slashes)
        and a beam blade sent along its aim line (update_beam_blades)."""
        player = self.player
        origin, direction = self.frigid_aim()
        spec = {"arc": 2 * SkillTree.SHINJU_CONE_ANGLE, "reach": SkillTree.SHINJU_CONE_TILES - 14 / Room.TILE_SIZE,
                "inner": 14, "time": 0.18, "blade": 6}
        power = 1.0
        if player.has_skill("redirected_power"):
            power += (player.redirect_taken // SkillTree.REDIRECTED_POWER_STEP) / 100   # Redirected Power
            if power > 1:
                self.texts.add(Pickups.FloatingText(f"+{round((power - 1) * 100)}% Redirected",
                                                    (player.pos.x, player.rect.top - 26), (255, 205, 80),
                                                    lifetime=1.2))
        player.redirect_taken = 0
        slash = Weapons.Slash(origin, direction, spec, SkillTree.SHINJU_SLASH_DAMAGE * power, 1)
        slash.skill = True                      # (Skill damage: skill_damage_factor, per enemy)
        self.slashes.append(slash)
        self.beam_blades.append({"pos": pygame.math.Vector2(origin), "dir": pygame.math.Vector2(direction),
                                 "hit": set(), "time": 0.0, "power": power})
        if player.has_skill("combo_step"):
            player.buffs["combo_step"] = SkillTree.COMBO_STEP_TIME     # Combo Step: a free Flash Step
        player.armed_skill = None
        player.start_cooldown("shinjumonjigiri")
        self.fire_held_back = True              # The click doesn't also attack
        Sound.play("sword_slash")
        Sound.play("beam_shoot")

    def update_beam_blades(self, dt):
        """Shinjumonjigiri's blades: on along their line, through walls and
        enemies, hurting each enemy they pass once (SHINJU_BLADE_DAMAGE),
        until they're out of the room."""
        reach = SkillTree.SHINJU_BLADE_RADIUS
        for blade in self.beam_blades:
            blade["time"] += dt
            blade["pos"] += blade["dir"] * SkillTree.SHINJU_BLADE_SPEED * dt
            for enemy in list(self.enemies):
                if id(enemy) in blade["hit"] or not enemy.targetable or not enemy.is_alive:
                    continue
                if enemy.hitbox.inflate(2 * reach, 2 * reach).collidepoint(blade["pos"]):
                    blade["hit"].add(id(enemy))
                    damage = round(SkillTree.SHINJU_BLADE_DAMAGE * blade.get("power", 1.0)
                                   * self.skill_damage_factor(enemy))
                    if enemy.take_damage(damage, blade["dir"]):
                        self.on_enemy_killed(enemy)
        area = self.room.rect.inflate(80, 80)
        self.beam_blades = [b for b in self.beam_blades if area.collidepoint(b["pos"])]

    def draw_shinjumonjigiri(self, world):
        """While Shinjumonjigiri is ready: its cone and aim line, following
        the cursor. Its blades in flight: a crescent of light."""
        player = self.player
        if player.armed_skill == "shinjumonjigiri" and not self.game_over:
            origin, direction = self.frigid_aim()
            reach = SkillTree.SHINJU_CONE_TILES * Room.TILE_SIZE
            pulse = 0.5 + 0.5 * math.sin(pygame.time.get_ticks() / 150)
            points = self.cone_points(origin, direction, reach, spread=SkillTree.SHINJU_CONE_ANGLE)
            box = pygame.Rect(origin.x - reach - 2, origin.y - reach - 2, 2 * reach + 4, 2 * reach + 4)
            area = pygame.Surface(box.size, pygame.SRCALPHA)
            pygame.draw.polygon(area, (*SHINJU_COLOR, round(30 + 25 * pulse)),
                                [(x - box.x, y - box.y) for x, y in points])
            world.blit(area, box)
            pygame.draw.lines(world, SHINJU_COLOR, True, points, 2)
            start, end = self.shinju_line()
            pygame.draw.line(world, SHINJU_COLOR, start, end, 1)
            pygame.draw.circle(world, SHINJU_COLOR, end, 4, width=1)
        for blade in self.beam_blades:
            side = blade["dir"].rotate(90)
            arc = [blade["pos"] + side * (s * 24) + blade["dir"] * (8 * (1 - s * s)) for s in
                   [k / 6 - 1 for k in range(13)]]
            layer = pygame.Surface(world.get_size(), pygame.SRCALPHA)
            pygame.draw.lines(layer, (*SHINJU_COLOR, 110), False, arc, 12)
            pygame.draw.lines(layer, (*SHINJU_COLOR, 230), False, arc, 6)
            pygame.draw.lines(layer, (255, 255, 255, 255), False, arc, 2)
            world.blit(layer, (0, 0))

    def windfall_targets(self):
        """The enemies Windfall can pay out on: every one there but a boss."""
        return [e for e in self.enemies if e.targetable and e.is_alive and not e.IS_BOSS]

    def use_windfall(self, point):
        """Windfall's ready and the player's clicked: if it's on an enemy (not
        a boss), that enemy's gold comes out as if it had been beaten (its
        GOLD_RANGE, every time, with Merchant's Luck) and Windfall's
        cooldown starts; a click anywhere else does nothing."""
        enemy = next((e for e in self.windfall_targets()
                      if e.hitbox.inflate(WINDFALL_CLICK_SLACK, WINDFALL_CLICK_SLACK).collidepoint(point)
                      or e.rect.collidepoint(point)), None)
        self.fire_held_back = True              # (The click doesn't also shoot)
        if enemy is None:
            return
        player = self.player
        gold = Progression.gold(enemy.gold_amount())
        if gold > 0:
            self.coins.add(Pickups.Coin(enemy.drop_point(), gold, self.room.walls))
        self.texts.add(Pickups.FloatingText(f"Windfall! +{gold}", (enemy.pos.x, enemy.rect.top),
                                            Pickups.GOLD_TEXT_COLOR, lifetime=1.2))
        player.armed_skill = None
        player.start_cooldown("windfall")
        Sound.play("coin_pickup")
        print(f"Windfall: {gold} gold from the {type(enemy).__name__}.")

    def fire_judgement_bolt(self):
        """Fire the armed Judgement Bolt: every enemy its thin path crosses
        takes BOLT_DAMAGE, and any that aren't bosses and are left at
        BOLT_EXECUTE of their health or less are destroyed outright. Then
        its cooldown starts."""
        player = self.player
        start, end = self.bolt_line()
        for enemy in list(self.enemies):
            if not enemy.targetable or not enemy.hitbox.inflate(BOLT_WIDTH, BOLT_WIDTH).clipline(start, end):
                continue
            killed = enemy.take_damage(round(BOLT_DAMAGE * self.skill_damage_factor(enemy)), player.aim)
            if (not killed and not enemy.IS_BOSS
                    and enemy.health <= enemy.max_health * BOLT_EXECUTE):
                enemy.health = 0                # Judged: destroyed outright
                enemy.die()
                killed = True
            if killed:
                self.on_enemy_killed(enemy)
            elif player.has_skill("burning_judgement"):
                enemy.set_burning()
        player.armed_skill = None
        player.start_cooldown("judgement_bolt")
        self.bolt_flashes.append([start, end, BOLT_FLASH_TIME])
        self.fire_held_back = True              # The firing click doesn't also shoot
        Sound.play("beam_shoot")

    _icons = {}                         # (file, size) -> image, or False if missing

    @classmethod
    def icon_sprite(cls, filename, size):
        """A small sprite trimmed to its art and scaled to fit in a `size`
        pixel square (loaded once), or None if the file is missing."""
        key = (filename, size)
        if key not in cls._icons:
            try:
                art = pygame.image.load(Assets.sprite(filename)).convert_alpha()
                art = art.subsurface(art.get_bounding_rect())
                cls._icons[key] = pygame.transform.scale_by(art, size / max(art.get_size()))
            except (pygame.error, FileNotFoundError) as error:
                print(f"Sprite {filename} missing, drawing a plain symbol instead: {error}")
                cls._icons[key] = False
        return cls._icons[key] or None

    @classmethod
    def stun_icon(cls):
        """The stun icon (ENEMY_STATUS_ICON_SIZE tall), or None if it's missing."""
        return cls.icon_sprite(STUN_ICON_FILE, ENEMY_STATUS_ICON_SIZE)

    def enemy_status_icons(self, enemy):
        """[(image, bob in pixels), ...] for each status effect on `enemy`,
        in the order they're shown left to right: burning, poisoned, frozen,
        buffed, enfeebled, blessed, wreathed, stuck knives, stunned."""
        ticks = pygame.time.get_ticks()
        icons = []
        if enemy.burning:
            icons.append((self.flame_icon(ticks), 0))
        if getattr(enemy, "poisoned", False):
            icons.append((self.poison_icon(), 0))
        if getattr(enemy, "frozen", False):
            icons.append((self.frozen_icon(), 0))
        if getattr(enemy, "buffed", False) or getattr(enemy, "vat_strength", 1.0) > 1:
            icons.append((self.buff_icon(), 0))     # (Buffed; or out of the Lab's vat: twice as strong)
        if getattr(enemy, "enfeebled", False):
            icons.append((self.enfeebled_icon(), 0))
        if getattr(enemy, "blessed", False):
            icons.append((self.blessed_icon(), 0))
        if getattr(enemy, "wreathed", False):
            icons.append((self.wreathed_icon(), 0))
        knives = getattr(enemy, "stuck_knives", None)
        if knives:
            icons.append((self.knives_icon(len(knives), knives[0]["spec"]), 0))   # (The Flowering Knife's)
        if enemy.stunned:
            # Bobs upward only, so it never dips onto the health bar
            icons.append((self.stun_icon_image(), -round(STUN_ICON_BOB * (1 + math.sin(ticks / 120)) / 2)))
        return icons

    def ally_status_icons(self, ally):
        """[image, ...] for each ailment on `ally` (Allies.Ally.statuses), in
        the order they're shown left to right: the same icons as over enemies."""
        ticks = pygame.time.get_ticks()
        makers = {"burning": lambda: self.flame_icon(ticks), "poisoned": self.poison_icon,
                  "frozen": self.frozen_icon, "electrified": self.electrified_icon,
                  "wreathed": self.wreathed_icon, "enfeebled": self.enfeebled_icon,
                  "dazzled": self.dazzled_icon}
        return [make() for name, make in makers.items() if ally.statuses.get(name, 0) > 0]

    def electrified_icon(self):
        """The Electrified icon (over an ally): the player's sprite
        (STATUS_SPRITES), or a yellow bolt if it's missing."""
        sprite = self.icon_sprite(STATUS_SPRITES["electrified"], ENEMY_STATUS_ICON_SIZE)
        if sprite is not None:
            return sprite
        bolt = pygame.Surface((12, 18), pygame.SRCALPHA)
        pygame.draw.polygon(bolt, (250, 220, 70), [(7, 0), (1, 10), (6, 10), (4, 18), (11, 7), (6, 7), (8, 0)])
        return bolt

    _dazzled_icon = None

    @classmethod
    def dazzled_icon(cls):
        """The Dazzled icon (the Ninja's): a pale four-pointed glint."""
        if cls._dazzled_icon is None:
            size = ENEMY_STATUS_ICON_SIZE - 2
            icon = pygame.Surface((size, size), pygame.SRCALPHA)
            c = pygame.math.Vector2(size / 2, size / 2)
            for color, grow in (((40, 38, 50), 1.6), ((238, 240, 247), 0.0)):
                for ray, length in (((0, -1), size / 2 - 1), ((0, 1), size / 2 - 1),
                                    ((-1, 0), size / 2 - 3), ((1, 0), size / 2 - 3)):
                    out = pygame.math.Vector2(ray)
                    side = out.rotate(90) * (2.2 + grow)
                    pygame.draw.polygon(icon, color, [c + side, c - side, c + out * (length + grow * 0.5)])
            pygame.draw.circle(icon, (255, 255, 255), (round(c.x), round(c.y)), 2)
            cls._dazzled_icon = icon
        return cls._dazzled_icon

    def knives_icon(self, count, spec):
        """The stuck-knives icon over an enemy: a knife and how many are
        stuck in it (gold once it's one short of bursting)."""
        font = self.health_value_font
        blossom = spec.get("blossom", False)
        knife = pygame.transform.rotate(Weapons.knife_image((1, 0), blossom), 45)
        color = (255, 215, 120) if count >= spec["count"] - 1 else (
            (255, 190, 225) if blossom else (235, 240, 250))
        text = font.render(str(count), True, color)
        outline = font.render(str(count), True, HEALTH_VALUE_OUTLINE)
        width = knife.get_width() + 1 + text.get_width() + 2
        height = max(knife.get_height(), text.get_height() + 2)
        icon = pygame.Surface((width, height), pygame.SRCALPHA)
        icon.blit(knife, knife.get_rect(midleft=(0, height // 2)))
        spot = (knife.get_width() + 1, (height - text.get_height()) // 2)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            icon.blit(outline, (spot[0] + 1 + dx, spot[1] + dy))
        icon.blit(text, (spot[0] + 1, spot[1]))
        return icon

    def draw_enemy_statuses(self, world, enemy):
        """Status icons in a row, centered just above the enemy's health
        bar (Enemy.status_anchor)."""
        if not getattr(enemy, "visible", True):
            return                                  # (An unseen Ghost's statuses don't give it away)
        icons = self.enemy_status_icons(enemy)
        if not icons:
            return
        x, bottom = enemy.status_anchor()
        if self.shows_health_value(enemy):
            bottom -= self.health_value_font.get_height() - 2    # (Above Awareness's number)
        gap = 2
        x -= (sum(image.get_width() for image, _ in icons) + gap * (len(icons) - 1)) / 2
        for image, bob in icons:
            world.blit(image, image.get_rect(bottomleft=(round(x), bottom + bob)))
            x += image.get_width() + gap

    def stun_icon_image(self):
        """The stun icon, or (if the sprite is missing) a few drawn stars."""
        icon = self.stun_icon()
        if icon is not None:
            return icon
        stars = pygame.Surface((ENEMY_STATUS_ICON_SIZE, ENEMY_STATUS_ICON_SIZE // 2), pygame.SRCALPHA)
        for i, x in enumerate((3, ENEMY_STATUS_ICON_SIZE // 2, ENEMY_STATUS_ICON_SIZE - 4)):
            spot = pygame.math.Vector2(x, 5 + (i % 2) * 2)
            for arm in (45, 135):
                tip = pygame.math.Vector2(3, 0).rotate(arm)
                pygame.draw.line(stars, (255, 235, 110), spot - tip, spot + tip, 2)
        return stars

    def poison_icon(self):
        """The poisoned icon over a poisoned enemy: the player's poison
        sprite (STATUS_SPRITES), or a green drop if it's missing."""
        sprite = self.icon_sprite(STATUS_SPRITES["poisoned"], ENEMY_STATUS_ICON_SIZE)
        if sprite is not None:
            return sprite
        drop = pygame.Surface((12, 14), pygame.SRCALPHA)
        pygame.draw.circle(drop, (110, 220, 90), (6, 9), 5)
        pygame.draw.polygon(drop, (110, 220, 90), [(1, 8), (6, 0), (11, 8)])
        return drop

    _buff_icon = None
    _enfeebled_icon = None

    @classmethod
    def enfeebled_icon(cls):
        """The Enfeebled icon (Debilitating Bomb): a broken gray sword, pointing down."""
        if cls._enfeebled_icon is None:
            size = ENEMY_STATUS_ICON_SIZE - 4
            icon = pygame.Surface((size, size), pygame.SRCALPHA)
            c = size // 2
            for color, width in (((40, 38, 50), 5), ((190, 190, 205), 3)):
                pygame.draw.line(icon, color, (c, 1), (c, c - 1), width)            # The blade...
                pygame.draw.line(icon, color, (c + 1, c + 2), (c, size - 2), width)  # ...snapped
                pygame.draw.line(icon, color, (c - 5, 4), (c + 5, 4), width - 1)    # The guard
            cls._enfeebled_icon = icon
        return cls._enfeebled_icon

    _blessed_icon = None
    _wreathed_icon = None

    @classmethod
    def wreathed_icon(cls):
        """The Wreathed icon (Ophelia's orbs, the Sunseeker Staff's shots): a small
        warm-white sun, its rays round it."""
        if cls._wreathed_icon is None:
            size = ENEMY_STATUS_ICON_SIZE - 4
            icon = pygame.Surface((size, size), pygame.SRCALPHA)
            c = size / 2
            for i in range(8):
                a = math.radians(45 * i)
                pygame.draw.line(icon, (255, 232, 150), (c + math.cos(a) * 4, c + math.sin(a) * 4),
                                 (c + math.cos(a) * (c - 1), c + math.sin(a) * (c - 1)), 2)
            pygame.draw.circle(icon, (255, 250, 225), (round(c), round(c)), 4)
            pygame.draw.circle(icon, (200, 150, 60), (round(c), round(c)), 4, 1)
            cls._wreathed_icon = icon
        return cls._wreathed_icon

    @classmethod
    def blessed_icon(cls):
        """The Blessed icon (a Holy Knight's pulse): a small golden shield with a cross."""
        if cls._blessed_icon is None:
            size = ENEMY_STATUS_ICON_SIZE - 4
            icon = pygame.Surface((size, size), pygame.SRCALPHA)
            s = size
            shield = [(2, 2), (s - 3, 2), (s - 3, s // 2), (s // 2, s - 2), (2, s // 2)]
            pygame.draw.polygon(icon, (255, 215, 110), shield)
            pygame.draw.polygon(icon, (120, 80, 20), shield, 2)
            pygame.draw.line(icon, (255, 255, 240), (s // 2, 5), (s // 2, s - 6), 2)
            pygame.draw.line(icon, (255, 255, 240), (5, s // 2 - 2), (s - 6, s // 2 - 2), 2)
            cls._blessed_icon = icon
        return cls._blessed_icon

    @classmethod
    def buff_icon(cls):
        """The Buffed icon (a Battle Maid's pulse): two pink chevrons, pointing up."""
        if cls._buff_icon is None:
            size = ENEMY_STATUS_ICON_SIZE - 4
            icon = pygame.Surface((size, size), pygame.SRCALPHA)
            for y in (3, 9):
                points = [(2, y + 6), (size // 2, y), (size - 2, y + 6)]
                pygame.draw.lines(icon, (90, 30, 60), False, [(x, py + 1) for x, py in points], 4)
                pygame.draw.lines(icon, (255, 150, 200), False, points, 3)
            cls._buff_icon = icon
        return cls._buff_icon

    def frozen_icon(self):
        """The frozen icon over a Frozen enemy: the player's frozen sprite
        (STATUS_SPRITES), or a drawn snowflake if it's missing."""
        sprite = self.icon_sprite(STATUS_SPRITES["frozen"], ENEMY_STATUS_ICON_SIZE)
        if sprite is not None:
            return sprite
        flake = pygame.Surface((14, 14), pygame.SRCALPHA)
        for angle in (0, 60, 120):
            arm = pygame.math.Vector2(6, 0).rotate(angle)
            pygame.draw.line(flake, FRIGID_COLOR, (7 - arm.x, 7 - arm.y), (7 + arm.x, 7 + arm.y), 2)
        return flake

    def flame_icon(self, ticks):
        """The burning icon over a burning enemy: the same sprite as the
        player's (STATUS_SPRITES), or if that's missing this moment's frame
        of the fire, or failing that a plain orange dot."""
        sprite = self.icon_sprite(STATUS_SPRITES["burning"], ENEMY_STATUS_ICON_SIZE)
        if sprite is not None:
            return sprite
        frames = Enemy.FireField.fire_frames()
        if not frames:
            dot = pygame.Surface((10, 10), pygame.SRCALPHA)
            pygame.draw.circle(dot, (255, 140, 40), (5, 5), 5)
            return dot
        frame = frames[(ticks // 100) % len(frames)]
        return pygame.transform.scale_by(frame, 0.55)

    def draw_bolt_effects(self, world):
        """While Judgement Bolt is ready: dim the view a little, outline
        every enemy on top (even in the dark) and draw the line of sight.
        Afterwards: the beam, fading."""
        if self.player.channeling_skill == "judgement_bolt" and not self.game_over:
            dim = pygame.Surface(world.get_size(), pygame.SRCALPHA)
            dim.fill(BOLT_DIM)
            world.blit(dim, (0, 0))
            for enemy in self.enemies:
                outline = pygame.mask.from_surface(enemy.image).outline()
                world.blit(enemy.image, enemy.rect)
                if len(outline) > 2:
                    pygame.draw.lines(world, BOLT_HIGHLIGHT, True,
                                      [(enemy.rect.x + x, enemy.rect.y + y) for x, y in outline], 2)
            world.blit(self.player.image, self.player.rect)
            start, end = self.bolt_line()
            pygame.draw.line(world, BOLT_SIGHT_COLOR, start, end, 1)
            pygame.draw.circle(world, BOLT_SIGHT_COLOR, end, 4, width=1)
        if self.player.armed_skill == "flash_step" and not self.game_over:
            # Flash Step ready: as Judgement Bolt's, with its shorter line
            dim = pygame.Surface(world.get_size(), pygame.SRCALPHA)
            dim.fill(BOLT_DIM)
            world.blit(dim, (0, 0))
            for enemy in self.enemies:
                outline = pygame.mask.from_surface(enemy.image).outline()
                world.blit(enemy.image, enemy.rect)
                if len(outline) > 2:
                    pygame.draw.lines(world, BOLT_HIGHLIGHT, True,
                                      [(enemy.rect.x + x, enemy.rect.y + y) for x, y in outline], 2)
            world.blit(self.player.image, self.player.rect)
            start, end = self.flash_line()
            pygame.draw.line(world, BOLT_SIGHT_COLOR, start, end, 1)
            pygame.draw.circle(world, BOLT_SIGHT_COLOR, end, 4, width=1)
        if self.player.armed_skill == "windfall" and not self.game_over:
            # Windfall ready: dim the view a little and outline every enemy it
            # can pay out on, in gold, on top (even in the dark)
            dim = pygame.Surface(world.get_size(), pygame.SRCALPHA)
            dim.fill(BOLT_DIM)
            world.blit(dim, (0, 0))
            for enemy in self.windfall_targets():
                outline = pygame.mask.from_surface(enemy.image).outline()
                world.blit(enemy.image, enemy.rect)
                if len(outline) > 2:
                    pygame.draw.lines(world, WINDFALL_HIGHLIGHT, True,
                                      [(enemy.rect.x + x, enemy.rect.y + y) for x, y in outline], 2)
            world.blit(self.player.image, self.player.rect)
        for center, left, color, inward, _ in self.pulses:
            progress = 1 - left / PULSE_TIME
            spread = 1 - progress if inward else progress
            radius = round(SkillTree.PULSE_RADIUS_TILES * Room.TILE_SIZE * spread)
            if radius > 2:
                # Thickest near the player: at the start going out, at the end coming in
                pygame.draw.circle(world, color, center, radius, width=max(2, round(8 * (1 - spread))))
        for pos, color, left in self.pops:              # Destroyed bullets: a puff
            grow = 1 - left / POP_TIME
            pygame.draw.circle(world, color, pos, round(4 + 8 * grow), width=2)
            pygame.draw.circle(world, (255, 255, 255), pos, max(1, round(4 * (1 - grow))))
        channel = self.player.channel
        if channel is not None and not channel["ready"] and not self.game_over:
            bar = pygame.Rect((0, 0), CHANNEL_BAR_SIZE)
            bar.midbottom = (self.player.rect.centerx, self.player.rect.top - 14)
            pygame.draw.rect(world, (30, 30, 40), bar)
            fill = bar.copy()
            fill.width = round(bar.width * min(1.0, channel["time"] / max(channel["length"], 1e-6)))
            pygame.draw.rect(world, CHANNEL_BAR_COLOR, fill)
            pygame.draw.rect(world, (230, 230, 240), bar, width=1)
        for start, end, left in self.bolt_flashes:
            fade = left / BOLT_FLASH_TIME
            pygame.draw.line(world, BOLT_COLOR, start, end, max(2, round(BOLT_WIDTH * 1.6 * fade)))
            pygame.draw.line(world, (255, 255, 255), start, end, max(1, round(BOLT_WIDTH * 0.6 * fade)))

    # --- Lightning Bolt (Scholar) ---------------------------------------------- #
    def bolt_cast(self, start, direction):
        """Follow a straight line from `start` along `direction` to the first
        wall it meets (or the room's edge). Returns (end, normal): where it
        stops, and the way the surface it hit faces (for a bounce)."""
        direction = pygame.math.Vector2(direction)
        if direction.length_squared() == 0:
            return pygame.math.Vector2(start), None
        direction = direction.normalize()
        area = self.room.rect
        far = start + direction * 4000
        line = area.clipline(start, far)
        end = pygame.math.Vector2(line[1]) if line else far
        normal = None                           # (Out through a doorway: nothing to bounce off)
        best = start.distance_to(end)
        for wall in self.room.wall_rects:
            hit = wall.clipline(start, end)
            if not hit:
                continue
            spot = pygame.math.Vector2(hit[0])
            distance = start.distance_to(spot)
            if distance >= best:
                continue
            best, end = distance, spot
            nx = -1 if abs(spot.x - wall.left) <= 1.5 else 1 if abs(spot.x - (wall.right - 1)) <= 1.5 else 0
            ny = -1 if abs(spot.y - wall.top) <= 1.5 else 1 if abs(spot.y - (wall.bottom - 1)) <= 1.5 else 0
            if nx and ny:                       # A corner: keep the side it came at most head-on
                if abs(direction.x) >= abs(direction.y):
                    ny = 0
                else:
                    nx = 0
            normal = pygame.math.Vector2(nx, ny) if (nx or ny) else -direction
        return end, normal

    def lightning_path(self):
        """Lightning Bolt's path as a list of points: from the player along
        their aim to the first wall, then (Rebounding Bolt) once more, off
        that wall, to the next."""
        start = pygame.math.Vector2(self.player.sprite_center)
        aim = pygame.math.Vector2(self.player.aim)
        end, normal = self.bolt_cast(start, aim)
        points = [start, end]
        if self.player.has_skill("rebounding_bolt") and normal is not None and aim.length_squared():
            bounce = aim.normalize().reflect(normal)
            onward, _ = self.bolt_cast(end + bounce * 2, bounce)
            points.append(onward)
        return points

    def fire_lightning_bolt(self):
        """Fire the armed Lightning Bolt along its path (lightning_path):
        every enemy within LIGHTNING_WIDTH of it takes
        SkillTree.LIGHTNING_BOLT_DAMAGE (once, even if the bounce crosses it
        again). Then its cooldown starts."""
        player = self.player
        points = self.lightning_path()
        struck = set()
        for start, end in zip(points, points[1:]):
            push = end - start
            for enemy in list(self.enemies):
                if (id(enemy) in struck or not enemy.targetable
                        or not enemy.hitbox.inflate(LIGHTNING_WIDTH, LIGHTNING_WIDTH).clipline(start, end)):
                    continue
                struck.add(id(enemy))
                damage = round(SkillTree.LIGHTNING_BOLT_DAMAGE * self.skill_damage_factor(enemy))
                if enemy.take_damage(damage, push):
                    self.on_enemy_killed(enemy)
                    continue
                if player.has_skill("stunning_bolt"):
                    enemy.set_stunned(SkillTree.STUNNING_BOLT_TIME)    # Bosses shrug it off
                if player.has_skill("repulsive_bolt") and not enemy.ignores_knockback():
                    # Repulsive Bolt: a harder shove than the hit alone gives
                    enemy.knockback += Enemy.knockback_velocity(
                        push, damage * SkillTree.REPULSIVE_BOLT_KNOCKBACK, enemy.KNOCKBACK_RESIST)
            if player.has_skill("repulsive_bolt"):
                self.bolt_destroys_bullets(start, end)
        player.armed_skill = None
        player.start_cooldown("lightning_bolt")
        zigzag = [points[0]]
        for start, end in zip(points, points[1:]):
            zigzag += self.lightning_points(start, end)[1:]
        self.lightning_flashes.append([zigzag, LIGHTNING_FLASH_TIME])
        self.fire_held_back = True              # The firing click doesn't also shoot
        Sound.play("lightning")

    def bolt_destroys_bullets(self, start, end):
        """Repulsive Bolt: every destroyable enemy bullet within the bolt's
        width of its path (start to end) is destroyed, with a puff."""
        line = end - start
        length_sq = line.length_squared()
        for shot in list(self.projectiles):
            if not getattr(shot, "destroyable", False):
                continue
            pos = pygame.math.Vector2(shot.pos)
            share = 0.0 if length_sq == 0 else max(0.0, min(1.0, (pos - start).dot(line) / length_sq))
            if pos.distance_to(start + line * share) <= LIGHTNING_WIDTH / 2 + getattr(shot, "radius", 6):
                self.pops.append([pos, LIGHTNING_COLOR, POP_TIME])
                shot.kill()

    @staticmethod
    def lightning_points(start, end):
        """A zigzag from `start` to `end`, for drawing the bolt."""
        line = end - start
        length = line.length()
        if length < 1:
            return [start, end]
        side = pygame.math.Vector2(-line.y, line.x) / length
        steps = max(2, round(length / 34))
        points = [start]
        for i in range(1, steps):
            points.append(start + line * (i / steps) + side * random.uniform(-LIGHTNING_JAG, LIGHTNING_JAG))
        points.append(end)
        return points

    def draw_lightning(self, world):
        """While Lightning Bolt is ready: its path, as a band as wide as
        what it hits. Afterwards: the bolt, flickering as it fades."""
        if self.player.armed_skill == "lightning_bolt" and not self.game_over:
            points = self.lightning_path()
            for start, end in zip(points, points[1:]):     # (Two legs with Rebounding Bolt)
                pygame.draw.line(world, LIGHTNING_SIGHT_COLOR, start, end, 1)
                line = end - start
                if line.length() > 1:
                    edge = pygame.math.Vector2(-line.y, line.x).normalize() * (LIGHTNING_WIDTH / 2)
                    for sign in (1, -1):
                        a, b = start + edge * sign, end + edge * sign
                        steps = max(1, round(line.length() / 16))
                        for i in range(0, steps, 2):            # Dashed edges
                            pygame.draw.line(world, LIGHTNING_SIGHT_COLOR, a.lerp(b, i / steps),
                                             a.lerp(b, min(1, (i + 1) / steps)), 1)
            pygame.draw.circle(world, LIGHTNING_SIGHT_COLOR, points[-1], 5, width=1)
        for points, left in self.lightning_flashes:
            fade = left / LIGHTNING_FLASH_TIME
            if fade < 0.5 and int(left * 40) % 2:
                continue                                    # Flickering out
            for color, width in ((LIGHTNING_COLOR, max(2, round(LIGHTNING_WIDTH * fade))),
                                 (LIGHTNING_CORE, max(1, round(LIGHTNING_WIDTH * 0.35 * fade)))):
                pygame.draw.lines(world, color, False, points, width)
                for point in points:                        # Rounded joints
                    pygame.draw.circle(world, color, point, width / 2)

    # --- Frigid Wave (Scholar) ------------------------------------------------ #
    def frigid_reach(self):
        """How far Frigid Wave's cone reaches, in pixels (farther with Expansive Wave)."""
        tiles = (SkillTree.EXPANSIVE_WAVE_RANGE_TILES if self.player.has_skill("expansive_wave")
                 else SkillTree.FRIGID_WAVE_RANGE_TILES)
        return tiles * Room.TILE_SIZE

    def frigid_angle(self):
        """Degrees either side of the aim the cone spreads (wider with Expansive Wave)."""
        return (SkillTree.EXPANSIVE_WAVE_ANGLE if self.player.has_skill("expansive_wave")
                else SkillTree.FRIGID_WAVE_ANGLE)

    def frigid_aim(self):
        """(origin, direction) of Frigid Wave's cone: from the player, along
        their aim (toward the cursor)."""
        origin = pygame.math.Vector2(self.player.sprite_center)
        direction = pygame.math.Vector2(self.player.aim)
        if direction.length_squared() == 0:
            direction = pygame.math.Vector2(1, 0)
        return origin, direction.normalize()

    @staticmethod
    def in_cone(origin, direction, reach, rect, angle):
        """True if any part of `rect` lies in the cone from `origin` along
        `direction`, `reach` long and `angle` degrees either side: its
        center, corners or the point of it nearest the origin."""
        nearest = (min(max(origin.x, rect.left), rect.right), min(max(origin.y, rect.top), rect.bottom))
        for point in (rect.center, rect.topleft, rect.topright, rect.bottomleft,
                      rect.bottomright, nearest):
            offset = pygame.math.Vector2(point) - origin
            length = offset.length()
            if length > reach:
                continue
            if length < 1 or abs((direction.angle_to(offset) + 180) % 360 - 180) <= angle:
                return True
        return False

    def cone_points(self, origin, direction, reach, inner=0.0, steps=16, spread=None):
        """The outline of the cone (or, with `inner`, of the band of it
        between `inner` and `reach` from the origin), `spread` degrees
        either side (default: frigid_angle)."""
        spread = self.frigid_angle() if spread is None else spread
        outer = [origin + direction.rotate(-spread + 2 * spread * i / steps) * reach
                 for i in range(steps + 1)]
        if inner <= 0:
            return [origin] + outer
        return outer + [origin + direction.rotate(spread - 2 * spread * i / steps) * inner
                        for i in range(steps + 1)]

    def fire_frigid_wave(self):
        """Send the armed Frigid Wave: every enemy in its cone takes
        SkillTree.FRIGID_WAVE_DAMAGE and (bosses aside) is Frozen, walking
        slower for a while. Then its cooldown starts."""
        player = self.player
        origin, direction = self.frigid_aim()
        reach, angle = self.frigid_reach(), self.frigid_angle()
        frozen = SkillTree.FRIGID_WAVE_FROZEN_TIME
        if player.has_skill("glacial_wave"):
            frozen *= SkillTree.GLACIAL_WAVE_FROZEN             # Glacial Wave
        struck = set()
        for enemy in list(self.enemies):
            if not enemy.targetable or not enemy.is_alive or not self.in_cone(
                    origin, direction, reach, enemy.hitbox, angle):
                continue
            struck.add(id(enemy))
            damage = round(SkillTree.FRIGID_WAVE_DAMAGE * self.skill_damage_factor(enemy))
            away = pygame.math.Vector2(enemy.hitbox.center) - origin
            if enemy.take_damage(damage, away if away.length_squared() else direction):
                self.on_enemy_killed(enemy)
            else:
                enemy.set_frozen(frozen)
        player.armed_skill = None
        player.start_cooldown("frigid_wave")
        self.frost_waves.append([origin, direction, 0.0, angle, reach])
        if player.has_skill("propelling_wave"):
            # Its thin wave sets off from the edge once the wave gets there,
            # skipping the enemies the wave itself hit
            self.propel_waves.append({"origin": origin, "direction": direction, "angle": angle,
                                      "front": reach, "delay": FRIGID_WAVE_TIME, "struck": struck})
        self.fire_held_back = True              # The firing click doesn't also shoot
        Sound.play("orb_burst")

    def draw_frigid_wave(self, world):
        """While Frigid Wave is ready: its cone, following the cursor.
        Afterwards: the icy wave rolling out to the cone's edge and fading."""
        reach = self.frigid_reach()
        if self.player.armed_skill == "frigid_wave" and not self.game_over:
            origin, direction = self.frigid_aim()
            pulse = 0.5 + 0.5 * math.sin(pygame.time.get_ticks() / 150)
            points = self.cone_points(origin, direction, reach)
            box = pygame.Rect(origin.x - reach - 2, origin.y - reach - 2, 2 * reach + 4, 2 * reach + 4)
            area = pygame.Surface(box.size, pygame.SRCALPHA)
            pygame.draw.polygon(area, (*FRIGID_SIGHT_COLOR, round(30 + 25 * pulse)),
                                [(x - box.x, y - box.y) for x, y in points])
            world.blit(area, box)
            pygame.draw.lines(world, FRIGID_SIGHT_COLOR, True, points, 2)
        for origin, direction, time, angle, reach in self.frost_waves:
            grow = min(1.0, time / FRIGID_WAVE_TIME)
            fade = 1.0 if time < FRIGID_WAVE_TIME else 1 - (time - FRIGID_WAVE_TIME) / FRIGID_WAVE_FADE
            front = reach * (grow ** 0.7)
            if front < 4:
                continue
            box = pygame.Rect(origin.x - reach - 2, origin.y - reach - 2, 2 * reach + 4, 2 * reach + 4)
            area = pygame.Surface(box.size, pygame.SRCALPHA)
            shift = lambda pts: [(x - box.x, y - box.y) for x, y in pts]
            # The chilled ground behind the wave, then its bright front
            pygame.draw.polygon(area, (*FRIGID_COLOR, round(70 * fade)),
                                shift(self.cone_points(origin, direction, front, spread=angle)))
            band = self.cone_points(origin, direction, front, inner=max(1.0, front - 22), spread=angle)
            pygame.draw.polygon(area, (*FRIGID_CORE, round(210 * fade)), shift(band))
            world.blit(area, box)
        # Propelling Wave: a thin arc rolling on to the room's edge
        clip = world.get_clip()
        world.set_clip(self.room.rect.clip(clip))
        for wave in self.propel_waves:
            if wave["delay"] > 0:
                continue
            arc = self.cone_points(wave["origin"], wave["direction"], wave["front"],
                                   steps=24, spread=wave["angle"])[1:]
            pygame.draw.lines(world, FRIGID_COLOR, False, arc, 6)
            pygame.draw.lines(world, FRIGID_CORE, False, arc, 2)
        world.set_clip(clip)

    def update_propel_waves(self, dt):
        """Propelling Wave: each thin wave waits for the Frigid Wave to reach
        its edge, then rolls outward along the cone, hurting each enemy it
        passes through once (PROPELLING_WAVE_DAMAGE of the wave's damage),
        until it's past the room's farthest corner."""
        area = self.room.rect
        for wave in self.propel_waves:
            if wave["delay"] > 0:
                wave["delay"] -= dt
                continue
            wave["front"] += PROPEL_SPEED * dt
            for enemy in list(self.enemies):
                if (id(enemy) in wave["struck"] or not enemy.targetable or not enemy.is_alive
                        or not self.in_cone(wave["origin"], wave["direction"], wave["front"],
                                            enemy.hitbox, wave["angle"])):
                    continue
                wave["struck"].add(id(enemy))
                damage = round(SkillTree.FRIGID_WAVE_DAMAGE * SkillTree.PROPELLING_WAVE_DAMAGE
                               * self.skill_damage_factor(enemy))
                away = pygame.math.Vector2(enemy.hitbox.center) - wave["origin"]
                if enemy.take_damage(damage, away if away.length_squared() else wave["direction"]):
                    self.on_enemy_killed(enemy)
        farthest = lambda w: max(w["origin"].distance_to(corner) for corner in
                                 (area.topleft, area.topright, area.bottomleft, area.bottomright))
        self.propel_waves = [w for w in self.propel_waves if w["front"] <= farthest(w)]

    # --- Dimensional Warp (Scholar) --------------------------------------------- #
    def warp_target(self, spot=None):
        """Where Dimensional Warp would put the player (the hitbox center):
        `spot` (default: the cursor) if they fit there, inside the room away
        from its doorways; otherwise the middle of the nearest open tile.
        None if there's nowhere to land near it."""
        if spot is None:
            spot = self.to_room(pygame.mouse.get_pos())
        player = self.player
        inside = self.room.rect.inflate(-2 * Room.TILE_SIZE, -2 * Room.TILE_SIZE)
        box = player.hitbox.copy()
        box.center = (round(spot[0]), round(spot[1]))
        if inside.contains(box) and box.collidelist(player.walls) == -1:
            return pygame.math.Vector2(box.center)
        tile = Enemy.tile_of((min(max(spot[0], inside.left), inside.right - 1),
                              min(max(spot[1], inside.top), inside.bottom - 1)))
        tile = Enemy.nearest_walkable(self.room, tile, Enemy.clearance_for(player.hitbox.size))
        if tile is None:
            return None
        box.center = Room.tile_center(*tile)
        if box.collidelist(player.walls) != -1:
            return None
        return pygame.math.Vector2(box.center)

    def fire_dimensional_warp(self, spot):
        """Teleport to the armed Dimensional Warp's target (warp_target), with
        a swirl where the player left and where they arrive. Nothing happens
        (it stays ready) if there's nowhere to land."""
        player = self.player
        target = self.warp_target(spot)
        self.fire_held_back = True              # The click doesn't also shoot
        if target is None:
            return False
        self.warp_flashes.append([pygame.math.Vector2(player.hitbox.center), WARP_FLASH_TIME, False])
        player.knockback.update(0, 0)
        player.throw_left = 0.0
        player.hitbox.center = (round(target.x), round(target.y))
        player.pos.update(player.hitbox.center)
        player.sync_sprite_to_hitbox()
        self.warp_flashes.append([pygame.math.Vector2(target), WARP_FLASH_TIME, True])
        player.armed_skill = None
        player.start_cooldown("dimensional_warp")
        Sound.play("teleport")
        return True

    def draw_dimensional_warp(self, world):
        """While Dimensional Warp is ready: a faint image of the player where
        they'd land, in a ring (red if there's nowhere to land). Afterwards:
        a swirl closing where they left and opening where they arrived."""
        player = self.player
        if player.armed_skill == "dimensional_warp" and not self.game_over:
            target = self.warp_target()
            color = WARP_COLOR if target is not None else WARP_BAD_COLOR
            spot = target if target is not None else self.to_room(pygame.mouse.get_pos())
            spot = pygame.math.Vector2(spot)
            offset = pygame.math.Vector2(player.rect.center) - player.hitbox.center
            radius = max(player.hitbox.size) * 0.5 + 10
            ring = pygame.Rect(0, 0, 2 * radius, radius)
            ring.center = (round(spot.x), round(spot.y + player.hitbox.height / 2))
            pulse = 0.5 + 0.5 * math.sin(pygame.time.get_ticks() / 150)
            glow = pygame.Surface(ring.size, pygame.SRCALPHA)
            pygame.draw.ellipse(glow, (*color, round(50 + 30 * pulse)), glow.get_rect())
            world.blit(glow, ring)
            pygame.draw.ellipse(world, color, ring, 2)
            if target is not None:
                ghost = player.image.copy()
                ghost.set_alpha(110)
                world.blit(ghost, ghost.get_rect(center=(round(spot.x + offset.x), round(spot.y + offset.y))))
        for pos, left, arriving in self.warp_flashes:
            share = left / WARP_FLASH_TIME
            grow = 1 - share if arriving else share     # Opening where they arrive, closing where they left
            for i, scale in enumerate((1.0, 0.65)):
                rx = max(2, round((12 + 26 * grow) * scale))
                rect = pygame.Rect(0, 0, 2 * rx, rx * 1.3)
                rect.center = (round(pos.x), round(pos.y))
                pygame.draw.ellipse(world, WARP_COLOR if i == 0 else (235, 215, 255), rect,
                                    max(1, round(4 * share)))

    # --- Fireball (Scholar) --------------------------------------------------- #
    def fireball_target(self, spot=None):
        """Where Fireball would land: `spot` (default: the cursor), kept
        inside the room."""
        if spot is None:
            spot = self.to_room(pygame.mouse.get_pos())
        area = self.room.rect
        return pygame.math.Vector2(min(max(spot[0], area.left), area.right - 1),
                                   min(max(spot[1], area.top), area.bottom - 1))

    def fireball_radius(self):
        """How far Fireball's blast reaches, in pixels (farther with Greater
        Orb, farther still with Grand Orb)."""
        has = self.player.has_skill
        tiles = (SkillTree.GRAND_ORB_RADIUS_TILES if has("grand_orb")
                 else SkillTree.GREATER_ORB_RADIUS_TILES if has("greater_orb")
                 else SkillTree.FIREBALL_RADIUS_TILES)
        return tiles * Room.TILE_SIZE

    def throw_fireball(self, spot):
        """Throw the armed Fireball at `spot`: it's lobbed there (over
        walls and enemies) and explodes when it lands (update_fireballs).
        Its cooldown starts now."""
        player = self.player
        start = pygame.math.Vector2(player.sprite_center)
        target = self.fireball_target(spot)
        length = max(0.15, start.distance_to(target) / FIREBALL_SPEED)
        self.fireballs.append({"start": start, "target": target, "time": 0.0, "length": length})
        player.armed_skill = None
        player.start_cooldown("fireball")
        self.fire_held_back = True              # The throwing click doesn't also shoot
        Sound.play("orb_throw")

    def update_fireballs(self, dt):
        for ball in self.fireballs:
            ball["time"] += dt
            if ball["time"] >= ball["length"]:
                self.explode_fireball(ball["target"])
        self.fireballs = [b for b in self.fireballs if b["time"] < b["length"]]
        for blast in self.blasts:
            blast[1] -= dt
        self.blasts = [b for b in self.blasts if b[1] > 0]

    def explode_fireball(self, center):
        """A Fireball lands: every enemy within its blast (fireball_radius)
        of `center` (any part of it) takes SkillTree.FIREBALL_DAMAGE (more with
        Powerful Orb, Powerful Orb 2 and Grand Orb), and with Immolation Orb
        starts Burning (longer with Inferno Orb; Poisoned instead with Toxic
        Orb). Returns how many it hit."""
        radius = self.fireball_radius()
        hit = 0
        for enemy in list(self.enemies):
            box = enemy.hitbox
            if not enemy.targetable or not enemy.is_alive:
                continue
            nearest = pygame.math.Vector2(min(max(center.x, box.left), box.right),
                                          min(max(center.y, box.top), box.bottom))
            if nearest.distance_to(center) > radius:
                continue
            away = pygame.math.Vector2(box.center) - center
            hit += 1
            damage = SkillTree.FIREBALL_DAMAGE * self.skill_damage_factor(enemy)
            damage *= 1 + (SkillTree.POWERFUL_ORB_DAMAGE * self.player.has_skill("powerful_orb")
                           + SkillTree.POWERFUL_ORB_2_DAMAGE * self.player.has_skill("powerful_orb_2")
                           + SkillTree.GRAND_ORB_DAMAGE * self.player.has_skill("grand_orb"))
            if enemy.take_damage(round(damage), away if away.length() else None):
                self.on_enemy_killed(enemy)
            elif self.player.has_skill("immolation_orb"):          # Immolation Orb...
                if self.player.has_skill("toxic_orb"):
                    enemy.set_poisoned()                        # ...poisons (Toxic Orb)
                elif self.player.has_skill("inferno_orb"):
                    enemy.set_burning(SkillTree.INFERNO_ORB_BURN)   # ...burns longer (Inferno Orb)
                else:
                    enemy.set_burning()
        self.blasts.append([pygame.math.Vector2(center), FIREBALL_BLAST_TIME])
        Sound.play("orb_burst")
        return hit

    def draw_fireballs(self, world):
        """While Fireball is ready: its target (the blast's reach) at the
        cursor. Fireballs in the air (a shadow on the ground, the ball
        lobbed above it), and their explosions."""
        radius = self.fireball_radius()
        toxic = self.player.has_skill("toxic_orb")          # (Toxic Orb: green)
        colors = FIREBALL_TOXIC_COLORS if toxic else FIREBALL_COLORS
        aim_color = FIREBALL_TOXIC_TARGET if toxic else FIREBALL_TARGET_COLOR
        if self.player.armed_skill == "fireball" and not self.game_over:
            target = self.fireball_target()
            pulse = 0.5 + 0.5 * math.sin(pygame.time.get_ticks() / 150)
            area = pygame.Surface((2 * radius + 2, 2 * radius + 2), pygame.SRCALPHA)
            pygame.draw.circle(area, (*aim_color, round(35 + 25 * pulse)),
                               (radius + 1, radius + 1), radius)
            world.blit(area, area.get_rect(center=(round(target.x), round(target.y))))
            pygame.draw.circle(world, aim_color, target, radius, width=2)
            for angle in (0, 90, 180, 270):             # Crosshair ticks
                inner = pygame.math.Vector2(8, 0).rotate(angle)
                outer = pygame.math.Vector2(18, 0).rotate(angle)
                pygame.draw.line(world, aim_color, target + inner, target + outer, 2)
            pygame.draw.circle(world, aim_color, target, 3)
        for ball in self.fireballs:
            share = ball["time"] / ball["length"]
            ground = ball["start"].lerp(ball["target"], share)
            height = min(FIREBALL_MAX_ARC, FIREBALL_ARC * ball["start"].distance_to(ball["target"]))
            lift = 4 * height * share * (1 - share)
            shadow = pygame.Surface((FIREBALL_SIZE * 3, FIREBALL_SIZE * 1.4), pygame.SRCALPHA)
            pygame.draw.ellipse(shadow, (0, 0, 0, 90), shadow.get_rect())
            world.blit(shadow, shadow.get_rect(center=(round(ground.x), round(ground.y))))
            spot = ground - pygame.math.Vector2(0, lift)
            back = (ball["start"] - ball["target"])
            back = back.normalize() if back.length() else pygame.math.Vector2()
            for i in range(4, 0, -1):                   # A trail of embers behind it
                ember = spot + back * i * 7 + pygame.math.Vector2(0, i * 2 * (1 - 2 * share))
                pygame.draw.circle(world, colors[1], ember, max(1, FIREBALL_SIZE - 2 * i))
            for color, r in zip(colors, (FIREBALL_SIZE + 3, FIREBALL_SIZE, FIREBALL_SIZE - 3, 3)):
                pygame.draw.circle(world, color, spot, r)
        for center, left in self.blasts:
            grow = 1 - left / FIREBALL_BLAST_TIME
            r = max(2, round(radius * (0.35 + 0.65 * grow ** 0.6)))
            alpha = round(220 * (1 - grow))
            glow = pygame.Surface((2 * r + 2, 2 * r + 2), pygame.SRCALPHA)
            pygame.draw.circle(glow, (*colors[1], alpha), (r + 1, r + 1), r)
            pygame.draw.circle(glow, (*colors[2], alpha), (r + 1, r + 1), round(r * 0.65))
            pygame.draw.circle(glow, (*colors[3], alpha), (r + 1, r + 1), round(r * 0.3 * (1 - grow)))
            world.blit(glow, glow.get_rect(center=(round(center.x), round(center.y))))
            pygame.draw.circle(world, colors[0], center, r, width=max(1, round(4 * (1 - grow))))

    # --- Debilitating Bomb (Thief) ------------------------------------------------ #
    def bomb_radius(self):
        """Debilitating Bomb's reach in pixels (farther with Bigger Bomb)."""
        tiles = (SkillTree.BIGGER_BOMB_RADIUS_TILES if self.player.has_skill("bigger_bomb")
                 else SkillTree.DEBILITATING_BOMB_RADIUS_TILES)
        return tiles * Room.TILE_SIZE

    def throw_bomb(self, spot):
        """Throw the armed Debilitating Bomb at `spot` (lobbed there like a
        Fireball, kept inside the room); it bursts when it lands
        (burst_bomb). Its cooldown starts now."""
        player = self.player
        start = pygame.math.Vector2(player.sprite_center)
        target = self.fireball_target(spot)
        length = max(0.15, start.distance_to(target) / FIREBALL_SPEED)
        # ("stealth": Stealth Strike, this bomb's use ended Vanish: its burst gets the bonus)
        self.bombs.append({"start": start, "target": target, "time": 0.0, "length": length,
                           "stealth": "debilitating_bomb" in player.stealth_casts})
        player.armed_skill = None
        player.start_cooldown("debilitating_bomb")
        self.fire_held_back = True              # The throwing click doesn't also shoot
        Sound.play("orb_throw")

    def update_bombs(self, dt):
        for bomb in self.bombs:
            bomb["time"] += dt
            if bomb["time"] >= bomb["length"]:
                self.burst_bomb(bomb["target"], bomb.get("stealth", False))
        self.bombs = [b for b in self.bombs if b["time"] < b["length"]]
        for burst in self.bomb_bursts:
            burst[1] -= dt
        self.bomb_bursts = [b for b in self.bomb_bursts if b[1] > 0]
        for cloud in self.bomb_clouds:                 # Lingering Bomb: whatever's in the smoke
            cloud[1] -= dt
            for enemy in self.enemies_near(cloud[0], self.bomb_radius()):
                enemy.set_enfeebled(SkillTree.LINGERING_BOMB_ENFEEBLE)
                if self.player.has_skill("toxic_bomb"):
                    enemy.keep_poisoned()                   # (Toxic Bomb: the cloud poisons too)
        self.bomb_clouds = [c for c in self.bomb_clouds if c[1] > 0]

    def enemies_near(self, center, radius):
        """Every enemy that can be hit with any part of it within `radius` of `center`."""
        found = []
        for enemy in list(self.enemies):
            box = enemy.hitbox
            if not enemy.targetable or not enemy.is_alive:
                continue
            nearest = pygame.math.Vector2(min(max(center.x, box.left), box.right),
                                          min(max(center.y, box.top), box.bottom))
            if nearest.distance_to(center) <= radius:
                found.append(enemy)
        return found

    def burst_bomb(self, center, from_stealth=False):
        """A Debilitating Bomb lands: every enemy (bosses too) with any part
        within its reach (bomb_radius) of `center` is Enfeebled (and,
        with Explosive Bomb, hurt first; more if `from_stealth`: thrown out
        of Vanish, Stealth Strike; with Toxic Bomb, Poisoned too). With
        Lingering Bomb it leaves a smoke cloud there (update_bombs). Returns
        how many it reached."""
        player = self.player
        hit = 0
        for enemy in self.enemies_near(center, self.bomb_radius()):
            hit += 1
            if player.has_skill("explosive_bomb"):         # Explosive Bomb: it hurts too
                away = pygame.math.Vector2(enemy.hitbox.center) - center
                damage = round(SkillTree.EXPLOSIVE_BOMB_DAMAGE * self.skill_damage_factor(enemy, from_stealth))
                if enemy.take_damage(damage, away if away.length() else None):
                    self.on_enemy_killed(enemy)
                    continue
            enemy.set_enfeebled()
            if player.has_skill("toxic_bomb"):
                enemy.set_poisoned()                        # Toxic Bomb
        if player.has_skill("lingering_bomb"):             # Lingering Bomb: the smoke stays
            self.bomb_clouds.append([pygame.math.Vector2(center), SkillTree.LINGERING_BOMB_TIME])
        self.bomb_bursts.append([pygame.math.Vector2(center), FIREBALL_BLAST_TIME * 1.6])
        Sound.play("orb_burst")
        return hit

    def draw_bombs(self, world):
        """While the bomb's ready: its target at the cursor. Bombs in the
        air (a shadow, the bomb lobbed above it, its fuse sparking), and the
        cloud each bursts into."""
        radius = self.bomb_radius()
        if self.player.armed_skill == "debilitating_bomb" and not self.game_over:
            target = self.fireball_target()
            pulse = 0.5 + 0.5 * math.sin(pygame.time.get_ticks() / 150)
            area = pygame.Surface((2 * radius + 2, 2 * radius + 2), pygame.SRCALPHA)
            pygame.draw.circle(area, (*BOMB_TARGET_COLOR, round(35 + 25 * pulse)),
                               (radius + 1, radius + 1), radius)
            world.blit(area, area.get_rect(center=(round(target.x), round(target.y))))
            pygame.draw.circle(world, BOMB_TARGET_COLOR, target, radius, width=2)
            for angle in (0, 90, 180, 270):             # Crosshair ticks
                inner = pygame.math.Vector2(8, 0).rotate(angle)
                outer = pygame.math.Vector2(18, 0).rotate(angle)
                pygame.draw.line(world, BOMB_TARGET_COLOR, target + inner, target + outer, 2)
            pygame.draw.circle(world, BOMB_TARGET_COLOR, target, 3)
        for bomb in self.bombs:
            share = bomb["time"] / bomb["length"]
            ground = bomb["start"].lerp(bomb["target"], share)
            height = min(FIREBALL_MAX_ARC, FIREBALL_ARC * bomb["start"].distance_to(bomb["target"]))
            lift = 4 * height * share * (1 - share)
            shadow = pygame.Surface((FIREBALL_SIZE * 3, FIREBALL_SIZE * 1.4), pygame.SRCALPHA)
            pygame.draw.ellipse(shadow, (0, 0, 0, 90), shadow.get_rect())
            world.blit(shadow, shadow.get_rect(center=(round(ground.x), round(ground.y))))
            spot = ground - pygame.math.Vector2(0, lift)
            pygame.draw.circle(world, BOMB_COLORS[0], spot, FIREBALL_SIZE)
            pygame.draw.circle(world, BOMB_COLORS[2], spot, FIREBALL_SIZE, width=2)
            fuse = spot + pygame.math.Vector2(FIREBALL_SIZE * 0.6, -FIREBALL_SIZE * 0.9)
            pygame.draw.line(world, (190, 160, 110), spot + pygame.math.Vector2(3, -FIREBALL_SIZE + 2), fuse, 2)
            flicker = 2 + (pygame.time.get_ticks() // 60) % 3
            pygame.draw.circle(world, BOMB_FUSE_COLOR, fuse, flicker)
        for center, left in self.bomb_clouds:          # Lingering Bomb's smoke: drifting, thinning at the end
            fade = min(1.0, left / 1.0, (SkillTree.LINGERING_BOMB_TIME - left) / 0.4)
            alpha = round(95 * max(0.0, fade))
            cloud = pygame.Surface((2 * radius + 40, 2 * radius + 40), pygame.SRCALPHA)
            mid = pygame.math.Vector2(cloud.get_width() / 2, cloud.get_height() / 2)
            swirl = pygame.time.get_ticks() / 40
            for i, angle in enumerate(range(0, 360, 45)):
                wobble = 0.6 + 0.08 * math.sin(swirl / 9 + i)
                puff = mid + pygame.math.Vector2(radius * wobble, 0).rotate(angle + swirl / 6)
                pygame.draw.circle(cloud, (*BOMB_COLORS[1], alpha), puff, round(radius * 0.42))
            pygame.draw.circle(cloud, (*BOMB_COLORS[2], alpha), mid, round(radius * 0.7))
            world.blit(cloud, cloud.get_rect(center=(round(center.x), round(center.y))))
            pygame.draw.circle(world, (*BOMB_COLORS[2], ), center, radius, width=1)
        full = FIREBALL_BLAST_TIME * 1.6
        for center, left in self.bomb_bursts:
            grow = 1 - left / full
            alpha = round(170 * (1 - grow))
            cloud = pygame.Surface((2 * radius + 40, 2 * radius + 40), pygame.SRCALPHA)
            mid = pygame.math.Vector2(cloud.get_width() / 2, cloud.get_height() / 2)
            reach = radius * (0.4 + 0.6 * grow ** 0.5)
            for angle in range(0, 360, 40):             # Puffs of smoke billowing out
                puff = mid + pygame.math.Vector2(reach * 0.7, 0).rotate(angle + 20 * grow)
                pygame.draw.circle(cloud, (*BOMB_COLORS[1], alpha), puff, round(reach * 0.45))
            pygame.draw.circle(cloud, (*BOMB_COLORS[2], alpha), mid, round(reach * 0.6))
            world.blit(cloud, cloud.get_rect(center=(round(center.x), round(center.y))))
            pygame.draw.circle(world, BOMB_COLORS[3], center, round(radius * (0.5 + 0.5 * grow)),
                               width=max(1, round(3 * (1 - grow))))

    # --- Dark Night (Thief) ------------------------------------------------------- #
    def dark_night_range(self):
        """Dark Night's reach in pixels (farther with Encroaching Night)."""
        tiles = (SkillTree.ENCROACHING_NIGHT_RANGE_TILES if self.player.has_skill("encroaching_night")
                 else SkillTree.DARK_NIGHT_RANGE_TILES)
        return tiles * Room.TILE_SIZE

    def dark_night_targets(self):
        """The enemies Dark Night can strike: any part of them within its range."""
        return self.enemies_near(pygame.math.Vector2(self.player.hitbox.center), self.dark_night_range())

    def use_dark_night(self, point):
        """Dark Night's ready and the player's clicked: if it's on an enemy in
        range, it takes DARK_NIGHT_DAMAGE (Active Skill damage) and, if it
        isn't a boss, is Stunned DARK_NIGHT_STUN; the cooldown starts. A
        click anywhere else does nothing."""
        enemy = next((e for e in self.dark_night_targets()
                      if e.hitbox.inflate(WINDFALL_CLICK_SLACK, WINDFALL_CLICK_SLACK).collidepoint(point)
                      or e.rect.collidepoint(point)), None)
        self.fire_held_back = True              # (The click doesn't also shoot)
        if enemy is None:
            return False
        player = self.player
        player.armed_skill = None
        player.start_cooldown("dark_night")
        self.dark_night_flashes.append([pygame.math.Vector2(enemy.hitbox.center), DARK_NIGHT_FLASH])
        Sound.play("orb_burst")
        center = pygame.math.Vector2(enemy.hitbox.center)
        struck = [(enemy, 1.0)]
        if player.has_skill("lancing_night"):              # Lancing Night: the others nearby too
            struck += [(e, SkillTree.LANCING_NIGHT_SHARE) for e in self.enemies_near(
                center, SkillTree.LANCING_NIGHT_RADIUS_TILES * Room.TILE_SIZE) if e is not enemy]
        for target, share in struck:
            if target is not enemy:
                self.dark_night_flashes.append([pygame.math.Vector2(target.hitbox.center), DARK_NIGHT_FLASH * 0.7])
            damage = round(SkillTree.DARK_NIGHT_DAMAGE * share * self.skill_damage_factor(
                target, "dark_night" in player.stealth_casts))     # (Stealth Strike: used out of Vanish)
            if target.take_damage(damage, None):
                self.on_enemy_killed(target)
            else:
                target.set_stunned(SkillTree.DARK_NIGHT_STUN * share)      # (Bosses shrug it off)
        return True

    def draw_dark_night(self, world):
        """While Dark Night's ready: a band round the player at its range,
        and every enemy in it outlined (the one under the cursor brighter).
        Its bursts: darkness closing in on the one struck."""
        player = self.player
        if player.armed_skill == "dark_night" and not self.game_over:
            reach = self.dark_night_range()
            center = player.hitbox.center
            band = pygame.Surface((2 * reach + 4, 2 * reach + 4), pygame.SRCALPHA)
            mid = (reach + 2, reach + 2)
            pygame.draw.circle(band, (*DARK_NIGHT_COLOR, 22), mid, reach)
            pygame.draw.circle(band, (*DARK_NIGHT_COLOR, 70), mid, reach, width=10)
            pygame.draw.circle(band, (*DARK_NIGHT_COLOR, 200), mid, reach, width=2)
            world.blit(band, band.get_rect(center=center))
            cursor = self.to_room(pygame.mouse.get_pos())
            for enemy in self.dark_night_targets():
                outline = pygame.mask.from_surface(enemy.image).outline()
                if len(outline) > 2:
                    hovered = (enemy.hitbox.inflate(WINDFALL_CLICK_SLACK, WINDFALL_CLICK_SLACK).collidepoint(cursor)
                               or enemy.rect.collidepoint(cursor))
                    pygame.draw.lines(world, (235, 215, 255) if hovered else DARK_NIGHT_COLOR, True,
                                      [(enemy.rect.x + x, enemy.rect.y + y) for x, y in outline],
                                      3 if hovered else 2)
        for center, left in self.dark_night_flashes:
            share = left / DARK_NIGHT_FLASH
            r = max(2, round(46 * share))
            glow = pygame.Surface((2 * r + 2, 2 * r + 2), pygame.SRCALPHA)
            pygame.draw.circle(glow, (30, 10, 60, round(200 * share)), (r + 1, r + 1), r)
            pygame.draw.circle(glow, (*DARK_NIGHT_COLOR, round(230 * share)), (r + 1, r + 1), r, width=3)
            world.blit(glow, glow.get_rect(center=(round(center.x), round(center.y))))

    # --- Damage numbers ------------------------------------------------------------ #
    def on_enemy_damaged(self, enemy, amount, kind, where=None):
        """An enemy lost `amount` health (Enemy.report_damage): a number pops
        up over it, or, if the last one over it (of the same kind) came less
        than DAMAGE_NUMBER_MERGE ago, that one adds it on and starts over."""
        for number in reversed(self.damage_numbers):
            if number["enemy"] is enemy and number["kind"] == kind and number["since"] < DAMAGE_NUMBER_MERGE:
                number["amount"] += amount
                number["age"] = number["since"] = 0.0
                return
        if where is None:                   # (Over its health bar and the status icons above it)
            x, bottom = enemy.status_anchor()
            where = (x, bottom - ENEMY_STATUS_ICON_SIZE - 4)
        # (Others still fresh over it: this one starts higher, so they don't overlap)
        fresh = sum(1 for m in self.damage_numbers if m["enemy"] is enemy and m["age"] < 0.35)
        spot = pygame.math.Vector2(where) + (random.uniform(-10, 10), random.uniform(-4, 2) - 16 * fresh)
        self.damage_numbers.append({"enemy": enemy, "kind": kind, "amount": amount,
                                    "pos": spot, "age": 0.0, "since": 0.0})

    def update_damage_numbers(self, dt):
        for number in self.damage_numbers:
            number["age"] += dt
            number["since"] += dt
        self.damage_numbers = [n for n in self.damage_numbers if n["age"] < DAMAGE_NUMBER_TIME]

    def draw_damage_numbers(self, world):
        """Each number in its kind's color with a dark outline, rising and
        fading out over the last third of its time; a bigger font for big ones."""
        for number in self.damage_numbers:
            amount = number["amount"]
            text = str(max(1, round(amount)))
            crit = number["kind"] == "crit"
            if crit:
                text += "!"                 # (A critical hit's)
            font = self.damage_fonts[1 if amount >= DAMAGE_NUMBER_BIG or crit else 0]
            share = number["age"] / DAMAGE_NUMBER_TIME
            pop = 1.0 + 0.35 * max(0.0, 1 - number["age"] / 0.12)     # (A little bigger as it lands)
            face = font.render(text, True, DAMAGE_NUMBER_COLORS.get(number["kind"], (255, 255, 255)))
            edge = font.render(text, True, (25, 15, 20))
            image = pygame.Surface((face.get_width() + 4, face.get_height() + 4), pygame.SRCALPHA)
            for dx, dy in ((0, 2), (4, 2), (2, 0), (2, 4), (0, 0), (4, 4), (0, 4), (4, 0)):
                image.blit(edge, (dx, dy))
            image.blit(face, (2, 2))
            if pop > 1.0:
                image = pygame.transform.smoothscale(
                    image, (round(image.get_width() * pop), round(image.get_height() * pop)))
            image.set_alpha(round(255 * min(1.0, (1 - share) * 3)))
            y = number["pos"].y - DAMAGE_NUMBER_RISE * (1 - (1 - share) ** 2)     # (Fast, then slowing)
            world.blit(image, image.get_rect(midbottom=(round(number["pos"].x), round(y))))

    # --- Assassinate (Thief) ------------------------------------------------------- #
    def assassinate_targets(self):
        """The enemies Assassinate can strike: any missing health, anywhere."""
        return [e for e in self.enemies if e.targetable and e.is_alive and e.health < e.max_health]

    def assassinate_spot(self, enemy):
        """Where the player appears to strike `enemy`: just beside it, on
        their side if there's room (else round it), clear of walls; None if
        it's walled in all round."""
        player = self.player
        here = pygame.math.Vector2(player.hitbox.center)
        center = pygame.math.Vector2(enemy.hitbox.center)
        toward = here - center
        toward = toward.normalize() if toward.length_squared() else pygame.math.Vector2(1, 0)
        gap = max(enemy.hitbox.size) / 2 + max(player.hitbox.size) / 2 + 6
        inside = self.room.rect.inflate(-2 * Room.TILE_SIZE, -2 * Room.TILE_SIZE)
        for turn in (0, 45, -45, 90, -90, 135, -135, 180):
            spot = center + toward.rotate(turn) * gap
            box = player.hitbox.copy()
            box.center = (round(spot.x), round(spot.y))
            if box.collidelist(self.room.walls) == -1 and inside.contains(box):
                return spot
        return None

    def use_assassinate(self, point):
        """Assassinate's ready and the player's clicked: if it's on an enemy
        that's missing health, the player appears beside it for the strike
        (update_assassinate) and the cooldown starts. A click anywhere else
        (or on one walled in) does nothing."""
        self.fire_held_back = True              # (The click doesn't also shoot)
        enemy = next((e for e in self.assassinate_targets()
                      if e.hitbox.inflate(WINDFALL_CLICK_SLACK, WINDFALL_CLICK_SLACK).collidepoint(point)
                      or e.rect.collidepoint(point)), None)
        spot = self.assassinate_spot(enemy) if enemy is not None else None
        if spot is None:
            return False
        player = self.player
        player.armed_skill = None
        player.start_cooldown("assassinate")
        self.warp_flashes.append([pygame.math.Vector2(player.hitbox.center), WARP_FLASH_TIME, False])
        player.start_assassinate(enemy, spot)
        player.assassin["pin"] = pygame.math.Vector2(enemy.pos)     # (It's held here until the last slash)
        self.warp_flashes.append([pygame.math.Vector2(spot), WARP_FLASH_TIME, True])
        Sound.play("dash")
        return True

    def update_assassinate(self):
        """Assassinate under way: each slash lands ASSASSINATE_DAMAGE (Active
        Skill damage, worked out for that hit) on its frame; once all
        ASSASSINATE_HITS have played (or the last slash after its target's
        defeated), the player's sent back."""
        player = self.player
        strike = player.assassin
        if strike is None:
            return
        cycle = len(player.flash_frames["left"]) / SkillTree.ASSASSINATE_FPS if player.flash_frames else 0.45
        target = strike["target"]
        self.pin_assassinate_target()
        while (strike["hits"] < SkillTree.ASSASSINATE_HITS and not strike.get("done")
               and strike["time"] >= strike["hits"] * cycle + SkillTree.ASSASSINATE_HIT_FRAME / SkillTree.ASSASSINATE_FPS):
            strike["hits"] += 1
            if not (target.alive() and target.is_alive and target.targetable):
                strike["done"] = True           # (Gone: this slash is the last)
                break
            Sound.play("sword_slash")
            self.pops.append([pygame.math.Vector2(target.hitbox.center), ASSASSINATE_COLOR, POP_TIME])
            # (Stealth Strike: Vanish lasts until the strike's over, end_assassinate, so
            # every slash is dealt while invisible and skill_damage_factor adds its bonus)
            damage = round(SkillTree.ASSASSINATE_DAMAGE * self.skill_damage_factor(target))
            last = strike["hits"] == SkillTree.ASSASSINATE_HITS
            if last:
                strike["pin"] = None                    # (The last slash lets go, and knocks it back)
            if target.take_damage(damage, strike["dir"] if last else None):
                self.on_enemy_killed(target)
                strike["done"] = True
        finished = strike["time"] >= (strike["hits"] if strike.get("done") else SkillTree.ASSASSINATE_HITS) * cycle
        if finished or not player.is_alive:
            self.warp_flashes.append([pygame.math.Vector2(player.hitbox.center), WARP_FLASH_TIME, False])
            player.end_assassinate()
            self.warp_flashes.append([pygame.math.Vector2(player.hitbox.center), WARP_FLASH_TIME, True])

    def pin_assassinate_target(self):
        """Assassinate: its target's held where it was (no walking, no push)
        until the last slash (before and after the enemies move each frame)."""
        strike = self.player.assassin
        pin = strike.get("pin") if strike is not None else None
        target = strike["target"] if strike is not None else None
        if pin is not None and target.alive():
            target.pos.update(pin)
            target.hitbox.center = (round(pin.x), round(pin.y))
            target.knockback.update(0, 0)

    def draw_assassinate(self, world):
        """While Assassinate's ready: every enemy it can strike outlined (the
        one under the cursor brighter)."""
        if self.player.armed_skill != "assassinate" or self.game_over:
            return
        cursor = self.to_room(pygame.mouse.get_pos())
        for enemy in self.assassinate_targets():
            outline = pygame.mask.from_surface(enemy.image).outline()
            if len(outline) > 2:
                hovered = (enemy.hitbox.inflate(WINDFALL_CLICK_SLACK, WINDFALL_CLICK_SLACK).collidepoint(cursor)
                           or enemy.rect.collidepoint(cursor))
                pygame.draw.lines(world, (255, 210, 220) if hovered else ASSASSINATE_COLOR, True,
                                  [(enemy.rect.x + x, enemy.rect.y + y) for x, y in outline],
                                  3 if hovered else 2)

    # --- Awareness (Scholar) ---------------------------------------------------- #
    def shows_health_value(self, enemy):
        """True if Awareness shows `enemy`'s health over its bar: it's been
        hurt (so its bar is up) and it isn't a boss (that's on the boss bar)."""
        return (self.player.has_skill("awareness") and not enemy.IS_BOSS
                and enemy.is_alive and enemy.health < enemy.max_health and getattr(enemy, "visible", True))

    @staticmethod
    def health_text(enemy):
        health = max(0, enemy.health)
        shown = math.ceil(health) if health > 0 else 0
        return f"{shown} / {math.ceil(enemy.max_health)}"

    def indoor_silhouette(self):
        """How strongly this indoor room is shaded like the bridges (the
        biome's "silhouette": Heaven's), or 0 (outdoors, or another biome)."""
        if self.room.outdoor:
            return 0.0
        return getattr(self.biome, "silhouette", 0.0)

    def draw_enemy_health_value(self, world, enemy):
        """Awareness: the enemy's health, just over its health bar."""
        if not self.shows_health_value(enemy):
            return
        bar = enemy.health_bar_rect()
        font = self.health_value_font
        self.blit_outlined(world, font, self.health_text(enemy),
                           (bar.centerx, bar.top - font.get_height() // 2))

    @staticmethod
    def blit_outlined(surface, font, text, center):
        """`text` centered on `center`, white with a dark outline (so it
        reads over anything)."""
        outline = font.render(text, True, HEALTH_VALUE_OUTLINE)
        face = font.render(text, True, HEALTH_VALUE_COLOR)
        rect = face.get_rect(center=(round(center[0]), round(center[1])))
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (-1, 1), (1, -1)):
            surface.blit(outline, rect.move(dx, dy))
        surface.blit(face, rect)

    def bottom_layout(self, panel):
        """Where things go at the bottom of the side panel, from the bottom
        up: the consumable boxes and their label, then the active skill
        boxes (with room for a charge bar under them) and their label.
        Returns a dict of tops (y) and the top of it all ("top")."""
        size = CONSUMABLE_BOX
        label_height = self.font.get_height()
        consumables = panel.bottom - PANEL_PADDING - size
        consumables_label = consumables - label_height - 8
        skills = consumables_label - 14 - SKILL_BAR_GAP - SKILL_BAR_HEIGHT - size
        skills_label = skills - label_height - 8
        return {"consumables": consumables, "consumables_label": consumables_label,
                "skills": skills, "skills_label": skills_label, "top": skills_label}

    def draw_active_skills(self, panel):
        """Active Skills, just above the consumables, the same way: a box
        each (the same size, so four fit in a row) with the skill's icon and
        its number key in a cap in the corner. Its border is green when it
        can be used and gold while it's channeling or armed; with no
        charge left, the box is shaded over (shrinking as it recharges)
        with the seconds left. A skill with more than one charge has a bar
        under its box split into one segment per charge: full for each
        charge ready, and the next one filling up as it recharges."""
        player = self.player
        layout = self.bottom_layout(panel)
        size, gap = CONSUMABLE_BOX, CONSUMABLE_GAP
        left = panel.left + PANEL_PADDING
        label = self.font.render("ACTIVE SKILLS", True, PANEL_LABEL)
        self.screen.blit(label, (left, layout["skills_label"]))
        slots = player.active_skill_slots()
        if not slots:
            none = self.small_font.render("None", True, PANEL_DIM)
            self.screen.blit(none, (left, layout["skills"]))
            return
        for i, (key, skill, cooldown) in enumerate(slots[:SKILL_BOXES]):
            box = pygame.Rect(left + i * (size + gap), layout["skills"], size, size)
            self.panel_boxes.append((box, "skill", skill.id))
            charges = player.charges_left(skill.id)
            most = player.max_charges(skill.id)
            full = player.cooldown_for(skill.id)
            busy = player.channeling_skill == skill.id or player.armed_skill == skill.id
            pygame.draw.rect(self.screen, CONSUMABLE_BOX_BG, box, border_radius=6)
            icon = self.skill_icon(skill.id, size - 10)
            if charges == 0:
                icon = icon.copy()
                icon.set_alpha(110)
            self.screen.blit(icon, icon.get_rect(center=box.center))
            if charges == 0 and cooldown > 0:
                # Nothing left: shaded over until the next charge is back
                share = min(1.0, cooldown / full)
                shade = pygame.Surface((size, max(1, round(size * share))), pygame.SRCALPHA)
                shade.fill((0, 0, 0, 150))
                self.screen.blit(shade, (box.left, box.bottom - shade.get_height()))
            if busy:
                edge = ACTIVE_ARMED_COLOR
            elif player.skill_ready(skill.id):
                edge = ACTIVE_READY_COLOR
            else:
                edge = PANEL_BORDER
            pygame.draw.rect(self.screen, edge, box, 2, border_radius=6)
            number = self.small_font.render(str(key), True, CONSUMABLE_KEY_TEXT)
            cap = number.get_rect().inflate(8, 2)
            cap.topleft = (box.left - 4, box.top - 4)
            pygame.draw.rect(self.screen, CONSUMABLE_KEY_BG, cap, border_radius=3)
            self.screen.blit(number, number.get_rect(center=cap.center))
            if most > 1:
                self.draw_charge_bar(pygame.Rect(box.left, box.bottom + SKILL_BAR_GAP,
                                                 size, SKILL_BAR_HEIGHT),
                                     charges, most, cooldown, full)

    def status_info(self, item_id):
        """What a status (or buff) does, for its hover text: STATUS_INFO's,
        with what the player's upgrades add to it in [[ ]] (gold), e.g.
        Counter-Offensive's from Melee, Skill and Speed Counter."""
        text = STATUS_INFO.get(item_id, "")
        player = self.player
        if item_id == "miasmic":
            text = (f"Your max health is lowered by {round(Player.MIASMIC_SHARE * 100 * player.miasmic)}% "
                    f"({player.miasmic} of {Player.MIASMIC_MAX} stacks, "
                    f"{round(Player.MIASMIC_SHARE * 100)}% each). Nothing can cleanse it.")
        if item_id == "counter_offensive":
            if player.has_skill("melee_counter"):
                text += (f"\n[[With melee weapons, you gain <<+"
                         f"{round(SkillTree.COUNTER_OFFENSIVE_DAMAGE * (1 + SkillTree.MELEE_COUNTER_BONUS) * 100)}% "
                         f"normal attack damage>> instead.]]")
            if player.has_skill("skill_counter"):
                text += (f"\n[[You also gain <<+"
                         f"{round(SkillTree.COUNTER_OFFENSIVE_DAMAGE * (1 + SkillTree.SKILL_COUNTER_BONUS) * 100)}% "
                         f"Active Skill damage>>.]]")
            if player.has_skill("speed_counter"):
                text += f"\n[[You also gain <<+{round(SkillTree.SPEED_COUNTER_SPEED * 100)}% movement speed>>.]]"
            if player.has_skill("critical_counter"):
                text += (f"\n[[You also gain <<+{round(SkillTree.CRITICAL_COUNTER_RATE * 100)}% critical hit "
                         f"rate>> and <<+{round(SkillTree.CRITICAL_COUNTER_DAMAGE * 100)}% critical hit damage>>.]]")
            if player.counter_empowered:
                text += "\n[[Set off by Predictive Counter: every bonus is doubled.]]"
        if item_id == "intense_focus" and player.has_skill("raging_focus"):
            text = (f"You gain <<+{round(SkillTree.INTENSE_FOCUS_REDUCTION * player.intense_scale * 100)}% damage "
                    f"reduction>> and <<+{round(SkillTree.INTENSE_FOCUS_DAMAGE * player.intense_scale * 100)}% "
                    "damage>>.\n[[Doubled by Raging Focus.]]")
        return text

    def panel_tooltip_lines(self, kind, item_id):
        """What a hovered side-panel box's tooltip says: (title, key text,
        description, [(line, color)] of details: charges, cooldown left)."""
        player = self.player
        details = []
        if kind == "weapon":
            return self.weapon_tooltip_lines(Weapons.WEAPONS.get(item_id, player.weapon))
        if kind == "status":
            title, color = STATUS_STYLE.get(item_id, (item_id.title(), PANEL_TEXT))
            good = item_id in player.buffs
            left = player.buffs.get(item_id, player.statuses.get(item_id, 0.0))
            if item_id == "predictive_counter":
                good = True
                details.append(("Lasts until you're hit or the fight's over", CONSUMABLE_WAIT_COLOR))
            elif item_id == "cant_catch_me":
                good = True
                details.append(("Lasts until you take damage or the fight's over", CONSUMABLE_WAIT_COLOR))
            elif item_id in ("angelic_armor", "shield"):
                good = True
                details.append((f"{player.shield} shield left; 1 wears away every "
                                f"{SkillTree.ANGELIC_ARMOR_DECAY:g}s", CONSUMABLE_WAIT_COLOR))
            elif item_id == "sixth_sense":
                good = True
                details.append((f"{player.sixth_sense} stacks ({SkillTree.SIXTH_SENSE_COST} ignore a hit); "
                                "lost once the fight's over", CONSUMABLE_WAIT_COLOR))
            elif item_id == "distorted":
                details.append(("Lasts as long as the Devourer's void", CONSUMABLE_WAIT_COLOR))
                return (title, "Status", self.status_info(item_id), details)
            elif item_id == "miasmic":
                details.append(("Lasts until the Plague Doctor's fight is over", CONSUMABLE_WAIT_COLOR))
                return (title, "Status", self.status_info(item_id), details)
            else:
                details.append((f"Time left: {left:.1f}s", CONSUMABLE_WAIT_COLOR))
            return (title, "Buff" if good else "Ailment",
                    self.status_info(item_id), details)
        if kind == "consumable":
            item = Consumables.get(item_id)
            count = player.consumables.get(item_id, 0)
            wait = player.consumable_cooldowns.get(item_id, 0.0)
            details.append((f"Carrying {count}/{item.max_stack}", PANEL_TEXT if count else PANEL_DIM))
            if wait > 0:
                details.append((f"Cooldown: {wait:.1f}s left", CONSUMABLE_WAIT_COLOR))
            else:
                details.append(("Ready", ACTIVE_READY_COLOR))
            details.append((f"({item.cooldown:g}s cooldown after use)", PANEL_DIM))
            return item.name, f"[{item.key_name}]", item.description, details
        skill = player.skill_tree[item_id]
        key = player.active_skills.index(item_id) + 1
        charges = player.charges_left(item_id)
        most = player.max_charges(item_id)
        wait = player.cooldowns.get(item_id, 0.0)
        if most > 1:
            details.append((f"Charges: {charges}/{most}", PANEL_TEXT))
        if player.armed_skill == item_id:
            details.append(("Armed: attack to fire", ACTIVE_ARMED_COLOR))
        elif player.channeling_skill == item_id:
            channel = player.channel
            details.append((f"Channeling: {channel['length'] - channel['time']:.1f}s left",
                            ACTIVE_ARMED_COLOR))
        if wait > 0:
            what = "Next charge in" if charges > 0 else "Cooldown:"
            details.append((f"{what} {wait:.1f}s" + ("" if charges > 0 else " left"),
                            CONSUMABLE_WAIT_COLOR))
        elif player.channeling_skill != item_id and player.armed_skill != item_id:
            details.append(("Ready", ACTIVE_READY_COLOR))
        return skill.name, f"[{key}]", SkillTree.describe_active(item_id, player), details

    def weapon_tooltip_lines(self, weapon):
        """A weapon's tooltip: what it is, and its numbers (after the
        player's damage and attack speed bonuses, as they'd be with this
        weapon in hand: its own kind's Boons). The numbers Boons or skills
        have raised are gold, as skills' upgrades are in their tooltips."""
        player = self.player
        details = []
        mult, speed = player.damage_multiplier_for(weapon), player.attack_speed_for(weapon)
        held = weapon is player.weapon

        def up(text, factor):
            """`text` in gold ([[ ]]) if `factor` (what's raised it) isn't 1."""
            return f"[[{text}]]" if abs(factor - 1) > 1e-9 else text

        if weapon.beam is not None:
            beam = weapon.beam
            details.append((f"Damage: {up(f'{round(max(1, weapon.damage * mult), 2):g}', mult)} every "
                            f"{up(f'{beam['tick'] / speed:.2f}s', speed)}", PANEL_TEXT))
            if beam.get("ramp_time"):
                details.append((f"Ramps from {round(Weapons.BEAM_RAMP_START * 100)}% to "
                                f"{round(Weapons.BEAM_RAMP_MAX * 100)}% damage over {beam['ramp_time']:g}s "
                                "on one target", PANEL_TEXT))
            details.append((f"Range: {round(beam['range'] / Room.TILE_SIZE, 2):g} tiles", PANEL_TEXT))
            details.append((f"Overheats after {up(f'{round(player.beam_heat_time(beam), 2):g}s', Boons.beam_heat_factor(player))} "
                            f"of firing ({beam['overheat_time']:g}s to cool)", PANEL_TEXT))
            if held and player.overheated:
                details.append((f"Overheated: cooling, {player.heat * 100:.0f}% heat",
                                CONSUMABLE_WAIT_COLOR))
            elif held and player.heat > 0:
                details.append((f"Heat: {player.heat * 100:.0f}%", CONSUMABLE_WAIT_COLOR))
        else:
            def amount(value):              # e.g. 11, or 4.4 (a pellet with a Gun Boon)
                return f"{round(value, 1):g}"
            damage = up(amount(weapon.damage * mult), mult)
            if weapon.pellets is not None:
                blasts = f", {weapon.burst['count']} blasts a shot" if weapon.burst is not None else ""
                details.append((f"Damage: {damage} per pellet, {weapon.pellets['count']} "
                                f"pellets a blast{blasts}" if blasts else
                                f"Damage: {damage} per pellet, {weapon.pellets['count']} "
                                f"pellets a shot", PANEL_TEXT))
            elif weapon.seeking is not None:
                seek = weapon.seeking
                details.append((f"Damage: {damage} per bolt, {seek['count']} bolts a cast", PANEL_TEXT))
                details.append(("Bolts seek the nearest enemy", PANEL_TEXT))
                if seek.get("wreathe"):
                    details.append((f"Wreathes what it hits ({round(Enemy.ENEMY_WREATHED_DAMAGE * 100)}% more "
                                    f"damage taken for {Enemy.ENEMY_WREATHED_TIME:g}s)", PANEL_TEXT))
            elif weapon.orbs is not None:
                orbs = weapon.orbs
                details.append((f"Damage: {damage} per orb, {orbs['count']} orbs a cast", PANEL_TEXT))
                details.append((f"Orbs hold for {orbs['hold']:g}s before firing", PANEL_TEXT))
            elif weapon.split is not None:
                details.append((f"Damage: {damage}, then 4 shots of "
                                f"{up(amount(weapon.split['damage'] * mult), mult)}", PANEL_TEXT))
            elif weapon.one_shot:
                details.append(("Defeats whatever it strikes (a boss only down to its next stage)",
                                PANEL_TEXT))
                details.append(("Shatters after its first strike", PANEL_TEXT))
            elif weapon.melee is not None and weapon.melee.get("shape") == "thrust":
                melee = weapon.melee
                reach = up(f"{round(melee['reach'] * Boons.reach_factor(player), 2):g}",
                           Boons.reach_factor(player))
                width = up(f"{round(melee['head'] * Boons.thrust_width_factor(player) / Room.TILE_SIZE, 2):g}",
                           Boons.thrust_width_factor(player))
                details.append((f"Damage: {damage} a thrust (reaching {reach} tiles, "
                                f"{width} tiles wide)", PANEL_TEXT))
                lunge = up(f"{round(melee.get('lunge', 0) * Boons.lunge_factor(player), 2):g}",
                           Boons.lunge_factor(player))
                details.append((f"Lunges you {lunge} tiles forward", PANEL_TEXT))
                details.append(("Destroys enemy bullets it cuts", PANEL_TEXT))
            elif weapon.melee is not None:
                melee = weapon.melee
                arc = up(f"{round(melee['arc'] * Boons.sweep_factor(player), 1):g}", Boons.sweep_factor(player))
                reach = up(f"{round(melee['reach'] * Boons.reach_factor(player), 2):g}",
                           Boons.reach_factor(player))
                details.append((f"Damage: {damage} a slash ({arc}-degree arc, "
                                f"{reach} tiles)", PANEL_TEXT))
                details.append(("Destroys enemy bullets it cuts", PANEL_TEXT))
            elif weapon.bow is not None:
                bow = weapon.bow
                least = player.bow_arrow_damage(0.0, weapon)
                full = player.bow_arrow_damage(bow["charge_time"], weapon)
                drawn = mult * (1 + Boons.drawstring_bonus(player))     # (The Drawstring Boon: full draws)
                details.append((f"Damage: {up(amount(least), mult)}-{up(amount(full), drawn)} "
                                f"(fully drawn in {bow['charge_time']:g}s)", PANEL_TEXT))
                if bow.get("pierce"):
                    details.append((f"Pierce {bow['pierce']}: arrows pass through "
                                    f"{bow['pierce']} {'enemy' if bow['pierce'] == 1 else 'enemies'}",
                                    PANEL_TEXT))
            else:
                details.append((f"Damage: {damage}", PANEL_TEXT))
            every = up(f"{weapon.cooldown / speed:.2f}s", speed)
            details.append((f"Attacks every {every}" if weapon.melee is not None
                            else f"Fires every {every}" if weapon.bow is None
                            else f"Draw again after {every}", PANEL_TEXT))
        details.append((self.crit_tooltip_line(weapon), PANEL_TEXT))
        return weapon.name, f"{weapon.rarity.name} Weapon", weapon.description, details

    def crit_tooltip_line(self, weapon):
        """A weapon tooltip's Crit Rate Mod line: its own mod (a bow's, at no
        charge to fully drawn), then the player's crit rate with it in hand."""
        if not weapon.can_crit:
            return "Crit Rate Mod: can't crit (beam)"
        player = self.player

        def pct(share, sign=True):
            text = f"{share * 100:+.1f}" if sign else f"{share * 100:.1f}"
            return text.replace(".0", "") + "%"
        if weapon.bow is not None:
            full = weapon.bow["charge_time"]
            mod = f"{pct(weapon.crit_mod(0.0))} to {pct(weapon.crit_mod(full))} fully drawn"
            rate = (f"{pct(player.crit_rate_for(weapon, 0.0), False)}-"
                    f"{pct(player.crit_rate_for(weapon, full), False)}")
        else:
            mod = pct(weapon.crit_mod())
            rate = pct(player.crit_rate_for(weapon), False)
        # Gold, as other boosted numbers are, if anything's raising it (Critical
        # Rate Boons, Critical Counter)
        if Boons.crit_rate_bonus(player) or player.critical_counter_rate:
            rate = f"[[{rate}]]"
        return f"Crit Rate Mod: {mod} ({rate} crit rate)"

    @staticmethod
    def rich_lines(text, font, width):
        """Wrap `text` to `width` pixels, keeping its line breaks, into lines
        of words, each a list of (text, style) pieces: style "gold" between
        [[ and ]] (e.g. what a skill's upgrades changed or added), "green"
        between << and >> (a bonus the player gains), else None (see
        RichText; RichText.color picks the color). A word can be part
        marked, part not ("<<+10% damage>>." stays one word, with no gap)."""
        lines = []
        for paragraph in text.split("\n"):
            words = []
            joined = False          # Does the next piece carry on the last word?
            for piece, style in RichText.pieces(paragraph):
                for j, word in enumerate(piece.split()):
                    if j == 0 and joined and words and not piece[:1].isspace():
                        words[-1].append((word, style))
                    else:
                        words.append([(word, style)])
                joined = bool(piece) and not piece[-1:].isspace()
            line, line_width = [], 0
            space = font.size(" ")[0]
            for word in words:
                w = sum(font.size(part)[0] for part, _ in word)
                if line and line_width + space + w > width:
                    lines.append(line)
                    line, line_width = [], 0
                line_width += (space if line else 0) + w
                line.append(word)
            lines.append(line)
        return lines

    def draw_panel_tooltip(self):
        """While the mouse is over a box in the side panel (an Active Skill, a
        consumable, the weapon or a status): a box beside it with its name and
        key (or kind), what it does, and its details (panel_tooltip_lines:
        charges and cooldown left, time left, a weapon's numbers...)."""
        mouse = pygame.mouse.get_pos()
        hovered = next(((box, kind, item_id) for box, kind, item_id in self.panel_boxes
                        if box.collidepoint(mouse)), None)
        if hovered is None:
            return
        box, kind, item_id = hovered
        title, key, description, details = self.panel_tooltip_lines(kind, item_id)
        width = TOOLTIP_WIDTH
        pad = 12
        title_color = TOOLTIP_TITLE
        if kind == "weapon":                # (A weapon's name in its rarity's color)
            title_color = Weapons.rarity_color(Weapons.WEAPONS.get(item_id, self.player.weapon))
        key_text = self.small_font.render(key, True, PANEL_DIM)
        # The name, beside its key text (right-aligned) if both fit on one row; if not
        # (a long name, like "Double-Barrel Shotgun"), the key goes on its own row under
        # it, and a name too long even for the whole row wraps
        title_lines = self.wrap_text(title, self.font, width - 2 * pad)
        key_below = (len(title_lines) > 1
                     or self.font.size(title)[0] + 12 + key_text.get_width() > width - 2 * pad)
        title_texts = [self.font.render(line, True, title_color) for line in title_lines]
        title_height = sum(t.get_height() for t in title_texts) + (key_text.get_height() + 2 if key_below else 0)
        body = self.rich_lines(description, self.small_font, width - 2 * pad)
        # (Its numbers: [[ ]] parts gold, as in the description: what Boons
        # and skills have raised)
        extra = [(line, color) for text, color in details
                 for line in self.rich_lines(text, self.small_font, width - 2 * pad)]
        line_height = self.small_font.get_linesize()
        height = (pad + title_height + 6 + len(body) * line_height
                  + 8 + len(extra) * line_height + pad)
        tip = pygame.Rect(0, 0, width, height)
        tip.bottomleft = (PANEL_WIDTH + 8, box.bottom)      # Beside the panel, level with the box
        if kind in ("weapon", "status"):
            tip.topleft = (PANEL_WIDTH + 8, box.top)        # (higher up: hang down from it)
        tip.clamp_ip(self.screen.get_rect())
        shade = pygame.Surface(tip.size, pygame.SRCALPHA)
        pygame.draw.rect(shade, TOOLTIP_BG, shade.get_rect(), border_radius=8)
        self.screen.blit(shade, tip)
        pygame.draw.rect(self.screen, TOOLTIP_BORDER, tip, 1, border_radius=8)
        y = tip.top + pad
        if not key_below:
            self.screen.blit(key_text, key_text.get_rect(topright=(tip.right - pad, y + 3)))
        for text in title_texts:
            self.screen.blit(text, (tip.left + pad, y))
            y += text.get_height()
        if key_below:
            self.screen.blit(key_text, (tip.left + pad, y + 1))
            y += key_text.get_height() + 2
        y += 6
        space = self.small_font.size(" ")[0]
        for line in body:
            x = tip.left + pad
            for word in line:
                for part, gold in word:
                    text = self.small_font.render(part, True,
                                                  RichText.color(gold, PANEL_TEXT, TOOLTIP_UPGRADE))
                    self.screen.blit(text, (x, y))
                    x += text.get_width()
                x += space
            y += line_height
        y += 8
        for line, color in extra:
            x = tip.left + pad
            for word in line:
                for part, gold in word:
                    text = self.small_font.render(part, True, RichText.color(gold, color, TOOLTIP_UPGRADE))
                    self.screen.blit(text, (x, y))
                    x += text.get_width()
                x += space
            y += line_height

    def draw_charge_bar(self, bar, charges, most, cooldown, full):
        """A bar split into `most` segments: one full for each charge ready,
        then the one recharging filling up, then any others empty."""
        gap = 2
        width = (bar.width - gap * (most - 1)) / most
        for i in range(most):
            seg = pygame.Rect(round(bar.left + i * (width + gap)), bar.top, round(width), bar.height)
            pygame.draw.rect(self.screen, SKILL_BAR_BG, seg)
            if i < charges:
                pygame.draw.rect(self.screen, ACTIVE_READY_COLOR, seg)
            elif i == charges and cooldown > 0:
                filled = seg.copy()
                filled.width = round(seg.width * (1 - cooldown / full))
                if filled.width > 0:
                    pygame.draw.rect(self.screen, ACTIVE_COOLDOWN_COLOR, filled)

    def skill_icon(self, skill_id, size):
        """An Active Skill's icon (drawn; see SKILL_ICONS), cached."""
        key = (skill_id, size)
        if key not in self._skill_icons:
            surface = pygame.Surface((size, size), pygame.SRCALPHA)
            draw = SKILL_ICONS.get(skill_id)
            if draw is not None:
                draw(surface, size)
            else:                           # No drawn icon for it: its first letter
                name = self.player.skill_tree[skill_id].name
                letter = self.font.render(name[:1], True, PANEL_TEXT)
                surface.blit(letter, letter.get_rect(center=(size // 2, size // 2)))
            self._skill_icons[key] = surface
        return self._skill_icons[key]

    def draw_statuses(self, left, y):
        """STATUS: one row per status effect on the player, with an icon
        that empties as it runs out and the seconds left."""
        label = self.font.render("STATUS", True, PANEL_LABEL)
        self.screen.blit(label, (left, y))
        y += label.get_height() + 8
        player = self.player
        shown = [(name, player.statuses[name], player.status_fraction(name))
                 for name in sorted(player.statuses)]
        full_times = {**SkillTree.BUFF_TIMES, "haste": Consumables.HASTE_TIME,
                      "purifying_vapors": SpecialRooms.VAPORS_TIME}
        full_times["counter_offensive"] = player.counter_offensive_time     # (Enduring Counter)
        if player.predictive_ready and player.has_skill("predictive_counter"):
            shown.append(("predictive_counter", 0.0, 1.0))     # (Until the next hit: no time limit)
        if player.cant_catch_me_active:
            shown.append(("cant_catch_me", 0.0, 1.0))           # (Until the next damage: no time limit)
        if player.sixth_sense > 0 and player.has_skill("sixth_sense"):
            # (Full once there's enough to ignore a hit)
            shown.append(("sixth_sense", 0.0, min(1.0, player.sixth_sense / SkillTree.SIXTH_SENSE_COST)))
        if player.shield > 0:                                   # (A shield: emptying as it goes)
            icon = "angelic_armor" if player.shield_source == "angelic_armor" else "shield"
            shown.append((icon, 0.0, min(1.0, player.shield / max(1, player.shield_full))))
        if player.distorted:
            shown.insert(0, ("distorted", 0.0, 1.0))            # (No time limit: the void's)
        if player.miasmic:
            shown.insert(0, ("miasmic", 0.0, 1.0))              # (No time limit: the fight's)
        shown += [(name, left_time, min(1.0, left_time / full_times.get(name, left_time)))
                  for name, left_time in sorted(player.buffs.items())]   # (Frenzied Focus can go past full)
        if not shown:
            text = self.small_font.render("None", True, PANEL_TEXT)
            self.screen.blit(text, (left, y))
            return
        # Just the icons (each emptying as it runs out), in rows: hover one
        # for what it does and exactly how long it has left
        size, gap = STATUS_ICON_SIZE, 6
        per_row = max(1, (PANEL_WIDTH - 2 * PANEL_PADDING + gap) // (size + gap))
        for i, (name, seconds, fraction) in enumerate(shown):
            title, color = STATUS_STYLE.get(name, (name.title(), PANEL_TEXT))
            icon = pygame.Rect(left + (i % per_row) * (size + gap),
                               y + (i // per_row) * (size + gap), size, size)
            self.draw_status_icon(icon, name, color, fraction)
            if name == "sixth_sense":                   # Its stacks, in the corner
                count = self.small_font.render(str(player.sixth_sense), True, (255, 255, 255))
                back = count.get_rect(bottomright=icon.bottomright).inflate(4, 0)
                pygame.draw.rect(self.screen, (20, 20, 28), back, border_radius=4)
                self.screen.blit(count, count.get_rect(center=back.center))
            self.panel_boxes.append((icon, "status", name))

    def draw_status_icon(self, rect, name, color, fraction):
        """A round icon: a colored ring around the edge shrinks like a clock
        hand sweeping back as `fraction` (the time left) goes from 1 to 0;
        inside, on dark, the status's sprite (STATUS_SPRITES) or a symbol
        drawn in its color."""
        center = pygame.math.Vector2(rect.center)
        radius = rect.width // 2
        pygame.draw.circle(self.screen, (40, 40, 52), center, radius)
        if fraction > 0:
            steps = max(2, round(40 * fraction))
            points = [center] + [center + pygame.math.Vector2(0, -radius).rotate(360 * fraction * i / steps)
                                 for i in range(steps + 1)]
            pygame.draw.polygon(self.screen, color, points)
        inner = radius - STATUS_RING_WIDTH
        pygame.draw.circle(self.screen, (28, 28, 38), center, inner)     # Leaves just the ring
        pygame.draw.circle(self.screen, (230, 230, 240), center, radius, width=1)
        sprite = (self.icon_sprite(STATUS_SPRITES[name], 2 * inner - 2)
                  if name in STATUS_SPRITES else None)
        if sprite is not None:
            self.screen.blit(sprite, sprite.get_rect(center=rect.center))
            return
        ink = color                     # Drawn symbols, in the status's color
        if name == "miasmic":               # A cloud of miasma, and how many stacks
            for dx, dy, r in ((-4, 1, 4), (0, -2, 5), (4, 1, 4), (0, 3, 4)):
                pygame.draw.circle(self.screen, ink, (center.x + dx, center.y + dy), r)
            count = self.small_font.render(str(self.player.miasmic), True, (255, 255, 255))
            edge = self.small_font.render(str(self.player.miasmic), True, (20, 10, 30))
            spot = count.get_rect(bottomright=(rect.right + 3, rect.bottom + 3))
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                self.screen.blit(edge, spot.move(ox, oy))
            self.screen.blit(count, spot)
            return
        if name == "distorted":             # A spiral, twisting
            points = [center + pygame.math.Vector2(1.5 + 0.55 * k, 0).rotate(k * 34) for k in range(16)]
            pygame.draw.lines(self.screen, ink, False, points, 2)
            return
        if name == "frozen":
            for angle in (0, 60, 120):
                arm = pygame.math.Vector2(0, radius - 5).rotate(angle)
                pygame.draw.line(self.screen, ink, center - arm, center + arm, 2)
        elif name == "burning":
            pygame.draw.polygon(self.screen, ink, [(center.x - 5, center.y + 6),
                                                   (center.x, center.y - 8),
                                                   (center.x + 5, center.y + 6)])
        elif name == "electrified":                  # A lightning bolt
            pygame.draw.lines(self.screen, ink, False,
                              [(center.x + 3, center.y - 9), (center.x - 3, center.y),
                               (center.x + 3, center.y), (center.x - 3, center.y + 9)], 3)
        elif name == "purifying_vapors":             # Three wisps of vapor rising
            for dx in (-6, 0, 6):
                points = [(center.x + dx + 2 * math.sin(k * 1.3 + dx), center.y + 8 - k * 3)
                          for k in range(6)]
                pygame.draw.lines(self.screen, ink, False, points, 2)
        elif name == "sixth_sense":                    # An eye, open wide, a spark over it
            eye = pygame.Rect(0, 0, 16, 9)
            eye.center = (round(center.x), round(center.y + 2))
            pygame.draw.ellipse(self.screen, ink, eye, 2)
            pygame.draw.circle(self.screen, ink, eye.center, 2)
            pygame.draw.line(self.screen, ink, (center.x, center.y - 9), (center.x, center.y - 5), 2)
        elif name == "cant_catch_me":                  # A running streak: three speed lines and a chevron
            for dy in (-5, 0, 5):
                pygame.draw.line(self.screen, ink, (center.x - 8, center.y + dy), (center.x - 1, center.y + dy), 2)
            pygame.draw.lines(self.screen, ink, False, [(center.x + 1, center.y - 6), (center.x + 7, center.y),
                                                        (center.x + 1, center.y + 6)], 2)
        elif name == "predictive_counter":             # A shield with an eye
            pygame.draw.polygon(self.screen, ink, [(center.x - 7, center.y - 7), (center.x + 7, center.y - 7),
                                                   (center.x + 7, center.y + 1), (center.x, center.y + 8),
                                                   (center.x - 7, center.y + 1)], 2)
            pygame.draw.circle(self.screen, ink, (center.x, center.y - 1), 2)
        elif name == "combo_step":                     # A dash streak through a cross
            pygame.draw.line(self.screen, ink, (center.x - 7, center.y + 6), (center.x + 7, center.y - 6), 3)
            pygame.draw.line(self.screen, ink, (center.x - 6, center.y - 5), (center.x + 6, center.y + 5), 2)
        elif name == "final_focus":                    # A ring with a bright heart
            pygame.draw.circle(self.screen, ink, center, 7, width=2)
            pygame.draw.circle(self.screen, ink, center, 3)
        elif name == "flow_of_battle":                 # Two flowing waves
            for dy in (-3, 3):
                points = [(center.x - 8 + k * 2, center.y + dy + 2 * math.sin(k * 0.9)) for k in range(9)]
                pygame.draw.lines(self.screen, ink, False, points, 2)
        elif name == "vanish":                         # A head inside a dotted ring
            for k in range(0, 360, 40):
                a = math.radians(k)
                pygame.draw.circle(self.screen, ink, (round(center.x + 7 * math.cos(a)),
                                                      round(center.y + 7 * math.sin(a))), 1)
            pygame.draw.circle(self.screen, ink, (center.x, center.y - 1), 3, 1)
        elif name == "intense_focus":                  # A narrowed eye
            pygame.draw.ellipse(self.screen, ink, (center.x - 8, center.y - 4, 16, 8), 2)
            pygame.draw.circle(self.screen, ink, center, 3)
        elif name == "counter_offensive":              # Two crossed blades
            for d in (-1, 1):
                pygame.draw.line(self.screen, ink, (center.x - 7 * d, center.y + 7),
                                 (center.x + 6 * d, center.y - 6), 3)
                pygame.draw.line(self.screen, ink, (center.x - 7 * d + 3 * d, center.y + 2),
                                 (center.x - 2 * d, center.y + 7), 2)
        elif name == "purging_prayer":                 # A plus
            pygame.draw.line(self.screen, ink, (center.x - 6, center.y), (center.x + 6, center.y), 3)
            pygame.draw.line(self.screen, ink, (center.x, center.y - 6), (center.x, center.y + 6), 3)
        elif name == "avoidance":                    # A dash streak and an arrow
            for dy in (-4, 0, 4):
                pygame.draw.line(self.screen, ink, (center.x - 8, center.y + dy),
                                 (center.x - 2 - abs(dy), center.y + dy), 2)
            pygame.draw.lines(self.screen, ink, False,
                              [(center.x + 1, center.y - 6), (center.x + 7, center.y),
                               (center.x + 1, center.y + 6)], 3)
        elif name == "haste":                        # Two chevrons
            for dx in (-4, 3):
                pygame.draw.lines(self.screen, ink, False,
                                  [(center.x + dx - 3, center.y - 6), (center.x + dx + 3, center.y),
                                   (center.x + dx - 3, center.y + 6)], 3)
        elif name == "shield":                       # A shield
            pygame.draw.polygon(self.screen, ink, [(center.x - 6, center.y - 7), (center.x + 6, center.y - 7),
                                                   (center.x + 6, center.y + 1), (center.x, center.y + 8),
                                                   (center.x - 6, center.y + 1)], 2)
        elif name == "dazzled":                      # A four-pointed glint, a dot beside it
            for ray, length in (((0, -1), 9), ((0, 1), 9), ((-1, 0), 7), ((1, 0), 7)):
                tip = center + pygame.math.Vector2(ray) * length
                side = pygame.math.Vector2(ray).rotate(90) * 2.5
                pygame.draw.polygon(self.screen, ink, [center + side, center - side, tip])
            pygame.draw.circle(self.screen, ink, (round(center.x + 7), round(center.y - 7)), 2)
        elif name == "enfeebled":                    # A broken sword, pointing down
            pygame.draw.line(self.screen, ink, (center.x, center.y - 8), (center.x, center.y - 1), 3)
            pygame.draw.line(self.screen, ink, (center.x + 1, center.y + 2), (center.x, center.y + 8), 3)
            pygame.draw.line(self.screen, ink, (center.x - 5, center.y - 4), (center.x + 5, center.y - 4), 2)
        elif name == "wreathed":                     # A small sun: a ring of rays
            for angle in range(0, 360, 45):
                ray = pygame.math.Vector2(0, -1).rotate(angle)
                pygame.draw.line(self.screen, ink, center + ray * 6, center + ray * 10, 2)
            pygame.draw.circle(self.screen, ink, center, 4)
        elif name == "angelic_armor":                # A filled shield under a halo
            pygame.draw.polygon(self.screen, ink, [(center.x - 6, center.y - 4), (center.x + 6, center.y - 4),
                                                   (center.x + 6, center.y + 3), (center.x, center.y + 9),
                                                   (center.x - 6, center.y + 3)])
            pygame.draw.ellipse(self.screen, (255, 225, 120), (center.x - 5, center.y - 10, 10, 4), 1)
        elif name == "benediction":                  # A widening ring
            pygame.draw.circle(self.screen, ink, center, 7, width=2)
            pygame.draw.circle(self.screen, ink, center, 2)
        elif name == "poisoned":                     # A drop
            pygame.draw.circle(self.screen, ink, (center.x, center.y + 3), 5)
            pygame.draw.polygon(self.screen, ink, [(center.x - 5, center.y + 2),
                                                   (center.x, center.y - 8),
                                                   (center.x + 5, center.y + 2)])

    # --- Pause menu -------------------------------------------------------- #
    def set_paused(self, paused):
        """Open or close the pause menu. The music keeps playing, turned
        down while the menu is open (Sound.MUFFLED_VOLUME)."""
        if paused == self.paused:
            return
        self.paused = paused
        self.selected_skill = None          # Nothing picked when the menu opens
        Sound.muffle_music(paused)
        if not paused:
            self.fire_held_back = True      # Until the mouse button is let go

    def pause_layout(self):
        """Where everything in the pause menu goes:
        {"panel", "buttons": {"resume": Rect, "menu": Rect, "quit": Rect}, "tree": Rect,
         "info": Rect, "nodes": {skill id: (x, y)}, "tabs": {tab key: Rect}}."""
        # It fills the main panel (where the room is shown); the side panel
        # stays visible beside it
        main = pygame.Rect(ROOM_OFFSET, (ROOM_WIDTH, ROOM_HEIGHT))
        panel = main.inflate(-2 * PAUSE_MARGIN, -2 * PAUSE_MARGIN)
        left = panel.left + 30
        buttons = {}
        y = panel.top + 110
        for key in ("resume", "menu", "quit"):
            buttons[key] = pygame.Rect((left, y), BUTTON_SIZE)
            y += BUTTON_SIZE[1] + 18
        tree_area = pygame.Rect(left + BUTTON_SIZE[0] + 40, panel.top + 64, 0, 0)
        tree_area.width = panel.right - 30 - tree_area.left
        tree_area.height = panel.bottom - 24 - tree_area.top
        # Details of the picked skill: in the left column, under the buttons
        # (level and skill points are on the side panel)
        info_top = buttons["quit"].bottom + 24
        info = pygame.Rect(left - 8, info_top, BUTTON_SIZE[0] + 16, panel.bottom - 56 - info_top)
        # Spread the tree's grid over its area
        tree = self.player.skill_tree
        cols = [s.pos[0] for s in tree] or [0]      # (or [0]: a tree with no skills yet)
        rows = [s.pos[1] for s in tree] or [0]
        pad = SKILL_RADIUS + 30
        def place(value, low, high, start, size, most):
            """Spread low..high over the area, no more than `most` pixels per
            grid step (so a small tree stays compact), starting from the top
            (rows) or centered (columns)."""
            if high == low:
                return start + size / 2 if most == SKILL_COL_GAP else start + pad
            step = min((size - 2 * pad) / (high - low), most)
            used = step * (high - low)
            first = start + pad if most == SKILL_ROW_GAP else start + (size - used) / 2
            return first + (value - low) * step
        nodes = {s.id: (round(place(s.pos[0], min(cols), max(cols), tree_area.left, tree_area.width, SKILL_COL_GAP)),
                        round(place(s.pos[1], min(rows), max(rows), tree_area.top, tree_area.height, SKILL_ROW_GAP)))
                 for s in tree}
        # A split pair shares a spot: put the halves side by side, touching
        for s in tree:
            if s.split_side:
                x, y = nodes[s.id]
                nodes[s.id] = (x + (SKILL_RADIUS if s.split_side == "right" else -SKILL_RADIUS), y)
        # The tabs, along the top of the right side
        tabs = {}
        x = tree_area.left
        for key in PAUSE_TABS:
            width = self.font.size(self.pause_tab_name(key))[0] + 32
            tabs[key] = pygame.Rect(x, panel.top + 20, width, TAB_HEIGHT)
            x += width + TAB_GAP
        return {"panel": panel, "buttons": buttons, "tree": tree_area,
                "info": info, "nodes": nodes, "tabs": tabs}

    def pause_tab_name(self, key):
        if key == "skills":
            return f"{self.player.skill_tree.name} Skill Tree"
        if key == "quest":
            return "Quest Items"
        if key == "stats":
            return "Stats"
        return "Boons"

    def skill_at(self, point, layout=None):
        """The id of the skill node under `point` (screen), or None."""
        layout = layout or self.pause_layout()
        for skill_id, center in layout["nodes"].items():
            if (abs(point[0] - center[0]) <= SKILL_RADIUS
                    and abs(point[1] - center[1]) <= SKILL_RADIUS):
                return skill_id
        return None

    @staticmethod
    def branch_path(start, end, bend=None, entry=0):
        """Right-angled path for a branch from a skill (at `start`) down to
        the next tier (`end`): straight down from the first, across at
        height `bend` (default: just above the second), then down into it
        (`entry` pixels off its middle: a skill with several branches into
        it takes each at its own spot, so they don't run together)."""
        end = (end[0] + entry, end[1])
        top = start[1] + SKILL_RADIUS
        bottom = end[1] - SKILL_RADIUS
        if bend is None:
            bend = bottom - SKILL_BEND_GAP
        bend = max(top + 4, min(bend, bottom - 4))
        if abs(bend - top) < 1:
            bend = top + 4
        if start[0] == end[0]:
            return [(start[0], top), (end[0], bottom)]
        return [(start[0], top), (start[0], bend), (end[0], bend), (end[0], bottom)]

    @staticmethod
    def tree_branches(tree, nodes):
        """The branches to draw, as (from spot, to spot) pairs, plus each
        spot's screen point and the skills in it. A spot is one skill, except
        that a split pair is a single spot at the join between its halves, so
        the pair has one line coming in from each parent and one going out to
        each child, instead of one per half."""
        def spot(skill):
            return min(skill.id, *skill.excludes) if skill.split_side else skill.id
        members = {}
        for skill in tree:
            members.setdefault(spot(skill), []).append(skill.id)
        points = {key: (round(sum(nodes[m][0] for m in ids) / len(ids)), nodes[ids[0]][1])
                  for key, ids in members.items()}
        branches = []
        for parent, child in tree.links():
            branch = (spot(parent), spot(child))
            if branch not in branches:
                branches.append(branch)
        return branches, points, members

    def branch_bends(self, branches, nodes):
        """Height of the across-part of every branch: {(from spot, to spot): y}
        (see tree_branches).
        Each skill's branches into a tier share one bar (so a split reads as
        one line fanning out), but bars from different skills that would
        overlap or touch are stacked at different heights between the tiers,
        instead of all merging into one line."""
        rows = sorted({y for _, y in nodes.values()})
        label_room = SKILL_RADIUS + 3 + 2 * self.skill_font.get_linesize() + 4

        def bar_row(parent, child):
            """The tier the branch's across-part runs just above: the
            child's, or for a branch that skips tiers, the one right below
            the parent (it turns early, then drops straight down)."""
            below = [r for r in rows if r > nodes[parent][1]]
            return below[0] if below else nodes[child][1]

        spans = {}                      # (bar row y, parent) -> [left, right]
        for parent, child in branches:
            key = (bar_row(parent, child), parent)
            xs = (nodes[parent][0], nodes[child][0])
            left, right = spans.get(key, (min(xs), max(xs)))
            spans[key] = (min(left, *xs), max(right, *xs))
        bends = {}
        for row in {k[0] for k in spans}:
            in_row = sorted(((span, parent) for (r, parent), span in spans.items() if r == row),
                            key=lambda item: item[0][0])
            # Greedy stacking: each bar takes the highest level that's free there
            level_ends, levels = [], {}
            for (left, right), parent in in_row:
                for level, end in enumerate(level_ends):
                    if end < left - 3:
                        level_ends[level] = right
                        break
                else:
                    level = len(level_ends)
                    level_ends.append(right)
                levels[parent] = level
            lowest = row - SKILL_RADIUS - SKILL_BEND_GAP
            above = [r for r in rows if r < row]
            highest = (above[-1] + label_room) if above else lowest
            count = len(level_ends)
            step = min(SKILL_BEND_STEP, (lowest - highest) / (count - 1)) if count > 1 else 0
            if count > 1:
                step = max(step, SKILL_BEND_MIN_STEP)   # (A tight tree: still kept apart, never merged)
            for parent, level in levels.items():
                bends[(parent, row)] = lowest - (count - 1 - level) * step
        return {(parent, child): bends[(parent, bar_row(parent, child))]
                for parent, child in branches}

    def debug_max_level(self):
        """Debug (F4): the player jumps to DEBUG_LEVEL with its skill points.
        Pressed again (already there): every skill in the tree is unlocked."""
        if self.player.level >= DEBUG_LEVEL:
            self.debug_unlock_all()
            return
        self.player.set_level(DEBUG_LEVEL)
        print(f"Debug: level {self.player.level}, {self.player.skill_points} skill points. "
              "Press F4 again to unlock every skill.")

    def debug_unlock_all(self):
        """Debug (second F4): unlock every skill the player can reach, the
        usual way (so their unlock effects and Active Skill keys happen),
        topping up skill points as needed. Of an either/or pair (e.g. Dark
        or Light Vestments), the first in the tree is taken."""
        player = self.player
        tree = player.skill_tree
        unlocked = 0
        while True:
            reachable = [skill for skill in tree
                         if player.skill_status(skill.id) in ("available", "unaffordable")]
            if not reachable:
                break
            for skill in reachable:
                if player.skill_status(skill.id) not in ("available", "unaffordable"):
                    continue                # (An either/or pick just ruled it out)
                player.skill_points = max(player.skill_points, skill.cost)
                if player.unlock_skill(skill.id):
                    unlocked += 1
        skipped = [skill.name for skill in tree if skill.id not in player.unlocked_skills]
        Sound.play("skill_unlock")
        print(f"Debug: unlocked {unlocked} skills"
              + (f" (not taken, either/or: {', '.join(skipped)})" if skipped else "") + ".")

    def handle_pause_event(self, event):
        """Input while paused. Returns True if the menu used the event."""
        if DEBUG and event.type == pygame.KEYDOWN and event.key == pygame.K_F4:
            self.debug_max_level()                  # Handy while in the skill tree
            return True
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_p):
            self.set_paused(False)
            return True
        if event.type == pygame.KEYDOWN and event.key == pygame.K_TAB:
            self.switch_pause_tab(PAUSE_TABS[(PAUSE_TABS.index(self.pause_tab) + 1)
                                             % len(PAUSE_TABS)])
            return True
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            layout = self.pause_layout()
            tab = next((key for key, rect in layout["tabs"].items()
                        if rect.collidepoint(event.pos)), None)
            if tab is not None:
                self.switch_pause_tab(tab)
            elif layout["buttons"]["resume"].collidepoint(event.pos):
                Sound.play("menu_select")
                self.set_paused(False)
            elif layout["buttons"]["menu"].collidepoint(event.pos):
                # Back to the main menu: the run can be continued from where
                # it was last saved (the start of this floor, if it isn't the
                # first)
                Sound.play("menu_select")
                self.set_paused(False)
                self.open_main_menu()
            elif layout["buttons"]["quit"].collidepoint(event.pos):
                Sound.play("menu_select")
                pygame.time.wait(QUIT_SOUND_DELAY)      # Let the sound play first
                self.running = False
            elif self.pause_tab == "skills":
                # Clicking a skill picks it (its details show below the tree;
                # clicking empty space clears that). If it can be bought,
                # keeping the click held starts unlocking it (see
                # update_pause_menu); letting go early cancels.
                skill_id = self.skill_at(event.pos, layout)
                self.selected_skill = skill_id
                if skill_id:
                    Sound.play("menu_select")
                    if self.player.skill_status(skill_id) == "available":
                        self.skill_hold = {"id": skill_id, "time": 0.0}
            return True
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.skill_hold = None
            return True
        return event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP)

    def switch_pause_tab(self, tab):
        if tab != self.pause_tab:
            Sound.play("menu_select")
            self.pause_tab = tab
            self.skill_hold = None
            self.selected_skill = None

    def update_pause_menu(self, dt):
        """While the menu is open: a click held on a skill for SKILL_HOLD_TIME
        unlocks it (moving off the skill or letting go cancels)."""
        hold = self.skill_hold
        if hold is None:
            return
        if (not pygame.mouse.get_pressed()[0]
                or self.skill_at(pygame.mouse.get_pos()) != hold["id"]):
            self.skill_hold = None
            return
        hold["time"] += dt
        if hold["time"] >= SKILL_HOLD_TIME:
            self.skill_hold = None
            if self.player.unlock_skill(hold["id"]):
                Sound.play("skill_unlock")
                print(f"Unlocked {self.player.skill_tree[hold['id']].name}.")

    def draw_pause_menu(self):
        """The pause menu over the (frozen) game, filling the main panel
        (the side panel stays visible): the floor, and the resume / main menu
        / quit buttons on the left; on the right, the open tab (the skill
        tree, Boons, Stats or Quest Items); and in the box under the buttons,
        details of the skill clicked on (or what the tab shows)."""
        shade = pygame.Surface((ROOM_WIDTH, ROOM_HEIGHT), pygame.SRCALPHA)
        shade.fill(PAUSE_SHADE)
        self.screen.blit(shade, ROOM_OFFSET)
        layout = self.pause_layout()
        panel = layout["panel"]
        pygame.draw.rect(self.screen, PAUSE_BG, panel, border_radius=10)
        pygame.draw.rect(self.screen, PAUSE_BORDER, panel, width=2, border_radius=10)
        mouse = pygame.mouse.get_pos()
        player = self.player

        title = self.big_font.render("PAUSED", True, (235, 235, 245))
        self.screen.blit(title, (panel.left + 30, panel.top + 24))
        depth = self.small_font.render(f"Floor {Biome.floor_label(Progression.depth)} of {Biome.FINAL_FLOOR}",
                                       True, PANEL_LABEL)
        self.screen.blit(depth, (panel.left + 32, panel.top + 24 + title.get_height() + 2))
        for key, rect in layout["buttons"].items():
            hover = rect.collidepoint(mouse)
            pygame.draw.rect(self.screen, BUTTON_HOVER if hover else BUTTON_BG, rect, border_radius=6)
            pygame.draw.rect(self.screen, PAUSE_BORDER, rect, width=2, border_radius=6)
            label = self.font.render(PAUSE_BUTTON_LABELS[key], True, (235, 235, 245))
            self.screen.blit(label, label.get_rect(center=rect.center))
        hint = self.small_font.render("ESC to resume   TAB: switch tab", True, PANEL_LABEL)
        self.screen.blit(hint, (layout["buttons"]["quit"].left, panel.bottom - 40))

        self.draw_pause_tabs(layout, mouse)
        if self.pause_tab == "boons":
            self.draw_boons_tab(layout)
            return
        if self.pause_tab == "quest":
            self.draw_quest_tab(layout)
            return
        if self.pause_tab == "stats":
            self.draw_stats_tab(layout)
            return

        # The tree
        tree = player.skill_tree
        tree_area = layout["tree"]
        # Key to the shapes (under the tabs, so they never overlap)
        x = panel.right - 30
        key_y = max(rect.bottom for rect in layout["tabs"].values()) + 8
        for kind in reversed(list(SKILL_KIND_NAMES)):
            label = self.small_font.render(SKILL_KIND_NAMES[kind], True, PANEL_LABEL)
            x -= label.get_width()
            self.screen.blit(label, (x, key_y))
            mid_y = key_y + label.get_height() // 2
            if kind == "split":                 # Two joined squares, slashed
                x -= 22
                for dx in (-7, 7):
                    self.draw_skill_shape("passive", (x + dx, mid_y), (60, 60, 78), PANEL_LABEL, radius=7)
                pygame.draw.line(self.screen, SPLIT_SLASH_COLOR, (x + 5, mid_y - 10), (x - 5, mid_y + 10), 2)
                x -= 24
            else:
                x -= 16
                self.draw_skill_shape(kind, (x, mid_y), (60, 60, 78), PANEL_LABEL, radius=8)
                x -= 22
        nodes = layout["nodes"]
        unlocked = player.unlocked_skills
        # Branches: right angles, tier to tier. Brighter ones go on top
        # where they share a stretch.
        # A split pair is one spot: lit once either half is taken.
        branches, points, members = self.tree_branches(tree, nodes)
        taken = {key for key, ids in members.items() if any(m in unlocked for m in ids)}
        links = []
        for parent, child in branches:
            if parent in taken and child in taken:
                links.append((2, SKILL_LINK_ON, 5, parent, child))
            elif parent in taken:
                links.append((1, SKILL_LINK_OPEN, 3, parent, child))
            else:
                links.append((0, SKILL_LINK_OFF, 3, parent, child))
        bends = self.branch_bends(branches, points)
        # A skill with several branches into it: each comes in at its own
        # spot along its top (left to right, as the skills they're from)
        entries = {}
        for child in {c for _, c in branches}:
            parents = sorted((p for p, c in branches if c == child), key=lambda p: points[p][0])
            for i, parent in enumerate(parents):
                entries[(parent, child)] = round((i - (len(parents) - 1) / 2) * SKILL_ENTRY_GAP)
        for _, color, width, parent, child in sorted(links, key=lambda l: l[0]):
            path = self.branch_path(points[parent], points[child], bends[(parent, child)],
                                    entries[(parent, child)])
            pygame.draw.lines(self.screen, color, False, path, width)
            for corner in path[1:-1]:           # Square off the joints
                pygame.draw.rect(self.screen, color, pygame.Rect(0, 0, width, width).move(
                    corner[0] - width // 2, corner[1] - width // 2))
        selected = self.selected_skill
        small = self.small_font
        if not tree.skills:                     # A class whose skills are still to come
            soon = self.font.render("No skills yet: coming soon.", True, PANEL_LABEL)
            self.screen.blit(soon, soon.get_rect(center=tree_area.center))
        for skill in tree:
            center = nodes[skill.id]
            status = player.skill_status(skill.id)
            ring = (255, 255, 255) if skill.id == selected else (
                (150, 255, 180) if status == "available" else PAUSE_BORDER)
            hold = (min(1.0, self.skill_hold["time"] / SKILL_HOLD_TIME)
                    if self.skill_hold and self.skill_hold["id"] == skill.id else 0.0)
            self.draw_skill_shape(skill.kind, center, SKILL_COLORS[status], ring, hold)
            if skill.split_side == "right":
                # A slash through the join of a split pair
                jx = center[0] - SKILL_RADIUS
                pygame.draw.line(self.screen, SPLIT_SLASH_COLOR,
                                 (jx + SKILL_RADIUS * 0.6, center[1] - SKILL_RADIUS - 5),
                                 (jx - SKILL_RADIUS * 0.6, center[1] + SKILL_RADIUS + 5), 3)
            node_font = self.skill_font
            cost = node_font.render(str(skill.cost), True,
                                    (30, 30, 30) if status == "unlocked" else (230, 230, 240))
            self.screen.blit(cost, cost.get_rect(center=center))
            # Names wider than a node's spacing go on two lines
            color = (235, 235, 245) if status != "locked" else (120, 120, 140)
            text = skill.name if skill.label is None else skill.label
            if not text:
                continue                    # (The other half of a split carries the label)
            label_x = center[0] + (SKILL_RADIUS if skill.split_side == "left" else 0)
            words = text.split()
            lines = [text]
            if len(words) > 1 and node_font.size(text)[0] > SKILL_LABEL_WIDTH:
                # Split where the two lines come out most even
                splits = [(" ".join(words[:i]), " ".join(words[i:])) for i in range(1, len(words))]
                lines = list(min(splits, key=lambda pair: max(node_font.size(pair[0])[0],
                                                              node_font.size(pair[1])[0])))
            y = center[1] + SKILL_RADIUS + 3
            for line in lines:
                # On a backing, so a branch running down behind it is hidden
                label = node_font.render(line, True, color, PAUSE_BG)
                self.screen.blit(label, label.get_rect(midtop=(label_x, y)))
                y += label.get_height()

        # Details of the skill clicked on
        info = layout["info"]
        pygame.draw.rect(self.screen, (32, 32, 44), info, border_radius=6)
        pygame.draw.rect(self.screen, PAUSE_BORDER, info, width=1, border_radius=6)
        width = info.width - 20
        x = info.left + 10
        def write(text, font, color, y):
            """Draw `text` wrapped to the box; returns the y below it."""
            for line in self.wrap_text(text, font, width):
                self.screen.blit(font.render(line, True, color), (x, y))
                y += font.get_linesize()
            return y
        if selected is None:
            write("Click a skill to see what it does; hold the click to unlock it."
                  if tree.skills else f"The {tree.name}'s skills are still to come.",
                  small, PANEL_LABEL, info.top + 10)
            return
        skill = tree[selected]
        status = player.skill_status(selected)
        y = write(skill.name, self.font, (240, 240, 250), info.top + 8)
        y = write(f"{skill.cost} skill point{'s' if skill.cost != 1 else ''}", small, PANEL_LABEL, y + 2)
        if status == "unlocked":
            note, color = "Unlocked", SKILL_COLORS["unlocked"]
        elif status == "available":
            note, color = "Hold click to unlock", (150, 255, 180)
        elif status == "unaffordable":
            note, color = "Not enough skill points", (240, 150, 120)
        elif status == "excluded":
            taken = [tree[o].name for o in skill.excludes if o in unlocked]
            note, color = "You chose " + ", ".join(taken), (240, 150, 120)
        else:
            needed = [tree[r].name for r in skill.requires if r not in unlocked]
            if skill.requires_any and not any(r in unlocked for r in skill.requires_any):
                needed.append(" or ".join(tree[r].name for r in skill.requires_any))
            note, color = "Requires: " + ", ".join(needed), (240, 150, 120)
        y = write(note, small, color, y + 4)
        y += 8                                  # The description: [[ ]] parts gold
        # (A long one, like a well-upgraded skill's, in smaller type so it fits the box)
        description = SkillTree.describe_skill(selected, player)
        font = small
        for size in SKILL_DETAIL_SIZES:
            lines = self.rich_lines(description, font, width)
            if y + len(lines) * font.get_linesize() <= info.bottom - 6:
                break
            if size not in self._detail_fonts:
                self._detail_fonts[size] = pygame.font.Font(None, size)
            font = self._detail_fonts[size]
        lines = self.rich_lines(description, font, width)
        space = font.size(" ")[0]
        for line in lines:
            line_x = x
            for word in line:
                for part, gold in word:
                    text = font.render(part, True, RichText.color(gold, PANEL_TEXT, TOOLTIP_UPGRADE))
                    self.screen.blit(text, (line_x, y))
                    line_x += text.get_width()
                line_x += space
            y += font.get_linesize()

    def draw_pause_tabs(self, layout, mouse):
        """The tabs along the top of the right side, the open one lit."""
        for key, rect in layout["tabs"].items():
            active = key == self.pause_tab
            fill = TAB_ACTIVE if active else (TAB_HOVER if rect.collidepoint(mouse) else TAB_BG)
            pygame.draw.rect(self.screen, fill, rect, border_radius=6)
            pygame.draw.rect(self.screen, (200, 190, 240) if active else PAUSE_BORDER, rect,
                             width=2, border_radius=6)
            label = self.font.render(self.pause_tab_name(key), True,
                                     TAB_TEXT if active else PANEL_LABEL)
            self.screen.blit(label, label.get_rect(center=rect.center))

    def draw_boons_tab(self, layout):
        """The Boons tab: each Boon the player has, with its icon, how many
        they have, and its description with the value they add up to (in
        gold); and, in the box on the left, what Boons are."""
        player = self.player
        area = layout["tree"].inflate(-20, 0)
        owned = [(Boons.get(b), n) for b, n in player.boons.items() if n > 0]
        if not owned:
            text = self.font.render("No Boons yet.", True, PANEL_TEXT)
            self.screen.blit(text, text.get_rect(midtop=(area.centerx, area.top + 60)))
            more = self.small_font.render("The merchant sells them, in the shop rooms some "
                                          "dungeons have.", True, PANEL_LABEL)
            self.screen.blit(more, more.get_rect(midtop=(area.centerx, area.top + 96)))
        columns = 2
        width = (area.width - BOON_CARD_GAP * (columns - 1)) // columns
        text_width = width - 14 - BOON_ICON - 14 - 14
        line = self.small_font.get_linesize()
        # Every card as tall as the one with the most text (at least BOON_CARD_HEIGHT)
        height = BOON_CARD_HEIGHT
        for boon, count in owned:
            lines = len(self.rich_lines(boon.describe(count, mark=True), self.small_font,
                                        text_width))
            height = max(height, 14 + self.font.get_height() + lines * line + 12)
        for i, (boon, count) in enumerate(owned):
            card = pygame.Rect(area.left + (i % columns) * (width + BOON_CARD_GAP),
                               area.top + 10 + (i // columns) * (height + BOON_CARD_GAP),
                               width, height)
            pygame.draw.rect(self.screen, (32, 32, 44), card, border_radius=8)
            pygame.draw.rect(self.screen, PAUSE_BORDER, card, width=1, border_radius=8)
            icon = boon.icon(BOON_ICON)
            spot = icon.get_rect(midleft=(card.left + 14, card.centery))
            self.screen.blit(icon, spot)
            x = spot.right + 14
            name = self.font.render(boon.name, True, boon.rarity.color)     # (In its rarity's color)
            self.screen.blit(name, (x, card.top + 12))
            times = self.font.render(f"x{count}", True, BOON_COUNT_COLOR)
            self.screen.blit(times, times.get_rect(topright=(card.right - 14, card.top + 12)))
            y = card.top + 14 + name.get_height()
            space = self.small_font.size(" ")[0]
            for line in self.rich_lines(boon.describe(count, mark=True), self.small_font,
                                        card.right - 14 - x):
                left = x
                for word in line:
                    for part, gold in word:
                        text = self.small_font.render(part, True,
                                                      RichText.color(gold, PANEL_TEXT, BOON_COUNT_COLOR))
                        self.screen.blit(text, (left, y))
                        left += text.get_width()
                    left += space
                y += self.small_font.get_linesize()
        # What Boons are, in the box on the left
        info = layout["info"]
        pygame.draw.rect(self.screen, (32, 32, 44), info, border_radius=6)
        pygame.draw.rect(self.screen, PAUSE_BORDER, info, width=1, border_radius=6)
        y = info.top + 10
        for line in self.wrap_text("Boons are permanent bonuses bought from the merchant. "
                                   "Any class can use them, and buying more of one "
                                   "stacks its bonus.", self.small_font, info.width - 20):
            self.screen.blit(self.small_font.render(line, True, PANEL_LABEL), (info.left + 10, y))
            y += self.small_font.get_linesize()

    def draw_stats_tab(self, layout):
        """The Stats tab: the player's totals right now (Player.stat_sheet),
        section by section in two columns: each stat's name and total, and
        under it, in small grey text, where it comes from."""
        area = layout["tree"].inflate(-10, 0)
        sheet = self.player.stat_sheet()
        gap = 26
        col_width = (area.width - gap) // 2
        line = self.small_font.get_linesize()
        # Fill the left column, then the right, keeping sections whole
        heights = []
        for title, rows in sheet:
            h = self.font.get_linesize() + 8
            for r in rows:
                detail = self._stat_detail(r)
                h += self.font.get_linesize() + 2
                h += len(self.wrap_text(detail, self.small_font, col_width - 18)) * line if detail else 0
                h += STAT_ROW_GAP
            heights.append(h + STAT_SECTION_GAP)
        half = sum(heights) / 2
        split, run = len(sheet), 0
        for i, h in enumerate(heights):
            if run + h / 2 > half:
                split = i
                break
            run += h
        for column, sections in enumerate((sheet[:split], sheet[split:])):
            x = area.left + column * (col_width + gap)
            y = area.top + 10
            for title, rows in sections:
                head = self.font.render(title, True, STAT_HEADING)
                self.screen.blit(head, (x, y))
                y += self.font.get_linesize() + 2
                pygame.draw.line(self.screen, PAUSE_BORDER, (x, y), (x + col_width, y), 1)
                y += 6
                for r in rows:
                    label = self.font.render(r["label"], True, PANEL_TEXT)
                    self.screen.blit(label, (x + 4, y))
                    value = self.font.render(r["value"], True, STAT_GOOD if r["good"] else PANEL_LABEL)
                    self.screen.blit(value, value.get_rect(topright=(x + col_width - 4, y)))
                    y += self.font.get_linesize() + 2
                    detail = self._stat_detail(r)
                    if detail:
                        for text in self.wrap_text(detail, self.small_font, col_width - 18):
                            self.screen.blit(self.small_font.render(text, True, PANEL_LABEL), (x + 14, y))
                            y += line
                    y += STAT_ROW_GAP
                y += STAT_SECTION_GAP
        info = layout["info"]
        pygame.draw.rect(self.screen, (32, 32, 44), info, border_radius=6)
        pygame.draw.rect(self.screen, PAUSE_BORDER, info, width=1, border_radius=6)
        y = info.top + 10
        for text in self.wrap_text("Your totals right now: every skill, Boon, potion and aura "
                                   "that's on is counted. Bonuses of the same kind add up; "
                                   "damage reduction is capped at 90%, and status effect "
                                   "duration reduction at 50%.",
                                   self.small_font, info.width - 20):
            self.screen.blit(self.small_font.render(text, True, PANEL_LABEL), (info.left + 10, y))
            y += self.small_font.get_linesize()

    @staticmethod
    def _stat_detail(row):
        """A stat's small print: its sources, then any note."""
        parts = ", ".join(row["parts"])
        return " ".join(t for t in (parts + "." if parts else "", row["note"] or "") if t)

    def draw_quest_tab(self, layout):
        """The Quest Items tab: each quest item the player carries, with its
        icon, name and description; and, in the box on the left, what quest
        items are."""
        area = layout["tree"].inflate(-20, 0)
        items = [QuestItems.get(q) for q in sorted(self.player.quest_items)]
        if not items:
            text = self.font.render("No Quest Items.", True, PANEL_TEXT)
            self.screen.blit(text, text.get_rect(midtop=(area.centerx, area.top + 60)))
            more = self.small_font.render("Some folk you meet may ask for your help.", True, PANEL_LABEL)
            self.screen.blit(more, more.get_rect(midtop=(area.centerx, area.top + 96)))
        width = area.width
        text_width = width - 14 - BOON_ICON - 14 - 14
        line = self.small_font.get_linesize()
        y = area.top + 10
        for item in items:
            lines = self.rich_lines(item.text(self.player), self.small_font, text_width)
            height = max(BOON_CARD_HEIGHT, 14 + self.font.get_height() + len(lines) * line + 12)
            card = pygame.Rect(area.left, y, width, height)
            pygame.draw.rect(self.screen, (32, 32, 44), card, border_radius=8)
            pygame.draw.rect(self.screen, PAUSE_BORDER, card, width=1, border_radius=8)
            icon = item.icon(BOON_ICON)
            spot = icon.get_rect(midleft=(card.left + 14, card.centery))
            self.screen.blit(icon, spot)
            x = spot.right + 14
            name = self.font.render(item.name, True, (240, 240, 250))
            self.screen.blit(name, (x, card.top + 12))
            ty = card.top + 14 + name.get_height()
            space = self.small_font.size(" ")[0]
            for words in lines:
                wx = x
                for word in words:
                    for part, style in word:
                        image = self.small_font.render(part, True, RichText.color(style, PANEL_TEXT, QUEST_HIGHLIGHT))
                        self.screen.blit(image, (wx, ty))
                        wx += image.get_width()
                    wx += space
                ty += line
            y = card.bottom + BOON_CARD_GAP
        info = layout["info"]
        pygame.draw.rect(self.screen, (32, 32, 44), info, border_radius=6)
        pygame.draw.rect(self.screen, PAUSE_BORDER, info, width=1, border_radius=6)
        y = info.top + 10
        for text in self.wrap_text("Quest Items are given to you by those who ask for your help. "
                                   "They aren't used up: carry them where they need to go.",
                                   self.small_font, info.width - 20):
            self.screen.blit(self.small_font.render(text, True, PANEL_LABEL), (info.left + 10, y))
            y += self.small_font.get_linesize()

    @staticmethod
    def wrap_rich(text, font, width):
        """Like wrap_text, but words wrapped in [[ and ]] are marked (to be
        highlighted): lines of [(word, marked), ...]."""
        words = []
        for k, part in enumerate(re.split(r"\[\[|\]\]", text)):
            words += [(w, k % 2 == 1) for w in part.split()]
        lines, line, size = [], [], 0
        space = font.size(" ")[0]
        for word, marked in words:
            w = font.size(word)[0]
            if line and size + space + w > width:
                lines.append(line)
                line, size = [], 0
            size += (space if line else 0) + w
            line.append((word, marked))
        if line:
            lines.append(line)
        return lines

    @staticmethod
    def wrap_text(text, font, width):
        """Split `text` into lines no wider than `width`."""
        lines, line = [], ""
        for word in text.split():
            attempt = f"{line} {word}".strip()
            if line and font.size(attempt)[0] > width:
                lines.append(line)
                line = word
            else:
                line = attempt
        if line:
            lines.append(line)
        return lines

    @staticmethod
    def skill_shape_points(kind, center, radius):
        """The outline of a skill's shape (None for the circle)."""
        x, y = center
        r = radius
        if kind == "active":
            return None
        if kind == "aura":                      # Hexagon, pointed top and bottom
            return [(x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a)))
                    for a in range(-90, 270, 60)]
        if kind == "upgrade":                   # Diamond
            r = radius * 1.2
            return [(x, y - r), (x + r, y), (x, y + r), (x - r, y)]
        return [(x - r, y - r), (x + r, y - r), (x + r, y + r), (x - r, y + r)]   # Square

    def draw_skill_shape(self, kind, center, fill, outline, hold=0.0, radius=SKILL_RADIUS):
        """One skill node: its kind's shape in `fill` with an `outline`, and
        (while it's being held to unlock) filling up from the bottom."""
        size = radius * 3
        shape = pygame.Surface((size, size), pygame.SRCALPHA)
        local = (size // 2, size // 2)
        points = self.skill_shape_points(kind, local, radius)
        def paint(target, color, width=0):
            if points is None:
                pygame.draw.circle(target, color, local, radius, width)
            else:
                pygame.draw.polygon(target, color, points, width)
        paint(shape, fill)
        if hold > 0:
            filled = pygame.Surface((size, size), pygame.SRCALPHA)
            paint(filled, SKILL_HOLD_COLOR)
            cut = round(size / 2 + radius * 1.2 - 2 * radius * 1.2 * hold)
            filled.fill((0, 0, 0, 0), (0, 0, size, max(0, cut)))
            shape.blit(filled, (0, 0))
        paint(shape, outline, 3)
        self.screen.blit(shape, shape.get_rect(center=center))

    def draw_progress(self, left, y):
        """Level (above the XP bar), XP bar, XP numbers, skill points, and
        gold, starting at height `y` in the panel. Returns the y just below
        what it drew."""
        player = self.player

        level = self.font.render(f"LEVEL {player.level}", True, LEVEL_COLOR)
        self.screen.blit(level, (left, y))
        y += level.get_height() + 8

        bar = pygame.Rect((left, y), XP_BAR_SIZE)
        pygame.draw.rect(self.screen, XP_BAR_BG, bar)
        fill = bar.copy()
        fill.width = round(bar.width * player.xp / player.xp_to_next_level)
        if fill.width > 0:
            pygame.draw.rect(self.screen, XP_BAR_FILL, fill)
        pygame.draw.rect(self.screen, HEALTH_BAR_BORDER, bar, width=2)
        y = bar.bottom + 6

        text = self.small_font.render(
            f"{player.xp} / {player.xp_to_next_level} XP", True, PANEL_TEXT)
        self.screen.blit(text, (left, y))
        y += text.get_height() + 3
        points = self.small_font.render(
            f"Skill points: {player.skill_points}", True,
            SKILL_POINTS_COLOR if player.skill_points else PANEL_TEXT)
        self.screen.blit(points, (left, y))
        y += points.get_height() + 3

        y += SECTION_GAP
        label = self.font.render("GOLD", True, PANEL_LABEL)
        self.screen.blit(label, (left, y))
        y += label.get_height() + 6
        coin = Pickups.coin_image(9)
        amount = self.font.render(str(player.gold), True, GOLD_COLOR)
        row_height = max(coin.get_height(), amount.get_height())
        self.screen.blit(coin, coin.get_rect(midleft=(left, y + row_height // 2)))
        self.screen.blit(amount, amount.get_rect(
            midleft=(left + coin.get_width() + 8, y + row_height // 2)))
        return y + row_height

    def draw_consumables(self, panel):
        """Consumables, along the bottom of the side panel: a little box for
        each kind with its icon, how many are carried (bottom right), and the
        key that uses it in a key cap in the top-left corner. While a kind's
        cooldown runs, its box is shaded over from the top (the shade
        shrinking as it counts down) with the seconds left in the middle."""
        player = self.player
        items = list(Consumables.CONSUMABLES.values())
        size, gap = CONSUMABLE_BOX, CONSUMABLE_GAP
        left = panel.left + PANEL_PADDING
        layout = self.bottom_layout(panel)
        top = layout["consumables"]
        label = self.font.render("CONSUMABLES", True, PANEL_LABEL)
        self.screen.blit(label, (left, layout["consumables_label"]))
        for i, item in enumerate(items):
            cooldown = player.consumable_cooldowns.get(item.id, 0)
            share = min(1.0, cooldown / item.cooldown)
            box = pygame.Rect(left + i * (size + gap), top, size, size)
            self.panel_boxes.append((box, "consumable", item.id))
            count = player.consumables.get(item.id, 0)
            pygame.draw.rect(self.screen, CONSUMABLE_BOX_BG, box, border_radius=6)
            icon = item.icon(size - 12)
            if count == 0:
                icon = icon.copy()
                icon.set_alpha(80)              # None left: faded
            self.screen.blit(icon, icon.get_rect(center=box.center))
            if cooldown > 0:
                shade = pygame.Surface((size, max(1, round(size * share))), pygame.SRCALPHA)
                shade.fill((0, 0, 0, 150))
                self.screen.blit(shade, (box.left, box.bottom - shade.get_height()))
            pygame.draw.rect(self.screen, PANEL_BORDER if count == 0 else CONSUMABLE_BOX_EDGE,
                             box, 2, border_radius=6)
            # The key, in a little cap in the top-left corner
            key = self.small_font.render(item.key_name, True, CONSUMABLE_KEY_TEXT)
            cap = key.get_rect().inflate(8, 2)
            cap.topleft = (box.left - 4, box.top - 4)
            pygame.draw.rect(self.screen, CONSUMABLE_KEY_BG, cap, border_radius=3)
            self.screen.blit(key, key.get_rect(center=cap.center))
            # How many, in the bottom-right corner
            number = self.small_font.render(f"x{count}", True, PANEL_TEXT if count else PANEL_DIM)
            self.screen.blit(number, number.get_rect(bottomright=(box.right - 4, box.bottom - 2)))

    def draw_weapon(self, left, y):
        """The two weapon slots: each weapon's icon in a box (hover it for a
        tooltip), the one in hand edged in gold, an empty slot dim; and the
        one in hand's name beside them. Returns the y below them."""
        player = self.player
        label = self.font.render("WEAPONS", True, PANEL_LABEL)
        self.screen.blit(label, (left, y))
        key = self.small_font.render("Q: switch", True, PANEL_LABEL)
        self.screen.blit(key, key.get_rect(bottomleft=(left + label.get_width() + 10, y + label.get_height() - 1)))
        y += label.get_height() + 6
        box = None
        for slot, weapon in enumerate(player.weapons):
            box = pygame.Rect(left + slot * (CONSUMABLE_BOX + 8), y, CONSUMABLE_BOX, CONSUMABLE_BOX)
            pygame.draw.rect(self.screen, CONSUMABLE_BOX_BG, box, border_radius=6)
            active = slot == player.active_slot
            if weapon is not None:
                icon = weapon.icon(CONSUMABLE_BOX - 8)
                if not active:
                    icon = icon.copy()
                    icon.set_alpha(140)
                self.screen.blit(icon, icon.get_rect(center=box.center))
                self.panel_boxes.append((box, "weapon", weapon.id))
            edge = WEAPON_ACTIVE_EDGE if active else CONSUMABLE_BOX_EDGE
            pygame.draw.rect(self.screen, edge, box, 2, border_radius=6)
        # The name beside them, in the room the panel has left: on two lines if it's too
        # long for one (smaller type, if even that won't fit)
        room = PANEL_WIDTH - 8 - (box.right + 8)
        text, color = player.weapon.name, Weapons.rarity_color(player.weapon)
        for font in (self.small_font, self.weapon_name_font):
            lines = self.wrap_text(text, font, room)
            if len(lines) <= 2 and all(font.size(line)[0] <= room for line in lines):
                break
        height = font.get_linesize()
        top = box.centery - height * len(lines) / 2
        for i, line in enumerate(lines):
            rendered = font.render(line, True, color)
            self.screen.blit(rendered, (box.right + 8, round(top + i * height)))
        return box.bottom

    def draw_game_over(self, surface):
        """The death screen ("You died", and R to try again), shading the
        room's part of the screen (on the screen itself, so it always fits
        it, zoomed out or not)."""
        area = pygame.Rect(ROOM_OFFSET, self.camera.size)
        shade = pygame.Surface(area.size, pygame.SRCALPHA)
        shade.fill((0, 0, 0, 160))
        surface.blit(shade, area)
        center = area.center
        title = self.big_font.render("You died", True, (230, 80, 80))
        surface.blit(title, title.get_rect(midbottom=center))
        hint = self.font.render("Press R to try again", True, PANEL_TEXT)
        surface.blit(hint, hint.get_rect(midtop=(center[0], center[1] + 12)))

    def run(self):
        """The main loop, FPS frames a second: the main menu while it's open,
        the victory screen after a won run, else a frame of play (input,
        update, draw). Closes pygame and exits once `running` goes False."""
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            if self.menu is not None:
                self.run_menu(dt)
                continue
            if self.victory is not None:
                self.run_victory(dt)
                continue
            self.handle_events()
            self.update(dt)
            self.draw()

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    Game().run()
