"""
Weapons.py - The weapons the player can attack with. The player holds exactly
one at a time (Player.weapon); its stats decide what a left click fires.

    Old Pistol     -- the weapon every run starts with: a quick, straight
                      shot (the player's original attack).
    Spreader Staff -- found in chests. Fires slower, heavier shots that
                      travel slower but hit harder, and burst into four
                      weaker shots (diagonally out from their path) when
                      they hit a wall or an enemy.
    Sunseeker Staff -- found in chests (Legendary). Casts five small, fast
                      bullets in a fan that turn toward the nearest enemy
                      (SeekingShot; steered by Main.steer_seeking_shots),
                      each Wreathing what it hits (it takes more damage a
                      while: Enemy.apply_wreathed).
    Triune Staff   -- found in chests. Casts three orbs in a fan (left of the
                      cursor, at it, and right of it) that drift a short way
                      out, hold there for half a second, then fire off along the
                      way each was cast (HoldingOrb).
    Shotgun        -- found in chests. Fires a spread of small, weak pellets
                      that burst out very fast, quickly slow down, and fade
                      away after a moment: deadly up close, harmless at range.
    Double-Barrel Shotgun -- found in chests. Both barrels, one straight after
                      the other (a burst of two blasts): harder-hitting pellets
                      than the Shotgun's, in a wider spread, that slow and
                      fade sooner (shorter range).
    Magnum         -- found in chests. One big, fast bullet that hits hard,
                      fired slowly.
    Marksman Rifle -- found in chests. Slow, heavy, fast rounds that hit
                      harder than the Magnum's, with a high Crit Rate Mod.
    Sniper Rifle   -- found in chests. Slower still and harder-hitting, with
                      a higher Crit Rate Mod, and a laser sight: a thin line
                      from the muzzle to whatever it's aimed at
                      (Main.draw_laser_sight).
    Laser Rifle    -- found in chests. No shots: holding the button fires a
                      long, continuous laser that stops at the first wall or
                      enemy, chipping away at it with tiny, constant damage.
                      Firing builds up heat; at full heat it overheats and
                      can't fire until it has cooled right down (see Main.py's
                      update_beam; the heat bar shows under the player).
    Laser Pistol   -- found in chests (Legendary). A beam like the Laser
                      Rifle's, but shorter and weaker a tick; it ticks faster,
                      ramps up sooner, and cools and recovers from
                      overheating far more quickly.
    Mining Laser   -- found in chests. A beam like the Laser Rifle's, but
                      shorter and ticking slower, ramping up slowly; it runs
                      twice as long before overheating, and recovers from an
                      overheat more slowly.
    Longsword      -- found in chests. A melee weapon: no shots; each attack
                      is a quick slash in an arc in front of the player
                      (Slash), hurting every enemy it touches once and
                      destroying enemy bullets that can be destroyed. Held,
                      each slash swings the other way.
    Dagger         -- found in chests. Slashes like the Longsword's, but
                      smaller and closer in, nearly twice as often, each
                      hitting lighter.
    Greatsword     -- found in chests. Slashes like the Longsword, but much
                      slower: a far wider arc, further reach and a heavier
                      blade, hitting much harder.
    Master Blade   -- Unique: sold by the Old Master (his "Master's Weapon"
                      service, once a run: Main.master_service). Bigger,
                      harder-hitting slashes than the Longsword's; while the
                      player's at full health each slash also fires a beam
                      of light (sword_beam: SwordBeam) that passes through
                      enemies.
    Spear          -- found in chests. A melee weapon: each attack is a quick
                      thrust (Thrust) straight ahead, its small hitbox
                      arrow-shaped (a thin shaft, a wider head at the tip),
                      lunging the player forward a little with it.
    Rapier         -- found in chests. A thrust like the Spear's, but its arrow
                      is wider and doesn't reach as far, it hits harder, and
                      it lunges the player less far.
    Flowering Knife -- Unique: only Sakuya gives it (beaten in the Maid's
                      room). A gun (for Gun Boons and the like) that throws
                      silver knives, three at a time: each sticks in the enemy it hits
                      (StickyKnife), and once sticky["count"] (25) of them are
                      stuck in one, they all burst at once for a big hit
                      (Main.update_stuck_knives). Stuck knives fade away
                      after a few seconds.
    Knife of Knives -- Unique: the Flowering Knife, upgraded by Sakuya once
                      she's beaten a second time. Its thrown knives (rose
                      pink) fly faster, more often and hit harder, and their
                      burst is bigger.
    Shard of Nihility -- Unique: lies in the start room of the run after the
                      ??? floor's glitched double is beaten (Main.place_nihility).
                      A thrust like the Spear's that defeats anything it strikes
                      (a boss only down to its next stage: Main.nihility_strike),
                      once: the first strike that lands shatters it.
    Shortbow       -- found in chests. No auto-fire: holding the button draws
                      the bow (a charge bar under the player fills), its
                      arrow's damage rising from its least to its most over
                      its charge time; letting go looses the arrow.
    Longbow        -- found in chests. Draws the same way, slower, for more
                      damage; its arrow flies slower but has Pierce 1: it
                      passes through the first enemy it hits, stopping at
                      the next.
    Greatbow       -- found in chests (Legendary). Draws the same way, slower
                      still, for far more damage; its heavy arrows have
                      Pierce 3.

Weapons are found in chests (Pickups.Chest), and also sold by the merchant
(Shop.py) and given out by some special rooms. Opening a chest drops its
weapon on the floor (Pickups.WeaponPickup); pressing E on that swaps it with
the weapon in hand, which is left lying on the same spot (see
Main.swap_weapon).

Each weapon has a rarity (RARITIES: Common, Rare, Legendary; and Unique, for
weapons that are only ever given, never found in chests or shops), which colors
its name and makes it less likely to turn up wherever weapons are rolled
(random_weapon: chests, the merchant's stock).

Every weapon is a Weapon in WEAPONS, its icon drawn by its function in ICONS
and its rarity given in WEAPON_RARITY; CHEST_WEAPONS lists those that can be
rolled for chests and other random weapon rewards.

Usage:
    weapon = Weapons.get("old_pistol")
    for shot in weapon.make_shots(start, aim, damage_multiplier, walls, bounds):
        player_shots.add(shot)
"""

import math
import random

import pygame

import Enemy


# Beams ramp up: held on one target, each tick deals more, from BEAM_RAMP_START
# times the weapon's damage to BEAM_RAMP_MAX times it over its beam's
# "ramp_time" (then it stays there). Leaving the target for more than
# BEAM_RAMP_GRACE seconds, hitting another, or letting go starts it over.
BEAM_RAMP_START = 0.5
BEAM_RAMP_MAX = 1.5
BEAM_RAMP_GRACE = 0.3


