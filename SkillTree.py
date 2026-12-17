"""
SkillTree.py - Skill trees: branching sets of skills the player unlocks with
skill points (one per level up; see Player.gain_xp).

Every tree is plain data: a SkillTree of Skills, registered in TREES under
its id, in this form:

    TREES["priest"] = SkillTree("Priest", [
        Skill("purity", "Purity", "You gain ...", pos=(1.5, 0)),
        Skill("...", "...", "...", requires=["purity"], pos=(0, 1)),
        ...
    ])

There's one tree per class (the Priest, Scholar, Merchant, Warrior and
Thief: Player.CLASS_TREES). The player has one tree at a time
(Player.skill_tree_id, set from their class by Player.set_class) and a set
of the skill ids they've unlocked. The pause menu (Main.draw_pause_menu)
draws whichever tree that is.

The module holds, in order: the Skill/ActiveSkill/SkillTree classes, each
skill's numbers and the effects of the Active Skills, the trees themselves
(TREES), and the descriptions shown in the menu with the player's current
numbers filled in (describe_skill, describe_active).

Skills
    id          -- short unique name used in code and saves, e.g. "quick_dash"
    name        -- shown in the menu
    description -- what it does (shown when the skill is hovered)
    cost        -- skill points to unlock it (usually 1)
    requires    -- ids of skills that must be unlocked first. A skill with
                   two requirements joins two branches back together.
    pos         -- where it sits in the menu's grid: (column, row). Row 0 is
                   the top; columns can be fractions (e.g. 1.5) to sit a
                   node between two others. The menu scales the grid to fit.
    kind        -- what sort of skill it is, which sets its shape in the
                   menu: "passive" (square), "active" (circle; set
                   automatically for skills with an `active`), "aura"
                   (hexagon: works on enemies within the player's aura,
                   Player.AURA_RADIUS), "upgrade" (diamond: improves
                   another skill) or "split" (square: one half of a split
                   pair, see `excludes`)
    on_unlock   -- function(player) run once when it's unlocked (e.g. more
                   max health)
    requires_any -- ids of skills, at least one of which must be unlocked
                   first (e.g. either half of a split)
    excludes    -- ids of skills that can't be taken alongside this one: a
                   "split" skill is a pair that exclude each other, drawn
                   as two joined shapes with a slash through them. Taking
                   one locks the other for good.
    split_side  -- for a split pair: "left" or "right" (both share `pos`;
                   the menu sets them side by side)
    label       -- the text under it in the menu, if not its name ("" for
                   none; a split pair shows one label for both)
    active      -- for skills that give the player an Active Skill: an
                   ActiveSkill (its cooldown and what using it does). Active
                   Skills go on the number keys in the order they're
                   unlocked (1, 2, ...); see Player.use_active_skill.
    extra_charge -- the id of an Active Skill this one gives one more charge
                   (e.g. Second Pulse: Sanctified Pulse)

Passive skills (no `active`) are applied where they matter, by checking
Player.has_skill(id): see the "Skills" settings in Player.py.
"""

import math
import re
from dataclasses import dataclass, field


@dataclass
class ActiveSkill:
    """What an Active Skill does when its key is pressed.
    cooldown -- seconds before it can be used again (counting down at a
                fifth of the rate in cleared rooms; see Player.update_cooldowns)
    use      -- function(player, game) doing the effect (`game` is the
                running Main.Game, for effects on enemies). Returns a short
                text to show (e.g. "+12 HP"), or None if it couldn't be used
                right now (then no cooldown starts).
    channel  -- seconds the player must channel it first (rooted, in the
                casting pose); the effect happens, and the cooldown starts,
                when the channel finishes. Pressing its key again cancels.
    check    -- function(player) -> bool: whether it's worth starting the
                channel at all (e.g. Prayer of Healing at full health isn't)
    Charges: every Active Skill has one charge, plus one for each unlocked
    skill whose `extra_charge` names it (Second Pulse, Second Prayer). Using
    it spends a charge, which starts recharging at once (taking `cooldown`
    seconds, one charge at a time); it can be used while any charge is left,
    but not twice within Player.SKILL_REUSE_DELAY.
    hold     -- for an aimed skill (Judgement Bolt): when the channel
                finishes it isn't used up; the channel carries on, "ready",
                until the attack button fires it (or its key cancels it). Its
                `use` runs at that point, just to announce it's ready.
    sound    -- name of the sound (see Sound.SOUNDS) played when it's used
    cooldown_on_use -- False for skills that are "armed" by their key and
                go off later (Judgement Bolt): the cooldown then starts when
                Player.start_cooldown is called instead"""
    cooldown: float
    use: object
    sound: str = "skill_unlock"
    cooldown_on_use: bool = True
    channel: float = 0.0
    check: object = None
    hold: bool = False
    charges: int = 1                # Charges it starts with (Dimensional Warp: 2)


@dataclass
class Skill:
    id: str
    name: str
    description: str
    pos: tuple
    requires: list = field(default_factory=list)
    cost: int = 1
    active: object = None           # An ActiveSkill, for skills used with a key
    kind: str = None                # "passive", "active", "aura", "upgrade" or "split"
    on_unlock: object = None        # function(player) run when it's unlocked
    excludes: list = field(default_factory=list)
    requires_any: list = field(default_factory=list)
    split_side: str = None          # "left"/"right" for a split pair
    label: str = None               # Menu label, if not the name
    extra_charge: str = None        # An Active Skill this gives one more charge

    def __post_init__(self):
        if self.kind is None:
            self.kind = "active" if self.active is not None else "passive"


class SkillTree:
    """A named set of skills, linked by their `requires`."""

    def __init__(self, name, skills):
        self.name = name
        self.skills = {}
        for skill in skills:
            if skill.id in self.skills:
                raise ValueError(f"Tree '{name}': two skills called '{skill.id}'")
            self.skills[skill.id] = skill
        for skill in skills:
            missing = [r for r in list(skill.requires) + list(skill.requires_any)
                       if r not in self.skills]
            if missing:
                raise ValueError(f"Tree '{name}': '{skill.id}' requires unknown {missing}")

    def __iter__(self):
        return iter(self.skills.values())

    def __getitem__(self, skill_id):
        return self.skills[skill_id]

    def links(self):
        """(from skill, to skill) for every requirement: the tree's branches."""
        return [(self.skills[r], skill) for skill in self
                for r in list(skill.requires) + list(skill.requires_any)]

    def roots(self):
        """Skills with no requirements (where the tree starts)."""
        return [s for s in self if not s.requires and not s.requires_any]

    def prerequisites_met(self, skill_id, unlocked):
        skill = self.skills[skill_id]
        return (all(r in unlocked for r in skill.requires)
                and (not skill.requires_any or any(r in unlocked for r in skill.requires_any)))

    def status(self, skill_id, unlocked, points):
        """"unlocked", "available" (can be bought now), "unaffordable"
        (requirements met, not enough points), "locked" (requirements
        not met yet) or "excluded" (the other half of its split was taken)."""
        if skill_id in unlocked:
            return "unlocked"
        if any(other in unlocked for other in self.skills[skill_id].excludes):
            return "excluded"
        if not self.prerequisites_met(skill_id, unlocked):
            return "locked"
        if points < self.skills[skill_id].cost:
            return "unaffordable"
        return "available"

    def can_unlock(self, skill_id, unlocked, points):
        return self.status(skill_id, unlocked, points) == "available"


# --------------------------------------------------------------------------- #
# Active Skill effects
# --------------------------------------------------------------------------- #
PRAYER_HEAL_SHARE = 0.30        # Prayer of Healing restores this share of missing health...
PRAYER_HEAL_SHARE_IMPROVED = 0.40   # ...or this much with Improved Prayer I
PRAYER_HEAL_SHARE_IMPROVED_2 = 0.50 # ...or this much with Improved Prayer II
PRAYER_COOLDOWN = 100.0
PRAYER_CHANNEL = 1.0            # Seconds of channeling before it takes effect
PURGING_PRAYER_TIME = 10.0        # Purging Prayer: seconds of extra damage after praying


def prayer_of_healing(player):
    """Recover PRAYER_HEAL_SHARE of missing health (PRAYER_HEAL_SHARE_IMPROVED
    with Improved Prayer I, PRAYER_HEAL_SHARE_IMPROVED_2 with Improved Prayer
    II). Not usable at full health."""
    missing = player.max_health - player.health
    if missing <= 0:
        return None
    if player.has_skill("improved_prayer_2"):
        share = PRAYER_HEAL_SHARE_IMPROVED_2
    elif player.has_skill("improved_prayer_1"):
        share = PRAYER_HEAL_SHARE_IMPROVED
    else:
        share = PRAYER_HEAL_SHARE
    amount = max(1, math.ceil(missing * share))
    player.heal(amount)
    return f"+{amount} HP"


def can_pray(player):
    """Prayer of Healing is worth channeling: there's health to recover, or
    (with Cleansing Prayer) a status to cure."""
    curable = bool(player.statuses) and player.has_skill("cleansing_prayer")
    return player.health < player.max_health or curable


def prayer_of_healing_full(player, game=None):
    """Prayer of Healing, when its channel finishes. With Cleansing Prayer it also
    ends every status effect (and is usable at full health if there's one
    to cure); with Purging Prayer the player deals more damage for a while,
    and with Benediction their aura is bigger for a while."""
    if not can_pray(player):
        return None
    cured = bool(player.statuses) and player.has_skill("cleansing_prayer")
    text = prayer_of_healing(player) if player.health < player.max_health else None
    if cured:
        player.clear_statuses()
        text = f"{text}, cured" if text else "Cured"
    if player.has_skill("purging_prayer"):
        player.buffs["purging_prayer"] = PURGING_PRAYER_TIME
    if player.has_skill("benediction"):
        player.buffs["benediction"] = BENEDICTION_TIME
    return text


JUDGEMENT_BOLT_COOLDOWN = 40.0
JUDGEMENT_BOLT_DAMAGE = 48      # To every enemy in its path (then executes those left low)
JUDGEMENT_BOLT_CHANNEL = 0.5    # Seconds of channeling before the bolt can be fired
QUICK_JUDGEMENT_COOLDOWN = 0.7  # Quick Judgement: Judgement Bolt's cooldown is this much


def judgement_bolt(player, game=None):
    """Judgement Bolt's wind-up is done: it's ready. Aiming it is a held
    channel (see ActiveSkill.hold) the whole time; the next attack fires it
    (Main.fire_judgement_bolt), which ends the channel and starts the
    cooldown."""
    return "Judgement Bolt"


# Merchant
WEALTH_APLENTY_ITEM_ODDS = 0.5          # Wealth Aplenty: a reward chest holds a weapon or a potion
                                        # this much as often (the rest is gold)...
WEALTH_APLENTY_GOLD = 2                 # ...and a chest's gold is this many times as much
WINDFALL_COOLDOWN = 200.0
WINDFALL_CHANNEL = 1.0
GOLDEN_SHIELD_GOLD = 500                # Golden Shield: a stack for every this much gold...
GOLDEN_SHIELD_REDUCTION = 0.01          # ...each this much less damage taken


def windfall(player, game=None):
    """Windfall's channel is done: it's ready (every enemy but a boss
    outlined); clicking one pays out its gold (Main.use_windfall), which
    ends the channel and starts the cooldown."""
    return "Windfall"


# Sanctified Pulse
PULSE_COOLDOWN = 80.0
PULSE_CHANNEL = 0.6
PULSE_RADIUS_TILES = 8
PULSE_DAMAGE = 30
PULSE_FORCE = 650               # Light's push: speed given to enemies (pixels/second)
PULSE_PULL_STOP_TILES = 1.0     # Dark's pull draws enemies in to about this far from you
EMPOWERED_PULSE_DAMAGE = 1.15   # Empowered Pulse: Sanctified Pulse's damage times this
STAGGER_TIME = 0.5              # Staggering Pulse: seconds enemies (not bosses) are Stunned
MALEDICTION_DAMAGE = 0.20       # Malediction: extra Active Skill damage to enemies in the aura
BENEDICTION_AURA = 0.30         # Benediction: the aura is this much bigger...
BENEDICTION_TIME = 10.0         # ...for this long after Prayer of Healing
# Angelic Armor
ANGELIC_ARMOR_COOLDOWN = 120.0
ANGELIC_ARMOR_CHANNEL = 1.2
ANGELIC_ARMOR_SHIELD = 0.40     # Shield gained: this share of max health
ANGELIC_ARMOR_REDUCTION = 0.20  # While any shield is left: this much damage reduction...
ANGELIC_ARMOR_DAMAGE = 0.20     # ...and this much more damage (normal attacks and Active Skills)
ANGELIC_ARMOR_DECAY = 3.0       # The shield loses a point every this many seconds


def angelic_armor(player, game=None):
    """Angelic Armor's channel is done: the player gains a shield of
    ANGELIC_ARMOR_SHIELD of their max health (it doesn't stack: a fresh
    one only tops an old one up). See Player.gain_shield."""
    amount = max(1, round(player.max_health * ANGELIC_ARMOR_SHIELD))
    player.gain_shield(amount)
    return f"+{amount} Shield"
