"""
Assets.py - Where the game's asset files live.

    assets/
        Sprites/    images and sprite sheets
        SFX/        sound effects
        Music/
            Dungeon Themes/    the biomes' tracks (and their intros; see Biome.py)
            Boss Themes/       played during boss and miniboss fights
            Menu Themes/       the main menu's
            Other Themes/      the rest: the shop's, the Arena's, an ally's...
            Unused Themes/     tracks the game doesn't play

Paths are built from this file's location, so the game finds its assets no
matter which folder it's launched from.
"""

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSET_DIR = os.path.join(BASE_DIR, "assets")
SPRITE_DIR = os.path.join(ASSET_DIR, "Sprites")
SFX_DIR = os.path.join(ASSET_DIR, "SFX")
MUSIC_DIR = os.path.join(ASSET_DIR, "Music")
DUNGEON_THEMES_DIR = os.path.join(MUSIC_DIR, "Dungeon Themes")
BOSS_THEMES_DIR = os.path.join(MUSIC_DIR, "Boss Themes")
MENU_THEMES_DIR = os.path.join(MUSIC_DIR, "Menu Themes")

MUSIC_EXTENSIONS = (".wav", ".ogg", ".mp3", ".flac")


def sprite(filename):
    """Full path to a file in assets/Sprites."""
    return os.path.join(SPRITE_DIR, filename)


def sfx(filename):
    """Full path to a file in assets/SFX."""
    return os.path.join(SFX_DIR, filename)


def boss_theme(filename):
    """Full path to a track in assets/Music/Boss Themes."""
    return os.path.join(BOSS_THEMES_DIR, filename)


def menu_theme(filename):
    """Full path to a track in assets/Music/Menu Themes."""
    return os.path.join(MENU_THEMES_DIR, filename)


def music_tracks(folder):
    """Full paths of every music file in `folder`, sorted by name. Empty if
    the folder doesn't exist."""
    if not os.path.isdir(folder):
        return []
    return sorted(os.path.join(folder, name) for name in os.listdir(folder)
                  if name.lower().endswith(MUSIC_EXTENSIONS))
