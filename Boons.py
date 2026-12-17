"""
Boons.py - Permanent bonuses the player buys from the merchant (or picks
for free on the loading screen between floors).

A Boon isn't tied to a class (unlike the skill tree): any player can buy
one, and it lasts for the rest of the run. Each can be bought more than
once (a shop has one or two of them, see Shop.BOONS_IN_STOCK); its
bonus stacks. What the player has is Player.boons (boon id -> how many).

    Health Boon -- HEALTH_BOON_HEALTH more max health (healed, too).
    Gun Boon    -- "gun" weapons (Weapons.Weapon.kind: the Old Pistol, the
                   Shotguns, the Magnum, the rifles, the throwing knives...)
                   deal GUN_BOON_DAMAGE more damage (see
                   Player.damage_multiplier_for and weapon_damage_bonus).
    Wand Boon   -- "staff" weapons (the Spreader, Triune and Sunseeker
                   Staves) deal WAND_BOON_DAMAGE more damage.
    Melee Boon  -- melee weapons (any with a `melee` slash or thrust: the
                   swords, the Dagger, the Spear...) deal MELEE_BOON_DAMAGE
                   more damage.
    Cleaving Boon -- slashing melee weapons (not thrusts) deal
                   CLEAVING_BOON_DAMAGE more damage.
    Reach Boon  -- melee weapons reach REACH_BOON_RANGE further, slashes
                   sweep REACH_BOON_ARC wider and thrusts hit REACH_BOON_WIDTH
                   wider.
    Lunge Boon  -- a thrust's lunge carries LUNGE_BOON_RANGE further.
    Magic Boon  -- Active Skills deal MAGIC_BOON_DAMAGE more damage (see
                   Main.skill_damage_factor).
    Beam Cooling Boon -- beam weapons (the Laser Rifle...) fire
                   BEAM_COOLING_BOON_TIME longer before overheating (see
                   Player.beam_heat_time).
    Speed Boon  -- SPEED_BOON_SPEED faster movement (added to the other
                   movement bonuses, see Player.movement_bonus).
    Fire Rate Boon -- FIRE_RATE_BOON_SPEED faster attacks with any weapon
                   but a beam (see Player.attack_speed).
    Bow Boon    -- "bow" weapons (the Shortbow, Longbow and Greatbow) deal
                   BOW_BOON_DAMAGE more damage, drawn or not.
    Laser Boon  -- beam weapons (Weapons.Weapon.kind "laser": the Laser
                   Rifle, the Laser Pistol and the Mining Laser) deal
                   LASER_BOON_DAMAGE more damage.
    Drawstring Boon -- a fully drawn bow's arrow deals DRAWSTRING_BOON_DAMAGE
                   more damage (see Player.bow_arrow_damage).
    Long Dash Boon -- dashes go LONG_DASH_BOON_RANGE further (faster over the
                   same moment, so no longer invulnerable; see
                   Player.update_dash).
    Defense Boon -- DEFENSE_BOON_REDUCTION damage reduction (added to the
                   others, capped as they are: Player.damage_reduction_parts).
    Resistance Boon -- ailments (Burning, Poisoned, Frozen, Electrified,
                   Wreathed) last RESISTANCE_BOON_REDUCTION less long (added
                   to Purity and the rest: Player.status_time_factor).
    Skill Boon  -- SKILL_BOON_POINTS more skill point(s), to spend on the
                   skill tree.
    Critical Rate Boon -- CRIT_RATE_BOON_RATE more critical hit chance (see
                   Player.crit_rate_for).
    Critical Damage Boon -- critical hits deal CRIT_DAMAGE_BOON_DAMAGE more
                   (see Player.crit_damage).
    Team Boon   -- allies (Allies.py: Sail, Ophelia, Therion) deal
                   TEAM_BOON_DAMAGE more damage (see Allies.Ally.damage_factor).
    Hearty Companion Boon -- allies get HEARTY_BOON_HEALTH more max health
                   and HEARTY_BOON_REDUCTION damage reduction (see
                   Allies.Ally.max_health and take_damage).

Each Boon has a rarity, the same as weapons' (Weapons.RARITIES: Common,
Rare, Legendary), in BOON_RARITY: rarer ones come up less often wherever a
Boon is picked at random (random_boons / random_boon: a shop's stock, the
loading screen's choice, the Slot Machine's and the Dark Tablet's prizes,
the Old Master's spar and retraining), and their names show in the
rarity's color.

Every Boon is sold in shops (Shop.BOON_PRICES) and can come up in the free
choice on the loading screen after every floor (Main.boon_choices).

Usage:
    Boons.grant(player, "health_boon")      # bought: apply it
    Boons.get("gun_boon").summary(2)        # what 2 of them add up to
    Boons.get("gun_boon").describe(2)       # its description, with 2's value
    Boons.get("gun_boon").shop_text(1)      # the shop's, for a player who has 1
    Boons.random_boons(3)                   # 3 different Boons, rarer ones less likely
"""

import math
import random
from dataclasses import dataclass
from typing import Callable

import pygame

