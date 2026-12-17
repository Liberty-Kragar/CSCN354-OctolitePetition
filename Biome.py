"""
Biome.py - Picks a dungeon's biome: its music track, and the room colors and
extra features that go with it (water pockets and a flooded coast for the
Sea, outdoor bridge hallways for the Castle, dark rooms for the Cave, each
biome's boss room on its last floor, weather, special rooms; see FEATURES).

Each dungeon plays one track picked at random from
assets/Music/Dungeon Themes. The track's name decides its biome: if the name
contains a key of TRACK_BIOMES (ignoring case), the dungeon is that biome
(Lethargy: Sea; Den of Darkness: Library; Exposure: Castle; Anxiety Release:
Cave; The Realm Divine: Heaven; Fallen's Tower: Hell; The Gate of Finis:
Graveyard; Demonshire: Crossroads; Mako Reactor: Lab; Despair: ???). The
biome picks the palette every room is drawn in (PALETTES); a track no biome
claims uses Room.DEFAULT_PALETTE.

A biome is defined by its TRACK_BIOMES entry (a word from its track's name)
and its entries in PALETTES, TIERS and (if it has any) FEATURES, keyed by the
biome's name.

A track with an intro: split it at its loop point into "<name>.wav" (the
part that loops) and "<name> (Intro).wav" (played once first). The intro
file isn't a biome's track of its own; Biome.intro points to it.

Tiers: every biome belongs to a tier (TIERS). A run goes FLOORS_PER_TIER
floors in one biome of tier 1, then that many in one biome of tier 2 (picked
at random from that tier), then tier 3 (the biome NEXT_BIOME names after the
tier 2 one, or a random one); finishing floor FINAL_FLOOR wins the run (see
Main.new_dungeon and Main.win_run). HIDDEN_BIOMES are never picked at random:
they're reached through portals.
"""

import os
import random

import Assets
import Room

# Which biome a dungeon track belongs to: a word from the track's name
# (lowercase) -> the biome's name
TRACK_BIOMES = {
    "lethargy": "Sea",
    "den of darkness": "Library",
    "exposure": "Castle",
    "anxiety": "Cave",
    "realm divine": "Heaven",
    "fallen's tower": "Hell",
    "gate of finis": "Graveyard",
    "demonshire": "Crossroads",
    "mako reactor": "Lab",
    "despair": "???",
}
# The ??? biome: reached only through the black portal behind the first start
# room's hidden door (Main.open_secret_door). Its one floor is floor -1
# (Progression.depth 0: see floor_label), and its way on leads to floor 1.
VOID_BIOME = "???"

