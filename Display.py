"""The game window, and full screen.

The game always draws at its own size (Main.SCREEN_WIDTH x SCREEN_HEIGHT).
The window is made with pygame.SCALED, so in full screen SDL scales that
picture up as far as it fits, keeping its shape, and fills whatever's left
over at the sides (or top and bottom) with black bars. Mouse positions are
mapped back to the game's own coordinates for us, so nothing else changes.
The window is RESIZABLE too: maximized (or dragged bigger or smaller), the
game is scaled to fit it the same way, with black bars where its shape
differs.

On Windows the game declares itself DPI-aware (on import, before pygame
opens a window): otherwise, with display scaling above 100% (say 125%),
Windows tells SDL the screen is smaller than it is and then stretches the
game's finished picture up itself, blurring it. Aware, the game's picture is
scaled once, straight to the screen's real pixels, by nearest pixel (sharp
edges: SDL_RENDER_SCALE_QUALITY "0"). (So the window shows the game at its
own size, pixel for pixel, rather than enlarged by Windows' scaling.)

Alt+Enter switches between the window and full screen, from anywhere (the
main menu, a run, a loading screen...): each event loop asks handle(event)
first.

Usage:
    screen = Display.open((width, height), "Title")
    for event in pygame.event.get():
        if Display.handle(event):
            continue
"""

import os
import sys

os.environ.setdefault("SDL_RENDER_SCALE_QUALITY", "0")     # Scaled by nearest pixel: sharp


def _make_dpi_aware():
    """Windows: the screen's real pixels, not a scaled-down pretend screen
    (see the module's notes). Must come before pygame opens a window."""
    if sys.platform != "win32":
        return
    try:
        import ctypes
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)      # Per monitor (Windows 8.1+)
        except (AttributeError, OSError):
            ctypes.windll.user32.SetProcessDPIAware()           # (Older Windows: system-wide)
    except Exception as error:                                  # (Never stop the game over it)
        print(f"Couldn't make the game DPI-aware: {error}")


_make_dpi_aware()

import pygame


def open(size, title):
    """The game's window (scaled: see the module's notes)."""
    try:
        screen = pygame.display.set_mode(size, pygame.SCALED | pygame.RESIZABLE)
    except pygame.error:                # (No scaling to be had, e.g. a headless test: a plain window)
        screen = pygame.display.set_mode(size)
    pygame.display.set_caption(title)
    return screen


def is_fullscreen():
    surface = pygame.display.get_surface()
    return bool(surface is not None and surface.get_flags() & pygame.FULLSCREEN)


def toggle():
    """Window <-> full screen (black bars where the screen's shape differs
    from the game's). Returns True if it switched."""
    try:
        return bool(pygame.display.toggle_fullscreen())
    except pygame.error as error:
        print(f"Couldn't switch full screen: {error}")
        return False


def is_toggle(event):
    """Alt+Enter (either Alt, either Enter)."""
    return (event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_KP_ENTER)
            and bool(event.mod & pygame.KMOD_ALT))


def handle(event):
    """Switch full screen on Alt+Enter. True if `event` was that, or the
    window being resized (and so nothing else should act on it)."""
    if is_toggle(event):
        toggle()
        return True
    return event.type == pygame.VIDEORESIZE     # (The window resized: SDL rescales the game itself)
