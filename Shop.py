"""
Shop.py - The merchant and his shop.

At most one room per dungeon is the shop room (Room.generate_shop_room,
placed by Dungeon.py): a booth against the west or east wall, closed off by
a counter, with the Merchant standing inside it tossing a coin. Talking to
him (E) asks whether to shop; saying yes opens the ShopUI. Carrying the
Finished Contract (Ridico beaten), he thanks the player and offers to
redeem it for any one thing in the shop, free.

His stock (make_stock) is picked at random when the dungeon is made and
kept for that whole dungeon: one weapon (WEAPONS_IN_STOCK, of WEAPON_PRICES), one or two
random Boons (BOON_PRICES: permanent bonuses, see Boons.py), and Healing, Cleansing,
Haste and Shield Potions (CONSUMABLE_PRICES). Everything is in limited supply: a
weapon sells once (and is set down in front of the counter for the player
to take; E swaps it for the one in hand, as usual), and each potion has a
random number in stock (CONSUMABLE_SUPPLY), also bounded by how many the
player can carry. A potion with none in stock isn't offered at all. Once
Ridico's beaten, a shop may also stock the New Contract, which unlocks the
Merchant class (Main.maybe_stock_new_contract).

The module also holds CutsceneMerchant, the Merchant away from his booth in
Ridico's cutscene.

Usage:
    stock = Shop.make_stock(rng)
    Shop.Merchant(room.npc_spot, room, npcs_group)
    shop = Shop.ShopUI(game, stock)      # open; feed it events, draw it
"""

import pygame

import Assets
import Boons
import Consumables
import Dialogue
import Pickups
import QuestItems
import RichText
import Save
import Progression
import Sound
import Weapons

# --- What he sells ---------------------------------------------------------- #
# The weapons a shop can stock (weapon id -> base price in gold) and the
# consumables (every shop has each, if any are in stock). Prices rise with
# depth (Progression.price).
WEAPON_PRICES = {"spreader_staff": 400, "triune_staff": 550, "sunseeker_staff": 700, "shotgun": 300, "double_barrel": 350, "magnum": 450, "marksman_rifle": 400, "sniper_rifle": 550, "laser_rifle": 500, "laser_pistol": 350, "mining_laser": 300,
                 "shortbow": 300, "longbow": 450, "greatbow": 650, "longsword": 350, "dagger": 300,
                 "spear": 400, "rapier": 450, "greatsword": 600}
CONSUMABLE_PRICES = {"healing_potion": 100, "cleansing_potion": 150, "haste_potion": 200,
                     "shield_potion": 500}          # (In this order in the shop)
# How many of each consumable a shop has (random, inclusive; picked with the
# dungeon). None in stock: not offered.
CONSUMABLE_SUPPLY = {"healing_potion": (1, 5), "cleansing_potion": (1, 3),
                     "haste_potion": (0, 2), "shield_potion": (0, 1)}
WEAPONS_IN_STOCK = 1            # Different weapons offered per shop
# Every Boon's base price (the first one of it; see boon_price)
BOON_PRICES = {"health_boon": 300, "gun_boon": 400, "wand_boon": 400, "magic_boon": 500,
               "beam_cooling_boon": 350, "speed_boon": 300, "fire_rate_boon": 400,
               "drawstring_boon": 450, "bow_boon": 400, "long_dash_boon": 300,
               "melee_boon": 400, "lunge_boon": 350,
               "reach_boon": 350, "cleaving_boon": 400,
               "defense_boon": 400, "resistance_boon": 300, "laser_boon": 400, "skill_boon": 1000,
               "crit_rate_boon": 400, "crit_damage_boon": 400,
               "team_boon": 400, "hearty_boon": 350}
BOONS_IN_STOCK = (1, 2)         # How many different Boons a shop offers (at random, inclusive)
# Each Boon of a kind the player already has costs more: the last one's price
# times BOON_PRICE_GROWTH, plus BOON_PRICE_STEP, rounded to the nearest 10
# (a 400g Boon: 400, then 570, 790, 1080...). See boon_price.
BOON_PRICE_GROWTH = 1.3
BOON_PRICE_STEP = 50


def boon_price(boon_id, have):
    """What the next of a Boon costs for a player who already has `have`."""
    price = BOON_PRICES[boon_id]
    for _ in range(have):
        price = int((price * BOON_PRICE_GROWTH + BOON_PRICE_STEP) / 10 + 0.5) * 10
    return price