PALETTES = {
    # Wood-paneled walls ("wall_plank_*"; see Room._draw_wood_wall) over
    # wood-plank floors ("plank_*"; see Room._draw_wood);
    # the arenas' central blocks are bookcases ("bookcase_*" and the books'
    # spine colors; see Room._draw_bookcase)
    "Library": {
        "floor_a":     (128, 88, 54),
        "floor_b":     (118, 80, 49),
        "plank_a":     (131, 90, 56),
        "plank_b":     (117, 79, 48),
        "plank_seam":  (72, 47, 29),
        "carpet":      (118, 28, 34),       # A runner in from each door (Room._draw_carpets)...
        "carpet_dark": (82, 18, 24),
        "carpet_trim": (196, 156, 78),      # ...its gold border...
        "carpet_motif": (150, 52, 46),      # ...and the pattern down its middle
        "paper":       (226, 216, 190),     # Loose pages and books lying about (Room._draw_strewn_books)
        "ink":         (96, 84, 70),
        "wall":        (96, 64, 42),
        "wall_top":    (134, 94, 62),
        "wall_plank_a": (100, 67, 43),     # The walls' boards (running up and down)...
        "wall_plank_b": (89, 59, 37),
        "wall_plank_seam": (50, 32, 20),   # ...the gaps between them...
        "wall_rail":   (146, 104, 66),     # ...and the cap rail along their tops
        "wall_shadow": (34, 22, 15),
        "door":        (22, 14, 9),
        "door_frame":  (200, 164, 104),
        "bookcase_frame": (80, 52, 32),
        "bookcase_top":   (106, 72, 44),
        "bookcase_back":  (38, 25, 17),
        "bookcase_shelf": (66, 42, 26),
        "books": ((128, 38, 34), (46, 76, 52), (40, 58, 96), (150, 118, 64),
                  (96, 42, 72), (58, 92, 96), (170, 140, 96), (108, 60, 32)),
    },
    # A coastal cavern: rough rock walls ("rock_*"; see Room._draw_rock_walls),
    # a damp stone floor with a faint blue hue, strewn with the odd shell and
    # bits of rubble ("shells", "pebble*"; see Room._draw_cave_floor), and
    # light off the water rippling across everything ("caustics"; see
    # Room.draw_overlay)
    "Sea": {
        "deep_water":  (8, 14, 40),
        "deep_water_light": (30, 52, 104),
        "floor_a":     (43, 53, 70),        # Damp cavern rock (Room._draw_cave_floor)...
        "floor_b":     (43, 53, 70),        # (The same: no checkerboard in a cavern)
        "sand":        (146, 131, 100),     # ...but sand by any water (Room._draw_sand_floor)...
        "sand_light":  (170, 155, 122),     # ...its ripples' lit sides...
        "sand_dark":   (118, 104, 78),      # ...and shaded ones
        "wall":        (46, 52, 66),
        "wall_top":    (92, 106, 128),
        "wall_shadow": (14, 18, 30),
        "door":        (6, 8, 16),
        "door_frame":  (104, 132, 168),
        "rock_a":      (66, 74, 90),
        "rock_b":      (56, 63, 78),
        "rock_light":  (100, 113, 134),
        "rock_dark":   (28, 32, 43),
        "pebble":      (78, 88, 106),
        "pebble_dark": (30, 37, 50),
        "shells": ((214, 198, 172), (206, 168, 156), (226, 216, 198), (190, 176, 150)),
        "caustics":    (15, 27, 35),
        # Its water pockets are rock pools ("pool*"; see Room._draw_rock_pool)
        "pool":        (30, 64, 86),
        "pool_deep":   (24, 52, 74),
        "pool_light":  (96, 146, 176),
        # The sea room's deep water: shallows by the shore darkening out to
        # the depths ("sea_*"; see Room._draw_cave_sea)
        "sea_shallow": (28, 62, 84),
        "sea_deep":    (8, 20, 36),
        "sea_light":   (78, 126, 156),
        "sea_foam":    (164, 196, 212),
    },
    # Light brownish red, like brick
    "Castle": {
        "floor_a":     (74, 50, 44),
        "floor_b":     (67, 45, 40),
        "flagstone":   (78, 56, 49),        # Stone floor tiles (Room._draw_stone_tiles)...
        "grout":       (40, 27, 24),        # ...and the grout between them
        "wall":        (156, 88, 68),
        "wall_top":    (190, 120, 94),
        "brick_a":     (158, 90, 70),       # Stone bricks (see Room._draw_brick_wall)...
        "brick_b":     (146, 82, 63),
        "brick_mortar": (98, 58, 46),       # ...the mortar between them...
        "brick_cap":   (186, 118, 92),      # ...and the coping stones along their tops
        "wall_shadow": (38, 24, 21),
        "door":        (22, 12, 10),
        "door_frame":  (214, 176, 120),
    },
    # Ivory: pale cream floors and walls, trimmed in gold
    "Heaven": {
        "floor_a":     (196, 198, 212),     # A floor of cloud (Room._draw_cloud_floor)...
        "floor_b":     (196, 198, 212),     # (The same: no checkerboard)
        "clouds":      (215, 217, 229),     # ...its billows...
        "cloud_shade": (182, 184, 200),     # ...their shadowed undersides...
        "cloud_light": (231, 233, 243),     # ...and sunlit tops
        "wall":        (232, 225, 205),
        "wall_top":    (250, 246, 232),
        "marble":      (234, 228, 210),     # Marble slabs (see Room._draw_marble_wall)...
        "marble_vein": (184, 176, 160),     # ...their veins (now and then a golden one)...
        "marble_gold": (214, 184, 116),
        "marble_joint": (206, 198, 178),    # ...and the joints between slabs
        "wall_shadow": (140, 128, 104),
        "door":        (52, 44, 34),
        "door_frame":  (206, 170, 92),
    },
    # Nearly black, with embers of deep red in the door frames
    "Hell": {
        "floor_a":     (17, 13, 13),
        "floor_b":     (14, 11, 11),
        "ash":         (24, 21, 20),        # Scorched ground under drifts of ash (Room._draw_ash_floor)...
        "ash_drift":   (58, 54, 52),
        "ash_light":   (86, 82, 78),
        "wall":        (32, 24, 24),
        "wall_top":    (50, 36, 34),
        "obsidian":    (24, 19, 24),        # Charred obsidian walls (Room._draw_obsidian_wall)...
        "obsidian_glint": (92, 74, 112),    # ...glassy facets catching a cold glint...
        "char":        (9, 7, 7),           # ...soot...
        "ember":       (210, 74, 34),       # ...and the odd ember
        "lava":        (255, 124, 46),      # Thin cracks of lava across the floor (Room._draw_lava_cracks)
        "lava_glow":   (190, 36, 18),
        "wall_shadow": (4, 2, 2),
        "door":        (2, 1, 1),
        "door_frame":  (140, 38, 28),
    },
    # Dark cobblestones set in black mortar, worn through to bare dirt in
    # patches ("cobble", "mortar", "dirt"; see Room._draw_cobble), and dark
    # stone walls
    "Graveyard": {
        "floor_a":     (46, 46, 49),
        "floor_b":     (42, 42, 45),
        "cobble":      (56, 55, 58),
        "mortar":      (20, 20, 22),
        "dirt":        (50, 41, 33),
        "dirt_dark":   (38, 31, 25),
        "mud":         (48, 40, 31),        # Patches of muddy grass among the cobbles (Room._draw_mud_grass)...
        "mud_dark":    (33, 27, 21),
        "mud_wet":     (74, 68, 62),        # ...the wet shine on its puddles...
        "mud_grass":   (70, 84, 50),        # ...and its sickly grass
        "mud_grass_dark": (46, 58, 34),
        "wall":        (56, 56, 60),
        "wall_top":    (82, 82, 87),
        "stone_block": (68, 68, 73),        # Weathered stone walls (Room._draw_weathered_wall)...
        "stone_seam":  (30, 30, 34),
        "lichen":      (86, 98, 66),        # ...patched with lichen...
        "lichen_pale": (118, 122, 94),
        "grave_stone": (112, 114, 122),     # ...and lone blocks are gravestones (Room._draw_gravestone)
        "grave_dark":  (64, 66, 74),
        "grave_light": (150, 152, 160),
        "earth":       (66, 53, 40),
        "earth_dark":  (42, 33, 25),
        "wall_shadow": (12, 12, 14),
        "door":        (6, 6, 8),
        "door_frame":  (124, 120, 110),
    },
    # Dead grass on dark, muddy ground ("dead_grass"), with patches of bare
    # dirt, and worn stone paths ("cobble", "mortar") running from each door
    # to a little paved square in the middle (see Room._draw_dead_grass and
    # Room.path_tiles); dark, mossy stone walls
    "Crossroads": {
        "floor_a":     (50, 47, 32),
        "floor_b":     (47, 44, 30),
        "dead_grass":  (124, 110, 68),
        "cobble":      (70, 68, 64),
        "mortar":      (24, 23, 20),
        "dirt":        (52, 42, 31),
        "dirt_dark":   (39, 31, 23),
        "wall":        (58, 60, 54),
        "wall_top":    (84, 87, 78),
        "wall_stone":  (80, 81, 73),        # Cobbled outer walls (see Room._draw_cobble_wall)...
        "wall_mortar": (30, 31, 27),
        "bark":        (74, 60, 44),        # ...now and then a tree stump in them, some with
        "bark_dark":   (46, 37, 27),        # the tree still standing (Room._tree_image)
        "stump_top":   (152, 124, 86),
        "leaves":      (78, 86, 48),
        "leaves_dark": (52, 58, 34),
        "crate_wood":  (118, 90, 56),       # Lone blocks in a room's middle: crates...
        "crate_dark":  (74, 54, 32),
        "boulder":     (96, 96, 88),        # ...or boulders (see Room._draw_props)
        "boulder_light": (128, 127, 116),
        "boulder_dark": (62, 62, 57),
        "wall_shadow": (13, 14, 11),
        "door":        (6, 6, 5),
        "door_frame":  (112, 104, 84),
        "puddle":      (40, 46, 48),        # Rain puddles on the floor (Room._draw_puddles)...
        "puddle_sky":  (92, 100, 106),      # ...the gray sky reflected in them...
        "puddle_rim":  (34, 28, 20),        # ...and the wet mud round their edges
    },
    # Trousseau's Lab: dark riveted steel walls ("steel*"; see
    # Room._draw_steel_wall) over a floor of dark metal tiles ("metal_*"; see
    # Room._draw_metal_floor): tread plates and the odd vent grate. Here and
    # there faint, glowing green lines are etched into both ("etch";
    # Room._draw_etching). Lone single-tile blocks are vats of glowing green
    # liquid ("vat_*"; Room._draw_vat), bubbling (Room._draw_vat_bubbles).
    # The door frames are lit a sickly reactor green.
    "Lab": {
        "floor_a":     (40, 44, 48),
        "floor_b":     (37, 41, 45),
        "metal_tile":  (46, 51, 56),        # The floor's plates...
        "metal_seam":  (15, 17, 20),        # ...the gaps between them...
        "metal_tread": (60, 66, 72),        # ...the raised diamonds on tread plates...
        "metal_grate": (9, 11, 12),         # ...vent grates...
        "metal_stain": (50, 110, 62),       # ...and the odd green stain
        "etch":        (90, 240, 130),      # The glowing lines etched into floor and walls
        "wall":        (52, 57, 63),
        "wall_top":    (80, 86, 94),
        "steel":       (54, 59, 65),        # The walls' steel panels...
        "steel_dark":  (32, 36, 40),
        "steel_light": (92, 99, 106),
        "steel_seam":  (17, 19, 22),        # ...the seams between them...
        "rivet":       (104, 110, 116),     # ...their rivets...
        "steel_cap":   (72, 78, 85),        # ...and the capping along their tops
        "vat_metal":   (66, 72, 80),        # The vats: their steel caps and base...
        "vat_metal_dark": (30, 33, 37),
        "vat_glass":   (170, 230, 190),     # ...the glass's highlights...
        "vat_liquid":  (70, 235, 110),      # ...and the liquid inside
        "vat_liquid_dark": (24, 120, 52),
        "wall_shadow": (6, 7, 8),
        "door":        (4, 5, 6),
        "door_frame":  (80, 200, 112),
    },
    # Dark gray
    "Cave": {
        "floor_a":     (36, 36, 38),
        "floor_b":     (36, 36, 38),        # (The same: rubble, not a checkerboard)
        "rubble":      (78, 78, 82),        # Stones and rubble all over the floor (Room._draw_rubble_floor)...
        "mushroom_glow": ((96, 226, 206), (164, 128, 246)),   # Glowing mushrooms (Room._draw_mushrooms): teal, violet...
        "mushroom_stem": (204, 198, 184),   # ...on pale stems
        "rubble_dark": (22, 22, 24),
        "wall":        (74, 74, 78),
        "wall_top":    (104, 104, 110),
        "rock_a":      (78, 78, 82),        # ...and walls of rough rock (Room._draw_rock_walls)
        "rock_b":      (66, 66, 70),
        "rock_light":  (112, 112, 118),
        "rock_dark":   (26, 26, 29),
        "wall_shadow": (16, 16, 18),
        "door":        (8, 8, 10),
        "door_frame":  (140, 140, 146),
    },
}


