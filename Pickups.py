"""
Pickups.py - Things lying on the floor to collect, and floating reward text.

    Coin          -- gold on the floor (dropped by an enemy, burst out of a
                     chest or a geode, ...). It pops out where it was
                     dropped, bobs on the floor, slides toward the player
                     when they're close (MAGNET_RADIUS), and is collected on
                     touch. Bigger amounts make bigger coins.
    FloatingText  -- short text ("+10 XP", "+7 gold", "LEVEL UP!") that
                     drifts upward and fades out.
    Chest         -- a chest holding a weapon, a consumable or gold, opened
                     with E (see "Chests and weapons on the floor" below).
    WeaponPickup  -- a weapon lying on the floor, taken (or swapped) with E.
    ConsumablePickup -- a potion lying on the floor, taken into the pack with E.

Usage:
    coins.add(Pickups.Coin(enemy.pos, amount))
    coins.update(dt, player)          # move / bob / magnet
    texts.add(Pickups.FloatingText("+10 XP", pos, color))
"""

import math
import os
import random

import pygame

import Assets

# --- Coins ------------------------------------------------------------------ #
COIN_SPRITE = None              # A coin sprite in assets/Sprites (e.g. "coin.png"); None: coins are drawn
COIN_COLOR = (250, 200, 60)
COIN_EDGE = (176, 122, 28)
COIN_SHINE = (255, 244, 190)
COIN_SIZES = [(10, 7), (25, 9), (10**9, 11)]   # (amount up to, radius)
COIN_POP_SPEED = (60, 140)      # Pixels/second it bursts out from the enemy
COIN_FRICTION = 6               # How fast the pop slows down (its speed shrinks by e^-6 a second)
MAGNET_RADIUS = 90              # Slides to the player inside this distance
MAGNET_SPEED = 420              # Pixels/second it slides to the player at
BOB_HEIGHT = 3                  # Pixels it bobs up and down
BOB_SPEED = 4                   # Radians per second through its bob

# --- Floating text ---------------------------------------------------------- #
TEXT_RISE = 34                  # Pixels per second upward
TEXT_LIFETIME = 0.9             # Seconds it lasts (fading out over the second half)
TEXT_SIZE = 24                  # Font size

XP_TEXT_COLOR = (130, 200, 255)
GOLD_TEXT_COLOR = COIN_COLOR
LEVEL_UP_COLOR = (255, 240, 120)

_font = None
_coin_cache = {}


def _get_font():
    global _font
    if _font is None:
        _font = pygame.font.Font(None, TEXT_SIZE)
    return _font