def _draw_marked(screen, text, font, pos):
    """One line of text at `pos`, DIM except the parts between [[ and ]],
    which are gold (BOON_VALUE), and between << and >>, green (RichText)."""
    screen.blit(RichText.render_line(font, text, DIM, BOON_VALUE), pos)


class ShopItem:
    """One line in the shop: a weapon, a Boon, a consumable or the New
    Contract, with how many are left (`supply`; all but a consumable have
    just the one)."""

    def __init__(self, kind, item_id, price, supply=1):
        self.kind = kind            # "weapon", "boon", "consumable" or "contract"
        self.id = item_id
        self.price = price          # (A Boon's is its first's; see cost)
        self.supply = supply
        self.stocked = supply       # How many there were to start with (0: never offered)

    def cost(self, player):
        """What it costs `player` right now: a Boon costs more the more of
        it they have (boon_price), and everything costs more in later
        dungeons (Progression.price) - but the New Contract always costs
        its price."""
        if self.kind == "contract":
            return self.price
        if self.kind == "boon":
            return Progression.price(boon_price(self.id, player.boons.get(self.id, 0)))
        return Progression.price(self.price)

    @property
    def sold(self):
        """None left."""
        return self.supply <= 0

    @property
    def thing(self):
        """What's on sale: the QuestItem, Weapon, Boon or Consumable."""
        if self.kind == "contract":
            return QuestItems.get(self.id)
        if self.kind == "weapon":
            return Weapons.get(self.id)
        if self.kind == "boon":
            return Boons.get(self.id)
        return Consumables.get(self.id)

    @property
    def name(self):
        return self.thing.name

    @property
    def description(self):
        return self.thing.description

    def icon(self, size):
        return self.thing.icon(size)


def make_stock(rng):
    """A shop's goods: WEAPONS_IN_STOCK random weapons (of those with a
    price), one of each, 1-2 random Boons (BOONS_IN_STOCK), one of each, and
    every consumable with a random supply (CONSUMABLE_SUPPLY), leaving out
    any with none."""
    weapons = []                    # (Rarer ones less likely: Weapons.random_weapon)
    for _ in range(min(WEAPONS_IN_STOCK, len(WEAPON_PRICES))):
        weapons.append(Weapons.random_weapon(sorted(WEAPON_PRICES), rng, exclude=weapons))
    stock = [ShopItem("weapon", w, WEAPON_PRICES[w]) for w in weapons]
    boons = Boons.random_boons(rng.randint(*BOONS_IN_STOCK), pool=sorted(BOON_PRICES), rng=rng)   # (Rarer: less often)
    stock += [ShopItem("boon", b, BOON_PRICES[b]) for b in boons]
    for item_id, price in CONSUMABLE_PRICES.items():
        supply = rng.randint(*CONSUMABLE_SUPPLY.get(item_id, (1, 1)))
        if supply > 0:
            stock.append(ShopItem("consumable", item_id, price, supply))
    return stock


