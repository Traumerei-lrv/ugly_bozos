# settings.py
# Shared sizes, colors, speeds, timers, and asset paths for "Ugly Bozos".

import os

# Window settings
SCREEN_WIDTH = 960
SCREEN_HEIGHT = 600
FPS = 60
GAME_TITLE = "Ugly Bozos"

# HUD and Arena layout
HUD_HEIGHT = 56
ARENA_TOP = HUD_HEIGHT
ARENA_WIDTH = SCREEN_WIDTH
ARENA_HEIGHT = SCREEN_HEIGHT - HUD_HEIGHT

# Tile and sprite display scale
BASE_TILE_SIZE = 32
TILE_SCALE = 2
TILE_SIZE = BASE_TILE_SIZE * TILE_SCALE  # 64 x 64 pixels on screen

# Common RGB colors (Lesson 1)
COLOR_BLACK = (10, 12, 22)
COLOR_WHITE = (245, 248, 255)
COLOR_SHADOW = (6, 8, 16)
COLOR_FIREFLY_CORE = (225, 246, 255)
COLOR_FIREFLY_HALO = (88, 150, 225)
COLOR_PLACEHOLDER_BG = (16, 20, 34)
COLOR_PURPLE_TEXT = (205, 145, 255)

# HUD and Difficulty colors
COLOR_HUD_BG = (18, 22, 36)
COLOR_HUD_TOP = (58, 72, 108)
COLOR_HUD_LINE = (44, 54, 84)
COLOR_EASY = (110, 238, 110)
COLOR_EASY_PLUS = (110, 238, 150)
COLOR_NORMAL = (255, 224, 68)
COLOR_NORMAL_PLUS = (255, 200, 68)
COLOR_HARDER = (255, 96, 96)
COLOR_BOSS = (208, 132, 255)
COLOR_TIMER_GOLD = (255, 230, 105)
COLOR_TIMER_WARN = (255, 92, 92)
COLOR_TIMER_CLEAR = (115, 245, 130)

# Animation speeds (seconds per frame)
ALIEN_ANIM_SPEED = 0.16
WATER_ANIM_SPEED = 0.55
PLAYER_ANIM_SPEED = 0.11
SHOOT_ANIM_TIME = 0.22

# Player settings
PLAYER_SPEED = 240.0
PLAYER_BOG_MULTIPLIER = 0.58
PLAYER_MAX_LIVES = 3
PLAYER_INVULN_TIME = 1.25
PLAYER_HITBOX_W = 28
PLAYER_HITBOX_H = 36

# Weapon and Shield power-up settings
POWERUP_DURATION = 10.0
SHIELD_DURATION = 7.0
POWERUP_DROP_CHANCE = 0.34
POWERUP_LIFETIME = 11.0
COLOR_SHIELD = (108, 238, 255)

WEAPON_STATS = {
    "normal": {"name": "NORMAL", "cooldown": 0.25, "speed": 500.0, "damage": 1, "pierce": False},
    "rapid":  {"name": "RAPID",  "cooldown": 0.14, "speed": 590.0, "damage": 1, "pierce": False},
    "spread": {"name": "SPREAD", "cooldown": 0.28, "speed": 470.0, "damage": 1, "pierce": False},
    "laser":  {"name": "LASER",  "cooldown": 0.24, "speed": 680.0, "damage": 2, "pierce": True},
    "heavy":  {"name": "HEAVY",  "cooldown": 0.38, "speed": 390.0, "damage": 4, "pierce": False},
}

# Level timers in seconds: Lv1=60s (+10s per level), Final Boss=120s
LEVEL_TIMERS = {
    1: 60,
    2: 70,
    3: 80,
    4: 90,
    5: 100,
    6: 120,
}

# Boss settings (3 phases, beatable within 120s)
BOSS_MAX_HP = 90
BOSS_SPEED_P1 = 105.0
BOSS_SPEED_P2 = 155.0
BOSS_SPEED_P3 = 200.0

# Audio volume levels (0.0 to 1.0)
MUSIC_VOLUME = 0.34
SFX_VOLUME = 0.56

# Playable Character Roster (all 4 share identical 128x256 8x4 Aseprite sheets)
HERO_KEYS = ["stickman", "hero_man", "hero_char2", "hero_char3"]
HERO_DATA = {
    "stickman": {
        "name": "STICKMAN",
        "tag": "CLASSIC OG",
        "sheet": "stickman_sheet.png",
        "accent": (235, 242, 255),
        "stage": "fen",
    },
    "hero_man": {
        "name": "TITO NI RENE",
        "tag": "GOLD CROSS",
        "sheet": "hero_man_sheet.png",
        "accent": (255, 218, 108),
        "stage": "bayou",
    },
    "hero_char2": {
        "name": "TITA NI RENE",
        "tag": "ASH BOB",
        "sheet": "hero_char2_sheet.png",
        "accent": (255, 184, 152),
        "stage": "bayou",
    },
    "hero_char3": {
        "name": "MAMA NI RENE",
        "tag": "WHITE TEE",
        "sheet": "hero_char3_sheet.png",
        "accent": (132, 224, 255),
        "stage": "fen",
    },
}

# Folder paths built with os.path so the game runs from any folder (Lesson 3)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
SPRITES_DIR = os.path.join(ASSETS_DIR, "spritesheets")
FRONT_DIR = os.path.join(ASSETS_DIR, "front_views")
TILES_DIR = os.path.join(ASSETS_DIR, "tiles_concepts")
UI_DIR = os.path.join(ASSETS_DIR, "ui")
AUDIO_DIR = os.path.join(ASSETS_DIR, "audio")
