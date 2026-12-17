"""
Lighting.py - Darkness for dark rooms.

A dark room is covered in near-black, with soft circles of light cut out of
it. Each light is (center, radius): the player carries one everywhere, each
doorway has a faint one, the room may have its own (Room.light_spots, e.g.
the Cave's glowing mushrooms), and enemies briefly glow when they attack
(see Enemy.reveal). Main.light_sources gathers them.

Usage:
    import Lighting
    Lighting.draw_darkness(surface, [(player_pos, Lighting.PLAYER_LIGHT_RADIUS),
                                     (enemy_pos, 80)])
"""

import pygame

DARKNESS_ALPHA = 250            # Alpha of the darkness outside the lights (255 would be pitch black)
PLAYER_LIGHT_RADIUS = 160       # Pixels: the player's bubble of visibility
DOOR_LIGHT_RADIUS = 46          # A faint glow at each doorway, so exits can
                                # be found in the dark
SOFT_EDGE = 0.45                # Fraction of a light's radius that fades out
                                # (0 = hard edge, 1 = fades from the center)
RADIUS_STEP = 4                 # Light sizes are rounded to this, so they
                                # can be cached

_light_cache = {}               # radius -> Surface
_dark_cache = {}                # size -> Surface


def _light(radius):
    """A square of darkness with a soft round hole in the middle: alpha 0
    at the center, rising to DARKNESS_ALPHA at the edge."""
    radius = max(RADIUS_STEP, round(radius / RADIUS_STEP) * RADIUS_STEP)
    if radius not in _light_cache:
        size = radius * 2
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        surface.fill((0, 0, 0, DARKNESS_ALPHA))
        inner = radius * (1 - SOFT_EDGE)
        # Draw from the outside in, each ring a little more transparent.
        for r in range(radius, 0, -1):
            if r <= inner:
                alpha = 0
            else:
                t = (r - inner) / (radius - inner)      # 0 inside .. 1 at edge
                alpha = round(DARKNESS_ALPHA * t * t * (3 - 2 * t))  # Smooth
            pygame.draw.circle(surface, (0, 0, 0, alpha), (radius, radius), r)
        _light_cache[radius] = surface
    return _light_cache[radius]


def draw_darkness(surface, lights):
    """Cover `surface` in darkness except around each (center, radius)
    light. Overlapping lights add up naturally."""
    size = surface.get_size()
    if size not in _dark_cache:
        _dark_cache[size] = pygame.Surface(size, pygame.SRCALPHA)
    darkness = _dark_cache[size]
    darkness.fill((0, 0, 0, DARKNESS_ALPHA))
    for center, radius in lights:
        if radius <= 0:
            continue
        light = _light(radius)
        # Keep whichever is more transparent: the darkness or the light hole.
        darkness.blit(light, light.get_rect(center=(round(center[0]), round(center[1]))),
                      special_flags=pygame.BLEND_RGBA_MIN)
    surface.blit(darkness, (0, 0))