HEALTH_BOON_HEALTH = 10         # Health Boon: this much more max health, each
GUN_BOON_DAMAGE = 0.10          # Gun Boon: gun weapons deal this much more damage, each
WAND_BOON_DAMAGE = 0.10         # Wand Boon: staff weapons deal this much more damage, each
MAGIC_BOON_DAMAGE = 0.15        # Magic Boon: Active Skills deal this much more damage, each
BEAM_COOLING_BOON_TIME = 0.10   # Beam Cooling Boon: this much longer to overheat, each
SPEED_BOON_SPEED = 0.025        # Speed Boon: this much faster movement, each
FIRE_RATE_BOON_SPEED = 0.05     # Fire Rate Boon: this much faster attacks (not beams), each
DRAWSTRING_BOON_DAMAGE = 0.15   # Drawstring Boon: fully drawn bows deal this much more damage, each
LONG_DASH_BOON_RANGE = 0.10     # Long Dash Boon: dashes go this much further, each
REACH_BOON_RANGE = 0.10         # Reach Boon: melee weapons reach this much further, each...
REACH_BOON_ARC = 0.05           # ...slashes sweep this much wider an arc...
REACH_BOON_WIDTH = 0.20         # ...and thrusts' arrow-shaped hitbox is this much wider
CLEAVING_BOON_DAMAGE = 0.10     # Cleaving Boon: slashing weapons deal this much more damage, each
LUNGE_BOON_RANGE = 0.10         # Lunge Boon: a thrust's lunge carries this much further, each
MELEE_BOON_DAMAGE = 0.10        # Melee Boon: melee weapons deal this much more damage, each
BOW_BOON_DAMAGE = 0.10          # Bow Boon: bows deal this much more damage (drawn or not), each
LASER_BOON_DAMAGE = 0.10        # Laser Boon: beam weapons deal this much more damage, each
DEFENSE_BOON_REDUCTION = 0.05   # Defense Boon: this much damage reduction, each
RESISTANCE_BOON_REDUCTION = 0.10    # Resistance Boon: ailments last this much less long, each
SKILL_BOON_POINTS = 1           # Skill Boon: this many more skill points, each
CRIT_RATE_BOON_RATE = 0.05      # Critical Rate Boon: this much more critical hit chance, each
CRIT_DAMAGE_BOON_DAMAGE = 0.10  # Critical Damage Boon: critical hits deal this much more, each
TEAM_BOON_DAMAGE = 0.20         # Team Boon: allies deal this much more damage, each
HEARTY_BOON_HEALTH = 10         # Hearty Companion Boon: allies get this much more max health...
HEARTY_BOON_REDUCTION = 0.10    # ...and this much damage reduction, each
# Which Boon boosts the damage of which kind of weapon (Weapons.Weapon.kind)
DAMAGE_BOONS = {"gun": ("gun_boon", GUN_BOON_DAMAGE),
                "staff": ("wand_boon", WAND_BOON_DAMAGE),
                "bow": ("bow_boon", BOW_BOON_DAMAGE),
                "laser": ("laser_boon", LASER_BOON_DAMAGE),     # (Beam weapons)
                "melee": ("melee_boon", MELEE_BOON_DAMAGE)}     # (Any weapon with a `melee` slash)


@dataclass
class Boon:
    id: str
    name: str
    text: str                               # What it does, with {value} where its value goes
    value: Callable[[int], str]             # Its value for `n` of them ("20", "10%"...)
    summary: Callable[[int], str]           # What `n` of them add up to (the shop's message)
    icon_painter: Callable                  # Draws the icon: (surface, size)
    on_grant: Callable = None               # Run on the player when one is bought
    on_revoke: Callable = None              # Undoes on_grant (one taken away: revoke)
    extras: Callable = None                 # More values for `n` of them, by name ({name} in
                                            # its text, like {value}): a dict

    @property
    def rarity(self):
        """Its rarity (BOON_RARITY; Common if it isn't listed): a
        Weapons.Rarity, with its name, color and weight."""
        import Weapons                      # (Here: Weapons pulls in Enemy, which needs the game set up)
        return Weapons.RARITIES[BOON_RARITY.get(self.id, "common")]

    @property
    def description(self):
        """What one does (the shop shows this)."""
        return self.describe(1)

    def describe(self, n, mark=False):
        """The description with the value `n` of them add up to in place of
        one's. With `mark`, the value is wrapped in [[ ]] so it's drawn gold
        (see Main.rich_lines)."""
        value = self.value(n)
        extras = dict(self.extras(n)) if self.extras else {}
        if mark and "<<" not in self.text:      # (A % bonus is green already: RichText)
            value = f"[[{value}]]"
            extras = {k: f"[[{v}]]" for k, v in extras.items()}
        return self.text.format(value=value, **extras)

    def shop_text(self, have):
        """The shop's description, its value in gold ([[ ]]); if the
        player already has `have` > 0 of it, followed by what theirs will
        add up to once they buy this one: "gain 10 (20 total) max health"."""
        green = "<<" in self.text               # (A % bonus is green already: RichText)
        value = self.value(1) if green else f"[[{self.value(1)}]]"
        if have > 0:
            value += f" [[({self.value(have + 1)} total)]]"
        extras = {}
        if self.extras:
            for key, one in self.extras(1).items():
                extras[key] = one if green else f"[[{one}]]"
                if have > 0:
                    extras[key] += f" [[({self.extras(have + 1)[key]} total)]]"
        return self.text.format(value=value, **extras)

    def icon(self, size=32):
        """Its `size`-pixel icon (drawn once by icon_painter, then cached),
        its badge's rim in its rarity's color."""
        key = (self.id, size)
        if key not in _icon_cache:
            surface = pygame.Surface((size, size), pygame.SRCALPHA)
            global _frame_color
            _frame_color = RIM_COLORS.get(self.rarity.id, self.rarity.color)  # (Its badge's rim: _draw_frame)
            try:
                self.icon_painter(surface, size)
            finally:
                _frame_color = None
            _icon_cache[key] = surface
        return _icon_cache[key]


_icon_cache = {}
_frame_color = None                         # The rim color of the icon being drawn: its rarity's
# A badge's rim is its rarity's color, but for Common: a darker gray than
# that (near-white) color, so it reads as gray against the dark badge
RIM_COLORS = {"common": (150, 150, 160)}


def grant(player, boon_id):
    """The player gets one more of a Boon (and its effect, if it has one
    that happens right away)."""
    player.boons[boon_id] = player.boons.get(boon_id, 0) + 1
    boon = BOONS[boon_id]
    if boon.on_grant is not None:
        boon.on_grant(player)


def can_revoke(player, boon_id):
    """True if one of the player's Boon can be taken away cleanly (revoke):
    they have one, and for a Skill Boon its skill point is still unspent."""
    if player.boons.get(boon_id, 0) <= 0:
        return False
    if boon_id == "skill_boon":
        return player.skill_points >= SKILL_BOON_POINTS
    return True