# Fireball (Scholar)
FIREBALL_COOLDOWN = 50.0
FIREBALL_CHANNEL = 0.5          # Seconds of channeling before the fireball can be thrown
FIREBALL_RADIUS_TILES = 2       # It hurts every enemy within this many tiles of where it lands
FIREBALL_DAMAGE = 40            # ...this much (more with Powerful Orb)


def fireball(player, game=None):
    """Fireball's wind-up is done: it's ready, and a target follows the
    cursor. Like Judgement Bolt it's a held channel (ActiveSkill.hold); the
    next attack throws it (Main.throw_fireball), which ends the channel and
    starts the cooldown."""
    return "Fireball"


POWERFUL_ORB_DAMAGE = 0.2       # Powerful Orb I: Fireball deals 20% more damage...
POWERFUL_ORB_2_DAMAGE = 0.2     # ...and Powerful Orb II another 20% (40% in all)

INFERNO_ORB_BURN = 2.0          # Inferno Orb: Immolation Orb's burn lasts this many times as long

GREATER_ORB_RADIUS_TILES = 4    # Greater Orb: Fireball's blast reaches this far instead
GRAND_ORB_RADIUS_TILES = 6      # Grand Orb: ...and this far
GRAND_ORB_DAMAGE = 0.1          # ...and Fireball deals another 10% more (50% with both Powerful Orbs)

# Aura of Strategy (Scholar)
AURA_OF_STRATEGY_DAMAGE = 0.2   # Active Skills deal 20% more while no enemy is in the aura

# Desperate Arms (Scholar)
DESPERATE_ARMS_SPEED = 0.2      # Normal attacks 20% faster while every Active Skill is out of charges

# Quickened Casting (Scholar)
QUICKENED_CASTING_CHANNEL = 0.5     # Every Active Skill's channel takes this much as long

# Repulsive Bolt (Scholar)
REPULSIVE_BOLT_KNOCKBACK = 0.25     # Lightning Bolt knocks enemies back 25% harder

# Aged Wisdom (Scholar)
AGED_WISDOM_BONUS = 0.01        # +1% movement speed and normal attack damage per floor cleared...
IMPROVED_WISDOM_BONUS = 0.02    # ...or +2% per floor with Improved Wisdom

# Lightning Bolt (Scholar)
LIGHTNING_BOLT_COOLDOWN = 80.0
LIGHTNING_BOLT_DAMAGE = 80      # To every enemy in its path
LIGHTNING_BOLT_CHANNEL = 0.5    # Seconds of channeling before the bolt can be fired


def lightning_bolt(player, game=None):
    """Lightning Bolt's wind-up is done: it's ready (a held channel, like
    Judgement Bolt's); the next attack fires it (Main.fire_lightning_bolt)."""
    return "Lightning Bolt"


# Warrior's Resilience (Warrior)
WARRIORS_RESILIENCE = 0.10      # 10% less damage taken (adds up with other reductions)

# Counter-Offensive (Warrior)
COUNTER_OFFENSIVE_DAMAGE = 0.10     # Normal attacks deal this much more...
COUNTER_OFFENSIVE_TIME = 5.0        # ...for this long after a hit (not Burning or Poison ticks)

# Flash Step (Warrior)
FLASH_STEP_COOLDOWN = 40.0
FLASH_STEP_CHANNEL = 0.5
FLASH_STEP_CHARGES = 2
FLASH_STEP_RANGE_TILES = 10     # How far the dash can carry the player (further with Long Dash Boons)
FLASH_STEP_SPEED = 1600         # Pixels/second the dash covers
FLASH_STEP_DAMAGE = 30          # The slash, if the dash runs into an enemy...
FLASH_STEP_SLASH = {"arc": 100, "reach": 1.9, "inner": 14, "time": 0.16}   # ...(a Longsword's: 80, 1.8)
FLASH_STEP_SLASH_FPS = 20       # Row 5, frames 3-8, as it slashes

# Melee Counter, Kill Streak, Moment of Peace, Aura of Challenge (Warrior)
MELEE_COUNTER_BONUS = 1.0       # Counter-Offensive's bonus is this much more effective for melee weapons
KILL_STREAK_CHARGE = 0.5        # Charges Flash Step gets back when its slash defeats an enemy
MOMENT_OF_PEACE_HEAL = 0.05     # Share of max health recovered at the end of each floor
AURA_OF_CHALLENGE_DAMAGE = 0.05     # Normal attack damage for each enemy in the aura...
AURA_OF_CHALLENGE_ENEMIES = 3       # ...counting up to this many

# Skill / Speed / Critical / Enduring Counter, Way of Steel / Aiming, Frenzied Focus (Warrior)
SKILL_COUNTER_BONUS = 1.0       # Counter-Offensive's bonus works for Active Skills, this much more effective
SPEED_COUNTER_SPEED = 0.20      # Speed Counter: Counter-Offensive also gives this much movement speed
CRITICAL_COUNTER_RATE = 0.10    # Critical Counter: Counter-Offensive also gives this much crit rate...
CRITICAL_COUNTER_DAMAGE = 0.20  # ...and this much crit damage
ENDURING_COUNTER_TIME = 10.0    # Enduring Counter: Counter-Offensive lasts this long instead
WAY_OF_STEEL_DAMAGE = 0.05      # Way of Steel: melee weapons deal this much more
WAY_OF_AIMING_DAMAGE = 0.05     # Way of Aiming: ranged weapons (guns, bows, staves, beams) deal this much more
FRENZIED_FOCUS_TIME = 1.0       # Frenzied Focus: each enemy defeated during Intense Focus adds this many seconds

# Tier 6 (Warrior)
PREDICTIVE_COUNTER_TIME = 15.0      # Predictive Counter: seconds in combat without being hit to ready it...
PREDICTIVE_COUNTER_REDUCTION = 0.30 # ...then the next hit has this much more damage reduction...
PREDICTIVE_COUNTER_BOOST = 1.0      # ...and the Counter-Offensive it sets off is this much stronger (all its bonuses)
CEASELESS_AGGRESSION_SPEED = 0.10   # Ceaseless Aggression: attack speed
FLOW_OF_BATTLE_DAMAGE = 0.10        # Flow of Battle: normal attack damage...
FLOW_OF_BATTLE_TIME = 5.0           # ...for this long after using an Active Skill
RESTORATIVE_FOCUS_HEAL = 0.20       # Restorative Focus: share of missing health recovered
RAGING_FOCUS_COST = 0.10            # Raging Focus: share of max health lost...
RAGING_FOCUS_BOOST = 1.0            # ...and Intense Focus's bonuses this much stronger
SHINJU_COOLDOWN = 100.0             # Shinjumonjigiri
SHINJU_CHANNEL = 1.0
SHINJU_SLASH_DAMAGE = 60            # The slash through the cone...
SHINJU_CONE_TILES = 3.5             # ...a short cone, this far out...
SHINJU_CONE_ANGLE = 70              # ...and wide: this many degrees either side of the aim
SHINJU_BLADE_DAMAGE = 45            # The beam blade along the aim line...
SHINJU_BLADE_SPEED = 900            # ...flying this fast (pixels/second), through enemies and walls...
SHINJU_BLADE_RADIUS = 22            # ...hitting what comes within this of its middle


# Tier 7 (Warrior)
PARRY_COOLDOWN = 60.0               # Ultimate Parry
PARRY_CHANNEL = 0.2
PARRY_GUARD_TIME = 1.0              # Seconds the guard's held, waiting for a hit...
PARRY_DAMAGE = 2.0                  # ...struck back for this many times the hit's damage...
PARRY_RIPOSTE_FPS = 20              # ...row 5, frames 2-8, as it does
COMBO_STEP_TIME = 5.0               # Combo Step: after Shinjumonjigiri, the next Flash Step is free for this long
REDIRECTED_POWER_STEP = 5           # Redirected Power: +1% Shinjumonjigiri damage for each this much
                                    # damage taken while channeling or aiming it
FINAL_FOCUS_TIME = 5.0              # Final Focus: seconds of damage immunity
ODDS_BOSS_WEIGHT = 3                # No Matter the Odds: a boss counts as this many enemies in the aura...
ODDS_RECHARGE = 0.10                # ...and Active Skills recharge this much faster for each (up to 3)


def ultimate_parry(player, game=None):
    """Ultimate Parry, when its channel finishes: the guard goes up for
    PARRY_GUARD_TIME (Player.start_parry; what a hit then does: take_damage)."""
    player.start_parry()
    return "Ultimate Parry"


def clear_frozen(player):
    """Hardy Constitution's on_unlock: any Frozen thaws at once."""
    player.statuses.pop("frozen", None)


def shinjumonjigiri(player, game=None):
    """Shinjumonjigiri's wind-up is done: it's ready (a held channel, like
    Frigid Wave's): its cone and aim line follow the cursor, and the next
    attack slashes and sends the blade (Main.fire_shinjumonjigiri)."""
    return "Shinjumonjigiri"
# Through the Fire and Flames, Intense Focus (Warrior)
FIRE_AND_FLAMES_DAMAGE = 0.5    # Flash Step's slash deals this much more after its dash dodged a hit
INTENSE_FOCUS_COOLDOWN = 180.0
INTENSE_FOCUS_CHANNEL = 1.5
INTENSE_FOCUS_TIME = 45.0       # Seconds it lasts...
INTENSE_FOCUS_REDUCTION = 0.15  # ...with this much damage reduction...
INTENSE_FOCUS_DAMAGE = 0.15     # ...and this much more damage (normal attacks and Active Skills)


def intense_focus(player, game=None):
    """Intense Focus, when its channel finishes: INTENSE_FOCUS_TIME seconds
    of damage reduction and more damage (the "intense_focus" buff)."""
    player.buffs["intense_focus"] = INTENSE_FOCUS_TIME
    if player.has_skill("restorative_focus"):
        before = player.health                      # Restorative Focus: some missing health back
        player.heal(round((player.max_health - player.health) * RESTORATIVE_FOCUS_HEAL))
        if player.health > before:
            return f"Intense Focus (+{player.health - before} HP)"
    if player.has_skill("raging_focus"):
        lost = min(round(player.max_health * RAGING_FOCUS_COST), player.health - 1)   # (Never fatal)
        if lost > 0:
            player.health -= lost                   # Raging Focus: its price, in health
            return f"Raging Focus (-{lost} HP)"
    return "Intense Focus"


def flash_step(player, game=None):
    """Flash Step's wind-up is done: it's ready (a held channel, like
    Judgement Bolt's): the view dims, enemies are outlined, and a line of
    sight FLASH_STEP_RANGE_TILES long follows the cursor. The next attack
    dashes along it (Main.fire_flash_step)."""
    return "Flash Step"

# Avoidance (Scholar)
AVOIDANCE_TIME = 2.5            # Seconds of the speed bonus after dashing through harm
AVOIDANCE_SPEED_BONUS = 0.05    # +5% movement speed

# Frigid Wave (Scholar)
FRIGID_WAVE_COOLDOWN = 90.0
FRIGID_WAVE_CHANNEL = 1.0       # Seconds of channeling before the wave can be sent
FRIGID_WAVE_DAMAGE = 20         # To every enemy in the cone (Sanctified Pulse deals 30)
FRIGID_WAVE_RANGE_TILES = 5     # How far the cone's far edge reaches
FRIGID_WAVE_ANGLE = 35          # Degrees either side of the aim the cone spreads
FRIGID_WAVE_FROZEN_TIME = 3.0   # Seconds enemies (not bosses) stay Frozen: slower walking
EXPANSIVE_WAVE_ANGLE = 45       # Expansive Wave: the cone spreads this far either side...
EXPANSIVE_WAVE_RANGE_TILES = 7  # ...and reaches this far
GLACIAL_WAVE_FROZEN = 2.0       # Glacial Wave: Frozen lasts this many times as long
PROPELLING_WAVE_DAMAGE = 0.5    # Propelling Wave: its thin wave deals this share of the wave's damage


def frigid_wave(player, game=None):
    """Frigid Wave's wind-up is done: it's ready, and its cone follows the
    cursor (a held channel, like Judgement Bolt's); the next attack sends
    it (Main.fire_frigid_wave)."""
    return "Frigid Wave"


# Dimensional Warp (Scholar)
DIMENSIONAL_WARP_COOLDOWN = 50.0
DIMENSIONAL_WARP_CHANNEL = 0.6
DIMENSIONAL_WARP_CHARGES = 2


def dimensional_warp(player, game=None):
    """Dimensional Warp's wind-up is done: it's ready, and a target the size
    of the player follows the cursor (a held channel, like Fireball's); the
    next attack teleports them there (Main.fire_dimensional_warp)."""
    return "Dimensional Warp"


def clear_burning(player):
    """Flameproof Robes' on_unlock: any burn goes out at once."""
    player.statuses.pop("burning", None)
    player.burn_ticks_left = 0


