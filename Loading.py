"""
Loading.py - The loading screen shown while a new floor is built.

Building a floor (Dungeon.Dungeon: every room's layout and its pre-drawn
image) takes from a tenth of a second to over a second (the Graveyard's
cobblestones are slow to draw). Done in the middle of a frame, the game
froze on whatever was on screen. Instead, Main.new_dungeon builds it through
Main.load_floor, which hands the build to LoadingScreen.run:

    1. The screen fades from whatever was showing (the portal's white, the
       title menu) to the loading screen: the biome's name, the floor
       number, a progress bar and a pulsing "Loading".
    2. The build runs on a worker thread while the screen keeps animating
       (the window stays responsive). It only makes rooms and draws their
       images onto plain surfaces, nothing that needs the display.
    3. Then, back on the main thread, a few small steps a frame (as many
       as fit in STEP_BUDGET), everything the
       floor will want the first time it's seen is loaded ahead (see
       Main.floor_prewarm_steps): each room's backgrounds, the enemies'
       sprites, its bosses' sprites. Entering those rooms then doesn't hitch.
    4. It stays up at least MIN_TIME (so it never just flickers), then hands
       back the built floor and a picture of its last frame, which the game
       fades out over (FADE_OUT) as play begins.

While it's up, closing the window is remembered (quit_requested) and the
music's intro-to-loop hand-off still happens; every other input is dropped.

A Boon choice (`choices`, on the way to each next floor of a run; see
Main.boon_choices): cards for the Boons (Main.BOON_CHOICE_COUNT, three) sit
under the bar, and the player picks one (a click, or 1-3) for free
(`on_choose(boon id)`). With Golden Dice (`dice`), R or the button under the
cards spends one to reroll them (`on_reroll()`). The screen then waits for
the pick (and CHOSEN_HOLD after it, the card lit) before handing back the
floor.
"""

import math
import sys
import threading
import time

import pygame

import Display
import RichText

import Sound

FADE_IN = 0.25          # Seconds to fade from the last picture to the loading screen
MIN_TIME = 0.6          # Seconds it stays up at the least (fade-in included)
FADE_OUT = 0.4          # Seconds the game takes to fade in over its last frame (see Main)
BUILD_SHARE = 0.7       # How much of the bar the build fills (the rest: the steps)
BUILD_EASE = 0.5        # The build's share fills toward full with this time constant (s)
FPS = 60
SWITCH_INTERVAL = 0.0005    # Seconds between thread switches while the build runs (see run)
STEP_BUDGET = 0.012    # Seconds of loading-ahead steps run each frame (at least one)
BUILD_FPS = 30          # While the build runs it redraws less often, leaving it more time
                        # (the build and the screen take turns: Python runs one at a time)

BACKGROUND = (10, 9, 14)
TITLE_COLOR = (236, 228, 210)
SUBTITLE_COLOR = (160, 150, 172)
BAR_SIZE = (360, 6)
BAR_BACK = (40, 36, 50)
BAR_FILL = (222, 200, 150)
LOADING_COLOR = (130, 122, 142)
# The Boon choice's cards
CARD_SIZE = (250, 190)
CARD_GAP = 26
CARD_BG = (26, 22, 34)
CARD_HOVER = (40, 34, 54)
CARD_BORDER = (90, 82, 110)
CARD_CHOSEN = (255, 210, 110)
CARD_TEXT = (220, 214, 228)
CARD_VALUE = (255, 205, 80)       # A Boon's value (the [[ ]] parts of its text)
CHOICE_TITLE = "Choose a Boon"
CHOSEN_HOLD = 0.6               # Seconds the picked card stays lit before the floor begins


