"""
Allies.py - Characters who fight on the player's side.

Every ally (Ally) follows the player close behind while the room's quiet,
sidesteps bullets coming at them, keeps out of the warnings of attacks about
to land and clear of enemies that hurt to touch, takes ailments and zombies' grapples as the player does, stands in
for the player when an enemy's much nearer them (Main.choose_enemy_target),
and leaves when beaten (their health gone: they flee out of the room), or,
for one who doesn't stay on (PERSISTS), at the end of the floor (near its
portal: farewell_dialogue). Their damage is their own: it isn't raised in
deeper dungeons as enemies' health is. What they do in
a fight, how they look and what they say is each one's own:

    SailAlly -- Sail, before his curse took him (Hell; see
                SpecialRooms.CollapsedTraveler). Given a Healing Potion and
                accepted as a companion, he follows the player through the
                rest of the floor (Main.ally): close behind them while the
                room's quiet; in a fight he goes his own way, closing in on
                the nearest enemy and cutting at it with his sword (row 5,
                frames 3-8 of player_cursed_sheet.png), which hits hard
                (SLASH_DAMAGE) and cuts destroyable bullets out of the air, as the
                player's blades do; and he sidesteps bullets coming at him
                where he can, and steps out of (or around) the warnings of
                attacks about to land (hazard zones: enemies' and traps'
                hazard_zones; see in_zone). Enemy shots and touches hurt him
                (he has his own health, and a moment's safety after each
                hit), and their ailments take hold on him as on the player
                (Burning, Poisoned, Frozen, Electrified, Wreathed,
                Enfeebled, Dazzled: apply_status); traps don't; he can't dash.
                Enemies much nearer him than the player fight him instead
                (Main.choose_enemy_target): so he stands in for the player
                there (pos, hitbox, take_damage, apply_status...).

                Beaten (his health gone), the curse stirs: he clutches his
                head, shaking (row 4, frame 5), says so, and flees: along a
                path round the walls to the doorway he can reach soonest,
                then out through it (locked or not), gone. Brought within
                FAREWELL_TILES of the floor's portal, he thanks the player and
                pays them (FAREWELL_GOLD), then the curse takes hold anyway:
                he clutches his head, and runs out of the room, gone.
                While he's along, Devil Trigger plays (THEME).

    OpheliaAlly -- Ophelia, the Cleric (Heaven; see SpecialRooms.Cleric).
                In a fight she keeps close to the player, and every
                HEAL_COOLDOWN, if they're at HEAL_BELOW of their health or
                less, she channels a healing pulse for HEAL_CHANNEL (row 4,
                frames 1-3 of player_cleric_sheet.png; not knocked back
                meanwhile), a circle on the floor round her showing where it
                will reach (HEAL_RADIUS): if they're inside it when it goes
                off, they're healed HEAL_SHARE of their max health.
                Otherwise she hunts down enemies near the player (HUNT_TILES)
                and, once one's in range and in sight (SHOT_RANGE), swings
                her staff (row 5), sending off an orb of light (SeekingOrb)
                that seeks out the nearest enemy, hurting it a little and
                Wreathing it (it takes more damage a while). Slow.
                She stays with the player from floor to floor (PERSISTS:
                kept in a saved run too) until she's beaten: then she
                clutches herself (row 4, frame 5) and runs away, apologizing.

    TherionAlly -- Therion, the Rogue (any biome; see SpecialRooms.Rogue).
                In a fight he leaves the player's side to stalk the nearest
                enemy: circling it at a distance (STALK_DISTANCE), switching
                which way he strafes now and then, and throwing a knife at
                it (row 5 of player_rogue_sheet.png; ThrownKnife) whenever
                it's in sight and in reach. Every STEAL_COOLDOWN in a fight
                he channels a Steal (row 4, frames 1-3), then dashes up
                beside an enemy within STEAL_RANGE_TILES and tries to rob it
                (STEAL_ODDS: nothing, gold, or a potion, popping out of it
                for the player to pick up). He stays with the player from
                floor to floor (PERSISTS) until he's beaten: then he stumbles
                (row 4, frame 5), says it's stopped being profitable, and
                retreats.

Only one ally travels with the player at a time: recruiting another while
one's along, the player picks who leaves (Main.add_ally,
Main.ally_choice_dialogue); that one says a
word (DISMISS_LINES: dismiss) and walks out of the room.

Main.py calls update(dt) each frame the game runs, take_damage() when an
enemy's shot or touch reaches him, enter_room() when the player changes
rooms, and draws him with the other characters (image, rect, hitbox) and
draw_overhead() / draw_shadow().
"""

import math
import random

import pygame

import Assets
import Boons
import Enemy
import Player
import Room
import Sound
import Weapons

CELL = 40                       # One cell of the sheet (pixels)
SCALE = 2
SAIL_SHEET = "player_cursed_sheet.png"
# Row 5 (Sail's sword): each frame's body is in one of these cells (its blade
# and trail reach into the cells beside it)
SAIL_SLASH_CELLS = (0, 1, 3, 5, 7, 9, 12, 14)
CLERIC_SHEET = "player_cleric_sheet.png"
CLERIC_SLASH_CELLS = (0, 1, 3, 5, 7, 9, 11, 13)      # (Ophelia's staff, row 5: the same way)
ROGUE_SHEET = "player_rogue_sheet.png"
ROGUE_SLASH_CELLS = (0, 1, 3, 5, 7, 8, 9, 10)       # (Therion's knife throw, row 5)
_frames = {}


def sail_frames():
    """Sail's frames (ally_frames)."""
    return ally_frames(SAIL_SHEET, SAIL_SLASH_CELLS)


def cleric_frames():
    """Ophelia's frames (ally_frames)."""
    return ally_frames(CLERIC_SHEET, CLERIC_SLASH_CELLS)


def rogue_frames():
    """Therion's frames (ally_frames)."""
    return ally_frames(ROGUE_SHEET, ROGUE_SLASH_CELLS)


def ally_frames(sheet_name, slash_cells):
    """An ally's frames from a player-style sheet, every one on a canvas
    three cells wide (the body in its middle cell), at SCALE, the side-on
    ones facing left:
        "down", "left", "up" -- [idle, walk 1-6] (rows 1-3)
        "row4"               -- row 4's frames (poses: Sail's collapse and
                                clutch, Ophelia's channel, prayer and flinch,
                                Therion's Steal and stumble)
        "collapsed", "clutch"-- row 4, frames 4 and 5
        "slash"              -- row 5's frames (the attack), each body in
                                one of `slash_cells`
    """
    if sheet_name not in _frames:
        try:
            sheet = pygame.image.load(Assets.sprite(sheet_name)).convert_alpha()

            def cell(col, row):
                canvas = pygame.Surface((3 * CELL, CELL), pygame.SRCALPHA)
                canvas.blit(sheet, (CELL, 0), (col * CELL, row * CELL, CELL, CELL))
                return pygame.transform.scale_by(canvas, SCALE)

            frames = {name: [cell(c, r) for c in range(7)] for r, name in enumerate(("down", "left", "up"))}
            frames["row4"] = [cell(c, 3) for c in range(5)]
            frames["collapsed"] = frames["row4"][3]
            frames["clutch"] = frames["row4"][4]
            # Row 5: each run of drawn columns goes with the nearest body
            top = 4 * CELL
            drawn = [any(sheet.get_at((x, y)).a > 0 for y in range(top, top + CELL))
                     for x in range(sheet.get_width())]
            runs, start = [], None
            for x, here in enumerate(drawn + [False]):
                if here and start is None:
                    start = x
                elif not here and start is not None:
                    runs.append((start, x - 1))
                    start = None
            slash = []
            for body in slash_cells:
                canvas = pygame.Surface((3 * CELL, CELL), pygame.SRCALPHA)
                middle = body * CELL + CELL / 2
                for a, b in runs:
                    nearest = min(slash_cells, key=lambda c: abs(c * CELL + CELL / 2 - (a + b) / 2))
                    if nearest == body:
                        canvas.blit(sheet, (a - (middle - 1.5 * CELL), 0), (a, top, b - a + 1, CELL))
                slash.append(pygame.transform.scale_by(canvas, SCALE))
            frames["slash"] = slash
        except (pygame.error, FileNotFoundError, ValueError, IndexError) as error:
            print(f"An ally's sprite ({sheet_name}) is missing, using a placeholder: {error}")
            blob = pygame.Surface((3 * CELL * SCALE, CELL * SCALE), pygame.SRCALPHA)
            pygame.draw.ellipse(blob, (170, 60, 60), (CELL * SCALE + 20, 10, 40, 66))
            frames = {name: [blob] * 7 for name in ("down", "left", "up")}
            frames.update(collapsed=blob, clutch=blob, row4=[blob] * 5, slash=[blob] * len(slash_cells))
        _frames[sheet_name] = frames
    return _frames[sheet_name]


def portrait_of(frames):
    """The dialogue portrait: the idle frame facing the viewer, its middle cell."""
    return frames["down"][0].subsurface((CELL * SCALE, 0, CELL * SCALE, CELL * SCALE))


def flip(image):
    return pygame.transform.flip(image, True, False)


# --- Hazard zones ------------------------------------------------------------ #
# A hazard zone is where an attack is about to land (or is landing): one of
#   ("poly", [points])            -- e.g. a cone or a lane
#   ("circle", center, radius)
#   ("rect", Rect)
#   ("line", start, end, width)   -- e.g. a laser
# Enemies and traps list theirs in hazard_zones() (gathered by
# Main.hazard_zones); allies keep out of them.
def cone_zone(origin, direction, length, angle):
    """A cone (as Enemy.cone_points draws one) as a hazard zone."""
    return ("poly", Enemy.cone_points(pygame.math.Vector2(origin), pygame.math.Vector2(direction),
                                      length, angle))


def _in_poly(point, points):
    """True if `point` is inside the polygon `points` (even-odd ray casting)."""
    x, y = point
    inside = False
    j = len(points) - 1
    for i in range(len(points)):
        xi, yi = points[i]
        xj, yj = points[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-9) + xi:
            inside = not inside
        j = i
    return inside


def _segment_distance(point, a, b):
    """Pixels from `point` to the nearest point of the segment `a`-`b`."""
    p, a, b = pygame.math.Vector2(point), pygame.math.Vector2(a), pygame.math.Vector2(b)
    span = b - a
    if span.length_squared() < 1e-6:
        return p.distance_to(a)
    share = max(0.0, min(1.0, (p - a).dot(span) / span.length_squared()))
    return p.distance_to(a + span * share)


