"""
Traps.py - The traps in trap rooms. A trap room (picked by Dungeon.py, with
a layout made for its trap: see Room.TRAP_LAYOUTS and
Room.RANDOM_TRAP_LAYOUTS) has no enemies; instead, when the player walks in,
its trap starts. The doors don't lock: the player can just leave, and the
trap stops till they come back (reset: a turret or tower starts over from
the beginning; pressed buttons stay pressed, and the ball and the maze's
blocks wait where they were). Beating it (waiting out a turret or tower,
pressing every button of the spike grid or the maze, the crossing's streak)
makes a reward chest appear (see Main.py); the Rolling Gauntlet's chest
waits in its treasure room instead.

    LaserTurret -- a turret in the middle of the room fires 1, 2 or 3
                   lasers (evenly spaced; random, see BEAM_OPTIONS) out to
                   the walls (they stop at walls, so pillars give cover) and
                   turns them around the room for DURATION seconds: the more
                   lasers, the slower they turn. They first show as thin
                   flickering lines while it charges up (WARMUP, or as long
                   as the "laser_charge" sound if that's longer), placed so
                   the player is right in the middle of a gap between them,
                   never hit the moment they enter. The charge-up and the
                   firing have their own sounds ("laser_charge",
                   "laser_fire"). A ring around the turret
                   empties as the time runs out. Touching the laser hurts
                   (dashing passes through it, as with any attack). While
                   the lasers turn, the turret also sprays a constant stream
                   of bullets out in random directions (BULLET_*), so there's
                   always something to step around: standing still and just
                   dashing through each passing laser doesn't work.

    TeslaTower  -- the Storm Spire: a great electrical tower in the middle of
                   the room. Like the laser turret it charges up, then runs
                   for DURATION seconds (a ring round it emptying). A
                   warning cone runs from it out to the walls, circling the
                   room; every few seconds it stops, charges and detonates,
                   hurting and Electrifying anyone in it, then circles on.
                   Meanwhile the tower pulses, sending lightning out to a
                   wall in a random direction (a flickering line first),
                   which hurts and Electrifies anyone it passes through.
                   Walls (pillars) stop the cone and the bolts.

    SpikeGrid   -- the floor is a grid of spikes that rise and fall in two
                   alternating sets. Raised spikes are solid (no walking or
                   dashing through them) and hurt anyone who runs into them
                   or is standing on them as they come up. Pressing (E) the
                   four buttons near the corners (crossing the spikes to
                   reach them) sinks the spikes for good.

    SpikeBall   -- the Rolling Gauntlet: a corridor three tiles wide runs
                   around a solid block in the middle of the room, and a
                   huge spiked ball, filling the corridor, rolls around it
                   (one way, picked at random, for the rest of the floor),
                   faster the deeper the dungeon (Progression.trap_speed).
                   It starts across the room from the player, and stays
                   wherever it was if they leave and come back. It's solid,
                   like raised spikes: nobody walks or dashes through it.
                   When it rolls into the player it rolls right over them:
                   they're held in place, hurt once (dashing or not), until
                   it has passed. Running into its back hurts and knocks
                   them away, as any hit. Three alcoves cut into the
                   block hold buttons (E); pressing all three opens the gate
                   into the treasure room in the middle of the block, where
                   a chest waits. The ball rolls on until the chest is
                   opened.

    SpikeMaze   -- a maze of corridors one tile across (Room.spike_maze_layout).
                   Spike blocks, each filling its corridor, slide back and
                   forth along straight stretches of it, faster the deeper the
                   dungeon; running into one hurts and knocks the player
                   back (dashing gets through unhurt). Four buttons wait at
                   dead ends round the maze; pressing all four (E) stops the
                   blocks, their spikes sinking, and a chest appears in the
                   open plaza in the middle (the trap's beaten).

    EndlessCrossing -- (the ??? biome's) a crossroads that loops on itself:
                   any doorway brings the player back in by the opposite one,
                   until they've taken the right one (it glitches, faintly)
                   STREAK times running. Then a chest, and the doorways work.

Every trap has:
    blockers(player_rect)  rects solid to the player right now (e.g. the
                        turret, or raised spikes)
    avoid_rects()       where the reward chest mustn't appear
    interactables()     things in it the player can use with E (see
                        Interact.py), e.g. the spike grid's buttons
    done                True once beaten
    start(entry_point)  the player has walked in (does nothing once beaten)
    reset()             the player left before beating it: back to the start
    update(dt, player, projectiles)
                        returns True on the frame it's beaten; any bullets
                        it fires go in `projectiles` (the room's enemy shots)
    draw_ground(surface) / draw_overhead(surface)
Some also have:
    hazard_zones()      where they're about to hurt (or are hurting), for
                        allies to keep out of (Allies.in_zone)
    is_trap             True: their hits are a trap's (Player.trap_hit)
    loops               True (the Endless Crossing): its doorways loop back
                        (loop_through; Main.loop_through_door)

Usage:
    trap = Traps.make("laser_turret", room, center_point)
    trap.start(player.hitbox.center)
    if trap.update(dt, player): ...     # beaten: give the reward
"""

import math
import random

import pygame

import Enemy
import Progression
import Room
import Sound


