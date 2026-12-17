"""
Insight.py - Scholar's Insights (the Scholar's Tier 1 skill, SkillTree.py):
while the player stands by a door, an icon over it shows what kind of room
is beyond.

The kinds (ROOM_KINDS):
    encounter -- a normal room with enemies
    arena    -- the Arena: waves of enemies back to back (see Arena.py)
    trap     -- a trap room
    merchant -- the merchant's shop
    empty    -- nothing to fight: the start room, bridge hallways (the Castle)
    special  -- a miniboss's room (Comatus, the Scourge of the Sea, or a
                bridge the Black Knight still waits on), or any of the
                Special Rooms (the Profaned Altar's, the Slot Machine's, the
                grave room, the Bone Mender's, the Maid's and the rest: see
                SpecialRooms.py)
    boss     -- a boss's room: the angel's, Sail's, the Guardian's,
                Lucian's, Ridico's, the Aquatic Scourge's, the Devourer of
                Gods', the Plague Doctor's or the glitched double's
    portal   -- the Portal Chamber (on to a new dungeon)

Usage (Main.py):
    Insight.draw_door_icons(world, dungeon, room, player_hitbox, time)
"""

import math

import pygame

import Dungeon
import Room

SKILL_ID = "scholars_insights"
REACH = 2.5 * Room.TILE_SIZE    # Icons show within this far of a door...
FADE = 1.0 * Room.TILE_SIZE     # ...fading in over the last this much
BESIDE = 6                      # Gap between the doorway and its icon (on the wall beside it)
EDGE = 40                       # An icon's middle stays this far in from the room's sides
ICON_SIZE = 34                  # The badge's width and height
BOB = 3                         # Pixels it bobs up and down
BOB_SPEED = 2.4                 # Bobs per second (in radians: * 2 pi)
LABEL_COLOR = (240, 236, 250)
LABEL_BG = (16, 14, 24, 190)
BORDER = (250, 245, 255)

# kind: (label, badge color)
ROOM_KINDS = {
    "encounter": ("Encounter", (190, 55, 55)),
    "arena":    ("Arena",    (225, 95, 30)),
    "trap":     ("Trap",     (215, 130, 35)),
    "merchant": ("Merchant", (60, 160, 80)),
    "empty":    ("Empty",    (110, 110, 125)),
    "special":  ("Special",  (140, 70, 200)),
    "boss":     ("Boss",     (120, 15, 30)),
    "portal":   ("Portal",   (40, 160, 200)),
}

_icons = {}                     # kind -> Surface (made the first time it's needed)
_font = None


def room_kind(dungeon, coord):
    """Which of ROOM_KINDS the room at `coord` is (None if there's no room)."""
    room = dungeon.rooms.get(coord)
    if room is None:
        return None
    if room.miniboss in ("angel", "sail", "guardian", "lucian", "ridico", "scourge", "devourer",
                         "plague_doctor", "glitch_double"):
        return "boss"
    if room.miniboss in ("sea", "comatus"):
        return "special"
    if (room.altar_spot is not None or room.slot_spot is not None or room.grave_spots
            or room.mender_side is not None or room.maid_spot is not None
            or room.apothecary_spot is not None or room.hunter_spot is not None
            or room.statue_spot is not None or room.gambler_side is not None
            or room.geode_spot is not None or room.master_spot is not None
            or room.traveler_spot is not None or room.forge_spot is not None
            or room.tablet_spot is not None or room.cleric_spot is not None
            or room.rogue_spot is not None or room.vat_spot is not None):
        return "special"        # (Every special room: SpecialRooms.py)
    if room.miniboss == "knight" and not room.miniboss_triggered:
        return "special"
    if room.arena:
        return "arena"
    if coord in dungeon.hallways or coord == dungeon.start_coord:
        return "empty"
    if room.trap is not None:
        return "trap"
    if room.shop_stock is not None:
        return "merchant"
    if room.portal_spot is not None:
        return "portal"
    return "encounter"


def door_icons(dungeon, room, player_hitbox):
    """[(kind, spot, side, alpha 0-1)] for each of the room's doors the
    player is near: what's beyond it, where its icon goes, which door it is,
    and how faded in it is."""
    found = []
    here = dungeon.current_coord
    for side, door in room.door_rects.items():
        dx = max(door.left - player_hitbox.centerx, 0, player_hitbox.centerx - door.right)
        dy = max(door.top - player_hitbox.centery, 0, player_hitbox.centery - door.bottom)
        distance = math.hypot(dx, dy)
        if distance > REACH:
            continue
        kind = room_kind(dungeon, dungeon.through(here, side))    # (Past a long bridge too)
        if kind is None:
            continue
        # On the wall beside the doorway, where the player (standing in
        # front of it) won't cover it: right of a north/south door, above a
        # west/east one
        if Room.door_side(side) in ("north", "south"):
            spot = (door.right + BESIDE + ICON_SIZE / 2, door.centery)
        else:                           # (Nudged in, so its label isn't cut off)
            x = min(max(door.centerx, room.rect.left + EDGE), room.rect.right - EDGE)
            spot = (x, door.top - BESIDE - ICON_SIZE / 2)
        alpha = min(1.0, (REACH - distance) / FADE)
        found.append((kind, spot, side, alpha))
    return found