def in_zone(point, zone, pad=0.0):
    """True if `point` is in hazard `zone` (or within `pad` pixels of it)."""
    kind = zone[0]
    if kind == "circle":
        return pygame.math.Vector2(point).distance_to(zone[1]) <= zone[2] + pad
    if kind == "rect":
        return zone[1].inflate(2 * pad, 2 * pad).collidepoint(point)
    if kind == "line":
        return _segment_distance(point, zone[1], zone[2]) <= zone[3] / 2 + pad
    points = zone[1]
    if _in_poly(point, points):
        return True
    return pad > 0 and any(_segment_distance(point, points[i - 1], points[i]) <= pad
                           for i in range(len(points)))


class Ally:
    """What every ally does (see the module docstring), with Sail's ways as
    the defaults (his sword, his frames, his lines); SailAlly, OpheliaAlly
    and TherionAlly change what they need: how they fight (think_fight), how
    they look (frames), what they say, how they leave."""

    NAME = "Ally"
    KIND = None                     # (Its id in a saved run: Main.run_save_data; ALLY_KINDS)
    PERSISTS = False                # True: stays with the player from floor to floor till beaten
    THEME = False                   # True: Devil Trigger plays while they're along (Main.field_music)
    CUTS_BULLETS = True             # Their swings cut destroyable bullets out of the air
    SWING_FRAMES = (2, 8)           # Row 5's frames their swing plays (first, one past the last)
    SWING_SOUND = "sword_slash"
    STRICKEN_FRAME = "clutch"       # (Row 4, frame 5) while stricken, before they flee
    SPEECH_EDGE = (110, 60, 60)
    MAX_HEALTH = 300
    SPEED = 235                     # (The player's: 250)
    HITBOX_SIZE = (30, 26)
    FEET_DROP = 4                   # Pixels his drawn feet sit below his hitbox's bottom
    FOOT_SHADOW = 36
    HURT_TIME = 0.6                 # Seconds of safety after a hit
    HIT_FLASH = 0.12
    WALK_FPS = 10
    # Following
    FOLLOW_DISTANCE = 70            # Keeps about this close behind the player
    CATCH_UP = 520                  # Further than this (or stuck), outside a fight: he's put by them
    REPATH = 0.4
    # Fighting
    ENGAGE_RANGE = 600              # Fights enemies this near (in the same room)
    ATTACK_REACH = 62               # Swings once an enemy's edge is this close
    SLASH = {"arc": 120, "reach": 1.9, "inner": 14, "time": 0.14, "blade": 4}
    SLASH_DAMAGE = 45               # (Not raised in deeper dungeons)
    SLASH_ANIM = 0.36               # Row 5, frames 3-8, over this long
    ATTACK_COOLDOWN = 1.5             # Seconds from one swing to the next
    # Sidestepping bullets
    DODGE_RANGE = 130               # Watches bullets this near...
    DODGE_MISS = 36                 # ...that would pass this close to him
    DODGE_HOLD = 0.3                # Once he's picked a way to sidestep, he keeps to it this long
    # Leaving
    CURSE_TIME = 2.6                # Seconds they're stricken (clutching their head...) before fleeing
    FLEE_SPEED = 300
    FLEE_GIVE_UP = 10.0             # (Seconds running before he's simply gone)
    FLEE_STUCK = 1.5                # Not getting anywhere this long: he goes straight for the doorway
    FAREWELL_TILES = 4              # Says goodbye this near the portal
    FAREWELL_GOLD = (100, 300)      # (As it is: not raised in deeper dungeons)
    SPEECH_TIME = 2.2               # Seconds each line of his speech shows
    BEATEN_LINES = ["Ngh... I can't... keep it back...",
                    "The curse... it's waking up... my head...!",
                    "Stay away from me! Before I- I'm sorry...!"]
    CURSE_LINES = ["Gh... it's starting again...",
                   "Go! Don't follow me!"]
    DISMISS_LINES = ["Understood. ...Take care of yourself."]   # Sent away (another ally took their place)
    # Keeping out of attacks about to land (hazard zones)
    HAZARD_PAD = 16                 # Stays this far outside them (about his half-width)
    HAZARD_LOOK = (0.12, 0.3)       # Checks where he'd be this many seconds on
    # The tints his sprite takes while an ailment's on him (the player's)
    STATUS_TINTS = {"frozen": Player.FROZEN_TINT, "burning": Player.BURN_TINT,
                    "poisoned": Player.POISON_TINT, "electrified": Player.ELECTRIC_TINT,
                    "wreathed": Player.WREATHED_TINT, "enfeebled": (190, 190, 200)}
    HEALTH_BAR = (40, 5)
    BAR_COLOR = (90, 200, 120)      # (Green: a friend)
    SPEECH_BG = (20, 18, 26, 220)
    SPEECH_TEXT = (240, 236, 228)

    def __init__(self, game, feet):
        self.game = game
        self.room = game.room
        self.hitbox = pygame.Rect((0, 0), self.HITBOX_SIZE)
        self.hitbox.midbottom = (round(feet[0]), round(feet[1]))
        self.pos = pygame.math.Vector2(self.hitbox.center)
        self.health = self.max_health
        self.known_max = self.max_health    # (Max health last seen: a raise since gives that much health: keep_up_max_health)
        self.hurt_timer = 0.0
        self.hit_flash = 0.0
        self.state = "follow"           # "follow", "fight", "cursed", "flee", then "gone"
        self.state_time = 0.0
        self.facing = "down"
        self.moving = False
        self.anim_time = 0.0
        self.attack_wait = 0.0
        self.swing_time = None          # Seconds into his swing's animation (None: not swinging)
        self.aim = pygame.math.Vector2(0, 1)
        self.slash_side = 1
        self.slashes = []               # His Weapons.Slash swings
        self.path = []
        self.repath_timer = 0.0
        self.last_pos = self.pos.copy()
        self.stuck_time = 0.0
        self.speech = []                # Lines still to say
        self.speech_time = 0.0
        self.exit_point = None          # Where he runs to when he flees
        self.farewell_said = False
        # Ailments: name -> seconds left (as Player.statuses)
        self.statuses = {}
        self.burn_timer = 0.0
        self.poison_timer = 0.0
        self.stall = 0.0                # Electrified: seconds left stopped dead
        self.escape = None              # The way out of the hazard zone he's in (a unit vector)
        self.dodge_dir = None           # The way he's sidestepping bullets (a unit vector)...
        self.dodge_hold = 0.0           # ...and how much longer he keeps to it
        self.exit_inner = None          # Fleeing: the floor just inside the doorway he's making for
        self.flee_through = False       # ...and whether he's at it, going out through it
        # (Standing in for the player when an enemy fights him: what enemies
        # look at on their target)
        self.damage_source = None
        self.dashing = False
        self.grappled_by = None         # The zombie holding him (grab), or None
        self.grapple_immune = 0.0       # Seconds left he can't be grabbed again
        self.throw_left = 0.0           # Pixels still to go, flung (throw)
        self.throw_dir = pygame.math.Vector2(1, 0)
        self.invisible = False
        self.miasmic = 0
        self.image = None
        self.rect = None
        self.animate()

    def frames(self):
        return sail_frames()

    @property
    def max_health(self):
        """Their own MAX_HEALTH, plus the player's Hearty Companion Boons'."""
        return self.MAX_HEALTH + Boons.hearty_health(self.game.player)

    def keep_up_max_health(self):
        """Max health raised (a Hearty Companion Boon got): that much health
        given too; lowered: health no higher than it."""
        now = self.max_health
        if now > self.known_max and not self.leaving:
            self.health += now - self.known_max
        self.known_max = now
        self.health = min(self.health, now)

    def portrait(self):
        return portrait_of(self.frames())

    # --- Standing in for the player (an enemy's target) ------------------------ #
    @property
    def is_alive(self):
        return self.health > 0

    @property
    def walk_speed(self):
        return self.speed

    # --- Grappled (by a Zombie), as the player is -------------------------------- #
    @property
    def grappled(self):
        return self.grappled_by is not None

    @property
    def can_be_grappled(self):
        """True if a zombie's grab would take hold now: he's fighting on (not
        beaten or leaving), not already held or being thrown, and not still
        immune from the last grapple (Player.GRAPPLE_IMMUNITY)."""
        return (not self.leaving and self.health > 0 and not self.grappled
                and self.grapple_immune <= 0 and self.throw_left <= 0)

    def grab(self, enemy):
        """`enemy` takes hold: he stops where he is, his swing dropped, and
        can't move or swing until he's let go (release)."""
        self.grappled_by = enemy
        self.swing_time = None
        self.slashes = []
        self.moving = False
        self.path = []
        self.throw_left = 0.0

    def release(self, direction=None, distance=0):
        """Let go, flinging him `distance` pixels toward `direction` (if
        given). He's immune to grapples a while (Player.GRAPPLE_IMMUNITY)."""
        if not self.grappled:
            return
        self.grappled_by = None
        self.grapple_immune = Player.GRAPPLE_IMMUNITY
        if direction is not None and distance > 0:
            self.throw(direction, distance)

    def throw(self, direction, distance):
        """Fling him `distance` pixels toward `direction`, at the player's
        throw speed (update_throw)."""
        direction = pygame.math.Vector2(direction)
        if direction.length_squared() == 0:
            return
        self.throw_dir = direction.normalize()
        self.throw_left = float(distance)

    def update_throw(self, dt):
        """One frame of a throw (as Player.update_throw): along at
        THROW_SPEED, easing off near the end; it ends early once a wall
        stops him."""
        share = max(Player.THROW_MIN_SHARE, min(1.0, self.throw_left / Player.THROW_EASE))
        travel = min(self.throw_left, Player.THROW_SPEED * share * dt)
        start = pygame.math.Vector2(self.hitbox.center)
        Enemy.move_with_walls(self.hitbox, self.pos, self.throw_dir * travel, self.room.walls, self.room.rect)
        moved = start.distance_to(self.hitbox.center)
        self.throw_left -= travel
        if moved < travel * 0.5:
            self.throw_left = 0.0               # (Something's in the way: it ends here)
        self.moving = False
        self.last_pos = self.pos.copy()

    def add_miasmic(self, *_):
        pass

    @property
    def speed(self):
        """His walking speed now (slower while Frozen)."""
        return self.SPEED * (Player.FROZEN_SPEED_FACTOR if self.statuses.get("frozen", 0) > 0 else 1.0)

    # --- Ailments ---------------------------------------------------------------- #
    def apply_status(self, name, duration=None):
        """An ailment takes hold (or is refreshed), as on the player: Burning
        (BURN_TICKS hits), Poisoned (a hit every POISON_INTERVAL), Frozen
        (slower), Electrified (now and then stopping dead), Wreathed (taking
        more damage), Enfeebled (dealing less), Dazzled (its icon only: an
        ally lands no critical hits to lose)."""
        if self.leaving:
            return
        if name == "burning":
            self.statuses[name] = Player.BURN_TICKS * Player.BURN_INTERVAL
            self.burn_timer = Player.BURN_INTERVAL
            return
        if name == "poisoned" and self.statuses.get(name, 0) <= 0:
            self.poison_timer = Player.POISON_INTERVAL
        lengths = {"poisoned": Player.POISON_TIME, "frozen": Player.FROZEN_TIME,
                   "electrified": Player.ELECTRIFIED_TIME, "wreathed": Player.WREATHED_TIME,
                   "enfeebled": Player.ENFEEBLED_TIME, "dazzled": Player.DAZZLED_TIME}
        if name not in lengths:
            return
        duration = lengths[name] if duration is None else duration
        self.statuses[name] = max(self.statuses.get(name, 0.0), duration)

    def update_statuses(self, dt):
        """Count his ailments down; Burning and Poison hurt him as they go
        (through his safety after a hit, as on the player)."""
        for name in list(self.statuses):
            self.statuses[name] -= dt
        if self.statuses.get("burning", 0) > 0:
            self.burn_timer -= dt
            if self.burn_timer <= 0:
                self.burn_timer += Player.BURN_INTERVAL
                self.lose_health(Player.BURN_DAMAGE)
        if self.statuses.get("poisoned", 0) > 0:
            self.poison_timer -= dt
            if self.poison_timer <= 0:
                self.poison_timer += Player.POISON_INTERVAL
                self.lose_health(Player.POISON_DAMAGE)
        self.statuses = {k: v for k, v in self.statuses.items() if v > 0}
        self.stall = max(0.0, self.stall - dt)
        if (self.statuses.get("electrified", 0) > 0 and self.moving and self.stall <= 0
                and random.random() < Player.ELECTRIC_STALL_CHANCE * dt):
            self.stall = Player.ELECTRIC_STALL_TIME     # Seized up: stopped dead a moment

    def lose_health(self, amount):
        if self.leaving or amount <= 0:
            return
        self.health = max(0, self.health - amount)
        if self.health <= 0:
            self.beaten()

    # --- Hazards ------------------------------------------------------------------ #
    def in_hazard(self, point, zones):
        return any(in_zone(point, zone, self.HAZARD_PAD) for zone in zones)

    def avoid_hazards(self, velocity, zones):
        """`velocity`, turned (or replaced) so he keeps out of the hazard
        zones: standing in one, he heads out the quickest way (and keeps to
        it till he's out); about to walk into one, he goes round. Unchanged
        if there's nothing to avoid."""
        here = pygame.math.Vector2(self.hitbox.center)
        speed = self.speed
        if not zones or not self.in_hazard(here, zones):
            self.escape = None
        if not zones:
            return velocity

        def walled(point):
            return self.room.is_solid(int(point.x) // Room.TILE_SIZE, int(point.y) // Room.TILE_SIZE)

        def safe(direction):
            return not any(self.in_hazard(here + direction * speed * t, zones)
                           or walled(here + direction * speed * t) for t in self.HAZARD_LOOK)

        directions = [pygame.math.Vector2(1, 0).rotate(22.5 * i) for i in range(16)]
        if self.in_hazard(here, zones):
            # Inside: the way out that takes least time (and isn't into a wall),
            # kept to until he's out unless it's blocked
            ahead = self.escape is not None and not walled(here + self.escape * speed * 0.1)
            if not ahead:
                best, best_time = None, None
                for direction in directions:
                    for step in range(1, 25):
                        point = here + direction * speed * step * 0.05
                        if walled(point):
                            break
                        if not self.in_hazard(point, zones):
                            if best_time is None or step < best_time:
                                best, best_time = direction, step
                            break
                self.escape = best
            return self.escape * speed if self.escape is not None else velocity
        going = velocity.normalize() if velocity.length_squared() > 1 else None
        if going is None or safe(going):
            return velocity
        # About to walk into one: the clear way nearest the one he wanted (or stop)
        clear = [d for d in directions if safe(d) and d.dot(going) > -0.2]
        if not clear:
            return pygame.math.Vector2()
        return max(clear, key=lambda d: d.dot(going)) * velocity.length()

    # --- Helpers ------------------------------------------------------------- #
    @property
    def gone(self):
        return self.state == "gone"

    @property
    def leaving(self):
        return self.state in ("cursed", "flee", "gone")

    @property
    def sprite_center(self):
        return pygame.math.Vector2(self.hitbox.centerx, self.hitbox.bottom - 34)

    def set_state(self, state):
        self.state, self.state_time = state, 0.0

    def say(self, lines):
        self.speech = list(lines)
        self.speech_time = 0.0

    def enemies(self):
        """The room's enemies he can fight."""
        return [e for e in self.game.enemies
                if e.alive() and e.is_alive and e.targetable and not getattr(e, "defeated", False)]

    def move(self, velocity, dt, through_walls=False):
        motion = velocity * dt
        if through_walls:
            self.pos += motion
            self.hitbox.center = (round(self.pos.x), round(self.pos.y))
        else:
            Enemy.move_with_walls(self.hitbox, self.pos, motion, self.room.walls, self.room.rect)
        self.moving = velocity.length_squared() > 1
        if self.moving and self.swing_time is None:
            if abs(velocity.x) >= abs(velocity.y):
                self.facing = "right" if velocity.x > 0 else "left"
            else:
                self.facing = "down" if velocity.y > 0 else "up"

    def head_to(self, point, speed, dt):
        """The velocity to walk toward `point`: straight there if nothing's in
        the way, else along a tile path round the walls."""
        here = pygame.math.Vector2(self.hitbox.center)
        goal = pygame.math.Vector2(point)
        if self.clear_way(here, goal):
            self.path = []
            to = goal - here
            return to.normalize() * speed if to.length_squared() > 4 else pygame.math.Vector2()
        self.repath_timer -= dt
        if self.repath_timer <= 0 or not self.path:
            self.repath_timer = self.REPATH
            tiles = Enemy.find_path(self.room, Enemy.tile_of(here), Enemy.tile_of(goal), 0)
            self.path = [pygame.math.Vector2(Room.tile_center(*t)) for t in tiles] if tiles else [goal]
        while self.path and here.distance_to(self.path[0]) < 6:
            self.path.pop(0)
        if not self.path:
            return pygame.math.Vector2()
        to = self.path[0] - here
        return to.normalize() * speed if to.length_squared() > 1 else pygame.math.Vector2()

    def clear_way(self, here, goal):
        """True if their whole body (not just its middle) can walk straight
        from `here` to `goal`: the lines along both its sides are clear too,
        so they don't snag on a pillar's corner the middle line just misses."""
        to = goal - here
        if to.length_squared() < 1:
            return True
        side = to.normalize().rotate(90) * (self.HITBOX_SIZE[0] / 2 + 1)
        for offset in (pygame.math.Vector2(), side, -side):
            a, b = here + offset, goal + offset
            if not Enemy.has_line_of_sight(self.room.walls, (round(a.x), round(a.y)), (round(b.x), round(b.y))):
                return False
        return True

    def dodge(self):
        """A sidestep away from the bullets coming at him (zero if none)."""
        push = pygame.math.Vector2()
        here = pygame.math.Vector2(self.hitbox.center)
        for shot in self.game.projectiles:
            velocity = getattr(shot, "velocity", None)
            if velocity is None or velocity.length_squared() < 1:
                continue
            offset = here - pygame.math.Vector2(shot.pos)
            if offset.length() > self.DODGE_RANGE:
                continue
            heading = velocity.normalize()
            ahead = offset.dot(heading)
            if ahead <= 0:
                continue                        # (Already past him)
            miss = offset - heading * ahead     # How far to the side of its path he is
            if miss.length() > self.DODGE_MISS:
                continue
            side = miss.normalize() if miss.length_squared() > 1 else heading.rotate(90)
            push += side * (1.0 - miss.length() / self.DODGE_MISS + 0.3)
        return push

    def walled(self, point):
        return self.room.is_solid(int(point.x) // Room.TILE_SIZE, int(point.y) // Room.TILE_SIZE)

    def dodge_direction(self, dt):
        """Which way to sidestep the bullets coming at him (a unit vector), or
        None. Once picked, he keeps to it for DODGE_HOLD (unless a wall's in
        the way), and a new pick doesn't flip him straight back the other
        way while the old way still works: no jittering from side to side."""
        here = pygame.math.Vector2(self.hitbox.center)
        step = self.speed * 0.12
        self.dodge_hold = max(0.0, self.dodge_hold - dt)
        if self.dodge_hold > 0 and self.dodge_dir is not None:
            if not self.walled(here + self.dodge_dir * step):
                return self.dodge_dir
            self.dodge_hold = 0.0               # (A wall that way: pick again)
        push = self.dodge()
        if push.length_squared() == 0:
            self.dodge_dir = None
            return None
        direction = push.normalize()
        previous = self.dodge_dir
        if (previous is not None and direction.dot(previous) < 0
                and not self.walled(here + previous * step)):
            direction = previous                # (Keeps going the way he was: no doubling back)
        if self.walled(here + direction * step):
            for turn in (90, -90, 180):         # (A wall that way: the nearest way that's open)
                if not self.walled(here + direction.rotate(turn) * step):
                    direction = direction.rotate(turn)
                    break
        self.dodge_dir = direction
        self.dodge_hold = self.DODGE_HOLD
        return direction

    # --- Each frame ------------------------------------------------------------ #
    def update(self, dt):
        self.keep_up_max_health()
        self.state_time += dt
        self.anim_time += dt
        self.hurt_timer = max(0.0, self.hurt_timer - dt)
        self.hit_flash = max(0.0, self.hit_flash - dt)
        self.attack_wait = max(0.0, self.attack_wait - dt)
        if not self.leaving:
            self.update_statuses(dt)
        self.update_speech(dt)
        self.update_slashes(dt)
        if self.swing_time is not None:
            self.swing_time += dt
            if self.swing_time >= self.SLASH_ANIM:
                self.swing_time = None
        if self.state == "cursed":
            self.moving = False
            if self.state_time >= self.CURSE_TIME:
                self.leave()
        elif self.state == "flee":
            self.run_flee(dt)
        elif self.state != "gone":
            if self.grappled and not getattr(self.grappled_by, "alive", lambda: True)():
                self.release()                  # (Its zombie's gone: free, and immune a while)
            if self.grapple_immune > 0 and not self.grappled:
                self.grapple_immune = max(0.0, self.grapple_immune - dt)
            if self.grappled:
                self.moving = False             # Held fast: no walking, no swinging
            elif self.throw_left > 0:
                self.update_throw(dt)           # Flung: no walking till he lands
            else:
                self.think(dt)
        self.animate()

    def choose_target(self, enemies):
        """The enemy to fight (or None): Sail's, the nearest to him in ENGAGE_RANGE."""
        here = pygame.math.Vector2(self.hitbox.center)
        target = min(enemies, key=lambda e: here.distance_squared_to(e.hitbox.center), default=None)
        if target is not None and here.distance_to(target.hitbox.center) > self.ENGAGE_RANGE:
            return None
        return target

    def follow_velocity(self, dt, distance_wanted=None):
        """The velocity to keep close behind the player (None: put by them
        instead, too far behind: catch_up; never in a fight, when they walk
        back to them, quick, instead)."""
        here = pygame.math.Vector2(self.hitbox.center)
        player = self.game.player
        behind = pygame.math.Vector2(player.hitbox.midbottom) - pygame.math.Vector2(0, self.HITBOX_SIZE[1] / 2)
        distance = here.distance_to(behind)
        wanted = self.FOLLOW_DISTANCE if distance_wanted is None else distance_wanted
        if distance > self.CATCH_UP and not self.enemies():
            return None
        if distance > wanted:
            speed = self.speed * (1.25 if distance > wanted * 3 else 1.0)
            return self.head_to(behind, speed, dt)
        return pygame.math.Vector2()

    def think_fight(self, dt, enemies, in_danger):
        """This frame's velocity, fighting or following (None: put by the
        player, too far behind). Sail: the nearest enemy, cut at once he's
        close; with none, follow the player."""
        target = self.choose_target(enemies)
        self.state = "fight" if target is not None else "follow"
        if target is None:
            return self.follow_velocity(dt)
        if self.edge_gap(target.hitbox) <= self.ATTACK_REACH:
            if self.attack_wait <= 0 and not in_danger:     # (Out of the way first)
                self.swing_at(target)
            return pygame.math.Vector2()
        if self.swing_time is None:
            return self.head_to(target.hitbox.center, self.speed, dt)
        return pygame.math.Vector2()

    def think(self, dt):
        """Fight (or follow: think_fight), sidestepping bullets coming at
        them and keeping out of attacks about to land."""
        here = pygame.math.Vector2(self.hitbox.center)
        zones = self.game.hazard_zones()
        in_danger = self.in_hazard(here, zones)
        velocity = self.think_fight(dt, self.enemies(), in_danger)
        if velocity is None:
            self.catch_up()
            return
        if self.rooted():
            self.moving = False             # (Rooted: e.g. channeling a heal)
            return
        dodge = self.dodge_direction(dt)
        if dodge is not None:
            velocity = dodge * self.speed + velocity * 0.25
            if velocity.length() > self.speed:
                velocity.scale_to_length(self.speed)
        # Enemies' bodies too (touching one hurts): kept clear of while moving,
        # but they don't stop a swing, so a fighter can still close in and strike
        bodies = self.body_zones()
        crowded = self.in_hazard(here, bodies)
        velocity = self.avoid_hazards(velocity, zones + bodies)
        away = self.outrun(here)
        if away is not None:
            velocity = away                     # (A charge coming: running beats sidestepping it)
        if self.swing_time is not None and not in_danger and not crowded:
            velocity *= 0.35                    # (Barely moving mid-swing)
        if self.stall > 0:
            velocity = pygame.math.Vector2()    # (Electrified: seized up)
        self.move(velocity, dt)
        # Stuck (walking but not getting anywhere) for long, while following: put by the player
        if velocity.length_squared() > 1 and self.pos.distance_to(self.last_pos) < self.speed * dt * 0.15:
            self.stuck_time += dt
        else:
            self.stuck_time = 0.0
        self.last_pos = self.pos.copy()
        if self.stuck_time > 1.5 and self.state == "follow" and not self.enemies():
            self.catch_up()                     # (Never mid-fight: there, they work their way back)

    def rooted(self):
        """True while they stand fast, not walking (Ophelia's channel)."""
        return False

    AVOID_CONTACT = True            # Keeps clear of enemies that hurt to touch (body_zones)
    OUTRUN_RANGE = 170              # Runs from an enemy charging at them once it's this near (outrun)

    def outrun(self, here):
        """The velocity to run from enemies charging at them (a zombie's
        lunge turns to follow, so stepping aside doesn't lose it; but allies
        are quicker, so running straight away does, till the charge is
        spent), or None if none's near: straight away from them, turned as
        little as it takes to keep clear of the walls."""
        chasers = [e for e in self.enemies() if e.charging_at(self)
                   and here.distance_to(e.pos) <= self.OUTRUN_RANGE]
        if not chasers:
            return None
        away = pygame.math.Vector2()
        for e in chasers:
            offset = here - e.pos
            away += offset.normalize() if offset.length_squared() > 1 else pygame.math.Vector2(1, 0)
        if away.length_squared() < 1e-6:
            away = pygame.math.Vector2(1, 0)
        away = away.normalize()
        speed = self.speed
        for turn in (0, 22.5, -22.5, 45, -45, 67.5, -67.5, 90, -90, 112.5, -112.5, 135, -135):
            direction = away.rotate(turn)
            if not any(self.walled(here + direction * speed * t) for t in (0.1, 0.25, 0.45)):
                return direction * speed
        return away.rotate(90) * speed

    def body_zones(self):
        """Hazard zones round the enemies that hurt to touch (CONTACT_DAMAGE)
        or grab what they touch (GRABS: zombies, those after them only, since
        a zombie grabs only the one it's after): each one's hitbox, grown by
        half of theirs each way, so keeping out of it (with HAZARD_PAD to
        spare) keeps the two from touching."""
        if not self.AVOID_CONTACT:
            return []
        w, h = self.HITBOX_SIZE
        return [("rect", e.hitbox.inflate(w, h)) for e in self.enemies()
                if e.CONTACT_DAMAGE or (getattr(e, "GRABS", False) and e.target is self)]

    def edge_gap(self, rect):
        """Pixels from his middle to the nearest edge of `rect`."""
        c = pygame.math.Vector2(self.sprite_center)
        nearest = pygame.math.Vector2(max(rect.left, min(c.x, rect.right)), max(rect.top, min(c.y, rect.bottom)))
        return c.distance_to(nearest)

    def catch_up(self):
        """Put him beside the player (he'd fallen far behind, or got stuck)."""
        player = self.game.player
        tile = self.room.tile_near(player.hitbox.center, [player.hitbox.inflate(10, 10)], margin=0)
        if tile is not None:
            self.hitbox.center = Room.tile_center(*tile)
            self.pos = pygame.math.Vector2(self.hitbox.center)
            self.last_pos = self.pos.copy()
            self.path = []
            self.stuck_time = 0.0

    def damage_factor(self):
        """What their hits are multiplied by: the player's Team Boons raise
        it (Boons.team_bonus); Enfeebled lowers it."""
        factor = 1 + Boons.team_bonus(self.game.player)
        if self.statuses.get("enfeebled", 0) > 0:
            factor *= 1 - Player.ENFEEBLED_DAMAGE                   # (Enfeebled: softer)
        return factor

    FLOOR_HEAL = 0.10               # Healed this share of their max health at the end of each floor

    def heal_floor_end(self):
        """The floor's done and they're coming along: FLOOR_HEAL of their max
        health back. Returns how much they got."""
        before = self.health
        self.health = min(self.max_health, self.health + self.max_health * self.FLOOR_HEAL)
        return self.health - before

    # --- His sword --------------------------------------------------------------- #
    def swing_at(self, target):
        to = pygame.math.Vector2(target.hitbox.center) - self.sprite_center
        self.aim = to.normalize() if to.length_squared() else pygame.math.Vector2(1, 0)
        self.facing = "right" if self.aim.x > 0 else "left"
        damage = self.SLASH_DAMAGE * self.damage_factor()
        self.slashes.append(Weapons.Slash(self.sprite_center, self.aim, self.SLASH, damage, self.slash_side))
        self.slash_side = -self.slash_side
        self.swing_time = 0.0
        self.attack_wait = self.ATTACK_COOLDOWN
        Sound.play(self.SWING_SOUND)

    def update_slashes(self, dt):
        """His swings follow him; while one swings it hurts each enemy it
        touches (once) and cuts destroyable enemy bullets out of the air."""
        game = self.game
        for slash in self.slashes:
            slash.update(dt, self.sprite_center)
            if not slash.active:
                continue
            for enemy in list(game.enemies):
                if enemy in slash.hit or not enemy.targetable or not slash.touches(enemy.hitbox):
                    continue
                slash.hit.add(enemy)
                if enemy.take_damage(slash.damage, slash.aim):
                    game.on_enemy_killed(enemy)
            for shot in list(game.projectiles) if self.CUTS_BULLETS else ():
                if getattr(shot, "destroyable", False) and slash.covers(shot.pos, getattr(shot, "radius", 6)):
                    game.pops.append([pygame.math.Vector2(shot.pos), Weapons.Slash.COLOR, 0.25])
                    shot.kill()
        self.slashes = [s for s in self.slashes if not s.done]

    # --- Being hurt -------------------------------------------------------------- #
    def take_damage(self, amount, direction=None, through_dash=False):
        """Hurt by an enemy's shot, touch or attack. Returns True if it landed.
        (`through_dash`: as the player's; he never dashes anyway.)"""
        if self.leaving or self.hurt_timer > 0 or amount <= 0:
            return False
        if self.statuses.get("wreathed", 0) > 0:
            amount *= 1 + Player.WREATHED_DAMAGE                    # (Wreathed: harder)
        cut = min(Player.MAX_DAMAGE_REDUCTION, Boons.hearty_reduction(self.game.player))
        amount *= 1 - cut                                           # (Hearty Companion Boons)
        self.health = max(0, self.health - amount)
        self.hurt_timer = self.HURT_TIME
        self.hit_flash = self.HIT_FLASH
        if (direction is not None and pygame.math.Vector2(direction).length_squared() > 0
                and not self.grappled and not self.rooted()):
            self.move(pygame.math.Vector2(direction).normalize() * 600, 1 / 30)     # (A small shove)
        if self.health <= 0:
            self.beaten()
        return True

    def beaten(self):
        """Their health gone: stricken a moment (STRICKEN_FRAME, saying
        BEATEN_LINES), then they flee out of the room."""
        print(f"{self.NAME} is beaten, and flees.")
        self.slashes = []
        self.swing_time = None
        self.statuses = {}
        self.stall = 0.0
        self.grappled_by = None             # (Whatever held him loses its grip)
        self.throw_left = 0.0
        self.say(self.BEATEN_LINES)
        self.set_state("cursed")
        Sound.play("player_hurt")

    # --- Leaving ------------------------------------------------------------------ #
    def farewell_check(self):
        """True if the player has come within FAREWELL_TILES of this room's
        portal (Main then has him say goodbye: farewell_dialogue); never for
        an ally who PERSISTS, one leaving, or one who's said it already."""
        spot = self.room.portal_spot
        if self.farewell_said or self.leaving or spot is None or self.PERSISTS:
            return False
        player = pygame.math.Vector2(self.game.player.hitbox.center)
        return player.distance_to(spot) <= self.FAREWELL_TILES * Room.TILE_SIZE

    def farewell_dialogue(self, game):
        """Near the portal: what they say before leaving (and anything they
        give the player then), as a Dialogue; farewell() once it's done.
        Sail: thanks, pays FAREWELL_GOLD, then the curse."""
        import Dialogue
        import Pickups
        player = game.player
        gold = random.randint(*self.FAREWELL_GOLD)      # (As it is: not scaled)

        def paid(_):
            player.add_gold(gold)
            Sound.play("coin_pickup")
            game.texts.add(Pickups.FloatingText(f"+{gold} gold", (player.pos.x, player.rect.top - 30),
                                                Pickups.GOLD_TEXT_COLOR, lifetime=1.6))
            print(f"{self.NAME}'s farewell: {gold} gold, then the curse takes him.")
            self.farewell()
            return None
        return Dialogue.Dialogue(self.NAME, [
            "That's the way on, isn't it? Then this is where I leave you.",
            "Thank you - for the potion, and for letting me fight beside you. "
            "Here: it's not much, but take it. You've earned every coin.",
            "...Ngh-! No... not now... it's- the curse, it's...!"], on_close=paid, portrait=self.portrait())

    def farewell(self):
        """He's paid the player and said goodbye: the curse takes hold anyway."""
        self.farewell_said = True
        self.slashes = []
        self.swing_time = None
        self.say(self.CURSE_LINES)
        self.set_state("cursed")
        self.state_time = self.CURSE_TIME * 0.35        # (A shorter fit: he's said his piece)

    OUTWARD = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}

    def exit_plan(self):
        """The doorway he can reach soonest (by a path round the walls):
        (the floor just inside it, a point a little way out past it), or
        (None, None) if the room has none."""
        here = pygame.math.Vector2(self.hitbox.center)
        start = Enemy.tile_of(here)
        best = None
        for side, rect in self.room.door_rects.items():
            out = pygame.math.Vector2(self.OUTWARD.get(side, (0, 0)))
            inner = pygame.math.Vector2(rect.center) - out * Room.TILE_SIZE
            outer = pygame.math.Vector2(rect.center) + out * Room.TILE_SIZE * 1.5
            path = Enemy.find_path(self.room, start, Enemy.tile_of(inner), 0)
            # (Steps along the path; no path: by straight distance, after any that have one)
            cost = (0, len(path)) if path is not None else (1, here.distance_to(inner))
            if best is None or cost < best[0]:
                best = (cost, inner, outer)
        return (best[1], best[2]) if best is not None else (None, None)

    def run_flee(self, dt):
        """Run for the doorway along a path round the walls, then out
        through it (locked bars or not), and be gone once out of the room.
        (Stuck a while, he goes straight for it.)"""
        if self.exit_point is None or self.state_time >= self.FLEE_GIVE_UP:
            self.vanish()
            return
        here = pygame.math.Vector2(self.hitbox.center)
        if here.distance_to(self.exit_point) < 10 or not self.room.rect.inflate(-8, -8).colliderect(self.hitbox):
            self.vanish()
            return
        if not self.flee_through and here.distance_to(self.exit_inner) < 14:
            self.flee_through = True            # (At the doorway: out through it)
        if self.flee_through:
            to = self.exit_point - here
            self.move(to.normalize() * getattr(self, "flee_speed", self.FLEE_SPEED), dt, through_walls=True)
            return
        self.move(self.head_to(self.exit_inner, getattr(self, "flee_speed", self.FLEE_SPEED), dt), dt)
        if self.pos.distance_to(self.last_pos) < self.FLEE_SPEED * dt * 0.15:
            self.stuck_time += dt
            if self.stuck_time > self.FLEE_STUCK:
                self.flee_through = True        # (Stuck: straight for it)
        else:
            self.stuck_time = 0.0
        self.last_pos = self.pos.copy()

    def leave(self):
        """Walk (or run) out of the room by the nearest doorway, gone."""
        self.exit_inner, self.exit_point = self.exit_plan()
        self.flee_through = False
        self.stuck_time = 0.0
        self.last_pos = self.pos.copy()
        self.path = []
        self.set_state("flee")

    def dismiss(self):
        """Sent away (the player chose another ally over them: Main.add_ally):
        a word (DISMISS_LINES), then they walk out of the room, gone."""
        print(f"{self.NAME} is sent away.")
        self.slashes = []
        self.swing_time = None
        self.statuses = {}
        self.stall = 0.0
        self.grappled_by = None
        self.throw_left = 0.0
        self.farewell_said = True
        self.say(self.DISMISS_LINES)
        self.leave()

    def vanish(self):
        if self.state != "gone":
            print(f"{self.NAME} is gone.")
        self.set_state("gone")
        self.speech = []

    def enter_room(self, room):
        """The player went through a door: he comes too, just behind them
        (out of any zombie's grip)."""
        self.room = room
        self.grappled_by = None
        self.throw_left = 0.0
        self.slashes = []
        self.path = []
        if self.leaving:
            self.vanish()
            return
        player = self.game.player
        # Just behind them, between them and the doorway they came in by (as
        # if they'd followed them through); else the nearest open floor
        side = getattr(self.game, "entry_side", None)
        out = pygame.math.Vector2(self.OUTWARD.get(Room.door_side(side) if side else None, (0, 0)))
        spot = pygame.math.Vector2(player.hitbox.center) + out * (Room.TILE_SIZE * 0.9)
        box = self.hitbox.copy()
        box.center = (round(spot.x), round(spot.y))
        if out.length_squared() == 0 or box.collidelist(room.walls) != -1:
            tile = room.tile_near(player.hitbox.center, [player.hitbox.inflate(6, 6)], margin=0)
            spot = Room.tile_center(*tile) if tile is not None else player.hitbox.center
        self.hitbox.center = (round(spot[0]), round(spot[1]))
        self.pos = pygame.math.Vector2(self.hitbox.center)
        self.last_pos = self.pos.copy()
        self.facing = player.facing if player.facing in ("up", "down", "left", "right") else self.facing
        self.animate()                  # (Its picture where it now stands: the room slide draws it)

    # --- Speech ------------------------------------------------------------------- #
    def update_speech(self, dt):
        if not self.speech:
            return
        self.speech_time += dt
        if self.speech_time >= self.SPEECH_TIME:
            self.speech.pop(0)
            self.speech_time = 0.0

    # --- Drawing ------------------------------------------------------------------- #
    def pose(self, frames):
        """A frame of their own for now (e.g. Ophelia channeling), or None."""
        return None

    def animate(self):
        frames = self.frames()
        posed = self.pose(frames)
        if posed is not None:
            image = posed
        elif self.state in ("cursed",):
            image = frames[self.STRICKEN_FRAME]
            if self.facing == "right":
                image = flip(image)
        elif self.swing_time is not None:
            # Row 5's swing (Sail: frames 3-8, indexes 2-7; Ophelia and Therion: all of them)
            first, last = self.SWING_FRAMES
            index = first + min(last - first - 1, int(self.swing_time / self.SLASH_ANIM * (last - first)))
            image = frames["slash"][index]
            if self.aim.x > 0:
                image = flip(image)
        else:
            row = "left" if self.facing in ("left", "right") else self.facing
            walk = frames[row]
            fps = self.WALK_FPS * (1.4 if self.state == "flee" else 1.0)
            image = walk[1 + int(self.anim_time * fps) % 6] if self.moving else walk[0]
            if self.facing == "right":
                image = flip(image)
        if self.hit_flash > 0:
            image = pygame.mask.from_surface(image).to_surface(setcolor=(255, 255, 255, 255),
                                                              unsetcolor=(0, 0, 0, 0))
        else:
            tint = next((self.STATUS_TINTS[n] for n in self.STATUS_TINTS if self.statuses.get(n, 0) > 0), None)
            if tint is not None:                            # (An ailment's tint, as the player's)
                image = image.copy()
                image.fill(tint, special_flags=pygame.BLEND_RGB_MULT)
        shake = 0
        if self.state == "cursed":
            shake = random.choice((-3, -2, 2, 3))           # (Shaking violently)
        self.image = image
        self.rect = image.get_rect(midbottom=(self.hitbox.centerx + shake, self.hitbox.bottom + self.FEET_DROP))

    def draw_shadow(self, surface):
        if not self.gone:
            Enemy.draw_foot_shadow(surface, self.hitbox.midbottom, self.FOOT_SHADOW)

    def draw_ground(self, surface):
        """Anything of theirs on the floor, under everyone (Ophelia's healing circle)."""

    def draw_overhead(self, surface, font):
        """His swings, his health bar (green, once hurt) and what he's saying."""
        if self.gone:
            return
        for slash in self.slashes:
            slash.draw(surface)
        top = self.hitbox.bottom - 74
        game = self.game
        if self.health < self.max_health and not self.leaving:
            bar = pygame.Rect((0, 0), self.HEALTH_BAR)
            bar.midbottom = (self.hitbox.centerx, top - 4)
            pygame.draw.rect(surface, (20, 20, 25), bar.inflate(2, 2))
            fill = bar.copy()
            fill.width = round(bar.width * self.health / self.max_health)
            pygame.draw.rect(surface, self.BAR_COLOR, fill)
            top = bar.top - 2
            if game.player.has_skill("awareness"):
                # Awareness (Scholar): their health over the bar, as an enemy's
                font = game.health_value_font
                game.blit_outlined(surface, font, game.health_text(self),
                                   (bar.centerx, bar.top - font.get_height() // 2))
                top -= font.get_height() - 2
        # Their ailments' icons in a row (as over enemies), over the bar
        icons = [] if self.leaving else game.ally_status_icons(self)
        if icons:
            gap = 2
            x = self.hitbox.centerx - (sum(i.get_width() for i in icons) + gap * (len(icons) - 1)) / 2
            for image in icons:
                surface.blit(image, image.get_rect(bottomleft=(round(x), top - 1)))
                x += image.get_width() + gap
            top -= max(i.get_height() for i in icons) + 2
        if self.speech:
            text = font.render(self.speech[0], True, self.SPEECH_TEXT)
            box = text.get_rect().inflate(16, 10)
            box.midbottom = (self.hitbox.centerx, top - 6)
            box.clamp_ip(surface.get_rect())
            bubble = pygame.Surface(box.size, pygame.SRCALPHA)
            pygame.draw.rect(bubble, self.SPEECH_BG, bubble.get_rect(), border_radius=6)
            surface.blit(bubble, box)
            pygame.draw.rect(surface, self.SPEECH_EDGE, box, 1, border_radius=6)
            surface.blit(text, text.get_rect(center=box.center))


class SeekingOrb:
    """Ophelia's orb of light, from her staff: it flies off along `direction`
    and turns (TURN degrees a second at most) toward the nearest enemy,
    hurting the first it touches (`damage`) and Wreathing it
    (Enemy.apply_wreathed: it takes more damage a while). A wall, or
    LIFETIME running out, puts it out."""

    SPEED = 320
    TURN = 280
    RADIUS = 7
    LIFETIME = 2.6
    SEEK_RANGE = 640
    COLOR = (255, 238, 180)
    CORE = (255, 255, 245)
    TRAIL = 6                       # Trail points kept (its glow behind it)

    def __init__(self, game, pos, direction, damage):
        self.game = game
        self.pos = pygame.math.Vector2(pos)
        direction = pygame.math.Vector2(direction)
        self.velocity = (direction.normalize() if direction.length_squared() else pygame.math.Vector2(1, 0)) * self.SPEED
        self.damage = damage
        self.time = 0.0
        self.trail = []
        self.done = False

    def target(self):
        enemies = [e for e in self.game.enemies
                   if e.alive() and e.is_alive and e.targetable and not getattr(e, "defeated", False)]
        best = min(enemies, key=lambda e: self.pos.distance_squared_to(e.hitbox.center), default=None)
        if best is not None and self.pos.distance_to(best.hitbox.center) > self.SEEK_RANGE:
            return None
        return best

    def update(self, dt):
        if self.done:
            return
        self.time += dt
        target = self.target()
        if target is not None:
            want = pygame.math.Vector2(target.hitbox.center) - self.pos
            if want.length_squared() > 1:
                turn = self.velocity.angle_to(want)
                turn = (turn + 180) % 360 - 180
                limit = self.TURN * dt
                self.velocity.rotate_ip(max(-limit, min(limit, turn)))
        self.trail.append(self.pos.copy())
        self.trail = self.trail[-self.TRAIL:]
        self.pos += self.velocity * dt
        box = pygame.Rect(0, 0, self.RADIUS * 2, self.RADIUS * 2)
        box.center = (round(self.pos.x), round(self.pos.y))
        game = self.game
        for enemy in list(game.enemies):
            if enemy.alive() and enemy.targetable and enemy.hitbox.colliderect(box):
                enemy.apply_wreathed()
                if enemy.take_damage(self.damage, self.velocity):
                    game.on_enemy_killed(enemy)
                self.burst()
                return
        if box.collidelist(game.room.wall_rects) != -1 or not game.room.rect.colliderect(box) \
                or self.time >= self.LIFETIME:
            self.burst()

    def burst(self):
        self.done = True
        self.game.pops.append([self.pos.copy(), self.COLOR, 0.25])

    def draw(self, surface):
        if self.done:
            return
        for i, point in enumerate(self.trail):
            share = (i + 1) / (len(self.trail) + 1)
            r = max(1, round(self.RADIUS * share * 0.9))
            glow = pygame.Surface((r * 4, r * 4), pygame.SRCALPHA)
            pygame.draw.circle(glow, (*self.COLOR, round(90 * share)), (r * 2, r * 2), r * 2)
            surface.blit(glow, glow.get_rect(center=(round(point.x), round(point.y))))
        r = self.RADIUS
        glow = pygame.Surface((r * 6, r * 6), pygame.SRCALPHA)
        pulse = 1 + 0.15 * math.sin(self.time * 18)
        pygame.draw.circle(glow, (*self.COLOR, 70), (r * 3, r * 3), round(r * 2.6 * pulse))
        pygame.draw.circle(glow, (*self.COLOR, 230), (r * 3, r * 3), r)
        pygame.draw.circle(glow, self.CORE, (r * 3, r * 3), max(2, r // 2))
        surface.blit(glow, glow.get_rect(center=(round(self.pos.x), round(self.pos.y))))


class SailAlly(Ally):
    """Sail, fighting at the player's side (see the module docstring): the
    Ally as it is, his sword, his curse, and Devil Trigger while he's along."""

    NAME = "Sail"
    THEME = True


class OpheliaAlly(Ally):
    """Ophelia, the Cleric, at the player's side (see the module docstring)."""

    NAME = "Ophelia"
    KIND = "ophelia"
    PERSISTS = True                 # (With the player till she's beaten)
    MAX_HEALTH = 220
    SPEED = 230
    SWING_FRAMES = (0, 8)           # Row 5, all of it
    STRICKEN_FRAME = "clutch"       # Row 4, frame 5
    SPEECH_EDGE = (200, 170, 90)
    FOLLOW_DISTANCE = 55
    STAY_CLOSE = 60                 # In a fight, with nothing to do: this close to the player
    HUNT_TILES = 7                  # She goes after enemies this near the player...
    HUNT_KEEP = 1.5                 # ...and keeps after one she's fighting till it's this many times as far
    SHOT_RANGE = 320                # She swings her staff (an orb) at an enemy in sight this near
    ORB_DAMAGE = 20                 # (Low; not raised in deeper dungeons)
    ORB_AT = 0.25                   # Seconds into the swing the orb leaves the staff
    SLASH_ANIM = 0.5                # Row 5, all of it, over this long
    ATTACK_COOLDOWN = 3.0           # (Slow)
    HEAL_COOLDOWN = 30.0            # Seconds between her heals (only in a fight)
    HEAL_BELOW = 0.75               # She heals only a player at this share of their health or less
    HEAL_CHANNEL = 1.0              # Seconds she channels one (not knocked back meanwhile)
    HEAL_RADIUS = 110               # Pixels: the pulse heals the player inside this circle round her...
    HEAL_REACH = 0.7                # ...and she starts one with them within this share of it (else she goes to them)
    HEAL_SHARE = (0.10, 0.20)       # Of the player's max health (random)
    HEAL_COLOR = (255, 235, 150)
    PULSE_TIME = 0.5                # Seconds the pulse's ring takes to spread out and fade
    CURSE_TIME = 0.8                # Seconds she flinches (row 4, frame 5) before running
    FLEE_SPEED = 290
    BEATEN_LINES = ["I'm sorry! I'm so sorry...!",
                    "I can't- I'm no use to you like this...",
                    "Forgive me! I'll pray for you, I promise!"]
    DISMISS_LINES = ["Of course. I'll pray for your safe journey."]

    def __init__(self, game, feet):
        self.heal_wait = 0.0        # Seconds until she can heal again
        self.channel = None         # Seconds into channeling a heal (None: not)
        self.hunting = None         # The enemy she's going after
        self.pulses = []            # [center, seconds in] of her heals' rings, spreading out
        self.orbs = []              # Her orbs of light in flight (SeekingOrb)
        self.orb_due = False        # (Mid-swing, her orb not yet off)
        self.flee_speed = self.FLEE_SPEED
        super().__init__(game, feet)

    def frames(self):
        return cleric_frames()

    def update(self, dt):
        self.heal_wait = max(0.0, self.heal_wait - dt)
        for pulse in self.pulses:
            pulse[1] += dt
        self.pulses = [p for p in self.pulses if p[1] < self.PULSE_TIME]
        super().update(dt)
        if self.orb_due and (self.swing_time is None or self.swing_time >= self.ORB_AT):
            self.fire_orb()
        for orb in self.orbs:
            orb.update(dt)
        self.orbs = [o for o in self.orbs if not o.done]

    def rooted(self):
        return self.channel is not None

    def grab(self, enemy):
        self.channel = None         # (Grabbed: her channel's broken)
        super().grab(enemy)

    def think_fight(self, dt, enemies, in_danger):
        """With no enemies about, follow the player. In a fight: channel a
        heal for them if it's ready and they're hurt; else hunt down the
        enemy nearest her of those near the player and strike it; with none
        near them, keep close to them."""
        player = self.game.player
        if self.channel is not None:
            self.state = "fight"
            self.channel += dt
            if self.channel >= self.HEAL_CHANNEL:
                self.finish_heal()
            return pygame.math.Vector2()
        if not enemies:
            self.state = "follow"
            return self.follow_velocity(dt)
        self.state = "fight"
        if self.heal_wait <= 0 and player.health <= player.max_health * self.HEAL_BELOW:
            # A heal's due: by the player, then the pulse (out of harm's way first)
            apart = pygame.math.Vector2(player.hitbox.center).distance_to(self.hitbox.center)
            if apart <= self.HEAL_RADIUS * self.HEAL_REACH and not in_danger and self.swing_time is None:
                self.start_heal()
                return pygame.math.Vector2()
            return self.follow_velocity(dt, self.HEAL_RADIUS * 0.4)     # (To them first)
        reach = self.HUNT_TILES * Room.TILE_SIZE

        def from_player(e):
            return pygame.math.Vector2(e.hitbox.center).distance_to(player.hitbox.center)
        here = pygame.math.Vector2(self.hitbox.center)
        target = self.hunting
        if target not in enemies or from_player(target) > reach * self.HUNT_KEEP:
            near = [e for e in enemies if from_player(e) <= reach]
            target = min(near, key=lambda e: here.distance_squared_to(e.hitbox.center), default=None)
        self.hunting = target
        if target is None:
            return self.follow_velocity(dt, self.STAY_CLOSE)
        here_c = self.sprite_center
        in_sight = Enemy.has_line_of_sight(self.room.wall_rects, (round(here_c.x), round(here_c.y)),
                                           target.hitbox.center)
        if in_sight and here_c.distance_to(target.hitbox.center) <= self.SHOT_RANGE:
            if self.attack_wait <= 0 and not in_danger and self.swing_time is None:
                self.swing_at(target)
            return pygame.math.Vector2()
        if self.swing_time is None:
            return self.head_to(target.hitbox.center, self.speed, dt)
        return pygame.math.Vector2()

    def swing_at(self, target):
        """Her staff swings (row 5); partway through it an orb of light
        leaves it toward `target` (fire_orb)."""
        to = pygame.math.Vector2(target.hitbox.center) - self.sprite_center
        self.aim = to.normalize() if to.length_squared() else pygame.math.Vector2(1, 0)
        self.facing = "right" if self.aim.x > 0 else "left"
        self.swing_time = 0.0
        self.attack_wait = self.ATTACK_COOLDOWN
        self.orb_due = True

    def fire_orb(self):
        self.orb_due = False
        damage = self.ORB_DAMAGE * self.damage_factor()
        start = self.sprite_center + self.aim * 30
        self.orbs.append(SeekingOrb(self.game, start, self.aim, damage))
        Sound.play("orb_throw")

    def enter_room(self, room):
        self.orbs = []
        self.orb_due = False
        super().enter_room(room)

    def beaten(self):
        self.orb_due = False
        self.channel = None
        super().beaten()

    def start_heal(self):
        self.channel = 0.0
        self.moving = False
        player = self.game.player
        self.facing = "right" if player.hitbox.centerx > self.hitbox.centerx else "left"
        Sound.play("beam_charge")

    @property
    def pulse_center(self):
        """The middle of her healing circle: at her feet."""
        return pygame.math.Vector2(self.hitbox.midbottom) - (0, 4)

    def in_pulse(self, rect):
        """True if any of `rect` (the player's hitbox) is in her circle."""
        c = self.pulse_center
        nearest = pygame.math.Vector2(max(rect.left, min(c.x, rect.right)), max(rect.top, min(c.y, rect.bottom)))
        return c.distance_to(nearest) <= self.HEAL_RADIUS

    def finish_heal(self):
        """Her channel's done: the pulse goes off. The player, if they're in
        its circle, is healed HEAL_SHARE of their max health."""
        import Pickups
        player = self.game.player
        self.channel = None
        self.heal_wait = self.HEAL_COOLDOWN
        self.pulses.append([self.pulse_center, 0.0])
        Sound.play("small_heal")
        if not self.in_pulse(player.hitbox):
            print("Ophelia's healing pulse goes off, but the player's outside it.")
            return
        before = player.health
        player.heal(player.max_health * random.uniform(*self.HEAL_SHARE))
        gained = round(player.health - before)
        self.game.texts.add(Pickups.FloatingText(f"+{gained}", (player.pos.x, player.rect.top - 10),
                                                 (130, 230, 150), lifetime=1.4))
        print(f"Ophelia's healing pulse: +{gained} health.")

    def pose(self, frames):
        """Channeling: row 4, frames 1-3, through the channel."""
        if self.channel is None:
            return None
        image = frames["row4"][min(2, int(self.channel / self.HEAL_CHANNEL * 3))]
        return flip(image) if self.facing == "right" else image

    def draw_ground(self, surface):
        """On the floor: her healing circle while she channels (where the
        pulse will reach: filling in as it charges), and the pulse's ring
        spreading out once it goes off."""
        if self.channel is not None and not self.gone:
            share = min(1.0, self.channel / self.HEAL_CHANNEL)
            r = self.HEAL_RADIUS
            layer = pygame.Surface((r * 2 + 8, r * 2 + 8), pygame.SRCALPHA)
            middle = (r + 4, r + 4)
            pygame.draw.circle(layer, (*self.HEAL_COLOR, round(25 + 45 * share)), middle, r)
            if r * share >= 2:
                pygame.draw.circle(layer, (*self.HEAL_COLOR, round(40 + 40 * share)), middle, round(r * share))
            pygame.draw.circle(layer, (*self.HEAL_COLOR, 220), middle, r, 3)
            c = self.pulse_center
            surface.blit(layer, layer.get_rect(center=(round(c.x), round(c.y))))
        for center, t in self.pulses:
            share = t / self.PULSE_TIME
            r = round(self.HEAL_RADIUS * (1 + 0.35 * share))
            layer = pygame.Surface((r * 2 + 8, r * 2 + 8), pygame.SRCALPHA)
            middle = (r + 4, r + 4)
            pygame.draw.circle(layer, (*self.HEAL_COLOR, round(110 * (1 - share))), middle, r)
            pygame.draw.circle(layer, (255, 255, 240, round(255 * (1 - share))), middle, r, 4)
            surface.blit(layer, layer.get_rect(center=(round(center.x), round(center.y))))

    def draw_overhead(self, surface, font):
        """A soft light gathering at her hands as she channels, then the rest."""
        if self.channel is not None and not self.gone:
            share = min(1.0, self.channel / self.HEAL_CHANNEL)
            r = round(8 + 14 * share)
            glow = pygame.Surface((r * 4, r * 4), pygame.SRCALPHA)
            pygame.draw.circle(glow, (*self.HEAL_COLOR, round(50 + 80 * share)), (r * 2, r * 2), r * 2)
            pygame.draw.circle(glow, (*self.HEAL_COLOR, round(120 + 100 * share)), (r * 2, r * 2), r)
            surface.blit(glow, glow.get_rect(center=(self.hitbox.centerx, self.hitbox.bottom - 46)))
        for orb in self.orbs:
            orb.draw(surface)
        super().draw_overhead(surface, font)


class ThrownKnife:
    """One of Therion's knives: it flies straight along `direction`, hurting
    the first enemy it touches (`damage`); a wall, or LIFETIME running out,
    stops it."""

    SPEED = 720
    LIFETIME = 0.9
    SIZE = 10

    def __init__(self, game, pos, direction, damage):
        self.game = game
        self.pos = pygame.math.Vector2(pos)
        direction = pygame.math.Vector2(direction)
        self.velocity = (direction.normalize() if direction.length_squared() else pygame.math.Vector2(1, 0)) * self.SPEED
        self.damage = damage
        self.time = 0.0
        self.done = False

    def update(self, dt):
        if self.done:
            return
        self.time += dt
        game = self.game
        # (In two steps a frame: quick enough to pass through a small enemy otherwise)
        for _ in range(2):
            self.pos += self.velocity * dt / 2
            box = pygame.Rect(0, 0, self.SIZE, self.SIZE)
            box.center = (round(self.pos.x), round(self.pos.y))
            for enemy in list(game.enemies):
                if enemy.alive() and enemy.is_alive and enemy.targetable and enemy.hitbox.colliderect(box):
                    if enemy.take_damage(self.damage, self.velocity):
                        game.on_enemy_killed(enemy)
                    self.stop()
                    return
            if box.collidelist(game.room.wall_rects) != -1 or not game.room.rect.colliderect(box):
                self.stop()
                return
        if self.time >= self.LIFETIME:
            self.done = True

    def stop(self):
        self.done = True
        self.game.pops.append([self.pos.copy(), (215, 225, 240), 0.2])

    def draw(self, surface):
        if not self.done:
            image = Weapons.knife_image(self.velocity)
            surface.blit(image, image.get_rect(center=(round(self.pos.x), round(self.pos.y))))


class TherionAlly(Ally):
    """Therion, the Rogue, at the player's side (see the module docstring)."""

    NAME = "Therion"
    KIND = "therion"
    PERSISTS = True                 # (With the player till he's beaten)
    MAX_HEALTH = 240
    SPEED = 255
    CUTS_BULLETS = False            # (Knives, not a blade)
    SWING_FRAMES = (0, 8)           # Row 5, all of it: the throw
    SLASH_ANIM = 0.42
    STRICKEN_FRAME = "clutch"       # Row 4, frame 5
    SPEECH_EDGE = (175, 110, 205)
    CURSE_TIME = 1.4                # Seconds he stumbles (row 4, frame 5) before retreating
    FLEE_SPEED = 320
    BEATEN_LINES = ["Tch... this isn't profitable anymore.",
                    "I'm cutting my losses. Try not to die without me."]
    DISMISS_LINES = ["Suit yourself. The partnership's off, then."]
    # Stalking
    ENGAGE_RANGE = 620
    STALK_DISTANCE = 170            # Circles his mark about this far off...
    STALK_BAND = 50                 # ...closing in or backing off past this much either way
    STRAFE_SWITCH = (1.0, 2.4)      # Seconds before he strafes the other way (random)
    # Knives
    KNIFE_RANGE = 380               # Throws at a mark in sight this near
    KNIFE_DAMAGE = 22               # (Not raised in deeper dungeons)
    KNIFE_AT = 0.18                 # Seconds into the throw the knife leaves his hand
    ATTACK_COOLDOWN = 1.6
    # Steal
    STEAL_COOLDOWN = 45.0           # Seconds of fighting between Steals (the first's ready at once)
    STEAL_CHANNEL = 1.0             # Seconds he channels one (row 4, frames 1-3; not knocked back)
    STEAL_RANGE_TILES = 8           # At an enemy this near
    STEAL_DASH = 0.18               # Seconds the dash to its side takes
    STEAL_GRAB = 0.45               # Seconds he spends rifling through its pockets
    STEAL_GOLD = (50, 100)          # (As it is: not scaled)
    # What a Steal turns up: nothing, gold, or one of the potions (chances add up to 1)
    STEAL_ODDS = [(None, 0.20), ("gold", 0.20), ("healing_potion", 0.25), ("cleansing_potion", 0.20),
                  ("haste_potion", 0.10), ("shield_potion", 0.05)]
    STEAL_COLOR = (200, 150, 255)

    def __init__(self, game, feet):
        self.knives = []            # His knives in flight (ThrownKnife)
        self.knife_due = False      # (Mid-throw, the knife not yet off)
        self.mark = None            # The enemy he's stalking
        self.strafe_side = random.choice((-1, 1))
        self.strafe_time = random.uniform(*self.STRAFE_SWITCH)
        self.steal_wait = 0.0       # Seconds of fighting until he can Steal again
        self.steal = None           # A Steal under way: {"phase", "time", "target", "from", "to"}
        self.flee_speed = self.FLEE_SPEED
        super().__init__(game, feet)

    def frames(self):
        return rogue_frames()

    def update(self, dt):
        if self.state == "fight" and self.steal is None:
            self.steal_wait = max(0.0, self.steal_wait - dt)
        super().update(dt)
        if self.knife_due and (self.swing_time is None or self.swing_time >= self.KNIFE_AT):
            self.throw_knife()
        for knife in self.knives:
            knife.update(dt)
        self.knives = [k for k in self.knives if not k.done]

    def rooted(self):
        return self.steal is not None

    def grab(self, enemy):
        self.end_steal(retry=3.0)   # (Grabbed: his Steal's broken off)
        super().grab(enemy)

    def steal_targets(self):
        here = pygame.math.Vector2(self.hitbox.center)
        reach = self.STEAL_RANGE_TILES * Room.TILE_SIZE
        return [e for e in self.enemies() if here.distance_to(e.hitbox.center) <= reach]

    def think_fight(self, dt, enemies, in_danger):
        """A Steal under way: carry it on. Otherwise, with no enemies about,
        follow the player; in a fight, start a Steal if it's ready (and an
        enemy's near enough), else stalk the nearest enemy: circle it,
        throwing knives."""
        if self.steal is not None:
            self.state = "fight"
            self.carry_on_steal(dt)
            return pygame.math.Vector2()
        if not enemies:
            self.state = "follow"
            self.mark = None
            return self.follow_velocity(dt)
        self.state = "fight"
        if self.steal_wait <= 0 and not in_danger and self.swing_time is None:
            near = self.steal_targets()
            if near:
                here = pygame.math.Vector2(self.hitbox.center)
                self.start_steal(min(near, key=lambda e: here.distance_squared_to(e.hitbox.center)))
                return pygame.math.Vector2()
        target = self.mark if self.mark in enemies else None
        target = target or self.choose_target(enemies)
        self.mark = target
        if target is None:
            return self.follow_velocity(dt)
        here = self.sprite_center
        to = pygame.math.Vector2(target.hitbox.center) - here
        distance = to.length()
        in_sight = Enemy.has_line_of_sight(self.room.wall_rects, (round(here.x), round(here.y)),
                                           target.hitbox.center)
        if not in_sight:
            return self.head_to(target.hitbox.center, self.speed, dt)
        if distance <= self.KNIFE_RANGE and self.attack_wait <= 0 and not in_danger and self.swing_time is None:
            self.swing_at(target)
        # Circle it: strafing round, closing in or backing off to keep his distance
        self.strafe_time -= dt
        radial = to.normalize() if distance > 1 else pygame.math.Vector2(1, 0)
        tangent = radial.rotate(90 * self.strafe_side)
        step = pygame.math.Vector2(self.hitbox.center) + tangent * self.speed * 0.25
        if self.strafe_time <= 0 or self.walled(step):
            self.strafe_side = -self.strafe_side
            self.strafe_time = random.uniform(*self.STRAFE_SWITCH)
            tangent = -tangent
        gap = distance - self.STALK_DISTANCE
        close = max(-1.0, min(1.0, gap / self.STALK_BAND))
        velocity = tangent * 0.8 + radial * close
        if velocity.length_squared() > 1e-6:
            velocity.scale_to_length(self.speed * (0.85 if abs(close) < 1 else 1.0))
        return velocity

    # --- Knives ------------------------------------------------------------- #
    def swing_at(self, target):
        """A knife throw (row 5); partway through it the knife leaves his
        hand toward `target` (throw_knife)."""
        to = pygame.math.Vector2(target.hitbox.center) - self.sprite_center
        self.aim = to.normalize() if to.length_squared() else pygame.math.Vector2(1, 0)
        self.facing = "right" if self.aim.x > 0 else "left"
        self.swing_time = 0.0
        self.attack_wait = self.ATTACK_COOLDOWN
        self.knife_due = True

    def throw_knife(self):
        self.knife_due = False
        damage = self.KNIFE_DAMAGE * self.damage_factor()
        # (Aimed again as it leaves his hand, at where the mark is now)
        if self.mark is not None and self.mark.alive():
            to = pygame.math.Vector2(self.mark.hitbox.center) - self.sprite_center
            if to.length_squared() > 1:
                self.aim = to.normalize()
        self.knives.append(ThrownKnife(self.game, self.sprite_center + self.aim * 20, self.aim, damage))
        Sound.play("sword_slash")

    # --- Steal --------------------------------------------------------------- #
    def start_steal(self, target):
        self.steal = {"phase": "channel", "time": 0.0, "target": target, "from": None, "to": None}
        self.moving = False
        self.facing = "right" if target.hitbox.centerx > self.hitbox.centerx else "left"
        self.say(["Hold still... this'll only take a second."])
        Sound.play("beam_charge")

    def end_steal(self, retry=None):
        """The Steal's over (or broken off): the next one in STEAL_COOLDOWN
        (or `retry` seconds, if it came to nothing before he could try)."""
        if self.steal is None:
            return
        self.steal = None
        self.steal_wait = self.STEAL_COOLDOWN if retry is None else retry

    def carry_on_steal(self, dt):
        steal = self.steal
        steal["time"] += dt
        target = steal["target"]
        alive = target.alive() and target.is_alive and target.targetable
        if steal["phase"] == "channel":
            if not alive:                       # (Gone: another near enough, or none)
                near = self.steal_targets()
                if not near:
                    self.end_steal(retry=2.0)
                    return
                here = pygame.math.Vector2(self.hitbox.center)
                steal["target"] = target = min(near, key=lambda e: here.distance_squared_to(e.hitbox.center))
            self.facing = "right" if target.hitbox.centerx > self.hitbox.centerx else "left"
            if steal["time"] >= self.STEAL_CHANNEL:
                spot = self.spot_beside(target)
                if spot is None:
                    self.end_steal(retry=2.0)
                    return
                steal.update(phase="dash", time=0.0, start=pygame.math.Vector2(self.hitbox.center),
                             end=pygame.math.Vector2(spot))
                Sound.play("dash")
        elif steal["phase"] == "dash":
            share = min(1.0, steal["time"] / self.STEAL_DASH)
            point = steal["start"].lerp(steal["end"], share)
            self.hitbox.center = (round(point.x), round(point.y))
            self.pos = pygame.math.Vector2(self.hitbox.center)
            self.last_pos = self.pos.copy()
            if share >= 1.0:
                steal.update(phase="grab", time=0.0)
                if alive:
                    self.facing = "right" if target.hitbox.centerx > self.hitbox.centerx else "left"
                self.rob(target if alive else None)
        elif steal["time"] >= self.STEAL_GRAB:
            self.end_steal()

    def spot_beside(self, target):
        """Open floor right beside `target` (clear of it), or None."""
        tile = self.room.tile_near(target.hitbox.center, [target.hitbox.inflate(6, 6)], margin=0)
        return Room.tile_center(*tile) if tile is not None else None

    def rob(self, target):
        """The Steal itself (STEAL_ODDS): nothing; gold (STEAL_GOLD), coins
        bursting out of the enemy; or a potion, hopping out of it, for the
        player to pick up."""
        import Consumables
        import Pickups
        game = self.game
        roll = random.random()
        prize = None
        for what, chance in self.STEAL_ODDS:
            if roll < chance:
                prize = what
                break
            roll -= chance
        where = pygame.math.Vector2(target.hitbox.center if target is not None else self.hitbox.center)
        if prize is None:
            self.say(["Tch. Empty pockets."])
            game.pops.append([where, (150, 150, 160), 0.3])
            print("Therion's Steal: nothing.")
            return
        Sound.play("coin_pickup" if prize == "gold" else "skill_unlock")
        game.pops.append([where, self.STEAL_COLOR, 0.35])
        if prize == "gold":
            gold = random.randint(*self.STEAL_GOLD)
            game.coins.add(Pickups.Coin(where, gold, self.room.walls))
            self.say([f"Heh. {gold} gold - not bad."])
            print(f"Therion's Steal: {gold} gold.")
            return
        item = Consumables.get(prize)
        avoid = [game.player.hitbox.inflate(20, 20)] + [o.hitbox.inflate(10, 10) for o in game.objects]
        tile = self.room.tile_near(where, avoid, margin=0)
        spot = Room.tile_center(*tile) if tile is not None else where
        game.objects.add(Pickups.ConsumablePickup(spot, item, hop_from=where))
        self.say([f"Got one - a {item.name}. Yours, partner."])
        print(f"Therion's Steal: a {item.name}.")

    def enter_room(self, room):
        self.knives = []
        self.knife_due = False
        self.mark = None
        if self.steal is not None:
            self.end_steal(retry=2.0)
        super().enter_room(room)

    def beaten(self):
        self.knife_due = False
        if self.steal is not None:
            self.end_steal(retry=2.0)
        super().beaten()

    def dismiss(self):
        self.knife_due = False
        self.steal = None
        super().dismiss()

    def pose(self, frames):
        """Channeling a Steal: row 4, frames 1-3; dashing and rifling through
        pockets: row 4, frame 2."""
        steal = self.steal
        if steal is None or self.leaving:
            return None
        if steal["phase"] == "channel":
            image = frames["row4"][min(2, int(steal["time"] / self.STEAL_CHANNEL * 3))]
        else:
            image = frames["row4"][1]
        return flip(image) if self.facing == "right" else image

    def draw_overhead(self, surface, font):
        """A violet shimmer at his hands as he channels a Steal, his knives,
        then the rest."""
        steal = self.steal
        if steal is not None and steal["phase"] == "channel" and not self.gone:
            share = min(1.0, steal["time"] / self.STEAL_CHANNEL)
            r = round(6 + 10 * share)
            glow = pygame.Surface((r * 4, r * 4), pygame.SRCALPHA)
            pygame.draw.circle(glow, (*self.STEAL_COLOR, round(40 + 70 * share)), (r * 2, r * 2), r * 2)
            pygame.draw.circle(glow, (*self.STEAL_COLOR, round(110 + 100 * share)), (r * 2, r * 2), r)
            surface.blit(glow, glow.get_rect(center=(self.hitbox.centerx, self.hitbox.bottom - 40)))
        for knife in self.knives:
            knife.draw(surface)
        super().draw_overhead(surface, font)


# Allies a saved run can bring back (Main.run_save_data / continue_run), by KIND
ALLY_KINDS = {"ophelia": OpheliaAlly, "therion": TherionAlly}