class Weapon:
    """One kind of weapon: what it's called and how it shoots."""

    one_shot = False                # (The Shard of Nihility: its one strike defeats; Main.nihility_strike)
    laser_sight = False             # (The Sniper Rifle) A line drawn to what it's aimed at (Main.draw_laser_sight)
    # (The Master Blade) A beam fired with each slash while the player's at
    # full health (SwordBeam): {"damage", "speed", "range", "length", "width"}
    sword_beam = None

    def __init__(self, weapon_id, name, description, cooldown, speed, damage,
                 radius, color, split=None, pellets=None, beam=None, kind=None, bow=None,
                 melee=None, orbs=None, sticky=None, burst=None, crit=0.0, seeking=None):
        """
        kind     -- what sort of weapon it is: "gun" (what Gun Boons boost;
                    see Boons.py), "staff", "laser"... or None
        cooldown -- seconds between shots
        speed    -- pixels/second the shot flies at
        damage   -- per hit (before the player's damage bonuses)
        radius   -- shot size in pixels
        color    -- shot color
        split    -- None, or how the shot bursts when it hits a wall or an
                    enemy: {"speed", "damage", "radius"} for the four
                    smaller shots it bursts into
        pellets  -- None, or a spread of slowing pellets fired at once
                    instead of one shot (damage and speed are then each
                    pellet's): {"count", "spread" (degrees across),
                    "speed_jitter" (fraction either way), "drag" (how fast
                    they slow: speed falls by e^-drag each second),
                    "lifetime" (seconds before they're gone)}
        beam     -- None, or a continuous laser fired while the button is
                    held, instead of shots (damage is then per tick):
                    {"range" (pixels), "tick" (seconds between damage
                    ticks), "heat_time" (seconds of firing to overheat),
                    "cool_time" (seconds to cool from full heat when not
                    overheated), "overheat_time" (seconds to cool down from
                    an overheat before it fires again), "width" (pixels),
                    "ramp_time" (seconds on one target for its ticks to
                    ramp up from BEAM_RAMP_START to BEAM_RAMP_MAX times
                    `damage`: Main.beam_ramp_factor)}
        bow      -- None, or drawn and loosed instead of auto-firing (damage
                    is then its least, at no charge): {"max_damage" (at full
                    charge), "charge_time" (seconds to full charge), "pierce"
                    (how many enemies the arrow passes through before the
                    next one stops it: 0, none), "max_crit" (its Crit Rate
                    Mod at full charge)}; see Player.release_bow
        melee    -- None, or a slash instead of shots (damage is then the
                    slash's, cooldown the time between slashes): {"arc"
                    (degrees across), "reach" (tiles out past `inner`),
                    "inner" (pixels from the player's middle the blade's
                    sweep starts), "time" (seconds the swing takes), "blade"
                    (optional: pixels thick its blade is drawn)}; see
                    Slash and Main.try_slash. With "shape": "thrust" it's
                    a Thrust instead: {"reach" (tiles from `inner` to the
                    tip), "inner", "time", "shaft" (pixels across the
                    shaft), "head" (pixels across the head's base),
                    "head_length" (pixels), "lunge" (tiles the player is
                    carried forward)}
        seeking  -- None, or a fan of bullets that turn toward the nearest
                    enemy (damage and speed are then each bullet's): {"count",
                    "spread" (degrees across), "turn" (degrees a second they
                    turn at most), "range" (pixels they look for an enemy
                    within), "lifetime" (seconds), "wreathe" (True: what they
                    hit is Wreathed)}; see SeekingShot
        crit     -- its Crit Rate Mod: added to the player's crit rate while
                    it's in hand (Player.crit_rate_for). A bow's is at no
                    charge, rising to its bow["max_crit"] fully drawn. A
                    beam weapon never crits, whatever this is.
        orbs     -- None, or a fan of orbs that hold still before firing
                    (damage and speed are then each orb's, once it fires):
                    {"count", "spread" (degrees across), "out" (pixels they
                    drift out before holding), "out_time" (seconds that
                    takes), "hold" (seconds they hold)}; see HoldingOrb
        """
        self.id = weapon_id
        self.name = name
        self.description = description
        self.cooldown = cooldown
        self.speed = speed
        self.damage = damage
        self.radius = radius
        self.color = color
        self.split = split
        self.pellets = pellets
        self.beam = beam
        self.kind = kind
        self.bow = bow
        self.melee = melee
        self.orbs = orbs
        # Knives that stick in what they hit, bursting together (the Flowering Knife and the
        # Knife of Knives): {"count" (stuck in one enemy to burst), "burst" (the burst: this
        # many times the stuck knives' damage, together), "linger" (seconds a stuck knife
        # lasts), "blossom" (optional, True: drawn as the Knife of Knives' rose-pink knives)}
        self.sticky = sticky
        # Fired in bursts (the Double-Barrel Shotgun and both knives): {"count" (shots a pull fires), "gap" (seconds
        # between them)}; `cooldown` is then the wait after a burst before the next (what
        # faster attacks shorten; the gaps within one stay as they are: Player.try_fire)
        self.burst = burst
        self.crit = crit
        self.seeking = seeking

    def __repr__(self):
        return f"Weapon({self.id!r})"

    def make_shots(self, start, aim, damage_multiplier, walls, bounds):
        """The projectiles one pull of the trigger fires from `start` along
        `aim` (a unit vector)."""
        # Not rounded: a small bonus still counts on small hits (a 4-damage
        # pellet with Gun Boon's 10% does 4.4)
        damage = self.damage * damage_multiplier
        if self.beam is not None or self.melee is not None:
            return []                   # A beam (Main.update_beam) or a blade (Main.try_slash) isn't shots
        if self.pellets is not None:
            spec = self.pellets
            shots = []
            for i in range(spec["count"]):
                # Evenly fanned across the spread, each nudged a little
                share = i / (spec["count"] - 1) if spec["count"] > 1 else 0.5
                angle = -spec["spread"] / 2 + spec["spread"] * share
                angle += random.uniform(-1, 1) * spec["spread"] / (2 * spec["count"])
                speed = self.speed * (1 + random.uniform(-1, 1) * spec["speed_jitter"])
                shots.append(PelletShot(start, aim.rotate(angle), speed, damage, walls, bounds,
                                        drag=spec["drag"], radius=self.radius,
                                        color=self.color, lifetime=spec["lifetime"]))
            return shots
        if self.seeking is not None:
            spec = self.seeking
            shots = []
            for i in range(spec["count"]):
                share = i / (spec["count"] - 1) if spec["count"] > 1 else 0.5
                angle = -spec["spread"] / 2 + spec["spread"] * share
                shots.append(SeekingShot(start, aim.rotate(angle), self.speed, damage, walls, bounds, spec,
                                         radius=self.radius, color=self.color))
            return shots
        if self.sticky is not None:
            return [StickyKnife(start, aim, self.speed, damage, walls, bounds, self.sticky)]
        if self.orbs is not None:
            spec = self.orbs
            shots = []
            for i in range(spec["count"]):
                share = i / (spec["count"] - 1) if spec["count"] > 1 else 0.5
                angle = -spec["spread"] / 2 + spec["spread"] * share
                shots.append(HoldingOrb(start, aim.rotate(angle), self.speed, damage, walls, bounds,
                                        out=spec["out"], out_time=spec["out_time"], hold=spec["hold"],
                                        radius=self.radius, color=self.color))
            return shots
        if self.split is None:
            return [Enemy.Projectile(start, aim, self.speed, damage, walls, bounds,
                                     radius=self.radius, color=self.color)]
        split = self.split
        return [SplitShot(start, aim, self.speed, damage, walls, bounds,
                          child_speed=split["speed"],
                          child_damage=split["damage"] * damage_multiplier,
                          child_radius=split["radius"], child_color=self.color,
                          radius=self.radius, color=self.color)]

    def bow_damage(self, charge):
        """A drawn bow's arrow damage (before the player's bonuses) after
        `charge` seconds of drawing: from `damage` up to its max_damage."""
        share = min(1.0, max(0.0, charge) / self.bow["charge_time"])
        return self.damage + (self.bow["max_damage"] - self.damage) * share

    @property
    def can_crit(self):
        """False for beam weapons: they never land critical hits."""
        return self.beam is None

    def crit_mod(self, charge=None):
        """Its Crit Rate Mod (a share: 0.05 is +5%). A bow's rises with
        `charge` (seconds drawn) from `crit` to its max_crit, as its damage
        does; None: at no charge."""
        if self.bow is None or charge is None:
            return self.crit
        share = min(1.0, max(0.0, charge) / self.bow["charge_time"])
        return self.crit + (self.bow.get("max_crit", self.crit) - self.crit) * share

    def make_arrow(self, start, aim, damage, walls, bounds):
        """The arrow a drawn bow looses, dealing `damage`."""
        return ArrowShot(start, aim, self.speed, damage, walls, bounds,
                         pierce=self.bow.get("pierce", 0), radius=self.radius,
                         color=self.color)

    def icon(self, size=32):
        """A small picture of the weapon (for the floor and the side panel)."""
        key = (self.id, size)
        if key not in _icon_cache:
            surface = pygame.Surface((size, size), pygame.SRCALPHA)
            ICONS.get(self.id, _draw_unknown)(surface, size)
            _icon_cache[key] = surface
        return _icon_cache[key]


class SplitShot(Enemy.SplittingProjectile):
    """A player shot that bursts into four smaller shots (diagonally out from
    its path) when it hits a wall or an enemy. Main.py sets `last_hit` to
    the enemy it hit, so the smaller shots fly through that one instead of
    hitting it again straight away."""

    last_hit = None

    def split(self):
        ignore = {self.last_hit} if self.last_hit is not None else set()
        for angle in self.CHILD_ANGLES:
            child = Enemy.Projectile(self.pos, self.velocity.rotate(angle),
                                     self.child_speed, self.child_damage,
                                     self.walls, self.bounds,
                                     radius=self.child_radius, color=self.child_color)
            child.ignore = ignore
            child.crit_rate = getattr(self, "crit_rate", 0.0)      # (Its critical hit chance too)
            for group in self.groups():
                group.add(child)
        self.kill()