# Tireless Scholar (Scholar)
TIRELESS_SCHOLAR_SPEED = 0.10   # +10% movement speed

# Thief's Swiftness (Thief)
THIEFS_SWIFTNESS_SPEED = 0.10   # +10% movement speed

# Getaway (Thief)
GETAWAY_DASH_REDUCTION = 0.10   # +10% dash cooldown reduction (adds up with Blessed Dash's)

# Trap Disarm (Thief)
TRAP_DISARM_REDUCTION = 0.50    # +50% damage reduction against traps (anything a trap room's trap does)

# Vanish (Thief)
VANISH_COOLDOWN = 60.0
VANISH_CHANNEL = 1.0
VANISH_TIME = 10.0              # Seconds invisible (the "vanish" buff), unless it's broken sooner


def vanish(player, game=None):
    """Vanish, when its channel finishes: VANISH_TIME seconds of
    invisibility (the "vanish" buff: Player.invisible). Regular enemies
    (not bosses) act as if the player isn't there (Enemy.update). Using an
    Active Skill or attacking ends it early (Player.break_vanish)."""
    player.buffs["vanish"] = VANISH_TIME
    return "Vanished"


# Can't Catch Me (Thief)
CANT_CATCH_ME_TIME = 10.0       # Seconds without taking damage (any: hits, Burning, Poison)...
CANT_CATCH_ME_SPEED = 0.10      # ...then this much more movement speed, until the next damage

# Pilfer (Thief)
PILFER_GOLD = 0.10              # Enemies and bosses drop this much more gold (when they drop any)

# Aura of Hindering (Thief)
AURA_OF_HINDERING_SLOW = 0.10       # Enemies inside the aura walk this much slower...
AURA_OF_HINDERING_AILMENT = 0.10    # ...and their ailments last this much longer: Frozen, Stunned
                                    # and Enfeebled wear off slower; Burning and Poisoned get this
                                    # much more ticks (Enemy.ticks_after)

# Mug (Thief)
MUG_CHANCE = 0.10               # A beaten enemy drops a random potion this often

# Debilitating Bomb (Thief)
DEBILITATING_BOMB_COOLDOWN = 75.0
DEBILITATING_BOMB_CHANNEL = 1.0
DEBILITATING_BOMB_RADIUS_TILES = 2  # Enemies within this many tiles of where it lands are
                                    # Enfeebled (Enemy.set_enfeebled: they deal less damage a while)


def debilitating_bomb(player, game=None):
    """Debilitating Bomb's wind-up is done: like Fireball, it's a held
    channel, its target following the cursor; the next attack throws it
    (Main.throw_bomb), which ends the channel and starts the cooldown."""
    return "Debilitating Bomb"


# Shielded Shadows (Thief)
SHIELDED_SHADOWS_SHIELD = 0.05          # While invisible: a shield of this share of max health...
SHIELDED_SHADOWS_INTERVAL = 2.0         # ...every this many seconds (stacking on its own)

# Run and Gun (Thief)
RUN_AND_GUN_SPEED = 0.10        # While Can't Catch Me's on: this much faster attacks too

# Weakening Darkness (Thief)
WEAKENING_DARKNESS_TIME = 5.0       # Seconds an enemy must stay inside the aura...
WEAKENING_DARKNESS_ENFEEBLE = 5.0   # ...then it's Enfeebled this long (kept topped up while it stays)

# Explosive Bomb / Lingering Bomb (Thief)
EXPLOSIVE_BOMB_DAMAGE = 30          # Debilitating Bomb's burst hurts this much (Active Skill damage)
LINGERING_BOMB_TIME = 10.0          # The smoke cloud it leaves lasts this long...
LINGERING_BOMB_ENFEEBLE = 10.0      # ...Enfeebling whatever's in it for this long

# Sixth Sense (Thief)
SIXTH_SENSE_START = 5           # Stacks gained when a fight starts...
SIXTH_SENSE_DODGE = 1           # ...and each dash (or Flash Step) through something that would have hurt
SIXTH_SENSE_COST = 15           # A hit that would land spends this many to be ignored instead

# Prey on the Weak (Thief)
PREY_ON_THE_WEAK_DAMAGE = 0.10  # More damage (all of it) against enemies with any ailment

# Defense From the Weak (Thief)
DEFENSE_FROM_THE_WEAK_REDUCTION = 0.10  # Less damage from enemies with any ailment (blows and shots)

# Dark Night (Thief)
DARK_NIGHT_COOLDOWN = 120.0
DARK_NIGHT_CHANNEL = 1.0
DARK_NIGHT_RANGE_TILES = 6      # The enemy chosen must be within this many tiles
DARK_NIGHT_DAMAGE = 100
DARK_NIGHT_STUN = 5.0           # Seconds it's Stunned (not a boss)


def dark_night(player, game=None):
    """Dark Night's channel is done: like Windfall it's held, every enemy in
    range marked; the next click on one strikes it (Main.use_dark_night),
    which ends the channel and starts the cooldown."""
    return "Dark Night"


# Improved Sense (Thief)
IMPROVED_SENSE_DODGE = 2        # Sixth Sense stacks per dodge, instead of SIXTH_SENSE_DODGE

# Assassinate (Thief)
ASSASSINATE_COOLDOWN = 200.0
ASSASSINATE_CHANNEL = 0.6
ASSASSINATE_DAMAGE = 40         # Each of its hits (Active Skill damage, worked out hit by hit)...
ASSASSINATE_HITS = 3            # ...this many: the slash (row 5 of the sheet) played this many times
ASSASSINATE_FPS = 20            # The slash's frames per second
ASSASSINATE_HIT_FRAME = 2       # Each slash lands on this frame (the first with the blade's trail)


def assassinate(player, game=None):
    """Assassinate's channel is done: like Windfall it's held, every enemy
    that's missing health marked; the next click on one starts the strike
    (Main.use_assassinate), which ends the channel and starts the cooldown."""
    return "Assassinate"


# Encroaching Night / Lancing Night (Thief)
ENCROACHING_NIGHT_RANGE_TILES = 10  # Dark Night's reach, instead of DARK_NIGHT_RANGE_TILES
LANCING_NIGHT_RADIUS_TILES = 3      # Every other enemy this near the one struck...
LANCING_NIGHT_SHARE = 0.5           # ...takes this share of its damage, and is Stunned this share as long

# Bigger Bomb (Thief)
BIGGER_BOMB_RADIUS_TILES = 4    # Debilitating Bomb's burst (and Lingering Bomb's cloud) reach

# Death Shadow (Thief)
DEATH_SHADOW_FACTOR = 3         # The attack that ends invisibility deals this many times its
                                # damage, if that much would defeat what it hits

# Rushing Shadows / Stunning Shadows (Thief)
RUSHING_SHADOWS_SPEED = 0.20        # While invisible: this much faster movement
STUNNING_SHADOWS_TIME = 3.0         # The attack that ends invisibility stuns what it hits this long

# Stealth Strike (Thief)
STEALTH_STRIKE_DAMAGE = 0.50    # A normal attack made while invisible (Vanish) deals this much more...
STEALTH_STRIKE_MELEE = 1.00     # ...or this much more with a melee weapon

# Compressed Cooldown (Scholar)
COMPRESSED_COOLDOWN = 0.9       # Every Active Skill's cooldown is this much as long

# Stunning Bolt (Scholar)
STUNNING_BOLT_TIME = 1.0        # Seconds enemies (not bosses) hit by Lightning Bolt are Stunned

BUFF_TIMES = {"purging_prayer": PURGING_PRAYER_TIME, "benediction": BENEDICTION_TIME,
              "avoidance": AVOIDANCE_TIME, "counter_offensive": COUNTER_OFFENSIVE_TIME,
              "intense_focus": INTENSE_FOCUS_TIME, "flow_of_battle": FLOW_OF_BATTLE_TIME,
              "combo_step": COMBO_STEP_TIME, "final_focus": FINAL_FOCUS_TIME,
              "vanish": VANISH_TIME}


def sanctified_pulse(player, game=None):
    """When the channel finishes: every enemy within PULSE_RADIUS_TILES
    takes PULSE_DAMAGE and is pulled in (Dark Vestments) or shoved away
    (Light Vestments). See Main.sanctified_pulse."""
    if game is None:
        return None
    return game.sanctified_pulse()


def clear_poison(player):
    """Pure Spirit's on_unlock: any poison wears off at once."""
    player.statuses.pop("poisoned", None)


def raise_max_health(amount):
    """An on_unlock: `amount` more max health (and that much healed, so the
    new health isn't empty)."""
    def unlock(player):
        player.max_health += amount
        player.heal(amount)
    return unlock


