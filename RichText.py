"""Highlighted text, shared by every description renderer (Main's
tooltips, menus and pause-menu tabs, the shop, the Boon cards on loading
screens, interact bubbles, SpecialRooms' text):

    [[...]]   gold  -- a live value, or what an upgrade changed or added
                       (drawn in whatever color the caller passes as `gold`
                       to color(): red in quest item descriptions)
    <<...>>   green -- a bonus the player gains ("You gain <<+10% damage
                       reduction>>."): every % bonus is worded and marked so

They can nest; the innermost wins ("<<+10% [[(20% total)]] gun damage>>":
the total gold, the rest green)."""

import re

import pygame

GREEN = (120, 225, 120)         # The color of <<...>> pieces

_MARKS = re.compile(r"(\[\[|\]\]|<<|>>)")


def pieces(text):
    """[(piece, style)] of `text`, in order: style None (plain), "gold" or
    "green", the markers themselves dropped."""
    out, stack = [], []
    for token in _MARKS.split(text):
        if token == "[[":
            stack.append("gold")
        elif token == "<<":
            stack.append("green")
        elif token in ("]]", ">>"):
            kind = "gold" if token == "]]" else "green"
            for i in range(len(stack) - 1, -1, -1):
                if stack[i] == kind:
                    del stack[i]
                    break
        elif token:
            out.append((token, stack[-1] if stack else None))
    return out


def strip(text):
    """`text` without its markers."""
    return _MARKS.sub("", text)


def color(style, plain, gold):
    """The color for a piece of `style`: green for a bonus, `gold` for a
    gold piece, else `plain`."""
    if style == "green":
        return GREEN
    return gold if style else plain


def wrap(text, font, width):
    """`text` split into lines no wider than `width` in `font`, each still
    marked (a highlight running across a line break is closed at the end of
    one line and opened again on the next)."""
    words = [[]]                            # Each word: [(chunk, style), ...]
    for piece, style in pieces(text):
        for k, chunk in enumerate(re.split(r" +", piece)):
            if k > 0:
                words.append([])            # (A space: a new word)
            if chunk:
                words[-1].append((chunk, style))
    words = [w for w in words if w]
    marks = {"gold": ("[[", "]]"), "green": ("<<", ">>")}

    def marked(line):                       # Words back to marked text
        segments = []
        for i, word in enumerate(line):
            if i > 0:                       # (The space between: highlighted if both sides are)
                before, after = line[i - 1][-1][1], word[0][1]
                segments.append((" ", before if before == after else None))
            segments += word
        out, style_now = "", None
        for chunk, style in segments:
            if style != style_now:
                out += (marks[style_now][1] if style_now else "") + (marks[style][0] if style else "")
                style_now = style
            out += chunk
        return out + (marks[style_now][1] if style_now else "")

    def plain(line):                        # Words back to unmarked text (for measuring)
        return " ".join("".join(c for c, _ in word) for word in line)

    lines, line = [], []
    for word in words:
        if line and font.size(plain(line + [word]))[0] > width:
            lines.append(line)
            line = []
        line.append(word)
    if line:
        lines.append(line)
    return [marked(l) for l in lines]


def render_line(font, text, plain, gold):
    """One line of marked text, as a single surface."""
    parts = [font.render(piece, True, color(style, plain, gold)) for piece, style in pieces(text)]
    if not parts:
        return font.render("", True, plain)
    surface = pygame.Surface((sum(p.get_width() for p in parts), max(p.get_height() for p in parts)),
                             pygame.SRCALPHA)
    x = 0
    for part in parts:
        surface.blit(part, (x, 0))
        x += part.get_width()
    return surface
