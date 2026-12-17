"""
Minimap.py - The minimap in the bottom-right corner of the room view. Each
floor it starts out blank and fills in as the player explores: every room
they've been in shows as its shape on the floor's plan with an icon for what
kind of room it is (the same badges as Scholar's Insights: Insight.ROOM_KINDS),
and every room they've seen a door to shows as a dim, unmarked outline, with
lines between rooms through their doors. It keeps the room the player is in
in its middle (outlined in gold), scrolling as they go.

A room's space on the floor (ROOM_CELL: a normal room's width and height)
shows as a square cell (so a normal room's a square; a boss's 2x2 room a big
one; a long bridge two cells long).

It fades away while it would get in the way (Main.minimap_hidden: a fight,
an active trap, a boss, a cutscene), and back once that's over.

The full map (M; see Main.py: it pauses the game) shows the same, bigger,
over the whole room view: everything the player knows of the floor, fitted
to it, with a key to the room icons (draw_full).

Usage (Main.py):
    minimap = Minimap.Minimap()
    minimap.reset()                     # A new floor
    minimap.visit(coord)                # The player walked into a room
    minimap.reveal_all(dungeon)         # (Debug, F12) the whole floor at once
    minimap.update(dt, visible, dim)    # dim: the player's behind it (Main.behind_minimap)
    minimap.draw(screen, dungeon, current_coord, area)
    minimap.draw_full(screen, dungeon, current_coord, area, title)   # (M)
"""

import pygame

import Dungeon
import Insight
import Room

BOX = (240, 200)                # Pixels: the minimap's size...
MARGIN = 12                     # ...this far in from the room view's bottom-right corner
ROOM_CELL = (1000, 760)         # Floor pixels in a normal room's space (wide by tall)...
CELL = 40                       # ...shown as a square this many pixels across
ROOM_GAP = 6                    # Pixels each room's shape is shrunk by on each side (the
                                # door lines show in the gaps)
FULL_CELL = (40, 96)            # The full map's cells: as big as fits, within these
FULL_MARGIN = 60                # Pixels kept clear round the floor's plan on the full map
FULL_BG = (8, 7, 14, 228)
TITLE_COLOR = (236, 230, 250)
KEY_COLOR = (190, 186, 210)
ICON_MAX = 20                   # Pixels: the biggest an icon's drawn
FADE_TIME = 0.35                # Seconds it takes to fade in or out
DIM = 0.25                      # How faint it fades to while the player's behind it
DIM_REACH = 24                  # (Pixels round it the player counts as behind it from)

BG = (14, 12, 22, 190)
BORDER = (150, 146, 170)
ROOM_FILL = (52, 50, 66)
ROOM_EDGE = (150, 148, 170)
UNKNOWN_FILL = (28, 26, 36)
UNKNOWN_EDGE = (78, 76, 92)
DOOR_LINE = (124, 120, 142)
HERE = (250, 210, 90)           # The room the player's in