# --------------------------------------------------------------------------- #
# The trees. Each class has one (Player.skill_tree_id, from
# Player.CLASS_TREES); "priest" is the default.
# --------------------------------------------------------------------------- #
TREES = {
    "priest": SkillTree("Priest", [
        # Tier 1
        Skill("purity", "Purity",
              "You gain <<+10% negative status effect duration reduction>>.", pos=(1.5, 0)),
        # Tier 2
        Skill("vestments", "Vestments",
              "While at half health or more, you gain <<+10% damage reduction>>.",
              requires=["purity"], pos=(0, 1)),
        Skill("divine_messenger", "Divine Messenger",
              "You gain <<+10% movement speed>>.",
              requires=["purity"], pos=(1.5, 1)),
        Skill("prayer_of_healing", "Prayer of Healing",
              "Active Skill: Recover 30% of missing health.\n"
              "100s Cooldown (1s Channel).",
              requires=["purity"], pos=(3, 1),
              active=ActiveSkill(cooldown=PRAYER_COOLDOWN, use=prayer_of_healing_full,
                                 sound="small_heal", channel=PRAYER_CHANNEL, check=can_pray)),
        # Tier 3
        Skill("sanctified_health_1", "Sanctified Health I",
              "You gain <<+30 max health>>.",
              requires=["vestments"], pos=(0, 2), on_unlock=raise_max_health(30)),
        Skill("blessed_dash", "Blessed Dash",
              "While at half health or more, you gain <<+20% dash cooldown reduction>>.",
              requires=["vestments", "divine_messenger"], pos=(0.75, 2)),
        Skill("aura_of_alacrity", "Aura of Alacrity",
              "Aura: you gain up to <<+10% movement speed>>, scaling with the enemies "
              "inside your aura (all of it with 3 or more).",
              requires=["divine_messenger"], pos=(2.25, 2), kind="aura"),
        Skill("improved_prayer_1", "Improved Prayer I",
              "Upgrade: Prayer of Healing recovers 40% of missing health instead of 30%.",
              requires=["prayer_of_healing"], pos=(3, 2), kind="upgrade"),
        # Tier 4
        Skill("sanctified_health_2", "Sanctified Health II",
              "You gain another <<+30 max health>>.",
              requires=["sanctified_health_1"], pos=(-0.375, 3),
              on_unlock=raise_max_health(30)),
        Skill("sacred_arms", "Sacred Arms",
              "While at half health or more, you gain <<+10% attack speed>>.",
              requires=["sanctified_health_1", "blessed_dash"], pos=(0.375, 3)),
        Skill("judgement_bolt", "Judgement Bolt",
              "Active Skill: Channel to ready a bolt that replaces normal attack "
              "and highlights enemies.\n"
              f"Attack: Fire a thin beam that deals {JUDGEMENT_BOLT_DAMAGE} damage to every "
              "enemy in the bolt's path, executing enemies at 50% health or less.\n"
              "40s Cooldown (0.5s Channel). \nActivate Skill again to stop aiming.",
              requires=["aura_of_alacrity"], pos=(2.25, 3), cost=2,
              active=ActiveSkill(cooldown=JUDGEMENT_BOLT_COOLDOWN, use=judgement_bolt,
                                 sound="menu_select", cooldown_on_use=False,
                                 channel=JUDGEMENT_BOLT_CHANNEL, hold=True)),
        Skill("cleansing_prayer", "Cleansing Prayer",
              "Upgrade: Prayer of Healing also ends every status effect on you.",
              requires=["improved_prayer_1"], pos=(3, 3), kind="upgrade"),
        # Tier 5
        Skill("radiant_purity", "Radiant Purity",
              "Upgrade: while at half health or more, you gain <<+20% negative status effect "
              "duration reduction>> from Purity, instead of +10%.",
              requires=["sacred_arms", "sanctified_health_2"], pos=(0, 4), kind="upgrade"),
        Skill("dark_vestments", "Dark Vestments",
              "Split Skill (take this or Light Vestments, not both): you gain <<+10% effectiveness>> "
              "on Vestments, Blessed Dash, Sacred Arms and Radiant Purity, "
              "but they work only at a quarter of your health or less (instead of half or more).",
              requires=["sacred_arms"], pos=(1.0, 4), cost=2, kind="split",
              excludes=["light_vestments"], split_side="left",
              label="Dark / Light Vestments"),
        Skill("light_vestments", "Light Vestments",
              "Split Skill (take this or Dark Vestments, not both): you gain <<+5% effectiveness>> "
              "on Vestments, Blessed Dash, Sacred Arms and Radiant Purity, "
              "still at half health or more.",
              requires=["sacred_arms"], pos=(1.0, 4), cost=2, kind="split",
              excludes=["dark_vestments"], split_side="right", label=""),
        Skill("quick_judgement", "Quick Judgement",
              "Upgrade: you gain <<+30% Judgement Bolt cooldown reduction>>.",
              requires=["blessed_dash", "judgement_bolt"], pos=(1.6, 4), kind="upgrade"),
        Skill("burning_judgement", "Burning Judgement",
              "Upgrade: enemies hit by Judgement Bolt start Burning.",
              requires=["judgement_bolt", "cleansing_prayer"], pos=(2.6, 4), kind="upgrade"),
        Skill("improved_prayer_2", "Improved Prayer II",
              "Upgrade: Prayer of Healing recovers 50% of your missing health.",
              requires=["cleansing_prayer"], pos=(3.4, 4), kind="upgrade"),
        # Tier 6
        Skill("pure_spirit", "Pure Spirit",
              "You can't be Poisoned.",
              requires=["radiant_purity"], pos=(-0.35, 5), cost=2, on_unlock=clear_poison),
        Skill("sanctified_health_3", "Sanctified Health III",
              "You gain another <<+30 max health>>.",
              requires_any=["dark_vestments", "light_vestments"], pos=(0.3, 5),
              on_unlock=raise_max_health(30)),
        Skill("sanctified_pulse", "Sanctified Pulse",
              f"Active Skill: Release a pulse that deals {PULSE_DAMAGE} damage to every enemy "
              "within 8 tiles.\n"
              "With Dark Vestments it pulls them toward you; with Light Vestments "
              "it shoves them away.\n"
              "80s Cooldown (0.6s Channel).",
              requires_any=["dark_vestments", "light_vestments"], pos=(0.95, 5), cost=2,
              active=ActiveSkill(cooldown=PULSE_COOLDOWN, use=sanctified_pulse,
                                 sound="orb_burst", channel=PULSE_CHANNEL)),
        Skill("holy_channeling", "Holy Channeling",
              "While channeling an Active Skill (or aiming Judgement Bolt), you gain "
              "<<+50% damage reduction>>.",
              requires_any=["dark_vestments", "light_vestments"], pos=(1.6, 5)),
        Skill("hallowed_ground", "Hallowed Ground",
              "Upgrade: against enemies inside your Aura of Alacrity, and shots they "
              "fire from inside it, you gain <<+25% damage reduction>>.",
              requires=["burning_judgement"], pos=(2.35, 5), kind="upgrade"),
        Skill("purging_prayer", "Purging Prayer",
              "Upgrade: for 10 seconds after Prayer of Healing, you gain "
              "<<+10% normal attack damage>> (not Active Skill damage).",
              requires=["burning_judgement", "improved_prayer_2"], pos=(3.15, 5), cost=2,
              kind="upgrade"),
        # Tier 7
        Skill("empowered_pulse", "Empowered Pulse",
              "Upgrade: you gain <<+15% Sanctified Pulse damage>>.",
              requires=["sanctified_pulse"], pos=(-0.35, 6), kind="upgrade"),
        Skill("staggering_pulse", "Staggering Pulse",
              "Split Upgrade (take this or Second Pulse, not both): enemies (not bosses) "
              "damaged by Sanctified Pulse are also Stunned for 0.5 seconds: they can't "
              "move or attack.",
              requires=["sanctified_pulse"], pos=(0.2, 6), cost=2,
              kind="upgrade", excludes=["second_pulse"], split_side="left",
              label="Staggering / Second Pulse"),
        Skill("second_pulse", "Second Pulse",
              "Split Upgrade (take this or Staggering Pulse, not both): Sanctified Pulse "
              "gains a second charge. Each charge recharges on its own cooldown; the "
              "same skill can't be used twice within 1 second.",
              requires=["sanctified_pulse"], pos=(0.2, 6), cost=2,
              kind="upgrade", excludes=["staggering_pulse"], split_side="right", label="",
              extra_charge="sanctified_pulse"),
        Skill("destructive_pulse", "Destructive Pulse",
              "Upgrade: Sanctified Pulse destroys the enemy bullets it passes over: "
              "red ones, and those that inflict a status effect. Purple bullets, ice "
              "shards, orbs, shockwaves and other attacks can't be destroyed.",
              requires=["sanctified_pulse"], pos=(0.75, 6), kind="upgrade"),
        Skill("angelic_armor", "Angelic Armor",
              "Active Skill: Gain a shield equal to 40% of your max health. While you "
              "have any shield, you gain <<+20% damage reduction>> and <<+20% damage>>.\n"
              "The shield loses 1 point every 3 seconds.\n"
              "120s Cooldown (1.2s Channel).",
              requires=["holy_channeling"], pos=(1.3, 6), cost=2,
              active=ActiveSkill(cooldown=ANGELIC_ARMOR_COOLDOWN, use=angelic_armor,
                                 sound="small_heal", channel=ANGELIC_ARMOR_CHANNEL)),
        Skill("resolute_faith", "Resolute Faith",
              "You aren't knocked back while channeling an Active Skill (or aiming "
              "Judgement Bolt).",
              requires=["holy_channeling"], pos=(1.85, 6)),
        Skill("malediction", "Malediction",
              "Upgrade: you gain <<+20% Active Skill damage>> against enemies "
              "inside your Aura of Alacrity.",
              requires=["holy_channeling", "hallowed_ground"], pos=(2.35, 6), kind="upgrade"),
        Skill("benediction", "Benediction",
              "Split Upgrade (take this or Second Prayer, not both): for 10 seconds after "
              "Prayer of Healing, you gain <<+30% Aura of Alacrity size>>.",
              requires=["hallowed_ground", "purging_prayer"], pos=(3.15, 6), cost=2,
              kind="upgrade", excludes=["second_prayer"], split_side="left",
              label="Benediction / Second Prayer"),
        Skill("second_prayer", "Second Prayer",
              "Split Upgrade (take this or Benediction, not both): Prayer of Healing "
              "gains a second charge. Each charge recharges on its own cooldown; the "
              "same skill can't be used twice within 1 second.",
              requires=["hallowed_ground", "purging_prayer"], pos=(3.15, 6), cost=2,
              kind="upgrade", excludes=["benediction"], split_side="right", label="",
              extra_charge="prayer_of_healing"),
    ]),
    "merchant": SkillTree("Merchant", [
        # Tier 1
        Skill("merchants_luck", "Merchant's Luck",
              "Whenever an amount of gold is rolled, if it's half the most it could be "
              "or less, it's rolled again (once).", pos=(1, 0)),
        # Tier 2
        Skill("wealth_aplenty", "Wealth Aplenty",
              "Reward chests hold twice as much gold, and hold gold more often: weapons "
              "and potions are half as likely (gold 85% of the time rather than 70%).",
              requires=["merchants_luck"], pos=(0, 1)),
        Skill("windfall", "Windfall",
              "Active Skill: Channel to ready a windfall that highlights enemies "
              "(even in the dark).\n"
              "Click an enemy: earn the gold it would drop if defeated. "
              "Doesn't work on bosses.\n"
              "200s Cooldown (1s Channel). \nActivate Skill again to stop.",
              requires=["merchants_luck"], pos=(1, 1),
              active=ActiveSkill(cooldown=WINDFALL_COOLDOWN, use=windfall, sound="coin_pickup",
                                 cooldown_on_use=False, channel=WINDFALL_CHANNEL, hold=True)),
        Skill("golden_shield", "Golden Shield",
              "For every 500 gold held, you gain <<+1% damage reduction>> (stacking).",
              requires=["merchants_luck"], pos=(2, 1)),
    ]),
    "thief": SkillTree("Thief", [
        # Tier 1
        Skill("thiefs_swiftness", "Thief's Swiftness",
              "You gain <<+10% movement speed>>.", pos=(1, 0)),
        # Tier 2
        Skill("getaway", "Getaway",
              "You gain <<+10% dash cooldown reduction>>.",
              requires=["thiefs_swiftness"], pos=(0, 1)),
        Skill("trap_disarm", "Trap Disarm",
              "You gain <<+50% damage reduction>> against traps (any damage dealt by a trap "
              "room's trap).",
              requires=["thiefs_swiftness"], pos=(1, 1)),
        Skill("vanish", "Vanish",
              "Active Skill: Channel to go invisible for 10s, or until you use an Active Skill "
              "or attack. While invisible, regular enemies (not bosses) can't detect you: they "
              "act as if no one is there.\n"
              "60s Cooldown (1s Channel).",
              requires=["thiefs_swiftness"], pos=(2, 1),
              active=ActiveSkill(cooldown=VANISH_COOLDOWN, use=vanish, sound="menu_select",
                                 channel=VANISH_CHANNEL)),
        # Tier 3
        Skill("cant_catch_me", "Can't Catch Me",
              "In combat, after 10s without taking damage, you gain <<+10% movement speed>> "
              "(until you take damage, or the fight's over).",
              requires=["getaway"], pos=(-0.25, 2)),
        Skill("pilfer", "Pilfer",
              "Enemies and bosses drop <<+10% gold>> (when they drop gold).",
              requires=["getaway", "trap_disarm"], pos=(0.5, 2)),
        Skill("hidden_health_1", "Hidden Health I",
              "You gain <<+30 max health>>.",
              requires=["trap_disarm"], pos=(1.25, 2), on_unlock=raise_max_health(30)),
        Skill("stealth_strike", "Stealth Strike",
              "Upgrade: if you deal damage while invisible, or with an Active Skill used "
              "while invisible, it gains <<+50% damage>> (<<+100%>> with a melee attack).",
              requires=["vanish"], pos=(2, 2), kind="upgrade"),
        # Tier 4
        Skill("aura_of_hindering", "Aura of Hindering",
              "Aura: enemies inside your aura have <<-10% movement speed>>, and their status "
              "ailments last <<10% longer>> (Frozen, Stunned and Enfeebled wear off slower; "
              "Burning and Poisoned deal 10% more ticks of damage).",
              requires=["cant_catch_me"], pos=(-0.25, 3), kind="aura"),
        Skill("mug", "Mug",
              "Enemies have a <<10% chance>> to drop a potion (Healing, Cleansing, Haste or "
              "Shield) when beaten.",
              requires=["pilfer"], pos=(0.3, 3)),
        Skill("debilitating_bomb", "Debilitating Bomb",
              "Active Skill: Channel to ready a bomb that replaces normal attack; a target "
              "follows your cursor.\n"
              "Attack: Throw the bomb at the target, where it bursts, Enfeebling every enemy "
              f"within {DEBILITATING_BOMB_RADIUS_TILES} tiles (bosses too): they deal 10% less "
              "damage for 10s.\n"
              "75s Cooldown (1s Channel). \nActivate Skill again to stop aiming.",
              requires=["pilfer", "hidden_health_1"], pos=(0.95, 3),
              active=ActiveSkill(cooldown=DEBILITATING_BOMB_COOLDOWN, use=debilitating_bomb,
                                 sound="menu_select", cooldown_on_use=False,
                                 channel=DEBILITATING_BOMB_CHANNEL, hold=True)),
        Skill("shielded_shadows", "Shielded Shadows",
              "Upgrade: while invisible, you gain a <<shield of 5% of your max health>> every 2s, "
              "added on top of any shield Shielded Shadows has already given you.",
              requires=["hidden_health_1", "stealth_strike"], pos=(1.625, 3), cost=2,
              kind="upgrade"),
        # Tier 5
        Skill("hidden_health_2", "Hidden Health II",
              "Split Skill (take this or Run and Gun, not both): you gain another "
              "<<+30 max health>>.",
              requires=["aura_of_hindering"], pos=(-0.45, 4), kind="split",
              excludes=["run_and_gun"], split_side="left", on_unlock=raise_max_health(30),
              label="Hidden Health II / Run and Gun"),
        Skill("run_and_gun", "Run and Gun",
              "Split Skill (take this or Hidden Health II, not both): while Can't Catch Me is "
              "on, you also gain <<+10% attack speed>>.",
              requires=["aura_of_hindering"], pos=(-0.45, 4), kind="upgrade",
              excludes=["hidden_health_2"], split_side="right", label=""),
        Skill("weakening_darkness", "Weakening Darkness",
              "Upgrade: enemies that stay inside your aura for 5s are Enfeebled (they deal 10% "
              "less damage) for 5s, kept topped up until they leave it.",
              requires=["aura_of_hindering", "mug"], pos=(0.15, 4), kind="upgrade"),
        Skill("second_bomb", "Second Bomb",
              "Upgrade: Debilitating Bomb gains a second charge. Each charge recharges on its "
              "own.",
              requires=["debilitating_bomb"], pos=(0.7, 4), cost=2, kind="upgrade",
              extra_charge="debilitating_bomb"),
        Skill("explosive_bomb", "Explosive Bomb",
              "Split Skill (take this or Lingering Bomb, not both): Debilitating Bomb also deals "
              f"{EXPLOSIVE_BOMB_DAMAGE} damage to every enemy it Enfeebles.",
              requires=["debilitating_bomb"], pos=(1.25, 4), cost=2, kind="upgrade",
              excludes=["lingering_bomb"], split_side="left", label="Explosive / Lingering Bomb"),
        Skill("lingering_bomb", "Lingering Bomb",
              "Split Skill (take this or Explosive Bomb, not both): Debilitating Bomb leaves a "
              "smoke cloud as big as its burst for 10s, Enfeebling any enemy that passes "
              "through it for 10s.",
              requires=["debilitating_bomb"], pos=(1.25, 4), cost=2, kind="upgrade",
              excludes=["explosive_bomb"], split_side="right", label=""),
        Skill("rushing_shadows", "Rushing Shadows",
              "Split Skill (take this or Stunning Shadows, not both): while invisible, you gain "
              "<<+20% movement speed>>.",
              requires=["shielded_shadows"], pos=(1.85, 4), kind="upgrade",
              excludes=["stunning_shadows"], split_side="left", label="Rushing / Stunning Shadows"),
        Skill("stunning_shadows", "Stunning Shadows",
              "Split Skill (take this or Rushing Shadows, not both): if attacking ends your "
              "invisibility, that attack also Stuns what it hits for 3s (not bosses).",
              requires=["shielded_shadows"], pos=(1.85, 4), kind="upgrade",
              excludes=["rushing_shadows"], split_side="right", label=""),
        # Tier 6
        Skill("sixth_sense", "Sixth Sense",
              "When a fight starts, you gain 5 stacks of Sixth Sense, and 1 more each time "
              "you dash through something that would have hurt you. When a hit would land, "
              "15 stacks are spent to ignore it instead (if you have them). You lose them all "
              "once the fight's over.",
              requires_any=["hidden_health_2", "run_and_gun"], pos=(-0.6, 5), cost=2),
        Skill("prey_on_the_weak", "Prey on the Weak",
              "Split Skill (take this or Defense From the Weak, not both): you gain <<+10% "
              "damage>> (normal attacks and Active Skills) against enemies suffering from any "
              "status ailment (Burning, Poisoned, Frozen, Stunned, Enfeebled).",
              requires=["weakening_darkness"], requires_any=["hidden_health_2", "run_and_gun"],
              pos=(-0.15, 5), kind="split", excludes=["defense_from_the_weak"], split_side="left",
              label="Prey on / Defense From the Weak"),
        Skill("defense_from_the_weak", "Defense From the Weak",
              "Split Skill (take this or Prey on the Weak, not both): you gain <<+10% damage "
              "reduction>> against enemies suffering from any status ailment (their blows and "
              "the shots they fire).",
              requires=["weakening_darkness"], requires_any=["hidden_health_2", "run_and_gun"],
              pos=(-0.15, 5), kind="split", excludes=["prey_on_the_weak"], split_side="right",
              label=""),
        Skill("dark_night", "Dark Night",
              "Active Skill: Channel to choose an enemy within 6 tiles (every one in reach is "
              "marked).\n"
              f"Click one to deal {DARK_NIGHT_DAMAGE} damage to it and, if it isn't a boss, "
              "Stun it for 5s.\n"
              "120s Cooldown (1s Channel). \nActivate Skill again to stop choosing.",
              requires=["weakening_darkness"], pos=(0.35, 5),
              active=ActiveSkill(cooldown=DARK_NIGHT_COOLDOWN, use=dark_night,
                                 sound="menu_select", cooldown_on_use=False,
                                 channel=DARK_NIGHT_CHANNEL, hold=True)),
        Skill("toxic_bomb", "Toxic Bomb",
              "Upgrade: enemies hit by Debilitating Bomb's burst are Poisoned too. With "
              "Lingering Bomb, its cloud keeps any enemy in it Poisoned as well.",
              requires_any=["explosive_bomb", "lingering_bomb"], pos=(0.95, 5), kind="upgrade"),
        Skill("bigger_bomb", "Bigger Bomb",
              "Upgrade: Debilitating Bomb's burst reaches 4 tiles instead of 2.",
              requires_any=["explosive_bomb", "lingering_bomb"], pos=(1.4, 5), kind="upgrade"),
        Skill("death_shadow", "Death Shadow",
              "Upgrade: if triple damage (after all your bonuses) would defeat an enemy, the "
              "attack that ends your invisibility deals triple damage to it.",
              requires_any=["rushing_shadows", "stunning_shadows"], pos=(1.9, 5), cost=2,
              kind="upgrade"),
        # Tier 7
        Skill("improved_sense", "Improved Sense",
              "Upgrade: each dodge gives you 2 stacks of Sixth Sense instead of 1.",
              requires=["sixth_sense"], pos=(-0.6, 6), cost=2, kind="upgrade"),
        Skill("hidden_health_3", "Hidden Health III",
              "You gain another <<+30 max health>>.",
              requires_any=["prey_on_the_weak", "defense_from_the_weak"], pos=(0.1, 6),
              on_unlock=raise_max_health(30)),
        Skill("unbreakable_speed", "Unbreakable Speed",
              "You're immune to Electrified.",
              requires=["sixth_sense"], pos=(-0.25, 6)),
        Skill("assassinate", "Assassinate",
              "Active Skill: Channel to choose an enemy that's missing health, anywhere (every one "
              "is marked).\n"
              f"Click one: you appear beside it and deal {ASSASSINATE_DAMAGE} damage {ASSASSINATE_HITS} "
              "times, holding it in place until the last, then return to where you were. Your "
              "invisibility doesn't end until it's done.\n"
              "200s Cooldown (0.6s Channel). \nActivate Skill again to stop choosing.",
              requires=["death_shadow"], pos=(1.9, 6), cost=2,
              active=ActiveSkill(cooldown=ASSASSINATE_COOLDOWN, use=assassinate,
                                 sound="menu_select", cooldown_on_use=False,
                                 channel=ASSASSINATE_CHANNEL, hold=True)),
        Skill("encroaching_night", "Encroaching Night",
              "Upgrade: Dark Night reaches 10 tiles instead of 6.",
              requires=["dark_night"], pos=(0.45, 6), kind="upgrade"),
        Skill("lancing_night", "Lancing Night",
              "Upgrade: every other enemy within 3 tiles of Dark Night's target takes half its "
              "damage, and (if it isn't a boss) is Stunned half as long.",
              requires=["dark_night"], pos=(0.8, 6), kind="upgrade"),
        Skill("second_night", "Second Night",
              "Upgrade: Dark Night gains a second charge. Each charge recharges on its own.",
              requires=["dark_night"], pos=(1.15, 6), cost=2, kind="upgrade",
              extra_charge="dark_night"),
    ]),
    "warrior": SkillTree("Warrior", [
        # Tier 1
        Skill("warriors_resilience", "Warrior's Resilience",
              "You gain <<+10% damage reduction>>.", pos=(1, 0)),
        # Tier 2
        Skill("counter_offensive", "Counter-Offensive",
              "After you take damage (from anything but damage over time, like Burning or "
              "Poison), you gain <<+10% normal attack damage>> for 5s.",
              requires=["warriors_resilience"], pos=(0, 1)),
        Skill("flash_step", "Flash Step",
              "Active Skill: Channel to ready a flash step; a line of sight "
              f"{FLASH_STEP_RANGE_TILES} tiles long follows your cursor.\n"
              f"Attack: Dash up to {FLASH_STEP_RANGE_TILES} tiles along it, dodging attacks "
              "like a dash. Running into an enemy ends the dash in a slash in front of you, "
              f"dealing {FLASH_STEP_DAMAGE} damage. The slash is a melee attack: melee bonuses "
              "count, and it cuts enemy bullets out of the air.\n"
              f"Starts with {FLASH_STEP_CHARGES} charges.\n"
              "40s Cooldown (0.5s Channel). \nActivate Skill again to stop aiming.",
              requires=["warriors_resilience"], pos=(1, 1),
              active=ActiveSkill(cooldown=FLASH_STEP_COOLDOWN, use=flash_step, sound="menu_select",
                                 cooldown_on_use=False, channel=FLASH_STEP_CHANNEL, hold=True,
                                 charges=FLASH_STEP_CHARGES)),
        Skill("trained_health", "Trained Health I",
              "You gain <<+30 max health>>.",
              requires=["warriors_resilience"], pos=(2, 1), on_unlock=raise_max_health(30)),
        # Tier 3
        Skill("melee_counter", "Melee Counter",
              "Split Skill (take this or Skill Counter, not both): with melee weapons, you gain "
              "<<+20% normal attack damage>> from Counter-Offensive, instead of +10%.",
              requires=["counter_offensive"], pos=(0, 2), kind="upgrade",
              excludes=["skill_counter"], split_side="left", label="Melee / Skill Counter"),
        Skill("skill_counter", "Skill Counter",
              "Split Skill (take this or Melee Counter, not both): while Counter-Offensive is on, "
              "you also gain <<+20% Active Skill damage>>.",
              requires=["counter_offensive"], pos=(0, 2), kind="upgrade",
              excludes=["melee_counter"], split_side="right", label=""),
        Skill("kill_streak", "Kill Streak",
              "Upgrade: if Flash Step's slash defeats an enemy, Flash Step recovers half "
              "a charge.",
              requires=["flash_step"], pos=(1, 2), cost=2, kind="upgrade"),
        Skill("moment_of_peace", "Moment of Peace",
              "At the end of each floor, you recover 5% of your max health.",
              requires=["trained_health"], pos=(1.7, 2)),
        Skill("aura_of_challenge", "Aura of Challenge",
              "Aura: for every enemy inside your aura (up to 3), you gain <<+5% normal attack "
              "damage>>.",
              requires=["trained_health"], pos=(2.3, 2), kind="aura"),
        # Tier 4
        Skill("speed_counter", "Speed Counter",
              "Split Skill (take this or Critical Counter, not both): while Counter-Offensive is "
              "on, you also gain <<+20% movement speed>>.",
              requires_any=["melee_counter", "skill_counter"], pos=(0, 3), kind="upgrade",
              excludes=["critical_counter"], split_side="left", label="Speed / Critical Counter"),
        Skill("critical_counter", "Critical Counter",
              "Split Skill (take this or Speed Counter, not both): while Counter-Offensive is "
              "on, you also gain <<+10% critical hit rate>> and <<+20% critical hit damage>>.",
              requires_any=["melee_counter", "skill_counter"], pos=(0, 3), kind="upgrade",
              excludes=["speed_counter"], split_side="right", label=""),
        Skill("through_the_fire_and_flames", "Through the Fire and Flames",
              "Upgrade: if Flash Step's dash dodges an attack, you gain <<+50% damage>> with "
              "the slash at its end.",
              requires=["kill_streak"], pos=(0.75, 3), kind="upgrade"),
        Skill("trained_health_2", "Trained Health II",
              "You gain another <<+30 max health>>.",
              requires=["kill_streak", "moment_of_peace"], pos=(1.35, 3),
              on_unlock=raise_max_health(30)),
        Skill("intense_focus", "Intense Focus",
              "Active Skill: Channel to focus: for 45s, you gain <<+15% damage reduction>> and "
              "<<+15% damage>> (normal attacks and Active Skills).\n"
              "180s Cooldown (1.5s Channel).",
              requires=["aura_of_challenge", "moment_of_peace"], pos=(2.0, 3),
              active=ActiveSkill(cooldown=INTENSE_FOCUS_COOLDOWN, use=intense_focus,
                                 sound="skill_unlock", channel=INTENSE_FOCUS_CHANNEL)),
        # Tier 5
        Skill("enduring_counter", "Enduring Counter",
              "Upgrade: Counter-Offensive lasts 10s instead of 5s.",
              requires_any=["speed_counter", "critical_counter"], pos=(0, 4), kind="upgrade"),
        Skill("instant_step", "Instant Step",
              "Split Skill (take this or Third Step, not both): Flash Step's channel takes "
              "no time at all: it's ready the moment you use it.",
              requires=["through_the_fire_and_flames"], pos=(0.7, 4), cost=2, kind="upgrade",
              excludes=["third_step"], split_side="left", label="Instant / Third Step"),
        Skill("third_step", "Third Step",
              "Split Skill (take this or Instant Step, not both): Flash Step gains a third "
              "charge.",
              requires=["through_the_fire_and_flames"], pos=(0.7, 4), cost=2, kind="upgrade",
              excludes=["instant_step"], split_side="right", label="", extra_charge="flash_step"),
        Skill("way_of_steel", "Way of Steel",
              "Split Skill (take this or Way of Aiming, not both): you gain <<+5% melee "
              "damage>>.",
              requires=["trained_health_2"], pos=(1.35, 4), kind="split",
              excludes=["way_of_aiming"], split_side="left", label="Way of Steel / Aiming"),
        Skill("way_of_aiming", "Way of Aiming",
              "Split Skill (take this or Way of Steel, not both): you gain <<+5% ranged "
              "damage>> (guns, bows, staves and beams).",
              requires=["trained_health_2"], pos=(1.35, 4), kind="split",
              excludes=["way_of_steel"], split_side="right", label=""),
        Skill("trained_health_3", "Trained Health III",
              "You gain another <<+30 max health>>.",
              requires=["intense_focus"], pos=(1.95, 4),
              on_unlock=raise_max_health(30)),
        Skill("frenzied_focus", "Frenzied Focus",
              "Upgrade: while Intense Focus is on, each enemy you defeat makes it last 1s longer.",
              requires=["intense_focus"], pos=(2.5, 4), cost=2, kind="upgrade"),
        # Tier 6
        Skill("predictive_counter", "Predictive Counter",
              "Upgrade: in combat, after 15s without taking damage, Predictive Counter readies "
              "(it shows in your status until you're hit, or the fight's over). You gain <<+30% damage reduction>> "
              "against the next hit, and the Counter-Offensive it sets off has all its "
              "bonuses doubled.",
              requires=["enduring_counter"], pos=(0, 5), cost=2, kind="upgrade"),
        Skill("readied_step", "Readied Step",
              "Upgrade: Flash Step recharges at its full rate even with no enemies left in "
              "the room (instead of a fifth as fast).",
              requires_any=["instant_step", "third_step"], pos=(0.65, 5), kind="upgrade"),
        Skill("ceaseless_aggression", "Ceaseless Aggression",
              "You gain <<+10% attack speed>>.",
              requires_any=["way_of_steel", "way_of_aiming"], pos=(1.02, 5)),
        Skill("shinjumonjigiri", "Shinjumonjigiri",
              "Active Skill: Channel to ready a cross-cut; a short, wide cone in front of you "
              "and an aim line follow your cursor.\n"
              f"Attack: Slash through the cone, dealing {SHINJU_SLASH_DAMAGE} damage to every "
              "enemy in it and cutting enemy bullets out of the air, and send a blade of light "
              f"along the line, dealing {SHINJU_BLADE_DAMAGE} damage to every enemy it passes. "
              "The blade passes through enemies and walls.\n"
              "100s Cooldown (1s Channel). \nActivate Skill again to stop aiming.",
              requires_any=["way_of_steel", "way_of_aiming"], pos=(1.6, 5),
              active=ActiveSkill(cooldown=SHINJU_COOLDOWN, use=shinjumonjigiri, sound="menu_select",
                                 cooldown_on_use=False, channel=SHINJU_CHANNEL, hold=True)),
        Skill("flow_of_battle", "Flow of Battle",
              "After you use an Active Skill, you gain <<+10% normal attack damage>> for 5s.",
              requires_any=["way_of_steel", "way_of_aiming"], pos=(2.05, 5)),
        Skill("restorative_focus", "Restorative Focus",
              "Split Skill (take this or Raging Focus, not both): when Intense Focus's channel "
              "finishes, you also recover 20% of your missing health.",
              requires=["frenzied_focus"], pos=(2.7, 5), cost=1, kind="upgrade",
              excludes=["raging_focus"], split_side="left", label="Restorative / Raging Focus"),
        Skill("raging_focus", "Raging Focus",
              "Split Skill (take this or Restorative Focus, not both): when Intense Focus's "
              "channel finishes, you lose 10% of your max health, but its bonuses are doubled "
              "(<<+30% damage reduction>> and <<+30% damage>>).",
              requires=["frenzied_focus"], pos=(2.7, 5), cost=1, kind="upgrade",
              excludes=["restorative_focus"], split_side="right", label=""),
        # Tier 7
        Skill("ultimate_parry", "Ultimate Parry",
              "Active Skill: Channel to raise your guard for 1s. If an enemy hits you while "
              "it's up (not a trap or hazard, nor damage over time), you take no damage from "
              "that hit and strike back for 200% of its damage, unharmed while you do. If "
              "nothing hits you, the guard drops and the skill is spent.\n"
              "60s Cooldown (0.2s Channel).",
              requires=["predictive_counter"], pos=(0, 6), cost=2,
              active=ActiveSkill(cooldown=PARRY_COOLDOWN, use=ultimate_parry, sound="menu_select",
                                 channel=PARRY_CHANNEL)),
        Skill("combo_step", "Combo Step",
              "Upgrade: for 5s after using Shinjumonjigiri, your next Flash Step doesn't cost "
              "a charge.",
              requires=["readied_step", "shinjumonjigiri"], pos=(0.75, 6), kind="upgrade"),
        Skill("redirected_power", "Redirected Power",
              "Upgrade: for every 5 damage you take while channeling or aiming Shinjumonjigiri, "
              "you gain <<+1% damage>> with its slash and beam blade.",
              requires=["shinjumonjigiri"], pos=(1.2, 6), cost=3, kind="upgrade"),
        Skill("trained_health_4", "Trained Health IV",
              "You gain another <<+30 max health>>.",
              requires=["flow_of_battle"], pos=(1.7, 6), on_unlock=raise_max_health(30)),
        Skill("hardy_constitution", "Hardy Constitution",
              "You can't be Frozen.",
              requires=["flow_of_battle"], pos=(2.05, 6), on_unlock=clear_frozen),
        Skill("no_matter_the_odds", "No Matter the Odds",
              "Upgrade: a boss counts as all 3 enemies for Aura of Challenge, and you gain "
              "<<+10% Active Skill recharge speed>> for every enemy inside your aura, up to 3 (a boss "
              "counts as all 3 for this too).",
              requires=["flow_of_battle"], requires_any=["restorative_focus", "raging_focus"],
              pos=(2.4, 6), kind="upgrade"),
        Skill("final_focus", "Final Focus",
              "Split Skill (take this or Endless Focus, not both): if you're brought to 0 "
              "health while Intense Focus isn't recharging, it goes off at once (no channel): "
              "you stay up on 1 health, Restorative Focus heals you from there, and you're "
              "immune to damage for 5s.",
              requires=["restorative_focus"], pos=(2.8, 6), cost=2, kind="upgrade",
              excludes=["endless_focus"], split_side="left", label="Final / Endless Focus"),
        Skill("endless_focus", "Endless Focus",
              "Split Skill (take this or Final Focus, not both): if a fight ends while "
              "Intense Focus is on, it's recharged at once.",
              requires=["raging_focus"], pos=(2.8, 6), cost=2, kind="upgrade",
              excludes=["final_focus"], split_side="right", label=""),
    ]),
    "scholar": SkillTree("Scholar", [
        # Tier 1
        Skill("scholars_insights", "Scholar's Insights",
              "When standing next to a door, an icon shows what kind of room lies "
              "beyond it: Arena, Trap, Merchant, Empty, Special, Boss or Portal.",
              pos=(1, 0)),
        # Tier 2
        Skill("fireball", "Fireball",
              "Active Skill: Channel to ready a fireball that replaces normal attack; "
              "a target follows your cursor.\n"
              "Attack: Hurl the fireball at the target, where it explodes, dealing "
              f"{FIREBALL_DAMAGE} damage to every enemy within {FIREBALL_RADIUS_TILES} tiles.\n"
              "50s Cooldown (0.5s Channel). \nActivate Skill again to stop aiming.",
              requires=["scholars_insights"], pos=(0, 1),
              active=ActiveSkill(cooldown=FIREBALL_COOLDOWN, use=fireball,
                                 sound="menu_select", cooldown_on_use=False,
                                 channel=FIREBALL_CHANNEL, hold=True)),
        Skill("awareness", "Awareness",
              "Enemies' health is shown over their health bar once they've taken "
              "damage. Bosses' health is always shown.",
              requires=["scholars_insights"], pos=(1, 1)),
        Skill("avoidance", "Avoidance",
              "After dashing through something that would have hurt you, you gain "
              "<<+5% movement speed>> for 2.5s.",
              requires=["scholars_insights"], pos=(2, 1)),
        # Tier 3
        Skill("powerful_orb", "Powerful Orb I",
              "Upgrade: you gain <<+20% Fireball damage>>.",
              requires=["fireball"], pos=(-0.25, 2), kind="upgrade"),
        Skill("immolation_orb", "Immolation Orb",
              "Upgrade: enemies hit by Fireball start Burning.",
              requires=["fireball", "awareness"], pos=(0.5, 2), kind="upgrade"),
        Skill("aged_wisdom", "Aged Wisdom",
              "For each floor you clear after unlocking this, you gain <<+1% movement "
              "speed and normal attack damage>> (stacking).",
              requires=["awareness"], pos=(1.25, 2)),
        Skill("lightning_bolt", "Lightning Bolt",
              "Active Skill: Channel to ready a bolt of lightning that replaces normal "
              "attack.\n"
              f"Attack: Fire a wide bolt that deals {LIGHTNING_BOLT_DAMAGE} damage to every "
              "enemy in its path.\n"
              "80s Cooldown (0.5s Channel). \nActivate Skill again to stop aiming.",
              requires=["avoidance"], pos=(2.25, 2),
              active=ActiveSkill(cooldown=LIGHTNING_BOLT_COOLDOWN, use=lightning_bolt,
                                 sound="menu_select", cooldown_on_use=False,
                                 channel=LIGHTNING_BOLT_CHANNEL, hold=True)),
        # Tier 4
        Skill("inferno_orb", "Inferno Orb",
              "Split Skill (take this or Toxic Orb, not both): the Burning from "
              "Immolation Orb lasts twice as long.",
              requires=["powerful_orb", "immolation_orb"], pos=(0.25, 3), kind="upgrade",
              excludes=["toxic_orb"], split_side="left", label="Inferno / Toxic Orb"),
        Skill("toxic_orb", "Toxic Orb",
              "Split Skill (take this or Inferno Orb, not both): Immolation Orb "
              "Poisons enemies instead of Burning them, and Fireball turns green.",
              requires=["immolation_orb"], pos=(0.25, 3), kind="upgrade",
              excludes=["inferno_orb"], split_side="right", label=""),
        Skill("studied_health", "Studied Health I",
              "You gain <<+30 max health>>.",
              requires=["aged_wisdom"], pos=(1.15, 3), on_unlock=raise_max_health(30)),
        Skill("quickened_casting", "Quickened Casting",
              "You gain <<+50% Active Skill channel time reduction>>.",
              requires=["aged_wisdom", "lightning_bolt"], pos=(1.85, 3)),
        Skill("repulsive_bolt", "Repulsive Bolt",
              "Upgrade: you gain <<+25% Lightning Bolt knockback>>, and it destroys "
              "the enemy bullets it passes through.",
              requires=["lightning_bolt"], pos=(2.6, 3), kind="upgrade"),
        # Tier 5
        Skill("greater_orb", "Greater Orb",
              "Upgrade: Fireball's blast reaches 4 tiles instead of 2.",
              requires_any=["inferno_orb", "toxic_orb"], pos=(-0.1, 4), kind="upgrade"),
        Skill("second_fireball", "Second Fireball",
              "Upgrade: Fireball gains a second charge. Each charge recharges on its "
              "own cooldown; the same skill can't be used twice within 1 second.",
              requires_any=["inferno_orb", "toxic_orb"], pos=(0.6, 4), cost=2, kind="upgrade",
              extra_charge="fireball"),
        Skill("aura_of_strategy", "Aura of Strategy",
              "Aura: while no enemies are inside your aura, you gain "
              "<<+20% Active Skill damage>>.",
              requires=["studied_health"], pos=(1.15, 4), kind="aura"),
        Skill("desperate_arms", "Desperate Arms",
              "While every one of your Active Skills is out of charges, you gain "
              "<<+20% normal attack speed>>.",
              requires=["quickened_casting"], pos=(1.85, 4)),
        Skill("rebounding_bolt", "Rebounding Bolt",
              "Upgrade: when Lightning Bolt hits a wall it bounces off once, carrying "
              "on away from the wall.",
              requires=["repulsive_bolt"], pos=(2.6, 4), cost=2, kind="upgrade"),
        # Tier 6
        Skill("powerful_orb_2", "Powerful Orb II",
              "Upgrade: you gain another <<+20% Fireball damage>> (+40% in all).",
              requires=["greater_orb"], pos=(-0.3, 5), kind="upgrade"),
        Skill("third_fireball", "Third Fireball",
              "Upgrade: Fireball gains a third charge.",
              requires=["second_fireball"], pos=(0.35, 5), cost=2, kind="upgrade",
              extra_charge="fireball"),
        Skill("frigid_wave", "Frigid Wave",
              "Active Skill: Channel to ready an icy wave that replaces normal attack; "
              "a cone follows your cursor.\n"
              f"Attack: Send the wave through the cone, dealing {FRIGID_WAVE_DAMAGE} damage "
              f"to every enemy within {FRIGID_WAVE_RANGE_TILES} tiles and Freezing those "
              f"that aren't bosses: they move slower for {FRIGID_WAVE_FROZEN_TIME:g}s.\n"
              "90s Cooldown (1s Channel). \nActivate Skill again to stop aiming.",
              requires=["aura_of_strategy"], pos=(1.0, 5),
              active=ActiveSkill(cooldown=FRIGID_WAVE_COOLDOWN, use=frigid_wave,
                                 sound="menu_select", cooldown_on_use=False,
                                 channel=FRIGID_WAVE_CHANNEL, hold=True)),
        Skill("studied_health_2", "Studied Health II",
              "Split Skill (take this or Tireless Scholar, not both): you gain another <<+30 max "
              "health>>.",
              requires=["aura_of_strategy", "desperate_arms"], pos=(1.6, 5), kind="split",
              excludes=["tireless_scholar"], split_side="left",
              label="Studied Health II / Tireless Scholar", on_unlock=raise_max_health(30)),
        Skill("tireless_scholar", "Tireless Scholar",
              "Split Skill (take this or Studied Health II, not both): you gain <<+10% movement "
              "speed>>.",
              requires=["aura_of_strategy", "desperate_arms"], pos=(1.6, 5), kind="split",
              excludes=["studied_health_2"], split_side="right", label=""),
        Skill("compressed_cooldown", "Compressed Cooldown",
              "Split Skill (take this or Improved Wisdom, not both): you gain <<+10% Active "
              "Skill cooldown reduction>>.",
              requires=["desperate_arms"], pos=(2.4, 5), cost=2, kind="split",
              excludes=["improved_wisdom"], split_side="left",
              label="Compressed Cooldown / Improved Wisdom"),
        Skill("improved_wisdom", "Improved Wisdom",
              "Split Skill (take this or Compressed Cooldown, not both): Upgrade: you gain "
              "<<+2% movement speed and normal attack damage>> per floor cleared from Aged Wisdom, instead of +1%.",
              requires=["desperate_arms"], pos=(2.4, 5), cost=2, kind="upgrade",
              excludes=["compressed_cooldown"], split_side="right", label=""),
        Skill("stunning_bolt", "Stunning Bolt",
              "Upgrade: enemies (not bosses) hit by Lightning Bolt are Stunned for 1 "
              "second: they can't move or attack.",
              requires=["rebounding_bolt"], pos=(3.05, 5), kind="upgrade"),
        # Tier 7
        Skill("grand_orb", "Grand Orb",
              "Upgrade: Fireball's blast reaches 6 tiles instead of 4, and you gain "
              "another <<+10% Fireball damage>>.",
              requires=["powerful_orb_2", "third_fireball"], pos=(0.0, 6), cost=2, kind="upgrade"),
        Skill("expansive_wave", "Expansive Wave",
              "Upgrade: you gain <<+"
              f"{round((EXPANSIVE_WAVE_ANGLE / FRIGID_WAVE_ANGLE - 1) * 100)}% Frigid Wave cone width>> and <<+"
              f"{round((EXPANSIVE_WAVE_RANGE_TILES / FRIGID_WAVE_RANGE_TILES - 1) * 100)}% Frigid Wave range>>.",
              requires=["frigid_wave"], pos=(0.5, 6), kind="upgrade"),
        Skill("glacial_wave", "Glacial Wave",
              "Upgrade: you gain <<+"
              f"{round((GLACIAL_WAVE_FROZEN - 1) * 100)}% Frigid Wave freeze duration>>.",
              requires=["frigid_wave"], pos=(1.0, 6), kind="upgrade"),
        Skill("propelling_wave", "Propelling Wave",
              "Upgrade: a thin wave carries on from Frigid Wave's edge, spreading out "
              "along its angle and passing through enemies, dealing "
              f"{round(PROPELLING_WAVE_DAMAGE * 100)}% of the wave's damage to each.",
              requires=["frigid_wave"], pos=(1.5, 6), cost=2, kind="upgrade"),
        Skill("flameproof_robes", "Flameproof Robes",
              "You can't be Burned.",
              requires_any=["studied_health_2", "tireless_scholar"], pos=(1.95, 6),
              on_unlock=clear_burning),
        Skill("dimensional_warp", "Dimensional Warp",
              "Active Skill: Channel to ready a warp that replaces normal attack; a "
              "target the size of you follows your cursor.\n"
              "Attack: Teleport to the target.\n"
              f"Starts with {DIMENSIONAL_WARP_CHARGES} charges.\n"
              "50s Cooldown (0.6s Channel). \nActivate Skill again to stop aiming.",
              requires_any=["compressed_cooldown", "improved_wisdom"], pos=(2.45, 6), cost=2,
              active=ActiveSkill(cooldown=DIMENSIONAL_WARP_COOLDOWN, use=dimensional_warp,
                                 sound="menu_select", cooldown_on_use=False,
                                 channel=DIMENSIONAL_WARP_CHANNEL, hold=True,
                                 charges=DIMENSIONAL_WARP_CHARGES)),
        Skill("second_bolt", "Second Bolt",
              "Upgrade: Lightning Bolt gains a second charge.",
              requires=["stunning_bolt"], pos=(3.05, 6), cost=2, kind="upgrade",
              extra_charge="lightning_bolt"),
    ]),
}