# Extra dungeon features per biome (keyed by biome name). Anything missing
# is off (0 or False), except slot_room and shop (True) and portal_room
# (see below). The boss rooms (boss_room, demon_room_chance, guardian_room,
# lucian_room, ridico_room, scourge_room, devourer_room, plague_room) are
# used only on the biome's last floor, its fifth (Main.new_dungeon); the
# floors before it end in a portal room.
#   water_chance    -- chance (0-1) that a normal room gets water pockets
#                      that slow walking
#   hallway_chance  -- chance (0-1) that a new connection between two rooms
#                      gets an outdoor bridge hallway between them
#   min_hallways    -- every dungeon has at least this many bridge hallways
#   long_hallway_chance -- chance (0-1) that a bridge is twice the length of
#                      a room; the view scrolls along it, with the sunset
#                      backdrop sliding behind in parallax
#   miniboss_chance -- chance (0-1) that the floor's Black Knight miniboss
#                      waits on one of its long east-west bridges (at most one)
#   boss_room       -- True: the floor ends in the boss room (a long bridge
#                      off the furthest room, then a huge room where the
#                      angel boss descends)
#   sea_room_chance -- chance (0-1) that one room is the sea room, half
#                      deep water, where the Scourge of the Sea rises out
#                      to fight when the player heads for an exit
#   duel_room_chance -- chance (0-1) that one room (one with no north door)
#                      is the duel room, where Swordmaster Comatus waits on a
#                      raised platform to be talked to (E) and challenge the
#                      player to a duel
#   demon_room_chance -- chance (0-1) that Demon Lord Sail's room (see
#                      Dungeon.py) takes the portal room's place: a huge room
#                      whose far side is a chasm he rises out of; beating him
#                      opens the portal on
#   portal_room     -- True: the floor has a portal room (see Dungeon.py),
#                      its portal leading on to a new dungeon. If missing,
#                      every biome without a boss room has one (all but
#                      the Castle, whose last floor's way on is the portal
#                      after the angel; its earlier floors have one too)
#   guardian_room   -- True: the floor ends in the Guardian of the Tainted
#                      Flame's cliff room (in the portal room's place; see
#                      Dungeon.py), its portal opening once he's beaten
#   lucian_room     -- True: the floor ends in Lucian's room (in the portal
#                      room's place; see Dungeon.py and Room.generate_lucian_room),
#                      its portal opening once he's beaten
#   plague_room     -- True: the boss floor ends in the Plague Doctor's
#                      laboratory (in the portal room's place; see
#                      Room.generate_plague_room), its portal opening once he's beaten
#   devourer_room   -- True: the boss floor ends in the Devourer of Gods' room
#                      (in the portal room's place; see Room.generate_devourer_room),
#                      its portal opening once he's beaten
#   grave_room      -- True: its floors can have the grave room (one of the
#                      special rooms: see SpecialRooms.py)
#   slot_room       -- its floors can have the Slot Machine's room (one of the
#                      special rooms: see SpecialRooms.py): every biome can
#                      (True unless a biome sets it False)
#   scourge_room    -- True: the biome's boss floor ends in the Aquatic
#                      Scourge's room (an island amid deep water; see
#                      Room.generate_scourge_room) in the portal room's place
#   ridico_room     -- True: the floor ends in Ridico's cliff outcrop (in the
#                      portal room's place; see Dungeon.py and
#                      Room.generate_outcrop_room), its portal opening once he's beaten
#   hunter_room     -- True: a floor can have the Witch Hunter's room (see
#                      SpecialRooms.py and Dungeon.HUNTER_CHANCE)
#   maid_room       -- True: a floor can have the Maid's room (Sakuya; see
#                      SpecialRooms.py and Dungeon.MAID_CHANCE)
#   gambler_room    -- True: its floors can have the Gambler's Den (one of the
#                      special rooms: see SpecialRooms.py)
#   geode_room      -- True: its floors can have the Crystal Hollow (one of the
#                      special rooms: a great geode to break; see SpecialRooms.py)
#   vat_room        -- True: its floors can have the Specimen Vault (one of the
#                      special rooms, opened by a password from Torn Slips;
#                      see SpecialRooms.py and Dungeon._plan_vat_password)
#   traveler_room   -- True: its floors but the last can have the Collapsed
#                      Traveler's room (one of the special rooms; once a run)
#   forge_room      -- True: its floors can have the Infernal Forge (one of the
#                      special rooms)
#   cleric_room     -- True: its floors can have the Cleric's room (Ophelia;
#                      one of the special rooms; on one floor a run)
#   rain            -- True: light rain falls over the view the whole time
#                      (see Weather.py)
#   mist            -- True: a slight mist drifts over the view the whole time
#                      (see Weather.py)
#   sunset          -- strength (0-1) of a faint sunset tint laid over every
#                      indoor room (the outdoor bridges' Room.SUNSET_GRADIENT,
#                      fainter; see Main.draw)
#   void_boss       -- True: every one of its floors ends in the player's
#                      glitched double's room (in the portal room's place; see
#                      Room.generate_void_boss_room and Enemy.GlitchDouble), its
#                      portal opening once it's beaten (the ??? biome's own)
#   size_tier       -- its floors are built as big as this tier's (rooms,
#                      trap rooms, special rooms: Dungeon's *_BY_TIER),
#                      whatever floor they're on (default: the floor's own)
#   loop_trap       -- True: one of each floor's trap rooms is the Endless
#                      Crossing (Traps.EndlessCrossing; the ??? biome's own)
#   shop            -- False: its floors never have the Merchant's room
#                      (default True: Dungeon.SHOP_CHANCE of them do)
#   silhouette      -- strength (0-1) of the bridges' silhouette shading in
#                      every indoor room: the room and everyone in it darkened
#                      that much toward Room.SILHOUETTE_TINT, and characters
#                      given a faint warm rim (see Main.draw)
#   clouds          -- True: the shadows of clouds pass slowly over the floor
#                      (see Weather.CloudShadows)
#   embers          -- True: thin embers float slowly up through the air
#                      (see Weather.Embers)
#   coast           -- True: every room on the edge of the dungeon has the
#                      wall on its outward side (or sides) turned to deep
#                      water, the sea lapping at it (see Dungeon._flood_coast)
#   dark_chance     -- chance (0-1) that a normal room is dark: the player
#                      only sees a small bubble around themselves, and
#                      enemies show up only briefly, lit, when they attack
#                      (see Lighting.py)
FEATURES = {
    "Sea":       {"water_chance": 0.6, "sea_room_chance": 0.6, "coast": True,
                  "scourge_room": True},
    "Castle":    {"hallway_chance": 0.35, "min_hallways": 3,
                  "long_hallway_chance": 0.4, "miniboss_chance": 0.6,
                  "boss_room": True, "maid_room": True, "gambler_room": True},
    "Cave":      {"dark_chance": 0.6, "duel_room_chance": 0.5, "geode_room": True},
    "Graveyard": {"mist": True, "guardian_room": True, "grave_room": True, "hunter_room": True},
    "Crossroads": {"rain": True, "ridico_room": True, "gambler_room": True},
    "Library":   {"lucian_room": True, "hunter_room": True, "maid_room": True,
                  "gambler_room": True},
    "Heaven":    {"clouds": True, "cleric_room": True,     # (The Cleric: once a run)
                   "devourer_room": True, "sunset": 0.7,
                  "silhouette": 0.5},
    "Hell":      {"demon_room_chance": 1.0, "embers": True, "gambler_room": True,
                  "traveler_room": True,      # (The Collapsed Traveler: not on its last floor)
                  "forge_room": True},        # (The Infernal Forge; Sail, every time, on its fifth floor)
    "Lab":       {"plague_room": True, "vat_room": True},     # (The Specimen Vault)
    "???":       {"shop": False, "loop_trap": True,      # (No Merchant down there; the Endless Crossing;
                  "size_tier": 2, "void_boss": True},    # as big as a second-tier floor; its boss)
}