class SeekingShot(Enemy.Projectile):
    """A Sunseeker Staff bullet: flies off along its fan's angle, then turns
    (spec["turn"] degrees a second at most) toward the nearest enemy within
    spec["range"]; Main.steer_seeking_shots steers it each frame. If
    spec["wreathe"], what it hits is Wreathed (Main's player-shot hits)."""

    def __init__(self, pos, direction, speed, damage, walls, bounds, spec, radius=4, color=(255, 210, 90)):
        super().__init__(pos, direction, speed, damage, walls, bounds, radius=radius, color=color,
                         lifetime=spec.get("lifetime", 1.6))
        self.spec = spec
        self.wreathes = bool(spec.get("wreathe"))
        self.trail = []

    def steer(self, enemies, dt):
        """Turn toward the nearest enemy that can be hit, if one's in range."""
        here = self.pos
        best, best_d = None, self.spec["range"] ** 2
        for enemy in enemies:
            if not (enemy.alive() and enemy.is_alive and enemy.targetable):
                continue
            d = here.distance_squared_to(enemy.hitbox.center)
            if d < best_d:
                best, best_d = enemy, d
        if best is None:
            return
        want = pygame.math.Vector2(best.hitbox.center) - here
        if want.length_squared() < 1:
            return
        turn = (self.velocity.angle_to(want) + 180) % 360 - 180
        limit = self.spec["turn"] * dt
        self.velocity.rotate_ip(max(-limit, min(limit, turn)))

    def update(self, dt):
        self.trail.append(self.pos.copy())
        self.trail = self.trail[-5:]
        super().update(dt)

    def draw_trail(self, surface):
        """A short fading streak behind it (drawn under it: Main.draw)."""
        r = max(1, self.hitbox.width // 2)
        for i, point in enumerate(self.trail):
            share = (i + 1) / (len(self.trail) + 1)
            glow = pygame.Surface((r * 4, r * 4), pygame.SRCALPHA)
            pygame.draw.circle(glow, (255, 200, 90, round(110 * share)), (r * 2, r * 2), max(1, round(r * 1.6 * share)))
            surface.blit(glow, glow.get_rect(center=(round(point.x), round(point.y))))


class ArrowShot(Enemy.Projectile):
    """A bow's arrow: drawn as a shaft with a head and fletching along its
    flight. A piercing one (the Longbow's) passes through every enemy it
    hits (Main keeps track of which, in `pierced`, so each is hit once).
    `pierce`: how many enemies it can pass through; the one after that
    stops it."""

    LENGTH = 26

    def __init__(self, *args, pierce=0, **kwargs):
        super().__init__(*args, **kwargs)
        self.pierce = int(pierce)       # Enemies it can still pass through
        self.pierced = set()
        length = self.LENGTH
        art = pygame.Surface((length, 9), pygame.SRCALPHA)
        pygame.draw.line(art, (150, 110, 70), (3, 4), (length - 6, 4), 2)            # Shaft
        pygame.draw.polygon(art, self.color_of(kwargs), [(length - 1, 4), (length - 8, 0),
                                                        (length - 8, 8)])          # Head
        for dy in (-3, 3):                                                         # Fletching
            pygame.draw.line(art, (235, 235, 240), (0, 4 + dy), (5, 4), 2)
        angle = pygame.math.Vector2(1, 0).angle_to(self.velocity) if self.velocity.length_squared() else 0
        self.image = pygame.transform.rotate(art, -angle)
        self.rect = self.image.get_rect(center=self.hitbox.center)

    @staticmethod
    def color_of(kwargs):
        return kwargs.get("color") or (200, 200, 210)

    def hit(self):
        if self.pierce > 0:
            self.pierce -= 1            # Through this one, on to the next
        else:
            self.kill()


class Slash:
    """One swing of a melee weapon: an arc `spec["arc"]` degrees across,
    centered on `aim`, from `inner` pixels out from the player's middle to
    `reach` tiles past that. The blade sweeps across it over `time` (from
    one edge to the other: `side` +1 sweeps down the screen, -1 up), then the trail fades (FADE). While it's swinging, every
    enemy it touches is hurt once (`hit`) and enemy bullets that can be
    destroyed are (see Main.update_slashes). It follows the player."""

    FADE = 0.12                     # Seconds the trail takes to fade after the swing
    TILE = 40
    COLOR = (225, 235, 255)
    EDGE = (255, 255, 255)

    def __init__(self, center, aim, spec, damage, side=1):
        self.center = pygame.math.Vector2(center)
        self.aim = pygame.math.Vector2(aim)
        self.angle = pygame.math.Vector2(1, 0).angle_to(self.aim)
        self.arc = spec["arc"]
        self.inner = spec["inner"]
        self.outer = spec["inner"] + spec["reach"] * self.TILE
        self.swing = spec["time"]
        self.blade = spec.get("blade", 3)   # Pixels: how thick its blade and trail edge are drawn
        # `side` +1: the first slash, sweeping down the screen whichever way
        # it's aimed (left or right); -1 sweeps up. (On screen a positive
        # turn is clockwise, which is downward on the right but upward on
        # the left, hence the flip.)
        self.side = side if self.aim.x >= 0 else -side
        self.damage = damage
        self.t = 0.0
        self.hit = set()                # Enemies it's already hurt

    @property
    def active(self):
        """Still swinging (it hurts and blocks only while it is)."""
        return self.t < self.swing

    @property
    def done(self):
        return self.t >= self.swing + self.FADE

    def update(self, dt, center=None):
        self.t += dt
        if center is not None:
            self.center.update(center)

    def covers(self, point, pad=0.0):
        """True if `point` is in the arc (or within `pad` pixels of it)."""
        offset = pygame.math.Vector2(point) - self.center
        distance = offset.length()
        if distance > self.outer + pad:
            return False
        if distance <= pad + 4:
            return True                 # (Right on top of the player)
        off = abs((self.aim.angle_to(offset) + 180) % 360 - 180)
        slack = math.degrees(math.asin(min(1.0, pad / distance))) if pad else 0.0
        return off <= self.arc / 2 + slack

    def touches(self, rect):
        """True if any part of `rect` (an enemy's hitbox) is in the arc."""
        points = [rect.center, rect.topleft, rect.topright, rect.bottomleft, rect.bottomright,
                  rect.midtop, rect.midbottom, rect.midleft, rect.midright]
        if any(self.covers(p) for p in points):
            return True
        # (A big hitbox the arc's tip pokes into)
        tip = self.center + self.aim * self.outer
        return rect.collidepoint(tip) or rect.collidepoint(self.center + self.aim * (self.outer * 0.6))

    def draw(self, surface):
        """The swing's trail: a pale crescent band from where the blade
        began to where it is now, its leading edge bright; fading after."""
        share = min(1.0, self.t / self.swing)
        fade = 1.0 if self.active else max(0.0, 1 - (self.t - self.swing) / self.FADE)
        if fade <= 0:
            return
        start = self.angle - self.side * self.arc / 2
        now = start + self.side * self.arc * share
        steps = max(2, round(abs(now - start) / 3) + 1)
        angles = [start + (now - start) * i / (steps - 1) for i in range(steps)]
        size = round(self.outer * 2 + 8)
        layer = pygame.Surface((size, size), pygame.SRCALPHA)
        mid = pygame.math.Vector2(size / 2, size / 2)

        def at(angle, radius):
            point = mid + pygame.math.Vector2(radius, 0).rotate(angle)
            return (round(point.x), round(point.y))

        inner = max(self.inner, self.outer * 0.45)
        outer_pts = [at(a, self.outer) for a in angles]
        inner_pts = [at(a, inner) for a in reversed(angles)]
        if len(outer_pts) >= 2:
            pygame.draw.polygon(layer, (*self.COLOR, round(120 * fade)), outer_pts + inner_pts)
            pygame.draw.lines(layer, (*self.EDGE, round(230 * fade)), False, outer_pts, self.blade)
        # The blade itself, at the leading edge
        pygame.draw.line(layer, (*self.EDGE, round(255 * fade)), at(now, inner * 0.8), at(now, self.outer),
                         self.blade)
        surface.blit(layer, layer.get_rect(center=(round(self.center.x), round(self.center.y))))


class SwordBeam:
    """The Master Blade's beam (Weapon.sword_beam): a long blade of light
    fired straight out along `aim` from the swing, flying `speed` pixels a
    second until it's gone `range` pixels, its tip meets a wall or it leaves
    `bounds`; then it fades (FADE). It passes through enemies, hurting each
    one once, and cuts destroyable enemy bullets out of the air. It goes in
    Main.slashes with the melee weapon's swings (the same interface as a
    Slash: active, done, touches, covers, draw, hit), so its damage is a
    melee attack's (the player's damage multiplier for the blade, Prey on the
    Weak...; see Main.update_slashes)."""

    FADE = 0.15
    GLOW = (120, 200, 255)
    COLOR = (180, 230, 255)
    CORE = (250, 253, 255)

    def __init__(self, start, aim, spec, damage, walls, bounds):
        self.aim = pygame.math.Vector2(aim)
        if self.aim.length_squared() == 0:
            self.aim = pygame.math.Vector2(1, 0)
        self.aim = self.aim.normalize()
        self.tip = pygame.math.Vector2(start)
        self.speed = spec["speed"]
        self.range = spec["range"]
        self.length = spec["length"]
        self.width = spec["width"]
        self.damage = damage
        self.walls = walls
        self.bounds = bounds
        self.traveled = 0.0
        self.fading = None              # Seconds since it stopped (None: still flying)
        self.hit = set()

    @property
    def active(self):
        return self.fading is None

    @property
    def done(self):
        return self.fading is not None and self.fading >= self.FADE

    @property
    def tail(self):
        """Its back end: `length` behind the tip (never behind where it started)."""
        return self.tip - self.aim * min(self.length, self.traveled)

    def update(self, dt, center=None):
        """(`center`, the player's, is ignored: it flies on its own.)"""
        if self.fading is not None:
            self.fading += dt
            return
        step = min(self.speed * dt, self.range - self.traveled)
        self.tip += self.aim * step
        self.traveled += step
        point = (round(self.tip.x), round(self.tip.y))
        if (self.traveled >= self.range or not self.bounds.collidepoint(point)
                or any(wall.collidepoint(point) for wall in self.walls)):
            self.fading = 0.0

    def touches(self, rect):
        return bool(rect.inflate(self.width, self.width).clipline(self.tail, self.tip))

    def covers(self, point, pad=0.0):
        """True if `point` is within its width (plus `pad`) of its length."""
        p = pygame.math.Vector2(point)
        tail, tip = self.tail, self.tip
        span = tip - tail
        if span.length_squared() < 1:
            return p.distance_to(tip) <= self.width / 2 + pad
        share = max(0.0, min(1.0, (p - tail).dot(span) / span.length_squared()))
        return p.distance_to(tail + span * share) <= self.width / 2 + pad

    def draw(self, surface):
        fade = 1.0 if self.fading is None else max(0.0, 1 - self.fading / self.FADE)
        if fade <= 0 or self.traveled <= 0:
            return
        tail, tip = self.tail, self.tip
        side = self.aim.rotate(90)
        pad = self.width * 2 + 4
        left, top = min(tail.x, tip.x) - pad, min(tail.y, tip.y) - pad
        box = pygame.Rect(math.floor(left), math.floor(top),
                          math.ceil(abs(tip.x - tail.x) + 2 * pad), math.ceil(abs(tip.y - tail.y) + 2 * pad))
        layer = pygame.Surface(box.size, pygame.SRCALPHA)
        offset = pygame.math.Vector2(box.topleft)

        def blade(width, back=1.0):
            # A long diamond, widest a third of the way back from the tip
            mid = tip + (tail - tip) * 0.33
            end = tip + (tail - tip) * back
            return [tuple(tip + self.aim * width * 0.6 - offset), tuple(mid + side * width / 2 - offset),
                    tuple(end - offset), tuple(mid - side * width / 2 - offset)]
        pygame.draw.polygon(layer, (*self.GLOW, round(70 * fade)), blade(self.width * 1.9))
        pygame.draw.polygon(layer, (*self.COLOR, round(190 * fade)), blade(self.width))
        pygame.draw.polygon(layer, (*self.CORE, round(255 * fade)), blade(self.width * 0.4, 0.85))
        surface.blit(layer, box)


class Thrust:
    """One thrust of a spear (a melee weapon with "shape": "thrust"): its
    hitbox is a small arrow straight ahead along `aim`, a thin shaft from
    `inner` out to a wider head whose point is `reach` tiles further. The
    spear jabs out over `time` and the flash fades (FADE). While it's
    thrusting, every enemy it touches is hurt once and enemy bullets that
    can be destroyed are (Main.update_slashes, as for a Slash). It follows
    the player (who lunges forward with it: Main.try_slash)."""

    FADE = 0.12
    TILE = 40
    COLOR = (225, 235, 255)
    SHAFT_COLOR = (150, 105, 60)
    HEAD_COLOR = (215, 225, 240)
    SPEAR_LENGTH = 52               # Pixels of spear drawn behind its point

    def __init__(self, center, aim, spec, damage, side=1):
        self.center = pygame.math.Vector2(center)
        self.aim = pygame.math.Vector2(aim)
        self.inner = spec["inner"]
        self.outer = spec["inner"] + spec["reach"] * self.TILE
        self.swing = spec["time"]
        self.shaft = spec["shaft"]
        self.head = spec["head"]
        self.head_length = spec["head_length"]
        self.damage = damage
        self.t = 0.0
        self.hit = set()

    @property
    def active(self):
        return self.t < self.swing

    @property
    def done(self):
        return self.t >= self.swing + self.FADE

    def update(self, dt, center=None):
        self.t += dt
        if center is not None:
            self.center.update(center)

    def outline(self):
        """The hitbox's arrow, in room pixels: shaft, then head, to the point."""
        forward, across = self.aim, self.aim.rotate(90)
        base = self.outer - self.head_length
        c = self.center
        return [c + forward * self.inner + across * self.shaft / 2,
                c + forward * base + across * self.shaft / 2,
                c + forward * base + across * self.head / 2,
                c + forward * self.outer,
                c + forward * base - across * self.head / 2,
                c + forward * base - across * self.shaft / 2,
                c + forward * self.inner - across * self.shaft / 2]

    def covers(self, point, pad=0.0):
        """True if `point` is inside the arrow (or within `pad` pixels of it)."""
        point = pygame.math.Vector2(point)
        shape = self.outline()
        inside = False
        for i in range(len(shape)):
            a, b = shape[i], shape[i - 1]
            if (a.y > point.y) != (b.y > point.y):
                x = a.x + (point.y - a.y) * (b.x - a.x) / (b.y - a.y)
                if point.x < x:
                    inside = not inside
        if inside or pad <= 0:
            return inside
        for i in range(len(shape)):
            a, b = shape[i], shape[i - 1]
            ab = b - a
            share = max(0.0, min(1.0, (point - a).dot(ab) / ab.length_squared())) if ab.length_squared() else 0.0
            if point.distance_to(a + ab * share) <= pad:
                return True
        return False

    def touches(self, rect):
        """True if any part of `rect` (an enemy's hitbox) meets the arrow."""
        points = [rect.center, rect.topleft, rect.topright, rect.bottomleft, rect.bottomright,
                  rect.midtop, rect.midbottom, rect.midleft, rect.midright]
        if any(self.covers(p) for p in points):
            return True
        return any(rect.collidepoint(p) for p in self.outline())

    def draw(self, surface):
        """The spear jabbing out (fast, then held) with a pale flash of its
        arrow-shaped reach, fading after."""
        share = min(1.0, self.t / self.swing)
        fade = 1.0 if self.active else max(0.0, 1 - (self.t - self.swing) / self.FADE)
        if fade <= 0:
            return
        reach = self.inner + (self.outer - self.inner) * min(1.0, share * 1.6)
        size = round(self.outer * 2 + 16)
        layer = pygame.Surface((size, size), pygame.SRCALPHA)
        mid = pygame.math.Vector2(size / 2, size / 2)
        offset = mid - self.center
        flash = [(round(p.x + offset.x), round(p.y + offset.y)) for p in self.outline()]
        pygame.draw.polygon(layer, (*self.COLOR, round(70 * fade)), flash)
        tip = mid + self.aim * reach
        butt = mid + self.aim * (reach - self.SPEAR_LENGTH)
        base = mid + self.aim * (reach - self.head_length * 0.7)
        across = self.aim.rotate(90)
        pygame.draw.line(layer, (*self.SHAFT_COLOR, round(255 * fade)), butt, base, 4)
        head = [tip, base + across * self.head * 0.35, base - across * self.head * 0.35]
        pygame.draw.polygon(layer, (*self.HEAD_COLOR, round(255 * fade)), head)
        pygame.draw.polygon(layer, (255, 255, 255, round(255 * fade)), head, 1)
        surface.blit(layer, layer.get_rect(center=(round(self.center.x), round(self.center.y))))


class NihilityThrust(Thrust):
    """The Shard of Nihility's thrust: a Thrust in black, its reach
    flickering magenta and cyan."""

    COLOR = (170, 80, 255)
    SHAFT_COLOR = (35, 25, 45)
    HEAD_COLOR = (12, 6, 22)
    GLITCH = ((255, 40, 200), (40, 235, 255))

    def draw(self, surface):
        super().draw(surface)
        fade = 1.0 if self.active else max(0.0, 1 - (self.t - self.swing) / self.FADE)
        if fade <= 0:
            return
        for color, dx in zip(self.GLITCH, (-3, 3)):
            shape = [(round(p.x + dx + random.randint(-1, 1)), round(p.y + random.randint(-1, 1)))
                     for p in self.outline()]
            pygame.draw.polygon(surface, color, shape, 1)


class HoldingOrb(Enemy.Projectile):
    """A Triune Staff orb: drifts `out` pixels along its direction over
    `out_time` seconds (easing to a stop), holds there, pulsing, for `hold`
    seconds, then fires off the same way at full speed. It hurts what it
    touches the whole time (and is spent doing so)."""

    def __init__(self, pos, direction, speed, damage, walls, bounds, out=60, out_time=0.2,
                 hold=1.0, **kwargs):
        kwargs.setdefault("lifetime", 5.0)
        kwargs["lifetime"] += out_time + hold
        super().__init__(pos, direction, speed, damage, walls, bounds, **kwargs)
        self.fire_speed = speed
        self.direction = pygame.math.Vector2(direction).normalize()
        self.out, self.out_time, self.hold = out, out_time, hold
        self.age = 0.0
        self.velocity = pygame.math.Vector2()       # (Set each frame until it fires)
        self.base_image = self.image
        self.color = kwargs.get("color") or Enemy.BULLET_COLOR

    @property
    def held(self):
        """Still drifting out or holding (not yet fired)?"""
        return self.age < self.out_time + self.hold

    def update(self, dt):
        before = self.age
        self.age += dt
        if self.age < self.out_time:
            # Easing out: distance out = out * (1 - (1 - t)^2)
            t0, t1 = before / self.out_time, self.age / self.out_time
            gone = self.out * ((1 - t0) ** 2 - (1 - t1) ** 2)
            self.velocity = self.direction * (gone / dt if dt > 0 else 0)
        elif self.held:
            if before < self.out_time:              # (The last bit of the drift)
                t0 = before / self.out_time
                left = self.out * (1 - t0) ** 2
                self.velocity = self.direction * (left / dt if dt > 0 else 0)
            else:
                self.velocity = pygame.math.Vector2()
        else:
            self.velocity = self.direction * self.fire_speed
        super().update(dt)
        # Pulsing brighter while it holds, quickening just before it fires
        if self.held and self.age >= self.out_time:
            left = self.out_time + self.hold - self.age
            rate = 6 if left > 0.35 else 16
            glow = 0.5 + 0.5 * math.sin(self.age * rate)
            self.image = self.base_image.copy()
            ring = self.image.get_width() // 2
            pygame.draw.circle(self.image, (*self.color, round(60 + 120 * glow)), (ring, ring),
                               self.radius + 2 + round(2 * glow), 2)
        elif self.image is not self.base_image:
            self.image = self.base_image


_knife_images = {}


def knife_image(direction, blossom=False):
    """A thrown silver knife pointing along `direction` (cached by degree);
    `blossom`, the Knife of Knives' own, rose pink with a gold guard."""
    angle = round(pygame.math.Vector2(direction).angle_to((1, 0))) % 360
    key = (angle, blossom)
    if key not in _knife_images:
        glow, blade, guard = (((255, 160, 210, 100), (255, 200, 228), (230, 190, 90)) if blossom
                              else ((215, 225, 240, 80), (230, 236, 248), (255, 150, 200)))
        base = pygame.Surface((22, 9), pygame.SRCALPHA)
        pygame.draw.polygon(base, glow, [(0, 0), (22, 4), (0, 8)])                    # Glow
        pygame.draw.polygon(base, blade, [(8, 2), (21, 4), (8, 6)])                   # The blade
        pygame.draw.line(base, (255, 255, 255), (9, 3), (20, 4), 1)
        pygame.draw.rect(base, guard, (5, 1, 3, 7))                                   # Guard
        pygame.draw.rect(base, (70, 50, 85), (1, 3, 4, 3))                            # Grip
        _knife_images[key] = pygame.transform.rotate(base, angle)
    return _knife_images[key]


class StickyKnife(Enemy.Projectile):
    """A Flowering Knife's thrown knife: hitting an enemy, it sticks in it
    (stick_knife: Main.update_stuck_knives counts them, and bursts them)."""

    def __init__(self, pos, direction, speed, damage, walls, bounds, spec):
        super().__init__(pos, direction, speed, damage, walls, bounds, radius=5,
                         color=SPEAR_COLOR, lifetime=2.0)
        self.spec = spec
        self.image = knife_image(self.velocity, spec.get("blossom", False))
        self.rect = self.image.get_rect(center=self.hitbox.center)
        self.last_hit = None

    def hit(self):
        if self.last_hit is not None:
            stick_knife(self.last_hit, self)
        self.kill()


def stick_knife(enemy, knife):
    """`knife` sticks in `enemy` where it hit (kept on the enemy:
    enemy.stuck_knives, [{"offset", "heading", "age", "damage", "spec"}])."""
    if not hasattr(enemy, "stuck_knives"):
        enemy.stuck_knives = []
    heading = knife.velocity.normalize() if knife.velocity.length_squared() else pygame.math.Vector2(1, 0)
    offset = pygame.math.Vector2(knife.pos) - pygame.math.Vector2(enemy.hitbox.center)
    offset += heading * 6                       # (A little way in...)
    offset += heading.rotate(90) * random.uniform(-9, 9) + heading * random.uniform(-4, 4)   # (...scattered)
    heading = heading.rotate(random.uniform(-18, 18))
    enemy.stuck_knives.append({"offset": offset, "heading": heading, "age": 0.0,
                               "damage": knife.damage, "spec": knife.spec})


class PelletShot(Enemy.Projectile):
    """A shotgun pellet: bursts out fast, slows down quickly (`drag`: its
    speed falls by e^-drag every second) and fades out over its lifetime,
    disappearing when that runs out."""

    def __init__(self, *args, drag=4.0, **kwargs):
        super().__init__(*args, **kwargs)
        self.drag = drag
        self.full_lifetime = self.lifetime
        self.base_image = self.image

    def update(self, dt):
        self.velocity *= math.exp(-self.drag * dt)
        super().update(dt)
        # Fading over the last half of its life
        share = max(0.0, self.lifetime) / self.full_lifetime
        self.image = self.base_image.copy()
        self.image.set_alpha(round(255 * min(1.0, share * 2)))


# --------------------------------------------------------------------------- #
# The weapons
# --------------------------------------------------------------------------- #
OLD_PISTOL_COLOR = (120, 200, 255)
STAFF_COLOR = (110, 240, 190)
TRIUNE_COLOR = (255, 215, 120)
SUNSEEKER_COLOR = (255, 205, 80)
SHOTGUN_COLOR = (255, 190, 90)
DOUBLE_BARREL_COLOR = (255, 160, 80)
MAGNUM_COLOR = (255, 225, 140)
MARKSMAN_COLOR = (240, 235, 200)
SNIPER_COLOR = (255, 245, 225)
LASER_RIFLE_COLOR = (255, 110, 220)
LASER_PISTOL_COLOR = (110, 230, 255)
MINING_LASER_COLOR = (255, 170, 60)     # (A hot orange cutting beam)
SHORTBOW_COLOR = (205, 215, 225)    # (Arrowheads)
LONGSWORD_COLOR = (215, 225, 240)
SPEAR_COLOR = (215, 225, 240)
LONGBOW_COLOR = (150, 235, 160)
GREATBOW_COLOR = (255, 170, 90)

WEAPONS = {
    "old_pistol": Weapon(
        "old_pistol", "Old Pistol",
        "A worn but reliable sidearm. Quick, straight shots.",
        cooldown=0.4, speed=600, damage=8, radius=5, color=OLD_PISTOL_COLOR, kind="gun", crit=0.0),
    "spreader_staff": Weapon(
        "spreader_staff", "Spreader Staff",
        "Slow, heavy bolts that burst into four smaller shots on impact.",
        cooldown=0.6, speed=380, damage=14, radius=8, color=STAFF_COLOR, kind="staff", crit=0.0,
        split={"speed": 420, "damage": 4, "radius": 4}),
    "triune_staff": Weapon(
        "triune_staff", "Triune Staff",
        "Casts three orbs in a fan that hold for a moment, then fire forward.",
        cooldown=0.9, speed=560, damage=17, radius=7, color=TRIUNE_COLOR, kind="staff", crit=0.05,
        orbs={"count": 3, "spread": 50, "out": 72, "out_time": 0.2, "hold": 0.5}),
    "sunseeker_staff": Weapon(
        "sunseeker_staff", "Sunseeker Staff",
        "Casts five small, fast bolts of sunlight that seek out the nearest enemy. Each one "
        "Wreathes what it hits: it takes 10% more damage for 8s.",
        cooldown=0.8, speed=650, damage=6.6, radius=4, color=SUNSEEKER_COLOR, kind="staff", crit=0.05,
        seeking={"count": 5, "spread": 70, "turn": 340, "range": 520, "lifetime": 1.6, "wreathe": True}),
    "shotgun": Weapon(
        "shotgun", "Shotgun",
        "A blast of pellets that hit hard up close but slow and fade fast.",
        cooldown=0.7, speed=950, damage=4, radius=3, color=SHOTGUN_COLOR, kind="gun", crit=-0.05,
        pellets={"count": 7, "spread": 32, "speed_jitter": 0.17,
                 "drag": 3.05, "lifetime": 0.95}),
    "double_barrel": Weapon(
        "double_barrel", "Double-Barrel Shotgun",
        "Both barrels in quick succession: two wide blasts of heavy pellets. "
        "Brutal up close, but they spread wider and fade sooner than a Shotgun's.",
        cooldown=1.1, speed=950, damage=4.5, radius=3, color=DOUBLE_BARREL_COLOR, kind="gun", crit=-0.05,
        pellets={"count": 7, "spread": 50, "speed_jitter": 0.17,
                 "drag": 4.2, "lifetime": 0.7},
        burst={"count": 2, "gap": 0.12}),
    "magnum": Weapon(
        "magnum", "Magnum",
        "A heavy revolver. One big, fast bullet that hits hard, but slow to fire again.",
        cooldown=1.0, speed=1000, damage=32, radius=7, color=MAGNUM_COLOR, kind="gun", crit=0.10),
    "marksman_rifle": Weapon(
        "marksman_rifle", "Marksman Rifle",
        "A long semi-automatic rifle. Slow, heavy rounds that fly fast and hit hard.",
        cooldown=1.25, speed=1150, damage=36, radius=5, color=MARKSMAN_COLOR, kind="gun", crit=0.10),
    "sniper_rifle": Weapon(
        "sniper_rifle", "Sniper Rifle",
        "A bolt-action rifle with a laser sight. Very slow to fire, but each round hits "
        "very hard.",
        cooldown=1.7, speed=1250, damage=65, radius=6, color=SNIPER_COLOR, kind="gun", crit=0.20),
    "laser_rifle": Weapon(
        "laser_rifle", "Laser Rifle",
        "Hold to fire a continuous laser. Its damage ramps up the longer it stays on one target; "
        "overheats.",
        cooldown=0.0, speed=0, damage=4, radius=0, color=LASER_RIFLE_COLOR, kind="laser",
        beam={"range": 650, "tick": 0.1, "heat_time": 4.0, "cool_time": 2.0,
              "overheat_time": 2.0, "width": 4, "ramp_time": 2.0}),
    "mining_laser": Weapon(
        "mining_laser", "Mining Laser",
        "Hold to fire a steady cutting beam. It ramps up slowly on one target and ticks slower "
        "than a rifle's, but runs far longer before it overheats; overheated, it takes a while to recover.",
        cooldown=0.0, speed=0, damage=4, radius=0, color=MINING_LASER_COLOR, kind="laser",
        beam={"range": 550, "tick": 0.15, "heat_time": 8.0, "cool_time": 2.5,
              "overheat_time": 3.0, "width": 5, "ramp_time": 4.0}),
    "laser_pistol": Weapon(
        "laser_pistol", "Laser Pistol",
        "Hold to fire a short, thin laser. Shorter than a rifle's and it overheats "
        "fast, but it ticks quickly, ramps up to full damage almost at once and cools off quickly.",
        cooldown=0.0, speed=0, damage=3.1, radius=0, color=LASER_PISTOL_COLOR, kind="laser",
        beam={"range": 400, "tick": 0.06, "heat_time": 2.0, "cool_time": 1.2,
              "overheat_time": 1.0, "width": 3, "ramp_time": 0.75}),
    "longsword": Weapon(
        "longsword", "Longsword",
        "A melee blade: quick slashes in an arc in front of you, cutting enemy bullets "
        "out of the air. Hold to keep slashing, swinging back and forth.",
        cooldown=0.5, speed=0, damage=20, radius=0, color=LONGSWORD_COLOR, kind="sword", crit=0.05,
        melee={"arc": 80, "reach": 1.8, "inner": 14, "time": 0.12}),
    "master_blade": Weapon(
        "master_blade", "Master Blade",
        "The Old Master's own sword: bigger, harder-hitting slashes than a longsword's, "
        "cutting enemy bullets out of the air. While you're at full health, each slash also fires "
        "a beam of light from the blade that pierces enemies for heavy damage.",
        cooldown=0.55, speed=0, damage=30, radius=0, color=LONGSWORD_COLOR, kind="sword", crit=0.10,
        melee={"arc": 100, "reach": 2.3, "inner": 14, "time": 0.1, "blade": 5}),
    "dagger": Weapon(
        "dagger", "Dagger",
        "A short blade: small, quick slashes close in, nearly twice as fast as a "
        "longsword's but lighter, cutting enemy bullets out of the air. Hold to keep slashing.",
        cooldown=0.27, speed=0, damage=12, radius=0, color=LONGSWORD_COLOR, kind="sword", crit=0.10,
        melee={"arc": 60, "reach": 1.3, "inner": 12, "time": 0.08}),
    "greatsword": Weapon(
        "greatsword", "Greatsword",
        "A huge, heavy blade: slow, sweeping slashes in a wide arc that hit very hard and "
        "cut enemy bullets out of the air.",
        cooldown=1.6, speed=0, damage=50, radius=0, color=LONGSWORD_COLOR, kind="sword", crit=0.0,
        melee={"arc": 140, "reach": 2.4, "inner": 14, "time": 0.28, "blade": 7}),
    "spear": Weapon(
        "spear", "Spear",
        "A melee weapon: a quick thrust straight ahead that lunges you forward, "
        "its small point cutting enemy bullets out of the air.",
        cooldown=0.7, speed=0, damage=24, radius=0, color=SPEAR_COLOR, kind="spear", crit=0.05,
        melee={"shape": "thrust", "reach": 2.4, "inner": 14, "time": 0.14,
               "shaft": 10, "head": 26, "head_length": 22, "lunge": 1.0}),
    "rapier": Weapon(
        "rapier", "Rapier",
        "A melee weapon: a quick, broad thrust close in that lunges you forward a little, "
        "hitting harder than a spear but not reaching as far.",
        cooldown=0.6, speed=0, damage=26, radius=0, color=SPEAR_COLOR, kind="rapier", crit=0.10,
        melee={"shape": "thrust", "reach": 1.65, "inner": 14, "time": 0.12,
               "shaft": 18, "head": 36, "head_length": 18, "lunge": 0.5}),
    "flowering_knife": Weapon(
        "flowering_knife", "Flowering Knife",
        "A maid's silver knives, thrown three at a time. Each sticks in whatever it hits; "
        "with 25 stuck in one enemy, they all burst at once for a big hit.",
        cooldown=0.4, speed=820, damage=2.0, radius=5, color=SPEAR_COLOR, kind="gun", crit=0.0,
        sticky={"count": 25, "burst": 3.5, "linger": 10.0}, burst={"count": 3, "gap": 0.08}),
    "blossom_knife": Weapon(
        "blossom_knife", "Knife of Knives",
        "Sakuya's knives in full bloom: thrown three at a time, faster and harder; each sticks in whatever "
        "it hits; with 25 stuck in one enemy, they all burst at once for a huge hit.",
        cooldown=0.3, speed=920, damage=3.0, radius=5, color=SPEAR_COLOR, kind="gun", crit=0.05,
        sticky={"count": 25, "burst": 4.0, "linger": 10.0, "blossom": True}, burst={"count": 3, "gap": 0.06}),
    "shortbow": Weapon(
        "shortbow", "Shortbow",
        "Hold to draw, let go to loose. Draws quickly: 12 damage, up to 30 fully drawn.",
        cooldown=0.4, speed=700, damage=12, radius=4, color=SHORTBOW_COLOR, kind="bow",
        crit=0.10,
        bow={"max_damage": 30, "charge_time": 0.75, "pierce": 0, "max_crit": 0.20}),
    "longbow": Weapon(
        "longbow", "Longbow",
        "Hold to draw, let go to loose. Slow to draw: 18 damage, up to 58 fully drawn. "
        "Its slower arrows pierce through one enemy (Pierce 1).",
        cooldown=0.6, speed=520, damage=18, radius=5, color=LONGBOW_COLOR, kind="bow",
        crit=0.10,
        bow={"max_damage": 58, "charge_time": 1.3, "pierce": 1, "max_crit": 0.20}),
    "greatbow": Weapon(
        "greatbow", "Greatbow",
        "Hold to draw, let go to loose. Very slow to draw: 33 damage, up to 115 fully drawn. "
        "Its heavy arrows pierce through three enemies (Pierce 3).",
        cooldown=0.8, speed=480, damage=33, radius=6, color=GREATBOW_COLOR, kind="bow",
        crit=0.15,
        bow={"max_damage": 115, "charge_time": 2.0, "pierce": 3, "max_crit": 0.30}),
    "nihility": Weapon(
        "nihility", "Shard of Nihility",
        "A sliver of something that was never meant to exist. Its thrust unmakes whatever it "
        "strikes (a boss only down to its next stage), and shatters after its first strike.",
        cooldown=0.7, speed=0, damage=0, radius=0, color=(170, 80, 255), kind="shard", crit=0.0,
        melee={"shape": "thrust", "reach": 2.4, "inner": 14, "time": 0.14,
               "shaft": 10, "head": 26, "head_length": 22, "lunge": 1.0}),
}
WEAPONS["nihility"].one_shot = True
WEAPONS["sniper_rifle"].laser_sight = True
WEAPONS["master_blade"].sword_beam = {"damage": 40, "speed": 950, "range": 620, "length": 70, "width": 14}
STARTING_WEAPON = "old_pistol"
CHEST_WEAPONS = ["spreader_staff", "triune_staff", "sunseeker_staff", "shotgun", "double_barrel", "magnum", "marksman_rifle",
                 "sniper_rifle", "laser_rifle", "laser_pistol", "mining_laser", "shortbow", "longbow", "greatbow",
                 "longsword", "dagger", "spear", "rapier", "greatsword"]  # What a chest can hold


# --------------------------------------------------------------------------- #
# Rarity
# --------------------------------------------------------------------------- #
class Rarity:
    """A weapon's rarity: its name, the color its name is shown in, and its
    `weight` (how likely a weapon of it is to be rolled, against the others':
    see random_weapon)."""

    def __init__(self, rarity_id, name, color, weight):
        self.id, self.name, self.color, self.weight = rarity_id, name, color, weight


RARITIES = {
    "common": Rarity("common", "Common", (240, 240, 245), 6),
    "rare": Rarity("rare", "Rare", (190, 120, 255), 3),
    "legendary": Rarity("legendary", "Legendary", (255, 200, 70), 1),
    "unique": Rarity("unique", "Unique", (240, 60, 60), 0),     # (Never rolled: only given)
}
WEAPON_RARITY = {"old_pistol": "common",
                 "shotgun": "common",
                 "double_barrel": "common",
                 "magnum": "rare",
                 "marksman_rifle": "common",
                 "sniper_rifle": "rare",
                 "spreader_staff": "common",
                 "spear": "common",
                 "longsword": "common",
                 "dagger": "common",
                 "shortbow": "common",
                 "triune_staff": "rare",
                 "rapier": "rare",
                 "greatsword": "rare",
                 "longbow": "rare",
                 "laser_rifle": "rare",
                 "mining_laser": "common",
                 "greatbow": "legendary",
                 "sunseeker_staff": "legendary",
                 "laser_pistol": "legendary",
                 "flowering_knife": "unique",
                 "blossom_knife": "unique",
                 "nihility": "unique",
                 "master_blade": "unique"}
for _id, _weapon in WEAPONS.items():
    _weapon.rarity = RARITIES[WEAPON_RARITY.get(_id, "common")]


def rarity_color(weapon):
    """The color a weapon's name is shown in."""
    return weapon.rarity.color


def random_weapon(pool=None, rng=random, exclude=()):
    """A weapon id from `pool` (CHEST_WEAPONS by default; not those in
    `exclude`), rarer ones less likely: each is weighed by its rarity."""
    ids = [w for w in (CHEST_WEAPONS if pool is None else pool) if w not in exclude]
    return rng.choices(ids, weights=[WEAPONS[w].rarity.weight for w in ids])[0]


def get(weapon_id):
    return WEAPONS[weapon_id]


# --------------------------------------------------------------------------- #
# Icons (drawn, so no art is needed)
# --------------------------------------------------------------------------- #
_icon_cache = {}


def _draw_pistol(surface, size):
    s = size / 32
    metal, dark, grip = (150, 156, 170), (70, 74, 86), (120, 78, 48)
    # Barrel and body, pointing right, then the grip down and back
    pygame.draw.rect(surface, metal, (round(6 * s), round(10 * s), round(22 * s), round(6 * s)))
    pygame.draw.rect(surface, dark, (round(6 * s), round(10 * s), round(22 * s), round(6 * s)),
                     max(1, round(s)))
    pygame.draw.polygon(surface, grip, [(round(8 * s), round(16 * s)), (round(15 * s), round(16 * s)),
                                        (round(12 * s), round(27 * s)), (round(5 * s), round(27 * s))])
    pygame.draw.polygon(surface, dark, [(round(8 * s), round(16 * s)), (round(15 * s), round(16 * s)),
                                        (round(12 * s), round(27 * s)), (round(5 * s), round(27 * s))],
                        max(1, round(s)))
    pygame.draw.arc(surface, dark, (round(13 * s), round(14 * s), round(7 * s), round(7 * s)),
                    math.pi, 2 * math.pi, max(1, round(s)))           # Trigger guard


def _draw_staff(surface, size):
    s = size / 32
    wood, wood_dark = (150, 102, 60), (88, 58, 32)
    # A diagonal shaft, bottom-left to top-right, with a glowing orb on top
    pygame.draw.line(surface, wood_dark, (round(5 * s), round(28 * s)),
                     (round(22 * s), round(11 * s)), max(2, round(5 * s)))
    pygame.draw.line(surface, wood, (round(5 * s), round(28 * s)),
                     (round(22 * s), round(11 * s)), max(1, round(3 * s)))
    center = (round(24 * s), round(8 * s))
    pygame.draw.circle(surface, (*STAFF_COLOR, 90), center, round(7 * s))
    pygame.draw.circle(surface, STAFF_COLOR, center, round(4.5 * s))
    pygame.draw.circle(surface, (235, 255, 245), center, max(1, round(2 * s)))
    # Four little sparks: it splits
    for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        spark = (center[0] + round(7 * s) * dx, center[1] + round(7 * s) * dy)
        pygame.draw.circle(surface, STAFF_COLOR, spark, max(1, round(1.3 * s)))


def _draw_sunseeker_staff(surface, size):
    s = size / 32
    wood, wood_dark, gold = (232, 214, 170), (150, 118, 60), (255, 205, 80)
    # A pale, gold-banded shaft with a sun on top: a disc ringed with rays
    pygame.draw.line(surface, wood_dark, (round(5 * s), round(28 * s)),
                     (round(21 * s), round(12 * s)), max(2, round(5 * s)))
    pygame.draw.line(surface, wood, (round(5 * s), round(28 * s)),
                     (round(21 * s), round(12 * s)), max(1, round(3 * s)))
    for t in (0.35, 0.7):                                               # Gold bands
        x, y = 5 + 16 * t, 28 - 16 * t
        pygame.draw.circle(surface, gold, (round(x * s), round(y * s)), max(1, round(1.8 * s)))
    center = pygame.math.Vector2(23.5 * s, 8.5 * s)
    for i in range(8):                                                  # Rays
        ray = pygame.math.Vector2(0, -1).rotate(i * 45)
        pygame.draw.line(surface, gold, center + ray * 5 * s, center + ray * 8 * s, max(1, round(1.5 * s)))
    pygame.draw.circle(surface, (*gold, 90), center, round(6.5 * s))
    pygame.draw.circle(surface, gold, center, round(4 * s))
    pygame.draw.circle(surface, (255, 250, 220), center, max(1, round(2 * s)))


def _draw_triune_staff(surface, size):
    s = size / 32
    wood, wood_dark = (120, 84, 150), (66, 44, 88)
    # A diagonal shaft ending in a small fork, three golden orbs above it
    pygame.draw.line(surface, wood_dark, (round(5 * s), round(28 * s)),
                     (round(20 * s), round(13 * s)), max(2, round(5 * s)))
    pygame.draw.line(surface, wood, (round(5 * s), round(28 * s)),
                     (round(20 * s), round(13 * s)), max(1, round(3 * s)))
    for (x, y) in ((14, 7), (21, 5), (26, 12)):
        center = (round(x * s), round(y * s))
        pygame.draw.circle(surface, (*TRIUNE_COLOR, 90), center, round(5 * s))
        pygame.draw.circle(surface, TRIUNE_COLOR, center, round(3 * s))
        pygame.draw.circle(surface, (255, 248, 225), center, max(1, round(1.3 * s)))


def _draw_shotgun(surface, size):
    s = size / 32
    metal, dark, wood = (150, 156, 170), (70, 74, 86), (140, 92, 52)
    # Two long barrels along the top, a pump under them, and a wooden stock
    pygame.draw.rect(surface, metal, (round(10 * s), round(10 * s), round(20 * s), round(3 * s)))
    pygame.draw.rect(surface, metal, (round(10 * s), round(13 * s), round(20 * s), round(3 * s)))
    pygame.draw.line(surface, dark, (round(10 * s), round(13 * s)), (round(29 * s), round(13 * s)),
                     max(1, round(s)))
    pygame.draw.rect(surface, wood, (round(16 * s), round(16 * s), round(9 * s), round(3 * s)))
    stock = [(round(2 * s), round(14 * s)), (round(11 * s), round(10 * s)),
             (round(11 * s), round(18 * s)), (round(3 * s), round(22 * s))]
    pygame.draw.polygon(surface, wood, stock)
    pygame.draw.polygon(surface, dark, stock, max(1, round(s)))
    pygame.draw.rect(surface, dark, (round(10 * s), round(10 * s), round(20 * s), round(6 * s)),
                     max(1, round(s)))


def _draw_double_barrel(surface, size):
    s = size / 32
    metal, dark, wood = (120, 124, 138), (56, 58, 68), (120, 74, 40)
    # Two short, thick barrels side by side, a hinge, and a long curved wooden stock
    pygame.draw.rect(surface, metal, (round(13 * s), round(9 * s), round(16 * s), round(4 * s)))
    pygame.draw.rect(surface, metal, (round(13 * s), round(13 * s), round(16 * s), round(4 * s)))
    pygame.draw.rect(surface, dark, (round(13 * s), round(9 * s), round(16 * s), round(8 * s)),
                     max(1, round(s)))
    pygame.draw.line(surface, dark, (round(13 * s), round(13 * s)), (round(28 * s), round(13 * s)),
                     max(1, round(s)))
    for y in (11, 15):                                                      # The muzzles
        pygame.draw.circle(surface, (30, 30, 36), (round(28 * s), round(y * s)), max(1, round(1.2 * s)))
    pygame.draw.rect(surface, (170, 150, 90), (round(11 * s), round(10 * s), round(3 * s), round(7 * s)))  # Hinge
    stock = [(round(2 * s), round(17 * s)), (round(12 * s), round(10 * s)), (round(12 * s), round(17 * s)),
             (round(6 * s), round(20 * s)), (round(3 * s), round(24 * s))]
    pygame.draw.polygon(surface, wood, stock)
    pygame.draw.polygon(surface, dark, stock, max(1, round(s)))
    pygame.draw.arc(surface, dark, (round(12 * s), round(15 * s), round(6 * s), round(6 * s)),
                    math.pi, 2 * math.pi, max(1, round(s)))               # Trigger guard


def _draw_magnum(surface, size):
    s = size / 32
    metal, dark, light, grip = (175, 180, 195), (70, 74, 86), (225, 230, 240), (95, 60, 40)
    # A long barrel with a top rib, a round cylinder, a hammer and a curved grip
    pygame.draw.rect(surface, metal, (round(14 * s), round(10 * s), round(16 * s), round(4 * s)))
    pygame.draw.rect(surface, dark, (round(14 * s), round(10 * s), round(16 * s), round(4 * s)),
                     max(1, round(s)))
    pygame.draw.line(surface, light, (round(15 * s), round(10 * s)), (round(29 * s), round(10 * s)),
                     max(1, round(s)))
    pygame.draw.rect(surface, metal, (round(7 * s), round(9 * s), round(9 * s), round(8 * s)),
                     border_radius=max(1, round(2 * s)))                  # The cylinder
    pygame.draw.rect(surface, dark, (round(7 * s), round(9 * s), round(9 * s), round(8 * s)),
                     max(1, round(s)), border_radius=max(1, round(2 * s)))
    for x in (9.5, 13.5):
        pygame.draw.line(surface, dark, (round(x * s), round(10 * s)), (round(x * s), round(16 * s)),
                         max(1, round(s)))
    pygame.draw.line(surface, dark, (round(7 * s), round(9 * s)), (round(5 * s), round(7 * s)),
                     max(1, round(1.5 * s)))                              # The hammer
    handle = [(round(6 * s), round(16 * s)), (round(11 * s), round(16 * s)),
              (round(9 * s), round(27 * s)), (round(3 * s), round(27 * s)), (round(4 * s), round(20 * s))]
    pygame.draw.polygon(surface, grip, handle)
    pygame.draw.polygon(surface, dark, handle, max(1, round(s)))
    pygame.draw.arc(surface, dark, (round(11 * s), round(14 * s), round(6 * s), round(7 * s)),
                    math.pi, 2 * math.pi, max(1, round(s)))               # Trigger guard


def _draw_rifle(surface, size, scope=False):
    """A long rifle: a slim barrel, a wooden stock and grip; with `scope`, a
    scope on top and a small red laser at the muzzle (the Sniper Rifle)."""
    s = size / 32
    metal, dark, wood = (110, 116, 128), (48, 50, 60), (128, 82, 46)

    def rect(x, y, w, h, color, width=0):
        pygame.draw.rect(surface, color, (round(x * s), round(y * s), max(1, round(w * s)), max(1, round(h * s))),
                         width)
    rect(13, 13, 18 if scope else 16, 2.5, metal)                       # The barrel
    rect(13, 13, 18 if scope else 16, 2.5, dark, max(1, round(s)))
    rect(9, 12, 7, 5, metal)                                            # The receiver
    rect(9, 12, 7, 5, dark, max(1, round(s)))
    stock = [(1, 14), (10, 12), (10, 17), (5, 18), (1, 21)]
    pygame.draw.polygon(surface, wood, [(round(x * s), round(y * s)) for x, y in stock])
    pygame.draw.polygon(surface, dark, [(round(x * s), round(y * s)) for x, y in stock], max(1, round(s)))
    rect(11, 17, 3, 5, wood)                                            # The grip
    if scope:
        rect(10, 8.5, 9, 3, dark)                                       # The scope, on two mounts
        pygame.draw.circle(surface, (150, 220, 255), (round(18.5 * s), round(10 * s)), max(1, round(s)))
        rect(12, 11, 1.5, 1.5, dark)
        rect(16, 11, 1.5, 1.5, dark)
        pygame.draw.circle(surface, (255, 70, 60), (round(30 * s), round(16.5 * s)), max(1, round(s)))
    else:
        rect(19, 15.5, 2, 4, dark)                                      # A short magazine
        rect(28, 11.5, 1.5, 1.5, dark)                                  # The front sight


def _draw_laser_rifle(surface, size):
    s = size / 32
    body, dark, glow = (110, 116, 134), (52, 56, 70), LASER_RIFLE_COLOR
    # A long boxy body, a stock, an emitter at the muzzle and a glowing cell
    pygame.draw.rect(surface, body, (round(8 * s), round(11 * s), round(18 * s), round(7 * s)),
                     border_radius=max(1, round(2 * s)))
    pygame.draw.rect(surface, dark, (round(8 * s), round(11 * s), round(18 * s), round(7 * s)),
                     max(1, round(s)), border_radius=max(1, round(2 * s)))
    stock = [(round(2 * s), round(13 * s)), (round(9 * s), round(12 * s)),
             (round(9 * s), round(18 * s)), (round(3 * s), round(21 * s))]
    pygame.draw.polygon(surface, dark, stock)
    pygame.draw.rect(surface, dark, (round(26 * s), round(13 * s), round(4 * s), round(3 * s)))
    pygame.draw.circle(surface, (*glow, 110), (round(30 * s), round(14 * s)), max(2, round(3 * s)))
    pygame.draw.rect(surface, glow, (round(13 * s), round(13 * s), round(7 * s), round(3 * s)))
    pygame.draw.rect(surface, dark, (round(12 * s), round(18 * s), round(4 * s), round(6 * s)))   # Grip


def _draw_mining_laser(surface, size):
    """A chunky yellow-and-black industrial tool: a wide housing, a heavy
    lens at the front glowing orange, a fuel cell under it and a handle."""
    s = size / 32
    body, dark, stripe, glow = (214, 170, 52), (58, 50, 40), (40, 36, 30), MINING_LASER_COLOR
    pygame.draw.rect(surface, body, (round(6 * s), round(10 * s), round(17 * s), round(9 * s)),
                     border_radius=max(1, round(2 * s)))
    for x in (9, 14, 19):                                       # Hazard stripes
        pygame.draw.line(surface, stripe, (round(x * s), round(18 * s)), (round((x + 3) * s), round(11 * s)),
                         max(1, round(1.5 * s)))
    pygame.draw.rect(surface, dark, (round(6 * s), round(10 * s), round(17 * s), round(9 * s)),
                     max(1, round(s)), border_radius=max(1, round(2 * s)))
    pygame.draw.rect(surface, dark, (round(23 * s), round(11 * s), round(5 * s), round(7 * s)))   # The lens housing
    pygame.draw.circle(surface, (*glow, 110), (round(29 * s), round(14.5 * s)), max(2, round(4 * s)))
    pygame.draw.circle(surface, glow, (round(28 * s), round(14.5 * s)), max(1, round(2 * s)))
    pygame.draw.rect(surface, (90, 200, 120), (round(9 * s), round(19 * s), round(6 * s), round(4 * s)))  # Fuel cell
    pygame.draw.rect(surface, dark, (round(16 * s), round(19 * s), round(4 * s), round(7 * s)))   # Handle


def _draw_bow(surface, size, tall=False, string=(230, 225, 205)):
    """A bow (curved limb) with its string and a nocked arrow, pointing right."""
    s = size / 32
    wood, dark = (160, 110, 60), (90, 58, 30)
    top, bottom = (round(12 * s), round((2 if tall else 5) * s)), (round(12 * s), round((30 if tall else 27) * s))
    rect = pygame.Rect(0, 0, round(14 * s), bottom[1] - top[1])
    rect.midleft = (round(5 * s), (top[1] + bottom[1]) // 2)
    pygame.draw.arc(surface, dark, rect, -math.pi / 2, math.pi / 2, max(2, round(4 * s)))
    pygame.draw.arc(surface, wood, rect, -math.pi / 2, math.pi / 2, max(1, round(2.5 * s)))
    left = rect.centerx
    pygame.draw.line(surface, string, (left, rect.top + 1), (left, rect.bottom - 1), max(1, round(s)))
    mid = rect.centery
    pygame.draw.line(surface, (150, 110, 70), (left, mid), (round(29 * s), mid), max(1, round(1.5 * s)))
    pygame.draw.polygon(surface, (215, 220, 230), [(round(31 * s), mid), (round(26 * s), mid - round(3 * s)),
                                                   (round(26 * s), mid + round(3 * s))])


def _draw_greatbow(surface, size):
    """The Greatbow: a tall, dark, heavy bow with a gold-banded grip and an
    orange-headed arrow."""
    _draw_bow(surface, size, tall=True, string=(245, 220, 170))
    s = size / 32
    mid = round(16 * s)
    # A gold band round the grip (the bow's middle, its furthest point right)
    pygame.draw.rect(surface, (230, 190, 80), (round(17 * s), mid - round(3 * s), round(4 * s), round(6 * s)))
    pygame.draw.polygon(surface, GREATBOW_COLOR, [(round(31 * s), mid), (round(25 * s), mid - round(4 * s)),
                                                  (round(25 * s), mid + round(4 * s))])


def _draw_longsword(surface, size):
    """A longsword, point up and to the right: a long steel blade, a gold
    crossguard and a wrapped grip."""
    s = size / 32
    steel, edge, gold, grip = (190, 200, 215), (245, 248, 255), (225, 185, 80), (110, 70, 45)
    pygame.draw.line(surface, steel, (round(12 * s), round(20 * s)), (round(28 * s), round(4 * s)),
                     max(2, round(4 * s)))
    pygame.draw.line(surface, edge, (round(13 * s), round(18 * s)), (round(27 * s), round(4 * s)),
                     max(1, round(s)))
    pygame.draw.line(surface, gold, (round(7 * s), round(17 * s)), (round(15 * s), round(25 * s)),
                     max(2, round(3 * s)))                                   # Crossguard
    pygame.draw.line(surface, grip, (round(11 * s), round(21 * s)), (round(5 * s), round(27 * s)),
                     max(2, round(3 * s)))                                   # Grip
    pygame.draw.circle(surface, gold, (round(4 * s), round(28 * s)), max(1, round(2 * s)))   # Pommel


def _draw_dagger(surface, size):
    """A dagger, point up and to the right: a short, broad steel blade, a
    small gold guard and a dark grip."""
    s = size / 32
    steel, edge, gold, grip = (190, 200, 215), (245, 248, 255), (225, 185, 80), (80, 55, 40)
    blade = [(round(25 * s), round(7 * s)), (round(18 * s), round(12 * s)), (round(13 * s), round(19 * s)),
             (round(16 * s), round(21 * s)), (round(21 * s), round(16 * s))]
    pygame.draw.polygon(surface, steel, blade)
    pygame.draw.line(surface, edge, (round(24 * s), round(8 * s)), (round(15 * s), round(19 * s)),
                     max(1, round(s)))
    pygame.draw.line(surface, gold, (round(10 * s), round(17 * s)), (round(17 * s), round(24 * s)),
                     max(2, round(3 * s)))                                   # Guard
    pygame.draw.line(surface, grip, (round(13 * s), round(22 * s)), (round(8 * s), round(27 * s)),
                     max(2, round(3 * s)))                                   # Grip
    pygame.draw.circle(surface, gold, (round(7 * s), round(28 * s)), max(1, round(2 * s)))   # Pommel


def _draw_spear(surface, size):
    """A spear, point up and to the right: a long wooden shaft and a steel head."""
    s = size / 32
    wood, steel, edge = (150, 105, 60), (195, 205, 220), (245, 248, 255)
    pygame.draw.line(surface, wood, (round(4 * s), round(28 * s)), (round(22 * s), round(10 * s)),
                     max(2, round(2.5 * s)))
    tip, base = (round(29 * s), round(3 * s)), (round(21 * s), round(11 * s))
    head = [tip, (round(18 * s), round(10 * s)), base, (round(22 * s), round(14 * s))]
    pygame.draw.polygon(surface, steel, head)
    pygame.draw.polygon(surface, edge, head, max(1, round(s)))
    pygame.draw.line(surface, (110, 70, 40), (round(19 * s), round(15 * s)), (round(16 * s), round(12 * s)),
                     max(1, round(2 * s)))                                   # A binding


def _draw_rapier(surface, size):
    """A rapier, point up and to the right: a long, thin blade and a swept
    gold guard round the grip."""
    s = size / 32
    steel, edge, gold, grip = (200, 210, 225), (250, 252, 255), (225, 185, 80), (90, 55, 35)
    pygame.draw.line(surface, steel, (round(11 * s), round(21 * s)), (round(29 * s), round(3 * s)),
                     max(1, round(2 * s)))
    pygame.draw.line(surface, edge, (round(12 * s), round(19 * s)), (round(28 * s), round(3 * s)), 1)
    pygame.draw.arc(surface, gold, (round(5 * s), round(15 * s), round(12 * s), round(12 * s)),
                    0.2, 3.4, max(1, round(2 * s)))                          # The swept guard
    pygame.draw.line(surface, gold, (round(8 * s), round(19 * s)), (round(14 * s), round(25 * s)),
                     max(1, round(2 * s)))                                   # Crossbar
    pygame.draw.line(surface, grip, (round(10 * s), round(22 * s)), (round(5 * s), round(27 * s)),
                     max(2, round(2.5 * s)))
    pygame.draw.circle(surface, gold, (round(4 * s), round(28 * s)), max(1, round(1.8 * s)))


def _draw_flowering_knife(surface, size):
    """A short silver knife, point up and to the right, with a violet
    guard and a little pink blossom on its pommel."""
    s = size / 32
    steel, edge, dark = (210, 220, 235), (255, 255, 255), (120, 130, 150)
    violet, grip, petal = (130, 80, 170), (70, 50, 85), (255, 150, 200)
    blade = [(round(13 * s), round(17 * s)), (round(26 * s), round(5 * s)), (round(29 * s), round(3 * s)),
             (round(27 * s), round(7 * s)), (round(16 * s), round(20 * s))]
    pygame.draw.polygon(surface, steel, blade)
    pygame.draw.polygon(surface, dark, blade, max(1, round(s)))
    pygame.draw.line(surface, edge, (round(15 * s), round(17 * s)), (round(27 * s), round(5 * s)), 1)
    pygame.draw.line(surface, violet, (round(10 * s), round(16 * s)), (round(17 * s), round(23 * s)),
                     max(2, round(2.5 * s)))                                  # Guard
    pygame.draw.line(surface, grip, (round(13 * s), round(20 * s)), (round(7 * s), round(26 * s)),
                     max(2, round(3 * s)))                                    # Grip
    for dx, dy in ((0, -2), (2, 0), (0, 2), (-2, 0)):                         # The blossom
        pygame.draw.circle(surface, petal, (round((5 + dx) * s), round((28 + dy) * s)), max(1, round(1.6 * s)))
    pygame.draw.circle(surface, (255, 230, 120), (round(5 * s), round(28 * s)), max(1, round(s)))


def _draw_blossom_knife(surface, size):
    """The Flowering Knife in full bloom: a longer, rose-tinted blade, a
    gold guard, and blossoms down the grip and on the blade."""
    s = size / 32
    steel, edge, dark = (235, 215, 230), (255, 255, 255), (150, 110, 140)
    gold, grip, petal = (230, 190, 90), (90, 50, 80), (255, 130, 190)
    blade = [(round(12 * s), round(18 * s)), (round(27 * s), round(4 * s)), (round(31 * s), round(1 * s)),
             (round(28 * s), round(6 * s)), (round(15 * s), round(21 * s))]
    pygame.draw.polygon(surface, steel, blade)
    pygame.draw.polygon(surface, dark, blade, max(1, round(s)))
    pygame.draw.line(surface, edge, (round(14 * s), round(18 * s)), (round(28 * s), round(4 * s)), 1)
    pygame.draw.line(surface, gold, (round(9 * s), round(15 * s)), (round(17 * s), round(23 * s)),
                     max(2, round(2.5 * s)))                                  # Guard
    pygame.draw.line(surface, grip, (round(12 * s), round(20 * s)), (round(6 * s), round(26 * s)),
                     max(2, round(3 * s)))                                    # Grip

    def blossom(cx, cy, r):
        for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)):
            pygame.draw.circle(surface, petal, (round((cx + dx * r) * s), round((cy + dy * r) * s)),
                               max(1, round(r * 0.8 * s)))
        pygame.draw.circle(surface, (255, 230, 120), (round(cx * s), round(cy * s)), max(1, round(r * 0.5 * s)))
    blossom(5, 28, 2)
    blossom(21, 11, 1.4)                                                      # (One on the blade)
    blossom(9, 23, 1.1)


