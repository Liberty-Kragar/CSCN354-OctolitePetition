"""
Consumables.py - Items the player carries a stack of and uses up with a key
(bought from the merchant, see Shop.py, or found in chests: Pickups.Chest).

    Healing Potion   -- Z: heals HEALING_POTION_AMOUNT health (up to the
                      health cap, lower while Miasmic).
    Cleansing Potion -- X: ends every bad status effect on the player at once
                      (frozen, burning, poisoned, electrified...; buffs stay),
                      via Player.clear_statuses. With none on them it isn't
                      used up.
    Haste Potion   -- C: for HASTE_TIME seconds, the player moves and attacks
                      HASTE_BONUS faster (the "haste" buff; see Player).
    Shield Potion  -- V: a shield of SHIELD_SHARE of the player's max health
                      (Player.gain_shield). Shields don't stack: only the
                      biggest counts, so it does nothing (and isn't used up)
                      if the shield they have already (e.g. Angelic Armor's)
                      is at least as big.

Each kind has its own cooldown: after using one, that kind can't be used
again for its `cooldown` seconds (the others aren't affected). Each kind
stacks up to its max_stack (Player.consumables holds the counts, and
Player.consumable_cooldowns the seconds left on each kind's cooldown).

CONSUMABLES holds every kind, each a Consumable with its key, its use
function and its icon function.

Usage:
    item = Consumables.get("healing_potion")
    used, message = Consumables.use(player, "healing_potion")   # message: floated up either way
"""

import math

import pygame

import Sound

HEALING_POTION_COOLDOWN = 30.0  # Seconds before another Healing Potion can be drunk
CLEANSING_POTION_COOLDOWN = 60.0    # Seconds before another Cleansing Potion can be drunk
HASTE_POTION_COOLDOWN = 60.0    # Seconds before another Haste Potion can be drunk
SHIELD_POTION_COOLDOWN = 300.0  # Seconds before another Shield Potion can be drunk
HEALING_POTION_AMOUNT = 50      # A Healing Potion heals this much health
HASTE_TIME = 15.0               # A Haste Potion lasts this many seconds...
HASTE_BONUS = 0.10              # ...moving and attacking this much faster
SHIELD_SHARE = 0.25             # A Shield Potion's shield: this share of max health


class Consumable:
    """One kind of consumable (see CONSUMABLES)."""

    def __init__(self, item_id, name, description, key, key_name, max_stack, use, icon,
                 cooldown):
        """
        key / key_name -- the pygame key that uses it, and how it's shown
        max_stack      -- the most the player can carry
        cooldown       -- seconds after using one before another can be used
        use            -- function(player) -> (used?, text to float up)
        icon           -- function(surface, size) drawing it
        """
        self.id = item_id
        self.name = name
        self.description = description
        self.key = key
        self.key_name = key_name
        self.max_stack = max_stack
        self.cooldown = cooldown
        self._use = use
        self._icon = icon
        self._icons = {}

    def icon(self, size=32):
        """Its icon, `size` pixels square (drawn once per size, then cached)."""
        if size not in self._icons:
            surface = pygame.Surface((size, size), pygame.SRCALPHA)
            self._icon(surface, size)
            self._icons[size] = surface
        return self._icons[size]


def _use_healing_potion(player):
    cap = getattr(player, "health_cap", player.max_health)     # (Less while Miasmic)
    if player.health >= cap:
        return False, "Already at full health"
    before = player.health
    player.health = min(cap, player.health + HEALING_POTION_AMOUNT)
    Sound.play("small_heal")
    return True, f"+{player.health - before} HP"


def _use_cleansing_potion(player):
    if not player.statuses:
        return False, "Nothing to cleanse"      # (Not used up)
    player.clear_statuses()
    Sound.play("small_heal")
    return True, "Cleansed!"


def _use_haste_potion(player):
    player.buffs["haste"] = HASTE_TIME      # (Drinking another just starts it over)
    Sound.play("dash")
    return True, "Haste!"


def shield_potion_amount(player):
    """The shield a Shield Potion gives: SHIELD_SHARE of max health."""
    return max(1, round(player.max_health * SHIELD_SHARE))


def _use_shield_potion(player):
    if not player.gain_shield(shield_potion_amount(player), "shield_potion"):
        return False, "Shield already stronger"     # (Not used up: shields don't stack)
    Sound.play("skill_unlock")
    return True, "Shielded!"