# The ??? biome's colors: a floor of pure black, and walls of glitching
# static ("glitch": Room.draw_glitch_wall, and Room.draw_glitches every frame)
PALETTES[VOID_BIOME] = {
    **Room.DEFAULT_PALETTE,
    "floor_a":     (0, 0, 0),
    "floor_b":     (0, 0, 0),
    "wall":        (8, 8, 11),
    "wall_top":    (34, 24, 46),
    "wall_shadow": (0, 0, 0),
    "door":        (0, 0, 0),
    "door_frame":  (150, 60, 255),      # (The loading screen's accent too)
    "glitch":      True,
}


# Which tier each biome belongs to (keyed by biome name)
TIERS = {
    "Sea": 1,
    "Library": 1,
    "Castle": 2,
    "Cave": 2,
    "Graveyard": 2,
    "Crossroads": 2,
    "Heaven": 3,
    "Hell": 3,
    "Lab": 3,
}
# The biome a run always goes on to after one (keyed by biome name): after
# five floors of the Castle comes Heaven; after the Cave, Hell. Biomes not
# listed go on to a random biome of the next tier.
NEXT_BIOME = {
    "Castle": "Heaven",
    "Cave": "Hell",
}
TIER_COUNT = 3
FLOORS_PER_TIER = 5             # Floors in one biome before moving up a tier
FINAL_FLOOR = TIER_COUNT * FLOORS_PER_TIER     # Finishing this floor wins the run (15)


