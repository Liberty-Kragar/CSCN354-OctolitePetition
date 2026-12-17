"""
Sound.py - Loads and plays sound effects and background music.

Usage:
    import Sound
    Sound.init()                    # once, after pygame.init()
    Sound.play("player_shoot")      # anywhere
    Sound.play_music(path)          # loop a music track (replaces the last)
    Sound.play_music(intro, then=loop)   # play `intro` once, then loop `loop`
    Sound.stop_music()

For play_music(..., then=...) to move on to the next track, the game loop must
pass MUSIC_END events to Sound.music_ended().

Sounds are referred to by an event name rather than a filename: SOUNDS below
maps each name to its file and volume. If audio isn't available, or a file
is missing, play() quietly does nothing, so the game still runs.
"""

import array
import os
import wave

import pygame

import Assets

# Event name -> (file in assets/SFX, volume 0.0-1.0). Most were named for the
# first thing that used them and are shared by many others since.
SOUNDS = {
    "player_shoot": ("MMZ - Buster.wav", 0.4),       # Player fires
    "enemy_shoot":  ("Player Shoot.wav", 0.35),      # An enemy (or a turret trap) fires
    "brute_slam":   ("Sonic 3 - Crush.wav", 0.6),    # A heavy slam lands (the Brute's, and many bosses')
    "player_hurt":  ("Player Hurt.wav", 0.6),        # Player takes damage (or pays health, e.g. at an altar)
    "dash":         ("MMZ - Dash.wav", 0.5),         # Player dashes
    "coin_pickup":  ("MMZ - Small Crystal.wav", 0.45),  # Player picks up gold
    "warning":      ("Mega Man Zeroロックマンゼロ- Warning.wav", 0.6),  # Boss intro
    "lightning":    ("Sonic 3 - Electric.wav", 0.5),  # A lightning bolt strikes
    "roar":         ("Terraria - Boss Roar.wav", 0.6),  # A boss roars (first the Scourge of the Sea)
    "orb_throw":    ("Sonic 3 - Launch.wav", 0.55),     # An orb or shot is launched
    "orb_burst":    ("Sonic 3 - Explosion.wav", 0.6),   # An orb or blast bursts (often into bullets)
    "gaze_shine":   ("Look Outside - Gaze Shine.ogg", 0.6),  # The angel's eye color is picked
    "beam_shoot":   ("Look Outside - Beam Shoot.ogg", 0.6),  # The angel fires a beam
    "beam_charge":  ("Look Outside - Beam Charge.ogg", 0.6),     # The angel charges its Chromatic Beam
    "chromatic_beam": ("Look Outside - Chromatic Beam.ogg", 0.6),  # ...and fires it
    "heavy_laser":  ("MMZX - Heavy Laser.wav", 0.6),  # The angel's laser lines fire
    "menu_select":  ("MMZ - Select.wav", 0.5),        # A menu button (or skill) is picked
    "skill_unlock": ("MMZ - Item Get.wav", 0.6),      # A skill is unlocked
    "small_heal":   ("MMZ - Small Heal.wav", 0.6),    # A heal (Prayer of Healing, potions, ...)
    "teleport":     ("MMZ - Teleport.wav", 0.6),      # A portal is entered, or the player warps
    "laser_charge": ("Sonic 3 - Beam Charge.wav", 0.55),  # A laser trap charges up...
    "laser_fire":   ("Sonic 3 - Beam Fire.wav", 0.55),    # ...and fires
    "spikes_up":    ("Sonic 3 - Crush.wav", 0.3),     # A spike trap's spikes shoot up
    "rifle_start":  ("MMZX - Heavy Laser.wav", 0.25),  # The Laser Rifle starts firing
    "rifle_overheat": ("Sonic 3 - Electric.wav", 0.45),  # ...and overheats
    "encounter":    ("Octopath Traveler 2 - Encounter Event.wav", 0.7),  # The swipe before Lucian's (and Ridico's) fight
    "time_stop":    ("JoJo - Time Stop.wav", 0.7),    # Sakuya stops time
    "lucian_teleport": ("Sonic 3 -Teleport.wav", 0.6),   # Someone blinks across the room (first Lucian, onto his mark)
    "impact":       ("Sonic 3 - Impact.wav", 0.6),    # A heavy hit or crash lands
    "sword_slash":  ("Sonic 3 - Slash.wav", 0.5),     # A blade's slash (melee weapons, and sword-wielding foes)
    "door_close":   ("Sonic 3 - Door Close.wav", 0.6),  # A room's door bars clank shut
    "dig":          ("Sonic 3 - Dig.wav", 0.5),       # Rubble shaking off the Guardian as it wakes
    "sword_beam":   ("Sonic 3 - Laser.wav", 0.5),     # The Master Blade's beam (Weapons.SwordBeam)
}

