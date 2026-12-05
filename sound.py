# sound.py
# Spooky-Goofy Meme Swamp audio manager for "Ugly Bozos".
# Loads all original .wav sound effects ONCE before the game loop (Lesson 3)
# and handles looping background music, stingers, and M-key muting safely.

import os
import pygame
import settings


# Module-level audio state
audio_ready = False
muted = False
current_music = None
menu_track_index = 0

# Ordered 3-track spooky playlist played sequentially on the main menus (1 -> 2 -> 3 -> 1)
MENU_PLAYLIST = [
    "bgm_menu_1.wav",
    "bgm_menu_2.wav",
    "bgm_menu_3.wav",
]

# Looping gameplay background music files mapped by track key
MUSIC_FILES = {
    "level": "bgm_level.wav",
    "boss": "bgm_boss.wav",
}

# Sound effect files mapped by simple action keys + relative volume multipliers
SFX_SPECS = {
    "menu_move":    ("sfx_menu_move.wav", 0.55),
    "menu_select":  ("sfx_menu_select.wav", 0.75),
    "locked":       ("sfx_locked.wav", 0.80),
    "pause":        ("sfx_pause.wav", 0.70),
    "shoot_normal": ("sfx_shoot_normal.wav", 0.45),
    "shoot_rapid":  ("sfx_shoot_rapid.wav", 0.36),
    "shoot_spread": ("sfx_shoot_spread.wav", 0.50),
    "shoot_laser":  ("sfx_shoot_laser.wav", 0.52),
    "shoot_heavy":  ("sfx_shoot_heavy.wav", 0.62),
    "enemy_hit":    ("sfx_enemy_hit.wav", 0.48),
    "enemy_die":    ("sfx_enemy_die.wav", 0.72),
    "player_hurt":  ("sfx_player_hurt.wav", 0.85),
    "powerup":      ("sfx_powerup.wav", 0.80),
    "shield_up":    ("sfx_shield_up.wav", 0.85),
    "shield_block": ("sfx_shield_block.wav", 0.72),
    "clear_all":    ("sfx_clear_all.wav", 0.85),
    "boss_phase":   ("sfx_boss_phase.wav", 0.90),
    "boss_defeat":  ("sfx_boss_defeat.wav", 0.95),
    "level_win":    ("sfx_level_win.wav", 0.88),
    "victory":      ("sfx_victory.wav", 0.92),
    "game_over":    ("sfx_game_over.wav", 0.90),
}


def init_audio():
    """Initialize pygame.mixer safely in 44.1 kHz stereo so PCs without speakers never crash."""
    global audio_ready
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=1024)
        pygame.mixer.set_num_channels(16)
        audio_ready = True
    except pygame.error:
        audio_ready = False
    return audio_ready


def load_sounds():
    """Load all SFX .wav files ONCE before the game loop using os.path.join."""
    sounds = {}
    if not audio_ready:
        return sounds

    for key in SFX_SPECS:
        filename = SFX_SPECS[key][0]
        vol_mult = SFX_SPECS[key][1]
        full_path = os.path.join(settings.AUDIO_DIR, filename)
        if os.path.exists(full_path):
            try:
                sfx = pygame.mixer.Sound(full_path)
                sfx.set_volume(settings.SFX_VOLUME * vol_mult)
                sounds[key] = sfx
            except pygame.error:
                pass

    return sounds


def play_sfx(sounds, key):
    """Play one pre-loaded sound effect if audio is enabled and not muted."""
    if not audio_ready or muted or sounds is None:
        return
    if key in sounds:
        sounds[key].play()


def start_menu_track(index):
    """Load and play one track from the ordered 3-track spooky menu playlist."""
    global current_music, menu_track_index
    if not audio_ready:
        return

    menu_track_index = index % len(MENU_PLAYLIST)
    full_path = os.path.join(settings.AUDIO_DIR, MENU_PLAYLIST[menu_track_index])
    if not os.path.exists(full_path):
        return

    try:
        pygame.mixer.music.load(full_path)
        if muted:
            pygame.mixer.music.set_volume(0.0)
        else:
            pygame.mixer.music.set_volume(settings.MUSIC_VOLUME)
        pygame.mixer.music.play(0)  # play once so update_music() advances in order!
        current_music = "menu"
    except pygame.error:
        current_music = None


def play_music(track_key):
    """Start menu playlist ('menu') or looping gameplay BGM ('level', 'boss')."""
    global current_music
    if not audio_ready:
        return
    if track_key == current_music:
        return

    if track_key == "menu":
        start_menu_track(0)
        return

    if track_key not in MUSIC_FILES:
        return

    full_path = os.path.join(settings.AUDIO_DIR, MUSIC_FILES[track_key])
    if not os.path.exists(full_path):
        return

    try:
        pygame.mixer.music.load(full_path)
        if muted:
            pygame.mixer.music.set_volume(0.0)
        else:
            pygame.mixer.music.set_volume(settings.MUSIC_VOLUME)
        pygame.mixer.music.play(-1)  # -1 = loop seamlessly forever
        current_music = track_key
    except pygame.error:
        current_music = None


def update_music():
    """Advance the ordered spooky menu playlist (Track 1 -> 2 -> 3 -> 1) when a track ends."""
    if not audio_ready or current_music != "menu":
        return
    try:
        if not pygame.mixer.music.get_busy():
            start_menu_track(menu_track_index + 1)
    except pygame.error:
        pass


def stop_music():
    """Stop background music cleanly (used before victory/game-over stingers)."""
    global current_music
    current_music = None
    if not audio_ready:
        return
    try:
        pygame.mixer.music.stop()
    except pygame.error:
        pass


def toggle_mute():
    """Toggle global sound/music mute (M key) so demos are easy to narrate."""
    global muted
    muted = not muted
    if audio_ready:
        try:
            if muted:
                pygame.mixer.music.set_volume(0.0)
            else:
                pygame.mixer.music.set_volume(settings.MUSIC_VOLUME)
        except pygame.error:
            pass
    return muted


def is_muted():
    """Return True if global audio is currently muted."""
    return muted