def coin_image(radius):
    """A gold coin: the COIN_SPRITE scaled to fit, or a drawn one."""
    if radius not in _coin_cache:
        size = radius * 2 + 2
        image = None
        if COIN_SPRITE and os.path.exists(Assets.sprite(COIN_SPRITE)):
            image = pygame.transform.scale(
                pygame.image.load(Assets.sprite(COIN_SPRITE)), (size, size))
        if image is None:
            image = pygame.Surface((size, size), pygame.SRCALPHA)
            c = (radius + 1, radius + 1)
            pygame.draw.circle(image, COIN_EDGE, c, radius)
            pygame.draw.circle(image, COIN_COLOR, c, radius - 2)
            pygame.draw.circle(image, COIN_EDGE, c, max(1, radius - 5), width=1)
            pygame.draw.circle(image, COIN_SHINE,
                               (c[0] - radius // 3, c[1] - radius // 3),
                               max(1, radius // 4))
        _coin_cache[radius] = image
    return _coin_cache[radius]


class Coin(pygame.sprite.Sprite):
    """`amount` gold on the floor at `pos`, popping out in a random
    direction (kept out of `walls`)."""

    def __init__(self, pos, amount, walls=(), rng=random):
        super().__init__()
        self.amount = amount
        radius = next(r for limit, r in COIN_SIZES if amount <= limit)
        self.base_image = coin_image(radius)
        self.image = self.base_image
        self.pos = pygame.math.Vector2(pos)
        self.walls = walls
        self.hitbox = pygame.Rect(0, 0, radius * 2, radius * 2)
        self.hitbox.center = pos
        self.rect = self.image.get_rect(center=pos)
        # Burst out in a random direction, then settle.
        self.velocity = pygame.math.Vector2(1, 0).rotate(rng.uniform(0, 360)) \
            * rng.uniform(*COIN_POP_SPEED)
        self.bob = rng.uniform(0, math.tau)

    def update(self, dt, target=None):
        """Bob, and slide toward `target` (the player) within MAGNET_RADIUS,
        else let the pop slow down."""
        self.bob += BOB_SPEED * dt
        if target is not None and self.pos.distance_to(target.pos) < MAGNET_RADIUS:
            pull = target.pos - self.pos
            if pull.length_squared() > 1:
                self.velocity = pull.normalize() * MAGNET_SPEED
        else:
            self.velocity *= math.exp(-COIN_FRICTION * dt)

        step = self.velocity * dt
        moved = self.hitbox.move(round(step.x), round(step.y))
        if moved.collidelist(self.walls) == -1:     # Don't pop into walls
            self.pos += step
        else:
            self.velocity.update(0, 0)
        self.hitbox.center = (round(self.pos.x), round(self.pos.y))
        bob = round(math.sin(self.bob) * BOB_HEIGHT)
        self.rect = self.image.get_rect(center=(self.hitbox.centerx,
                                                self.hitbox.centery + bob))


class FloatingText(pygame.sprite.Sprite):
    """`text` in `color` at `pos`, rising and fading out over `lifetime`
    seconds, then gone."""

    def __init__(self, text, pos, color, lifetime=TEXT_LIFETIME):
        super().__init__()
        self.color = color
        self.pos = pygame.math.Vector2(pos)
        self.lifetime = lifetime
        self.set_text(text)

    def set_text(self, text):
        """Change what it says (e.g. a running gold total) and start its
        rise-and-fade over, from where it is now."""
        font = _get_font()
        # Dark outline so it reads on any floor
        body = font.render(text, True, self.color)
        outline = font.render(text, True, (15, 15, 20))
        self.base = pygame.Surface((body.get_width() + 2, body.get_height() + 2),
                                   pygame.SRCALPHA)
        for dx, dy in ((0, 1), (2, 1), (1, 0), (1, 2)):
            self.base.blit(outline, (dx, dy))
        self.base.blit(body, (1, 1))
        self.image = self.base.copy()
        self.rect = self.image.get_rect(center=(round(self.pos.x), round(self.pos.y)))
        self.age = 0.0

    def update(self, dt, *_):
        self.age += dt
        if self.age >= self.lifetime:
            self.kill()
            return
        self.pos.y -= TEXT_RISE * dt
        self.rect = self.image.get_rect(center=(round(self.pos.x), round(self.pos.y)))
        fade = 1 - max(0.0, (self.age - self.lifetime * 0.5) / (self.lifetime * 0.5))
        self.image = self.base.copy()
        self.image.set_alpha(round(255 * fade))


# --------------------------------------------------------------------------- #
# Chests and weapons on the floor
# --------------------------------------------------------------------------- #
# Both are interactables (see Interact.py): the player walks up and presses E.
CHEST_SIZE = (40, 30)           # Pixels: the chest's body (it blocks walking)
CHEST_WOOD = (126, 82, 46)
CHEST_WOOD_DARK = (84, 52, 28)
CHEST_TRIM = (214, 172, 70)
CHEST_INSIDE = (30, 18, 12)
CHEST_RANGE = 70                # Pixels from its middle the player can open it from
CHEST_POP_TIME = 0.35           # The weapon inside hops up out of it and lands back
                                # on top of it, over this long...
CHEST_POP_HEIGHT = 26           # ...this high
CHEST_APPEAR_TIME = 0.35        # A chest that appears (a cleared room's reward) grows in over this
CHEST_SHADOW = 50               # Pixels across the shadow on the floor under it (Main.render_world)
CHEST_GOLD_COINS = 5            # Gold in a chest bursts out as this many coins
WEAPON_RANGE = 55               # Pixels from a weapon the player can take it from
WEAPON_ICON_SIZE = 32
WEAPON_GLOW = (255, 240, 190)


def chest_image(opened):
    """A wooden chest with gold trim, its lid shut or thrown open."""
    w, h = CHEST_SIZE
    lid = 12
    surface = pygame.Surface((w, h + lid), pygame.SRCALPHA)
    body = pygame.Rect(0, lid + 4, w, h - 4)
    if opened:
        # Lid tipped back above, the dark inside showing
        pygame.draw.rect(surface, CHEST_WOOD_DARK, (2, 0, w - 4, lid + 2), border_radius=3)
        pygame.draw.rect(surface, CHEST_TRIM, (2, 0, w - 4, lid + 2), 2, border_radius=3)
        pygame.draw.rect(surface, CHEST_INSIDE, (3, lid + 1, w - 6, 8))
    else:
        top = pygame.Rect(0, lid - 2, w, 10)
        pygame.draw.rect(surface, CHEST_WOOD, top, border_top_left_radius=6,
                         border_top_right_radius=6)
        pygame.draw.rect(surface, CHEST_TRIM, top, 2, border_top_left_radius=6,
                         border_top_right_radius=6)
    pygame.draw.rect(surface, CHEST_WOOD, body)
    for y in range(body.top + 6, body.bottom, 7):          # Planks
        pygame.draw.line(surface, CHEST_WOOD_DARK, (body.left + 2, y), (body.right - 3, y))
    pygame.draw.rect(surface, CHEST_TRIM, body, 2)
    for x in (body.left + 7, body.right - 9):               # Bands
        pygame.draw.rect(surface, CHEST_TRIM, (x, body.top, 3, body.height))
    if not opened:                                          # Lock
        lock = pygame.Rect(0, 0, 8, 9)
        lock.midtop = (body.centerx, body.top - 3)
        pygame.draw.rect(surface, CHEST_TRIM, lock, border_radius=2)
        pygame.draw.rect(surface, CHEST_INSIDE, (lock.centerx - 1, lock.top + 3, 2, 3))
    return surface


class Chest(pygame.sprite.Sprite):
    """A chest on the floor holding a weapon, a consumable or gold. E opens
    it (Main.open_chest): a weapon (or consumable) hops up and lands right on
    top of it as a WeaponPickup (ConsumablePickup); gold bursts out as coins. The chest stays, open and empty.
    It blocks walking like a wall. With `appear`, it grows in from nothing
    (a reward for clearing a room)."""

    INTERACT_RANGE = CHEST_RANGE
    INTERACT_PROMPT = "Open"
    solid = True

    def __init__(self, pos, weapon=None, gold=0, appear=False, consumable=None):
        super().__init__()
        self.weapon = weapon            # A Weapons.Weapon inside, or None...
        self.consumable = consumable    # ...or a Consumables.Consumable...
        self.locked = False             # Can't be opened while True (e.g. behind a shut gate)
        self.gold = gold                # ...or this much gold (0 once opened)
        self.opened = False
        self.grow = 0.0 if appear else CHEST_APPEAR_TIME
        self.hitbox = pygame.Rect((0, 0), CHEST_SIZE)
        self.hitbox.center = (round(pos[0]), round(pos[1]))
        self._set_image()

    def _set_image(self):
        self.full_image = chest_image(self.opened)
        self._scale()

    def _scale(self):
        """While appearing, the chest pops up from its base, overshooting a
        little before settling."""
        t = min(1.0, self.grow / CHEST_APPEAR_TIME)
        scale = max(0.05, t * (1 + 0.3 * math.sin(t * math.pi)))
        self.image = (self.full_image if t >= 1
                      else pygame.transform.smoothscale_by(self.full_image, scale))
        self.rect = self.image.get_rect(midbottom=self.hitbox.midbottom)

    def interact_point(self):
        return self.hitbox.center

    @property
    def FOOT_SHADOW(self):
        """Its shadow's width: growing in with it as it appears."""
        t = min(1.0, self.grow / CHEST_APPEAR_TIME)
        return round(CHEST_SHADOW * max(0.0, t * (1 + 0.3 * math.sin(t * math.pi))))

    def prompt_anchor(self):
        return self.rect.centerx, self.rect.top - 4

    def can_interact(self):
        return not self.opened and not self.locked and self.grow >= CHEST_APPEAR_TIME

    def interact(self, game):
        return game.open_chest(self)

    def take_gold(self, walls=()):
        """The gold inside, as coins bursting out of its front (an empty
        list if there's no gold; `walls` keep them from popping into walls).
        Main.open_chest takes it after open()."""
        gold, self.gold = self.gold, 0
        if gold <= 0:
            return []
        count = min(CHEST_GOLD_COINS, gold)
        amounts = [gold // count + (1 if i < gold % count else 0) for i in range(count)]
        mouth = (self.hitbox.centerx, self.hitbox.bottom + 12)
        return [Coin(mouth, amount, walls) for amount in amounts]

    def open(self):
        """Throw the lid open. Returns the WeaponPickup or ConsumablePickup
        that hops out (or None if it was empty, or held gold)."""
        self.opened = True
        self._set_image()
        weapon, self.weapon = self.weapon, None
        consumable, self.consumable = self.consumable, None
        if consumable is not None:
            return ConsumablePickup(self.hitbox.center, consumable, hop_from=self.hitbox.center)
        if weapon is None:
            return None
        return WeaponPickup(self.hitbox.center, weapon, hop_from=self.hitbox.center)

    def update(self, dt, *_):
        if self.grow < CHEST_APPEAR_TIME:
            self.grow = min(CHEST_APPEAR_TIME, self.grow + dt)
            self._scale()


class WeaponPickup(pygame.sprite.Sprite):
    """A weapon lying on the floor, bobbing over a soft glow. E takes it,
    swapping it with the weapon in hand, which is left here instead (see
    Main.swap_weapon)."""

    INTERACT_RANGE = WEAPON_RANGE
    solid = False

    def __init__(self, pos, weapon, hop_from=None):
        super().__init__()
        self.pos = pygame.math.Vector2(pos)
        self.hop_from = pygame.math.Vector2(hop_from) if hop_from is not None else None
        self.hop = 0.0 if hop_from is not None else CHEST_POP_TIME
        self.bob = 0.0
        self.set_weapon(weapon)

    @property
    def hitbox(self):
        """The patch of floor it lies on (not solid: only so things placed
        later, like a reward chest, keep clear of it)."""
        box = pygame.Rect(0, 0, WEAPON_ICON_SIZE, WEAPON_ICON_SIZE)
        box.center = (round(self.pos.x), round(self.pos.y))
        return box

    @property
    def INTERACT_PROMPT(self):
        return f"Take {self.weapon.name}"       # (Into the empty slot, or swapped for the one in hand)

    @property
    def INTERACT_HIGHLIGHT(self):
        return self.weapon.name, self.weapon.rarity.color      # (Its name in its rarity's color)

    @property
    def INTERACT_DETAIL(self):
        return self.weapon.description

    def set_weapon(self, weapon):
        self.weapon = weapon
        icon = weapon.icon(WEAPON_ICON_SIZE)
        size = WEAPON_ICON_SIZE + 16
        self.base_image = pygame.Surface((size, size), pygame.SRCALPHA)
        for radius, alpha in ((size // 2, 30), (size // 2 - 6, 45)):
            pygame.draw.circle(self.base_image, (*WEAPON_GLOW, alpha), (size // 2, size // 2), radius)
        self.base_image.blit(icon, icon.get_rect(center=(size // 2, size // 2)))
        self.image = self.base_image
        self._place()

    def interact_point(self):
        return self.pos

    def prompt_anchor(self):
        return self.rect.centerx, self.rect.top - 2

    def can_interact(self):
        return self.hop >= CHEST_POP_TIME          # Not while still hopping out

    def interact(self, game):
        return game.swap_weapon(self)

    def update(self, dt, *_):
        self.hop = min(CHEST_POP_TIME, self.hop + dt)
        self.bob += BOB_SPEED * dt
        self._place()

    def _place(self):
        """Put its image where it is now: partway along its hop out of a
        chest, else at `pos`, bobbing."""
        where = pygame.math.Vector2(self.pos)
        if self.hop_from is not None and self.hop < CHEST_POP_TIME:
            t = self.hop / CHEST_POP_TIME
            where = self.hop_from.lerp(self.pos, t)
            where.y -= CHEST_POP_HEIGHT * 4 * t * (1 - t)       # Arc up and down
        bob = round(math.sin(self.bob) * BOB_HEIGHT)
        self.rect = self.image.get_rect(center=(round(where.x), round(where.y) + bob))


class ConsumablePickup(WeaponPickup):
    """A consumable (a potion) lying on the floor, out of a chest: bobbing
    over a soft glow like a weapon. E puts it in the player's pack (see
    Main.take_consumable), unless they already carry as many as they can."""

    def __init__(self, pos, consumable, hop_from=None):
        self.consumable = consumable
        super().__init__(pos, consumable, hop_from=hop_from)    # (Its .weapon is the consumable)

    @property
    def INTERACT_PROMPT(self):
        return f"Take {self.consumable.name}"

    @property
    def INTERACT_DETAIL(self):
        return self.consumable.description

    def interact(self, game):
        return game.take_consumable(self)