MASTER_VOLUME = 1.0     # Scales every sound effect and the music
MUSIC_VOLUME = 0.35     # Background music, kept under the sound effects
MUFFLED_VOLUME = 0.5    # Music volume (fraction of normal) while muffled, e.g. paused
# Tracks played louder (or quieter) than the rest: filename -> times
# MUSIC_VOLUME (the result is capped at full volume)
TRACK_VOLUMES = {
    "Octopath Traveler CotC - Sail, the Fallen (Intro).wav": 1.6,     # Sail's phase 1...
    "Octopath Traveler CotC - Sail, the Fallen.wav": 1.6,
    "Octopath Traveler - Those Who Inherit the Black Flame.wav": 1.6,  # ...and phase 2
    "Octopath Traveler 0 - Returning All to Nil (Intro).wav": 1.6,  # Sail's true form
    "Octopath Traveler 0 - Returning All to Nil.wav": 1.6,
    "Octopath Traveler CotC - The Dreadwrought Ones (Intro).wav": 1.6,   # The Guardian...
    "Octopath Traveler CotC - The Dreadwrought Ones.wav": 1.6,
    "Octopath Traveler CotC - The Dreadwrought One -Salvation- (Prelude Intro).wav": 1.6,  # ...and Ceraphina
    "Octopath Traveler CotC - The Dreadwrought One -Salvation- (Prelude).wav": 1.6,
    "Octopath Traveler CotC - The Dreadwrought One -Salvation- (Transition).wav": 1.6,
    "Octopath Traveler CotC - The Dreadwrought One -Salvation- (Intro).wav": 1.6,
    "Octopath Traveler CotC - The Dreadwrought One -Salvation-.wav": 1.6,
    "Octopath Traveler CotC - Embracing the Dreadborn Within (Prelude).wav": 1.6,     # The Plague Doctor
    "Octopath Traveler CotC - Embracing the Dreadborn Within (Transition).wav": 1.6,
    "Touhou - NIGHT OF NIGHTS (Rematch Intro).wav": 3,     # Sakuya's rematch
    "Touhou - NIGHT OF NIGHTS (Rematch).wav": 3
}
CHANNELS = 32           # How many sounds can overlap
MIN_REPEAT_GAP = 40     # ms; the same sound won't restart faster than this,
                        # so several enemies firing at once don't stack up

_sounds = {}            # Event name -> pygame.mixer.Sound
_last_played = {}       # Event name -> pygame ticks
_enabled = False


def init():
    """Start the mixer and load every sound in SOUNDS. Safe to call twice."""
    global _enabled
    if _enabled:
        return
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        pygame.mixer.set_num_channels(CHANNELS)
    except pygame.error as error:
        print(f"Sound disabled: {error}")
        return

    for name, (filename, volume) in SOUNDS.items():
        try:
            sound = pygame.mixer.Sound(Assets.sfx(filename))
        except (pygame.error, FileNotFoundError) as error:
            print(f"Couldn't load sound '{name}' ({filename}): {error}")
            continue
        sound.set_volume(volume * MASTER_VOLUME)
        _sounds[name] = sound
    _enabled = True


def play(name):
    """Play the sound for an event, if it's loaded."""
    sound = _sounds.get(name)
    if sound is None:
        return
    now = pygame.time.get_ticks()
    if now - _last_played.get(name, -MIN_REPEAT_GAP) < MIN_REPEAT_GAP:
        return
    _last_played[name] = now
    sound.play()


def stop(name):
    """Cut off the sound for an event if it's playing (e.g. a charge-up
    the player walked away from)."""
    sound = _sounds.get(name)
    if sound is not None:
        sound.stop()


def length(name):
    """Seconds the sound for an event lasts (0 if it isn't loaded)."""
    sound = _sounds.get(name)
    return sound.get_length() if sound is not None else 0.0


MUSIC_END = pygame.USEREVENT + 1   # Posted when a non-looping track finishes
_next_track = None      # What music_ended() plays next, if anything
_current_track = None   # Path of what's playing (or last asked for)
_muffled = False        # Music turned down (see muffle_music)
_track_start = 0.0      # Seconds into the track it was started from (see music_position)
_track_lengths = {}     # Path -> its length in seconds (None if unknown)
_tails = {}             # Path -> pygame.mixer.Sound (see play_tail)
_slowed = None          # Slowed music playing in the music's place: {"sound", "path", "from", "then",
                        #   "started"} (see slow_music)