class LoadingScreen:
    """One showing of the loading screen (see the module docstring)."""

    def __init__(self, screen, clock, title, subtitle, accent=None, choices=None, on_choose=None,
                 dice=0, on_reroll=None):
        """`title` (big, e.g. the biome) and `subtitle` (e.g. "Floor 7 of
        15") are shown in the middle; `accent` colors the bar and the
        title's underline (BAR_FILL if not given). `choices`: Boons to pick
        one of, as (id, name, text with its value in [[ ]], icon Surface,
        and optionally its name's color); `on_choose(id)` is called with the
        one picked. `dice`: Golden Dice the player can spend rerolling the
        choices, each reroll's new choices coming from `on_reroll()`."""
        self.choices = list(choices or [])
        self.on_choose = on_choose
        # Golden Dice (the Gambler's): R (or the button) spends one for new
        # choices: on_reroll() gives them
        self.dice = dice
        self.on_reroll = on_reroll
        self.reroll_rect = None
        self.chosen = None              # The picked Boon's index...
        self.chosen_time = 0.0          # ...and when
        self.hovered = None
        self.card_rects = []
        self.screen = screen
        self.clock = clock
        self.title = title
        self.subtitle = subtitle
        self.accent = accent or BAR_FILL
        self.quit_requested = False
        self.progress = 0.0
        self.time = 0.0
        # Whatever was on screen when it began: faded from
        self.before = screen.copy()
        # Everything that doesn't move, drawn once (each frame only adds the
        # bar's fill, its glint and the "Loading" label), so drawing a frame
        # takes as little time from the build as it can
        self.base = pygame.Surface(screen.get_size())
        self.bar = self.draw_base(self.base)
        small_font = pygame.font.Font(None, 24)
        self.labels = [small_font.render("Loading" + "." * dots, True, LOADING_COLOR)
                       for dots in range(4)]
        self.label_left = self.base.get_width() // 2 - small_font.size("Loading...")[0] // 2
        self.glint = pygame.Surface((30, BAR_SIZE[1]), pygame.SRCALPHA)
        self.glint.fill((255, 255, 255, 70))
        self.card_font = pygame.font.Font(None, 30)
        self.card_small = pygame.font.Font(None, 22)
        if self.choices:
            self.layout_cards()

    # --- Running ------------------------------------------------------------- #
    def run(self, work, then=None):
        """Show the screen while `work()` runs on a worker thread; then run
        each of the steps `then(result)` returns (callables, on this thread,
        as many a frame as fit in STEP_BUDGET). Returns (work's result, the last frame shown). An
        error in `work` is raised here, on this thread."""
        outcome = {}

        def build():
            try:
                outcome["result"] = work()
            except BaseException as error:      # (Raised again below, on this thread)
                outcome["error"] = error

        worker = threading.Thread(target=build, name="floor-build", daemon=True)
        start = time.perf_counter()
        self.frame(0.0)                         # Up before the work begins
        # Python hands control between the two threads every "switch
        # interval"; the screen needs it many times a frame, so with the
        # default (5 ms) it waits on the build again and again. Shorter
        # while the build runs, the screen keeps a steady frame rate.
        interval = sys.getswitchinterval()
        sys.setswitchinterval(SWITCH_INTERVAL)
        try:
            worker.start()
            while worker.is_alive():
                self.tick(BUILD_FPS)
                built = 1 - math.exp(-self.time / BUILD_EASE)
                self.progress = BUILD_SHARE * built
                self.frame()
            worker.join()
        finally:
            sys.setswitchinterval(interval)
        if "error" in outcome:
            raise outcome["error"]
        result = outcome["result"]

        steps = list(then(result)) if then is not None else []
        built_at = self.progress
        done = 0
        while done < len(steps):
            self.tick()
            # As many steps as fit in STEP_BUDGET this frame (at least one)
            frame_start = time.perf_counter()
            while done < len(steps):
                steps[done]()
                done += 1
                if time.perf_counter() - frame_start >= STEP_BUDGET:
                    break
            self.progress = built_at + (1 - built_at) * done / len(steps)
            self.frame()
        self.progress = 1.0
        while (time.perf_counter() - start < MIN_TIME
               or (self.choices and (self.chosen is None or self.time - self.chosen_time < CHOSEN_HOLD))):
            self.tick()                 # (A Boon to pick: waiting for it)
            self.frame()
            if self.quit_requested:
                break
        print(f"Floor loaded in {time.perf_counter() - start:.2f} s "
              f"({len(steps)} things loaded ahead).")
        return result, self.screen.copy()

    def tick(self, fps=FPS):
        """Wait for the next frame and deal with input: remember a request
        to quit, keep the music moving (an intro handing over to its loop),
        pass Alt+Enter to Display and, until a Boon is picked, input to the
        Boon choice; drop everything else."""
        self.time += self.clock.tick(fps) / 1000.0
        for event in pygame.event.get():
            if Display.handle(event):       # (Alt+Enter: full screen)
                continue
            if event.type == pygame.QUIT:
                self.quit_requested = True
            elif event.type == Sound.MUSIC_END:
                Sound.music_ended()
            elif self.choices and self.chosen is None:
                self.handle_choice(event)

    # --- The Boon choice ---------------------------------------------------- #
    def layout_cards(self):
        """Where the cards go: side by side under the bar."""
        cx = self.base.get_width() // 2
        w, h = CARD_SIZE
        total = len(self.choices) * w + (len(self.choices) - 1) * CARD_GAP
        top = self.bar.bottom + 64
        self.card_rects = [pygame.Rect(cx - total // 2 + i * (w + CARD_GAP), top, w, h)
                           for i in range(len(self.choices))]

    def can_reroll(self):
        """Whether a Golden Die can be spent now (one left, nothing picked yet)."""
        return self.on_reroll is not None and self.dice > 0 and self.chosen is None

    def reroll(self):
        """A Golden Die spent: new Boons to choose from."""
        if not self.can_reroll():
            return
        self.dice -= 1
        self.choices = list(self.on_reroll())
        self.hovered = None
        self.layout_cards()
        Sound.play("coin_pickup")

    def handle_choice(self, event):
        """Hovering a card lights it; clicking it (or pressing its number)
        picks it. R (or its button) rerolls them, with a Golden Die."""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.reroll_rect is not None \
                and self.reroll_rect.collidepoint(event.pos):
            self.reroll()
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
            self.reroll()
            return
        if event.type == pygame.MOUSEMOTION:
            self.hovered = next((i for i, r in enumerate(self.card_rects) if r.collidepoint(event.pos)), None)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            index = next((i for i, r in enumerate(self.card_rects) if r.collidepoint(event.pos)), None)
            if index is not None:
                self.choose(index)
        elif event.type == pygame.KEYDOWN:
            keys = {pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2,
                    pygame.K_KP1: 0, pygame.K_KP2: 1, pygame.K_KP3: 2}
            if event.key in keys and keys[event.key] < len(self.choices):
                self.choose(keys[event.key])

    def choose(self, index):
        """Pick the card at `index`: it's lit, and on_choose gets its Boon."""
        self.chosen, self.chosen_time = index, self.time
        Sound.play("skill_unlock")
        if self.on_choose is not None:
            self.on_choose(self.choices[index][0])

    # --- Drawing ------------------------------------------------------------- #
    def frame(self, fade=None):
        """Draw the screen (faded in over the last picture for FADE_IN
        seconds) and show it."""
        share = min(1.0, self.time / FADE_IN) if fade is None else fade
        if share < 1.0:
            self.screen.blit(self.before, (0, 0))
            cover = pygame.Surface(self.screen.get_size())
            self.draw(cover)
            cover.set_alpha(round(255 * share))
            self.screen.blit(cover, (0, 0))
        else:
            self.draw(self.screen)
        pygame.display.flip()

    def draw_base(self, surface):
        """The parts that never change: the background, the title with its
        underline, the subtitle and the bar's empty track. Returns the bar's
        rect."""
        surface.fill(BACKGROUND)
        cx, cy = surface.get_rect().center
        title = pygame.font.Font(None, 76).render(self.title, True, TITLE_COLOR)
        surface.blit(title, title.get_rect(midbottom=(cx, cy - 18)))
        line = pygame.Rect(0, 0, min(title.get_width(), BAR_SIZE[0]) // 2, 2)
        line.midtop = (cx, cy - 10)
        surface.fill(self.accent, line)
        subtitle = pygame.font.Font(None, 30).render(self.subtitle, True, SUBTITLE_COLOR)
        surface.blit(subtitle, subtitle.get_rect(midtop=(cx, cy + 4)))
        bar = pygame.Rect((0, 0), BAR_SIZE)
        bar.midtop = (cx, cy + 62)
        pygame.draw.rect(surface, BAR_BACK, bar, border_radius=3)
        return bar

    def draw(self, surface):
        """The whole screen: the unchanging base, the bar's fill and glint,
        the "Loading" label (hidden once a Boon choice is loaded) and any
        Boon choice."""
        surface.blit(self.base, (0, 0))
        bar = self.bar
        fill = bar.copy()
        fill.width = max(0, round(bar.width * self.progress))
        if fill.width:
            pygame.draw.rect(surface, self.accent, fill, border_radius=3)
        # A soft glint sweeping along the filled part, so it's clearly alive
        if fill.width > 12:
            glint_x = fill.left + (self.time * 220) % (fill.width + 60) - 30
            clip = surface.get_clip()
            surface.set_clip(fill)
            surface.blit(self.glint, (round(glint_x), bar.top))
            surface.set_clip(clip)
        # "Loading", its dots counting up, gently pulsing (left edge steady)
        label = self.labels[int(self.time * 3) % 4]
        label.set_alpha(round(170 + 85 * math.sin(self.time * 3.2)))
        if not (self.choices and self.progress >= 1.0):
            surface.blit(label, (self.label_left, bar.bottom + 14))
        if self.choices:
            self.draw_choice(surface)

    def draw_choice(self, surface):
        """The Boon choice: its title (once loaded, a nudge to pick; once
        picked, the Boon gained), the cards, each with its icon, name and
        what it does, and the Golden Die's reroll button if one can be spent."""
        bar = self.bar
        if self.chosen is not None:
            heading = f"{self.choices[self.chosen][1]} gained!"
        elif self.progress >= 1.0:
            heading = f"{CHOICE_TITLE} to continue"
        else:
            heading = CHOICE_TITLE
        text = self.card_font.render(heading, True, CARD_CHOSEN if self.chosen is not None else TITLE_COLOR)
        surface.blit(text, text.get_rect(midtop=(bar.centerx, bar.bottom + 34)))
        for i, (boon_id, name, description, icon, *rest) in enumerate(self.choices):
            name_color = rest[0] if rest else TITLE_COLOR       # (Its rarity's color)
            rect = self.card_rects[i]
            chosen = i == self.chosen
            faded = self.chosen is not None and not chosen
            fill = CARD_HOVER if (chosen or (i == self.hovered and self.chosen is None)) else CARD_BG
            card = pygame.Surface(rect.size, pygame.SRCALPHA)
            pygame.draw.rect(card, fill, card.get_rect(), border_radius=8)
            pygame.draw.rect(card, CARD_CHOSEN if chosen else CARD_BORDER, card.get_rect(),
                             width=3 if chosen else 1, border_radius=8)
            card.blit(icon, icon.get_rect(midtop=(rect.width // 2, 12)))
            title = self.card_font.render(name, True, name_color)
            card.blit(title, title.get_rect(midtop=(rect.width // 2, 12 + icon.get_height() + 6)))
            y = 12 + icon.get_height() + 6 + title.get_height() + 6
            for line in self.wrap(description, rect.width - 24):
                width = sum(self.card_small.size(part)[0] for part, _ in line)
                x = rect.width // 2 - width // 2
                for part, gold in line:
                    piece = self.card_small.render(part, True, RichText.color(gold, CARD_TEXT, CARD_VALUE))
                    card.blit(piece, (x, y))
                    x += piece.get_width()
                y += self.card_small.get_linesize()
            key = self.card_small.render(str(i + 1), True, SUBTITLE_COLOR)
            card.blit(key, (10, 8))
            if faded:
                card.set_alpha(90)
            surface.blit(card, rect)
        self.reroll_rect = None
        if self.can_reroll() and self.card_rects:        # The Golden Die's button, under the cards
            label = self.card_small.render(f"R: Reroll with a Golden Die ({self.dice} left)", True, TITLE_COLOR)
            button = label.get_rect().inflate(28, 16)
            button.midtop = (bar.centerx, self.card_rects[0].bottom + 20)
            pygame.draw.rect(surface, CARD_BG, button, border_radius=8)
            pygame.draw.rect(surface, (230, 190, 80), button, 2, border_radius=8)
            surface.blit(label, label.get_rect(center=button.center))
            self.reroll_rect = button

    def wrap(self, text, width):
        """`text` wrapped to `width`, as lines of (piece, style): the parts
        between [[ and ]] gold, between << and >> green (RichText)."""
        import RichText
        words = []                  # Each a list of (piece, style): "<<+10% damage>>." is one word
        joined = False
        for piece, style in RichText.pieces(text):
            for j, word in enumerate(piece.split()):
                if j == 0 and joined and words and not piece[:1].isspace():
                    words[-1].append((word, style))
                else:
                    words.append([(word, style)])
            joined = bool(piece) and not piece[-1:].isspace()
        lines, line, used = [], [], 0
        space = self.card_small.size(" ")[0]
        for word in words:
            w = sum(self.card_small.size(part)[0] for part, _ in word)
            if line and used + space + w > width:
                lines.append(line)
                line, used = [], 0
            if line:
                line.append((" ", None))
                used += space
            line.extend(word)
            used += w
        if line:
            lines.append(line)
        return lines
