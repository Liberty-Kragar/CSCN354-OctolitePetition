"""
Menu.py - The main menu shown when the game starts (and after a defeat, a
won run, or Main Menu from the pause screen; see Main.open_main_menu):
New Game, Continue and Quit, over the falling red void of the fall arena.

New Game opens the class selector (CLASSES: the Priest, the Scholar, the
Warrior and the Thief, and the Merchant once he's unlocked):
  - on the left, a panel of class cards (each with the class's portrait
    and name), PANEL_CARDS at a time: with more, it scrolls;
  - on the right, the chosen class: its portrait, larger, its name and
    what it's like, a sketch of its skill tree (SkillTree.TREES), and
    Confirm, which starts a new run as that class.
A class's portrait is the frame at the far end of the fourth row of its
sprite sheet (Player.CLASS_SHEETS; PORTRAIT_CELL).

Continue is greyed out unless there's a saved run (see Save.py). Quit
closes the game.

Controls: the mouse (hover, click, the wheel scrolls the class panel), or
the keyboard:
  - main page: W/S, A/D or the arrow keys to move the highlight,
    Enter/Space/E to pick;
  - class selector: W/S or Up/Down to choose a class (Back is below the
    last), D/Right to go to Confirm and A/Left back to the classes,
    Enter/Space/E on a class to go to Confirm (or press the highlighted
    button: Confirm starts the run), Esc to go back.
Hovering a skill in the tree sketch shows its name.

Usage:
    menu = Menu.MainMenu(title, can_continue=Save.exists())
    action = menu.handle_event(event)   # None, "continue", "quit", or
                                        # ("new_game", class name)
    menu.update(dt)
    menu.draw(screen)
"""

import math

import pygame

import Room
import Save
import Sound

# The classes the player can always pick: (name, what it's like). Each has
# its skill tree in Player.CLASS_TREES and its sprite sheet in
# Player.CLASS_SHEETS.
CLASSES = [
    ("Priest", "Fights with holy light: prayers that heal and cleanse, pulses that "
               "smite and stagger, and judgement from on high."),
    ("Scholar", "Fights with learning and lore, reading the dungeon ahead: "
                "what waits beyond each door is no secret to them."),
    ("Warrior", "Fights with steel and grit: hard to hurt, and harder still "
                "to put down."),
    ("Thief", "Fights with quick feet and quicker hands: always a step ahead, "
              "and gone before the blow lands."),
]
# Classes that have to be unlocked first (Save.class_unlocked): the Merchant,
# with the New Contract he sells (see QuestItems.py)
LOCKED_CLASSES = [
    ("Merchant", "Fights with a trader's wits: every deal has its price, "
                 "and he always knows what it is."),
]


def classes():
    """The classes the player can pick now: CLASSES and any unlocked ones."""
    return CLASSES + [(name, text) for name, text in LOCKED_CLASSES if Save.class_unlocked(name)]

TITLE_COLOR = (255, 232, 210)
TITLE_SHADOW = (90, 10, 20)
TEXT = (235, 230, 235)
DIM = (120, 112, 122)           # A button that can't be picked (Continue with no save)
HIGHLIGHT = (255, 200, 120)
BUTTON_BG = (18, 10, 16, 200)
BUTTON_BORDER = (150, 90, 100)
BUTTON_SIZE = (320, 58)
BUTTON_GAP = 18
HINT = (170, 160, 170)
PORTRAIT_CELL = (6, 3)          # A class's portrait: this (column, row) frame of its sprite sheet