SLOW_RATE = 0.5         # How fast slowed music plays (half speed: an octave down)
SLOW_SPAN = 5.0         # Seconds of the track slowed down (so it lasts twice that)


def play_music(path, loop=True, then=None, fade_ms=0, start=0.0):
    """Start a music track (stopping any current one). Loops by default.
    With `then`, plays `path` once and, when it finishes, loops `then`
    (see music_ended). With `fade_ms`, it fades in over that many
    milliseconds; with `start`, it begins that many seconds in (looping
    back to the very start). Does nothing if audio is unavailable or
    `path` is None."""
    global _next_track, _current_track, _track_start
    _stop_slowed()
    _next_track = then
    _current_track = path
    _track_start = start
    if not _enabled or path is None:
        return
    try:
        # Swapping tracks can report the old one as "finished"; switch the
        # end event off meanwhile and drop any that slipped through, so the
        # new track isn't skipped.
        pygame.mixer.music.set_endevent()
        pygame.mixer.music.load(path)
        pygame.mixer.music.set_volume(music_volume())
        pygame.mixer.music.play(0 if (then or not loop) else -1, start=start, fade_ms=fade_ms)
        pygame.event.clear(MUSIC_END)
        if then:
            pygame.mixer.music.set_endevent(MUSIC_END)
    except pygame.error as error:
        print(f"Couldn't play music ({path}): {error}")


def music_ended():
    """Call when a MUSIC_END event arrives. If a follow-up track was set by
    play_music(..., then=...), it starts looping now; returns its path (or
    None if there was nothing to follow). `then` can also be a list of
    tracks: each plays once in turn, and the last loops (e.g. a prelude,
    then an intro, then the loop)."""
    global _next_track
    follow_up = _next_track
    if isinstance(follow_up, (list, tuple)):
        first, rest = follow_up[0], list(follow_up[1:])
        play_music(first, then=(rest if len(rest) > 1 else rest[0]) if rest else None)
        return first
    if follow_up is not None:
        play_music(follow_up)           # Loops, and clears _next_track
    return follow_up


def clear_follow_up():
    """Forget whatever was set to follow the current track (play_music's
    `then`), so fading it out (or its ending) starts nothing."""
    global _next_track
    _next_track = None
    if _enabled:
        pygame.mixer.music.set_endevent()
        pygame.event.clear(MUSIC_END)


def track_length(path):
    """Seconds a WAV track lasts (None for other files, or if unreadable)."""
    if path not in _track_lengths:
        try:
            with wave.open(path, "rb") as file:
                _track_lengths[path] = file.getnframes() / file.getframerate()
        except (OSError, EOFError, wave.Error):
            _track_lengths[path] = None
    return _track_lengths[path]


def music_position():
    """How many seconds into the current track the music is (wrapped
    around for a looping WAV track), or None if nothing is playing."""
    if not _enabled or _current_track is None or not pygame.mixer.music.get_busy():
        return None
    played = pygame.mixer.music.get_pos()       # ms since it was (re)started
    if played < 0:
        return None
    position = _track_start + played / 1000
    length = track_length(_current_track)
    return position % length if length else position


def current_track():
    """Path of the track playing now (or last asked for), or None."""
    return _current_track


def fade_out_music(ms):
    """Fade the current music out over `ms` milliseconds (and forget any
    follow-up track)."""
    global _next_track, _current_track
    _next_track = None
    _current_track = None
    if _enabled:
        pygame.mixer.music.set_endevent()
        pygame.mixer.music.fadeout(ms)


def play_tail(path):
    """Play the file at `path` once as a sound, at the volume the current
    music plays at: a track's reverb ringing on under the next track (the
    music player only plays one at a time). Call it just before the next
    track starts, while the old one is still current. Does nothing if
    audio is unavailable or the file is missing."""
    if not _enabled or not path or not os.path.exists(path):
        return
    try:
        if path not in _tails:
            _tails[path] = pygame.mixer.Sound(path)
        tail = _tails[path]
        tail.set_volume(music_volume())
        tail.play()
    except pygame.error as error:
        print(f"Couldn't play {path}: {error}")


def music_volume():
    """The volume music plays at now: the current track's own (see
    TRACK_VOLUMES), lower while muffled."""
    track = TRACK_VOLUMES.get(os.path.basename(_current_track or ""), 1.0)
    return min(1.0, MUSIC_VOLUME * track * MASTER_VOLUME * (MUFFLED_VOLUME if _muffled else 1.0))


def muffle_music(muffled=True):
    """Turn the music down to MUFFLED_VOLUME (it keeps playing), or back up
    with muffled=False. Tracks that start while muffled start quiet too."""
    global _muffled
    _muffled = muffled
    if _enabled:
        pygame.mixer.music.set_volume(music_volume())


def pause_music():
    """Pause the music where it is (see resume_music)."""
    if _enabled:
        pygame.mixer.music.pause()
        if _slowed is not None and _slowed["sound"] is not None:
            pygame.mixer.Channel(0).pause()


def resume_music():
    """Carry on with music paused by pause_music (the slowed music instead,
    if slow_music is in effect)."""
    if _enabled:
        if _slowed is not None and _slowed["sound"] is not None:
            pygame.mixer.Channel(0).unpause()       # (Still slowed: the music stays paused)
            return
        pygame.mixer.music.unpause()


def slow_music():
    """Slow the music right down where it is (Sakuya's stopped time): the
    track pauses, and the next SLOW_SPAN seconds of it play at SLOW_RATE
    in its place (a 16-bit stereo WAV track at the mixer's own format; any
    other music is simply paused). resume_slowed_music() puts it back to normal speed, on
    from as far as the slowed part had got."""
    global _slowed
    if not _enabled or _slowed is not None:
        return
    position, path = music_position(), _current_track
    if position is None or path is None:
        return
    pygame.mixer.music.pause()
    _slowed = {"sound": None, "path": path, "from": position, "then": _next_track,
               "started": pygame.time.get_ticks()}
    try:
        freq, size, channels = pygame.mixer.get_init()
        with wave.open(path, "rb") as file:
            if (file.getframerate(), file.getsampwidth(), file.getnchannels()) != (freq, abs(size) // 8, channels) \
                    or channels != 2 or abs(size) != 16:
                return
            file.setpos(min(file.getnframes() - 1, round(position * freq)))
            raw = file.readframes(round(SLOW_SPAN * freq))
        source = array.array("h", raw)
        left, right = source[0::2], source[1::2]
        slowed = array.array("h", bytes(len(raw) * 2))  # (Each frame twice: half speed)
        slowed[0::4], slowed[1::4], slowed[2::4], slowed[3::4] = left, right, left, right
        sound = pygame.mixer.Sound(buffer=slowed.tobytes())
        sound.set_volume(music_volume())
        pygame.mixer.set_reserved(1)    # (Its own channel: sound effects can't cut it off)
        pygame.mixer.Channel(0).play(sound, fade_ms=80)
        _slowed["sound"] = sound
    except (pygame.error, OSError, EOFError, wave.Error, ValueError) as error:
        print(f"Couldn't slow the music: {error}")


def resume_slowed_music():
    """Back to normal speed (see slow_music), from as far into the track as
    the slowed music got."""
    global _slowed
    slowed = _slowed
    if slowed is None:
        return
    _stop_slowed()
    seconds = (pygame.time.get_ticks() - slowed["started"]) / 1000
    if slowed["sound"] is None:
        resume_music()                  # (It was only paused)
        return
    position = slowed["from"] + min(seconds * SLOW_RATE, SLOW_SPAN)
    length = track_length(slowed["path"])
    if length and position >= length:
        if slowed["then"]:              # (Past the intro's end: on into what follows it)
            play_music(slowed["then"] if isinstance(slowed["then"], str) else slowed["then"][0],
                       start=position - length)
            return
        position %= length
    play_music(slowed["path"], then=slowed["then"], start=position)


def _stop_slowed():
    """Cut off the slowed music, if it's playing."""
    global _slowed
    if _slowed is not None and _slowed["sound"] is not None:
        _slowed["sound"].fadeout(120)
    _slowed = None


def music_slowed():
    """Whether slow_music is in effect (until resume_slowed_music)."""
    return _slowed is not None


def stutter_music(start):
    """Jump the loaded track back to `start` seconds, playing on from there
    (no reloading, no follow-up: a glitch's skip). Returns False if there's
    no music to skip."""
    global _track_start
    if not _enabled or _current_track is None:
        return False
    try:
        pygame.mixer.music.play(-1, start=max(0.0, start))
        _track_start = max(0.0, start)
        return True
    except pygame.error:
        return False


def set_music_level(share):
    """The music's volume right now, `share` (0-1) of what it plays at
    (a glitch's flicker; any later track starts at its own volume)."""
    if _enabled:
        pygame.mixer.music.set_volume(music_volume() * max(0.0, min(1.0, share)))


def stop_music():
    """Stop the music (and any slowed music) at once, forgetting any
    follow-up track."""
    global _next_track, _current_track
    _stop_slowed()
    _next_track = None
    _current_track = None
    if _enabled:
        pygame.mixer.music.set_endevent()
        pygame.mixer.music.stop()
