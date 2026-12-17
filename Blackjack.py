"""
Blackjack.py - The Gambler's blackjack (his room, table and him: SpecialRooms,
"The Gambler's Den"). TableUI is the table screen, over the game: the player
names a wager (at least MIN_WAGER gold and at most MAX_WAGER, both raised
in deeper dungeons like a price: min_wager, max_wager), then plays one hand against him. Winning pays the wager
back WIN_MULTIPLIER times over, raised in deeper dungeons like any gold
reward (Progression.gold: payout); a tie gives the wager back; otherwise
it's lost. He plays SpecialRooms.GAMES_PER_SPAWN hands a room, or until the
player has won SpecialRooms.WINS_PER_SPAWN of them (SpecialRooms.hands_left).

The hand: one shuffled deck each time. Two cards each, the Gambler's second
face down. Aces count 11 or 1, faces 10. Two cards making 21 (a natural) win
at once (a tie if he has one too); his own natural, checked before the
player plays, wins at once for him. The player hits or stands; over 21 is a
bust (lost), and reaching 21 stands. He then turns his card and draws to
DEALER_STANDS or more; the higher hand under 22 wins.

Usage:
    game.shop_ui = Blackjack.TableUI(game, gambler)     # (Main.open_table)
"""

import random

import pygame

import Progression
import Sound

MIN_WAGER = 10                  # Least he'll play for (raised in deeper dungeons: min_wager)...
MAX_WAGER = 100                 # ...and the most (likewise: max_wager)
WIN_MULTIPLIER = 2              # A win pays the wager this many times (then Progression.gold)
DEALER_STANDS = 17              # He draws until his hand's at least this
DEAL_GAP = 0.32                 # Seconds between cards dealt (and his draws)


def min_wager():
    """The least he'll play for now: MIN_WAGER, raised in deeper dungeons like a price."""
    return Progression.exact_price(MIN_WAGER)


def max_wager():
    """The most he'll play for now: MAX_WAGER, raised in deeper dungeons like a price."""
    return Progression.exact_price(MAX_WAGER)


def payout(wager):
    """What a win pays: the wager WIN_MULTIPLIER times, raised in deeper
    dungeons like any gold reward (Progression.gold)."""
    return Progression.gold(wager * WIN_MULTIPLIER)


# --------------------------------------------------------------------------- #
# Cards
# --------------------------------------------------------------------------- #
RANKS = ("A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K")
SUITS = ("spades", "hearts", "diamonds", "clubs")
RED_SUITS = ("hearts", "diamonds")
CARD_SIZE = (64, 90)


def new_deck(rng=random):
    deck = [(rank, suit) for suit in SUITS for rank in RANKS]
    rng.shuffle(deck)
    return deck


def hand_value(cards):
    """The best total of `cards` (aces 11 if that doesn't bust it, else 1),
    and whether an ace still counts 11 (a "soft" hand)."""
    total, aces = 0, 0
    for rank, _ in cards:
        if rank == "A":
            total, aces = total + 11, aces + 1
        elif rank in ("J", "Q", "K"):
            total += 10
        else:
            total += int(rank)
    while total > 21 and aces:
        total, aces = total - 10, aces - 1
    return total, aces > 0


def is_natural(cards):
    return len(cards) == 2 and hand_value(cards)[0] == 21


def draw_suit(surface, suit, center, size, color):
    """A suit's shape, `size` pixels tall, at `center` (drawn, not a font glyph)."""
    x, y = center
    s = size / 2
    if suit == "hearts":
        r = round(s * 0.55)
        pygame.draw.circle(surface, color, (round(x - s * 0.45), round(y - s * 0.25)), r)
        pygame.draw.circle(surface, color, (round(x + s * 0.45), round(y - s * 0.25)), r)
        pygame.draw.polygon(surface, color, [(x - s * 0.98, y - s * 0.1), (x + s * 0.98, y - s * 0.1), (x, y + s)])
    elif suit == "diamonds":
        pygame.draw.polygon(surface, color, [(x, y - s), (x + s * 0.7, y), (x, y + s), (x - s * 0.7, y)])
    elif suit == "spades":
        r = round(s * 0.5)
        pygame.draw.polygon(surface, color, [(x, y - s), (x + s * 0.95, y + s * 0.15), (x - s * 0.95, y + s * 0.15)])
        pygame.draw.circle(surface, color, (round(x - s * 0.45), round(y + s * 0.2)), r)
        pygame.draw.circle(surface, color, (round(x + s * 0.45), round(y + s * 0.2)), r)
        pygame.draw.polygon(surface, color, [(x, y + s * 0.2), (x + s * 0.35, y + s), (x - s * 0.35, y + s)])
    else:                                           # clubs
        r = round(s * 0.42)
        for dx, dy in ((0, -0.5), (-0.5, 0.15), (0.5, 0.15)):
            pygame.draw.circle(surface, color, (round(x + dx * s), round(y + dy * s)), r)
        pygame.draw.polygon(surface, color, [(x, y), (x + s * 0.35, y + s), (x - s * 0.35, y + s)])