# --------------------------------------------------------------------------- #
# The merchant
# --------------------------------------------------------------------------- #
class Merchant(pygame.sprite.Sprite):
    """Stands in his booth looping his coin toss (frames 1-6 of his sheet).
    E to talk: he asks if the player wants to shop.

    When the player starts talking to him, he finishes the toss he's in the
    middle of (to the end of frame 6), then turns to them (frames 7-9) and
    holds frame 9 for as long as they're talking or shopping. When they're
    done, he turns back (frames 8 then 7) and goes back to tossing his coin
    from frame 1."""

    SHEET = "merchant_shop_sheet.png"
    FRAME_SIZE = (40, 40)
    FRAME_COUNT = 9                 # Frames in the sheet, side by side
    TOSS_FRAMES = range(0, 6)       # Frames 1-6: tossing the coin up and catching it
    TALK_FRAMES = range(6, 9)       # Frames 7-9: turning to the player (holds on 9)
    FPS = 7
    SCALE = 2
    FEET = (18.5, 38)               # Where his feet are in a frame (sheet pixels)
    HITBOX_SIZE = (40, 30)          # Around his feet (he's behind the counter anyway)
    FOOT_SHADOW = 36                # Pixels across the small shadow under his feet (Main.render_world)
    INTERACT_RANGE = 150            # Pixels from his feet: across the counter
    INTERACT_PROMPT = "Talk"
    NAME = "Merchant"
    GREETING = ["Ah, a customer! Come, come. Everything here is priced to sell... "
                "more or less.", "Care to see my wares?"]
    # ...his greeting instead for a player of the Merchant class
    FAMILIAR_GREETING = ["Ah, a custo- ...Hold on. Have we met? That coat, that hat... "
                         "you look awfully familiar.",
                         "Like looking in a mirror, it is. Well, one trader to another: "
                         "care to see my wares?"]
    # Once Ridico's beaten, carrying the Finished Contract: the first time he
    # thanks them (THANKS); then he offers to redeem it (REDEEM_CHOICES)
    THANKS = ["You! It's you! Word travels fast at the crossroads. Ridico's at rest, and "
              "that old contract of ours is finally settled.",
              "I owe you more than I can say, friend. But I can say this: that Finished "
              "Contract you're carrying? Hand it over, and you may take any one thing in "
              "my shop. Any one at all. Price be hanged."]
    REDEEM_ASK = ["Still holding that Finished Contract, I see. Ready to cash it in?"]
    REDEEM_CHOICES = ["Redeem it", "Just shop", "Not now"]
    REDEEM_LATER = ["Whenever you like. A deal's a deal."]
    CHOICES = ["Let's shop", "Not now"]
    DECLINE = ["Suit yourself. I'll be right here, if my luck holds."]
    _frames = None
    _flipped = None                 # The frames mirrored (made once, when first needed)

    def __init__(self, feet, room, group):
        super().__init__(group)
        self.room = room
        # The art faces left: mirror him when his booth is on the west wall
        self.flipped = room.shop_side == "west"
        self.hitbox = pygame.Rect((0, 0), self.HITBOX_SIZE)
        self.hitbox.midbottom = (round(feet[0]), round(feet[1]))
        self.time = 0.0             # Seconds into the coin toss loop
        self.mode = "toss"          # "toss", "finish" (the toss, then turn), "talk",
                                    # "return" (turning back to his toss)
        self.return_frames = []     # (return: the talking frames to play backward)
        self.return_time = 0.0
        self.finish_at = 0          # (finish: the frame count where the toss loop ends)
        self.talk_time = 0.0        # Seconds since he started turning to the player
        self.game = None            # Set on talking: to see when the player's done
        self.animate()

    @classmethod
    def frames(cls):
        if cls._frames is None:
            try:
                sheet = pygame.image.load(Assets.sprite(cls.SHEET)).convert_alpha()
            except (pygame.error, FileNotFoundError) as error:
                print(f"Merchant sprite missing, using placeholder: {error}")
                placeholder = pygame.Surface((40 * cls.SCALE, 40 * cls.SCALE), pygame.SRCALPHA)
                pygame.draw.circle(placeholder, (200, 170, 90), (40, 40), 30)
                cls._frames = [placeholder]
                return cls._frames
            w, h = cls.FRAME_SIZE
            count = min(cls.FRAME_COUNT, sheet.get_width() // w)
            cls._frames = [pygame.transform.scale_by(sheet.subsurface((i * w, 0, w, h)), cls.SCALE)
                           for i in range(count)]
        return cls._frames

    def portrait(self):
        return pygame.transform.scale_by(self.frames()[0], 2)

    def talking(self):
        """True while the player is talking to him or shopping."""
        game = self.game
        return game is not None and (game.dialogue is not None or game.shop_ui is not None)

    def update(self, dt, *_):
        if self.mode == "talk":
            self.talk_time += dt
        elif self.mode == "return":
            self.return_time += dt
            if int(self.return_time * self.FPS) >= len(self.return_frames):
                self.mode, self.time = "toss", 0.0          # Turned back: toss from frame 1
        else:
            self.time += dt
            if self.mode == "finish" and int(self.time * self.FPS) >= self.finish_at:
                self.mode, self.talk_time = "talk", 0.0     # Toss done: turn to them
        if self.mode in ("finish", "talk") and not self.talking():
            if self.mode == "talk":
                # Turn back: the talking frames shown so far, backward,
                # without the one he's on (from 9: 8 then 7)
                talk = list(self.TALK_FRAMES)
                shown = min(len(talk) - 1, int(self.talk_time * self.FPS))
                self.return_frames = talk[:shown][::-1]
                self.return_time = 0.0
                self.mode = "return" if self.return_frames else "toss"
                if self.mode == "toss":
                    self.time = 0.0
            else:
                self.mode = "toss"                          # Never turned: carry on
        self.animate()

    def frame_index(self):
        """Which frame of the sheet to show now."""
        fps = self.FPS
        if self.mode == "talk":
            talk = list(self.TALK_FRAMES)
            return talk[min(len(talk) - 1, int(self.talk_time * fps))]
        if self.mode == "return":
            back = self.return_frames
            return back[min(len(back) - 1, int(self.return_time * fps))]
        toss = list(self.TOSS_FRAMES)
        return toss[int(self.time * fps) % len(toss)]

    def animate(self):
        frames = self.frames()
        if self.flipped:
            if Merchant._flipped is None:
                Merchant._flipped = [pygame.transform.flip(f, True, False) for f in frames]
            frames = Merchant._flipped
        image = frames[min(self.frame_index(), len(frames) - 1)]
        fx, fy = self.FEET[0] * self.SCALE, self.FEET[1] * self.SCALE
        if self.flipped:
            fx = image.get_width() - fx
        self.image = image
        self.rect = image.get_rect(topleft=(round(self.hitbox.centerx - fx),
                                            round(self.hitbox.bottom - fy)))

    # --- Talking (see Interact.py) ---------------------------------------- #
    def interact_point(self):
        return self.hitbox.center

    def prompt_anchor(self):
        return self.rect.centerx, self.rect.top - 2

    def can_interact(self):
        return True

    def interact(self, game):
        """Talked to: start turning to the player, and return his dialogue
        (the shop offer, or the Finished Contract's thanks and redeem offer)."""
        self.game = game
        if self.mode == "return":
            # Talked to again while turning back: turn to them again from here
            talk = list(self.TALK_FRAMES)
            here = talk.index(self.frame_index())
            self.mode, self.talk_time = "talk", here / self.FPS
        elif self.mode == "toss":
            # Finish this toss (to the end of the loop), then turn to them
            loops = int(self.time * self.FPS) // len(self.TOSS_FRAMES)
            self.finish_at = (loops + 1) * len(self.TOSS_FRAMES)
            self.mode = "finish"

        player = game.player
        if QuestItems.FINISHED in player.quest_items:
            # The Contract's deal is done: he thanks them (the first time),
            # and offers to redeem it for any one thing, free
            pages = self.REDEEM_ASK if player.contract_thanked else self.THANKS
            player.contract_thanked = True

            def redeemed(choice):
                if choice == 0:
                    game.open_shop(self, free=True)
                elif choice == 1:
                    game.open_shop(self)
                elif choice == 2:
                    return Dialogue.Dialogue(self.NAME, self.REDEEM_LATER, portrait=self.portrait())
                return None
            return Dialogue.Dialogue(self.NAME, pages, choices=self.REDEEM_CHOICES,
                                     on_close=redeemed, portrait=self.portrait())

        def answered(choice):
            if choice == 0:
                game.open_shop(self)
                return None
            if choice == 1:
                return Dialogue.Dialogue(self.NAME, self.DECLINE, portrait=self.portrait())
            return None
        greeting = self.FAMILIAR_GREETING if player.player_class == "Merchant" else self.GREETING
        return Dialogue.Dialogue(self.NAME, greeting, choices=self.CHOICES,
                                 on_close=answered, portrait=self.portrait())


# --------------------------------------------------------------------------- #
# The shop screen
# --------------------------------------------------------------------------- #
PANEL_WIDTH = 800
DESC_SIZE = 21                  # An item's description's font size...
DESC_ONE_LINE_MIN = 18          # ...shrunk as far as this to fit on one line beside the price...
DESC_MIN_SIZE = 16              # ...else on two lines, shrunk as far as this (and any more cut off with "...")
ROW_HEIGHT = 74
HEADER = 64
FOOTER = 78
ICON = 44
BG = (14, 14, 20, 235)
BORDER = (190, 190, 205)
TITLE = (230, 195, 110)
TEXT = (235, 235, 245)
DIM = (150, 150, 165)
BOON_VALUE = (255, 205, 80)     # A Boon's value in its description (gold)
ROW_SELECTED = (230, 195, 110, 40)
CANT_AFFORD = (230, 90, 90)
GOOD = (130, 220, 140)
SOLD = (120, 120, 135)
MESSAGE_TIME = 2.5
VISIBLE_ITEMS = 5               # Goods shown at once; more scroll (Leave is always shown)
SCROLL_ARROW = (200, 200, 215)

_fonts = {}


def _font(size):
    if size not in _fonts:
        _fonts[size] = pygame.font.Font(None, size)
    return _fonts[size]


class CutsceneMerchant(pygame.sprite.Sprite):
    """The Merchant away from his booth, in a cutscene (Ridico's change; see
    Main.begin_merchant_entrance). He walks on ("walk", player_merchant_sheet:
    rows of an idle frame then WALK_FRAMES walking frames facing down, left
    and up; right mirrors left) to `target_x` and stands there ("stand",
    facing the way he walked). Struck down, he kneels ("kneel": the first
    KNEEL_FRAMES frames of merchant_shop_sheet's bottom row, looping, like
    Lucian's) and then collapses ("collapsed": that row's next frame); both
    face left in the sheet, mirrored when he faces right. He can get back
    up (stand_up), and step into a portal, shrinking away ("vanish",
    enter_portal). He can't be talked to (can_interact)."""

    WALK_SHEET = "player_merchant_sheet.png"
    SHOP_SHEET = Merchant.SHEET
    FRAME = 40                      # Pixels: each frame in both sheets is this square
    SCALE = 2
    WALK_FRAMES = 6
    WALK_FPS = 8
    WALK_SPEED = 150                # Pixels/second
    KNEEL_ROW = 1                   # merchant_shop_sheet's bottom row
    KNEEL_FRAMES = 4
    KNEEL_FPS = 5
    FOOT_OFFSET = 2                 # Empty rows under his feet in a frame (at that scale)
    HITBOX_SIZE = (30, 16)
    NAME = Merchant.NAME
    INTERACT_RANGE = 0
    INTERACT_PROMPT = ""
    solid = False                   # (Nothing bumps into him: Main leaves him out of the blockers)
    _cache = {}

    def __init__(self, feet, group, face_right=True):
        super().__init__(group)
        self.hitbox = pygame.Rect((0, 0), self.HITBOX_SIZE)
        self.hitbox.midbottom = (round(feet[0]), round(feet[1]))
        self.x = float(self.hitbox.centerx)
        self.face_right = face_right
        self.state = "stand"
        self.target_x = self.x
        self.time = 0.0
        self.animate()

    @classmethod
    def _frames(cls):
        """{"walk": [idle, walk...] facing left, "kneel": [kneel..., collapsed]
        facing left} (placeholders where a sheet's missing)."""
        if not cls._cache:
            size = cls.FRAME * cls.SCALE
            placeholder = pygame.Surface((size, size), pygame.SRCALPHA)
            pygame.draw.circle(placeholder, (200, 170, 90), (size // 2, size // 2), size // 3)

            def cut(name, row, count):
                try:
                    sheet = pygame.image.load(Assets.sprite(name)).convert_alpha()
                    f = cls.FRAME
                    return [pygame.transform.scale_by(sheet.subsurface((i * f, row * f, f, f)), cls.SCALE)
                            for i in range(count)]
                except (pygame.error, FileNotFoundError, ValueError) as error:
                    print(f"Merchant sprite missing, using placeholder: {error}")
                    return [placeholder] * count

            cls._cache["walk"] = cut(cls.WALK_SHEET, 1, cls.WALK_FRAMES + 1)    # (The left row)
            cls._cache["kneel"] = cut(cls.SHOP_SHEET, cls.KNEEL_ROW, cls.KNEEL_FRAMES + 1)
        return cls._cache

    @classmethod
    def portrait(cls):
        return pygame.transform.scale_by(Merchant.frames()[0], 2)

    def can_interact(self):
        return False

    def interact_point(self):
        return self.hitbox.center

    def walk_to(self, x):
        """Walk across to `x` (his middle), facing that way."""
        self.target_x = float(x)
        self.face_right = x > self.x
        self.state, self.time = "walk", 0.0

    @property
    def arrived(self):
        return self.state != "walk"

    def kneel(self):
        self.state, self.time = "kneel", 0.0
        self.animate()

    VANISH_TIME = 0.5               # Seconds he takes to shrink away into a portal

    def enter_portal(self):
        """Into the portal he's reached: he shrinks away, then he's gone."""
        self.state, self.time = "vanish", 0.0
        self.animate()

    def stand_up(self):
        """Back on his feet, facing the way he was."""
        self.state, self.time = "stand", 0.0
        self.animate()

    def face(self, x):
        """Turn to face the point `x` across from him."""
        self.face_right = x > self.x
        self.animate()

    def collapse(self):
        self.state = "collapsed"
        self.animate()

    def update(self, dt, *_):
        self.time += dt
        if self.state == "vanish" and self.time >= self.VANISH_TIME:
            self.kill()
            return
        if self.state == "walk":
            step = self.WALK_SPEED * dt
            if abs(self.target_x - self.x) <= step:
                self.x, self.state = self.target_x, "stand"
            else:
                self.x += step if self.target_x > self.x else -step
            self.hitbox.centerx = round(self.x)
        self.animate()

    def animate(self):
        frames = self._frames()
        if self.state == "walk":
            walk = frames["walk"][1:]
            image = walk[int(self.time * self.WALK_FPS) % len(walk)]
        elif self.state == "kneel":
            image = frames["kneel"][int(self.time * self.KNEEL_FPS) % self.KNEEL_FRAMES]
        elif self.state == "collapsed":
            image = frames["kneel"][self.KNEEL_FRAMES]
        else:
            image = frames["walk"][0]
        if self.face_right:
            image = pygame.transform.flip(image, True, False)
        if self.state == "vanish":                  # Shrinking away into the portal
            share = max(0.02, 1 - self.time / self.VANISH_TIME)
            image = pygame.transform.smoothscale_by(image, (share, share))
        self.image = image
        self.rect = image.get_rect(midbottom=(self.hitbox.centerx, self.hitbox.bottom + self.FOOT_OFFSET))


class ShopUI:
    """The merchant's wares over the room while the game waits. W/S (or the
    arrows, or the mouse) pick a line; E / Enter / Space / click buys it (or
    leaves, on "Leave"); Esc leaves. Up to VISIBLE_ITEMS goods show at once;
    with more, the list scrolls (following the selection, or with the mouse
    wheel), with arrows showing there's more above or below. "Leave" always
    shows, under the list."""

    def __init__(self, game, stock, free=False):
        self.game = game
        # Redeeming the Finished Contract: the next thing bought is free
        # (whatever its price), and the Contract's handed over
        self.free = free
        # Anything that started with none in stock isn't shown at all (bought-
        # out things stay, marked sold out)
        self.stock = [item for item in stock if item.stocked > 0]
        self.selected = 0
        self.closed = False
        self.message = ""
        self.message_color = TEXT
        self.message_time = 0.0
        self.row_rects = []         # [(Rect, row index)] as last drawn
        self.scroll = 0             # The first of the goods shown

    @property
    def rows(self):
        return len(self.stock) + 1      # The goods, then "Leave"

    @property
    def visible(self):
        """How many of the goods show at once."""
        return min(VISIBLE_ITEMS, len(self.stock))

    def clamp_scroll(self):
        self.scroll = max(0, min(self.scroll, len(self.stock) - self.visible))

    def follow_selection(self):
        """Scroll just enough that the selected line is showing."""
        if self.selected < len(self.stock):
            if self.selected < self.scroll:
                self.scroll = self.selected
            elif self.selected >= self.scroll + self.visible:
                self.scroll = self.selected - self.visible + 1
        self.clamp_scroll()

    def update(self, dt):
        self.message_time = max(0.0, self.message_time - dt)

    def say(self, text, color=TEXT):
        self.message, self.message_color, self.message_time = text, color, MESSAGE_TIME

    # --- Input --------------------------------------------------------------- #
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_w, pygame.K_UP):
                self.selected = (self.selected - 1) % self.rows
                self.follow_selection()
            elif event.key in (pygame.K_s, pygame.K_DOWN):
                self.selected = (self.selected + 1) % self.rows
                self.follow_selection()
            elif event.key in (pygame.K_e, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.choose(self.selected)
            elif event.key == pygame.K_ESCAPE:
                self.closed = True
            return True
        if event.type == pygame.MOUSEMOTION:
            hovered = self._row_at(event.pos)
            if hovered is not None:
                self.selected = hovered
            return True
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            hovered = self._row_at(event.pos)
            if hovered is not None:
                self.choose(hovered)
            return True
        if event.type == pygame.MOUSEWHEEL:
            self.scroll -= event.y
            self.clamp_scroll()
            return True
        return event.type == pygame.MOUSEBUTTONUP

    def _row_at(self, pos):
        for rect, index in self.row_rects:
            if rect.collidepoint(pos):
                return index
        return None

    def choose(self, index):
        if index >= len(self.stock):
            self.closed = True              # "Leave"
            return
        self.buy(self.stock[index])

    def status(self, item):
        """Why `item` can't be bought right now, or None if it can."""
        player = self.game.player
        if item.sold:
            return "Sold out"
        if item.kind == "consumable":
            if player.consumables.get(item.id, 0) >= item.thing.max_stack:
                return "Can't carry more"
        if player.gold < self.price_of(item):
            return "Not enough gold"
        return None

    def price_of(self, item):
        """What `item` costs here: nothing while redeeming the Contract."""
        return 0 if self.free else item.cost(self.game.player)

    def buy(self, item):
        """Buy one of `item` if the player can (else say why): pay, then
        set a weapon down by the counter, grant a Boon, unlock the Merchant
        class for the New Contract, or add a consumable to the player's."""
        problem = self.status(item)
        if problem is not None:
            self.say(problem + ".", CANT_AFFORD)
            return
        player = self.game.player
        price = self.price_of(item)
        player.gold -= price
        player.merchant_spent += price          # (This run's running total)
        if self.free:                           # The Contract's redeemed: handed over
            self.free = False
            player.quest_items.discard(QuestItems.FINISHED)
        item.supply -= 1
        Sound.play("coin_pickup")
        if item.kind == "weapon":
            self.game.place_bought_weapon(Weapons.get(item.id))
            self.say(f"Bought the {item.name}! It's on the floor by the counter.", GOOD)
        elif item.kind == "boon":
            Boons.grant(player, item.id)
            Sound.play("skill_unlock")
            self.say(f"Gained a {item.name}! ({item.thing.summary(player.boons[item.id])} "
                     "in all)", GOOD)
        elif item.kind == "contract":
            Save.unlock_class("Merchant")       # For good: every new game from now on
            Sound.play("skill_unlock")
            self.say("Signed! The Merchant can now be chosen when you start a new game.", GOOD)
        else:
            player.consumables[item.id] = player.consumables.get(item.id, 0) + 1
            Sound.play("skill_unlock")
            self.say(f"Bought a {item.name}.", GOOD)
        print(f"Bought {item.name} for {price} gold.")

    # --- Drawing ------------------------------------------------------------- #
    def draw(self, screen, area):
        player = self.game.player
        self.clamp_scroll()
        height = HEADER + ROW_HEIGHT * (self.visible + 1) + FOOTER
        panel = pygame.Rect(0, 0, PANEL_WIDTH, height)
        panel.center = area.center
        shade = pygame.Surface(area.size, pygame.SRCALPHA)
        shade.fill((0, 0, 0, 110))
        screen.blit(shade, area)
        body = pygame.Surface(panel.size, pygame.SRCALPHA)
        pygame.draw.rect(body, BG, body.get_rect(), border_radius=10)
        screen.blit(body, panel)
        pygame.draw.rect(screen, BORDER, panel, 2, border_radius=10)

        # Header: the title, and the player's gold
        title = _font(40).render("Merchant's Wares", True, TITLE)
        screen.blit(title, title.get_rect(midleft=(panel.left + 22, panel.top + HEADER // 2)))
        coin = Pickups.coin_image(9)
        gold = _font(32).render(str(player.gold), True, Pickups.GOLD_TEXT_COLOR)
        gold_rect = gold.get_rect(midright=(panel.right - 22, panel.top + HEADER // 2))
        screen.blit(gold, gold_rect)
        screen.blit(coin, coin.get_rect(midright=(gold_rect.left - 8, gold_rect.centery)))
        pygame.draw.line(screen, (70, 70, 85), (panel.left + 14, panel.top + HEADER),
                         (panel.right - 14, panel.top + HEADER), 1)

        self.row_rects = []
        shown = list(range(self.scroll, self.scroll + self.visible)) + [len(self.stock)]
        for slot, i in enumerate(shown):
            row = pygame.Rect(panel.left + 10, panel.top + HEADER + 6 + slot * ROW_HEIGHT,
                              panel.width - 20, ROW_HEIGHT - 8)
            self.row_rects.append((row, i))
            if i == self.selected:
                glow = pygame.Surface(row.size, pygame.SRCALPHA)
                pygame.draw.rect(glow, ROW_SELECTED, glow.get_rect(), border_radius=6)
                screen.blit(glow, row)
                pygame.draw.rect(screen, TITLE, row, 1, border_radius=6)
            if i == len(self.stock):
                leave = _font(30).render("Leave", True, TEXT)
                screen.blit(leave, leave.get_rect(midleft=(row.left + 16 + ICON + 14, row.centery)))
                continue
            self._draw_item(screen, row, self.stock[i])
        # Arrows: more goods above / below the ones showing
        x = panel.centerx
        if self.scroll > 0:
            y = panel.top + HEADER + 4
            pygame.draw.polygon(screen, SCROLL_ARROW, [(x - 7, y + 4), (x + 7, y + 4), (x, y - 3)])
        if self.scroll + self.visible < len(self.stock):
            y = panel.top + HEADER + 6 + self.visible * ROW_HEIGHT - 5
            pygame.draw.polygon(screen, SCROLL_ARROW, [(x - 7, y - 3), (x + 7, y - 3), (x, y + 4)])

        # Footer: the last purchase's message, and the controls
        foot_top = panel.bottom - FOOTER
        if self.message_time > 0:
            msg = _font(26).render(self.message, True, self.message_color)
            screen.blit(msg, msg.get_rect(midtop=(panel.centerx, foot_top + 10)))
        hint = _font(22).render("W/S or mouse: choose    E / Enter / click: buy    Esc: leave",
                                True, DIM)
        screen.blit(hint, hint.get_rect(midbottom=(panel.centerx, panel.bottom - 12)))

    @staticmethod
    def _description_lines(text, room, row):
        """Where to draw an item's description so it stays inside `room`
        pixels beside the price: [(y, marked line, font size)]. One line,
        shrunk to fit if it must (as far as DESC_ONE_LINE_MIN); too long for
        that, two lines, shrunk as far as DESC_MIN_SIZE; and longer still,
        the end of the second line is cut off with "..." """
        plain = RichText.strip(text)
        for size in range(DESC_SIZE, DESC_ONE_LINE_MIN - 1, -1):
            if _font(size).size(plain)[0] <= room:
                return [(row.top + 36 + (DESC_SIZE - size) // 2, text, size)]
        for size in range(DESC_SIZE, DESC_MIN_SIZE - 1, -1):
            lines = RichText.wrap(text, _font(size), room)
            if len(lines) <= 2:
                break
        font = _font(size)
        if len(lines) > 2:                      # (Even the smallest won't fit: cut the rest off)
            last = lines[1]
            while last and font.size(RichText.strip(last) + "...")[0] > room:
                last = last.rsplit(" ", 1)[0] if " " in last else ""
            lines = [lines[0], RichText.wrap(last, font, room)[0] + "..." if last else "..."]
        step = font.get_linesize() - 1
        top = row.top + 32 + (2 - len(lines)) * step // 2
        return [(top + k * step, line, size) for k, line in enumerate(lines)]

    def _draw_item(self, screen, row, item):
        player = self.game.player
        problem = self.status(item)
        frame = pygame.Rect(row.left + 14, 0, ICON + 8, ICON + 8)
        frame.centery = row.centery
        pygame.draw.rect(screen, (30, 30, 42), frame, border_radius=6)
        pygame.draw.rect(screen, (80, 80, 96), frame, 1, border_radius=6)
        icon = item.icon(ICON)
        screen.blit(icon, icon.get_rect(center=frame.center))
        left = frame.right + 14
        color = (SOLD if problem == "Sold out" else
                 Weapons.rarity_color(item.thing) if item.kind == "weapon" else
                 item.thing.rarity.color if item.kind == "boon" else TEXT)     # (Its rarity's color)
        name = _font(30).render(item.name, True, color)
        screen.blit(name, (left, row.top + 8))
        if item.kind == "consumable":
            have = player.consumables.get(item.id, 0)
            count = _font(22).render(f"Have {have}/{item.thing.max_stack}   "
                                     f"{item.supply} left", True, DIM)
            screen.blit(count, (left + name.get_width() + 12, row.top + 13))
        elif item.kind == "boon":
            have = player.boons.get(item.id, 0)
            count = _font(22).render(f"{item.thing.rarity.name} Boon    Have {have}", True, DIM)
            screen.blit(count, (left + name.get_width() + 12, row.top + 13))
        if item.kind == "boon":
            text = item.thing.shop_text(player.boons.get(item.id, 0))
        else:
            text = item.description
        room = row.right - 150 - left           # (Leaving space for the price)
        for line_y, line, size in self._description_lines(text, room, row):
            _draw_marked(screen, line, _font(size), (left, line_y))
        # Price (or SOLD), right-aligned
        if problem == "Sold out":
            price = _font(30).render("SOLD OUT" if item.kind == "consumable" else "SOLD", True, SOLD)
            screen.blit(price, price.get_rect(midright=(row.right - 16, row.centery)))
            return
        cost = self.price_of(item)
        color = CANT_AFFORD if player.gold < cost else Pickups.GOLD_TEXT_COLOR
        price = _font(30).render(str(cost), True, color)
        price_rect = price.get_rect(midright=(row.right - 16, row.centery))
        screen.blit(price, price_rect)
        coin = Pickups.coin_image(8)
        screen.blit(coin, coin.get_rect(midright=(price_rect.left - 6, price_rect.centery)))