def _draw_greatsword(surface, size):
    """A greatsword, point up and to the right: a long, broad blade with a
    fuller down its middle, a wide gold crossguard and a long grip."""
    s = size / 32
    steel, edge, dark, gold, grip = (180, 190, 205), (245, 248, 255), (120, 128, 145), (225, 185, 80), (100, 62, 40)
    blade = [(round(10 * s), round(19 * s)), (round(25 * s), round(4 * s)), (round(30 * s), round(2 * s)),
             (round(28 * s), round(7 * s)), (round(13 * s), round(22 * s))]
    pygame.draw.polygon(surface, steel, blade)
    pygame.draw.polygon(surface, dark, blade, max(1, round(s)))
    pygame.draw.line(surface, edge, (round(13 * s), round(19 * s)), (round(27 * s), round(5 * s)),
                     max(1, round(s)))                                      # Fuller
    pygame.draw.line(surface, gold, (round(5 * s), round(17 * s)), (round(15 * s), round(27 * s)),
                     max(2, round(3.5 * s)))                                 # Crossguard
    pygame.draw.line(surface, grip, (round(9 * s), round(23 * s)), (round(3 * s), round(29 * s)),
                     max(2, round(3.5 * s)))                                 # Grip
    pygame.draw.circle(surface, gold, (round(2.5 * s), round(29.5 * s)), max(1, round(2.2 * s)))