class Minimap:
    """The minimap and the full map of the current floor (see the module
    docstring)."""

    def __init__(self):
        self.explored = set()           # Coords of rooms the player has been in (this floor)
        self.alpha = 0.0                # 0 (hidden) to 1 (shown)
        self._icons = {}                # (kind, size) -> Surface
        self._time = 0.0
        self._fonts = {}

    # --- What's known --------------------------------------------------------- #
    def reset(self):
        """A new floor: blank again."""
        self.explored = set()

    def visit(self, coord):
        """The player's in the room at `coord`: it's explored now."""
        self.explored.add(coord)

    def reveal_all(self, dungeon):
        """(Debug) Every room on the floor, as if it had all been explored."""
        self.explored.update(dungeon.rooms)

    def _neighbors(self, dungeon, coord):
        """The rooms through `coord`'s doors."""
        room = dungeon.rooms.get(coord)
        if room is None:
            return []
        found = []
        for side in sorted(room.doors):
            other = dungeon.through(coord, side)
            if other in dungeon.rooms:
                found.append(other)
        return found

    # --- Each frame ------------------------------------------------------------- #
    def update(self, dt, visible, dim=False):
        """Fade toward shown (`visible`; only faintly, DIM, if `dim`: the
        player's behind it) or hidden."""
        self._time += dt
        step = dt / FADE_TIME
        goal = 0.0 if not visible else DIM if dim else 1.0
        self.alpha = min(goal, self.alpha + step) if goal > self.alpha else max(goal, self.alpha - step)

    @staticmethod
    def box_rect(area):
        """Where the minimap sits on the screen, for the room view `area`."""
        box = pygame.Rect((0, 0), BOX)
        box.bottomright = (area.right - MARGIN, area.bottom - MARGIN)
        return box

    def draw(self, surface, dungeon, current, area):
        """The minimap, in the bottom-right corner of `area` (the room view on
        the screen), centered on the room at `current`."""
        if self.alpha <= 0 or dungeon is None or current not in dungeon.rooms:
            return
        box = self.box_rect(area)
        layer = pygame.Surface(BOX, pygame.SRCALPHA)
        local = layer.get_rect()
        pygame.draw.rect(layer, BG, local, border_radius=8)
        middle = pygame.math.Vector2(dungeon.rooms[current].world_rect.center)
        layer.set_clip(local.inflate(-4, -4))
        self._plan(layer, dungeon, current, middle, CELL, ROOM_GAP, ICON_MAX)
        layer.set_clip(None)
        pygame.draw.rect(layer, BORDER, local, 2, border_radius=8)
        layer.set_alpha(round(255 * self.alpha))
        surface.blit(layer, box)

    def known(self, dungeon):
        """(Rooms been in, rooms seen through a door but not yet been in)."""
        seen = {other for coord in self.explored for other in self._neighbors(dungeon, coord)}
        return set(self.explored), seen - self.explored

    def draw_full(self, surface, dungeon, current, area, title=""):
        """The full map (M), over all of `area` (the room view on the screen):
        everything known of the floor, as big as fits, with `title` above it
        and a key to the room icons below."""
        if dungeon is None or current not in dungeon.rooms:
            return
        layer = pygame.Surface(area.size, pygame.SRCALPHA)
        layer.fill(FULL_BG)
        explored, unknown = self.known(dungeon)
        rooms = [dungeon.rooms[c].world_rect for c in explored | unknown | {current}]
        bounds = rooms[0].unionall(rooms[1:])
        sx, sy = CELL / ROOM_CELL[0], CELL / ROOM_CELL[1]      # (At CELL; scaled up below)
        span = (bounds.width * sx, bounds.height * sy)
        room_for = (area.width - 2 * FULL_MARGIN, area.height - 2 * FULL_MARGIN - 70)
        grow = min(room_for[0] / max(1, span[0]), room_for[1] / max(1, span[1]))
        cell = max(FULL_CELL[0], min(FULL_CELL[1], round(CELL * grow)))
        middle = pygame.math.Vector2(bounds.center)
        plan = pygame.Rect(FULL_MARGIN, FULL_MARGIN + 30, area.width - 2 * FULL_MARGIN,
                           area.height - 2 * FULL_MARGIN - 70)
        sub = layer.subsurface(plan)
        self._plan(sub, dungeon, current, middle, cell, max(ROOM_GAP, round(cell * 0.15)),
                   round(cell * 0.5))
        font = self._font(30)
        text = font.render(title or "Map", True, TITLE_COLOR)
        layer.blit(text, text.get_rect(midtop=(area.width // 2, 22)))
        hint = self._font(20).render("M or Esc to close", True, KEY_COLOR)
        layer.blit(hint, hint.get_rect(topright=(area.width - 20, 24)))
        # The key: each kind of room that's on the map
        kinds = sorted({Insight.room_kind(dungeon, c) for c in explored} - {None},
                       key=list(Insight.ROOM_KINDS).index)
        x = FULL_MARGIN
        y = area.height - 46
        small = self._font(22)
        for kind in kinds:
            icon = self._icon(kind, 22)
            layer.blit(icon, (x, y))
            label = small.render(Insight.ROOM_KINDS[kind][0], True, KEY_COLOR)
            layer.blit(label, (x + 28, y + 3))
            x += 28 + label.get_width() + 22
        unknown_box = pygame.Rect(x, y + 2, 20, 18)
        pygame.draw.rect(layer, UNKNOWN_FILL, unknown_box, border_radius=3)
        pygame.draw.rect(layer, UNKNOWN_EDGE, unknown_box, 1, border_radius=3)
        label = small.render("Not yet explored", True, KEY_COLOR)
        layer.blit(label, (x + 28, y + 3))
        x += 28 + label.get_width() + 22
        here_box = pygame.Rect(x, y + 2, 20, 18)
        pygame.draw.rect(layer, HERE, here_box, 2, border_radius=4)
        label = small.render("You are here", True, KEY_COLOR)
        layer.blit(label, (x + 28, y + 3))
        surface.blit(layer, area.topleft)

    def _plan(self, layer, dungeon, current, middle, cell, gap, icon_max):
        """The floor's plan onto `layer`: its known rooms (each room's space a
        `cell`-pixel square, shrunk by `gap` each side), the door lines
        between them, and the room the player's in outlined in gold; the
        floor point `middle` at `layer`'s middle."""
        sx, sy = cell / ROOM_CELL[0], cell / ROOM_CELL[1]
        half = pygame.math.Vector2(layer.get_size()) / 2

        def to_map(point):
            offset = pygame.math.Vector2(point) - middle
            return pygame.math.Vector2(offset.x * sx, offset.y * sy) + half

        def map_rect(coord):
            world = dungeon.rooms[coord].world_rect
            top_left = to_map(world.topleft)
            rect = pygame.Rect(round(top_left.x), round(top_left.y),
                               round(world.width * sx), round(world.height * sy))
            return rect.inflate(-2 * gap, -2 * gap)

        explored, unknown = self.known(dungeon)
        # The doors between them: lines from room to room
        line = max(3, round(cell / 14))
        # (Each straight across the wall at its doorway: the rooms either side,
        # drawn over it, leave just the gap between them showing. So a big
        # room's, like the Arena's off to one side, still meets them straight on)
        reach = cell * 0.4
        for coord in sorted(explored):
            room = dungeon.rooms[coord]
            for side in sorted(room.doors):
                if dungeon.through(coord, side) not in dungeon.rooms:
                    continue
                door = to_map(room.door_rects[side].move(room.origin).center)
                dx, dy = Dungeon.SIDE_OFFSETS[Room.door_side(side)]
                step = pygame.math.Vector2(dx, dy) * reach
                pygame.draw.line(layer, DOOR_LINE, door - step, door + step, line)
        # Rooms seen through a door but not yet been in
        for coord in sorted(unknown):
            rect = map_rect(coord)
            pygame.draw.rect(layer, UNKNOWN_FILL, rect, border_radius=3)
            pygame.draw.rect(layer, UNKNOWN_EDGE, rect, 1, border_radius=3)
        # Rooms been in: their shapes and what they are
        for coord in sorted(explored):
            rect = map_rect(coord)
            pygame.draw.rect(layer, ROOM_FILL, rect, border_radius=3)
            pygame.draw.rect(layer, ROOM_EDGE, rect, 1, border_radius=3)
            kind = Insight.room_kind(dungeon, coord)
            if kind is not None:
                size = max(8, min(icon_max, min(rect.width, rect.height) - 4))
                icon = self._icon(kind, size)
                layer.blit(icon, icon.get_rect(center=rect.center))
        # The room the player's in, outlined in gold
        here = map_rect(current)
        glow = 170 + round(60 * abs(((self._time * 1.4) % 2) - 1))
        pygame.draw.rect(layer, (*HERE, glow), here.inflate(4, 4), 2, border_radius=4)

    def _font(self, size):
        """The default font at `size` (cached)."""
        if size not in self._fonts:
            self._fonts[size] = pygame.font.Font(None, size)
        return self._fonts[size]

    def _icon(self, kind, size):
        """The icon for a kind of room (Insight.icon_for), `size` pixels square (cached)."""
        key = (kind, size)
        if key not in self._icons:
            self._icons[key] = pygame.transform.smoothscale(Insight.icon_for(kind), (size, size))
        return self._icons[key]