def revoke(player, boon_id):
    """The player loses one of a Boon (and what it gave them right away, if
    anything: on_revoke), e.g. retrained by the Old Master."""
    if player.boons.get(boon_id, 0) <= 0:
        return
    player.boons[boon_id] -= 1
    if player.boons[boon_id] <= 0:
        del player.boons[boon_id]
    boon = BOONS[boon_id]
    if boon.on_revoke is not None:
        boon.on_revoke(player)


def get(boon_id):
    return BOONS[boon_id]


def random_boons(count, pool=None, rng=random):
    """`count` different Boons (of `pool`, default all of them) at random,
    rarer ones less likely: each pick is weighed by its rarity (as
    Weapons.random_weapon), and never the same Boon twice."""
    left = sorted(BOONS) if pool is None else [b for b in pool if b in BOONS]
    picks = []
    while left and len(picks) < count:
        weights = [BOONS[b].rarity.weight for b in left]
        if not any(weights):
            break
        pick = rng.choices(left, weights=weights)[0]
        picks.append(pick)
        left.remove(pick)
    return picks


def random_boon(pool=None, rng=random):
    """One Boon at random, rarer ones less likely (random_boons)."""
    return random_boons(1, pool, rng)[0]


# --- Effects ------------------------------------------------------------------ #
def _grant_health(player):
    player.max_health += HEALTH_BOON_HEALTH
    player.heal(HEALTH_BOON_HEALTH)         # (So the new health isn't empty)


def _revoke_health(player):
    player.max_health -= HEALTH_BOON_HEALTH
    player.health = min(player.health, player.max_health)


def _revoke_skill_point(player):
    player.skill_points = max(0, player.skill_points - SKILL_BOON_POINTS)


def _grant_skill_point(player):
    player.skill_points += SKILL_BOON_POINTS


def _skill_points(n):
    points = SKILL_BOON_POINTS * n
    return f"{points} skill point" + ("" if points == 1 else "s")


def weapon_damage_bonus(player, weapon):
    """How much more damage `weapon` deals for the player, from the Boons
    for its kind (DAMAGE_BOONS: Gun Boons for guns, Wand Boons for staves,
    Bow, Laser and Melee Boons...), plus Cleaving Boons for a melee slash."""
    melee = getattr(weapon, "melee", None)
    kind = "melee" if melee is not None else weapon.kind
    boon_id, each = DAMAGE_BOONS.get(kind, (None, 0.0))
    bonus = each * player.boons.get(boon_id, 0)
    if melee is not None and melee.get("shape") != "thrust":
        bonus += CLEAVING_BOON_DAMAGE * player.boons.get("cleaving_boon", 0)    # (Slashes)
    return bonus


def drawstring_bonus(player):
    """How much more damage a fully drawn bow's arrow deals (Drawstring
    Boons: 0.15 each)."""
    return DRAWSTRING_BOON_DAMAGE * player.boons.get("drawstring_boon", 0)


def crit_rate_bonus(player):
    """How much more critical hit chance the player has (Critical Rate
    Boons: 0.05 each)."""
    return CRIT_RATE_BOON_RATE * player.boons.get("crit_rate_boon", 0)


def crit_damage_bonus(player):
    """How much more a critical hit deals (Critical Damage Boons: 0.10 each)."""
    return CRIT_DAMAGE_BOON_DAMAGE * player.boons.get("crit_damage_boon", 0)


def team_bonus(player):
    """How much more damage the player's allies deal (Team Boons: 0.20 each)."""
    return TEAM_BOON_DAMAGE * player.boons.get("team_boon", 0)


def hearty_health(player):
    """How much more max health the player's allies have (Hearty Companion Boons)."""
    return HEARTY_BOON_HEALTH * player.boons.get("hearty_boon", 0)


def hearty_reduction(player):
    """How much less damage the player's allies take (Hearty Companion Boons)."""
    return HEARTY_BOON_REDUCTION * player.boons.get("hearty_boon", 0)


def beam_heat_factor(player):
    """How many times longer a beam weapon takes to overheat (Beam
    Cooling Boons)."""
    return 1.0 + BEAM_COOLING_BOON_TIME * player.boons.get("beam_cooling_boon", 0)


def dash_range_factor(player):
    """How many times further the player's dash goes (Long Dash Boons)."""
    return 1.0 + LONG_DASH_BOON_RANGE * player.boons.get("long_dash_boon", 0)


def thrust_width_factor(player):
    """How many times wider a thrust's hitbox is (Reach Boons)."""
    return 1.0 + REACH_BOON_WIDTH * player.boons.get("reach_boon", 0)


def reach_factor(player):
    """How many times further melee weapons reach (Reach Boons; they also
    widen slashes' arcs, sweep_factor, and thrusts' hitboxes,
    thrust_width_factor)."""
    return 1.0 + REACH_BOON_RANGE * player.boons.get("reach_boon", 0)


def sweep_factor(player):
    """How many times wider a melee slash's arc is (Reach Boons)."""
    return 1.0 + REACH_BOON_ARC * player.boons.get("reach_boon", 0)


def defense_reduction(player):
    """The damage reduction from Defense Boons (0.05 each)."""
    return DEFENSE_BOON_REDUCTION * player.boons.get("defense_boon", 0)


def resistance_reduction(player):
    """How much shorter ailments are from Resistance Boons (0.10 each)."""
    return RESISTANCE_BOON_REDUCTION * player.boons.get("resistance_boon", 0)


def lunge_factor(player):
    """How many times further a thrust's lunge carries the player (Lunge Boons)."""
    return 1.0 + LUNGE_BOON_RANGE * player.boons.get("lunge_boon", 0)


def speed_bonus(player):
    """How much faster the player moves from Speed Boons (0.05 = +5%)."""
    return SPEED_BOON_SPEED * player.boons.get("speed_boon", 0)


def fire_rate_bonus(player, weapon):
    """How much faster the player attacks with `weapon` from Fire Rate
    Boons (none for a beam weapon)."""
    if weapon.beam is not None:
        return 0.0
    return FIRE_RATE_BOON_SPEED * player.boons.get("fire_rate_boon", 0)


def _percent(fraction):
    """0.075 -> "7.5%", 0.05 -> "5%"."""
    return f"{round(fraction * 100, 1):g}%"


# --- Icons -------------------------------------------------------------------- #
def _draw_drawstring_boon(surface, size):
    s = size / 32
    _draw_frame(surface, size, (235, 195, 90))
    # A bow drawn back, its string pulled to a point, an arrow nocked
    wood, string = (175, 120, 65), (240, 235, 215)
    rect = pygame.Rect(round(8 * s), round(7 * s), round(14 * s), round(18 * s))
    pygame.draw.arc(surface, wood, rect, -math.pi / 2, math.pi / 2, max(2, round(3 * s)))
    pull = (round(9 * s), round(16 * s))
    pygame.draw.line(surface, string, (rect.centerx, rect.top + 1), pull, max(1, round(s)))
    pygame.draw.line(surface, string, (rect.centerx, rect.bottom - 1), pull, max(1, round(s)))
    pygame.draw.line(surface, (150, 110, 70), pull, (round(25 * s), round(16 * s)), max(1, round(1.5 * s)))
    pygame.draw.polygon(surface, (220, 225, 235), [(round(27 * s), round(16 * s)), (round(23 * s), round(13 * s)),
                                                   (round(23 * s), round(19 * s))])


def _draw_bow_boon(surface, size):
    s = size / 32
    _draw_frame(surface, size, (235, 195, 90))
    # An arrow, pointing up and to the right, with a little fletching
    tail, tip = (round(9 * s), round(23 * s)), (round(23 * s), round(9 * s))
    pygame.draw.line(surface, (170, 120, 70), tail, tip, max(1, round(2 * s)))
    pygame.draw.polygon(surface, (220, 225, 235), [(round(25 * s), round(7 * s)), (round(18 * s), round(10 * s)),
                                                   (round(22 * s), round(14 * s))])
    for dx, dy in ((-4, 0), (0, 4)):
        pygame.draw.line(surface, (240, 240, 245), tail, (tail[0] + round(dx * s), tail[1] + round(dy * s)),
                         max(1, round(1.5 * s)))


def _draw_laser_boon(surface, size):
    """A bright beam crossing the badge, a glowing emitter at one end, sparks where it ends."""
    s = size / 32
    _draw_frame(surface, size, (235, 195, 90))
    start, end = (round(9 * s), round(23 * s)), (round(25 * s), round(8 * s))
    pygame.draw.line(surface, (255, 110, 220), start, end, max(2, round(4 * s)))
    pygame.draw.line(surface, (255, 235, 250), start, end, max(1, round(1.5 * s)))
    pygame.draw.circle(surface, (120, 126, 146), start, max(2, round(4 * s)))      # The emitter
    pygame.draw.circle(surface, (255, 150, 230), start, max(1, round(2 * s)))
    for dx, dy in ((3, -1), (1, 3), (-1, -3)):                                     # Sparks
        pygame.draw.line(surface, (255, 235, 250), end, (end[0] + round(dx * s), end[1] + round(dy * s)),
                         max(1, round(s)))


def _draw_melee_boon(surface, size):
    s = size / 32
    _draw_frame(surface, size, (235, 195, 90))
    # A sword, point up and to the right, with a gold guard
    pygame.draw.line(surface, (200, 210, 225), (round(12 * s), round(20 * s)), (round(24 * s), round(8 * s)),
                     max(2, round(3 * s)))
    pygame.draw.line(surface, (240, 245, 255), (round(13 * s), round(18 * s)), (round(23 * s), round(8 * s)),
                     max(1, round(s)))
    pygame.draw.line(surface, (225, 185, 80), (round(9 * s), round(17 * s)), (round(15 * s), round(23 * s)),
                     max(2, round(2.5 * s)))
    pygame.draw.line(surface, (110, 70, 45), (round(11 * s), round(21 * s)), (round(7 * s), round(25 * s)),
                     max(2, round(2.5 * s)))


def _draw_reach_boon(surface, size):
    s = size / 32
    _draw_frame(surface, size, (235, 195, 90))
    # A sword pointing right with a double-headed arrow along it: further
    pygame.draw.line(surface, (110, 70, 45), (round(5 * s), round(19 * s)), (round(9 * s), round(19 * s)),
                     max(2, round(2.5 * s)))
    pygame.draw.line(surface, (225, 185, 80), (round(9 * s), round(15 * s)), (round(9 * s), round(23 * s)),
                     max(1, round(2 * s)))
    pygame.draw.line(surface, (205, 215, 230), (round(10 * s), round(19 * s)), (round(24 * s), round(19 * s)),
                     max(2, round(3 * s)))
    pygame.draw.polygon(surface, (205, 215, 230), [(round(27 * s), round(19 * s)), (round(23 * s), round(17 * s)),
                                                   (round(23 * s), round(21 * s))])
    y = round(11 * s)                           # The arrow over it, pointing out
    pygame.draw.line(surface, (150, 210, 255), (round(10 * s), y), (round(25 * s), y), max(1, round(1.5 * s)))
    pygame.draw.polygon(surface, (150, 210, 255), [(round(27 * s), y), (round(23 * s), y - round(3 * s)),
                                                   (round(23 * s), y + round(3 * s))])


def _draw_lunge_boon(surface, size):
    s = size / 32
    _draw_frame(surface, size, (235, 195, 90))
    # A spear point thrusting right, speed lines trailing it
    for y, x0 in ((12, 6), (16, 4), (20, 6)):
        pygame.draw.line(surface, (150, 200, 255), (round(x0 * s), round(y * s)), (round((x0 + 6) * s), round(y * s)),
                         max(1, round(s)))
    pygame.draw.line(surface, (160, 115, 70), (round(12 * s), round(16 * s)), (round(21 * s), round(16 * s)),
                     max(1, round(2 * s)))
    pygame.draw.polygon(surface, (220, 228, 240), [(round(28 * s), round(16 * s)), (round(20 * s), round(11 * s)),
                                                   (round(20 * s), round(21 * s))])


def _draw_cleaving_boon(surface, size):
    s = size / 32

    def pts(points):
        return [(round(x * s), round(y * s)) for x, y in points]

    _draw_frame(surface, size, (235, 195, 90))
    # An axe: a wooden haft rising from bottom left, a broad bearded blade
    # at its head curving out to the right, a small spike behind
    wood, dark_wood = (160, 110, 60), (95, 62, 34)
    pygame.draw.line(surface, dark_wood, pts([(8, 27)])[0], pts([(19, 9)])[0], max(2, round(4 * s)))
    pygame.draw.line(surface, wood, pts([(8, 27)])[0], pts([(19, 9)])[0], max(1, round(2 * s)))
    blade = pts([(16, 8), (20, 6), (24, 5.5), (26.5, 9.5), (25.5, 15), (22, 17.5), (20.5, 13), (18, 12)])
    pygame.draw.polygon(surface, (180, 188, 202), blade)
    pygame.draw.polygon(surface, (100, 106, 120), blade, max(1, round(s)))
    pygame.draw.lines(surface, (250, 252, 255), False, pts([(24, 5.5), (26.5, 9.5), (25.5, 15), (22, 17.5)]),
                      max(1, round(1.5 * s)))                              # The cutting edge
    pygame.draw.polygon(surface, (150, 156, 170), pts([(16, 8), (12, 6), (15, 11)]))     # Back spike
    pygame.draw.circle(surface, (225, 185, 80), pts([(18, 10)])[0], max(1, round(1.5 * s)))  # A rivet


