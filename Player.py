"""
Player.py - The player sprite: movement, animation, dashing, health and
damage taken, shooting and weapons, XP and levels, the class's skills
(passive bonuses, Active Skills and their channels and charges), status
effects, shields, buffs, and what the player carries through a run (gold,
consumables, Boons, quest items).

Import into the game with:
    import Player
    player = Player.Player(pos, bounds, effects_group, walls)
"""

import os
import random
import math

import pygame

import Assets
import Boons
import Enemy    # For the Projectile class and knockback helpers
import Progression
import Room
import SkillTree
import Sound
import Weapons
import Consumables

# --------------------------------------------------------------------------- #
# Player tuning
# --------------------------------------------------------------------------- #
PLAYER_COLOR = (80, 200, 120)   # Used only for the placeholder frames
PLAYER_SIZE = (80, 80)          # Size each frame is drawn at on screen
WEAPON_SLOTS = 2                # Weapons the player can carry (Q switches between them)
PLAYER_SPEED = 250              # Pixels per second
ANIMATION_FPS = 8               # Walk-cycle frames shown per second

# --- Hitbox ----------------------------------------------------------------- #
# The hitbox is what collides with the world; the sprite is just drawn around
# it. HITBOX_OFFSET is where the hitbox's center sits relative to the sprite's
# center: a box low on the sprite, around the feet.
HITBOX_SIZE = (34, 34)
HITBOX_OFFSET = (0, 20)         # (x, y) in pixels; (0, 0) = centered
HITBOX_DEBUG_COLOR = (255, 80, 80)

# --- Health ----------------------------------------------------------------- #
MAX_HEALTH = 100
HURT_INVULNERABILITY = 0.75     # Seconds of safety after taking a hit
HURT_FLICKER_RATE = 16          # Blinks per second while hurt-invulnerable
KNOCKBACK_STEP = 16             # Pixels: a push bigger than this in one frame moves in steps
MAX_KNOCKBACK_SPEED = 1500      # Pixels/second: no knockback starts faster than this
# A throw (e.g. Sail's cone slash): flung along at THROW_SPEED, easing off over
# the last THROW_EASE pixels (to no slower than THROW_MIN_SHARE of it), until
# the distance is covered or something stops them. No walking meanwhile.
THROW_SPEED = 1400
THROW_EASE = 220
THROW_MIN_SHARE = 0.2
# Grappled (by a Zombie; see Enemy.Zombie): held in place, unable to move,
# dash, shoot or use Active Skills until it throws them away. For
# GRAPPLE_IMMUNITY seconds after being thrown, nothing can grapple them again.
GRAPPLE_IMMUNITY = 5.0
KNOCKBACK_RESIST = 0.0          # 0 = full knockback; push scales with damage
                                # (see Enemy.KNOCKBACK_PER_DAMAGE)

# --- Experience and gold ---------------------------------------------------- #
# XP needed at each level scales: start from the previous level's amount,
# add a flat bonus that grows by XP_FLAT_STEP each level, then multiply:
#     need(1) = XP_BASE
#     need(L) = round((need(L - 1) + XP_FLAT_STEP * (L - 1)) * XP_MULTIPLIER)
# Level 1: 50, level 2: (50 + 10) * 1.20 = 72, level 3: (72 + 20) * 1.20 = 110,
# level 4: (110 + 30) * 1.20 = 168, ... (With Progression.XP_PER_DEPTH, an
# average run ends around level 30-33.)
XP_BASE = 50
XP_FLAT_STEP = 10
XP_MULTIPLIER = 1.20

_xp_table = [XP_BASE]           # _xp_table[L - 1] = XP needed at level L


def xp_needed(level):
    """XP it takes to go from `level` to the next level."""
    while len(_xp_table) < level:
        previous_level = len(_xp_table)
        flat = XP_FLAT_STEP * previous_level
        _xp_table.append(round((_xp_table[-1] + flat) * XP_MULTIPLIER))
    return _xp_table[level - 1]

# --- Dash ------------------------------------------------------------------- #
# The player can't be hurt while dashing, so a well-timed dash passes
# straight through projectiles.
DASH_SPEED = 900                # Pixels per second while dashing
DASH_DURATION = 0.15            # Seconds a dash lasts at most (holding the dash key)...
DASH_MIN_DURATION = 0.05        # ...and at least (a tap: letting go any sooner still dashes this long)
DASH_KEY = pygame.K_SPACE       # The dash key: the dash goes on while it's held
DASH_COOLDOWN = 1.0             # Seconds from the start of a dash until the next


# --- Skills ------------------------------------------------------------------ #
SKILL_POINTS_PER_LEVEL = 1     # Skill points earned each level up (see SkillTree.py)
PLAYER_CLASS = "Priest"         # The class a new Player starts as (see set_class)
# Each class's skill tree (SkillTree.TREES) and sprite sheet (in assets/Sprites)
CLASS_TREES = {"Priest": "priest", "Scholar": "scholar", "Merchant": "merchant", "Warrior": "warrior",
               "Thief": "thief"}
CLASS_SHEETS = {"Priest": "player_priest_sheet.png", "Scholar": "player_scholar_sheet.png",
                "Merchant": "player_merchant_sheet.png", "Warrior": "player_warrior_sheet.png",
                "Thief": "player_thief_sheet.png"}
# Passive skill effects (Priest)
PURITY_STATUS_FACTOR = 0.9      # Purity: status effects last this much as long
# Critical hits: any weapon hit but a beam's has a chance (the crit rate:
# BASE_CRIT_RATE, plus Critical Rate Boons and the weapon's Crit Rate Mod) to
# deal BASE_CRIT_DAMAGE more (plus Critical Damage Boons). See crit_rate_for,
# crit_damage and Main.attack_damage.
BASE_CRIT_RATE = 0.10
BASE_CRIT_DAMAGE = 0.50
PURIFYING_VAPORS_REDUCTION = 0.30   # The Bone Mender's Purifying Vapors (buff "purifying_vapors"):
                                    # status effects last this much less long
VESTMENTS_HEALTH = 0.5          # Vestments: at/above this share of health...
VESTMENTS_DAMAGE_FACTOR = 0.9   # ...damage taken is this much of normal
# Movement bonuses are added together, then applied to the base speed
# once: +10% and +10% make +20% (see Player.movement_bonus).
DIVINE_MESSENGER_SPEED_BONUS = 0.10     # Divine Messenger: +10% walking speed
BLESSED_DASH_HEALTH = 0.5       # Blessed Dash: at/above this share of health...
BLESSED_DASH_COOLDOWN = 0.8     # ...the dash cooldown is this much of normal
# Aura skills work on enemies within this range of the player. Having any
# aura skill shows a faint ring this size around them (brighter while an
# aura is doing something).
AURA_RADIUS_TILES = 4
AURA_RADIUS = AURA_RADIUS_TILES * Room.TILE_SIZE
AURA_COLOR = (255, 235, 170)
AURA_ALACRITY_ENEMIES = 3       # Aura of Alacrity: each enemy in the aura adds an equal
AURA_ALACRITY_SPEED_BONUS = 0.10        # share of this walking speed bonus, up to all
                                        # of it (+10%) at this many enemies or more
SACRED_ARMS_HEALTH = 0.5        # Sacred Arms: at/above this share of health...
SACRED_ARMS_SPEED = 0.10        # ...the player attacks this much faster (any weapon)
RADIANT_PURITY_REDUCTION = 0.10 # Radiant Purity: at half health or more, statuses
                                # are this much shorter (adds to Purity)
# Dark / Light Vestments (a split: one or the other). They change the skills
# that work "at half health or more" (Vestments, Blessed Dash, Sacred Arms,
# Radiant Purity): each one's effect grows by this many percentage points
# (Vestments' 10% less damage becomes 20% with Dark), and Dark makes them
# work at DARK_VESTMENTS_HEALTH of health or less instead.
VESTMENTS_PATH_BONUS = {"dark_vestments": 0.10, "light_vestments": 0.05}
DARK_VESTMENTS_HEALTH = 0.25
HOLY_CHANNELING_REDUCTION = 0.5 # Holy Channeling: less damage while channeling/aiming
HALLOWED_GROUND_REDUCTION = 0.25    # Hallowed Ground: less damage from enemies in the aura
PURGING_PRAYER_DAMAGE = 0.10      # Purging Prayer: extra damage while it lasts
MAX_DAMAGE_REDUCTION = 0.9      # Reductions add up, but never past this
VANISH_ALPHA = 90               # How solid the player looks while invisible (Vanish; 255 = fully)
# Distorted (in the Devourer of Gods' second form and after, while his void
# lasts: Main sets `distorted`): faster (DISTORTED_SPEED), but every damage
# reduction counts for only DISTORTED_REDUCTION of itself. It's no status
# effect (Player.statuses), so nothing cleanses it.
DISTORTED_SPEED = 0.5
DISTORTED_REDUCTION = 0.5
# Miasmic (the Plague Doctor's miasma: a stack each time he throws it, up to
# MIASMIC_MAX): each stack takes MIASMIC_SHARE of the player's max health out
# of reach (health_cap) until the fight's over (Main clears it). It's no
# status effect (Player.statuses), so nothing cleanses it.
MIASMIC_MAX = 10
MIASMIC_SHARE = 0.10
MAX_STATUS_REDUCTION = 0.5      # Status ailment duration reductions add up, but never past this
# Active Skills: cooldowns recharge at this fraction of the normal rate in
# rooms with no enemies left, so waiting around in a cleared room doesn't
# bring them back quickly.
CLEARED_ROOM_COOLDOWN_RATE = 0.2
SKILL_REUSE_DELAY = 1.0         # Seconds before the same Active Skill can be used
                                # again, even with another charge left
ACTIVE_SKILL_KEYS = 9           # Number keys 1-9

# --- Status effects ---------------------------------------------------------- #
# "frozen" (e.g. the angel's blue-eye attacks, ice bullets): slower, and dashing recharges
# more slowly, for FROZEN_TIME seconds after the last freezing hit.
FROZEN_TIME = 3.0
FROZEN_SPEED_FACTOR = 0.55      # Walking speed while frozen
FROZEN_DASH_COOLDOWN_FACTOR = 1.8   # Dash cooldown multiplier while frozen
FROZEN_TINT = (150, 200, 255)   # The sprite is tinted icy blue while frozen
# "burning" (e.g. the angel's red-eye attacks): lasts BURN_TICKS * BURN_INTERVAL
# seconds, hurting BURN_DAMAGE every BURN_INTERVAL (these get through dashing
# and recovery time). The interval never changes, so anything that shortens
# the burn (Purity) means fewer hits. Being set on fire again while burning
# starts it over.
BURN_TICKS = 4
BURN_INTERVAL = 0.8
BURN_DAMAGE = 3
BURN_TINT = (255, 170, 110)     # The sprite is tinted fiery while burning
# "poisoned" (e.g. the angel's green-eye attacks): POISON_DAMAGE every
# POISON_INTERVAL for POISON_TIME (longer than burning, in smaller bites;
# these get through dashing and recovery time too). Being poisoned again
# starts the time over.
POISON_TIME = 8.0
POISON_INTERVAL = 0.5
POISON_DAMAGE = 1
POISON_TINT = (170, 255, 170)   # The sprite is tinted sickly green while poisoned
# "electrified" (e.g. the angel's yellow-eye attacks): for ELECTRIFIED_TIME, while
# walking there's a chance (ELECTRIC_STALL_CHANCE per second of walking) of
# seizing up and stopping dead for ELECTRIC_STALL_TIME.
ELECTRIFIED_TIME = 5.0
ELECTRIC_STALL_CHANCE = 0.5
ELECTRIC_STALL_TIME = 0.4
ELECTRIC_TINT = (255, 245, 150) # The sprite is tinted yellow while electrified
# "wreathed" (Ceraphina's orbs of light): for WREATHED_TIME, every hit the
# player takes deals WREATHED_DAMAGE more, and they glow softly with light.
WREATHED_TIME = 10.0
WREATHED_DAMAGE = 0.10
# "enfeebled" (e.g. the Plague Doctor's slash and its gray bullets): for
# ENFEEBLED_TIME, all damage the player deals (attacks and Active Skills) is
# ENFEEBLED_DAMAGE less.
ENFEEBLED_TIME = 8.0
ENFEEBLED_DAMAGE = 0.10
# "dazzled" (the Ninja's pale bullets and shurikens): for DAZZLED_TIME, the
# player's crit rate is DAZZLED_CRIT lower (see crit_rate_for).
DAZZLED_TIME = 8.0
DAZZLED_CRIT = 0.10
WREATHED_TINT = (255, 250, 230)  # The sprite is lit a warm white while wreathed
WREATHED_GLOW = (55, 50, 30)

# --- Afterimages ------------------------------------------------------------ #
AFTERIMAGE_INTERVAL = 0.025     # Seconds between afterimages during a dash
AFTERIMAGE_COLOR = (120, 200, 255)
AFTERIMAGE_START_ALPHA = 110    # 0-255; low so they read as ghostly
AFTERIMAGE_LIFETIME = 0.25      # Seconds to fade from start alpha to invisible

# --- Cooldown bar ----------------------------------------------------------- #
COOLDOWN_BAR_SIZE = (40, 6)
COOLDOWN_BAR_GAP = 8            # Pixels between the bar and the player's head
COOLDOWN_BAR_BG = (20, 20, 25)
COOLDOWN_BAR_BORDER = (200, 200, 210)
COOLDOWN_BAR_FILL = (120, 200, 255)

# --- Shooting --------------------------------------------------------------- #
# What a shot does (speed, damage, cooldown...) comes from the weapon held:
# see Weapons.py. Every player starts with Weapons.STARTING_WEAPON.

# --- Aim arrow -------------------------------------------------------------- #
# An arrow circles close around the player, always pointing toward the mouse.
# It is dim while the shot is recharging and bright when ready.
AIM_ORBIT_RADIUS = 36           # Pixels from the sprite's center to the arrow
AIM_ARROW_LENGTH = 22
AIM_ARROW_WIDTH = 18
AIM_READY_COLOR = (235, 240, 255)
AIM_COOLDOWN_COLOR = (95, 100, 120)
AIM_OUTLINE_COLOR = (20, 20, 28)

# --- Sprite sheet layout ---------------------------------------------------- #
# Each ROW is a direction. Column 0 is the IDLE frame; the remaining columns
# are the WALK cycle. There is no right-facing row: right mirrors left.
#
#            col 0    col 1    col 2   ...   col 6
#   row 0:   idle     walk 1   walk 2  ...   walk 6    (down)
#   row 1:   idle     walk 1   walk 2  ...   walk 6    (left)
#   row 2:   idle     walk 1   walk 2  ...   walk 6    (up)
#   row 3:   cast 1   cast 2   cast 3                  (left; casting)
#   row 4:   (some classes; "row 5" in the comments below, counting from 1)
#            a slash, facing left: the Warrior's Flash Step and Parry
#            (load_flash_frames), the Thief's Assassinate (load_paired_frames)
#
# The casting row (facing left, mirrored for right) is used while an Active
# Skill is being channeled or aimed (e.g. Judgement Bolt): frames 1-2 play
# once, then frame 3 holds until it's done or fired.
SPRITE_SHEET_PATH = Assets.sprite(CLASS_SHEETS[PLAYER_CLASS])    # (Per class: CLASS_SHEETS)
SHEET_FRAME_SIZE = (40, 40)     # Size of ONE frame inside the sheet
SHEET_WALK_FRAMES = 6           # Walk frames per row (not counting idle)
SHEET_ROW_ORDER = ["down", "left", "up"]
SHEET_CAST_ROW = 3              # Row of the casting frames (facing left)
SHEET_CAST_FRAMES = 3
CAST_FPS = 8                    # Casting frames 1-2 play at this rate, then 3 holds


# --------------------------------------------------------------------------- #
# Frame loading
# --------------------------------------------------------------------------- #
def mirror_animation(animation):
    """Return a horizontally flipped copy of one direction's frames."""
    flip = lambda frame: pygame.transform.flip(frame, True, False)
    mirrored = {
        "idle": flip(animation["idle"]),
        "walk": [flip(frame) for frame in animation["walk"]],
    }
    if "cast" in animation:
        mirrored["cast"] = [flip(frame) for frame in animation["cast"]]
    return mirrored