DEFAULT_TREE = "priest"


def get_tree(tree_id):
    """The tree registered as `tree_id` (the default tree if unknown)."""
    return TREES.get(tree_id, TREES[DEFAULT_TREE])


# --------------------------------------------------------------------------- #
# Skill descriptions for this player (Active Skills as upgraded)
# --------------------------------------------------------------------------- #
# The side panel's tooltip for an Active Skill shows what it does for this
# player right now: numbers its upgrades changed (e.g. Improved Prayer's heal,
# Quick Judgement's cooldown) replace the originals, and abilities upgrades
# added (e.g. Burning Judgement's burn) are added on. Anything an upgrade
# changed or added is wrapped in [[ ]], which the tooltip draws in gold.
# The skill tree's own descriptions (describe_skill) add live stacks the same way.
def _gold(text, upgraded):
    """`text` wrapped in [[ ]] (drawn gold) if `upgraded`, else as it is."""
    return f"[[{text}]]" if upgraded else text


def _seconds(value):
    """A number of seconds as text, with no trailing ".0" (5.0 -> "5")."""
    return f"{value:g}"


def _swap(text, old, followed_by, new, extra, fallback):
    """Put the gold `new` in place of the number `old` where it's followed
    by `followed_by` (a regex, ignoring case), so the wording around it
    stays as the description has it: "40s Cooldown" and "40 second
    cooldown" both become "[[28]]..." the same way. If there's no such
    number (the description was reworded), `fallback` goes on its own
    gold line in `extra` instead, so the upgrade still shows."""
    pattern = rf"(?<![\d.]){re.escape(old)}(?=\s*(?:{followed_by}))"

    def put(match):                 # (Inside a green bonus, <<...>>, it stays green: RichText)
        before = text[:match.start()]
        return new if before.count("<<") > before.count(">>") else f"[[{new}]]"
    changed, count = re.subn(pattern, put, text, count=1, flags=re.IGNORECASE)
    if count == 0:
        extra.append(f"[[{fallback}]]")
    return changed


