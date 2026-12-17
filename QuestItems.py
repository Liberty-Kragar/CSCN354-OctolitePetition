"""
QuestItems.py - Items the player is given for a quest (not bought, not used
up). They're kept in Player.quest_items (a set of ids) and listed on the
pause menu's Quest Items tab (see Main.draw_quest_tab).

    Finished Contract -- what the Unfulfilled Contract becomes once Ridico's
                   beaten: the Merchant thanks the player and lets them
                   redeem it for any one item in his shop, free (see
                   Shop.Merchant.interact).
    New Contract -- not a quest item: sometimes in the Merchant's shop once
                   Ridico's beaten (NEW_CONTRACT_CHANCE, NEW_CONTRACT_PRICE);
                   buying it unlocks the Merchant class for good (Save.unlock_class).
    Blasphemed Icon -- given by the third prayer at a Profaned Altar (SpecialRooms.py;
                   Main.PRAYERS_FOR_ICON; only in the first tier). Carried out
                   of the first tier's last floor, it opens a red portal beside
                   the usual one, leading to the Graveyard (Biome.HIDDEN_BIOMES:
                   the only way there). With the Unfulfilled Contract too, three
                   portals open, in a triangle. Prayers at the Graveyard's angel
                   statues purify it, step by step (ICON_PRAYERS; _icon_text).
    Witch Bounty -- the Witch Hunter's (SpecialRooms.WitchHunter: a special
                   room of the Library's and the Graveyard's): defeat BOUNTY_WITCHES (random,
                   set when it's given) Junior Witches. Its description
                   counts down the witches left (Player.bounty_left, in red).
                   Done, it becomes the Completed Bounty, which he takes back
                   for a reward (see Main.hand_in_bounty). Both are lost on
                   reaching a biome where he can't be found (one without
                   "hunter_room" in Biome.FEATURES: the Library and the
                   Graveyard have it).
    Bloodied Key -- the Apothecary's (SpecialRooms.Apothecary): given once the
                   Bone Mender has fled from the player and she's sure he's
                   Trousseau. Carried out of the second tier's last floor, it
                   opens a green portal beside the usual one, leading to his
                   Lab (Biome.HIDDEN_BIOMES: the only way there).
    Torn Slip  -- (four of them: LAB_SLIPS) given by reward chests on a Lab
                   floor with the Specimen Vault (SpecialRooms.VatConsole),
                   each with a scrawl like "2-7": the password's 2nd digit is
                   7 (Player.lab_slips). Gone once the vat's opened, or on
                   leaving the floor.
    Unfulfilled Contract -- the Merchant's, given in the first tier once the
                   player has spent CONTRACT_SPEND gold with him (see
                   Main.contract_offer_due and Main.offer_contract). Carried out of the first tier's last
                   floor, it opens a second, blue portal beside the usual one,
                   leading to the Crossroads (Biome.HIDDEN_BIOMES: the only
                   way there).

Usage:
    QuestItems.get("unfulfilled_contract").name
    QuestItems.get("unfulfilled_contract").icon(56)     # a Surface
"""

from dataclasses import dataclass
from typing import Callable

import pygame

CONTRACT = "unfulfilled_contract"
FINISHED = "finished_contract"      # The Contract, once Ridico's beaten
NEW_CONTRACT = "new_contract"       # (Not a quest item: sold by the Merchant; see Shop)
ICON = "blasphemed_icon"            # The Profaned Altars' gift
BLOODIED_KEY = "bloodied_key"       # The Apothecary's: the way to Trousseau's Lab
WITCH_BOUNTY = "witch_bounty"       # The Witch Hunter's bounty...
COMPLETED_BOUNTY = "completed_bounty"   # ...once enough witches are down
BOUNTY_WITCHES = (5, 8)         # Junior Witches a Witch Bounty asks for (random, inclusive)
CONTRACT_SPEND = 1500          # Gold spent with the Merchant (in the first tier) before he asks
NEW_CONTRACT_PRICE = 1000       # The New Contract's price (always the same)...
NEW_CONTRACT_CHANCE = 0.15      # ...and the chance a shop has it (once Ridico's beaten)


