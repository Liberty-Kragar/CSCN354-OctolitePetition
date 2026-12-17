"""
Interact.py - Things the player can walk up to and use with the interact key
(E): NPCs to talk to, chests and weapons or consumables on the floor
(Pickups.py), the special rooms' objects (SpecialRooms.py), a trap's
buttons (Traps.py), the abyss's edge and the secret wall (Main.py).

An interactable is any object with:
    INTERACT_RANGE      pixels: how close the player's hitbox center must be
                        to its interact_point()
    INTERACT_PROMPT     the verb shown in the prompt, e.g. "Talk"
    interact_point()    (x, y) in room coordinates that distance is measured from
    prompt_anchor()     (x, y): bottom middle of where the prompt bubble goes
    INTERACT_DETAIL     (optional) a second, smaller line under the verb, e.g.
                        what a weapon on the floor does
    INTERACT_HIGHLIGHT  (optional) (text, color): a part of the prompt drawn
                        in its own color, e.g. a weapon's name in its rarity's
    can_interact()      True while it can be used (optional: always if missing)
    interact(game)      use it, e.g. open a Dialogue (see Dialogue.py)

Main.py gathers the current room's interactables (Game.interactables), shows
"[E] Talk" over the nearest one in range, and calls its interact() when the
key is pressed.

Usage:
    import Interact
    target = Interact.nearest(things, player.hitbox.center)
    if target:
        Interact.draw_prompt(world, font, target)
"""

import math

import pygame

KEY =pygame.K_e                # The interact key...
KEY_NAME = "E"                  # ...as shown in prompts

PROMPT_BG = (14, 14, 20, 210)
PROMPT_BORDER = (190, 190, 205)
PROMPT_TEXT = (235, 235, 245)
KEY_BG = (215, 175, 60)         # The little key cap
KEY_TEXT = (25, 20, 10)
PROMPT_PADDING = 6
PROMPT_BOB = 3                  # Pixels the bubble bobs up and down by
PROMPT_BOB_SPEED = 1.0          # Bobs per second
DETAIL_TEXT = (180, 180, 195)
DETAIL_SIZE = 18

_detail_font = None


def usable(thing):
    """Whether `thing` can be used right now (its can_interact(), or True if
    it has none)."""
    check = getattr(thing, "can_interact", None)
    return check() if check is not None else True


def nearest(things, point):
    """The closest usable thing whose INTERACT_RANGE reaches `point` (the
    player's hitbox center), or None."""
    point = pygame.math.Vector2(point)
    best, best_distance = None, None
    for thing in things:
        if not usable(thing):
            continue
        distance = point.distance_to(thing.interact_point())
        if distance <= thing.INTERACT_RANGE and (best is None or distance < best_distance):
            best, best_distance = thing, distance
    return best


def draw_prompt(surface, font, thing, time_ms=None):
    """A small bubble over `thing`: a key cap with KEY_NAME, then its verb
    (and its INTERACT_DETAIL, if it has one, in smaller text underneath)."""
    global _detail_font
    time_ms = pygame.time.get_ticks() if time_ms is None else time_ms
    key = font.render(KEY_NAME, True, KEY_TEXT)
    verb = font.render(thing.INTERACT_PROMPT, True, PROMPT_TEXT)
    # (A part of it in its own color, e.g. a weapon's name in its rarity's)
    highlight = getattr(thing, "INTERACT_HIGHLIGHT", None)
    if highlight is not None and highlight[0] in thing.INTERACT_PROMPT:
        before, _, after = thing.INTERACT_PROMPT.partition(highlight[0])
        parts = [font.render(before, True, PROMPT_TEXT) if before else None,
                 font.render(highlight[0], True, highlight[1]),
                 font.render(after, True, PROMPT_TEXT) if after else None]
        parts = [p for p in parts if p is not None]
        verb = pygame.Surface((sum(p.get_width() for p in parts), max(p.get_height() for p in parts)),
                              pygame.SRCALPHA)
        x = 0
        for p in parts:
            verb.blit(p, (x, 0))
            x += p.get_width()
    detail_text = getattr(thing, "INTERACT_DETAIL", None)
    detail = None
    if detail_text:
        if _detail_font is None:
            _detail_font = pygame.font.Font(None, DETAIL_SIZE)
        import RichText             # (A consumable's: its bonus green)
        detail = RichText.render_line(_detail_font, detail_text, DETAIL_TEXT, DETAIL_TEXT)
    pad = PROMPT_PADDING
    cap = pygame.Rect(0, 0, key.get_width() + 2 * pad, key.get_height() + pad)
    width = cap.width + pad + verb.get_width() + 2 * pad
    height = cap.height + 2 * pad
    if detail is not None:
        width = max(width, detail.get_width() + 2 * pad)
        height += detail.get_height() + pad // 2
    bubble = pygame.Surface((width, height), pygame.SRCALPHA)
    pygame.draw.rect(bubble, PROMPT_BG, bubble.get_rect(), border_radius=6)
    pygame.draw.rect(bubble, PROMPT_BORDER, bubble.get_rect(), width=1, border_radius=6)
    cap.topleft = (pad, pad)
    pygame.draw.rect(bubble, KEY_BG, cap, border_radius=4)
    bubble.blit(key, key.get_rect(center=cap.center))
    bubble.blit(verb, verb.get_rect(midleft=(cap.right + pad, cap.centery)))
    if detail is not None:
        bubble.blit(detail, (pad, cap.bottom + pad // 2 + 1))

    x, y = thing.prompt_anchor()
    bob = round(PROMPT_BOB * math.sin(time_ms / 1000 * PROMPT_BOB_SPEED * 2 * math.pi))
    rect = bubble.get_rect(midbottom=(round(x), round(y) + bob))
    rect.clamp_ip(surface.get_rect())          # Never off the edge of the room
    surface.blit(bubble, rect)
