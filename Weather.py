"""
Weather.py - Weather drawn over the room view (in screen space, so it falls
the same however the camera scrolls).

Mist: a slight mist, always drifting over the view, for biomes with "mist"
in their FEATURES (the Graveyard; see Biome.py): a faint haze with soft
banks of mist drifting slowly across it. For Ceraphina it thickens
(set_heavy) and turns from dull red to blue (set_tint).

Rain: light rain, always falling, for biomes with "rain" in their FEATURES
(the Crossroads; see Biome.py). Thin slanted streaks fall across the
view, each ending in a small splash ring where it lands, under a faint
gray-blue gloom.

Cloud shadows: for biomes with "clouds" in their FEATURES (Heaven): the
soft shadows of clouds passing high overhead, sliding slowly across the
floor (and everything on it), each a lumpy patch of shade.

Embers: for biomes with "embers" in their FEATURES (Hell): thin glowing
embers floating slowly upwards, swaying as they rise, flickering, and
fading out as they cool.

Cloud shadows and embers keep to the world, not the screen: they're drawn
offset by their `scroll` (the camera's top-left in the room, pixels, which
Main sets before drawing), so they stay put as the view scrolls (rather
than following it about).

Usage:
    rain = Weather.Rain((width, height))
    rain.update(dt)
    rain.draw(screen, view_rect)        # view_rect: where the room is drawn
    rain.set_heavy()                    # A downpour from now on (builds up over HEAVY_RAMP)
"""

import math
import random

import pygame

RAIN_DROPS = 90                 # Streaks falling at once (light rain)
RAIN_SPEED = (620, 820)         # Pixels/second each falls (random per drop)
RAIN_ANGLE = 12                 # Degrees the rain slants (falling a little to the left)
RAIN_LENGTH = (10, 18)          # Pixels long each streak is
RAIN_COLOR = (170, 190, 210)
RAIN_ALPHA = (70, 140)          # How see-through each streak is (random per drop)
SPLASH_TIME = 0.25              # Seconds a splash ring grows and fades
SPLASH_SIZE = 7                 # Pixels across a splash grows to
RAIN_GLOOM = (20, 30, 45, 38)   # A faint tint over everything while it rains
# Heavy rain (set_heavy; the downpour as Ridico becomes the Unchosen): more
# drops, falling faster and longer, under a darker gloom
HEAVY_DROPS = 230
HEAVY_SPEED = (900, 1150)
HEAVY_LENGTH = (18, 30)
HEAVY_ALPHA = (100, 180)
HEAVY_GLOOM = (14, 22, 36, 70)
HEAVY_RAMP = 2.5                # Seconds it takes to build up to full strength


MIST_COLOR = (205, 120, 112)         # A dull red...
MIST_CERAPHINA = (120, 150, 215)     # ...turning blue as Ceraphina appears (set_tint)
MIST_TINT_TIME = 2.5            # Seconds a change of tint takes
MIST_BANKS = 9                  # Soft banks of mist drifting across the view...
MIST_SIZE = (360, 620)          # ...each this wide (random; half as tall)...
MIST_ALPHA = (40, 68)           # ...this thick at its heart (random; light: it's slight)...
MIST_DRIFT = (8, 22)            # ...drifting sideways this fast (pixels/second, random)
MIST_HAZE = 22                  # A faint, even haze under the banks
MIST_HEAVY = 1.8                # set_heavy (as Ceraphina appears): everything this much thicker...
MIST_RAMP = 2.5                 # ...building up over this many seconds


CLOUD_SHADOWS = 5               # Cloud shadows passing over at once...
CLOUD_SHADOW_SIZE = (260, 460)  # ...each about this wide (random; a bit over half as tall)...
CLOUD_SHADOW_ALPHA = (34, 50)   # ...this dark (random)...
CLOUD_SHADOW_COLOR = (40, 52, 84)   # ...in a cool blue-gray shade...
CLOUD_DRIFT = (16, 26)          # ...drifting this fast (pixels/second, random)...
CLOUD_ANGLE = 14                # ...all the same way: rightwards, this many degrees downwards
CLOUD_SPAN = 2.2                # (They wrap round a field this many view-widths across, so they come and go)