def _only_vestments(text, path):
    """Of a line naming both Vestments ("With Dark Vestments it pulls them
    toward you; with Light Vestments it shoves them away."), keep just the
    part for the one taken, `path` ("dark_vestments"/"light_vestments"):
    "It pulls them toward you." Text without such a line, or with neither
    Vestments taken, is left as it is."""
    if path is None:
        return text
    taken = path.split("_")[0]                  # "dark" / "light"
    lines = text.split("\n")
    for i, line in enumerate(lines):
        lower = line.lower()
        if "dark vestments" not in lower or "light vestments" not in lower:
            continue
        clauses = [c for c in re.split(r"[;.]\s*", line) if c.strip()]
        mine = next((c for c in clauses if f"{taken} vestments" in c.lower()), None)
        if mine is None:
            continue
        mine = re.sub(r"^\s*with\s+(?:dark|light)\s+vestments,?\s*", "", mine,
                      flags=re.IGNORECASE).strip()
        lines[i] = mine[:1].upper() + mine[1:] + "."
    return "\n".join(lines)


def describe_skill(skill_id, player):
    """`skill_id`'s description in the skill tree, with anything about it
    that's particular to `player` right now added on (Aged Wisdom's and
    Golden Shield's stacks and what they're worth, Counter-Offensive's
    upgrades, No Matter the Odds' boss weight for Aura of Challenge), live
    numbers in [[ ]] (drawn gold). An
    Active Skill the player has shows with their upgrades applied, as its
    side-panel tooltip does (describe_active: what they changed, in gold)."""
    skill = player.skill_tree[skill_id]
    if skill.active is not None and player.has_skill(skill_id):
        return describe_active(skill_id, player)
    text = skill.description
    if skill_id == "aged_wisdom" and player.has_skill("aged_wisdom"):
        stacks = player.aged_wisdom_floors
        bonus = player.aged_wisdom_bonus
        rate = _gold(f"{round(player.aged_wisdom_rate * 100)}%", player.has_skill("improved_wisdom"))
        text += (f"\nStacks: [[{stacks}]] (+{rate} each), so you gain "
                 f"<<+{round(bonus * 100)}% movement speed and normal attack damage>>.")
    if skill_id == "aura_of_challenge" and player.has_skill("no_matter_the_odds"):
        text += f"\n[[A boss counts as all {ODDS_BOSS_WEIGHT} enemies.]]"
    if skill_id == "counter_offensive" and player.has_skill("counter_offensive"):
        if player.has_skill("enduring_counter"):
            text = text.replace(f"for {_seconds(COUNTER_OFFENSIVE_TIME)}s",
                                f"for [[{_seconds(ENDURING_COUNTER_TIME)}s]]")
        if player.has_skill("melee_counter"):
            text += (f"\n[[With melee weapons, you gain <<+"
                     f"{round(COUNTER_OFFENSIVE_DAMAGE * (1 + MELEE_COUNTER_BONUS) * 100)}% normal attack damage>> "
                     f"instead.]]")
        if player.has_skill("skill_counter"):
            text += (f"\n[[While it's on, you also gain <<+"
                     f"{round(COUNTER_OFFENSIVE_DAMAGE * (1 + SKILL_COUNTER_BONUS) * 100)}% Active Skill damage>>.]]")
        if player.has_skill("speed_counter"):
            text += f"\n[[While it's on, you also gain <<+{round(SPEED_COUNTER_SPEED * 100)}% movement speed>>.]]"
        if player.has_skill("critical_counter"):
            text += (f"\n[[While it's on, you also gain <<+{round(CRITICAL_COUNTER_RATE * 100)}% critical hit "
                     f"rate>> and <<+{round(CRITICAL_COUNTER_DAMAGE * 100)}% critical hit damage>>.]]")
        if player.has_skill("predictive_counter"):
            text += (f"\n[[Predictive Counter: set off by the first hit after "
                     f"{_seconds(PREDICTIVE_COUNTER_TIME)}s in combat untouched, its bonuses are doubled.]]")
    if skill_id == "golden_shield" and player.has_skill("golden_shield"):
        stacks = player.golden_shield_stacks
        text += (f"\nStacks: [[{stacks}]] (+1% each), so you gain "
                 f"<<+{round(player.golden_shield_reduction * 100)}% damage reduction>>.")
    return text