_card_cache = {}


def card_image(card, hidden=False):
    """A card face (rank in the corners, its suit big in the middle), or its back."""
    key = "back" if hidden else card
    if key in _card_cache:
        return _card_cache[key]
    w, h = CARD_SIZE
    image = pygame.Surface(CARD_SIZE, pygame.SRCALPHA)
    pygame.draw.rect(image, (250, 247, 238), image.get_rect(), border_radius=6)
    pygame.draw.rect(image, (70, 60, 60), image.get_rect(), 2, border_radius=6)
    if hidden:
        inner = image.get_rect().inflate(-10, -10)
        pygame.draw.rect(image, (140, 30, 40), inner, border_radius=4)
        for i in range(-h, w + h, 10):              # A diamond lattice
            pygame.draw.line(image, (180, 60, 70), (inner.left + i, inner.top), (inner.left + i + inner.height, inner.bottom), 1)
            pygame.draw.line(image, (180, 60, 70), (inner.left + i, inner.bottom), (inner.left + i + inner.height, inner.top), 1)
        pygame.draw.rect(image, (230, 190, 90), inner, 2, border_radius=4)
        _card_cache[key] = image
        return image
    rank, suit = card
    color = (190, 30, 40) if suit in RED_SUITS else (25, 25, 35)
    font = pygame.font.Font(None, 26)
    label = font.render(rank, True, color)
    image.blit(label, (6, 5))
    draw_suit(image, suit, (6 + label.get_width() // 2, 30), 11, color)
    flipped = pygame.transform.rotate(label, 180)
    image.blit(flipped, flipped.get_rect(bottomright=(w - 6, h - 5)))
    draw_suit(image, suit, (w // 2 + 3, h // 2 + 4), 28, color)
    _card_cache[key] = image
    return image


# --------------------------------------------------------------------------- #
# The table screen: the wager, then the hand
# --------------------------------------------------------------------------- #
PANEL_SIZE = (720, 520)
PANEL_BG = (22, 62, 42)
PANEL_BORDER = (196, 150, 70)
TEXT = (240, 236, 222)
DIM = (180, 196, 180)
GOLD = (255, 210, 90)
GOOD = (130, 230, 140)
BAD = (240, 100, 100)
BUTTON = (60, 44, 30)
BUTTON_HOVER = (96, 70, 44)


class TableUI:
    """The Gambler's table, over the game (in Main's shop_ui slot: it has
    handle_event, update, draw and closed). First the wager ("wager"): typed
    in, or nudged with the buttons; then the cards dealt ("deal"), the hand
    ("play": hit or stand; "dealer": his turn), then the outcome ("result").
    Closing it goes back to talking to him (after_close)."""

    def __init__(self, game, gambler, rng=random):
        self.game = game
        self.gambler = gambler
        self.rng = rng
        self.closed = False
        self.phase = "wager"
        self.minimum = min_wager()
        self.maximum = max_wager()
        self.entry = str(self.clamp(getattr(gambler, "last_wager", self.minimum)))
        self.message, self.message_color = "", TEXT
        self.wager = 0
        self.deck, self.player_cards, self.dealer_cards = [], [], []
        self.hidden = True              # His second card, face down
        self.queue = []                 # Who gets each card still to be dealt, in order ("player"/"dealer")
        self.timer = 0.0
        self.outcome = None             # "win", "push" or "lose"
        self.said = []                  # What he says after it (back in his menu)
        self.buttons = []               # [(rect, action)] as last drawn
        self.mouse = (0, 0)
        self.fonts = {size: pygame.font.Font(None, size) for size in (22, 26, 32, 44)}

    # --- The wager ----------------------------------------------------------- #
    def wager_value(self):
        return int(self.entry) if self.entry.isdigit() else 0

    def clamp(self, value):
        """`value` kept between his least and most, and to what the player has
        (but never under the least, so the button can say why it's refused)."""
        return max(self.minimum, min(value, self.maximum, self.game.player.gold))

    def nudge(self, amount):
        self.entry = str(self.clamp(self.wager_value() + amount))

    def confirm_wager(self):
        """Deal: take the wager (if it's within his limits and the player's
        gold; else say why not), use up one of the room's hands, and deal."""
        player = self.game.player
        wager = self.wager_value()
        if wager < self.minimum:
            self.message, self.message_color = f"The least he'll play for is {self.minimum}g.", BAD
            return
        if wager > self.maximum:
            self.message, self.message_color = f"The most he'll play for is {self.maximum}g.", BAD
            return
        if wager > player.gold:
            self.message, self.message_color = f"You only have {player.gold}g.", BAD
            return
        player.gold -= wager
        self.wager = wager
        self.gambler.last_wager = wager
        self.gambler.room.gambler_games_left -= 1
        Sound.play("coin_pickup")
        print(f"Blackjack: wagered {wager}g.")
        self.deal()

    # --- The hand ------------------------------------------------------------ #
    def deal(self):
        """A fresh deck, and two cards each, dealt one at a time (update)."""
        self.deck = new_deck(self.rng)
        self.phase, self.message = "deal", ""
        self.queue = ["player", "dealer", "player", "dealer"]
        self.timer = DEAL_GAP

    def draw_card(self, who):
        card = self.deck.pop()
        (self.player_cards if who == "player" else self.dealer_cards).append(card)
        Sound.play("menu_select")

    def hit(self):
        self.draw_card("player")
        total = hand_value(self.player_cards)[0]
        if total > 21:
            self.hidden = False
            self.finish("lose", f"Bust, at {total}.")
        elif total == 21:
            self.stand()                            # (Nothing better to hope for)

    def stand(self):
        self.phase, self.hidden, self.timer = "dealer", False, DEAL_GAP

    def after_deal(self):
        """Both hands dealt: a natural ends it at once."""
        mine, his = is_natural(self.player_cards), is_natural(self.dealer_cards)
        if mine or his:
            self.hidden = False
            if mine and his:
                self.finish("push", "Two naturals: a tie.")
            elif mine:
                self.finish("win", "Blackjack!")
            else:
                self.finish("lose", "He has a natural blackjack.")
        else:
            self.phase = "play"

    def dealer_step(self):
        """His turn: draw until he's at DEALER_STANDS or more; then compare."""
        his = hand_value(self.dealer_cards)[0]
        if his < DEALER_STANDS:
            self.draw_card("dealer")
            self.timer = DEAL_GAP
            return
        mine = hand_value(self.player_cards)[0]
        if his > 21:
            self.finish("win", f"He busts, at {his}.")
        elif mine > his:
            self.finish("win", f"{mine} beats his {his}.")
        elif mine == his:
            self.finish("push", f"{mine} each: a tie.")
        else:
            self.finish("lose", f"His {his} beats your {mine}.")

    def finish(self, outcome, why):
        """The hand's over: pay out (a win: payout; a tie: the wager back)."""
        player = self.game.player
        self.outcome, self.phase = outcome, "result"
        if outcome == "win":
            self.gambler.room.gambler_wins_left -= 1
            won = payout(self.wager)
            player.add_gold(won)
            Sound.play("skill_unlock")
            self.message, self.message_color = f"{why} You win {won}g!", GOOD
            self.said = ["Hah! Well played. Take your winnings."]
        elif outcome == "push":
            player.add_gold(self.wager)
            Sound.play("coin_pickup")
            self.message, self.message_color = f"{why} Your {self.wager}g comes back to you.", GOLD
            self.said = ["A draw. Nobody's poorer for it."]
        else:
            self.message, self.message_color = f"{why} You lose your {self.wager}g.", BAD
            self.said = ["The house thanks you for your contribution."]
        print(f"Blackjack: {outcome} ({hand_value(self.player_cards)[0]} vs "
              f"{hand_value(self.dealer_cards)[0]}).")

    def update(self, dt):
        if self.phase == "deal":
            self.timer -= dt
            if self.timer <= 0 and self.queue:
                self.draw_card(self.queue.pop(0))
                self.timer = DEAL_GAP
                if not self.queue:
                    self.after_deal()
        elif self.phase == "dealer":
            self.timer -= dt
            if self.timer <= 0:
                self.dealer_step()

    # --- Input ---------------------------------------------------------------- #
    def close(self):
        self.closed = True

    def after_close(self):
        """What follows closing: back to talking to him (or nothing, if no hand was played)."""
        if self.outcome is None:
            return self.gambler.menu(self.game, ["Changed your mind? No matter."])
        return self.gambler.after_hand(self.game, self.said)

    def act(self, action):
        if action is None:
            return
        Sound.play("menu_select")
        if action in ("minus", "plus", "min", "max"):
            self.message = ""                       # (A changed wager: any complaint's out of date)
        if action == "deal":
            self.confirm_wager()
        elif action == "cancel":
            self.close()
        elif action == "minus":
            self.nudge(-self.minimum)
        elif action == "plus":
            self.nudge(self.minimum)
        elif action == "min":
            self.entry = str(self.minimum)
        elif action == "max":
            self.entry = str(self.clamp(self.maximum))
        elif action == "hit":
            self.hit()
        elif action == "stand":
            self.stand()
        elif action == "continue":
            self.close()

    def handle_event(self, event):
        """Everything goes to the table while it's open."""
        if event.type == pygame.MOUSEMOTION:
            self.mouse = event.pos
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.act(next((a for r, a in self.buttons if r.collidepoint(event.pos)), None))
        elif event.type == pygame.KEYDOWN:
            key = event.key
            if self.phase == "wager":
                if pygame.K_0 <= key <= pygame.K_9 or pygame.K_KP0 <= key <= pygame.K_KP9:
                    digit = str((key - pygame.K_0) if key <= pygame.K_9 else (key - pygame.K_KP0))
                    self.entry = (self.entry if self.entry != "0" else "") + digit
                    self.entry = self.entry[:7]
                    self.message = ""
                elif key == pygame.K_BACKSPACE:
                    self.entry = self.entry[:-1]
                    self.message = ""
                elif key in (pygame.K_UP, pygame.K_w, pygame.K_EQUALS, pygame.K_PLUS, pygame.K_KP_PLUS):
                    self.act("plus")
                elif key in (pygame.K_DOWN, pygame.K_s, pygame.K_MINUS, pygame.K_KP_MINUS):
                    self.act("minus")
                elif key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    self.act("deal")
                elif key == pygame.K_ESCAPE:
                    self.act("cancel")
            elif self.phase == "play":
                if key in (pygame.K_h, pygame.K_SPACE):
                    self.act("hit")
                elif key in (pygame.K_s, pygame.K_RETURN, pygame.K_KP_ENTER):
                    self.act("stand")
            elif self.phase == "result":
                if key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_e, pygame.K_ESCAPE):
                    self.act("continue")
        return True

    # --- Drawing -------------------------------------------------------------- #
    def text(self, screen, words, size, color, **where):
        image = self.fonts[size].render(words, True, color)
        screen.blit(image, image.get_rect(**where))
        return image.get_rect(**where)

    def button(self, screen, rect, label, action, enabled=True):
        hovered = rect.collidepoint(self.mouse) and enabled
        pygame.draw.rect(screen, BUTTON_HOVER if hovered else BUTTON, rect, border_radius=6)
        pygame.draw.rect(screen, PANEL_BORDER if enabled else (90, 80, 70), rect, 2, border_radius=6)
        self.text(screen, label, 26, TEXT if enabled else (120, 110, 100), center=rect.center)
        if enabled:
            self.buttons.append((rect, action))

    def draw_hand(self, screen, cards, top, centerx, hide_second=False):
        if not cards:
            return
        gap = 14
        width = len(cards) * CARD_SIZE[0] + (len(cards) - 1) * gap
        x = centerx - width // 2
        for i, card in enumerate(cards):
            image = card_image(card, hidden=hide_second and i == 1)
            shadow = pygame.Surface(CARD_SIZE, pygame.SRCALPHA)
            pygame.draw.rect(shadow, (0, 0, 0, 90), shadow.get_rect(), border_radius=6)
            screen.blit(shadow, (x + 3, top + 4))
            screen.blit(image, (x, top))
            x += CARD_SIZE[0] + gap

    def draw(self, screen, area):
        self.buttons = []
        shade = pygame.Surface(area.size, pygame.SRCALPHA)
        shade.fill((0, 0, 0, 120))
        screen.blit(shade, area)
        panel = pygame.Rect((0, 0), PANEL_SIZE)
        panel.center = area.center
        pygame.draw.rect(screen, PANEL_BG, panel, border_radius=14)
        pygame.draw.rect(screen, PANEL_BORDER, panel, 3, border_radius=14)
        pygame.draw.rect(screen, (60, 120, 86), panel.inflate(-24, -24), 1, border_radius=10)
        player = self.game.player
        self.text(screen, "Blackjack", 44, GOLD, midtop=(panel.centerx, panel.top + 16))
        self.text(screen, f"Your gold: {player.gold}g", 26, GOLD, topright=(panel.right - 24, panel.top + 24))
        room = self.gambler.room
        self.text(screen, f"Hands left: {max(0, room.gambler_games_left)}", 22, DIM,
                  topleft=(panel.left + 24, panel.top + 18))
        self.text(screen, f"Wins until he quits: {max(0, room.gambler_wins_left)}", 22, DIM,
                  topleft=(panel.left + 24, panel.top + 40))
        if self.phase == "wager":
            self.draw_wager(screen, panel)
        else:
            self.draw_table(screen, panel)

    def draw_wager(self, screen, panel):
        self.text(screen, "Name your wager", 32, TEXT, center=(panel.centerx, panel.top + 120))
        shown = min(max(self.minimum, self.wager_value()), self.maximum)
        self.text(screen, f"From {self.minimum}g to {self.maximum}g. A win pays {payout(shown)}g; "
                          "a tie gives it back.", 22, DIM, center=(panel.centerx, panel.top + 152))
        box = pygame.Rect(0, 0, 240, 64)
        box.center = (panel.centerx, panel.top + 220)
        pygame.draw.rect(screen, (12, 36, 24), box, border_radius=8)
        pygame.draw.rect(screen, PANEL_BORDER, box, 2, border_radius=8)
        caret = "|" if (pygame.time.get_ticks() // 500) % 2 else " "
        self.text(screen, f"{self.entry}{caret}g", 44, GOLD, center=box.center)
        self.button(screen, pygame.Rect(box.left - 70, box.top + 8, 52, 48), "-", "minus")
        self.button(screen, pygame.Rect(box.right + 18, box.top + 8, 52, 48), "+", "plus")
        row = panel.top + 300
        self.button(screen, pygame.Rect(panel.centerx - 230, row, 140, 44), "Minimum", "min")
        self.button(screen, pygame.Rect(panel.centerx - 70, row, 140, 44), "Maximum", "max")
        self.button(screen, pygame.Rect(panel.centerx + 90, row, 140, 44), "Cancel", "cancel")
        self.button(screen, pygame.Rect(panel.centerx - 110, row + 64, 220, 52), "Deal", "deal")
        if self.message:
            self.text(screen, self.message, 26, self.message_color, center=(panel.centerx, row + 140))
        self.text(screen, "Type a number, Up/Down to change it by the least, Enter to deal, Esc to cancel",
                  22, DIM, midbottom=(panel.centerx, panel.bottom - 16))

    def draw_table(self, screen, panel):
        his_total = hand_value(self.dealer_cards[:1] if self.hidden else self.dealer_cards)[0]
        his_label = f"Gambler: {his_total}" + (" + ?" if self.hidden and len(self.dealer_cards) > 1 else "")
        self.text(screen, his_label, 26, TEXT, midtop=(panel.centerx, panel.top + 66))
        self.draw_hand(screen, self.dealer_cards, panel.top + 92, panel.centerx, hide_second=self.hidden)
        mine, soft = hand_value(self.player_cards)
        self.text(screen, f"You: {mine}" + (" (soft)" if soft and mine < 21 else ""), 26, TEXT,
                  midtop=(panel.centerx, panel.top + 214))
        self.draw_hand(screen, self.player_cards, panel.top + 240, panel.centerx)
        self.text(screen, f"Wager: {self.wager}g", 26, GOLD, topleft=(panel.left + 24, panel.top + 66))
        row = panel.bottom - 112
        if self.phase == "play":
            self.button(screen, pygame.Rect(panel.centerx - 170, row, 150, 50), "Hit (H)", "hit")
            self.button(screen, pygame.Rect(panel.centerx + 20, row, 150, 50), "Stand (S)", "stand")
        elif self.phase == "result":
            self.text(screen, self.message, 32, self.message_color, center=(panel.centerx, row - 14))
            self.button(screen, pygame.Rect(panel.centerx - 90, row + 18, 180, 46), "Continue", "continue")
        else:
            self.text(screen, "Dealing..." if self.phase == "deal" else "His turn...", 26, DIM,
                      center=(panel.centerx, row + 20))