def _draw_laser_pistol(surface, size):
    """The Laser Pistol: a compact body pointing right, a grip down and back,
    a glowing cyan cell and emitter."""
    s = size / 32
    body, dark, glow = (120, 126, 144), (52, 56, 70), LASER_PISTOL_COLOR
    pygame.draw.rect(surface, body, (round(7 * s), round(10 * s), round(17 * s), round(7 * s)),
                     border_radius=max(1, round(2 * s)))
    pygame.draw.rect(surface, dark, (round(7 * s), round(10 * s), round(17 * s), round(7 * s)),
                     max(1, round(s)), border_radius=max(1, round(2 * s)))
    grip = [(round(9 * s), round(17 * s)), (round(15 * s), round(17 * s)),
            (round(12 * s), round(27 * s)), (round(6 * s), round(27 * s))]
    pygame.draw.polygon(surface, dark, grip)
    pygame.draw.rect(surface, dark, (round(24 * s), round(11 * s), round(4 * s), round(4 * s)))      # Emitter
    pygame.draw.circle(surface, (*glow, 110), (round(29 * s), round(13 * s)), max(2, round(3 * s)))
    pygame.draw.rect(surface, glow, (round(12 * s), round(12 * s), round(8 * s), round(3 * s)))      # Cell


def _draw_nihility(surface, size):
    """The Shard of Nihility, point up and to the right: a jagged sliver of
    black, its edges split magenta and cyan, a thin white fracture down it."""
    s = size / 32
    shard = [(5, 29), (9, 20), (8, 17), (16, 12), (17, 8), (29, 2), (22, 13), (23, 16), (13, 22), (11, 26)]
    for color, dx, dy in (((255, 40, 200), -1.5, 0.5), ((40, 235, 255), 1.5, -0.5)):
        pygame.draw.polygon(surface, color, [(round((x + dx) * s), round((y + dy) * s)) for x, y in shard],
                            max(1, round(s)))
    points = [(round(x * s), round(y * s)) for x, y in shard]
    pygame.draw.polygon(surface, (12, 6, 22), points)
    pygame.draw.polygon(surface, (90, 60, 130), points, max(1, round(s * 0.8)))
    pygame.draw.lines(surface, (245, 240, 255), False,
                      [(round(x * s), round(y * s)) for x, y in ((8, 25), (13, 18), (18, 13), (26, 5))], 1)