class LaserTurret:
    is_trap = True                  # (Trap Disarm: Player.trap_hit)
    SIZE = 44                       # Pixels across the turret (it blocks walking)
    WARMUP = 1.5                    # Seconds the laser shows as a harmless warning
                                    # (at least: the charge sound plays out in full)
    DURATION = 20.0                 # Seconds it fires before shutting down
    # How many lasers it fires (evenly spaced around it): count -> (chance,
    # degrees/second they turn at). More lasers turn slower. (Even at 46
    # deg/s the laser's end at the far edge of the room outpaces walking;
    # nearer the turret it sweeps by slower.)
    BEAM_OPTIONS = {1: (0.5, 60), 2: (0.3, 53), 3: (0.2, 46)}
    DAMAGE = 15
    # The bullet stream while the lasers turn: one every BULLET_INTERVAL
    # seconds, each flying off in a random direction.
    BULLET_INTERVAL = 0.12
    BULLET_SPEED = 200
    BULLET_DAMAGE = 8
    BULLET_RADIUS = 6
    BULLET_SOUND_EVERY = 4          # Only every this-many bullets makes a sound
    HIT_WIDTH = 12                  # Pixels across the laser that hurt
    STEP = 4                        # Pixels per step when tracing the laser to a wall
    BEAM_COLOR = (255, 60, 90)
    BEAM_CORE = (255, 220, 230)
    BODY = (70, 74, 86)
    BODY_DARK = (34, 36, 44)
    BODY_LIGHT = (130, 136, 150)
    RING_COLOR = (255, 200, 90)     # The countdown ring
    OFF_COLOR = (60, 62, 70)

    def __init__(self, room, center):
        self.room = room
        self.center = pygame.math.Vector2(center)
        self.hitbox = pygame.Rect(0, 0, self.SIZE, self.SIZE)
        self.hitbox.center = (round(center[0]), round(center[1]))
        self.state = "idle"         # "idle", "warmup", "active", then "done"
        self.timer = 0.0
        self.angle = 0.0            # Degrees: where the first laser points
        self.spin = 1               # 1 or -1: which way it turns
        counts = list(self.BEAM_OPTIONS)
        self.beam_count = random.choices(counts, [self.BEAM_OPTIONS[n][0] for n in counts])[0]
        self.turn_speed = self.BEAM_OPTIONS[self.beam_count][1]
        self.time = 0.0             # (for flicker)
        self.bullet_timer = 0.0     # Seconds to the next bullet
        self.bullets_fired = 0

    @property
    def done(self):
        return self.state == "done"

    def blockers(self, player_rect):
        return [self.hitbox]                # The turret itself

    def avoid_rects(self):
        return [self.hitbox]

    def interactables(self):
        return []

    def start(self, entry_point):
        """The player walked in at `entry_point`: place the lasers so the
        player is right in the middle of a gap between two of them (one
        laser points straight away from them), and start warming up."""
        if self.state != "idle":
            return
        toward = pygame.math.Vector2(entry_point) - self.center
        entry_angle = pygame.math.Vector2(1, 0).angle_to(toward) if toward.length_squared() else 0.0
        self.angle = entry_angle + 180 / self.beam_count
        self.spin = random.choice((1, -1))
        self.state = "warmup"
        self.timer = max(self.WARMUP, Sound.length("laser_charge"))
        Sound.play("laser_charge")

    def reset(self):
        """The player left mid-way: stop, ready to start over (unless it
        was already beaten)."""
        if self.state == "warmup":
            Sound.stop("laser_charge")      # Don't keep charging in an empty room
        if self.state != "done":
            self.state = "idle"
            self.timer = 0.0

    def directions(self):
        return [pygame.math.Vector2(1, 0).rotate(self.angle + 360 * i / self.beam_count)
                for i in range(self.beam_count)]

    def beam_end(self, direction):
        """Where a laser along `direction` stops: the first wall it reaches."""
        point = pygame.math.Vector2(self.center) + direction * (self.SIZE / 2)
        limit = self.room.rect
        while limit.collidepoint(point):
            col, row = int(point.x) // Room.TILE_SIZE, int(point.y) // Room.TILE_SIZE
            if self.room.is_wall(col, row):
                break
            point += direction * self.STEP
        return point

    def beams(self):
        """(start, end) of every laser."""
        return [(self.center + d * (self.SIZE / 2), self.beam_end(d)) for d in self.directions()]

    def hazard_zones(self):
        """Its lasers (for allies to keep out of: Allies.in_zone)."""
        if self.state not in ("warmup", "active"):
            return []
        return [("line", start, end, self.HIT_WIDTH) for start, end in self.beams()]

    def update(self, dt, player, projectiles=None):
        """Turn, hurt the player if a laser touches them, fire the bullet
        stream (into `projectiles`), count down. Returns True on the frame
        the trap is beaten."""
        self.time += dt
        if self.state in ("idle", "done"):
            return False
        self.timer -= dt
        if self.state == "warmup":
            if self.timer <= 0:
                self.state, self.timer = "active", self.DURATION
                self.bullet_timer = self.BULLET_INTERVAL
                Sound.play("laser_fire")
            return False
        if projectiles is not None:
            self.bullet_timer -= dt
            if self.bullet_timer <= 0:
                self.bullet_timer += self.BULLET_INTERVAL
                self.fire_bullet(projectiles)
        self.angle += self.spin * self.turn_speed * dt
        hit_area = player.hitbox.inflate(self.HIT_WIDTH, self.HIT_WIDTH)
        for start, end in self.beams():
            if hit_area.clipline(start, end):
                along = (end - start).normalize()
                push = along.rotate(90)
                if push.dot(pygame.math.Vector2(player.hitbox.center) - start) < 0:
                    push = -push            # Away from the laser, on their side of it
                player.take_damage(self.DAMAGE, push)
                break
        if self.timer <= 0:
            self.state = "done"
            return True
        return False

    def fire_bullet(self, projectiles):
        """One bullet from the turret's edge, off in a random direction."""
        aim = pygame.math.Vector2(1, 0).rotate(random.uniform(0, 360))
        projectiles.add(Enemy.Projectile(
            self.center + aim * (self.SIZE / 2 + 4), aim, self.BULLET_SPEED, self.BULLET_DAMAGE,
            self.room.wall_rects, self.room.rect, radius=self.BULLET_RADIUS, destroyable=True))
        self.bullets_fired += 1
        if self.bullets_fired % self.BULLET_SOUND_EVERY == 0:
            Sound.play("enemy_shoot")

    # --- Drawing ----------------------------------------------------------- #
    def draw_ground(self, surface):
        """The turret: a heavy base and a head turned along the laser, with
        a ring around it emptying as the time runs out."""
        c = (round(self.center.x), round(self.center.y))
        radius = self.SIZE // 2
        pygame.draw.circle(surface, self.BODY_DARK, (c[0], c[1] + 4), radius)   # Shadow side
        pygame.draw.circle(surface, self.BODY, c, radius)
        pygame.draw.circle(surface, self.BODY_LIGHT, c, radius, 2)
        if self.state == "active":
            share = max(0.0, self.timer) / self.DURATION
            ring = pygame.Rect(0, 0, self.SIZE + 14, self.SIZE + 14)
            ring.center = c
            if share > 0.005:
                start = math.pi / 2
                pygame.draw.arc(surface, self.RING_COLOR, ring, start, start + 2 * math.pi * share, 4)
        # The head: a barrel for each laser, and a glowing eye (dark once off)
        for direction in self.directions():
            tip = self.center + direction * (radius + 6)
            pygame.draw.line(surface, self.BODY_DARK, c, tip, 10)
            pygame.draw.line(surface, self.BODY_LIGHT, c, tip, 4)
        pygame.draw.circle(surface, self.BODY_DARK, c, radius // 2 + 2)
        eye = self.OFF_COLOR if self.state in ("idle", "done") else self.BEAM_COLOR
        pygame.draw.circle(surface, eye, c, radius // 2 - 2)

    def draw_overhead(self, surface):
        """The lasers: a thin flickering line while warming up, then a
        bright beam with a glow."""
        if self.state not in ("warmup", "active"):
            return
        layer = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        for start, end in self.beams():
            if self.state == "warmup":
                alpha = 90 + round(80 * (0.5 + 0.5 * math.sin(self.time * 25)))
                pygame.draw.line(layer, (*self.BEAM_COLOR, alpha), start, end, 2)
            else:
                pygame.draw.line(layer, (*self.BEAM_COLOR, 90), start, end, self.HIT_WIDTH + 8)
                pygame.draw.line(layer, (*self.BEAM_COLOR, 230), start, end, 6)
                pygame.draw.line(layer, (*self.BEAM_CORE, 255), start, end, 2)
                pygame.draw.circle(layer, (*self.BEAM_CORE, 200), end, 5)    # Where it hits the wall
        surface.blit(layer, (0, 0))


class SpikeGrid:
    """The floor of the room is a grid of spike plates in 2x2-tile blocks,
    in two alternating sets (like a checkerboard of blocks). The sets take
    turns: one set's spikes shoot up and stay up for UP_TIME, then all are
    down for GAP_TIME, then the other set's go up, and so on. Raised spikes
    are solid: nobody can walk or dash through them. Running into raised
    spikes hurts (DAMAGE, knocking the player back off them), and so does
    being on them as they come up (the player can still step off). For the
    last WARN_TIME of each gap, the next set's tips poke up as a warning.

    Safe, spike-free pads sit inside every doorway and around four buttons
    near the room's corners. Pressing a button takes E (each is a
    SpikeButton, an interactable); with all four pressed the spikes sink for
    good and the trap is beaten. Pressed buttons stay pressed if the player
    leaves and comes back.
    """
    is_trap = True                  # (Trap Disarm: Player.trap_hit)

    BLOCK = 2                       # Tiles per side of each block of spikes
    UP_TIME = 1.4                   # Seconds a set of spikes stays up...
    GAP_TIME = 0.9                  # ...then all down this long before the other set rises
    WARN_TIME = 0.45                # The rising set's tips show for the end of the gap
    FIRST_GAP = 1.5                 # All down this long after the player walks in
    DAMAGE = 12
    TOUCH_REACH = 3                 # Pixels: this close to raised spikes counts as running into them
    BUTTON_TILES = [(3, 3), (21, 3), (3, 15), (21, 15)]
    PAD = 1                         # Safe tiles around each button (a 3x3 pad)
    DOOR_PAD_DEPTH = 3              # Safe tiles deep inside each doorway

    PLATE = (58, 58, 64)
    PLATE_EDGE = (34, 34, 40)
    HOLE = (20, 20, 24)
    SPIKE_LIGHT = (205, 210, 222)
    SPIKE_DARK = (120, 124, 138)
    BUTTON_UP = (200, 60, 60)
    BUTTON_DOWN = (80, 200, 110)
    BUTTON_RIM = (40, 40, 46)

    def __init__(self, room, center=None):
        self.room = room
        self.state = "idle"         # "idle", "active", then "done"
        self.phase = "gap"          # "up" or "gap"
        self.raised = None          # The set (0 or 1) that's up, or None
        self.next_set = 0           # The set that rises next
        self.timer = 0.0
        self.pressed = set()        # Button tiles pressed so far
        self.buttons = [t for t in self.BUTTON_TILES if not room.is_solid(*t)]
        self.button_objects = [SpikeButton(self, tile) for tile in self.buttons]
        self.just_beaten = False    # Set by the last press; update() reports it
        safe = set()
        for tiles in room.door_tiles.values():             # The doorways themselves
            safe.update(tiles)
        for tiles in room.approach_tiles.values():         # Doorway pads
            for col, row in tiles:
                for c, r in self._pad_around(col, row, tiles):
                    safe.add((c, r))
        for col, row in self.buttons:                       # Button pads
            for c in range(col - self.PAD, col + self.PAD + 1):
                for r in range(row - self.PAD, row + self.PAD + 1):
                    safe.add((c, r))
        # Every other walkable tile is a spike plate, in set 0 or 1
        self.spikes = {}
        for row in range(room.rows):
            for col in range(room.cols):
                if room.is_solid(col, row) or (col, row) in safe:
                    continue
                self.spikes[(col, row)] = (col // self.BLOCK + row // self.BLOCK) % 2
        self.rects = {0: [], 1: []}
        for tile, which in self.spikes.items():
            self.rects[which].append(Room.tile_rect(*tile))
        self.safe = safe
        self._images = None

    def _pad_around(self, col, row, approach):
        """A doorway approach tile and the tiles further in from it, up to
        DOOR_PAD_DEPTH deep from the wall."""
        cols = {c for c, _ in approach}
        rows = {r for _, r in approach}
        tiles = [(col, row)]
        if len(cols) == 3:          # North/south doorway: extend up/down
            inward = 1 if min(rows) < self.room.rows // 2 else -1
            edge = 1 if inward > 0 else self.room.rows - 2
            tiles += [(col, edge + inward * d) for d in range(self.DOOR_PAD_DEPTH)]
        else:                       # East/west: extend left/right
            inward = 1 if min(cols) < self.room.cols // 2 else -1
            edge = 1 if inward > 0 else self.room.cols - 2
            tiles += [(edge + inward * d, row) for d in range(self.DOOR_PAD_DEPTH)]
        return tiles

    # --- State ------------------------------------------------------------- #
    @property
    def done(self):
        return self.state == "done"

    def start(self, entry_point):
        """The player walked in: the spikes start their cycle (all down at
        first, so they can get their bearings)."""
        if self.state != "idle":
            return
        self.state = "active"
        self.phase, self.raised = "gap", None
        self.timer = self.FIRST_GAP

    def reset(self):
        """The player left: the spikes stop (all down). Buttons stay pressed."""
        if self.state != "done":
            self.state = "idle"
            self.raised = None

    @property
    def warning_set(self):
        """The set whose tips are showing (about to rise), or None."""
        if self.state == "active" and self.phase == "gap" and self.timer <= self.WARN_TIME:
            return self.next_set
        return None

    def raised_rects(self):
        return self.rects[self.raised] if self.raised is not None else []

    def blockers(self, player_rect):
        """The raised spikes, solid to the player: except any they're
        already standing on (spikes that rose under them), so they can step
        off instead of being stuck."""
        return [r for r in self.raised_rects() if not r.colliderect(player_rect)]

    def avoid_rects(self):
        """Where a reward chest mustn't appear (nowhere: once beaten, every
        spike is down for good)."""
        return []

    def interactables(self):
        return self.button_objects

    def press(self, tile):
        """A button was pressed (E). The last one beats the trap: the
        spikes sink for good."""
        if self.state != "active" or tile in self.pressed:
            return
        self.pressed.add(tile)
        Sound.play("menu_select")
        if len(self.pressed) == len(self.buttons):
            self.state, self.raised = "done", None
            self.just_beaten = True
            Sound.play("skill_unlock")

    def update(self, dt, player, projectiles=None):
        """Run the spike cycle and hurt the player on (or against) raised
        spikes. Returns True on the first frame after the last button is
        pressed (press: just_beaten)."""
        if self.just_beaten:
            self.just_beaten = False
            return True
        if self.state != "active":
            return False
        self.timer -= dt
        if self.timer <= 0:
            if self.phase == "gap":
                self.phase, self.raised = "up", self.next_set
                self.next_set = 1 - self.next_set
                self.timer += self.UP_TIME
                Sound.play("spikes_up")
            else:
                self.phase, self.raised = "gap", None
                self.timer += self.GAP_TIME
        # Raised spikes hurt whoever runs into them (touching their edge) or
        # is on them as they come up, knocking them back off
        reach = player.hitbox.inflate(2 * self.TOUCH_REACH, 2 * self.TOUCH_REACH)
        for rect in self.raised_rects():
            if rect.colliderect(reach):
                push = pygame.math.Vector2(player.hitbox.center) - rect.center
                player.take_damage(self.DAMAGE, push if push.length_squared() else None)
                break
        return False

    # --- Drawing ----------------------------------------------------------- #
    def _make_images(self):
        """One tile each: a plate with the spikes down (holes), poking up
        (the warning), and up."""
        size = Room.TILE_SIZE
        spots = [(10, 10), (30, 10), (10, 30), (30, 30)]
        images = {}
        for kind in ("down", "warn", "up"):
            tile = pygame.Surface((size, size), pygame.SRCALPHA)
            pygame.draw.rect(tile, self.PLATE, (2, 2, size - 4, size - 4), border_radius=3)
            pygame.draw.rect(tile, self.PLATE_EDGE, (2, 2, size - 4, size - 4), 2, border_radius=3)
            for x, y in spots:
                if kind == "down":
                    pygame.draw.circle(tile, self.HOLE, (x, y), 4)
                elif kind == "warn":
                    pygame.draw.circle(tile, self.HOLE, (x, y), 4)
                    pygame.draw.polygon(tile, self.SPIKE_LIGHT, [(x - 3, y + 2), (x + 3, y + 2), (x, y - 4)])
                else:
                    # A tall spike, lit on its left face
                    base, tip = y + 6, y - 12
                    pygame.draw.polygon(tile, self.SPIKE_DARK, [(x - 6, base), (x + 6, base), (x, tip)])
                    pygame.draw.polygon(tile, self.SPIKE_LIGHT, [(x - 6, base), (x, base), (x, tip)])
            images[kind] = tile
        for pressed in (False, True):
            button = pygame.Surface((size, size), pygame.SRCALPHA)
            c = (size // 2, size // 2)
            pygame.draw.circle(button, self.BUTTON_RIM, c, 15)
            color = self.BUTTON_DOWN if pressed else self.BUTTON_UP
            if pressed:
                pygame.draw.circle(button, color, c, 11)
            else:
                pygame.draw.circle(button, tuple(max(0, v - 70) for v in color), (c[0], c[1] + 2), 12)
                pygame.draw.circle(button, color, (c[0], c[1] - 2), 12)
                pygame.draw.circle(button, (255, 200, 200), (c[0] - 4, c[1] - 6), 3)
            images[("button", pressed)] = button
        return images

    def draw_ground(self, surface):
        if self._images is None:
            self._images = self._make_images()
        images = self._images
        warn = self.warning_set
        for tile, which in self.spikes.items():
            if self.raised == which:
                kind = "up"
            elif warn == which:
                kind = "warn"
            else:
                kind = "down"
            surface.blit(images[kind], Room.tile_rect(*tile))
        for tile in self.buttons:
            surface.blit(images[("button", tile in self.pressed)], Room.tile_rect(*tile))

    def draw_overhead(self, surface):
        pass



class SpikeButton:
    """One of the spike grid's buttons: press it with E (see Interact.py)."""

    INTERACT_RANGE = 55             # Pixels from its middle: from anywhere on its pad
    INTERACT_PROMPT = "Press"

    def __init__(self, trap, tile):
        self.trap = trap
        self.tile = tile
        self.rect = Room.tile_rect(*tile)

    def interact_point(self):
        return self.rect.center

    def prompt_anchor(self):
        return self.rect.centerx, self.rect.top - 2

    def can_interact(self):
        return self.trap.state == "active" and self.tile not in self.trap.pressed

    def interact(self, game):
        self.trap.press(self.tile)


class SpikeBall:
    """The Rolling Gauntlet's spiked ball (see the module docstring). Its
    room's plan (Room.rolling_gauntlet_layout: room.trap_plan) says where the
    gate, buttons and chest are. The ball runs along the middle of the
    corridor, a loop around the block. Main.py puts the chest in the
    treasure room (chest_spot), locked until the gate opens (self.chest), and
    tells this when it's opened (chest_opened). Wherever it stops (the chest
    opened, or the player gone), it never rests in front of a doorway or the
    gateway (keep_clear): it rolls on just far enough to be clear."""
    is_trap = True                  # (Trap Disarm: Player.trap_hit)

    SPEED = 280                     # Pixels/second it rolls on the first floor (Progression.trap_speed;
                                    # faster than the player walks, so the alcoves are the way out of it)
    RADIUS = 56                     # Pixels: it fills the 3-tile corridor
    HIT_RADIUS = 52                 # Pixels of it that's solid and hurts (its spikes' tips are a little past)
    BACK_REACH = 3                  # Pixels: this close to its back counts as running into it
    SPIKES = 12
    SPIKE_LENGTH = 10
    DAMAGE = 20
    BUTTON_RANGE = 55
    CLEAR_MARGIN = 14               # Pixels it stops short of (past) a doorway or the gateway, at the least

    IRON = (70, 72, 82)
    IRON_DARK = (36, 37, 44)
    IRON_LIGHT = (140, 144, 158)
    SPIKE_LIGHT = (215, 220, 232)
    SPIKE_DARK = (120, 124, 138)
    SHADOW = (0, 0, 0, 70)
    GATE_BAR = (150, 120, 70)
    GATE_DARK = (80, 60, 34)

    def __init__(self, room, center=None):
        self.room = room
        plan = room.trap_plan
        self.state = "idle"         # "idle" (player away), "active", then "done" (chest opened)
        self.placed = False         # Until the player first walks in, the ball isn't anywhere
        self.gate_open = False
        self.pressed = set()
        self.buttons = list(plan["buttons"])
        self.button_objects = [SpikeButton(self, tile) for tile in self.buttons]
        self.gate_side = plan["gate_side"]
        self.gate_rects = [Room.tile_rect(*tile) for tile in plan["gate"]]
        self.chest_spot = Room.tile_rect(*plan["treasure"]).center
        self.chest = None           # Set by Main.py
        # The loop: the corridor's middle line, clockwise from its top-left corner
        mid = Room.GAUNTLET_CORRIDOR * Room.TILE_SIZE / 2 + Room.TILE_SIZE
        w, h = room.rect.width, room.rect.height
        self.corners = [pygame.math.Vector2(mid, mid), pygame.math.Vector2(w - mid, mid),
                        pygame.math.Vector2(w - mid, h - mid), pygame.math.Vector2(mid, h - mid)]
        self.lengths = [self.corners[i].distance_to(self.corners[(i + 1) % 4]) for i in range(4)]
        self.loop = sum(self.lengths)
        self.distance = 0.0         # How far around the loop the ball is
        self.direction = random.choice((1, -1))     # Clockwise or not: for the whole floor
        self.roll = 0.0             # Degrees it has turned (for drawing)
        self.pos = self.point_at(0.0)
        self.just_opened = False
        self.pinned = None          # Where the player is held while it rolls over them
        self.settle_to = None       # Stopping on a doorway (or the gateway): how far round it rolls on to
        # Where it mustn't come to rest: in front of each doorway (the gap in the wall and the
        # floor just inside it) and the gateway's mouth (its passage, and a tile out into the corridor)
        approach = Room.approach_tiles_for(Room.GRID_COLS, Room.GRID_ROWS)
        self.keep_clear = []
        for side in room.doors:
            tiles = Room.DOOR_TILES.get(side, []) + approach.get(side, [])
            if tiles:
                self.keep_clear.append(Room.tile_rect(*tiles[0]).unionall([Room.tile_rect(*t) for t in tiles]))
        passage = Room.gauntlet_parts()[3][self.gate_side][0]
        mouth = Room.tile_rect(*passage[0]).unionall([Room.tile_rect(*t) for t in passage])
        out = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}[self.gate_side]
        self.keep_clear.append(mouth.union(mouth.move(out[0] * Room.TILE_SIZE, out[1] * Room.TILE_SIZE)))
        # (With a little room to spare: its spikes reach past its solid part)
        self.keep_clear = [rect.inflate(2 * self.CLEAR_MARGIN, 2 * self.CLEAR_MARGIN) for rect in self.keep_clear]

    # --- The loop ---------------------------------------------------------- #
    def point_at(self, distance):
        """The point `distance` pixels clockwise around the loop."""
        distance %= self.loop
        for i, length in enumerate(self.lengths):
            if distance <= length:
                return self.corners[i].lerp(self.corners[(i + 1) % 4], distance / length)
            distance -= length
        return pygame.math.Vector2(self.corners[0])

    def distance_of(self, point):
        """How far around the loop its point nearest `point` is."""
        point = pygame.math.Vector2(point)
        best, best_gap, start = 0.0, None, 0.0
        for i, length in enumerate(self.lengths):
            a, b = self.corners[i], self.corners[(i + 1) % 4]
            share = max(0.0, min(1.0, (point - a).dot(b - a) / (length * length)))
            gap = point.distance_to(a.lerp(b, share))
            if best_gap is None or gap < best_gap:
                best, best_gap = start + share * length, gap
            start += length
        return best

    @property
    def heading(self):
        """The way the ball is rolling right now (a unit vector)."""
        ahead = self.point_at(self.distance + self.direction)
        step = ahead - self.pos
        return step.normalize() if step.length_squared() else pygame.math.Vector2(1, 0)

    # --- State ------------------------------------------------------------- #
    @property
    def done(self):
        return self.state == "done"

    def start(self, entry_point):
        """The player walked in. The first time, the ball appears across the
        room from them; after that it's wherever it was left."""
        if self.state != "idle":
            return
        if not self.placed:
            self.distance = self.distance_of(entry_point) + self.loop / 2
            self.pos = self.point_at(self.distance)
            self.placed = True
        self.state = "active"

    def blocking(self, distance=None):
        """True if the ball (at `distance` round the loop: where it is, by
        default) stands in front of a doorway or the gateway."""
        point = self.pos if distance is None else self.point_at(distance)
        size = self.HIT_RADIUS * 2
        ball = pygame.Rect(0, 0, size, size)
        ball.center = (round(point.x), round(point.y))
        return ball.collidelist(self.keep_clear) != -1

    def clear_distance(self):
        """How far round the loop (the way it's rolling) it must go to stop
        clear of every doorway and the gateway: its distance now if it's
        clear already."""
        step = 4 * self.direction
        for i in range(round(self.loop / 4) + 1):
            if not self.blocking(self.distance + i * step):
                return (self.distance + i * step) % self.loop
        return self.distance

    def reset(self):
        """The player left: the ball waits where it is (and buttons stay
        pressed), but never in front of a doorway or the gateway: there, it
        rolls on just far enough to be clear of it."""
        if self.state == "active":
            self.state = "idle"
            if self.placed and self.blocking():
                self.distance = self.clear_distance()
                self.pos = self.point_at(self.distance)
        self.pinned = None

    @property
    def speed(self):
        """Pixels/second it rolls, on this floor."""
        return Progression.trap_speed(self.SPEED)

    def ball_rect(self):
        """The ball's solid square (it fills the corridor, so a square does)."""
        size = self.HIT_RADIUS * 2
        rect = pygame.Rect(0, 0, size, size)
        rect.center = (round(self.pos.x), round(self.pos.y))
        return rect

    def touching(self, box, reach=0):
        """True if the ball overlaps the rect `box` (or is within `reach`
        pixels of it)."""
        nearest = pygame.math.Vector2(max(box.left, min(self.pos.x, box.right)),
                                      max(box.top, min(self.pos.y, box.bottom)))
        return nearest.distance_to(self.pos) < self.HIT_RADIUS + reach

    def blockers(self, player_rect):
        """The shut gate, and the ball (solid, like raised spikes: unless
        it's already on the player, rolling over them)."""
        rects = [] if self.gate_open else list(self.gate_rects)
        if self.placed:
            ball = self.ball_rect()
            if not ball.colliderect(player_rect):
                rects.append(ball)
        return rects

    def avoid_rects(self):
        return list(self.gate_rects)

    def interactables(self):
        return self.button_objects

    def press(self, tile):
        """A button was pressed (E). The last one opens the gate."""
        if self.state != "active" or tile in self.pressed:
            return
        self.pressed.add(tile)
        Sound.play("menu_select")
        if len(self.pressed) == len(self.buttons):
            self.gate_open = True
            self.just_opened = True
            if self.chest is not None:
                self.chest.locked = False
            Sound.play("skill_unlock")

    def chest_opened(self, chest):
        """The treasure room's chest was opened: the ball stops for good."""
        if chest is self.chest and self.state not in ("done", "settling"):
            if self.blocking():
                # In front of a doorway or the gateway: it rolls on just clear of it first
                self.settle_to = self.clear_distance()
                self.state = "settling"
                return
            self.state = "done"
            Sound.play("impact")

    def update(self, dt, player, projectiles=None):
        """Roll the ball and hurt the player if it reaches them. (Never
        reports being beaten: the treasure room's chest is the reward.)"""
        if self.just_opened:
            self.just_opened = False
            print("Rolling Gauntlet: the gate opens.")
        if self.state == "settling":
            # Rolling on, to stop clear of the doorway (or gateway) it was on
            left = ((self.settle_to - self.distance) * self.direction) % self.loop
            step = self.speed * dt
            if left <= step:
                self.distance, self.state, self.settle_to = self.settle_to, "done", None
                Sound.play("impact")
            else:
                self.distance = (self.distance + self.direction * step) % self.loop
            self.pos = self.point_at(self.distance)
            self.roll += min(step, left) / self.RADIUS * 180 / math.pi
            return False
        if self.state != "active":
            return False
        speed = self.speed
        self.distance = (self.distance + self.direction * speed * dt) % self.loop
        self.pos = self.point_at(self.distance)
        self.roll += speed * dt / self.RADIUS * 180 / math.pi
        if self.pinned is not None:
            # Rolling over the player: they're held where it caught them
            # until it has passed (hurt just the once, as it hit)
            player.pos.update(self.pinned)
            player.apply_position()
            player.knockback.update(0, 0)
            player.dashing, player.dash_time_left = False, 0.0
            if not self.touching(player.hitbox):
                self.pinned = None
        elif self.touching(player.hitbox):
            ahead = (pygame.math.Vector2(player.hitbox.center) - self.pos).dot(self.heading) > 0
            if ahead:
                # It rolled into them: it rolls right over them
                player.take_damage(self.DAMAGE, None, through_dash=True)
                player.knockback.update(0, 0)
                self.pinned = pygame.math.Vector2(player.pos)
            else:
                self.hit_from_behind(player)
        elif self.touching(player.hitbox, self.BACK_REACH):
            # Ran (or dashed) into its back: stopped at its edge, so this
            # close counts as touching it
            if (pygame.math.Vector2(player.hitbox.center) - self.pos).dot(self.heading) <= 0:
                self.hit_from_behind(player)
        return False

    def hit_from_behind(self, player):
        """The player ran into the ball's back: hurt and knocked away from
        it, as any hit."""
        away = pygame.math.Vector2(player.hitbox.center) - self.pos
        player.take_damage(self.DAMAGE, away if away.length_squared() else -self.heading,
                           through_dash=True)

    # --- Drawing ----------------------------------------------------------- #
    def draw_ground(self, surface):
        """The buttons, the gate (its bars, or open: just the posts), and the
        ball's shadow."""
        images = (SpikeGrid._make_images(SpikeGrid.__new__(SpikeGrid))   # (Its buttons)
                  if not hasattr(self, "_images") else self._images)
        self._images = images
        for tile in self.buttons:
            surface.blit(images[("button", tile in self.pressed)], Room.tile_rect(*tile))
        across = self.gate_side in ("north", "south")      # Bars run across the passage
        for rect in self.gate_rects:
            if self.gate_open:
                for corner in (rect.topleft, rect.topright) if across else (rect.topleft, rect.bottomleft):
                    pygame.draw.circle(surface, self.GATE_DARK, corner, 4)
                continue
            if across:
                pygame.draw.rect(surface, self.GATE_DARK, (rect.x, rect.centery - 5, rect.width, 10))
                for x in range(rect.x + 6, rect.right, 10):
                    pygame.draw.line(surface, self.GATE_BAR, (x, rect.y + 4), (x, rect.bottom - 4), 4)
            else:
                pygame.draw.rect(surface, self.GATE_DARK, (rect.centerx - 5, rect.y, 10, rect.height))
                for y in range(rect.y + 6, rect.bottom, 10):
                    pygame.draw.line(surface, self.GATE_BAR, (rect.x + 4, y), (rect.right - 4, y), 4)
        if self.placed:
            size = self.RADIUS * 2 + 12
            shadow = pygame.Surface((size, size // 2), pygame.SRCALPHA)
            pygame.draw.ellipse(shadow, self.SHADOW, shadow.get_rect())
            surface.blit(shadow, shadow.get_rect(center=(round(self.pos.x), round(self.pos.y + self.RADIUS * 0.7))))

    def draw_overhead(self, surface):
        """The ball: an iron sphere ringed with spikes, turning as it rolls."""
        if not self.placed:
            return
        c = self.pos
        heading = self.heading
        angle = self.roll * self.direction
        for i in range(self.SPIKES):
            a = math.radians(angle + i * 360 / self.SPIKES)
            out = pygame.math.Vector2(math.cos(a), math.sin(a))
            side = out.rotate(90) * 7
            base, tip = c + out * (self.RADIUS - 6), c + out * (self.RADIUS + self.SPIKE_LENGTH)
            pygame.draw.polygon(surface, self.SPIKE_DARK, [base + side, base - side, tip])
            pygame.draw.polygon(surface, self.SPIKE_LIGHT, [base + side, base, tip])
        center = (round(c.x), round(c.y))
        pygame.draw.circle(surface, self.IRON_DARK, center, self.RADIUS)
        pygame.draw.circle(surface, self.IRON, center, self.RADIUS - 4)
        # Studs on its face, sliding the way it rolls (so it looks like it's turning over)
        shift = (self.roll % 60) / 60
        for i in range(-2, 3):
            for j in range(-2, 3):
                spot = pygame.math.Vector2(i * 24, j * 24) + heading * (shift * 24)
                if spot.length() < self.RADIUS - 16:
                    pygame.draw.circle(surface, self.IRON_DARK, (round(c.x + spot.x), round(c.y + spot.y)), 5)
                    pygame.draw.circle(surface, self.SPIKE_DARK, (round(c.x + spot.x - 1), round(c.y + spot.y - 1)), 3)
        pygame.draw.circle(surface, self.IRON_LIGHT, (round(c.x - self.RADIUS * 0.35), round(c.y - self.RADIUS * 0.4)),
                           round(self.RADIUS * 0.22))
        pygame.draw.circle(surface, self.IRON_DARK, center, self.RADIUS, 3)


class SpikeMaze:
    """The Spike Maze (see the module docstring). Its room's plan
    (Room.spike_maze_layout: room.trap_plan) says where its buttons are and
    each spike block's run. A block slides from one end of its run to the
    other and back, without stopping. Blocks aren't solid (they'd seal a
    corridor shut), but touching one hurts and knocks the player away. The
    blocks stop where they are when the player leaves, and carry on when they
    come back; pressed buttons stay pressed."""
    is_trap = True                  # (Trap Disarm: Player.trap_hit)

    SPEED = 115                     # Pixels/second a block slides on the first floor (Progression.trap_speed)
    DAMAGE = 14
    SIZE = 34                       # Pixels: a block's square, hurting to touch (its spikes reach a little past)
    SPIKE = 7                       # Pixels each spike reaches out past the block
    IRON = (78, 80, 92)
    IRON_DARK = (38, 39, 47)
    IRON_LIGHT = (150, 154, 168)
    SPIKE_LIGHT = (215, 220, 232)
    SPIKE_DARK = (120, 124, 138)
    GROOVE = (0, 0, 0, 70)

    def __init__(self, room, center=None):
        self.room = room
        plan = room.trap_plan
        self.state = "idle"         # "idle" (player away), "active", then "done"
        self.pressed = set()
        self.buttons = list(plan["buttons"])
        self.button_objects = [SpikeButton(self, tile) for tile in self.buttons]
        self.just_beaten = False
        self.blocks = []
        for run in plan["runs"]:
            a = pygame.math.Vector2(Room.tile_rect(*run[0]).center)
            b = pygame.math.Vector2(Room.tile_rect(*run[-1]).center)
            length = a.distance_to(b)
            # Starting anywhere along it, either way
            self.blocks.append({"a": a, "b": b, "length": length, "at": random.uniform(0, length),
                                "dir": random.choice((1, -1))})
        self._images = None

    @property
    def done(self):
        return self.state == "done"

    def start(self, entry_point):
        if self.state == "idle":
            self.state = "active"

    def reset(self):
        """The player left: the blocks stop where they are."""
        if self.state == "active":
            self.state = "idle"

    @staticmethod
    def block_point(block):
        return block["a"].lerp(block["b"], block["at"] / block["length"]) if block["length"] else block["a"]

    def block_rect(self, block):
        point = self.block_point(block)
        rect = pygame.Rect(0, 0, self.SIZE, self.SIZE)
        rect.center = (round(point.x), round(point.y))
        return rect

    def blockers(self, player_rect):
        return []

    def avoid_rects(self):
        return []

    def hazard_zones(self):
        """Where the blocks are (allies keep clear of them)."""
        if self.done:
            return []
        return [("rect", self.block_rect(b).inflate(8, 8)) for b in self.blocks]

    def interactables(self):
        return self.button_objects

    def press(self, tile):
        """A button was pressed (E). The last one stops the blocks for good."""
        if self.state != "active" or tile in self.pressed:
            return
        self.pressed.add(tile)
        Sound.play("menu_select")
        if len(self.pressed) == len(self.buttons):
            self.state = "done"
            self.just_beaten = True
            Sound.play("skill_unlock")
            Sound.play("spikes_up")

    def update(self, dt, player, projectiles=None):
        """Slide the blocks; one touching the player hurts them. Returns
        True on the frame the last button's pressed (the chest appears)."""
        if self.just_beaten:
            self.just_beaten = False
            return True
        if self.state != "active":
            return False
        step = Progression.trap_speed(self.SPEED) * dt
        for block in self.blocks:
            block["at"] += block["dir"] * step
            if block["at"] >= block["length"]:
                block["at"], block["dir"] = block["length"], -1
            elif block["at"] <= 0:
                block["at"], block["dir"] = 0.0, 1
        for block in self.blocks:
            rect = self.block_rect(block)
            if rect.colliderect(player.hitbox):
                push = pygame.math.Vector2(player.hitbox.center) - rect.center
                if push.length_squared() < 1:
                    push = (block["b"] - block["a"]) * block["dir"]
                player.take_damage(self.DAMAGE, push)
                break
        return False

    # --- Drawing ----------------------------------------------------------- #
    def draw_ground(self, surface):
        """The buttons, and a groove along each block's run."""
        if self._images is None:
            self._images = SpikeGrid._make_images(SpikeGrid.__new__(SpikeGrid))
        for block in self.blocks:
            pygame.draw.line(surface, (28, 28, 34), block["a"], block["b"], 6)
            for end in (block["a"], block["b"]):
                pygame.draw.circle(surface, (28, 28, 34), (round(end.x), round(end.y)), 5)
        for tile in self.buttons:
            surface.blit(self._images[("button", tile in self.pressed)], Room.tile_rect(*tile))

    def draw_overhead(self, surface):
        """Each block: an iron block bristling with spikes on every side
        (sunk once the trap's beaten: just the block, dulled)."""
        for block in self.blocks:
            rect = self.block_rect(block)
            if not self.done:
                for side in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    out = pygame.math.Vector2(side)
                    across = out.rotate(90)
                    edge = pygame.math.Vector2(rect.center) + out * (self.SIZE / 2)
                    for k in (-1, 0, 1):
                        base = edge + across * (k * 10)
                        tip = base + out * self.SPIKE
                        pygame.draw.polygon(surface, self.SPIKE_DARK, [base + across * 4, base - across * 4, tip])
                        pygame.draw.polygon(surface, self.SPIKE_LIGHT, [base + across * 4, base, tip])
            pygame.draw.rect(surface, self.IRON_DARK, rect, border_radius=4)
            inner = rect.inflate(-6, -6)
            pygame.draw.rect(surface, self.IRON if not self.done else self.IRON_DARK, inner, border_radius=3)
            if not self.done:
                pygame.draw.line(surface, self.IRON_LIGHT, inner.topleft, (inner.right - 2, inner.top), 2)
                for dx, dy in ((-7, -7), (7, -7), (-7, 7), (7, 7)):
                    pygame.draw.circle(surface, self.IRON_DARK, (rect.centerx + dx, rect.centery + dy), 3)


class EndlessCrossing:
    """The Endless Crossing (the ??? biome's trap room: Room.endless_crossing_layout):
    a crossroads with four doorways, whatever the floor joins it to (those it
    doesn't are the room's phantom_doors). While it's going, walking out of
    any doorway, the one just come in by too, brings the player straight back
    in through the opposite one (Main.loop_through_door). One doorway at a
    time is the way: it glitches, very slightly (draw_overhead). Taking it
    STREAK times in a row beats the trap; any other doorway starts the count
    over. Beaten: a chest appears, and the doorways lead where they should
    (the phantom ones are walled up: Main.seal_phantom_doors)."""

    loops = True
    STREAK = 5
    GLITCH_STEP_MS = 95             # Its glitch changes this often...
    GLITCH_CHANCE = 0.4             # ...showing at all this share of the time

    def __init__(self, room, center):
        self.room = room
        self.center = center
        self.state = "idle"         # "idle", "active" or "done"
        self.correct = None         # The doorway that's the way, now
        self.streak = 0
        self.beaten_now = False

    @property
    def done(self):
        return self.state == "done"

    def blockers(self, player_rect):
        return []

    def avoid_rects(self):
        return []

    def interactables(self):
        return []

    def start(self, entry_point):
        if self.state == "idle":
            self.state = "active"
            self.streak = 0
            self.pick()

    def reset(self):
        if self.state != "done":
            self.state = "idle"
            self.streak = 0

    def pick(self):
        self.correct = random.choice(Room.SIDES)

    def loop_through(self, side):
        """The player's walked out of the doorway on `side`: count it (the
        right one, or back to nothing), and pick the next. Returns the
        doorway they come back in by (the opposite one)."""
        if side == self.correct:
            self.streak += 1
            print(f"(The crossing shifts: {self.streak}/{self.STREAK}.)")
        else:
            self.streak = 0
        if self.streak >= self.STREAK:
            self.state, self.correct, self.beaten_now = "done", None, True
        else:
            self.pick()
        return Room.OPPOSITE[side]

    def update(self, dt, player, projectiles):
        if self.beaten_now:
            self.beaten_now = False
            return True
        return False

    def draw_ground(self, surface):
        pass

    def draw_overhead(self, surface):
        """The right doorway's glitch: now and then a thin, faint bar or two
        of color across its dark opening."""
        if self.state != "active" or self.correct not in self.room.door_rects:
            return
        step = pygame.time.get_ticks() // self.GLITCH_STEP_MS
        rng = random.Random(step * 31 + Room.SIDES.index(self.correct))
        if rng.random() > self.GLITCH_CHANCE:
            return
        door = self.room.door_rects[self.correct]
        across = door.width >= door.height
        for _ in range(rng.randint(1, 2)):
            length = rng.randint(4, 14)
            bar = pygame.Surface((length, 1) if across else (1, length), pygame.SRCALPHA)
            bar.fill((*rng.choice(Room.GLITCH_COLORS), rng.randint(90, 170)))
            x = door.x + rng.randrange(max(1, door.width - (length if across else 1)))
            y = door.y + rng.randrange(max(1, door.height - (1 if across else length)))
            surface.blit(bar, (x, y))


class TeslaTower:
    """The Storm Spire's trap: a great electrical tower in the middle of the
    room (it blocks walking). It charges up (WARMUP), then for DURATION
    seconds (a ring round its base empties as the time runs out):

        cone   -- a warning cone (CONE_ARC degrees across) runs from the
                  tower out to the walls (stopping at walls, so pillars give
                  cover), circling the room (CONE_SPEED). Every so often
                  (SWEEP_TIME) it stops, charges for CHARGE_TIME (filling in,
                  flickering), and detonates: anyone in it is hurt
                  (BLAST_DAMAGE) and Electrified. Then it circles on, the
                  same way round.
        strikes -- the tower pulses now and then (STRIKE_GAP), sending a bolt
                  of lightning out to a wall in a random direction: shown for
                  STRIKE_WARN first as a faint flickering line, then the bolt
                  (STRIKE_DAMAGE, and Electrified, to anyone it passes
                  through).

    It starts with the cone pointing straight away from the player. Dashing
    passes through both, as through any attack."""

    is_trap = True                  # (Trap Disarm: Player.trap_hit)
    SIZE = 64                       # Pixels across the tower's base (it blocks walking)
    WARMUP = 1.5                    # Seconds it charges before it starts (at least: the charge sound plays out)
    DURATION = 22.0                 # Seconds it runs before shutting down
    # The cone
    CONE_ARC = 40                   # Degrees across
    CONE_SPEED = 55                 # Degrees a second it circles at
    SWEEP_TIME = (2.2, 3.6)         # Seconds it circles between blasts (random)
    CHARGE_TIME = 0.9               # Seconds it holds still, charging, before the blast
    BLAST_FLASH = 0.3               # Seconds the blast's flash lasts
    BLAST_DAMAGE = 18
    # The lightning strikes
    STRIKE_GAP = (0.6, 1.3)         # Seconds between strikes (random)
    STRIKE_WARN = 0.4               # Seconds a strike's line flickers before the bolt
    STRIKE_FLASH = 0.2              # Seconds the bolt shows
    STRIKE_DAMAGE = 10
    STRIKE_WIDTH = 12               # Pixels across a bolt that hurt
    STRIKE_SOUND_EVERY = 2          # Only every this-many strikes makes a sound
    STEP = 4                        # Pixels per step when tracing out to a wall
    # Colors
    CONE_COLOR = (255, 220, 70)
    BLAST_COLOR = (255, 250, 200)
    BOLT_COLOR = (255, 235, 120)
    BOLT_CORE = (255, 255, 255)
    METAL = (78, 82, 96)
    METAL_DARK = (36, 38, 48)
    METAL_LIGHT = (140, 146, 162)
    COPPER = (196, 120, 64)
    COPPER_DARK = (120, 70, 36)
    ORB = (150, 220, 255)
    RING_COLOR = (255, 200, 90)     # The countdown ring
    OFF_COLOR = (60, 62, 70)

    def __init__(self, room, center):
        self.room = room
        self.center = pygame.math.Vector2(center)
        self.hitbox = pygame.Rect(0, 0, self.SIZE, self.SIZE)
        self.hitbox.center = (round(center[0]), round(center[1]))
        self.state = "idle"         # "idle", "warmup", "active", then "done"
        self.timer = 0.0
        self.time = 0.0             # (For flicker and pulsing)
        self.angle = 0.0            # Degrees: where the cone's middle points
        self.spin = 1               # 1 or -1: which way it circles
        self.phase = "sweep"        # The cone: "sweep", "charge" (stopped) or "blast"
        self.phase_timer = 0.0
        self.blast_flash = 0.0
        self.strike_timer = 0.0
        self.strikes = []           # [direction, seconds in, struck?, bolt points]
        self.strikes_made = 0
        self.pulse = 0.0            # Seconds since the tower last pulsed (a strike)
        self.player_in_front = True     # (The player's feet below its base: it's drawn under them)

    @property
    def done(self):
        return self.state == "done"

    def blockers(self, player_rect):
        return [self.hitbox]

    def avoid_rects(self):
        return [self.hitbox]

    def interactables(self):
        return []

    def start(self, entry_point):
        """The player walked in at `entry_point`: the cone starts pointing
        straight away from them, and the tower charges up."""
        if self.state != "idle":
            return
        toward = pygame.math.Vector2(entry_point) - self.center
        entry_angle = pygame.math.Vector2(1, 0).angle_to(toward) if toward.length_squared() else 0.0
        self.angle = entry_angle + 180
        self.spin = random.choice((1, -1))
        self.state = "warmup"
        self.timer = max(self.WARMUP, Sound.length("laser_charge"))
        self.strikes = []
        Sound.play("laser_charge")

    def reset(self):
        """The player left mid-way: stop, ready to start over (unless it
        was already beaten)."""
        if self.state == "warmup":
            Sound.stop("laser_charge")
        if self.state != "done":
            self.state = "idle"
            self.timer = 0.0
            self.strikes = []
            self.blast_flash = 0.0

    # --- Geometry ---------------------------------------------------------- #
    def wall_point(self, direction):
        """Where a line out from the tower's edge along `direction` meets
        the first wall."""
        point = self.center + direction * (self.SIZE / 2)
        limit = self.room.rect
        while limit.collidepoint(point):
            col, row = int(point.x) // Room.TILE_SIZE, int(point.y) // Room.TILE_SIZE
            if self.room.is_wall(col, row):
                break
            point += direction * self.STEP
        return point

    def cone_points(self):
        """The cone as a polygon: the tower's middle, then points out at the
        walls across its arc."""
        steps = max(2, self.CONE_ARC // 4 + 1)
        points = [pygame.math.Vector2(self.center)]
        for i in range(steps):
            angle = self.angle - self.CONE_ARC / 2 + self.CONE_ARC * i / (steps - 1)
            points.append(self.wall_point(pygame.math.Vector2(1, 0).rotate(angle)))
        return points

    def hazard_zones(self):
        """Its cone and its strikes' lines (for allies to keep out of:
        Allies.in_zone)."""
        if self.state != "active":
            return []
        zones = [("poly", self.cone_points())]
        for direction, _, struck, _ in self.strikes:
            if not struck:
                start = self.center + direction * (self.SIZE / 2)
                zones.append(("line", start, self.wall_point(direction), self.STRIKE_WIDTH))
        return zones

    def in_cone(self, rect):
        """True if any of `rect` (the player's hitbox) is inside the cone,
        short of the wall it reaches in that direction."""
        for point in (rect.center, rect.topleft, rect.topright, rect.bottomleft, rect.bottomright):
            offset = pygame.math.Vector2(point) - self.center
            if offset.length_squared() < 1:
                return True
            off = abs((pygame.math.Vector2(1, 0).rotate(self.angle).angle_to(offset) + 180) % 360 - 180)
            if off > self.CONE_ARC / 2:
                continue
            reach = self.wall_point(offset.normalize()).distance_to(self.center)
            if offset.length() <= reach:
                return True
        return False

    @staticmethod
    def bolt_points(start, end, rng=random):
        """A jagged bolt from `start` to `end`: kinks every ~22 pixels,
        thrown a little to either side."""
        span = end - start
        length = span.length()
        if length < 1:
            return [tuple(start), tuple(end)]
        side = span.rotate(90) / length
        count = max(2, round(length / 22))
        points = [tuple(start)]
        for i in range(1, count):
            p = start + span * (i / count) + side * rng.uniform(-9, 9)
            points.append((p.x, p.y))
        points.append(tuple(end))
        return points

    # --- Running ----------------------------------------------------------- #
    def update(self, dt, player, projectiles=None):
        """Circle (or charge, or blast) the cone, make and land the strikes,
        count down. Returns True on the frame the trap is beaten."""
        self.time += dt
        self.pulse += dt
        self.blast_flash = max(0.0, self.blast_flash - dt)
        self.player_in_front = player.hitbox.bottom > self.center.y
        if self.state in ("idle", "done"):
            return False
        self.timer -= dt
        if self.state == "warmup":
            if self.timer <= 0:
                self.state, self.timer = "active", self.DURATION
                self.phase, self.phase_timer = "sweep", random.uniform(*self.SWEEP_TIME)
                self.strike_timer = random.uniform(*self.STRIKE_GAP)
                Sound.play("lightning")
            return False
        self.update_cone(dt, player)
        self.update_strikes(dt, player)
        if self.timer <= 0:
            self.state = "done"
            self.strikes = []
            return True
        return False

    def update_cone(self, dt, player):
        self.phase_timer -= dt
        if self.phase == "sweep":
            self.angle += self.spin * self.CONE_SPEED * dt
            if self.phase_timer <= 0:
                self.phase, self.phase_timer = "charge", self.CHARGE_TIME
                Sound.play("laser_charge")
        elif self.phase == "charge" and self.phase_timer <= 0:
            self.blast(player)
            self.phase, self.phase_timer = "blast", self.BLAST_FLASH
        elif self.phase == "blast" and self.phase_timer <= 0:
            self.phase, self.phase_timer = "sweep", random.uniform(*self.SWEEP_TIME)

    def blast(self, player):
        """The cone detonates: anyone in it is hurt and Electrified."""
        Sound.stop("laser_charge")
        Sound.play("lightning")
        Sound.play("impact")
        self.blast_flash = self.BLAST_FLASH
        self.pulse = 0.0
        if self.in_cone(player.hitbox):
            push = pygame.math.Vector2(player.hitbox.center) - self.center
            if player.take_damage(self.BLAST_DAMAGE, push if push.length_squared() else None):
                player.apply_status("electrified")

    def update_strikes(self, dt, player):
        self.strike_timer -= dt
        if self.strike_timer <= 0:
            self.strike_timer = random.uniform(*self.STRIKE_GAP)
            direction = pygame.math.Vector2(1, 0).rotate(random.uniform(0, 360))
            self.strikes.append([direction, 0.0, False, None])
        hit_area = player.hitbox.inflate(self.STRIKE_WIDTH, self.STRIKE_WIDTH)
        for strike in self.strikes:
            strike[1] += dt
            if not strike[2] and strike[1] >= self.STRIKE_WARN:
                strike[2] = True
                start, end = self.center + strike[0] * (self.SIZE / 2), self.wall_point(strike[0])
                strike[3] = (start, end)
                self.pulse = 0.0
                self.strikes_made += 1
                if self.strikes_made % self.STRIKE_SOUND_EVERY == 0:
                    Sound.play("lightning")
                if hit_area.clipline(start, end):
                    push = strike[0].rotate(90)
                    if push.dot(pygame.math.Vector2(player.hitbox.center) - start) < 0:
                        push = -push        # Away from the bolt, on their side of it
                    if player.take_damage(self.STRIKE_DAMAGE, push):
                        player.apply_status("electrified")
        self.strikes = [s for s in self.strikes if s[1] < self.STRIKE_WARN + self.STRIKE_FLASH]

    # --- Drawing ----------------------------------------------------------- #
    def draw_ground(self, surface):
        """The cone on the floor (circling, charging or flashing), the
        tower's base, and the countdown ring round it."""
        if self.state == "active":
            self.draw_cone(surface)
        c = (round(self.center.x), round(self.center.y))
        radius = self.SIZE // 2
        # An octagonal steel base with four copper feet
        for i in range(4):
            foot = self.center + pygame.math.Vector2(radius - 2, 0).rotate(45 + 90 * i)
            pygame.draw.circle(surface, self.COPPER_DARK, (round(foot.x), round(foot.y) + 2), 7)
            pygame.draw.circle(surface, self.COPPER, (round(foot.x), round(foot.y)), 6)
        octagon = [tuple(self.center + pygame.math.Vector2(radius, 0).rotate(22.5 + 45 * i)) for i in range(8)]
        shade = [(x, y + 4) for x, y in octagon]
        pygame.draw.polygon(surface, self.METAL_DARK, shade)
        pygame.draw.polygon(surface, self.METAL, octagon)
        pygame.draw.polygon(surface, self.METAL_LIGHT, octagon, 2)
        if self.state == "active":
            share = max(0.0, self.timer) / self.DURATION
            ring = pygame.Rect(0, 0, self.SIZE + 16, self.SIZE + 16)
            ring.center = c
            if share > 0.005:
                start = math.pi / 2
                pygame.draw.arc(surface, self.RING_COLOR, ring, start, start + 2 * math.pi * share, 4)
        if self.player_in_front:
            self.draw_tower(surface)

    def draw_cone(self, surface):
        points = self.cone_points()
        left = math.floor(min(p.x for p in points)) - 4
        top = math.floor(min(p.y for p in points)) - 4
        box = pygame.Rect(left, top, math.ceil(max(p.x for p in points)) - left + 8,
                          math.ceil(max(p.y for p in points)) - top + 8)
        layer = pygame.Surface(box.size, pygame.SRCALPHA)
        local = [(p.x - box.left, p.y - box.top) for p in points]
        color = self.CONE_COLOR
        if self.phase == "blast":
            alpha = round(220 * self.phase_timer / self.BLAST_FLASH)
            pygame.draw.polygon(layer, (*self.BLAST_COLOR, alpha), local)
        elif self.phase == "charge":
            share = 1 - self.phase_timer / self.CHARGE_TIME
            flicker = 0.5 + 0.5 * math.sin(self.time * (20 + 30 * share))
            pygame.draw.polygon(layer, (*color, round(50 + 90 * share + 30 * flicker)), local)
            pygame.draw.polygon(layer, (*color, 240), local, 3)
        else:
            pygame.draw.polygon(layer, (*color, 40), local)
            pygame.draw.polygon(layer, (*color, 170), local, 2)
        surface.blit(layer, box)

    def orb_point(self):
        """The glowing orb on top of the tower (pixels)."""
        return pygame.math.Vector2(self.center.x, self.center.y - 92)

    def draw_overhead(self, surface):
        """The tower (over the player when they're behind it: it's tall),
        crackling arcs round its orb, and the strikes: a faint flickering
        line, then the bolt."""
        if not self.player_in_front:
            self.draw_tower(surface)
        if self.state != "active":
            return
        c = self.center
        orb = self.orb_point()
        # Little arcs crackling between the orb and the coils
        if int(self.time * 12) % 3 == 0:
            for _ in range(2):
                end = pygame.math.Vector2(c.x + random.uniform(-14, 14), c.y - random.uniform(20, 70))
                pygame.draw.lines(surface, self.BOLT_COLOR, False, self.bolt_points(orb, end), 1)
        self.draw_strikes(surface, orb)

    def draw_tower(self, surface):
        """The column: a tapering steel lattice with copper coils, and the
        orb on top, dark when off, pulsing with each strike and the cone's
        charge."""
        on = self.state in ("warmup", "active")
        c = self.center
        orb = self.orb_point()
        # The column: a tapering lattice of steel with copper coils round it
        base_w, top_w = 34, 12
        column = [(c.x - base_w / 2, c.y - 2), (c.x + base_w / 2, c.y - 2),
                  (orb.x + top_w / 2, orb.y + 10), (orb.x - top_w / 2, orb.y + 10)]
        pygame.draw.polygon(surface, self.METAL_DARK, column)
        pygame.draw.polygon(surface, self.METAL_LIGHT, column, 2)
        for i in range(1, 8):                           # The lattice's cross braces
            y = c.y - 2 - (c.y - 2 - (orb.y + 10)) * i / 8
            w = base_w + (top_w - base_w) * i / 8
            pygame.draw.line(surface, self.METAL, (c.x - w / 2, y), (c.x + w / 2, y), 2)
        for y, w in ((c.y - 18, 46), (c.y - 38, 38), (c.y - 58, 30), (orb.y + 16, 24)):    # Coils
            coil = pygame.Rect(0, 0, w, 9)
            coil.center = (round(c.x), round(y))
            pygame.draw.ellipse(surface, self.COPPER_DARK, coil.move(0, 1))
            pygame.draw.ellipse(surface, self.COPPER, coil, 2)
        # The orb: dark when off; pulsing brighter with each strike, and
        # with the cone's charge
        glow = 0.0
        if on:
            glow = 0.45 + 0.15 * math.sin(self.time * 6) + max(0.0, 0.5 - self.pulse) * 1.1
            if self.phase == "charge" and self.state == "active":
                glow += 0.6 * (1 - self.phase_timer / self.CHARGE_TIME)
        o = (round(orb.x), round(orb.y))
        if glow > 0:
            size = round(22 + 18 * min(1.5, glow))
            halo = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(halo, (*self.ORB, min(255, round(90 * glow))), (size, size), size)
            surface.blit(halo, halo.get_rect(center=o))
        pygame.draw.circle(surface, self.METAL_DARK, o, 14)
        pygame.draw.circle(surface, self.ORB if on else self.OFF_COLOR, o, 11)
        if on:
            pygame.draw.circle(surface, (240, 250, 255), o, 4)

    def draw_strikes(self, surface, orb):
        layer = None
        for direction, t, struck, line in self.strikes:
            if layer is None:
                layer = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
            if not struck:
                start, end = self.center + direction * (self.SIZE / 2), self.wall_point(direction)
                alpha = 60 + round(90 * (0.5 + 0.5 * math.sin(self.time * 40)))
                pygame.draw.line(layer, (*self.BOLT_COLOR, alpha), start, end, 2)
                continue
            start, end = line
            fade = max(0.0, 1 - (t - self.STRIKE_WARN) / self.STRIKE_FLASH)
            points = [orb] + self.bolt_points(start, end)[1:]
            pygame.draw.lines(layer, (*self.BOLT_COLOR, round(120 * fade)), False, points, 9)
            pygame.draw.lines(layer, (*self.BOLT_COLOR, round(240 * fade)), False, points, 4)
            pygame.draw.lines(layer, (*self.BOLT_CORE, round(255 * fade)), False, points, 2)
            pygame.draw.circle(layer, (*self.BOLT_CORE, round(220 * fade)), end, max(2, round(10 * fade)), 2)
        if layer is not None:
            surface.blit(layer, (0, 0))


TRAPS = {"laser_turret": LaserTurret, "spike_grid": SpikeGrid, "spike_ball": SpikeBall,
         "endless_crossing": EndlessCrossing, "tesla_tower": TeslaTower, "spike_maze": SpikeMaze}


def make(kind, room, center):
    """A trap of `kind` (a key of TRAPS) for `room`, centered on `center`."""
    return TRAPS[kind](room, center)
