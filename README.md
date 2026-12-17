# Octolite

Octolite is a top-down, bullet-hell roguelike written in Python with
[pygame-ce](https://pyga.me/). The player picks a class, then fights through
randomly built dungeon floors full of enemies, traps, special rooms and
bosses. Each class has its own skill tree, and the player collects weapons,
consumables and Boons along the way.

## A run

- A run is 15 floors: five floors in each of three tiers (`Biome.FINAL_FLOOR`).
  Finishing the last floor wins the run.
- Each floor belongs to a biome, which sets its music, room colors and extra
  features. Tier 1 is the Sea or the Library. Tier 2 is the Castle, the Cave,
  the Graveyard or the Crossroads. Tier 3 is Heaven, Hell or the Lab. The
  Castle always leads to Heaven and the Cave always leads to Hell
  (`Biome.NEXT_BIOME`). A hidden door in the first start room leads to a
  secret ??? floor (`Biome.VOID_BIOME`).
- A floor is a grid of rooms (`Dungeon.py`). It includes normal encounter
  rooms, reward rooms, trap rooms (`Traps.py`), Arenas (`Arena.py`), special
  rooms with NPCs, events and duels (`SpecialRooms.py`), sometimes the
  merchant's shop (`Shop.py`), and a boss room before the portal to the next
  floor.
- The classes are the Priest, Scholar, Warrior and Thief. A fifth class, the
  Merchant, is unlocked during play (`Menu.CLASSES`, `Menu.LOCKED_CLASSES`).
  Levelling up gives skill points for the class's skill tree (`SkillTree.py`).
- The game saves the run each time the player reaches a new floor
  (`savegame.json`). Unlocks that last between runs are kept in
  `profile.json`. Both files are written next to the game.

## Controls

| Key | Action |
| --- | --- |
| WASD / arrow keys | Move |
| Mouse | Aim |
| Left click (hold) | Attack with the weapon in hand |
| Space | Dash |
| E | Interact (talk, open chests, take items) |
| Q | Switch to the other weapon slot |
| 1-9 | Use Active Skills |
| Z / X / C / V | Healing, Cleansing, Haste and Shield Potions |
| M | Full map of the floor |
| Esc / P | Pause menu (skill tree, Boons, stats, quest items) |
| Alt+Enter | Toggle full screen |

The docstring at the top of `Main.py` lists every control, including the
F1-F12 debug keys. The debug keys only work when the game runs from source
(`Main.DEBUG`).

## Running from source

Requires Python 3.14 and pygame-ce:

```powershell
pip install pygame-ce
```

```powershell
python Main.py
```

## Building the release

`build.ps1` uses PyInstaller to package the game into `dist\Octolite\Octolite.exe`
(with its `_internal` folder). It bundles every asset folder except
`assets\Music\Unused Themes`. Debug keys are off in the built game.

```powershell
pip install pyinstaller
```

```powershell
powershell -ExecutionPolicy Bypass -File build.ps1
```

## Project layout

| File | Contents |
| --- | --- |
| `Main.py` | Entry point and the `Game` class: the main loop, input, room transitions, boss sequences, HUD, menus and drawing |
| `Menu.py` | Main menu and class selector |
| `Loading.py` | Loading screen shown while a floor is built |
| `Display.py` | Window creation and the full-screen toggle |
| `Dungeon.py` | Builds a floor's room map and tracks the current room |
| `Room.py` | Room layouts, tiles, doors and pre-drawn room images |
| `Arena.py` | Arena rooms and their enemy waves |
| `SpecialRooms.py` | Special rooms and the NPCs and objects in them |
| `Traps.py` | Trap-room traps |
| `Biome.py` | Biomes: music, palettes, features and the tier order |
| `Weather.py`, `Lighting.py` | Weather overlays (mist, rain, embers, cloud shadows); darkness in dark rooms |
| `Player.py` | The player: movement, dashing, health, status effects and attacks |
| `Weapons.py` | Weapon definitions and stats |
| `SkillTree.py` | Each class's skill tree |
| `Boons.py` | Permanent run-long bonuses bought from the merchant |
| `Consumables.py` | Potions and other usable items |
| `QuestItems.py` | Quest items given by NPCs |
| `Allies.py` | Characters who fight on the player's side |
| `Enemy.py` | Every enemy, miniboss and boss, their projectiles, and pathfinding |
| `Pickups.py` | Coins, chests, dropped items and floating reward text |
| `Shop.py`, `Blackjack.py` | The merchant's shop; the Gambler's blackjack table |
| `Dialogue.py`, `Interact.py` | Conversation boxes; the interact (E) prompts |
| `Minimap.py`, `Insight.py` | The minimap and full map; Scholar's room-kind icons over doors |
| `Progression.py` | How difficulty and rewards scale with depth |
| `RichText.py` | Inline color markup used in tooltips and menus |
| `Sound.py` | Sound effects and music playback |
| `Save.py` | Saving and loading the run and the unlock profile |
| `Assets.py` | Paths to the `assets` folders |

`assets/` holds the sprites, sound effects and music. `assets/Asset Sources.txt`
lists where they come from. `Software Requirements.txt` is the project's
feature checklist.