def _draw_master_blade(surface, size):
    """The Master Blade, point up and to the right: a long, bright blade
    edged in pale blue light, a fuller down it, a wide gold crossguard set
    with a blue gem, and a wrapped grip."""
    s = size / 32
    steel, edge, dark, glow = (200, 214, 232), (250, 252, 255), (110, 124, 150), (120, 200, 255)
    gold, grip = (235, 195, 85), (52, 60, 120)
    blade = [(round(9 * s), round(20 * s)), (round(26 * s), round(3 * s)), (round(30 * s), round(2 * s)),
             (round(29 * s), round(6 * s)), (round(12 * s), round(23 * s))]
    pygame.draw.polygon(surface, (*glow, 90), [(x + round(s), y - round(s)) for x, y in blade], max(2, round(2 * s)))
    pygame.draw.polygon(surface, steel, blade)
    pygame.draw.polygon(surface, dark, blade, max(1, round(s)))
    pygame.draw.line(surface, edge, (round(12 * s), round(20 * s)), (round(28 * s), round(4 * s)),
                     max(1, round(s)))                                      # Fuller
    pygame.draw.line(surface, gold, (round(4 * s), round(16 * s)), (round(16 * s), round(28 * s)),
                     max(2, round(3.5 * s)))                                 # Crossguard
    pygame.draw.circle(surface, glow, (round(10 * s), round(22 * s)), max(1, round(1.8 * s)))   # Gem
    pygame.draw.line(surface, grip, (round(8 * s), round(24 * s)), (round(3 * s), round(29 * s)),
                     max(2, round(3.5 * s)))                                 # Grip
    pygame.draw.circle(surface, gold, (round(2.5 * s), round(29.5 * s)), max(1, round(2.2 * s)))


def _draw_unknown(surface, size):
    pygame.draw.circle(surface, (200, 200, 210), (size // 2, size // 2), size // 3, 2)


ICONS = {"old_pistol": _draw_pistol, "spreader_staff": _draw_staff, "triune_staff": _draw_triune_staff,
         "sunseeker_staff": _draw_sunseeker_staff,
         "shotgun": _draw_shotgun, "double_barrel": _draw_double_barrel, "magnum": _draw_magnum,
         "marksman_rifle": _draw_rifle,
         "sniper_rifle": lambda surface, size: _draw_rifle(surface, size, scope=True),
         "laser_rifle": _draw_laser_rifle, "laser_pistol": _draw_laser_pistol,
         "mining_laser": _draw_mining_laser, "shortbow": _draw_bow,
         "longbow": lambda surface, size: _draw_bow(surface, size, tall=True),
         "greatbow": lambda surface, size: _draw_greatbow(surface, size),
         "longsword": _draw_longsword, "dagger": _draw_dagger, "spear": _draw_spear, "rapier": _draw_rapier,
         "flowering_knife": _draw_flowering_knife, "blossom_knife": _draw_blossom_knife,
         "greatsword": _draw_greatsword, "nihility": _draw_nihility, "master_blade": _draw_master_blade}