EMBERS = 46                     # Embers in the air at once...
EMBER_RISE = (14, 34)           # ...each rising this fast (pixels/second, random)...
EMBER_SWAY = (6, 16)            # ...swaying side to side this far (pixels, random)...
EMBER_LIFE = (3.5, 7.0)         # ...glowing this long before it's cooled away (seconds, random)
EMBER_COLORS = ((255, 196, 92), (255, 140, 44), (236, 82, 30))   # Hot to cooling
EMBER_GLOW = (255, 110, 40)     # The faint glow round each


class CloudShadows:
    """The shadows of clouds passing overhead, over a view `size` (width,
    height) pixels. Same use as Mist: update(dt), draw(surface, view)
    (and `scroll`, see above). set_heavy() does nothing."""

    _images = {}                    # seed -> a shadow's image

    def __init__(self, size, rng=None):
        self.size = size
        self.rng = rng or random.Random()
        self.scroll = (0, 0)
        width, height = size
        self.field = (width * CLOUD_SPAN, height * CLOUD_SPAN)
        angle = math.radians(CLOUD_ANGLE)
        self.direction = pygame.math.Vector2(math.cos(angle), math.sin(angle))
        self.shadows = []
        for _ in range(CLOUD_SHADOWS):
            seed = self.rng.randrange(1 << 30)
            self.shadows.append({"pos": pygame.math.Vector2(self.rng.uniform(0, self.field[0]),
                                                            self.rng.uniform(0, self.field[1])),
                                 "image": self.shadow_image(seed, self.rng.randint(*CLOUD_SHADOW_SIZE),
                                                            self.rng.randint(*CLOUD_SHADOW_ALPHA)),
                                 "speed": self.rng.uniform(*CLOUD_DRIFT)})
        self.layer = pygame.Surface(size, pygame.SRCALPHA)

    @classmethod
    def shadow_image(cls, seed, w, alpha):
        """A cloud's soft, lumpy shadow: several overlapping puffs (drawn
        small, then scaled up smooth, so its edges are soft). Cached."""
        key = (seed, w, alpha)
        if key not in cls._images:
            rng = random.Random(seed)
            h = round(w * 0.6)
            small = pygame.Surface((w // 6, h // 6), pygame.SRCALPHA)
            sw, sh = small.get_size()
            puffs = [(sw / 2, sh / 2, sw * 0.26)]
            for _ in range(rng.randint(5, 8)):
                puffs.append((rng.uniform(sw * 0.25, sw * 0.75), rng.uniform(sh * 0.32, sh * 0.68),
                              rng.uniform(sw * 0.1, sw * 0.18)))
            for x, y, r in puffs:
                pygame.draw.circle(small, (*CLOUD_SHADOW_COLOR, alpha), (round(x), round(y)), round(r))
            image = pygame.transform.smoothscale(small, (sw * 2, sh * 2))
            image = pygame.transform.smoothscale(image, (w, h))
            cls._images[key] = image
        return cls._images[key]

    def set_heavy(self, heavy=True):
        pass

    def update(self, dt):
        for shadow in self.shadows:
            shadow["pos"] += self.direction * shadow["speed"] * dt
            shadow["pos"].x %= self.field[0]
            shadow["pos"].y %= self.field[1]

    def draw(self, surface, view):
        """Draw the shadows over `view` (a Rect of `surface`, the room view)."""
        layer = self.layer
        layer.fill((0, 0, 0, 0))
        fw, fh = self.field
        for shadow in self.shadows:
            image = shadow["image"]
            # Where it is in the world, seen from the camera (wrapping round the field)
            x = (shadow["pos"].x - self.scroll[0]) % fw - image.get_width() / 2
            y = (shadow["pos"].y - self.scroll[1]) % fh - image.get_height() / 2
            for dx in (0, -fw):
                for dy in (0, -fh):
                    layer.blit(image, (round(x + dx), round(y + dy)), special_flags=pygame.BLEND_RGBA_MAX)
        surface.blit(layer, view.topleft, area=pygame.Rect((0, 0), view.size))


class Embers:
    """Thin embers floating slowly up through a view `size` (width, height)
    pixels. Same use as Mist: update(dt), draw(surface, view) (and
    `scroll`, see above). set_heavy() does nothing."""

    _glow = None

    def __init__(self, size, rng=None):
        self.size = size
        self.rng = rng or random.Random()
        self.scroll = (0, 0)
        self.embers = [self._new_ember(age=self.rng.random()) for _ in range(EMBERS)]
        self.layer = pygame.Surface(size, pygame.SRCALPHA)
        self.time = 0.0

    def _new_ember(self, age=0.0):
        """A new ember somewhere in the world round the view (`age`: how far
        through its life it already is, 0-1)."""
        rng = self.rng
        width, height = self.size
        life = rng.uniform(*EMBER_LIFE)
        return {"pos": pygame.math.Vector2(self.scroll[0] + rng.uniform(-40, width + 40),
                                           self.scroll[1] + rng.uniform(0, height + 60)),
                "rise": rng.uniform(*EMBER_RISE), "sway": rng.uniform(*EMBER_SWAY),
                "phase": rng.uniform(0, math.tau), "life": life, "age": age * life,
                "length": rng.randint(3, 6), "flicker": rng.uniform(5, 11)}

    @classmethod
    def glow_image(cls):
        """The faint round glow drawn behind every ember (made once)."""
        if cls._glow is None:
            cls._glow = pygame.Surface((9, 9), pygame.SRCALPHA)
            for r, alpha in ((4, 26), (3, 40), (2, 60)):
                pygame.draw.circle(cls._glow, (*EMBER_GLOW, alpha), (4, 4), r)
        return cls._glow

    def set_heavy(self, heavy=True):
        pass

    def update(self, dt):
        self.time += dt
        for i, ember in enumerate(self.embers):
            ember["age"] += dt
            ember["pos"].y -= ember["rise"] * dt
            if ember["age"] >= ember["life"]:
                self.embers[i] = self._new_ember()

    def draw(self, surface, view):
        """Draw the embers over `view` (a Rect of `surface`, the room view)."""
        layer = self.layer
        layer.fill((0, 0, 0, 0))
        glow = self.glow_image()
        for ember in self.embers:
            share = ember["age"] / ember["life"]
            fade = min(1.0, share / 0.15, (1 - share) / 0.35)       # Kindling, then cooling away
            flicker = 0.75 + 0.25 * math.sin(self.time * ember["flicker"] + ember["phase"] * 3)
            alpha = round(255 * fade * flicker)
            if alpha <= 4:
                continue
            sway = ember["sway"] * math.sin(self.time * 0.9 + ember["phase"])
            x = ember["pos"].x - self.scroll[0] + sway
            y = ember["pos"].y - self.scroll[1]
            if not (-6 <= x < self.size[0] + 6 and -6 <= y < self.size[1] + 6):
                continue
            color = EMBER_COLORS[min(len(EMBER_COLORS) - 1, int(share * len(EMBER_COLORS)))]
            glow.set_alpha(round(255 * fade))
            layer.blit(glow, (round(x) - 4, round(y) - 3))
            # A thin streak, leaning the way it's swaying
            lean = math.cos(self.time * 0.9 + ember["phase"]) * 0.8
            pygame.draw.line(layer, (*color, alpha), (round(x), round(y)),
                             (round(x - lean), round(y + ember["length"])), 1)
            layer.fill((255, 236, 170, alpha), (round(x), round(y), 1, 1))     # Its hot tip
        surface.blit(layer, view.topleft, area=pygame.Rect((0, 0), view.size))


class Mist:
    """A slight mist over a view `size` (width, height) pixels: a faint
    even haze, with soft banks of mist drifting slowly across it (wrapping
    round). Same use as Rain: update(dt), draw(surface, view), set_heavy()."""

    _banks = {}                     # (width, height, heart alpha) -> a soft bank's image

    def __init__(self, size, rng=None):
        self.size = size
        self.rng = rng or random.Random()
        self.heavy = 0.0
        self.heavy_target = 0.0
        width, height = size
        self.banks = []
        for _ in range(MIST_BANKS):
            w = self.rng.randint(*MIST_SIZE)
            self.banks.append({"pos": pygame.math.Vector2(self.rng.uniform(-w, width),
                                                          self.rng.uniform(-w / 4, height - w / 4)),
                               "w": w, "alpha": self.rng.randint(*MIST_ALPHA),
                               "drift": self.rng.uniform(*MIST_DRIFT) * self.rng.choice((-1, 1)),
                               "bob": self.rng.uniform(0, math.tau)})
        self.layer = pygame.Surface(size, pygame.SRCALPHA)
        self.time = 0.0
        self.tint = pygame.math.Vector3(MIST_COLOR)     # Its color now...
        self.tint_from = pygame.math.Vector3(MIST_COLOR)
        self.tint_to = pygame.math.Vector3(MIST_COLOR)  # ...and the one it's changing to
        self.tint_time = MIST_TINT_TIME

    def set_tint(self, color):
        """Change the mist's color to `color`, gradually (MIST_TINT_TIME)."""
        self.tint_from = pygame.math.Vector3(self.tint)
        self.tint_to = pygame.math.Vector3(color)
        self.tint_time = 0.0

    @classmethod
    def bank_image(cls, w, alpha):
        """A soft oval of mist, thickest in the middle (cached)."""
        key = (w, alpha)
        if key not in cls._banks:
            h = w // 2
            image = pygame.Surface((w, h), pygame.SRCALPHA)
            steps = 12
            for i in range(steps):
                share = i / steps
                rect = pygame.Rect(0, 0, round(w * (1 - share)), round(h * (1 - share)))
                rect.center = (w // 2, h // 2)
                pygame.draw.ellipse(image, (255, 255, 255, max(1, round(alpha * (share + 1 / steps) / 2))), rect)
            cls._banks[key] = image
        return cls._banks[key]

    def set_heavy(self, heavy=True):
        """Thicken the mist (or thin it back) over MIST_RAMP seconds."""
        self.heavy_target = 1.0 if heavy else 0.0

    def update(self, dt):
        self.time += dt
        if self.tint_time < MIST_TINT_TIME:
            self.tint_time = min(MIST_TINT_TIME, self.tint_time + dt)
            t = self.tint_time / MIST_TINT_TIME
            self.tint = self.tint_from.lerp(self.tint_to, t * t * (3 - 2 * t))
        if self.heavy != self.heavy_target:
            step = dt / MIST_RAMP
            self.heavy = (min(self.heavy_target, self.heavy + step) if self.heavy < self.heavy_target
                          else max(self.heavy_target, self.heavy - step))
        width = self.size[0]
        for bank in self.banks:
            bank["pos"].x += bank["drift"] * dt
            if bank["drift"] > 0 and bank["pos"].x > width:
                bank["pos"].x = -bank["w"]
            elif bank["drift"] < 0 and bank["pos"].x < -bank["w"]:
                bank["pos"].x = width

    def draw(self, surface, view):
        """Draw the mist over `view` (a Rect of `surface`, the room view)."""
        thick = 1 + (MIST_HEAVY - 1) * self.heavy
        layer = self.layer
        layer.fill((255, 255, 255, round(MIST_HAZE * thick)))
        for bank in self.banks:
            image = self.bank_image(bank["w"], min(255, round(bank["alpha"] * thick)))
            y = bank["pos"].y + 10 * math.sin(self.time * 0.3 + bank["bob"])    # Gently rising and falling
            layer.blit(image, (round(bank["pos"].x), round(y)))
        # Tint it all (the banks are white): its color, leaving its see-through-ness
        layer.fill(tuple(round(c) for c in self.tint), special_flags=pygame.BLEND_RGB_MULT)
        surface.blit(layer, view.topleft, area=pygame.Rect((0, 0), view.size))


class Rain:
    """Light rain over a view `size` (width, height) pixels (a downpour
    after set_heavy)."""

    def __init__(self, size, rng=None):
        self.size = size
        self.rng = rng or random.Random()
        slant = math.radians(RAIN_ANGLE)
        self.direction = pygame.math.Vector2(-math.sin(slant), math.cos(slant))
        self.heavy = 0.0            # 0: light rain, 1: a downpour (see set_heavy)
        self.heavy_target = 0.0
        self.drops = [self._new_drop(anywhere=True) for _ in range(RAIN_DROPS)]
        self.splashes = []          # [pos, time left]
        self.layer = pygame.Surface(size, pygame.SRCALPHA)

    def set_heavy(self, heavy=True):
        """Turn the rain into a downpour (or back): it builds up (or eases
        off) over HEAVY_RAMP seconds."""
        self.heavy_target = 1.0 if heavy else 0.0

    def _mix(self, light, heavy):
        """A value between the light rain's and the downpour's, by how heavy it is now."""
        if isinstance(light, tuple):
            return tuple(a + (b - a) * self.heavy for a, b in zip(light, heavy))
        return light + (heavy - light) * self.heavy

    def _new_drop(self, anywhere=False):
        """A drop starting above the view (or, `anywhere`, somewhere in it),
        set to land at a random height in the view."""
        width, height = self.size
        rng = self.rng
        land = rng.uniform(height * 0.05, height)
        y = rng.uniform(-height, land) if anywhere else rng.uniform(-80, -10)
        # Start far enough right that the slant carries it over the view
        x = rng.uniform(0, width + height * abs(self.direction.x))
        return {"pos": pygame.math.Vector2(x, y), "land": land,
                "speed": rng.uniform(*self._mix(RAIN_SPEED, HEAVY_SPEED)),
                "length": rng.uniform(*self._mix(RAIN_LENGTH, HEAVY_LENGTH)),
                "alpha": round(rng.uniform(*self._mix(RAIN_ALPHA, HEAVY_ALPHA)))}

    def update(self, dt):
        if self.heavy != self.heavy_target:
            step = dt / HEAVY_RAMP
            self.heavy = (min(self.heavy_target, self.heavy + step) if self.heavy < self.heavy_target
                          else max(self.heavy_target, self.heavy - step))
        wanted = round(self._mix(RAIN_DROPS, HEAVY_DROPS))
        while len(self.drops) < wanted:
            self.drops.append(self._new_drop())
        del self.drops[wanted:]
        for i, drop in enumerate(self.drops):
            drop["pos"] += self.direction * drop["speed"] * dt
            if drop["pos"].y >= drop["land"]:
                if 0 <= drop["pos"].x < self.size[0]:
                    self.splashes.append([pygame.math.Vector2(drop["pos"]), SPLASH_TIME])
                self.drops[i] = self._new_drop()
        for splash in self.splashes:
            splash[1] -= dt
        self.splashes = [s for s in self.splashes if s[1] > 0]

    def draw(self, surface, view):
        """Draw the rain over `view` (a Rect of `surface`, the room view)."""
        layer = self.layer
        layer.fill(tuple(round(c) for c in self._mix(RAIN_GLOOM, HEAVY_GLOOM)))
        for drop in self.drops:
            tail = drop["pos"] - self.direction * drop["length"]
            pygame.draw.line(layer, (*RAIN_COLOR, drop["alpha"]), tail, drop["pos"], 1)
        for pos, left in self.splashes:
            grow = 1 - left / SPLASH_TIME
            ring = pygame.Rect(0, 0, max(2, round(SPLASH_SIZE * grow * 2)),
                               max(1, round(SPLASH_SIZE * grow)))
            ring.center = (round(pos.x), round(pos.y))
            pygame.draw.ellipse(layer, (*RAIN_COLOR, round(150 * (1 - grow))), ring, 1)
        surface.blit(layer, view.topleft, area=pygame.Rect((0, 0), view.size))