def biome_for(track_name):
    """The name of the biome whose TRACK_BIOMES key appears in `track_name`
    (ignoring case), or None."""
    lowered = track_name.lower()
    for key, biome in TRACK_BIOMES.items():
        if key in lowered:
            return biome
    return None


def tier_for(track_name):
    """The tier of the biome the track `track_name` belongs to, or None."""
    return TIERS.get(biome_for(track_name))


def floor_in_tier(floor):
    """Which floor of its tier (its biome) floor `floor` is: 1-5. (The ???
    floor, depth 0, counts as a first floor.)"""
    return (max(1, floor) - 1) % FLOORS_PER_TIER + 1


def tier_of_floor(floor):
    """Which tier floor `floor` (1 = the first) is in: 1 for floors 1-5,
    2 for 6-10, 3 for 11-15 (and past it). (The ??? floor, depth 0: 1.)"""
    return min(TIER_COUNT, (max(1, floor) - 1) // FLOORS_PER_TIER + 1)


def floor_label(depth):
    """The floor number shown for `depth`: itself, but the ??? floor (depth
    0) is floor -1."""
    return -1 if depth <= 0 else depth


class Biome:
    """A dungeon biome: its name, its music track, the palette its rooms are
    drawn in, and the extra dungeon features that go with it."""

    def __init__(self, path):
        self.path = path        # The track's file (None when there are no tracks)
        self.track_name = (os.path.splitext(os.path.basename(path))[0]
                           if path else "No music")
        # The biome's name ("Sea", "Castle", ...); a track no biome claims
        # goes by its own name
        self.name = biome_for(self.track_name) or self.track_name
        self.palette = PALETTES.get(self.name, Room.DEFAULT_PALETTE)
        self.tier = TIERS.get(self.name)    # (None for a biome no tier lists)
        self.intro = intro_for(path)    # Played once before the track loops (or None)
        features = FEATURES.get(self.name, {})
        self.water_chance = features.get("water_chance", 0.0)
        self.coast = features.get("coast", False)
        self.hallway_chance = features.get("hallway_chance", 0.0)
        self.dark_chance = features.get("dark_chance", 0.0)
        self.min_hallways = features.get("min_hallways", 0)
        self.long_hallway_chance = features.get("long_hallway_chance", 0.0)
        self.miniboss_chance = features.get("miniboss_chance", 0.0)
        self.sea_room_chance = features.get("sea_room_chance", 0.0)
        self.duel_room_chance = features.get("duel_room_chance", 0.0)
        self.boss_room = features.get("boss_room", False)
        self.portal_room = features.get("portal_room", not self.boss_room)
        self.demon_room_chance = features.get("demon_room_chance", 0.0)
        self.rain = features.get("rain", False)
        self.mist = features.get("mist", False)
        self.clouds = features.get("clouds", False)
        self.sunset = features.get("sunset", 0.0)
        self.silhouette = features.get("silhouette", 0.0)
        self.shop = features.get("shop", True)
        self.loop_trap = features.get("loop_trap", False)
        self.size_tier = features.get("size_tier")
        self.void_boss = features.get("void_boss", False)
        self.embers = features.get("embers", False)
        self.guardian_room = features.get("guardian_room", False)
        self.lucian_room = features.get("lucian_room", False)
        self.devourer_room = features.get("devourer_room", False)
        self.plague_room = features.get("plague_room", False)
        self.ridico_room = features.get("ridico_room", False)
        self.scourge_room = features.get("scourge_room", False)
        self.slot_room = features.get("slot_room", True)      # (Every biome, unless it says not)
        self.grave_room = features.get("grave_room", False)
        self.hunter_room = features.get("hunter_room", False)
        self.maid_room = features.get("maid_room", False)
        self.gambler_room = features.get("gambler_room", False)
        self.geode_room = features.get("geode_room", False)
        self.vat_room = features.get("vat_room", False)
        self.traveler_room = features.get("traveler_room", False)
        self.forge_room = features.get("forge_room", False)
        self.cleric_room = features.get("cleric_room", False)

    def __repr__(self):
        return f"Biome({self.name!r}, track={self.track_name!r})"


INTRO_SUFFIX = " (Intro)"
FULL_SUFFIX = " (Full)"         # (A split track's original, kept whole: not a track of its own)


def intro_for(path):
    """The intro file that goes with the track at `path` ("<name> (Intro)"
    beside it, any music extension), or None."""
    if not path:
        return None
    folder, filename = os.path.split(path)
    stem = os.path.splitext(filename)[0]
    for extension in Assets.MUSIC_EXTENSIONS:
        intro = os.path.join(folder, stem + INTRO_SUFFIX + extension)
        if os.path.exists(intro):
            return intro
    return None


def dungeon_tracks():
    """Every biome's (looping) track; intros aren't tracks of their own."""
    return [t for t in Assets.music_tracks(Assets.DUNGEON_THEMES_DIR)
            if INTRO_SUFFIX.lower() not in os.path.basename(t).lower()
            and FULL_SUFFIX.lower() not in os.path.basename(t).lower()]


def tracks_of(biome_name):
    """Every dungeon track that belongs to the biome named `biome_name`."""
    return [t for t in dungeon_tracks() if biome_for(os.path.basename(t)) == biome_name]


# Biomes a random pick never gives: reached some other way only (the
# Crossroads: through the blue portal the Unfulfilled Contract opens; the
# Graveyard: through the red one the Blasphemed Icon opens; the Lab: through
# the green one the Bloodied Key opens; see QuestItems.py and
# Main.add_quest_portals; and ???: through the black portal behind the first
# start room's hidden door, Main.open_secret_door)
HIDDEN_BIOMES = {"Crossroads", "Graveyard", "Lab", VOID_BIOME}


def pick(rng=random, tier=None, after=None, include_hidden=False):
    """A random dungeon biome: of `tier` if given (any biome if that tier
    has none). `after` is the name of the biome before it: if NEXT_BIOME
    names the one that follows it (and it's in `tier`), that's the one. No
    music and default colors if there are no tracks at all. Never one of
    HIDDEN_BIOMES, unless `include_hidden` (debug: F2)."""
    tracks = [t for t in dungeon_tracks()
              if include_hidden or biome_for(os.path.basename(t)) not in HIDDEN_BIOMES]         or dungeon_tracks()
    if tier is not None:
        tracks = [t for t in tracks if tier_for(os.path.basename(t)) == tier] or tracks
    following = NEXT_BIOME.get(after) if after else None
    if following:
        tracks = [t for t in tracks if biome_for(os.path.basename(t)) == following] or tracks
    return Biome(rng.choice(tracks) if tracks else None)