# --- The class selector ---
PANEL_WIDTH = 360               # The class panel (left)...
PANEL_CARDS = 4                 # ...shows this many cards; with more, it scrolls
PANEL_PAD = 10                  # Space inside the panel, round the cards
CARD_GAP = 10                   # Space between cards
SCROLL_SPEED = 14               # How quickly the panel glides to where it's scrolled (per second)
SCROLLBAR_WIDTH = 6
SIDE_GAP = 24                   # Between the panel and the class window
LARGE_PORTRAIT = 210            # The chosen class's portrait in the window: about this tall
CONFIRM_SIZE = (240, 58)
TREE_LINK = (125, 85, 95)       # The skill tree sketch: branches...
TREE_NODE = (58, 44, 58)        # ...each skill's fill...
TREE_OUTLINE = (200, 160, 170)  # ...and outline (where the tree starts: HIGHLIGHT)
TREE_LABEL = (200, 185, 200)
TREE_KINDS = [("passive", "Passive"), ("active", "Active"), ("aura", "Aura"),
              ("upgrade", "Upgrade"), ("split", "Pick one")]

_portraits = {}


def portrait(name, height):
    """Class `name`'s portrait (PORTRAIT_CELL of its sprite sheet), scaled up
    by a whole number to fit `height` (crisp pixels), or None if its sheet
    has no frame there yet."""
    key = (name, height)
    if key not in _portraits:
        import Assets, Player           # (Here: only once the game's set up)
        image = None
        sheet_name = Player.CLASS_SHEETS.get(name)
        if sheet_name:
            sheet = pygame.image.load(Assets.sprite(sheet_name)).convert_alpha()
            fw, fh = Player.SHEET_FRAME_SIZE
            cell = pygame.Rect(PORTRAIT_CELL[0] * fw, PORTRAIT_CELL[1] * fh, fw, fh)
            if sheet.get_rect().contains(cell):
                frame = sheet.subsurface(cell)
                body = frame.get_bounding_rect()
                if body.w:                  # (Not drawn yet: no portrait)
                    frame = frame.subsurface(body).copy()
                    scale = max(1, height // body.h)
                    image = pygame.transform.scale(frame, (body.w * scale, body.h * scale))
        _portraits[key] = image
    return _portraits[key]


def class_tree(name):
    """Class `name`'s skill tree (SkillTree.TREES), or None."""
    import Player, SkillTree            # (Here: only once the game's set up)
    return SkillTree.TREES.get(Player.CLASS_TREES.get(name))


class MainMenu:
    """The menu's state: which page shows ("main" or "classes"), what's
    highlighted, and the class panel's scroll. handle_event returns the
    player's final choice (see the module's Usage)."""

    def __init__(self, title, can_continue=False):
        self.title = title
        self.can_continue = can_continue
        self.page = "main"              # "main" or "classes"
        self.selected = 0               # (Main page) the highlighted button
        # The class selector
        self.chosen = 0                 # The class shown in the window
        self.focus = "list"             # What the keyboard's on: "list" (the classes), "confirm" or "back"
        self.hovered = None             # The class card under the mouse
        self.scroll = 0.0               # The panel's top card (gliding toward scroll_target)
        self.scroll_target = 0
        self.time = 0.0
        self.title_font = pygame.font.Font(None, 96)
        self.font = pygame.font.Font(None, 40)
        self.small_font = pygame.font.Font(None, 26)
        self.tiny_font = pygame.font.Font(None, 22)
        self.rects = []                 # (Main page) Screen Rects of the buttons, from the last draw
        self.card_rects = {}            # (Class selector) class index -> its card's Rect, as drawn
        self.panel_rect = pygame.Rect(0, 0, 0, 0)
        self.confirm_rect = pygame.Rect(0, 0, 0, 0)
        self.back_rect = pygame.Rect(0, 0, 0, 0)
        self.mouse_pos = None           # Where the mouse is (for the tree sketch's tooltips)
        self.tree_hover = None          # The skill in the sketch under the mouse: (skill, its point), as drawn

    # --- Main page ---------------------------------------------------------------- #
    def items(self):
        """(label, can it be picked, action) for each button on the main page."""
        return [("New Game", True, "new_game"),
                ("Continue", self.can_continue, "continue"),
                ("Quit", True, "quit")]

    def move(self, step):
        items = self.items()
        for _ in range(len(items)):
            self.selected = (self.selected + step) % len(items)
            if items[self.selected][1]:
                return

    def pick(self, index):
        """Pick main-page button `index`: returns the menu's action, if it's a final one."""
        label, usable, action = self.items()[index]
        if not usable:
            return None
        Sound.play("menu_select")
        if action == "new_game":
            self.open_classes()
            return None
        return action

    # --- Class selector ------------------------------------------------------------ #
    def open_classes(self):
        self.page, self.chosen, self.focus = "classes", 0, "list"
        self.scroll = self.scroll_target = 0
        self.hovered = None

    def back_to_main(self):
        self.page, self.selected = "main", 0

    def max_scroll(self):
        return max(0, len(classes()) - PANEL_CARDS)

    def choose(self, index):
        """Show class `index` in the window, scrolling the panel to it if it's out of view."""
        self.chosen = index
        if index < self.scroll_target:
            self.scroll_target = index
        elif index >= self.scroll_target + PANEL_CARDS:
            self.scroll_target = index - PANEL_CARDS + 1

    def step_list(self, step):
        """Up (-1) or down (1) through the classes, with Back below the last (wrapping round)."""
        n = len(classes())
        spot = n if self.focus == "back" else self.chosen     # (Back is spot n)
        if self.focus == "confirm":
            self.focus = "list"                 # (From Confirm: back to the classes, where it was)
            return
        spot = (spot + step) % (n + 1)
        if spot == n:
            self.focus = "back"
        else:
            self.focus = "list"
            self.choose(spot)

    def confirm(self):
        Sound.play("menu_select")
        return ("new_game", classes()[self.chosen][0])

    def press_focused(self):
        """Enter: on a class, go to Confirm; on Confirm, start as the chosen
        class; on Back, go back."""
        if self.focus == "back":
            Sound.play("menu_select")
            self.back_to_main()
            return None
        if self.focus == "list":
            self.focus = "confirm"
            return None
        return self.confirm()

    # --- Input ------------------------------------------------------------------ #
    def handle_event(self, event):
        if event.type == pygame.QUIT:
            return "quit"
        if self.page == "classes":
            return self.handle_class_event(event)
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_w, pygame.K_UP, pygame.K_a, pygame.K_LEFT):
                self.move(-1)
            elif event.key in (pygame.K_s, pygame.K_DOWN, pygame.K_d, pygame.K_RIGHT):
                self.move(1)
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_e):
                return self.pick(self.selected)
        elif event.type == pygame.MOUSEMOTION:
            for i, rect in enumerate(self.rects):
                if rect.collidepoint(event.pos) and self.items()[i][1]:
                    self.selected = i
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, rect in enumerate(self.rects):
                if rect.collidepoint(event.pos):
                    return self.pick(i)
        return None

    def card_at(self, pos):
        """The class whose card (as drawn, inside the panel) is under `pos`, or None."""
        if not self.panel_rect.collidepoint(pos):
            return None
        for i, rect in self.card_rects.items():
            if rect.collidepoint(pos):
                return i
        return None

    def handle_class_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_w, pygame.K_UP):
                self.step_list(-1)
            elif event.key in (pygame.K_s, pygame.K_DOWN):
                self.step_list(1)
            elif event.key in (pygame.K_d, pygame.K_RIGHT):
                self.focus = "confirm"
            elif event.key in (pygame.K_a, pygame.K_LEFT):
                if self.focus == "confirm":
                    self.focus = "list"
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_e):
                return self.press_focused()
            elif event.key == pygame.K_ESCAPE:
                self.back_to_main()
        elif event.type == pygame.MOUSEMOTION:
            self.hovered = self.card_at(event.pos)
            self.mouse_pos = event.pos
            if self.confirm_rect.collidepoint(event.pos):
                self.focus = "confirm"
            elif self.back_rect.collidepoint(event.pos):
                self.focus = "back"
            elif self.focus != "list":
                self.focus = "list"
        elif event.type == pygame.MOUSEWHEEL:
            if self.panel_rect.collidepoint(pygame.mouse.get_pos()):
                self.scroll_target = max(0, min(self.max_scroll(), self.scroll_target - event.y))
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            card = self.card_at(event.pos)
            if card is not None:
                if card != self.chosen:
                    Sound.play("menu_select")
                self.focus = "list"
                self.choose(card)
            elif self.confirm_rect.collidepoint(event.pos):
                return self.confirm()
            elif self.back_rect.collidepoint(event.pos):
                Sound.play("menu_select")
                self.back_to_main()
        return None

    def update(self, dt):
        self.time += dt
        if self.page == "main":
            if not self.items()[self.selected][1]:
                self.move(1)
            return
        self.chosen = min(self.chosen, len(classes()) - 1)
        self.scroll_target = min(self.scroll_target, self.max_scroll())
        self.scroll += (self.scroll_target - self.scroll) * min(1.0, SCROLL_SPEED * dt)
        if abs(self.scroll - self.scroll_target) < 0.002:
            self.scroll = float(self.scroll_target)

    # --- Drawing ---------------------------------------------------------------- #
    def draw(self, screen):
        width, height = screen.get_size()
        # The background: the falling void of the fall arena
        screen.blit(Room.fall_gradient((width, height)), (0, 0))
        span = height + 2 * Room.FALL_ROCK_SIZE[1]
        for x, start, speed, image in Room.fall_rocks((width, height)):
            y = (start - self.time * speed) % span - Room.FALL_ROCK_SIZE[1]
            screen.blit(image, image.get_rect(center=(round(x), round(y))))
        # The title, bobbing gently
        bob = round(4 * math.sin(self.time * 1.6))
        heading = self.title if self.page == "main" else "Choose Your Class"
        font = self.title_font if self.page == "main" else self.font
        shadow = font.render(heading, True, TITLE_SHADOW)
        text = font.render(heading, True, TITLE_COLOR)
        top = round(height * (0.2 if self.page == "main" else 0.1)) + bob
        screen.blit(shadow, shadow.get_rect(midtop=(width // 2 + 4, top + 4)))
        screen.blit(text, text.get_rect(midtop=(width // 2, top)))
        if self.page == "main":
            self._draw_buttons(screen, width, height)
            hint = "WASD or arrows to choose, Enter to pick"
        else:
            self._draw_classes(screen, width, height)
            hint = "W/S or Up/Down to choose a class, Enter or D/Right to go to Confirm, Esc to go back"
        hint = self.small_font.render(hint, True, HINT)
        screen.blit(hint, hint.get_rect(midbottom=(width // 2, height - 14)))

    def _box(self, screen, rect, border, border_width=2):
        """A dark see-through box with a rounded border."""
        box = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(box, BUTTON_BG, box.get_rect(), border_radius=10)
        pygame.draw.rect(box, border, box.get_rect(), width=border_width, border_radius=10)
        screen.blit(box, rect)

    def _button(self, screen, rect, label, usable, selected, font=None):
        self._box(screen, rect, HIGHLIGHT if selected else BUTTON_BORDER, 3 if selected else 2)
        color = (HIGHLIGHT if selected else TEXT) if usable else DIM
        text = (font or self.font).render(label, True, color)
        screen.blit(text, text.get_rect(center=rect.center))

    def _draw_buttons(self, screen, width, height):
        items = self.items()
        w, h = BUTTON_SIZE
        top = round(height * 0.48)
        self.rects = []
        for i, (label, usable, _) in enumerate(items):
            rect = pygame.Rect(0, 0, w, h)
            rect.midtop = (width // 2, top + i * (h + BUTTON_GAP))
            self.rects.append(rect)
            self._button(screen, rect, label, usable, i == self.selected)

    def _draw_classes(self, screen, width, height):
        shown = classes()
        top = round(height * 0.19)
        bottom = height - 52                    # (The hint below)
        margin = max(24, (width - 1160) // 2)
        # The panel, with Back below it
        back_h = BUTTON_SIZE[1]
        self.panel_rect = pygame.Rect(margin, top, PANEL_WIDTH, bottom - top - back_h - 14)
        self.back_rect = pygame.Rect(margin, self.panel_rect.bottom + 14, PANEL_WIDTH, back_h)
        self._draw_panel(screen, shown)
        self._button(screen, self.back_rect, "Back", True, self.focus == "back")
        # The chosen class's window
        window = pygame.Rect(self.panel_rect.right + SIDE_GAP, top, 0, bottom - top)
        window.width = width - margin - window.left
        self.tree_hover = None
        self._draw_window(screen, window, *shown[self.chosen])
        if self.tree_hover:
            self._draw_skill_tooltip(screen, *self.tree_hover)

    def _draw_panel(self, screen, shown):
        panel = self.panel_rect
        self._box(screen, panel, BUTTON_BORDER)
        scrolls = len(shown) > PANEL_CARDS
        inner = panel.inflate(-2 * PANEL_PAD, -2 * PANEL_PAD)
        if scrolls:
            inner.width -= SCROLLBAR_WIDTH + 6
        card_h = (inner.height - (PANEL_CARDS - 1) * CARD_GAP) // PANEL_CARDS
        step = card_h + CARD_GAP
        self.card_rects = {}
        clip = screen.get_clip()
        screen.set_clip(panel.inflate(-4, -4))  # (Cards scrolling past the edge are cut off)
        for i, (name, _) in enumerate(shown):
            rect = pygame.Rect(inner.left, round(inner.top + (i - self.scroll) * step), inner.width, card_h)
            if rect.bottom < panel.top or rect.top > panel.bottom:
                continue
            self.card_rects[i] = rect
            chosen = i == self.chosen
            if chosen:
                border, border_width = HIGHLIGHT, (3 if self.focus == "list" else 2)
            else:
                border, border_width = ((215, 150, 150) if i == self.hovered else BUTTON_BORDER), 2
            self._box(screen, rect, border, border_width)
            image = portrait(name, card_h - 16)
            text_left = rect.left + 20
            if image:
                spot = image.get_rect(midleft=(rect.left + 18, rect.centery))
                screen.blit(image, spot)
                text_left = spot.right + 18
            title = self.font.render(name, True, HIGHLIGHT if chosen else TEXT)
            screen.blit(title, title.get_rect(midleft=(text_left, rect.centery)))
        screen.set_clip(clip)
        if scrolls:                             # The scrollbar: how far down the list the view is
            track = pygame.Rect(inner.right + 6, inner.top, SCROLLBAR_WIDTH, inner.height)
            pygame.draw.rect(screen, (50, 34, 44), track, border_radius=3)
            thumb = track.copy()
            thumb.height = max(20, round(track.height * PANEL_CARDS / len(shown)))
            thumb.top = track.top + round((track.height - thumb.height) * self.scroll / self.max_scroll())
            pygame.draw.rect(screen, BUTTON_BORDER, thumb, border_radius=3)

    def _draw_window(self, screen, window, name, description):
        self._box(screen, window, BUTTON_BORDER)
        # Left: the portrait, larger, its name and what it's like
        side = pygame.Rect(window.left + 20, window.top + 20, 250, window.height - 40)
        y = side.top
        image = portrait(name, LARGE_PORTRAIT)
        if image:
            spot = image.get_rect(midtop=(side.centerx, y))
            glow = pygame.Surface((side.width, LARGE_PORTRAIT // 3), pygame.SRCALPHA)
            pygame.draw.ellipse(glow, (0, 0, 0, 90), glow.get_rect())      # (A shadow to stand on)
            screen.blit(glow, glow.get_rect(center=(side.centerx, spot.bottom - 6)))
            screen.blit(image, spot)
            y = spot.bottom + 14
        title = self.font.render(name, True, HIGHLIGHT)
        screen.blit(title, title.get_rect(midtop=(side.centerx, y)))
        y += title.get_height() + 10
        for line in _wrap(description, self.small_font, side.width):
            text = self.small_font.render(line, True, TEXT)
            screen.blit(text, text.get_rect(midtop=(side.centerx, y)))
            y += text.get_height() + 4
        # Right: the skill tree, and Confirm below it
        right = pygame.Rect(side.right + 24, window.top + 16, 0, 0)
        right.width = window.right - 20 - right.left
        right.height = window.bottom - 16 - right.top
        self.confirm_rect = pygame.Rect(0, 0, *CONFIRM_SIZE)
        self.confirm_rect.bottomright = (right.right, right.bottom)
        tree_area = pygame.Rect(right.left, right.top, right.width,
                                self.confirm_rect.top - 14 - right.top)
        self._draw_tree(screen, tree_area, class_tree(name))
        self._button(screen, self.confirm_rect, "Confirm", True, self.focus == "confirm")

    # --- The skill tree sketch --- #
    @staticmethod
    def _shape(screen, kind, center, r, fill, outline):
        """One skill: a square (passive), circle (active), hexagon (aura) or
        diamond (upgrade), like the skill tree in the game."""
        x, y = center
        if kind == "active":
            pygame.draw.circle(screen, fill, center, r)
            pygame.draw.circle(screen, outline, center, r, 2)
            return
        if kind == "aura":
            points = [(x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a)))
                      for a in range(-90, 270, 60)]
        elif kind == "upgrade":
            d = r * 1.2
            points = [(x, y - d), (x + d, y), (x, y + d), (x - d, y)]
        else:
            points = [(x - r, y - r), (x + r, y - r), (x + r, y + r), (x - r, y + r)]
        pygame.draw.polygon(screen, fill, points)
        pygame.draw.polygon(screen, outline, points, 2)

    def _draw_tree(self, screen, area, tree):
        label = self.small_font.render("Skill Tree", True, TREE_LABEL)
        screen.blit(label, label.get_rect(midtop=(area.centerx, area.top)))
        skills = list(tree) if tree is not None else []
        if not skills:
            soon = self.small_font.render("Skills coming soon.", True, DIM)
            screen.blit(soon, soon.get_rect(center=area.center))
            return
        legend_h = self.tiny_font.get_height() + 6
        room = pygame.Rect(area.left, area.top + label.get_height() + 10, area.width,
                           area.height - label.get_height() - 10 - legend_h - 8)
        xs = [s.pos[0] for s in skills]
        ys = [s.pos[1] for s in skills]
        x_span, y_span = max(xs) - min(xs), max(ys) - min(ys)
        r = 10
        pad = r * 3
        col_gap = min(120.0, (room.width - 2 * pad) / x_span) if x_span else 0
        row_gap = min(80.0, (room.height - 2 * r) / y_span) if y_span else 0
        r = max(6, min(r, round(row_gap * 0.2) if row_gap else r))
        left = room.centerx - x_span * col_gap / 2
        top = room.top + r + max(0, (room.height - 2 * r - y_span * row_gap) / 2)

        def point(skill):
            x = left + (skill.pos[0] - min(xs)) * col_gap
            if skill.split_side:                # (The two halves of a split, side by side)
                x += r * 1.05 * (-1 if skill.split_side == "left" else 1)
            return (round(x), round(top + (skill.pos[1] - min(ys)) * row_gap))

        def spot(skill):                        # (A split pair is one spot, at its join)
            return min(skill.id, *skill.excludes) if skill.split_side else skill.id
        spots = {}
        for skill in skills:
            spots.setdefault(spot(skill), []).append(point(skill))
        joins = {key: (round(sum(p[0] for p in pts) / len(pts)), pts[0][1]) for key, pts in spots.items()}
        drawn = set()
        for parent, child in tree.links():      # Branches: down, across, down
            link = (spot(parent), spot(child))
            if link in drawn:
                continue
            drawn.add(link)
            (px, py), (cx, cy) = joins[link[0]], joins[link[1]]
            bend = cy - max(r + 4, round(row_gap * 0.45))
            pygame.draw.lines(screen, TREE_LINK, False, [(px, py), (px, bend), (cx, bend), (cx, cy)], 2)
        for skill in skills:
            center = point(skill)
            hovered = (self.mouse_pos is not None
                       and abs(self.mouse_pos[0] - center[0]) <= r + 3
                       and abs(self.mouse_pos[1] - center[1]) <= r + 3)
            if hovered:
                self.tree_hover = (skill, center)
            outline = (255, 255, 255) if hovered else (
                HIGHLIGHT if not skill.requires and not skill.requires_any else TREE_OUTLINE)
            self._shape(screen, "passive" if skill.kind == "split" else skill.kind,
                        center, r, TREE_NODE, outline)
            if skill.split_side == "right":     # A slash through a split pair's join
                x, y = point(skill)
                jx = x - r * 1.05
                pygame.draw.line(screen, TEXT, (jx + r * 0.6, y - r - 4), (jx - r * 0.6, y + r + 4), 2)
        # The key: which shape is which kind (just the kinds this tree has)
        kinds = {s.kind for s in skills}
        entries = [(k, text) for k, text in TREE_KINDS if k in kinds]
        widths = [16 + 6 + self.tiny_font.size(text)[0] for _, text in entries]
        x = area.centerx - (sum(widths) + 18 * (len(entries) - 1)) / 2
        y = area.bottom - legend_h // 2
        for (kind, text), w in zip(entries, widths):
            if kind == "split":
                self._shape(screen, "passive", (round(x + 3), y), 5, TREE_NODE, TREE_OUTLINE)
                self._shape(screen, "passive", (round(x + 13), y), 5, TREE_NODE, TREE_OUTLINE)
                pygame.draw.line(screen, TEXT, (round(x + 11), y - 8), (round(x + 5), y + 8), 2)
            else:
                self._shape(screen, kind, (round(x + 8), y), 6, TREE_NODE, TREE_OUTLINE)
            words = self.tiny_font.render(text, True, TREE_LABEL)
            screen.blit(words, words.get_rect(midleft=(round(x + 22), y)))
            x += w + 18

    def _draw_skill_tooltip(self, screen, skill, center):
        """A skill's name (and its kind and cost) in a box above it."""
        kind = dict(TREE_KINDS).get(skill.kind, "")
        if skill.kind == "split":
            kind = "Pick one of two"
        elif skill.split_side:                  # (A split pair of another kind: Upgrades)
            kind = f"{kind}, pick one of two"
        points = f"{skill.cost} point" + ("" if skill.cost == 1 else "s")
        name = self.small_font.render(skill.name, True, HIGHLIGHT)
        info = self.tiny_font.render(f"{kind} · {points}", True, TREE_LABEL)
        box = pygame.Rect(0, 0, max(name.get_width(), info.get_width()) + 20,
                          name.get_height() + info.get_height() + 16)
        box.midbottom = (center[0], center[1] - 18)
        if box.top < 4:                         # (No room above: below it instead)
            box.midtop = (center[0], center[1] + 18)
        box.clamp_ip(screen.get_rect().inflate(-8, -8))
        pygame.draw.rect(screen, (24, 14, 22), box, border_radius=6)
        pygame.draw.rect(screen, HIGHLIGHT, box, width=1, border_radius=6)
        screen.blit(name, name.get_rect(midtop=(box.centerx, box.top + 7)))
        screen.blit(info, info.get_rect(midtop=(box.centerx, box.top + 9 + name.get_height())))


def _wrap(text, font, width):
    """`text` split into lines that fit `width` in `font`."""
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if font.size(trial)[0] <= width:
            line = trial
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines
