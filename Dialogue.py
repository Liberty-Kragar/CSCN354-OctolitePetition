"""
Dialogue.py - A conversation box along the bottom of the room: a speaker's
name and portrait, text that types itself out, and (on the last page) a
list of choices.

While a Dialogue is open the game is frozen (see Main.py). Controls:
    E / Enter / Space   finish the line being typed; next page; pick the
                        highlighted choice
    W / S / arrows      move the highlight between choices
    Mouse               hover to highlight a choice, click to pick it (or
                        click anywhere to go on, when there are no choices)
    Esc                 leave the conversation (counts as no choice)

When it closes, `on_close(choice)` is called with the index of the choice
picked (or None). It can return another Dialogue to carry the conversation
on, or None to end it.

Usage:
    talk = Dialogue.Dialogue("Comatus", ["Hello.", "Fight me?"],
                             choices=["Yes", "No"],
                             on_close=lambda choice: None)
    talk.handle_event(event)        # for every event while it's open
    talk.update(dt)
    talk.draw(screen, room_area)
    if talk.closed:
        talk = talk.finish()        # the next Dialogue, or None
"""

import pygame

CHARS_PER_SECOND = 55           # How fast text types itself out
BOX_HEIGHT = 168
BOX_MARGIN = 22                 # From the edges of the room area
PADDING = 16
PORTRAIT_SIZE = BOX_HEIGHT - 2 * PADDING
TEXT_SIZE = 28
NAME_SIZE = 26
CHOICE_SIZE = 26
LINE_GAP = 4

BOX_BG = (12, 12, 18, 228)
BOX_BORDER = (190, 190, 205)
PORTRAIT_BG = (28, 28, 38)
NAME_BG = (40, 34, 22)
NAME_COLOR = (230, 195, 110)
TEXT_COLOR = (235, 235, 245)
CHOICE_COLOR = (180, 180, 195)
CHOICE_SELECTED = (240, 205, 110)
CONTINUE_COLOR = (230, 195, 110)

ADVANCE_KEYS = (pygame.K_e, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)
UP_KEYS = (pygame.K_w, pygame.K_UP)
DOWN_KEYS = (pygame.K_s, pygame.K_DOWN)

_fonts = {}


def _font(size):
    """The default font at `size` (made once, then cached)."""
    if size not in _fonts:
        _fonts[size] = pygame.font.Font(None, size)
    return _fonts[size]


def wrap(text, font, width):
    """Split `text` into lines no wider than `width` pixels."""
    lines = []
    for paragraph in text.split("\n"):
        line = ""
        for word in paragraph.split(" "):
            attempt = f"{line} {word}" if line else word
            if line and font.size(attempt)[0] > width:
                lines.append(line)
                line = word
            else:
                line = attempt
        lines.append(line)
    return lines


class Dialogue:
    def __init__(self, speaker, pages, choices=(), on_close=None, portrait=None):
        """
        speaker  -- name shown over the box
        pages    -- list of strings, shown one after another
        choices  -- labels shown with the last page, to pick one of (Esc
                    leaves with none picked)
        on_close -- called with the picked choice's index (or None) when it
                    closes; may return the next Dialogue
        portrait -- Surface shown on the left of the box (optional)
        """
        self.speaker = speaker
        self.pages = list(pages) or [""]
        self.choices = list(choices)
        self.on_close = on_close
        self.portrait = portrait
        self.page = 0
        self.shown = 0.0                # Characters of this page typed out so far
        self.selected = 0
        self.closed = False
        self.choice = None
        self.time = 0.0
        self.choice_rects = []          # Screen Rects of the choices, from the last draw

    # --- State --------------------------------------------------------------- #
    @property
    def text(self):
        return self.pages[self.page]

    @property
    def typing(self):
        return self.shown < len(self.text)

    @property
    def last_page(self):
        return self.page == len(self.pages) - 1

    @property
    def showing_choices(self):
        return bool(self.choices) and self.last_page and not self.typing

    def update(self, dt):
        self.time += dt
        self.shown = min(len(self.text), self.shown + CHARS_PER_SECOND * dt)

    def advance(self):
        """E / Enter / Space: finish typing, turn the page, pick the choice,
        or close."""
        if self.typing:
            self.shown = len(self.text)
        elif self.showing_choices:
            self.close(self.selected)
        elif not self.last_page:
            self.page += 1
            self.shown = 0.0
        else:
            self.close(None)

    def close(self, choice):
        self.closed = True
        self.choice = choice

    def finish(self):
        """Once it's closed: runs on_close, returns the next Dialogue (or None)."""
        follow = self.on_close(self.choice) if self.on_close else None
        return follow if isinstance(follow, Dialogue) else None

    # --- Input ---------------------------------------------------------------- #
    def handle_event(self, event, mouse_to_screen=None):
        """Handle one pygame event. Returns True if it was used: every key
        press and mouse click is (even ones it ignores), and mouse movement
        over the choices. `mouse_to_screen` is accepted but not used."""
        if event.type == pygame.KEYDOWN:
            if event.key in ADVANCE_KEYS:
                self.advance()
            elif event.key in UP_KEYS and self.showing_choices:
                self.selected = (self.selected - 1) % len(self.choices)
            elif event.key in DOWN_KEYS and self.showing_choices:
                self.selected = (self.selected + 1) % len(self.choices)
            elif event.key == pygame.K_ESCAPE:
                self.close(None)
            return True
        if event.type == pygame.MOUSEMOTION and self.showing_choices:
            hovered = self._choice_at(event.pos)
            if hovered is not None:
                self.selected = hovered
            return True
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.showing_choices:
                hovered = self._choice_at(event.pos)
                if hovered is not None:
                    self.close(hovered)
            else:
                self.advance()
            return True
        return event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP)

    def _choice_at(self, pos):
        """The index of the choice drawn at screen point `pos`, or None."""
        for i, rect in enumerate(self.choice_rects):
            if rect.collidepoint(pos):
                return i
        return None

    # --- Drawing -------------------------------------------------------------- #
    def draw(self, screen, area):
        """Draw the box along the bottom of `area` (the room on screen)."""
        box = pygame.Rect(area.left + BOX_MARGIN, area.bottom - BOX_MARGIN - BOX_HEIGHT,
                          area.width - 2 * BOX_MARGIN, BOX_HEIGHT)
        self._panel(screen, box)

        text_left = box.left + PADDING
        if self.portrait is not None:
            frame = pygame.Rect(box.left + PADDING, box.top + PADDING,
                                PORTRAIT_SIZE, PORTRAIT_SIZE)
            pygame.draw.rect(screen, PORTRAIT_BG, frame, border_radius=6)
            pygame.draw.rect(screen, BOX_BORDER, frame, width=1, border_radius=6)
            image = self.portrait
            scale = min((PORTRAIT_SIZE - 8) / image.get_width(),
                        (PORTRAIT_SIZE - 8) / image.get_height())
            image = pygame.transform.smoothscale_by(image, scale)
            screen.blit(image, image.get_rect(midbottom=(frame.centerx, frame.bottom - 4)))
            text_left = frame.right + PADDING

        # The speaker's name on a tab over the box's top edge
        name = _font(NAME_SIZE).render(self.speaker, True, NAME_COLOR)
        tab = name.get_rect(bottomleft=(text_left, box.top + 4)).inflate(20, 10)
        pygame.draw.rect(screen, NAME_BG, tab, border_radius=5)
        pygame.draw.rect(screen, BOX_BORDER, tab, width=1, border_radius=5)
        screen.blit(name, name.get_rect(center=tab.center))

        # The text, typed out so far (wrapped as a whole, so words don't jump)
        font = _font(TEXT_SIZE)
        width = box.right - PADDING - text_left
        left = int(self.shown)
        y = box.top + PADDING + 6
        for line in wrap(self.text, font, width):
            if left <= 0:
                break
            screen.blit(font.render(line[:left], True, TEXT_COLOR), (text_left, y))
            left -= len(line) + 1               # (the space the wrap took out)
            y += font.get_linesize() + LINE_GAP

        if self.showing_choices:
            self._draw_choices(screen, box)
        elif not self.typing and int(self.time * 2.5) % 2 == 0:
            # A blinking arrow: press on
            x, y = box.right - PADDING - 6, box.bottom - PADDING - 2
            pygame.draw.polygon(screen, CONTINUE_COLOR,
                                [(x - 7, y - 8), (x + 7, y - 8), (x, y)])
        if not self.showing_choices:
            self.choice_rects = []

    def _draw_choices(self, screen, box):
        """The choices in their own box, over the right end of the main one."""
        font = _font(CHOICE_SIZE)
        labels = [font.render(c, True, CHOICE_SELECTED if i == self.selected else CHOICE_COLOR)
                  for i, c in enumerate(self.choices)]
        row = font.get_linesize() + 10
        width = max(l.get_width() for l in labels) + 2 * PADDING + 22
        panel = pygame.Rect(0, 0, width, row * len(labels) + PADDING)
        panel.bottomright = (box.right, box.top - 10)
        self._panel(screen, panel)
        self.choice_rects = []
        for i, label in enumerate(labels):
            rect = pygame.Rect(panel.left + 4, panel.top + PADDING // 2 + i * row,
                               panel.width - 8, row)
            if i == self.selected:
                highlight = pygame.Surface(rect.size, pygame.SRCALPHA)
                highlight.fill((*CHOICE_SELECTED, 40))
                screen.blit(highlight, rect)
                cx, cy = rect.left + 12, rect.centery
                pygame.draw.polygon(screen, CHOICE_SELECTED,
                                    [(cx - 4, cy - 6), (cx - 4, cy + 6), (cx + 4, cy)])
            screen.blit(label, label.get_rect(midleft=(rect.left + 24, rect.centery)))
            self.choice_rects.append(rect)

    @staticmethod
    def _panel(screen, rect):
        """A see-through dark panel with a light border, filling `rect`."""
        panel = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(panel, BOX_BG, panel.get_rect(), border_radius=8)
        screen.blit(panel, rect)
        pygame.draw.rect(screen, BOX_BORDER, rect, width=2, border_radius=8)