def _draw_frame(surface, size, color):
    """The round badge every Boon icon sits on, its rim in the Boon's
    rarity's color (gray Common: RIM_COLORS; purple Rare, gold Legendary:
    Boon.icon),
    or `color` if it's drawn some other way."""
    c = size // 2
    pygame.draw.circle(surface, (40, 34, 26), (c, c), c - 1)
    rim = _frame_color or color
    pygame.draw.circle(surface, rim, (c, c), c - 1, max(1, size // 16))


def _draw_skill_boon(surface, size):
    """A bright four-pointed star (a skill point), glinting, on a pale-blue badge."""
    s = size / 32
    _draw_frame(surface, size, (150, 225, 255))
    c = pygame.math.Vector2(16 * s, 16 * s)
    for color, long, short in (((70, 150, 210), 12, 4.5), ((140, 225, 255), 10, 3.2), ((235, 250, 255), 6, 1.8)):
        points = []
        for i in range(8):
            reach = (long if i % 2 == 0 else short) * s
            points.append(c + pygame.math.Vector2(0, -reach).rotate(45 * i))
        pygame.draw.polygon(surface, color, points)
    for dx, dy in ((7, -7), (-7, 7)):           # Small glints
        spot = (round(c.x + dx * s), round(c.y + dy * s))
        pygame.draw.circle(surface, (235, 250, 255), spot, max(1, round(1.3 * s)))


def _draw_health_boon(surface, size):
    s = size / 32
    _draw_frame(surface, size, (235, 195, 90))
    # A heart
    red = (225, 60, 75)
    r = round(5 * s)
    pygame.draw.circle(surface, red, (round(11.5 * s), round(13 * s)), r)
    pygame.draw.circle(surface, red, (round(20.5 * s), round(13 * s)), r)
    pygame.draw.polygon(surface, red, [(round(6.8 * s), round(15 * s)), (round(25.2 * s), round(15 * s)),
                                       (round(16 * s), round(25 * s))])
    # A small plus on it
    white = (255, 240, 240)
    pygame.draw.line(surface, white, (round(16 * s), round(11 * s)), (round(16 * s), round(19 * s)),
                     max(1, round(2 * s)))
    pygame.draw.line(surface, white, (round(12 * s), round(15 * s)), (round(20 * s), round(15 * s)),
                     max(1, round(2 * s)))


def _draw_defense_boon(surface, size):
    s = size / 32
    _draw_frame(surface, size, (235, 195, 90))
    # A steel-blue shield with a lighter rim and a cross down it
    rim, face, line = (190, 210, 235), (80, 115, 170), (210, 225, 245)
    outline = [(9, 8), (23, 8), (23, 16), (16, 25), (9, 16)]
    points = [(round(x * s), round(y * s)) for x, y in outline]
    pygame.draw.polygon(surface, face, points)
    pygame.draw.polygon(surface, rim, points, max(1, round(1.5 * s)))
    pygame.draw.line(surface, line, (round(16 * s), round(10 * s)), (round(16 * s), round(21 * s)),
                     max(1, round(1.5 * s)))
    pygame.draw.line(surface, line, (round(11 * s), round(13 * s)), (round(21 * s), round(13 * s)),
                     max(1, round(1.5 * s)))


def _draw_resistance_boon(surface, size):
    s = size / 32
    _draw_frame(surface, size, (235, 195, 90))
    # A pale green drop (a cure), with a ring round it warding off the ailments
    green, light = (110, 205, 140), (200, 245, 210)
    pygame.draw.circle(surface, (150, 215, 170), (round(16 * s), round(16 * s)), round(10 * s), max(1, round(s)))
    pygame.draw.circle(surface, green, (round(16 * s), round(18.5 * s)), round(4.5 * s))
    pygame.draw.polygon(surface, green, [(round(12 * s), round(17 * s)), (round(20 * s), round(17 * s)),
                                         (round(16 * s), round(9 * s))])
    pygame.draw.circle(surface, light, (round(14.5 * s), round(17.5 * s)), max(1, round(1.4 * s)))


def _draw_gun_boon(surface, size):
    s = size / 32
    _draw_frame(surface, size, (235, 195, 90))
    # A bullet, pointing up and to the right
    brass, tip = (220, 170, 70), (200, 120, 70)
    body = pygame.Surface((size, size), pygame.SRCALPHA)
    w, h = round(7 * s), round(16 * s)
    case = pygame.Rect(0, 0, w, h)
    case.midbottom = (size // 2, round(24 * s))
    pygame.draw.rect(body, brass, case)
    pygame.draw.polygon(body, tip, [(case.left, case.top), (case.right, case.top),
                                    (case.centerx, case.top - round(6 * s))])
    pygame.draw.line(body, (150, 110, 40), (case.left, case.bottom - round(3 * s)),
                     (case.right - 1, case.bottom - round(3 * s)), max(1, round(s)))
    turned = pygame.transform.rotate(body, -35)
    surface.blit(turned, turned.get_rect(center=(size // 2, size // 2)))


def magic_factor(player):
    """How many times the damage Active Skills deal (Magic Boons)."""
    return 1.0 + MAGIC_BOON_DAMAGE * player.boons.get("magic_boon", 0)


def _draw_wand_boon(surface, size):
    s = size / 32
    _draw_frame(surface, size, (235, 195, 90))
    # A slim wooden wand, tipped with a small violet star
    wood, tip, glow = (140, 96, 58), (170, 110, 240), (240, 220, 255)
    pygame.draw.line(surface, wood, (round(8 * s), round(25 * s)), (round(21 * s), round(12 * s)),
                     max(2, round(2.5 * s)))
    pygame.draw.line(surface, (196, 160, 90), (round(9 * s), round(24 * s)), (round(12 * s), round(21 * s)),
                     max(2, round(2.5 * s)))          # Its grip
    cx, cy = 22 * s, 11 * s
    long_, short = 5 * s, 1.6 * s
    points = [(cx, cy - long_), (cx + short, cy - short), (cx + long_, cy), (cx + short, cy + short),
              (cx, cy + long_), (cx - short, cy + short), (cx - long_, cy), (cx - short, cy - short)]
    pygame.draw.polygon(surface, tip, [(round(x), round(y)) for x, y in points])
    pygame.draw.circle(surface, glow, (round(cx), round(cy)), max(1, round(1.5 * s)))


def _draw_magic_boon(surface, size):
    s = size / 32
    _draw_frame(surface, size, (235, 195, 90))
    # A violet four-pointed star with a bright middle
    c = size / 2
    violet, glow = (170, 110, 240), (240, 220, 255)
    long_, short = 10 * s, 3 * s
    points = [(c, c - long_), (c + short, c - short), (c + long_, c), (c + short, c + short),
              (c, c + long_), (c - short, c + short), (c - long_, c), (c - short, c - short)]
    pygame.draw.polygon(surface, violet, [(round(x), round(y)) for x, y in points])
    pygame.draw.circle(surface, glow, (round(c), round(c)), max(1, round(2.5 * s)))


def _draw_beam_cooling_boon(surface, size):
    s = size / 32
    _draw_frame(surface, size, (235, 195, 90))
    # A pale blue snowflake: three crossed lines with little forks
    import math
    c = size / 2
    ice = (150, 215, 255)
    width = max(1, round(2 * s))
    arm = 10 * s
    for i in range(6):
        angle = math.radians(90 + i * 60)
        end = (c + math.cos(angle) * arm, c - math.sin(angle) * arm)
        pygame.draw.line(surface, ice, (round(c), round(c)), (round(end[0]), round(end[1])), width)
        for side in (-1, 1):            # A fork partway out
            mid = (c + math.cos(angle) * arm * 0.6, c - math.sin(angle) * arm * 0.6)
            fork = angle + side * math.radians(40)
            tip = (mid[0] + math.cos(fork) * 4 * s, mid[1] - math.sin(fork) * 4 * s)
            pygame.draw.line(surface, ice, (round(mid[0]), round(mid[1])),
                             (round(tip[0]), round(tip[1])), max(1, round(s)))


def _draw_long_dash_boon(surface, size):
    s = size / 32
    _draw_frame(surface, size, (235, 195, 90))
    # Afterimages trailing a long arrow to the right
    for i, alpha in enumerate((70, 130, 200)):
        x = round((7 + i * 4) * s)
        pygame.draw.line(surface, (120, 200, 255, alpha), (x, round(12 * s)), (x, round(20 * s)),
                         max(1, round(2 * s)))
    pygame.draw.line(surface, (200, 235, 255), (round(10 * s), round(16 * s)), (round(23 * s), round(16 * s)),
                     max(1, round(2 * s)))
    pygame.draw.polygon(surface, (200, 235, 255), [(round(27 * s), round(16 * s)), (round(21 * s), round(11 * s)),
                                                   (round(21 * s), round(21 * s))])


def _draw_speed_boon(surface, size):
    s = size / 32
    _draw_frame(surface, size, (235, 195, 90))
    # Two green chevrons pointing right, like a fast-forward
    green = (110, 225, 140)
    width = max(2, round(3 * s))
    for dx in (-4, 4):
        x = 16 + dx
        points = [(x - 3, 9), (x + 4, 16), (x - 3, 23)]
        pygame.draw.lines(surface, green, False,
                          [(round(px * s), round(py * s)) for px, py in points], width)


def _draw_fire_rate_boon(surface, size):
    s = size / 32
    _draw_frame(surface, size, (235, 195, 90))
    # An orange lightning bolt
    orange, light = (255, 150, 60), (255, 220, 140)
    points = [(18, 6), (10, 18), (15.5, 18), (13, 26), (22, 13), (16.5, 13), (19, 6)]
    scaled = [(round(x * s), round(y * s)) for x, y in points]
    pygame.draw.polygon(surface, orange, scaled)
    pygame.draw.polygon(surface, light, scaled, max(1, round(s)))


def _draw_crit_rate_boon(surface, size):
    s = size / 32
    _draw_frame(surface, size, (235, 195, 90))
    # A red crosshair, its middle a bright point
    red, light = (235, 70, 70), (255, 190, 170)
    c = round(16 * s)
    width = max(1, round(2 * s))
    pygame.draw.circle(surface, red, (c, c), round(8 * s), width)
    for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        pygame.draw.line(surface, red, (round(c + dx * 5 * s), round(c + dy * 5 * s)),
                         (round(c + dx * 11 * s), round(c + dy * 11 * s)), width)
    pygame.draw.circle(surface, light, (c, c), max(1, round(2 * s)))


def _draw_crit_damage_boon(surface, size):
    s = size / 32
    _draw_frame(surface, size, (235, 195, 90))
    # A gold four-pointed burst, like a critical hit's spark
    gold, light = (255, 200, 60), (255, 240, 180)
    c = 16
    outer, inner = 11, 3.5
    points = []
    for i in range(8):
        r = outer if i % 2 == 0 else inner
        angle = math.radians(90 + i * 45)
        points.append((round((c + math.cos(angle) * r) * s), round((c - math.sin(angle) * r) * s)))
    pygame.draw.polygon(surface, gold, points)
    pygame.draw.polygon(surface, light, points, max(1, round(s)))


def _draw_team_boon(surface, size):
    s = size / 32
    _draw_frame(surface, size, (235, 195, 90))
    # Two figures side by side, shoulder to shoulder: a team
    for cx, color in ((12.5, (120, 200, 255)), (19.5, (130, 225, 150))):
        pygame.draw.circle(surface, color, (round(cx * s), round(12 * s)), max(2, round(3.2 * s)))
        body = pygame.Rect(0, 0, round(9 * s), round(9 * s))
        body.midtop = (round(cx * s), round(16 * s))
        pygame.draw.ellipse(surface, color, body)
    pygame.draw.line(surface, (255, 230, 150), (round(9 * s), round(25 * s)), (round(23 * s), round(25 * s)),
                     max(1, round(1.5 * s)))


def _draw_hearty_boon(surface, size):
    s = size / 32
    _draw_frame(surface, size, (235, 195, 90))
    # A shield with a heart on it
    shield = [(9, 8), (23, 8), (23, 17), (16, 25), (9, 17)]
    pygame.draw.polygon(surface, (120, 170, 220), [(round(x * s), round(y * s)) for x, y in shield])
    pygame.draw.polygon(surface, (220, 235, 255), [(round(x * s), round(y * s)) for x, y in shield],
                        max(1, round(s)))
    red = (235, 80, 95)
    for cx in (13.8, 18.2):
        pygame.draw.circle(surface, red, (round(cx * s), round(13.5 * s)), max(1, round(2.6 * s)))
    pygame.draw.polygon(surface, red, [(round(11.4 * s), round(14.6 * s)), (round(20.6 * s), round(14.6 * s)),
                                       (round(16 * s), round(20.5 * s))])


BOONS = {
    "health_boon": Boon(
        "health_boon", "Health Boon",
        "You gain <<+{value} max health>>.",
        value=lambda n: f"{HEALTH_BOON_HEALTH * n}",
        summary=lambda n: f"+{HEALTH_BOON_HEALTH * n} max health",
        icon_painter=_draw_health_boon, on_grant=_grant_health, on_revoke=_revoke_health),
    "gun_boon": Boon(
        "gun_boon", "Gun Boon",
        "You gain <<+{value} gun damage>>.",
        value=lambda n: f"{round(GUN_BOON_DAMAGE * 100 * n)}%",
        summary=lambda n: f"+{round(GUN_BOON_DAMAGE * 100 * n)}% gun damage",
        icon_painter=_draw_gun_boon),
    "wand_boon": Boon(
        "wand_boon", "Wand Boon",
        "You gain <<+{value} staff damage>>.",
        value=lambda n: f"{round(WAND_BOON_DAMAGE * 100 * n)}%",
        summary=lambda n: f"+{round(WAND_BOON_DAMAGE * 100 * n)}% staff damage",
        icon_painter=_draw_wand_boon),
    "magic_boon": Boon(
        "magic_boon", "Magic Boon",
        "You gain <<+{value} Active Skill damage>>.",
        value=lambda n: f"{round(MAGIC_BOON_DAMAGE * 100 * n)}%",
        summary=lambda n: f"+{round(MAGIC_BOON_DAMAGE * 100 * n)}% Active Skill damage",
        icon_painter=_draw_magic_boon),
    "beam_cooling_boon": Boon(
        "beam_cooling_boon", "Beam Cooling Boon",
        "You gain <<+{value} beam weapon overheat time>>.",
        value=lambda n: f"{round(BEAM_COOLING_BOON_TIME * 100 * n)}%",
        summary=lambda n: f"+{round(BEAM_COOLING_BOON_TIME * 100 * n)}% beam weapon overheat time",
        icon_painter=_draw_beam_cooling_boon),
    "long_dash_boon": Boon(
        "long_dash_boon", "Long Dash Boon",
        "You gain <<+{value} dash distance>>.",
        value=lambda n: _percent(LONG_DASH_BOON_RANGE * n),
        summary=lambda n: f"+{_percent(LONG_DASH_BOON_RANGE * n)} dash distance",
        icon_painter=_draw_long_dash_boon),
    "speed_boon": Boon(
        "speed_boon", "Speed Boon",
        "You gain <<+{value} movement speed>>.",
        value=lambda n: _percent(SPEED_BOON_SPEED * n),
        summary=lambda n: f"+{_percent(SPEED_BOON_SPEED * n)} movement speed",
        icon_painter=_draw_speed_boon),
    "fire_rate_boon": Boon(
        "fire_rate_boon", "Fire Rate Boon",
        "You gain <<+{value} attack speed>> (not with beam weapons).",
        value=lambda n: _percent(FIRE_RATE_BOON_SPEED * n),
        summary=lambda n: f"+{_percent(FIRE_RATE_BOON_SPEED * n)} attack speed",
        icon_painter=_draw_fire_rate_boon),
    "reach_boon": Boon(
        "reach_boon", "Reach Boon",
        "You gain <<+{value} melee reach>>, <<+{arc} slash arc width>> and <<+{width} thrust width>>.",
        value=lambda n: _percent(REACH_BOON_RANGE * n),
        summary=lambda n: (f"+{_percent(REACH_BOON_RANGE * n)} melee reach, "
                           f"+{_percent(REACH_BOON_ARC * n)} slash arc width, "
                           f"+{_percent(REACH_BOON_WIDTH * n)} thrust width"),
        icon_painter=_draw_reach_boon,
        extras=lambda n: {"arc": _percent(REACH_BOON_ARC * n), "width": _percent(REACH_BOON_WIDTH * n)}),
    "cleaving_boon": Boon(
        "cleaving_boon", "Cleaving Boon",
        "You gain <<+{value} slashing weapon damage>>.",
        value=lambda n: _percent(CLEAVING_BOON_DAMAGE * n),
        summary=lambda n: f"+{_percent(CLEAVING_BOON_DAMAGE * n)} slashing weapon damage",
        icon_painter=_draw_cleaving_boon),
    "lunge_boon": Boon(
        "lunge_boon", "Lunge Boon",
        "You gain <<+{value} thrust lunge distance>>.",
        value=lambda n: _percent(LUNGE_BOON_RANGE * n),
        summary=lambda n: f"+{_percent(LUNGE_BOON_RANGE * n)} thrust lunge distance",
        icon_painter=_draw_lunge_boon),
    "melee_boon": Boon(
        "melee_boon", "Melee Boon",
        "You gain <<+{value} melee damage>>.",
        value=lambda n: _percent(MELEE_BOON_DAMAGE * n),
        summary=lambda n: f"+{_percent(MELEE_BOON_DAMAGE * n)} melee damage",
        icon_painter=_draw_melee_boon),
    "bow_boon": Boon(
        "bow_boon", "Bow Boon",
        "You gain <<+{value} bow damage>>.",
        value=lambda n: _percent(BOW_BOON_DAMAGE * n),
        summary=lambda n: f"+{_percent(BOW_BOON_DAMAGE * n)} bow damage",
        icon_painter=_draw_bow_boon),
    "laser_boon": Boon(
        "laser_boon", "Laser Boon",
        "You gain <<+{value} beam weapon damage>>.",
        value=lambda n: _percent(LASER_BOON_DAMAGE * n),
        summary=lambda n: f"+{_percent(LASER_BOON_DAMAGE * n)} beam weapon damage",
        icon_painter=_draw_laser_boon),
    "drawstring_boon": Boon(
        "drawstring_boon", "Drawstring Boon",
        "You gain <<+{value} fully drawn bow damage>>.",
        value=lambda n: _percent(DRAWSTRING_BOON_DAMAGE * n),
        summary=lambda n: f"+{_percent(DRAWSTRING_BOON_DAMAGE * n)} fully drawn bow damage",
        icon_painter=lambda surface, size: _draw_drawstring_boon(surface, size)),
    "defense_boon": Boon(
        "defense_boon", "Defense Boon",
        "You gain <<+{value} damage reduction>>.",
        value=lambda n: _percent(DEFENSE_BOON_REDUCTION * n),
        summary=lambda n: f"+{_percent(DEFENSE_BOON_REDUCTION * n)} damage reduction",
        icon_painter=_draw_defense_boon),
    "resistance_boon": Boon(
        "resistance_boon", "Resistance Boon",
        "You gain <<+{value} ailment duration reduction>> (Burning, Poisoned, Frozen, "
        "Electrified, Wreathed).",
        value=lambda n: _percent(RESISTANCE_BOON_REDUCTION * n),
        summary=lambda n: f"+{_percent(RESISTANCE_BOON_REDUCTION * n)} ailment duration reduction",
        icon_painter=_draw_resistance_boon),
    "skill_boon": Boon(
        "skill_boon", "Skill Boon",
        "You gain {value}, to spend on your skill tree.",
        value=_skill_points,
        summary=lambda n: f"+{_skill_points(n)}",
        icon_painter=_draw_skill_boon, on_grant=_grant_skill_point,
        on_revoke=_revoke_skill_point),
    "crit_rate_boon": Boon(
        "crit_rate_boon", "Critical Rate Boon",
        "You gain <<+{value} critical hit rate>>.",
        value=lambda n: _percent(CRIT_RATE_BOON_RATE * n),
        summary=lambda n: f"+{_percent(CRIT_RATE_BOON_RATE * n)} critical hit rate",
        icon_painter=_draw_crit_rate_boon),
    "crit_damage_boon": Boon(
        "crit_damage_boon", "Critical Damage Boon",
        "You gain <<+{value} critical hit damage>>.",
        value=lambda n: _percent(CRIT_DAMAGE_BOON_DAMAGE * n),
        summary=lambda n: f"+{_percent(CRIT_DAMAGE_BOON_DAMAGE * n)} critical hit damage",
        icon_painter=_draw_crit_damage_boon),
    "team_boon": Boon(
        "team_boon", "Team Boon",
        "Your allies gain <<+{value} damage>>.",
        value=lambda n: _percent(TEAM_BOON_DAMAGE * n),
        summary=lambda n: f"+{_percent(TEAM_BOON_DAMAGE * n)} ally damage",
        icon_painter=_draw_team_boon),
    "hearty_boon": Boon(
        "hearty_boon", "Hearty Companion Boon",
        "Your allies gain <<+{value} max health>> and <<+{reduction} damage reduction>>.",
        value=lambda n: f"{HEARTY_BOON_HEALTH * n}",
        summary=lambda n: (f"+{HEARTY_BOON_HEALTH * n} ally max health, "
                           f"+{_percent(HEARTY_BOON_REDUCTION * n)} ally damage reduction"),
        icon_painter=_draw_hearty_boon,
        extras=lambda n: {"reduction": _percent(HEARTY_BOON_REDUCTION * n)}),
}
# Each Boon's rarity (Weapons.RARITIES), for how often it comes up (random_boons);
# any not listed is Common
BOON_RARITY = {"magic_boon": "rare", "long_dash_boon": "rare", "reach_boon": "rare",
               "beam_cooling_boon": "rare", "crit_rate_boon": "rare", "team_boon": "rare", "hearty_boon": "rare", "skill_boon": "legendary"}
