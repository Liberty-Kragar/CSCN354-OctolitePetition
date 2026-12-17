"""
Progression.py - How much harder (and more rewarding) the game gets the
further the player goes.

`depth` is which dungeon of the run the player is on: 1 for the first, one
more each time they go through a portal into a new dungeon (the portal room's,
or the one that opens after a floor's boss). A new run starts back at 1 (see
Main.new_dungeon); the hidden ??? floor is depth 0, scaled as the first.
Each dungeon past the first adds:

    ENEMY_HEALTH_PER_DEPTH  -- more max health for every enemy
    BOSS_HEALTH_PER_DEPTH   -- more max health for every boss (IS_BOSS)
    ENEMY_DAMAGE_PER_DEPTH  -- more damage taken from enemies and traps
    TRAP_SPEED_PER_DEPTH    -- faster moving traps
    XP_PER_DEPTH            -- more XP per kill
    PRICE_PER_DEPTH         -- higher prices at the merchant (and more
                               gold from every source to match: enemy
                               drops, chests)
    GOLD_SURPLUS_PER_DEPTH  -- and then a little more gold still

and each new tier (Biome.tier_of_floor: floors 6 and 11) multiplies every
price by TIER_PRICE_JUMP on top, with no gold to match.

all added up linearly: on depth 3, enemies have 1 + 2 * 0.10 = 1.2x health.
Except XP, which compounds (on depth 3, (1 + 0.45)^2 = 2.1x XP), to keep
pace with the XP each level needs (Player.XP_MULTIPLIER): a run that
clears most of each floor ends around level 30-33 (with the floors' sizes,
Dungeon.ROOMS_BY_TIER: deeper floors have far more enemies).

Gold and prices start off from GOLD_BASE and PRICE_BASE (on every floor,
the first too); both are 1, so on the first floor every price and every
piece of gold is exactly what its source lists, and the scaling only begins
on the second. Within a tier, every piece of gold (each drop, each chest)
grows with prices, and GOLD_SURPLUS_PER_DEPTH faster on top, so a coin buys
a little more on a tier's last floor than on its first. But each new tier
raises prices by TIER_PRICE_JUMP while gold carries on as before, so a
single drop buys less there: on floor 15, prices are about 5.1x their
listed price but gold only about 2.6x. Deeper floors are much bigger
(Dungeon.ROOMS_BY_TIER) and their enemies carry more, so the player earns
far more gold per floor late in a run. But they can't buy out every shop
and Special Room, and they have to choose what to buy.

Usage:
    Progression.depth = 2
    Progression.enemy_health(30)        # -> 33
    Progression.price(400)              # -> 440 (400 x 1.09)
    Progression.gold(100)               # -> 110 (100 x 1.09 x 1.01)
    Progression.depth = 6               # (Tier 2: x1.5 prices)
    Progression.price(400)              # -> 870 (400 x 1.45 x 1.5)
    Progression.gold(100)               # -> 152 (100 x 1.45 x 1.05)
"""

ENEMY_HEALTH_PER_DEPTH = 0.10
BOSS_HEALTH_PER_DEPTH = 0.10    # Bosses (IS_BOSS) toughen by this instead (as fast as other enemies)
ENEMY_DAMAGE_PER_DEPTH = 0.05
XP_PER_DEPTH = 0.45             # (Compounding: x1.45 each floor)
GOLD_BASE = 1.0                 # All gold this much of what its source says (1: just that)...
PRICE_BASE = 1.0                # All prices this much of their listed price (1: just that)...
PRICE_PER_DEPTH = 0.09          # ...growing this much each floor, and all gold with them...
GOLD_SURPLUS_PER_DEPTH = 0.01   # ...and gold this much more on top, each floor (it outpaces prices within a tier)
TIER_PRICE_JUMP = {1: 1.0, 2: 1.5, 3: 2.25}     # Every price times this in each tier (Biome.tier_of_floor), gold not
TRAP_SPEED_PER_DEPTH = 0.04     # Moving traps (the Rolling Gauntlet's ball, sliding blocks) get faster

depth = 1                       # Which dungeon of the run this is (1 = the first)


def _factor(per_depth):
    """1 on the first floor, plus `per_depth` for each floor past it."""
    return 1.0 + per_depth * (max(1, depth) - 1)     # (The ??? floor, depth 0, as the first)


def enemy_health(amount):
    """An enemy's max health on this floor (not rounded)."""
    return amount * _factor(ENEMY_HEALTH_PER_DEPTH)


def boss_health(amount):
    """A boss's health (one with IS_BOSS: its bar at the bottom of the screen)."""
    return amount * _factor(BOSS_HEALTH_PER_DEPTH)


def enemy_damage(amount):
    """Damage an enemy or trap deals (whole numbers stay whole, at least 1)."""
    return max(1, round(amount * _factor(ENEMY_DAMAGE_PER_DEPTH)))


def trap_speed(amount):
    """How fast a moving trap goes (e.g. the Rolling Gauntlet's ball)."""
    return amount * _factor(TRAP_SPEED_PER_DEPTH)


def xp(amount):
    """XP for a kill: XP_PER_DEPTH more each floor, compounding."""
    return round(amount * (1.0 + XP_PER_DEPTH) ** (max(1, depth) - 1))


def tier_price_jump():
    """What every price is multiplied by for the current floor's tier
    (TIER_PRICE_JUMP; 1 in the first tier and on the ??? floor)."""
    import Biome        # (Here, not at the top: Progression stays importable on its own)
    return TIER_PRICE_JUMP.get(Biome.tier_of_floor(depth), 1.0)


def price_factor():
    """What every price is multiplied by on this floor: PRICE_BASE, growing
    PRICE_PER_DEPTH each floor, times its tier's TIER_PRICE_JUMP."""
    return PRICE_BASE * _factor(PRICE_PER_DEPTH) * tier_price_jump()


def gold_factor():
    """What every piece of gold is multiplied by on this floor: GOLD_BASE,
    growing with prices (PRICE_PER_DEPTH) and GOLD_SURPLUS_PER_DEPTH faster,
    but never with the tier's TIER_PRICE_JUMP."""
    return GOLD_BASE * _factor(PRICE_PER_DEPTH) * _factor(GOLD_SURPLUS_PER_DEPTH)


def gold(amount):
    """Gold from a drop or chest (none stays none)."""
    return max(1, round(amount * gold_factor())) if amount > 0 else 0


def exact_price(amount):
    """A price raised in deeper dungeons like price(), but only rounded to
    the nearest whole gold (the Bone Mender's, the Slot Machine's)."""
    return int(amount * price_factor() + 0.5)


def price(amount):
    """A merchant's price (raised by PRICE_BASE, more each floor, and a
    jump each tier: price_factor), rounded to the nearest 10 (halves up)."""
    return int(amount * price_factor() / 10 + 0.5) * 10