@dataclass(frozen=True)
class QuestItem:
    id: str
    name: str
    description: str
    paper: tuple                # The parchment's color...
    seal: tuple                 # ...and its wax seal's
    painter: Callable = None    # Draws it instead (function(size) -> Surface), if it isn't a paper
    describe: Callable = None   # Its description for a player (function(player) -> str), if it changes

    def text(self, player):
        """Its description as `player` sees it now. Words wrapped in [[ and
        ]] are shown highlighted (red; see Main.draw_quest_tab)."""
        return self.describe(player) if self.describe is not None else self.description

    def icon(self, size):
        """A rolled-open parchment with lines of writing and a wax seal (or
        whatever its painter draws)."""
        if self.painter is not None:
            return self.painter(size)
        image = pygame.Surface((size, size), pygame.SRCALPHA)
        page = pygame.Rect(0, 0, round(size * 0.66), round(size * 0.84))
        page.center = (size // 2, size // 2)
        shade = tuple(max(0, c - 40) for c in self.paper)
        pygame.draw.rect(image, self.paper, page, border_radius=3)
        for end in (page.top, page.bottom):     # The rolled ends
            roll = pygame.Rect(page.left - 3, end - 4, page.width + 6, 8)
            pygame.draw.rect(image, shade, roll, border_radius=4)
            pygame.draw.rect(image, self.paper, roll.inflate(-2, -3), border_radius=3)
        for i in range(4):                      # Lines of writing
            y = page.top + 9 + i * max(4, page.height // 7)
            pygame.draw.line(image, (90, 70, 50), (page.left + 6, y),
                             (page.right - 6 - (i % 2) * 6, y), 1)
        seal = (page.right - 7, page.bottom - 10)
        pygame.draw.circle(image, self.seal, seal, max(3, size // 9))
        pygame.draw.circle(image, tuple(min(255, c + 50) for c in self.seal), seal, max(1, size // 20))
        return image


def _draw_blasphemed_icon(size):
    """A small gilded icon on wood: a saint, haloed, hands at prayer, the
    gold flaking and a crack across it, its face smeared with blood."""
    s = size / 56
    image = pygame.Surface((size, size), pygame.SRCALPHA)
    board = pygame.Rect(round(10 * s), round(6 * s), round(36 * s), round(44 * s))
    pygame.draw.rect(image, (92, 58, 34), board, border_radius=round(3 * s))           # The wood
    pygame.draw.rect(image, (196, 158, 74), board, max(2, round(3 * s)), border_radius=round(3 * s))
    arch = board.inflate(-round(10 * s), -round(10 * s))
    pygame.draw.rect(image, (172, 128, 52), arch, border_radius=round(8 * s))          # Its gold ground
    halo = (arch.centerx, arch.top + round(11 * s))
    pygame.draw.circle(image, (238, 206, 112), halo, round(8 * s))
    pygame.draw.circle(image, (150, 108, 40), halo, round(8 * s), max(1, round(s)))
    pygame.draw.circle(image, (214, 176, 140), halo, round(5 * s))                     # The face...
    pygame.draw.line(image, (140, 14, 24), (halo[0] - round(4 * s), halo[1] - round(2 * s)),
                     (halo[0] + round(3 * s), halo[1] + round(4 * s)), max(2, round(2 * s)))   # ...smeared
    robe = [(arch.centerx - round(9 * s), arch.bottom - round(2 * s)), (arch.centerx, halo[1] + round(5 * s)),
            (arch.centerx + round(9 * s), arch.bottom - round(2 * s))]
    pygame.draw.polygon(image, (60, 40, 90), robe)                                      # The robe
    pygame.draw.line(image, (238, 206, 112), (arch.centerx, halo[1] + round(9 * s)),
                     (arch.centerx, halo[1] + round(15 * s)), max(1, round(2 * s)))     # Hands at prayer
    pygame.draw.lines(image, (40, 24, 16), False, [(board.left + round(4 * s), board.top + round(16 * s)),
                                                   (board.centerx - round(2 * s), board.top + round(22 * s)),
                                                   (board.centerx + round(4 * s), board.top + round(19 * s)),
                                                   (board.right - round(3 * s), board.top + round(27 * s))],
                      max(1, round(s)))                                                 # A crack
    for x, y in ((14, 40), (38, 12), (40, 34)):                                         # Flaked gold
        pygame.draw.circle(image, (92, 58, 34), (round(x * s), round(y * s)), max(1, round(1.5 * s)))
    pygame.draw.circle(image, (140, 14, 24), (round(42 * s), round(46 * s)), max(1, round(2 * s)))
    return image


def _draw_bloodied_key(size):
    """An old iron key, its ring and teeth dark with dried blood, a drop
    still running off its bit."""
    s = size / 56
    image = pygame.Surface((size, size), pygame.SRCALPHA)
    iron, iron_light, iron_dark = (132, 136, 142), (186, 190, 196), (70, 72, 78)
    blood, blood_dark = (150, 16, 24), (92, 8, 14)
    ring = (round(17 * s), round(17 * s))
    pygame.draw.circle(image, iron_dark, ring, round(11 * s))                   # The ring (a bow)...
    pygame.draw.circle(image, iron, ring, round(10 * s))
    pygame.draw.circle(image, (0, 0, 0, 0), ring, round(5 * s))
    pygame.draw.arc(image, iron_light, pygame.Rect(ring[0] - round(9 * s), ring[1] - round(9 * s),
                                                   round(18 * s), round(18 * s)), 1.6, 3.2, max(1, round(2 * s)))
    shaft = [(round(24 * s), round(22 * s)), (round(46 * s), round(44 * s))]    # ...the shaft...
    pygame.draw.line(image, iron_dark, *shaft, max(3, round(7 * s)))
    pygame.draw.line(image, iron, *shaft, max(2, round(5 * s)))
    for k, length in ((0, 7), (1, 5), (2, 8)):                                  # ...and its teeth
        x, y = round((36 + 4 * k) * s), round((34 + 4 * k) * s)
        pygame.draw.line(image, iron, (x, y), (x + round(length * 0.7 * s), y - round(length * 0.7 * s)),
                         max(2, round(4 * s)))
    # The blood: smeared on the ring and over the teeth, a drop running off
    pygame.draw.arc(image, blood, pygame.Rect(ring[0] - round(10 * s), ring[1] - round(10 * s),
                                              round(20 * s), round(20 * s)), 4.0, 6.0, max(2, round(4 * s)))
    pygame.draw.circle(image, blood_dark, (round(40 * s), round(37 * s)), max(2, round(4 * s)))
    pygame.draw.circle(image, blood, (round(43 * s), round(41 * s)), max(2, round(3 * s)))
    pygame.draw.circle(image, blood, (round(31 * s), round(29 * s)), max(1, round(2 * s)))
    pygame.draw.line(image, blood, (round(46 * s), round(46 * s)), (round(46 * s), round(51 * s)), max(1, round(2 * s)))
    pygame.draw.circle(image, blood, (round(46 * s), round(52 * s)), max(1, round(2 * s)))
    return image


ITEMS = {
    BLOODIED_KEY: QuestItem(
        BLOODIED_KEY, "Bloodied Key",
        "An old iron key, crusted with blood. The Apothecary took it from one of Trousseau's "
        "\"patients\"; it opens his lab. Leaving the second tier with it opens a green portal, "
        "to the Lab.",
        paper=(0, 0, 0), seal=(0, 0, 0), painter=_draw_bloodied_key),
    ICON: QuestItem(
        ICON, "Blasphemed Icon",
        "A small gilded icon of a saint long thought dead, the gold flaking from it and "
        "the face smeared with blood. It came up out of the third altar's bowl. Leaving "
        "the first tier with it opens a red portal, to the Graveyard.",
        paper=(0, 0, 0), seal=(0, 0, 0), painter=_draw_blasphemed_icon,
        describe=lambda player: _icon_text(player)),
    CONTRACT: QuestItem(
        CONTRACT, "Unfulfilled Contract",
        "An old contract, signed by two traders long ago and never settled. The Merchant "
        "asked you to carry it. Leaving the first tier with it opens a second portal, "
        "to the Crossroads.",
        paper=(222, 204, 160), seal=(170, 40, 40)),
    FINISHED: QuestItem(
        FINISHED, "Finished Contract",
        "The old contract between two traders. Its deal has been concluded: Ridico is at "
        "rest, and the Merchant owes you for it. Show it to him to redeem it for any one "
        "item in his shop, whatever its price.",
        paper=(232, 218, 176), seal=(200, 160, 50)),
    NEW_CONTRACT: QuestItem(
        NEW_CONTRACT, "New Contract",
        "A fresh contract, signed in the Merchant's own hand: take up his trade. "
        "Unlocks the Merchant as a class you can choose for every new game.",
        paper=(240, 236, 220), seal=(60, 120, 200)),
}


ICON_PRAYERS = 4                # Prayers at the Graveyard's angel statues that all but purify it


def _icon_text(player):
    """The Blasphemed Icon's description, and how far the prayers at the
    angel statues (Player.statue_prayers) have purified it."""
    base = ITEMS[ICON].description
    if getattr(player, "icon_purified", False):
        return ("A small gilded icon of a saint long thought dead. Your prayers, and the Cursed "
                "Soul's rest, have washed it clean: the gold shines and her face is serene, "
                "[[fully purified]]. Leaving the first tier with it opens a red portal, to the Graveyard.")
    prayers = min(ICON_PRAYERS, len(getattr(player, "statue_prayers", ())))
    if prayers <= 0:
        return base
    if prayers >= ICON_PRAYERS:
        return (base + " Your prayers at the angel statues have all but purified it: the blood is "
                "almost gone, and the saint's face shows through, [[nearly pure]].")
    return (base + f" Your prayers at the angel statues have begun to purify it: "
            f"[[{prayers} of {ICON_PRAYERS}]].")


def _bounty_text(player):
    """The Witch Bounty's description, counting down the witches left
    (Player.bounty_left)."""
    left = max(0, getattr(player, "bounty_left", 0))
    witches = "Junior Witch" if left == 1 else "Junior Witches"
    return (f"The Witch Hunter's bounty on the witches. Defeat [[{left}]] more "
            f"{witches}, then bring it back to him. It's void if you go somewhere he can't be found.")


ITEMS[WITCH_BOUNTY] = QuestItem(
    WITCH_BOUNTY, "Witch Bounty",
    "The Witch Hunter's bounty on the witches.",
    paper=(214, 200, 168), seal=(46, 62, 140), describe=_bounty_text)
ITEMS[COMPLETED_BOUNTY] = QuestItem(
    COMPLETED_BOUNTY, "Completed Bounty",
    "The Witch Hunter's bounty, every witch on it struck off. Bring it back to him "
    "for your reward. It's void if you go somewhere he can't be found.",
    paper=(232, 220, 186), seal=(200, 160, 50))


# The Torn Slips (the Lab's Specimen Vault): one for each digit of its password
LAB_SLIPS = [f"lab_slip_{i}" for i in range(1, 5)]


def _slip_text(slot):
    """The description of the Torn Slip for password digit `slot` (1-4): a
    function(player) showing its scrawl, "slot-digit" (Player.lab_slips)."""
    def text(player):
        digit = getattr(player, "lab_slips", {}).get(slot)
        code = f"{slot}-{digit}" if digit is not None else "?-?"
        return (f"A scrap of paper torn from a lab notebook, a hurried scrawl across it: [[{code}]]. "
                "Part of a code, perhaps - for something on this floor. It won't mean anything "
                "anywhere else.")
    return text


def _draw_slip(size):
    """A torn scrap of yellowed paper, scribbled on."""
    image = pygame.Surface((size, size), pygame.SRCALPHA)
    s = size / 56
    paper = [(10, 14), (44, 9), (47, 20), (43, 27), (46, 40), (12, 46), (8, 34), (13, 26)]
    points = [(round(x * s), round(y * s)) for x, y in paper]
    pygame.draw.polygon(image, (226, 214, 170), points)
    pygame.draw.polygon(image, (150, 132, 92), points, max(1, round(s)))
    for i, (x0, x1) in enumerate(((15, 38), (15, 32), (17, 40))):
        y = round((21 + i * 7) * s)
        pygame.draw.line(image, (60, 50, 70), (round(x0 * s), y), (round(x1 * s), y + round(2 * s)), max(1, round(2 * s)))
    pygame.draw.circle(image, (70, 160, 90), (round(38 * s), round(38 * s)), max(2, round(3 * s)))    # A green stain
    return image


for _slot, _id in enumerate(LAB_SLIPS, start=1):
    ITEMS[_id] = QuestItem(_id, "Torn Slip", "A scrap of paper.", paper=(0, 0, 0), seal=(0, 0, 0),
                           painter=_draw_slip, describe=_slip_text(_slot))


def get(item_id):
    """The QuestItem with id `item_id`."""
    return ITEMS[item_id]