def draw_door_icons(surface, dungeon, room, player_hitbox, time):
    """Draw the icons for the doors the player is near (door_icons)."""
    global _font
    for kind, (x, y), side, alpha in door_icons(dungeon, room, player_hitbox):
        if _font is None:
            _font = pygame.font.Font(None, 20)
        icon = icon_for(kind)
        y += BOB * math.sin(time * BOB_SPEED)
        label = _font.render(ROOM_KINDS[kind][0], True, LABEL_COLOR)
        back = pygame.Surface((label.get_width() + 10, label.get_height() + 4), pygame.SRCALPHA)
        pygame.draw.rect(back, LABEL_BG, back.get_rect(), border_radius=4)
        back.blit(label, (5, 2))
        a = round(255 * alpha)
        icon.set_alpha(a)
        back.set_alpha(a)
        surface.blit(icon, icon.get_rect(center=(round(x), round(y))))
        if Room.door_side(side) != "north":     # (The label clear of the doorway)
            spot = back.get_rect(midbottom=(round(x), round(y) - ICON_SIZE // 2 - 2))
        else:
            spot = back.get_rect(midtop=(round(x), round(y) + ICON_SIZE // 2 + 2))
        surface.blit(back, spot)


def icon_for(kind):
    """The badge Surface for `kind` (made once, then reused from _icons)."""
    if kind not in _icons:
        _icons[kind] = _make_icon(kind)
    return _icons[kind]


def _make_icon(kind):
    """A round badge in the kind's color with a white symbol on it."""
    s = ICON_SIZE
    icon = pygame.Surface((s, s), pygame.SRCALPHA)
    c = s // 2
    color = ROOM_KINDS[kind][1]
    pygame.draw.circle(icon, (0, 0, 0, 120), (c, c + 1), c - 1)
    pygame.draw.circle(icon, color, (c, c), c - 2)
    pygame.draw.circle(icon, BORDER, (c, c), c - 2, width=2)
    w = BORDER
    if kind in ("encounter", "arena"):      # Crossed swords (the Arena's ringed)
        for sign in (1, -1):
            # Blade from one top corner to the opposite bottom corner...
            pygame.draw.line(icon, w, (c - 9 * sign, c - 9), (c + 8 * sign, c + 8), 3)
            # ...and a crossguard across it near the hilt (at the bottom)
            gx, gy = c + 4 * sign, c + 4
            pygame.draw.line(icon, w, (gx - 4, gy + 4 * sign), (gx + 4, gy - 4 * sign), 2)
        if kind == "arena":
            pygame.draw.circle(icon, w, (c, c), c - 6, width=1)
    elif kind == "trap":                    # A row of spikes
        for i in range(3):
            left = c - 10 + i * 7
            pygame.draw.polygon(icon, w, [(left, c + 7), (left + 7, c + 7), (left + 3.5, c - 8)])
        pygame.draw.line(icon, w, (c - 11, c + 8), (c + 11, c + 8), 2)
    elif kind == "merchant":                # A coin
        pygame.draw.circle(icon, (250, 210, 70), (c, c), 9)
        pygame.draw.circle(icon, (180, 130, 20), (c, c), 9, width=2)
        pygame.draw.line(icon, (180, 130, 20), (c, c - 5), (c, c + 5), 2)
    elif kind == "empty":                   # An empty ring
        pygame.draw.circle(icon, w, (c, c), 7, width=2)
    elif kind == "special":                 # A star
        points = []
        for i in range(10):
            r = 10 if i % 2 == 0 else 4.2
            angle = -math.pi / 2 + i * math.pi / 5
            points.append((c + r * math.cos(angle), c + r * math.sin(angle)))
        pygame.draw.polygon(icon, w, points)
    elif kind == "boss":                    # A skull
        pygame.draw.circle(icon, w, (c, c - 2), 8)
        pygame.draw.rect(icon, w, pygame.Rect(c - 5, c + 3, 10, 6), border_radius=2)
        for dx in (-3, 3):
            pygame.draw.circle(icon, color, (c + dx, c - 2), 2)
        for dx in (-2, 0, 2):
            pygame.draw.line(icon, color, (c + dx, c + 6), (c + dx, c + 8), 1)
    elif kind == "portal":                  # A swirl of rings
        for r, width in ((10, 2), (6, 2), (2, 0)):
            pygame.draw.circle(icon, w, (c, c), r, width=width)
    return icon