def describe_active(skill_id, player):
    """`skill_id`'s description for `player`, with their upgrades applied:
    starting from its own description in the skill tree (so it keeps that
    wording), numbers an upgrade changes are swapped for the new
    ones, and what an upgrade adds goes on lines after it, all in [[ ]]
    (drawn gold)."""
    import Player                       # (Player imports this module)
    has = player.has_skill
    skill = player.skill_tree[skill_id]
    text = skill.description
    extra = []
    if skill.active is not None:
        cooldown = player.cooldown_for(skill_id)
        if cooldown != skill.active.cooldown:
            text = _swap(text, _seconds(skill.active.cooldown),
                         r"s\s*cooldown|seconds?\s*cooldown", _seconds(cooldown), extra,
                         f"{_seconds(cooldown)}s Cooldown")
        channel = player.channel_length(skill_id)
        if skill.active.channel and channel != skill.active.channel:    # (Quickened Casting)
            text = _swap(text, _seconds(skill.active.channel),
                         r"s\s*channel|seconds?\s*channel", _seconds(channel), extra,
                         f"{_seconds(channel)}s Channel")

    if skill_id == "prayer_of_healing":
        share = (PRAYER_HEAL_SHARE_IMPROVED_2 if has("improved_prayer_2")
                 else PRAYER_HEAL_SHARE_IMPROVED if has("improved_prayer_1") else None)
        if share is not None:
            text = _swap(text, f"{round(PRAYER_HEAL_SHARE * 100)}%", "of missing health",
                         f"{round(share * 100)}%", extra,
                         f"Recovers {round(share * 100)}% of missing health.")
        if has("cleansing_prayer"):
            extra.append("[[Also ends every Ailment on you.]]")
        if has("purging_prayer"):
            extra.append(f"[[Afterwards, you gain <<+{round(Player.PURGING_PRAYER_DAMAGE * 100)}% normal "
                         f"attack damage>> for {_seconds(PURGING_PRAYER_TIME)}s.]]")
        if has("benediction"):
            extra.append(f"[[Afterwards, you gain <<+{round(BENEDICTION_AURA * 100)}% aura size>> "
                         f"for {_seconds(BENEDICTION_TIME)}s.]]")
    elif skill_id == "judgement_bolt":
        if has("burning_judgement"):
            extra.append("[[Enemies it hits start Burning.]]")
    elif skill_id == "intense_focus":
        if has("raging_focus"):
            for _ in range(2):              # (Its damage reduction, and its damage)
                text = _swap(text, f"{round(INTENSE_FOCUS_DAMAGE * 100)}%", "",
                             f"{round(INTENSE_FOCUS_DAMAGE * (1 + RAGING_FOCUS_BOOST) * 100)}%",
                             extra, "Its bonuses are doubled.")
            extra.append(f"[[When its channel finishes, you lose {round(RAGING_FOCUS_COST * 100)}% of "
                         f"your max health.]]")
        if has("restorative_focus"):
            extra.append(f"[[When its channel finishes, you recover "
                         f"{round(RESTORATIVE_FOCUS_HEAL * 100)}% of your missing health.]]")
        if has("final_focus"):
            extra.append(f"[[Brought to 0 health while it's ready, it goes off at once: you stay up "
                         f"on 1 health, immune to damage for {_seconds(FINAL_FOCUS_TIME)}s.]]")
        if has("endless_focus"):
            extra.append("[[If a fight ends while it's on, it's recharged at once.]]")
        if has("frenzied_focus"):
            extra.append(f"[[While it's on, each enemy you defeat makes it last "
                         f"{_seconds(FRENZIED_FOCUS_TIME)}s longer.]]")
    elif skill_id == "flash_step":
        if has("kill_streak"):
            extra.append("[[If its slash defeats an enemy, it recovers half a charge.]]")
        if has("through_the_fire_and_flames"):
            extra.append(f"[[If its dash dodges an attack, you gain "
                         f"<<+{round(FIRE_AND_FLAMES_DAMAGE * 100)}% damage>> with the slash.]]")
        if has("readied_step"):
            extra.append("[[It recharges at its full rate even with no enemies left in the room.]]")
        if has("combo_step"):
            extra.append(f"[[For {_seconds(COMBO_STEP_TIME)}s after Shinjumonjigiri, using it costs no charge.]]")
    elif skill_id == "shinjumonjigiri":
        if has("redirected_power"):
            extra.append(f"[[For each {REDIRECTED_POWER_STEP} damage you take while channeling or aiming it, "
                         f"you gain <<+1% damage>> with both its hits.]]")
        if has("combo_step"):
            extra.append(f"[[For {_seconds(COMBO_STEP_TIME)}s afterwards, your next Flash Step costs no charge.]]")
        charges = player.max_charges("flash_step")
        if charges != FLASH_STEP_CHARGES:
            text = _swap(text, str(FLASH_STEP_CHARGES), "charges", str(charges), extra,
                         f"Starts with {charges} charges.")
        import Boons
        factor = Boons.dash_range_factor(player)        # (Long Dash Boons: it reaches further)
        if abs(factor - 1) > 1e-9:
            tiles = f"{round(FLASH_STEP_RANGE_TILES * factor, 1):g}"
            for _ in range(2):                          # (Its line of sight, and its dash)
                text = _swap(text, str(FLASH_STEP_RANGE_TILES), "tiles", tiles, extra,
                             f"Reaches {tiles} tiles.")
    elif skill_id == "fireball":
        if has("greater_orb") or has("grand_orb"):
            tiles = GRAND_ORB_RADIUS_TILES if has("grand_orb") else GREATER_ORB_RADIUS_TILES
            text = _swap(text, str(FIREBALL_RADIUS_TILES), "tiles", str(tiles),
                         extra, f"Its blast reaches {tiles} tiles.")
        if has("powerful_orb") or has("powerful_orb_2") or has("grand_orb"):
            bonus = (POWERFUL_ORB_DAMAGE * has("powerful_orb")
                     + POWERFUL_ORB_2_DAMAGE * has("powerful_orb_2")
                     + GRAND_ORB_DAMAGE * has("grand_orb"))
            damage = round(FIREBALL_DAMAGE * (1 + bonus))   # (As the game rounds it)
            text = _swap(text, str(FIREBALL_DAMAGE), "damage", str(damage), extra,
                         f"Deals {damage} damage.")
        if has("immolation_orb"):
            if has("toxic_orb"):
                extra.append("[[Enemies it hits are Poisoned.]]")
            elif has("inferno_orb"):
                extra.append("[[Enemies it hits start Burning, for twice as long.]]")
            else:
                extra.append("[[Enemies it hits start Burning.]]")
    elif skill_id == "lightning_bolt":
        if has("rebounding_bolt"):
            extra.append("[[It bounces off the first wall it hits.]]")
        if has("repulsive_bolt"):
            extra.append(f"[[You gain <<+{round(REPULSIVE_BOLT_KNOCKBACK * 100)}% knockback>> with it, "
                         "and it destroys the enemy bullets it passes through.]]")
        if has("stunning_bolt"):
            extra.append(f"[[Enemies (not bosses) it hits are Stunned for "
                         f"{_seconds(STUNNING_BOLT_TIME)} second.]]")
    elif skill_id == "frigid_wave":
        if has("expansive_wave"):
            text = _swap(text, str(FRIGID_WAVE_RANGE_TILES), "tiles", str(EXPANSIVE_WAVE_RANGE_TILES),
                         extra, f"It reaches {EXPANSIVE_WAVE_RANGE_TILES} tiles.")
            extra.append(f"[[You gain <<+{round((EXPANSIVE_WAVE_ANGLE / FRIGID_WAVE_ANGLE - 1) * 100)}% "
                         "cone width>> with it.]]")
        if has("glacial_wave"):
            frozen = FRIGID_WAVE_FROZEN_TIME * GLACIAL_WAVE_FROZEN
            text = _swap(text, _seconds(FRIGID_WAVE_FROZEN_TIME), r"s\b", _seconds(frozen), extra,
                         f"Frozen for {_seconds(frozen)}s.")
        if has("propelling_wave"):
            extra.append(f"[[A thin wave carries on past its edge, dealing "
                         f"{round(FRIGID_WAVE_DAMAGE * PROPELLING_WAVE_DAMAGE)} damage to each "
                         "enemy it passes through.]]")
    elif skill_id == "vanish":
        if has("stealth_strike"):
            extra.append(f"[[If you deal damage while invisible, or with an Active Skill "
                         f"used while invisible, it gains "
                         f"<<+{round(STEALTH_STRIKE_DAMAGE * 100)}% damage>> "
                         f"(<<+{round(STEALTH_STRIKE_MELEE * 100)}%>> with a melee attack).]]")
        if has("shielded_shadows"):
            extra.append(f"[[While invisible, you gain a <<shield of {round(SHIELDED_SHADOWS_SHIELD * 100)}% "
                         f"of your max health>> every {_seconds(SHIELDED_SHADOWS_INTERVAL)}s, "
                         "stacking.]]")
        if has("rushing_shadows"):
            extra.append(f"[[While invisible, you gain <<+{round(RUSHING_SHADOWS_SPEED * 100)}% "
                         "movement speed>>.]]")
        if has("stunning_shadows"):
            extra.append(f"[[If attacking ends it, that attack also Stuns what it hits for "
                         f"{_seconds(STUNNING_SHADOWS_TIME)}s (not bosses).]]")
        if has("death_shadow"):
            extra.append("[[If attacking ends it, that attack deals triple damage to anything triple "
                         "damage would defeat.]]")
    elif skill_id == "debilitating_bomb":
        if has("bigger_bomb"):
            text = _swap(text, str(DEBILITATING_BOMB_RADIUS_TILES), "tiles", str(BIGGER_BOMB_RADIUS_TILES),
                         extra, f"Its burst reaches {BIGGER_BOMB_RADIUS_TILES} tiles.")
        if has("explosive_bomb"):
            extra.append(f"[[Its burst also deals {EXPLOSIVE_BOMB_DAMAGE} damage to each enemy it reaches.]]")
        if has("lingering_bomb"):
            extra.append(f"[[It leaves a smoke cloud as big as its burst for {_seconds(LINGERING_BOMB_TIME)}s, "
                         f"Enfeebling any enemy that passes through it for {_seconds(LINGERING_BOMB_ENFEEBLE)}s.]]")
        if has("toxic_bomb"):
            extra.append("[[Enemies its burst reaches are Poisoned too"
                         + (", and its cloud keeps any enemy in it Poisoned." if has("lingering_bomb")
                            else ".") + "]]")
    elif skill_id == "dark_night":
        if has("encroaching_night"):
            text = _swap(text, str(DARK_NIGHT_RANGE_TILES), "tiles", str(ENCROACHING_NIGHT_RANGE_TILES),
                         extra, f"It reaches {ENCROACHING_NIGHT_RANGE_TILES} tiles.")
        if has("lancing_night"):
            extra.append(f"[[Every other enemy within {LANCING_NIGHT_RADIUS_TILES} tiles of its target "
                         f"takes {round(LANCING_NIGHT_SHARE * 100)}% of its damage and (not bosses) is "
                         f"Stunned for {_seconds(DARK_NIGHT_STUN * LANCING_NIGHT_SHARE)}s.]]")
    elif skill_id == "sanctified_pulse":
        text = _only_vestments(text, player.vestments_path)
        if has("empowered_pulse"):
            damage = round(PULSE_DAMAGE * EMPOWERED_PULSE_DAMAGE)   # (As the game rounds it)
            text = _swap(text, str(PULSE_DAMAGE), "damage", str(damage), extra,
                         f"Deals {damage} damage.")
        if has("staggering_pulse"):
            extra.append(f"[[Enemies (not bosses) it damages are Stunned for "
                         f"{_seconds(STAGGER_TIME)} seconds.]]")
        if has("destructive_pulse"):
            extra.append("[[It destroys the red and status-effect enemy bullets it "
                         "passes over.]]")
    elif skill_id == "angelic_armor":
        amount = max(1, round(player.max_health * ANGELIC_ARMOR_SHIELD))
        extra.append(f"[[With your max health, that's {amount} shield.]]")
        if player.shield > 0:
            extra.append(f"[[Shield left now: {player.shield}.]]")

    # Upgrades that change every damaging / channeled Active Skill
    if skill.active is not None:
        if has("aura_of_strategy") and skill_id in ("judgement_bolt", "sanctified_pulse",
                                                     "fireball", "lightning_bolt",
                                                     "frigid_wave"):
            extra.append(f"[[While no enemies are inside your aura, you gain "
                         f"<<+{round(AURA_OF_STRATEGY_DAMAGE * 100)}% damage>> with it.]]")
        if has("prey_on_the_weak") and (skill_id in ("dark_night", "assassinate")
                                        or (skill_id == "debilitating_bomb" and has("explosive_bomb"))):
            extra.append(f"[[You gain <<+{round(PREY_ON_THE_WEAK_DAMAGE * 100)}% damage>> with it "
                         "against enemies suffering from any status ailment.]]")
        if has("malediction") and skill_id in ("judgement_bolt", "sanctified_pulse"):
            extra.append(f"[[You gain <<+{round(MALEDICTION_DAMAGE * 100)}% damage>> with it "
                         "against enemies inside your aura.]]")
        if has("holy_channeling"):
            extra.append(f"[[While channeling (or aiming), you gain "
                         f"<<+{round(Player.HOLY_CHANNELING_REDUCTION * 100)}% damage reduction>>.]]")
        if has("resolute_faith"):
            extra.append("[[While channeling (or aiming), you can't be knocked back.]]")
    if extra:
        text += "\n" + "\n".join(extra)
    return _magic_damage(text, player)


def _magic_damage(text, player):
    """`text` with every amount of damage it says the skill deals ("deals
    80 damage", "dealing [[60]] damage") raised by the player's Magic Boons
    (as Main.skill_damage_factor raises it), in gold. (Shares, like "20%
    more damage", are left be.) A number in a line that's gold already
    just changes."""
    import Boons
    factor = Boons.magic_factor(player)
    if abs(factor - 1) < 1e-9:
        return text

    def raise_it(match):
        before = text[:match.start(3)]
        if match.group(2):
            before = before[:-2]                # (Not counting its own "[[")
        inside = before.count("[[") > before.count("]]")       # In a gold line already?
        new = f"{round(float(match.group(3)) * factor):g}"
        return f"{match.group(1)}{new if inside else '[[' + new + ']]'}{match.group(5)}"

    return re.sub(r"(deal(?:s|ing)?\s+)(\[\[)?(\d+(?:\.\d+)?)(\]\])?(\s+damage)", raise_it, text)