def load_flash_frames(path, frame_size, scale_to):
    """Flash Step's frames (Warrior): the sheet's fifth row (index 4), if
    it has one, facing left: {"left": [...], "right": [...mirrored]}, or
    None. Its frames aren't all one cell wide (the sword reaches into the
    empty cells beside each), so each is found by its run of drawn columns,
    then set in a canvas three cells wide with its body's cell in the
    middle (so it lines up with the other frames' centers)."""
    try:
        sheet = pygame.image.load(path).convert_alpha()
    except pygame.error:
        sheet = pygame.image.load(path)
    fw, fh = frame_size
    top = 4 * fh
    if sheet.get_height() < top + fh:
        return None
    drawn = [any(sheet.get_at((x, y)).a > 0 for y in range(top, top + fh))
             for x in range(sheet.get_width())]
    runs, start = [], None
    for x, here in enumerate(drawn + [False]):
        if here and start is None:
            start = x
        elif not here and start is not None:
            runs.append((start, x - 1))
            start = None
    if not runs:
        return None
    sx, sy = scale_to[0] / fw, scale_to[1] / fh
    left = []
    for a, b in runs:
        cell = int(((a + b) / 2) // fw)             # Its body's cell
        canvas = pygame.Surface((3 * fw, fh), pygame.SRCALPHA)
        canvas.blit(sheet, (a - (cell - 1) * fw, 0), area=pygame.Rect(a, top, b - a + 1, fh))
        left.append(pygame.transform.scale(canvas, (round(3 * fw * sx), round(fh * sy))))
    return {"left": left, "right": [pygame.transform.flip(f, True, False) for f in left]}

def load_paired_frames(path, frame_size, scale_to):
    """Row 5 of a sheet laid out in pairs of cells (the Thief's Assassinate
    slash): each frame is two cells, the body in the right one and the
    blade's trail (dotted, so it can't be found by its drawn columns, as
    load_flash_frames finds the Warrior's) reaching into the left. Facing
    left, set in a canvas three cells wide with the body in the middle:
    {"left": [...], "right": [...mirrored]}, or None if there's no row 5."""
    try:
        sheet = pygame.image.load(path).convert_alpha()
    except pygame.error:
        sheet = pygame.image.load(path)
    fw, fh = frame_size
    top = 4 * fh
    if sheet.get_height() < top + fh:
        return None
    sx, sy = scale_to[0] / fw, scale_to[1] / fh
    left = []
    for pair in range(sheet.get_width() // (2 * fw)):
        body = sheet.subsurface((pair * 2 * fw + fw, top, fw, fh))
        if not body.get_bounding_rect().w:
            continue                                # (No frame here)
        canvas = pygame.Surface((3 * fw, fh), pygame.SRCALPHA)
        canvas.blit(sheet, (0, 0), area=pygame.Rect(pair * 2 * fw, top, 2 * fw, fh))
        left.append(pygame.transform.scale(canvas, (round(3 * fw * sx), round(fh * sy))))
    if not left:
        return None
    return {"left": left, "right": [pygame.transform.flip(f, True, False) for f in left]}


def load_sprite_sheet(path, frame_size, walk_frames, row_order, scale_to):
    """
    Cut a sprite sheet into:
        {direction: {"idle": frame, "walk": [frame, frame, ...]}}
    plus "cast": [frames] for left and right, if the sheet has a casting row.
    The right-facing frames are mirrored from the left-facing ones.
    """
    sheet = pygame.image.load(path).convert_alpha()
    fw, fh = frame_size

    def get_frame(col, row):
        frame = sheet.subsurface(pygame.Rect(col * fw, row * fh, fw, fh))
        return pygame.transform.scale(frame, scale_to)

    animations = {}
    for row, direction in enumerate(row_order):
        animations[direction] = {
            "idle": get_frame(0, row),
            "walk": [get_frame(col, row) for col in range(1, walk_frames + 1)],
        }

    # Casting frames: facing left in the sheet (only left and right have them)
    cast_row = pygame.Rect(0, SHEET_CAST_ROW * fh, sheet.get_width(), fh)
    if (sheet.get_height() >= (SHEET_CAST_ROW + 1) * fh
            and sheet.subsurface(cast_row).get_bounding_rect().width > 0):    # (Not a blank row)
        animations["left"]["cast"] = [get_frame(col, SHEET_CAST_ROW)
                                      for col in range(SHEET_CAST_FRAMES)]
    animations["right"] = mirror_animation(animations["left"])
    return animations


def make_placeholder_animations(size, color, walk_frames=4):
    """
    Stand-in frames: a square with a white 'nose' showing which way it faces.
    Idle has both feet level; walk frames lift alternate feet.
    """
    w, h = size

    noses = {
        "up":   [(w * 0.5, 2), (w * 0.35, h * 0.25), (w * 0.65, h * 0.25)],
        "down": [(w * 0.5, h - 2), (w * 0.35, h * 0.75), (w * 0.65, h * 0.75)],
        "left": [(2, h * 0.5), (w * 0.25, h * 0.35), (w * 0.25, h * 0.65)],
    }

    def draw_frame(nose, left_lift, right_lift):
        surf = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.rect(surf, color, surf.get_rect().inflate(-8, -8),
                         border_radius=8)
        pygame.draw.polygon(surf, (255, 255, 255), nose)
        pygame.draw.circle(surf, (20, 20, 20), (int(w * 0.3), h - 6 - left_lift), 4)
        pygame.draw.circle(surf, (20, 20, 20), (int(w * 0.7), h - 6 - right_lift), 4)
        return surf

    step_pattern = [(4, 0), (0, 0), (0, 4), (0, 0)]

    animations = {}
    for direction, nose in noses.items():
        animations[direction] = {
            "idle": draw_frame(nose, 0, 0),
            "walk": [draw_frame(nose, *step_pattern[i % 4])
                     for i in range(walk_frames)],
        }

    animations["right"] = mirror_animation(animations["left"])
    return animations


# --------------------------------------------------------------------------- #
# Afterimage
# --------------------------------------------------------------------------- #
class Afterimage(pygame.sprite.Sprite):
    """A recolored, translucent copy of a frame that fades out and removes itself."""

    def __init__(self, image, center, color=AFTERIMAGE_COLOR,
                 start_alpha=AFTERIMAGE_START_ALPHA, lifetime=AFTERIMAGE_LIFETIME):
        super().__init__()
        # Turn every visible pixel of the frame into one flat color,
        # keeping the sprite's outline.
        mask = pygame.mask.from_surface(image)
        self.image = mask.to_surface(setcolor=(*color, 255),
                                     unsetcolor=(0, 0, 0, 0))
        self.rect = self.image.get_rect(center=center)

        self.start_alpha = start_alpha
        self.lifetime = lifetime
        self.age = 0.0
        self.image.set_alpha(start_alpha)

    def update(self, dt):
        self.age += dt
        if self.age >= self.lifetime:
            self.kill()
            return
        remaining = 1 - self.age / self.lifetime
        self.image.set_alpha(int(self.start_alpha * remaining))


# --------------------------------------------------------------------------- #
# Player
# --------------------------------------------------------------------------- #
class Player(pygame.sprite.Sprite):
    """The player: moves in 8 directions, animates in 4, and can dash,
    shoot, and use their class's skills."""

    DIRECTIONS = {
        "up":    pygame.math.Vector2(0, -1),
        "down":  pygame.math.Vector2(0, 1),
        "left":  pygame.math.Vector2(-1, 0),
        "right": pygame.math.Vector2(1, 0),
    }

    KEYMAP = {
        "up":    (pygame.K_UP, pygame.K_w),
        "down":  (pygame.K_DOWN, pygame.K_s),
        "left":  (pygame.K_LEFT, pygame.K_a),
        "right": (pygame.K_RIGHT, pygame.K_d),
    }

    OPPOSITES = {"up": "down", "down": "up", "left": "right", "right": "left"}

    def __init__(self, pos, bounds, effects_group, walls=None):
        """
        pos            -- starting center position
        bounds         -- pygame.Rect the player must stay inside
        effects_group  -- sprite group that afterimages are added to
        walls          -- list of pygame.Rect the player can't move through
        """
        super().__init__()
        self.animations = self._load_animations()
        self.effects_group = effects_group
        self.walls = walls if walls is not None else []
        self.room = None            # Set by enter_room; used for water slowdown
        self.slow_factor = 1.0      # Set by Main each frame: Sakuya's slow zones

        # Animation state
        self.facing = "down"
        self.moving = False
        self.frame_index = 0.0

        self.image = self.animations[self.facing]["idle"]
        self.frame_image = self.image   # self.image minus any hurt flicker
        self.blank_image = pygame.Surface(self.image.get_size(), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=pos)

        # Health
        self.max_health = MAX_HEALTH
        self.health = self.max_health
        self.hurt_timer = 0.0
        self.knockback = pygame.math.Vector2()
        # Shield (Angelic Armor, a Shield Potion): extra hit points on top of
        # health, lost first; one decays every ANGELIC_ARMOR_DECAY seconds.
        # Shields don't stack: only the biggest counts (see gain_shield)
        self.shield = 0
        self.shield_source = None       # Where it came from: "angelic_armor", "shield_potion", "shielded_shadows"
        self.shield_full = 0            # (How big it was when last given: the status icon's ring)
        self.shield_decay = 0.0         # Seconds toward losing the next point

        # Progression
        self.level = 1
        self.xp = 0                 # XP toward the next level
        self.gold = 0
        # Skills: one point per level up, spent in the pause menu on this
        # player's tree (picked by their class: set_class)
        self.skill_points = 0
        self.player_class = PLAYER_CLASS
        self.skill_tree_id = SkillTree.DEFAULT_TREE
        self.unlocked_skills = set()
        # Active Skills, in the order unlocked (= their keys 1, 2, ...), and
        # seconds left on each one's cooldown
        self.active_skills = []
        self.cooldowns = {}              # Active Skill -> seconds until its next charge is back
        self.spent_charges = {}          # Active Skill -> charges used and still recharging
        self.reuse_delay = {}            # Active Skill -> seconds before it can be used again
        self.enemies_in_aura = 0         # Set each frame by the game (see Main.update)
        self.enemies_in_room = 0         # (Likewise: the targetable enemies about)
        self.aura_weight = 0             # (Likewise: the enemies in the aura, a boss as several: No Matter the Odds)
        self.cast_time = 0.0             # Seconds into the casting pose
        # A channel under way: {"id", "time", "length", "hold", "ready"}. A
        # held one (aiming Judgement Bolt) stays, "ready", once it's charged.
        self.channel = None
        self.flash = None                # Flash Step (Warrior) under way: see start_flash
        self.assassin = None             # Assassinate (Thief) under way: see start_assassinate
        self.stealth_casts = set()       # Stealth Strike (Thief): Active Skills whose latest use ended Vanish
        self.in_combat = False           # Any enemies left in the room (set each frame by the game)
        self.was_in_combat = False       # (Last frame's: a fight ending, for Endless Focus)
        self.parry = None                # Ultimate Parry under way: {"phase": "guard"/"riposte", "time", "dir"}
        self.parry_reflect = None        # (A parried hit: (enemy, damage) for the game to strike back with)
        self.focus_text = None           # ("Final Focus!", "Endless Focus!": for the game to show)
        self.flash_free = False          # Combo Step: this Flash Step costs no charge
        self.redirect_taken = 0          # Redirected Power: damage taken while channeling/aiming Shinjumonjigiri
        self.untouched_time = 0.0        # Can't Catch Me: seconds since any damage was taken
        self.shadow_shield_time = 0.0    # Shielded Shadows: seconds invisible toward the next shield
        self.sixth_sense = 0             # Sixth Sense: stacks (in a fight only)
        self.dash_sensed = False         # (This dash has already earned its stack)
        self.calm_time = 0.0             # Predictive Counter: seconds in combat since last hit...
        self.predictive_ready = False    # ...readied (until the next hit)...
        self.counter_empowered = False   # ...and this Counter-Offensive was set off by it (doubled)
        self.flash_slash_pending = False # (Its dash just ran into an enemy: Main makes the slash)
        self.flash_frames = None         # Its frames (row 5), for a class whose sheet has them
        self.lift = 0.0                  # Pixels drawn above the ground (carried into the sky)
        self.throw_dir = pygame.math.Vector2()  # Being thrown (see throw): which way...
        self.throw_left = 0.0           # ...and how many pixels are still to go
        self.grappled_by = None          # The enemy holding the player (see grab), or None
        self.grapple_immune = 0.0        # Seconds left before anything can grapple them again
        self.buffs = {}                  # Good timed effects: name -> seconds left
        self.distorted = False           # Distorted (the Devourer's void: see DISTORTED_*; set by Main)
        self.miasmic = 0                 # Miasmic stacks (the Plague Doctor's miasma: see MIASMIC_*)
        self.damage_source = None        # What's hurting the player right now (Hallowed Ground)
        self.last_sideways = "right"     # Most recent left/right input
        self.facing_hold = 0.0          # Seconds the facing's held (face_toward: a lunge), walking or not

        # Hitbox: the player's real position. self.rect only says where to draw.
        self.hitbox_offset = pygame.math.Vector2(HITBOX_OFFSET)
        self.hitbox = pygame.Rect((0, 0), HITBOX_SIZE)
        self.hitbox.center = self.rect.center + self.hitbox_offset

        # Movement state (pos is the hitbox's center, as floats)
        self.pos = pygame.math.Vector2(self.hitbox.center)
        self.speed = PLAYER_SPEED
        self.bounds = bounds
        self.held = []               # Directions currently held, oldest first

        # Dash state
        self.dashing = False
        self.dash_time_left = 0.0
        self.dash_elapsed = 0.0          # Seconds into the current dash (for DASH_MIN_DURATION)
        self.dash_cooldown_left = 0.0
        self.dash_cooldown_total = DASH_COOLDOWN    # For the cooldown bar
        self.dash_direction = pygame.math.Vector2()

        # Status effects: name -> seconds left, and how long each one was
        # when it last started (for the panel's timers; see apply_status)
        self.statuses = {}
        self.status_lengths = {}
        self.burn_ticks_left = 0         # Hits still to come from the current burn
        self.burn_elapsed = 0.0          # Seconds since it was set
        self.burn_length = 0.0           # How long this burn lasts
        self.poison_timer = 0.0
        self.stall_timer = 0.0           # Electrified: seconds left stopped dead
        self._tinted = {}            # (sprite frame, tint) -> its tinted copy
        self.afterimage_timer = 0.0

        # Aim and shooting
        self.aim = pygame.math.Vector2(1, 0)    # Unit vector toward the mouse
        self.shot_cooldown_left = 0.0
        self.burst_left = 0             # A burst weapon's shots still to come in this burst...
        self.burst_timer = 0.0          # ...and seconds to the next (see update_burst)
        self.bow_charge = None          # Drawing a bow: seconds drawn so far (None: not drawing)
        self.slash_side = 1             # A melee weapon's next slash: which way it swings (+1/-1)
        # Two weapon slots (WEAPON_SLOTS; the second empty at first): `weapon`
        # is the one in the active slot, Q switches (switch_weapon)
        self.weapons = [None] * WEAPON_SLOTS
        self.active_slot = 0
        self.weapon = Weapons.get(Weapons.STARTING_WEAPON)
        self.heat = 0.0                 # A beam weapon's heat (0-1; see Main.update_beam)
        self.overheated = False         # At full heat: no firing until it's cooled down
        # Consumables carried (item id -> how many; see Consumables.py), and
        # seconds until each kind can be used again (item id -> seconds left)
        self.consumables = {}
        self.consumable_cooldowns = {}
        self.boons = {}                 # Boons bought (boon id -> how many; see Boons.py)
        self.merchant_spent = 0         # Gold spent with the Merchant this run
        self.quest_items = set()        # Quest items carried (ids; see QuestItems.py)
        self.prayers = 0                # Prayers at Profaned Altars this run (see Main.pray_at_altar)
        self.bounty_left = 0            # Witch Bounty: Junior Witches still to defeat (QuestItems.WITCH_BOUNTY)
        self.bounties_done = 0          # Witch Bounties handed in this run
        self.sakuya_beaten = 0          # Times Sakuya's been beaten this run (1: the Flowering Knife; 2: the Knife of Knives)
        self.hunter_boost = False       # A bounty was finished on a floor with no Witch Hunter: likelier next floor
        self.ridico_beaten = False      # Ridico beaten this run (the Contract's deal concluded)
        self.contract_thanked = False   # The Merchant's thanked them for it since
        # The Bone Mender and the Apothecary (SpecialRooms): met_mender, talked
        # to him this run; apothecary_warned, warned off him by her; and
        # mender_fled, he's fled (asked about her warning: no more of his rooms
        # this run)
        self.met_mender = False
        self.golden_dice = 0             # Golden Dice (the Gambler's): each rerolls a floor's Boon choice
        self.statue_prayers = []         # Floors whose angel statue they've prayed at (the Icon's purity)
        self.cursed_soul_beaten = False  # The Cursed Soul fought and beaten...
        self.icon_purified = False       # ...and so the Blasphemed Icon fully purified
        self.apothecary_warned = False
        self.mender_fled = False
        self.lab_lost = False            # (The Apothecary's said, in the third tier, his lab's out of reach)
        self.sail_helped = False            # (Hell's Collapsed Traveler, given a potion: met once a run)
        self.ophelia_floor = None           # (The floor Heaven's Cleric was on: once a run)
        self.therion_floor = None           # (The floor the Rogue, Therion, joined on: then never again)
        self.lab_slips = {}                 # Torn Slips held (the Lab's Specimen Vault): password slot (1-4) -> digit
        self.master_blade_bought = False    # The Old Master's Master Blade: sold once a run, then never offered again
        self.aged_wisdom_floors = 0     # Floors cleared since Aged Wisdom was unlocked

    @staticmethod
    def _load_animations(player_class=PLAYER_CLASS):
        """The frames from `player_class`'s sprite sheet (CLASS_SHEETS), or
        placeholder frames if it's missing."""
        path = Assets.sprite(CLASS_SHEETS.get(player_class, CLASS_SHEETS[PLAYER_CLASS]))
        if os.path.exists(path):
            return load_sprite_sheet(
                path, SHEET_FRAME_SIZE,
                SHEET_WALK_FRAMES, SHEET_ROW_ORDER, PLAYER_SIZE,
            )
        return make_placeholder_animations(PLAYER_SIZE, PLAYER_COLOR)

    def set_class(self, player_class):
        """Make this player a `player_class` (a key of CLASS_TREES): its skill
        tree and its sprite sheet."""
        if player_class not in CLASS_TREES:
            player_class = PLAYER_CLASS
        self.player_class = player_class
        self.skill_tree_id = CLASS_TREES[player_class]
        self.animations = self._load_animations(player_class)
        path = Assets.sprite(CLASS_SHEETS.get(player_class, CLASS_SHEETS[PLAYER_CLASS]))
        # (Row 5: the Warrior's Flash Step and Parry, the Thief's Assassinate slash)
        self.flash_frames = None
        if os.path.exists(path) and player_class == "Warrior":
            self.flash_frames = load_flash_frames(path, SHEET_FRAME_SIZE, PLAYER_SIZE)
        elif os.path.exists(path) and player_class == "Thief":
            self.flash_frames = load_paired_frames(path, SHEET_FRAME_SIZE, PLAYER_SIZE)
        self.image = self.animations[self.facing]["idle"]
        self.frame_image = self.image

    # --- Input ------------------------------------------------------------- #
    def update_held(self, keys):
        """Keep self.held in press order; the last item is the newest input."""
        pressed = {d for d, codes in self.KEYMAP.items()
                   if any(keys[k] for k in codes)}

        self.held = [d for d in self.held if d in pressed]
        for direction in self.KEYMAP:
            if direction in pressed and direction not in self.held:
                self.held.append(direction)
                if direction in ("left", "right"):
                    self.last_sideways = direction

    def get_velocity(self):
        """Sum of held directions, normalized so diagonals aren't faster."""
        velocity = pygame.math.Vector2()
        for direction in self.held:
            velocity += self.DIRECTIONS[direction]
        if velocity.length_squared() > 0:
            velocity = velocity.normalize()
        return velocity

    def get_facing(self):
        """Most recently pressed direction that isn't canceled by its opposite."""
        for direction in reversed(self.held):
            if self.OPPOSITES[direction] not in self.held:
                return direction
        return None

    # --- Health ------------------------------------------------------------ #
    @property
    def is_alive(self):
        return self.health > 0

    @property
    def invulnerable(self):
        """True while dashing (a Flash Step's dash too), just after being hit,
        during Assassinate's strike, or during Ultimate Parry's riposte."""
        return (self.dashing or self.hurt_timer > 0 or self.assassin is not None   # (Assassinate's strike)
                or (self.flash is not None and self.flash["phase"] == "dash")
                or (self.parry is not None and self.parry["phase"] == "riposte"))

    def take_damage(self, amount, direction=None, through_dash=False):
        """Lose `amount` health unless invulnerable or already dead, and get
        knocked back toward `direction` (harder for bigger hits). With
        `through_dash`, dashing doesn't dodge it (only the safety just after
        a hit does). Returns True if the hit landed."""
        safe = self.hurt_timer > 0 if through_dash else self.invulnerable
        if (safe and self.is_alive and amount > 0 and self.flash is not None
                and self.flash["phase"] == "dash" and self.hurt_timer <= 0):
            self.flash["dodged"] = True     # Flash Step's dash dodged it (Through the Fire and Flames)
        if safe and self.is_alive and amount > 0:
            self.sense_dodge()              # (Sixth Sense: a stack, if it was dashed through)
        if self.buffs.get("final_focus", 0) > 0:
            return False                    # Final Focus: immune
        if not self.is_alive or safe:
            if self.dashing and self.is_alive and amount > 0 and self.has_skill("avoidance"):
                # Avoidance: dashed through something that would have hurt
                self.buffs["avoidance"] = SkillTree.AVOIDANCE_TIME
            return False
        amount = Progression.enemy_damage(amount)   # Enemies and traps hit harder in later dungeons
        scale = getattr(self, "enemy_damage_scale", 1.0)    # (A Buffed/Enfeebled enemy's blow: Main.update_enemy)
        amount = Enemy.scale_damage(amount, scale)  # (Rounded off: never a fraction)
        if self.wreathed:
            amount = max(1, round(amount * (1 + WREATHED_DAMAGE)))     # Wreathed: hit harder
        if self.parry is not None and self.parry["phase"] == "guard" and self.try_parry(amount):
            return False                    # Ultimate Parry: turned aside, and struck back
        if self.has_skill("sixth_sense") and self.sixth_sense >= SkillTree.SIXTH_SENSE_COST:
            # Sixth Sense: stacks spent, the hit ignored (the safety after a hit all the same)
            self.sixth_sense -= SkillTree.SIXTH_SENSE_COST
            self.hurt_timer = HURT_INVULNERABILITY
            self.focus_text = "Sixth Sense!"
            Sound.play("menu_select")
            return False
        # Damage reductions add up (see damage_reduction_parts; Hallowed
        # Ground's too, when the hit's from an enemy in the aura)
        cut = sum(share for _, share in self.damage_reduction_parts())
        if self.hallowed_hit():
            cut += HALLOWED_GROUND_REDUCTION
        predicted = self.predictive_ready and self.has_skill("predictive_counter")
        if predicted:
            cut += SkillTree.PREDICTIVE_COUNTER_REDUCTION   # Predictive Counter: this hit
        if self.has_skill("trap_disarm") and self.trap_hit():
            cut += SkillTree.TRAP_DISARM_REDUCTION          # Trap Disarm (Thief)
        if self.has_skill("defense_from_the_weak"):
            source = self.source_enemy()
            if source is not None and source.has_ailment:
                cut += SkillTree.DEFENSE_FROM_THE_WEAK_REDUCTION    # Defense From the Weak (Thief)
        if self.distorted:
            cut *= DISTORTED_REDUCTION              # Distorted: every reduction counts for half
        if cut:
            amount = max(1, round(amount * (1 - min(cut, MAX_DAMAGE_REDUCTION))))
        self.lose_health(amount)
        self.untouched_time = 0.0                       # (Can't Catch Me starts over)
        self.hurt_timer = HURT_INVULNERABILITY
        if self.channel is not None and self.channel["id"] == "shinjumonjigiri":
            self.redirect_taken += amount               # Redirected Power
        if self.health <= 0:
            self.try_final_focus()                      # Final Focus
        self.calm_time, self.predictive_ready = 0.0, False      # (Predictive Counter starts over)
        if self.has_skill("counter_offensive"):
            # Counter-Offensive: a hit (Burning and Poison ticks don't come through here)
            self.buffs["counter_offensive"] = self.counter_offensive_time
            self.counter_empowered = predicted              # (Doubled, if Predictive Counter set it off)
        if not (self.has_skill("resolute_faith") and self.casting):     # Resolute Faith
            self.knockback += Enemy.knockback_velocity(direction, amount,
                                                       KNOCKBACK_RESIST)
            if self.knockback.length() > MAX_KNOCKBACK_SPEED:
                self.knockback.scale_to_length(MAX_KNOCKBACK_SPEED)
        Sound.play("player_hurt")
        return True

    def apply_status(self, name, duration=None):
        """Start (or refresh) a status effect: "frozen" (slower, slower dash
        recharge), "burning" (a few quick hits of damage), "poisoned"
        (small hits of damage over a long time), "electrified" (now and
        then stopping dead while walking), "wreathed" (taking more
        damage), "enfeebled" (dealing less damage) or "dazzled" (a lower
        crit rate). Lasts `duration` seconds (default: the status's own
        *_TIME), shortened by status_time_factor; a skill that makes the
        player immune to it leaves it off."""
        factor = self.status_time_factor
        if name == "electrified" and self.has_skill("unbreakable_speed"):
            return                                  # Unbreakable Speed (Thief): immune
        if name == "burning" and self.has_skill("flameproof_robes"):
            return                                  # Flameproof Robes: immune
        if name == "frozen" and self.has_skill("hardy_constitution"):
            return                                  # Hardy Constitution: immune
        if name == "burning":
            # Hits come every BURN_INTERVAL no matter what; a shorter burn
            # (Purity) just has room for fewer of them.
            self.burn_length = BURN_TICKS * BURN_INTERVAL * factor
            self.burn_elapsed = 0.0
            self.burn_ticks_left = int(self.burn_length / BURN_INTERVAL + 1e-6)
            self.statuses[name] = self.burn_length
            self.status_lengths[name] = self.burn_length
            return
        if name == "poisoned" and self.has_skill("pure_spirit"):
            return                                  # Pure Spirit: immune
        if name == "poisoned":
            if not self.poisoned:
                self.poison_timer = POISON_INTERVAL     # First hit one interval from now
            duration = POISON_TIME if duration is None else duration
        if name == "frozen":
            duration = FROZEN_TIME if duration is None else duration
        if name == "electrified":
            duration = ELECTRIFIED_TIME if duration is None else duration
        if name == "wreathed":
            duration = WREATHED_TIME if duration is None else duration
        if name == "enfeebled":
            duration = ENFEEBLED_TIME if duration is None else duration
        if name == "dazzled":
            duration = DAZZLED_TIME if duration is None else duration
        if duration:
            duration *= factor                      # Purity
        if duration and duration >= self.statuses.get(name, 0.0):
            self.statuses[name] = duration
            self.status_lengths[name] = duration

    @property
    def status_time_factor(self):
        """How long status effects last compared with normal. The
        reductions add up: Purity, Radiant Purity while its health
        condition holds, the Bone Mender's Purifying Vapors, and Resistance
        Boons."""
        cut = (1 - PURITY_STATUS_FACTOR) if self.has_skill("purity") else 0.0
        cut += Boons.resistance_reduction(self)
        if self.buffs.get("purifying_vapors", 0) > 0:
            cut += PURIFYING_VAPORS_REDUCTION
        if self.has_skill("radiant_purity") and self.health_condition_met:
            cut += RADIANT_PURITY_REDUCTION + self.vestments_path_bonus
        return 1 - min(cut, MAX_STATUS_REDUCTION)       # (Capped: MAX_STATUS_REDUCTION)

    # --- Skills that depend on health (Vestments and friends) ------------- #
    @property
    def vestments_path(self):
        """"dark_vestments", "light_vestments" or None."""
        for path in VESTMENTS_PATH_BONUS:
            if self.has_skill(path):
                return path
        return None

    @property
    def vestments_path_bonus(self):
        """Extra effect (percentage points) from Dark or Light Vestments."""
        return VESTMENTS_PATH_BONUS.get(self.vestments_path, 0.0)

    @property
    def health_condition_met(self):
        """Whether the skills that work "at half health or more" are on
        right now: at half health or more normally, or at a quarter of
        health or less with Dark Vestments."""
        if self.vestments_path == "dark_vestments":
            return self.health <= self.max_health * DARK_VESTMENTS_HEALTH
        return self.health >= self.max_health * VESTMENTS_HEALTH

    def status_fraction(self, name):
        """How much of a status is left, 1 (just started) to 0 (ending)."""
        length = self.status_lengths.get(name) or 1.0
        return max(0.0, min(1.0, self.statuses.get(name, 0.0) / length))

    @property
    def frozen(self):
        return self.statuses.get("frozen", 0.0) > 0

    @property
    def burning(self):
        return "burning" in self.statuses

    @property
    def poisoned(self):
        return self.statuses.get("poisoned", 0.0) > 0

    @property
    def electrified(self):
        return self.statuses.get("electrified", 0.0) > 0

    @property
    def wreathed(self):
        return self.statuses.get("wreathed", 0.0) > 0

    @property
    def stalled(self):
        """True while an electric jolt has stopped the player dead."""
        return self.stall_timer > 0

    def update_statuses(self, dt):
        """Count statuses down; burning hurts every BURN_INTERVAL and
        poison every POISON_INTERVAL (both fixed, so a shorter status hurts
        fewer times). Electrified may stall a walking player; the shield
        decays and buffs count down too."""
        if "burning" in self.statuses:
            self.burn_elapsed += dt
            # A hit at every whole BURN_INTERVAL that fits in the burn
            hits_due = int(min(self.burn_elapsed, self.burn_length) / BURN_INTERVAL + 1e-6)
            hits_done = int(self.burn_length / BURN_INTERVAL + 1e-6) - self.burn_ticks_left
            for _ in range(max(0, hits_due - hits_done)):
                self.burn_ticks_left -= 1
                if self.is_alive and self.buffs.get("final_focus", 0) <= 0:
                    self.lose_health(BURN_DAMAGE)
                    self.untouched_time = 0.0       # (Can't Catch Me starts over)
                    self.try_final_focus()
            self.statuses["burning"] = max(0.0, self.burn_length - self.burn_elapsed)
            if self.burn_elapsed >= self.burn_length - 1e-6:
                del self.statuses["burning"]
                self.burn_ticks_left = 0
        self.stall_timer = max(0.0, self.stall_timer - dt)
        if self.electrified and self.held and not self.stalled and not self.dashing:
            # Walking while electrified: now and then a jolt stops them dead
            if random.random() < ELECTRIC_STALL_CHANCE * dt:
                self.stall_timer = ELECTRIC_STALL_TIME
        if self.poisoned:
            self.poison_timer -= dt
            while self.poison_timer <= 0:
                self.poison_timer += POISON_INTERVAL
                if self.is_alive and self.buffs.get("final_focus", 0) <= 0:
                    self.lose_health(POISON_DAMAGE)
                    self.untouched_time = 0.0       # (Can't Catch Me starts over)
                    self.try_final_focus()
        if self.shield > 0:                     # Any shield wearing away, a point at a time
            self.shield_decay += dt
            while self.shield_decay >= SkillTree.ANGELIC_ARMOR_DECAY and self.shield > 0:
                self.shield_decay -= SkillTree.ANGELIC_ARMOR_DECAY
                self.shield -= 1
        if self.shield <= 0:
            self.shield, self.shield_decay, self.shield_source = 0, 0.0, None
        for name in list(self.buffs):
            self.buffs[name] -= dt
            if self.buffs[name] <= 0:
                del self.buffs[name]
        for name in list(self.statuses):
            if name == "burning":
                continue                    # Counted above
            self.statuses[name] = max(0.0, self.statuses[name] - dt)
            if self.statuses[name] <= 0:
                del self.statuses[name]

    def lose_health(self, amount):
        """Take `amount` damage (after any reductions): the shield (Angelic
        Armor's, a Shield Potion's, Shielded Shadows') soaks up what it can
        first, and health loses the rest."""
        soaked = min(self.shield, amount)
        self.shield -= soaked
        self.health = max(0, self.health - (amount - soaked))

    def gain_shield(self, amount, source="angelic_armor"):
        """A shield of `amount` (whole points) from `source` ("angelic_armor", "shield_potion",
        "shielded_shadows").
        Shields don't stack: it replaces the one they have only if it's
        bigger than what's left of it. Shielded Shadows' is the exception: on
        top of its own shield, it adds to it. Returns True if it did either."""
        amount = int(amount)
        if source == "shielded_shadows" and self.shield > 0 and self.shield_source == source:
            amount += self.shield               # (Stacks with itself)
        if amount <= self.shield:
            return False
        self.shield = amount
        self.shield_decay = 0.0
        self.shield_source = source
        self.shield_full = max(self.shield, 1)
        return True

    def shield_source_name(self):
        """What gave the shield they have, by name (the Stats tab's)."""
        names = {"shield_potion": "Shield Potion", "shielded_shadows": "Shielded Shadows",
                 "angelic_armor": "Angelic Armor"}
        source = self.shield_source or "angelic_armor"
        if source in self.skill_tree.skills:
            return self._skill_name(source)
        return names.get(source, source)

    @property
    def angelic_armor_active(self):
        """Angelic Armor: any of its shield left (its damage reduction and
        damage are on; a Shield Potion's shield gives neither)."""
        return self.shield > 0 and self.shield_source == "angelic_armor"

    def heal(self, amount):
        """Regain health, up to max_health (or less, while Miasmic: health_cap).
        Always whole points: a share that works out to a fraction (e.g.
        a share of missing health) is rounded up, so health stays a whole
        number (and a sliver of a heal still gives 1)."""
        if amount <= 0:
            return
        whole = math.ceil(amount - 1e-9)
        self.health = min(self.health_cap, int(self.health) + whole)

    @property
    def health_cap(self):
        """The most health the player can have now: max_health, less
        MIASMIC_SHARE of it for each Miasmic stack."""
        return max(1, round(self.max_health * (1 - MIASMIC_SHARE * self.miasmic)))

    def add_miasmic(self):
        """One more Miasmic stack (up to MIASMIC_MAX): health over the new
        cap is lost."""
        self.miasmic = min(MIASMIC_MAX, self.miasmic + 1)
        self.health = min(self.health, self.health_cap)

    # --- Experience and gold ----------------------------------------------- #
    @property
    def xp_to_next_level(self):
        """Total XP this level takes (the XP bar's full width)."""
        return xp_needed(self.level)

    @property
    def xp_remaining(self):
        """XP still needed to reach the next level."""
        return self.xp_to_next_level - self.xp

    def gain_xp(self, amount):
        """Add XP, leveling up as many times as it covers (leftover XP
        carries into the next level). Returns how many levels were gained."""
        self.xp += amount
        levels = 0
        while self.xp >= self.xp_to_next_level:
            self.xp -= self.xp_to_next_level
            self.level += 1
            levels += 1
        self.skill_points += levels * SKILL_POINTS_PER_LEVEL
        return levels

    # --- Skills ------------------------------------------------------------ #
    @property
    def skill_tree(self):
        return SkillTree.get_tree(self.skill_tree_id)

    def skill_status(self, skill_id):
        """See SkillTree.status: "unlocked", "available", "unaffordable",
        "locked" or "excluded"."""
        return self.skill_tree.status(skill_id, self.unlocked_skills, self.skill_points)

    def unlock_skill(self, skill_id):
        """Spend skill points on a skill if its requirements are met and
        there are enough points. Returns True if it was unlocked."""
        tree = self.skill_tree
        if not tree.can_unlock(skill_id, self.unlocked_skills, self.skill_points):
            return False
        self.skill_points -= tree[skill_id].cost
        self.unlocked_skills.add(skill_id)
        if tree[skill_id].on_unlock is not None:
            tree[skill_id].on_unlock(self)
        if tree[skill_id].active is not None:
            self.active_skills.append(skill_id)     # Next number key
            self.cooldowns[skill_id] = 0.0          # Ready straight away
        return True

    @property
    def movement_bonus(self):
        """All movement speed bonuses added together (0.2 = +20%)."""
        bonus = 0.0
        if self.has_skill("divine_messenger"):
            bonus += DIVINE_MESSENGER_SPEED_BONUS
        bonus += self.alacrity_bonus
        if self.buffs.get("haste", 0) > 0:
            bonus += Consumables.HASTE_BONUS        # Haste Potion
        if self.buffs.get("avoidance", 0) > 0:
            bonus += SkillTree.AVOIDANCE_SPEED_BONUS   # Avoidance (Scholar)
        bonus += self.aged_wisdom_bonus
        if self.has_skill("tireless_scholar"):
            bonus += SkillTree.TIRELESS_SCHOLAR_SPEED  # Tireless Scholar
        if self.has_skill("thiefs_swiftness"):
            bonus += SkillTree.THIEFS_SWIFTNESS_SPEED  # Thief's Swiftness (Thief)
        if self.cant_catch_me_active:
            bonus += SkillTree.CANT_CATCH_ME_SPEED     # Can't Catch Me (Thief)
        if self.invisible and self.has_skill("rushing_shadows"):
            bonus += SkillTree.RUSHING_SHADOWS_SPEED   # Rushing Shadows (Thief)
        bonus += Boons.speed_bonus(self)            # Speed Boons
        if self.buffs.get("counter_offensive", 0) > 0 and self.has_skill("speed_counter"):
            bonus += SkillTree.SPEED_COUNTER_SPEED * self.counter_scale     # Speed Counter (Warrior)
        if self.distorted:
            bonus += DISTORTED_SPEED                # Distorted (the Devourer's void)
        return bonus

    @property
    def attack_speed(self):
        """How much faster than normal the player attacks (1.1 = 10% faster):
        weapon cooldowns (and a beam's damage ticks) are divided by this.
        Haste Potion, Fire Rate Boons (not while holding a beam), Desperate
        Arms, Ceaseless Aggression, Run and Gun and Sacred Arms."""
        return self.attack_speed_for(self.weapon)

    def attack_speed_for(self, weapon):
        """attack_speed, were the player holding `weapon` (a tooltip's)."""
        bonus = Consumables.HASTE_BONUS if self.buffs.get("haste", 0) > 0 else 0.0
        bonus += Boons.fire_rate_bonus(self, weapon)
        if self.desperate_arms_active:
            bonus += SkillTree.DESPERATE_ARMS_SPEED
        if self.has_skill("ceaseless_aggression"):
            bonus += SkillTree.CEASELESS_AGGRESSION_SPEED   # Ceaseless Aggression (Warrior)
        if self.run_and_gun_active:
            bonus += SkillTree.RUN_AND_GUN_SPEED            # Run and Gun (Thief)
        bonus += self.sacred_arms_bonus                     # Sacred Arms (Priest)
        return 1.0 + bonus

    @property
    def sacred_arms_bonus(self):
        """Sacred Arms (Priest): extra attack speed while its health
        condition is met (more with Dark / Light Vestments), else 0."""
        if self.has_skill("sacred_arms") and self.health_condition_met:
            return SACRED_ARMS_SPEED + self.vestments_path_bonus
        return 0.0

    @property
    def run_and_gun_active(self):
        """Run and Gun (Thief): Can't Catch Me is on, so attacks are faster too."""
        return self.has_skill("run_and_gun") and self.cant_catch_me_active

    @property
    def desperate_arms_active(self):
        """Desperate Arms (Scholar): every Active Skill the player has is out
        of charges (all recharging)."""
        return (self.has_skill("desperate_arms") and bool(self.active_skills)
                and all(self.charges_left(s) <= 0 for s in self.active_skills))

    @property
    def strategy_active(self):
        """Aura of Strategy (Scholar): no enemy is inside the aura, so Active
        Skills deal more damage."""
        return self.has_skill("aura_of_strategy") and self.enemies_in_aura == 0

    @property
    def walk_speed(self):
        """Walking speed: the base speed with every bonus added up and
        applied once (slowdowns like being frozen apply on top, in move)."""
        return self.speed * (1 + self.movement_bonus)

    # --- Aura ----------------------------------------------------------------- #
    @property
    def has_aura(self):
        """True once any aura skill is unlocked."""
        tree = self.skill_tree
        return any(tree[s].kind == "aura" for s in self.unlocked_skills if s in tree.skills)

    @property
    def alacrity_bonus(self):
        """Aura of Alacrity's walking speed bonus right now: an equal share
        for each enemy in the aura, up to the full AURA_ALACRITY_SPEED_BONUS
        at AURA_ALACRITY_ENEMIES or more (0 without the skill)."""
        if not self.has_skill("aura_of_alacrity"):
            return 0.0
        share = min(self.enemies_in_aura, AURA_ALACRITY_ENEMIES) / AURA_ALACRITY_ENEMIES
        return AURA_ALACRITY_SPEED_BONUS * share

    @property
    def alacrity_active(self):
        """Aura of Alacrity is speeding the player up (any enemy in the aura)."""
        return self.alacrity_bonus > 0

    @property
    def aura_radius(self):
        """The aura's radius in pixels: bigger for a while after Prayer of
        Healing with Benediction."""
        radius = AURA_RADIUS
        if self.buffs.get("benediction", 0) > 0:
            radius *= 1 + SkillTree.BENEDICTION_AURA
        return round(radius)

    def in_aura(self, point):
        """True if `point` is within the aura's radius of the player."""
        return pygame.math.Vector2(point).distance_to(self.hitbox.center) <= self.aura_radius

    def draw_aura(self, surface):
        """A faint ring around the player (with any aura skill), brighter
        while an aura's effect is on."""
        if not self.has_aura or not self.is_alive:
            return
        # Brighter while an aura's doing something: Aura of Alacrity's speed,
        # Aura of Strategy's damage while there are enemies about, Aura of
        # Challenge's damage, or Aura of Hindering's slow
        bright = (self.alacrity_active or (self.strategy_active and self.enemies_in_room > 0)
                  or self.challenge_bonus > 0
                  or (self.has_skill("aura_of_hindering") and self.enemies_in_aura > 0))
        radius = self.aura_radius
        key = ("aura", bright, radius)
        ring = self._tinted.get(key)
        if ring is None:
            size = radius * 2 + 4
            ring = pygame.Surface((size, size), pygame.SRCALPHA)
            center = (size // 2, size // 2)
            pygame.draw.circle(ring, (*AURA_COLOR, 34 if bright else 14), center, radius)
            pygame.draw.circle(ring, (*AURA_COLOR, 120 if bright else 55), center, radius, width=2)
            self._tinted[key] = ring
        surface.blit(ring, ring.get_rect(center=self.hitbox.center))

    # --- Active Skills ------------------------------------------------------ #
    def active_skill_slots(self):
        """[(key number, Skill, seconds of cooldown left), ...] in key order."""
        tree = self.skill_tree
        return [(i + 1, tree[sid], self.cooldowns.get(sid, 0.0))
                for i, sid in enumerate(self.active_skills[:ACTIVE_SKILL_KEYS])]

    def use_active_skill(self, slot, game=None):
        """Use the Active Skill on number key `slot` (1 = the first unlocked).
        Returns its result text (e.g. "+12 HP") if it was used, or None (no
        skill there, still cooling down, or nothing to do right now)."""
        if not self.is_alive or self.grappled or not 1 <= slot <= len(self.active_skills):
            return None
        skill_id = self.active_skills[slot - 1]
        if self.channel is not None:
            if self.channel["id"] == skill_id:
                self.channel = None             # Pressed again: stop channeling
                return "Lowered" if self.skill_tree[skill_id].active.hold else None
            return None                         # Busy channeling something else
        if not self.skill_ready(skill_id):
            return None                         # No charge left, or just used
        active = self.skill_tree[skill_id].active
        if active.channel > 0:
            if active.check is not None and not active.check(self):
                return None
            if skill_id == "flash_step" and self.buffs.pop("combo_step", 0) > 0:
                self.flash_free = True              # Combo Step: this one's free
            if skill_id == "shinjumonjigiri":
                self.redirect_taken = 0             # (Redirected Power counts from here)
            self.mark_stealth_cast(skill_id)        # (Stealth Strike: before Vanish ends)
            if skill_id != "assassinate":           # (Assassinate: not until it's done)
                self.break_vanish()                 # (Vanish: using an Active Skill ends it)
            self.channel = {"id": skill_id, "time": 0.0, "length": self.channel_length(skill_id),
                            "hold": active.hold, "ready": False}
            self.begin_cast()
            return ""                           # Started (it happens when the channel ends)
        self.mark_stealth_cast(skill_id)        # (Stealth Strike: before Vanish ends)
        self.break_vanish()
        result = active.use(self, game)
        if result is not None and active.cooldown_on_use:
            self.spend_charge(skill_id)
        return result

    def update_channel(self, dt, game=None):
        """Advance a channel. When it finishes, the skill takes effect and
        its cooldown starts. Returns (skill id, result text) then, else None.
        A held channel instead becomes "ready" and stays until it's fired."""
        if self.channel is None:
            return None
        if not self.is_alive:
            self.channel = None
            return None
        if self.channel["ready"]:
            return None                         # Held, waiting to be fired
        self.channel["time"] = min(self.channel["length"], self.channel["time"] + dt)
        if self.channel["time"] < self.channel["length"]:
            return None
        skill_id = self.channel["id"]
        if self.channel["hold"]:
            self.channel["ready"] = True
            return skill_id, self.skill_tree[skill_id].active.use(self, game)
        self.channel = None
        result = self.skill_tree[skill_id].active.use(self, game)
        if result is not None:
            self.spend_charge(skill_id)
        return skill_id, result

    def channel_length(self, skill_id):
        """Seconds `skill_id`'s channel takes (shorter with Quickened Casting;
        none for Flash Step with Instant Step)."""
        length = self.skill_tree[skill_id].active.channel
        if skill_id == "flash_step" and self.has_skill("instant_step"):
            return 0.0                  # Instant Step: ready at once
        if self.has_skill("quickened_casting"):
            length *= SkillTree.QUICKENED_CASTING_CHANNEL
        return length

    def start_cooldown(self, skill_id):
        """Use up a charge now (for skills that don't when their key is
        pressed, like Judgement Bolt once it's fired)."""
        self.spend_charge(skill_id)

    # --- Charges ------------------------------------------------------------ #
    # cooldowns[id] counts down to the next charge coming back, and
    # spent_charges[id] is how many are recharging. Once the countdown is at
    # 0 every charge is back.
    def max_charges(self, skill_id):
        """Its starting charges (usually 1), plus one for each unlocked skill
        adding a charge to it."""
        tree = self.skill_tree
        return tree[skill_id].active.charges + sum(1 for s in self.unlocked_skills
                       if s in tree.skills and tree[s].extra_charge == skill_id)

    def charges_left(self, skill_id):
        """Charges of `skill_id` that are ready to use now."""
        spent = self.spent_charges.get(skill_id, 0) if self.cooldowns.get(skill_id, 0.0) > 0 else 0
        return max(0, self.max_charges(skill_id) - spent)

    def skill_ready(self, skill_id):
        """A charge is left, and it wasn't used within SKILL_REUSE_DELAY.
        (Flash Step during Combo Step: always: it costs no charge.)"""
        if skill_id == "flash_step" and self.buffs.get("combo_step", 0) > 0:
            return True
        if self.charges_left(skill_id) <= 0:
            return False
        recharging = self.cooldowns.get(skill_id, 0.0) > 0
        return not (recharging and self.reuse_delay.get(skill_id, 0.0) > 0)

    def spend_charge(self, skill_id):
        """Use a charge: it starts recharging at once (if none already is;
        otherwise it waits its turn), and the skill can't be used again for
        SKILL_REUSE_DELAY."""
        if self.cooldowns.get(skill_id, 0.0) <= 0:
            self.spent_charges[skill_id] = 0
            self.cooldowns[skill_id] = self.cooldown_for(skill_id)
        self.spent_charges[skill_id] = self.spent_charges.get(skill_id, 0) + 1
        self.reuse_delay[skill_id] = SKILL_REUSE_DELAY
        self.skill_used()

    def skill_used(self):
        """An Active Skill's been used (a charge spent, or a free Flash
        Step): Flow of Battle."""
        if self.has_skill("flow_of_battle"):
            self.buffs["flow_of_battle"] = SkillTree.FLOW_OF_BATTLE_TIME    # Flow of Battle: a skill used

    def cooldown_for(self, skill_id):
        """An Active Skill's full cooldown, after upgrades (Quick Judgement,
        Compressed Cooldown)."""
        cooldown = self.skill_tree[skill_id].active.cooldown
        if skill_id == "judgement_bolt" and self.has_skill("quick_judgement"):
            cooldown *= SkillTree.QUICK_JUDGEMENT_COOLDOWN
        if self.has_skill("compressed_cooldown"):
            cooldown *= SkillTree.COMPRESSED_COOLDOWN
        return cooldown

    def clear_statuses(self):
        """End every status effect at once (Cleansing Prayer; going through
        a portal)."""
        self.statuses.clear()
        self.burn_ticks_left = 0
        self.stall_timer = 0.0

    def refresh_skills(self):
        """Every Active Skill ready again with all its charges, and the dash
        ready too (going through a portal into a new dungeon)."""
        self.dash_cooldown_left = 0.0
        for skill_id in self.cooldowns:
            self.cooldowns[skill_id] = 0.0
        self.spent_charges.clear()
        self.reuse_delay.clear()

    def update_cooldowns(self, dt, room_cleared):
        """Count Active Skill cooldowns (and reuse delays) down: at
        CLEARED_ROOM_COOLDOWN_RATE of the usual rate while the room has no
        enemies left (Flash Step at its full rate with Readied Step), and
        faster with No Matter the Odds. As each charge comes back, the next
        spent one starts recharging."""
        rate = CLEARED_ROOM_COOLDOWN_RATE if room_cleared else 1.0
        for skill_id in self.reuse_delay:
            self.reuse_delay[skill_id] = max(0.0, self.reuse_delay[skill_id] - dt)
        for skill_id in self.cooldowns:
            left = self.cooldowns[skill_id]
            if left <= 0:
                continue
            full = skill_id == "flash_step" and self.has_skill("readied_step")     # Readied Step
            left -= dt * (1.0 if full else rate) * self.odds_recharge   # (No Matter the Odds)
            if left <= 0:                       # A charge is back
                spent = self.spent_charges.get(skill_id, 0) - 1
                if spent > 0:
                    left += self.cooldown_for(skill_id)     # The next one starts
                else:
                    spent, left = 0, 0.0
                self.spent_charges[skill_id] = spent
            self.cooldowns[skill_id] = max(0.0, left)

    def has_skill(self, skill_id):
        return skill_id in self.unlocked_skills

    def set_level(self, level):
        """Debug: jump straight to `level`, with the skill points every level
        gained along the way would have given (XP toward the next level
        starts at 0). Going down a level takes nothing away."""
        gained = max(0, level - self.level)
        self.level = level
        self.xp = 0
        self.skill_points += gained * SKILL_POINTS_PER_LEVEL

    def add_gold(self, amount):
        self.gold += amount

    # --- Shooting ---------------------------------------------------------- #
    @property
    def sprite_center(self):
        """The middle of the drawn sprite (the hitbox center minus
        HITBOX_OFFSET). The aim arrow circles this point and shots leave from it."""
        return pygame.math.Vector2(self.hitbox.center) - self.hitbox_offset

    def aim_at(self, point):
        """Point the aim toward a position in room coordinates (the game
        converts the mouse position before calling this). If the point is on
        top of the player, the previous aim is kept."""
        direction = pygame.math.Vector2(point) - self.sprite_center
        if direction.length_squared() > 1:
            self.aim = direction.normalize()

    @property
    def shot_ready(self):
        if self.grappled or self.flash is not None or self.parry is not None or self.assassin is not None:
            return False                # (Held fast, or mid-Flash Step, Ultimate Parry or Assassinate: no shooting)
        if self.weapon.beam is not None:
            return self.is_alive and not self.overheated
        return self.is_alive and self.shot_cooldown_left <= 0

    def try_fire(self, projectiles):
        """Fire the held weapon from the aim arrow toward where it points,
        adding its shot(s) to `projectiles`. Returns True if it fired, False
        while the cooldown is still running."""
        if (not self.shot_ready or self.weapon.beam is not None or self.weapon.bow is not None
                or self.weapon.melee is not None):
            return False                # (A beam fires through Main.update_beam, a bow on
                                        # release, a blade through Main.try_slash)
        self.shot_cooldown_left = self.weapon.cooldown / self.attack_speed
        burst = self.weapon.burst
        if burst is not None:
            # A burst: this shot now, the rest `gap` apart (update_burst), and the
            # cooldown (the wait for the next burst) only once the last has gone
            self.burst_left = burst["count"] - 1
            self.burst_timer = burst["gap"]
            self.shot_cooldown_left += burst["gap"] * (burst["count"] - 1)
        self.fire_shots(projectiles)
        return True

    def update_burst(self, dt, projectiles):
        """A burst weapon's burst carrying on (fired by try_fire): its next
        shot each `gap`, whether or not the button's still held."""
        if self.burst_left <= 0:
            return
        if self.weapon.burst is None or not self.is_alive or self.grappled:
            self.burst_left = 0             # (Swapped weapons, or held fast: the burst's cut short)
            return
        self.burst_timer -= dt
        while self.burst_left > 0 and self.burst_timer <= 0:
            self.burst_left -= 1
            self.burst_timer += self.weapon.burst["gap"]
            self.fire_shots(projectiles)

    def fire_shots(self, projectiles):
        """The held weapon's shot(s), from the aim arrow toward where it points."""
        Sound.play("player_shoot")
        start = self.sprite_center + self.aim * AIM_ORBIT_RADIUS
        # Shots stop at real walls but fly over the open air beside a bridge.
        walls = self.room.wall_rects if self.room is not None else self.walls
        stun = self.stunning_attack             # (Stunning Shadows: ending invisibility)
        death = self.death_shadow_attack        # (Death Shadow: likewise)
        crit = self.crit_rate_for()
        for shot in self.weapon.make_shots(start, self.aim, self.damage_multiplier,
                                           walls, self.bounds):
            shot.stealth_stun = stun
            shot.death_shadow = death
            shot.crit_rate = crit           # (Its chance to be a critical hit: Main.attack_damage)
            projectiles.add(shot)
        self.break_vanish()                 # (Vanish: attacking ends it, after Stealth Strike counts)

    # --- Weapon slots ------------------------------------------------------ #
    def holds_weapon(self, weapon_id):
        """True if `weapon_id` is in either weapon slot."""
        return any(w is not None and w.id == weapon_id for w in self.weapons)

    @property
    def weapon(self):
        """The weapon in the active slot (what attacking uses)."""
        return self.weapons[self.active_slot]

    @weapon.setter
    def weapon(self, weapon):
        self.weapons[self.active_slot] = weapon

    @property
    def other_weapon(self):
        """The weapon in the other slot, or None if it's empty."""
        return self.weapons[1 - self.active_slot]

    def empty_slot(self):
        """A slot with no weapon in it, or None if both are full."""
        return next((i for i, w in enumerate(self.weapons) if w is None), None)

    def switch_weapon(self):
        """Q: make the other slot active (if there's a weapon in it). Drawing
        a bow or a slash's swing-back doesn't carry over. Returns True if it
        switched."""
        if self.other_weapon is None:
            return False
        self.active_slot = 1 - self.active_slot
        self.bow_charge = None
        self.slash_side = 1
        # A slow weapon's cooldown doesn't carry over onto a quick one
        self.shot_cooldown_left = min(self.shot_cooldown_left, self.weapon.cooldown)
        return True

    # --- Bows -------------------------------------------------------------- #
    def draw_bow(self, dt):
        """Holding the button with a bow: start drawing (once it's ready to
        shoot again) or keep drawing."""
        if self.bow_charge is None:
            if not self.shot_ready:
                return
            self.bow_charge = 0.0
        self.bow_charge += dt

    @property
    def bow_share(self):
        """How fully drawn the bow is: 0-1 (0 when not drawing)."""
        if self.bow_charge is None or self.weapon.bow is None:
            return 0.0
        return min(1.0, self.bow_charge / self.weapon.bow["charge_time"])

    # --- Critical hits ------------------------------------------------------ #
    def crit_rate_for(self, weapon=None, charge=None):
        """The chance (0-1) a hit with `weapon` (default the one in hand) is
        a critical hit: BASE_CRIT_RATE, Critical Rate Boons, and its Crit
        Rate Mod (a bow's, by `charge`: seconds drawn). Never for a beam."""
        weapon = weapon or self.weapon
        if not weapon.can_crit:
            return 0.0
        rate = (BASE_CRIT_RATE + Boons.crit_rate_bonus(self) + weapon.crit_mod(charge)
                + self.critical_counter_rate - self.dazzled_crit)
        return min(1.0, max(0.0, rate))

    @property
    def dazzled_crit(self):
        """Dazzled (the Ninja's): how much lower the crit rate is now (else 0)."""
        return DAZZLED_CRIT if self.statuses.get("dazzled", 0) > 0 else 0.0

    @property
    def critical_counter_on(self):
        """Critical Counter (Warrior): its bonuses are on while Counter-Offensive is."""
        return self.buffs.get("counter_offensive", 0) > 0 and self.has_skill("critical_counter")

    @property
    def critical_counter_rate(self):
        """Critical Counter's crit rate now (Predictive Counter: more)."""
        return SkillTree.CRITICAL_COUNTER_RATE * self.counter_scale if self.critical_counter_on else 0.0

    @property
    def critical_counter_damage(self):
        """Critical Counter's crit damage now (Predictive Counter: more)."""
        return SkillTree.CRITICAL_COUNTER_DAMAGE * self.counter_scale if self.critical_counter_on else 0.0

    @property
    def crit_damage(self):
        """How much more a critical hit deals: 0.5 is +50%."""
        return BASE_CRIT_DAMAGE + Boons.crit_damage_bonus(self) + self.critical_counter_damage

    def bow_arrow_damage(self, charge=None, weapon=None):
        """The damage the arrow would deal, loosed now (or after `charge`
        seconds): the bow's, by how long it's drawn, times the player's
        damage bonus; fully drawn, Drawstring Boons add theirs."""
        weapon = weapon or self.weapon          # (Or another bow: a tooltip's)
        charge = self.bow_charge if charge is None else charge
        damage = weapon.bow_damage(charge or 0.0) * self.damage_multiplier_for(weapon)
        if (charge or 0.0) >= weapon.bow["charge_time"]:
            damage *= 1 + Boons.drawstring_bonus(self)
        return damage

    def release_bow(self, projectiles):
        """Let go: loose the arrow (dealing bow_arrow_damage), then the
        bow's short cooldown before it can be drawn again."""
        if self.bow_charge is None:
            return False
        damage = self.bow_arrow_damage()
        crit = self.crit_rate_for(charge=self.bow_charge)     # (Higher the further it's drawn)
        self.bow_charge = None
        if not self.is_alive or self.grappled:
            return False
        stun = self.stunning_attack         # (Stunning Shadows: ending invisibility)
        death = self.death_shadow_attack    # (Death Shadow: likewise)
        self.break_vanish()                 # (Vanish: attacking ends it)
        self.shot_cooldown_left = self.weapon.cooldown / self.attack_speed
        Sound.play("player_shoot")
        start = self.sprite_center + self.aim * AIM_ORBIT_RADIUS
        walls = self.room.wall_rects if self.room is not None else self.walls
        arrow = self.weapon.make_arrow(start, self.aim, damage, walls, self.bounds)
        arrow.stealth_stun = stun
        arrow.death_shadow = death
        arrow.crit_rate = crit
        projectiles.add(arrow)
        return True

    # --- Dash -------------------------------------------------------------- #
    @property
    def dash_ready(self):
        """True if a dash can start now: off cooldown, and not casting, held
        fast, or mid-Flash Step, Ultimate Parry or Assassinate."""
        return (not self.dashing and self.dash_cooldown_left <= 0 and not self.casting
                and not self.grappled and self.flash is None and self.parry is None
                and self.assassin is None)

    # --- Grappled (by a Zombie) ---------------------------------------------- #
    @property
    def grappled(self):
        return self.grappled_by is not None

    @property
    def can_be_grappled(self):
        """True if a grab now would take hold: alive, on the ground, not
        dashing or just hurt, not being thrown or already held, and not
        still immune from the last grapple (GRAPPLE_IMMUNITY)."""
        return (self.is_alive and not self.invulnerable and not self.grappled and not self.invisible
                and self.grapple_immune <= 0 and self.throw_left <= 0 and self.lift == 0)

    def grab(self, enemy):
        """`enemy` takes hold: the player stops where they are, dropping any
        dash, push or channel, and can't move, dash, shoot or use Active
        Skills until released (see release)."""
        self.grappled_by = enemy
        self.dashing = False
        self.flash = None
        self.channel = None
        self.moving = False
        self.knockback.update(0, 0)
        self.throw_left = 0.0

    def release(self, direction=None, distance=0):
        """Let go, flinging the player `distance` pixels toward `direction`
        (if given). They're immune to grapples for GRAPPLE_IMMUNITY seconds."""
        if not self.grappled:
            return
        self.grappled_by = None
        self.grapple_immune = GRAPPLE_IMMUNITY
        if direction is not None and distance > 0:
            self.throw(direction, distance)

    # --- Casting (aiming an Active Skill) ------------------------------------- #
    @property
    def casting(self):
        """True while channeling an Active Skill (aiming Judgement Bolt
        counts): the player stands still in the casting pose."""
        return self.channel is not None

    @property
    def channeling_skill(self):
        """The id of the skill being channeled (or aimed), or None."""
        return self.channel["id"] if self.channel is not None else None

    @property
    def armed_skill(self):
        """A held channel that's charged and ready to fire (Judgement Bolt
        once its wind-up is done), or None."""
        channel = self.channel
        return channel["id"] if channel is not None and channel["ready"] else None

    @armed_skill.setter
    def armed_skill(self, skill_id):
        """Setting None ends a held channel (fired or lowered); setting an
        id readies that skill straight away, skipping its wind-up."""
        if skill_id is None:
            if self.channel is not None and self.channel["hold"]:
                self.channel = None
            return
        length = self.channel_length(skill_id)
        self.channel = {"id": skill_id, "time": length, "length": length,
                        "hold": True, "ready": True}
        self.begin_cast()

    @property
    def damage_multiplier(self):
        """How much damage the player's normal attacks deal: 1 plus every
        bonus on now (Purging Prayer, Counter-Offensive, Aura of Challenge,
        Way of Steel / Aiming, Intense Focus, Flow of Battle, Aged Wisdom,
        Stealth Strike, Angelic Armor, and the Boons for the kind of weapon
        held: Gun Boons for a gun, Wand Boons for a staff, and so on), times
        enfeebled_factor. Active Skills aren't affected: see Magic Boons,
        Main.skill_damage_factor."""
        return self.damage_multiplier_for(self.weapon)

    def damage_multiplier_for(self, weapon):
        """damage_multiplier, were the player holding `weapon` (a tooltip's:
        its own kind's Boons count, not the held weapon's)."""
        bonus = PURGING_PRAYER_DAMAGE if self.buffs.get("purging_prayer", 0) > 0 else 0.0
        if self.buffs.get("counter_offensive", 0) > 0:
            bonus += self.counter_offensive_bonus(weapon)   # Counter-Offensive (Warrior)
        bonus += self.challenge_bonus                       # Aura of Challenge (Warrior)
        bonus += self.weapon_way_bonus(weapon)              # Way of Steel / Aiming (Warrior)
        if self.buffs.get("intense_focus", 0) > 0:
            bonus += SkillTree.INTENSE_FOCUS_DAMAGE * self.intense_scale    # Intense Focus (Warrior)
        if self.buffs.get("flow_of_battle", 0) > 0:
            bonus += SkillTree.FLOW_OF_BATTLE_DAMAGE        # Flow of Battle (Warrior)
        bonus += Boons.weapon_damage_bonus(self, weapon)
        bonus += self.aged_wisdom_bonus
        bonus += self.stealth_strike_bonus(weapon)          # Stealth Strike (Thief)
        if self.angelic_armor_active:
            bonus += SkillTree.ANGELIC_ARMOR_DAMAGE         # Angelic Armor (Priest)
        return (1.0 + bonus) * self.enfeebled_factor

    @property
    def enfeebled_factor(self):
        """Enfeebled: all damage dealt ENFEEBLED_DAMAGE less (else 1)."""
        return 1 - ENFEEBLED_DAMAGE if self.statuses.get("enfeebled", 0) > 0 else 1.0

    # --- Stats (the pause menu's Stats tab: Main.draw_stats_tab) ---------- #
    def _skill_name(self, skill_id):
        """A skill's name in this player's tree (its id if it isn't there)."""
        tree = self.skill_tree
        return tree[skill_id].name if skill_id in tree.skills else skill_id

    def damage_reduction_parts(self):
        """[(source, share)] of every damage reduction on right now (they add
        up in take_damage, capped at MAX_DAMAGE_REDUCTION). Hallowed Ground's
        isn't here: it depends on where the hit comes from (hallowed_hit)."""
        parts = []
        if self.has_skill("vestments") and self.health_condition_met:
            parts.append((self._skill_name("vestments"),
                          (1 - VESTMENTS_DAMAGE_FACTOR) + self.vestments_path_bonus))
        if self.has_skill("holy_channeling") and self.casting:
            parts.append((self._skill_name("holy_channeling"), HOLY_CHANNELING_REDUCTION))
        if self.angelic_armor_active:
            parts.append((self._skill_name("angelic_armor"), SkillTree.ANGELIC_ARMOR_REDUCTION))
        if self.golden_shield_reduction:
            parts.append((f"{self._skill_name('golden_shield')} x{self.golden_shield_stacks}",
                          self.golden_shield_reduction))
        if self.has_skill("warriors_resilience"):
            parts.append((self._skill_name("warriors_resilience"), SkillTree.WARRIORS_RESILIENCE))
        if self.buffs.get("intense_focus", 0) > 0:
            parts.append((self._skill_name("intense_focus"),
                          SkillTree.INTENSE_FOCUS_REDUCTION * self.intense_scale))
        if self.boons.get("defense_boon", 0):
            parts.append((f"Defense Boon x{self.boons['defense_boon']}", Boons.defense_reduction(self)))
        return parts

    def stat_sheet(self):
        """The player's totals right now, for the Stats tab: [(section,
        [row, ...]), ...], each row {"label", "value", "good" (is it a bonus
        at all), "parts" (where it comes from: ["Speed Boon x2 +10%", ...]),
        "note" (anything else, e.g. what's conditional), "value_color"}."""
        def pct(share, sign=True):
            text = f"{share * 100:+.1f}" if sign else f"{share * 100:.1f}"
            return text.replace(".0", "") + "%"

        def boons(boon_id, each, unit=pct):
            n = self.boons.get(boon_id, 0)
            return (f"{Boons.get(boon_id).name} x{n}", each * n) if n else None

        def row(label, value, parts=(), note=None, good=None):
            parts = [p for p in parts if p]
            shown = [f"{name} {pct(v) if isinstance(v, float) else v}" for name, v in parts]
            return {"label": label, "value": value, "parts": shown, "note": note,
                    "good": bool(parts) if good is None else good}

        name = self._skill_name
        has = self.has_skill
        sheet = []

        # --- Survival ---
        boon_health = Boons.HEALTH_BOON_HEALTH * self.boons.get("health_boon", 0)
        skill_health = self.max_health - MAX_HEALTH - boon_health
        health_parts = [("Base", str(MAX_HEALTH))]
        if boon_health:
            health_parts.append((f"Health Boon x{self.boons['health_boon']}", f"+{boon_health}"))
        if skill_health:
            health_parts.append(("Skills", f"{skill_health:+d}"))
        reduction = self.damage_reduction_parts()
        total_cut = min(sum(v for _, v in reduction) * (DISTORTED_REDUCTION if self.distorted else 1.0),
                        MAX_DAMAGE_REDUCTION)
        waiting = []                    # Reductions they have that aren't on right now
        if has("vestments") and not self.health_condition_met:
            when = "a quarter of health or less" if self.vestments_path == "dark_vestments" else "half health or more"
            waiting.append(f"{name('vestments')} at {when}")
        if has("holy_channeling") and not self.casting:
            waiting.append(f"{name('holy_channeling')} while channeling")
        if has("hallowed_ground"):
            waiting.append(f"{name('hallowed_ground')} {pct(HALLOWED_GROUND_REDUCTION, False)} "
                           "against enemies in your aura")
        note = "Capped at " + pct(MAX_DAMAGE_REDUCTION, False) + "."
        if self.distorted:
            note = "Halved: you're Distorted. " + note
        if self.predictive_ready and has("predictive_counter"):
            note = (f"Next hit: {pct(SkillTree.PREDICTIVE_COUNTER_REDUCTION)} more "
                    f"({name('predictive_counter')}). " + note)
        if waiting:
            note = "Not on now: " + "; ".join(waiting) + ". " + note
        factor = self.status_time_factor
        status_parts = [(name("purity"), -(1 - PURITY_STATUS_FACTOR)) if has("purity") else None,
                        ("Purifying Vapors", -PURIFYING_VAPORS_REDUCTION)
                        if self.buffs.get("purifying_vapors", 0) > 0 else None,
                        (name("radiant_purity"), -(RADIANT_PURITY_REDUCTION + self.vestments_path_bonus))
                        if has("radiant_purity") and self.health_condition_met else None,
                        (f"Resistance Boon x{self.boons['resistance_boon']}", -Boons.resistance_reduction(self))
                        if self.boons.get("resistance_boon", 0) else None]
        sheet.append(("Survival", [
            row("Max Health", str(self.max_health), health_parts, good=self.max_health > MAX_HEALTH),
            *([row("Shield", str(self.shield),
                   [(self.shield_source_name(), f"+{self.shield}")] if self.shield else [],
                   f"Lost before health; 1 point wears away every "
                   f"{SkillTree.ANGELIC_ARMOR_DECAY:g}s. Shields don't stack: only the biggest counts.")]
              if has("angelic_armor") or has("shielded_shadows") or self.shield else []),
            row("Damage Reduction", pct(total_cut, False), reduction, note),
            row("Status Effect Duration", pct(factor - 1), status_parts,
                "Burning, Poisoned, Frozen, Electrified, Wreathed. Capped at "
                + pct(MAX_STATUS_REDUCTION, False) + " shorter."),
        ]))

        # --- Movement ---
        move_parts = [(name("divine_messenger"), DIVINE_MESSENGER_SPEED_BONUS) if has("divine_messenger") else None,
                      (name("aura_of_alacrity"), self.alacrity_bonus) if self.alacrity_bonus else None,
                      ("Haste Potion", Consumables.HASTE_BONUS) if self.buffs.get("haste", 0) > 0 else None,
                      (name("avoidance"), SkillTree.AVOIDANCE_SPEED_BONUS)
                      if self.buffs.get("avoidance", 0) > 0 else None,
                      (f"{name('aged_wisdom')} x{self.aged_wisdom_floors}", self.aged_wisdom_bonus)
                      if self.aged_wisdom_bonus else None,
                      (name("tireless_scholar"), SkillTree.TIRELESS_SCHOLAR_SPEED) if has("tireless_scholar") else None,
                      (name("thiefs_swiftness"), SkillTree.THIEFS_SWIFTNESS_SPEED) if has("thiefs_swiftness") else None,
                      (name("cant_catch_me"), SkillTree.CANT_CATCH_ME_SPEED) if self.cant_catch_me_active else None,
                      (name("rushing_shadows"), SkillTree.RUSHING_SHADOWS_SPEED)
                      if self.invisible and has("rushing_shadows") else None,
                      boons("speed_boon", Boons.SPEED_BOON_SPEED),
                      (name("speed_counter"), SkillTree.SPEED_COUNTER_SPEED * self.counter_scale)
                      if self.buffs.get("counter_offensive", 0) > 0 and has("speed_counter") else None,
                      ("Distorted", DISTORTED_SPEED) if self.distorted else None]
        dash_cut = 0.0
        dash_parts = []
        if has("blessed_dash") and self.health_condition_met:
            cut = (1 - BLESSED_DASH_COOLDOWN) + self.vestments_path_bonus
            dash_cut += cut
            dash_parts.append((name("blessed_dash"), -cut))
        if has("getaway"):
            dash_cut += SkillTree.GETAWAY_DASH_REDUCTION
            dash_parts.append((name("getaway"), -SkillTree.GETAWAY_DASH_REDUCTION))
        dash = DASH_COOLDOWN * (1 - dash_cut)
        dash_note = None
        if has("blessed_dash") and not self.health_condition_met:
            dash_note = f"{name('blessed_dash')} isn't on now (its health condition)."
        sheet.append(("Movement", [
            row("Movement Speed", f"{round(self.walk_speed)} ({pct(self.movement_bonus)})", move_parts),
            row("Dash Cooldown", f"{dash:.2f}".rstrip("0").rstrip(".") + "s", dash_parts, dash_note),
            row("Dash Distance", pct(Boons.dash_range_factor(self) - 1),
                [boons("long_dash_boon", Boons.LONG_DASH_BOON_RANGE)]),
        ]))

        # --- Damage ---
        general = [(name("purging_prayer"), PURGING_PRAYER_DAMAGE) if self.buffs.get("purging_prayer", 0) > 0 else None,
                   (name("counter_offensive"), SkillTree.COUNTER_OFFENSIVE_DAMAGE * self.counter_scale)
                   if self.buffs.get("counter_offensive", 0) > 0 else None,
                   (name("flow_of_battle"), SkillTree.FLOW_OF_BATTLE_DAMAGE)
                   if self.buffs.get("flow_of_battle", 0) > 0 else None,
                   (f"{name('aura_of_challenge')} x{self.aura_count}",
                    self.challenge_bonus) if self.challenge_bonus else None,
                   (name("intense_focus"), SkillTree.INTENSE_FOCUS_DAMAGE * self.intense_scale)
                   if self.buffs.get("intense_focus", 0) > 0 else None,
                   (f"{name('aged_wisdom')} x{self.aged_wisdom_floors}", self.aged_wisdom_bonus)
                   if self.aged_wisdom_bonus else None,
                   (name("stealth_strike"), self.stealth_strike_bonus(self.weapon))
                   if self.stealth_strike_bonus(self.weapon) else None,
                   (name("angelic_armor"), SkillTree.ANGELIC_ARMOR_DAMAGE)
                   if self.angelic_armor_active else None]
        general_total = sum(v for p in general if p for _, v in [p])
        rows = [row("Normal Attack Damage", pct(general_total), general, "Every weapon.")]
        for label, (boon_id, each), extra in (
                ("Gun Damage", Boons.DAMAGE_BOONS["gun"], None),
                ("Staff Damage", Boons.DAMAGE_BOONS["staff"], None),
                ("Bow Damage", Boons.DAMAGE_BOONS["bow"],
                 ("drawstring_boon", Boons.DRAWSTRING_BOON_DAMAGE, "more when fully drawn")),
                ("Melee Damage", Boons.DAMAGE_BOONS["melee"],
                 ("cleaving_boon", Boons.CLEAVING_BOON_DAMAGE, "more with slashes"))):
            own = boons(boon_id, each)
            total = general_total + (own[1] if own else 0.0)
            melee_extra = None
            if (label == "Melee Damage" and has("melee_counter")
                    and self.buffs.get("counter_offensive", 0) > 0):
                more = SkillTree.COUNTER_OFFENSIVE_DAMAGE * SkillTree.MELEE_COUNTER_BONUS * self.counter_scale
                melee_extra = (name("melee_counter"), more)
                total += more
            note = None
            if extra and self.boons.get(extra[0], 0):
                n = self.boons[extra[0]]
                note = f"{pct(extra[1] * n)} {extra[2]} ({Boons.get(extra[0]).name} x{n})."
            way = None
            if label == "Melee Damage" and has("way_of_steel"):
                way = (name("way_of_steel"), SkillTree.WAY_OF_STEEL_DAMAGE)
            elif label != "Melee Damage" and has("way_of_aiming"):
                way = (name("way_of_aiming"), SkillTree.WAY_OF_AIMING_DAMAGE)
            if way:
                total += way[1]
            rows.append(row(label, pct(total), general + [own, melee_extra, way], note,
                            good=total > 0 or note is not None))
        magic = Boons.magic_factor(self)
        strategy = has("aura_of_strategy") and self.strategy_active
        stealth_skill = self.stealth_skill_bonus()          # Stealth Strike (Thief), while invisible
        skill_total = (magic * (1 + SkillTree.AURA_OF_STRATEGY_DAMAGE if strategy else 1)
                       * self.skill_damage_bonus_factor() * (1 + stealth_skill) - 1)
        counter_skill = (self.buffs.get("counter_offensive", 0) > 0 and has("skill_counter"))
        skill_note = []
        if has("aura_of_strategy") and not strategy:
            skill_note.append(f"{name('aura_of_strategy')} {pct(SkillTree.AURA_OF_STRATEGY_DAMAGE)} "
                              "while no enemy is in your aura")
        if has("malediction"):
            skill_note.append(f"{name('malediction')} {pct(SkillTree.MALEDICTION_DAMAGE)} "
                              "against enemies in your aura")
        rows.append(row("Skill Damage", pct(skill_total),
                        [boons("magic_boon", Boons.MAGIC_BOON_DAMAGE),
                         (name("aura_of_strategy"), SkillTree.AURA_OF_STRATEGY_DAMAGE) if strategy else None,
                         (name("skill_counter"), SkillTree.COUNTER_OFFENSIVE_DAMAGE
                          * (1 + SkillTree.SKILL_COUNTER_BONUS) * self.counter_scale)
                         if counter_skill else None,
                         (name("intense_focus"), SkillTree.INTENSE_FOCUS_DAMAGE * self.intense_scale)
                         if self.buffs.get("intense_focus", 0) > 0 else None,
                         (name("stealth_strike"), stealth_skill) if stealth_skill else None,
                         (name("angelic_armor"), SkillTree.ANGELIC_ARMOR_DAMAGE)
                         if self.angelic_armor_active else None],
                        ("Not on now: " + "; ".join(skill_note) + ".") if skill_note else
                        "Active Skills. Several bonuses multiply together."))
        # Critical hits: the rate with the weapon in hand (a bow's, undrawn to fully drawn)
        weapon = self.weapon
        if not weapon.can_crit:
            crit_value, crit_note = "0%", f"Your {weapon.name} is a beam: beams never crit."
            crit_parts = []
        else:
            crit_parts = [("Base", pct(BASE_CRIT_RATE, False)),
                          boons("crit_rate_boon", Boons.CRIT_RATE_BOON_RATE),
                          (name("critical_counter"), self.critical_counter_rate)
                          if self.critical_counter_rate else None,
                          ("Dazzled", -self.dazzled_crit) if self.dazzled_crit else None]
            if weapon.bow is not None:
                full = weapon.bow["charge_time"]
                crit_value = (f"{pct(self.crit_rate_for(weapon, 0.0), False)}-"
                              f"{pct(self.crit_rate_for(weapon, full), False)}")
                crit_parts.append((weapon.name, f"{pct(weapon.crit_mod(0.0))} to "
                                                f"{pct(weapon.crit_mod(full))} fully drawn"))
            else:
                crit_value = pct(self.crit_rate_for(weapon), False)
                if weapon.crit_mod():
                    crit_parts.append((weapon.name, weapon.crit_mod()))
            crit_note = f"With your {weapon.name}."
        # (Green only when raised past the base: a Critical Rate Boon or a weapon's plus)
        crit_up = weapon.can_crit and (self.boons.get("crit_rate_boon", 0) > 0 or self.critical_counter_on
                                       or weapon.crit_mod(weapon.bow["charge_time"] if weapon.bow else None) > 0)
        rows.append(row("Crit Rate", crit_value, crit_parts, crit_note, good=crit_up))
        rows.append(row("Crit Damage", pct(self.crit_damage),
                        [("Base", pct(BASE_CRIT_DAMAGE)),
                         boons("crit_damage_boon", Boons.CRIT_DAMAGE_BOON_DAMAGE),
                         (name("critical_counter"), self.critical_counter_damage)
                         if self.critical_counter_on else None],
                        "More damage on a critical hit.",
                        good=self.boons.get("crit_damage_boon", 0) > 0 or self.critical_counter_on))
        sheet.append(("Damage", rows))

        # --- Attacking and skills ---
        sacred = self.sacred_arms_bonus
        speed = self.attack_speed - 1
        speed_parts = [("Haste Potion", Consumables.HASTE_BONUS) if self.buffs.get("haste", 0) > 0 else None,
                       boons("fire_rate_boon", Boons.FIRE_RATE_BOON_SPEED)
                       if self.weapon.beam is None else None,
                       (name("desperate_arms"), SkillTree.DESPERATE_ARMS_SPEED) if self.desperate_arms_active else None,
                       (name("ceaseless_aggression"), SkillTree.CEASELESS_AGGRESSION_SPEED)
                       if has("ceaseless_aggression") else None,
                       (name("run_and_gun"), SkillTree.RUN_AND_GUN_SPEED) if self.run_and_gun_active else None,
                       (name("sacred_arms"), sacred) if sacred else None]
        cooldown = SkillTree.COMPRESSED_COOLDOWN if has("compressed_cooldown") else 1.0
        cool_note = (f"Judgement Bolt's is {pct(1 - SkillTree.QUICK_JUDGEMENT_COOLDOWN, False)} shorter "
                     f"still ({name('quick_judgement')}).") if has("quick_judgement") else None
        channel = SkillTree.QUICKENED_CASTING_CHANNEL if has("quickened_casting") else 1.0
        speed_note = f"With your {self.weapon.name}."
        if self.weapon.beam is not None:
            speed_note += " Fire Rate Boons don't speed up beams."
        if has("sacred_arms") and not sacred:
            when = ("a quarter of health or less" if self.vestments_path == "dark_vestments"
                    else "half health or more")
            speed_note += (f" Not on now: {name('sacred_arms')} "
                           f"{pct(SACRED_ARMS_SPEED + self.vestments_path_bonus)} at {when}.")
        sheet.append(("Attacks and Skills", [
            row("Attack Speed", pct(speed), speed_parts, speed_note,
                good=bool([p for p in speed_parts if p]) or has("sacred_arms")),
            row("Skill Cooldowns", pct(cooldown - 1),
                [(name("compressed_cooldown"), cooldown - 1) if has("compressed_cooldown") else None],
                cool_note, good=cooldown < 1 or cool_note is not None),
            *([row("Skill Recharge Speed", pct(self.odds_recharge - 1),
                   [(f"{name('no_matter_the_odds')} x{self.aura_count}", self.odds_recharge - 1)]
                   if self.odds_recharge > 1 else [],
                   "10% faster for each enemy in your aura (up to 3; a boss counts as 3).")]
              if has("no_matter_the_odds") else []),
            row("Channel Time", pct(channel - 1),
                [(name("quickened_casting"), channel - 1) if has("quickened_casting") else None]),
        ]))

        # --- Other: only what they have ---
        other = []
        if self.boons.get("reach_boon", 0):
            other.append(row("Melee Reach", pct(Boons.reach_factor(self) - 1),
                             [boons("reach_boon", Boons.REACH_BOON_RANGE)], "Slashes are wider, thrusts broader."))
        if self.boons.get("lunge_boon", 0):
            other.append(row("Lunge Distance", pct(Boons.lunge_factor(self) - 1),
                             [boons("lunge_boon", Boons.LUNGE_BOON_RANGE)]))
        if self.boons.get("team_boon", 0):
            other.append(row("Ally Damage", pct(Boons.team_bonus(self)),
                             [boons("team_boon", Boons.TEAM_BOON_DAMAGE)], "Sail, Ophelia and Therion."))
        if self.boons.get("hearty_boon", 0):
            other.append(row("Ally Max Health", f"+{Boons.hearty_health(self)}",
                             [(f"{Boons.get('hearty_boon').name} x{self.boons['hearty_boon']}",
                               f"+{Boons.hearty_health(self)}")], good=True))
            other.append(row("Ally Damage Reduction", pct(Boons.hearty_reduction(self)),
                             [boons("hearty_boon", Boons.HEARTY_BOON_REDUCTION)]))
        if self.boons.get("beam_cooling_boon", 0):
            other.append(row("Beam Overheat Time", pct(Boons.beam_heat_factor(self) - 1),
                             [boons("beam_cooling_boon", Boons.BEAM_COOLING_BOON_TIME)]))
        if has("merchants_luck"):
            other.append(row("Gold Luck", "On", [], f"{name('merchants_luck')}: low gold rolls are rolled again.",
                             good=True))
        if other:
            sheet.append(("Other", other))
        return sheet

    @property
    def counter_offensive_time(self):
        """How long Counter-Offensive lasts (longer with Enduring Counter)."""
        return (SkillTree.ENDURING_COUNTER_TIME if self.has_skill("enduring_counter")
                else SkillTree.COUNTER_OFFENSIVE_TIME)

    def weapon_way_bonus(self, weapon):
        """Way of Steel (melee weapons) or Way of Aiming (every other
        weapon: guns, bows, staves, beams): their damage bonus with `weapon`."""
        if getattr(weapon, "melee", None) is not None:
            return SkillTree.WAY_OF_STEEL_DAMAGE if self.has_skill("way_of_steel") else 0.0
        return SkillTree.WAY_OF_AIMING_DAMAGE if self.has_skill("way_of_aiming") else 0.0

    def counter_offensive_bonus(self, weapon):
        """Counter-Offensive's damage bonus with `weapon` (while it's on):
        stronger with a melee weapon with Melee Counter."""
        bonus = SkillTree.COUNTER_OFFENSIVE_DAMAGE
        if getattr(weapon, "melee", None) is not None and self.has_skill("melee_counter"):
            bonus *= 1 + SkillTree.MELEE_COUNTER_BONUS
        return bonus * self.counter_scale

    @property
    def counter_scale(self):
        """How many times stronger Counter-Offensive's bonuses are now: more
        when Predictive Counter set it off."""
        return 1 + SkillTree.PREDICTIVE_COUNTER_BOOST if self.counter_empowered else 1.0

    @property
    def intense_scale(self):
        """How many times stronger Intense Focus's bonuses are (Raging Focus)."""
        return 1 + SkillTree.RAGING_FOCUS_BOOST if self.has_skill("raging_focus") else 1.0

    def skill_damage_bonus_factor(self):
        """How many times the damage Active Skills deal from the Warrior's
        bonuses (Counter-Offensive's with Skill Counter, and Intense Focus)
        and the Priest's Angelic Armor. (Main.skill_damage_factor multiplies
        this in with the rest.)"""
        factor = 1.0
        if self.buffs.get("counter_offensive", 0) > 0 and self.has_skill("skill_counter"):
            factor *= 1 + (SkillTree.COUNTER_OFFENSIVE_DAMAGE * (1 + SkillTree.SKILL_COUNTER_BONUS)
                           * self.counter_scale)
        if self.buffs.get("intense_focus", 0) > 0:
            factor *= 1 + SkillTree.INTENSE_FOCUS_DAMAGE * self.intense_scale
        if self.angelic_armor_active:
            factor *= 1 + SkillTree.ANGELIC_ARMOR_DAMAGE   # Angelic Armor (Priest)
        return factor

    @property
    def challenge_bonus(self):
        """Aura of Challenge: AURA_OF_CHALLENGE_DAMAGE normal attack damage
        for each enemy in the aura, up to AURA_OF_CHALLENGE_ENEMIES."""
        if not self.has_skill("aura_of_challenge"):
            return 0.0
        return SkillTree.AURA_OF_CHALLENGE_DAMAGE * self.aura_count

    @property
    def aura_count(self):
        """How many enemies count as inside the aura, for Aura of Challenge
        and No Matter the Odds (up to AURA_OF_CHALLENGE_ENEMIES): with No
        Matter the Odds, a boss counts as ODDS_BOSS_WEIGHT."""
        count = self.aura_weight if self.has_skill("no_matter_the_odds") else self.enemies_in_aura
        return min(count, SkillTree.AURA_OF_CHALLENGE_ENEMIES)

    @property
    def odds_recharge(self):
        """No Matter the Odds: how many times as fast Active Skills recharge now."""
        if not self.has_skill("no_matter_the_odds"):
            return 1.0
        return 1 + SkillTree.ODDS_RECHARGE * self.aura_count

    def advance_recharge(self, skill_id, seconds):
        """Bring an Active Skill's recharge `seconds` closer (Kill Streak):
        a charge that comes back from it does, and what's left over goes on
        the next charge recharging, if there is one."""
        left = self.cooldowns.get(skill_id, 0.0)
        while seconds > 0 and left > 0:
            if seconds < left:
                left -= seconds
                break
            seconds -= left
            spent = self.spent_charges.get(skill_id, 0) - 1     # A charge is back
            if spent > 0:
                left = self.cooldown_for(skill_id)
            else:
                spent, left = 0, 0.0
            self.spent_charges[skill_id] = spent
        self.cooldowns[skill_id] = max(0.0, left)

    @property
    def golden_shield_stacks(self):
        """Golden Shield (Merchant): a stack for every GOLDEN_SHIELD_GOLD gold held."""
        if not self.has_skill("golden_shield"):
            return 0
        return self.gold // SkillTree.GOLDEN_SHIELD_GOLD

    @property
    def golden_shield_reduction(self):
        """The share less damage Golden Shield's stacks add up to (the total
        of every reduction is still capped at MAX_DAMAGE_REDUCTION)."""
        return SkillTree.GOLDEN_SHIELD_REDUCTION * self.golden_shield_stacks

    def roll_gold(self, low, high, rng=random):
        """An amount of gold, `low` to `high`: with Merchant's Luck, an
        amount half of `high` or less is rolled again (once)."""
        amount = rng.randint(low, high)
        if self.has_skill("merchants_luck") and amount <= high / 2:
            amount = rng.randint(low, high)
        return amount

    @property
    def aged_wisdom_bonus(self):
        """Aged Wisdom (Scholar): AGED_WISDOM_BONUS for each floor cleared
        since it was unlocked (movement speed and normal attack damage)."""
        if not self.has_skill("aged_wisdom"):
            return 0.0
        return self.aged_wisdom_rate * self.aged_wisdom_floors

    @property
    def aged_wisdom_rate(self):
        """Aged Wisdom's bonus per stack (more with Improved Wisdom)."""
        return (SkillTree.IMPROVED_WISDOM_BONUS if self.has_skill("improved_wisdom")
                else SkillTree.AGED_WISDOM_BONUS)

    def beam_heat_time(self, beam):
        """Seconds of firing a beam weapon (its `beam` spec) takes to
        overheat, with Beam Cooling Boons."""
        return beam["heat_time"] * Boons.beam_heat_factor(self)

    @property
    def cant_catch_me_active(self):
        """Can't Catch Me (Thief): CANT_CATCH_ME_TIME seconds in combat without
        taking any damage, so its movement speed bonus is on (until the next
        damage, or the fight's over)."""
        return (self.has_skill("cant_catch_me") and self.in_combat
                and self.untouched_time >= SkillTree.CANT_CATCH_ME_TIME)

    def stealth_strike_bonus(self, weapon):
        """Stealth Strike (Thief): a normal attack made while invisible deals
        more (more still with a melee weapon). Attacking ends Vanish only
        once the attack's damage is set (fire_shots, release_bow,
        Main.try_slash, Main.update_beam), so the attack that breaks it
        gets this."""
        if not (self.invisible and self.has_skill("stealth_strike")):
            return 0.0
        return (SkillTree.STEALTH_STRIKE_MELEE if weapon is not None and weapon.melee is not None
                else SkillTree.STEALTH_STRIKE_DAMAGE)

    def mark_stealth_cast(self, skill_id):
        """Stealth Strike (Thief): `skill_id` is being used, which ends Vanish
        (use_active_skill): remember whether this use came out of it, so the
        damage it deals later (a bomb landing, Dark Night's click) still
        counts as dealt while invisible (stealth_skill_bonus)."""
        if self.invisible and self.has_skill("stealth_strike"):
            self.stealth_casts.add(skill_id)
        else:
            self.stealth_casts.discard(skill_id)

    def stealth_skill_bonus(self, from_stealth=False):
        """Stealth Strike (Thief) on Active Skill damage: STEALTH_STRIKE_DAMAGE
        more if it's dealt while invisible (Assassinate keeps Vanish up
        until it's done), or `from_stealth`: the use of the skill dealing it
        ended Vanish (mark_stealth_cast). Main.skill_damage_factor adds it."""
        if not self.has_skill("stealth_strike"):
            return 0.0
        return SkillTree.STEALTH_STRIKE_DAMAGE if self.invisible or from_stealth else 0.0

    def source_enemy(self):
        """The enemy the hit now coming is from: its blow, or a shot it
        fired (Main sets damage_source); None for a trap's or a hazard's."""
        source = self.damage_source
        enemy = source if isinstance(source, Enemy.Enemy) else getattr(source, "owner", None)
        return enemy if isinstance(enemy, Enemy.Enemy) else None

    def trap_hit(self):
        """The hit now coming is from a trap room's trap (Traps.py), or a
        shot one fired: both carry is_trap (the traps' own class attribute;
        Main marks the shots) (Trap Disarm)."""
        return getattr(self.damage_source, "is_trap", False)

    # --- Vanish (Thief) ------------------------------------------------------ #
    @property
    def invisible(self):
        """Vanish is on: regular enemies can't detect the player (Enemy.update)."""
        return self.buffs.get("vanish", 0) > 0

    def update_shadow_shield(self, dt):
        """Shielded Shadows (Thief): while invisible, a shield of
        SHIELDED_SHADOWS_SHIELD of max health every SHIELDED_SHADOWS_INTERVAL
        seconds, stacking on what's left of its last (gain_shield)."""
        if not (self.invisible and self.is_alive and self.has_skill("shielded_shadows")):
            self.shadow_shield_time = 0.0
            return
        self.shadow_shield_time += dt
        while self.shadow_shield_time >= SkillTree.SHIELDED_SHADOWS_INTERVAL:
            self.shadow_shield_time -= SkillTree.SHIELDED_SHADOWS_INTERVAL
            self.gain_shield(max(1, round(self.max_health * SkillTree.SHIELDED_SHADOWS_SHIELD)),
                             "shielded_shadows")

    def sense_dodge(self):
        """Sixth Sense (Thief): a dash (or Flash Step's dash) just went
        through something that would have hurt: one stack, once per dash,
        in a fight."""
        if not (self.has_skill("sixth_sense") and self.in_combat):
            return
        if self.dashing and not self.dash_sensed:
            self.dash_sensed = True
        elif (self.flash is not None and self.flash["phase"] == "dash"
                and not self.flash.get("sensed")):
            self.flash["sensed"] = True
        else:
            return
        self.sixth_sense += (SkillTree.IMPROVED_SENSE_DODGE if self.has_skill("improved_sense")
                             else SkillTree.SIXTH_SENSE_DODGE)      # (Improved Sense: more)

    def update_sixth_sense(self):
        """Sixth Sense (Thief): SIXTH_SENSE_START stacks as a fight starts,
        none once it's over (call before was_in_combat is updated)."""
        if not self.has_skill("sixth_sense") or not self.in_combat:
            self.sixth_sense = 0
        elif not self.was_in_combat:
            self.sixth_sense += SkillTree.SIXTH_SENSE_START

    def prey_factor(self, enemy):
        """Prey on the Weak (Thief): what a normal attack's damage is
        multiplied by against `enemy`: PREY_ON_THE_WEAK_DAMAGE more, added to
        the held weapon's other damage bonuses, if it has any ailment."""
        if not (self.has_skill("prey_on_the_weak") and enemy.has_ailment):
            return 1.0
        pool = self.damage_multiplier / self.enfeebled_factor      # (1 + its other bonuses)
        return (pool + SkillTree.PREY_ON_THE_WEAK_DAMAGE) / pool

    @property
    def death_shadow_attack(self):
        """Death Shadow (Thief): an attack made now would end the player's
        invisibility, so it can deal triple damage (Main.attack_damage)."""
        return self.invisible and self.has_skill("death_shadow")

    # --- Assassinate (Thief) --------------------------------------------------- #
    def teleport(self, point):
        """Straight to `point` (pixels), leaving an afterimage where they were."""
        self.spawn_afterimage()
        self.pos.update(point)
        self.hitbox.center = (round(point[0]), round(point[1]))
        self.apply_position()

    def start_assassinate(self, target, spot):
        """Assassinate's strike: from where they stand (they come back here
        after) to `spot`, beside `target`, facing it, for ASSASSINATE_HITS
        slashes (Main.update_assassinate lands them)."""
        to_target = pygame.math.Vector2(target.hitbox.center) - pygame.math.Vector2(spot)
        self.assassin = {"target": target, "home": pygame.math.Vector2(self.pos), "time": 0.0,
                         "hits": 0, "dir": to_target if to_target.length_squared() else pygame.math.Vector2(1, 0)}
        self.teleport(spot)
        self.facing = "right" if self.assassin["dir"].x > 0 else "left"
        self.moving = False

    def end_assassinate(self):
        """Assassinate's done: back where they started, and only now does
        their invisibility end."""
        home = self.assassin["home"]
        self.assassin = None
        self.teleport(home)
        self.break_vanish()

    def break_vanish(self):
        """Using an Active Skill or attacking ends Vanish's invisibility."""
        self.buffs.pop("vanish", None)

    @property
    def stunning_attack(self):
        """Stunning Shadows (Thief): an attack made now would end the
        player's invisibility, so it Stuns what it hits (STUNNING_SHADOWS_TIME;
        Main applies it on the hit: the shot's, slash's or beam's)."""
        return self.invisible and self.has_skill("stunning_shadows")

    def hallowed_hit(self):
        """Hallowed Ground: the hit now coming is from an enemy inside the
        aura, or a shot one fired from inside it."""
        source = self.damage_source
        if source is None or not self.has_skill("hallowed_ground"):
            return False
        if getattr(source, "hallowed", False):
            return True
        return isinstance(source, Enemy.Enemy) and self.in_aura(source.hitbox.center)

    def face_toward(self, direction, hold=0.0):
        """Turn to face `direction` (a vector): left or right if it's more
        sideways than up or down, else up or down; and keep facing that way
        for `hold` seconds, even while walking another way (a lunge)."""
        direction = pygame.math.Vector2(direction)
        if direction.length_squared() == 0:
            return
        if abs(direction.x) >= abs(direction.y):
            facing = "right" if direction.x > 0 else "left"
            self.last_sideways = facing
        else:
            facing = "down" if direction.y > 0 else "up"
        if facing != self.facing:
            self.facing = facing
            self.frame_index = 0.0
        self.facing_hold = max(self.facing_hold, hold)

    def begin_cast(self):
        """Start the casting pose. Facing left or right stays as it is;
        facing up or down turns to the most recent left/right input."""
        self.cast_time = 0.0
        self.dashing = False
        if self.facing in ("up", "down"):
            self.facing = self.last_sideways

    def try_dash(self):
        """Start a dash the way the player is walking (or, standing still,
        the way they face), with its cooldown set (longer while frozen,
        shorter with Blessed Dash or Getaway). Returns True if it started."""
        if not self.dash_ready:
            return False

        self.dashing = True
        self.dash_sensed = False            # (Sixth Sense: this dash can earn a stack)
        self.dash_time_left = DASH_DURATION
        self.dash_elapsed = 0.0
        self.dash_cooldown_left = DASH_COOLDOWN * (FROZEN_DASH_COOLDOWN_FACTOR
                                                   if self.frozen else 1.0)
        cut = 0.0
        if self.has_skill("blessed_dash") and self.health_condition_met:
            cut += (1 - BLESSED_DASH_COOLDOWN) + self.vestments_path_bonus
        if self.has_skill("getaway"):
            cut += SkillTree.GETAWAY_DASH_REDUCTION     # Getaway (Thief)
        self.dash_cooldown_left *= 1 - cut
        self.dash_cooldown_total = self.dash_cooldown_left
        self.dash_direction = self.get_velocity() or self.DIRECTIONS[self.facing].copy()
        self.afterimage_timer = 0.0
        self.spawn_afterimage()
        Sound.play("dash")
        return True

    def spawn_afterimage(self):
        """Leave a fading afterimage of the current frame where the player is."""
        # frame_image, not image, so a hurt flicker frame never gets copied.
        self.effects_group.add(Afterimage(self.frame_image, self.rect.center))

    # --- Flash Step (Warrior) ------------------------------------------------ #
    def start_flash(self, direction, distance, enemies):
        """Dash along `direction` (a unit vector) for up to `distance`
        pixels, dodging hits like a dash. `enemies`: the room's, which the
        dash ends at in a slash (see update_flash; Main.flash_step_slash)."""
        self.flash = {"phase": "dash", "dir": pygame.math.Vector2(direction), "left": distance,
                      "time": 0.0, "enemies": enemies}
        self.flash_slash_pending = False
        self.knockback.update(0, 0)
        self.afterimage_timer = 0.0
        self.moving = False
        # Afterwards they face the way they went: left or right, or up or down
        # if it was more up or down than sideways (as a lunge turns them)
        self.face_toward(direction)

    def update_flash(self, dt):
        """The dash: on along its line, leaving afterimages, until its range
        runs out or a wall stops it; about to run into an enemy, it stops
        there and the slash plays (frames 3-8 of row 5)."""
        flash = self.flash
        flash["time"] += dt
        self.moving = False
        if flash["phase"] == "slash":
            frames = len(self.flash_frames["left"]) - 2 if self.flash_frames else 6
            if flash["time"] >= frames / SkillTree.FLASH_STEP_SLASH_FPS:
                self.flash = None
            return
        self.afterimage_timer -= dt
        while self.afterimage_timer <= 0:
            self.spawn_afterimage()
            self.afterimage_timer += AFTERIMAGE_INTERVAL
        step = min(flash["left"], SkillTree.FLASH_STEP_SPEED * dt)
        move = flash["dir"] * step
        ahead = self.hitbox.move(round(move.x), round(move.y)).inflate(6, 6)
        if any(e.targetable and ahead.colliderect(e.hitbox) for e in flash["enemies"]):
            flash["phase"], flash["time"] = "slash", 0.0      # Into an enemy: the slash
            self.flash_slash_pending = True
            return
        before = pygame.math.Vector2(self.hitbox.center)
        self.pos += move
        self.apply_position()
        moved = before.distance_to(self.hitbox.center)
        flash["left"] -= step
        if flash["left"] <= 0 or moved < step * 0.5:           # Range spent, or a wall
            self.flash = None

    def flash_image(self):
        """The row 5 frame to show now, or None: Ultimate Parry's guard
        (frame 1) and riposte (2 on); Assassinate's slash, looping; Flash
        Step's frame 1 while it's ready, 2 while dashing, 3-8 through the
        slash."""
        frames = self.flash_frames
        if not frames:
            return None
        parry = self.parry
        if parry is not None:                       # Ultimate Parry: the guard, then the riposte
            side = frames["right" if parry["dir"].x > 0 else "left"]
            if parry["phase"] == "guard":
                return side[0]
            return side[min(len(side) - 1, 1 + int(parry["time"] * SkillTree.PARRY_RIPOSTE_FPS))]
        if self.assassin is not None:               # Assassinate: the slash, over and over
            side = frames["right" if self.assassin["dir"].x > 0 else "left"]
            return side[int(self.assassin["time"] * SkillTree.ASSASSINATE_FPS) % len(side)]
        flash = self.flash
        if flash is not None:
            side = frames["right" if flash["dir"].x > 0 else "left"]
            if flash["phase"] == "dash":
                return side[min(1, len(side) - 1)]
            index = 2 + int(flash["time"] * SkillTree.FLASH_STEP_SLASH_FPS)
            return side[min(len(side) - 1, index)]
        if self.armed_skill == "flash_step":
            return frames["right" if self.aim.x > 0 else "left"][0]
        return None

    # --- Ultimate Parry (Warrior) ------------------------------------------- #
    def start_parry(self):
        """Raise the guard (row 5, frame 1) for PARRY_GUARD_TIME."""
        self.parry = {"phase": "guard", "time": 0.0, "dir": pygame.math.Vector2(self.aim)}
        self.moving = False

    def try_parry(self, amount):
        """A hit of `amount` (as it would land) while the guard's up: if it's
        an enemy's (its blow, or a shot it fired: not a trap's or a hazard's),
        it's parried: no damage, and the riposte strikes the enemy back for
        PARRY_DAMAGE times it (Main.update_parry_and_focus). True if parried."""
        source = self.damage_source
        enemy = source if isinstance(source, Enemy.Enemy) else getattr(source, "owner", None)
        if not isinstance(enemy, Enemy.Enemy) or amount <= 0:
            return False
        if source is not enemy and hasattr(source, "kill"):
            source.kill()                           # (The shot's turned aside)
        toward = pygame.math.Vector2(enemy.hitbox.center) - pygame.math.Vector2(self.hitbox.center)
        self.parry = {"phase": "riposte", "time": 0.0, "dir": toward if toward.length_squared() else self.aim}
        self.parry_reflect = (enemy, round(amount * SkillTree.PARRY_DAMAGE))
        self.face_toward(self.parry["dir"])
        return True

    def update_parry(self, dt):
        """The guard waits PARRY_GUARD_TIME for a hit (none: it drops, the
        skill spent); the riposte plays row 5's frames 2-8, then it's over."""
        parry = self.parry
        parry["time"] += dt
        self.moving = False
        if parry["phase"] == "guard":
            if parry["time"] >= SkillTree.PARRY_GUARD_TIME:
                self.parry = None
        elif parry["time"] >= 7 / SkillTree.PARRY_RIPOSTE_FPS:
            self.parry = None

    # --- Final Focus (Warrior) ---------------------------------------------- #
    def try_final_focus(self):
        """Brought to 0 health: with Final Focus and Intense Focus ready, it
        goes off at once (no channel), on 1 health (Restorative Focus then
        heals from there), with FINAL_FOCUS_TIME of damage immunity. True
        if it saved them."""
        if (self.health > 0 or not self.has_skill("final_focus")
                or "intense_focus" not in self.unlocked_skills or not self.skill_ready("intense_focus")):
            return False
        self.health = 1
        if self.channel is not None and self.channel["id"] == "intense_focus":
            self.channel = None
        SkillTree.intense_focus(self)
        self.spend_charge("intense_focus")
        self.buffs["final_focus"] = SkillTree.FINAL_FOCUS_TIME
        self.focus_text = "Final Focus!"
        return True

    def update_dash(self, dt):
        """One frame of a dash: along its direction at DASH_SPEED, until it
        runs its full length or (after DASH_MIN_DURATION) the key is let go."""
        # Leave afterimages at regular intervals along the dash path.
        self.afterimage_timer -= dt
        while self.afterimage_timer <= 0:
            self.spawn_afterimage()
            self.afterimage_timer += AFTERIMAGE_INTERVAL

        # (Long Dash Boons: faster, so further in the same time - the same
        # moment of dashing, just more ground covered)
        # (Sakuya's slow zones: slower, so less far)
        self.pos += self.dash_direction * DASH_SPEED * Boons.dash_range_factor(self) * self.slow_factor * dt

        self.dash_time_left -= dt
        self.dash_elapsed += dt
        released = (self.dash_elapsed >= DASH_MIN_DURATION
                    and not pygame.key.get_pressed()[DASH_KEY])
        if self.dash_time_left <= 0 or released:
            self.dashing = False                # Ran its full length, or the dash key was let go

    # --- Update steps ------------------------------------------------------ #
    def move(self, dt):
        """Walk with the held keys at walk_speed (slower in water, while
        frozen, or in Sakuya's slow zones), turning to face the way walked."""
        velocity = self.get_velocity()
        if self.stalled:
            velocity = pygame.math.Vector2()    # Seized up (electrified)
        direction = self.get_facing()

        was_moving = self.moving
        self.moving = velocity.length_squared() > 0

        self.facing_hold = max(0.0, self.facing_hold - dt)
        if self.moving:
            # Restart the walk cycle when the shown direction changes or the
            # player starts walking, so it doesn't begin mid-step. (Not while
            # the facing's held: a lunge faces its own way.)
            if self.facing_hold <= 0 and (direction != self.facing or not was_moving):
                self.facing = direction
                self.frame_index = 0.0
            # Water slows walking (dashing and knockback aren't affected).
            terrain = self.room.speed_factor_at(self.hitbox.center) if self.room else 1.0
            chill = FROZEN_SPEED_FACTOR if self.frozen else 1.0
            self.pos += velocity * self.walk_speed * terrain * chill * self.slow_factor * dt

    def throw(self, direction, distance):
        """Fling the player `distance` pixels toward `direction` at a steady
        THROW_SPEED (see update_throw), dropping any other push or dash."""
        direction = pygame.math.Vector2(direction)
        if direction.length_squared() == 0:
            return
        self.throw_dir = direction.normalize()
        self.throw_left = float(distance)
        self.knockback.update(0, 0)
        self.dashing = False

    def update_throw(self, dt):
        """One frame of a throw: along at THROW_SPEED, easing off near the
        end, in small steps that stop at walls (and the void); it ends early
        once something stops them."""
        share = max(THROW_MIN_SHARE, min(1.0, self.throw_left / THROW_EASE))
        travel = min(self.throw_left, THROW_SPEED * share * dt)
        steps = max(1, math.ceil(travel / KNOCKBACK_STEP))
        start = pygame.math.Vector2(self.hitbox.center)
        for _ in range(steps):
            self.pos += self.throw_dir * (travel / steps)
            self.apply_position()
        moved = start.distance_to(self.hitbox.center)
        self.throw_left -= travel
        if moved < travel * 0.5:
            self.throw_left = 0.0       # Something's in the way: it ends here

    def apply_position(self):
        """Move the hitbox to the float position, stop it at walls, keep it in
        bounds, then place the sprite around it."""
        # Move one axis at a time so the player slides along walls instead of
        # sticking to them when moving diagonally.
        dx = round(self.pos.x) - self.hitbox.centerx
        self.hitbox.centerx += dx
        self.collide_with_walls(dx, 0)

        dy = round(self.pos.y) - self.hitbox.centery
        self.hitbox.centery += dy
        self.collide_with_walls(0, dy)

        self.hitbox.clamp_ip(self.bounds)
        # Only snap pos back on an axis that was blocked, so sub-pixel
        # movement still accumulates on the other axis.
        if self.hitbox.centerx != round(self.pos.x):
            self.pos.x = self.hitbox.centerx
        if self.hitbox.centery != round(self.pos.y):
            self.pos.y = self.hitbox.centery
        self.sync_sprite_to_hitbox()

    def enter_room(self, walls, pos, room=None):
        """Switch to a new room's walls and jump to `pos` (the hitbox center).
        `room` (optional) is used for terrain like water and for the area the
        player has to stay inside. Facing, held keys, dash and cooldown all
        carry over unchanged."""
        self.walls = walls
        self.room = room
        if room is not None:
            self.bounds = room.rect     # Long rooms are bigger than the screen
        self.knockback.update(0, 0)     # Don't carry a push into the new room
        self.throw_left = 0.0           # ...or a throw
        self.grappled_by = None         # ...or a grapple (its zombie stays behind)
        self.hitbox.center = pos
        self.pos.update(self.hitbox.center)
        self.sync_sprite_to_hitbox()

    def collide_with_walls(self, dx, dy):
        """Push the hitbox out of any wall it overlaps, back the way it came."""
        for index in self.hitbox.collidelistall(self.walls):
            wall = self.walls[index]
            if dx > 0:
                self.hitbox.right = wall.left
            elif dx < 0:
                self.hitbox.left = wall.right
            if dy > 0:
                self.hitbox.bottom = wall.top
            elif dy < 0:
                self.hitbox.top = wall.bottom

    def sync_sprite_to_hitbox(self):
        """Center the drawn sprite relative to the hitbox using the offset."""
        self.rect = self.image.get_rect(
            center=self.hitbox.center - self.hitbox_offset)
        self.rect.y -= round(self.lift)

    def animate(self, dt):
        """Pick this frame's image (row 5's, casting, walking or idle),
        tinted for any status, blinking while hurt-invulnerable and faded
        while invisible."""
        animation = self.animations[self.facing]

        flash = self.flash_image()
        if flash is not None:
            new_image = flash           # Flash Step: ready, dashing or slashing (row 5)
        elif self.casting and animation.get("cast"):
            # Casting frames 1-2 once, then hold on 3
            self.cast_time += dt
            cast = animation["cast"]
            new_image = cast[min(len(cast) - 1, int(self.cast_time * CAST_FPS))]
        elif self.dashing:
            # Hold the current stride pose for the length of the dash.
            new_image = animation["walk"][int(self.frame_index)]
        elif self.moving:
            walk = animation["walk"]
            self.frame_index = (self.frame_index + ANIMATION_FPS * dt) % len(walk)
            new_image = walk[int(self.frame_index)]
        else:
            new_image = animation["idle"]

        self.frame_image = new_image
        if self.burning:
            new_image = self.tinted(new_image, BURN_TINT, (60, 20, 0))
        elif self.poisoned:
            new_image = self.tinted(new_image, POISON_TINT, (10, 50, 10))
        elif self.electrified:
            # Brighter during a jolt
            glow = (110, 100, 30) if self.stalled else (50, 45, 0)
            new_image = self.tinted(new_image, ELECTRIC_TINT, glow)
        elif self.frozen:
            new_image = self.tinted(new_image, FROZEN_TINT, (30, 50, 80))
        elif self.wreathed:
            new_image = self.tinted(new_image, WREATHED_TINT, WREATHED_GLOW)
        # Blink while hurt-invulnerable so it's clear hits won't land.
        blink_off = (self.hurt_timer > 0
                     and int(self.hurt_timer * HURT_FLICKER_RATE) % 2 == 1)
        if self.invisible and not blink_off:
            new_image = self.faded(new_image)       # Vanish: see-through
        self.image = self.blank_image if blink_off else new_image
        self.sync_sprite_to_hitbox()

    def faded(self, image):
        """`image` see-through (VANISH_ALPHA), made once per frame of animation."""
        cache = self.__dict__.setdefault("_faded_cache", {})
        if image not in cache:
            copy = image.copy()
            copy.set_alpha(VANISH_ALPHA)
            cache[image] = copy
        return cache[image]

    def tinted(self, image, tint, glow):
        """`image` tinted (multiplied by `tint`, brightened by `glow`), made
        once per frame of animation."""
        key = (image, tint)
        copy = self._tinted.get(key)
        if copy is None:
            copy = image.copy()
            copy.fill((*tint, 255), special_flags=pygame.BLEND_RGBA_MULT)
            copy.fill((*glow, 0), special_flags=pygame.BLEND_RGBA_ADD)
            self._tinted[key] = copy
        return copy

    def update(self, dt):
        """One frame: statuses, skill timers and buffs, cooldowns, then the
        movement for whatever the player is doing (held, thrown, parrying,
        Flash Step, Assassinate, dashing, channeling or walking), knockback
        and the animation."""
        # Track held keys even while dashing, so the press order stays
        # correct when the dash ends.
        self.update_held(pygame.key.get_pressed())
        self.update_statuses(dt)
        if (self.was_in_combat and not self.in_combat and self.has_skill("endless_focus")
                and self.buffs.get("intense_focus", 0) > 0 and self.cooldowns.get("intense_focus", 0) > 0):
            self.cooldowns["intense_focus"], self.spent_charges["intense_focus"] = 0.0, 0   # Endless Focus
            self.focus_text = "Endless Focus!"
        self.update_sixth_sense()
        self.was_in_combat = self.in_combat
        self.update_shadow_shield(dt)
        if self.in_combat:
            self.untouched_time += dt               # Can't Catch Me (Thief): counts in combat only...
        else:
            self.untouched_time = 0.0               # ...and the fight's end clears it
        if not self.in_combat:
            self.calm_time, self.predictive_ready = 0.0, False      # Predictive Counter: the fight's over
        elif self.has_skill("predictive_counter") and not self.predictive_ready:
            self.calm_time += dt                    # Predictive Counter: untouched, in combat
            if self.calm_time >= SkillTree.PREDICTIVE_COUNTER_TIME:
                self.predictive_ready = True

        if self.hurt_timer > 0:
            self.hurt_timer = max(0.0, self.hurt_timer - dt)
        if self.shot_cooldown_left > 0:
            self.shot_cooldown_left = max(0.0, self.shot_cooldown_left - dt)
        for item_id in list(self.consumable_cooldowns):
            self.consumable_cooldowns[item_id] -= dt
            if self.consumable_cooldowns[item_id] <= 0:
                del self.consumable_cooldowns[item_id]

        if self.dash_cooldown_left > 0:
            self.dash_cooldown_left = max(0.0, self.dash_cooldown_left - dt)
        if self.grappled and not getattr(self.grappled_by, "alive", lambda: True)():
            self.release()                  # Its zombie is gone: free (and immune a while)
        if self.grapple_immune > 0 and not self.grappled:
            self.grapple_immune = max(0.0, self.grapple_immune - dt)

        if self.grappled:
            self.moving = False             # Held fast: no walking...
            self.knockback.update(0, 0)     # ...and no being pushed out of its grip
        elif self.throw_left > 0:
            self.update_throw(dt)
            self.moving = False         # (No walking while thrown)
        elif self.parry is not None:
            self.update_parry(dt)
        elif self.flash is not None:
            self.update_flash(dt)
        elif self.assassin is not None:
            self.assassin["time"] += dt         # Assassinate: struck, by the game (Main.update_assassinate)
            self.moving = False
            self.knockback.update(0, 0)
        elif self.dashing:
            self.update_dash(dt)
        elif self.casting:
            self.moving = False     # Rooted while channeling or aiming (knockback still applies)
        else:
            self.move(dt)

        # Knockback adds to normal movement; walls still stop it. A big push
        # (e.g. Sail's cone slash) moves in steps of at most KNOCKBACK_STEP
        # pixels, stopping at walls after each, so it can't carry the
        # player through one in a single frame.
        push = self.knockback * dt
        steps = max(1, math.ceil(push.length() / KNOCKBACK_STEP))
        for _ in range(steps - 1):
            self.pos += push / steps
            self.apply_position()
        self.pos += push / steps
        Enemy.decay_knockback(self.knockback, dt)

        self.apply_position()
        self.animate(dt)

    # --- UI ---------------------------------------------------------------- #
    def draw_cooldown_bar(self, surface):
        """Draw the dash cooldown bar above the player's head while recharging."""
        if self.dash_cooldown_left <= 0:
            return

        progress = 1 - self.dash_cooldown_left / self.dash_cooldown_total

        bar = pygame.Rect((0, 0), COOLDOWN_BAR_SIZE)
        bar.midbottom = (self.rect.centerx, self.rect.top - COOLDOWN_BAR_GAP)
        bar.top = max(bar.top, 0)   # Don't let it go off the top of the screen

        pygame.draw.rect(surface, COOLDOWN_BAR_BG, bar)
        fill = bar.inflate(-2, -2)
        fill.width = int(fill.width * progress)
        if fill.width > 0:
            pygame.draw.rect(surface, COOLDOWN_BAR_FILL, fill)
        pygame.draw.rect(surface, COOLDOWN_BAR_BORDER, bar, width=1)

    def draw_aim_arrow(self, surface):
        """Draw the arrow orbiting the player, pointing toward the mouse."""
        center = self.sprite_center
        side = pygame.math.Vector2(-self.aim.y, self.aim.x)    # Perpendicular
        base = center + self.aim * AIM_ORBIT_RADIUS
        tip = base + self.aim * AIM_ARROW_LENGTH
        half = side * (AIM_ARROW_WIDTH / 2)
        points = [tip, base + half, base + self.aim * 4, base - half]

        color = AIM_READY_COLOR if self.shot_ready else AIM_COOLDOWN_COLOR
        pygame.draw.polygon(surface, color, points)
        pygame.draw.polygon(surface, AIM_OUTLINE_COLOR, points, width=2)

    def draw_hitbox(self, surface):
        """Debug view: outline the hitbox (red) and the sprite frame (grey)."""
        pygame.draw.rect(surface, (90, 90, 100), self.rect, width=1)
        pygame.draw.rect(surface, HITBOX_DEBUG_COLOR, self.hitbox, width=1)