def _draw_potion(surface, size, liquid=(220, 50, 70), shine=(255, 220, 225)):
    """A potion flask (red by default: the Healing Potion's icon), drawn on
    a 32-pixel plan scaled to `size`; the other potions draw over it."""
    s = size / 32
    glass, cork = (200, 220, 235), (150, 104, 62)
    # A round flask with a neck and cork, potion inside, a shine
    body = (round(16 * s), round(20 * s))
    pygame.draw.circle(surface, liquid, body, round(9 * s))
    pygame.draw.rect(surface, liquid, (round(13 * s), round(9 * s), round(6 * s), round(5 * s)))
    pygame.draw.rect(surface, cork, (round(12 * s), round(4 * s), round(8 * s), round(5 * s)),
                     border_radius=max(1, round(s)))
    pygame.draw.circle(surface, glass, body, round(9 * s), max(1, round(1.5 * s)))
    pygame.draw.rect(surface, glass, (round(12 * s), round(8 * s), round(8 * s), round(7 * s)),
                     max(1, round(1.5 * s)))
    pygame.draw.circle(surface, shine, (round(12 * s), round(17 * s)), max(1, round(2 * s)))


def _draw_shield_potion(surface, size):
    s = size / 32
    _draw_potion(surface, size, liquid=(230, 180, 60), shine=(255, 245, 210))
    # A small white shield on the flask
    cx, top = round(16 * s), round(15 * s)
    w, h = round(4 * s), round(9 * s)
    points = [(cx - w, top), (cx + w, top), (cx + w, top + round(h * 0.5)),
              (cx, top + h), (cx - w, top + round(h * 0.5))]
    pygame.draw.polygon(surface, (250, 250, 255), points)
    pygame.draw.polygon(surface, (150, 110, 30), points, max(1, round(s)))


def _draw_cleansing_potion(surface, size):
    s = size / 32
    _draw_potion(surface, size, liquid=(130, 220, 150), shine=(235, 255, 240))
    # A white sparkle (a four-pointed star) on the flask
    cx, cy, r = round(16 * s), round(20 * s), round(5 * s)
    w = max(1, round(1.4 * s))
    pygame.draw.polygon(surface, (250, 255, 250),
                        [(cx, cy - r), (cx + w, cy - w), (cx + r, cy), (cx + w, cy + w),
                         (cx, cy + r), (cx - w, cy + w), (cx - r, cy), (cx - w, cy - w)])


def _draw_haste_potion(surface, size):
    s = size / 32
    _draw_potion(surface, size, liquid=(60, 170, 240), shine=(210, 240, 255))
    # Two white chevrons: speed
    for dx in (-3, 2):
        x, y = round((16 + dx) * s), round(20 * s)
        pygame.draw.lines(surface, (245, 250, 255), False,
                          [(x - round(2 * s), y - round(4 * s)), (x + round(2 * s), y),
                           (x - round(2 * s), y + round(4 * s))], max(1, round(1.5 * s)))


CONSUMABLES = {
    "healing_potion": Consumable(
        "healing_potion", "Healing Potion",
        f"Heals {HEALING_POTION_AMOUNT} health. Press Z to drink.",
        key=pygame.K_z, key_name="Z", max_stack=9, cooldown=HEALING_POTION_COOLDOWN,
        use=_use_healing_potion, icon=_draw_potion),
    "cleansing_potion": Consumable(
        "cleansing_potion", "Cleansing Potion",
        "Ends every bad status effect on you. Press X to drink.",
        key=pygame.K_x, key_name="X", max_stack=9, cooldown=CLEANSING_POTION_COOLDOWN,
        use=_use_cleansing_potion, icon=_draw_cleansing_potion),
    "haste_potion": Consumable(
        "haste_potion", "Haste Potion",
        f"You gain <<+{round(HASTE_BONUS * 100)}% movement speed and attack speed>> for {round(HASTE_TIME)}s. "
        "Press C to drink.",
        key=pygame.K_c, key_name="C", max_stack=9, cooldown=HASTE_POTION_COOLDOWN,
        use=_use_haste_potion, icon=_draw_haste_potion),
    "shield_potion": Consumable(
        "shield_potion", "Shield Potion",
        f"You gain a <<shield of {round(SHIELD_SHARE * 100)}% of your max health>>, lost before your "
        "health. Shields don't stack: only your biggest counts. Press V to drink.",
        key=pygame.K_v, key_name="V", max_stack=9, cooldown=SHIELD_POTION_COOLDOWN,
        use=_use_shield_potion, icon=_draw_shield_potion),
}


def get(item_id):
    """The Consumable with id `item_id`."""
    return CONSUMABLES[item_id]


def use(player, item_id):
    """Use one of the player's `item_id`. Returns (used?, message): the
    message floats up over the player either way (e.g. why it couldn't be
    used)."""
    item = get(item_id)
    if player.consumables.get(item_id, 0) <= 0:
        return False, f"No {item.name}s"
    wait = player.consumable_cooldowns.get(item_id, 0)
    if wait > 0:
        return False, f"Wait {math.ceil(wait)}s"
    used, message = item._use(player)
    if used:
        player.consumables[item_id] -= 1
        player.consumable_cooldowns[item_id] = item.cooldown
    return used, message
